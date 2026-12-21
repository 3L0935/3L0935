# Builds the README SVG assets (synthwave + Lyoko). All text is converted to paths.
# rd-venv/bin/python build.py SPRITE_WEBP OUT_DIR
import sys, os, base64, math, random, re, html
sys.path.insert(0, os.path.dirname(__file__))
from textpath import text_path, measure

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "fonts")
KRONA = os.path.join(F, "KronaOne-Regular.ttf")
NEON = os.path.join(F, "Comfortaa%5Bwght%5D.ttf")
MONO = os.path.join(F, "JetBrainsMono%5Bwght%5D.ttf")

SPRITE = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(os.path.join(OUT, "cards"), exist_ok=True)

# palette (from the existing neon profile)
BG0, BG1, BG2 = "#07010f", "#1a0533", "#3a0b4f"
PINK, MAGENTA, CYAN, YELLOW, ORANGE = "#ff2975", "#ff71ce", "#05d9e8", "#ffd319", "#ff901f"
INK, LAV, DIM = "#f6ecff", "#c9b7e6", "#8f7bb3"

W = 840


def P(text, font, size, x, y, fill, anchor="start", wght=None, tracking=0.0, extra=""):
    d, w = text_path(text, font, size, x, y, anchor=anchor, wght=wght, tracking=tracking)
    return '<path d="%s" fill="%s"%s/>' % (d, fill, extra), w


def write(name, body, h, title):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           'width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>'
           % (W if not name.startswith("cards/") else 416, h, W if not name.startswith("cards/") else 416, h,
              html.escape(title), body))
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)
    print("%-36s %6.1f KB" % (name, len(svg) / 1024))


GLOW = '''<filter id="%s" x="-40%%" y="-40%%" width="180%%" height="180%%">
<feGaussianBlur in="SourceGraphic" stdDeviation="%s" result="b1"/>
<feGaussianBlur in="SourceGraphic" stdDeviation="%s" result="b2"/>
<feMerge><feMergeNode in="b2"/><feMergeNode in="b1"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'''

SCAN = '''<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
<rect width="4" height="1" fill="#000" opacity=".35"/></pattern>'''


def eye(cx, cy, s, stroke, sw):
    """Eye of X.A.N.A., own line rendition, unit radius s."""
    return ('<g fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round">'
            '<circle cx="{0}" cy="{1}" r="{2}"/><circle cx="{0}" cy="{1}" r="{3}"/>'
            '<path d="M{0} {4}V{5}M{0} {6}V{7}M{8} {9}L{10} {11}M{12} {9}L{13} {11}"/></g>' % (stroke, sw)).format(
        cx, cy, s, s * .3, cy - s, cy - s * 1.6, cy + s, cy + s * 1.75,
        cx - s * .48, cy + s * .88, cx - s * .95, cy + s * 1.65, cx + s * .48, cx + s * .95)


# ------------------------------------------------------------------- HERO
def hero():
    H, HZ = 440, 292
    VPX = 560
    rnd = random.Random(11)
    s = []
    s.append('<defs>')
    s.append('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/>'
             '<stop offset=".55" stop-color="%s"/><stop offset="1" stop-color="#5b1065"/></linearGradient>' % (BG0, BG1))
    s.append('<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a0845"/>'
             '<stop offset="1" stop-color="%s"/></linearGradient>' % BG0)
    s.append('<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/>'
             '<stop offset=".5" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (YELLOW, ORANGE, PINK))
    s.append('<linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1">'
             '<stop offset="0" stop-color="#f2fdff"/><stop offset=".44" stop-color="#7fe9f5"/>'
             '<stop offset=".5" stop-color="#12032b"/><stop offset=".56" stop-color="%s"/>'
             '<stop offset="1" stop-color="%s"/></linearGradient>' % (PINK, YELLOW))
    s.append('<linearGradient id="gfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
             '<stop offset=".35" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff"/></linearGradient>')
    s.append('<mask id="gmask"><rect y="%d" width="%d" height="%d" fill="url(#gfade)"/></mask>' % (HZ, W, H - HZ))
    s.append('<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/>'
             '<stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>')
    s.append('<clipPath id="sky-clip"><rect width="%d" height="%d"/></clipPath>' % (W, HZ))
    # sun stripes mask, stripes slide down forever
    stripes = "".join('<rect x="%d" y="%.1f" width="300" height="%.1f"/>' % (VPX - 150, HZ - 70 + i * 13, 1.5 + i * 1.1) for i in range(7))
    s.append('<mask id="sunmask"><rect width="%d" height="%d" fill="#fff"/><g fill="#000">'
             '<g class="stripes">%s</g></g></mask>' % (W, H, stripes))
    s.append(GLOW % ("glow", 2.2, 7))
    s.append(GLOW % ("glowbig", 4, 14))
    s.append('<filter id="sunblur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>')
    s.append(SCAN)
    # tower sprite
    b64 = base64.b64encode(open(SPRITE, "rb").read()).decode()
    s.append('<clipPath id="tclip"><rect x="0" y="0" width="{fw}" height="{fh}"/></clipPath>')
    s.append('</defs>')
    s.append('''<style>
.stripes{animation:down 3s linear infinite}
@keyframes down{from{transform:translateY(-13px)}to{transform:translateY(0)}}
.tw{animation:tw 3.2s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}
.cur{animation:blink 1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.sx{animation:sx {tx}s steps(12) infinite}
@keyframes sx{from{transform:translateX(0)}to{transform:translateX(-{sw}px)}}
.sy{animation:sy {ty}s steps(4) infinite}
@keyframes sy{from{transform:translateY(0)}to{transform:translateY(-{sh}px)}}
.flick{animation:flick 5s linear infinite}\n.hl{transform-origin:0 292px;animation:hl 1.1s linear infinite}\n@keyframes hl{from{transform:scaleY(1)}to{transform:scaleY(1.45)}}
@keyframes flick{0%,100%{opacity:1}41%{opacity:1}42%{opacity:.55}43%{opacity:1}77%{opacity:1}77.6%{opacity:.7}78.2%{opacity:1}}
@media (prefers-reduced-motion:reduce){.stripes,.tw,.cur,.sx,.sy,.flick,.hl{animation:none}}
</style>''')
    # sky + stars
    s.append('<rect width="%d" height="%d" fill="url(#sky)"/>' % (W, HZ))
    for i in range(70):
        x, y, r = rnd.uniform(0, W), rnd.uniform(4, HZ - 60), rnd.choice((.6, .8, 1, 1.3))
        cls = ' class="tw" style="animation-delay:-%.1fs"' % rnd.uniform(0, 3.2) if i % 3 == 0 else ""
        s.append('<circle cx="%.0f" cy="%.0f" r="%s" fill="#fff" opacity="%.2f"%s/>' % (x, y, r, rnd.uniform(.3, .9), cls))
    # sun
    s.append('<g clip-path="url(#sky-clip)"><circle cx="%d" cy="%d" r="128" fill="%s" opacity=".55" filter="url(#sunblur)"/>'
             '<circle cx="%d" cy="%d" r="112" fill="url(#sun)" mask="url(#sunmask)"/></g>' % (VPX, HZ - 18, PINK, VPX, HZ - 18))
    # mountains: two wireframe ridges
    def ridge(seed, base, amp, step, fill, stroke, op):
        r2 = random.Random(seed); pts = []
        x = -20
        while x <= W + 20:
            # keep the valley open around the sun
            k = 0.35 if abs(x - VPX) < 150 else (0.45 if x < VPX else 1)
            pts.append((x, base - r2.uniform(.25, 1) * amp * k)); x += r2.uniform(step * .6, step * 1.3)
        d = "M-20 %d " % HZ + " ".join("L%.0f %.0f" % p for p in pts) + " L%d %d Z" % (W + 20, HZ)
        out = '<path d="%s" fill="%s" opacity="%s"/>' % (d, fill, op)
        out += '<path d="%s" fill="none" stroke="%s" stroke-width="1.2" stroke-linejoin="bevel" opacity=".9"/>' % (
            " ".join(("M" if i == 0 else "L") + "%.0f %.0f" % p for i, p in enumerate(pts)), stroke)
        # inner facets
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            mx = (x1 + x2) / 2
            out += '<path d="M%.0f %.0f L%.0f %d" stroke="%s" stroke-width=".6" opacity=".35"/>' % (x1, y1, mx, HZ, stroke)
        return out
    s.append(ridge(3, HZ, 58, 70, "#1b0638", "#7a3cff", ".95"))
    s.append(ridge(9, HZ, 34, 48, "#12032b", PINK, "1"))
    # floor + perspective grid
    s.append('<rect y="%d" width="%d" height="%d" fill="url(#floor)"/>' % (HZ, W, H - HZ))
    g = ['<g mask="url(#gmask)" stroke="%s" stroke-width="1.3" filter="url(#glow)">' % MAGENTA]
    for i in range(-26, 27):
        g.append('<line x1="%d" y1="%d" x2="%.0f" y2="%d"/>' % (VPX + i * 9, HZ, VPX + i * 120, H + 10))
    # horizontal lines at geometric depth: scaling by RATIO around the horizon maps the set onto itself
    RATIO, C = 1.45, 9.0
    hl = []
    for j in range(-2, 14):
        y = HZ + C * RATIO ** j
        if y > H + 400:
            continue
        hl.append('<line x1="-10" x2="%d" y1="%.2f" y2="%.2f" vector-effect="non-scaling-stroke"/>' % (W + 10, y, y))
    g.append('<g class="hl">%s</g>' % "".join(hl))
    g.append('</g>')
    s.append("".join(g))
    s.append('<rect y="%d" width="%d" height="2" fill="%s" filter="url(#glow)"/>' % (HZ - 1, W, MAGENTA))
    # tower hologram (sprite sheet stepped by two CSS animations)
    fw, fh, cols, rows = 300, 540, 12, 4
    sc = 0.8
    dw, dh = fw * sc, fh * sc
    tx, ty = 712, 8
    s.append('<g transform="translate(%.1f %.1f)"><g class="flick"><g clip-path="url(#tclip)"><g class="sy"><g class="sx">'
             '<image width="%.1f" height="%.1f" href="data:image/webp;base64,%s"/>'
             '</g></g></g></g></g>' % (tx - dw / 2, ty, fw * cols * sc, fh * rows * sc, b64))
    # title block
    t, w3 = P("3L0", KRONA, 108, 0, 0, "url(#chrome)")
    cur = '<rect class="cur" x="%.1f" y="-14" width="58" height="14" fill="%s"/>'
    s.append('<g transform="translate(46 150) skewX(-9)">'
             '<g filter="url(#glowbig)" opacity=".75">%s%s</g>%s%s</g>'
             % (P("3L0", KRONA, 108, 0, 0, "none", extra=' stroke="%s" stroke-width="3"' % PINK)[0],
                cur % (w3 + 10, PINK), t, cur % (w3 + 10, YELLOW)))
    sc_d, _ = P("hermes writes, I commit.", NEON, 38, 0, 0, "#fff4fb", wght=700)
    s.append('<g transform="translate(52 216)"><g opacity=".85" filter="url(#glowbig)">%s</g>'
             '<g filter="url(#glow)">%s</g></g>'
             % (P("hermes writes, I commit.", NEON, 38, 0, 0, PINK, wght=700)[0], sc_d))
    m, mw = P("> X.A.N.A. has activated a tower", MONO, 13.5, 52, 262, CYAN, wght=600)
    s.append('<g filter="url(#glow)">%s<rect class="cur" x="%.1f" y="251" width="8" height="14" fill="%s"/></g>' % (m, 50 + mw + 4, CYAN))
    # CRT finish
    s.append('<rect width="%d" height="%d" fill="url(#scan)"/><rect width="%d" height="%d" fill="url(#vig)"/>' % (W, H, W, H))
    body = "".join(s)
    body = body.replace("{fw}", "%.1f" % dw).replace("{fh}", "%.1f" % dh)
    period = 48 * 0.09
    body = (body.replace("{tx}", "%.3f" % (period / rows)).replace("{ty}", "%.3f" % period)
            .replace("{sw}", "%.1f" % (fw * cols * sc)).replace("{sh}", "%.1f" % (fh * rows * sc)))
    write("hero.svg", body, H, "3L0_ : hermes writes, I commit. A X.A.N.A. tower hologram spins on a synthwave grid.")


# ------------------------------------------------------------------- TERMINAL
def terminal():
    lines = [
        ("cmd", "whoami"),
        ("out", [("3L0_", INK), ("  ·  Elo  ·  France", LAV)]),
        ("cmd", "cat ~/day-job"),
        ("out", [("community manager @ Reissad Studio (Bodycam)", CYAN)]),
        ("cmd", "cat ~/after-hours"),
        ("out", [("FPV drones (anti-DJI)  ·  modding whatever game is open  ·  KDE ricing", LAV)]),
        ("cmd", "ls ~/stack"),
        ("out", [("python  c#  qml  gsc  godot  unreal  rust  arch(btw)", CYAN)]),
        ("cmd", 'git shortlog -sn --author="3L0_"'),
        ("out", [("     0  3L0_", PINK), ("      # every commit here is mine. X.A.N.A.", DIM)]),
    ]
    LH, top, x0 = 25, 70, 30
    H = top + LH * len(lines) + 46
    s = ['<defs>%s%s</defs>' % (GLOW % ("tg", 1.6, 5), SCAN)]
    s.append('<style>.cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}'
             '@media (prefers-reduced-motion:reduce){.cur{animation:none}}</style>')
    s.append('<rect x=".5" y=".5" width="%d" height="%d" rx="10" fill="#0b0118" stroke="#3a1466"/>' % (W - 1, H - 1))
    s.append('<path d="M1 34H%d" stroke="#3a1466"/><path d="M10.5 .5H%d a10 10 0 0 1 10 10V34H1V10.5a10 10 0 0 1 10-10z" fill="#140430"/>' % (W - 1, W - 11))
    s.append(eye(22, 15, 5.5, PINK, 1.6))
    s.append(P("x.a.n.a.@lyoko: ~", MONO, 12.5, W / 2, 22, "#b69be0", anchor="middle", wght=500)[0])
    s.append(P("tty1", MONO, 12, W - 20, 22, DIM, anchor="end")[0])
    t = 0.4
    y = top
    css = []
    for i, (kind, val) in enumerate(lines):
        if kind == "cmd":
            pr, pw = P("$", MONO, 15, x0, y, PINK, wght=700)
            txt, tw_ = P(val, MONO, 15, x0 + 20, y, INK, wght=500)
            n = len(val); dur = n * 0.045
            s.append('<g class="ln" style="animation-delay:%.2fs">%s</g>' % (t - .15, pr))
            s.append(txt)
            # cover slides right one character at a time = typing
            s.append('<rect class="cv" x="%d" y="%d" width="%.0f" height="24" fill="#0b0118" '
                     'style="animation:t%d %.2fs steps(%d) %.2fs forwards"/>' % (x0 + 18, y - 18, tw_ + 6, i, dur, n, t))
            css.append('@keyframes t%d{to{transform:translateX(%.0fpx)}}' % (i, tw_ + 6))
            t += dur + 0.25
        else:
            x = x0 + 20; parts = []
            for txt_, col in val:
                d, w_ = P(txt_, MONO, 14, x, y, col, wght=400)
                parts.append(d); x += w_
            s.append('<g class="ln" style="animation-delay:%.2fs">%s</g>' % (t, "".join(parts)))
            t += 0.35
        y += LH
    pr, _ = P("$", MONO, 15, x0, y + 4, PINK, wght=700)
    s.append('<g class="ln" style="animation-delay:%.2fs">%s<rect class="cur" x="%d" y="%d" width="9" height="17" fill="%s"/></g>'
             % (t, pr, x0 + 20, y - 10, CYAN))
    s.insert(2, '<style>.ln{opacity:0;animation:show .01s linear forwards}@keyframes show{to{opacity:1}}%s'
                '@media (prefers-reduced-motion:reduce){.ln{animation:none;opacity:1}.cv{display:none}}</style>' % "".join(css))
    s.append('<rect x="1" y="35" width="%d" height="%d" fill="url(#scan)" opacity=".5"/>' % (W - 2, H - 36))
    write("terminal.svg", "".join(s), H, "whoami: 3L0_, community manager at Reissad Studio, FPV, hardstyle, BO3 mods. 0 commits by 3L0_, every commit is X.A.N.A.")


# ------------------------------------------------------------------- SECTION TITLE
def section(name, title, note):
    H = 74
    s = ['<defs>%s<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="%s"/>'
         '<stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient></defs>' % (GLOW % ("sg", 2, 6), PINK, CYAN)]
    d, w = P(title, NEON, 40, 8, 50, "#fff4fb", wght=700)
    s.append('<g opacity=".85" filter="url(#sg)">%s</g>' % P(title, NEON, 40, 8, 50, PINK, wght=700)[0])
    s.append('<g filter="url(#sg)">%s</g>' % d)
    s.append('<rect x="%.0f" y="44" width="%.0f" height="1.5" fill="url(#ln)"/>' % (w + 26, W - w - 26 - 8))
    s.append(P(note, MONO, 12, W - 8, 36, DIM, anchor="end", wght=500)[0])
    write(name, "".join(s), H, title)


# ------------------------------------------------------------------- CARDS
ICON_DIR = os.path.join(HERE, "icons")


def icon(name, x, y, size, color):
    raw = open(os.path.join(ICON_DIR, name + ".svg")).read()
    inner = re.search(r"<svg[^>]*>(.*)</svg>", raw, re.S).group(1)
    inner = re.sub(r"<!--.*?-->", "", inner, flags=re.S)
    inner = re.sub(r"\s+", " ", inner)
    return ('<g transform="translate(%s %s) scale(%s)" fill="none" stroke="%s" stroke-width="1.6" '
            'stroke-linecap="round" stroke-linejoin="round">%s</g>' % (x, y, size / 24, color, inner))


LANG = {"Python": "#3572A5", "C#": "#178600", "QML": "#44a51c", "Shell": "#89e051"}


def card(repo, ic, d1, d2, lang, stars, active):
    CW, CH = 416, 156
    acc = PINK if active else "#7a3cff"
    s = ['<defs>%s<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/>'
         '<stop offset="1" stop-color="%s"/></linearGradient>'
         '<linearGradient id="bgc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#180637"/>'
         '<stop offset="1" stop-color="#0b0118"/></linearGradient>%s</defs>' % (GLOW % ("cg", 1.5, 5), acc, CYAN, SCAN)]
    shape = "M1 1H%d L%d %d V%d H1Z" % (CW - 22, CW - 1, 22, CH - 1)
    s.append('<path d="%s" fill="url(#bgc)" stroke="url(#bd)" stroke-width="1.5"/>' % shape)
    s.append('<path d="%s" fill="url(#scan)" opacity=".35"/>' % shape)
    # icon tile
    s.append('<rect x="22" y="24" width="48" height="48" rx="3" fill="#12032b" stroke="%s" stroke-opacity=".55"/>' % CYAN)
    s.append('<g filter="url(#cg)">%s</g>' % icon(ic, 34, 36, 24, CYAN))
    name_size = 18 if len(repo) < 24 else 16.5
    s.append(P(repo, MONO, name_size, 88, 44, INK, wght=700)[0])
    s.append(P(d1, MONO, 12.5, 88, 72, LAV)[0])
    s.append(P(d2, MONO, 12.5, 88, 92, LAV)[0])
    # footer: language, stars, tower status
    s.append('<path d="M22 118H%d" stroke="#2c0f55"/>' % (CW - 22))
    s.append('<circle cx="28" cy="137" r="5" fill="%s"/>' % LANG.get(lang, "#888"))
    d, w = P(lang, MONO, 12, 40, 141, DIM, wght=500); s.append(d)
    if stars:
        sx = 40 + w + 18
        pts = " ".join("%.1f,%.1f" % (sx + 5 + (5 if k % 2 == 0 else 2.2) * math.sin(k * math.pi / 5),
                                       136.5 - (5 if k % 2 == 0 else 2.2) * math.cos(k * math.pi / 5)) for k in range(10))
        s.append('<polygon points="%s" fill="%s"/>' % (pts, YELLOW))
        d2_, _ = P("%d" % stars, MONO, 12, sx + 14, 141, YELLOW, wght=600); s.append(d2_)
    label = "tower activated" if active else "tower dormant"
    d3, w3 = P(label, MONO, 12, CW - 22, 141, acc, anchor="end", wght=600)
    s.append(d3)
    s.append(eye(CW - 22 - w3 - 14, 134, 4.2, acc, 1.5))
    path = "cards/%s.%s.svg" % (repo, "on" if active else "off")
    old = W
    globals()["W"] = CW
    write(path, "".join(s), CH, "%s: %s %s" % (repo, d1, d2))
    globals()["W"] = old


# ------------------------------------------------------------------- FOOTER
def footer():
    H, HZ = 250, 196
    s = ['<defs>%s%s<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/>'
         '<stop offset=".5" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
         '<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a0845"/><stop offset="1" stop-color="%s"/></linearGradient>'
         '<linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="#3a0b4f"/></linearGradient>'
         '<clipPath id="fc"><rect width="%d" height="%d"/></clipPath>'
         '<mask id="fsm"><rect width="%d" height="%d" fill="#fff"/><g fill="#000">%s</g></mask></defs>'
         % (GLOW % ("fg", 2, 6), SCAN, YELLOW, ORANGE, PINK, BG0, BG0, W, HZ, W, H,
            "".join('<rect x="300" y="%.1f" width="240" height="%.1f"/>' % (HZ - 52 + i * 11, 1.5 + i * 1.3) for i in range(6)))]
    s.append('<rect width="%d" height="%d" fill="url(#sk)"/>' % (W, HZ))
    s.append('<g clip-path="url(#fc)"><circle cx="420" cy="%d" r="70" fill="url(#sun)" mask="url(#fsm)"/></g>' % (HZ + 18))
    s.append('<rect y="%d" width="%d" height="%d" fill="url(#fl)"/>' % (HZ, W, H - HZ))
    g = ['<g stroke="%s" stroke-width="1" opacity=".8">' % MAGENTA]
    for i in range(-20, 21):
        g.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (420 + i * 8, HZ, 420 + i * 70, H))
    for z in (1, 1.6, 2.6, 4.5, 9):
        y = HZ + 52 / z
        g.append('<line x1="0" x2="%d" y1="%.1f" y2="%.1f"/>' % (W, y, y))
    g.append('</g>')
    s.append("".join(g))
    s.append('<rect y="%d" width="%d" height="1.5" fill="%s" filter="url(#fg)"/>' % (HZ - 1, W, MAGENTA))
    a, _ = P("3L0_", MONO, 14, 40, 46, CYAN, wght=700)
    b, _ = P("xana, redo my README", MONO, 14, 150, 46, INK)
    c, _ = P("X.A.N.A.", MONO, 14, 40, 74, PINK, wght=700)
    d, _ = P("done. I also wrote this line. and the one above.", MONO, 14, 150, 74, INK)
    s.append(a + b + c + d)
    q, _ = P("any sufficiently advanced laziness is indistinguishable from automation", NEON, 19, 420, 132, "#fff4fb", anchor="middle", wght=700)
    s.append('<g filter="url(#fg)" opacity=".95">%s</g>' % q)
    s.append('<rect width="%d" height="%d" fill="url(#scan)" opacity=".6"/>' % (W, H))
    write("footer.svg", "".join(s), H, "3L0_: xana, redo my README. X.A.N.A.: done. I also wrote this line.")


REPOS = [
    ("hermes-lancedb-memory-suite", "brain", "local vector memory for Hermes Agent.", "it remembers so he doesn't have to.", "Python", 2, True),
    ("hermes-plugins", "plug", "deep research, Firecrawl, Ollama usage.", "zero core patches. zero shame.", "Python", 1, False),
    ("uex", "package-open", "headless UE4/UE5 asset extractor", "that speaks JSON to AI agents.", "C#", 3, False),
    ("Vigil", "mic", "offline voice dictation for Linux.", "talk to your PC like it owes you money.", "Python", 1, False),
    ("neon-glass-widgets", "monitor-play", "now playing + system monitor widgets", "for KDE Plasma 6. neon. glass. yes.", "QML", 0, True),
    ("glass-lagoon-theme", "palette", "KDE Plasma 6 theme: Kvantum, Darkly,", "KWin blur. too much blur. on purpose.", "Shell", 0, True),
]

if __name__ == "__main__":
    hero(); terminal(); section("towers.svg", "towers", "activated tower = pushed in the last 30 days")
    # both states per repo; the daily workflow points README.md at the right one
    for r in REPOS:
        card(*r[:6], True)
        card(*r[:6], False)
    footer()
