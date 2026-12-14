"""Send a corrected review email for a day whose draft needs an edit, so the owner approves the corrected text.

Each file in revisions/ is named after the day it corrects. Every change finds the one Chinese paragraph that
contains its Chinese text, checks that the English paragraph in the same place contains its English text, and
replaces both with the new paragraphs. Each revision file is sent once, while its day is not yet published, with
podcasts made again from the corrected text (or a note that NotebookLM made none).
"""
import hashlib
import json
from email import policy
from email.parser import BytesParser
from pathlib import Path

from article import LOCALES, make_message, reviewed_content, reviewed_podcasts
from draft import deliver
from mailbox_review import full_message, originals, review_headers, sent_mail
from podcast import make_podcasts
from publish import FILENAME, ROOT, bilingual_ids, records_from

REVISIONS = Path(__file__).with_name("revisions")


def revised(article, changes):
    """The article with each change applied to the same paragraph of both editions."""
    article = json.loads(json.dumps(article))
    zh, en = (article["editions"][locale]["paragraphs"] for locale in LOCALES)
    if len(zh) != len(en):
        raise ValueError("The two editions do not have the same paragraphs")
    for change in changes:
        found = [index for index, paragraph in enumerate(zh) if change["find"]["zh-Hant"] in paragraph]
        if len(found) != 1:
            raise ValueError(f"The Chinese text to replace is in {len(found)} paragraphs, not one")
        index, = found
        if change["find"]["en"] not in en[index]:
            raise ValueError(f"The English paragraph {index + 1} does not match the Chinese one being replaced")
        zh[index], en[index] = change["text"]["zh-Hant"].strip(), change["text"]["en"].strip()
        # Only positions go to the public run log, never the words of an unpublished draft.
        print(f"Paragraph {index + 1} replaced in both editions.")
    return article


def pending(published):
    """(revision, its identifier) for each revision file whose day is not yet published."""
    found = []
    for path in sorted(REVISIONS.glob("*.json")):
        revision = json.loads(path.read_text())
        if path.stem != revision["date"]:
            raise ValueError(f"{path.name} must be named after the day it revises")
        if "ai-" + revision["date"] in published:
            print(f"{revision['date']}: already published, so its revision is not sent.")
            continue
        found.append((revision, hashlib.sha256(path.read_bytes()).hexdigest()[:16]))
    return found


def main():
    archive = ROOT / "dist" / FILENAME
    waiting = pending(bilingual_ids(records_from(archive.read_text())) if archive.exists() else set())
    if not waiting:
        print("No revision is waiting to be sent.")
        return
    corrected = []
    with sent_mail() as mail:
        headers = review_headers(mail)
        sent = {str(msg["X-HL-Revision"] or "").strip() for _, msg in headers}
        drafts = originals(headers)
        for revision, identifier in waiting:
            day = revision["date"]
            if identifier in sent:
                print(f"{day}: this revision was already sent for review.")
                continue
            # Revise the writer's own draft, so a revision never builds on an earlier revision.
            written = [(int(uid), uid, msg) for uid, found, msg in drafts.values() if found == day and not msg["X-HL-Revision"]]
            if not written:
                raise ValueError(f"{day}: there is no review email to revise")
            _, uid, base = max(written)
            article, figures = reviewed_content(full_message(mail, uid), day)
            corrected.append((revised(article, revision["changes"]), figures, base, identifier))
    # NotebookLM takes minutes, so the podcasts are made after the mailbox is closed.
    for article, figures, base, identifier in corrected:
        day = article["date"]
        audio = make_podcasts(article)
        message = make_message(article, figures, paper=str(base["X-HL-Paper"] or "").strip() or None,
                               concept=str(base["X-HL-Concept"] or "").strip() or None, revision=identifier,
                               audio=audio, audio_missing=not audio)
        parsed = BytesParser(policy=policy.default).parsebytes(message.as_bytes())
        if (reviewed_content(parsed, day) != (article, figures)
                or reviewed_podcasts(parsed, day) != {locale: data for locale, (data, _) in (audio or {}).items()}):
            raise ValueError("The revised review email did not preserve both editions, both images and the podcasts")
        deliver(message, f"revised {day} review")


if __name__ == "__main__":
    main()
