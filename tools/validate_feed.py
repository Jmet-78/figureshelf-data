#!/usr/bin/env python3
"""Checks feed.json before it goes live.

Run: python3 tools/validate_feed.py feed.json [--previous old-feed.json]
With --previous (the live feed before your change), it also checks that no figure was
dropped and no id changed without its old id in formerIDs.
"""
import datetime
import json
import re
import sys

LINES = {"amiibo", "disneyInfinity", "totaku"}
STATUSES = {"announced", "preorder", "released"}
KINDS = {"figure", "card", "band", "yarn", "block"}
STORES = {"nintendo.com": "Nintendo", "bestbuy.com": "Best Buy", "gamestop.com": "GameStop",
          "target.com": "Target", "walmart.com": "Walmart", "amazon.com": "Amazon"}
# Sources other than stores: makers and reputable press. Add a site here only by hand.
SOURCES = set(STORES) | {
    "capcom.com", "capcom-games.com", "sega.com", "square-enix.com", "square-enix-games.com",
    "fromsoftware.jp", "bandainamcoent.com", "konami.com", "atlus.com", "pokemon.com",
    "gameinformer.com", "ign.com", "nintendolife.com", "gematsu.com", "nintendowire.com",
    "polygon.com", "eurogamer.net", "siliconera.com", "totaku.com", "geeknet.com",
}


def site(url):
    """The registered domain of an https URL ("www.nintendo.com" -> "nintendo.com"), else None."""
    m = re.fullmatch(r"https://([^/?#]+)(?:[/?#].*)?", str(url))
    if not m:
        return None
    host = m.group(1).lower().split(":")[0]
    for known in SOURCES:
        if host == known or host.endswith("." + known):
            return known
    return host


def date_ok(value):
    try:
        datetime.date.fromisoformat(value)
        return re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is not None
    except (TypeError, ValueError):
        return False


def main(path, previous=None):
    errors = []
    today = datetime.date.today()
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
        elif "releaseDate" in item:
            day = datetime.date.fromisoformat(item["releaseDate"])
            if not (datetime.date(2014, 1, 1) <= day <= today.replace(year=today.year + 3)):
                errors.append(f"{where}: releaseDate {day} is out of range")
            if status == "released" and day > today:
                errors.append(f"{where}: released, but releaseDate {day} is in the future")
        if status != "released" and not item.get("releaseDate") and not item.get("releaseWindow"):
            errors.append(f"{where}: announced figures need releaseDate or releaseWindow")
        source_site = site(item.get("source", ""))
        if source_site is None:
            errors.append(f"{where}: source must be an https link to the announcement or listing")
        elif source_site not in SOURCES:
            errors.append(f"{where}: source site {source_site} is not a known store, maker or press site")
        links = item.get("links", [])
        if not isinstance(links, list):
            errors.append(f"{where}: links must be a list")
            links = []
        stores = {source_site}
        for link in links:
            store = site(link)
            if store not in STORES:
                errors.append(f"{where}: link {link!r} is not an https page at a known store")
            elif store in stores:
                errors.append(f"{where}: more than one link for {STORES[store]}")
            stores.add(store)
            if re.search(r"/(search|s|c|site/searchpage\.jsp|line-up)(/|\?|$)", str(link)) or "searchTerm=" in str(link):
                errors.append(f"{where}: link {link!r} looks like a search or list page, not the figure's own page")
        for old in item.get("formerIDs", []):
            if not isinstance(old, str) or old == iid:
                errors.append(f"{where}: formerIDs must be other ids")

    names = [i.get("name") for i in feed.get("items", [])]
    for name in {n for n in names if names.count(n) > 1}:
        errors.append(f"name {name!r} is used twice")

    if previous:
        old = json.load(open(previous))
        now_ids = seen | {f for i in feed.get("items", []) for f in i.get("formerIDs", [])}
        for item in old.get("items", []):
            if item.get("id") not in now_ids:
                errors.append(f"item {item.get('id')!r} ({item.get('name')}) was removed or renamed without formerIDs")
        for s_old in old.get("series", []):
            if s_old.get("id") not in series_ids:
                errors.append(f"series {s_old.get('id')!r} was removed")

    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print(f"OK: {len(feed.get('series', []))} series, {len(feed.get('items', []))} items")


if __name__ == "__main__":
    args = sys.argv[1:]
    prev = None
    if "--previous" in args:
        i = args.index("--previous")
        prev = args[i + 1]
        del args[i:i + 2]
    main(args[0] if args else "feed.json", prev)
