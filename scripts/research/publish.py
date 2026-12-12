"""Add the exact emailed text and image after a direct, explicit owner reply."""
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

from article import LOCALES, check_article, reviewed_content
from mailbox_review import explicit_approval, full_message, originals, review_headers, sent_mail

ROOT = Path(__file__).resolve().parents[2]
FILENAME = "ai-explorations.js"
PREFIX = '"use strict";\n\nwindow.fieldnotesAIArticles = '
SUFFIX = '''
;

for (const [locale, title] of [["zh-Hant", "與 AI 的探索"], ["en", "Exploring with AI"]]) {
  window.fieldnotesChapters[locale]["education-research"].groups.unshift({
    title, fields: {}, linkTabs: true, collapseLines: 10, records: window.fieldnotesAIArticles[locale],
  });
}
'''


def records_from(script):
    if not script.startswith(PREFIX):
        raise ValueError("Unrecognized research archive format")
    records, end = json.JSONDecoder().raw_decode(script, len(PREFIX))
    if not script[end:].lstrip().startswith(";"):
        raise ValueError("Incomplete research archive assignment")
    if isinstance(records, list):
        # Older archives stored Chinese records in a single array.
        return {"zh-Hant": records, "en": []}
    if not isinstance(records, dict) or not all(isinstance(records.get(locale), list) for locale in LOCALES):
        raise ValueError("Unrecognized research archive format")
    return records


def bilingual_ids(records):
    return {r["id"] for r in records["zh-Hant"]} & {r["id"] for r in records["en"]}


def store_approved(dist, approved):
    archive = dist / FILENAME
    records = records_from(archive.read_text()) if archive.exists() else {locale: [] for locale in LOCALES}
    known = bilingual_ids(records)
    by_id = {locale: {r["id"]: r for r in records[locale]} for locale in LOCALES}
    added = set()
    for article, figures in approved:
        check_article(article, figures)
        day = article["date"]
        identifier = "ai-" + day
        if identifier in known:
            continue
        for locale in LOCALES:
            copy = article["editions"][locale]
            filename = day + ("-en.png" if locale == "en" else ".png")
            src = f"media/ai-explorations/{filename}"
            image = dist / src
            image.parent.mkdir(parents=True, exist_ok=True)
            image.write_bytes(figures[locale])
            by_id[locale][identifier] = {
                "id": identifier, "tab": day, "period": day, "title": copy["title"],
                "blocks": [*({"type": "text", "text": p} for p in copy["paragraphs"]),
                           {"type": "image", "src": src, "alt": copy["alt"], "caption": copy["caption"]}],
                "links": copy["sources"],
            }
        known.add(identifier)
        added.add(identifier)
    if added:
        records = {locale: [items[key] for key in sorted(items, reverse=True)] for locale, items in by_id.items()}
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
            return bilingual_ids(records_from(response.read().decode()))
    except HTTPError as exc:
        if exc.code == 404:
            return set()
        raise


def main():
    dist = ROOT / "dist"
    archive = dist / FILENAME
    existing = bilingual_ids(records_from(archive.read_text())) if archive.exists() else set()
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
            if not explicit_approval(full_message(mail, uid)):
                continue
            article, figures = reviewed_content(full_message(mail, original), day)
            if "en" in article["editions"]:
                approved.append((article, figures))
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
