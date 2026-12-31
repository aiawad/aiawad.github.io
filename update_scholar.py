#!/usr/bin/env python3
"""Refresh scholar-stats.json from the Google Scholar profile.

Two back ends:
  1. SerpApi (recommended, reliable): set the SERPAPI_KEY environment variable.
  2. scholarly (free, but Google often blocks automated requests from cloud servers).

If both fail, the existing scholar-stats.json is left untouched and the script exits with an error,
so the website keeps showing the last good numbers.
"""
import json, os, sys, datetime, urllib.parse, urllib.request

AUTHOR_ID = "-JinZTsAAAAJ"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scholar-stats.json")


def via_serpapi(key):
    base = "https://serpapi.com/search.json"
    def call(**kw):
        q = urllib.parse.urlencode(dict(engine="google_scholar_author", author_id=AUTHOR_ID, hl="en", api_key=key, **kw))
        with urllib.request.urlopen(base + "?" + q, timeout=60) as r:
            return json.load(r)
    first = call(num=100, start=0)
    table = first["cited_by"]["table"]
    def pick(name):
        for row in table:
            if name in row:
                d = row[name]
                return d["all"] if isinstance(d, dict) else d
        raise KeyError(name)
    count = len(first.get("articles", []))
    start = 100
    while len(first.get("articles", [])) == 100 and start < 2000:
        page = call(num=100, start=start)
        arts = page.get("articles", [])
        count += len(arts)
        if len(arts) < 100:
            break
        start += 100
        first = {"articles": arts}
    return dict(citations=pick("citations"), h_index=pick("h_index"), i10_index=pick("i10_index"), publications=count)


def via_scholarly():
    from scholarly import scholarly
    a = scholarly.search_author_id(AUTHOR_ID)
    a = scholarly.fill(a, sections=["indices", "publications"])
    return dict(citations=a["citedby"], h_index=a["hindex"], i10_index=a["i10index"], publications=len(a["publications"]))


def main():
    key = os.environ.get("SERPAPI_KEY")
    try:
        data = via_serpapi(key) if key else via_scholarly()
    except Exception as e:
        print("Update failed, keeping the previous file:", repr(e), file=sys.stderr)
        sys.exit(1)
    for k in ("citations", "h_index", "i10_index", "publications"):
        if not isinstance(data.get(k), int) or data[k] <= 0:
            print("Unexpected value for", k, data, file=sys.stderr)
            sys.exit(1)
    data["updated"] = datetime.date.today().isoformat()
    data["source"] = "Google Scholar (scholar.google.com/citations?user=" + AUTHOR_ID + ")"
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print("Wrote", OUT, data)


if __name__ == "__main__":
    main()
