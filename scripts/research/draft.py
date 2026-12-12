"""Select a recent paper, write and illustrate a private draft, then email it."""
import json
import os
import re
import smtplib
import ssl
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from html import unescape
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from article import make_message, reviewed_content
from mailbox_review import (credentials, deliver_to_inbox, inbox_report, originals, review_headers,
                            review_state, sent_mail, test_history)

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
TODAY = datetime.now(ZoneInfo("Asia/Taipei")).date()
TMP = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
# Anchors are drawn from the published education, work and personal-life chapters. Each has the
# search terms that find papers on it, and the words by which an emailed article shows it was about it.
TOPICS = [
    ("計算物理、量子化學與 Q-Chem 的密度泛函研究", ["density functional", "quantum chemistry", "electronic structure", "molecular simulation"],
     ["Q-Chem", "密度泛函", "量子化學"]),
    ("SimplyLive 的運動轉播慢動作與冰球影像判讀", ["frame interpolation", "temporal reasoning", "sports video", "motion understanding", "video understanding"],
     ["SimplyLive", "冰球", "hockey", "慢動作", "slow motion", "slow-motion"]),
    ("誠品的視覺語言模型與跨鏡頭行人重識別", ["person re-identification", "vision-language", "multimodal perception", "visual grounding"],
     ["誠品", "Eslite", "行人重識別", "re-identification"]),
    ("工研院的文字辨識與回收物件偵測", ["optical character recognition", "scene text", "industrial inspection", "object detection"],
     ["工研院", "ITRI", "文字辨識", "回收物"]),
    ("成大機械工程、遊戲物理模擬與服裝網格運算", ["physical simulation", "cloth simulation", "3d reconstruction", "rigid body", "deformable"],
     ["成大", "NCKU", "物理模擬", "服裝網格", "cloth simulation"]),
    ("數學讀書會與計算物理的解題經驗", ["mathematical reasoning", "theorem proving", "scientific reasoning", "scientific discovery"],
     ["數學讀書會", "math study group"]),
]
NETWORK_ERRORS = (OSError, TimeoutError, ValueError, ET.ParseError)


def request(url, payload=None, timeout=30):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"User-Agent": "HectorsLoop-Research/1.0 (https://hector-loop.github.io/)"}
    if data:
        headers["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=headers)
    with urlopen(req, timeout=timeout) as response:
        return response.read()


def text_only(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def one_line(text):
    # arXiv wraps titles and abstracts; review email values must survive an HTML round trip.
    return " ".join(str(text).split())


def recent_papers(topics):
    pool = {}
    # arXiv searches also find specialist subjects that rarely appear on Daily Papers.
    query = " OR ".join(f'ti:"{term}"' for term in topics[0][1])
    params = urlencode({"search_query": query, "sortBy": "submittedDate", "sortOrder": "descending", "max_results": 18})
    try:
        atom = ET.fromstring(request("https://export.arxiv.org/api/query?" + params))
        ns = "{http://www.w3.org/2005/Atom}"
        for item in atom.findall(ns + "entry"):
            paper_id = re.sub(r"v\d+$", "", item.findtext(ns + "id").split("/abs/")[-1])
            pool[paper_id] = {"id": paper_id, "title": one_line(item.findtext(ns + "title")),
                              "summary": one_line(item.findtext(ns + "summary")),
                              "date": item.findtext(ns + "published")[:10]}
    except NETWORK_ERRORS:
        print("The specialist feed is unavailable; checking the community index.")
    for offset in range(6):
        day = TODAY - timedelta(days=offset)
        try:
            rows = json.loads(request("https://huggingface.co/api/daily_papers?" + urlencode({"date": day.isoformat(), "limit": 100})))
            for row in rows:
                paper = row["paper"]
                key = paper["id"]
                pool[key] = {"id": key, "title": one_line(paper["title"]), "summary": one_line(paper["summary"]),
                             "date": paper["publishedAt"][:10], "community": True}
        except (KeyError, *NETWORK_ERRORS):
            continue
    return pool.values()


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


RECENT_DAYS = 7
# Words too common in abstracts to tell two research subjects apart.
COMMON = set("""about across also among approach approaches based benchmark benchmarks between both data dataset
datasets demonstrate demonstrates different each evaluate evaluation existing experiments first framework from have
however including into large learning method methods model models more novel only other over paper performance
problem propose proposed results show shows significantly such task tasks than that their these this through
training under using various well when where which while with within without work""".split())


def matched_topics(text):
    text = text.lower()
    return {index: hits for index, (_, terms, _) in enumerate(TOPICS) if (hits := sum(term in text for term in terms))}


def written_about(about):
    """Topics an emailed article was written for: its recorded topic, or the words of its text."""
    about = about.lower()
    return {index for index, (anchor, _, markers) in enumerate(TOPICS)
            if anchor.lower() == about.strip() or any(marker.lower() in about for marker in markers)}


def keywords(text):
    return {word for word in re.findall(r"[a-z][a-z0-9-]{3,}", text.lower()) if word not in COMMON}


def overlap(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def past_week(recent):
    """When each topic was last covered, and the words of each paper emailed for review in the past week."""
    covered, words, ids = {}, [], {}
    for url, (day, about) in recent.items():
        for index in written_about(about):
            covered[index] = max(day, covered.get(index, day))
        match = re.fullmatch(r"https://arxiv\.org/abs/(\d{4}\.\d{4,5})(?:v\d+)?", url)
        if match:
            ids[match[1]] = day
    if not ids:
        return covered, words
    try:
        params = urlencode({"id_list": ",".join(ids), "max_results": len(ids)})
        atom = ET.fromstring(request("https://export.arxiv.org/api/query?" + params))
    except NETWORK_ERRORS:
        print("Could not read the past week's papers; choosing by the daily topic rotation.")
        return covered, words
    ns = "{http://www.w3.org/2005/Atom}"
    for item in atom.findall(ns + "entry"):
        day = ids.get(re.sub(r"v\d+$", "", (item.findtext(ns + "id") or "").split("/abs/")[-1]))
        if not day:
            continue
        text = one_line(item.findtext(ns + "title")) + " " + one_line(item.findtext(ns + "summary"))
        for index in matched_topics(text):
            covered[index] = max(day, covered.get(index, day))
        words.append(keywords(text))
    return covered, words


def select_source(used, recent):
    covered, past_words = past_week(recent)

    def freshness(index):
        day = covered.get(index)
        return RECENT_DAYS + 1 if day is None else (TODAY - date.fromisoformat(day)).days

    start = TODAY.toordinal() % len(TOPICS)
    # Topics the past week did not cover come first, then the longest unused; the daily rotation breaks ties.
    order = sorted(((start + step) % len(TOPICS) for step in range(len(TOPICS))), key=freshness, reverse=True)
    print("Covered in the past week:", "; ".join(f"{TOPICS[i][0]} ({covered[i]})" for i in sorted(covered, key=covered.get)) or "nothing")
    choices = []
    for paper in recent_papers([TOPICS[index] for index in order]):
        if not re.fullmatch(r"\d{4}\.\d{4,5}", paper["id"]):
            continue
        url = "https://arxiv.org/abs/" + paper["id"]
        age = (TODAY - date.fromisoformat(paper["date"])).days
        if url in used or not 0 <= age <= 31:
            continue
        content = paper["title"] + " " + paper["summary"]
        found = matched_topics(content)
        if not found:
            continue
        best = min(found, key=order.index)
        similar = max((overlap(keywords(content), words) for words in past_words), default=0.0)
        # Matching the search terms of a topic the past week covered also repeats it.
        repeats = sum(index in covered for index in found)
        # A different topic matters most, then a different subject, then how recent the paper is.
        score = (freshness(best), -repeats, -round(similar * 20), age <= 7, -order.index(best), found[best], -age, paper["id"])
        choices.append((score, paper, best, similar, url))
    for _, paper, best, similar, url in sorted(choices, key=lambda candidate: candidate[0], reverse=True)[:15]:
        try:
            page = request(url).decode()
            abstract = re.search(r'<blockquote\b[^>]*class="abstract[^"]*"[^>]*>(.*?)</blockquote>', page, re.S)
            if not abstract:
                continue
            paper["summary"] = text_only(abstract[1]).removeprefix("Abstract:").strip()
        except NETWORK_ERRORS:
            continue
        if not paper["summary"]:
            continue
        paper.update(anchor=TOPICS[best][0], url=url, comments=[])
        if paper.get("community"):
            forum_url = "https://huggingface.co/papers/" + paper["id"]
            try:
                forum = Discussion()
                forum.feed(request(forum_url).decode())
                paper["comments"] = forum.notes[:3]
                paper["forum_url"] = forum_url
            except NETWORK_ERRORS:
                pass
        last = covered.get(best)
        print(f"Chose {url} on {TOPICS[best][0]}: " + (f"last covered {last}" if last else "not covered in the past week")
              + f", word overlap with the past week {similar:.2f}.")
        return paper
    raise RuntimeError("Could not verify a recent, relevant, previously unsent research source")


def prepare_selection():
    with sent_mail() as mail:
        sent_today, used, recent = review_state(mail, TODAY.isoformat(), RECENT_DAYS)
        if os.environ.get("TEST") == "true":
            # Tests never count as reviews, but a new test should not repeat an earlier test's paper or topic.
            tested, tests = test_history(mail, review_headers(mail), TODAY.isoformat(), RECENT_DAYS)
            used |= tested
            for url, (day, about) in tests.items():
                last, before = recent.get(url, (day, ""))
                recent[url] = (max(day, last), (before + " " + about).strip())
    if sent_today:
        print("The owner's Sent folder already contains today's bilingual review.")
        if os.environ.get("PREVIEW") != "true":
            return
    paper = select_source(used, recent)
    (TMP / "hl-research-source.json").write_text(json.dumps(paper, ensure_ascii=False))
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print("ready=true", file=out)


PARAGRAPH_FIELDS = ("opening", "method", "finding", "application")
ILLUSTRATION_FIELDS = ("input", "approach", "observation")


def generate_fields(locale, prompt, context):
    fields = ("title", *PARAGRAPH_FIELDS, "figure_title", *ILLUSTRATION_FIELDS)
    schema = {"type": "object", "properties": {k: {"type": "string"} for k in fields}, "required": fields}
    payload = {"model": MODEL, "format": schema, "stream": False,
               "options": {"temperature": 0.25, "num_ctx": 8192, "num_predict": 2000},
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
        if locale == "zh-Hant" and len(body) >= 140 and re.search(r"[\u4e00-\u9fff]", draft["title"]):
            return draft
        if locale == "en" and len(body.split()) >= 40 and all(
                re.search(r"[A-Za-z]", draft[key]) and not re.search(r"[\u4e00-\u9fff]", draft[key]) for key in fields):
            return draft
    raise ValueError(f"Writer returned an incomplete {locale} edition")


def write_article(paper):
    prompt = """用台灣繁體中文替 Hector 的「與 AI 的探索」寫一篇可獨立閱讀的研究短文。
讀者懂科技但不一定讀過論文。根據提供的原始摘要寫 4 個自然段，每段 60 到 110 字，避免照譯。
opening 用一個具體問題開頭。method 解釋作者怎麼做。finding 說明查證得到的結果與邊界。
application 將這份發現連到提供的公開經歷，提出一個具體可驗證的問題。用第三人稱或中性的敘事，
不要代替 Hector 描述他的觀點或虛構他的經驗。清楚說明是 arXiv 預印本。
若有具體讀者留言，可註明是討論並摘要，留言不當作研究證據。絕不編造數字、引文或結果。
title 是有辨識度的繁中標題。另為本篇繪圖提供 figure_title（20 字以內），以及三段源自本研究的
短圖說 input、approach、observation（各 12 到 32 個字）。所有欄位都是純文字。"""
    context = {k: paper[k] for k in ("title", "date", "summary", "anchor", "comments")}
    zh = generate_fields("zh-Hant", prompt, context)
    translate = """Translate every field of the Traditional Chinese research article into natural English.
Keep the same four paragraphs, claims, numbers, units, caveats and relationship to Hector's work.
Use the English paper title and abstract to recover scientific terminology. Add no new findings.
Write all titles, body text and figure text in English. Keep the figure title short. The three figure
labels must fit on a diagram, ideally 5 to 12 words each. Return plain text in every field."""
    en = generate_fields("en", translate, {"draft": zh, "paper_title": paper["title"], "abstract": paper["summary"]})
    article = {"date": TODAY.isoformat(), "editions": {}}
    figures = {}
    for locale, draft in (("zh-Hant", zh), ("en", en)):
        english = locale == "en"
        citation = (f"{paper['title']} (arXiv, {paper['date']})" if english else
                    f"{paper['title']}（arXiv，{paper['date']}）")
        sources = [{"label": citation, "href": paper["url"]}]
        if paper.get("forum_url"):
            label = "Community discussion on Hugging Face Daily Papers" if english else "Hugging Face Daily Papers｜研究社群討論頁"
            sources.append({"label": label, "href": paper["forum_url"]})
        labels = [draft[k] for k in ILLUSTRATION_FIELDS]
        article["editions"][locale] = {
            "title": draft["title"], "paragraphs": [draft[k] for k in PARAGRAPH_FIELDS],
            "alt": " · ".join(labels) if english else "、".join(labels),
            "caption": "Diagram based on the paper’s abstract." if english else "依論文摘要繪製的研究流程示意圖。",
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
    headings = ("Study subject", "Method", "Finding") if locale == "en" else ("研究對象", "研究方法", "觀察結果")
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
    contents = make_message(article, figures, test=os.environ.get("TEST") == "true", topic=paper["anchor"]).as_bytes()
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
