# Figure Shelf data

The release feed for the Figure Shelf collector app. The app downloads `feed.json` each time it opens, so new and upcoming figures show up without an app update.

- **Released figures** the app's built-in catalog doesn't have yet join the checklist.
- **Announced figures** show under "Coming soon" until their release date, then move into the checklist on that day.

## Rules
- Only officially announced figures: the maker's own announcement or product page, or a major retailer's pre-order listing. No leaks, rumors or datamines.
- Totaku: only figures confirmed on sale (status `released`), because that line rarely announces ahead.
- Every item links its `source`.
- Never change an `id` without listing the old one in `formerIDs`, so people's records follow it.

## Format
```json
{
  "version": 1,
  "updated": "yyyy-mm-dd",
  "series": [{ "id": "slug", "name": "Name", "line": "amiibo", "color": "#RRGGBB" }],
  "items": [{
    "id": "16-hex amiibo ID, or feed-<slug> until it's known",
    "name": "Name",
    "line": "amiibo | disneyInfinity | totaku",
    "seriesID": "an existing series id, or one from series above",
    "kind": "figure | card | band | yarn | block",
    "releaseDate": "yyyy-mm-dd (North America)",
    "releaseWindow": "2027 (when there's no date yet)",
    "status": "announced | preorder | released",
    "source": "https://...",
    "formerIDs": ["feed-old-placeholder"]
  }]
}
```
Run `python3 tools/validate_feed.py feed.json` before committing.

Figure names and dates are facts from public announcements. No images are stored here.
