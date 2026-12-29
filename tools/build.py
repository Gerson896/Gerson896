"""Genera los SVG del README y el propio README.md.

    pip install pillow fonttools
    python tools/build.py [ruta/al/PORTAFOLIO/public]

Cada bloque sale en 4 variantes: oscuro/claro x escritorio/móvil.
Para cambiar textos, proyectos o certificados edita las listas de "CONTENIDO".
"""
import base64, html, io, json, math, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageOps
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent.parent / "PORTAFOLIO" / "public"
OUT = ROOT / "assets"

# ───────────────────────── CONTENIDO ─────────────────────────
PORTFOLIO = "https://gerson-chamorro-portfolio.web.app/"
LINKEDIN = "https://www.linkedin.com/in/gerson-ricardo-chamorro-coral-b68586308/"
MAIL = "mailto:gersonchamoro@gmail.com"
CV = "HOJA%20DE%20VIDA%20GERSON%20CHAMORRO.pdf"

NAV = [("PORTAFOLIO", PORTFOLIO), ("CV", CV), ("LINKEDIN", LINKEDIN), ("CORREO", MAIL)]

BIO = [
    "Soy Gerson Chamorro, ingeniero de software enfocado en crear soluciones "
    "digitales que combinan orden, rendimiento y una presentación visual cuidada.",
    "Trabajo en frontend, backend y lógica de negocio para construir productos "
    "robustos, mantenibles y agradables de usar.",
]

WORKS = [
    dict(id="erp-casino", title="ERP CASINO", kind="WEB APP / 2025", img="erp-casino.png",
         desc="Gestión financiera, inventario y seguridad para un casino virtual. Proyecto en equipo.",
         tech="JAVASCRIPT + FIREBASE", cta="VER REPO", link="https://github.com/ZkSSJ/Brazino777"),
    dict(id="tablero-umb", title="TABLERO UMB", kind="DASHBOARD / 2025", img="tablero-umb.png",
         desc="Panel académico con seguimiento de tareas, calendario y progreso.",
         tech="DEMO EN VIVO", cta="ABRIR DEMO", link="https://tablero-umb.web.app/"),
    dict(id="planer", title="PLANER", kind="WEB APP / 2026", img="organizador-tareas.jpg",
         desc="Organizador de tareas y planificación diaria.",
         tech="PRODUCTIVIDAD + FIRESTORE", cta="VER EN PORTAFOLIO", link=PORTFOLIO + "#work"),
]
MINI = [
    dict(id="tareas-umb", title="TAREAS UMB", desc="Lista de tareas en React conectada a una API REST propia.",
         tech="REACT + PHP + POSTGRESQL + DOCKER", link="https://github.com/Gerson896/umb-frontend-react"),
    dict(id="pwa-offline", title="PWA OFFLINE", desc="App web con service worker, caché y página sin conexión.",
         tech="JAVASCRIPT + SERVICE WORKER", link="https://github.com/Gerson896/Gerson896-pwa-sw-GMMM"),
]

STACK = [
    ("LENGUAJES", ["JavaScript", "TypeScript", "Python"]),
    ("FRAMEWORKS", ["React", "Next.js", "Node.js", "Django", "FastAPI"]),
    ("DATOS", ["MySQL", "PostgreSQL", "MongoDB", "Firebase"]),
    ("HERRAMIENTAS", ["Git", "Docker", "Google Cloud"]),
]

_C = "https://www.credly.com/earner/earned/badge/"
CERTS = [
    ("Google Cloud Computing Foundations Certificate", "GOOGLE CLOUD", "2025", _C + "0adf7f23-bab6-454c-8535-7b48d70625b7"),
    ("Build a Secure Google Cloud Network", "GOOGLE CLOUD", "2025", _C + "7b544642-7508-44df-841a-9d7c1581bf2e"),
    ("Implement Load Balancing on Compute Engine", "GOOGLE CLOUD", "2025", _C + "198ad256-21cb-4fb9-b4c6-84a25fa229c9"),
    ("Prepare Data for ML APIs on Google Cloud", "GOOGLE CLOUD", "2025", _C + "0e35fc62-b604-4c62-88d0-b9e9b6eaa093"),
    ("Set Up an App Dev Environment on Google Cloud", "GOOGLE CLOUD", "2025", _C + "8b09f7bb-16f4-4cd6-9ce3-7fcbfa179898"),
    ("CCNA: Switching, Routing, and Wireless Essentials", "CISCO", "2025", _C + "e6db01c9-978f-41a0-a7bc-6c9442c2e6e9"),
    ("CCNA: Introduction to Networks", "CISCO", "2024", _C + "44c78404-1747-48ad-923b-eeb728219840"),
    ("Six Sigma Yellow Belt (SSYB)", "6SIGMASTUDY", "2025", "https://www.6sigmastudy.com/certification/verify?type=SSYB&number=1128509"),
    ("Scrum Fundamentals Certified (SFC)", "SCRUMSTUDY", "2024", "https://www.scrumstudy.com/certification/verify?type=SFC&number=1048873"),
]

# ───────────────────────── TEXTO → TRAZOS ─────────────────────────
# GitHub no carga fuentes dentro de un SVG, así que cada letra va dibujada.
class Font:
    def __init__(self, name):
        self.f = TTFont(SRC / "assets" / "fonts" / name)
        self.gs, self.cmap = self.f.getGlyphSet(), self.f.getBestCmap()
        self.upm, self.hmtx = self.f["head"].unitsPerEm, self.f["hmtx"]

    def width(self, s, size, ls=0):
        return sum(self.hmtx[self.cmap[ord(c)]][0] * size / self.upm + ls for c in s) - ls

    def path(self, s, x, y, size, ls=0):
        k, pen = size / self.upm, SVGPathPen(self.gs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in s:
            g = self.cmap[ord(c)]
            self.gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.hmtx[g][0] * k + ls
        return pen.getCommands()

VCR, HELV = Font("VCR.ttf"), Font("Helvetica.ttf")

def T(x, y, s, size, font=HELV, anchor="start", op=1, ls=None, extra=""):
    ls = (size * .06 if font is VCR else 0) if ls is None else ls
    w = font.width(s, size, ls)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    o = f' opacity="{op}"' if op < 1 else ""
    return f'<path{o}{extra} d="{font.path(s, x, y, size, ls)}"/>'

def wrap(s, size, maxw, font=HELV):
    lines, cur = [], ""
    for w in s.split():
        t = f"{cur} {w}".strip()
        if cur and font.width(t, size) > maxw:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur]

def para(x, y, s, size, maxw, lh=1.5, op=.8):
    ls = wrap(s, size, maxw)
    return "".join(T(x, y + i * size * lh, l, size, op=op) for i, l in enumerate(ls)), y + len(ls) * size * lh

# ───────────────────────── IMÁGENES ─────────────────────────
def uri(alpha, dark):
    """Tinta plana (blanca u oscura) con la imagen en el canal alfa."""
    a = alpha.point(lambda v: round(v / 255 * 7) * 255 // 7)
    p = Image.frombytes("P", a.size, a.point(lambda v: v * 7 // 255).tobytes())
    p.putpalette((255, 255, 255) * 8 if dark else (0, 0, 0) * 8)
    b = io.BytesIO()
    p.save(b, "PNG", optimize=True, bits=4, transparency=bytes(i * 255 // 7 for i in range(8)))
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

def cutout(name, w):
    """Recorte del portafolio: arte negro sobre blanco → máscara de tinta."""
    im = Image.open(SRC / "assets/el" / name).convert("LA")
    l, a = im.split()
    m = ImageChops.multiply(ImageOps.invert(l), a)
    return m.resize((w, round(w * im.height / im.width)), Image.LANCZOS)

def disc(name, w):
    """CD: conserva los grises (en claro se imprime el negativo)."""
    l, a = Image.open(SRC / "assets/el" / name).convert("LA").split()
    s = (w, round(w * l.height / l.width))
    return l.resize(s, Image.LANCZOS), a.resize(s, Image.LANCZOS)

def halftone(im, w, h, dark, cell=7, gamma=1.0):
    """Trama de puntos a 45°, como las estrellas del portafolio."""
    im = ImageOps.autocontrast(ImageOps.fit(im.convert("L"), (w, h), Image.LANCZOS), cutoff=1)
    im = im.point(lambda v: round(255 * (v / 255) ** gamma))
    if not dark:
        im = ImageOps.invert(im)
    S = 3
    out, small = Image.new("L", (w * S, h * S)), im.resize((w // 2, h // 2), Image.BOX)
    d, step = ImageDraw.Draw(out), cell / math.sqrt(2)
    for j in range(int(h / step) + 2):
        for i in range(int(w / cell) + 2):
            x, y = i * cell + (j % 2) * cell / 2, j * step
            v = small.getpixel((min(int(x / 2), w // 2 - 1), min(int(y / 2), h // 2 - 1))) / 255
            r = cell * (.475 * math.sqrt(v) + .15 * max(0, v - .75) / .25)
            if r > .5:
                d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255)
    return out.resize((w, h), Image.LANCZOS)

# ───────────────────────── PIEZAS ─────────────────────────
class Ctx:
    def __init__(self, dark, mobile):
        self.dark, self.m = dark, mobile
        self.W = 400 if mobile else 1000
        self.pad = 12 if mobile else 28
        self.ink, self.paper = ("#fff", "#000") if dark else ("#000", "#fff")

    def svg(self, h, body, css="", w=None):
        w = w or self.W
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:g}" width="{w}" height="{h:g}" fill="{self.ink}">'
                f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
                f'<rect width="{w}" height="{h:g}" fill="{self.paper}"/>{body}</svg>')

    def img(self, u, x, y, w, h, extra=""):
        return f'<image href="{u}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{extra}/>'

    def frame(self, x, y, w, h):
        return f'<rect x="{x+.75:g}" y="{y+.75:g}" width="{w-1.5:g}" height="{h-1.5:g}" fill="none" stroke="{self.ink}" stroke-width="1.5"/>'

    def bar(self, x, y, w, label):
        """Barra de título de las ventanas .win"""
        h = 30 if self.m else 42
        r = 3.5 if self.m else 5
        dots = "".join(f'<circle cx="{x+h*.5+i*r*3:g}" cy="{y+h/2:g}" r="{r}" fill="none" stroke="{self.ink}" stroke-width="1.3" opacity=".7"/>' for i in range(3))
        return (dots + T(x + h * .5 + r * 9, y + h * .64, label, 11.5 if self.m else 16, VCR, op=.9)
                + f'<rect x="{x:g}" y="{y+h-1.5:g}" width="{w:g}" height="{5 if self.m else 7}" opacity=".9"/>', h + 5)

    def win(self, x, y, w, h, label):
        b, bh = self.bar(x, y, w, label)
        return self.frame(x, y, w, h) + b, y + bh

    def arrow(self, x, y, s, extra=""):
        """↗ en píxeles (VCR no lo trae); (x, y) es la esquina inferior izquierda."""
        u = s / 7
        px = [(0, 6), (1, 5), (2, 4), (3, 3), (4, 2), (5, 1)] + [(c, 0) for c in range(2, 7)] + [(6, r) for r in range(1, 5)]
        d = "".join(f"M{x+c*u:.1f} {y-s+r*u:.1f}h{u+.1:.1f}v{u+.1:.1f}h-{u+.1:.1f}z" for c, r in px)
        return f'<path d="{d}"{extra}/>'

    def cta(self, x, y, label, size):
        w = VCR.width(label, size, size * .06) + size * 3.2
        h = size * 2.3
        return self.frame(x, y, w, h) + T(x + size, y + h * .65, label, size, VCR) + self.arrow(x + w - size * 1.6, y + h * .65, size * .72)

SPIN = "@keyframes s{to{transform:rotate(360deg)}}"
SWAY = "@keyframes a{from{transform:rotate(-7deg)}to{transform:rotate(7deg)}}"

def spin(x, y, secs, rev=False):
    return f' style="transform-origin:{x:g}px {y:g}px;animation:s {secs}s linear infinite{" reverse" if rev else ""}"'

def sway(x, y, secs, rev=False):
    return f' style="transform-origin:{x:g}px {y:g}px;animation:a {secs}s ease-in-out infinite {"alternate-reverse" if rev else "alternate"}"'

def hero(c):
    W, H = c.W, 400 if c.m else 520
    cx, cy = W / 2, H * .47
    fs = 34 if c.m else 48
    A, B = cutout("star-a.png", 300 if c.m else 460), cutout("star-b.png", 460 if c.m else 720)
    aw, bw = (170, 330) if c.m else (300, 600)
    ah, bh = aw * A.height / A.width, bw * B.height / B.width
    ax, ay = W - aw + (22 if c.m else 26), -ah * (.34 if c.m else .42)
    bx, by = -bw * (.26 if c.m else .2), H - bh * (.60 if c.m else .66)
    o = c.img(uri(A, c.dark), ax, ay, aw, ah, sway(ax + aw * .7, ay + ah * .45, 14))
    o += c.img(uri(B, c.dark), bx, by, bw, bh, sway(bx + bw * .4, by + bh * .6, 17, True))
    # portátil
    lw = 92 if c.m else 124
    lh = lw * .62
    lx, ly = cx - lw / 2, cy - lh * (1.75 if c.m else .62)
    t = lw * .035
    lap = (f'<rect x="{lx+lw*.1:g}" y="{ly:g}" width="{lw*.8:g}" height="{lh*.86:g}" rx="4" fill="{c.paper}" stroke="{c.ink}" stroke-width="{t:g}"/>'
           f'<path d="M{lx:g} {ly+lh*.88:g}h{lw:g}l-{lw*.05:g} {lh*.11:g}h-{lw*.9:g}z"/>')
    code = "</>"
    cs = lw * .2
    cw = VCR.width(code, cs, 1)
    tx = cx - cw / 2 - cs * .2
    adv = (cw + 1) / 3
    for i, ch in enumerate(code):
        lap += T(tx + i * adv, ly + lh * .54, ch, cs, VCR, ls=0, extra=f' class="k k{i}"')
    lap += f'<rect class="cur" x="{tx+cw+cs*.12:g}" y="{ly+lh*.54-cs*.72:g}" width="{cs*.42:g}" height="{cs*.8:g}"/>'
    o += lap
    # nombre: dos franjas que se desfasan un instante, como cinta VHS
    gap = lw / 2 + 26
    if c.m:
        name = T(cx, cy + 22, "GERSON", fs, VCR, "middle") + T(cx, cy + 60, "CHAMORRO", fs, VCR, "middle")
        y0, y1, ym = cy - 10, cy + 70, cy + 34
        ty = cy + 90
    else:
        name = T(cx - gap, cy + fs * .36, "GERSON", fs, VCR, "end") + T(cx + gap, cy + fs * .36, "CHAMORRO", fs, VCR)
        y0, y1, ym = cy - fs * .6, cy + fs * .6, cy
        ty = cy + 88
    o += (f'<clipPath id="u"><rect y="{y0:g}" width="{W}" height="{ym-y0:g}"/></clipPath><clipPath id="d"><rect y="{ym:g}" width="{W}" height="{y1-ym:g}"/></clipPath>'
          f'<g class="g1"><g clip-path="url(#u)">{name}</g></g><g class="g2"><g clip-path="url(#d)">{name}</g></g>')
    tag = "INGENIERO DE SOFTWARE / FULL STACK"
    ts = 12.5 if c.m else 18
    tw = VCR.width(tag, ts, ts * .06)
    o += f'<rect x="{cx-tw/2-10:g}" y="{ty-ts*1.15:g}" width="{tw+20:g}" height="{ts*1.7:g}" fill="{c.paper}"/>' + T(cx, ty, tag, ts, VCR, "middle", op=.75)
    o += f'<rect y="{H-1.5}" width="{W}" height="1.5"/>'
    css = SWAY + ("@keyframes b{50%{opacity:0}}.cur{animation:b 1.1s steps(1) infinite}"
        "@keyframes k0{0%,6%{opacity:0}7%,100%{opacity:1}}@keyframes k1{0%,11%{opacity:0}12%,100%{opacity:1}}@keyframes k2{0%,16%{opacity:0}17%,100%{opacity:1}}"
        ".k{animation-duration:7s;animation-iteration-count:infinite;animation-timing-function:steps(1)}.k0{animation-name:k0}.k1{animation-name:k1}.k2{animation-name:k2}"
        "@keyframes g{0%,92%,100%{transform:none}93%{transform:translateX(9px)}95%{transform:translateX(-6px)}97%{transform:translateX(3px)}}"
        ".g1{animation:g 6s steps(1) infinite}.g2{animation:g 6s steps(1) infinite reverse}")
    return c.svg(H, o, css)

def nav(c, i):
    label = NAV[i][0]
    w, h = (100, 52) if c.m else (250, 84)
    fs = 10.5 if c.m else 17
    g = 5 if c.m else 9
    l = c.pad - g if i == 0 else 0
    r = c.pad - g if i == len(NAV) - 1 else 0
    x, bw = l + g, w - l - r - 2 * g
    y, bh = h * .14, h * .66
    tw = VCR.width(label, fs, fs * .04)
    total = tw + (0 if c.m else fs * 1.3)
    tx = x + bw / 2 - total / 2
    o = c.frame(x, y, bw, bh) + f'<rect x="{x:g}" y="{y+bh-(3 if c.m else 5):g}" width="{bw:g}" height="{3 if c.m else 5}"/>'
    o += T(tx, y + bh * .6, label, fs, VCR, ls=fs * .04)
    if not c.m:
        o += c.arrow(tx + tw + fs * .6, y + bh * .6, fs * .7)
    return c.svg(h, o, w=w)

def about(c):
    p, W = c.pad, c.W
    photo = Image.open(SRC / "assets/el/profile.jpg")
    if c.m:
        fs, ww = 14.5, W - 2 * p
        ph = 330
        b, y = c.win(p, 14, ww, ph, "propiedades.sys")
        iw, ih = ww - 3, ph - (y - 14) - 4
        ht = halftone(photo.crop((60, 100, 900, 800)), round(iw * 2), round(ih * 2), c.dark, 6, 1.15 if c.dark else .75)
        o = b + c.img(uri(ht, c.dark), p + 1.5, y + 2, iw, ih)
        y2 = 14 + ph + 12
        body, yy = "", y2 + 66
        for s in BIO:
            t, yy = para(p + 16, yy, s, fs, ww - 32, 1.5, .88); body += t; yy += 10
        h2 = yy - y2 + 2
        b, _ = c.win(p, y2, ww, h2, "biografia.txt")
        return c.svg(y2 + h2 + 14, o + b + body)
    H, y0, h = 470, 24, 422
    lw = 540
    b1, y = c.win(p, y0, lw, h, "biografia.txt")
    o, yy = b1, y + 56
    o += T(p + 28, yy, "Sobre mí", 38, VCR); yy += 48
    for s in BIO:
        t, yy = para(p + 28, yy, s, 21, lw - 56, 1.45, .88); o += t; yy += 14
    x2 = p + lw + 20
    w2 = W - p - x2
    b2, y = c.win(x2, y0, w2, h, "propiedades.sys")
    iw, ih = w2 - 3, y0 + h - y - 4
    ht = halftone(photo.crop((230, 110, 900, 800)), round(iw * 1.8), round(ih * 1.8), c.dark, 6, 1.15 if c.dark else .75)
    return c.svg(H, o + b2 + c.img(uri(ht, c.dark), x2 + 1.5, y + 2.5, iw, ih))

def ticker(c):
    H, fs = (44, 13) if c.m else (64, 19)
    items = ["FRONTEND", "BACKEND", "APIS", "BASES DE DATOS", "CLOUD", "INTERFACES", "REDES"]
    x, o = 0, ""
    for it in items:
        o += T(x, H * .62, it, fs, VCR); x += VCR.width(it, fs, fs * .06) + fs
        o += f'<path d="M{x+fs*.35:g} {H*.5-fs*.35:g}l{fs*.35:g} {fs*.35:g}l-{fs*.35:g} {fs*.35:g}l-{fs*.35:g}-{fs*.35:g}z"/>'; x += fs * 1.7
    n = math.ceil(c.W / x) + 1
    body = f'<g class="t">' + "".join(f'<g transform="translate({i*x:g} 0)">{o}</g>' for i in range(n)) + "</g>"
    body += f'<rect y="4" width="{c.W}" height="1.5"/><rect y="{H-5.5}" width="{c.W}" height="1.5"/>'
    return c.svg(H, body, f"@keyframes t{{to{{transform:translateX(-{x:.1f}px)}}}}.t{{animation:t {x/45:.0f}s linear infinite}}")

def title(c, text, art, sub):
    """Cabecera de sección: título VCR sobre un recorte que gira."""
    W, H = c.W, 190 if c.m else 330
    cx, cy = W / 2, H / 2
    fs = 32 if c.m else 60
    if art == "flower":
        im = cutout("flower.png", 420 if c.m else 760)
        w = 185 if c.m else 325
        h = w * im.height / im.width
        o = c.img(uri(im, c.dark), cx - w / 2, cy - h / 2, w, h, spin(cx, cy, 120))
    else:
        o = ""
        w = 140 if c.m else 290
        for n, x, y, rev in (("cd-a.png", W * .09, H * .5, False), ("cd-b.png", W * .91, H * .5, True)):
            l, a = disc(n, 300 if c.m else 480)
            if not c.dark: l = ImageOps.invert(l)
            m = ImageChops.multiply(l, a)
            h = w * m.height / m.width
            o += c.img(uri(m, c.dark), x - w / 2, y - h / 2, w, h, sway(x, y, 16, rev))
    tw = VCR.width(text, fs, fs * .06)
    o += f'<rect x="{cx-tw/2-fs*.4:g}" y="{cy-fs*.62:g}" width="{tw+fs*.8:g}" height="{fs*1.24:g}" fill="{c.paper}"/>'
    o += T(cx, cy + fs * .34, text, fs, VCR, "middle")
    ss = 11.5 if c.m else 17
    sw = VCR.width(sub, ss, ss * .06)
    sy = cy + fs * 1.06
    o += f'<rect x="{cx-sw/2-8:g}" y="{sy-ss*1.1:g}" width="{sw+16:g}" height="{ss*1.6:g}" fill="{c.paper}"/>' + T(cx, sy, sub, ss, VCR, "middle", op=.8)
    return c.svg(H, o, SPIN + SWAY)

def work(c, i):
    d, p, W = WORKS[i], c.pad, c.W
    src = Image.open(SRC / "assets/works" / d["img"]).convert("RGB")
    cell, gam = 6, 1
    if d["id"] == "erp-casino":
        gam = .6
    if d["id"] == "tablero-umb":
        ImageDraw.Draw(src).rectangle([4, 90, 190, 108], fill=src.getpixel((100, 82)))  # tapa el correo de la captura
        cell = 4
        if c.dark:
            src = ImageOps.invert(src)
    if d["id"] == "planer":                      # encuadra logo y nombre completos
        half = 215 * (373 / 190 if c.m else 470 / 301)
        src = src.crop((round(512 - half), 65, round(512 + half), 495))
    label = d["id"] + ".exe"
    scan = "@keyframes v{from{transform:translateY(0)}to{transform:translateY(%gpx)}}.v{animation:v 5s linear infinite}"
    if c.m:
        ww, ih = W - 2 * p, 190
        _, y = c.win(p, 8, ww, 100, label)
        iw = ww - 3
        ht = halftone(src, round(iw * 2), ih * 2, c.dark, cell, gam)
        o = c.img(uri(ht, c.dark), p + 1.5, y + 2, iw, ih) + f'<rect class="v" x="{p+1.5}" y="{y+2:g}" width="{iw}" height="3" fill="{c.paper}"/>'
        yy = y + ih + 28
        o += f'<rect x="{p}" y="{y+ih+2:g}" width="{ww}" height="1.5"/>'
        o += T(p + 16, yy, d["kind"], 11.5, VCR, op=.7); yy += 30
        o += T(p + 16, yy, d["title"], 25, VCR); yy += 26
        t, yy = para(p + 16, yy, d["desc"], 14.5, ww - 32, 1.45, .88); o += t
        o += T(p + 16, yy + 4, d["tech"], 11.5, VCR, op=.7); yy += 20
        o += c.cta(p + 16, yy, d["cta"], 12.5); yy += 46
        b, _ = c.win(p, 8, ww, yy - 8, label)
        return c.svg(yy + 8, b + o, scan % (ih - 3))
    H, h, y0 = 372, 352, 10
    ww = W - 2 * p
    b, y = c.win(p, y0, ww, h, label)
    iw, ih = 470, y0 + h - y - 4
    flip = i % 2
    ix = W - p - iw - 1.5 if flip else p + 1.5
    tx = p + 30 if flip else p + iw + 34
    ht = halftone(src, round(iw * 1.8), round(ih * 1.8), c.dark, cell, gam)
    o = b + c.img(uri(ht, c.dark), ix, y + 2.5, iw, ih)
    o += f'<rect class="v" x="{ix:g}" y="{y+2.5:g}" width="{iw}" height="4" fill="{c.paper}"/>'
    o += f'<rect x="{ix-1.5 if flip else ix+iw:g}" y="{y:g}" width="1.5" height="{y0+h-y:g}"/>'
    yy = y + 46
    o += T(tx, yy, d["kind"], 16, VCR, op=.7); yy += 48
    o += T(tx, yy, d["title"], 40, VCR); yy += 40
    t, yy = para(tx, yy, d["desc"], 21, ww - iw - 66, 1.42, .88); o += t
    o += T(tx, yy + 8, d["tech"], 16, VCR, op=.7)
    o += c.cta(tx, y0 + h - 66, d["cta"], 17)
    return c.svg(H, o, scan % (ih - 4))

def mini(c, i):
    d, p, W = MINI[i], c.pad, c.W
    ww = W - 2 * p
    if c.m:
        o = T(p + 16, 42, d["title"], 19, VCR) + c.arrow(W - p - 30, 42, 13)
        t, yy = para(p + 16, 66, d["desc"], 14.5, ww - 32, 1.45, .88)
        o += t + T(p + 16, yy + 4, d["tech"], 11, VCR, op=.7)
        return c.svg(yy + 28, c.frame(p, 8, ww, yy + 12) + o)
    o = c.frame(p, 8, ww, 112) + T(p + 28, 56, d["title"], 28, VCR) + c.arrow(W - p - 48, 54, 20)
    o += T(p + 28, 94, d["desc"], 20, op=.88) + T(W - p - 28, 94, d["tech"], 14, VCR, "end", op=.7)
    return c.svg(128, o)

def stack(c):
    p, W = c.pad, c.W
    ww, y0 = W - 2 * p, 16
    fs, ls = (14, 11.5) if c.m else (21, 16)
    ch = fs * 2
    o, yy = "", y0 + (52 if c.m else 74)
    for n, (lab, items) in enumerate(STACK):
        if n:
            o += f'<rect x="{p}" y="{yy:g}" width="{ww}" height="1" opacity=".4"/>'; yy += 14 if c.m else 20
        if c.m:
            o += T(p + 16, yy + 10, lab, ls, VCR, op=.7); yy += 20; x0 = p + 16
        else:
            o += T(p + 28, yy + ch * .64, lab, ls, VCR, op=.7); x0 = p + 230
        x = x0
        for it in items:
            w = HELV.width(it, fs) + fs * 1.4
            if x + w > W - p - 14:
                x = x0; yy += ch + 8
            o += c.frame(x, yy, w, ch) + T(x + fs * .7, yy + ch * .67, it, fs); x += w + (8 if c.m else 12)
        yy += ch + (14 if c.m else 20)
    b, _ = c.win(p, y0, ww, yy - y0, "stack.sys")
    return c.svg(yy + 16, b + o)

def certs_top(c):
    b, h = c.bar(c.pad, 0, c.W - 2 * c.pad, "certificates.exe")
    H = h + 4
    return c.svg(H, b + sides(c, H) + f'<rect x="{c.pad}" y="0" width="{c.W-2*c.pad}" height="1.5"/>')

def sides(c, H):
    return f'<rect x="{c.pad}" width="1.5" height="{H:g}"/><rect x="{c.W-c.pad-1.5:g}" width="1.5" height="{H:g}"/>'

def cert(c, i):
    name, org, yr, _ = CERTS[i]
    p, W, last = c.pad, c.W, i == len(CERTS) - 1
    if c.m:
        H = 58
        o = T(p + 14, 25, name, 13.6) + T(p + 14, 44, f"{org} / {yr}", 11, VCR, op=.7) + c.arrow(W - p - 24, 46, 10)
    else:
        H = 62
        o = T(p + 28, 39, f"{i+1:02}", 16, VCR, op=.6) + T(p + 74, 39, name, 21)
        o += T(W - p - 128, 38, org, 15, VCR, "end", op=.7) + T(W - p - 112, 38, yr, 15, VCR, op=.7) + c.arrow(W - p - 44, 38, 14)
    o += f'<rect x="{p}" y="{H-1.5}" width="{W-2*p}" height="1.5"/>' if last else f'<rect x="{p}" y="{H-1}" width="{W-2*p}" height="1" opacity=".4"/>'
    return c.svg(H, o + sides(c, H))

def contact(c):
    p, W = c.pad, c.W
    H = 250 if c.m else 360
    A, B = cutout("star-b.png", 340 if c.m else 560), cutout("star-a.png", 220 if c.m else 340)
    aw, bw = (240, 130) if c.m else (430, 250)
    ah, bh = aw * A.height / A.width, bw * B.height / B.width
    ax, ay = W - aw * .72, H - ah * .72
    bx, by = -bw * .3, (H - bh) / 2
    # star-a llega cortada por su lado derecho: se refleja para que el corte quede fuera
    o = f'<g transform="translate({2*bx+bw:g} 0) scale(-1 1)">' + c.img(uri(B, c.dark), bx, by, bw, bh, sway(bx + bw * .6, by + bh * .5, 15)) + "</g>"
    o += c.img(uri(A, c.dark), ax, ay, aw, ah, sway(ax + aw * .4, ay + ah * .6, 18, True))
    ww, wh = (316, 150) if c.m else (600, 216)
    x, y = (W - ww) / 2, (H - wh) / 2
    o += f'<rect x="{x:g}" y="{y:g}" width="{ww}" height="{wh}" fill="{c.paper}"/>'
    b, yy = c.win(x, y, ww, wh, "contact_list.txt")
    a, s = (23, 14) if c.m else (42, 21)
    o += b + T(x + a * .75, yy + a * 1.35, "Ahora o nunca.", a, VCR) + T(x + a * .75, yy + a * 2.45, "¡Contáctame!", a, VCR)
    o += f'<rect class="cur" x="{x+a*.75+VCR.width("¡Contáctame!",a,a*.06)+a*.2:g}" y="{yy+a*1.72:g}" width="{a*.42:g}" height="{a*.8:g}"/>'
    o += T(x + a * .75, yy + a * 2.45 + s * 1.7, "¿Tienes una idea, proyecto o propuesta? Hablemos.", s * (.84 if c.m else 1), op=.85)
    return c.svg(H, o, SWAY + "@keyframes b{50%{opacity:0}}.cur{animation:b 1.1s steps(1) infinite}")

# ───────────────────────── SALIDA ─────────────────────────
def emit(name, fn, *a):
    for dark in (True, False):
        for mob in (False, True):
            d = OUT / ("dark" if dark else "light") / ("mobile" if mob else "desktop")
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{name}.svg").write_text(fn(Ctx(dark, mob), *a), encoding="utf-8")

def pic(name, alt, link=None, width="100%"):
    f = lambda t, s: f"assets/{t}/{s}/{name}.svg"
    m, l = "(max-width: 767px)", "(prefers-color-scheme: light)"
    s = (f'<picture><source media="{m} and {l}" srcset="{f("light","mobile")}"><source media="{m}" srcset="{f("dark","mobile")}">'
         f'<source media="{l}" srcset="{f("light","desktop")}"><img src="{f("dark","desktop")}" width="{width}" align="top" alt="{html.escape(alt)}"></picture>')
    return f'<a href="{html.escape(link)}">{s}</a>' if link else s

def main():
    R = []
    def add(name, alt, fn, *a, link=None, width="100%"):
        emit(name, fn, *a); R.append(pic(name, alt, link, width))
    add("hero", "Gerson Chamorro, ingeniero de software full stack", hero)
    for i, (l, u) in enumerate(NAV):
        add(f"nav-{i+1}", l.capitalize() if l != "CV" else l, nav, i, link=u, width="25%")
    add("about", "Sobre mí. " + " ".join(BIO), about)
    add("ticker", "Frontend, backend, APIs, bases de datos, cloud, interfaces y redes", ticker)
    add("work", "Proyectos", title, "Proyectos", "flower", "HAZ CLIC PARA ABRIR")
    for i, d in enumerate(WORKS):
        add(d["id"], f'{d["title"]}: {d["desc"]} {d["tech"]}', work, i, link=d["link"])
    for i, d in enumerate(MINI):
        add(d["id"], f'{d["title"]}: {d["desc"]} {d["tech"]}', mini, i, link=d["link"])
    add("stack", "Stack. " + ". ".join(f'{a.capitalize()}: {", ".join(b)}' for a, b in STACK), stack)
    R.append(pic("actividad", "Actividad en GitHub durante el último año"))
    add("certs", "Certificaciones", title, "Credenciales", "cd", f"{len(CERTS)} CERTIFICACIONES VERIFICABLES")
    add("certs-top", "", certs_top)
    for i, (n, o, y, u) in enumerate(CERTS):
        add(f"cert-{i+1}", f"{n}, {o}, {y}", cert, i, link=u)
    add("contact", "Ahora o nunca. ¡Contáctame! ¿Tienes una idea, proyecto o propuesta? Hablemos.", contact, link=MAIL)
    # Sin saltos entre imágenes: un espacio partiría la fila de botones.
    (ROOT / "README.md").write_text("<!-- Generado por tools/build.py: edita ese archivo, no este. -->\n<p align=\"center\">"
        + "<!--\n-->".join(R) + "</p>\n", encoding="utf-8", newline="\n")
    # Letras VCR que necesita actividad.py en GitHub Actions, sin depender de la fuente.
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ./:,-+ÁÉÍÓÚÑáéíóúñ"
    (ROOT / "tools/glyphs.json").write_text(json.dumps({"adv": VCR.width("A", 100), "d": {ch: VCR.path(ch, 0, 0, 100) for ch in chars}},
        ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    main()
