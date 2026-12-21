"""Keep both language editions and their reviewed illustrations in one email."""
from datetime import date
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit

from categories import filed, label, tag_label

OWNER = "hectormao1025@gmail.com"
SENDER_NAME = "Hector’s Loop"
LOCALES = ("zh-Hant", "en")
FIGURE_IDS = {"zh-Hant": "research-figure", "en": "research-figure-en"}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# An MP4 file opens with its ftyp box: four bytes of length, then "ftyp".
MP4_BRAND = b"ftyp"


def check_article(article, figures, *, legacy=False):
    date.fromisoformat(article["date"])
    locales = ("zh-Hant",) if legacy else LOCALES
    editions = article["editions"]
    if set(editions) != set(locales) or set(figures) != set(locales):
        raise ValueError("Missing language edition or illustration")
    for locale in locales:
        copy = editions[locale]
        if not all(isinstance(copy.get(k), str) and copy[k].strip() for k in ("title", "alt", "caption")):
            raise ValueError(f"Missing {locale} article or illustration text")
        if not copy["paragraphs"] or not all(isinstance(p, str) and p.strip() for p in copy["paragraphs"]):
            raise ValueError(f"Missing {locale} paragraphs")
        if not copy["sources"] or not all(s["label"] and urlsplit(s["href"]).scheme == "https"
                                          and urlsplit(s["href"]).hostname for s in copy["sources"]):
            raise ValueError(f"Missing {locale} research source")
        if not figures[locale].startswith(PNG_SIGNATURE):
            raise ValueError(f"Invalid {locale} PNG")
    if not legacy:
        zh, en = (editions[locale] for locale in LOCALES)
        if [s["href"] for s in zh["sources"]] != [s["href"] for s in en["sources"]]:
            raise ValueError("Both editions must cite the same sources")
        if zh["paragraphs"] == en["paragraphs"]:
            raise ValueError("English and Chinese article text must be distinct")


def edition_parts(locale, copy):
    language, figure_label, reading = (("繁體中文", "圖說", "延伸閱讀") if locale == "zh-Hant"
                                       else ("English", "Figure", "Further reading"))
    plain = "\n\n".join([language, copy["title"], *copy["paragraphs"], f"{figure_label} · {copy['caption']}",
                         reading, *[s["label"] + "\n" + s["href"] for s in copy["sources"]]])
    paragraphs = "".join(f'<p data-article="paragraph">{escape(p)}</p>' for p in copy["paragraphs"])
    links = "".join(f'<li><a data-article="source" href="{escape(s["href"], quote=True)}">{escape(s["label"])}</a></li>'
                    for s in copy["sources"])
    html = f'''<section lang="{locale}" data-edition="{locale}"><p><b>{language}</b></p>
<h2 data-article="title" style="font-size:25px;line-height:1.45">{escape(copy["title"])}</h2>
{paragraphs}
<img data-article="figure" src="cid:{FIGURE_IDS[locale]}" width="620" style="display:block;width:100%;max-width:620px;height:auto" alt="{escape(copy["alt"], quote=True)}">
<p data-article="caption" style="font-size:14px;color:#465951">{escape(copy["caption"])}</p>
<h3 style="font-size:18px">{reading}</h3><ul>{links}</ul></section>'''
    return plain, html


def filing(concept, left=None):
    """Where the article will be filed (its category, and its tags if any), and, once few concepts are left, how many."""
    where = filed(concept) if concept else None
    note = ""
    if where:
        tags = "、".join(f"「{tag_label(key)}」" for key in where["tags"])
        note = f"這篇會歸在「{label(where['category'])}」" + (f"，標籤是{tags}" if tags else "") + "。"
    if left == 0:
        note += "這是 concepts.py 最後一個還沒寫過的概念；補充新的概念之前，不會再寄審稿信。"
    elif left is not None:
        note += f"concepts.py 還沒寫過的概念只剩 {left} 個；用完之後，要補充新的概念才會再寄審稿信。"
    return note


def make_message(article, figures, test=False, paper=None, concept=None, revision=None, audio=None, audio_missing=False,
                 left=None):
    """The review email. audio: {locale: (m4a bytes, seconds)} for both editions; audio_missing says NotebookLM made none;
    left: how many unwritten concepts are left after this one, said when they are few."""
    check_article(article, figures)
    if audio and set(audio) != set(LOCALES):
        raise ValueError("A review email carries both podcasts or neither")
    day, editions = article["date"], article["editions"]
    # One approval publishes everything the email carries.
    what = "兩個版本（含兩集 podcast）" if audio else "兩個版本"
    greeting = f"Hector，你好。請審閱 {day} 的繁體中文、英文全文與兩版配圖。"
    guide = f"若同意{what}一併刊登在「學歷與研究 → 與 AI 的探索」，請直接回覆這封信，只寫「同意發佈」。沒有這則回覆，稿件就不會刊登；若想修改或不刊登，不回覆即可。"
    stamp = f"[HL-AI {day}]"
    kind = "中英文審稿"
    if revision:
        # A revised review replaces the day's earlier ones: only a reply to the newest can publish.
        kind = "中英文審稿（修訂稿）"
        greeting = f"Hector，你好。這是 {day} 的修訂稿，取代先前寄出的審稿信。請審閱修訂後的繁體中文、英文全文與兩版配圖。"
        guide = f"若同意{what}一併刊登在「學歷與研究 → 與 AI 的探索」，請直接回覆這封修訂稿，只寫「同意發佈」；回覆先前的審稿信不會刊登。沒有這則回覆，稿件就不會刊登。"
    if test:
        # Without the dated stamp a test is never a review: replies to it cannot publish.
        stamp = "[HL-AI 測試]"
        greeting = f"Hector，你好。這是一封測試信，內容與格式和每天的審稿信相同（{day} 的繁體中文、英文全文與兩版配圖）。"
        guide = "這封是測試信，回覆它不會刊登任何內容。正式審稿信的主旨以「[HL-AI 日期]」開頭，回覆「同意發佈」才會刊登。"
    if audio:
        # audio: {locale: (m4a bytes, seconds)}, attached so the owner can listen before replying.
        listing = "、".join(f"{'繁體中文' if locale == 'zh-Hant' else '英文'}版 {seconds // 60} 分 {seconds % 60:02d} 秒"
                           for locale, (_, seconds) in audio.items())
        greeting += f"兩集 podcast 在附件：{listing}。"
    elif audio_missing:
        greeting += "這次沒有 podcast：NotebookLM 沒有順利做出兩集，同意發佈後只刊登文字。"
    greeting += filing(concept, left)
    sections = [edition_parts(locale, editions[locale]) for locale in LOCALES]
    msg = EmailMessage()
    msg["From"] = f"{SENDER_NAME} <{OWNER}>"
    msg["To"] = OWNER
    msg["Subject"] = f"{stamp} 與 AI 的探索｜{kind}｜{editions['zh-Hant']['title']}"
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="hector-loop.github.io")
    msg["X-HL-Paper"] = paper or editions["zh-Hant"]["sources"][0]["href"]
    if concept:
        # Read back so that every other concept is written before this one again.
        msg["X-HL-Concept"] = concept
    if revision:
        # Read back so that each revision is sent once.
        msg["X-HL-Revision"] = revision
    msg.set_content("\n\n".join([greeting, *(plain for plain, _ in sections), guide]))
    body = "<hr>".join(html for _, html in sections)
    msg.add_alternative(f'''<html lang="zh-Hant"><body style="color:#243330;font-family:sans-serif;line-height:1.8">
<div style="max-width:660px;margin:auto;padding:12px"><p>{greeting}</p>{body}<hr><p>{guide}</p></div></body></html>''', subtype="html")
    related = msg.get_payload()[-1]
    for locale in LOCALES:
        related.add_related(figures[locale], maintype="image", subtype="png", cid=f"<{FIGURE_IDS[locale]}>",
                            disposition="inline", filename=f"ai-{day}-{locale}.png")
    for locale, (data, _) in (audio or {}).items():
        msg.add_attachment(data, maintype="audio", subtype="mp4", filename=f"ai-{day}-{locale}.m4a")
    return msg


class ArticleHTML(HTMLParser):
    def __init__(self, day):
        super().__init__()
        self.article = {"date": day, "editions": {}}
        # The original review format had one unmarked Chinese edition.
        self.locale = "zh-Hant"
        self.legacy = True
        self.part = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section" and "data-edition" in attrs:
            self.legacy = False
            self.locale = attrs["data-edition"]
            if self.locale not in LOCALES or self.locale in self.article["editions"]:
                raise ValueError("Unexpected or repeated review edition")
        role = attrs.get("data-article")
        if not role:
            return
        if self.locale not in LOCALES:
            raise ValueError("Article content outside its language edition")
        copy = self.article["editions"].setdefault(self.locale, {"paragraphs": [], "sources": []})
        if role == "figure" and tag == "img" and attrs.get("src") == "cid:" + FIGURE_IDS[self.locale]:
            copy["alt"] = attrs["alt"]
        if role in ("title", "paragraph", "caption", "source"):
            self.part = (tag, role, attrs.get("href"), [], copy)

    def handle_data(self, data):
        if self.part:
            self.part[3].append(data)

    def handle_endtag(self, tag):
        if tag == "section":
            self.locale = None
        if not self.part or self.part[0] != tag:
            return
        _, role, href, pieces, copy = self.part
        value = "".join(pieces).strip()
        if role == "paragraph":
            copy["paragraphs"].append(value)
        elif role == "source":
            copy["sources"].append({"label": value, "href": href})
        else:
            copy[role] = value
        self.part = None


def reviewed_content(message, day):
    parser = ArticleHTML(day)
    parser.feed(message.get_body(preferencelist=("html",)).get_content())
    parser.close()
    images = {}
    for part in message.walk():
        if part.get_content_type() == "image/png":
            cid = str(part.get("Content-ID", "")).strip("<>")
            if cid in images:
                raise ValueError("Repeated image Content-ID in the review message")
            images[cid] = part.get_payload(decode=True)
    figures = {locale: images[cid] for locale, cid in FIGURE_IDS.items() if cid in images}
    check_article(parser.article, figures, legacy=parser.legacy)
    return parser.article, figures


def reviewed_podcasts(message, day):
    """The podcasts a review email carries: {locale: m4a bytes} for both editions, or {} for none."""
    found = {}
    for part in message.walk():
        locale = next((locale for locale in LOCALES if part.get_filename() == f"ai-{day}-{locale}.m4a"), None)
        if not locale or part.get_content_type() != "audio/mp4":
            continue
        data = part.get_payload(decode=True)
        if locale in found or data[4:8] != MP4_BRAND:
            raise ValueError(f"Repeated or invalid {locale} podcast in the review message")
        found[locale] = data
    if found and set(found) != set(LOCALES):
        raise ValueError("A review email must carry both podcasts or neither")
    return found
