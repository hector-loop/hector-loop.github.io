"""Choose a core concept and a recent preprint on it, write a three-line draft beside the concept's illustration, then email it."""
import json
import os
import re
import smtplib
import ssl
import subprocess
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from article import make_message, reviewed_content
from concepts import CONCEPTS, EXPERIENCE, PAST_TOPICS
from mailbox_review import (credentials, deliver_to_inbox, inbox_report, originals, review_headers,
                            review_state, sent_mail, test_history)

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
TODAY = datetime.now(ZoneInfo("Asia/Taipei")).date()
TMP = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
GUIDE = Path(__file__).with_name("writing_guide.md")
GUIDE_HEADING = "## 撰寫方向"
ILLUSTRATIONS = Path(__file__).with_name("illustrations")
NETWORK_ERRORS = (OSError, TimeoutError, ValueError, ET.ParseError)
# A preprint titled with the concept may be up to half a year old; one that only mentions it, a month.
RECENCY = (("ti", 183), ("abs", 31))
# Concepts tried in turn when arXiv has no unsent preprint on the next one.
ATTEMPTS = 5
# A concept waits this many days after a related one was written.
WEEK = 7
# The article is at most three lines on a desktop page: Chinese counted in full-width characters
# (half for Latin letters, digits and spaces), English in characters.
TEXT_LIMITS = {"zh-Hant": 100, "en": 250}
TITLE_LIMITS = {"zh-Hant": 22, "en": 70}
WRITER_ATTEMPTS = 4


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


def topics(concept):
    """A concept is related to itself and to every concept that shares one of its topics."""
    return {concept["key"], *concept["topics"]}


def last_related(written):
    """The day each topic was last written, from the concepts' last reviews and the reviews before concepts were recorded."""
    days = {}
    for concept in CONCEPTS:
        day = written.get(concept["key"])
        for topic in topics(concept) if day else ():
            days[topic] = max(day, days.get(topic, day))
    for day, past in PAST_TOPICS.items():
        for topic in past:
            days[topic] = max(day, days.get(topic, day))
    return days


def concept_order(written):
    """Concepts unrelated to anything written in the past week come first: those never written, in
    their listed order, then the one written longest ago. Concepts related to a recent article follow,
    the one whose related article is oldest first."""
    days = last_related(written)
    recent = (TODAY - timedelta(days=WEEK - 1)).isoformat()

    def order(concept):
        related = max((days.get(topic, "") for topic in topics(concept)), default="")
        return (True, related) if related >= recent else (False, written.get(concept["key"], ""))
    return sorted(CONCEPTS, key=order)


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


FIELDS = ("title", "text")
FIELD_GUIDE = """輸出 JSON，兩個欄位都是純文字：
title：12 到 20 字的繁中標題，生動、有畫面，讓人想點開；點出概念本身，可以用提問或比喻。
text：一段 60 到 100 字的短文，網頁上最多三行。先用一句具體、有畫面的情境或提問開場，再用白話說清楚這個概念，最後用 facts 裡的一個數字例子收尾。"""
TRANSLATION_GUIDE = """Translate the Traditional Chinese title and text into natural, lively English for the same readers.
Keep the same claims, numbers, formulas and any mention of Hector's work; add nothing.
The text must stay short, at most 250 characters, so that it fits in three lines on the page: tighten the wording rather than drop the number example.
Use the English concept name to get the technical terms right. Return plain text in both fields."""
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
HAN = re.compile(r"[一-鿿]")


def writing_guide():
    """The writing directions, from the guide the owner edits."""
    directions = GUIDE.read_text().partition(GUIDE_HEADING)[2].strip()
    if not directions:
        raise ValueError(f"{GUIDE.name} has no {GUIDE_HEADING} section")
    return directions


def width(text):
    """Width in full-width characters, as the text takes up a line: Latin letters, digits and spaces are half."""
    return sum(1 if unicodedata.east_asian_width(character) in "WF" else 0.5 for character in text)


def numbers(text):
    return {number.rstrip(",").replace(",", "") for number in NUMBER.findall(text)}


def problem_zh(draft, allowed, experience):
    """Why a Chinese draft cannot be used, for the writer to fix, or None."""
    title, text = draft["title"], draft["text"]
    if not HAN.search(title) or not HAN.search(text):
        return "title 與 text 都要用台灣繁體中文寫。"
    if width(title) > TITLE_LIMITS["zh-Hant"]:
        return f"title 太長，請縮短到 {TITLE_LIMITS['zh-Hant']} 字以內。"
    if not 40 <= width(text) <= TEXT_LIMITS["zh-Hant"]:
        return (f"text 目前約 {round(width(text))} 字，請改寫成 60 到 {TEXT_LIMITS['zh-Hant']} 字："
                "一句情境開場、白話說明概念、一個 facts 裡的數字例子。")
    invented = sorted(numbers(title + " " + text) - allowed)
    if invented:
        return f"數字 {'、'.join(invented)} 不在 facts 裡。只能用 facts 裡有的數字，請改寫。"
    if not experience and "Hector" in title + text:
        return "experience 是空字串，全文不要提到 Hector，請改寫。"
    return None


def problem_en(draft, allowed):
    """Why an English draft cannot be used, for the translator to fix, or None."""
    title, text = draft["title"], draft["text"]
    if HAN.search(title + text) or not re.search(r"[A-Za-z]", title) or not re.search(r"[A-Za-z]", text):
        return "Write both fields in English only."
    if len(title) > TITLE_LIMITS["en"]:
        return f"The title is too long: keep it under {TITLE_LIMITS['en']} characters."
    if len(text) > TEXT_LIMITS["en"]:
        return f"The text is {len(text)} characters: shorten it to at most {TEXT_LIMITS['en']} and keep the number example."
    invented = sorted(numbers(title + " " + text) - allowed)
    if invented:
        return f"{', '.join(invented)} is not in the Chinese text: keep its numbers exactly and add none."
    return None


def generate_fields(locale, prompt, context, problem):
    """Ask the writer for a title and text; while problem() finds one, show it the problem and ask again."""
    schema = {"type": "object", "properties": {k: {"type": "string"} for k in FIELDS}, "required": list(FIELDS)}
    messages = [{"role": "system", "content": prompt},
                {"role": "user", "content": json.dumps(context, ensure_ascii=False)}]
    for attempt in range(WRITER_ATTEMPTS):
        payload = {"model": MODEL, "format": schema, "stream": False, "messages": messages,
                   "options": {"temperature": 0.3 + 0.1 * attempt, "num_ctx": 8192, "num_predict": 800}}
        response = json.loads(request("http://127.0.0.1:11434/api/chat", payload, timeout=1000))
        text = response["message"]["content"]
        if locale == "zh-Hant":
            text = subprocess.run(["opencc", "-c", "s2twp.json"], input=text, capture_output=True,
                                  text=True, check=True).stdout
        try:
            draft = json.loads(text)
        except json.JSONDecodeError:
            draft = None
        if isinstance(draft, dict) and all(isinstance(draft.get(k), str) and draft[k].strip() for k in FIELDS):
            draft = {k: one_line(draft[k]) for k in FIELDS}
            issue = problem(draft)
        else:
            issue = "Return JSON with a title and a text field." if locale == "en" else "請只回傳 JSON，包含 title 與 text 兩個欄位。"
        if not issue:
            return draft
        print(f"The writer revised the {locale} draft (attempt {attempt + 1} did not pass the checks).")
        messages += [{"role": "assistant", "content": text}, {"role": "user", "content": issue}]
    raise ValueError(f"Writer could not write a usable {locale} edition")


def illustration(key, locale):
    """The concept's illustration, drawn in illustrations/src and rendered for each language."""
    return (ILLUSTRATIONS / f"{key}.{locale}.png").read_bytes()


def write_article(paper):
    concept = next(c for c in CONCEPTS if c["key"] == paper["concept"])
    experience = EXPERIENCE.get(concept["experience"], "")
    prompt = ("用台灣繁體中文替 Hector 的「與 AI 的探索」寫一篇可獨立閱讀的極短文，依下列注意事項撰寫。\n\n"
              + writing_guide() + "\n\n" + FIELD_GUIDE)
    context = {"concept": concept["name"]["zh-Hant"], "questions": concept["questions"], "facts": concept["facts"],
               "experience": experience}
    allowed = numbers(" ".join([*concept["facts"], *concept["name"].values(), *concept["questions"], experience]))
    zh = generate_fields("zh-Hant", prompt, context, lambda draft: problem_zh(draft, allowed, experience))
    en = generate_fields("en", TRANSLATION_GUIDE, {"draft": zh, "concept": concept["name"]["en"]},
                         lambda draft: problem_en(draft, allowed | numbers(zh["title"] + " " + zh["text"])))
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
        picture = concept["illustration"][locale]
        article["editions"][locale] = {
            "title": draft["title"], "paragraphs": [draft["text"]],
            "alt": picture["alt"], "caption": picture["caption"], "sources": sources,
        }
        figures[locale] = illustration(concept["key"], locale)
    return article, figures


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
