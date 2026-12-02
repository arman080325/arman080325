#!/usr/bin/env python3
"""Print the live pages of "The Daily Commit" from real GitHub data.

Runs inside the "Generate contribution graphs" workflow every 12 hours and writes:

    front.svg      front page: today's date, edition number (= contributions), an
                   ASCII photograph made from the current GitHub avatar, the lead
                   story and a ticker of the latest commits
    markets.svg    languages traded like stocks: repos, commits and share of code
    weather.svg    commit forecast: streak, conditions and the last seven days
    sports.svg     season box score: commits, PRs, issues, stars, streaks
    almanac.svg    the year in commits, one dot per day

Usage:
    GITHUB_TOKEN=... python3 scripts/build_news_live.py --user arman080325 --out dist
    python3 scripts/build_news_live.py --sample --out /tmp/preview          # offline preview
"""
import argparse
import datetime as dt
import io
import json
import math
import os
import random
import urllib.request

import news_kit as K
from news_kit import (GREY, INK, INK2, PAPER, PAPER2, PINK, PINK2, RULE, Svg, arrow_right, ascii_plates,
                      double_rule, draw_ascii_photo, fit, newsprint, star, tw)

QUERY = """
query($login: String!) {
  user(login: $login) {
    avatarUrl(size: 460)
    pullRequests { totalCount }
    issues { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        stargazerCount
        primaryLanguage { name }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
        defaultBranchRef { target { ... on Commit { history(first: 3) { nodes {
          messageHeadline committedDate author { user { login } }
        } } } } }
      }
    }
    contributionsCollection {
      totalCommitContributions
      commitContributionsByRepository(maxRepositories: 100) {
        contributions { totalCount }
        repository { primaryLanguage { name } }
      }
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
TICKERS = {"JavaScript": "JS", "TypeScript": "TS", "Python": "PY", "Java": "JAVA", "HTML": "HTML", "CSS": "CSS",
           "C": "C", "C++": "CPP", "PHP": "PHP", "Shell": "SH", "Jupyter Notebook": "IPYNB", "HCL": "HCL",
           "Go": "GO", "Rust": "RS", "Kotlin": "KT"}


# ── data ─────────────────────────────────────────────────────────────────
def fetch(login, token):
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "the-daily-commit"})
    with urllib.request.urlopen(req, timeout=90) as r:
        payload = json.load(r)
    if "errors" in payload and not payload.get("data"):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def load_avatar(url):
    """The current avatar; falls back to the copy in the repo if it cannot be downloaded."""
    from PIL import Image
    if url:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "the-daily-commit"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return Image.open(io.BytesIO(r.read()))
        except Exception as e:
            print(f"warning: avatar download failed ({e}); using the fallback copy")
    return Image.open(os.path.join(K.ROOT, "assets", "newspaper", "avatar-fallback.jpg"))


def sample(login):
    rnd = random.Random(7)
    end = dt.date(2026, 12, 2)
    start = end - dt.timedelta(days=370)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    weeks, week, d = [], [], start
    while d <= end:
        busy = .2 + .7 * (d >= dt.date(2026, 5, 20))
        n = 0 if rnd.random() > busy else rnd.choice([1, 2, 3, 5, 8, 13, 30])
        if d >= end - dt.timedelta(days=36):
            n = max(n, 1)
        week.append({"date": d.isoformat(), "contributionCount": n})
        if len(week) == 7:
            weeks.append({"contributionDays": week})
            week = []
        d += dt.timedelta(days=1)
    if week:
        weeks.append({"contributionDays": week})
    langs = [("JavaScript", 700), ("TypeScript", 540), ("C", 520), ("CSS", 465), ("HTML", 420), ("Java", 400)]
    msgs = [("arman-devspace", "feat: complete PostgreSQL persistence for notes"),
            ("arman-learning-streak", "log: 2026-12-02"), ("SiteShield-Web", "feat(scanner): TLS configuration checks"),
            ("fsociety-web", "refine attack tree animations"), ("GitAtlas-Project", "add detached HEAD playbook")]
    nodes = []
    for i in range(30):
        lang = langs[i % 6]
        m = msgs[i] if i < len(msgs) else None
        when = dt.datetime(2026, 12, 2, 9, 0) - dt.timedelta(hours=i * 7 + 2)
        nodes.append({"name": m[0] if m else f"repo-{i}", "stargazerCount": 1 if i < 30 else 0,
                      "primaryLanguage": {"name": ["JavaScript", "Java", "Python", "TypeScript", "HTML", "CSS"][i % 6]},
                      "languages": {"edges": [{"size": lang[1] * 1000, "node": {"name": lang[0]}}]},
                      "defaultBranchRef": {"target": {"history": {"nodes": [
                          {"messageHeadline": m[1], "committedDate": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                           "author": {"user": {"login": login}}}] if m else []}}}})
    total = sum(x["contributionCount"] for w in weeks for x in w["contributionDays"])
    return {"avatarUrl": None, "pullRequests": {"totalCount": 76}, "issues": {"totalCount": 1},
            "repositories": {"totalCount": 32, "nodes": nodes},
            "contributionsCollection": {
                "totalCommitContributions": 586,
                "commitContributionsByRepository": [
                    {"contributions": {"totalCount": c}, "repository": {"primaryLanguage": {"name": n}}}
                    for n, c in (("Java", 208), ("JavaScript", 119), ("Python", 79), ("TypeScript", 63), ("HTML", 42))],
                "contributionCalendar": {"totalContributions": total, "weeks": weeks}}}


def summarise(user, login):
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [x for w in cal["weeks"] for x in w["contributionDays"]]
    counts = [x["contributionCount"] for x in days]
    cur, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1
    while i >= 0 and counts[i] > 0:
        cur += 1
        i -= 1
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    share, by_repo, by_commit, events = {}, {}, {}, []
    for repo in user["repositories"]["nodes"]:
        for e in (repo.get("languages") or {}).get("edges") or []:
            share[e["node"]["name"]] = share.get(e["node"]["name"], 0) + e["size"]
        pl = (repo.get("primaryLanguage") or {}).get("name")
        if pl:
            by_repo[pl] = by_repo.get(pl, 0) + 1
        target = (repo.get("defaultBranchRef") or {}).get("target") or {}
        for c in (target.get("history") or {}).get("nodes") or []:
            author = ((c.get("author") or {}).get("user") or {}).get("login")
            if author and author.lower() != login.lower():
                continue
            events.append((c["committedDate"], repo["name"], c["messageHeadline"]))
    for item in cc.get("commitContributionsByRepository") or []:
        pl = ((item.get("repository") or {}).get("primaryLanguage") or {}).get("name")
        if pl:
            by_commit[pl] = by_commit.get(pl, 0) + item["contributions"]["totalCount"]
    events.sort(reverse=True)
    return dict(total=cal["totalContributions"], current=cur, longest=longest, days=days, weeks=cal["weeks"],
                commits=cc.get("totalCommitContributions", 0), prs=user["pullRequests"]["totalCount"],
                issues=user["issues"]["totalCount"], repos=user["repositories"]["totalCount"],
                stars=sum(r["stargazerCount"] for r in user["repositories"]["nodes"]),
                active=sum(1 for c in counts if c), best=max(counts or [0]),
                share=sorted(share.items(), key=lambda kv: -kv[1]), by_repo=by_repo, by_commit=by_commit,
                events=events[:6], avatar=user.get("avatarUrl"))


def ago(when, now):
    t = dt.datetime.strptime(when, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    h = max(0, (now - t).total_seconds()) / 3600
    return f"{int(h * 60)}m ago" if h < 1 else (f"{int(h)}h ago" if h < 24 else f"{int(h // 24)}d ago")


def conditions(n):
    """Commit count for a day as a weather condition."""
    if n >= 10:
        return "sun", "Sunny"
    if n >= 3:
        return "part", "Bright spells"
    if n >= 1:
        return "cloud", "Overcast"
    return "calm", "Calm"


def weather_icon(s, cx, cy, kind, r=13):
    if kind in ("sun", "part"):
        sx, sy = (cx, cy) if kind == "sun" else (cx - 5, cy - 5)
        rr = r * (.55 if kind == "sun" else .45)
        s.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{rr:.1f}" fill="{PINK}"/>')
        for i in range(8):
            a = i * math.pi / 4
            s.line(sx + (rr + 3) * math.cos(a), sy + (rr + 3) * math.sin(a), sx + (rr + 7) * math.cos(a),
                   sy + (rr + 7) * math.sin(a), PINK, 1.6)
    if kind in ("part", "cloud"):
        ox, oy = (cx + 3, cy + 4) if kind == "part" else (cx, cy + 2)
        s.path(f"M{ox - 12},{oy + 6} a6,6 0 0 1 1,-11 a8,8 0 0 1 15,-2 a6,6 0 0 1 8,6 a6,6 0 0 1 -2,7 z",
               INK, 1.6, PAPER)
    if kind == "calm":
        for k in range(3):
            s.path(f"M{cx - 12},{cy - 6 + k * 6} q6,-4 12,0 t12,0", GREY, 1.5)


# ── pages ────────────────────────────────────────────────────────────────
def build_front(d, out, photo):
    s = Svg(1000, 840)
    newsprint(s)
    now = dt.datetime.now(IST)
    # ears
    s.rect(30, 22, 176, 62, "none", RULE, 1)
    s.text(118, 40, "COMMIT FORECAST", "typeb", 10, INK, anchor="middle", ls=1.2)
    s.text(118, 58, f"Streak: {d['current']} days", "bodyb", 12.5, INK, anchor="middle")
    s.text(118, 75, conditions(sum(c["contributionCount"] for c in d["days"][-7:]) // 7)[1] + " outlook",
           "bodyi", 11.5, INK2, anchor="middle")
    s.rect(794, 22, 176, 62, "none", RULE, 1)
    s.text(882, 40, "PRICE", "typeb", 10, INK, anchor="middle", ls=1.2)
    star(s, 846, 55, 7, PINK)
    s.text(860, 59, "One star", "bodyb", 12.5, INK)
    s.text(882, 75, "free to read online", "bodyi", 11.5, INK2, anchor="middle")
    # masthead
    s.text(500, 96, "The Daily Commit", "black", 70, INK, anchor="middle", cls="fi", d=.1)
    s.text(500, 124, "All the code that's fit to ship", "bodyi", 13.5, INK2, anchor="middle")
    double_rule(s, 30, 970, 134)
    s.text(30, 155, f"VOL. XXVII  ·  No. {d['total']:,}", "typeb", 11, INK, ls=.6)
    s.text(500, 155, now.strftime("%A, %B %-d, %Y").upper(), "typeb", 11, INK, anchor="middle", ls=.6)
    s.text(970, 155, "BHUBANESWAR, INDIA  ·  LATE EDITION", "typeb", 11, INK, anchor="end", ls=.6)
    s.line(30, 165, 970, 165, RULE, 1)
    # banner
    s.text(500, 220, "BUILDS BY DAY, BREAKS BY NIGHT", "head", 50, INK, anchor="middle", ls=.5, cls="fi", d=.4)
    s.text(500, 252, "Bhubaneswar engineer ships nine live apps, then tests each one the way an attacker would",
           "headi", 17, INK2, anchor="middle", cls="fi", d=.6)
    s.line(30, 268, 970, 268, RULE, 1)
    # photo
    plates, cols, rows = photo
    ph = draw_ascii_photo(s, 30, 284, 390, plates, cols, rows)
    s.rect(30, 284, 390, ph, "none", RULE, .8)
    cy = 284 + ph + 20
    s.text(30, cy, "THE CALLING CARD", "typeb", 10, PINK, ls=1.2)
    s.para(30, cy + 17, "A crystal skull, printed in two inks from Arman Ahemad Khan's GitHub avatar. "
           "The picture is reprinted from the current avatar with every edition.", "bodyi", 12, 390, 16, INK2)
    # story columns
    cx1, cx2, cw, top = 444, 716, 254, 290
    s.line(430, 278, 430, 760, RULE, .6)
    s.line(705, 278, 705, 760, RULE, .6)
    # dateline, then a three-line drop cap
    s.text(cx1, top + 10, "BHUBANESWAR —", "typeb", 11, INK, ls=.6)
    s.text(cx1 - 3, top + 74, "A", "head", 64, PINK)
    y = s.para(cx1, top + 34, "rman Ahemad Khan writes software the way most people lock their doors: assuming "
               "someone will try the handle. A B.Tech CSE student at Silicon Institute of Technology, class of "
               "2027, Khan builds full-stack products in Spring Boot, Node.js, FastAPI and React, then turns on "
               "them with Burp Suite and Nmap before anyone else can.", "body", 13, cw, 18, indent=46,
               indent_lines=3)
    s.text(cx1, y + 16, "Nine apps, all live", "head7", 16, INK)
    y = s.para(cx1, y + 38, f"His portfolio counts nine deployments in production, from a Spring Boot bank with a "
               f"double-entry ledger to a real-time network analyzer, with a security SaaS still in the works. "
               f"His public repositories number {d['repos']}, and his contributions over the past year reached "
               f"{d['total']:,}.", "body", 13, cw, 18)
    s.text(cx1, y + 14, "Continued on A2", "bodyi", 11.5, GREY)
    s.text(cx2, top + 10, "Inside the intern's day", "head7", 16, INK)
    y = s.para(cx2, top + 32, "As a Cybersecurity Intern he works on penetration testing and web application "
               "security. Evenings go to PortSwigger Academy, TryHackMe and HackTheBox, and to memory forensics "
               "with Volatility3.", "body", 13, cw, 18)
    s.line(cx2, y + 8, cx2 + cw, y + 8, PINK, 2)
    yq = s.para(cx2, y + 36, "“If you can build it, you can break it. If you can break it, you can "
                "harden it.”", "headi", 17, cw, 23, INK)
    s.line(cx2, yq - 4, cx2 + cw, yq - 4, PINK, 2)
    s.text(cx2, yq + 22, "Rules of the beat", "head7", 16, INK)
    s.para(cx2, yq + 44, "Every test is authorized, every finding is disclosed responsibly, and scope is never "
           "stretched. Work happens in CTFs, home labs and authorized programs only.", "body", 13, cw, 18)
    # ticker
    ty = 772
    double_rule(s, 30, 970, ty - 6)
    s.rect(30, ty + 4, 92, 26, PINK)
    s.text(76, ty + 22, "LATEST", "typeb", 12, PAPER, anchor="middle", ls=1.5)
    now_utc = dt.datetime.now(dt.timezone.utc)
    items = [f"{r}: {fit(m, 'body', 13, 330)} ({ago(w, now_utc)})" for w, r, m in d["events"][:5]] or \
            ["No public commits yet today."]
    msg = "     •     ".join(items) + "     •     "
    mw = tw("body", msg, 13)
    s.defs.append(f'<clipPath id="tk"><rect x="128" y="{ty + 2}" width="842" height="30"/></clipPath>')
    s.style(f".tick{{animation:tick {mw / 45:.1f}s linear infinite}}@keyframes tick{{to{{transform:translateX(-{mw:.0f}px)}}}}")
    s.add('<g clip-path="url(#tk)"><g class="tick">')
    for k in range(3):
        s.text(136 + k * mw, ty + 22, msg, "body", 13, INK)
    s.add("</g></g>")
    s.text(500, 830, "INSIDE:  Technology A2  ·  Markets B1  ·  Weather B2  ·  Sports B3  ·  Almanac B4  ·  "
           "Classifieds C1  ·  Opinion C2", "typeb", 10.5, INK2, anchor="middle", ls=.3)
    s.save(os.path.join(out, "front.svg"),
           f"The Daily Commit, {now.strftime('%A, %B %d, %Y')}, No. {d['total']:,}. Banner: Builds by day, breaks by "
           f"night. Arman Ahemad Khan, a B.Tech CSE student at Silicon Institute of Technology and a Cybersecurity "
           f"Intern, ships nine live apps and tests each one like an attacker. Photo: a crystal skull printed in "
           f"ASCII from his GitHub avatar. Current commit streak {d['current']} days.")


def build_markets(d, out):
    langs = d["share"][:7]
    total = sum(v for _, v in langs) or 1
    rh = 30
    s = Svg(1000, 118 + rh * len(langs) + 40)
    newsprint(s)
    # index box
    s.rect(30, 26, 230, s.h - 52, PAPER2, RULE, 1)
    s.text(145, 52, "COMMIT INDEX", "typeb", 11, INK, anchor="middle", ls=1.5)
    s.text(145, 104, f"{d['total']:,}", "head", 44, INK, anchor="middle", cls="fi", d=.1)
    s.text(145, 126, "contributions, past 12 months", "bodyi", 12, INK2, anchor="middle")
    s.line(50, 142, 240, 142, RULE, .8)
    mvp = max(d["by_commit"].items(), key=lambda kv: kv[1])[0] if d["by_commit"] else "-"
    cap = langs[0][0] if langs else "-"
    most = max(d["by_repo"].items(), key=lambda kv: kv[1])[0] if d["by_repo"] else "-"
    for i, (k, v) in enumerate((("MOST TRADED", mvp), ("LARGEST CAP", cap), ("MOST LISTED", most))):
        y = 168 + i * 40
        s.text(50, y, k, "typeb", 9.5, GREY, ls=1.2)
        s.text(50, y + 18, v, "bodyb", 15, INK)
    # table
    x0 = 290
    cols = [(x0, "TICKER"), (x0 + 82, "LANGUAGE"), (x0 + 250, "REPOS"), (x0 + 330, "COMMITS"),
            (x0 + 430, "SHARE OF CODE")]
    s.text(x0, 46, "MARKETS  ·  THE LANGUAGE EXCHANGE", "head", 18, INK, ls=.5)
    s.line(x0, 60, 970, 60, RULE, 2)
    for x, lab in cols:
        s.text(x, 80, lab, "typeb", 10, GREY, ls=1.2)
    s.line(x0, 88, 970, 88, RULE, .8)
    big = max((v for _, v in langs), default=1)
    for i, (name, size) in enumerate(langs):
        y = 112 + i * rh
        if i % 2 == 0:
            s.rect(x0 - 6, y - 19, 976 - x0, rh, PAPER2, op=.7)
        s.add(f'<g class="fi" style="--d:{.2 + i * .1:.2f}s">')
        s.text(x0, y, TICKERS.get(name, name[:4].upper()), "typeb", 13, PINK if i == 0 else INK)
        s.text(x0 + 82, y, name, "body", 13.5, INK)
        s.text(x0 + 290, y, str(d["by_repo"].get(name, 0)), "type", 13, INK, anchor="end")
        s.text(x0 + 390, y, str(d["by_commit"].get(name, 0)), "type", 13, INK, anchor="end")
        s.text(x0 + 470, y, f"{100 * size / total:4.1f}%", "type", 13, INK, anchor="end")
        s.add("</g>")
        s.rect(x0 + 484, y - 9, 186 * size / big, 9, PINK if i == 0 else INK, cls="grow", d=.3 + i * .1,
               op=1 if i == 0 else .75)
    s.text(970, s.h - 18, "Repos by primary language; commits over the past 12 months; share of code by bytes.",
           "bodyi", 11, GREY, anchor="end")
    s.save(os.path.join(out, "markets.svg"),
           f"Markets, the language exchange. Commit index {d['total']:,}. " +
           "; ".join(f"{n}: {d['by_repo'].get(n, 0)} repos, {d['by_commit'].get(n, 0)} commits, "
                     f"{100 * v / total:.0f}% of code" for n, v in langs))


def build_weather(d, out):
    s = Svg(490, 330)
    newsprint(s)
    s.text(24, 38, "WEATHER", "head", 18, INK, ls=1)
    s.text(466, 38, "COMMIT FORECAST", "typeb", 10, GREY, anchor="end", ls=1.2)
    s.line(24, 48, 466, 48, RULE, 2)
    last7 = d["days"][-7:]
    avg = sum(x["contributionCount"] for x in last7) / max(1, len(last7))
    kind, label = conditions(avg)
    weather_icon(s, 72, 104, kind, 22)
    s.text(118, 96, label, "head7", 24, INK)
    s.text(118, 118, f"A {d['current']}-day streak is holding.", "bodyi", 13, INK2)
    s.text(466, 96, f"{d['best']}", "head", 34, INK, anchor="end")
    s.text(466, 118, "record high (one day)", "type", 10, GREY, anchor="end")
    s.line(24, 140, 466, 140, RULE, .8)
    s.text(24, 162, "THE LAST SEVEN DAYS", "typeb", 10, GREY, ls=1.2)
    w = 442 / 7
    for i, x in enumerate(last7):
        day = dt.date.fromisoformat(x["date"])
        cx = 24 + w * i + w / 2
        k, _ = conditions(x["contributionCount"])
        s.add(f'<g class="fi" style="--d:{.2 + i * .12:.2f}s">')
        s.text(cx, 188, day.strftime("%a").upper(), "typeb", 10.5, INK, anchor="middle", ls=.8)
        weather_icon(s, cx, 222, k, 14)
        s.text(cx, 262, str(x["contributionCount"]), "head7", 18, INK, anchor="middle")
        s.text(cx, 278, "commits" if x["contributionCount"] != 1 else "commit", "type", 9, GREY, anchor="middle")
        s.add("</g>")
    s.line(24, 292, 466, 292, RULE, .8)
    s.text(245, 312, "Sunny: 10+ a day  ·  Bright spells: 3 to 9  ·  Overcast: 1 to 2  ·  Calm: none", "bodyi", 11,
           INK2, anchor="middle")
    s.save(os.path.join(out, "weather.svg"),
           f"Weather, the commit forecast: {label.lower()}, a {d['current']}-day streak. Last seven days: " +
           ", ".join(f"{dt.date.fromisoformat(x['date']).strftime('%A')} {x['contributionCount']}" for x in last7))


def build_sports(d, out):
    s = Svg(490, 330)
    newsprint(s)
    s.text(24, 38, "SPORTS", "head", 18, INK, ls=1)
    s.text(466, 38, "SEASON BOX SCORE", "typeb", 10, GREY, anchor="end", ls=1.2)
    s.line(24, 48, 466, 48, RULE, 2)
    s.text(24, 70, "PLAYER", "typeb", 10, GREY, ls=1.2)
    s.text(466, 70, "SEASON", "typeb", 10, GREY, anchor="end", ls=1.2)
    s.line(24, 78, 466, 78, RULE, .8)
    rows = [("Contributions", f"{d['total']:,}"), ("Commits", f"{d['commits']:,}"), ("Pull requests", f"{d['prs']}"),
            ("Issues", f"{d['issues']}"), ("Stars", f"{d['stars']}"), ("Active days", f"{d['active']}"),
            ("Current streak", f"{d['current']} d"), ("Longest streak", f"{d['longest']} d")]
    for i, (k, v) in enumerate(rows):
        y = 100 + i * 25
        if i % 2 == 0:
            s.rect(18, y - 17, 454, 25, PAPER2, op=.7)
        s.add(f'<g class="fi" style="--d:{.15 + i * .08:.2f}s">')
        s.text(24, y, k, "body", 13.5, INK)
        dots = tw("type", ".", 12)
        x1 = 24 + tw("body", k, 13.5) + 8
        x2 = 466 - tw("typeb", v, 14) - 8
        s.text(x1, y, "." * max(0, int((x2 - x1) / dots)), "type", 12, "#bdb3a0")
        s.text(466, y, v, "typeb", 14, PINK if "streak" in k.lower() else INK, anchor="end")
        s.add("</g>")
    s.text(24, 312, "Season: the past 12 months. Pull requests and issues: all time.", "bodyi", 11, INK2)
    s.save(os.path.join(out, "sports.svg"),
           "Sports, season box score: " + ", ".join(f"{k} {v}" for k, v in rows))


def build_almanac(d, out):
    weeks = d["weeks"][-53:]
    s = Svg(1000, 250)
    newsprint(s)
    s.text(30, 40, "ALMANAC", "head", 18, INK, ls=1)
    s.text(970, 40, "THE YEAR IN COMMITS  ·  ONE DOT PER DAY", "typeb", 10, GREY, anchor="end", ls=1.2)
    s.line(30, 50, 970, 50, RULE, 2)
    step = 16.4
    ox = (1000 - len(weeks) * step) / 2 + 14
    oy = 92
    counts = sorted(x["contributionCount"] for w in weeks for x in w["contributionDays"] if x["contributionCount"])
    q = [counts[int(len(counts) * f)] if counts else 1 for f in (.25, .5, .75)]
    last = None
    for wi, w in enumerate(weeks):
        first = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        if first.month != last and first.day <= 7:
            s.text(ox + wi * step, oy - 18, first.strftime("%b").upper(), "typeb", 9.5, INK2, anchor="middle")
            last = first.month
        for x in w["contributionDays"]:
            n = x["contributionCount"]
            dow = dt.date.fromisoformat(x["date"]).isoweekday() % 7
            cx, cy = ox + wi * step, oy + dow * step
            if n == 0:
                s.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.3" fill="#bdb3a0"/>')
            else:
                lvl = sum(n > t for t in q)
                r = (2.6, 3.8, 5.0, 6.2)[lvl]
                col = PINK if lvl == 3 else INK
                s.add(f'<circle class="fi" style="--d:{wi * .015:.2f}s" cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{col}"/>')
    for j, lab in enumerate(("S", "M", "T", "W", "T", "F", "S")):
        if j % 2:
            s.text(ox - 12, oy + j * step + 4, lab, "typeb", 9, GREY, anchor="end")
    by = oy + 7 * step + 18
    s.text(30, by, f"{d['active']} days with commits  ·  current streak {d['current']} days  ·  longest {d['longest']} days",
           "bodyi", 12.5, INK2)
    lx = 790
    s.text(lx - 8, by, "quiet", "type", 10, GREY, anchor="end")
    for i, (r, c) in enumerate(((1.3, "#bdb3a0"), (2.6, INK), (3.8, INK), (5.0, INK), (6.2, PINK))):
        s.add(f'<circle cx="{lx + 8 + i * 18}" cy="{by - 4}" r="{r}" fill="{c}"/>')
    s.text(lx + 100, by, "busiest", "type", 10, GREY)
    s.save(os.path.join(out, "almanac.svg"),
           f"Almanac: {d['active']} days with commits in the last year, current streak {d['current']} days, longest "
           f"{d['longest']} days.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="arman080325")
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", action="store_true", help="use fake data (offline preview)")
    a = ap.parse_args()
    if a.sample:
        user = sample(a.user)
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set (use --sample for an offline preview)")
        user = fetch(a.user, token)
    d = summarise(user, a.user)
    os.makedirs(a.out, exist_ok=True)
    photo = ascii_plates(load_avatar(d["avatar"]))
    build_front(d, a.out, photo)
    build_markets(d, a.out)
    build_weather(d, a.out)
    build_sports(d, a.out)
    build_almanac(d, a.out)
    print(f"printed: {d['total']} contributions, streak {d['current']}/{d['longest']}, {len(d['events'])} headlines")


if __name__ == "__main__":
    main()
