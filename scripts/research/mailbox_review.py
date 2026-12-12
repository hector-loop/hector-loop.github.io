"""Only the owner's Sent folder can supply a draft or an approval."""
import imaplib
import os
import re
import ssl
import time
from contextlib import contextmanager
from datetime import date, timedelta
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses, parseaddr, parsedate_to_datetime
from zoneinfo import ZoneInfo

from article import OWNER, SENDER_NAME, reviewed_content

STAMP = re.compile(r"^\[HL-AI (\d{4}-\d{2}-\d{2})\] ")
HEADERS = "SUBJECT FROM TO DATE MESSAGE-ID IN-REPLY-TO X-HL-PAPER X-HL-TOPIC"
TEST_STAMP = "[HL-AI 測試] "
APPROVAL = re.compile(r"(?P<emphasis>\*{0,3}|_{1,3})同意發[佈布](?P=emphasis)")
ATTRIBUTION_ENDS = ("寫道：", "寫道:", "wrote:", "提到：")
# Default signatures that phone mail apps add below the owner's own words.
DEVICE_SIGNATURES = {"Sent from my iPhone", "Sent from my iPad", "從我的 iPhone 傳送", "從我的 iPad 傳送",
                     "傳送自我的 iPhone", "傳送自我的 iPad"}
# Gmail wraps plain-text lines near 80 columns, so the header above a quotation can
# span lines. Joined again, it must be the whole header of a reply to the site's
# own review email, so no other words can hide inside it.
_SENDER = r'(?:"?{}"?\s*)?<{}>'.format(re.escape(SENDER_NAME).replace("’", "[’']"), re.escape(OWNER))
WRAPPED_HEADER = re.compile("|".join([
    rf"On\s[\w,:\s\u202f]{{6,45}}?\s{_SENDER}\s*wrote:",
    rf"{_SENDER}\s*於\s*\d{{4}}\s*年[^。！？!?<>]{{0,40}}?寫道[：:]",
    rf"於\s*\d{{4}}\s*年[^。！？!?<>]{{0,40}}?[，,]\s*{_SENDER}\s*寫道[：:]",
]))


def credentials():
    return os.environ["GMAIL_USER"].strip(), os.environ["GMAIL_APP_PASSWORD"].replace(" ", "").strip()


def checked(result):
    status, data = result
    if status != "OK":
        raise RuntimeError("Gmail did not complete the mailbox request")
    return data


@contextmanager
def gmail():
    with imaplib.IMAP4_SSL("imap.gmail.com", ssl_context=ssl.create_default_context(), timeout=40) as mail:
        mail.login(*credentials())
        yield mail


def select_folder(mail, flag, readonly=True):
    for folder in checked(mail.list()):
        if flag in folder.lower().split(b")", 1)[0].split(b"(")[-1].split():
            name = re.search(rb'\)\s+(?:"[^"]+"|NIL)\s+(.+)$', folder).group(1)
            checked(mail.select(name, readonly=readonly))
            return
    raise RuntimeError(f"Gmail folder {flag.decode()} was not available")


@contextmanager
def sent_mail():
    with gmail() as mail:
        select_folder(mail, b"\\sent")
        # A Gmail login can be a short name or alias. Let Gmail resolve
        # "me" and verify the owner against the site's actual sent mail.
        query = f'"from:me from:{OWNER} {{subject:HL-AI subject:hector-loop.github.io}}"'
        if not checked(mail.uid("search", None, "X-GM-RAW", query))[0]:
            raise ValueError("Could not verify the owner's site mail in Gmail Sent")
        yield mail


def review_headers(mail):
    uids = checked(mail.uid("search", None, 'X-GM-RAW', '"from:me subject:HL-AI"'))[0].split()
    result = []
    for start in range(0, len(uids), 75):
        rows = checked(mail.uid("fetch", b",".join(uids[start:start + 75]), f"(UID BODY.PEEK[HEADER.FIELDS ({HEADERS})])"))
        for row in rows:
            if not isinstance(row, tuple):
                continue
            uid = re.search(rb"\bUID (\d+)", row[0]).group(1)
            msg = BytesParser(policy=policy.default).parsebytes(row[1])
            recipients = {addr.lower() for _, addr in getaddresses(msg.get_all("To", []))}
            if parseaddr(str(msg["From"]))[1].lower() == OWNER and recipients == {OWNER}:
                result.append((uid, msg))
    return result


def full_message(mail, uid):
    rows = checked(mail.uid("fetch", uid, "(BODY.PEEK[])"))
    return BytesParser(policy=policy.default).parsebytes(next(row[1] for row in rows if isinstance(row, tuple)))


def originals(headers):
    found = {}
    for uid, msg in headers:
        match = STAMP.match(str(msg["Subject"]))
        if match and msg["Message-ID"] and not msg["In-Reply-To"]:
            found[str(msg["Message-ID"]).strip()] = (uid, match[1], msg)
    return found


def test_history(mail, headers, today, recent_days=7):
    """Papers of earlier test emails and, for the past week, what each was about.

    Tests never count as reviews. A new test reads them only to show another paper on another topic.
    """
    since = (date.fromisoformat(today) - timedelta(days=recent_days)).isoformat()
    papers, recent = set(), {}
    for uid, msg in headers:
        paper = str(msg["X-HL-Paper"] or "").strip()
        if not str(msg["Subject"]).startswith(TEST_STAMP) or msg["In-Reply-To"] or not paper:
            continue
        papers.add(paper)
        try:
            day = parsedate_to_datetime(str(msg["Date"])).astimezone(ZoneInfo("Asia/Taipei")).date().isoformat()
        except (TypeError, ValueError):
            continue
        if not since <= day <= today:
            continue
        about = str(msg["X-HL-Topic"] or "").strip()
        if not about:
            try:
                article, _ = reviewed_content(full_message(mail, uid), day)
                about = " ".join(text for copy in article["editions"].values()
                                 for text in (copy["title"], *copy["paragraphs"]))
            except (AttributeError, KeyError, TypeError, ValueError) as error:
                print(f"Could not read the test email of {day} ({type(error).__name__}).")
        last, before = recent.get(paper, (day, ""))
        recent[paper] = (max(day, last), (before + " " + about).strip())
    return papers, recent


def review_state(mail, today, recent_days=7):
    """Whether today's bilingual review was sent, every paper sent for review, and those of the past week.

    Each paper of the past week maps to its latest day and what it was about: the recorded topic, or
    for older mail without one, the article text.
    """
    since = (date.fromisoformat(today) - timedelta(days=recent_days)).isoformat()
    sent_today, papers, recent = False, set(), {}
    for uid, day, msg in originals(review_headers(mail)).values():
        paper = str(msg["X-HL-Paper"] or "").strip()
        about = str(msg["X-HL-Topic"] or "").strip()
        this_week = since <= day <= today
        article = None
        # Mail composed in Gmail can omit our bookkeeping headers, and only a
        # review with both editions can publish both editions.
        if not paper or day == today or (this_week and not about):
            try:
                article, _ = reviewed_content(full_message(mail, uid), day)
            except (AttributeError, KeyError, TypeError, ValueError) as error:
                print(f"Could not read the review email of {day} ({type(error).__name__}).")
        if article:
            paper = paper or article["editions"]["zh-Hant"]["sources"][0]["href"]
            about = about or " ".join(text for copy in article["editions"].values()
                                      for text in (copy["title"], *copy["paragraphs"]))
            if day == today and "en" in article["editions"]:
                sent_today = True
            elif day == today:
                print("Today's review in Sent has no English edition, so a bilingual review is still due.")
        if paper:
            papers.add(paper)
            if this_week:
                last, before = recent.get(paper, (day, ""))
                recent[paper] = (max(day, last), (before + " " + about).strip())
    return sent_today, papers, recent


def _lines(msg):
    part = msg.get_body(preferencelist=("plain",))
    return [line.strip() for line in part.get_content().splitlines() if line.strip()] if part else []


def explicit_approval(msg):
    lines = _lines(msg)
    # Gmail wraps bold or italic text in matching markers in the plain-text part.
    if not lines or not APPROVAL.fullmatch(lines[0]):
        return False
    rest = lines[1:]
    # A signature block, after a "-- " line, ends the owner's own words.
    if "--" in rest:
        rest = rest[:rest.index("--")]
    start = next((i for i, line in enumerate(rest) if line.startswith(">")), len(rest))
    header = [line for line in rest[:start] if line not in DEVICE_SIGNATURES]
    # An unquoted qualification below a quotation still belongs to the owner.
    if not all(line.startswith(">") or line.endswith(ATTRIBUTION_ENDS) for line in rest[start:]):
        return False
    return (all(line.endswith(ATTRIBUTION_ENDS) for line in header)
            or bool(WRAPPED_HEADER.fullmatch(" ".join(header))))


def reply_shape(msg):
    """Describe a reply's layout without its words, so a public run log can explain a decision."""
    shape = []
    for line in _lines(msg):
        kind = ("approval" if APPROVAL.fullmatch(line) else "quote" if line.startswith(">")
                else "header" if line.endswith(ATTRIBUTION_ENDS) else "signature" if line == "--"
                else "device" if line in DEVICE_SIGNATURES else f"text({len(line)})")
        if shape and shape[-1][0] == kind:
            shape[-1][1] += 1
        else:
            shape.append([kind, 1])
    return " ".join(kind if count == 1 else f"{kind}×{count}" for kind, count in shape) or "no plain text"


def mailbox_copies(mail, message_id):
    """(uid, in Inbox, unread) for each copy of a message in the selected Gmail folder."""
    query = f'"rfc822msgid:{str(message_id).strip().strip("<>")}"'
    copies = []
    for uid in checked(mail.uid("search", None, "X-GM-RAW", query))[0].split():
        rows = checked(mail.uid("fetch", uid, "(X-GM-LABELS FLAGS)"))
        response = b" ".join(part for row in rows for part in (row if isinstance(row, tuple) else (row,))
                             if isinstance(part, bytes))
        copies.append((uid, *label_state(response)))
    return copies


def label_state(response):
    """Read Inbox and unread state from a Gmail X-GM-LABELS FLAGS fetch response."""
    labels = re.search(rb"X-GM-LABELS \((.*?)\)(?= UID| FLAGS|\)|$)", response)
    flags = re.search(rb"\bFLAGS \(([^)]*)\)", response)
    in_inbox = bool(labels and re.search(rb'(?:^|[\s(])"?\\{1,2}Inbox"?(?=[\s)]|$)', labels[1], re.I))
    unread = not (flags and re.search(rb"\\Seen\b", flags[1], re.I))
    return in_inbox, unread


def deliver_to_inbox(message_id, wait=120):
    """Gmail can file mail sent to its own address under Sent only: make the review an unread Inbox message."""
    with gmail() as mail:
        deadline = time.monotonic() + wait
        while True:
            select_folder(mail, b"\\all", readonly=False)
            copies = mailbox_copies(mail, message_id)
            if copies:
                break
            if time.monotonic() > deadline:
                raise RuntimeError("The review email did not appear in the owner's Gmail")
            time.sleep(5)
        uid, in_inbox, unread = max(copies, key=lambda copy: copy[1:])
        if not in_inbox:
            checked(mail.uid("store", uid, "+X-GM-LABELS", "(\\Inbox)"))
        if not unread:
            checked(mail.uid("store", uid, "-FLAGS", "(\\Seen)"))
        if not any(copy[1:] == (True, True) for copy in mailbox_copies(mail, message_id)):
            raise RuntimeError("Could not place the review email unread in the Inbox")
        return in_inbox, unread


def inbox_report(message_id):
    """Read-only: where Gmail filed an earlier review, to check the label handling in previews."""
    with gmail() as mail:
        select_folder(mail, b"\\all")
        copies = mailbox_copies(mail, message_id)
    if not copies:
        return "not found in All Mail"
    return "; ".join(f"Inbox {'yes' if inbox else 'no'}, {'unread' if unread else 'read'}" for _, inbox, unread in copies)
