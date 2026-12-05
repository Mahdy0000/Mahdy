#!/usr/bin/env python3
"""Rebuild README.md and assets/*.svg from public GitHub data. Standard library only.
Reads GITHUB_TOKEN from the environment if present (the Actions built-in token); works without it."""
import base64, json, math, os, re, sys, urllib.request, html
from datetime import date
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "scripts", "config.json")))
U = CFG["username"]
def get(url, raw=False):
    h = {"User-Agent": "profile-readme-build", "Accept": "application/vnd.github+json"}
    t = os.environ.get("GITHUB_TOKEN")
    if t and "api.github.com" in url: h["Authorization"] = "Bearer " + t
    d = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read()
    return d if raw else json.loads(d)
user = get(f"https://api.github.com/users/{U}")
repos = get(f"https://api.github.com/users/{U}/repos?per_page=100&sort=pushed")
own = [r for r in repos if not r["fork"]]
stars = sum(r["stargazers_count"] for r in own)
# contributions: public contribution calendar (no token needed)
cal = get(f"https://github.com/users/{U}/contributions", raw=True).decode()
cells = re.findall(r'data-date="(\d{4}-\d\d-\d\d)"[^>]*?data-level="(\d)"', cal) or \
        [(d, l) for l, d in re.findall(r'data-level="(\d)"[^>]*?data-date="(\d{4}-\d\d-\d\d)"', cal)]
counts = {}
for m in re.finditer(r'<tool-tip[^>]*>(No|\d+) contributions? on ([A-Za-z]+ \d+)', cal): pass
tot = re.search(r'([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year', re.sub(r'\s+', ' ', cal))
total = int(tot.group(1).replace(",", "")) if tot else sum(int(n) for n in re.findall(r'>(\d+) contributions? on', cal))
cells = sorted(set(cells))
av = base64.b64encode(get(user["avatar_url"] + "&s=160", raw=True)).decode()
def esc(s): return html.escape(s or "", quote=True)
MONO = "font-family=\"Consolas, Menlo, 'Courier New', monospace\""
SANS = "font-family=\"'Segoe UI', Helvetica, Arial, sans-serif\""
ICE, CYAN, PERI, VIO, PEARL, DEEP, RAISED = "#bfe9ff", "#7fdcff", "#a9b4ff", "#c2a4ff", "#f4f1ff", "#070b1e", "#0d1030"
TEAL, MINT, BG, LINE = CYAN, CYAN, DEEP, "#a9b4ff"
BORDER = 'stroke="#a9b4ff" stroke-opacity="0.35"'
LANGCOL = {"Python": PERI, "Go": ICE, "C++": CYAN, "C": VIO, "Java": PEARL, "JavaScript": "#8fd0ff", "TypeScript": VIO, "Cuda": PEARL}
ABBR = {"C++": "C++", "Python": "Py", "Java": "Jv", "JavaScript": "JS", "TypeScript": "TS"}
def w(name, s): open(os.path.join(ROOT, "assets", name), "w", encoding="utf-8").write(s)
# ---------- banner ----------
w("banner.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="300" viewBox="0 0 1000 300" role="img" aria-label="{esc(CFG['display_name'])}, {esc(CFG['role_line'])}">
<defs><linearGradient id="ring" gradientUnits="userSpaceOnUse" x1="24" y1="24" x2="976" y2="276"><stop offset="0" stop-color="#7fdcff"/><stop offset="0.2" stop-color="#a9b4ff"/><stop offset="0.4" stop-color="#c2a4ff"/><stop offset="0.6" stop-color="#f4f1ff"/><stop offset="0.8" stop-color="#8fd0ff"/><stop offset="1" stop-color="#7fdcff"/></linearGradient>
<linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8fe3ff"/><stop offset="0.45" stop-color="#a9b4ff"/><stop offset="0.8" stop-color="#cfa8ff"/><stop offset="1" stop-color="#f0d9ff"/></linearGradient>
<filter id="gl"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<rect width="1000" height="300" rx="22" fill="#070b1e"/>
<g fill="#f4f1ff" opacity="0.8"><circle cx="150" cy="70" r="1.5"/><circle cx="310" cy="250" r="1.2"/><circle cx="470" cy="45" r="1.4"/><circle cx="640" cy="230" r="1.2"/><circle cx="760" cy="80" r="1.6"/><circle cx="880" cy="215" r="1.3"/><circle cx="230" cy="215" r="1.1"><animate attributeName="opacity" values="1;0.2;1" dur="3s" repeatCount="indefinite"/></circle><circle cx="820" cy="140" r="1.3"><animate attributeName="opacity" values="0.2;1;0.2" dur="4s" repeatCount="indefinite"/></circle></g>
<g filter="url(#gl)"><rect x="24" y="24" width="952" height="252" rx="40" fill="none" stroke="url(#ring)" stroke-width="4"/></g>
<g stroke="#7fdcff" stroke-width="3" fill="none" stroke-linecap="round" opacity="0.9"><path d="M54 78V54H78"/><path d="M922 54H946V78"/><path d="M54 222V246H78"/><path d="M946 222V246H922"/></g>
<g fill="none" stroke-linejoin="round" stroke-width="2"><path d="M148 62L112 120 150 150 118 190 160 240" stroke="#7fdcff" opacity="0.7"/><path d="M852 62L888 120 850 150 882 190 840 240" stroke="#c2a4ff" opacity="0.7"/></g>
<text x="500" y="92" text-anchor="middle" {MONO} font-size="13" letter-spacing="4" fill="#a9b4ff">‹ {esc(U.upper())} ›</text>
<text x="500" y="168" text-anchor="middle" {SANS} font-size="68" font-weight="700" fill="url(#t)" filter="url(#gl)">{esc(CFG['display_name'])}</text>
<path d="M340 186H660" stroke="#7fdcff" stroke-width="2" stroke-dasharray="6 5"/>
<text x="500" y="226" text-anchor="middle" {SANS} font-size="19" letter-spacing="1.5" fill="#f4f1ff" fill-opacity="0.9">{esc(CFG['role_line'])}</text>
</svg>''')
w("divider.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="28" viewBox="0 0 1000 28"><defs><linearGradient id="d" gradientUnits="userSpaceOnUse" x1="60" y1="0" x2="940" y2="0"><stop offset="0" stop-color="#8fe3ff"/><stop offset="0.45" stop-color="#a9b4ff"/><stop offset="0.8" stop-color="#cfa8ff"/><stop offset="1" stop-color="#f0d9ff"/></linearGradient></defs><rect x="60" y="12.5" width="880" height="3" rx="1.5" fill="url(#d)"/><path d="M60 14l9-7 9 7-9 7zM922 14l9-7 9 7-9 7z" fill="{TEAL}"/><circle cx="500" cy="14" r="4.5" fill="#f4f1ff"><animate attributeName="r" values="3.5;5.5;3.5" dur="3s" repeatCount="indefinite"/></circle></svg>''')
# ---------- chips ----------
chips = ["Python", "Go", "C++", "TypeScript", "JavaScript", "Java", "C", "CUDA"]
x, parts = 0, []
for c in chips:
    wd = 22 + 9 * len(c); col = LANGCOL.get(c if c != "CUDA" else "Cuda", "#555")
    parts.append(f'<g transform="translate({x},0)"><rect width="{wd}" height="28" rx="4" fill="{col}"/><text x="{wd/2}" y="19" text-anchor="middle" {SANS} font-size="12" font-weight="700" letter-spacing="1.5" fill="#070b1e">{c.upper()}</text></g>')
    x += wd + 8
w("chips.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="{x-8}" height="28" viewBox="0 0 {x-8} 28">{"".join(parts)}</svg>')
# ---------- stats ----------
tiles = [("Stars", stars, CYAN, f"on {len(own)} original repos"), ("Contributions", total, VIO, "last 12 months"),
         ("Public repos", user["public_repos"], PERI, f"{len(own)} original, {user['public_repos']-len(own)} forks"), ("Followers", user["followers"], ICE, "on GitHub")]
mx = [max(30, stars * 2), max(1000, total), 30, 50]
t = []
for i, (lab, val, col, sub) in enumerate(tiles):
    x0 = 24 + i * 240; frac = min(1, val / mx[i]) or 0.04
    t.append(f'<g transform="translate({x0},70)"><rect width="226" height="140" rx="20" fill="#0d1030" {BORDER} stroke-width="1.5"/><text x="22" y="34" {SANS} font-size="15" font-weight="700" letter-spacing="1" fill="#f4f1ff">{lab}</text><text x="22" y="82" {SANS} font-size="44" font-weight="800" fill="{col}">{val}</text><rect x="22" y="96" width="182" height="8" rx="4" fill="#1b2050"/><rect x="22" y="96" width="{182*frac:.0f}" height="8" rx="4" fill="{col}"/><text x="22" y="126" {SANS} font-size="11" fill="#a9b4ff">{esc(sub)}</text></g>')
w("stats.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="250" viewBox="0 0 1000 250"><rect x="1" y="1" width="998" height="248" rx="28" fill="#070b1e" {BORDER} stroke-width="2"/><text x="24" y="38" {SANS} font-size="26" font-weight="800" fill="#7fdcff">Profile Signal</text><text x="24" y="58" {SANS} font-size="13" font-weight="600" fill="#a9b4ff">Public GitHub data, refreshed daily ({date.today().isoformat()})</text>{"".join(t)}</svg>')
# ---------- activity ----------
weeks = {}
for d, l in cells:
    y, m_, dd = map(int, d.split("-")); wk = (date(y, m_, dd) - date(1970, 1, 4)).days // 7
    weeks.setdefault(wk, {})[(date(y, m_, dd).weekday() + 1) % 7] = int(l)
ks = sorted(weeks)[-53:]; lvl = ["#141a40", "#2a3270", "#5a6fc8", "#7fdcff", "#bfe9ff"]
g = "".join(f'<rect x="{30+i*17}" y="{86+dw*17}" width="13" height="13" rx="3" fill="{lvl[l]}"/>' for i, k in enumerate(ks) for dw, l in weeks[k].items())
w("activity.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="250" viewBox="0 0 1000 250"><rect x="1" y="1" width="998" height="248" rx="28" fill="#070b1e" {BORDER} stroke-width="2"/><text x="30" y="42" {SANS} font-size="26" font-weight="800" fill="#7fdcff">Contribution Activity</text><text x="30" y="64" {SANS} font-size="13" font-weight="600" fill="#a9b4ff">{total} contributions in the last year</text>{g}</svg>')
# ---------- project cards ----------
byname = {r["name"]: r for r in own}
feat = [byname[n] for n in CFG["featured"] if n in byname]
def wrap(s, n):
    out, cur = [], ""
    for wd in s.split():
        if len(cur) + len(wd) + 1 > n: out.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    return out + [cur]
for r in feat:
    desc = wrap(r["description"] or "", 52)[:3]
    if len(wrap(r["description"] or "", 52)) > 3: desc[-1] = desc[-1].rstrip(".,") + "…"
    lc = LANGCOL.get(r["language"], "#888")
    tl = "".join(f'<text x="24" y="{76+i*21}" {SANS} font-size="14" fill="#f4f1ff">{esc(l)}</text>' for i, l in enumerate(desc))
    w(f"card-{r['name'].lower()}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="490" height="190" viewBox="0 0 490 190"><rect x="1" y="1" width="488" height="188" rx="16" fill="#0d1030" {BORDER} stroke-width="1.5"/><text x="24" y="42" {SANS} font-size="20" font-weight="800" fill="{MINT}">{esc(r["name"])}</text>{tl}<circle cx="32" cy="160" r="6" fill="{lc}"/><text x="46" y="165" {MONO} font-size="13" fill="#a9b4ff">{esc(r["language"] or "")}  ·  ★ {r["stargazers_count"]}</text></svg>')
# ---------- project map ----------
cand = [r for r in own if r["language"] and (r["description"] or "").strip() and r["name"] not in CFG["map_exclude"] and r["name"].lower() != U.lower()]
cand.sort(key=lambda r: -r["stargazers_count"])
CX, CY, W, H = 500, 380, 1000, 700
pos = {}
n = len(cand)
for i, r in enumerate(cand):
    a = -math.pi / 2 + i * 2 * math.pi / n + 0.35
    rad = 215 + (30 if i % 2 else 0)
    pos[r["name"]] = (CX + 1.45 * rad * math.cos(a), CY + 0.78 * rad * math.sin(a), 24 + 10 * math.sqrt(r["stargazers_count"]))
ed, nd = [], []
for r in cand:
    x1, y1, _ = pos[r["name"]]
    ed.append(f'<line x1="{CX}" y1="{CY}" x2="{x1:.0f}" y2="{y1:.0f}" stroke="#a9b4ff" stroke-opacity="0.35" stroke-width="1.2"/>')
for i, a in enumerate(cand):
    for b in cand[i + 1:]:
        if a["language"] == b["language"]:
            ed.append(f'<line x1="{pos[a["name"]][0]:.0f}" y1="{pos[a["name"]][1]:.0f}" x2="{pos[b["name"]][0]:.0f}" y2="{pos[b["name"]][1]:.0f}" stroke="{LANGCOL.get(a["language"], "#888")}" stroke-width="2.2" opacity="0.8"/>')
for r in cand:
    x1, y1, rr = pos[r["name"]]; c = LANGCOL.get(r["language"], "#888")
    nd.append(f'<circle cx="{x1:.0f}" cy="{y1:.0f}" r="{rr+6:.0f}" fill="{c}" opacity="0.18"/><circle cx="{x1:.0f}" cy="{y1:.0f}" r="{rr:.0f}" fill="{c}"/><text x="{x1:.0f}" y="{y1+5:.0f}" text-anchor="middle" {SANS} font-size="{max(12,rr*0.55):.0f}" font-weight="800" fill="#070b1e">{ABBR.get(r["language"], r["language"][:2])}</text><text x="{x1:.0f}" y="{y1+rr+20:.0f}" text-anchor="middle" {SANS} font-size="15" font-weight="700" fill="#f4f1ff">{esc(r["name"])}</text><text x="{x1:.0f}" y="{y1+rr+38:.0f}" text-anchor="middle" {SANS} font-size="12" fill="#a9b4ff">★ {r["stargazers_count"]}</text>')
w("map.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><clipPath id="av"><circle cx="{CX}" cy="{CY}" r="40"/></clipPath></defs><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="28" fill="#070b1e" {BORDER} stroke-width="2"/><text x="40" y="46" {MONO} font-size="13" letter-spacing="3" fill="{MINT}">PROJECT MAP</text><text x="40" y="84" {SANS} font-size="32" font-weight="800" fill="#f4f1ff">Everything I build, and how it connects</text><text x="40" y="110" {SANS} font-size="15" fill="#a9b4ff">Size is stars. Lines join projects that share a language. Original repos only, no forks.</text>{"".join(ed)}<circle cx="{CX}" cy="{CY}" r="44" fill="#0d1030" stroke="{TEAL}" stroke-width="2"/><image href="data:image/jpeg;base64,{av}" x="{CX-40}" y="{CY-40}" width="80" height="80" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>{"".join(nd)}</svg>')
langs = {}
for r in cand: langs[r["language"]] = langs.get(r["language"], 0) + 1
x, lg = 30, []
for k, v in sorted(langs.items(), key=lambda kv: -kv[1]):
    lg.append(f'<circle cx="{x+8}" cy="23" r="8" fill="{LANGCOL.get(k,"#888")}"/><text x="{x+24}" y="28" {MONO} font-size="14" fill="#f4f1ff">{k} · {v}</text>'); x += 60 + 10 * len(k)
w("legend.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="46" viewBox="0 0 1000 46"><rect x="1" y="1" width="998" height="44" rx="14" fill="#070b1e" {BORDER} stroke-width="1.5"/>{"".join(lg)}</svg>')

def badge(fn, text, col):
    wd = 28 + 11 * len(text)
    w(fn, f'<svg xmlns="http://www.w3.org/2000/svg" width="{wd}" height="40" viewBox="0 0 {wd} 40"><rect width="{wd}" height="40" rx="4" fill="{col}"/><text x="{wd/2}" y="25" text-anchor="middle" {SANS} font-size="13" font-weight="800" letter-spacing="2" fill="#070b1e">{text}</text></svg>')
badge("badge-portfolio.svg", "PORTFOLIO", VIO); badge("badge-ieee.svg", "IEEE BUC", PERI); badge("badge-followers.svg", f"{user['followers']} FOLLOWERS", CYAN)
ICONS = json.load(open(os.path.join(ROOT, "scripts", "icons.json")))  # simple-icons paths (CC0), 24x24
ar = [("Python", PERI), ("Go", ICE), ("C++", CYAN), ("TypeScript", VIO), ("JavaScript", "#8fd0ff"), ("Java", PEARL), ("C", VIO), ("Linux", ICE), ("Git", PERI), ("MATLAB", CYAN)]
w("arsenal.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="{len(ar)*64-6}" height="58" viewBox="-1 -1 {len(ar)*64-6} 58">' + "".join(f'<g transform="translate({i*64},0)"><title>{t}</title><rect width="56" height="56" rx="14" fill="#0d1030" stroke="{c}" stroke-opacity="0.45" stroke-width="1.5"/><g transform="translate(12,12) scale(1.33)"><path d="{ICONS[t]}" fill="{c}"/></g></g>' for i, (t, c) in enumerate(ar)) + '</svg>')

# ---------- README ----------
star_link = lambda r: f'<a href="{r["html_url"]}"><img src="assets/card-{r["name"].lower()}.svg" width="49%" alt="{esc(r["name"])}"/></a>'
cards = "\n".join(f'<p align="center">{star_link(a)} {star_link(b) if b else ""}</p>' for a, b in zip(feat[::2], (feat[1::2] + [None])))
rd = f'''<div align="center">
<img src="assets/banner.svg" alt="{CFG['display_name']}" width="100%"/>

### Always coding · learning · shipping 🚀

<p align="center"><a href="{CFG['portfolio']}"><img src="assets/badge-portfolio.svg" alt="Portfolio"/></a> <a href="{CFG['ieee']}"><img src="assets/badge-ieee.svg" alt="IEEE BUC"/></a> <img src="assets/badge-followers.svg" alt="Followers"/></p>
</div>

## ⚡ whoami

```text
const mahdy0000: Developer = {{
  name:      "Ahmed Mahdy",
  role:      "Mechatronics student, IEEE BUC Tech Vice Chair",
  location:  "Badr University, Cairo",
  currently: "building AI agents, OS kernels and robots",
  stack:     ["C++", "CUDA", "C", "Python", "Go", "TypeScript", "JavaScript", "Java"],
  mantra:    "Build it from scratch, then make it work.",
}};
```

<img src="assets/divider.svg" width="100%" alt=""/>

## ⚔️ Tech Arsenal

<p align="center"><img src="assets/arsenal.svg" alt="Tech stack: Python, Go, C++, TypeScript, JavaScript, Java, C, Linux, Git, MATLAB"/></p>
<p align="center"><b>🧠 AI / ML · 🔧 Embedded · ⚙️ Systems</b></p>
<p align="center"><img src="assets/chips.svg" alt="Languages"/></p>

## 🚀 Featured Projects

{cards}

<img src="assets/divider.svg" width="100%" alt=""/>

## 🗺️ Project Map

<img src="assets/map.svg" width="100%" alt="Project map"/>
<img src="assets/legend.svg" width="100%" alt="Languages on the map"/>

## 📊 GitHub Stats

<img src="assets/stats.svg" width="100%" alt="Profile signal"/>
<img src="assets/activity.svg" width="100%" alt="Contribution activity"/>

## 🏆 Beyond the Code

- 🥇 **AFRICA RESQ**: 1st place, AI for All Regional Hackathon (African Union Commission, Sept 2026). I was hardware lead.
- 🧠 **Profile signal:** {total} contributions in the last year
- 🚀 **Builder energy:** {user['public_repos']} public repositories, {len(own)} of them original
- 🎓 **Certificates:** MathWorks MATLAB, SOLIDWORKS, ICDL (instructor), Anthropic (Skilljar)

<img src="assets/divider.svg" width="100%" alt=""/>

<div align="center">

## 🤝 Let's Build Something Meaningful

Collaborations welcome when they are meaningful.

<sub>Numbers on this page refresh daily from public GitHub data.</sub>

</div>
'''
open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write(rd)
print("ok", {"stars": stars, "total": total, "repos": user["public_repos"], "own": len(own), "followers": user["followers"], "map": [r["name"] for r in cand], "feat": [r["name"] for r in feat], "weeks": len(ks)})
