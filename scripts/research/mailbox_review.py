"""Only the owner's Sent folder can supply a draft or an approval."""
import imaplib
import os
import re
import ssl
from contextlib import contextmanager
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses, parseaddr

from article import OWNER, reviewed_content

STAMP = re.compile(r"^\[HL-AI (\d{4}-\d{2}-\d{2})\] ")
HEADERS = "SUBJECT FROM TO MESSAGE-ID IN-REPLY-TO X-HL-PAPER"


def credentials():
    return os.environ["GMAIL_USER"].strip(), os.environ["GMAIL_APP_PASSWORD"].replace(" ", "").strip()


def checked(result):
    status, data = result
    if status != "OK":
        raise RuntimeError("Gmail did not complete the mailbox request")
    return data


@contextmanager
def sent_mail():
    with imaplib.IMAP4_SSL("imap.gmail.com", ssl_context=ssl.create_default_context(), timeout=40) as mail:
        mail.login(*credentials())
        for folder in checked(mail.list()):
            if b"\\sent" in folder.lower().split(b")", 1)[0].split(b"(")[-1].split():
                name = re.search(rb'\)\s+(?:"[^"]+"|NIL)\s+(.+)$', folder).group(1)
                checked(mail.select(name, readonly=True))
                # A Gmail login can be a short name or alias. Let Gmail resolve
                # "me" and verify the owner against the site's actual sent mail.
                query = f'"from:me from:{OWNER} {{subject:HL-AI subject:hector-loop.github.io}}"'
                if not checked(mail.uid("search", None, "X-GM-RAW", query))[0]:
                    raise ValueError("Could not verify the owner's site mail in Gmail Sent")
                yield mail
                return
        raise RuntimeError("Gmail Sent folder was not available")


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


def prior_drafts(mail):
    days, papers = set(), set()
    for uid, day, msg in originals(review_headers(mail)).values():
        days.add(day)
        if msg["X-HL-Paper"]:
            papers.add(str(msg["X-HL-Paper"]).strip())
        else:
            # Mail composed in Gmail can omit our optional bookkeeping header.
            article, _ = reviewed_content(full_message(mail, uid), day)
            papers.add(article["sources"][0]["href"])
    return days, papers


def explicit_approval(msg):
    part = msg.get_body(preferencelist=("plain",))
    if not part:
        return False
    lines = []
    for line in part.get_content().splitlines():
        line = line.strip()
        if line.startswith(">") or re.match(r"^(?:On |在 |於 ).*(?:wrote:|寫道[：:]|提到[：:])$", line, re.I):
            break
        if line.endswith(("寫道：", "寫道:", "wrote:", "提到：")):
            break
        if line:
            lines.append(line)
    return lines in (["同意發佈"], ["同意發布"])
