"""Shared kit for "The Daily Commit", the newspaper edition of the profile README.

Everything here produces self-contained SVG: fonts are subset and embedded as
WOFF2 (GitHub blocks external resources inside <img> SVGs). Motion is limited
to a printing-press reveal and a news ticker, and is switched off for viewers
who prefer reduced motion, leaving every element in its final state.

The page is printed in two inks on newsprint: black, plus one pink spot colour
taken from the avatar. It looks the same on light and dark GitHub themes.
"""
import base64
import io
import os
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
FONT_DIR = os.path.join(ROOT, "assets", "fonts")

PAPER = "#f3eee2"
PAPER2 = "#e9e2d1"
INK = "#1c1a17"
INK2 = "#4a463e"
GREY = "#857f72"
RULE = "#2a2723"
PINK = "#c2185b"      # spot colour
PINK2 = "#e7a9c2"

FONT_FILES = {
    "black": "unifrakturmaguntia-latin-400-normal.woff",   # masthead
    "head": "playfair-display-latin-900-normal.woff",      # banner headlines
    "head7": "playfair-display-latin-700-normal.woff",     # headlines
    "headi": "playfair-display-latin-700-italic.woff",     # decks, pull quotes
    "body": "source-serif-4-latin-400-normal.woff",
    "bodyb": "source-serif-4-latin-600-normal.woff",
    "bodyi": "source-serif-4-latin-400-italic.woff",
    "type": "courier-prime-latin-400-normal.woff",          # datelines, data
    "typeb": "courier-prime-latin-700-normal.woff",
}
FAMILY = {k: f"F{i}" for i, k in enumerate(FONT_FILES)}
_metrics = {}


def tw(key, text, size, ls=0):
    if key not in _metrics:
        f = TTFont(os.path.join(FONT_DIR, FONT_FILES[key]))
        _metrics[key] = (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    cmap, hmtx, upm = _metrics[key]
    return sum(hmtx[cmap.get(ord(c)) or cmap[ord("?")]][0] for c in text) * size / upm + ls * len(text)


def fit(text, key, size, max_w, ls=0):
    if tw(key, text, size, ls) <= max_w:
        return text
    while text and tw(key, text + "...", size, ls) > max_w:
        text = text[:-1]
    return text.rstrip() + "..."


def wrap(text, key, size, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if tw(key, trial, size) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


def clean(text):
    """Make arbitrary text (commit messages) safe to draw: one line, printable."""
    return "".join(c if c.isprintable() else "?" for c in " ".join(str(text).split()))


def _font_face(key, chars):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = []
    opts.notdef_outline = True
    font = TTFont(os.path.join(FONT_DIR, FONT_FILES[key]))
    cmap = font.getBestCmap()
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(c for c in set(chars + " ?") if ord(c) in cmap)))
    sub.subset(font)
    for table in ("GDEF", "GPOS", "GSUB"):
        if table in font:
            del font[table]
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return (f"@font-face{{font-family:{FAMILY[key]};src:url(data:font/woff2;base64,"
            f"{base64.b64encode(buf.getvalue()).decode()})}}")


BASE_CSS = (
    ".fi{opacity:0;animation:fi .7s ease-out var(--d,0s) forwards}@keyframes fi{to{opacity:1}}"
    ".pr{opacity:0;animation:pr .25s steps(2) var(--d,0s) forwards}@keyframes pr{to{opacity:1}}"
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1.2s cubic-bezier(.2,.8,.2,1) var(--d,0s) both}"
    "@keyframes grow{from{transform:scaleX(0)}}"
    ".rise{transform-box:fill-box;transform-origin:bottom;animation:rise .9s cubic-bezier(.2,.8,.2,1) var(--d,0s) both}"
    "@keyframes rise{from{transform:scaleY(0)}}"
    ".blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
)


class Svg:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts, self.css, self.defs = [], [BASE_CSS], []
        self.chars = {k: "" for k in FONT_FILES}
        self.n = 0

    def uid(self, p="u"):
        self.n += 1
        return f"{p}{self.n}"

    def text(self, x, y, s, font, size, fill=INK, anchor=None, ls=0, cls="", d=None, op=None, extra=""):
        s = clean(s)
        self.chars[font] += s
        a = f' text-anchor="{anchor}"' if anchor else ""
        l = f' letter-spacing="{ls}"' if ls else ""
        c = f' class="{cls}"' if cls else ""
        st = f' style="--d:{d}s"' if d is not None else ""
        o = f' opacity="{op}"' if op is not None else ""
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FAMILY[font]}" font-size="{size}" '
                          f'fill="{fill}" xml:space="preserve"{a}{l}{c}{st}{o} {extra}>{escape(s)}</text>')

    def para(self, x, y, text, font, size, width, lh, fill=INK, max_lines=None, indent=0, indent_lines=1,
             cls="", d=None):
        """Left-aligned paragraph; the first `indent_lines` lines are indented by `indent`
        (used to wrap text around a drop cap). Returns the y below the last line."""
        words, lines, cur = text.split(), [], ""
        for word in words:
            w = width - (indent if len(lines) < indent_lines else 0)
            trial = f"{cur} {word}".strip()
            if tw(font, trial, size) <= w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        if max_lines:
            lines = lines[:max_lines]
        for i, line in enumerate(lines):
            self.text(x + (indent if i < indent_lines else 0), y + i * lh, line, font, size, fill, cls=cls, d=d)
        return y + len(lines) * lh

    def rect(self, x, y, w, h, fill=INK, stroke=None, sw=1, rx=0, cls="", d=None, op=None):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        c = f' class="{cls}"' if cls else ""
        dl = f' style="--d:{d}s"' if d is not None else ""
        o = f' opacity="{op}"' if op is not None else ""
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" rx="{rx}" '
                          f'fill="{fill}"{st}{c}{dl}{o}/>')

    def line(self, x1, y1, x2, y2, color=RULE, w=1, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{color}" stroke-width="{w}"{da}/>')

    def path(self, d, stroke=INK, sw=1.5, fill="none", cls="", extra=""):
        c = f' class="{cls}"' if cls else ""
        self.parts.append(f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" stroke-linecap="round" '
                          f'stroke-linejoin="round"{c} {extra}/>')

    def add(self, raw):
        self.parts.append(raw)

    def style(self, css):
        self.css.append(css)

    def save(self, path, title):
        faces = "".join(_font_face(k, v) for k, v in self.chars.items() if v)
        reduced = ("@media (prefers-reduced-motion:reduce){*{animation:none!important}"
                   ".fi,.pr{opacity:1!important}}")
        css = faces + "".join(self.css) + reduced
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        title = clean(title)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(title, {chr(34): "&quot;"})}">'
               f'<title>{escape(title)}</title><style>{css}</style>{defs}{"".join(self.parts)}</svg>')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)


# ── newsprint pieces ─────────────────────────────────────────────────────
def newsprint(s, border=True):
    """Cream newsprint with a faint paper grain."""
    gid = s.uid("grain")
    s.defs.append(f'<filter id="{gid}" x="0" y="0" width="100%" height="100%">'
                  f'<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4" result="n"/>'
                  f'<feColorMatrix in="n" type="matrix" values="0 0 0 0 .35  0 0 0 0 .3  0 0 0 0 .22  0 0 0 .09 0"/>'
                  f'</filter>')
    s.rect(0, 0, s.w, s.h, PAPER)
    s.add(f'<rect width="{s.w}" height="{s.h}" filter="url(#{gid})"/>')
    if border:
        s.rect(.5, .5, s.w - 1, s.h - 1, "none", "#cfc6b2", 1)


def double_rule(s, x1, x2, y, color=RULE):
    s.line(x1, y, x2, y, color, 2.4)
    s.line(x1, y + 4.5, x2, y + 4.5, color, .8)


def star(s, cx, cy, r, fill=INK):
    import math
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * .45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    s.add(f'<polygon points="{" ".join(pts)}" fill="{fill}"/>')


def arrow_right(s, x, y, color=INK, size=7, sw=1.6):
    s.path(f"M{x},{y} h{size * 1.6} m-{size * .6},-{size * .6} l{size * .6},{size * .6} l-{size * .6},{size * .6}",
           color, sw)


# ── the two-colour ASCII photograph ──────────────────────────────────────
RAMP = "@%#*+=-:. "   # dense (dark) to sparse (light)


def ascii_plates(image, cols=130, cell=(6.0, 10.0), gamma=1.6, pink_threshold=.30, pink_scale=1.15):
    """Separate a picture into two ink plates of ASCII characters.

    Pink pixels go on the pink plate, with density from how pink they are; every
    other pixel goes on the black plate, with density from how dark it is.
    `gamma` above 1 prints mid-tones darker, so pale subjects stand out from the background.
    Returns rows of (colour, text) runs and the grid size.
    """
    from PIL import Image, ImageEnhance, ImageOps
    im = image.convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.25)
    rows = int(cols * im.height / im.width * cell[0] / cell[1])
    small = im.resize((cols, rows), Image.LANCZOS)
    gray = ImageOps.autocontrast(small.convert("L"), cutoff=2)
    out = []
    for y in range(rows):
        runs, cur, buf = [], None, ""
        for x in range(cols):
            r, g, b = small.getpixel((x, y))
            v = (gray.getpixel((x, y)) / 255) ** gamma
            ch = RAMP[min(len(RAMP) - 1, int(v * len(RAMP)))]
            col = INK
            pink = max(0.0, min(1.0, (r - g) / 170))
            if pink > pink_threshold:
                col = PINK
                ch = RAMP[min(len(RAMP) - 1, int((1 - pink) * len(RAMP) * pink_scale))]
            if col != cur and buf:
                runs.append((cur, buf))
                buf = ""
            cur = col
            buf += ch
        runs.append((cur, buf))
        out.append(runs)
    return out, cols, rows


def draw_ascii_photo(s, x, y, width, plates, cols, rows, font="typeb", reveal=True):
    """Place an ASCII photograph so that it is exactly `width` wide. Returns its height."""
    size = width / cols / (tw(font, "@", 1))          # font size so that `cols` glyphs fill `width`
    lh = size * 1.0
    s.add(f'<g font-family="{FAMILY[font]}" font-size="{size:.3f}">')
    for i, runs in enumerate(plates):
        spans = "".join(f'<tspan fill="{c}">{escape(t)}</tspan>' for c, t in runs)
        s.chars[font] += "".join(t for _, t in runs)
        cls = f' class="pr" style="--d:{.15 + i * .02:.2f}s"' if reveal else ""
        s.add(f'<text x="{x:.1f}" y="{y + (i + 1) * lh - lh * .2:.1f}" xml:space="preserve"{cls}>{spans}</text>')
    s.add("</g>")
    return rows * lh
