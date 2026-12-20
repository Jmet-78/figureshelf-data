#!/usr/bin/env python3
"""Checks feed.json before it goes live. Run: python3 tools/validate_feed.py feed.json"""
import datetime
import json
import re
import sys

LINES = {"amiibo", "disneyInfinity", "totaku"}
STATUSES = {"announced", "preorder", "released"}
KINDS = {"figure", "card", "band", "yarn", "block"}


def date_ok(value):
    try:
        datetime.date.fromisoformat(value)
        return re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is not None
    except (TypeError, ValueError):
        return False


def main(path):
    errors = []
    feed = json.load(open(path))
    if feed.get("version") != 1:
        errors.append("version must be 1")
    if not date_ok(feed.get("updated")):
        errors.append("updated must be yyyy-mm-dd")

    series_ids = set()
    for s in feed.get("series", []):
        where = f"series {s.get('id')!r}"
        if not s.get("id") or not s.get("name"):
            errors.append(f"{where}: needs id and name")
        if s.get("line") not in LINES:
            errors.append(f"{where}: line must be one of {sorted(LINES)}")
        if s.get("line") in ("totaku", "disneyInfinity") and not str(s.get("id", "")).startswith(("totaku-", "infinity-")):
            errors.append(f"{where}: Totaku and Disney Infinity series ids start with totaku- / infinity-")
        if "color" in s and not re.fullmatch(r"#[0-9A-Fa-f]{6}", s["color"]):
            errors.append(f"{where}: color must be #RRGGBB")
        if s.get("id") in series_ids:
            errors.append(f"{where}: duplicate id")
        series_ids.add(s.get("id"))

    seen = set()
    for item in feed.get("items", []):
        iid = item.get("id")
        where = f"item {iid!r}"
        if not iid or not item.get("name") or not item.get("seriesID"):
            errors.append(f"{where}: needs id, name and seriesID")
        if iid in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(iid)
        if iid and not (iid.startswith("feed-") or re.fullmatch(r"[0-9a-f]{16}", iid)):
            errors.append(f"{where}: id is a lowercase 16-hex amiibo ID or a feed- placeholder")
        if item.get("line") not in LINES:
            errors.append(f"{where}: line must be one of {sorted(LINES)}")
        status = item.get("status", "released")
        if status not in STATUSES:
            errors.append(f"{where}: status must be one of {sorted(STATUSES)}")
        if item.get("line") == "totaku" and status != "released":
            errors.append(f"{where}: Totaku figures go in only once confirmed on sale (status released)")
        if item.get("kind", "figure") not in KINDS:
            errors.append(f"{where}: kind must be one of {sorted(KINDS)}")
        if "releaseDate" in item and not date_ok(item["releaseDate"]):
            errors.append(f"{where}: releaseDate must be yyyy-mm-dd")
        if status != "released" and not item.get("releaseDate") and not item.get("releaseWindow"):
            errors.append(f"{where}: announced figures need releaseDate or releaseWindow")
        if not str(item.get("source", "")).startswith("https://"):
            errors.append(f"{where}: source must be an https link to the announcement or listing")
        links = item.get("links", [])
        if not isinstance(links, list) or not all(isinstance(l, str) and l.startswith("https://") for l in links):
            errors.append(f"{where}: links must be a list of https store pages")
        for old in item.get("formerIDs", []):
            if not isinstance(old, str) or old == iid:
                errors.append(f"{where}: formerIDs must be other ids")

    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print(f"OK: {len(feed.get('series', []))} series, {len(feed.get('items', []))} items")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "feed.json")
