import json
import unittest
from datetime import datetime, timedelta, timezone

import feeds

RSS = b"""<rss><channel>
<item><title>A &amp;amp; B</title><link> https://e.com/1 </link><pubDate>Wed, 30 Dec 2026 05:00:00 -0500</pubDate></item>
<item><title>Old</title><link>https://e.com/2</link><pubDate>Wed, 23 Dec 2026 05:00:00 GMT</pubDate></item>
<item><title>Undated</title><link>https://e.com/3</link></item>
</channel></rss>"""
ATOM = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>C</title>
<link rel="self" href="https://e.com/self"/><link href="https://e.com/4"/>
<published>2026-12-30T09:00:00Z</published></entry></feed>"""
NOW = datetime(2026, 12, 30, 11, tzinfo=timezone.utc)


class Feeds(unittest.TestCase):
    def test_rss_keeps_only_recent_dated_items(self):
        found = feeds.recent(feeds.parse_feed(RSS), NOW - timedelta(hours=24), NOW)
        self.assertEqual(found, [(datetime(2026, 12, 30, 10, tzinfo=timezone.utc), "A & B", "https://e.com/1")])

    def test_atom(self):
        self.assertEqual([e[1:] for e in feeds.parse_feed(ATOM)], [("C", "https://e.com/4")])

    def test_rejects_entities(self):
        with self.assertRaises(ValueError):
            list(feeds.parse_feed(b'<!DOCTYPE x [<!ENTITY a "b">]><rss/>'))

    def test_hn_ranks_by_points_and_handles_text_posts(self):
        hits = [{"objectID": "1", "title": "Ask HN", "points": 120, "created_at_i": 1},
                {"objectID": "2", "title": "Top", "url": "https://e.com/t", "points": 500, "created_at_i": 1}]
        top, ask = feeds.parse_hn(json.dumps({"hits": hits}))
        self.assertEqual(top[1:4], ("Top", "https://e.com/t", "https://news.ycombinator.com/item?id=2"))
        self.assertEqual(ask[2], ask[3])


if __name__ == "__main__":
    unittest.main()
