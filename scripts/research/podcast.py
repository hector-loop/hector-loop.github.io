"""NotebookLM podcasts for 與 AI 的探索: a short deep dive for each language edition, made from the article and every
link it cites, compressed for speech, and attached to the review email.

`podcast.py make` runs in the daily draft job after `draft.py write`. It saves both podcasts beside the drafted
article, or nothing when NotebookLM cannot make both; `draft.py send` then attaches them, or says in the email that
there are none. A revised review makes its own (revise.py). One 同意發佈 reply publishes the article with its
podcasts, and the site plays each above its edition.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from article import LOCALES

TMP = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
ARTICLE = TMP / "hl-article.json"
DURATIONS = TMP / "hl-podcasts.json"
# Speech stays clear in mono AAC at 32 kbps, about 0.24 MB a minute: sixty days of podcasts fit in GitHub Pages'
# 1 GB, and both podcasts fit in one review email.
BITRATE = "32k"
LANGUAGES = {"zh-Hant": "zh_Hant", "en": "en"}
# The owner's choice after the trial, whose deep dive drifted from the concept to the cited preprint.
INSTRUCTIONS = {
    "zh-Hant": "以這篇文章介紹的概念為主軸，用台灣慣用的說法與用語。延伸閱讀裡的論文只當背景：簡短說它在做什麼、和這個概念有什麼關係就好，不要展開論文的細節。",
    "en": "Center the conversation on the concept the article explains. Treat the papers in its further reading as "
          "background only: say briefly what each does and how it relates to the concept, without going into its details.",
}
FIGURE = {"zh-Hant": "圖說", "en": "Figure"}
SOURCE_SECONDS = 300
AUDIO_SECONDS = 1500
# NotebookLM's messages can name the Google account or carry token-like strings; the run log is public.
PRIVATE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|[\w\-./=+]{40,}")


def notebooklm(*args):
    result = subprocess.run([os.environ.get("NOTEBOOKLM", "notebooklm"), "--quiet", *args], capture_output=True, text=True)
    if result.returncode:
        said = (result.stdout + "\n" + result.stderr).strip().splitlines()
        print(PRIVATE.sub("<hidden>", "\n".join(said[-8:])))
        raise RuntimeError(f"NotebookLM {' '.join(args[:2])} failed with exit code {result.returncode}")
    return result.stdout


def answer(output):
    """The JSON object a --json command printed."""
    return json.loads(output[output.index("{"):])


def login():
    """In a workflow: store the master token from the secret, then let NotebookLM mint a session from it."""
    token = os.environ.pop("NOTEBOOKLM_MASTER_TOKEN_JSON", "")
    if not token.strip():
        raise RuntimeError("The NOTEBOOKLM_MASTER_TOKEN_JSON secret is not set.")
    try:
        fields = ", ".join(sorted(json.loads(token)))
    except (json.JSONDecodeError, TypeError):
        hint = (" It holds the copy command itself: run the command in Terminal and paste what it copied."
                if token.lstrip().startswith("pbcopy") else "")
        raise RuntimeError(f"The NOTEBOOKLM_MASTER_TOKEN_JSON secret is not JSON ({len(token)} characters).{hint}") from None
    # A fingerprint, never the token, to compare the secret with the file it was copied from.
    print(f"Secret: {len(token.encode())} bytes, sha256 {hashlib.sha256(token.encode()).hexdigest()[:12]}, fields {fields}.")
    os.umask(0o077)
    path = Path.home() / ".notebooklm" / "profiles" / "default" / "master_token.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(token)
    notebooklm("auth", "refresh", "--verify")
    print("NotebookLM accepted the master token.")


def compress(source, target):
    """(m4a bytes, whole seconds) of the podcast as mono AAC at BITRATE."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-ac", "1", "-c:a", "aac", "-b:a", BITRATE,
                    "-movflags", "+faststart", str(target)], check=True)
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(target)],
                           capture_output=True, text=True, check=True)
    return Path(target).read_bytes(), round(float(probe.stdout))


def article_text(copy, locale):
    """The edition as NotebookLM reads it: title, paragraphs and the illustration's caption."""
    return "\n\n".join([copy["title"], *copy["paragraphs"], f"{FIGURE[locale]}: {copy['caption']}"]) + "\n"


def podcast(day, locale, copy, folder):
    """One edition's podcast as (m4a bytes, seconds). Its notebook is deleted afterwards: an account holds 100."""
    # The article goes in as a file, so an error message names the file, never the unpublished text.
    text = folder / f"article-{locale}.txt"
    text.write_text(article_text(copy, locale))
    notebook = answer(notebooklm("create", f"HL-AI {day} {locale}", "--json"))["notebook"]["id"]
    try:
        ready = []
        sources = [("file", str(text)), *(("url", source["href"]) for source in copy["sources"])]
        for index, (kind, source) in enumerate(sources):
            try:
                added = answer(notebooklm("source", "add", source, "--type", kind, "-n", notebook, "--json"))["source"]["id"]
                notebooklm("source", "wait", added, "-n", notebook, "--timeout", str(SOURCE_SECONDS))
            except (RuntimeError, ValueError, KeyError):
                if kind == "file":
                    raise
                print(f"{locale}: NotebookLM could not read cited link {index}; the podcast goes on without it.")
                continue
            ready.append(added)
        notebooklm("generate", "audio", INSTRUCTIONS[locale], "-n", notebook, *(arg for added in ready for arg in ("-s", added)),
                   "--format", "deep-dive", "--length", "short", "--language", LANGUAGES[locale],
                   "--wait", "--timeout", str(AUDIO_SECONDS), "--json")
        original = folder / f"{locale}-original.m4a"
        notebooklm("download", "audio", str(original), "-n", notebook, "--force")
        return compress(original, folder / f"{locale}.m4a")
    finally:
        try:
            notebooklm("delete", "-n", notebook, "-y")
        except RuntimeError:
            print(f"{locale}: the notebook could not be deleted; delete it in NotebookLM.")


def make_podcasts(article):
    """{locale: (m4a bytes, seconds)} for both editions, or None when NotebookLM could not make both."""
    try:
        if "NOTEBOOKLM_MASTER_TOKEN_JSON" in os.environ:
            login()
        with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(len(LOCALES)) as pool:
            jobs = {locale: pool.submit(podcast, article["date"], locale, article["editions"][locale], Path(folder))
                    for locale in LOCALES}
            podcasts = {locale: job.result() for locale, job in jobs.items()}
    except Exception as error:
        print(PRIVATE.sub("<hidden>", f"No podcasts this time ({type(error).__name__}: {error})."))
        return None
    for locale, (data, seconds) in podcasts.items():
        print(f"{locale} podcast: {seconds // 60}:{seconds % 60:02d}, {len(data) / 2**20:.1f} MB at {BITRATE}bps.")
    return podcasts


def saved():
    """The podcasts `make` saved for the drafted article, or None when it saved none."""
    if not DURATIONS.exists():
        return None
    durations = json.loads(DURATIONS.read_text())
    return {locale: ((TMP / f"hl-podcast-{locale}.m4a").read_bytes(), durations[locale]) for locale in LOCALES}


def make():
    podcasts = make_podcasts(json.loads(ARTICLE.read_text()))
    if not podcasts:
        return
    for locale, (data, _) in podcasts.items():
        (TMP / f"hl-podcast-{locale}.m4a").write_bytes(data)
    # Written last: saved() reads podcasts only when both were written.
    DURATIONS.write_text(json.dumps({locale: seconds for locale, (_, seconds) in podcasts.items()}))


if __name__ == "__main__":
    {"make": make}[sys.argv[1]]()
