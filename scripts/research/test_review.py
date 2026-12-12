import json
import tempfile
import unittest
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path
from unittest import mock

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
            # The past week includes today and the seven days before it.
            day, about = review_state(None, "2020-01-09")[2]["https://example.org/?x=1&y=2"]
            self.assertEqual(day, "2020-01-02")
            self.assertIn("An English paragraph.", about)
            self.assertIn("中文段落", about)
            self.assertEqual(review_state(None, "2020-01-10")[2], {})

    def test_a_test_email_is_never_a_review(self):
        test = BytesParser(policy=policy.default).parsebytes(make_message(self.article, self.figures, test=True).as_bytes())
        self.assertTrue(str(test["Subject"]).startswith("[HL-AI 測試] "))
        self.assertEqual(originals([(b"1", test)]), {})
        self.assertEqual(reviewed_content(test, self.article["date"]), (self.article, self.figures))
        # A new test reads earlier tests' papers, and this week's topics, but never a review's.
        anchor = draft.TOPICS[0][0]
        tested = BytesParser(policy=policy.default).parsebytes(make_message(self.article, self.figures, test=True, topic=anchor).as_bytes())
        review = BytesParser(policy=policy.default).parsebytes(make_message(self.article, self.figures, topic=anchor).as_bytes())
        paper = self.article["editions"]["zh-Hant"]["sources"][0]["href"]
        day = mailbox_review.parsedate_to_datetime(str(tested["Date"])).astimezone(draft.ZoneInfo("Asia/Taipei")).date()
        self.assertEqual(test_history(None, [(b"1", tested), (b"2", review)], day.isoformat()),
                         ({paper}, {paper: (day.isoformat(), anchor)}))
        self.assertEqual(test_history(None, [(b"1", tested)], (day + draft.timedelta(days=8)).isoformat()), ({paper}, {}))
        self.assertEqual(test_history(None, [(b"2", review)], day.isoformat()), (set(), {}))

    def choose(self, candidates, covered, past_words=()):
        def page(url, *args, **kwargs):
            return f'<blockquote class="abstract">Abstract: {pool[url.rsplit("/", 1)[1]]["summary"]}</blockquote>'.encode()
        pool = {paper["id"]: paper for paper in candidates}
        with mock.patch.object(draft, "TODAY", draft.date(2026, 12, 13)), \
             mock.patch.object(draft, "past_week", lambda recent: (covered, [draft.keywords(w) for w in past_words])), \
             mock.patch.object(draft, "recent_papers", lambda topics: [dict(paper) for paper in candidates]), \
             mock.patch.object(draft, "request", page):
            return draft.select_source(set(), {})

    def test_topics_differ_from_the_past_week(self):
        def paper(id, day, text):
            return {"id": id, "date": day, "title": text, "summary": text}
        sports = paper("2612.00001", "2026-12-12", "Temporal reasoning in sports video replays")
        ocr = paper("2612.00002", "2026-12-01", "Scene text recognition with optical character recognition")
        vlm = paper("2612.00003", "2026-12-13", "Visual grounding for vision-language assistants")
        # SimplyLive (1) and Eslite (2) were covered this week: an older paper on an uncovered topic wins.
        chosen = self.choose([sports, ocr, vlm], {1: "2026-12-12", 2: "2026-12-12"})
        self.assertEqual((chosen["id"], chosen["anchor"]), ("2612.00002", draft.TOPICS[3][0]))
        # With every topic covered, the one covered longest ago comes first.
        covered = {0: "2026-12-12", 1: "2026-12-11", 2: "2026-12-07", 3: "2026-12-10", 4: "2026-12-09", 5: "2026-12-08"}
        self.assertEqual(self.choose([sports, ocr, vlm], covered)["id"], "2612.00003")
        # Within an uncovered topic, the paper least like the past week's papers wins over a newer one.
        hockey = paper("2612.00004", "2026-12-13", "Sports video of hockey replays: temporal reasoning about puck motion")
        skating = paper("2612.00005", "2026-12-06", "Motion understanding of figure skating jumps from sports video")
        chosen = self.choose([hockey, skating], {}, ["Hockey replays: temporal reasoning about the puck and players"])
        self.assertEqual(chosen["id"], "2612.00005")
        # A paper that also matches a covered topic's search terms loses to one that does not.
        chemistry = paper("2612.00006", "2026-12-13", "Scientific discovery of density functional and quantum chemistry methods")
        proofs = paper("2612.00007", "2026-12-05", "Theorem proving for scientific discovery")
        chosen = self.choose([chemistry, proofs], {0: "2026-12-12"})
        self.assertEqual((chosen["id"], chosen["anchor"]), ("2612.00007", draft.TOPICS[5][0]))

    def test_the_past_week_is_read_from_recorded_topics_and_article_text(self):
        anchor = draft.TOPICS[4][0]
        sent = BytesParser(policy=policy.default).parsebytes(make_message(self.article, self.figures, topic=anchor).as_bytes())
        self.assertEqual(str(sent["X-HL-Topic"]), anchor)
        with mock.patch.object(mailbox_review, "review_headers", lambda mail: [(b"1", sent)]), \
             mock.patch.object(mailbox_review, "full_message", lambda mail, uid: self.fail("the recorded topic is enough")):
            self.assertEqual(review_state(None, "2020-01-03")[2], {"https://example.org/?x=1&y=2": ("2020-01-02", anchor)})
        recent = {"https://example.org/a": ("2026-12-12", anchor),
                  "https://arxiv.org/abs/2612.10121": ("2026-12-11", "Hector 在 SimplyLive 做過即時慢動作與冰球越位判讀。")}
        def offline(*args, **kwargs):
            raise OSError("offline")
        with mock.patch.object(draft, "request", offline):
            self.assertEqual(draft.past_week(recent), ({4: "2026-12-12", 1: "2026-12-11"}, []))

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
