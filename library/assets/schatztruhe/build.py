"""Schatztruhe: planked chest with iron bands. The lid springs open and coins jump."""
import math
import random

from kit import *

WOOD, WOOD_D, WOOD_L = "#8a5430", "#5c3520", "#b0713f"
IRON, IRON_D, IRON_L = "#59616f", "#3a3f4b", "#8b95a5"
GOLD, GOLD_L, GOLD_D = "#f0b23e", "#ffd873", "#c07f22"
VELVET, VELVET_D = "#7c2340", "#4c1530"
W, D, H = 1.12, 0.70, 0.46   # body
Z0 = 0.07                    # feet
TOP = Z0 + H
HINGE = (0, D / 2 - 0.01, TOP + 0.005)


def rig():
    r = Rig()
    r.add("Root", (0, 0, 0), (0, 0, 0.15))
    r.add("Body", (0, 0, Z0), (0, 0, TOP), "Root")
    r.add("Lid", HINGE, (0, -D / 2, TOP + 0.005), "Body")
    r.add("Lock", (0, -D / 2 - 0.02, TOP + 0.075), (0, -D / 2 - 0.02, TOP - 0.07), "Lid")
    for sd, s in (("Left", 1), ("Right", -1)):
        r.add(f"{sd}Handle", (s * (W / 2 + 0.035), 0, 0.36), (s * (W / 2 + 0.035), 0, 0.22), "Body")
    r.add("Glow", (0, 0, TOP - 0.08), (0, 0, TOP + 0.1), "Body")
    for i, (x, y) in enumerate(((-0.26, -0.05), (-0.08, 0.08), (0.14, -0.08), (0.30, 0.05), (0.02, -0.14))):
        r.add(f"Coin{i+1}", (x, y, TOP + 0.0), (x, y, TOP + 0.08), "Body")
    return r


def plank(sx, sy, sz, seed, col=WOOD, bevel=0.008):
    """A board with chipped edges and slightly uneven ends."""
    r = random.Random(seed)
    c = mix(col, WOOD_L if r.random() > 0.5 else WOOD_D, r.uniform(0, 0.42))
    m = box(sx, sy, sz, c, "wood", bevel=0)
    ax = max(range(3), key=lambda i: (sx, sy, sz)[i])
    s2 = [sx, sy, sz]
    m = grid_box(sx, sy, sz, ax, 5, c)
    amp = min(sorted(s2)[:2]) * 0.10
    m.noise(amp, seed)
    m.bevel(bevel, 1, angle=30, edge_light=0.22)
    return m


def grid_box(sx, sy, sz, ax, n, col):
    rows = []
    s = [sx, sy, sz]
    a, b = [(1, 2), (2, 0), (0, 1)][ax]
    for i in range(n + 1):
        t = -0.5 + i / n
        rr = []
        for u, v in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
            p = [0, 0, 0]
            p[ax], p[a], p[b] = t * s[ax], u * s[a], v * s[b]
            rr.append(V(p))
        rows.append(rr)
    return loft(rows, col, "wood", jit=0.05)


def rivet(p, d, r=0.017, col=IRON_L):
    m = loft([ring((0, 0, 0), r, n=6), ring((0, 0, r * 0.55), r * 0.82, n=6), ring((0, 0, r * 0.85), r * 0.35, n=6)], col, "metal")
    return m.aim(d).move(p)


def band(path, w, t, side, col=IRON):
    """Flat iron strap swept along a path."""
    m = tube(path, [(w / 2, t / 2)] * len(path), n=4, col=col, mat="metal", up=side, power=6, phase=0.5, jit=0.05)
    # square the section
    return m.bevel(0.004, 1, angle=40, edge_light=0.3)


def body():
    out = []
    # planks: front/back (3 boards), sides (3 boards), floor
    bh = H / 3
    for i in range(3):
        z = Z0 + bh * (i + 0.5)
        for s, k in ((-1, 0), (1, 1)):
            out.append(plank(W - 0.02, 0.055, bh - 0.008, 10 + i + 5 * k).move(0, s * (D / 2 - 0.028), z))
            out.append(plank(0.055, D - 0.10, bh - 0.008, 30 + i + 5 * k).move(s * (W / 2 - 0.028), 0, z))
    out.append(box(W - 0.08, D - 0.08, 0.05, WOOD_D, "wood").move(0, 0, Z0 + 0.03))
    # velvet lining
    inn = [ring((0, 0, z), (W - 0.12) / 2 * 1.41 * 0.72, (D - 0.12) / 2 * 1.41 * 0.72, 4, phase=0.5, power=2) for z in (Z0 + 0.06, TOP - 0.01)]
    li = loft([[V((sx * (W / 2 - 0.058), sy * (D / 2 - 0.058), z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (Z0 + 0.06, TOP - 0.012)], VELVET, "cloth", cap=(False, False))
    li.f = [tuple(reversed(f)) for f in li.f]
    out.append(li)
    # rim
    for s in (-1, 1):
        out.append(plank(W + 0.02, 0.075, 0.040, 50 + s, WOOD_D).move(0, s * (D / 2 - 0.028), TOP - 0.016))
        out.append(plank(0.075, D - 0.09, 0.040, 54 + s, WOOD_D).move(s * (W / 2 - 0.028), 0, TOP - 0.016))
    # corner irons, bottom frame, feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * W / 2, sy * D / 2
            L = loft([[V((x + sx * 0.012, y + sy * 0.012, z)), V((x - sx * 0.10, y + sy * 0.012, z)), V((x - sx * 0.10, y - sy * 0.006, z)), V((x - sx * 0.006, y - sy * 0.006, z)), V((x - sx * 0.006, y - sy * 0.10, z)), V((x + sx * 0.012, y - sy * 0.10, z))] for z in (Z0 - 0.012, TOP - 0.036)], IRON, "metal")
            out.append(L.bevel(0.005, 1, angle=40, edge_light=0.32))
            for z in (Z0 + 0.05, Z0 + 0.22, TOP - 0.09):
                out.append(rivet((x - sx * 0.052, y + sy * 0.013, z), (0, sy, 0)))
                out.append(rivet((x + sx * 0.013, y - sy * 0.052, z), (sx, 0, 0)))
            ft = rock(0.17, 0.17, 0.10, 80 + sx * 2 + sy, IRON_D, "metal", cuts=7, bevel=0.006, edge_light=0.3, depth=(0.86, 0.97)).move(x - sx * 0.05, y - sy * 0.05, 0.05)
            ft.map(lambda v: V((v.x, v.y, max(v.z, 0))))
            out.append(ft)
    for x in (-0.24, 0.24):
        for s in (-1, 1):
            out.append(box(0.085, 0.018, H - 0.03, IRON, "metal", bevel=0.005, edge_light=0.32).move(x, s * (D / 2 + 0.007), Z0 + H / 2 - 0.014))
            for z in (Z0 + 0.05, Z0 + 0.22, TOP - 0.09):
                out.append(rivet((x, s * (D / 2 + 0.015), z), (0, s, 0)))
    for s in (-1, 1):
        out.append(box(W + 0.03, 0.018, 0.055, IRON_D, "metal", bevel=0.005, edge_light=0.3).move(0, s * (D / 2 + 0.006), Z0 + 0.018))
        out.append(box(0.018, D + 0.03, 0.055, IRON_D, "metal", bevel=0.005, edge_light=0.3).move(s * (W / 2 + 0.006), 0, Z0 + 0.018))
    # lock plate with a gem keyhole
    pl = plate([(-0.095, 0.055), (-0.095, -0.06), (-0.05, -0.115), (0, -0.140), (0.05, -0.115), (0.095, -0.06), (0.095, 0.055)], 0.024, GOLD, "gold", 0.006, 0.25).move(0, -D / 2 - 0.014, TOP - 0.085)
    out.append(pl)
    for x, z in ((-0.072, 0.03), (0.072, 0.03), (-0.045, -0.090), (0.045, -0.090)):
        out.append(rivet((x, -D / 2 - 0.025, TOP - 0.085 + z), (0, -1, 0), 0.011, GOLD_L))
    # handles' mounts
    for s in (-1, 1):
        for y in (-0.10, 0.10):
            out.append(box(0.05, 0.05, 0.06, IRON, "metal", bevel=0.008, edge_light=0.3).move(s * (W / 2 + 0.022), y, 0.36))
    for m in out:
        m.bind("Body")
    for sd, s in (("Left", 1), ("Right", -1)):
        x = s * (W / 2 + 0.037)
        path = bezier((x, -0.10, 0.36), (x, -0.13, 0.20), (x, 0.13, 0.20), (x, 0.10, 0.36), n=9)
        out.append(tube(path, 0.017, n=6, col=IRON_L, mat="metal", up=(1, 0, 0)).bind(f"{sd}Handle"))
    return out


def lid():
    out = []
    n = 7
    R, rise = D / 2, 0.27
    base = TOP + 0.012
    arc = lambda a, k=1.0, off=0.0: (-(R * k + off) * math.cos(a), (rise * k + off) * math.sin(a))
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        (y0, z0), (y1, z1) = arc(a0), arc(a1)
        mid = V((0, (y0 + y1) / 2, (z0 + z1) / 2))
        ln = math.hypot(y1 - y0, z1 - z0)
        ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
        p = plank(W - 0.02, ln * 1.03, 0.050, 100 + i).move(0, 0, -0.018).rot(ang, 0, 0).move(0, mid.y, base + mid.z)
        out.append(p)
    # end caps: half discs of vertical boards
    for s in (-1, 1):
        m = 5
        for i in range(m):
            y = -R + D * (i + 0.5) / m
            hh = lambda yy: rise * math.sqrt(max(1 - (yy / R) ** 2, 0)) - 0.030
            y0, y1 = y - D / m / 2 + 0.003, y + D / m / 2 - 0.003
            b = plate([(y0, 0), (y1, 0), (y1, max(hh(y1), 0.012)), ((y0 + y1) / 2, hh((y0 + y1) / 2)), (y0, max(hh(y0), 0.012))], 0.045, mix(WOOD, WOOD_D if i % 2 else WOOD_L, 0.25), "wood", 0.006, 0.2)
            out.append(b.rot(0, 0, 90).move(s * (W / 2 - 0.040), 0, base + 0.004))
    # inside
    ins = loft([[V((x, *(lambda q: (q[0], base + q[1] - 0.004))(arc(math.pi * i / 10, 0.82)))) for i in range(11)] for x in (-W / 2 + 0.06, W / 2 - 0.06)], VELVET, "cloth", open_side=True)
    fl = ins.copy()
    fl.f = [tuple(reversed(f)) for f in fl.f]
    out.append(ins.join(fl))
    # iron straps over the arch and gilded edges
    for x, w in ((-0.24, 0.085), (0.24, 0.085)):
        path = [V((x, *(lambda q: (q[0], base + q[1]))(arc(math.pi * i / 14, 1, 0.012)))) for i in range(15)]
        out.append(band(path, w, 0.020, (1, 0, 0)))
        for i in (1, 4, 7, 10, 13):
            a = math.pi * i / 14
            y, z = arc(a, 1, 0.022)
            out.append(rivet((x, y, base + z), (0, -math.cos(a) * rise, math.sin(a) * R)))
    for s in (-1, 1):
        x = s * (W / 2 - 0.028)
        path = [V((x, *(lambda q: (q[0], base + q[1]))(arc(math.pi * i / 14, 1, 0.013)))) for i in range(15)]
        out.append(band(path, 0.075, 0.022, (1, 0, 0), GOLD))
        for i in (1, 4, 7, 10, 13):
            a = math.pi * i / 14
            y, z = arc(a, 1, 0.024)
            out.append(rivet((x, y, base + z), (0, -math.cos(a) * rise, math.sin(a) * R), 0.014, GOLD_L))
    for s in (-1, 1):
        out.append(box(W + 0.02, 0.026, 0.050, IRON_D if s > 0 else IRON, "metal", bevel=0.006, edge_light=0.32).move(0, s * (R + 0.004), base + 0.022))
        out.append(box(0.026, D, 0.045, IRON, "metal", bevel=0.006, edge_light=0.3).move(s * (W / 2 - 0.006), 0, base + 0.018))
    # crest: a cut ruby in a gold mount
    y, z = arc(math.pi * 0.27, 1, 0.02)
    d = V((0, -math.cos(math.pi * 0.27) * rise, math.sin(math.pi * 0.27) * R)).normalized()
    out.append(cyl(0.062, 0.022, 8, GOLD, "gold", bevel=0.006, edge_light=0.25).aim(d).move(0, y, base + z))
    out.append(gem(0.042, 0.050, 8, "#ff4d6a", "gem", 0.5).aim(d).move(V((0, y, base + z)) + d * 0.010))
    for m in out:
        m.bind("Lid")
    hasp = plate([(-0.042, 0.08), (-0.042, -0.05), (0, -0.095), (0.042, -0.05), (0.042, 0.08)], 0.026, GOLD_L, "gold", 0.007, 0.2).move(0, -D / 2 - 0.034, TOP)
    ho = gem(0.022, 0.026, 6, "#5ff2e0", "glow", 0.5).aim((0, -1, 0)).move(0, -D / 2 - 0.046, TOP - 0.018)
    out += [hasp.bind("Lock"), ho.bind("Lock")]
    return out


def coin(r=0.040, col=GOLD):
    m = cyl(r, 0.013, 10, col, "gold", bevel=0.003, edge_light=0.35)
    m.join(cyl(r * 0.60, 0.016, 5, mix(col, GOLD_L, 0.5), "gold"))
    return m


def treasure(r):
    out = []
    rd = random.Random(21)
    hx, hy = W / 2 - 0.065, D / 2 - 0.065

    def hgt(x, y):
        return TOP - 0.115 + 0.13 * math.cos(x / hx * 1.35) * math.cos(y / hy * 1.25) + 0.012 * math.sin(x * 21) * math.cos(y * 17)

    nx, ny = 12, 8
    m = Mesh()
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = -hx + 2 * hx * i / nx, -hy + 2 * hy * j / ny
            m.v.append(V((x, y, hgt(x, y) - 0.012 + rd.uniform(-0.008, 0.008))))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            m.add_face((a, a + 1, a + nx + 2), GOLD_D, "gold", jit=0.10)
            m.add_face((a, a + nx + 2, a + nx + 1), GOLD_D, "gold", jit=0.10)
    out.append(m)
    placed = []
    tries = 0
    while len(placed) < 74 and tries < 900:
        tries += 1
        x, y = rd.uniform(-hx + 0.04, hx - 0.04), rd.uniform(-hy + 0.04, hy - 0.04)
        if any((x - a) ** 2 + (y - b) ** 2 < 0.047 ** 2 for a, b in placed):
            continue
        placed.append((x, y))
        c = coin(rd.uniform(0.034, 0.044), mix(GOLD, rd.choice((GOLD_L, GOLD_D)), rd.uniform(0, 0.6)))
        c.rot(rd.uniform(-34, 34), rd.uniform(-34, 34), rd.uniform(0, 360)).move(x, y, hgt(x, y) + rd.uniform(-0.002, 0.014))
        out.append(c)
    for x, y, rr, h, col, tilt in ((-0.33, -0.10, 0.045, 0.11, "#3fd0ff", (28, -20)), (0.33, -0.12, 0.040, 0.10, "#6df08a", (30, 24)), (0.05, 0.13, 0.050, 0.12, "#ff4d6a", (-16, 12)), (-0.15, 0.17, 0.034, 0.09, "#c58bff", (-26, -18)), (0.20, 0.10, 0.030, 0.08, "#3fd0ff", (-20, 26))):
        out.append(gem(rr, h, 6, col, "gem", 0.42).rot(tilt[0], tilt[1], 0).move(x, y, hgt(x, y) + 0.012))
    # goblet
    prof = [(0.050, 0.0), (0.046, 0.010), (0.014, 0.022), (0.012, 0.062), (0.020, 0.072), (0.052, 0.096), (0.060, 0.140), (0.056, 0.150), (0.050, 0.140), (0.034, 0.100)]
    g = loft([ring((0, 0, z), q, n=9) for q, z in prof], GOLD_L, "gold", cap=(True, True))
    g.join(ico(0.012, 1, "#ff4d6a", "gem").move(0, -0.057, 0.118))
    out.append(g.scale(1.1).rot(16, -30, 0).move(-0.10, -0.12, hgt(-0.10, -0.12) + 0.004))
    # string of pearls over the rim
    path = bezier((0.36, 0.06, TOP + 0.02), (0.42, -0.10, TOP + 0.07), (0.40, -0.30, TOP + 0.06), (0.34, -D / 2 - 0.02, TOP + 0.03), (0.36, -D / 2 - 0.05, TOP - 0.16), n=17)
    for p in path:
        pass
    for q in out:
        q.bind("Body")
    for i in range(5):
        p = r.head[f"Coin{i+1}"]
        z = hgt(p.x, p.y) + 0.026
        c = coin(0.044, mix(GOLD, GOLD_L, 0.5)).rot(rd.uniform(-18, 18), rd.uniform(-18, 18), 0).move(p.x, p.y, z)
        out.append(c.bind(f"Coin{i+1}"))
    return out


# --------------------------------------------------------------------- clips
OPEN = 112


def lid_at(p, deg):
    """Opening swings the front edge up and back."""
    p.rot("Lid", x=-deg)


def settle(t, f=9.0, d=6.0):
    return math.exp(-d * t) * math.cos(f * t) if t > 0 else 0.0


def idle():
    L = 4.0

    def f(p, t):
        # something inside wants out: two short rattles
        k = 0
        for s, a in ((1.1, 1.0), (1.55, 0.6)):
            if s < t < s + 0.38:
                k += a * math.sin((t - s) / 0.38 * math.pi)
        w = math.sin(t * 62)
        p.rot("Body", y=1.3 * k * w, x=0.8 * k * math.cos(t * 51)).move("Body", 0, 0, 0.012 * k * abs(w))
        lid_at(p, 3.8 * k * abs(math.sin(t * 40)))
        p.rot("Lock", x=-10 * k * abs(w))
        for sd, s in (("Left", 1), ("Right", -1)):
            p.rot(f"{sd}Handle", y=s * -14 * k * abs(w))
        p.scale("Glow", 0.2 + 0.5 * k)
    return Clip("Idle", L, f)


def coins_rest(p):
    pass


def opening():
    L = 1.9

    def f(p, t):
        pre = track(t, (0, 0), (0.22, 1), (0.34, 0))
        o = track(t, (0.30, 0), (0.62, 1, lambda k: ease_in(k, 1.7)))
        swing = OPEN * o + (settle(t - 0.62, 13, 5.5) - (1 if t <= 0.62 else 0)) * 0 + (9 * math.sin((t - 0.62) * 15) * math.exp(-(t - 0.62) * 5) if t > 0.62 else 0)
        lid_at(p, max(swing, 0) + 2.5 * pre * abs(math.sin(t * 60)))
        sq = 0.035 * pre
        p.rot("Body", x=-2.4 * track(t, (0.30, 0), (0.62, 1), (1.0, 0)) * 1.0)
        p.move("Body", 0, 0, 0)
        p.rot("Lock", x=-track(t, (0.10, 0), (0.26, 82, ease_out), (0.60, 40), (1.1, 0)))
        for sd, s in (("Left", 1), ("Right", -1)):
            p.rot(f"{sd}Handle", y=s * -22 * abs(math.sin(t * 9)) * math.exp(-t * 1.6))
        p.scale("Glow", track(t, (0, 0.2), (0.35, 0.3), (0.62, 1.35), (1.2, 1.0)))
        for i, (h, dx, dur) in enumerate(((0.42, -0.02, 0.86), (0.58, 0.02, 0.98), (0.50, 0.03, 0.92), (0.36, -0.02, 0.80), (0.66, 0.0, 1.05))):
            u = (t - 0.44 - 0.025 * i) / dur
            if 0 < u < 1:
                p.move(f"Coin{i+1}", dx * math.sin(math.pi * u), -0.03 * math.sin(math.pi * u), h * 4 * u * (1 - u))
                p.rot(f"Coin{i+1}", x=720 * smooth(u) * (1 if i % 2 else -1), z=120 * math.sin(math.pi * u))
    return Clip("Open", L, f, loop=False)


def opened():
    L = 3.0

    def f(p, t):
        a = TAU * t / L
        lid_at(p, OPEN + 0.7 * math.sin(a))
        p.scale("Glow", 1 + 0.08 * math.sin(2 * a))
    return Clip("Opened", L, f)


def closing():
    L = 1.1

    def f(p, t):
        o = track(t, (0, 1), (0.12, 1.03), (0.52, 0, lambda k: ease_in(k, 2.2)))
        b = 7 * math.sin((t - 0.52) / 0.20 * math.pi) if 0.52 < t < 0.72 else (2 * math.sin((t - 0.72) / 0.12 * math.pi) if 0.72 < t < 0.84 else 0)
        lid_at(p, OPEN * o + b)
        k = math.exp(-(t - 0.52) * 9) if t > 0.52 else 0
        p.move("Body", 0, 0, 0.0).rot("Body", y=1.2 * k * math.sin(t * 60))
        p.rot("Lock", x=-track(t, (0, 0), (0.50, 34), (0.85, 0)))
        for sd, s in (("Left", 1), ("Right", -1)):
            p.rot(f"{sd}Handle", y=s * -24 * k * abs(math.sin(t * 20)))
        p.scale("Glow", track(t, (0, 1), (0.5, 0.2)))
    return Clip("Close", L, f, loop=False)


def build():
    r = rig()
    ms = [*body(), *lid(), *treasure(r)]
    return dict(meshes=ms, rig=r, clips=[idle(), opening(), opened(), closing()], options=dict(gradient=0.12),
                sheet=[("rest", 0, 6), ("rest", 35, 20), ("rest", 150, 15), ("rest", 90, 6)],
                clip_sheet=[("Open", 0.5, 30, 18), ("Open", 0.75, 30, 18), ("Opened", 0.5, 25, 38), ("Opened", 0, 0, 14)])
