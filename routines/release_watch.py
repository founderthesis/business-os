#!/usr/bin/env python3
"""Release watch (Akshay, 29 Nov): YouTube is the source of truth for "released".

Reads the public RSS feed of each show's channel (no login, no connector) and
prints the latest videos as JSON: show, video id, url, title, published (UTC and
IST date), and whether it is a full episode: not a short (the feed's link says
/shorts/) and not a trailer. The wake chat matches them to Episodes that are
not yet Published and sets Status Published, Actual release, YouTube and
YouTube title. Matching is the chat's job; this script only reads.

Usage: python3 -I routines/release_watch.py [--days 10]
"""
import argparse, datetime as dt, json, re, sys, urllib.request

CHANNELS = {
    "Founder Thesis": "UChwUqkuczHA_d-TV3n0LN9w",
    "un#": "UCUpoO0HcLva66nw_WpIwgSA",
    "Built to Share": "UCy8YYS3hEk4zdmdoD5TOsDg",
    "Human by Design": "UC0WiEYHslsxR_gvPiAWfBAg",
}
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def fetch(cid):
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def parse(xml):
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        vid = re.search(r"<yt:videoId>(.*?)</yt:videoId>", e).group(1)
        title = re.search(r"<title>(.*?)</title>", e, re.S).group(1)
        title = (title.replace("&amp;", "&").replace("&#39;", "'").replace("&quot;", '"')
                 .replace("&lt;", "<").replace("&gt;", ">"))
        link = re.search(r'<link rel="alternate" href="(.*?)"', e)
        is_short = bool(link and "/shorts/" in link.group(1))
        pub = dt.datetime.fromisoformat(re.search(r"<published>(.*?)</published>", e).group(1))
        out.append({"video_id": vid, "url": f"https://www.youtube.com/watch?v={vid}", "title": title,
                    "published_utc": pub.astimezone(dt.timezone.utc).isoformat(),
                    "release_date_ist": pub.astimezone(IST).date().isoformat(),
                    "is_short": is_short,
                    "looks_like_episode": not is_short and not title.lower().startswith("trailer")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=10)
    a = ap.parse_args()
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.days)
    result, errors = [], []
    for show, cid in CHANNELS.items():
        try:
            for v in parse(fetch(cid)):
                if dt.datetime.fromisoformat(v["published_utc"]) >= cutoff:
                    result.append(dict(v, show=show))
        except Exception as ex:  # one channel down never hides the others
            errors.append(f"{show}: {ex}")
    print(json.dumps({"videos": sorted(result, key=lambda v: v["published_utc"], reverse=True),
                      "errors": errors}, indent=1, ensure_ascii=False))
    sys.exit(1 if errors and not result else 0)


if __name__ == "__main__":
    main()
