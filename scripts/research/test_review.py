import json
import re
import tempfile
import unittest
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from html import escape
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

import categories
import concepts
import draft
import mailbox_review
import podcast
import revise
from article import PNG_SIGNATURE, make_message, reviewed_content, reviewed_podcasts
from mailbox_review import (explicit_approval, label_state, newest_reviews, originals, reply_shape, review_state,
                            test_history)
from publish import FILENAME, PREFIX, SITE, bilingual_ids, records_from, store_approved


# The start of an MP4 file: a 24-byte ftyp box.
M4A = b"\0\0\0\x18ftypM4A \0\0\0\0M4A isom"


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
            self.assertEqual(store_approved(root, [(a, pngs, {}, "time-integration")]), {"ai-2020-01-02"})
            self.assertFalse(store_approved(root, [(a, pngs, {}, "time-integration")]))
            self.assertEqual(index.read_text().count(FILENAME), 1)
            # The categories load before the articles, which load before the page itself.
            self.assertEqual(re.findall(r'src="([^"]+)"', index.read_text()), ["ai-categories.js", FILENAME, "app.js"])
            archive = root / FILENAME
            records = records_from(archive.read_text())
            for locale, copy in a["editions"].items():
                record, = records[locale]
                self.assertEqual(record["title"], copy["title"])
                # The article takes its concept's category and tags.
                self.assertEqual((record["category"], record["tags"]), ("scientific-computing", ["igs", "nogle"]))
                self.assertFalse({"tab", "categories"} & set(record))
                # The illustration comes first, so it shows above the opening lines before "Read more".
                figure, *paragraphs = record["blocks"]
                self.assertEqual([p["text"] for p in paragraphs], copy["paragraphs"])
                self.assertEqual((figure["alt"], figure["caption"]), (copy["alt"], copy["caption"]))
                self.assertEqual((root / figure["src"]).read_bytes(), pngs[locale])
                self.assertEqual(record["links"], copy["sources"])
                # Each edition has a share page that previews it and then opens it on the site.
                self.assertEqual(record["share"], f"ai/2020-01-02/{locale}/")
                page = (root / record["share"] / "index.html").read_text()
                self.assertIn(f'<html lang="{locale}">', page)
                self.assertIn(f'<meta property="og:title" content="{escape(copy["title"])}">', page)
                self.assertIn(f'<meta property="og:image" content="{SITE}{figure["src"]}">', page)
                self.assertIn(f'<meta property="og:url" content="{SITE}ai/2020-01-02/{locale}/">', page)
                self.assertIn(f'location.replace("../../../?lang={locale}#chapter/education-research/ai-2020-01-02")', page)

            # Upgrade the same article from the previously published single-array format.
            archive.write_text(PREFIX + json.dumps(records["zh-Hant"]) + "\n;\n")
            self.assertFalse(bilingual_ids(records_from(archive.read_text())))
            self.assertTrue(store_approved(root, [(a, pngs, {}, "time-integration")]))
            # A review that names no known concept is filed under ML foundations, without tags.
            newer = dict(a, date="2020-01-03")
            self.assertEqual(store_approved(root, [(newer, pngs, {}, None)]), {"ai-2020-01-03"})
            self.assertIn(".groups.unshift(", archive.read_text())
            self.assertIn("categories: window.fieldnotesAICategories, tags: window.fieldnotesAITags", archive.read_text())
            for records in records_from(archive.read_text()).values():
                self.assertEqual([r["id"] for r in records], ["ai-2020-01-03", "ai-2020-01-02"])
                self.assertEqual((records[0]["category"], records[0]["tags"]), (categories.FALLBACK, []))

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
                store_approved(Path(temporary), [(*saved, {}, None)])
            self.assertFalse((Path(temporary) / FILENAME).exists())

    def test_a_late_review_is_yesterdays(self):
        today = draft.review_day("today")
        self.assertEqual(draft.review_day(""), today)
        self.assertEqual(draft.review_day("yesterday"), today - draft.timedelta(days=1))
        for choice in ("2026-12-18", "tomorrow", "Yesterday"):
            with self.assertRaises(ValueError):
                draft.review_day(choice)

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

    def choose(self, answers, used=(), written=None, skip=()):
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
            return draft.select_source(set(used), written or {}, skip), searches

    def order(self, written, day, tested=None):
        with mock.patch.object(draft, "TODAY", day):
            return [c["key"] for c in draft.concept_order(written, tested)]

    def test_each_concept_is_written_once_from_the_category_written_longest_ago(self):
        keys = [c["key"] for c in draft.CONCEPTS]
        self.assertEqual(keys[:2], ["precision-recall", "average-precision"])
        self.assertEqual(self.order({}, draft.date(2027, 1, 10)), keys)
        # A written concept never comes up again. Categories never written come first, in the concepts' listed order.
        order = self.order({"precision-recall": "2026-12-01"}, draft.date(2027, 1, 10))
        foundations = [c["key"] for c in draft.CONCEPTS if c["category"] == "ml-foundations"]
        self.assertNotIn("precision-recall", order)
        self.assertEqual(order, [k for k in keys if k not in foundations] + foundations[1:])
        # Once every concept is written, the run says so instead of writing one again.
        written = dict.fromkeys(keys, "2026-12-01")
        self.assertEqual(self.order(written, draft.date(2027, 1, 10)), [])
        with self.assertRaisesRegex(RuntimeError, "Every concept in concepts.py has been written"):
            self.choose({}, written=written)

    def test_a_category_written_in_the_past_week_waits(self):
        # Four days after Rank-1 and mAP in re-identification (computer vision), the other computer vision
        # concepts come last, those that share a topic with it (ranking, people) after the rest.
        order = self.order({"reid-ranking": "2026-12-14"}, draft.date(2026, 12, 18))
        vision = [c["key"] for c in draft.CONCEPTS if c["category"] == "computer-vision" and c["key"] != "reid-ranking"]
        related = ["average-precision", "pose-estimation"]
        self.assertEqual(order[-len(vision):], [k for k in vision if k not in related] + related)
        # Tags do not hold a concept back: precision and recall is an evaluation metric too.
        self.assertEqual(order[0], "precision-recall")
        # The category written longest ago, or never, comes first: here language and multimodal, then scientific computing.
        written = {"precision-recall": "2026-12-15", "reid-ranking": "2026-12-16"}
        self.assertEqual(self.order(written, draft.date(2026, 12, 17))[:2], ["contrastive-learning", "density-functional-theory"])
        # When every category was written in the past week, the one written longest ago comes first; within it,
        # a concept that shares a topic with one written in the past week (ROC and PR curves) waits.
        written = {"precision-recall": "2026-12-14", "reid-ranking": "2026-12-15", "density-functional-theory": "2026-12-16",
                   "self-attention": "2026-12-17"}
        self.assertEqual(self.order(written, draft.date(2026, 12, 18))[0], "overfitting")
        # Seven days after, re-identification no longer holds back its topics: the computer vision concepts are in
        # their listed order again, after the categories never written.
        order = self.order({"reid-ranking": "2026-12-14"}, draft.date(2026, 12, 21))
        self.assertEqual([k for k in order if k in vision], vision)
        self.assertEqual(order[:3], ["precision-recall", "roc-pr", "overfitting"])

    def test_the_articles_spread_over_the_categories_until_every_concept_is_written(self):
        written, picks = {}, []
        for offset in range(len(draft.CONCEPTS)):
            day = draft.date(2027, 1, 1) + draft.timedelta(days=offset)
            order = self.order(written, day)
            concept = next(c for c in draft.CONCEPTS if c["key"] == order[0])
            week = {category for earlier_day, category in picks[-(draft.WEEK - 1):]}
            # A category of the past week comes up again only when every unwritten concept is in one.
            with self.subTest(day=day, key=concept["key"]):
                if concept["category"] in week:
                    self.assertTrue(all(c["category"] in week for c in draft.unwritten(written)))
            written[concept["key"]] = day.isoformat()
            picks.append((day, concept["category"]))
        self.assertEqual(set(written), {c["key"] for c in draft.CONCEPTS})
        self.assertEqual(self.order(written, day + draft.timedelta(days=1)), [])

    def test_a_test_email_tries_a_concept_no_earlier_test_tried(self):
        # Tested concepts are not written: they stay for the reviews, but a new test tries another one first.
        order = self.order({"reid-ranking": "2026-12-01"}, draft.date(2027, 1, 10), tested={"precision-recall": "2027-01-09"})
        self.assertIn("precision-recall", order)
        self.assertNotIn("reid-ranking", order)
        self.assertEqual(order[-1], "precision-recall")
        # First comes the first listed concept of a category neither written nor tested: language and multimodal.
        self.assertEqual(order[0], "contrastive-learning")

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
        # A concept the writer could not write is skipped without searching for it.
        paper, searches = self.choose({("ti", first): titled, ("ti", second): titled}, skip=[first])
        self.assertEqual((paper["concept"], searches), (second, [("ti", second)]))
        with self.assertRaises(RuntimeError):
            self.choose({}, draft.CLASSICS)

    def test_classic_computer_vision_papers_take_turns_with_recent_preprints(self):
        first, second = draft.CONCEPTS[:2]
        self.assertFalse(first.get("classics"))
        classics = [c["href"] for c in second["classics"]]
        titled = self.feed(("2612.00003", "2026-12-10", "Average precision revisited"))
        # Once reviews have cited more preprints than classics, a classic on the concept comes first, without searching arXiv.
        recent = ["https://arxiv.org/abs/2612.00001"]
        paper, searches = self.choose({("ti", second["key"]): titled}, recent)
        self.assertEqual((paper["concept"], paper["kind"], paper["url"]), (second["key"], "classic", classics[0]))
        self.assertEqual((paper["title"], paper["by"], paper["venue"]), tuple(second["classics"][0][k] for k in ("title", "by", "venue")))
        self.assertNotIn("id", paper)
        # The concept order still comes first: a concept with no classics keeps its recent preprint.
        self.assertEqual(searches, [("ti", first["key"]), ("abs", first["key"])])
        paper, _ = self.choose({("ti", first["key"]): titled}, recent)
        self.assertEqual((paper["concept"], paper["kind"]), (first["key"], "recent"))
        # Classics already cited are skipped; an arXiv classic keeps its id for the Hugging Face discussion.
        paper, _ = self.choose({}, [*recent, "https://arxiv.org/abs/2612.00002", classics[0]])
        self.assertEqual((paper["url"], paper["id"]), (classics[1], classics[1].rsplit("/", 1)[1]))
        # Even counts start with a recent preprint, as before classics were added.
        paper, searches = self.choose({("ti", second["key"]): titled}, [*recent, classics[0]])
        self.assertEqual((paper["kind"], paper["id"]), ("recent", "2612.00003"))
        # With no recent preprint on the concept, its classic is used rather than skipping the concept.
        paper, searches = self.choose({})
        self.assertEqual((paper["concept"], paper["url"]), (second["key"], classics[0]))
        self.assertEqual(searches, [("ti", first["key"]), ("abs", first["key"]), ("ti", second["key"]), ("abs", second["key"])])
        # Further reading names a classic by its authors and venue, in each language.
        classic = {"kind": "classic", "title": "Eigenfaces for Recognition", "by": "Turk and Pentland",
                   "venue": "Journal of Cognitive Neuroscience 1991"}
        self.assertEqual(draft.research_label(classic, "zh-Hant"),
                         "經典電腦視覺論文｜Eigenfaces for Recognition（Turk 與 Pentland，Journal of Cognitive Neuroscience 1991）")
        self.assertEqual(draft.research_label(dict(classic, by="Bodla et al.", venue="ICCV 2017"), "en"),
                         "Classic computer vision paper: Eigenfaces for Recognition (Bodla et al., ICCV 2017)")
        self.assertIn("（Bodla 等人，", draft.research_label(dict(classic, by="Bodla et al."), "zh-Hant"))
        self.assertEqual(draft.research_label({"title": "A preprint", "date": "2026-12-10"}, "zh-Hant"),
                         "最新研究｜A preprint（arXiv 預印本，2026-12-10）")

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
                self.assertTrue(concept["topics"] and all(isinstance(t, str) and t for t in concept["topics"]))
                self.assertIn(concept["category"], categories.CATEGORIES)
                tags = concept["tags"]
                self.assertTrue(len(tags) <= 2 and len(tags) == len(set(tags)) and set(tags) <= set(categories.TAGS))
                # An experience tag comes with the concept's experience, and only then.
                experienced = [t for t in tags if "record" in categories.TAGS[t]]
                self.assertEqual(experienced, concepts.EXPERIENCE_TAGS.get(concept["experience"], []))
                self.assertTrue((draft.ILLUSTRATIONS / "src" / f"{concept['key']}.svg").exists())
                for classic in concept.get("classics", ()):
                    href = urlsplit(classic["href"])
                    self.assertTrue(href.scheme == "https" and href.hostname in ("arxiv.org", "doi.org", "papers.nips.cc"), classic["href"])
                    self.assertNotEqual(classic["href"], reference["href"])
                    self.assertTrue(classic["title"].strip() and re.fullmatch(r"\S+( et al\.| and \S+)?", classic["by"]))
                    # A classic is at least four years old; the venue ends with its year.
                    self.assertLessEqual(int(classic["venue"][-4:]), draft.TODAY.year - 4, classic["venue"])
                for locale in ("zh-Hant", "en"):
                    self.assertTrue(draft.illustration(concept["key"], locale).startswith(PNG_SIGNATURE))
                    picture = concept["illustration"][locale]
                    self.assertTrue(picture["alt"].strip() and picture["caption"].strip())
        hrefs = [c["href"] for concept in draft.CONCEPTS for c in concept.get("classics", ())]
        self.assertEqual(len(hrefs), len(draft.CLASSICS))
        guide = draft.writing_guide()
        for direction in ("最多三行", "閱讀更多", "以基礎、核心概念為主，最新研究、經典電腦視覺論文或討論為輔", "生動", "precision 與 recall",
                          "AP 與 mAP", "experience 是空字串時"):
            self.assertIn(direction, guide)

    def test_categories_and_tags_in_both_languages(self):
        found = categories.CATEGORIES
        self.assertEqual(list(found), ["ml-foundations", "computer-vision", "language-multimodal", "scientific-computing"])
        self.assertIn(categories.FALLBACK, found)
        self.assertEqual([categories.label(key) for key in found], ["機器學習基礎", "電腦視覺", "語言與多模態", "科學計算"])
        self.assertEqual([categories.label(key, "en") for key in found],
                         ["ML foundations", "Computer vision", "Language & multimodal", "Scientific computing"])
        tags = categories.TAGS
        self.assertEqual([categories.tag_label(key) for key in tags],
                         ["評估指標", "訓練與最佳化", "誠品", "SimplyLive", "工研院", "Q-Chem", "Nogle", "鈊象電子"])
        self.assertTrue(all(tag["en"].strip() for tag in tags.values()))
        # An experience tag links to an entry of the site, which has that id in both languages.
        site = Path(categories.SOURCE).parent
        for tag in tags.values():
            if "record" in tag:
                chapter, record = tag["record"].split("/")
                for name in ("zh-Hant.js", "chapters-en.js"):
                    self.assertIn(f'id: "{record}"', (site / name).read_text(), tag["record"])
        # Every category has concepts, and every tag is used.
        self.assertEqual({c["category"] for c in draft.CONCEPTS}, set(found))
        self.assertEqual({t for c in draft.CONCEPTS for t in c["tags"]}, set(tags))
        self.assertEqual(categories.filed("machine-translation"), {"category": "language-multimodal", "tags": ["metrics"]})
        self.assertIsNone(categories.filed("retired-concept"))
        # Every published article has one category and known tags, the same in both editions.
        archive = records_from((site / FILENAME).read_text())
        filed = {locale: {r["id"]: (r["category"], r["tags"]) for r in records} for locale, records in archive.items()}
        self.assertEqual(filed["zh-Hant"], filed["en"])
        for category, labels in filed["en"].values():
            self.assertIn(category, found)
            self.assertTrue(len(labels) == len(set(labels)) and set(labels) <= set(tags))

    def test_the_review_says_where_the_article_goes_and_when_concepts_run_low(self):
        def plain(**options):
            sent = BytesParser(policy=policy.default).parsebytes(make_message(self.article, self.figures, **options).as_bytes())
            return sent.get_body(preferencelist=("plain",)).get_content()
        self.assertIn("這篇會歸在「科學計算」，標籤是「Q-Chem」。", plain(concept="density-functional-theory"))
        self.assertIn("這篇會歸在「語言與多模態」，標籤是「評估指標」。", plain(concept="machine-translation"))
        self.assertIn("這篇會歸在「科學計算」，標籤是「鈊象電子」、「Nogle」。", plain(concept="time-integration"))
        self.assertIn("這篇會歸在「機器學習基礎」。", plain(concept="pca"))
        self.assertNotIn("這篇會歸在", plain(concept="retired-concept"))
        self.assertNotIn("概念只剩", plain(concept="pca"))
        self.assertIn("concepts.py 還沒寫過的概念只剩 3 個", plain(concept="pca", left=3))
        self.assertIn("這是 concepts.py 最後一個還沒寫過的概念", plain(concept="pca", left=0))
        # The count is said once a week of concepts or fewer is left after this one.
        keys = [c["key"] for c in draft.CONCEPTS]
        self.assertIsNone(draft.concepts_left({"written": {}}))
        self.assertIsNone(draft.concepts_left(None))
        few = dict.fromkeys(keys[:-(draft.FEW_LEFT + 1)], "2026-12-01")
        self.assertEqual(draft.concepts_left({"written": few}), draft.FEW_LEFT)
        self.assertEqual(draft.concepts_left({"written": dict.fromkeys(keys[:-1], "2026-12-01")}), 0)

    def writer(self, *replies):
        """Run the writer with the model answering `replies` in turn; return the requests it made."""
        requests = []

        def answer(url, payload=None, timeout=30):
            requests.append(json.loads(json.dumps(payload)))
            return json.dumps({"message": {"content": json.dumps(replies[len(requests) - 1], ensure_ascii=False)}}).encode()

        same = lambda command, input, **kwargs: mock.Mock(stdout=input)
        return requests, mock.patch.multiple(draft, request=answer), mock.patch.object(draft.subprocess, "run", same)

    # A Chinese draft and its translation that pass every check, for precision and recall.
    ZH = {"title": "垃圾信過濾器：抓得準，還是抓得全？",
          "hook": "信箱裡的過濾器把一封封信丟進垃圾桶，可是它丟對了嗎？還有多少垃圾信溜進收件匣？這兩個問題，分別叫 precision 與 recall。",
          "explanation": "precision 問的是：被標成垃圾信的信裡，有多少真的是垃圾信，看的是抓得準不準。recall 問的是：所有真正的垃圾信裡，過濾器找回了多少，看的是抓得全不全。兩者常常此消彼長，要一起看。",
          "example": "過濾器標出 40 封信，其中 30 封真的是垃圾信，precision 是 75%；信箱裡一共有 50 封垃圾信，找回 30 封，recall 是 60%。漏掉重要信件代價高時，要特別盯著 precision。"}
    EN = {"title": "Spam filters: precise or thorough?",
          "hook": "A spam filter tosses email after email into the junk folder. Did it pick the right ones, and how much spam still slipped into the inbox? Those two questions are precision and recall.",
          "explanation": "Precision asks how many of the emails flagged as spam really are spam: is the filter accurate? Recall asks how much of all the real spam the filter caught: is it thorough? Raising one often lowers the other, so read them together.",
          "example": "The filter flags 40 emails and 30 really are spam, so precision is 75%. The inbox held 50 spam emails and 30 were caught, so recall is 60%. When losing an important email is costly, watch precision closely."}

    def test_the_writer_opens_in_three_lines_and_keeps_to_the_facts(self):
        concept = draft.CONCEPTS[0]
        zh, en = self.ZH, self.EN
        long = dict(zh, hook="垃圾信" * 50)
        invented = dict(zh, example=zh["example"].replace("40 封信", "99 封信"))
        chinese = dict(en, hook="一個垃圾信過濾器")
        for field in draft.PARAGRAPHS:
            self.assertLessEqual(draft.width(zh[field]), draft.LENGTHS["zh-Hant"][field][1])
            self.assertLessEqual(len(en[field]), draft.LENGTHS["en"][field][1])
        requests, model, opencc = self.writer(long, invented, zh, chinese, en)
        paper = {"concept": concept["key"], "title": "A preprint", "date": "2026-12-10",
                 "url": "https://arxiv.org/abs/2612.00001", "comments": []}
        with model, opencc:
            article, figures = draft.write_article(paper)
        # The writer saw each problem and fixed it; the translator likewise.
        self.assertEqual(len(requests), 5)
        feedback = [r["messages"][-1]["content"] for r in requests[1:]]
        self.assertIn("hook 目前約 150 字，請改寫成 60 到 100 字", feedback[0])
        self.assertIn("數字 99 不在 facts 裡", feedback[1])
        self.assertEqual(feedback[3], "Write all four fields in English only.")
        self.assertNotIn("facts", requests[3]["messages"][1]["content"])
        for locale, draft_copy in (("zh-Hant", zh), ("en", en)):
            copy = article["editions"][locale]
            self.assertEqual(copy["title"], draft_copy["title"])
            self.assertEqual(copy["paragraphs"], [draft_copy[k] for k in ("hook", "explanation", "example")])
            self.assertEqual((copy["alt"], copy["caption"]), (concept["illustration"][locale]["alt"], concept["illustration"][locale]["caption"]))
            self.assertEqual(figures[locale], draft.illustration(concept["key"], locale))
            self.assertEqual([s["href"] for s in copy["sources"]], [concept["reference"]["href"], paper["url"]])
        make_message(article, figures)

    def test_a_concept_the_writer_cannot_write_gives_way_to_the_next(self):
        long = dict(self.ZH, hook="垃圾信" * 50)
        # The drafts in ZH and EN are about precision and recall, so that concept is the one written.
        keys = ["density-functional-theory", "precision-recall", "time-integration"]
        papers = {key: {"concept": key, "kind": "recent", "title": "A preprint", "date": "2026-12-17",
                        "url": f"https://arxiv.org/abs/2612.0000{i}", "comments": []} for i, key in enumerate(keys)}
        selection = {"paper": papers[keys[0]], "used": ["https://arxiv.org/abs/2612.00009"], "written": {"pca": "2026-12-15"}}

        def run(*replies):
            """Write from the selection, the model answering `replies`; return the requests and the later selections."""
            selections = []

            def choose(used, written, skip=(), tested=None):
                selections.append((used, written, list(skip)))
                return papers[keys[len(skip)]]

            requests, model, opencc = self.writer(*replies)
            with tempfile.TemporaryDirectory() as temporary, model, opencc, \
                 mock.patch.object(draft, "TMP", Path(temporary)), \
                 mock.patch.object(draft, "ARTICLE", Path(temporary) / "hl-article.json"), \
                 mock.patch.object(draft, "select_source", choose):
                (Path(temporary) / "hl-research-source.json").write_text(json.dumps(selection))
                try:
                    draft.write()
                    review = BytesParser(policy=policy.default).parsebytes((Path(temporary) / "hl-review.eml").read_bytes())
                    return requests, selections, review, json.loads(draft.ARTICLE.read_text())
                except draft.WriterFailed:
                    return requests, selections, None, None

        # The writer cannot write the first concept, so the next one is chosen, skipping it, and written instead.
        requests, selections, review, article = run(*[long] * draft.WRITER_ATTEMPTS, self.ZH, self.EN)
        self.assertEqual(len(requests), draft.WRITER_ATTEMPTS + 2)
        self.assertEqual(selections, [({"https://arxiv.org/abs/2612.00009"}, {"pca": "2026-12-15"}, [keys[0]])])
        self.assertEqual((str(review["X-HL-Concept"]), str(review["X-HL-Paper"])), (keys[1], papers[keys[1]]["url"]))
        self.assertEqual(article["editions"]["zh-Hant"]["paragraphs"][0], self.ZH["hook"])
        self.assertEqual(article["editions"]["en"]["sources"][1]["href"], papers[keys[1]]["url"])
        # After as many concepts as one run may try, the run fails as before.
        requests, selections, review, _ = run(*[long] * (draft.WRITER_ATTEMPTS * draft.WRITTEN_CONCEPTS))
        self.assertIsNone(review)
        self.assertEqual([skip for _, _, skip in selections], [keys[:n] for n in range(1, draft.WRITTEN_CONCEPTS)])
        self.assertEqual(len(requests), draft.WRITER_ATTEMPTS * draft.WRITTEN_CONCEPTS)

    def test_the_writer_checks(self):
        allowed = draft.values(" ".join(draft.CONCEPTS[0]["facts"]))
        self.assertTrue({draft.Decimal(n) for n in ("1000", "50", "40", "30", "75", "60", "66.7")} <= allowed)
        # A percentage and the fraction it stands for are the same number, either way round, but only as a percentage.
        self.assertEqual(draft.invented("AP ≈ 56.7%，也就是 56.7 percent 或 0.567", draft.values("AP ≈ 0.567")), [])
        self.assertEqual(draft.invented("precision is 0.75, or 0.750", draft.values("precision 是 75%")), [])
        self.assertEqual(draft.invented("56.7 of 10 emails", draft.values("AP ≈ 0.567，1,000 封信")), ["10", "56.7"])
        self.assertEqual(draft.invented("1,000 封信", draft.values("1000 封")), [])
        ok = self.ZH
        self.assertIsNone(draft.problem_zh(ok, allowed, ""))
        self.assertIn("Hector", draft.problem_zh(dict(ok, hook="Hector 在工研院" + ok["hook"][:60]), allowed, ""))
        self.assertIsNone(draft.problem_zh(dict(ok, hook="Hector 在工研院" + ok["hook"][:60]), allowed, "工研院"))
        self.assertIn("繁體中文", draft.problem_zh(dict(ok, title="Precision"), allowed, ""))
        self.assertIn("title 太長", draft.problem_zh(dict(ok, title="抓" * 23), allowed, ""))
        self.assertIn("數字 1234", draft.problem_zh(dict(ok, example=ok["example"].replace("40", "1,234")), allowed, ""))
        # Every paragraph is checked, so the article is never just its opening lines.
        self.assertIn("explanation 目前約 7 字", draft.problem_zh(dict(ok, explanation="兩者要一起看。"), allowed, ""))
        self.assertIn("example 目前約 150 字", draft.problem_zh(dict(ok, example="垃圾信" * 50), allowed, ""))
        en = self.EN
        self.assertIsNone(draft.problem_en(en, allowed))
        # A paragraph over its limit gets a target with room to spare, and how much to cut.
        self.assertEqual(draft.problem_en(dict(en, explanation="x" * 347), allowed),
                         "The explanation is 347 characters, 17 over the limit of 330: shorten it to about 300 characters "
                         "by cutting at least 47, and keep every claim and number. Change only the explanation.")
        self.assertIn("shorten it to about 220", draft.problem_en(dict(en, hook="x" * 251), allowed))
        self.assertIn("translate the whole", draft.problem_en(dict(en, example="Precision is 75%."), allowed))
        self.assertIn("13", draft.problem_en(dict(en, example=en["example"].replace("40", "13")), allowed))
        self.assertEqual(draft.width("AI 的探索"), 4.5)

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

    def test_a_revised_review_replaces_the_same_paragraph_in_both_editions(self):
        a = self.article
        change = {"find": {"zh-Hant": "2 < 3", "en": "less than"}, "text": {"zh-Hant": "2 小於 3", "en": "Two is smaller than three."}}
        revised = revise.revised(a, [change])
        self.assertEqual(revised["editions"]["zh-Hant"]["paragraphs"], ["中文段落", "2 小於 3"])
        self.assertEqual(revised["editions"]["en"]["paragraphs"], ["An English paragraph.", "Two is smaller than three."])
        self.assertEqual(a["editions"]["zh-Hant"]["paragraphs"][1], "2 < 3")
        for find in ({"zh-Hant": "不存在", "en": "less than"}, {"zh-Hant": "", "en": "paragraph"},
                     {"zh-Hant": "2 < 3", "en": "English"}):
            with self.subTest(find=find), self.assertRaises(ValueError):
                revise.revised(a, [dict(change, find=find)])
        sent = BytesParser(policy=policy.default).parsebytes(
            make_message(revised, self.figures, paper="https://arxiv.org/abs/2612.00001", revision="abc123").as_bytes())
        self.assertIn("（修訂稿）", str(sent["Subject"]))
        self.assertEqual(str(sent["X-HL-Revision"]), "abc123")
        self.assertIn(str(sent["Message-ID"]), originals([(b"1", sent)]))
        self.assertEqual(reviewed_content(sent, a["date"]), (revised, self.figures))
        # Every revision file is named after its day and changes paragraphs it can find.
        for revision, _ in revise.pending(set()):
            with self.subTest(day=revision["date"]):
                self.assertTrue(revision["changes"])
                for change in revision["changes"]:
                    self.assertTrue(all(change["find"][locale] and change["text"][locale].strip() for locale in ("zh-Hant", "en")))

    def test_podcasts_ride_along_without_changing_the_reviewed_article(self):
        day = self.article["date"]
        audio = {"zh-Hant": (M4A + b"zh", 424), "en": (M4A + b"en", 395)}
        sent = BytesParser(policy=policy.default).parsebytes(make_message(self.article, self.figures, audio=audio).as_bytes())
        self.assertEqual(reviewed_content(sent, day), (self.article, self.figures))
        self.assertEqual(reviewed_podcasts(sent, day), {"zh-Hant": M4A + b"zh", "en": M4A + b"en"})
        attached = {part.get_filename(): part.get_content_type() for part in sent.iter_attachments()}
        self.assertEqual(attached, {"ai-2020-01-02-zh-Hant.m4a": "audio/mp4", "ai-2020-01-02-en.m4a": "audio/mp4"})
        plain = sent.get_body(preferencelist=("plain",)).get_content()
        self.assertIn("繁體中文版 7 分 04 秒、英文版 6 分 35 秒", plain)
        # One approval publishes the podcasts too, and the email says so.
        self.assertIn("若同意兩個版本（含兩集 podcast）一併刊登", plain)
        # Without podcasts, the email says there are none, and carries none.
        bare = BytesParser(policy=policy.default).parsebytes(make_message(self.article, self.figures, audio_missing=True).as_bytes())
        self.assertIn("這次沒有 podcast", bare.get_body(preferencelist=("plain",)).get_content())
        self.assertEqual(reviewed_podcasts(bare, day), {})
        # Both podcasts or neither.
        with self.assertRaises(ValueError):
            make_message(self.article, self.figures, audio={"zh-Hant": audio["zh-Hant"]})
        for part in sent.walk():
            if part.get_filename() == "ai-2020-01-02-en.m4a":
                part.set_param("name", "other.m4a")
                part.set_param("filename", "other.m4a", header="Content-Disposition")
        with self.assertRaises(ValueError):
            reviewed_podcasts(sent, day)
        # Messages from NotebookLM reach the public run log only without the account or token-like strings.
        self.assertEqual(podcast.PRIVATE.sub("<hidden>", "signed in as someone@gmail.com with " + "x" * 48),
                         "signed in as <hidden> with <hidden>")

    def test_published_podcasts_play_above_the_article_for_sixty_days(self):
        a, pngs = self.article, self.figures
        podcasts = {"zh-Hant": M4A + b"zh", "en": M4A + b"en"}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "index.html").write_text('<script defer src="app.js"></script>')
            store_approved(root, [(a, pngs, podcasts, "pca")], day="2020-01-02")
            for locale, records in records_from((root / FILENAME).read_text()).items():
                audio, figure, *paragraphs = records[0]["blocks"]
                self.assertEqual((audio["type"], figure["type"]), ("audio", "image"))
                self.assertEqual(audio["src"], f"media/podcasts/2020-01-02-{locale}.m4a")
                self.assertEqual((root / audio["src"]).read_bytes(), podcasts[locale])
                self.assertTrue(audio["caption"])
                self.assertEqual([p["text"] for p in paragraphs], a["editions"][locale]["paragraphs"])
            # Sixty days on, the article still plays its podcast; a day later it keeps only its text.
            for day, plays in (("2020-03-02", True), ("2020-03-04", False)):
                newer = dict(a, date=day)
                store_approved(root, [(newer, pngs, {}, "pca")], day=day)
                for records in records_from((root / FILENAME).read_text()).values():
                    first = next(r for r in records if r["id"] == "ai-2020-01-02")
                    self.assertEqual(first["blocks"][0]["type"] == "audio", plays)
        with tempfile.TemporaryDirectory() as temporary, self.assertRaises(ValueError):
            store_approved(Path(temporary), [(a, pngs, {"zh-Hant": podcasts["zh-Hant"]}, "pca")])

    def test_notebooklm_makes_each_podcast_from_the_article_and_its_links(self):
        calls = []

        def cli(*args):
            calls.append(args)
            if args[0] == "create":
                return '{"notebook": {"id": "nb1"}}'
            if args[:2] == ("source", "add"):
                if "arxiv" in args[2]:
                    raise RuntimeError("NotebookLM source add failed with exit code 1")
                return '{"source": {"id": "s%d"}}' % len(calls)
            return "{}"
        copy = dict(self.article["editions"]["zh-Hant"],
                    sources=[{"label": "Docs", "href": "https://example.org/docs"}, {"label": "Paper", "href": "https://arxiv.org/abs/2612.00001"}])
        with tempfile.TemporaryDirectory() as temporary, \
                mock.patch.object(podcast, "notebooklm", side_effect=cli), \
                mock.patch.object(podcast, "compress", return_value=(M4A, 424)):
            self.assertEqual(podcast.podcast("2020-01-02", "zh-Hant", copy, Path(temporary)), (M4A, 424))
            article = (Path(temporary) / "article-zh-Hant.txt").read_text()
        self.assertIn(copy["paragraphs"][1], article)
        # The article is read from a file, so an error names the file, never the unpublished text.
        self.assertFalse(any(copy["paragraphs"][0] in " ".join(call) for call in calls))
        generate = next(call for call in calls if call[:2] == ("generate", "audio"))
        self.assertEqual(generate[2], podcast.INSTRUCTIONS["zh-Hant"])
        # The link NotebookLM could not read is left out; the others are the podcast's sources.
        added = [call for call in calls if call[:2] == ("source", "add")]
        self.assertEqual([call[2].endswith(".txt") or call[2] for call in added], [True, "https://example.org/docs", "https://arxiv.org/abs/2612.00001"])
        self.assertEqual([generate[i + 1] for i, arg in enumerate(generate) if arg == "-s"], ["s2", "s4"])
        for option, value in (("--format", "deep-dive"), ("--length", "short"), ("--language", "zh_Hant")):
            self.assertEqual(generate[generate.index(option) + 1], value)
        # The notebook is deleted afterwards, even when NotebookLM fails.
        self.assertEqual(calls[-1], ("delete", "-n", "nb1", "-y"))
        with mock.patch.object(podcast, "podcast", side_effect=RuntimeError("NotebookLM generate audio failed")), \
                mock.patch.dict("os.environ", {}, clear=False):
            self.assertIsNone(podcast.make_podcasts(self.article))

    def test_only_the_newest_review_of_a_day_can_be_approved(self):
        def sent(day):
            msg = EmailMessage()
            msg["Subject"] = f"[HL-AI {day}] 與 AI 的探索"
            msg["Message-ID"] = f"<{day}-{id(msg)}@example.org>"
            return msg
        first, revised, other = sent("2020-01-02"), sent("2020-01-02"), sent("2020-01-03")
        # Gmail UIDs grow with each message, and compare as numbers.
        drafts = originals([(b"9", first), (b"12", revised), (b"10", other)])
        self.assertEqual(newest_reviews(drafts), {str(revised["Message-ID"]), str(other["Message-ID"])})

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
