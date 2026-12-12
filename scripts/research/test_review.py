import json
import tempfile
import unittest
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

import draft
import mailbox_review
from article import PNG_SIGNATURE, make_message, reviewed_content
from mailbox_review import explicit_approval, label_state, originals, reply_shape, review_state, test_history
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

        self.assertEqual(state(b"1", b"2")[:2], (False, {"https://example.org/old"}))
        self.assertEqual(state(b"1", b"2", b"3")[:2], (True, {"https://example.org/old", "https://example.org/?x=1&y=2"}))
        self.assertEqual(state(b"3")[0], True)
        with mock.patch.object(mailbox_review, "review_headers", lambda mail: [(b"3", bilingual)]), \
             mock.patch.object(mailbox_review, "full_message", lambda mail, uid: bilingual):
            self.assertEqual(review_state(None, "2020-01-03")[:2], (False, {"https://example.org/?x=1&y=2"}))
            # A review from before concepts were recorded has none.
            self.assertEqual(review_state(None, "2020-01-03")[2], {})

    def test_a_test_email_is_never_a_review(self):
        test = BytesParser(policy=policy.default).parsebytes(make_message(self.article, self.figures, test=True).as_bytes())
        self.assertTrue(str(test["Subject"]).startswith("[HL-AI 測試] "))
        self.assertEqual(originals([(b"1", test)]), {})
        self.assertEqual(reviewed_content(test, self.article["date"]), (self.article, self.figures))
        # A new test reads earlier tests' papers and concepts, but never a review's.
        paper, key = "https://arxiv.org/abs/2612.00001", draft.CONCEPTS[0]["key"]
        tested = BytesParser(policy=policy.default).parsebytes(
            make_message(self.article, self.figures, test=True, paper=paper, concept=key).as_bytes())
        review = BytesParser(policy=policy.default).parsebytes(
            make_message(self.article, self.figures, paper=paper, concept=key).as_bytes())
        self.assertEqual(str(tested["X-HL-Paper"]), paper)
        day = mailbox_review.parsedate_to_datetime(str(tested["Date"])).astimezone(draft.ZoneInfo("Asia/Taipei")).date()
        self.assertEqual(test_history([(b"1", tested), (b"2", review)]), ({paper}, {key: day.isoformat()}))
        self.assertEqual(test_history([(b"2", review)]), (set(), {}))

    def feed(self, *entries):
        """An arXiv API answer listing (id, first published day, title) entries, newest first."""
        rows = "".join(f"<entry><id>http://arxiv.org/abs/{id}v1</id><published>{day}T00:00:00Z</published>"
                       f"<title>{title}</title><summary>About {title}.</summary></entry>" for id, day, title in entries)
        return f'<feed xmlns="http://www.w3.org/2005/Atom">{rows}</feed>'.encode()

    def choose(self, answers, used=(), written=None):
        """Select with arXiv answering each search from `answers`, keyed by its field and concept key."""
        searches = []

        def answer(url, *args, **kwargs):
            if "huggingface.co" in url:
                raise OSError("not discussed")
            query = parse_qs(urlsplit(url).query)["search_query"][0]
            field = query.split(":", 1)[0]
            concept = next(c for c in draft.CONCEPTS if f'{field}:"{c["terms"][0]}"' in query)
            searches.append((field, concept["key"]))
            return answers.get((field, concept["key"]), self.feed())

        with mock.patch.object(draft, "TODAY", draft.date(2026, 12, 13)), \
             mock.patch.object(draft, "request", answer), mock.patch.object(draft.time, "sleep", lambda seconds: None):
            return draft.select_source(set(used), written or {}), searches

    def test_concepts_are_written_in_order_then_least_recently(self):
        keys = [c["key"] for c in draft.CONCEPTS]
        self.assertEqual(keys[:2], ["precision-recall", "average-precision"])
        self.assertEqual([c["key"] for c in draft.concept_order({})], keys)
        # Concepts never written come before written ones, which follow from the longest ago.
        written = {keys[0]: "2026-12-12", keys[1]: "2026-12-01", keys[2]: "2026-12-05"}
        order = [c["key"] for c in draft.concept_order(written)]
        self.assertEqual(order[:len(keys) - 3], keys[3:])
        self.assertEqual(order[-3:], [keys[1], keys[2], keys[0]])

    def test_a_recent_preprint_supplements_the_concept(self):
        first, second = (c["key"] for c in draft.CONCEPTS[:2])
        titled = self.feed(("2612.00003", "2026-12-10", "Used before"), ("2610.00002", "2026-10-30", "Precision-recall trade-offs"))
        mentioned = self.feed(("2612.00004", "2026-12-12", "A detector reporting precision and recall"))
        # A paper titled with the concept wins over a newer one that only mentions it; used papers are skipped.
        paper, searches = self.choose({("ti", first): titled, ("abs", first): mentioned}, ["https://arxiv.org/abs/2612.00003"])
        self.assertEqual((paper["concept"], paper["id"], paper["date"]), (first, "2610.00002", "2026-10-30"))
        self.assertEqual((paper["url"], paper["comments"]), ("https://arxiv.org/abs/2610.00002", []))
        self.assertNotIn("forum_url", paper)
        self.assertEqual(searches, [("ti", first)])
        # A title match older than half a year gives way to a recent abstract match.
        old = self.feed(("2605.00001", "2026-05-01", "Precision-recall in 2026"))
        paper, searches = self.choose({("ti", first): old, ("abs", first): mentioned})
        self.assertEqual(paper["id"], "2612.00004")
        self.assertEqual(searches, [("ti", first), ("abs", first)])
        # An abstract match must be from the past month; with none, the next concept is written.
        stale = self.feed(("2610.00009", "2026-11-01", "Mentions precision and recall"))
        paper, searches = self.choose({("abs", first): stale, ("ti", second): titled})
        self.assertEqual((paper["concept"], paper["id"]), (second, "2612.00003"))
        self.assertEqual(searches, [("ti", first), ("abs", first), ("ti", second)])
        with self.assertRaises(RuntimeError):
            self.choose({})

    def test_reviews_record_their_concept(self):
        key = draft.CONCEPTS[3]["key"]
        sent = BytesParser(policy=policy.default).parsebytes(
            make_message(self.article, self.figures, paper="https://arxiv.org/abs/2612.00001", concept=key).as_bytes())
        self.assertEqual((str(sent["X-HL-Paper"]), str(sent["X-HL-Concept"])), ("https://arxiv.org/abs/2612.00001", key))
        with mock.patch.object(mailbox_review, "review_headers", lambda mail: [(b"1", sent)]), \
             mock.patch.object(mailbox_review, "full_message", lambda mail, uid: self.fail("the headers are enough")):
            self.assertEqual(review_state(None, "2020-01-03"), (False, {"https://arxiv.org/abs/2612.00001"}, {key: "2020-01-02"}))

    def test_concepts_and_writing_guide(self):
        keys = [c["key"] for c in draft.CONCEPTS]
        self.assertEqual(len(keys), len(set(keys)))
        for concept in draft.CONCEPTS:
            with self.subTest(concept=concept["key"]):
                self.assertTrue(all(concept["name"][locale].strip() for locale in ("zh-Hant", "en")))
                self.assertTrue(concept["questions"] and concept["facts"] and concept["terms"])
                reference = concept["reference"]
                self.assertEqual(urlsplit(reference["href"]).scheme, "https")
                self.assertTrue(reference["zh-Hant"].strip() and reference["en"].strip())
                self.assertTrue(concept["experience"] is None or concept["experience"] in draft.EXPERIENCE)
        guide = draft.writing_guide()
        for direction in ("以基礎、核心概念為主，最新研究或討論為輔", "precision 與 recall", "AP 與 mAP", "experience 是空字串時"):
            self.assertIn(direction, guide)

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
