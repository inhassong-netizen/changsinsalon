"""서브스택 RSS를 읽어 웹사이트용 substack.json을 만든다."""
import datetime
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://sideby.substack.com/feed"
SEOUL = datetime.timezone(datetime.timedelta(hours=9))


def text(item, tag):
    raw = item.findtext(tag) or ""
    return html.unescape(re.sub(r"<[^>]+>", "", raw)).strip()


req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0 (compatible; RSS reader)"})
with urllib.request.urlopen(req, timeout=30) as res:
    channel = ET.fromstring(res.read()).find("channel")

posts = [
    {
        "title": text(item, "title"),
        "url": text(item, "link"),
        "date": parsedate_to_datetime(item.findtext("pubDate")).astimezone(SEOUL).strftime("%Y.%m.%d"),
        "summary": text(item, "description")[:200],
    }
    for item in channel.findall("item")[:6]
]

with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump({"posts": posts}, f, ensure_ascii=False, indent=1)
print(f"{len(posts)} posts")
