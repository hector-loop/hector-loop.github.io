"""The private review email is the source for the article and its published image."""
from datetime import date
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit

OWNER = "hectormao1025@gmail.com"
FIGURE_ID = "research-figure"


def check_article(article):
    date.fromisoformat(article["date"])
    if not all(isinstance(article.get(k), str) and article[k].strip()
               for k in ("title", "alt", "caption")):
        raise ValueError("Missing article or illustration text")
    if not article["paragraphs"] or not all(isinstance(p, str) and p.strip() for p in article["paragraphs"]):
        raise ValueError("Missing article paragraphs")
    if not article["sources"] or not all(s["label"] and urlsplit(s["href"]).scheme == "https"
                                         and urlsplit(s["href"]).hostname for s in article["sources"]):
        raise ValueError("Missing dated research source")


def email_parts(article, test=False):
    check_article(article)
    title = article["title"]
    heading = "測試審稿" if test else "審稿"
    subject = f"[HL-AI {article['date']}] 與 AI 的探索｜{heading}｜{title}"
    guide = "若同意將這篇文章與配圖刊登在「學歷與研究 → 與 AI 的探索」，請直接回覆這封信，只寫「同意發佈」。若要修改，請在原本的 ChatGPT 對話告訴我想改的地方，修訂稿會再送審。"
    greeting = f"Hector，你好。請審閱 {article['date']} 的文章與配圖。"
    plain = "\n\n".join([greeting, title,
                         *article["paragraphs"], "圖說｜" + article["caption"],
                         *[s["label"] + "\n" + s["href"] for s in article["sources"]], guide])
    paragraphs = "".join(f'<p data-article="paragraph">{escape(p)}</p>' for p in article["paragraphs"])
    links = "".join(f'<li><a data-article="source" href="{escape(s["href"], quote=True)}">{escape(s["label"])}</a></li>'
                    for s in article["sources"])
    html = f'''<html lang="zh-Hant"><body style="color:#243330;font-family:sans-serif;line-height:1.8">
<div style="max-width:660px;margin:auto;padding:12px"><p>{greeting}</p>
<h1 data-article="title" style="font-size:25px;line-height:1.45">{escape(title)}</h1>
{paragraphs}
<img data-article="figure" src="cid:{FIGURE_ID}" width="620" style="display:block;width:100%;max-width:620px;height:auto" alt="{escape(article["alt"], quote=True)}">
<p data-article="caption" style="font-size:14px;color:#465951">{escape(article["caption"])}</p>
<h2 style="font-size:18px">延伸閱讀</h2><ul>{links}</ul><hr><p>{guide}</p></div></body></html>'''
    return subject, plain, html


class ArticleHTML(HTMLParser):
    def __init__(self, day):
        super().__init__()
        self.article = {"date": day, "paragraphs": [], "sources": []}
        self.part = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        role = attrs.get("data-article")
        if role == "figure" and tag == "img" and attrs.get("src") == "cid:" + FIGURE_ID:
            self.article["alt"] = attrs["alt"]
        if role in ("title", "paragraph", "caption", "source"):
            self.part = (tag, role, attrs.get("href"), [])

    def handle_data(self, data):
        if self.part:
            self.part[3].append(data)

    def handle_endtag(self, tag):
        if not self.part or self.part[0] != tag:
            return
        _, role, href, pieces = self.part
        value = "".join(pieces).strip()
        if role == "paragraph":
            self.article["paragraphs"].append(value)
        elif role == "source":
            self.article["sources"].append({"label": value, "href": href})
        else:
            self.article[role] = value
        self.part = None


def reviewed_content(message, day):
    parser = ArticleHTML(day)
    parser.feed(message.get_body(preferencelist=("html",)).get_content())
    parser.close()
    check_article(parser.article)
    for part in message.walk():
        if part.get_content_type() == "image/png" and str(part.get("Content-ID", "")).strip("<>") == FIGURE_ID:
            data = part.get_payload(decode=True)
            if data and data.startswith(b"\x89PNG\r\n\x1a\n"):
                return parser.article, data
    raise ValueError("Reviewed email has no matching PNG")


def make_message(article, figure):
    subject, plain, html = email_parts(article)
    msg = EmailMessage()
    msg["From"] = f"Hector’s Loop <{OWNER}>"
    msg["To"] = OWNER
    msg["Subject"] = subject
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="hector-loop.github.io")
    msg["X-HL-Paper"] = article["sources"][0]["href"]
    msg.set_content(plain)
    msg.add_alternative(html, subtype="html")
    msg.get_payload()[-1].add_related(figure, maintype="image", subtype="png",
                                      cid=f"<{FIGURE_ID}>", disposition="inline",
                                      filename=f"ai-{article['date']}.png")
    return msg
