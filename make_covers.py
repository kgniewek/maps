#!/usr/bin/env python3
r"""
make_covers.py - makes a satellite cover.webp for every map folder, without a browser.

Optional helper. Put this file in the root of the repo and run it from a terminal:

    pip install pillow requests
    python make_covers.py                      # every folder under .\data that has map.csv / routes.csv
    python make_covers.py "C:\\path\\to\\maps"   # any other root folder (searched recursively)
    python make_covers.py --force              # redo covers that already exist
    python make_covers.py --only "Viking"      # only folders whose path contains this text
    python make_covers.py --no-labels          # satellite only, without place names

Makes a 640x360 WebP showing every place and route of the map as pins and lines.
Folders that already have a cover.webp are skipped unless you use --force.
Tiles come from Esri World Imagery (satellite) and Esri's place-name layer, and are cached in
.tile_cache next to this script. Imagery (c) Esri and its data providers: the covers keep the
licence of that imagery.
"""
import argparse
import csv
import io
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    import requests
    from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont
except ImportError:
    sys.exit('Missing packages. Run:  pip install pillow requests')

# ---------------------------------------------------------------- settings
OUT_NAME = 'cover.webp'          # file name written into each map folder
W, H = 640, 360                 # same 16:9 ratio, half the size (was 1280x720)
S = 0.6                          # pin / line scale (was 1.5 -> much smaller pins)
PAD_TL = (28, 46)                # left, top
PAD_BR = (28, 24)                # right, bottom
MAX_ZOOM = 16
QUALITY = 40                     # WebP quality 0-100 (was 82); lower = smaller file
GRAY = (229, 231, 235)
DEFAULT_MARKER, DEFAULT_LINE = '#2563eb', '#dc2626'
TILES = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
LABELS = 'https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}'
CACHE = Path(__file__).resolve().parent / '.tile_cache'
THREADS = 8

SESSION = requests.Session()
SESSION.headers['User-Agent'] = 'timemaps-cover-script/1.0'
_adapter = requests.adapters.HTTPAdapter(pool_connections=THREADS, pool_maxsize=THREADS * 2)
SESSION.mount('https://', _adapter)

# ---------------------------------------------------------------- csv reading
ALIASES = {
    'title': 'name', 'label': 'name', 'latitude': 'lat', 'lon': 'lng', 'long': 'lng', 'longitude': 'lng',
    'colour': 'color', 'emoji': 'icon', 'symbol': 'icon',
}
RESERVED = ['name', 'lat', 'lng', 'note', 'color', 'start', 'end', 'icon']


def canon(h):
    k = h.strip().lower()
    return ALIASES.get(k, k)


def read_rows(path):
    text = path.read_text(encoding='utf-8-sig', errors='replace')
    first = text.split('\n', 1)[0]
    delim = max([',', ';', '\t'], key=first.count)
    return [r for r in csv.reader(io.StringIO(text), delimiter=delim) if any(c.strip() for c in r)]


def num(v):
    try:
        return float(str(v).strip().replace(',', '.'))
    except ValueError:
        return math.nan


def valid(lat, lng):
    return math.isfinite(lat) and math.isfinite(lng) and abs(lat) <= 90 and abs(lng) <= 180


def pick_color(v, default):
    v = (v or '').strip()
    return v.lower() if len(v) == 7 and v[0] == '#' and all(c in '0123456789abcdefABCDEF' for c in v[1:]) else default


def graphemes(s):
    out = []
    for ch in s:
        o = ord(ch)
        if out and (
            ch in '\u200d\ufe0f\u20e3' or 0x1F3FB <= o <= 0x1F3FF or 0xE0020 <= o <= 0xE007F
            or out[-1].endswith('\u200d')
            or (len(out[-1]) == 1 and 0x1F1E6 <= ord(out[-1]) <= 0x1F1FF and 0x1F1E6 <= o <= 0x1F1FF)
        ):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def clean_icon(v):
    return ''.join(graphemes(''.join((v or '').split()))[:3])


def read_markers(path):
    rows = read_rows(path)
    if not rows:
        return []
    heads = [canon(h) for h in rows[0]]
    has_header = 'lat' in heads and 'lng' in heads
    if has_header:
        idx = {}
        for i, k in enumerate(heads):
            if k in RESERVED and k not in idx:
                idx[k] = i
        body = rows[1:]
    else:
        if len(rows[0]) < 3 or math.isnan(num(rows[0][1])) or math.isnan(num(rows[0][2])):
            return []
        idx = {k: i for i, k in enumerate(RESERVED)}
        body = rows
    out = []
    for r in body:
        cell = lambda k: r[idx[k]] if k in idx and idx[k] < len(r) else ''
        lat, lng = num(cell('lat')), num(cell('lng'))
        if valid(lat, lng):
            out.append(('marker', (lat, lng), pick_color(cell('color'), DEFAULT_MARKER), ''))  # icons/emojis ignored
    return out


def read_routes(path):
    rows = read_rows(path)
    if not rows:
        return []
    head = ['route' if canon(h) in ('route', 'line', 'path') else canon(h) for h in rows[0]]
    if not all(k in head for k in ('route', 'lat', 'lng')):
        return []
    c_name, c_lat, c_lng = head.index('route'), head.index('lat'), head.index('lng')
    c_col = head.index('color') if 'color' in head else None
    groups, current = {}, ''
    for r in rows[1:]:
        name = r[c_name].strip() if c_name < len(r) else ''
        if name:
            current = name
        lat = num(r[c_lat]) if c_lat < len(r) else math.nan
        lng = num(r[c_lng]) if c_lng < len(r) else math.nan
        if not current or not valid(lat, lng):
            continue
        g = groups.setdefault(current, {'path': [], 'color': ''})
        g['path'].append((lat, lng))
        if c_col is not None and c_col < len(r) and r[c_col].strip() and not g['color']:
            g['color'] = r[c_col]
    return [('line', g['path'], pick_color(g['color'], DEFAULT_LINE)) for g in groups.values() if len(g['path']) >= 2]


# ---------------------------------------------------------------- projection
def world(lat, lng, z):
    size = 256 * 2 ** z
    lat = max(-85.0511287798, min(85.0511287798, lat))
    x = (lng + 180) / 360 * size
    y = (0.5 - math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / (2 * math.pi)) * size
    return x, y


# ---------------------------------------------------------------- tiles
def fetch(layer, url, z, x, y):
    p = CACHE / layer / str(z) / str(x) / f'{y}.bin'
    if p.exists():
        return p.read_bytes()
    data = None
    for attempt in range(4):
        try:
            r = SESSION.get(url.format(z=z, x=x, y=y), timeout=20)
            if r.status_code == 200 and r.content:
                data = r.content
                break
            if r.status_code in (400, 404):
                data = b''
                break
        except requests.RequestException:
            pass
        time.sleep(1 + attempt)
    if data is None:
        return None
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return data


def background(tl_x, tl_y, z, use_labels):
    """Satellite (+ labels) picture of W x H pixels whose top-left is world pixel (tl_x, tl_y) at zoom z."""
    tz = max(0, min(19, math.ceil(z - 0.3)))
    k = 2 ** (z - tz)
    vx, vy, vw, vh = tl_x / k, tl_y / k, W / k, H / k
    n = 2 ** tz
    x0, x1 = math.floor(vx / 256), math.floor((vx + vw) / 256)
    y0, y1 = math.floor(vy / 256), math.floor((vy + vh) / 256)
    base = Image.new('RGB', ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), GRAY)
    lab = Image.new('RGBA', base.size, (0, 0, 0, 0)) if use_labels else None
    jobs = []
    for ty in range(y0, y1 + 1):
        if not 0 <= ty < n:
            continue
        for tx in range(x0, x1 + 1):
            jobs.append(('sat', TILES, tx, ty))
            if use_labels:
                jobs.append(('lab', LABELS, tx, ty))
    with ThreadPoolExecutor(THREADS) as ex:
        results = list(ex.map(lambda j: fetch(j[0], j[1], tz, j[2] % n, j[3]), jobs))
    for (layer, _, tx, ty), data in zip(jobs, results):
        if not data:
            continue
        try:
            im = Image.open(io.BytesIO(data))
            pos = ((tx - x0) * 256, (ty - y0) * 256)
            if layer == 'sat':
                base.paste(im.convert('RGB'), pos)
            else:
                im = im.convert('RGBA')
                lab.paste(im, pos, im)
        except Exception:
            pass
    if lab is not None:
        base.paste(lab, (0, 0), lab)
    box = (vx - x0 * 256, vy - y0 * 256, vx - x0 * 256 + vw, vy - y0 * 256 + vh)
    return base.resize((W, H), Image.LANCZOS, box=box)


# ---------------------------------------------------------------- fonts
def find_font(names, size):
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            continue
    return None


TEXT_FONTS = ['segoeuib.ttf', 'arialbd.ttf', 'DejaVuSans-Bold.ttf', 'Arial Bold.ttf']
EMOJI_FONTS = ['seguiemj.ttf', 'Apple Color Emoji.ttc', 'NotoColorEmoji.ttf']


# ---------------------------------------------------------------- drawing
def draw_pin(img, px, py, color, icon):
    ss = 3
    r = (16 if icon else 12) * S
    d = r * math.sqrt(2)
    cw = 2 * math.ceil(r + 10)
    ch = math.ceil(d + r) + 20
    ix, iy = math.floor(px), math.floor(py)
    tx, ty = cw // 2 + (px - ix), ch - 10 + (py - iy)
    cx, cy = tx, ty - d
    a = math.acos(r / d)
    pts = [(tx, ty)]
    steps = 64
    for i in range(steps + 1):
        t = math.pi / 2 + a + (2 * math.pi - 2 * a) * i / steps
        pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    big = [(x * ss, y * ss) for x, y in pts]

    shadow = Image.new('RGBA', (cw * ss, ch * ss), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon([(x, y + 1 * S * ss) for x, y in big], fill=(0, 0, 0, 89))
    shadow = shadow.filter(ImageFilter.GaussianBlur(2 * S * ss))

    layer = Image.new('RGBA', (cw * ss, ch * ss), (0, 0, 0, 0))
    g = ImageDraw.Draw(layer)
    rgb = ImageColor.getrgb(color)
    g.polygon(big, fill=rgb + (255,))
    g.line(big + [big[0]], fill=(255, 255, 255, 255), width=round(3 * S * ss), joint='curve')

    drawn = False
    if icon:
        n = len(graphemes(icon))
        size = {1: 16, 2: 13}.get(n, 11) * S * ss
        at = (cx * ss, (cy + 1 * S) * ss)
        try:
            if all(ord(c) < 0x2000 for c in icon):
                f = find_font(TEXT_FONTS, size)
                if f:
                    g.text(at, icon, font=f, fill=(255, 255, 255, 255), anchor='mm')
                    drawn = True
            else:
                f = find_font(EMOJI_FONTS, size)
                if f:
                    g.text(at, icon, font=f, anchor='mm', embedded_color=True)
                    drawn = True
        except Exception:
            drawn = False
    if not drawn:
        rr = 4 * S * ss
        g.ellipse((cx * ss - rr, cy * ss - rr, cx * ss + rr, cy * ss + rr), fill=(255, 255, 255, 255))

    out = Image.alpha_composite(shadow, layer).resize((cw, ch), Image.LANCZOS)
    img.paste(out, (ix - cw // 2, iy - (ch - 10)), out)


def draw_lines(img, lines):
    ss = 2
    layer = Image.new('RGBA', (W * ss, H * ss), (0, 0, 0, 0))
    g = ImageDraw.Draw(layer)

    def stroke(pts, fill, width):
        g.line(pts, fill=fill, width=round(width), joint='curve')
        rr = width / 2
        for x, y in pts:
            g.ellipse((x - rr, y - rr, x + rr, y + rr), fill=fill)

    for pts, color in lines:
        pts = [(x * ss, y * ss) for x, y in pts]
        stroke(pts, (255, 255, 255, 230), 7 * S * ss)
        stroke(pts, ImageColor.getrgb(color) + (255,), 4 * S * ss)
    layer = layer.resize((W, H), Image.LANCZOS)
    img.paste(layer, (0, 0), layer)


def render(items, use_labels):
    pts = [i[1] for i in items if i[0] == 'marker'] + [p for i in items if i[0] == 'line' for p in i[1]]
    if not pts:
        raise ValueError('nothing on the map')
    w0 = [world(lat, lng, 0) for lat, lng in pts]
    min_x, max_x = min(p[0] for p in w0), max(p[0] for p in w0)
    min_y, max_y = min(p[1] for p in w0), max(p[1] for p in w0)
    avail_w = W - PAD_TL[0] - PAD_BR[0]
    avail_h = H - PAD_TL[1] - PAD_BR[1]
    z = MAX_ZOOM
    if max_x - min_x > 1e-9:
        z = min(z, math.log2(avail_w / (max_x - min_x)))
    if max_y - min_y > 1e-9:
        z = min(z, math.log2(avail_h / (max_y - min_y)))
    z = max(0.0, math.floor(z * 10 + 1e-9) / 10)  # zoomSnap 0.1 like Leaflet
    sc = 2 ** z
    anchor_x = (PAD_TL[0] + W - PAD_BR[0]) / 2
    anchor_y = (PAD_TL[1] + H - PAD_BR[1]) / 2
    tl_x = (min_x + max_x) / 2 * sc - anchor_x
    tl_y = (min_y + max_y) / 2 * sc - anchor_y

    def to_screen(p):
        x, y = world(p[0], p[1], z)
        return x - tl_x, y - tl_y

    img = background(tl_x, tl_y, z, use_labels)
    lines = [([to_screen(p) for p in i[1]], i[2]) for i in items if i[0] == 'line']
    if lines:
        draw_lines(img, lines)
    markers = sorted(((to_screen(i[1]), i[2], i[3]) for i in items if i[0] == 'marker'), key=lambda m: m[0][1])
    for (x, y), color, icon in markers:
        draw_pin(img, x, y, color, icon)
    return img.convert('RGB')


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description='Make satellite cover.webp images for map folders.')
    ap.add_argument('root', nargs='?', default=None, help='folder to search (default: .\\data next to this script)')
    ap.add_argument('--force', action='store_true', help='redo covers that already exist')
    ap.add_argument('--only', default='', help='only folders whose path contains this text')
    ap.add_argument('--no-labels', action='store_true', help='satellite only, no place names')
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    root = Path(args.root) if args.root else here / 'data'
    if not root.is_dir():
        sys.exit(f'Folder not found: {root}')

    folders = sorted({p.parent for name in ('map.csv', 'routes.csv') for p in root.rglob(name)})
    if args.only:
        folders = [f for f in folders if args.only.lower() in str(f).lower()]
    print(f'{len(folders)} map folders in {root}')

    done = skipped = failed = 0
    for n, f in enumerate(folders, 1):
        label = f'[{n}/{len(folders)}] {f.name}'
        out = f / OUT_NAME
        if out.exists() and not args.force:
            skipped += 1
            print(f'{label}: exists, skipped')
            continue
        try:
            items = []
            if (f / 'map.csv').exists():
                items += read_markers(f / 'map.csv')
            if (f / 'routes.csv').exists():
                items += read_routes(f / 'routes.csv')
            if not items:
                raise ValueError('no valid rows in map.csv / routes.csv')
            img = render(items, not args.no_labels)
            img.save(out, 'WEBP', quality=QUALITY, method=6)
            done += 1
            print(f'{label}: {len(items)} items -> {OUT_NAME} ({out.stat().st_size // 1024} KB)')
        except Exception as e:  # keep going with the other folders
            failed += 1
            print(f'{label}: FAILED - {e}')
    print(f'Done: {done} made, {skipped} skipped, {failed} failed.')


if __name__ == '__main__':
    main()
