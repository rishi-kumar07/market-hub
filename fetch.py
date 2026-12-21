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
    items, names = {}, list(cfg["people"]) + list(cfg["assets"])
    for name, query in {**cfg["people"], **cfg["assets"]}.items():
        try:
            found = sorted(get(query), key=lambda x: x["time"], reverse=True)[:40]
        except Exception as e:
            print("Failed:", name, e)
            continue
        for x in found:
            items.setdefault(x["link"], {**x, "tags": []})["tags"].append(name)
        time.sleep(1)
    if not items:
        raise SystemExit("No news fetched; keeping the last published site.")
    # also tag any name mentioned in the headline
    for x in items.values():
        for n in names:
            if n not in x["tags"] and re.search(rf"\b{re.escape(n)}\b", x["title"], re.I):
                x["tags"].append(n)
    json.dump({"updated": datetime.now(timezone.utc).isoformat(),
               "people": list(cfg["people"]), "assets": list(cfg["assets"]),
               "items": sorted(items.values(), key=lambda x: x["time"], reverse=True)},
              open("data.json", "w"))
    print("Saved", len(items), "items")

if __name__ == "__main__":
    main()
