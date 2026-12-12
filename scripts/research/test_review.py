import tempfile
import unittest
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path

from article import make_message, reviewed_content
from mailbox_review import explicit_approval, originals
from publish import FILENAME, records_from, store_approved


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

    def test_publish_the_reviewed_copy_once(self):
        a = {"date": "2020-01-02", "title": "A & B", "paragraphs": ["中文段落", "2 < 3"],
             "alt": "圖表", "caption": "圖說", "sources": [{"label": "來源", "href": "https://example.org/?x=1&y=2"}]}
        png = b"\x89PNG\r\n\x1a\nfixture"
        sent = BytesParser(policy=policy.default).parsebytes(make_message(a, png).as_bytes())
        thread = originals([(b"1", sent)])
        self.assertIn(str(sent["Message-ID"]), thread)
        self.assertEqual(reviewed_content(sent, a["date"]), (a, png))
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            index = root / "index.html"
            index.write_text('<script defer src="app.js"></script>')
            self.assertFalse(store_approved(root, []))
            self.assertFalse((root / FILENAME).exists())
            self.assertEqual(store_approved(root, [(a, png)]), {"ai-2020-01-02"})
            self.assertFalse(store_approved(root, [(a, png)]))
            self.assertEqual(index.read_text().count(FILENAME), 1)
            records = records_from((root / FILENAME).read_text())
            self.assertEqual([p["text"] for p in records[0]["blocks"][:-1]], a["paragraphs"])
            self.assertEqual((root / records[0]["blocks"][-1]["src"]).read_bytes(), png)

            archive = root / FILENAME
            archive.write_text(archive.read_text().replace(".groups.unshift(", ".groups.push("))
            newer = dict(a, date="2020-01-03")
            self.assertEqual(store_approved(root, [(newer, png)]), {"ai-2020-01-03"})
            self.assertIn(".groups.unshift(", archive.read_text())
            self.assertEqual([r["id"] for r in records_from(archive.read_text())], ["ai-2020-01-03", "ai-2020-01-02"])


if __name__ == "__main__":
    unittest.main()
