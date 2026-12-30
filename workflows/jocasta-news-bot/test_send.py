import io
import os
import unittest
import urllib.error
from unittest import mock

import send


def digest(n=1, **item):
    return {"date": "2026-12-30", "sections": [{"title": "Tech & Cloud", "items": [
        {"title": "A <b> & c", "url": f"https://example.com/s/{i}?a=1&b=2", "source": "Ex", **item}
        for i in range(n)]}]}


class Render(unittest.TestCase):
    def test_escapes(self):
        text = send.render(digest())[0]
        self.assertIn("A &lt;b&gt; &amp; c", text)
        self.assertIn("a=1&amp;b=2", text)

    def test_splits_under_limit_without_losing_items(self):
        messages = send.render(digest(150))
        self.assertGreater(len(messages), 1)
        self.assertTrue(all(len(m) <= send.LIMIT for m in messages))
        self.assertEqual(sum(m.count("• ") for m in messages), 150)

    def test_rejects_bad_links(self):
        for url in ("javascript:x", "", "https://example.com/"):
            with self.assertRaises(ValueError):
                send.render(digest(url=url))
        with self.assertRaises(ValueError):
            send.render(digest(2, url="https://example.com/same"))

    def test_one_message_per_section(self):
        data = digest()
        data["sections"].append({"title": "Science", "note": "Quiet day", "items": [
            {"title": "T", "url": "https://example.com/z", "source": "HN",
             "comments": "https://news.ycombinator.com/item?id=1"}]})
        data["sections"].append({"title": "Empty", "items": []})
        first, second = send.render(data)
        self.assertIn("Tech &amp; Cloud", first)
        self.assertNotIn("Science", first)
        self.assertIn("Quiet day", second)
        self.assertIn('item?id=1">comments</a>', second)

    def test_rejects_empty(self):
        with self.assertRaises(ValueError):
            send.render(digest(0))


class Send(unittest.TestCase):
    def test_error_never_contains_token(self):
        for error in (urllib.error.HTTPError("u", 401, "x", {}, io.BytesIO(b"bad SECRET")),
                      ValueError("url has SECRET")):
            with mock.patch("urllib.request.urlopen", side_effect=error):
                with self.assertRaises(RuntimeError) as caught:
                    send.send("SECRET", "1", "hi")
                self.assertNotIn("SECRET", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
