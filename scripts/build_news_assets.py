#!/usr/bin/env python3
"""Print the static pages of "The Daily Commit" (the newspaper edition of the README).

Usage:
    pip install fonttools brotli
    python3 scripts/build_news_assets.py           # writes assets/newspaper/*.svg

The front page and the data pages (markets, weather, sports, almanac) are printed
from live GitHub data by scripts/build_news_live.py inside the workflow.
"""
import os

import news_kit as K
from news_kit import (GREY, INK, INK2, PAPER, PAPER2, PINK, RULE, Svg, arrow_right, double_rule, newsprint, tw,
                      wrap)

OUT = os.path.join(K.ROOT, "assets", "newspaper")


def out(name):
    return os.path.join(OUT, name)


# ── section headers ──────────────────────────────────────────────────────
def build_section(slug, page, title, sub):
    s = Svg(1000, 72)
    newsprint(s)
    double_rule(s, 24, 976, 12)
    s.rect(24, 26, 46, 30, INK)
    s.text(47, 47, page, "typeb", 14, PAPER, anchor="middle", ls=.5)
    s.text(86, 51, title.upper(), "head", 26, INK, ls=2.5)
    s.text(976, 48, sub, "bodyi", 13.5, INK2, anchor="end")
    s.line(24, 64, 976, 64, RULE, .8)
    s.save(out(f"section-{slug}.svg"), f"{page} {title}: {sub}")


# ── index tabs (navigation) ──────────────────────────────────────────────
TABS = [("technology", "A2", "Technology"), ("markets", "B1", "Markets"), ("weather", "B2", "Weather & Sports"),
        ("classifieds", "C1", "Classifieds"), ("opinion", "C2", "Opinion")]


def build_tab(slug, page, label):
    w = int(tw("typeb", page, 12) + tw("bodyb", label, 14) + 50)
    s = Svg(w, 36)
    newsprint(s)
    s.rect(0, 0, 34, 36, INK)
    s.text(17, 23, page, "typeb", 12, PAPER, anchor="middle")
    s.text(44, 23.5, label, "bodyb", 14, INK)
    s.save(out(f"tab-{slug}.svg"), f"{page} {label}")


# ── project stories ──────────────────────────────────────────────────────
STORIES = [
    ("netscope", "SECURITY", "New dashboard watches the network as it happens", "VERCEL + RENDER",
     "NetScope captures traffic with Scapy, breaks down protocols and raises alerts for SYN floods, port scans, "
     "ARP spoofing and DNS tunnelling, scoring every host for risk.",
     "Demo mode runs with no root and no live interface.", "Python · Scapy · WebSockets", True),
    ("fsociety", "CULTURE", "Hacker portfolio stages a cinematic debut", "VERCEL",
     "A dark, film-styled security portfolio with a boot sequence, an attack-tree visualiser, in-browser tools and a "
     "learning roadmap that remembers your progress.",
     "Built with plain HTML, CSS and JavaScript.", "HTML · CSS · JavaScript", True),
    ("industrust", "FINANCE", "Student-built bank balances every rupee twice", "RENDER + NEON",
     "A console banking app rebuilt in Spring Boot, with a double-entry ledger, BigDecimal money and transfers that "
     "lock both accounts in a fixed order so they cannot deadlock.",
     "Passwords and transaction PINs are BCrypt-hashed.", "Spring Boot · PostgreSQL · Docker", True),
    ("sms", "EDUCATION", "Old desktop records system moves to the cloud", "RENDER + NEON",
     "A Java Swing and Oracle app rebuilt as a Spring Boot REST service, with analytics, CSV export and an "
     "integration test suite that runs on every push.",
     "Needless personal data was removed in the rebuild.", "Spring Boot · PostgreSQL · Actions", True),
    ("snapurl", "TECHNOLOGY", "Short links that expire on their own", "VERCEL",
     "A serverless shortener on Vercel functions and Turso edge SQLite, with custom aliases and links that delete "
     "themselves when their time is up.",
     "Base62 short links, generated in milliseconds.", "TypeScript · Express · Turso", True),
    ("cineroulette", "ENTERTAINMENT", "End of the endless scroll: one film, explained", "VERCEL",
     "Pick a mood, spin, and get a single weighted pick, with scores normalized per language and region so cinema "
     "from everywhere competes fairly.",
     "Never a coin flip: every pick says why.", "Next.js · NestJS · Prisma · Redis", True),
    ("gitatlas", "DEVELOPERS", "Field guide to Git panic reaches 381 commands", "VERCEL",
     "Every command in plain English with a real use case, plus 17 recovery playbooks and a warning before anything "
     "that rewrites history.",
     "No build step, no install, no account.", "HTML · CSS · JavaScript", True),
    ("grabmedia", "MEDIA", "Downloader keeps its keys out of the browser", "GITHUB PAGES + RENDER",
     "Saves public Instagram and YouTube media up to 2160p through an Express proxy with Helmet headers, rate limits "
     "and CORS locked to its own front end.",
     "Twenty downloads a minute per visitor, by design.", "Node.js · Express · Helmet", True),
    ("disease", "HEALTH", "Model names 41 diseases and shows its working", "VERCEL + RENDER",
     "A RandomForest and ExtraTrees ensemble maps 132 symptoms to 41 conditions, explains each result with SHAP and "
     "exports a PDF report.",
     "A student project, not a medical device.", "FastAPI · scikit-learn · SHAP", True),
    ("siteshield", "SECURITY", "Watchdog for website security takes shape", "IN DEVELOPMENT",
     "A multi-tenant SaaS that grades TLS, headers, cookies and DNS hygiene from A to F, re-scans on a schedule and "
     "raises an alert when a grade drops.",
     "Every check is passive: it only reads what is public.", "React · FastAPI · Celery", False),
]


def build_story(slug, kicker, headline, dateline, body, quote, stack, live):
    s = Svg(490, 300)
    newsprint(s)
    s.text(24, 34, kicker, "typeb", 11, PINK, ls=1.6)
    if not live:
        lw = tw("typeb", "DEVELOPING STORY", 10, 1.2) + 16
        s.rect(466 - lw, 21, lw, 19, PINK)
        s.text(466 - lw / 2, 34.5, "DEVELOPING STORY", "typeb", 10, PAPER, anchor="middle", ls=1.2)
    y = 64
    for line in wrap(headline, "head7", 22, 442)[:2]:
        s.text(24, y, line, "head7", 22, INK)
        y += 27
    s.text(24, y + 2, "BY ARMAN AHEMAD KHAN", "type", 10, GREY, ls=1)
    s.line(24, y + 12, 466, y + 12, RULE, .6)
    by = y + 34
    lead = f"{dateline} — "
    s.text(24, by, lead, "typeb", 11.5, INK, ls=.3)
    indent = tw("typeb", lead, 11.5, .3) + 2
    by = s.para(24, by, body, "body", 13, 442, 18.5, indent=indent, indent_lines=1, max_lines=4)
    s.line(24, by + 2, 54, by + 2, PINK, 2)
    s.text(24, by + 22, quote, "bodyi", 13, INK2)
    s.line(24, 262, 466, 262, RULE, .8)
    s.text(24, 284, stack, "type", 11, INK2)
    cta = "READ IT LIVE" if live else "FOLLOW THE BUILD"
    s.text(444, 284, cta, "typeb", 11, PINK, anchor="end", ls=1)
    arrow_right(s, 450, 280, PINK, 5, 1.6)
    s.save(out(f"story-{slug}.svg"), f"{kicker.title()}: {headline}. {body} {quote} Stack: {stack}."
                                     + ("" if live else " In development."))


# ── classifieds ──────────────────────────────────────────────────────────
ADS = [
    ("FOR HIRE", "Full-stack developer. Spring Boot, Node.js, FastAPI, React and Next.js. Ships to Vercel and "
                 "Render with CI. Inquire at arman-portfolio.online."),
    ("WANTED", "Systems that need breaking, with written permission. Web AppSec, recon and clear reports. "
               "Scope respected, findings disclosed responsibly."),
    ("TOOLS OF THE TRADE", "Burp Suite, Nmap, Wireshark, Metasploit, Hashcat, Volatility3 and Ghidra, kept on a "
                           "Kali Linux workstation."),
    ("DATA SERVICES", "PostgreSQL, MySQL, MongoDB, Redis and Prisma. Docker and GitHub Actions included at no extra "
                      "charge."),
    ("LANGUAGES SPOKEN", "Java, Python, TypeScript, JavaScript, PHP, HTML and CSS. Fluent in reading other people's "
                         "logs."),
    ("TRAINING", "PortSwigger Web Security Academy, TryHackMe and HackTheBox. Memory forensics with MemLabs in "
                 "progress."),
    ("LOST AND FOUND", "Found: one SQL injection in a query string. Now parameterized and re-tested. Owner may "
                       "collect at any time."),
    ("NOTICE", "Graduation expected in 2027, B.Tech in Computer Science and Engineering, Silicon Institute of "
               "Technology, Bhubaneswar."),
]


def build_classifieds():
    cols, gap, x0, top = 4, 14, 24, 74
    cw = (952 - gap * (cols - 1)) / cols
    boxes = []
    for title, text in ADS:
        lines = wrap(text, "body", 12.5, cw - 24)
        boxes.append((title, lines, 50 + len(lines) * 17 + 10))
    row_h = [max(b[2] for b in boxes[r * cols:(r + 1) * cols]) for r in range(2)]
    s = Svg(1000, int(top + sum(row_h) + gap + 34))
    newsprint(s)
    s.text(24, 44, "CLASSIFIED ADVERTISEMENTS", "head", 20, INK, ls=2)
    s.text(976, 42, "Rates: one star per line", "bodyi", 13, INK2, anchor="end")
    s.line(24, 56, 976, 56, RULE, 2)
    for i, (title, lines, _) in enumerate(boxes):
        r, c = divmod(i, cols)
        x = x0 + c * (cw + gap)
        y = top + sum(row_h[:r]) + r * gap
        s.rect(x, y, cw, row_h[r], "none", RULE, 1)
        s.add(f'<g class="fi" style="--d:{.1 + i * .08:.2f}s">')
        s.text(x + cw / 2, y + 26, title, "typeb", 12.5, PINK if i in (0, 1) else INK, anchor="middle", ls=1.2)
        s.line(x + 12, y + 36, x + cw - 12, y + 36, RULE, .6)
        for j, ln in enumerate(lines):
            s.text(x + 12, y + 56 + j * 17, ln, "body", 12.5, INK)
        s.add("</g>")
    s.save(out("classifieds.svg"), "Classified advertisements. " + " ".join(f"{t}: {x}" for t, x in ADS))


# ── opinion ──────────────────────────────────────────────────────────────
OPINION = [
    "Every app I ship gets a second, less friendly visit from me. I log in with the wrong password, send the "
    "wrong input and ask for somebody else's record. If it breaks, it breaks in front of me instead of a stranger.",
    "That habit only works with rules. I test what I own or what I am authorized to test: CTFs, home labs and "
    "approved programs. I stay inside the scope, and I report what I find to the people who can fix it.",
    "Building and breaking are not two careers. They are the same job done twice, and the second pass is the one "
    "that keeps the people using it safe.",
]


def build_opinion():
    cw, gap = 296, 32
    lines = [wrap(t, "body", 13.5, cw) for t in OPINION]
    h = 150 + max(len(l) for l in lines) * 20 + 20
    s = Svg(1000, h)
    newsprint(s)
    s.text(24, 38, "OPINION", "typeb", 11.5, PINK, ls=2)
    s.text(24, 82, "Break it before someone else does", "head", 34, INK)
    s.text(24, 110, "By Arman Ahemad Khan, full-stack developer and Cybersecurity Intern", "bodyi", 14, INK2)
    s.line(24, 124, 976, 124, RULE, .8)
    for i, ls in enumerate(lines):
        x = 24 + i * (cw + gap)
        if i:
            s.line(x - gap / 2, 140, x - gap / 2, h - 18, RULE, .6)
        for j, ln in enumerate(ls):
            s.text(x, 150 + j * 20, ln, "body", 13.5, INK)
    s.save(out("opinion.svg"), "Opinion: Break it before someone else does. " + " ".join(OPINION))


# ── back page (footer) ───────────────────────────────────────────────────
def build_footer():
    s = Svg(1000, 160)
    newsprint(s)
    double_rule(s, 24, 976, 18)
    s.text(500, 74, "The Daily Commit", "black", 38, INK, anchor="middle")
    s.text(500, 100, "Printed in Bhubaneswar. Delivered by GitHub Actions every 12 hours.", "bodyi", 14, INK2,
           anchor="middle")
    s.text(500, 128, "SUBSCRIBE AT ARMAN-PORTFOLIO.ONLINE", "typeb", 12.5, PINK, anchor="middle", ls=1.5)
    import random
    rnd = random.Random(2027)
    x = 846
    while x < 960:
        w = rnd.choice([1.2, 1.2, 2.2, 3.2])
        s.rect(x, 44, w, 62, INK)
        x += w + rnd.choice([1.4, 2.2, 3])
    s.text(903, 122, "0 2027 00001 7", "type", 10, INK2, anchor="middle", ls=1)
    s.text(24, 76, "VOL. XXVII", "typeb", 11, INK2, ls=1)
    s.text(24, 96, "BACK PAGE", "typeb", 11, INK2, ls=1)
    s.line(24, 148, 976, 148, RULE, .8)
    s.save(out("footer.svg"), "The Daily Commit, printed in Bhubaneswar and delivered by GitHub Actions every 12 "
                              "hours. Subscribe at arman-portfolio.online.")


SECTIONS = [
    ("technology", "A2", "Technology", "Ten systems, reported from the field. Tap a story to read it live."),
    ("markets", "B1", "Markets", "Languages traded on the commit exchange"),
    ("weather", "B2", "Weather & Sports", "The forecast, the box score and the almanac"),
    ("classifieds", "C1", "Classifieds", "Skills, tools and notices"),
    ("opinion", "C2", "Opinion", "From the desk of the editor"),
]


def main():
    for sec in SECTIONS:
        build_section(*sec)
    for t in TABS:
        build_tab(*t)
    for st in STORIES:
        build_story(*st)
    build_classifieds()
    build_opinion()
    build_footer()


if __name__ == "__main__":
    main()
