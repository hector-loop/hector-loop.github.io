"""NotebookLM podcasts for 與 AI 的探索: fetch them, compress them, and mail them with their article.

So far only a preview exists. `podcast.py preview [day]` mails a test email with a published day's article and
the two podcasts made for it by hand in NotebookLM, in notebooks titled "HL-AI 試做 <day> <locale>", so the
owner can hear them in the review email's format. Without a day, it takes the newest day that has both.
A test email can never publish.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from article import LOCALES, make_message
from draft import deliver
from publish import FILENAME, ROOT, records_from

# Speech stays clear in mono AAC at 32 kbps: about 6 MB for 25 minutes. Sixty days of two podcasts then fit in
# GitHub Pages' 1 GB, and both podcasts fit in one review email.
BITRATE = "32k"
TRIAL = re.compile(r"HL-AI 試做 (\d{4}-\d{2}-\d{2}) (\S+)")
# NotebookLM's messages can name the Google account or carry token-like strings; the run log is public.
PRIVATE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|[\w\-./=+]{40,}")


def notebooklm(*args):
    result = subprocess.run([os.environ.get("NOTEBOOKLM", "notebooklm"), "--quiet", *args], capture_output=True, text=True)
    if result.returncode:
        said = (result.stdout + "\n" + result.stderr).strip().splitlines()
        print(PRIVATE.sub("<hidden>", "\n".join(said[-8:])))
        raise RuntimeError(f"NotebookLM {' '.join(args[:2])} failed with exit code {result.returncode}")
    return result.stdout


def login():
    """In a workflow: store the master token from the secret, then let NotebookLM mint a session from it."""
    token = os.environ.pop("NOTEBOOKLM_MASTER_TOKEN_JSON", "")
    if not token.strip():
        raise SystemExit("The NOTEBOOKLM_MASTER_TOKEN_JSON secret is not set.")
    try:
        fields = ", ".join(sorted(json.loads(token)))
    except (json.JSONDecodeError, TypeError):
        hint = (" It holds the copy command itself: run the command in Terminal and paste what it copied."
                if token.lstrip().startswith("pbcopy") else "")
        raise SystemExit(f"The NOTEBOOKLM_MASTER_TOKEN_JSON secret is not JSON ({len(token)} characters).{hint}")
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


def trial_notebooks(day=None):
    """The day and {locale: notebook id} of the trial notebooks, for `day` or else the newest day with both."""
    days = {}
    for notebook in json.loads(notebooklm("list", "--json"))["notebooks"]:
        match = TRIAL.fullmatch(notebook["title"])
        if match and match[2] in LOCALES:
            days.setdefault(match[1], {})[match[2]] = notebook["id"]
    complete = sorted(d for d, found in days.items() if set(found) == set(LOCALES) and (day is None or d == day))
    if not complete:
        raise ValueError(f"No trial notebooks in both languages for {day or 'any day'}")
    return complete[-1], days[complete[-1]]


def published(day):
    """A published day's article and illustrations, as the review email carries them."""
    records = records_from((ROOT / "dist" / FILENAME).read_text())
    article, figures = {"date": day, "editions": {}}, {}
    for locale in LOCALES:
        record = next(r for r in records[locale] if r["id"] == "ai-" + day)
        image = next(block for block in record["blocks"] if block.get("type") == "image")
        article["editions"][locale] = {
            "title": record["title"], "alt": image["alt"], "caption": image["caption"], "sources": record["links"],
            "paragraphs": [block["text"] for block in record["blocks"] if block.get("type") == "text"],
        }
        figures[locale] = (ROOT / "dist" / image["src"]).read_bytes()
    return article, figures


def preview(day=None):
    if "NOTEBOOKLM_MASTER_TOKEN_JSON" in os.environ:
        login()
    day, notebooks = trial_notebooks(day)
    article, figures = published(day)
    podcasts = {}
    with tempfile.TemporaryDirectory() as folder:
        for locale in LOCALES:
            original = Path(folder) / f"{locale}-original.m4a"
            notebooklm("download", "audio", str(original), "-n", notebooks[locale], "--force")
            podcasts[locale] = compress(original, Path(folder) / f"{locale}.m4a")
            data, seconds = podcasts[locale]
            print(f"{day} {locale} podcast: {seconds // 60}:{seconds % 60:02d}, {len(data) / 2**20:.1f} MB at {BITRATE}bps.")
    paper = next((s["href"] for s in article["editions"]["en"]["sources"] if "arxiv.org/abs/" in s["href"]), None)
    deliver(make_message(article, figures, test=True, paper=paper, audio=podcasts), "podcast preview")


if __name__ == "__main__":
    {"preview": preview}[sys.argv[1]](*sys.argv[2:])
