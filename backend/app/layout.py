"""Turn stacked fractions in a photo into one-line ones, so line-by-line OCR can read them.

    1               becomes      m + 1/m = a
m + ─ = a
    m

OCR engines read a picture one text line at a time, so a fraction printed with the 1 above a bar and the m
below comes back as "m + - = a" with a stray "1" and "m" on the lines around it. Here the picture itself is
rearranged: every fraction bar that has something just above it and just below it is found, and the part
above, a "/", and the part below are laid side by side on the bar's line, pushing the rest of the line right.
Pure Pillow, no other libraries.
"""
from io import BytesIO
from statistics import median

FONT_NAMES = ("arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf")


class Box:
    __slots__ = ("x0", "y0", "x1", "y1", "n")

    def __init__(self, x0, y0, x1, y1, n):
        self.x0, self.y0, self.x1, self.y1, self.n = x0, y0, x1, y1, n

    w = property(lambda s: s.x1 - s.x0 + 1)
    h = property(lambda s: s.y1 - s.y0 + 1)
    cx = property(lambda s: (s.x0 + s.x1) / 2)
    cy = property(lambda s: (s.y0 + s.y1) / 2)


def _components(ink: list[bytearray], width: int, height: int) -> list[Box]:
    """Connected blobs of ink, from runs of dark pixels joined row to row (union-find)."""
    parent = []

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    runs = []          # (y, x0, x1, id)
    prev = []
    for y in range(height):
        row, cur, x = ink[y], [], 0
        while x < width:
            if row[x]:
                s = x
                while x < width and row[x]:
                    x += 1
                rid = len(parent)
                parent.append(rid)
                for (_, a, b, pid) in prev:
                    if a <= x and b >= s - 1:   # touches (8-connected) the run above
                        ra, rb = find(rid), find(pid)
                        if ra != rb:
                            parent[ra] = rb
                cur.append((y, s, x - 1, rid))
            else:
                x += 1
        runs.extend(cur)
        prev = cur
    boxes = {}
    for (y, a, b, rid) in runs:
        r = find(rid)
        if r in boxes:
            bx = boxes[r]
            bx.x0, bx.x1, bx.y0, bx.y1, bx.n = min(bx.x0, a), max(bx.x1, b), min(bx.y0, y), max(bx.y1, y), bx.n + b - a + 1
        else:
            boxes[r] = Box(a, y, b, y, b - a + 1)
    return list(boxes.values())


def _font(size):
    from PIL import ImageFont
    for name in FONT_NAMES:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _glyph(text, height):
    """A black-on-white picture of "(", ")" or "/" about one text line high."""
    from PIL import Image, ImageDraw
    f = _font(max(10, int(height * 1.1)))
    l, t, r, b = f.getbbox(text)
    im = Image.new("L", (r - l + max(4, height // 6), height), 255)
    ImageDraw.Draw(im).text((-l + max(2, height // 12), (height - (b - t)) // 2 - t), text, fill=0, font=f)
    return im


def find_fractions(img):
    """[(bar, numerator boxes, denominator boxes)] for a grayscale picture, plus the typical letter height."""
    w, h = img.size
    data = img.tobytes()
    ink = [bytearray(1 if p < 150 else 0 for p in data[y * w:(y + 1) * w]) for y in range(h)]
    comps = [c for c in _components(ink, w, h) if c.n >= 3]
    glyphs = [c.h for c in comps if c.h >= 4 and c.w <= 3 * c.h]
    if not glyphs:
        return [], 0, []
    H = median(glyphs)
    bars = [c for c in comps if c.h <= max(3, 0.2 * H) and c.w >= 0.4 * H and c.w >= 4 * c.h]
    bar_ids = {id(b) for b in bars}
    others = [c for c in comps if id(c) not in bar_ids]
    found = []
    for bar in bars:
        lo, hi = bar.x0 - 0.15 * H, bar.x1 + 0.15 * H
        over = lambda c: c.x1 >= lo and c.x0 <= hi and lo - 0.3 * H <= c.cx <= hi + 0.3 * H
        above = [c for c in others if over(c) and c.y1 < bar.y0 and bar.y0 - c.y1 <= 1.2 * H]
        below = [c for c in others if over(c) and c.y0 > bar.y1 and c.y0 - bar.y1 <= 1.2 * H]
        if not above or not below:
            continue  # a minus sign or one stroke of "="
        found.append((bar, _grow(above, others, bar, up=True, H=H), _grow(below, others, bar, up=False, H=H)))
    # a bar inside another fraction's top or bottom is part of that fraction, not a fraction of its own
    inner = {id(c) for _, num, den in found for c in num + den}
    return [f for f in found if id(f[0]) not in inner], H, comps


def _grow(seed, others, bar, up, H):
    """The whole numerator (up) or denominator: the blobs next to the seed that sit on the same side of the
    bar, overlap it sideways and overlap the part found so far top-to-bottom (so "m" and its raised "3" go
    together, and the next printed line does not)."""
    part = list(seed)
    ids = {id(c) for c in part}
    changed = True
    while changed:
        changed = False
        x0, x1 = min(c.x0 for c in part) - 0.35 * H, max(c.x1 for c in part) + 0.35 * H
        y0, y1 = min(c.y0 for c in part), max(c.y1 for c in part)
        for c in others:
            if id(c) in ids or c.x1 < x0 or c.x0 > x1:
                continue
            if (up and c.y1 >= bar.y0) or (not up and c.y0 <= bar.y1):
                continue
            if c.x1 < bar.x0 - 0.3 * H or c.x0 > bar.x1 + 0.3 * H:
                continue
            if c.y1 >= y0 and c.y0 <= y1:
                part.append(c)
                ids.add(id(c))
                changed = True
    return part


def _crop(img, boxes, pad):
    x0, y0 = min(b.x0 for b in boxes), min(b.y0 for b in boxes)
    x1, y1 = max(b.x1 for b in boxes), max(b.y1 for b in boxes)
    return img.crop((max(0, x0 - pad), max(0, y0 - pad), x1 + pad + 1, y1 + pad + 1))


def linearize(image: bytes):
    """The picture with every stacked fraction laid out as (top)/(bottom) on one line, or None if it has none."""
    from PIL import Image, ImageOps
    img = ImageOps.exif_transpose(Image.open(BytesIO(image))).convert("L")
    if img.width < 1400:  # find thin bars reliably: work on a bigger copy
        k = min(5.0, 1800 / img.width)
        img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    fractions, H, comps = find_fractions(img)
    if not fractions:
        return None
    H = int(H)
    pad = max(2, H // 8)
    # one band per text line that holds fractions: from the highest numerator to the lowest denominator
    bands = []
    for bar, num, den in sorted(fractions, key=lambda f: f[0].y0):
        top, bot = min(c.y0 for c in num), max(c.y1 for c in den)
        if bands and top <= bands[-1]["bot"] and bar.cy <= bands[-1]["bot"]:
            bands[-1]["bot"] = max(bands[-1]["bot"], bot)
            bands[-1]["top"] = min(bands[-1]["top"], top)
            bands[-1]["items"].append((bar, num, den))
        else:
            bands.append({"top": top, "bot": bot, "items": [(bar, num, den)]})
    for band in bands:  # take in the rest of the line: tall brackets, √ signs, words that reach past the fraction
        changed = True
        while changed:
            changed = False
            for c in comps:
                ov = min(c.y1, band["bot"]) - max(c.y0, band["top"])
                if ov > 0.4 * c.h and (c.y0 < band["top"] or c.y1 > band["bot"]):
                    band["top"], band["bot"] = min(band["top"], c.y0), max(band["bot"], c.y1)
                    changed = True
    pieces, y = [], 0
    for band in bands:
        top, bot = max(y, band["top"] - pad), min(img.height, band["bot"] + pad + 1)
        if top > y:
            pieces.append(img.crop((0, y, img.width, top)))
        mid = round(sum(b.cy for b, _, _ in band["items"]) / len(band["items"])) - top
        clean = img.crop((0, top, img.width, bot))
        for bar, num, den in band["items"]:   # wipe the fraction from the line; it is re-drawn flat below
            for group in ([bar], num, den):
                x0, y0 = min(c.x0 for c in group), min(c.y0 for c in group)
                x1, y1 = max(c.x1 for c in group), max(c.y1 for c in group)
                clean.paste(255, (x0, max(0, y0 - top), x1 + 1, max(0, y1 - top + 1)))
        parts, x = [], 0
        for bar, num, den in sorted(band["items"], key=lambda f: f[0].x0):
            x0 = min([bar.x0] + [c.x0 for c in num + den])
            x1 = max([bar.x1] + [c.x1 for c in num + den])
            if x0 > x:
                parts.append(clean.crop((x, 0, x0, clean.height)))
            n, d = _crop(img, num, pad), _crop(img, den, pad)
            gh = max(n.height, d.height)
            wide = lambda b: len(b) > 2 or (max(c.x1 for c in b) - min(c.x0 for c in b)) > 2.2 * H
            row = []
            row += [_glyph("(", gh), n, _glyph(")", gh)] if wide(num) else [n]
            row += [_glyph("/", gh)]
            row += [_glyph("(", gh), d, _glyph(")", gh)] if wide(den) else [d]
            parts.append(("flat", row))
            x = x1 + 1
        if x < clean.width:
            parts.append(clean.crop((x, 0, clean.width, clean.height)))
        hgt = clean.height
        width = sum(p.width if not isinstance(p, tuple) else sum(i.width for i in p[1]) + 6 for p in parts)
        line = Image.new("L", (width, hgt), 255)
        cx = 0
        for p in parts:
            if isinstance(p, tuple):
                cx += 3
                for i in p[1]:
                    line.paste(i, (cx, max(0, min(hgt - i.height, mid - i.height // 2))))
                    cx += i.width
                cx += 3
            else:
                line.paste(p, (cx, 0))
                cx += p.width
        pieces.append(line)
        y = bot
    if y < img.height:
        pieces.append(img.crop((0, y, img.width, img.height)))
    out = Image.new("L", (max(p.width for p in pieces), sum(p.height for p in pieces)), 255)
    oy = 0
    for p in pieces:
        out.paste(p, (0, oy))
        oy += p.height
    buf = BytesIO()
    out.save(buf, "PNG")
    return buf.getvalue()
