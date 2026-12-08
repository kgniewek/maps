"""
Builds data.csv from the map folders that contain a map.csv.

Two ways to use it, same file:
- private site: put it in app/ next to the data/ folder (app/data/<name>/map.csv), writes app/data.csv
- public GitHub repo: put it in the repo root (<name>/map.csv, or <Category>/<name>/map.csv), writes data.csv there
Run it from anywhere:
    python build_index.py

Columns written: name, markers, start, end, category, description, routes, image
- name:      the folder name
- markers:   rows in map.csv with a valid lat and lng
- start:     the earliest date found in the start and end columns
- end:       the latest date found in the start and end columns
- category / description: left empty for new maps. If data.csv already exists,
  whatever you typed there is kept when the script runs again.
- routes:    "yes" if the folder also has a routes.csv
- image:     the one picture of the map, so the gallery never has to open the README:
             the first web picture (https link) in README.md, badges skipped; if there is
             none, a picture file named in it, else cover.webp if the folder has one.
If maps sit in Category/Name folders, the category is taken from the outer folder.
"""

import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data" if (HERE / "data").is_dir() else HERE
OUT = HERE / "data.csv"
FIELDS = ["name", "markers", "start", "end", "category", "description", "routes", "image"]
SKIP_DIRS = {"node_modules", "app", "public", "src"}
BADGE = re.compile(r"shields\.io|badgen\.net|badge\.fury\.io|/badges?/", re.I)
IMG_MD = re.compile(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)")
IMG_REF = re.compile(r"!\[[^\]]*\]\[([^\]]+)\]")
IMG_BARE = re.compile(r"https?://[^\s)\]>\"']+\.(?:jpe?g|png|webp|gif|avif)(?:\?[^\s)\]>\"']*)?", re.I)
IMG_HTML = re.compile(r"<img\b[^>]*?\bsrc\s*=\s*[\"']([^\"']+)[\"']", re.I)

# 4-digit years, optional minus for BCE (-0044-03-15), optional month and day
DATE_RE = re.compile(r"^\s*(-?\d{1,4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?")


def date_key(text):
    """(year, month, day) for sorting, or None. Year-only dates get month 0, day 0."""
    m = DATE_RE.match(text or "")
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or 0), int(m.group(3) or 0)


def to_float(text):
    try:
        return float(str(text).strip().replace(",", "."))
    except ValueError:
        return None


def read_map(csv_path):
    """Returns (markers, earliest, latest). earliest and latest are (key, original_text) or None."""
    markers = 0
    dates = []
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        for raw in csv.DictReader(f):
            row = {k.strip().lower(): (v or "").strip() for k, v in raw.items() if k is not None and isinstance(v, (str, type(None)))}
            lat, lng = to_float(row.get("lat")), to_float(row.get("lng"))
            if lat is not None and lng is not None and abs(lat) <= 90 and abs(lng) <= 180:
                markers += 1
            for col in ("start", "end"):
                key = date_key(row.get(col, ""))
                if key:
                    dates.append((key, DATE_RE.match(row[col]).group(0).strip()))
    if not dates:
        return markers, None, None
    return markers, min(dates), max(dates)


def find_image(folder):
    """First web picture (https link) in README.md, badges skipped; else a picture file named in it; else cover.webp."""
    readme = folder / "README.md"
    text = ""
    if readme.is_file():
        try:
            text = re.sub(r"<!--[\s\S]*?-->", "", readme.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError):
            text = ""
    refs = {m.group(1).lower(): m.group(2) for m in re.finditer(r"^\s*\[([^\]]+)\]:\s*<?(\S+?)>?(?:\s|$)", text, re.M)}
    found = [(m.start(), m.group(1)) for m in IMG_MD.finditer(text)]
    found += [(m.start(), m.group(1)) for m in IMG_HTML.finditer(text)]
    found += [(m.start(), refs[m.group(1).lower()]) for m in IMG_REF.finditer(text) if m.group(1).lower() in refs]
    found += [(m.start(), m.group(0)) for m in IMG_BARE.finditer(text)]
    urls = [u.strip() for _, u in sorted(found) if not BADGE.search(u)]
    web = [u for u in urls if re.match(r"https?://", u, re.I)]
    if web:
        return web[0]
    if urls:
        return urls[0]
    return "cover.webp" if (folder / "cover.webp").is_file() else ""


def find_maps():
    """(category, folder) for every folder with a map.csv: directly in DATA_DIR, or one level deeper (Category/Name)."""
    out = []
    for p in sorted(DATA_DIR.iterdir(), key=lambda p: p.name.lower()):
        if not p.is_dir() or p.name.startswith(".") or p.name in SKIP_DIRS:
            continue
        if (p / "map.csv").is_file():
            out.append(("", p))
            continue
        subs = [q for q in sorted(p.iterdir(), key=lambda q: q.name.lower()) if q.is_dir() and not q.name.startswith(".")]
        found = [q for q in subs if (q / "map.csv").is_file()]
        if found:
            out.extend((p.name, q) for q in found)
        elif DATA_DIR != HERE:
            print(f"SKIPPED (no map.csv): {p.name}")
    return out


def read_old():
    """category and description you already filled in, so a new run does not erase them."""
    if not OUT.exists():
        return {}
    with open(OUT, newline="", encoding="utf-8-sig") as f:
        return {
            (r.get("name") or "").strip(): {"category": r.get("category", ""), "description": r.get("description", "")}
            for r in csv.DictReader(f)
        }


def main():
    if not DATA_DIR.is_dir():
        sys.exit(f"Folder not found: {DATA_DIR}")

    old = read_old()
    rows = []
    for outer, folder in find_maps():
        csv_path = folder / "map.csv"
        try:
            markers, first, last = read_map(csv_path)
        except (OSError, csv.Error, UnicodeDecodeError) as e:
            print(f"SKIPPED (cannot read map.csv: {e}): {folder.name}")
            continue
        if not markers:
            print(f"WARNING: no valid markers in {folder.name}")
        if not first:
            print(f"WARNING: no dates in {folder.name}")
        kept = old.get(folder.name, {})
        rows.append(
            {
                "name": folder.name,
                "markers": markers,
                "start": first[1] if first else "",
                "end": last[1] if last else "",
                "category": kept.get("category", "") or outer,
                "description": kept.get("description", ""),
                "routes": "yes" if (folder / "routes.csv").is_file() else "",
                "image": find_image(folder),
            }
        )

    names = {r["name"] for r in rows}
    for gone in sorted(set(old) - names):
        print(f"REMOVED from data.csv (folder no longer exists): {gone}")

    # utf-8-sig so Excel shows non-English letters correctly; strip the BOM if you ever read it without a CSV parser
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    todo = sum(1 for r in rows if not r["category"] or not r["description"])
    print(f"Wrote {len(rows)} maps to {OUT}. {todo} still need a category or description.")


if __name__ == "__main__":
    main()
