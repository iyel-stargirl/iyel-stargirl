#!/usr/bin/env python3
"""
Builds assets/stats.svg for the profile README from REAL GitHub data.

  python scripts/generate_stats.py              -> fetch data (needs GITHUB_TOKEN) and write the SVG
  python scripts/generate_stats.py --placeholder -> write a "coming soon" SVG (no network)

Only the Python standard library is used. Text is drawn from scripts/glyphs.json
(letter outlines), so the SVG looks the same on every device.
"""
import datetime
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "stats.svg")
GLYPHS = json.load(open(os.path.join(ROOT, "scripts", "glyphs.json"), encoding="utf-8"))

# palette
BURGUNDY, WINE, BLUE = "#800021", "#881144", "#243A66"
ROSE, PINK, PEACH = "#C24366", "#FF69B4", "#FFE4D8"
SOFT_PINK = "#FF9CC8"
LANG_COLORS = [PINK, ROSE, PEACH, "#8FA8E0"]
STAR = "M0-1C.08-.28.28-.08 1 0 .28.08.08.28 0 1-.08.28-.28.08-1 0-.28-.08-.08-.28 0-1Z"

W = 1200


# ---------------------------------------------------------------- text
class Font:
    def __init__(self, key):
        d = GLYPHS[key]
        self.key, self.upm, self.g, self.k = key, d["upm"], d["glyphs"], d["kern"]

    def layout(self, text, size, track):
        sc, x, out, prev = size / self.upm, 0.0, [], None
        for ch in text:
            if ch not in self.g:
                ch = "?" if "?" in self.g else " "
            if ch == " " and " " not in self.g:
                x += size * 0.28 + track
                prev = None
                continue
            if prev:
                x += self.k.get(prev + ch, 0) * sc
            out.append((ch, x))
            x += self.g[ch]["adv"] * sc + track
            prev = ch
        return out, max(x - track, 0)

    def width(self, text, size, track=0):
        return self.layout(text, size, track)[1]


BOLD, REG = Font("b"), Font("r")
USED = set()


def text(font, t, size, x, y, anchor="start", track=0, fill=PEACH, op=None):
    items, w = font.layout(t, size, track)
    x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
    sc = size / font.upm
    parts = []
    for ch, gx in items:
        if ch not in font.g or not font.g[ch]["d"]:
            continue
        USED.add((font.key, ch))
        parts.append(
            f'<use href="#{font.key}{ord(ch)}" transform="translate({x0 + gx:.1f} {y:g}) scale({sc:.5f} {-sc:.5f})"/>'
        )
    o = f' fill-opacity="{op}"' if op else ""
    return f'<g fill="{fill}"{o}>' + "".join(parts) + "</g>"


def defs_for_glyphs():
    out = []
    for key, ch in sorted(USED):
        f = BOLD if key == "b" else REG
        out.append(f'<path id="{key}{ord(ch)}" d="{f.g[ch]["d"]}"/>')
    return "".join(out)


# ---------------------------------------------------------------- shared pieces
CSS = """
.fade{opacity:0;animation:up .9s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.wk{opacity:0;animation:pop .6s ease forwards}
@keyframes pop{to{opacity:1}}
.bar{transform-box:fill-box;transform-origin:left center;transform:scaleX(0);animation:grow 1.3s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes grow{to{transform:scaleX(1)}}
.ring{stroke-dashoffset:100;animation:draw 1.6s cubic-bezier(.2,.7,.2,1) .4s forwards}
@keyframes draw{to{stroke-dashoffset:var(--off)}}
.tw{animation:tw 5s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}
.today{animation:pulse 2.4s ease-in-out 2.5s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.45}}
.drift{animation:drift 14s ease-in-out infinite alternate}
@keyframes drift{from{transform:translate(0,0)}to{transform:translate(-40px,26px)}}
@media (prefers-reduced-motion:reduce){
 .fade,.wk{animation:none;opacity:1;transform:none}
 .bar{animation:none;transform:none}
 .ring{animation:none;stroke-dashoffset:var(--off)}
 .tw,.today,.drift{animation:none}
}
"""


def frame(h, body, title, desc):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" role="img" aria-labelledby="t d">
<title id="t">{title}</title><desc id="d">{desc}</desc>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".55" stop-color="{WINE}"/><stop offset="1" stop-color="{BURGUNDY}"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PEACH}" stop-opacity=".13"/><stop offset="1" stop-color="{PEACH}" stop-opacity=".03"/></linearGradient>
<radialGradient id="vig" cx=".5" cy=".5" r=".8"><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
<clipPath id="round"><rect width="{W}" height="{h}" rx="32"/></clipPath>
{defs_for_glyphs()}
<style>{CSS}</style>
</defs>
<g clip-path="url(#round)">
<rect width="{W}" height="{h}" fill="url(#bg)"/>
<circle class="drift" cx="1060" cy="40" r="200" fill="{PINK}" opacity=".35" filter="url(#blur)"/>
<circle cx="100" cy="{h - 20}" r="220" fill="{BLUE}" opacity=".8" filter="url(#blur)"/>
<g fill="none" stroke="{PEACH}" stroke-opacity=".08"><circle cx="1130" cy="30" r="150"/><circle cx="1130" cy="30" r="240"/><circle cx="60" cy="{h - 30}" r="140"/><circle cx="60" cy="{h - 30}" r="230"/></g>
<rect width="{W}" height="{h}" fill="url(#vig)"/>
{body}
</g>
</svg>"""


def tile(x, y, w, h, delay):
    return (
        f'<rect class="fade" style="animation-delay:{delay}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="24" '
        f'fill="url(#glass)" stroke="{PEACH}" stroke-opacity=".24"/>'
    )


def fade(inner, delay):
    return f'<g class="fade" style="animation-delay:{delay}s">{inner}</g>'


def star(x, y, s, delay, fill=PEACH):
    return (
        f'<path class="tw" style="animation-delay:{delay}s" fill="{fill}" '
        f'transform="translate({x} {y}) scale({s})" d="{STAR}"/>'
    )


# ---------------------------------------------------------------- data
def fetch(login, token):
    query = """
    query($login:String!){ user(login:$login){
      followers{totalCount}
      pullRequests{totalCount}
      issues{totalCount}
      repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){
        totalCount
        nodes{ stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{name} } } }
      }
      contributionsCollection{
        totalCommitContributions
        contributionCalendar{ totalContributions weeks{ contributionDays{ date weekday contributionCount } } }
      }
    } }"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "stats-svg"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GitHub API error: {payload['errors']}")
    u = payload["data"]["user"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    return {
        "weeks": cal["weeks"],
        "total": cal["totalContributions"],
        "commits": u["contributionsCollection"]["totalCommitContributions"],
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "followers": u["followers"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "langs": langs,
    }


def fmt_day(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.strftime('%b')} {d.day}"


def streaks(days):
    """days: list of (iso, count) oldest -> newest."""
    best = (0, None, None)
    run, start = 0, None
    for i, (d, c) in enumerate(days):
        if c > 0:
            if run == 0:
                start = d
            run += 1
            if run >= best[0]:
                best = (run, start, d)
        else:
            run = 0
    cur = (0, None, None)
    i = len(days) - 1
    if i >= 0 and days[i][1] == 0:  # today may not have activity yet
        i -= 1
    end = days[i][0] if i >= 0 else None
    n = 0
    while i >= 0 and days[i][1] > 0:
        n += 1
        start = days[i][0]
        i -= 1
    if n:
        cur = (n, start, end)
    return cur, best


def rng(a, b):
    if not a:
        return "No active streak"
    return fmt_day(a) if a == b else f"{fmt_day(a)} – {fmt_day(b)}"


# ---------------------------------------------------------------- build
def build(data, now=None):
    USED.clear()
    now = now or datetime.datetime.now(datetime.timezone.utc)
    weeks = data["weeks"][-53:]
    days = [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    cur, best = streaks(days)
    h = 815
    b = []

    # header
    b.append(fade(text(REG, "GITHUB ACTIVITY", 14, 60, 64, "start", 4.5, SOFT_PINK), 0.05))
    b.append(fade(text(REG, "UPDATED " + now.strftime("%b %d, %Y").upper(), 13, 1140, 64, "end", 2.5, PEACH, 0.55), 0.05))
    b += [star(1100, 120, 7, 0), star(150, 330, 5, 1.4), star(1160, 520, 6, 2.6)]

    # row A: three tiles
    T = 90
    xs = [60, 430, 800]
    labels = ["CONTRIBUTIONS", "CURRENT STREAK", "LONGEST STREAK"]
    nums = [data["total"], cur[0], best[0]]
    subs = ["In the last year", rng(cur[1], cur[2]), rng(best[1], best[2])]
    for i, x in enumerate(xs):
        cx = x + 170
        parts = [
            text(BOLD, str(nums[i]), 60, cx, T + 86, "middle", -1, PEACH),
            text(REG, labels[i], 14, cx, T + 148, "middle", 3.5, SOFT_PINK),
            text(REG, subs[i], 14, cx, T + 174, "middle", 0.2, PEACH, 0.62),
        ]
        parts_svg = "".join(parts)
        if i == 1:
            frac = 0 if best[0] == 0 else min(1, cur[0] / best[0])
            off = round(100 - frac * 100, 1)
            ring = (
                f'<circle cx="{cx}" cy="{T + 62}" r="48" fill="none" stroke="{PEACH}" stroke-opacity=".14" stroke-width="6"/>'
                f'<circle class="ring" style="--off:{off}" cx="{cx}" cy="{T + 62}" r="48" fill="none" stroke="{PINK}" '
                f'stroke-width="6" stroke-linecap="round" pathLength="100" stroke-dasharray="100" '
                f'transform="rotate(-90 {cx} {T + 62})"/>'
            )
            parts_svg = ring + parts_svg
        b.append(tile(x, T, 340, 200, 0.15 + i * 0.12))
        b.append(fade(parts_svg, 0.3 + i * 0.12))

    # row B: languages + overview
    T = 320
    b.append(tile(60, T, 520, 190, 0.55))
    lang_total = sum(data["langs"].values()) or 1
    top = sorted(data["langs"].items(), key=lambda kv: -kv[1])[:4]
    inner = [text(REG, "MOST USED LANGUAGES", 13, 88, T + 38, "start", 3.5, SOFT_PINK)]
    if not top:
        inner.append(text(REG, "No language data yet", 16, 88, T + 90, "start", 0, PEACH, 0.7))
    for i, (name, size) in enumerate(top):
        pct = size / lang_total * 100
        yb = T + 76 + i * 29
        inner.append(text(REG, name, 16, 88, yb, "start", 0, PEACH))
        inner.append(text(REG, f"{pct:.1f}%", 16, 552, yb, "end", 0, PEACH, 0.75))
        inner.append(f'<rect x="88" y="{yb + 8}" width="464" height="5" rx="2.5" fill="{PEACH}" fill-opacity=".10"/>')
        inner.append(
            f'<rect class="bar" style="animation-delay:{0.9 + i * 0.15}s" x="88" y="{yb + 8}" '
            f'width="{max(464 * pct / 100, 5):.1f}" height="5" rx="2.5" fill="{LANG_COLORS[i]}"/>'
        )
    b.append(fade("".join(inner), 0.7))

    b.append(tile(610, T, 530, 190, 0.65))
    items = [
        (data["repos"], "Repositories"), (data["stars"], "Stars earned"),
        (data["commits"], "Commits"), (data["prs"], "Pull requests"),
        (data["issues"], "Issues"), (data["followers"], "Followers"),
    ]
    inner = [text(REG, "OVERVIEW", 13, 638, T + 38, "start", 3.5, SOFT_PINK)]
    for i, (n, label) in enumerate(items):
        col, row = i % 2, i // 2
        x = 638 + col * 250
        y = T + 84 + row * 40
        nw = BOLD.width(str(n), 30, -0.5)
        inner.append(text(BOLD, str(n), 30, x, y, "start", -0.5, PEACH))
        inner.append(text(REG, label, 16, x + nw + 12, y, "start", 0, PEACH, 0.72))
    b.append(fade("".join(inner), 0.8))

    # row C: calendar
    T = 540
    b.append(tile(60, T, 1080, 235, 0.9))
    inner = [text(REG, "CONTRIBUTION CALENDAR", 13, 88, T + 38, "start", 3.5, SOFT_PINK)]
    # legend
    lx = 1112
    inner.append(text(REG, "More", 12, lx, T + 38, "end", 0.5, PEACH, 0.6))
    legend_cols = [(PEACH, ".10"), ("#9B2A55", "1"), (ROSE, "1"), (PINK, "1"), (PEACH, "1")]
    wmore = REG.width("More", 12, 0.5)
    sx = lx - wmore - 10
    for col, op in reversed(legend_cols):
        sx -= 14
        inner.append(f'<rect x="{sx:.1f}" y="{T + 28}" width="11" height="11" rx="3" fill="{col}" fill-opacity="{op}"/>')
        sx -= 3
    inner.append(text(REG, "Less", 12, sx - 7, T + 38, "end", 0.5, PEACH, 0.6))

    mx = max((c for _, c in days), default=0)

    def level(c):
        if c <= 0 or mx == 0:
            return 0
        r = c / mx
        return 1 if r <= 0.25 else 2 if r <= 0.5 else 3 if r <= 0.75 else 4

    palette = {0: (PEACH, ".08"), 1: ("#9B2A55", "1"), 2: (ROSE, "1"), 3: (PINK, "1"), 4: (PEACH, "1")}
    pitch, size, gx0, gy0 = 19.3, 15, 88, T + 72
    last_x, last_month = -99, None
    for wi, wk in enumerate(weeks):
        cells = []
        first = wk["contributionDays"][0]["date"]
        month = datetime.date.fromisoformat(first).strftime("%b")
        x = gx0 + wi * pitch
        if month != last_month and x - last_x > 44:
            inner.append(text(REG, month, 12, x, T + 62, "start", 0.3, PEACH, 0.55))
            last_x = x
        last_month = month
        for d in wk["contributionDays"]:
            col, op = palette[level(d["contributionCount"])]
            y = gy0 + d["weekday"] * pitch
            is_today = d["date"] == days[-1][0]
            cls = ' class="today"' if is_today else ""
            tip = f'<title>{d["contributionCount"]} on {fmt_day(d["date"])}</title>'
            cells.append(f'<rect{cls} x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="4" fill="{col}" fill-opacity="{op}">{tip}</rect>')
        inner.append(f'<g class="wk" style="animation-delay:{1.1 + wi * 0.03:.2f}s">{"".join(cells)}</g>')
    b.append(fade("".join(inner), 1.0))

    desc = (
        f"{data['total']} contributions in the last year, current streak {cur[0]} days, "
        f"longest streak {best[0]} days, {data['repos']} public repositories."
    )
    return frame(h, "".join(b), "GitHub activity for iyel-stargirl", desc)


def placeholder():
    USED.clear()
    body = (
        text(BOLD, "GitHub activity", 44, 600, 150, "middle", -0.5, PEACH)
        + text(REG, "Your live stats appear here after the first update.", 20, 600, 200, "middle", 0, PEACH, 0.8)
        + text(REG, "Open the Actions tab and run Update stats once.", 16, 600, 236, "middle", 0, SOFT_PINK)
        + star(980, 120, 9, 0) + star(210, 250, 6, 1.5)
    )
    return frame(300, body, "GitHub activity", "Stats will appear after the first workflow run.")


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if "--placeholder" in sys.argv:
        svg = placeholder()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        login = os.environ.get("GITHUB_REPOSITORY_OWNER") or "iyel-stargirl"
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set. Run this through the GitHub Action, or use --placeholder.")
        svg = build(fetch(login, token))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {OUT} ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()
