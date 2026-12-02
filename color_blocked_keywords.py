"""Shade every Blogs row whose city Yellow Slate's CMS does not have yet.

    py color_blocked_keywords.py                       uses data/cities_not_in_crm.txt
    py color_blocked_keywords.py data/other.txt
    py color_blocked_keywords.py --dry-run

A missing city is the one hard stop in the pipeline: their add-area form cannot create a
city, so those keywords cannot run until Yellow Slate's team adds it (see
preflight_keywords.py). This marks them in the sheet so nobody picks one up by hand.

Re-run it after their team adds cities: it clears the shading off the whole tab first, so a
city dropped from the list goes back to white. Only cell colour is touched, never a value.
"""

import argparse
import sys

from check_cities import read_cities
from clients import sheet

RED = {"red": 0.96, "green": 0.80, "blue": 0.80}
WHITE = {"red": 1.0, "green": 1.0, "blue": 1.0}
LAST_COL = len(sheet.BLOG_HEADERS)


def _fill(sheet_id, row, colour):
    """repeatCell over one 1-based sheet row, columns A..K."""
    return {"repeatCell": {
        "range": {"sheetId": sheet_id, "startRowIndex": row - 1, "endRowIndex": row,
                  "startColumnIndex": 0, "endColumnIndex": LAST_COL},
        "cell": {"userEnteredFormat": {"backgroundColor": colour}},
        "fields": "userEnteredFormat.backgroundColor"}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="data/cities_not_in_crm.txt")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    cities = read_cities(args.path)
    if not cities:
        raise SystemExit(f"No cities found in {args.path}")
    wanted = {c.lower() for c in cities}

    ws = sheet.open_sheet().worksheet(sheet.BLOGS)
    rows = sheet.records(ws)
    hits = [r for r in rows if r["City"].strip().lower() in wanted]

    seen = {r["City"].strip().lower() for r in rows}
    unused = sorted(c for c in cities if c.lower() not in seen)

    by_city = {}
    for r in hits:
        by_city.setdefault(r["City"].strip(), []).append(r["Keyword"])
    for city in sorted(by_city):
        print(f"  {city:<20} {len(by_city[city]):>3} keywords")
    print(f"\n  {len(hits)} of {len(rows)} keywords blocked, across {len(by_city)} cities")
    if unused:
        print(f"  {len(unused)} cities on the list have no keyword in the sheet: "
              f"{', '.join(unused)}")

    if args.dry_run:
        return 0

    last = max((r["_row"] for r in rows), default=1)
    requests = [{"repeatCell": {
        "range": {"sheetId": ws.id, "startRowIndex": 1, "endRowIndex": last,
                  "startColumnIndex": 0, "endColumnIndex": LAST_COL},
        "cell": {"userEnteredFormat": {"backgroundColor": WHITE}},
        "fields": "userEnteredFormat.backgroundColor"}}]
    requests += [_fill(ws.id, r["_row"], RED) for r in hits]
    ws.spreadsheet.batch_update({"requests": requests})
    print(f"\n  shaded {len(hits)} rows in the {sheet.BLOGS} tab")
    return 0


if __name__ == "__main__":
    sys.exit(main())
