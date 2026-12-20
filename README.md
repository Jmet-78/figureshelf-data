# Figure Shelf data

The release feed for the Figure Shelf collector app. The app downloads `feed.json` each time it opens, so new and upcoming figures show up without an app update.

- **Released figures** the app's built-in catalog doesn't have yet join the checklist.
- **Announced figures** show under "Coming soon" until their release date, then move into the checklist on that day.

## Rules
- Add a figure as soon as any of these shows it exists:
  - the maker's own announcement or product page (Nintendo, Capcom, FromSoftware, ...);
  - a pre-order or product listing at a major retailer (My Nintendo Store, GameStop, Best Buy, Target, Walmart, Amazon sold by Amazon), even with no date yet;
  - reputable gaming press reporting an official reveal, such as a Nintendo Direct (Game Informer, IGN, Nintendo Life, Gematsu, Nintendo Wire, Polygon).
- Never: leaks, rumors, datamines, insider posts, fan wikis or forum posts on their own.
- No date yet: use `releaseWindow` in the source's words ("2027", "Spring 2027"). Placeholder dates like December 31 are ignored. When the game's launch date is official and the source says the amiibo launches with it, use that date.
- Totaku: only figures confirmed on sale (status `released`), because that line shadow-drops and rarely announces.
- Every item links its `source`: the figure's own page, never a line-up or category page. Prefer the maker's store page (My Nintendo Store) when it exists.
- `links` lists the same figure's own product page at other major retailers (Best Buy, GameStop, Target, Walmart, Amazon sold by Amazon), one per store. The app shows a button for each.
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
    "source": "https://... (the figure's own page)",
    "links": ["https://... (other stores' pages for this figure)"],
    "formerIDs": ["feed-old-placeholder"]
  }]
}
```
Run `python3 tools/validate_feed.py feed.json --previous <the feed before your change>` before committing. It checks the format, that sources are known stores, makers or press sites, that `links` are one product page per known store (not search or list pages), dates are sane, and that no figure was dropped or renamed without `formerIDs`.

## Publishing
The release check (a cloud task, 7am/11am/3pm/7pm ET) commits straight to `main` once the validator passes, so changes reach the app within hours. It opens a pull request instead when the validator fails, the push to `main` is refused, a change rests only on press coverage, or it would add or change a Totaku figure.

Figure names and dates are facts from public announcements. No images are stored here.
