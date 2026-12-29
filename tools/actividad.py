"""Dibuja assets/*/*/actividad.svg con las contribuciones públicas del último año.

Lo ejecuta .github/workflows/actividad.yml a diario. Solo usa la librería estándar.
Si GitHub no responde o cambia su HTML, falla sin tocar los SVG existentes.
"""
import json, re, sys, urllib.request
from datetime import date
from pathlib import Path

USER = "Gerson896"
ROOT = Path(__file__).resolve().parent.parent
G = json.loads((ROOT / "tools/glyphs.json").read_text(encoding="utf-8"))
MESES = "ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC".split()

def T(x, y, s, size, op=1, end=False):
    k, adv = size / 100, G["adv"] * size / 100 + size * .06
    if end: x -= adv * len(s) - size * .06
    return f'<g opacity="{op}">' + "".join(f'<path transform="translate({x+i*adv:.1f} {y:g}) scale({k:g})" d="{G["d"][c]}"/>' for i, c in enumerate(s) if c != " ") + "</g>"

def fetch():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    days = {}
    for td in re.findall(r"<td[^>]*data-date[^>]*>", page):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', td))
        days[a["id"]] = [date.fromisoformat(a["data-date"]), int(a["data-level"]), 0]
    for i, n in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*([\d,]+) contribution', page):
        if i in days: days[i][2] = int(n.replace(",", ""))
    if len(days) < 300:
        sys.exit(f"Respuesta inesperada de GitHub: {len(days)} días")
    return sorted(days.values())

def draw(days, dark, mob):
    ink, paper = ("#fff", "#000") if dark else ("#000", "#fff")
    W, p = (400, 12) if mob else (1000, 28)
    bar, r, fs = (30, 3.5, 11.5) if mob else (42, 5, 16)
    weeks = 27 if mob else 53
    first = days[0][0]
    col = lambda d: ((d - first).days + (first.weekday() + 1) % 7) // 7
    off = max(0, col(days[-1][0]) + 1 - weeks)
    in_ = 14 if mob else 28
    cell = (W - 2 * p - 2 * in_) / weeks
    y0, top = 8, 8 + bar + (52 if mob else 76)
    total = sum(d[2] for d in days)
    o = "".join(f'<circle cx="{p+bar*.5+i*r*3:g}" cy="{y0+bar/2:g}" r="{r}" fill="none" stroke="{ink}" stroke-width="1.3" opacity=".7"/>' for i in range(3))
    o += T(p + bar * .5 + r * 9, y0 + bar * .64, "actividad.log", fs, .9)
    o += f'<rect x="{p}" y="{y0+bar-1.5}" width="{W-2*p}" height="{5 if mob else 7}" opacity=".9"/>'
    o += T(p + in_, y0 + bar + (28 if mob else 42), f"{total} CONTRIBUCIONES EN UN AÑO", fs)
    seen, lastx = None, -99
    for d, lvl, n in days:
        c = col(d) - off
        if c < 0: continue
        x, y = p + in_ + (c + .5) * cell, top + ((d.weekday() + 1) % 7 + .5) * cell
        rad = cell * (.09, .24, .33, .42, .5)[lvl]
        # una ola recorre toda la cuadrícula; los días con actividad laten más fuerte
        anim = f' class="{"p" if lvl else "q"}" style="transform-origin:{x:.1f}px {y:.1f}px;animation-delay:{c*.06+d.weekday()*.04:.2f}s"'
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.2f}"{anim}/>'
        if d.month != seen and d.day <= 7:
            seen = d.month
            if x - lastx > fs * 2.4 and x + fs * 2 < W - p:
                o += T(x - cell / 2, top + cell * 7 + fs * 1.5, MESES[d.month - 1], fs * .82, .7); lastx = x
    h = top + cell * 7 + fs * 2.6 - y0
    o += f'<rect x="{p+.75}" y="{y0+.75}" width="{W-2*p-1.5}" height="{h-1.5:.1f}" fill="none" stroke="{ink}" stroke-width="1.5"/>'
    H = y0 + h + 8
    css = "@keyframes p{0%,24%,100%{transform:none}12%{transform:scale(1.7)}}.p{animation:p 4s ease-in-out infinite}@keyframes q{0%,24%,100%{transform:none;opacity:.55}12%{transform:scale(3.6);opacity:1}}.q{opacity:.55;animation:q 4s ease-in-out infinite}@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.1f}" width="{W}" height="{H:.1f}" fill="{ink}"><style>{css}</style><rect width="{W}" height="{H:.1f}" fill="{paper}"/>{o}</svg>'

days = fetch()
for t in ("dark", "light"):
    for s in ("desktop", "mobile"):
        f = ROOT / "assets" / t / s / "actividad.svg"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(draw(days, t == "dark", s == "mobile"), encoding="utf-8")
print(sum(d[2] for d in days), "contribuciones")
