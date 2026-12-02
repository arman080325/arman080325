#!/usr/bin/env python3
"""Build "Field Atlas", Edition 08 of the profile README.

Draws every plate of the atlas as a self-contained SVG, in a light (parchment)
and a dark (deep ocean) variant, plus the plain-text ASCII portrait.

    pip install fonttools brotli pillow
    python3 scripts/build_field_atlas.py

Inputs (committed, so the output is reproducible):
    assets/profile-readme-08/source/avatar.jpg    the GitHub avatar (460 x 460)
    assets/profile-readme-08/source/survey.json   public repositories, surveyed 2026-12-02
    assets/fonts/*.woff                           OFL fonts, subset into each SVG

Output: assets/profile-readme-08/*.svg and avatar-ascii.txt
Everything is deterministic: the same inputs always give the same files.
"""
import base64
import io
import json
import math
import os
import random
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageEnhance, ImageOps

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "assets", "profile-readme-08")
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
SURVEY = json.load(open(os.path.join(OUT, "source", "survey.json")))

# ── design tokens ────────────────────────────────────────────────────────
THEMES = {
    "light": dict(bg="#F0E8D6", bg2="#E7DDC7", sea="#E3D8BF", ink="#26343A", ink2="#46565C", muted="#6C7A7C",
                  copper="#9A5638", copperfill="#B46C4B", mineral="#82A7A0", mineraldeep="#4B776F",
                  signal="#C94B33", signalfill="#F26A4F", contour="#CDBE9C", grid="#D9CCB0",
                  land1="#EDE3CC", land2="#E2D5B8", land3="#D6C7A4"),
    "dark": dict(bg="#102A33", bg2="#143440", sea="#0D232B", ink="#F0E8D6", ink2="#C8C1B1", muted="#8FA4A4",
                 copper="#DB916B", copperfill="#B46C4B", mineral="#82A7A0", mineraldeep="#9CC4BC",
                 signal="#FF8064", signalfill="#F26A4F", contour="#2B4A55", grid="#1C3B46",
                 land1="#17394A", land2="#1C4254", land3="#224B5E"),
}
FONTS = {
    "fell": "im-fell-english-sc-latin-400-normal.woff",          # display: atlas titles
    "gar": "eb-garamond-latin-400-normal.woff",                 # text
    "garm": "eb-garamond-latin-500-normal.woff",
    "gari": "eb-garamond-latin-400-italic.woff",
    "mono": "ibm-plex-mono-latin-400-normal.woff",              # survey data, portrait
    "monom": "ibm-plex-mono-latin-500-normal.woff",
    "cond": "ibm-plex-sans-condensed-latin-500-normal.woff",    # map labels
    "condb": "ibm-plex-sans-condensed-latin-700-normal.woff",
}
FAMILY = {k: f"A{i}" for i, k in enumerate(FONTS)}
_metrics = {}


def tw(font, text, size, ls=0):
    if font not in _metrics:
        f = TTFont(os.path.join(FONT_DIR, FONTS[font]))
        _metrics[font] = (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    cmap, hmtx, upm = _metrics[font]
    return sum(hmtx[cmap.get(ord(c)) or cmap[ord("?")]][0] for c in text) * size / upm + ls * len(text)


def wrap(text, font, size, width, ls=0):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if tw(font, trial, size, ls) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


def font_face(key, chars):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = []
    opts.notdef_outline = True
    font = TTFont(os.path.join(FONT_DIR, FONTS[key]))
    cmap = font.getBestCmap()
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(c for c in set(chars + " ") if ord(c) in cmap)))
    sub.subset(font)
    for table in ("GDEF", "GPOS", "GSUB"):
        if table in font:
            del font[table]
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return f"@font-face{{font-family:{FAMILY[key]};src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()})}}"


MOTION = (".fi{opacity:0;animation:fi .8s ease-out var(--d,0s) forwards}@keyframes fi{to{opacity:1}}"
          ".dr{stroke-dasharray:1;stroke-dashoffset:1;animation:dr var(--t,2s) cubic-bezier(.4,0,.2,1) var(--d,0s) forwards}"
          "@keyframes dr{to{stroke-dashoffset:0}}"
          ".sway{transform-box:view-box;animation:sway 7s ease-in-out infinite}"
          "@keyframes sway{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}"
          ".march{animation:march 2.4s linear infinite}@keyframes march{to{stroke-dashoffset:-24}}"
          ".beacon{transform-box:fill-box;transform-origin:center;animation:beacon 3s ease-out infinite}"
          "@keyframes beacon{from{transform:scale(.6);opacity:.7}to{transform:scale(2.4);opacity:0}}")
REDUCED = ("@media (prefers-reduced-motion:reduce){*{animation:none!important}.fi{opacity:1!important}"
           ".dr{stroke-dashoffset:0!important}.beacon{opacity:0!important}}")


class Svg:
    def __init__(self, w, h, theme):
        self.w, self.h, self.t = w, h, THEMES[theme]
        self.theme = theme
        self.parts, self.defs, self.css = [], [], [MOTION]
        self.chars = {k: "" for k in FONTS}
        self.n = 0

    def uid(self, p="i"):
        self.n += 1
        return f"{p}{self.n}"

    def c(self, token):
        return self.t.get(token, token)

    def text(self, x, y, s, font, size, fill="ink", anchor=None, ls=0, op=None, cls="", d=None, extra=""):
        self.chars[font] += s
        a = f' text-anchor="{anchor}"' if anchor else ""
        l = f' letter-spacing="{ls}"' if ls else ""
        o = f' opacity="{op}"' if op is not None else ""
        cl = f' class="{cls}"' if cls else ""
        st = f' style="--d:{d}s"' if d is not None else ""
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FAMILY[font]}" font-size="{size}" '
                          f'fill="{self.c(fill)}" xml:space="preserve"{a}{l}{o}{cl}{st} {extra}>{escape(s)}</text>')

    def lines(self, x, y, lines, font, size, lh, fill="ink", anchor=None, ls=0):
        for i, ln in enumerate(lines):
            self.text(x, y + i * lh, ln, font, size, fill, anchor, ls)
        return y + len(lines) * lh

    def path(self, d, stroke="ink", sw=1, fill="none", op=None, dash=None, cls="", delay=None, t=None, extra=""):
        o = f' opacity="{op}"' if op is not None else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        cl = f' class="{cls}"' if cls else ""
        style = []
        if delay is not None:
            style.append(f"--d:{delay}s")
        if t is not None:
            style.append(f"--t:{t}s")
        st = f' style="{";".join(style)}"' if style else ""
        pl = ' pathLength="1"' if "dr" in cls.split() else ""
        self.parts.append(f'<path d="{d}" stroke="{self.c(stroke)}" stroke-width="{sw}" fill="{self.c(fill)}" '
                          f'stroke-linecap="round" stroke-linejoin="round"{o}{da}{cl}{st}{pl} {extra}/>')

    def rect(self, x, y, w, h, fill="bg", stroke=None, sw=1, rx=0, op=None):
        st = f' stroke="{self.c(stroke)}" stroke-width="{sw}"' if stroke else ""
        o = f' opacity="{op}"' if op is not None else ""
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{self.c(fill)}"{st}{o}/>')

    def circle(self, cx, cy, r, fill="none", stroke=None, sw=1, op=None, cls="", d=None):
        st = f' stroke="{self.c(stroke)}" stroke-width="{sw}"' if stroke else ""
        o = f' opacity="{op}"' if op is not None else ""
        cl = f' class="{cls}"' if cls else ""
        dl = f' style="--d:{d}s"' if d is not None else ""
        self.parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{self.c(fill)}"{st}{o}{cl}{dl}/>')

    def ring_text(self, cx, cy, r, s, font, size, fill="ink", ls=0, start=0.0):
        """Text running clockwise around a circle, starting at the top."""
        pid = self.uid("rt")
        a0 = math.radians(start - 90)
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a0 + math.pi), cy + r * math.sin(a0 + math.pi)
        self.defs.append(f'<path id="{pid}" d="M{x0:.2f},{y0:.2f} A{r},{r} 0 1 1 {x1:.2f},{y1:.2f} '
                         f'A{r},{r} 0 1 1 {x0:.2f},{y0:.2f}"/>')
        self.chars[font] += s
        l = f' letter-spacing="{ls}"' if ls else ""
        self.parts.append(f'<text font-family="{FAMILY[font]}" font-size="{size}" fill="{self.c(fill)}"{l}>'
                          f'<textPath href="#{pid}">{escape(s)}</textPath></text>')

    def arc_text(self, cx, cy, r, s, font, size, fill="ink", ls=0, top=True):
        """Text centred on the top or bottom half of a circle, reading left to right."""
        pid = self.uid("arc")
        sweep = 1 if top else 0
        self.defs.append(f'<path id="{pid}" d="M{cx - r:.2f},{cy:.2f} A{r},{r} 0 0 {sweep} {cx + r:.2f},{cy:.2f}"/>')
        self.chars[font] += s
        l = f' letter-spacing="{ls}"' if ls else ""
        self.parts.append(f'<text font-family="{FAMILY[font]}" font-size="{size}" fill="{self.c(fill)}"{l}>'
                          f'<textPath href="#{pid}" startOffset="50%" text-anchor="middle">{escape(s)}</textPath></text>')

    def add(self, raw):
        self.parts.append(raw)

    def save(self, name, title):
        faces = "".join(font_face(k, v) for k, v in self.chars.items() if v)
        css = faces + "".join(self.css) + REDUCED
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
               f'role="img" aria-label="{escape(title, {chr(34): "&quot;"})}"><title>{escape(title)}</title>'
               f'<style>{css}</style>{defs}{"".join(self.parts)}</svg>')
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, f"{name}-{self.theme}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)


# ── cartographic primitives ──────────────────────────────────────────────
def blob_path(cx, cy, rx, ry, seed, wobble=.12, n=96):
    """A closed, smoothly irregular outline: one contour of a landmass."""
    rnd = random.Random(seed)
    harmonics = [(k, rnd.uniform(-wobble, wobble) / (k * .55), rnd.uniform(0, 2 * math.pi)) for k in range(2, 7)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        f = 1 + sum(amp * math.sin(k * a + ph) for k, amp, ph in harmonics)
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):  # Catmull-Rom to cubic Bezier for a smooth line
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + " Z"


def contours(s, cx, cy, rx, ry, seed, levels=5, stroke="contour", sw=1, fills=None, op=1.0):
    """Nested contour lines (a hill). With `fills`, the levels are tinted like a relief map."""
    for k in range(levels):
        f = 1 - k / levels
        d = blob_path(cx, cy, rx * f, ry * f, seed + k * 7, wobble=.10 + k * .015)
        fill = fills[min(k, len(fills) - 1)] if fills else "none"
        s.path(d, stroke, sw, fill, op=op)


def graticule(s, x0, y0, x1, y1, step=100, stroke="grid", label=True, lat0=20.40, lon0=85.70):
    """Survey grid with degree labels in the margins (Bhubaneswar's neighbourhood)."""
    for i, x in enumerate(range(int(x0 + step), int(x1), step)):
        s.path(f"M{x},{y0} V{y1}", stroke, .8, dash="2 5")
        if label:
            lon = lon0 + i * .05
            s.text(x, y0 - 6, f"{int(lon)}°{round((lon % 1) * 60):02d}′E", "mono", 8.5, "muted", anchor="middle")
    for j, y in enumerate(range(int(y0 + step * .8), int(y1), int(step * .8))):
        s.path(f"M{x0},{y} H{x1}", stroke, .8, dash="2 5")
        if label:
            lat = lat0 - j * .05
            s.text(x0 - 6, y + 3, f"{int(lat)}°{round((lat % 1) * 60):02d}′N", "mono", 8.5, "muted", anchor="end")


def compass(s, cx, cy, R, sway=True):
    """Compass rose: ring with degree ticks, an eight-point star, and a gently swaying north needle."""
    s.circle(cx, cy, R, "bg", "ink", 1.2)
    s.circle(cx, cy, R * .86, "none", "ink", .6)
    for deg in range(0, 360, 5):
        a = math.radians(deg - 90)
        r1 = R * (.86 if deg % 45 else .78)
        r2 = R * (.93 if deg % 15 else 1.0) if deg % 45 else R
        s.path(f"M{cx + r1 * math.cos(a):.1f},{cy + r1 * math.sin(a):.1f} L{cx + r2 * math.cos(a):.1f},"
               f"{cy + r2 * math.sin(a):.1f}", "ink", .7 if deg % 45 else 1.1)
    for k, (length, width) in enumerate([(.72, .11), (.46, .08)]):
        for i in range(4):
            a = math.radians(i * 90 + k * 45 - 90)
            tip = (cx + R * length * math.cos(a), cy + R * length * math.sin(a))
            l = (cx + R * width * math.cos(a - math.pi / 2), cy + R * width * math.sin(a - math.pi / 2))
            r = (cx + R * width * math.cos(a + math.pi / 2), cy + R * width * math.sin(a + math.pi / 2))
            s.path(f"M{cx},{cy} L{l[0]:.1f},{l[1]:.1f} L{tip[0]:.1f},{tip[1]:.1f} Z", "ink", .8, "ink")
            s.path(f"M{cx},{cy} L{r[0]:.1f},{r[1]:.1f} L{tip[0]:.1f},{tip[1]:.1f} Z", "ink", .8, "bg")
    if sway:
        s.add(f'<g class="sway" style="transform-origin:{cx}px {cy}px">')
    s.path(f"M{cx},{cy - R * .84} L{cx + R * .05},{cy} L{cx},{cy + R * .2} L{cx - R * .05},{cy} Z", "signal", .8,
           "signalfill")
    if sway:
        s.add("</g>")
    s.circle(cx, cy, R * .05, "ink")
    s.text(cx, cy - R - 6, "N", "fell", R * .3, "ink", anchor="middle")


def survey_marker(s, x, y, size=7, fill="copperfill"):
    """A triangulation pillar: the map symbol for a surveyed landmark."""
    s.path(f"M{x},{y - size} L{x + size * .9},{y + size * .55} L{x - size * .9},{y + size * .55} Z", "ink", .9, fill)
    s.circle(x, y + size * .1, size * .18, "bg")


def frame(s, inset=14, radius=16):
    s.rect(0, 0, s.w, s.h, "bg", rx=radius)
    s.rect(inset, inset, s.w - 2 * inset, s.h - 2 * inset, "none", "ink", 1.2, rx=4)
    s.rect(inset + 5, inset + 5, s.w - 2 * inset - 10, s.h - 2 * inset - 10, "none", "ink", .5, rx=2)


# ── the ASCII portrait ───────────────────────────────────────────────────
RAMP = " .:-=+*#%@"           # sparse to dense
PORTRAIT_COLS, PORTRAIT_ASPECT = 48, 0.45   # 0.45 = width / height of a monospace cell in a code block


def ascii_portrait(invert=False):
    """The avatar as 48-column ASCII art, mapped by luminance.

    One tone adjustment keeps the subject readable: saturated pink pixels are printed lighter,
    so the cracked white skull reads as one pale shape against the grey background.
    invert=True maps bright pixels to dense characters, for light text on a dark ground.
    """
    rgb = Image.open(os.path.join(OUT, "source", "avatar.jpg")).convert("RGB")
    rgb = ImageEnhance.Contrast(rgb).enhance(1.25)
    rows = round(PORTRAIT_COLS * rgb.height / rgb.width * PORTRAIT_ASPECT)
    small = rgb.resize((PORTRAIT_COLS, rows), Image.LANCZOS)
    lum = ImageOps.equalize(small.convert("L"))
    out = []
    for y in range(rows):
        line = ""
        for x in range(PORTRAIT_COLS):
            r, g, b = small.getpixel((x, y))
            d = 1 - lum.getpixel((x, y)) / 255
            pink = max(0.0, min(1.0, (r - g) / 160))
            if pink > .2 and d < .75:
                d *= 1 - .7 * pink
            if invert:
                d = 1 - d
            line += RAMP[min(len(RAMP) - 1, int(d * len(RAMP)))]
        out.append(line)
    return out


def draw_portrait(s, x, y, width, rows):
    size = width / (PORTRAIT_COLS * tw("mono", "@", 1))
    lh = size * tw("mono", "@", 1) / PORTRAIT_ASPECT
    s.add(f'<g font-family="{FAMILY["monom"]}" font-size="{size:.3f}" fill="{s.c("ink")}">')
    for i, row in enumerate(rows):
        s.chars["monom"] += row
        s.add(f'<text x="{x:.1f}" y="{y + (i + .82) * lh:.1f}" xml:space="preserve" class="fi" '
              f'style="--d:{.1 + i * .045:.2f}s">{escape(row)}</text>')
    s.add("</g>")
    return lh * len(rows)


# ── PLATE I: the cover ───────────────────────────────────────────────────
def build_cover(theme):
    s = Svg(1000, 640, theme)
    frame(s)
    # relief and survey grid behind everything
    contours(s, 760, 300, 300, 250, 11, 7, "contour", .9)
    contours(s, 150, 520, 220, 120, 23, 5, "contour", .9)
    graticule(s, 19, 19, 981, 561, 160, label=False)
    # title block
    s.text(52, 66, "PLATE I", "monom", 10.5, "copper", ls=2)
    s.text(52 + tw("monom", "PLATE I", 10.5, 2) + 18, 66, "EDITION 08  ·  THE BUILDER'S EXPEDITION", "mono", 10.5,
           "ink2", ls=1.6)
    s.path("M52,80 H520", "ink", .8)
    s.text(46, 176, "FIELD", "fell", 104, "ink", ls=6, cls="fi", d=.05)
    s.text(140, 264, "ATLAS", "fell", 104, "ink", ls=6, cls="fi", d=.25)
    survey_marker(s, 98, 236, 13)
    s.path("M60,196 C140,186 220,206 320,194 S470,182 520,198", "copperfill", 1.6, dash="1 7", cls="march")
    s.text(52, 312, "of Arman Ahemad Khan", "gari", 30, "ink")
    s.text(54, 340, "github.com/arman080325", "monom", 13.5, "copper")
    y = s.lines(54, 382, wrap("A full-stack developer and computer science student, surveying the ground between "
                              "building software and securing it.", "gar", 18.5, 430), "gar", 18.5, 25, "ink2")
    s.text(54, y + 14, "20.2961° N  ·  85.8245° E  ·  BHUBANESWAR, INDIA", "mono", 10.5, "muted", ls=1)
    # identity seal with the ASCII portrait
    cx, cy, R = 748, 298, 220
    s.circle(cx, cy, R, "bg", "ink", 1.4)
    s.circle(cx, cy, R - 30, "none", "ink", .7)
    for deg in range(0, 360, 6):
        a = math.radians(deg)
        s.path(f"M{cx + (R - 30) * math.cos(a):.1f},{cy + (R - 30) * math.sin(a):.1f} "
               f"L{cx + (R - 36) * math.cos(a):.1f},{cy + (R - 36) * math.sin(a):.1f}", "ink", .6)
    s.arc_text(cx, cy, R - 23, "ARCHIVE AK-001  ·  SUBJECT ARMAN AHEMAD KHAN", "condb", 12, "ink", ls=2.4)
    s.arc_text(cx, cy, R - 10, "ASCII RENDERING OF THE GITHUB AVATAR  ·  48 COLUMNS", "condb", 12, "ink", ls=2.4,
               top=False)
    for side in (-1, 1):  # small survey stars where the two inscriptions meet
        survey_marker(s, cx + side * (R - 15), cy + 4, 5)
    rows = ascii_portrait(invert=(theme == "dark"))
    pw = 252
    ph = (pw / (PORTRAIT_COLS * tw("mono", "@", 1))) * tw("mono", "@", 1) / PORTRAIT_ASPECT * len(rows)
    px, py = cx - pw / 2, cy - ph / 2
    s.rect(px - 10, py - 10, pw + 20, ph + 20, "bg2", "ink", .9)
    draw_portrait(s, px, py, pw, rows)
    for (dx, dy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):  # registration marks
        mx, my = cx + dx * (pw / 2 + 18), cy + dy * (ph / 2 + 18)
        s.path(f"M{mx - 6},{my} H{mx + 6} M{mx},{my - 6} V{my + 6}", "copper", 1)
    # identification card along the bottom
    fields = [("ARCHIVE ID", "AK-001"), ("SUBJECT", "ARMAN AHEMAD KHAN"),
              ("CLASSIFICATION", "FULL-STACK DEVELOPER · SECURITY"), ("PORTRAIT", "ASCII RENDERING OF GITHUB AVATAR")]
    x = 52
    s.path("M52,552 H860", "ink", .8)
    for lab, val in fields:
        s.text(x, 574, lab, "mono", 9, "muted", ls=1.4)
        s.text(x, 594, val, "condb", 12.5, "ink", ls=.8)
        x += max(tw("condb", val, 12.5, .8), tw("mono", lab, 9, 1.4)) + 34
    s.text(52, 616, "SURVEYED 2 DECEMBER 2026  ·  EVERY EXPEDITION IN THIS ATLAS IS A PUBLIC REPOSITORY", "mono", 9,
           "muted", ls=1.2)
    compass(s, 920, 572, 38)
    s.save("cover", "Field Atlas, Edition 08: the builder's expedition of Arman Ahemad Khan (github.com/arman080325). "
                    "A full-stack developer and computer science student, surveying the ground between building "
                    "software and securing it. Bhubaneswar, India. An identity seal frames an ASCII rendering of his "
                    "GitHub avatar, a crystal skull. Archive AK-001.")


# ── section plates ───────────────────────────────────────────────────────
PLATES = [
    ("orientation", "II", "Orientation", "in the explorer's own words"),
    ("topography", "III", "Technology Topography", "charted from public repositories and the stated toolkit"),
    ("expeditions", "IV", "Field Expeditions", "six surveyed projects and the equipment they carried"),
    ("constellation", "V", "Engineering Constellation", "technologies joined by the projects that use them together"),
    ("frontier", "VI", "The Active Frontier", "where the survey found fresh tracks"),
    ("chronology", "VII", "Expedition Chronology", "the route so far, by repository creation date"),
    ("workshop", "VIII", "The Workshop", "instruments carried on the expedition"),
    ("return", "IX", "Return to Base", "where to find the explorer"),
]


def build_plate(theme, slug, numeral, title, sub):
    s = Svg(1000, 96, theme)
    s.rect(0, 0, 1000, 96, "bg", rx=12)
    s.rect(.6, .6, 998.8, 94.8, "none", "ink", 1, rx=12)
    for k in range(4):  # a strip of contour lines along the right edge
        s.path(f"M{560 + k * 16},96 C{640 + k * 10},{60 - k * 8} {760 - k * 6},{90 - k * 12} {990},{30 + k * 14}",
               "contour", 1)
    s.circle(52, 48, 30, "bg", "ink", 1.2)
    s.circle(52, 48, 25, "none", "ink", .5)
    s.text(52, 57, numeral, "fell", 26 if len(numeral) < 4 else 21, "copper", anchor="middle")
    s.text(100, 52, title.upper(), "fell", 30, "ink", ls=3)
    s.text(102, 76, sub, "gari", 16, "ink2")
    s.text(968, 36, f"PLATE {numeral}", "monom", 10.5, "copper", anchor="end", ls=2)
    s.text(968, 56, "OF IX", "mono", 9.5, "muted", anchor="end", ls=2)
    survey_marker(s, 950, 74, 6)
    s.save(f"plate-{slug}", f"Plate {numeral}: {title}, {sub}")


# ── PLATE III: technology topography ─────────────────────────────────────
REGIONS = [  # (name, centre, radii, seed, landmarks)
    ("LANGUAGES", (500, 318), (150, 92), 3, ["Java", "TypeScript", "JavaScript", "Python", "SQL", "HTML & CSS"]),
    ("FRONTEND", (190, 168), (138, 80), 5, ["React", "Next.js", "Vite", "Tailwind CSS"]),
    ("BACKEND", (812, 168), (150, 88), 9, ["Spring Boot", "Node.js", "Express", "NestJS", "FastAPI", "Celery"]),
    ("DATA", (820, 470), (146, 86), 13, ["PostgreSQL", "MongoDB", "Redis", "Prisma", "Supabase", "Turso"]),
    ("SECURITY", (182, 470), (148, 88), 17, ["Burp Suite", "Nmap", "Wireshark", "Scapy", "Volatility3", "Ghidra"]),
    ("DELIVERY & TESTING", (500, 590), (176, 74), 21, ["Vercel", "Render", "Docker", "GitHub Actions", "Jest",
                                                        "Playwright"]),
]
SELF_REPORTED = {"Burp Suite", "Nmap", "Wireshark", "Volatility3", "Ghidra"}  # listed by the profile, not a repo
ROUTES = [("FRONTEND", "BACKEND", "REST · JSON", -40), ("BACKEND", "DATA", "ORM · SQL", 30),
          ("DATA", "DELIVERY & TESTING", "migrations", 20), ("SECURITY", "FRONTEND", "CSP · headers", -30),
          ("SECURITY", "DATA", "SSRF guards · row-level security", 0), ("SECURITY", "DELIVERY & TESTING", "rate limits", -20)]


def build_topography(theme):
    s = Svg(1000, 720, theme)
    s.rect(0, 0, 1000, 720, "sea", rx=16)
    for k in range(28):  # sea hatching
        y = 30 + k * 24
        s.path(f"M20,{y} q20,-5 40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 "
               f"t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0", "contour", .6, op=.7)
    s.rect(.6, .6, 998.8, 718.8, "none", "ink", 1, rx=16)
    centres = {r[0]: r[1] for r in REGIONS}
    radii = {r[0]: r[2] for r in REGIONS}
    # routes first, under the land; their labels go on top at the end
    route_labels = []
    for i, (a, b, label, bend) in enumerate(ROUTES):
        (x1, y1), (x2, y2) = centres[a], centres[b]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        nx, ny = -(y2 - y1), x2 - x1
        ln = math.hypot(nx, ny) or 1
        cx, cy = mx + nx / ln * bend, my + ny / ln * bend
        s.path(f"M{x1},{y1} Q{cx:.1f},{cy:.1f} {x2},{y2}", "copperfill", 1.6, dash="2 6", cls="march")
        lx, ly = .25 * x1 + .5 * cx + .25 * x2, .25 * y1 + .5 * cy + .25 * y2
        route_labels.append((lx, ly, label))
    fills = ["land1", "land2", "land3", "land3"]
    for name, (cx, cy), (rx, ry), seed, marks in REGIONS:
        contours(s, cx, cy, rx, ry, seed, 4, "contour", .9, fills=fills)
        s.path(blob_path(cx, cy, rx, ry, seed, .10), "ink", 1.3)
        s.text(cx, cy - ry * .42, name, "fell", 17 if len(name) < 12 else 15, "ink", anchor="middle", ls=4)
        cols = 2 if len(marks) > 3 else 1
        colw = rx * .78
        for i, m in enumerate(marks):
            r_, c_ = divmod(i, cols)
            x = cx - (colw / 2 if cols == 2 else 0) + c_ * colw - 34
            y = cy - ry * .08 + r_ * 22
            survey_marker(s, x, y - 4, 5.5, "bg" if m in SELF_REPORTED else "copperfill")
            s.text(x + 10, y, m, "gar", 14, "ink")
    for lx, ly, label in route_labels:
        w = tw("gari", label, 13.5) + 14
        s.rect(lx - w / 2, ly - 12, w, 19, "bg", "copperfill", .8, rx=9)
        s.text(lx, ly + 2.5, label, "gari", 13.5, "copper", anchor="middle")
    # legend + compass
    s.rect(28, 652, 356, 56, "bg", "ink", .8, rx=4)
    survey_marker(s, 46, 667, 6)
    s.text(60, 671, "Surveyed landmark: used in a public repository", "gar", 13, "ink")
    survey_marker(s, 46, 683, 6, "bg")
    s.text(60, 687, "Reported landmark: on the profile's own toolkit list", "gar", 13, "ink")
    s.path("M40,699 h16", "copperfill", 1.6, dash="2 4")
    s.text(60, 703, "Trade route: how the regions connect in practice", "gar", 13, "ink")
    compass(s, 948, 672, 30, sway=False)
    s.text(500, 30, "THE TECHNOLOGY TOPOGRAPHY", "condb", 12, "ink2", anchor="middle", ls=4)
    s.save("topography", "Technology topography, a map of six regions. Languages: Java, TypeScript, JavaScript, Python, "
                         "SQL, HTML and CSS. Frontend: React, Next.js, Vite, Tailwind CSS. Backend: Spring Boot, "
                         "Node.js, Express, NestJS, FastAPI, Celery. Data: PostgreSQL, MongoDB, Redis, Prisma, Supabase, "
                         "Turso. Security: Scapy (used in a repository), and Burp Suite, Nmap, Wireshark, Volatility3 and "
                         "Ghidra (listed on the profile's toolkit). Delivery and "
                         "testing: Vercel, Render, Docker, GitHub Actions, Jest and Playwright.")


# ── PLATE IV: expedition cards ───────────────────────────────────────────
EXPEDITIONS = [
    dict(slug="devvault", no="01", name="DevVault", cls="KNOWLEDGE SYSTEM", created="2026-11-16",
         desc="A personal knowledge vault for developers. Paste a link from GitHub, YouTube, Instagram or the open "
              "web; it is captured with its metadata, organised and queued for later.",
         problem="Good resources get lost across tabs, bookmarks and chats.",
         stack="Next.js 15 · TypeScript · Supabase · PostgreSQL",
         status="DEPLOYED", where="devvault-nine.vercel.app", emblem="vault"),
    dict(slug="devspace", no="02", name="Arman's Devspace", cls="ENGINEERING WORKSPACE", created="2026-11-11",
         desc="A workspace that catalogues one hundred numbered software projects, each with its own roadmap, "
              "milestones and isolated workspace, laid out as a ten-by-ten grid.",
         problem="Keeping a long, deliberate build journey in order.",
         stack="Next.js 16 · TypeScript · Prisma · PostgreSQL",
         status="DEPLOYED", where="arman-devspace.vercel.app", emblem="grid"),
    dict(slug="siteshield", no="03", name="SiteShield", cls="SECURITY MONITOR", created="2026-06-19",
         desc="A multi-tenant monitor that inspects a site's security headers, TLS, DNS and cookie flags, then grades "
              "it from A to F and tracks the score over time.",
         problem="Site owners rarely see their public security posture.",
         stack="React · FastAPI · PostgreSQL · Redis · Celery",
         status="IN DEVELOPMENT", where="source on GitHub", emblem="shield"),
    dict(slug="netscope", no="04", name="NetScope", cls="NETWORK ANALYSIS", created="2026-05-12",
         desc="Captures and dissects network traffic, flags scans, floods and spoofing, and scores each host for risk "
              "in a live browser dashboard.",
         problem="Raw packet captures are hard to read as they happen.",
         stack="Python · Scapy · WebSockets",
         status="DEPLOYED", where="network-packet-analyzer-tan.vercel.app", emblem="radar"),
    dict(slug="tripboss", no="05", name="TripBoss", cls="TRAVEL PLATFORM", created="2026-07-06",
         desc="Flight and hotel search with per-user saved trips, rebuilt from a static travel site into a Node, "
              "Express and MongoDB application.",
         problem="The original site shipped its travel API keys to every browser.",
         stack="Node.js · Express · MongoDB · JWT",
         status="SOURCE ONLY", where="not deployed yet", emblem="route"),
    dict(slug="cineroulette", no="06", name="CineRoulette", cls="DISCOVERY", created="2026-07-11",
         desc="Set a mood and a filter or two, spin, and get one explained movie pick instead of another endless "
              "list.",
         problem="Too many films to choose from, and no decision.",
         stack="Next.js · NestJS · Prisma · PostgreSQL · Redis",
         status="DEPLOYED", where="cineroulette-web-nu.vercel.app", emblem="reel"),
]


def emblem(s, kind, cx, cy, r):
    s.circle(cx, cy, r, "bg2", "ink", 1.2)
    s.circle(cx, cy, r - 5, "none", "ink", .5)
    k = r * .55
    if kind == "vault":
        s.circle(cx, cy, k, "none", "copper", 1.6)
        for i in range(6):
            a = i * math.pi / 3
            s.path(f"M{cx},{cy} L{cx + k * .8 * math.cos(a):.1f},{cy + k * .8 * math.sin(a):.1f}", "copper", 1.6)
        s.circle(cx, cy, k * .22, "copperfill")
    elif kind == "grid":
        step = k * 2 / 5
        for i in range(5):
            for j in range(5):
                on = (i * 5 + j) % 3 == 0
                s.rect(cx - k + j * step + 1, cy - k + i * step + 1, step - 2, step - 2, "copperfill" if on else "none",
                       "copper", .8)
    elif kind == "shield":
        s.path(f"M{cx},{cy - k} L{cx + k * .8},{cy - k * .6} V{cy} C{cx + k * .8},{cy + k * .6} {cx + k * .3},"
               f"{cy + k * .85} {cx},{cy + k} C{cx - k * .3},{cy + k * .85} {cx - k * .8},{cy + k * .6} {cx - k * .8},"
               f"{cy} V{cy - k * .6} Z", "copper", 1.6)
        s.text(cx, cy + k * .38, "A", "fell", k * 1.1, "copper", anchor="middle")
    elif kind == "radar":
        for f in (1, .66, .33):
            s.circle(cx, cy, k * f, "none", "copper", .9)
        s.path(f"M{cx},{cy} L{cx + k * .7},{cy - k * .7}", "copper", 1.6)
        s.circle(cx + k * .45, cy + k * .2, 2.4, "signalfill")
        s.circle(cx - k * .3, cy - k * .4, 2, "copperfill")
    elif kind == "route":
        s.path(f"M{cx - k},{cy + k * .6} C{cx - k * .2},{cy + k * .9} {cx - k * .4},{cy - k * .2} {cx + k * .2},"
               f"{cy - k * .1} S{cx + k * .5},{cy - k * .9} {cx + k},{cy - k * .6}", "copper", 1.5, dash="3 3")
        s.circle(cx - k, cy + k * .6, 2.6, "copperfill")
        survey_marker(s, cx + k, cy - k * .65, 5)
    elif kind == "reel":
        s.circle(cx, cy, k, "none", "copper", 1.6)
        for i in range(5):
            a = i * 2 * math.pi / 5 - math.pi / 2
            s.circle(cx + k * .55 * math.cos(a), cy + k * .55 * math.sin(a), k * .2, "none", "copper", 1.2)
        s.circle(cx, cy, k * .12, "copperfill")


def build_expedition(theme, e):
    s = Svg(490, 352, theme)
    s.rect(0, 0, 490, 352, "bg", rx=12)
    contours(s, 420, 300, 140, 90, int(e["no"]) * 5, 4, "contour", .8)
    s.rect(.6, .6, 488.8, 350.8, "none", "ink", 1, rx=12)
    s.rect(8, 8, 474, 336, "none", "ink", .4, rx=8)
    s.text(26, 38, f"EXPEDITION {e['no']}", "monom", 10.5, "copper", ls=2)
    s.text(26, 54, f"OPENED {e['created']}", "mono", 9.5, "muted", ls=1.4)
    emblem(s, e["emblem"], 440, 52, 30)
    s.text(24, 98, e["name"].upper(), "fell", 30 if len(e["name"]) < 14 else 25, "ink", ls=1.5)
    cw = tw("condb", e["cls"], 10.5, 1.6) + 18
    s.rect(26, 110, cw, 20, "none", "copper", 1, rx=3)
    s.text(35, 124, e["cls"], "condb", 10.5, "copper", ls=1.6)
    y = s.lines(26, 154, wrap(e["desc"], "gar", 15, 436)[:3], "gar", 15, 20, "ink")
    s.text(26, y + 10, "OBJECTIVE", "mono", 9, "muted", ls=1.6)
    s.text(26, y + 28, e["problem"], "gari", 15, "ink2")
    s.path("M26,276 H464", "ink", .6)
    s.text(26, 296, "EQUIPMENT", "mono", 9, "muted", ls=1.6)
    s.text(26, 313, e["stack"], "condb", 12.5, "ink", ls=.4)
    col = {"DEPLOYED": "mineraldeep", "IN DEVELOPMENT": "copper", "SOURCE ONLY": "muted"}[e["status"]]
    s.text(26, 334, e["status"], "condb", 10.5, col, ls=1.6)
    s.text(26 + tw("condb", e["status"], 10.5, 1.6) + 10, 334, e["where"], "mono", 10, "ink2")
    s.save(f"expedition-{e['slug']}",
           f"Expedition {e['no']}: {e['name']}, {e['cls'].lower()}, opened {e['created']}. {e['desc']} Objective: "
           f"{e['problem']} Equipment: {e['stack']}. Status: {e['status'].lower()}, {e['where']}.")


# ── PLATE V: engineering constellation ───────────────────────────────────
# Stacks as stated in each project's own README (the six expeditions plus the archive).
PROJECT_STACKS = {
    "DevVault": ["Next.js", "TypeScript", "PostgreSQL", "Supabase"],
    "Arman's Devspace": ["Next.js", "TypeScript", "Prisma", "PostgreSQL", "Vitest", "Playwright"],
    "SiteShield": ["React", "Vite", "FastAPI", "Python", "PostgreSQL", "Redis", "Celery"],
    "NetScope": ["Python", "Scapy", "JavaScript", "Vercel", "Render"],
    "TripBoss": ["Node.js", "Express", "MongoDB", "JavaScript", "Jest"],
    "CineRoulette": ["Next.js", "NestJS", "Prisma", "PostgreSQL", "Redis", "TypeScript", "Tailwind CSS"],
    "IndusTrust Bank": ["Java", "Spring Boot", "PostgreSQL", "Docker", "Render"],
    "Student Management": ["Java", "Spring Boot", "PostgreSQL", "GitHub Actions", "Render"],
    "SnapURL": ["TypeScript", "Express", "Turso", "Vercel"],
    "GitAtlas": ["JavaScript", "HTML & CSS", "Vercel"],
    "GrabMedia": ["Node.js", "Express", "JavaScript"],
    "Disease Prediction": ["Python", "FastAPI", "Docker", "Vercel", "Render"],
    "fsociety-web": ["JavaScript", "HTML & CSS", "Vercel"],
}
DOMAIN = {"Java": "lang", "TypeScript": "lang", "JavaScript": "lang", "Python": "lang", "HTML & CSS": "lang",
          "Next.js": "front", "React": "front", "Vite": "front", "Tailwind CSS": "front",
          "Spring Boot": "back", "Node.js": "back", "Express": "back", "NestJS": "back", "FastAPI": "back",
          "Celery": "back", "Scapy": "sec",
          "PostgreSQL": "data", "MongoDB": "data", "Redis": "data", "Prisma": "data", "Supabase": "data",
          "Turso": "data",
          "Vercel": "ship", "Render": "ship", "Docker": "ship", "GitHub Actions": "ship", "Jest": "ship",
          "Vitest": "ship", "Playwright": "ship"}
DOMAIN_COLOR = {"lang": "ink", "front": "mineraldeep", "back": "copper", "data": "signal", "ship": "muted",
                "sec": "signal"}
DOMAIN_NAME = {"lang": "Languages", "front": "Frontend", "back": "Backend", "data": "Data",
               "ship": "Delivery & testing", "sec": "Security"}


STAR_CHART = {  # technology -> (column 0-8, row 0-3)
    "Next.js": (0, 0), "React": (1, 0), "Vite": (0, 1), "Tailwind CSS": (1, 1),
    "JavaScript": (3, 0), "HTML & CSS": (4, 0), "TypeScript": (5, 0), "Java": (3, 1), "Python": (4, 1),
    "Scapy": (5, 1),
    "Node.js": (6, 0), "Express": (7, 0), "NestJS": (8, 0), "Spring Boot": (6, 1), "FastAPI": (7, 1),
    "Celery": (8, 1),
    "Vercel": (0, 2), "Render": (1, 2), "Docker": (2, 2), "Jest": (3, 2), "Vitest": (0, 3),
    "GitHub Actions": (1, 3), "Playwright": (2, 3),
    "Prisma": (5, 2), "PostgreSQL": (6, 2), "Supabase": (7, 2), "Redis": (5, 3), "MongoDB": (7, 3), "Turso": (8, 3),
}
STAR_GROUPS = [  # constellation names drawn above each group: (domain, column, row)
    ("front", 0, 0), ("lang", 3, 0), ("back", 6, 0), ("ship", 0, 2), ("data", 5, 2),
]


def constellation_layout(W, H, seed=8):
    from itertools import combinations
    counts, edges = {}, {}
    for stack in PROJECT_STACKS.values():
        for t in stack:
            counts[t] = counts.get(t, 0) + 1
        for a, b in combinations(sorted(set(stack)), 2):
            edges[(a, b)] = edges.get((a, b), 0) + 1
    nodes = sorted(counts)
    # Each domain is its own small constellation, placed on a 9 x 4 chart grid; a fixed
    # per-star offset keeps it from looking like a table while staying deterministic.
    rows = [40, 150, 272, 382]
    rnd = random.Random(seed)
    pos = {}
    for n, (c, r) in sorted(STAR_CHART.items()):
        pos[n] = [55 + c * (W - 110) / 8 + rnd.uniform(-16, 16), rows[r] + (14 if c % 2 else -6) + rnd.uniform(-8, 8)]
    missing = set(nodes) - set(pos)
    assert not missing, f"no chart position for {missing}"
    return nodes, counts, edges, pos


def build_constellation(theme):
    W, H = 1000, 560
    s = Svg(W, H, theme)
    s.rect(0, 0, W, H, "sea", rx=16)
    rnd = random.Random(4)
    for _ in range(140):  # background stars
        s.circle(rnd.uniform(20, W - 20), rnd.uniform(20, H - 20), rnd.choice([.6, .8, 1.1]), "muted",
                 op=rnd.choice([.3, .45, .6]))
    s.rect(.6, .6, W - 1.2, H - 1.2, "none", "ink", 1, rx=16)
    nodes, counts, edges, pos = constellation_layout(W - 40, H - 110)
    ox, oy = 20, 30
    for i, ((a, b), w) in enumerate(sorted(edges.items())):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        s.path(f"M{x1 + ox:.1f},{y1 + oy:.1f} L{x2 + ox:.1f},{y2 + oy:.1f}", "ink2", .5 + .45 * (w - 1),
               op=(.13, .32, .5)[min(w, 3) - 1], cls="dr", delay=round(.2 + i * .01, 2), t=1.2)
    for n in nodes:
        x, y = pos[n][0] + ox, pos[n][1] + oy
        r = 3 + 1.6 * counts[n]
        col = DOMAIN_COLOR[DOMAIN[n]]
        s.circle(x, y, r + 4, col, op=.18)
        # a four-point star glyph
        k = r + 2
        s.path(f"M{x},{y - k} Q{x},{y} {x + k},{y} Q{x},{y} {x},{y + k} Q{x},{y} {x - k},{y} Q{x},{y} {x},{y - k} Z",
               col, .6, col)
        halo = f'stroke="{s.c("sea")}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'
        s.text(x, y + r + 16, n, "gar", 14, "ink", anchor="middle", extra=halo)
        s.text(x, y + r + 29, f"{counts[n]} project{'s' if counts[n] > 1 else ''}", "mono", 9, "muted",
               anchor="middle", extra=halo)
    for dom, c, r in STAR_GROUPS:
        gx = 20 + 55 + c * (W - 40 - 110) / 8 - 30
        gy = 30 + [40, 150, 272, 382][r] - 34
        s.text(gx, gy, DOMAIN_NAME[dom].upper(), "condb", 10, DOMAIN_COLOR[dom], ls=2.2, op=.85)
    # legend
    lx, ly = 28, H - 50
    s.rect(lx, ly, W - 56, 32, "bg", "ink", .8, rx=4)
    x = lx + 14
    for dom in ("lang", "front", "back", "data", "ship", "sec"):
        s.circle(x + 5, ly + 16, 5, DOMAIN_COLOR[dom])
        s.text(x + 16, ly + 20.5, DOMAIN_NAME[dom], "gar", 13.5, "ink")
        x += tw("gar", DOMAIN_NAME[dom], 13.5) + 40
    s.text(W - 42, ly + 20.5, f"{len(PROJECT_STACKS)} projects · star size = projects using it", "gari", 13, "ink2",
           anchor="end")
    s.save("constellation", "Engineering constellation. Each star is a technology; lines join technologies used together "
                            "in the same project, across 13 public projects. Most used: " +
           ", ".join(f"{n} ({c})" for n, c in sorted(counts.items(), key=lambda kv: -kv[1])[:8]) + ".")


# ── PLATE VI: the active frontier ────────────────────────────────────────
def build_frontier(theme):
    import datetime as dt
    surveyed = dt.date.fromisoformat(SURVEY["surveyed"])
    start = surveyed - dt.timedelta(days=30)
    skip = {"arman080325"}
    recent = sorted((r for r in SURVEY["repositories"] if r["name"] not in skip
                     and dt.date.fromisoformat(r["pushed"]) >= start), key=lambda r: r["pushed"])
    W, H = 1000, 330
    s = Svg(W, H, theme)
    s.rect(0, 0, W, H, "bg", rx=16)
    contours(s, 860, 120, 220, 150, 41, 6, "contour", .8)
    s.rect(.6, .6, W - 1.2, H - 1.2, "none", "ink", 1, rx=16)
    x0, x1, axis = 60, 940, 250
    span = (surveyed - start).days
    s.path(f"M{x0},{axis} H{x1}", "ink", 1.2)
    for k in range(0, span + 1, 5):
        x = x0 + (x1 - x0) * k / span
        s.path(f"M{x:.1f},{axis} v6", "ink", 1)
        day = start + dt.timedelta(days=k)
        s.text(x, axis + 22, day.strftime("%d %b").upper(), "mono", 9.5, "muted", anchor="middle", ls=.6)
    # the frontier line: a hatched band ending at the survey date
    s.path(f"M{x1},{40} V{axis}", "signal", 1.6, dash="4 4")
    s.text(x1 - 6, 36, "SURVEY LINE · 2 DEC 2026", "condb", 10.5, "signal", anchor="end", ls=1.4)
    lanes = [axis - 30 - 32 * i for i in range(6)]
    taken = []
    for i, r in enumerate(recent):
        d = dt.date.fromisoformat(r["pushed"])
        x = x0 + (x1 - x0) * (d - start).days / span
        w = tw("gar", r["name"], 14) + 22
        flip = x + w > x1 - 12  # near the survey line: write the name to the left of its marker
        lo, hi = (x - w, x + 6) if flip else (x - 6, x + w)
        lane = 0
        while any(l == lane and not (hi < a or lo > b) for l, a, b in taken) and lane < len(lanes) - 1:
            lane += 1
        taken.append((lane, lo, hi))
        y = lanes[lane]
        s.path(f"M{x:.1f},{axis} V{y + 6}", "copperfill", 1, op=.8)
        s.circle(x, y, 4.2, "copperfill", "ink", .8, cls="fi", d=round(.2 + i * .1, 2))
        s.text(x - 9 if flip else x + 9, y + 4.5, r["name"], "gar", 14, "ink", anchor="end" if flip else None,
               cls="fi", d=round(.25 + i * .1, 2))
    s.text(x0, axis + 50, f"{len(recent)} repositories received commits in the 30 days before the survey "
                          f"(public push dates, profile repository excluded).", "gari", 14, "ink2")
    s.save("frontier", "The active frontier: repositories pushed in the 30 days before 2 December 2026: " +
           ", ".join(f"{r['name']} ({r['pushed']})" for r in recent) + ".")
    return recent


# ── PLATE VII: chronology ────────────────────────────────────────────────
WAYPOINTS = [  # (repository whose creation date marks the step, label, note)
    ("demo-file", "First commit", "first public repository"),
    ("Student-Management-System", "Java Swing records app", "desktop app on Oracle"),
    ("Codepipeline-demo-main", "Pipelines", "CI/CD and DevSecOps exercises"),
    ("IWT-TRAVEL-WEBSITE-PROJECT", "Travel site", "the static site TripBoss grew from"),
    ("Disease_Prediction_Project", "First ML model", "symptom-based prediction"),
    ("DevTrackr-Learning-Progress", "DevTrackr", "learning progress tracker"),
    ("Network-packet-analyzer", "NetScope", "network traffic analysis"),
    ("SiteShield-Web", "SiteShield", "security posture monitor"),
    ("Banking-Management-System-Java", "The rebuilds", "Spring Boot bank and records platform"),
    ("cineroulette", "CineRoulette", "Next.js and NestJS"),
    ("GitAtlas-Project", "GitAtlas · SnapURL", "developer tools"),
    ("DevVault", "Devspace · DevVault", "knowledge and workspace tools"),
]


def build_chronology(theme):
    import datetime as dt
    created = {r["name"]: r["created"] for r in SURVEY["repositories"]}
    pts = [(created[name], label, note) for name, label, note in WAYPOINTS]
    W, H = 1000, 470
    s = Svg(W, H, theme)
    s.rect(0, 0, W, H, "bg", rx=16)
    contours(s, 140, 120, 200, 110, 51, 5, "contour", .8)
    contours(s, 860, 380, 220, 120, 57, 5, "contour", .8)
    s.rect(.6, .6, W - 1.2, H - 1.2, "none", "ink", 1, rx=16)
    # route: two rows, left to right then right to left, like a trail across the sheet
    n = len(pts)
    top_n = (n + 1) // 2
    row1 = [(90 + i * (820 / (top_n - 1)), 150) for i in range(top_n)]
    row2 = [(910 - i * (820 / (n - top_n - 1)), 350) for i in range(n - top_n)]
    coords = row1 + row2
    d = f"M{coords[0][0]:.1f},{coords[0][1]}"
    for i in range(1, len(coords)):
        (xa, ya), (xb, yb) = coords[i - 1], coords[i]
        if ya == yb:
            d += f" C{(xa + xb) / 2:.1f},{ya - 18 if i % 2 else ya + 18} {(xa + xb) / 2:.1f},{yb - 18 if i % 2 else yb + 18} {xb:.1f},{yb}"
        else:  # the turn at the right edge
            d += f" C{xa + 90:.1f},{ya} {xb + 90:.1f},{yb} {xb:.1f},{yb}"
    s.path(d, "ink2", 1.4, dash="1 6", op=.9)
    s.path(d, "copperfill", 2.2, cls="dr", delay=.2, t=4)
    for i, ((x, y), (date, label, note)) in enumerate(zip(coords, pts)):
        dd = dt.date.fromisoformat(date)
        up = (i % 2 == 0)
        ty = y - 34 if up else y + 40
        s.circle(x, y, 7, "bg", "ink", 1.3)
        s.circle(x, y, 3, "copperfill")
        s.text(x, ty - 18 if up else ty, dd.strftime("%b %Y").upper(), "monom", 10, "copper", anchor="middle", ls=1.2)
        s.text(x, ty if up else ty + 18, label, "garm", 15, "ink", anchor="middle")
        s.text(x, (ty + 15) if up else ty + 33, note, "gari", 12.5, "ink2", anchor="middle")
    survey_marker(s, coords[-1][0] - 22, coords[-1][1] - 2, 8, "signalfill")
    s.text(500, 444, "Dates are the creation dates of the public repositories that mark each step.", "gari", 13.5,
           "muted", anchor="middle")
    s.text(500, 34, "EXPEDITION CHRONOLOGY", "condb", 12, "ink2", anchor="middle", ls=4)
    s.save("chronology", "Expedition chronology by repository creation date: " +
           "; ".join(f"{dt.date.fromisoformat(dte).strftime('%B %Y')}: {lab} ({note})" for dte, lab, note in pts) + ".")


# ── PLATE IX: return to base (footer) ────────────────────────────────────
def build_footer(theme):
    W, H = 1000, 320
    s = Svg(W, H, theme)
    frame(s, 14, 16)
    contours(s, 500, 170, 420, 150, 61, 8, "contour", .8)
    graticule(s, 19, 19, 981, 301, 160, label=False)
    cx, cy = 500, 160
    s.circle(cx, cy, 118, "bg", "ink", 1.3)
    s.ring_text(cx, cy, 104, "FIELD ATLAS  ✦  EDITION 08  ✦  ARMAN AHEMAD KHAN  ✦  BHUBANESWAR  ✦  RETURN TO BASE  ✦  ",
                "condb", 11, "ink", ls=2.4)
    s.circle(cx, cy, 92, "none", "ink", .6)
    compass(s, cx, cy, 70)
    s.add(f'<circle class="beacon" cx="{cx}" cy="{cy}" r="10" fill="{s.c("signalfill")}" opacity=".5"/>')
    s.text(60, 120, "The expedition continues at", "gari", 19, "ink2")
    s.text(60, 150, "arman-portfolio.online", "fell", 26, "copper", ls=1)
    s.path(f"M60,160 H{60 + tw('fell', 'arman-portfolio.online', 26, 1):.0f}", "copper", 1, cls="dr", delay=.4)
    s.text(60, 186, "github.com/arman080325", "mono", 12, "ink2")
    s.text(940, 120, "20.2961° N", "mono", 13, "ink", anchor="end", ls=1)
    s.text(940, 140, "85.8245° E", "mono", 13, "ink", anchor="end", ls=1)
    s.text(940, 168, "Surveyed 2 December 2026", "gari", 15, "ink2", anchor="end")
    s.text(940, 188, "Edition 08 of the profile", "gari", 15, "ink2", anchor="end")
    s.text(500, 296, "END OF ATLAS", "condb", 11, "muted", anchor="middle", ls=6)
    s.save("footer", "Return to base. The expedition continues at arman-portfolio.online and github.com/arman080325. "
                     "Field Atlas, Edition 08, Bhubaneswar, surveyed 2 December 2026.")


def write_ascii_text():
    rows = ascii_portrait(invert=False)
    header = ("ARCHIVE AK-001 · SUBJECT ARMAN AHEMAD KHAN\n"
              "PORTRAIT: ASCII rendering of the GitHub avatar (github.com/arman080325.png, 460 x 460)\n"
              f"{PORTRAIT_COLS} columns · ramp \"{RAMP}\" (light to dark) · cell aspect {PORTRAIT_ASPECT}\n\n")
    with open(os.path.join(OUT, "avatar-ascii.txt"), "w", encoding="utf-8") as f:
        f.write(header + "\n".join(r.rstrip() for r in rows) + "\n")
    return rows


def main():
    write_ascii_text()
    for theme in THEMES:
        build_cover(theme)
        for p in PLATES:
            build_plate(theme, *p)
        build_topography(theme)
        for e in EXPEDITIONS:
            build_expedition(theme, e)
        build_constellation(theme)
        build_frontier(theme)
        build_chronology(theme)
        build_footer(theme)


if __name__ == "__main__":
    main()
