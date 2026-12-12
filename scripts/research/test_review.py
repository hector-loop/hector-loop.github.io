import json
import tempfile
import unittest
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path
from unittest import mock

import mailbox_review
from article import PNG_SIGNATURE, make_message, reviewed_content
from mailbox_review import explicit_approval, label_state, originals, reply_shape, review_state
from publish import FILENAME, PREFIX, bilingual_ids, records_from, store_approved


class ReviewTests(unittest.TestCase):
    def test_only_a_direct_affirmative_reply_qualifies(self):
        for body, expected in [
            ("同意發佈\n\nOn Sat, Hector wrote:\n> 原信", True),
            ("同意發布\n\nHector 於 2026年12月12日 寫道：\n> 原信", True),
            ("*同意發佈*\r\n\r\nOn Sat, Hector wrote:\r\n> 原信", True),
            ("**同意發布**", True),
            ("_同意發佈_", True),
            ("*同意發佈", False),
            ("> *同意發佈*", False),
            ("*同意發佈*\n> 原信\n圖表先改好再上線", False),
            ("先改標題\n> 同意發佈", False),
            ("同意發佈\n等我最後看過再上線", False),
            ("同意發佈\n> 前一版原稿\n但等我下週再確認", False),
            ("On Sat, Hector wrote:\n同意發佈", False),
            ("> 同意發佈", False),
            ("", False),
            # Gmail wraps plain-text lines near 80 columns, including the quote header.
            ("同意發佈\n\nOn Sun, Dec 13, 2026 at 9:41 AM Hector’s Loop <hectormao1025@gmail.com>\nwrote:\n\n> 原信", True),
            ("同意發佈\n\nOn Sun, Dec 13, 2026 at 9:41\u202fAM Hector's Loop <hectormao1025@gmail.com>\nwrote:\n> 原信", True),
            ("同意發佈\n\nHector’s Loop <hectormao1025@gmail.com> 於 2026年12月13日 週日 上午9:41寫道：\n\n> 原信", True),
            ("同意發佈\n\nHector’s Loop <hectormao1025@gmail.com> 於 2026年12月13日 週日\n上午9:41寫道：\n\n> 原信", True),
            ("同意發佈\n\n於 2026年12月13日 週日 09:41，Hector’s Loop <hectormao1025@gmail.com>\n寫道：\n> 原信", True),
            ("同意發佈\n等我確認\nHector’s Loop <hectormao1025@gmail.com> 於 2026年12月13日 週日\n上午9:41寫道：\n> 原信", False),
            ("同意發佈\n等我確認 Hector’s Loop <hectormao1025@gmail.com> 於 2026年12月13日\n週日 上午9:41寫道：\n> 原信", False),
            ("同意發佈\nwait. On Sun, Dec 13, 2026 at 9:41 AM Hector’s Loop <hectormao1025@gmail.com>\nwrote:\n> 原信", False),
            ("同意發佈\n\nOn Sun, Dec 13, 2026 at 9:41 AM Hector’s Loop <someone@example.org>\nwrote:\n> 原信", False),
            # Phone mail apps and Gmail signatures add lines that are not the owner's words.
            ("同意發佈\n\n從我的 iPhone 傳送\n\n> 2026年12月13日 上午9:41，Hector’s Loop <hectormao1025@gmail.com> 寫道：\n>\n> 原信", True),
            ("同意發佈\n\nSent from my iPhone\n\n> On Dec 13, 2026, at 9:41 AM, Hector’s Loop wrote:\n> 原信", True),
            ("同意發佈\n\nOn Sat, Hector wrote:\n> 原信\n\n-- \nHector Mao", True),
            ("同意發佈\n-- \nHector Mao", True),
            ("同意發佈\n> 原信\n等我確認\n-- \nHector Mao", False),
            ("同意發佈\n從我的 iPhone 傳送\n但先別上線\n> 原信", False),
        ]:
            with self.subTest(body=body):
                reply = EmailMessage()
                reply.set_content(body)
                self.assertEqual(explicit_approval(reply), expected)

    def setUp(self):
        url = "https://example.org/?x=1&y=2"
        self.article = {"date": "2020-01-02", "editions": {
            "zh-Hant": {"title": "測試標題", "paragraphs": ["中文段落", "2 < 3"], "alt": "圖表", "caption": "圖說",
                        "sources": [{"label": "來源", "href": url}]},
            "en": {"title": "A & B", "paragraphs": ["An English paragraph.", "Two is less than three."],
                   "alt": "Chart", "caption": "Chart caption", "sources": [{"label": "Source", "href": url}]},
        }}
        self.figures = {"zh-Hant": PNG_SIGNATURE + b"zh", "en": PNG_SIGNATURE + b"en"}

    def test_publish_both_reviewed_editions_once(self):
        a, pngs = self.article, self.figures
        sent = BytesParser(policy=policy.default).parsebytes(make_message(a, pngs).as_bytes())
        thread = originals([(b"1", sent)])
        self.assertIn(str(sent["Message-ID"]), thread)
        self.assertEqual(reviewed_content(sent, a["date"]), (a, pngs))
        plain = sent.get_body(preferencelist=("plain",)).get_content()
        for copy in a["editions"].values():
            self.assertIn(copy["title"], plain)
            self.assertIn(copy["paragraphs"][0], plain)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            index = root / "index.html"
            index.write_text('<script defer src="app.js"></script>')
            self.assertFalse(store_approved(root, []))
            self.assertFalse((root / FILENAME).exists())
            self.assertEqual(store_approved(root, [(a, pngs)]), {"ai-2020-01-02"})
            self.assertFalse(store_approved(root, [(a, pngs)]))
            self.assertEqual(index.read_text().count(FILENAME), 1)
            archive = root / FILENAME
            records = records_from(archive.read_text())
            for locale, copy in a["editions"].items():
                record, = records[locale]
                self.assertEqual(record["title"], copy["title"])
                self.assertEqual([p["text"] for p in record["blocks"][:-1]], copy["paragraphs"])
                figure = record["blocks"][-1]
                self.assertEqual((figure["alt"], figure["caption"]), (copy["alt"], copy["caption"]))
                self.assertEqual((root / figure["src"]).read_bytes(), pngs[locale])
                self.assertEqual(record["links"], copy["sources"])

            # Upgrade the same article from the previously published single-array format.
            archive.write_text(PREFIX + json.dumps(records["zh-Hant"]) + "\n;\n")
            self.assertFalse(bilingual_ids(records_from(archive.read_text())))
            self.assertTrue(store_approved(root, [(a, pngs)]))
            newer = dict(a, date="2020-01-03")
            self.assertEqual(store_approved(root, [(newer, pngs)]), {"ai-2020-01-03"})
            self.assertIn(".groups.unshift(", archive.read_text())
            for records in records_from(archive.read_text()).values():
                self.assertEqual([r["id"] for r in records], ["ai-2020-01-03", "ai-2020-01-02"])

    def test_legacy_mail_is_readable_but_is_not_a_bilingual_approval(self):
        legacy = EmailMessage()
        legacy.set_content("舊版審稿")
        legacy.add_alternative('<h1 data-article="title">舊稿</h1><p data-article="paragraph">舊段落</p>'
                               '<img data-article="figure" src="cid:research-figure" alt="圖">'
                               '<p data-article="caption">圖說</p><a data-article="source" href="https://example.org/">來源</a>',
                               subtype="html")
        legacy.get_payload()[-1].add_related(self.figures["zh-Hant"], maintype="image", subtype="png", cid="<research-figure>")
        saved = reviewed_content(legacy, self.article["date"])
        self.assertEqual(saved[0]["editions"]["zh-Hant"]["sources"][0]["href"], "https://example.org/")
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaises(ValueError):
                store_approved(Path(temporary), [saved])
            self.assertFalse((Path(temporary) / FILENAME).exists())

    def test_only_a_bilingual_review_counts_as_sent_today(self):
        bilingual = BytesParser(policy=policy.default).parsebytes(make_message(self.article, self.figures).as_bytes())
        legacy = EmailMessage()
        legacy["Subject"] = "[HL-AI 2020-01-02] 與 AI 的探索｜舊稿"
        legacy["Message-ID"] = "<legacy@example.org>"
        legacy.set_content("舊版審稿")
        legacy.add_alternative('<h1 data-article="title">舊稿</h1><p data-article="paragraph">舊段落</p>'
                               '<img data-article="figure" src="cid:research-figure" alt="圖">'
                               '<p data-article="caption">圖說</p><a data-article="source" href="https://example.org/old">來源</a>',
                               subtype="html")
        legacy.get_payload()[-1].add_related(self.figures["zh-Hant"], maintype="image", subtype="png", cid="<research-figure>")
        broken = EmailMessage()
        broken["Subject"] = "[HL-AI 2020-01-02] 與 AI 的探索｜無法解析"
        broken["Message-ID"] = "<broken@example.org>"
        broken.set_content("沒有 HTML")
        mails = {b"1": legacy, b"2": broken, b"3": bilingual}

        def state(*uids):
            with mock.patch.object(mailbox_review, "review_headers", lambda mail: [(u, mails[u]) for u in uids]), \
                 mock.patch.object(mailbox_review, "full_message", lambda mail, uid: mails[uid]):
                return review_state(None, "2020-01-02")

        self.assertEqual(state(b"1", b"2"), (False, {"https://example.org/old"}))
        self.assertEqual(state(b"1", b"2", b"3"), (True, {"https://example.org/old", "https://example.org/?x=1&y=2"}))
        self.assertEqual(state(b"3")[0], True)
        with mock.patch.object(mailbox_review, "review_headers", lambda mail: [(b"3", bilingual)]):
            self.assertEqual(review_state(None, "2020-01-03"), (False, {"https://example.org/?x=1&y=2"}))

    def test_gmail_label_responses(self):
        for response, expected in [
            (b'7 (X-GM-LABELS ("\\\\Important" "\\\\Inbox" "\\\\Sent") UID 42 FLAGS ())', (True, True)),
            (b'7 (X-GM-LABELS (\\Inbox \\Sent) UID 42 FLAGS (\\Seen))', (True, False)),
            (b'7 (X-GM-LABELS ("\\\\Sent" "Inbox ideas") UID 42 FLAGS (\\Seen))', (False, False)),
            (b'7 (X-GM-LABELS () UID 42 FLAGS (\\Flagged))', (False, True)),
        ]:
            with self.subTest(response=response):
                self.assertEqual(label_state(response), expected)

    def test_reply_shape_keeps_words_out_of_the_log(self):
        reply = EmailMessage()
        reply.set_content("同意發佈\n請先修改圖表\nOn Sat, Hector wrote:\n> 原信\n> 第二行")
        self.assertEqual(reply_shape(reply), "approval text(6) header quote×2")

    def test_incomplete_bilingual_mail_fails_before_publication(self):
        msg = make_message(self.article, self.figures)
        related = msg.get_payload()[-1]
        related.set_payload(related.get_payload()[:-1])
        with self.assertRaises(ValueError):
            reviewed_content(msg, self.article["date"])
        self.article["editions"]["en"]["sources"][0]["href"] = "https://example.org/other"
        with self.assertRaises(ValueError):
            make_message(self.article, self.figures)


if __name__ == "__main__":
    unittest.main()
