#!/usr/bin/env python3
"""Render a Jocasta digest (JSON) and send it to Telegram. Standard library only.

  send.py digest.json --dry-run   validate and print the messages, send nothing
  send.py digest.json             send (needs TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)

Digest: {"date": "YYYY-MM-DD", "note": "optional",
         "sections": [{"title": "...", "items": [{"title", "url", "source"}]}]}
"""
import html
import json
import os
import sys
import urllib.error
import urllib.request
from urllib.parse import urlsplit

LIMIT = 4096  # Telegram's cap; counting markup too keeps us safely below it


def render(digest):
    """Return a list of HTML messages, split only between lines."""
    lines = [f"<b>Jocasta News · {html.escape(digest['date'])}</b>"]
    seen = set()
    for section in digest["sections"]:
        rows = []
        for item in section["items"]:
            url = item["url"].strip()
            parts = urlsplit(url)
            if parts.scheme not in ("http", "https") or not parts.netloc:
                raise ValueError(f"bad link for {item['title']!r}: {url!r}")
            if not parts.path.strip("/") and not parts.query:
                raise ValueError(f"link is a homepage, not a story: {url}")
            if url in seen:
                raise ValueError(f"duplicate link: {url}")
            seen.add(url)
            rows.append(
                f'• <a href="{html.escape(url)}">{html.escape(item["title"].strip())}</a>'
                f" ({html.escape(item['source'].strip())})"
            )
        if rows:
            lines += ["", f"<b>{html.escape(section['title'])}</b>", *rows]
    if not seen:
        raise ValueError("digest has no items")
    if digest.get("note"):
        lines += ["", f"<i>{html.escape(digest['note'])}</i>"]

    messages, current = [], ""
    for line in lines:
        if len(line) > LIMIT:
            raise ValueError("a single line exceeds Telegram's message limit")
        if len(current) + 1 + len(line) > LIMIT:
            messages.append(current.strip())
            current = ""
        current += "\n" + line
    messages.append(current.strip())
    return messages


def send(token, chat_id, text):
    body = json.dumps({
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "link_preview_options": {"is_disabled": True},
    }).encode()
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")[:300]
        raise RuntimeError(f"HTTP {error.code}: {detail}".replace(token, "***")) from None
    except Exception as error:  # the token is in the URL: never show a traceback
        raise RuntimeError(str(error).replace(token, "***")) from None


def main(argv):
    paths = [a for a in argv if a != "--dry-run"]
    if len(paths) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with open(paths[0], encoding="utf-8") as handle:
            messages = render(json.load(handle))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"invalid digest: {error!r}", file=sys.stderr)
        return 2
    if "--dry-run" in argv:
        print("\n\n--- next message ---\n\n".join(messages))
        return 0
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    missing = [n for n, v in (("TELEGRAM_BOT_TOKEN", token), ("TELEGRAM_CHAT_ID", chat_id)) if not v]
    if missing:
        print("not sent, missing: " + ", ".join(missing), file=sys.stderr)
        return 3
    for number, message in enumerate(messages, 1):
        try:
            send(token, chat_id, message)
        except RuntimeError as error:
            print(f"failed on message {number} of {len(messages)}: {error}", file=sys.stderr)
            return 1
    print(f"sent {len(messages)} message(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
