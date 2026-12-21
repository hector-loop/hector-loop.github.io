"""Choose a core concept and a recent preprint or classic computer vision paper on it, write a short draft (a three-line opening, then two paragraphs) with the concept's illustration, then email it."""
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
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from article import make_message, reviewed_content, reviewed_podcasts
from concepts import CONCEPTS, EXPERIENCE
from mailbox_review import (credentials, deliver_to_inbox, inbox_report, originals, review_headers,
                            review_state, sent_mail, test_history)
from podcast import ARTICLE, saved

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


def review_day(choice):
    """The day a run drafts for: today in Taipei, or yesterday when a missed review is sent late."""
    today = datetime.now(ZoneInfo("Asia/Taipei")).date()
    if choice in ("", "today"):
        return today
    if choice == "yesterday":
        return today - timedelta(days=1)
    raise ValueError(f"REVIEW_DAY must be today or yesterday, not {choice!r}")


# A late review is dated, chosen and checked as yesterday's, so it neither repeats a sent review nor takes today's.
TODAY = review_day(os.environ.get("REVIEW_DAY", ""))
TMP = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
GUIDE = Path(__file__).with_name("writing_guide.md")
GUIDE_HEADING = "## 撰寫方向"
ILLUSTRATIONS = Path(__file__).with_name("illustrations")
NETWORK_ERRORS = (OSError, TimeoutError, ValueError, ET.ParseError)
# A preprint titled with the concept may be up to half a year old; one that only mentions it, a month.
RECENCY = (("ti", 183), ("abs", 31))
# Classic computer vision papers, which take turns with recent preprints as further reading.
CLASSICS = {paper["href"] for concept in CONCEPTS for paper in concept.get("classics", ())}
# Concepts tried in turn when arXiv has no unsent preprint on the next one.
ATTEMPTS = 5
# A concept waits this many days after one in its category, or one related to it, was written.
WEEK = 7
# Each concept is written once: the review email says how many are left once they are this few.
FEW_LEFT = 7
# The page shows the illustration and the opening paragraph, at most three lines on a desktop page;
# "Read more" opens the other two. Lengths: (shortest, longest) of each field, Chinese counted in
# full-width characters (half for Latin letters, digits and spaces), English in characters.
PARAGRAPHS = ("hook", "explanation", "example")
LENGTHS = {"zh-Hant": {"title": (4, 22), "hook": (40, 100), "explanation": (50, 130), "example": (50, 130)},
           "en": {"title": (10, 70), "hook": (80, 250), "explanation": (120, 330), "example": (120, 330)}}
WRITER_ATTEMPTS = 4
# Concepts one run may try: when the writer cannot write one, the next concept takes its turn, and the
# one it could not write stays unwritten, to come up again on a later day.
WRITTEN_CONCEPTS = 3


class WriterFailed(ValueError):
    """The writer could not write an edition that passes the checks."""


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


def category(concept):
    """A concept's category: the writer takes turns among the categories. Its tags do not count."""
    return {concept["category"]}


def last_written(written, names):
    """The day each name was last written, from the concepts' last reviews; names(concept) is its topics or its category."""
    days = {}
    for concept in CONCEPTS:
        day = written.get(concept["key"])
        for name in names(concept) if day else ():
            days[name] = max(day, days.get(name, day))
    return days


def unwritten(written):
    """The concepts no review has written, in their listed order: each concept is written once."""
    return [concept for concept in CONCEPTS if concept["key"] not in written]


def concept_order(written, tested=None):
    """The unwritten concepts, best first. Those whose category was written in the past week come last,
    and before them those that share a topic with a concept written in the past week. Otherwise the
    category written longest ago, or never, comes first, and within it the concepts in their listed order.
    tested: for a test email, the day each concept was last tested; those come after the untested
    ones, and their categories and topics count as written."""
    tested = tested or {}
    history = dict(written)
    for key, day in tested.items():
        history[key] = max(day, history.get(key, day))
    categories, related = last_written(history, category), last_written(history, topics)
    recent = (TODAY - timedelta(days=WEEK - 1)).isoformat()

    def order(concept):
        filed = categories.get(concept["category"], "")
        topic = max((related.get(name, "") for name in topics(concept)), default="")
        return filed >= recent, topic >= recent, tested.get(concept["key"], ""), filed
    return sorted(unwritten(written), key=order)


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
                return {"kind": "recent", "id": paper_id, "url": url, "title": one_line(item.findtext(ns + "title")),
                        "summary": summary, "date": published}
    return None


def classic_paper(concept, used):
    """The concept's first classic computer vision paper that no review has cited."""
    for classic in concept.get("classics", ()):
        if classic["href"] not in used:
            paper = {"kind": "classic", "url": classic["href"], "title": classic["title"], "by": classic["by"],
                     "venue": classic["venue"]}
            arxiv = re.fullmatch(r"https://arxiv\.org/abs/(\d{4}\.\d{4,5})", classic["href"])
            if arxiv:
                paper["id"] = arxiv[1]
            return paper
    return None


def add_discussion(paper):
    """Reader comments from Hugging Face Daily Papers, when the arXiv paper was discussed there."""
    if "id" not in paper:
        return
    forum_url = "https://huggingface.co/papers/" + paper["id"]
    try:
        forum = Discussion()
        forum.feed(request(forum_url).decode())
    except (KeyError, *NETWORK_ERRORS):
        return
    if forum.notes:
        paper.update(comments=forum.notes[:3], forum_url=forum_url)


def select_source(used, written, skip=(), tested=None):
    """The next concept, other than those in skip, with a paper no review has cited. Recent preprints and
    classic computer vision papers take turns: the kind cited less often so far is tried first, and the
    other when the concept has none of that kind left."""
    finders = (classic_paper, recent_research) if len(used & CLASSICS) < len(used - CLASSICS) else (recent_research, classic_paper)
    if not unwritten(written):
        raise RuntimeError("Every concept in concepts.py has been written: add new concepts to write more articles")
    for concept in [c for c in concept_order(written, tested) if c["key"] not in skip][:ATTEMPTS]:
        paper = next(filter(None, (find(concept, used) for find in finders)), None)
        if not paper:
            print(f"No recent preprint or classic paper on {concept['key']} is unsent; trying the next concept.")
            continue
        paper.update(concept=concept["key"], comments=[])
        add_discussion(paper)
        last = (tested or {}).get(concept["key"])
        tags = f", tagged {', '.join(concept['tags'])}" if concept["tags"] else ""
        print(f"Chose {concept['key']} (filed under {concept['category']}{tags}{f', last tested {last}' if last else ''}), "
              f"supplemented by {paper['url']} ({paper['date'] if paper['kind'] == 'recent' else 'classic, ' + paper['venue']})"
              + (f" and {len(paper['comments'])} reader comments." if paper["comments"] else "."))
        return paper
    raise RuntimeError("Could not find an unsent recent preprint or classic paper on the next concepts")


def prepare_selection():
    if os.environ.get("REVIEW_DAY") == "yesterday":
        print(f"Drafting the late review of {TODAY}.")
    tested = {}
    with sent_mail() as mail:
        sent_today, used, written = review_state(mail, TODAY.isoformat())
        if os.environ.get("TEST") == "true":
            # Tests never count as reviews, but a new test should not repeat an earlier test's paper or concept.
            papers, tested = test_history(review_headers(mail))
            used |= papers
    if sent_today:
        print("The owner's Sent folder already contains today's bilingual review.")
        if os.environ.get("PREVIEW") != "true":
            return
    left = len(unwritten(written))
    print(f"{left} concept(s) in concepts.py have not been written.")
    paper = select_source(used, written, tested=tested)
    # The write step has no mail access, so it gets what it needs to choose the next concept itself.
    selection = {"paper": paper, "used": sorted(used), "written": written, "tested": tested}
    (TMP / "hl-research-source.json").write_text(json.dumps(selection, ensure_ascii=False))
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print("ready=true", file=out)


FIELDS = ("title", *PARAGRAPHS)
FIELD_GUIDE = """輸出 JSON，四個欄位都是純文字：
title：12 到 20 字的繁中標題，生動、有畫面，讓人想點開；點出概念本身，可以用提問或比喻。
hook：第一段，60 到 100 字。網頁上預設只顯示插圖和這一段（最多三行），讀者按「閱讀更多」才看到後兩段。用一句具體、有畫面的情境或提問開場，點出這個概念要解決的問題，讓人想讀下去。
explanation：第二段，80 到 120 字。用白話說清楚這個概念是什麼、怎麼運作，回答 questions 中最關鍵的一題。
example：第三段，80 到 120 字。用 facts 裡的一個數字例子把概念實際算一次或比一次，再用一句話說什麼時候特別要注意它。"""
TRANSLATION_GUIDE = """Translate the Traditional Chinese title and its three paragraphs (hook, explanation, example) into natural, lively English for the same readers.
Keep the same claims, numbers, formulas and any mention of Hector's work; add nothing.
The page shows only the hook, in at most three lines, until the reader opens the rest: keep the hook at most 250 characters, and the explanation and the example at most 330 characters each. Tighten the wording rather than drop the number example.
Use the English concept name to get the technical terms right. Return plain text in all four fields."""
PURPOSE = {"hook": "一句有畫面的情境或提問開場，點出概念要解決的問題",
           "explanation": "用白話說清楚概念是什麼、怎麼運作",
           "example": "用 facts 裡的一個數字例子算一次，再說什麼時候要注意"}
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
PERCENT = re.compile(r" ?(?:[%％]|per ?cent\b)", re.IGNORECASE)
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
    """Each number in text, with the values it can stand for: a percentage stands for its fraction too,
    so 56.7% and 0.567 are the same number."""
    found = {}
    for match in NUMBER.finditer(text):
        number = match.group().rstrip(",").replace(",", "")
        value = Decimal(number)
        found.setdefault(number, set()).update({value, value / 100} if PERCENT.match(text, match.end()) else {value})
    return found


def values(text):
    """Every value the numbers in text can stand for."""
    return set().union(*numbers(text).values())


def invented(text, allowed):
    """The numbers in text that stand for none of the allowed values."""
    return sorted(number for number, stands_for in numbers(text).items() if not stands_for & allowed)


def shorter(field, length, longest):
    """What the translator is told when a field is too long: by how much, and a target with room to spare."""
    target = 10 * round(longest * 0.9 / 10)
    return (f"The {field} is {length} characters, {length - longest} over the limit of {longest}: shorten it to about {target} "
            f"characters by cutting at least {length - target}, and keep every claim and number. Change only the {field}.")


def problem_zh(draft, allowed, experience):
    """Why a Chinese draft cannot be used, for the writer to fix, or None."""
    text = " ".join(draft[k] for k in FIELDS)
    if not all(HAN.search(draft[k]) for k in FIELDS):
        return "四個欄位都要用台灣繁體中文寫。"
    lengths = LENGTHS["zh-Hant"]
    if width(draft["title"]) > lengths["title"][1]:
        return f"title 太長，請縮短到 {lengths['title'][1]} 字以內。"
    for field in PARAGRAPHS:
        shortest, longest = lengths[field]
        if not shortest <= width(draft[field]) <= longest:
            target = "60" if field == "hook" else "80"
            return f"{field} 目前約 {round(width(draft[field]))} 字，請改寫成 {target} 到 {longest} 字：{PURPOSE[field]}。"
    new = invented(text, allowed)
    if new:
        return f"數字 {'、'.join(new)} 不在 facts 裡。只能用 facts 裡有的數字，請改寫。"
    if not experience and "Hector" in text:
        return "experience 是空字串，全文不要提到 Hector，請改寫。"
    return None


def problem_en(draft, allowed):
    """Why an English draft cannot be used, for the translator to fix, or None."""
    text = " ".join(draft[k] for k in FIELDS)
    if HAN.search(text) or not all(re.search(r"[A-Za-z]", draft[k]) for k in FIELDS):
        return "Write all four fields in English only."
    lengths = LENGTHS["en"]
    if len(draft["title"]) > lengths["title"][1]:
        return f"The title is too long: keep it under {lengths['title'][1]} characters."
    for field in PARAGRAPHS:
        shortest, longest = lengths[field]
        if len(draft[field]) > longest:
            return shorter(field, len(draft[field]), longest)
        if len(draft[field]) < shortest:
            return f"The {field} is only {len(draft[field])} characters: translate the whole Chinese paragraph, at least {shortest} characters."
    new = invented(text, allowed)
    if new:
        return f"{', '.join(new)} is not in the Chinese text: keep its numbers exactly and add none."
    return None


def generate_fields(locale, prompt, context, problem):
    """Ask the writer for a title and text; while problem() finds one, show it the problem and ask again."""
    schema = {"type": "object", "properties": {k: {"type": "string"} for k in FIELDS}, "required": list(FIELDS)}
    messages = [{"role": "system", "content": prompt},
                {"role": "user", "content": json.dumps(context, ensure_ascii=False)}]
    for attempt in range(WRITER_ATTEMPTS):
        payload = {"model": MODEL, "format": schema, "stream": False, "messages": messages,
                   "options": {"temperature": 0.3 + 0.1 * attempt, "num_ctx": 8192, "num_predict": 1400}}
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
            issue = ("Return JSON with title, hook, explanation and example fields." if locale == "en"
                     else "請只回傳 JSON，包含 title、hook、explanation、example 四個欄位。")
        if not issue:
            return draft
        print(f"The writer revised the {locale} draft (attempt {attempt + 1} did not pass the checks: {issue})")
        messages += [{"role": "assistant", "content": text}, {"role": "user", "content": issue}]
    raise WriterFailed(f"Writer could not write a usable {locale} edition")


def research_label(paper, locale):
    """How further reading names the paper: a recent preprint with its date, a classic with its authors and venue."""
    english = locale == "en"
    if paper.get("kind") == "classic":
        by = paper["by"] if english else paper["by"].replace(" et al.", " 等人").replace(" and ", " 與 ")
        return (f"Classic computer vision paper: {paper['title']} ({by}, {paper['venue']})" if english else
                f"經典電腦視覺論文｜{paper['title']}（{by}，{paper['venue']}）")
    return (f"Recent research: {paper['title']} (arXiv preprint, {paper['date']})" if english else
            f"最新研究｜{paper['title']}（arXiv 預印本，{paper['date']}）")


def illustration(key, locale):
    """The concept's illustration, drawn in illustrations/src and rendered for each language."""
    return (ILLUSTRATIONS / f"{key}.{locale}.png").read_bytes()


def write_article(paper):
    concept = next(c for c in CONCEPTS if c["key"] == paper["concept"])
    experience = EXPERIENCE.get(concept["experience"], "")
    prompt = ("用台灣繁體中文替 Hector 的「與 AI 的探索」寫一篇可獨立閱讀的短文，依下列注意事項撰寫。\n\n"
              + writing_guide() + "\n\n" + FIELD_GUIDE)
    context = {"concept": concept["name"]["zh-Hant"], "questions": concept["questions"], "facts": concept["facts"],
               "experience": experience}
    allowed = values(" ".join([*concept["facts"], *concept["name"].values(), *concept["questions"], experience]))
    zh = generate_fields("zh-Hant", prompt, context, lambda draft: problem_zh(draft, allowed, experience))
    en = generate_fields("en", TRANSLATION_GUIDE, {"draft": zh, "concept": concept["name"]["en"]},
                         lambda draft: problem_en(draft, allowed | values(" ".join(zh.values()))))
    article = {"date": TODAY.isoformat(), "editions": {}}
    figures = {}
    for locale, draft in (("zh-Hant", zh), ("en", en)):
        english = locale == "en"
        reference = concept["reference"]
        sources = [{"label": reference[locale], "href": reference["href"]},
                   {"label": research_label(paper, locale), "href": paper["url"]}]
        if paper.get("forum_url"):
            label = "Community discussion on Hugging Face Daily Papers" if english else "Hugging Face Daily Papers｜研究社群討論頁"
            sources.append({"label": label, "href": paper["forum_url"]})
        picture = concept["illustration"][locale]
        article["editions"][locale] = {
            "title": draft["title"], "paragraphs": [draft[k] for k in PARAGRAPHS],
            "alt": picture["alt"], "caption": picture["caption"], "sources": sources,
        }
        figures[locale] = illustration(concept["key"], locale)
    return article, figures


def write():
    selection = json.loads((TMP / "hl-research-source.json").read_text())
    paper, failed = selection["paper"], []
    from email import policy
    from email.parser import BytesParser
    while True:
        try:
            article, figures = write_article(paper)
            break
        except WriterFailed as error:
            failed.append(paper["concept"])
            if len(failed) == WRITTEN_CONCEPTS:
                raise
            print(f"{error} on {paper['concept']}; it stays unwritten, and the next concept takes its turn.")
            paper = select_source(set(selection["used"]), selection["written"], skip=failed, tested=selection.get("tested"))
    contents = make_message(article, figures, test=os.environ.get("TEST") == "true", paper=paper["url"],
                            concept=paper["concept"], left=concepts_left(selection)).as_bytes()
    saved, pictures = reviewed_content(BytesParser(policy=policy.default).parsebytes(contents), article["date"])
    if saved != article or pictures != figures:
        raise ValueError("Review email did not preserve both editions and both images")
    (TMP / "hl-review.eml").write_bytes(contents)
    # podcast.py make reads the article from here.
    ARTICLE.write_text(json.dumps(article, ensure_ascii=False))
    print("Chinese and English text, sources and both illustrations verified in the review email.")


def concepts_left(selection):
    """How many concepts are left after this article, for the review email to say once they are few, or None."""
    left = len(unwritten(selection["written"])) - 1 if selection else None
    return left if left is not None and left <= FEW_LEFT else None


def with_podcasts(message):
    """The review email again, with both podcasts that podcast.py made attached, or a note that there are none."""
    from email import policy
    from email.parser import BytesParser
    day = json.loads(ARTICLE.read_text())["date"]
    article, figures = reviewed_content(message, day)
    audio = saved()
    source = TMP / "hl-research-source.json"
    selection = json.loads(source.read_text()) if source.exists() else None
    rebuilt = make_message(article, figures, test=os.environ.get("TEST") == "true", paper=str(message["X-HL-Paper"]).strip(),
                           concept=str(message["X-HL-Concept"] or "").strip() or None, left=concepts_left(selection),
                           audio=audio, audio_missing=not audio)
    parsed = BytesParser(policy=policy.default).parsebytes(rebuilt.as_bytes())
    if (reviewed_content(parsed, day) != (article, figures)
            or reviewed_podcasts(parsed, day) != {locale: data for locale, (data, _) in (audio or {}).items()}):
        raise ValueError("Review email did not preserve both editions, both images and the podcasts")
    print("Both podcasts are attached to the review email." if audio else "The review email says it has no podcasts.")
    return parsed


def send():
    from email import policy
    from email.parser import BytesParser
    message = BytesParser(policy=policy.default).parsebytes((TMP / "hl-review.eml").read_bytes())
    if os.environ.get("PODCASTS") == "true":
        message = with_podcasts(message)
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
