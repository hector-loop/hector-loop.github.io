"""Add the exact emailed text and image after a direct, explicit owner reply."""
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

from article import reviewed_content
from mailbox_review import explicit_approval, full_message, originals, review_headers, sent_mail

ROOT = Path(__file__).resolve().parents[2]
FILENAME = "ai-explorations.js"
PREFIX = '"use strict";\n\nwindow.fieldnotesAIArticles = '
SUFFIX = '''
;

for (const [locale, title] of [["zh-Hant", "與 AI 的探索"], ["en", "Exploring with AI · 繁體中文"]]) {
  window.fieldnotesChapters[locale]["education-research"].groups.unshift({
    title, fields: {}, records: window.fieldnotesAIArticles,
  });
}
'''
# Pages can still serve an archive that added the section at the end.
LEGACY_SUFFIX = SUFFIX.replace(".groups.unshift(", ".groups.push(")


def records_from(script):
    suffix = SUFFIX if script.endswith(SUFFIX) else LEGACY_SUFFIX
    if not script.startswith(PREFIX) or not script.endswith(suffix):
        raise ValueError("Unrecognized research archive format")
    return json.loads(script[len(PREFIX):-len(suffix)])


def store_approved(dist, approved):
    archive = dist / FILENAME
    records = records_from(archive.read_text()) if archive.exists() else []
    known = {record["id"] for record in records}
    added = set()
    for article, png in approved:
        day = article["date"]
        identifier = "ai-" + day
        if identifier in known:
            continue
        src = f"media/ai-explorations/{day}.png"
        image = dist / src
        image.parent.mkdir(parents=True, exist_ok=True)
        image.write_bytes(png)
        records.append({"id": identifier, "tab": day, "period": day, "title": article["title"],
                        "blocks": [*({"type": "text", "text": p} for p in article["paragraphs"]),
                                   {"type": "image", "src": src, "alt": article["alt"], "caption": article["caption"]}],
                        "links": article["sources"]})
        known.add(identifier)
        added.add(identifier)
    if added:
        records.sort(key=lambda record: record["id"], reverse=True)
        archive.write_text(PREFIX + json.dumps(records, ensure_ascii=False, indent=2) + SUFFIX)
        index = dist / "index.html"
        html = index.read_text()
        script = f'<script defer src="{FILENAME}"></script>'
        if script not in html:
            anchor = '<script defer src="app.js"></script>'
            if html.count(anchor) != 1:
                raise ValueError("Could not locate the site's chapter entry point")
            index.write_text(html.replace(anchor, script + "\n  " + anchor))
    return added


def live_ids():
    try:
        with urlopen("https://hector-loop.github.io/" + FILENAME, timeout=30) as response:
            return {r["id"] for r in records_from(response.read().decode())}
    except HTTPError as exc:
        if exc.code == 404:
            return set()
        raise


def main():
    dist = ROOT / "dist"
    archive = dist / FILENAME
    existing = {r["id"] for r in records_from(archive.read_text())} if archive.exists() else set()
    approved = []
    with sent_mail() as mail:
        headers = review_headers(mail)
        drafts = originals(headers)
        for uid, msg in headers:
            parent = drafts.get(str(msg["In-Reply-To"] or "").strip())
            if not parent:
                continue
            original, day, _ = parent
            if "ai-" + day in existing:
                continue
            if explicit_approval(full_message(mail, uid)):
                approved.append(reviewed_content(full_message(mail, original), day))
                existing.add("ai-" + day)
    changed = store_approved(dist, approved)
    # A successful git push with a failed deploy is retried on subsequent checks.
    deploy = bool(changed) or bool(existing and not existing.issubset(live_ids()))
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print("changed=" + str(bool(changed)).lower(), file=out)
        print("deploy=" + str(deploy).lower(), file=out)
    print(f"{len(changed)} approved article(s) added.")


if __name__ == "__main__":
    main()
