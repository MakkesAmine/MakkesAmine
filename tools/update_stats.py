"""Regenerates assets/stats.svg from public GitHub data (no PIL needed). Used by the daily workflow."""
import os, json, math, html, datetime as dt
import urllib.request

USER = "MakkesAmine"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "'JetBrains Mono','SF Mono',Consolas,Menlo,'DejaVu Sans Mono','Courier New',monospace"
RED, BG = "#e11d2e", "#050505"
TOKEN = os.environ.get("GITHUB_TOKEN")


def get(url):
    h = {"User-Agent": "profile-readme-stats", "Accept": "application/vnd.github+json"}
    if TOKEN and "api.github.com" in url:
        h["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return json.load(r)


def collect():
    repos = [r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100") if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in repos)
    langs = {}
    for r in repos:
        for k, v in get(r["languages_url"]).items():
            if k not in ("Jupyter Notebook", "HTML", "CSS"):
                langs[k] = langs.get(k, 0) + v
    prs = get(f"https://api.github.com/search/issues?q=author:{USER}+type:pr")["total_count"]
    issues = get(f"https://api.github.com/search/issues?q=author:{USER}+type:issue")["total_count"]
    cal = get(f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last")
    days = cal["contributions"]
    return dict(repos=len(repos), stars=stars, langs=langs, prs=prs, issues=issues, days=days)


def streaks(days):
    today = dt.date.today().isoformat()
    cur = best = run = 0
    for d in days:
        if d["count"] > 0:
            run += 1
            best = max(best, run)
        else:
            run = 0
    # current streak: walk back from today (today may still be empty)
    seq = [d for d in days if d["date"] <= today]
    i = len(seq) - 1
    if i >= 0 and seq[i]["count"] == 0:
        i -= 1
    while i >= 0 and seq[i]["count"] > 0:
        cur += 1
        i -= 1
    return cur, best


def esc(t):
    return html.escape(str(t), quote=False)


def build(d):
    W, H = 900, 490
    days = d["days"][-371:]
    total = sum(x["count"] for x in days)
    cur, best = streaks(days)
    b = [f'<rect x="24" y="23" width="11" height="11" fill="{RED}"/>',
         '<text x="46" y="34" fill="#fff" font-size="17" font-weight="700">stats</text>',
         f'<text x="108" y="34" fill="#6b6b6b" font-size="13">gh api users/{USER}</text>']

    # --- columns (segmented, striped like the video)
    cols = [("contrib.", total), ("PRs", d["prs"]), ("issues", d["issues"]), ("stars", d["stars"]), ("repos", d["repos"])]
    mx = max(1, max(v for _, v in cols))
    base = 195
    for i, (name, v) in enumerate(cols):
        x = 40 + i * 92
        hgt = 14 + 120 * math.sqrt(v / mx) if v else 6
        n = max(1, int(hgt // 8))
        for s in range(n):
            y = base - (s + 1) * 8
            shade = 255 - int(70 * s / max(1, n))
            b.append(f'<rect x="{x}" y="{y}" width="58" height="6" fill="rgb({shade},{30+s*2},{44+s*2})" opacity="0">'
                     f'<animate attributeName="opacity" from="0" to="1" begin="{0.05*s+0.1*i:.2f}s" dur=".3s" fill="freeze"/></rect>')
        b.append(f'<text x="{x+29}" y="{base-n*8-8}" fill="#fff" font-size="13" font-weight="700" text-anchor="middle">{v}</text>')
        b.append(f'<text x="{x+29}" y="{base+18}" fill="#8a8a8a" font-size="11" text-anchor="middle">{name}</text>')

    # --- languages
    alll = sorted(d["langs"].items(), key=lambda kv: -kv[1])
    tot = sum(v for _, v in alll) or 1
    langs = [kv for kv in alll if kv[1] / tot >= 0.01][:5]
    b.append(f'<text x="520" y="68" fill="#6b6b6b" font-size="12">languages (bytes, notebooks excluded)</text>')
    for i, (k, v) in enumerate(langs):
        y = 96 + i * 26
        pct = v / tot * 100
        filled = round(pct / 100 * 20)
        b.append(f'<text x="520" y="{y+9}" fill="#d6d6d6" font-size="12">{esc(k)}</text>')
        for s in range(20):
            on = s < filled
            b.append(f'<rect x="{640+s*11}" y="{y}" width="9" height="11" fill="{RED if on else "#1a1a1a"}" opacity="{1 if on else 1}"/>')
        b.append(f'<text x="{640+20*11+6}" y="{y+9}" fill="#8a8a8a" font-size="11">{pct:.0f}%</text>')

    # --- streak row
    y0 = 240
    for i, (lab, val, sub) in enumerate([("current streak", f"{cur} days", ""), ("longest streak", f"{best} days", ""),
                                         ("contributions", f"{total}", "last 12 months")]):
        x = 24 + i * 290
        b.append(f'<rect x="{x}" y="{y0}" width="272" height="56" fill="#090909" stroke="#1d1d1d"/>'
                 f'<rect x="{x}" y="{y0}" width="3" height="56" fill="{RED}"/>'
                 f'<text x="{x+18}" y="{y0+24}" fill="#fff" font-size="20" font-weight="700">{esc(val)}</text>'
                 f'<text x="{x+18}" y="{y0+44}" fill="#8a8a8a" font-size="11">{lab}{" · "+sub if sub else ""}</text>')

    # --- calendar heat map
    b.append(f'<text x="24" y="330" fill="#6b6b6b" font-size="12">contributions</text>')
    cs, g = 12, 3
    x0, y1 = 52, 350
    first = dt.date.fromisoformat(days[0]["date"])
    off = (first.weekday() + 1) % 7  # Sunday first
    palette = ["#161616", "#5c0f17", "#9a1423", "#d01a2d", "#ff4455"]
    last_month = None
    for idx, dd in enumerate(days):
        pos = idx + off
        wk, wd = divmod(pos, 7)
        date = dt.date.fromisoformat(dd["date"])
        if date.month != last_month and wd < 4:
            b.append(f'<text x="{x0+wk*(cs+g)}" y="{y1-8}" fill="#6b6b6b" font-size="10">{date.strftime("%b")}</text>')
            last_month = date.month
        lvl = min(4, int(dd.get("level", 0)))
        b.append(f'<rect x="{x0+wk*(cs+g)}" y="{y1+wd*(cs+g)}" width="{cs}" height="{cs}" fill="{palette[lvl]}" opacity="0">'
                 f'<animate attributeName="opacity" from="0" to="1" begin="{0.012*wk:.2f}s" dur=".25s" fill="freeze"/></rect>')
    for wd, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b.append(f'<text x="24" y="{y1+wd*(cs+g)+10}" fill="#6b6b6b" font-size="10">{lab}</text>')
    b.append(f'<text x="{W-24}" y="{H-8}" fill="#3d3d3d" font-size="10" text-anchor="end">updated {dt.date.today().isoformat()}</text>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">'
            f'<rect width="{W}" height="{H}" fill="{BG}"/>{"".join(b)}</svg>')


if __name__ == "__main__":
    data = collect()
    out = os.path.join(ROOT, "assets", "stats.svg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(build(data))
    print("stats.svg written", {k: v for k, v in data.items() if k not in ("days",)})
