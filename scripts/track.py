"""Weekly Tabletop Tactics sitemap tracker.

Downloads the sitemap index and every sitemap in it, then writes:
  data/raw/<date>/*.xml          raw copy of each sitemap
  data/urls/<date>.csv           every URL that week
  docs/data/latest_urls.csv      same, for the dashboard's download link
  docs/data/history.json         one entry per run, with URLs added/removed
  docs/data/factions.json        faction mentions in battle report URLs, by year
  docs/data/league_reports.json  every League report: date, URL, factions

Usage: python scripts/track.py [--source DIR] [--date YYYY-MM-DD]
  --source reads saved XML files from DIR instead of the web (for testing).
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from factions import INFO, match_factions  # noqa: E402

INDEX_URL = "https://tabletoptactics.tv/sitemap_index.xml"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36 tt-tracker")


def fetch(url, source=None):
    if source:
        with open(os.path.join(source, url.rsplit("/", 1)[-1]), "rb") as f:
            return f.read()
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/xml,text/xml,*/*"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # retry transient failures, then fail the run
            last = e
            time.sleep(5 * (attempt + 1))
    raise SystemExit(f"Failed to fetch {url}: {last}")


def locs(xml_bytes, tag):
    root = ET.fromstring(xml_bytes)
    out = []
    for el in root.iter(NS + tag):
        loc = el.find(NS + "loc")
        lm = el.find(NS + "lastmod")
        if loc is not None and loc.text:
            out.append((loc.text.strip(), (lm.text or "").strip() if lm is not None else ""))
    return out


REPORT_RX = re.compile(r"(battle|tactica|highlight|narrative|league|crusade)-reports?(-|$)")
VS_RX = re.compile(r"(^|-)(vs|versus)(-|$)")


def is_battle_report(slug, factions):
    """A battle report is a post whose slug names a report format (battle,
    tactica, highlight, narrative, league or crusade report), or a "vs" matchup
    that names at least one faction. Backstage episodes are excluded."""
    s = slug.lower()
    if "backstage" in s:
        return False
    return bool(REPORT_RX.search(s)) or (bool(VS_RX.search(s)) and bool(factions))


LEAGUE_RX = re.compile(r"(^|-)league(-|$)")


def is_league_report(slug):
    """A League game: the slug has the word "league" (not "leagues-of-votann")."""
    return bool(LEAGUE_RX.search(slug.lower().replace("leagues-of-votann", "")))


def content_type(sitemap_name):
    return re.sub(r"-sitemap\d*\.xml$", "", sitemap_name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source")
    ap.add_argument("--date", default=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"))
    a = ap.parse_args()
    date = a.date

    raw_dir = os.path.join(ROOT, "data", "raw", date)
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "data", "urls"), exist_ok=True)
    docs = os.path.join(ROOT, "docs", "data")
    os.makedirs(docs, exist_ok=True)

    # 1. Index and sitemaps
    idx = fetch(INDEX_URL, a.source)
    with open(os.path.join(raw_dir, "sitemap_index.xml"), "wb") as f:
        f.write(idx)
    sitemaps = [u for u, _ in locs(idx, "sitemap")]
    if not sitemaps:
        raise SystemExit("Sitemap index listed no sitemaps")

    rows = []
    for sm in sitemaps:
        name = sm.rsplit("/", 1)[-1]
        body = fetch(sm, a.source)
        with open(os.path.join(raw_dir, name), "wb") as f:
            f.write(body)
        for url, lastmod in locs(body, "url"):
            rows.append({"url": url, "lastmod": lastmod, "sitemap": name, "content_type": content_type(name)})
        if not a.source:
            time.sleep(1)  # be polite

    # de-duplicate, keeping first occurrence
    seen, uniq = set(), []
    for r in rows:
        if r["url"] not in seen:
            seen.add(r["url"])
            uniq.append(r)
    rows = uniq

    # 2. URL CSVs
    fields = ["url", "lastmod", "sitemap", "content_type"]
    for path in (os.path.join(ROOT, "data", "urls", f"{date}.csv"), os.path.join(docs, "latest_urls.csv")):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)

    # 3. History with changes since the previous run
    hist_path = os.path.join(docs, "history.json")
    history = json.load(open(hist_path)) if os.path.exists(hist_path) else []
    history = [h for h in history if h["date"] != date]  # re-running a day replaces it
    prev_urls = None
    prev = [h for h in history if h["date"] < date]
    if prev:
        prev_csv = os.path.join(ROOT, "data", "urls", f"{prev[-1]['date']}.csv")
        if os.path.exists(prev_csv):
            with open(prev_csv, encoding="utf-8") as f:
                prev_urls = {r["url"] for r in csv.DictReader(f)}
    cur_urls = {r["url"] for r in rows}
    added = sorted(cur_urls - prev_urls) if prev_urls is not None else []
    removed = sorted(prev_urls - cur_urls) if prev_urls is not None else []
    history.append({
        "date": date,
        "total": len(rows),
        "by_type": dict(Counter(r["content_type"] for r in rows).most_common()),
        "first_run": prev_urls is None,
        "added_count": len(added),
        "removed_count": len(removed),
        "added": added,
        "removed": removed,
    })
    history.sort(key=lambda h: h["date"])
    with open(hist_path, "w") as f:
        json.dump(history, f, indent=1)

    # 4. Faction mentions in battle report URLs, by publish year
    counts = defaultdict(int)
    years = set()
    battle_reports = 0
    battle_reports_40k = 0
    league = defaultdict(int)
    league_reports = defaultdict(int)
    league_list = []
    for r in rows:
        if r["content_type"] != "post":
            continue
        m = re.search(r"\.tv/(\d{4})/\d{2}/\d{2}/([^/]+)/?$", r["url"])
        if not m:
            continue
        year = int(m.group(1))
        years.add(year)
        facs = match_factions(m.group(2))
        if not is_battle_report(m.group(2), facs):
            continue
        battle_reports += 1
        if any(INFO[f]["game"] == "40K" for f in facs) or re.search(r"(^|-)(40k|40000)(-|$)", m.group(2).lower()):
            battle_reports_40k += 1
        is_league = is_league_report(m.group(2))
        if is_league:
            league_reports[year] += 1
            d = re.search(r"\.tv/(\d{4}/\d{2}/\d{2})/", r["url"]).group(1).replace("/", "-")
            league_list.append({"date": d, "url": r["url"], "slug": m.group(2), "factions": facs,
                                "groups": sorted({INFO[f]["group"] for f in facs})})
        for fac in facs:
            counts[(fac, year)] += 1
            if is_league:
                league[(fac, year)] += 1
    out = []
    for fac, info in INFO.items():
        for y in sorted(years):
            out.append({"faction": fac, "game": info["game"], "group": info["group"], "year": y,
                        "mentions": counts.get((fac, y), 0), "league": league.get((fac, y), 0)})
    with open(os.path.join(docs, "factions.json"), "w") as f:
        json.dump({"updated": date, "battle_reports": battle_reports, "battle_reports_40k": battle_reports_40k,
                   "league_reports": {str(y): league_reports[y] for y in sorted(league_reports)},
                   "rows": out}, f)

    league_list.sort(key=lambda x: (x["date"], x["url"]), reverse=True)
    with open(os.path.join(docs, "league_reports.json"), "w") as f:
        json.dump({"updated": date, "reports": league_list}, f, indent=1)

    total40k = sum(v for (fac, _), v in counts.items() if INFO[fac]["game"] == "40K")
    print(f"{date}: {len(rows)} URLs from {len(sitemaps)} sitemaps; "
          f"+{len(added)} / -{len(removed)} since last run; {battle_reports} battle reports; "
          f"40K faction mentions {total40k}")


if __name__ == "__main__":
    main()
