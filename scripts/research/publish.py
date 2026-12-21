"""Add the exact emailed text, image and podcasts after a direct, explicit owner reply, with a share page for each article."""
import json
import os
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from article import LOCALES, check_article, reviewed_content, reviewed_podcasts
from categories import FALLBACK, filed
from mailbox_review import (explicit_approval, full_message, newest_reviews, originals, reply_shape, review_headers,
                            sent_mail)

# Replies to recently published days are still read, so the run log confirms how they were understood.
AUDIT_DAYS = 7
# Podcasts are served from here but kept out of git: the workflow keeps them in the repository's "podcasts"
# release, and the deploy adds the ones the articles play. After PODCAST_DAYS an article keeps only its text,
# so the site stays within GitHub Pages' 1 GB; the release keeps every file.
PODCASTS = "media/podcasts"
PODCAST_DAYS = 60
PODCAST_CAPTIONS = {"zh-Hant": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談",
                    "en": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"}

ROOT = Path(__file__).resolve().parents[2]
FILENAME = "ai-explorations.js"
# The site lists the articles by category, then by topic tag (ai-categories.js), beside the one open article.
CATEGORIES_FILE = "ai-categories.js"
PREFIX = '"use strict";\n\nwindow.fieldnotesAIArticles = '
SUFFIX = '''
;

for (const [locale, title] of [["zh-Hant", "與 AI 的探索"], ["en", "Exploring with AI"]]) {
  window.fieldnotesChapters[locale]["education-research"].groups.unshift({
    title, fields: {}, linkTabs: true, collapseLines: 3, records: window.fieldnotesAIArticles[locale],
    categories: window.fieldnotesAICategories, tags: window.fieldnotesAITags,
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


SITE = "https://hector-loop.github.io/"
# Share pages describe one article to link previews (title, text, picture) and then open it on the site.
SHARE_DIR = "ai"
PREVIEW_LENGTH = 160


def share_path(identifier, locale):
    """Where an article's share page is served, such as ai/2026-12-13/zh-Hant/."""
    return f"{SHARE_DIR}/{identifier.removeprefix('ai-')}/{locale}/"


def share_page(record, locale):
    """A page whose Open Graph tags preview the article; a script then opens the article itself.

    Link previews read the tags without running the script, so they show this article, not the site.
    """
    article = f"?lang={locale}#chapter/education-research/{record['id']}"
    home = "../" * record["share"].count("/")
    text = " ".join(block["text"] for block in record["blocks"] if block.get("type") == "text")
    description = text if len(text) <= PREVIEW_LENGTH else text[:PREVIEW_LENGTH - 1].rstrip() + "…"
    image = next((block for block in record["blocks"] if block.get("type") == "image"), None)
    tags = {"og:type": "article", "og:site_name": "Hector’s Loop", "og:locale": "zh_TW" if locale == "zh-Hant" else "en_US",
            "og:title": record["title"], "og:description": description, "og:url": SITE + record["share"]}
    if image:
        tags.update({"og:image": SITE + image["src"], "og:image:alt": image["alt"]})
    meta = "".join(f'\n  <meta property="{name}" content="{escape(value)}">' for name, value in tags.items())
    return f"""<!doctype html>
<html lang="{locale}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(record["title"])} — Hector’s Loop</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{escape(SITE + record["share"])}">
  <link rel="icon" href="{home}media/signature.svg" type="image/svg+xml">{meta}
  <meta name="twitter:card" content="{"summary_large_image" if image else "summary"}">
  <script>location.replace({json.dumps(home + article)});</script>
</head>
<body>
  <p><a href="{escape(home + article)}">{escape(record["title"])}</a></p>
</body>
</html>
"""


def write_share_pages(dist, records):
    for locale, items in records.items():
        for record in items:
            record["share"] = share_path(record["id"], locale)
            page = dist / record["share"] / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(share_page(record, locale))


def bilingual_ids(records):
    return {r["id"] for r in records["zh-Hant"]} & {r["id"] for r in records["en"]}


def today():
    return datetime.now(ZoneInfo("Asia/Taipei")).date().isoformat()


def retire_podcasts(records, day):
    """Articles published more than PODCAST_DAYS before day keep their text but no longer play a podcast."""
    oldest = (date.fromisoformat(day) - timedelta(days=PODCAST_DAYS)).isoformat()
    for items in records.values():
        for record in items:
            if record["period"] < oldest:
                record["blocks"] = [block for block in record["blocks"] if block.get("type") != "audio"]


def store_approved(dist, approved, day=None):
    """approved: (article, figures, podcasts, concept) for each approved review; podcasts is {locale: m4a bytes} or {},
    and concept, the review's concept key, gives the article its category and tags."""
    archive = dist / FILENAME
    records = records_from(archive.read_text()) if archive.exists() else {locale: [] for locale in LOCALES}
    known = bilingual_ids(records)
    by_id = {locale: {r["id"]: r for r in records[locale]} for locale in LOCALES}
    added = set()
    for article, figures, podcasts, concept in approved:
        check_article(article, figures)
        published = article["date"]
        identifier = "ai-" + published
        if identifier in known:
            continue
        where = filed(concept)
        if not where:
            where = {"category": FALLBACK, "tags": []}
            print(f"{published}: the review names no known concept, so the article is filed under {FALLBACK}.")
        if podcasts and set(podcasts) != set(LOCALES):
            raise ValueError("An article publishes both podcasts or neither")
        for locale in LOCALES:
            copy = article["editions"][locale]
            filename = published + ("-en.png" if locale == "en" else ".png")
            src = f"media/ai-explorations/{filename}"
            image = dist / src
            image.parent.mkdir(parents=True, exist_ok=True)
            image.write_bytes(figures[locale])
            blocks = [{"type": "image", "src": src, "alt": copy["alt"], "caption": copy["caption"]},
                      *({"type": "text", "text": p} for p in copy["paragraphs"])]
            if podcasts:
                # The podcast comes first, so it plays above the illustration while the rest is folded.
                audio = f"{PODCASTS}/{published}-{locale}.m4a"
                (dist / audio).parent.mkdir(parents=True, exist_ok=True)
                (dist / audio).write_bytes(podcasts[locale])
                blocks.insert(0, {"type": "audio", "src": audio, "caption": PODCAST_CAPTIONS[locale]})
            by_id[locale][identifier] = {
                "id": identifier, "period": published, "title": copy["title"],
                "category": where["category"], "tags": list(where["tags"]),
                "blocks": blocks, "links": copy["sources"],
            }
        known.add(identifier)
        added.add(identifier)
    if added:
        records = {locale: [items[key] for key in sorted(items, reverse=True)] for locale, items in by_id.items()}
        retire_podcasts(records, day or today())
        write_share_pages(dist, records)
        archive.write_text(PREFIX + json.dumps(records, ensure_ascii=False, indent=2) + SUFFIX)
        index = dist / "index.html"
        html = index.read_text()
        # The articles load before app.js, and the categories before the articles.
        for name, before in ((FILENAME, "app.js"), (CATEGORIES_FILE, FILENAME)):
            script, anchor = (f'<script defer src="{src}"></script>' for src in (name, before))
            if script not in html:
                if html.count(anchor) != 1:
                    raise ValueError("Could not locate the site's chapter entry point")
                html = html.replace(anchor, script + "\n  " + anchor)
        index.write_text(html)
    return added


def live_ids():
    try:
        with urlopen("https://hector-loop.github.io/" + FILENAME, timeout=30) as response:
            return bilingual_ids(records_from(response.read().decode()))
    except HTTPError as exc:
        if exc.code == 404:
            return set()
        print(f"The live site answered {exc.code}; it is checked again next hour.")
    except (OSError, ValueError) as exc:
        print(f"Could not read the live site ({type(exc).__name__}); it is checked again next hour.")
    return None


def main():
    dist = ROOT / "dist"
    archive = dist / FILENAME
    existing = bilingual_ids(records_from(archive.read_text())) if archive.exists() else set()
    audit_from = (date.fromisoformat(today()) - timedelta(days=AUDIT_DAYS)).isoformat()
    approved, queued = [], set()
    with sent_mail() as mail:
        headers = review_headers(mail)
        drafts = originals(headers)
        current = newest_reviews(drafts)
        for uid, msg in headers:
            answered = str(msg["In-Reply-To"] or "").strip()
            parent = drafts.get(answered)
            if not parent:
                continue
            original, day, _ = parent
            published = "ai-" + day in existing
            if day in queued or (published and day < audit_from):
                continue
            reply = full_message(mail, uid)
            if not explicit_approval(reply):
                print(f"{day}: a reply is not an approval, so nothing is published ({reply_shape(reply)}).")
                continue
            if published:
                print(f"{day}: approved and already published.")
                continue
            if answered not in current:
                print(f"{day}: the approval answers a review that a revised one replaced, so nothing is published.")
                continue
            review = full_message(mail, original)
            article, figures = reviewed_content(review, day)
            if "en" not in article["editions"]:
                print(f"{day}: the approved email has only the Chinese edition, so it is not published.")
                continue
            podcasts = reviewed_podcasts(review, day)
            print(f"{day}: approved; publishing both editions" + (" with their podcasts." if podcasts else "."))
            approved.append((article, figures, podcasts, str(review["X-HL-Concept"] or "").strip() or None))
            queued.add(day)
    changed = store_approved(dist, approved)
    existing |= changed
    # A successful git push with a failed deploy is retried on subsequent checks.
    live = live_ids() if existing and not changed else None
    deploy = bool(changed) or (live is not None and not existing.issubset(live))
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print("changed=" + str(bool(changed)).lower(), file=out)
        print("deploy=" + str(deploy).lower(), file=out)
    print(f"{len(changed)} approved article(s) added.")


if __name__ == "__main__":
    main()
