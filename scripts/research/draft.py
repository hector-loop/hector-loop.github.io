"""Choose a core concept and a recent preprint on it, write and illustrate a private draft, then email it."""
import json
import os
import re
import smtplib
import ssl
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import date, datetime
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from article import make_message, reviewed_content
from concepts import CONCEPTS, EXPERIENCE
from mailbox_review import (credentials, deliver_to_inbox, inbox_report, originals, review_headers,
                            review_state, sent_mail, test_history)

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
TODAY = datetime.now(ZoneInfo("Asia/Taipei")).date()
TMP = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
GUIDE = Path(__file__).with_name("writing_guide.md")
GUIDE_HEADING = "## 撰寫方向"
NETWORK_ERRORS = (OSError, TimeoutError, ValueError, ET.ParseError)
# A preprint titled with the concept may be up to half a year old; one that only mentions it, a month.
RECENCY = (("ti", 183), ("abs", 31))
# Concepts tried in turn when arXiv has no unsent preprint on the next one.
ATTEMPTS = 3


def request(url, payload=None, timeout=30):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"User-Agent": "HectorsLoop-Research/1.0 (https://hector-loop.github.io/)"}
    if data:
        headers["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=headers)
    with urlopen(req, timeout=timeout) as response:
        return response.read()


def one_line(text):
    # arXiv wraps titles and abstracts; review email values must survive an HTML round trip.
    return " ".join(str(text).split())


class Discussion(HTMLParser):
    def __init__(self):
        super().__init__()
        self.notes = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("data-target") != "PaperContent":
            return
        for comment in json.loads(attrs["data-props"]).get("comments", []):
            data = comment.get("data", {})
            latest = data.get("latest", {})
            body = latest.get("raw", "") if isinstance(latest, dict) else ""
            if not data.get("hidden") and 35 <= len(body.strip()) <= 3500:
                self.notes.append(body.strip()[:850])


def concept_order(written):
    """Concepts never written come first, in their listed order; then the one written longest ago."""
    return sorted(CONCEPTS, key=lambda concept: written.get(concept["key"], ""))


def recent_research(concept, used):
    """The newest unsent preprint on a concept: titled with it, or else mentioning it in its abstract."""
    ns = "{http://www.w3.org/2005/Atom}"
    for field, days in RECENCY:
        query = " OR ".join(f'{field}:"{term}"' for term in concept["terms"])
        params = urlencode({"search_query": query, "sortBy": "submittedDate", "sortOrder": "descending", "max_results": 30})
        try:
            atom = ET.fromstring(request("https://export.arxiv.org/api/query?" + params))
        except NETWORK_ERRORS:
            print(f"arXiv did not answer the {field} search on {concept['key']}.")
            continue
        finally:
            # arXiv asks API clients to wait three seconds between requests.
            time.sleep(3)
        for item in atom.findall(ns + "entry"):
            paper_id = re.sub(r"v\d+$", "", (item.findtext(ns + "id") or "").split("/abs/")[-1])
            url = "https://arxiv.org/abs/" + paper_id
            published = (item.findtext(ns + "published") or "")[:10]
            summary = one_line(item.findtext(ns + "summary") or "")
            if not re.fullmatch(r"\d{4}\.\d{4,5}", paper_id) or url in used or not summary:
                continue
            if 0 <= (TODAY - date.fromisoformat(published)).days <= days:
                return {"id": paper_id, "url": url, "title": one_line(item.findtext(ns + "title")),
                        "summary": summary, "date": published}
    return None


def add_discussion(paper):
    """Reader comments from Hugging Face Daily Papers, when the preprint was discussed there."""
    forum_url = "https://huggingface.co/papers/" + paper["id"]
    try:
        forum = Discussion()
        forum.feed(request(forum_url).decode())
    except (KeyError, *NETWORK_ERRORS):
        return
    if forum.notes:
        paper.update(comments=forum.notes[:3], forum_url=forum_url)


def select_source(used, written):
    for concept in concept_order(written)[:ATTEMPTS]:
        paper = recent_research(concept, used)
        if not paper:
            print(f"No recent, unsent preprint on {concept['key']}; trying the next concept.")
            continue
        paper.update(concept=concept["key"], comments=[])
        add_discussion(paper)
        last = written.get(concept["key"])
        print(f"Chose {concept['key']} ({f'last written {last}' if last else 'not written before'}), "
              f"supplemented by {paper['url']} ({paper['date']})"
              + (f" and {len(paper['comments'])} reader comments." if paper["comments"] else "."))
        return paper
    raise RuntimeError("Could not find a recent, previously unsent preprint on the next concepts")


def prepare_selection():
    with sent_mail() as mail:
        sent_today, used, written = review_state(mail, TODAY.isoformat())
        if os.environ.get("TEST") == "true":
            # Tests never count as reviews, but a new test should not repeat an earlier test's paper or concept.
            tested, concepts = test_history(review_headers(mail))
            used |= tested
            for key, day in concepts.items():
                written[key] = max(day, written.get(key, day))
    if sent_today:
        print("The owner's Sent folder already contains today's bilingual review.")
        if os.environ.get("PREVIEW") != "true":
            return
    paper = select_source(used, written)
    (TMP / "hl-research-source.json").write_text(json.dumps(paper, ensure_ascii=False))
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print("ready=true", file=out)


PARAGRAPH_FIELDS = ("opening", "concept", "example", "usage", "research")
ILLUSTRATION_FIELDS = ("idea", "mechanism", "use")
FIELD_GUIDE = """輸出欄位都是純文字：
title：有辨識度的繁中標題，點出概念本身。
opening：用一個具體情境或問題開頭，帶出為什麼需要這個概念。
concept：用白話說明概念與定義。
example：用 facts 的數字例子實際算一次。
usage：什麼情況更適合用它（或該看哪一個）、在哪些實際用途是重要指標，以及常見誤解；有 experience 時，在這段連到那段經歷。
research：最新研究或討論，作為補充。
以上五段各寫 60 到 130 字。
figure_title：本篇配圖的標題，20 字以內。
idea、mechanism、use：配圖的三段短圖說，各 12 到 32 字，依序是核心概念、運作或計算方式、適用時機。"""


def writing_guide():
    """The writing directions, from the guide the owner edits."""
    directions = GUIDE.read_text().partition(GUIDE_HEADING)[2].strip()
    if not directions:
        raise ValueError(f"{GUIDE.name} has no {GUIDE_HEADING} section")
    return directions


def generate_fields(locale, prompt, context):
    fields = ("title", *PARAGRAPH_FIELDS, "figure_title", *ILLUSTRATION_FIELDS)
    schema = {"type": "object", "properties": {k: {"type": "string"} for k in fields}, "required": fields}
    payload = {"model": MODEL, "format": schema, "stream": False,
               "options": {"temperature": 0.25, "num_ctx": 8192, "num_predict": 2400},
               "messages": [{"role": "system", "content": prompt},
                            {"role": "user", "content": json.dumps(context, ensure_ascii=False)}]}
    for _ in range(2):
        response = json.loads(request("http://127.0.0.1:11434/api/chat", payload, timeout=1000))
        text = response["message"]["content"]
        if locale == "zh-Hant":
            text = subprocess.run(["opencc", "-c", "s2twp.json"], input=text, capture_output=True,
                                  text=True, check=True).stdout
        try:
            draft = json.loads(text)
        except json.JSONDecodeError:
            continue
        if not isinstance(draft, dict) or not all(isinstance(draft.get(k), str) and draft[k].strip() for k in fields):
            continue
        draft = {k: one_line(draft[k]) for k in fields}
        body = " ".join(draft[key] for key in PARAGRAPH_FIELDS)
        if locale == "zh-Hant" and len(body) >= 200 and re.search(r"[一-鿿]", draft["title"]):
            return draft
        if locale == "en" and len(body.split()) >= 80 and all(
                re.search(r"[A-Za-z]", draft[key]) and not re.search(r"[一-鿿]", draft[key]) for key in fields):
            return draft
    raise ValueError(f"Writer returned an incomplete {locale} edition")


def write_article(paper):
    concept = next(c for c in CONCEPTS if c["key"] == paper["concept"])
    prompt = ("用台灣繁體中文替 Hector 的「與 AI 的探索」寫一篇可獨立閱讀的短文，依下列注意事項撰寫。\n\n"
              + writing_guide() + "\n\n" + FIELD_GUIDE)
    context = {"concept": concept["name"]["zh-Hant"], "questions": concept["questions"], "facts": concept["facts"],
               "experience": EXPERIENCE.get(concept["experience"], ""),
               "paper": {k: paper[k] for k in ("title", "date", "summary")}, "comments": paper["comments"]}
    zh = generate_fields("zh-Hant", prompt, context)
    translate = """Translate every field of the Traditional Chinese article into natural English.
Keep the same five paragraphs, claims, numbers, formulas, units, caveats and any mention of Hector's work; add nothing.
Use the English concept name, the paper title and the abstract to recover technical terms. Write every field in English.
Keep the figure title short. The three figure labels must fit on a diagram, ideally 5 to 12 words each.
Return plain text in every field."""
    en = generate_fields("en", translate, {"draft": zh, "concept": concept["name"]["en"],
                                           "paper_title": paper["title"], "abstract": paper["summary"]})
    article = {"date": TODAY.isoformat(), "editions": {}}
    figures = {}
    for locale, draft in (("zh-Hant", zh), ("en", en)):
        english = locale == "en"
        reference = concept["reference"]
        research = (f"Recent research: {paper['title']} (arXiv preprint, {paper['date']})" if english else
                    f"最新研究｜{paper['title']}（arXiv 預印本，{paper['date']}）")
        sources = [{"label": reference[locale], "href": reference["href"]}, {"label": research, "href": paper["url"]}]
        if paper.get("forum_url"):
            label = "Community discussion on Hugging Face Daily Papers" if english else "Hugging Face Daily Papers｜研究社群討論頁"
            sources.append({"label": label, "href": paper["forum_url"]})
        labels = [draft[k] for k in ILLUSTRATION_FIELDS]
        article["editions"][locale] = {
            "title": draft["title"], "paragraphs": [draft[k] for k in PARAGRAPH_FIELDS],
            "alt": " · ".join(labels) if english else "、".join(labels),
            "caption": "Key points of the concept, as explained in this article." if english else "依本文重點整理的概念示意圖。",
            "sources": sources,
        }
        figures[locale] = draw_figure(draft["figure_title"], labels, locale)
    return article, figures


def draw_figure(title, labels, locale):
    from PIL import Image, ImageDraw, ImageFont
    image = Image.new("RGB", (1200, 620), "#f6f6ef")
    draw = ImageDraw.Draw(image)
    path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    def font(size):
        return ImageFont.truetype(path, size, index=3)
    def lines(text, max_width, face):
        result, line = [], ""
        tokens = text.split() if locale == "en" else text
        separator = " " if locale == "en" else ""
        for token in tokens:
            candidate = line + separator + token if line else token
            if line and draw.textlength(candidate, font=face) > max_width:
                result.append(line)
                line = token
            else:
                line = candidate
        return result + [line]
    def fit(text, width, size, count):
        while size > 14:
            face = font(size)
            rows = lines(text, width, face)
            if len(rows) <= count and all(draw.textlength(row, font=face) <= width for row in rows):
                return face, rows
            size -= 2
        raise ValueError("Figure text does not fit")
    heading, rows = fit(title, 1080, 48, 2)
    draw.multiline_text((58, 26), "\n".join(rows), fill="#163c38", font=heading, spacing=1)
    headings = ("Core idea", "How it works", "When to use") if locale == "en" else ("核心概念", "運作方式", "適用時機")
    for i, (label, value) in enumerate(zip(headings, labels)):
        y = 160 + i * 145
        draw.line((60, y, 1140, y), fill="#a9bab1", width=2)
        draw.text((62, y + 27), label, fill="#23716a", font=font(28))
        face, rows = fit(value, 820, 36, 2)
        draw.multiline_text((294, y + 17), "\n".join(rows), fill="#243630", font=face, spacing=3)
    stream = BytesIO()
    image.save(stream, format="PNG", optimize=True)
    return stream.getvalue()


def write():
    paper = json.loads((TMP / "hl-research-source.json").read_text())
    from email import policy
    from email.parser import BytesParser
    article, figures = write_article(paper)
    contents = make_message(article, figures, test=os.environ.get("TEST") == "true",
                            paper=paper["url"], concept=paper["concept"]).as_bytes()
    saved, pictures = reviewed_content(BytesParser(policy=policy.default).parsebytes(contents), article["date"])
    if saved != article or pictures != figures:
        raise ValueError("Review email did not preserve both editions and both images")
    (TMP / "hl-review.eml").write_bytes(contents)
    print("Chinese and English text, sources and both illustrations verified in the review email.")


def send():
    from email import policy
    from email.parser import BytesParser
    message = BytesParser(policy=policy.default).parsebytes((TMP / "hl-review.eml").read_bytes())
    if os.environ.get("TEST") == "true":
        deliver(message, "test")
        return
    if os.environ.get("PREVIEW") == "true":
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=45) as smtp:
            smtp.login(*credentials())
            smtp.noop()
        print("Gmail SMTP verified for delivery.")
        with sent_mail() as mail:
            latest = max(originals(review_headers(mail)).values(), key=lambda original: original[1])
        print(f"Latest review email ({latest[1]}) in Gmail: {inbox_report(latest[2]['Message-ID'])}.")
        return
    with sent_mail() as mail:
        sent_today, _, _ = review_state(mail, TODAY.isoformat())
        if sent_today:
            print("Today's bilingual review was already sent.")
            return
    deliver(message, "review")


def deliver(message, kind):
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=45) as smtp:
        smtp.login(*credentials())
        smtp.send_message(message)
    print(f"Gmail accepted the {kind} message.")
    in_inbox, unread = deliver_to_inbox(message["Message-ID"])
    print(f"The {kind} email is unread in the Inbox" + ("." if in_inbox and unread else
          f" (Gmail had filed it {'in the Inbox as read' if in_inbox else 'under Sent only'}; corrected)."))


if __name__ == "__main__":
    {"select": prepare_selection, "write": write, "send": send}[sys.argv[1]]()
