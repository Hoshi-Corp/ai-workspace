#!/usr/bin/env python3
"""Print recent stories from publisher feeds and Hacker News. Standard library only.

  feeds.py [--hours 24]

One tab-separated line per story, newest first within each group:
  published (UTC) <TAB> source <TAB> title <TAB> link [<TAB> comments link]
Feeds that fail are listed at the end; the rest still print.
"""
import argparse
import email.utils
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

PER_FEED = 20
HN_MIN_POINTS = 100
HN_LIMIT = 15

# (group, source, url)
FEEDS = [
    ("Finance", "CBC", "https://www.cbc.ca/webfeed/rss/rss-business"),
    ("Finance", "Global News", "https://globalnews.ca/money/feed/"),
    ("Finance", "MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_topstories"),
    ("Politics: Canada", "CBC", "https://www.cbc.ca/webfeed/rss/rss-politics"),
    ("Politics: Canada", "Global News", "https://globalnews.ca/politics/feed/"),
    ("Politics: Japan", "The Japan Times", "https://www.japantimes.co.jp/feed/"),
    ("Politics: USA", "PBS News", "https://www.pbs.org/newshour/feeds/rss/politics"),
    ("Politics: Brazil", "Agência Brasil", "https://agenciabrasil.ebc.com.br/en/rss/ultimasnoticias/feed.xml"),
    ("Politics: Brazil", "g1", "https://g1.globo.com/rss/g1/politica/"),
    ("Politics: World", "France 24", "https://www.france24.com/en/rss"),
    ("Tech: Cloud", "AWS", "https://aws.amazon.com/about-aws/whats-new/recent/feed/"),
    ("Tech: Cloud", "AWS News Blog", "https://aws.amazon.com/blogs/aws/feed/"),
    ("Tech: Cloud", "Azure", "https://www.microsoft.com/releasecommunications/api/v2/azure/rss"),
    ("Tech: Cloud", "Google Cloud", "https://cloudblog.withgoogle.com/rss/"),
    ("Tech: Cloud", "Kubernetes", "https://kubernetes.io/feed.xml"),
    ("Tech: Security", "BleepingComputer", "https://www.bleepingcomputer.com/feed/"),
    ("Science", "ScienceDaily", "https://www.sciencedaily.com/rss/top/science.xml"),
    ("Pop Culture: Movies", "Variety", "https://variety.com/v/film/feed/"),
    ("Pop Culture: Comics", "The Beat", "https://www.comicsbeat.com/feed/"),
    ("Pop Culture: Comics", "Bleeding Cool", "https://bleedingcool.com/comics/feed/"),
    ("Pop Culture: Games", "Gematsu", "https://www.gematsu.com/feed"),
]
ATOM = "{http://www.w3.org/2005/Atom}"


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "news-feed-reader/1.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read(10_000_000)


def clean(text):
    text = html.unescape(re.sub(r"<[^>]+>", "", text or ""))
    return " ".join(text.split())


def parse_date(text):
    text = (text or "").strip()
    try:
        date = email.utils.parsedate_to_datetime(text)
    except (TypeError, ValueError):
        try:
            date = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return None
    return (date if date.tzinfo else date.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)


def parse_feed(data):
    """Yield (date, title, link) from RSS or Atom. Undated entries are dropped."""
    if b"<!ENTITY" in data:
        raise ValueError("feed declares XML entities")
    root = ET.fromstring(data.strip())
    for item in root.iter("item"):
        date = parse_date(item.findtext("pubDate"))
        title, link = clean(item.findtext("title")), (item.findtext("link") or "").strip()
        if date and title and link:
            yield date, title, link
    for entry in root.iter(ATOM + "entry"):
        date = parse_date(entry.findtext(ATOM + "published") or entry.findtext(ATOM + "updated"))
        title = clean(entry.findtext(ATOM + "title"))
        link = next((l.get("href") for l in entry.iter(ATOM + "link")
                     if l.get("rel", "alternate") == "alternate" and l.get("href")), None)
        if date and title and link:
            yield date, title, link


def recent(entries, since, now):
    return sorted((e for e in entries if since <= e[0] <= now + timedelta(hours=1)),
                  key=lambda e: e[0], reverse=True)


def parse_hn(data):
    """Return (date, title, link, comments, points), highest points first."""
    stories = []
    for hit in json.loads(data)["hits"]:
        comments = f"https://news.ycombinator.com/item?id={hit['objectID']}"
        stories.append((datetime.fromtimestamp(hit["created_at_i"], timezone.utc),
                        clean(hit["title"]), hit.get("url") or comments, comments, hit["points"]))
    return sorted(stories, key=lambda s: s[4], reverse=True)[:HN_LIMIT]


def hn_url(since):
    return ("https://hn.algolia.com/api/v1/search?tags=story&hitsPerPage=100&numericFilters="
            f"created_at_i%3E{int(since.timestamp())},points%3E{HN_MIN_POINTS}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hours", type=float, default=24)
    now = datetime.now(timezone.utc)
    since = now - timedelta(hours=parser.parse_args().hours)

    def load(job):
        url, parse = job
        try:
            return parse(get(url)), None
        except Exception as error:  # one bad feed must not stop the others
            return [], f"{url}: {error}"

    jobs = [(url, lambda data: recent(parse_feed(data), since, now)) for _, _, url in FEEDS]
    jobs.append((hn_url(since), parse_hn))
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(load, jobs))

    group_shown = None
    for (group, source, _), (entries, error) in zip(FEEDS, results):
        if group != group_shown:
            print(f"\n## {group}")
            group_shown = group
        for date, title, link in entries[:PER_FEED]:
            print(f"{date:%Y-%m-%d %H:%M}\t{source}\t{title}\t{link}")
        if not entries and not error:
            print(f"({source}: nothing in this window)")
    print("\n## Tech: Hacker News (by points)")
    for date, title, link, comments, points in results[-1][0]:
        print(f"{date:%Y-%m-%d %H:%M}\tHacker News, {points} points\t{title}\t{link}\t{comments}")
    errors = [error for _, error in results if error]
    if errors:
        print("\n## Failed feeds\n" + "\n".join(errors))
    return 1 if len(errors) == len(jobs) else 0


if __name__ == "__main__":
    sys.exit(main())
