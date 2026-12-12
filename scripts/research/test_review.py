import json
import tempfile
import unittest
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path

from article import PNG_SIGNATURE, make_message, reviewed_content
from mailbox_review import explicit_approval, originals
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
