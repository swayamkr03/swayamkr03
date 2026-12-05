#!/usr/bin/env python3
"""Generate the pixel-studio profile cards in assets/ from live GitHub data.

Standard library only. Needs a token in GITHUB_TOKEN or GH_TOKEN
(falls back to `gh auth token` when run locally).

    python scripts/build.py
"""
import base64
import datetime as dt
import hashlib
import json
import os
import subprocess
import textwrap
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

# ----------------------------------------------------------------- settings
LOGIN = os.environ.get("PROFILE_LOGIN") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "swayamkr03"
UTC_OFFSET_MIN = 330          # local time used for "by hour" and "today" (IST)
TZ_LABEL = "IST"

PROFILE = {
    "name": "Swayam Kumar",
    "tagline": [
        "Backend systems, data products, and automated cloud delivery.",
        "Ex-Backend Engineering Intern @ Jio Platforms.",
    ],
    "experience": {
        "role": "Backend Engineering Intern",
        "org": "JIO PLATFORMS LIMITED",
        "text": "Automated document conversion, preprocessing, and cloud-storage workflows in Node.js "
                "and Express, handling thousands of assets a day. Built RabbitMQ background services "
                "with Redis caching, workflow tracking, SLA monitoring, and structured logs.",
    },
    "stack": [
        ("LANGUAGES", ["Python", "Java", "JavaScript", "TypeScript", "SQL", "Bash"]),
        ("BACKEND", ["FastAPI", "Flask", "Node.js", "Express", "Spring Boot", "Celery", "RabbitMQ",
                     "PostgreSQL", "MongoDB", "Redis"]),
        ("DATA + AI", ["Pandas", "scikit-learn", "PyTorch", "Transformers", "LangChain", "LlamaIndex",
                       "Qdrant", "Power BI", "Streamlit"]),
        ("DEVOPS", ["Docker", "Kubernetes", "Argo CD", "Helm", "GitHub Actions", "AWS",
                    "Prometheus", "Grafana"]),
    ],
    "buttons": [("linkedin", "LINKEDIN"), ("email", "EMAIL")],
}

# Featured project cards, in order. `blurb` overrides the repo description.
FEATURED = [
    {"repo": "Customer_churn_analysis_dashboard", "title": "Customer Churn Analytics", "live": True,
     "blurb": "Predicts which customers are about to leave and why. 0.8432 ROC-AUC on 7,043 records.",
     "stack": "scikit-learn · PostgreSQL · Streamlit"},
    {"repo": "DispatchGrid", "title": "DispatchGrid",
     "blurb": "Async shipment platform. Assigns partners by ZIP coverage and capacity, emails from workers.",
     "stack": "FastAPI · Redis · Celery · React"},
    {"repo": "DeployFlow", "title": "DeployFlow", "lang": "Python",
     "blurb": "Push a commit and it reaches the cluster on its own. Actions builds, Argo CD syncs.",
     "stack": "Kubernetes · Argo CD · Helm · AWS"},
    {"repo": "RAG_SERVICE", "title": "RAG Service", "live": True, "lang": "Python",
     "blurb": "Upload a PDF, ask it questions, get answers grounded in the source passages.",
     "stack": "FastAPI · Qdrant · LlamaIndex"},
    {"repo": "SprintBoard", "title": "SprintBoard", "live": True,
     "blurb": "Issue tracker with projects, assignments, priorities, comments, and a dashboard.",
     "stack": "React · ASP.NET Core · EF Core"},
    {"repo": "doc-classifier-cnn", "title": "doc-classifier-cnn",
     "blurb": "ResNet-18 document image classifier on RVL-CDIP, served with ONNX Runtime.",
     "stack": "PyTorch · ONNX Runtime · FastAPI"},
]

IGNORED_LANGS = {"Procfile", "Mako"}
OUT = Path(__file__).resolve().parent.parent / "assets"

# ------------------------------------------------------------------- palette
PANEL, LINE = "#121820", "#1f2a36"
INK, TEXT, MUTED, DIM = "#f0f6fc", "#c9d1d9", "#8b949e", "#55606c"
GREEN, GREEN_HI = "#3fb950", "#56d364"
HEAT = ["#1a222c", "#0e4429", "#006d32", "#26a641", "#39d353"]
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

# --------------------------------------------------------------- pixel font
_F = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01110", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000", ">": "10000 01000 00100 00010 00100 01000 10000",
    ".": "00000 00000 00000 00000 00000 01100 01100", ",": "00000 00000 00000 00000 01100 00100 01000",
    ":": "00000 01100 01100 00000 01100 01100 00000", "-": "00000 00000 00000 11111 00000 00000 00000",
    "_": "00000 00000 00000 00000 00000 00000 11111", "/": "00001 00001 00010 00100 01000 10000 10000",
    "+": "00000 00100 00100 11111 00100 00100 00000", "%": "11001 11010 00010 00100 01000 01011 10011",
    "#": "01010 01010 11111 01010 11111 01010 01010", "*": "00000 00100 10101 01110 10101 00100 00000",
    "!": "00100 00100 00100 00100 00100 00000 00100", "?": "01110 10001 00001 00010 00100 00000 00100",
    "&": "01100 10010 10100 01000 10101 10010 01101", "@": "01110 10001 10111 10101 10111 10000 01110",
}
FONT = {k: v.split() for k, v in _F.items()}


def pix_w(s, scale=2):
    return max(0, len(s) * 6 * scale - scale)


def pix(s, x, y, scale=2, fill=INK, anchor="start"):
    """Text in the 5x7 bitmap font, as one crisp path."""
    s = s.upper()
    if anchor == "end":
        x -= pix_w(s, scale)
    elif anchor == "middle":
        x -= pix_w(s, scale) / 2
    d = []
    for i, ch in enumerate(s):
        rows = FONT.get(ch, FONT["?"])
        ox = x + i * 6 * scale
        for r, row in enumerate(rows):
            c = 0
            while c < 5:
                if row[c] == "1":
                    run = 1
                    while c + run < 5 and row[c + run] == "1":
                        run += 1
                    d.append(f"M{n(ox + c * scale)} {n(y + r * scale)}h{n(run * scale)}v{n(scale)}h-{n(run * scale)}z")
                    c += run
                else:
                    c += 1
    return f'<path d="{"".join(d)}" fill="{fill}" shape-rendering="crispEdges"/>'


# ------------------------------------------------------------- svg helpers
def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"{" " + extra if extra else ""}/>'


def text(x, y, s, size=12, fill=TEXT, weight=400, anchor="start", font=MONO, extra=""):
    return (f'<text x="{n(x)}" y="{n(y)}" font-family="{font}" font-size="{n(size)}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{" " + extra if extra else ""}>{esc(s)}</text>')


def svg(w, h, body, panel=True, title="", gap=0):
    """`gap` adds transparent space under the panel, so wrapped rows of half-width cards don't touch."""
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h + gap}" width="{w}" height="{h + gap}" role="img">')
    if title:
        head += f"<title>{esc(title)}</title>"
    if panel:
        head += f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
    return head + body + "</svg>\n"


def mix(a, b, t):
    """Blend hex colour a toward b by t (0..1)."""
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def blocks(x, y, total, filled, color, bw=6, bh=10, gap=2, off="#1a222c"):
    """A segmented horizontal bar."""
    return "".join(rect(x + i * (bw + gap), y, bw, bh, color if i < filled else off) for i in range(total))


def clip(s, width):
    s = " ".join(str(s).split())
    return s if len(s) <= width else s[: width - 1].rstrip() + "…"


def wrap(s, width, lines):
    out = textwrap.wrap(" ".join(str(s).split()), width)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = clip(out[-1] + " …", width) if len(out[-1]) + 2 <= width else out[-1][: width - 1] + "…"
    return out


def header(y=24, label="", scale=2):
    return pix("> " + label, 32, y, scale, GREEN)


# ------------------------------------------------------------------- github
def token():
    for k in ("GITHUB_TOKEN", "GH_TOKEN"):
        if os.environ.get(k):
            return os.environ[k]
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token()}", "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GitHub API error: {body['errors']}")
    return body["data"]


MAIN_Q = """
query($login:String!){ user(login:$login){
  login name createdAt avatarUrl(size:128) followers{totalCount}
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC,
               orderBy:{field:PUSHED_AT,direction:DESC}){
    nodes{ name description url stargazerCount pushedAt
      primaryLanguage{name color}
      languages(first:10, orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}
      defaultBranchRef{target{... on Commit{history(first:100){totalCount
        nodes{committedDate messageHeadline author{user{login}}}}}}}
    }
  }
}}"""


def fetch():
    user = gql(MAIN_Q, login=LOGIN)["user"]
    now = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=UTC_OFFSET_MIN)
    today = now.date()
    years = range(int(user["createdAt"][:4]), today.year + 1)
    parts = " ".join(
        f'y{y}: contributionsCollection(from:"{y}-01-01T00:00:00Z", to:"{y}-12-31T23:59:59Z")'
        "{totalCommitContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}"
        for y in years)
    cal = gql("query($login:String!){user(login:$login){" + parts + "}}", login=LOGIN)["user"]

    days, commits_total = {}, 0
    for y in years:
        c = cal[f"y{y}"]
        commits_total += c["totalCommitContributions"]
        for w in c["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                date = dt.date.fromisoformat(d["date"])
                if date <= today:
                    days[date] = d["contributionCount"]

    repos, commits, lang_bytes, lang_repos, lang_color = [], [], Counter(), Counter(), {}
    for r in user["repositories"]["nodes"]:
        hist = ((r.get("defaultBranchRef") or {}).get("target") or {}).get("history") or {"totalCount": 0, "nodes": []}
        r["commits"] = hist["totalCount"]
        repos.append(r)
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            if name in IGNORED_LANGS:
                continue
            lang_bytes[name] += e["size"]
            lang_repos[name] += 1
            lang_color[name] = e["node"]["color"] or "#8b949e"
        for c in hist["nodes"]:
            who = (c["author"] or {}).get("user")
            if who and who["login"].lower() != LOGIN.lower():
                continue
            when = dt.datetime.fromisoformat(c["committedDate"].replace("Z", "+00:00"))
            local = when.astimezone(dt.timezone(dt.timedelta(minutes=UTC_OFFSET_MIN)))
            commits.append({"repo": r["name"], "msg": c["messageHeadline"], "at": local})
    commits.sort(key=lambda c: c["at"], reverse=True)

    avatar = ""
    try:
        with urllib.request.urlopen(user["avatarUrl"], timeout=30) as r:
            avatar = "data:image/png;base64," + base64.b64encode(r.read()).decode()
    except Exception as e:                                             # card still renders without it
        print("avatar skipped:", e)

    return {"user": user, "today": today, "days": days, "commits_total": commits_total, "repos": repos,
            "commits": commits, "lang_bytes": lang_bytes, "lang_repos": lang_repos,
            "lang_color": lang_color, "avatar": avatar}


# ---------------------------------------------------------------- analytics
def analyse(d):
    days, today = d["days"], d["today"]
    ordered = sorted(days)
    best = run = 0
    prev = None
    for day in ordered:
        if days[day] > 0:
            run = run + 1 if prev and (day - prev).days == 1 else 1
            best = max(best, run)
            prev = day
    cur, day = 0, today if days.get(today, 0) > 0 else today - dt.timedelta(days=1)
    while days.get(day, 0) > 0:
        cur += 1
        day -= dt.timedelta(days=1)

    year_ago = today - dt.timedelta(days=364)
    last_year = sum(v for k, v in days.items() if k >= year_ago)
    busiest = max(ordered, key=lambda k: days[k]) if ordered else today

    weekday = [0] * 7                                 # Monday first
    for k, v in days.items():
        weekday[k.weekday()] += v
    hours = [0] * 24
    for c in d["commits"]:
        hours[c["at"].hour] += 1

    months, cursor = [], dt.date(today.year, today.month, 1)
    for _ in range(12):
        months.append(cursor)
        cursor = (cursor - dt.timedelta(days=1)).replace(day=1)
    months.reverse()
    by_month = defaultdict(int)
    for k, v in days.items():
        by_month[(k.year, k.month)] += v

    langs = sorted(d["lang_repos"], key=lambda l: (d["lang_repos"][l], d["lang_bytes"][l]), reverse=True)
    return {
        "best": best, "current": cur, "last_year": last_year, "busiest": busiest,
        "active_days": sum(1 for v in days.values() if v > 0), "total": sum(days.values()),
        "weekday": weekday, "hours": hours,
        "months": [(m, by_month[(m.year, m.month)]) for m in months], "langs": langs,
    }


# --------------------------------------------------------------------- room
def room(d, a):
    U = 4                                              # one art pixel = 4 svg px
    W, H, FLOOR = 212, 104, 82
    wall, wall2, frame, cream, wood, wood_d = "#1a1f35", "#1e243d", "#0e1220", "#f4e7c5", "#8a5a3a", "#6b452c"
    o = []
    r = lambda x, y, w, h, c, extra="": o.append(rect(x, y, w, h, c, extra))

    # wall, floor
    r(0, 0, W, FLOOR, wall)
    for x in range(0, W, 8):
        r(x, 0, 4, FLOOR, wall2)
    r(0, FLOOR - 2, W, 2, "#4a3426")
    r(0, FLOOR, W, H - FLOOR, "#3a2a22")
    r(0, FLOOR, W, 1, "#5a3d2b")
    for i, y in enumerate((FLOOR + 7, FLOOR + 14)):
        r(0, y, W, 1, "#2f211b")
        for x in range(18 + i * 22, W, 44):
            r(x, y - 6, 1, 6, "#2f211b")

    # window with drifting clouds
    r(8, 10, 50, 38, frame)
    r(10, 12, 46, 34, "#6ec1ff")
    r(10, 36, 46, 10, "#8fd0ff")
    o.append('<clipPath id="glass"><rect x="10" y="12" width="46" height="34"/></clipPath>')
    r(41, 16, 5, 1, "#ffd84a"); r(40, 17, 7, 5, "#ffd84a"); r(41, 22, 5, 1, "#ffd84a"); r(42, 18, 2, 2, "#fff0a6")
    o.append('<g clip-path="url(#glass)"><g>'
             '<animateTransform attributeName="transform" type="translate" from="-16 0" to="50 0" dur="48s" repeatCount="indefinite"/>')
    r(12, 20, 12, 2, "#ffffff"); r(14, 18, 7, 2, "#ffffff"); r(16, 17, 3, 1, "#ffffff")
    o.append('</g><g><animateTransform attributeName="transform" type="translate" from="-44 0" to="26 0" dur="70s" repeatCount="indefinite"/>')
    r(34, 30, 9, 2, "#eaf6ff"); r(36, 29, 4, 1, "#eaf6ff")
    o.append("</g></g>")
    r(32, 12, 2, 34, frame); r(10, 28, 46, 2, frame)
    r(6, 48, 54, 2, "#7a5438"); r(6, 50, 54, 1, "#141829")

    # nameplate
    name = d["user"]["login"].upper()[:14]
    tw = len(name) * 6 - 1
    px = (W - tw - 10) // 2
    r(px, 8, tw + 10, 13, "#0d0d0d"); r(px + 1, 9, tw + 8, 11, cream); r(px + 1, 19, tw + 8, 1, "#d9c9a0")
    o.append(pix(name, px + 5, 11, 1, "#1b1b1b"))

    # lamp and its light
    o.append('<polygon points="62,38 72,38 82,65 54,65" fill="#f2c94c" opacity=".09"/>')
    r(63, 33, 8, 1, "#ffe08a"); r(62, 34, 10, 4, "#f2c94c"); r(66, 38, 1, 26, "#4a5166"); r(64, 64, 6, 1, "#333a4c")

    # monitor
    r(78, 27, 56, 34, "#2b3242"); r(78, 27, 56, 1, "#3d465a"); r(80, 29, 52, 29, "#0b0f14")
    r(130, 59, 1, 1, GREEN_HI); r(103, 61, 6, 3, "#20263a"); r(97, 64, 18, 1, "#20263a")
    r(80, 29, 52, 4, "#161c26")
    r(81, 30, 1, 1, "#ff5f56"); r(83, 30, 1, 1, "#ffbd2e"); r(85, 30, 1, 1, "#27c93f")
    o.append(text(88, 31.9, f"~/{d['user']['login']} · git log", 2.3, MUTED))
    lines, seen = [], set()
    for c in d["commits"]:
        key = (c["repo"], c["msg"])
        if key in seen or c["repo"].lower() == LOGIN.lower():          # skip repeats and this profile repo
            continue
        seen.add(key)
        lines.append(clip(f"{c['repo']}: {c['msg']}", 36))
        if len(lines) == 9:
            break
    lines = lines or ["no commits yet"]
    lh, top = 3.6, 33
    o.append(f'<clipPath id="screen"><rect x="80" y="{top}" width="52" height="{58 - top}"/></clipPath>')
    o.append(f'<g clip-path="url(#screen)"><g><animateTransform attributeName="transform" type="translate" '
             f'from="0 0" to="0 -{n(len(lines) * lh + lh)}" dur="{len(lines) * 2 + 2}s" repeatCount="indefinite"/>')
    feed = ["$ git log --oneline"] + lines
    for i, line in enumerate(feed * 2 + feed[:6]):
        o.append(text(81.5, top + (i + 1) * lh - 0.6, line, 2.45, INK if line.startswith("$") else GREEN_HI))
    o.append("</g></g>")
    for y in range(34, 58, 2):
        r(80, y, 52, 0.25, "#000000", 'opacity=".25"')

    # desk, keyboard, mug with steam
    r(60, 65, 96, 3, wood); r(60, 65, 96, 1, "#a06c47"); r(60, 68, 96, 1, wood_d)
    r(63, 69, 3, 13, wood_d); r(150, 69, 3, 13, wood_d); r(60, FLOOR, 96, 1, "#2a1d18")
    r(118, 63, 20, 2, "#1c2130"); r(119, 63, 18, 1, "#2a3145")
    r(142, 59, 5, 6, "#e8e0d0"); r(147, 60, 2, 1, "#e8e0d0"); r(148, 61, 1, 2, "#e8e0d0"); r(147, 63, 2, 1, "#e8e0d0")
    o.append('<g opacity=".7"><animate attributeName="opacity" values="0;.7;0" dur="3s" repeatCount="indefinite"/>'
             '<animateTransform attributeName="transform" type="translate" values="0 0;0 -3" dur="3s" repeatCount="indefinite"/>')
    r(143, 56, 1, 2, "#cfd6e4"); r(145, 55, 1, 2, "#cfd6e4")
    o.append("</g>")

    # chair
    r(97, 70, 18, 10, "#252b3a"); r(97, 70, 18, 1, "#343c50"); r(105, 80, 2, 7, "#1d2230")
    r(99, 87, 14, 1, "#1d2230"); r(99, 88, 2, 1, "#111522"); r(111, 88, 2, 1, "#111522")

    # shelves: one book per language, tallest = most used
    langs = a["langs"][:12]
    for row, (sy, group) in enumerate(((46, langs[:6]), (64, langs[6:12]))):
        r(160, sy, 44, 2, "#7a5438"); r(160, sy + 2, 44, 1, "#141829")
        r(162, sy + 2, 1, 3, wood_d); r(201, sy + 2, 1, 3, wood_d)
        x = 163
        for i, lang in enumerate(group):
            bw = 4 if i % 2 == 0 else 3
            bh = max(6, 13 - i - row * 2 - (i % 2))
            col = d["lang_color"].get(lang, "#8b949e")
            r(x, sy - bh, bw, bh, col); r(x, sy - bh, 1, bh, mix(col, "#ffffff", 0.25))
            r(x, sy - bh + 2, bw, 1, mix(col, "#000000", 0.35))
            x += bw + 1
        if row == 1:                                    # trophy on the lower shelf
            r(195, sy - 7, 5, 4, "#f2c94c"); r(194, sy - 7, 1, 2, "#f2c94c"); r(200, sy - 7, 1, 2, "#f2c94c")
            r(197, sy - 3, 1, 2, "#c9a227"); r(195, sy - 1, 5, 1, "#c9a227")

    # clock
    r(178, 11, 8, 14, "#0d0d0d"); r(176, 13, 12, 10, "#0d0d0d"); r(177, 12, 10, 12, "#0d0d0d")
    r(179, 12, 6, 12, cream); r(177, 14, 10, 8, cream); r(178, 13, 8, 10, cream)
    o.append('<g stroke="#1b1b1b" stroke-width="1" stroke-linecap="square">'
             '<line x1="182" y1="18" x2="182" y2="15"><animateTransform attributeName="transform" type="rotate" '
             'from="0 182 18" to="360 182 18" dur="720s" repeatCount="indefinite"/></line>'
             '<line x1="182" y1="18" x2="182" y2="14"><animateTransform attributeName="transform" type="rotate" '
             'from="90 182 18" to="450 182 18" dur="60s" repeatCount="indefinite"/></line></g>')

    # plant
    r(27, 71, 12, 2, "#c06a3c"); r(28, 73, 10, 9, "#a8552e"); r(28, 80, 10, 2, "#8c4524")
    r(32, 56, 2, 15, "#2f9e44")
    for x, y, w in ((26, 60, 6), (34, 57, 6), (27, 66, 5), (34, 63, 7), (31, 54, 4)):
        r(x, y, w, 2, "#37b24d")

    # sleeping cat, breathing tail, floating z
    cat, cat_d = "#f4a259", "#d9843d"
    r(170, 76, 16, 6, cat); r(171, 75, 13, 1, cat); r(184, 73, 7, 8, cat); r(184, 72, 2, 1, cat); r(189, 72, 2, 1, cat)
    r(174, 75, 1, 3, cat_d); r(178, 75, 1, 3, cat_d); r(186, 77, 2, 1, "#7a4a1e"); r(189, 78, 1, 1, "#e58a8a")
    o.append('<g><animate attributeName="opacity" values="1;0" calcMode="discrete" dur="2.4s" repeatCount="indefinite"/>')
    r(164, 80, 7, 2, cat_d)
    o.append('</g><g opacity="0"><animate attributeName="opacity" values="0;1" calcMode="discrete" dur="2.4s" repeatCount="indefinite"/>')
    r(165, 79, 6, 2, cat_d); r(164, 78, 2, 1, cat_d)
    o.append("</g>")
    o.append('<g opacity="0"><animate attributeName="opacity" values="0;.8;0" dur="3.2s" repeatCount="indefinite"/>'
             '<animateTransform attributeName="transform" type="translate" values="0 0;3 -7" dur="3.2s" repeatCount="indefinite"/>')
    r(192, 66, 3, 1, "#8b93b0"); r(194, 67, 1, 1, "#8b93b0"); r(193, 68, 1, 1, "#8b93b0"); r(192, 69, 3, 1, "#8b93b0")
    o.append("</g>")

    body = (f'<clipPath id="round"><rect width="{W * U}" height="{H * U}" rx="14"/></clipPath>'
            f'<g clip-path="url(#round)"><g transform="scale({U})" shape-rendering="crispEdges">{"".join(o)}</g></g>')
    return svg(W * U, H * U, body, panel=False, title=f"Pixel-art studio for {d['user']['login']}")


# -------------------------------------------------------------------- cards
def about(d, a):
    u, o = d["user"], [header(28, "ABOUT")]
    o.append(f'<text x="32" y="86" font-family="{SANS}" font-size="24" font-weight="700" fill="{INK}">{esc(PROFILE["name"])}'
             f'<tspan dx="12" font-family="{MONO}" font-size="13" font-weight="400" fill="{MUTED}">@{esc(u["login"])}</tspan></text>')
    for i, line in enumerate(PROFILE["tagline"]):
        o.append(text(32, 114 + i * 21, line, 14, TEXT, font=SANS))
    meta = (f"{len(d['repos'])} repositories · {len(a['langs'])} languages · "
            f"{a['total']} contributions · on GitHub since {u['createdAt'][:4]}")
    o.append(text(32, 172, meta, 11, MUTED))
    x, y = 846 - 32 - 112, 40
    o.append(rect(x, y, 112, 112, INK) + rect(x + 4, y + 4, 104, 104, "#0b0f14"))
    if d["avatar"]:
        o.append(f'<image x="{x + 8}" y="{y + 8}" width="96" height="96" xlink:href="{d["avatar"]}" '
                 'href="' + d["avatar"] + '" style="image-rendering:pixelated"/>')
    return svg(846, 196, "".join(o), title="About")


def hud(d, a):
    tiles = [(d["commits_total"], "COMMITS"), (a["active_days"], "ACTIVE DAYS"),
             (len(d["repos"]), "REPOS"), (len(a["langs"]), "LANGUAGES"), (f"{a['best']}D", "BEST STREAK")]
    o, step = [], (846 - 64) / len(tiles)
    for i, (value, label) in enumerate(tiles):
        x = 32 + i * step
        o.append(pix(str(value), x, 22, 4, INK) + pix(label, x, 62, 2, MUTED))
    return svg(846, 98, "".join(o), title="Headline numbers")


def section(label):
    w = pix_w("> " + label, 3)
    o = pix("> " + label, 2, 10, 3, GREEN)
    o += f'<line x1="{w + 18}" y1="21" x2="846" y2="21" stroke="{GREEN}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="6 6"/>'
    return svg(846, 42, o, panel=False, title=label.title())


def sprite(seed, color, x, y):
    bits = int.from_bytes(hashlib.md5(seed.encode()).digest(), "big")
    o = [f'<rect x="{x}" y="{y}" width="88" height="88" rx="8" fill="{mix(color, "#0d1117", 0.72)}"/>']
    hi = mix(color, "#ffffff", 0.35)
    for row in range(7):
        for col in range(4):
            k = row * 4 + col
            if (bits >> k) & 1 or (col == 3 and 1 <= row <= 5 and (bits >> (k + 40)) & 1):
                fill = hi if (bits >> (k + 64)) & 1 else color
                for c in {col, 6 - col}:
                    o.append(rect(x + 16 + c * 8, y + 16 + row * 8, 8, 8, fill, 'shape-rendering="crispEdges"'))
    return "".join(o)


def project(d, cfg):
    repo = next((r for r in d["repos"] if r["name"] == cfg["repo"]), None)
    if repo is None:
        return None
    lang = cfg.get("lang") or (repo["primaryLanguage"] or {}).get("name") or "Code"
    color = d["lang_color"].get(lang, "#8b949e")
    o = [sprite(repo["name"], color, 16, 22)]
    o.append(text(120, 38, clip(cfg.get("title") or repo["name"], 26), 13.5, INK, 700))
    for i, line in enumerate(wrap(cfg.get("blurb") or repo["description"] or "", 38, 3)):
        o.append(text(120, 58 + i * 16, line, 11.5, MUTED))
    o.append(text(120, 110, clip(cfg.get("stack", ""), 40), 10.5, GREEN))
    count = repo["commits"]
    o.append(pix(f"{count} COMMIT{'' if count == 1 else 'S'}", 16, 124, 1, MUTED))
    o.append(text(400, 132, lang, 11, TEXT, anchor="end"))
    o.append(rect(400 - len(lang) * 6.7 - 16, 123, 9, 9, color, 'shape-rendering="crispEdges"'))
    if cfg.get("live"):
        o.append(rect(364, 24, 36, 15, GREEN, 'shape-rendering="crispEdges"') + pix("LIVE", 371, 28, 1, "#04260f"))
    return svg(416, 148, "".join(o), title=cfg.get("title") or repo["name"], gap=10)


def languages(d, a):
    o = [header(28, "LANGUAGES")]
    top = a["langs"][:7]
    most = max((d["lang_repos"][l] for l in top), default=1)
    all_bytes = sum(d["lang_bytes"].values()) or 1
    for i, lang in enumerate(top):
        y, count = 66 + i * 26, d["lang_repos"][lang]
        color = d["lang_color"][lang]
        o.append(rect(32, y, 10, 10, color, 'shape-rendering="crispEdges"'))
        o.append(text(50, y + 9.5, clip(lang, 16), 12, INK))
        o.append(blocks(172, y, 14, max(1, round(14 * count / most)), color))
        share = 100 * d["lang_bytes"][lang] / all_bytes
        o.append(text(384, y + 9.5, f"{count} repo{'' if count == 1 else 's'} · {share:.0f}%", 10.5, MUTED, anchor="end"))
    o.append(text(32, 258, "bar = repos using it · % = share of all code bytes", 10, DIM))
    return svg(416, 276, "".join(o), title="Languages by repositories and code share", gap=10)


def rhythm(d, a):
    o = [header(28, "RHYTHM")]
    base, maxh = 196, 96
    o.append(text(32, 70, "BY WEEKDAY", 9.5, MUTED, extra='letter-spacing="1.5"'))
    wd, peak_d = a["weekday"], max(range(7), key=lambda i: a["weekday"][i])
    for i, v in enumerate(wd):
        h = round(maxh * v / (max(wd) or 1) / 8) * 8
        x = 32 + i * 22
        for k in range(h // 8):
            o.append(rect(x, base - (k + 1) * 8, 16, 6, GREEN_HI if i == peak_d else "#1f6f37", 'shape-rendering="crispEdges"'))
        if h == 0:
            o.append(rect(x, base - 2, 16, 2, "#1a222c"))
        o.append(pix("MTWTFSS"[i], x + 5, base + 8, 1, INK if i == peak_d else MUTED))
    o.append(text(212, 70, f"BY HOUR ({TZ_LABEL})", 9.5, MUTED, extra='letter-spacing="1.5"'))
    hrs, peak_h = a["hours"], max(range(24), key=lambda i: a["hours"][i])
    for i, v in enumerate(hrs):
        h = round(maxh * v / (max(hrs) or 1) / 4) * 4
        x = 212 + i * 7
        o.append(rect(x, base - max(h, 2), 5, max(h, 2), (GREEN_HI if i == peak_h else "#1f6f37") if h else "#1a222c",
                      'shape-rendering="crispEdges"'))
    for hmark in (0, 6, 12, 18):
        o.append(pix(f"{hmark:02d}", 212 + hmark * 7, base + 8, 1, MUTED))
    names = ["MONDAYS", "TUESDAYS", "WEDNESDAYS", "THURSDAYS", "FRIDAYS", "SATURDAYS", "SUNDAYS"]
    o.append(pix(f"PEAK: {names[peak_d]} AT {peak_h:02d}:00", 32, 232, 2, INK))
    o.append(text(32, 262, f"weekdays from all contributions · hours from {sum(hrs)} commits", 10, DIM))
    return svg(416, 276, "".join(o), title="When the commits happen", gap=10)


def momentum(d, a):
    o = [header(28, "MOMENTUM")]
    months, base, maxh = a["months"], 196, 104
    top = max(v for _, v in months) or 1
    peak = max(range(12), key=lambda i: months[i][1])
    o.append(text(32, 70, "CONTRIBUTIONS PER MONTH", 9.5, MUTED, extra='letter-spacing="1.5"'))
    for i, (m, v) in enumerate(months):
        h = round(maxh * v / top / 8) * 8
        x = 32 + i * 30
        for k in range(h // 8):
            o.append(rect(x, base - (k + 1) * 8, 22, 6, GREEN_HI if i == peak else "#1f6f37", 'shape-rendering="crispEdges"'))
        if h == 0:
            o.append(rect(x, base - 2, 22, 2, "#1a222c"))
        if v:
            o.append(text(x + 11, base - h - 5, v, 9, INK if i == peak else MUTED, anchor="middle"))
        o.append(pix(m.strftime("%b")[0], x + 8, base + 8, 1, INK if i == peak else MUTED))
    pm = months[peak][0]
    o.append(pix(f"BEST MONTH: {pm.strftime('%b %Y')}", 32, 232, 2, INK))
    half = sum(v for _, v in months[6:]), sum(v for _, v in months[:6])
    trend = "up" if half[0] > half[1] else "down" if half[0] < half[1] else "flat"
    o.append(text(32, 262, f"last 6 months {half[0]} vs previous 6 months {half[1]} · trending {trend}", 10, DIM))
    return svg(416, 276, "".join(o), title="Contributions per month", gap=10)


def top_repos(d, a):
    o = [header(28, "MOST COMMITTED")]
    repos = sorted((r for r in d["repos"] if r["name"].lower() != LOGIN.lower() and r["commits"]),
                   key=lambda r: r["commits"], reverse=True)[:7]
    most = repos[0]["commits"] if repos else 1
    for i, r in enumerate(repos):
        y = 66 + i * 26
        color = (r["primaryLanguage"] or {}).get("color") or "#8b949e"
        o.append(text(32, y + 9.5, clip(r["name"], 19), 12, INK))
        o.append(blocks(180, y, 20, max(1, round(20 * (r["commits"] / most) ** 0.5)), color))
        o.append(text(384, y + 9.5, r["commits"], 11, MUTED, anchor="end"))
    # leave this repo out: the refresh bot commits here, which would change the card on every run
    total = sum(r["commits"] for r in d["repos"] if r["name"].lower() != LOGIN.lower())
    o.append(text(32, 258, f"{total} commits on default branches · bar length is square-root scaled", 10, DIM))
    return svg(416, 276, "".join(o), title="Repositories with the most commits", gap=10)


def activity(d, a):
    o = [header(28, "ACTIVITY")]
    today, days = d["today"], d["days"]
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 52 * 7)          # a Sunday
    span = [start + dt.timedelta(days=i) for i in range((today - start).days + 1)]
    top = max((days.get(x, 0) for x in span), default=0) or 1
    last_month = None
    for i, day in enumerate(span):
        col, row, v = i // 7, i % 7, days.get(day, 0)
        level = -(-4 * v // top)                                   # 0, then 1..4 by quarter of the max
        o.append(rect(32 + col * 14.75, 58 + row * 14, 12, 12, HEAT[level], 'shape-rendering="crispEdges"'))
        if row == 0 and day.month != last_month and day.day <= 7:
            o.append(pix(day.strftime("%b"), 32 + col * 14.75, 162, 1, MUTED))
            last_month = day.month
    stats = [("CURRENT STREAK", f"{a['current']} day{'' if a['current'] == 1 else 's'}"),
             ("BEST STREAK", f"{a['best']} days"),
             ("LAST 12 MONTHS", f"{a['last_year']}"),
             ("BUSIEST DAY", f"{days.get(a['busiest'], 0)} · {a['busiest'].strftime('%d %b %Y')}")]
    for i, (label, value) in enumerate(stats):
        x = 32 + i * 196
        o.append(text(x, 204, label, 9.5, MUTED, extra='letter-spacing="1.5"'))
        o.append(text(x, 230, value, 19, INK, 700, font=SANS))
    o.append(text(716, 34, "less", 9.5, DIM, anchor="end"))
    for i, c in enumerate(HEAT):
        o.append(rect(722 + i * 13, 25, 10, 10, c, 'shape-rendering="crispEdges"'))
    o.append(text(790, 34, "more", 9.5, DIM))
    return svg(846, 254, "".join(o), title="Contribution activity, last 53 weeks")


def experience():
    e = PROFILE["experience"]
    o = [header(28, "EXPERIENCE")]
    o.append(text(32, 78, e["role"], 17, INK, 700, font=SANS))
    o.append(pix(e["org"], 814, 65, 2, GREEN, anchor="end"))
    lines = wrap(e["text"], 108, 4)
    for i, line in enumerate(lines):
        o.append(text(32, 106 + i * 19, line, 12, MUTED))
    return svg(846, 106 + len(lines) * 19 + 8, "".join(o), title="Experience")


def stack():
    o, y = [header(28, "STACK")], 60
    for label, items in PROFILE["stack"]:
        o.append(pix(label, 32, y + 7, 1, MUTED))
        x = 120
        for item in items:
            w = round(len(item) * 6.9 + 18)
            if x + w > 814:
                x, y = 120, y + 30
            o.append(f'<rect x="{x}.5" y="{y}.5" width="{w}" height="22" fill="#0d1218" stroke="#2a3644" shape-rendering="crispEdges"/>')
            o.append(text(x + w / 2, y + 15.5, item, 11.5, TEXT, anchor="middle"))
            x += w + 8
        y += 36
    return svg(846, y + 6, "".join(o), title="Stack")


def button(label):
    w = pix_w(label, 2) + 36
    o = (rect(0, 0, w, 36, "#0b0f14") + rect(2, 2, w - 4, 30, GREEN) + rect(2, 28, w - 4, 4, "#238636")
         + rect(2, 2, w - 4, 2, "#7ee787") + pix(label, 18, 10, 2, "#04260f"))
    return svg(w, 36, f'<g shape-rendering="crispEdges">{o}</g>', panel=False, title=label.title())


# --------------------------------------------------------------------- main
def main():
    d = fetch()
    a = analyse(d)
    OUT.mkdir(exist_ok=True)
    files = {
        "room.svg": room(d, a), "about.svg": about(d, a), "hud.svg": hud(d, a),
        "languages.svg": languages(d, a), "rhythm.svg": rhythm(d, a), "momentum.svg": momentum(d, a),
        "top-repos.svg": top_repos(d, a), "activity.svg": activity(d, a),
        "experience.svg": experience(), "stack.svg": stack(),
    }
    for label in ("PROJECTS", "ANALYTICS", "BACKGROUND"):
        files[f"h-{label.lower()}.svg"] = section(label)
    for slug, label in PROFILE["buttons"]:
        files[f"btn-{slug}.svg"] = button(label)
    for i, cfg in enumerate(FEATURED):
        card = project(d, cfg)
        if card:
            files[f"project-{i + 1}.svg"] = card
        else:
            print("featured repo not found, skipped:", cfg["repo"])
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8", newline="\n")
    print(f"wrote {len(files)} files to {OUT} · {d['commits_total']} commits · "
          f"{a['total']} contributions · best streak {a['best']}d · langs {a['langs'][:6]}")


if __name__ == "__main__":
    main()
