import json, re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

def parse(xml):
    for i in ET.fromstring(xml).iter("item"):
        try:
            when = parsedate_to_datetime(i.findtext("pubDate")).astimezone(timezone.utc)
        except (TypeError, ValueError):
            continue
        yield {"title": i.findtext("title", ""), "link": i.findtext("link", ""),
               "source": i.findtext("source", ""), "time": when.isoformat()}

def get(query):
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": query + " when:7d", "hl": "en-IN", "gl": "IN", "ceid": "IN:en"})
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return list(parse(r.read()))

def main():
    cfg = json.load(open("config.json"))
    queries = {}
    for kind in ("assets", "people"):
        for group in cfg[kind].values():
            queries.update(group)
    items, failed = {}, 0
    for name, query in queries.items():
        try:
            found = sorted(get(query), key=lambda x: x["time"], reverse=True)[:20]
        except Exception as e:
            print("Failed:", name, e)
            failed += 1
            found = []
        for x in found:
            items.setdefault(x["link"], {**x, "tags": []})["tags"].append(name)
        time.sleep(1.5)
    if failed > len(queries) / 2 or not items:
        raise SystemExit("Too many failures; keeping the last published site.")
    patterns = {n: re.compile(rf"(?<!\w){re.escape(n)}(?!\w)", re.I) for n in queries}
    for x in items.values():
        x["tags"] += [n for n, p in patterns.items() if n not in x["tags"] and p.search(x["title"])]
    json.dump({"updated": datetime.now(timezone.utc).isoformat(),
               "people": {g: list(v) for g, v in cfg["people"].items()},
               "assets": {g: list(v) for g, v in cfg["assets"].items()},
               "items": sorted(items.values(), key=lambda x: x["time"], reverse=True)},
              open("data.json", "w"), separators=(",", ":"))
    print("Saved", len(items), "items,", failed, "failed")

if __name__ == "__main__":
    main()
