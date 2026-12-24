# Valletta in the high-quality look (hq.py, parts.py), laid out in metres and seen from the harbour: the honey-
# coloured bastions rising sheer from the water, battered back in courses of chamfered blocks, their arrowhead
# points, the round cordon standing proud and the parapet over it, the domed sentry boxes (gardjola) corbelled
# out at their angles with their eye slits; the town packed on top in its grid, terraces of honey limestone with
# their cornices, framed windows with louvred shutters, doorways and roof terraces behind parapets, and the
# bright closed wooden balconies (gallariji) on their stone corbels, framed and glazed under little roofs; the
# Carmelite church's great ribbed dome on its windowed drum with its lantern, and St Paul's spire on its belfry
# stage; a luzzu with the eye on its bow and a dgħajsa in the harbour, and people on the walls. Every moulding,
# frame and panel stands in relief, its depth drawn larger than life so it reads at the map's size.
# Run: blender -b --factory-startup -P valletta.py -- valletta-1024.png 1024 valletta.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1566)
S = 0.02                # metres to the tile's units
PL = Plan(S, (0.0, 18.0))
K = Kit(PL)
TOP = 24.0              # the bastions' walk, above the water
CAM = (-0.208, -0.978)  # towards the camera, in the plan (the scene is turned 20 degrees at the end)


def seen(nx, ny):
    return nx * CAM[0] + ny * CAM[1] > -0.12


def tex(name, base, rough, vary, size, bump=0.06, grain=0.3, **kw):
    return material(name, base, rough, vary=vary, vary_scale=1.0 / (size * S), bump=bump, bump_scale=1.0 / (grain * S), **kw)


WATER = material('vlHarbour', '#2f6f8f', 0.08, vary='#3a7d9c', vary_scale=8, bump=0.05, bump_scale=30)
MATS = {
    'stone': ashlar('vlBastion', '#d6b276', '#b8955c', '#cdaa6b', 1.8, 0.9, S, rough=0.85),
    'walk': ashlar('vlWalk', '#d9bd8a', '#bea37a', '#d2b582', 2.2, 1.6, S, rough=0.85),
    'honey': tex('vlHoney', '#e2c189', 0.8, '#d7b47b', 3.0),
    'honey2': tex('vlHoney2', '#e9cf9e', 0.8, '#dfc28e', 3.0),
    'honey3': tex('vlHoney3', '#dbb67b', 0.8, '#d0aa6f', 3.0),
    'trim': tex('vlTrim', '#f0dcb2', 0.7, '#e6cfa1', 2.0, bump=0.04),
    'dome': tex('vlDome', '#c9c2b4', 0.55, '#bdb6a8', 3.0, bump=0.04),
    'glass': M['window'],
    'dark': material('vlDark', '#2a2622', 0.85),
    'door0': tex('vlDoorG', '#2b5236', 0.55, '#244a2f', 1.0),
    'door1': tex('vlDoorB', '#2a4f80', 0.55, '#244672', 1.0),
    'door2': tex('vlDoorBr', '#5b3622', 0.6, '#4f2e1c', 1.0),
    'shut0': tex('vlShutG', '#2f6440', 0.6, '#285736', 1.0),
    'shut1': tex('vlShutB', '#2f5a8c', 0.6, '#284f7d', 1.0),
    'shut2': tex('vlShutBr', '#6a4429', 0.6, '#5d3b23', 1.0),
    'tank': tex('vlTank', '#e8e6e0', 0.5, '#dcdad3', 1.0),
    'gold': M['gold'],
}
GALS = ['#2e7d4f', '#ad3329', '#2d5d9a', '#e2b83a', '#7a4a2a', '#4f97c4', '#2e7d4f', '#ad3329']
for k, c in enumerate(GALS):
    MATS[f'gal{k}'] = tex(f'vlGallarija{k}', c, 0.5, c, 1.0, bump=0.02)

ground_tile(lambda x, y: 0.0, [WATER], lambda z, nz, x, y: 0, rings=240, segs=720)     # the harbour, one piece with the base
BEFORE = set(bpy.data.objects)


# ------------------------------------------------------------------ helpers: shapes on a wall, in (u along it, z) points
def rect(w, z0, h, u=0.0):
    return [(u - w / 2, z0), (u + w / 2, z0), (u + w / 2, z0 + h), (u - w / 2, z0 + h)]


def frame(role, x, y, nx, ny, outer, inner, d1, d0=-0.05):
    n = len(outer)
    for k in range(n):
        j = (k + 1) % n
        K.relief(role, x, y, nx, ny, d0, d1, [outer[k], outer[j], inner[j], inner[k]])


def arch(w, z0, zs, n=8):
    """A round-headed opening's outline: its sides from z0 to the springing at zs and the half circle over."""
    return [(-w / 2, z0)] + [(w / 2 * math.cos(math.pi - math.pi * k / n), zs + w / 2 * math.sin(math.pi - math.pi * k / n)) for k in range(n + 1)] + [(w / 2, z0)]


def offset(poly, d):
    """The polygon pushed out by d along its corners' bisectors."""
    out = []
    n = len(poly)
    for i, (x, y) in enumerate(poly):
        (ax, ay), (bx, by) = poly[i - 1], poly[(i + 1) % n]
        e1 = Vector((x - ax, y - ay)).normalized()
        e2 = Vector((bx - x, by - y)).normalized()
        n1, n2 = Vector((e1.y, -e1.x)), Vector((e2.y, -e2.x))
        m = (n1 + n2).normalized()
        k = min(2.5, 1.0 / max(0.3, m.dot(n1)))
        out.append((x + m.x * d * k, y + m.y * d * k))
    return out


# ------------------------------------------------------------------ the bastions: the town's platform, battered in courses, with two arrowhead points
RAD, CY = 63.0, 18.0                      # the platform's back, about the tile's middle
FRONT = [(-46.0, 0.0), (-46.0, -4.0), (-35.0, -18.0), (-24.0, -4.0), (-24.0, 0.0), (19.0, 0.0), (19.0, -4.0), (30.0, -16.0), (41.0, -4.0), (41.0, 0.0)]
x_edge = math.sqrt(RAD ** 2 - CY ** 2)
front = [(-x_edge, 0.0)] + FRONT + [(x_edge, 0.0)]
a0, a1 = math.atan2(0.0 - CY, x_edge), math.atan2(0.0 - CY, -x_edge) + 2 * math.pi
back = [(RAD * math.cos(a0 + (a1 - a0) * k / 28), CY + RAD * math.sin(a0 + (a1 - a0) * k / 28)) for k in range(1, 28)]
TOPLINE = list(reversed(front + back))            # counter-clockwise, so offsets push outwards
if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(TOPLINE, TOPLINE[1:] + TOPLINE[:1])) < 0:
    TOPLINE.reverse()
ZC = TOP - 3.2                                    # the cordon
BATTER = 4.6


def face_at(z):
    """How far the battered face stands out from the parapet's line at height z."""
    return 0.7 + BATTER * (ZC - z) / (ZC + 1.2)


rings, z = [], -1.2
COURSE = 1.4
while z < ZC - 0.01:                              # courses of chamfered blocks, a groove at every joint
    zn = min(z + COURSE, ZC)
    for zz, dd in ((z, -0.16), (z + 0.18, 0.0), (zn - 0.18, 0.0), (zn, -0.16))[(1 if rings else 0):]:
        rings.append([PL.p(x, y, zz) for x, y in offset(TOPLINE, face_at(zz) + dd)])
    z = zn
loft('vlBastions', MATS['stone'], rings, cap=True, smooth=False)
K.solid('walk', TOPLINE, ZC - 0.4, TOP)          # the walk on top, its face the band over the cordon
CORD = offset(TOPLINE, 1.2)
tube('vlCordon', MATS['trim'], [PL.p(x, y, ZC) for x, y in CORD + CORD[:1]], 0.75 * S)
for (ax, ay), (bx, by) in zip(front, front[1:]):  # the parapet and its rounded coping
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    nx, ny = (by - ay) / L, -(bx - ax) / L        # outwards (the front runs left to right, the sea on its right)
    cx, cy = (ax + bx) / 2 + nx * -0.6, (ay + by) / 2 + ny * -0.6
    K.turned_box('walk', cx, cy, L + 1.2, 1.2, TOP - 0.1, TOP + 1.3, a)
    K.turned_box('trim', cx, cy, L + 1.3, 1.5, TOP + 1.3, TOP + 1.6, a)
    if seen(nx, ny) and L > 6.0:                  # the drains through the parapet's foot
        for t in [i / int(L / 6.0) for i in range(1, int(L / 6.0))]:
            K.relief('dark', ax + (bx - ax) * t, ay + (by - ay) * t, nx, ny, -0.05, 0.12, rect(0.5, TOP - 0.9, 0.4))


def gardjola(x, y, a, g=1.4):
    """A sentry box corbelled out at a bastion's angle: its moulded corbel, the six-sided box with eye
    slits under a cornice, and its dome and finial (g: drawn larger than life, to read on the map)."""
    c, s_ = math.cos(a), math.sin(a)
    cx, cy = x + c * 1.0 * g, y + s_ * 1.0 * g
    gS = g * S
    nm = f'{x:.0f}{y:.0f}'
    lathe(f'vlGardjolaCorbel{nm}', MATS['trim'], [(r * gS, z * gS) for r, z in ((0.3, 0.0), (0.9, 0.9), (1.25, 0.9), (1.25, 1.25), (1.55, 1.9), (1.75, 1.9), (1.75, 2.3))],
          PL.p(cx, cy, TOP - 2.3 * g), segs=6)
    lathe(f'vlGardjola{nm}', MATS['honey'], [(1.55 * gS, 0.0), (1.55 * gS, 2.7 * gS)], PL.p(cx, cy, TOP), segs=6)
    lathe(f'vlGardjolaCornice{nm}', MATS['trim'], [(1.6 * gS, 0.0), (1.85 * gS, 0.25 * gS), (1.85 * gS, 0.5 * gS), (1.5 * gS, 0.5 * gS)], PL.p(cx, cy, TOP + 2.7 * g), segs=6)
    lathe(f'vlGardjolaDome{nm}', MATS['trim'], [(1.5 * gS, 0.0), (1.4 * gS, 0.6 * gS), (1.0 * gS, 1.2 * gS), (0.4 * gS, 1.55 * gS), (0.0, 1.62 * gS)], PL.p(cx, cy, TOP + 3.2 * g), segs=18, smooth=True)
    lathe(f'vlGardjolaFinial{nm}', MATS['trim'], [(0.0, 0.0), (0.28 * gS, 0.1 * gS), (0.3 * gS, 0.45 * gS), (0.12 * gS, 0.65 * gS), (0.2 * gS, 0.9 * gS), (0.0, 1.05 * gS)],
          PL.p(cx, cy, TOP + 4.75 * g), segs=10, smooth=True)
    for k in range(6):                            # an eye slit in each outward face, in a frame
        f = math.radians(30.0 + 60.0 * k)
        nx, ny = math.cos(f), math.sin(f)
        if seen(nx, ny) and nx * c + ny * s_ > -0.2:
            px, py = cx + 1.34 * g * nx, cy + 1.34 * g * ny
            K.relief('trim', px, py, nx, ny, -0.05, 0.25, rect(0.6 * g, TOP + 0.9 * g, 1.3 * g))
            K.relief('dark', px, py, nx, ny, -0.05, 0.33, rect(0.18 * g, TOP + 1.05 * g, 1.0 * g))


for (x, y), a in (((-35.0, -18.0), -math.pi / 2), ((30.0, -16.0), -math.pi / 2), ((-46.0, -4.0), math.radians(-135)), ((-24.0, -4.0), math.radians(-45)),
                  ((19.0, -4.0), math.radians(-135)), ((41.0, -4.0), math.radians(-45))):
    gardjola(x, y, a)


# ------------------------------------------------------------------ the houses: terraces of honey limestone
def circ(r, zc, n=20, u=0.0):
    return [(u + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def window(xc, y, z, ww=1.1, wh=1.9, shut='shut0', closed=True, nx=0.0, ny=-1.0):
    """A window in a stone frame standing proud, sill and hood, the glass sunk behind, louvred shutters
    closed in the reveal or folded back against the wall."""
    frame('trim', xc, y, nx, ny, rect(ww + 0.7, z - 0.35, wh + 0.7), rect(ww, z, wh), 0.45)
    K.relief('trim', xc, y, nx, ny, -0.05, 0.62, rect(ww + 1.1, z - 0.55, 0.22))
    K.relief('trim', xc, y, nx, ny, -0.05, 0.62, rect(ww + 1.0, z + wh + 0.35, 0.28))
    K.relief('glass', xc, y, nx, ny, -0.05, 0.06, rect(ww, z, wh))
    for s in (-1, 1):
        u = s * ww / 4 if closed else s * (ww / 2 + 0.35 + ww / 4)
        d = 0.22 if closed else 0.16
        K.relief(shut, xc, y, nx, ny, -0.05, d, rect(ww / 2 - 0.05, z + 0.02, wh - 0.04, u))
        for j in range(4):
            K.relief(shut, xc, y, nx, ny, -0.05, d + 0.1, rect(ww / 2 - 0.2, z + 0.2 + j * (wh - 0.3) / 4, 0.16, u))


def doorway(xc, y, door):
    """A doorway: its moulded stone frame, the panelled door set back, the fanlight over, a step."""
    frame('trim', xc, y, 0.0, -1.0, rect(2.5, TOP, 4.0), rect(1.6, TOP, 3.2), 0.5)
    K.relief('trim', xc, y, 0.0, -1.0, -0.05, 0.7, rect(2.8, TOP + 4.0, 0.3))
    K.relief(door, xc, y, 0.0, -1.0, -0.05, 0.1, rect(1.6, TOP, 2.6))
    for s in (-1, 1):
        for z0, h in ((TOP + 0.3, 0.9), (TOP + 1.4, 1.0)):
            K.relief(door, xc, y, 0.0, -1.0, -0.05, 0.22, rect(0.55, z0, h, s * 0.4))
    K.relief('glass', xc, y, 0.0, -1.0, -0.05, 0.08, rect(1.6, TOP + 2.65, 0.55))
    K.relief('trim', xc, y, 0.0, -1.0, -0.05, 0.16, rect(0.12, TOP + 2.65, 0.55))
    K.box('trim', xc - 1.4, y - 0.7, xc + 1.4, y, TOP - 0.1, TOP + 0.2)


def gallarija(xc, y, zf, gw, k, avoid=(), corbels=True):
    """A closed wooden balcony: on its stone slab and corbels, a panelled lower band, glazing in a frame
    of posts, mullions and rails on its three sides, and a little sloping roof."""
    col = f'gal{k}'
    D = 1.3
    x0, x1 = xc - gw / 2, xc + gw / 2
    K.box('trim', x0 - 0.15, y - D - 0.15, x1 + 0.15, y, zf - 0.3, zf + 0.05)
    us_ = [u for u in (-gw / 2 + 0.3, 0.0, gw / 2 - 0.3) if all(abs(xc + u - a) > hw + 0.2 for a, hw in avoid)] or [0.0]
    for u in (us_ if corbels else ()):             # its stone corbels, scrolled under the slab, clear of the openings below
        K.side_prism('trim', xc + u, y, 0.0, -1.0, 0.34, [(-0.1, zf - 1.3), (0.25, zf - 1.3), (0.5, zf - 0.95), (D, zf - 0.55), (D, zf - 0.3), (-0.1, zf - 0.3)])
    K.box(col, x0, y - D, x1, y - D + 0.14, zf + 0.05, zf + 1.0)                  # the lower band, panelled
    for sx in (x0, x1 - 0.14):
        K.box(col, sx, y - D, sx + 0.14, y, zf + 0.05, zf + 1.0)
    n = max(2, int(gw / 0.75))
    for j in range(n):
        u = -gw / 2 + gw * (j + 0.5) / n
        K.relief(col, xc + u, y - D, 0.0, -1.0, -0.05, 0.12, rect(gw / n - 0.24, zf + 0.25, 0.55))
    for sx in (x0, x1):
        K.relief(col, sx, y - D / 2, -1.0 if sx == x0 else 1.0, 0.0, -0.05, 0.12, rect(D - 0.45, zf + 0.25, 0.55))
    K.box('glass', x0 + 0.1, y - D + 0.1, x1 - 0.1, y - D + 0.18, zf + 1.0, zf + 2.45)          # the glazing, set back
    for sx0 in (x0 + 0.1, x1 - 0.18):
        K.box('glass', sx0, y - D + 0.1, sx0 + 0.08, y - 0.05, zf + 1.0, zf + 2.45)
    for px in (x0, x1 - 0.18):                    # the frame standing out of it: corner posts, mullions, rails
        K.box(col, px, y - D - 0.05, px + 0.18, y - D + 0.16, zf + 0.05, zf + 2.6)
    for j in range(1, n):
        u = -gw / 2 + gw * j / n
        K.box(col, xc + u - 0.06, y - D - 0.03, xc + u + 0.06, y - D + 0.12, zf + 1.0, zf + 2.45)
    for zr, hr in ((zf + 0.95, 0.12), (zf + 1.95, 0.09), (zf + 2.45, 0.18)):
        K.box(col, x0, y - D - 0.04, x1, y - D + 0.13, zr, zr + hr)
        for sx in (x0, x1 - 0.13):
            K.box(col, sx, y - D, sx + 0.13, y, zr, zr + hr)
    for sx in (x0 - 0.02, x1 - 0.11):
        K.box(col, sx, y - D * 0.55 - 0.06, sx + 0.13, y - D * 0.55 + 0.06, zf + 1.0, zf + 2.45)
    K.prism_x(col, x0 - 0.2, x1 + 0.2, [(y - D - 0.3, zf + 2.6), (y, zf + 2.6), (y, zf + 3.05), (y - D - 0.3, zf + 2.78)])


HOUSES = []


def house(x0, x1, y0, y1, storeys, wall, kamra):
    """A terraced house fronting south at y0: plinth, quoins, floor bands, a moulded cornice and the roof
    terrace's parapet, the doorway and framed windows, gallariji stacked over the door."""
    w, xm = x1 - x0, (x0 + x1) / 2
    h = 3.6 * storeys + 0.7
    zt = TOP + h
    nw = max(2, int(round(w / 3.2)))
    us = [-w / 2 + w * (j + 0.5) / nw for j in range(nw)]
    door_u = us[rng.randrange(nw)]
    K.box(wall, x0, y0, x1, y1, TOP - 0.5, zt)
    for a, b in ((-w / 2, door_u - 1.25), (door_u + 1.25, w / 2)):    # the plinth, broken by the doorway
        if b - a > 0.2:
            K.relief('trim', xm + (a + b) / 2, y0, 0.0, -1.0, -0.05, 0.4, rect(b - a, TOP, 0.9))
    for s in (-1, 1):
        K.relief('trim', xm, y0, 0.0, -1.0, -0.05, 0.35, rect(0.6, TOP + 0.9, h - 2.0, s * (w / 2 - 0.3)))
    for f in range(1, storeys):
        K.relief('trim', xm, y0, 0.0, -1.0, -0.05, 0.42, rect(w - 1.2, TOP + 3.6 * f - 0.3, 0.3))
    K.side_prism('trim', xm, y0, 0.0, -1.0, w + 0.1, [(-0.1, zt - 1.0), (0.35, zt - 1.0), (0.55, zt - 0.7), (1.05, zt - 0.45), (1.05, zt - 0.15), (-0.1, zt - 0.15)])
    for bx0, by0, bx1, by1 in ((x0, y0, x1, y0 + 0.4), (x0, y1 - 0.4, x1, y1), (x0, y0 + 0.4, x0 + 0.4, y1 - 0.4), (x1 - 0.4, y0 + 0.4, x1, y1 - 0.4)):
        K.box(wall, bx0, by0, bx1, by1, zt - 0.15, zt + 1.0)
    K.box('trim', x0 - 0.05, y0 - 0.15, x1 + 0.05, y0 + 0.55, zt + 1.0, zt + 1.2)
    if kamra:                                      # the stair-head room on the roof terrace, a water tank
        kx = rng.uniform(x0 + 1.8, x1 - 1.8)
        ky = rng.uniform(y0 + 4.0, y1 - 3.0)
        K.box(wall, kx - 1.3, ky - 1.3, kx + 1.3, ky + 1.3, zt - 0.1, zt + 2.6)
        K.box('trim', kx - 1.45, ky - 1.45, kx + 1.45, ky + 1.45, zt + 2.6, zt + 2.85)
        K.relief(f'door{rng.randrange(3)}', kx, ky - 1.3, 0.0, -1.0, -0.05, 0.1, rect(0.9, zt, 2.0))
        tx = kx + 2.4 if kx + 3.0 < x1 - 0.4 else kx - 2.4
        if rng.random() < 0.6 and x0 + 0.95 < tx < x1 - 0.95:
            cylinder(f'vlTank{len(HOUSES)}', MATS['tank'], 0.55 * S, 1.1 * S, PL.p(tx, ky, zt), segs=12)
    shut = f'shut{rng.randrange(3)}'
    edge = w / 2 - 0.6

    def win(u, z, ww, wh, p_closed):
        window(xm + u, y0, z, ww, wh, shut, rng.random() < p_closed or abs(u) + ww + 0.35 > edge)
    doorway(xm + door_u, y0, f'door{rng.randrange(3)}')
    for u in us:
        if abs(u - door_u) > 0.1:
            win(u, TOP + 1.1, 1.0, 1.7, 0.5)
    gw = min(3.4, w - 2.2)                         # the gallarija in the middle of the front, stacked up to two floors
    gal_floors = (1, 2) if rng.random() < 0.55 else (1,)
    colour = rng.randrange(len(GALS))
    has_gal = rng.random() < 0.85
    avoid = [(xm + u, 1.4 if abs(u - door_u) < 0.1 else 1.0) for u in us]
    for f in range(1, storeys):
        zf = TOP + 3.6 * f
        if has_gal and f in gal_floors:
            gallarija(xm, y0, zf, gw, colour, avoid, f == 1)
            for u in us:
                if abs(u) > gw / 2 + 0.9:
                    win(u, zf + 0.8, 1.0, 1.9, 0.6)
        else:
            for u in us:
                win(u, zf + 0.8, 1.1, 1.9, 0.6)
    HOUSES.append((x0, x1, y0, y1))


def side_windows(x, y0, y1, storeys, shut):
    """Windows on a house's west end, seen across the street."""
    n = max(1, int((y1 - y0) / 4.5))
    for f in range(1, storeys):
        for j in range(n):
            window(x, y0 + (y1 - y0) * (j + 0.5) / n, TOP + 3.6 * f + 0.8, 1.0, 1.8, shut, True, -1.0, 0.0)


BLOCKS_X = ((-58.0, -40.0), (-34.0, -12.0), (-6.0, 16.0), (22.0, 44.0), (50.0, 60.0))
BLOCKS_Y = ((5.0, 21.0), (27.0, 43.0), (49.0, 62.0))
CHURCH = ((-6.0, 16.0), (27.0, 43.0))
STPAUL = (24.0, 36.0)                              # St Paul's: its x range in the middle row's fourth block
LOW = ((-6.0, 16.0), (22.0, 44.0))                 # the front row before the two churches kept low, so they show


def inside(x, y, margin=3.0):
    return math.hypot(x, y - CY) < RAD - margin and y > 2.0


for bx0, bx1 in BLOCKS_X:
    for by0, by1 in BLOCKS_Y:
        if (bx0, bx1) == CHURCH[0] and (by0, by1) == CHURCH[1]:
            continue
        x, first = bx0, True
        while x < bx1 - 3.0:
            w = min(rng.uniform(5.8, 8.6), bx1 - x)
            if bx1 - (x + w) < 3.0:
                w = bx1 - x
            if (bx0, bx1) == BLOCKS_X[3] and (by0, by1) == BLOCKS_Y[1] and x < STPAUL[1] and x + w > STPAUL[0]:
                x += w
                continue
            xf = max(abs(x), abs(x + w))           # at the platform's curved back, a shallower house that fits
            reach_y = CY + math.sqrt(max(0.0, (RAD - 3.0) ** 2 - xf ** 2))
            yb = min(by1, reach_y)
            if xf > RAD - 4.0 or yb - by0 < 7.0 or not inside(x, by0) or not inside(x + w, by0):
                x += w
                continue
            if by0 < 20:
                storeys = 3 if (bx0, bx1) in LOW else rng.choice((3, 4, 4, 5))
            else:
                storeys = rng.choice((4, 4, 5))
            house(x, x + w, by0, yb, storeys, rng.choice(('honey', 'honey2', 'honey3')), rng.random() < 0.45)
            if first:
                side_windows(x, by0, yb, storeys, f'shut{rng.randrange(3)}')
            first = False
            x += w

# ------------------------------------------------------------------ the Carmelite church: its front, the drum, the ribbed dome and lantern
ZF = TOP + 17.3                                    # the front's cornice
K.box('honey2', -4.0, 29.0, 14.0, 46.0, TOP - 0.5, TOP + 16.5)
K.box('honey2', -4.5, 27.4, 14.5, 29.0, TOP - 0.5, ZF)
K.relief('trim', 5.0, 27.4, 0.0, -1.0, -0.05, 0.45, rect(19.0, TOP, 1.2))
for u in (-8.6, -4.4, 4.4, 8.6):                   # its front's pilasters, door, windows, pediment
    K.relief('trim', 5.0, 27.4, 0.0, -1.0, -0.05, 0.7, rect(1.2, TOP + 1.2, 13.8, u))
    K.relief('trim', 5.0, 27.4, 0.0, -1.0, -0.05, 1.0, rect(1.6, TOP + 15.0, 0.8, u))
K.side_prism('trim', 5.0, 27.4, 0.0, -1.0, 19.4, [(-0.1, ZF - 1.4), (0.6, ZF - 1.4), (0.9, ZF - 0.9), (1.4, ZF - 0.5), (1.4, ZF), (-0.1, ZF)])
PED_O = [(-10.2, ZF), (10.2, ZF), (0.0, ZF + 5.4)]
PED_I = [(-8.4, ZF + 0.6), (8.4, ZF + 0.6), (0.0, ZF + 4.3)]
K.relief('honey2', 5.0, 27.4, 0.0, -1.0, -1.6, 0.3, PED_I)
frame('trim', 5.0, 27.4, 0.0, -1.0, PED_O, PED_I, 0.9, d0=-1.6)
frame('trim', 5.0, 27.4, 0.0, -1.0, circ(1.1, ZF + 2.2), circ(0.7, ZF + 2.2), 1.0)
K.relief('glass', 5.0, 27.4, 0.0, -1.0, -0.05, 0.4, circ(0.7, ZF + 2.2))
frame('trim', 5.0, 27.4, 0.0, -1.0, arch(3.6, TOP, TOP + 5.2), arch(2.4, TOP, TOP + 4.6), 0.6)
K.relief('door2', 5.0, 27.4, 0.0, -1.0, -0.05, 0.12, arch(2.4, TOP, TOP + 4.6))
for u in (-6.5, 6.5):
    frame('trim', 5.0 + u, 27.4, 0.0, -1.0, arch(1.9, TOP + 8.6, TOP + 11.6), arch(1.2, TOP + 8.9, TOP + 11.4), 0.5)
    K.relief('glass', 5.0 + u, 27.4, 0.0, -1.0, -0.05, 0.1, arch(1.2, TOP + 8.9, TOP + 11.4))
frame('trim', 5.0, 27.4, 0.0, -1.0, arch(2.0, TOP + 8.6, TOP + 11.8), arch(1.3, TOP + 8.9, TOP + 11.6), 0.5)
K.relief('glass', 5.0, 27.4, 0.0, -1.0, -0.05, 0.1, arch(1.3, TOP + 8.9, TOP + 11.6))
DX, DY, DZ, DR = 5.0, 37.5, TOP + 18.0, 7.6
TURN8 = Matrix.Translation(PL.p(DX, DY, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z') @ Matrix.Translation(-PL.p(DX, DY, 0.0))
lathe('vlDrumAttic', MATS['honey2'], [(8.9 * S, 0.0), (8.9 * S, 1.5 * S)], PL.p(DX, DY, TOP + 16.5), segs=8, matrix=TURN8)
lathe('vlDrumBase', MATS['trim'], [(8.2 * S, 0.0), (8.2 * S, 1.2 * S), (DR * S, 1.5 * S)], PL.p(DX, DY, DZ), segs=48)
cylinder('vlDrum', MATS['honey2'], DR * S, 8.1 * S, PL.p(DX, DY, DZ + 1.4), segs=48)
lathe('vlDrumCornice', MATS['trim'], [(DR * S, 0.0), ((DR + 0.5) * S, 0.4 * S), ((DR + 1.0) * S, 0.9 * S), ((DR + 1.0) * S, 1.3 * S), ((DR + 0.2) * S, 1.4 * S)], PL.p(DX, DY, DZ + 9.4), segs=48)
for k in range(16):                                # the drum's pilasters and its round-headed windows between them
    a = 2 * math.pi * (k + 0.5) / 16
    c, s_ = math.cos(a), math.sin(a)
    K.relief('trim', DX + (DR - 0.05) * c, DY + (DR - 0.05) * s_, c, s_, -0.1, 0.55, rect(0.9, DZ + 1.5, 7.9))
    b = 2 * math.pi * k / 16
    cb, sb = math.cos(b), math.sin(b)
    if seen(cb, sb):
        px, py = DX + (DR - 0.1) * cb, DY + (DR - 0.1) * sb
        frame('trim', px, py, cb, sb, arch(1.7, DZ + 2.6, DZ + 6.6), arch(1.1, DZ + 2.9, DZ + 6.4), 0.45, d0=-0.1)
        K.relief('glass', px, py, cb, sb, -0.1, 0.12, arch(1.1, DZ + 2.9, DZ + 6.4))
        K.relief('trim', px, py, cb, sb, -0.1, 0.6, rect(1.9, DZ + 2.3, 0.3))
DOME = [(8.2, 0.0), (8.0, 2.4), (7.3, 5.0), (6.0, 7.4), (4.2, 9.4), (2.2, 10.7), (1.6, 11.0)]
OZ = DZ + 10.7
lathe('vlDome', MATS['dome'], [(r * S, z * S) for r, z in DOME], PL.p(DX, DY, OZ), segs=48, smooth=True)
for k in range(12):                                # the ribs standing proud
    a = 2 * math.pi * k / 12
    tube(f'vlDomeRib{k}', MATS['trim'], [PL.p(DX + (r + 0.2) * math.cos(a), DY + (r + 0.2) * math.sin(a), OZ + z) for r, z in DOME[:-1]], 0.45 * S)
LZ = OZ + 10.9
cylinder('vlLantern', MATS['honey2'], 1.6 * S, 3.6 * S, PL.p(DX, DY, LZ), segs=16)
for k in range(8):
    a = 2 * math.pi * k / 8
    c, s_ = math.cos(a), math.sin(a)
    cylinder(f'vlLanternColumn{k}', MATS['trim'], 0.22 * S, 3.6 * S, PL.p(DX + 1.8 * c, DY + 1.8 * s_, LZ), segs=8)
    b = a + math.pi / 8
    if seen(math.cos(b), math.sin(b)):
        K.relief('dark', DX + 1.58 * math.cos(b), DY + 1.58 * math.sin(b), math.cos(b), math.sin(b), -0.1, 0.12, arch(0.5, LZ + 0.6, LZ + 2.6, 6))
lathe('vlLanternCornice', MATS['trim'], [(1.7 * S, 0.0), (2.3 * S, 0.3 * S), (2.3 * S, 0.6 * S), (1.6 * S, 0.7 * S)], PL.p(DX, DY, LZ + 3.6), segs=16)
lathe('vlLanternCap', MATS['dome'], [(1.7 * S, 0.0), (1.4 * S, 0.9 * S), (0.6 * S, 1.8 * S), (0.2 * S, 2.3 * S)], PL.p(DX, DY, LZ + 4.3), segs=16, smooth=True)
lathe('vlLanternBall', MATS['gold'], [(0.0, 0.0), (0.35 * S, 0.15 * S), (0.38 * S, 0.5 * S), (0.0, 0.75 * S)], PL.p(DX, DY, LZ + 6.5), segs=12, smooth=True)
bar('vlCrossV', MATS['gold'], PL.p(DX, DY, LZ + 7.2), PL.p(DX, DY, LZ + 9.2), 0.18 * S)
bar('vlCrossH', MATS['gold'], PL.p(DX - 0.6, DY, LZ + 8.6), PL.p(DX + 0.6, DY, LZ + 8.6), 0.18 * S)

# ------------------------------------------------------------------ St Paul's: its nave, the tower, the belfry stage and the spire
SX, SY = 30.0, 31.0
K.box('honey2', 25.0, 34.6, 35.0, 43.0, TOP - 0.5, TOP + 14.0)
K.prism_x('honey2', 25.0, 35.0, [(34.6, TOP + 14.0), (43.0, TOP + 14.0), (38.8, TOP + 17.5)])
K.box('honey2', SX - 3.6, SY - 3.6, SX + 3.6, SY + 3.6, TOP - 0.5, TOP + 24.0)
TW = [(SX - 3.6, SY - 3.6), (SX + 3.6, SY - 3.6), (SX + 3.6, SY + 3.6), (SX - 3.6, SY + 3.6)]
K.band('trim', TW, TOP - 0.2, TOP + 1.2, 0.5)
K.band('trim', TW, TOP + 1.19, TOP + 1.4, 0.25)
for z in (TOP + 8.0, TOP + 16.0):
    K.string_course('trim', TW, z, out=0.5, h=0.5)
K.cornice('trim', TW, TOP + 24.0, out=1.1, h=1.0)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):         # its quoins, a door and windows on the faces seen
    fx, fy = SX + nx * 3.6, SY + ny * 3.6
    for s in (-1, 1):
        K.relief('trim', fx, fy, nx, ny, -0.05, 0.4, rect(0.8, TOP + 1.4, 21.6, s * 3.2))
    for zw in (TOP + 10.0, TOP + 18.0):
        frame('trim', fx, fy, nx, ny, arch(1.9, zw, zw + 3.0), arch(1.1, zw + 0.3, zw + 2.8), 0.45)
        K.relief('glass', fx, fy, nx, ny, -0.05, 0.1, arch(1.1, zw + 0.3, zw + 2.8))
        K.relief('trim', fx, fy, nx, ny, -0.05, 0.6, rect(2.1, zw - 0.3, 0.3))
    if ny < 0:
        frame('trim', fx, fy, nx, ny, arch(2.8, TOP, TOP + 3.2), arch(1.8, TOP, TOP + 2.9), 0.55)
        K.relief('door0', fx, fy, nx, ny, -0.05, 0.12, arch(1.8, TOP, TOP + 2.9))
BZ = TOP + 24.0                                    # the belfry stage: louvred openings between pilasters
K.box('honey2', SX - 3.1, SY - 3.1, SX + 3.1, SY + 3.1, BZ, BZ + 7.0)
BW = [(SX - 3.1, SY - 3.1), (SX + 3.1, SY - 3.1), (SX + 3.1, SY + 3.1), (SX - 3.1, SY + 3.1)]
K.cornice('trim', BW, BZ + 7.0, out=0.9, h=0.9)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    if not seen(nx, ny):
        continue
    fx, fy = SX + nx * 3.1, SY + ny * 3.1
    for s in (-1, 1):
        K.relief('trim', fx, fy, nx, ny, -0.05, 0.5, rect(0.8, BZ, 6.1, s * 2.7))
    frame('trim', fx, fy, nx, ny, arch(2.7, BZ + 0.8, BZ + 4.6), arch(1.8, BZ + 1.0, BZ + 4.5), 0.5)
    K.relief('dark', fx, fy, nx, ny, -0.05, 0.08, arch(1.8, BZ + 1.0, BZ + 4.5))
    for j in range(6):
        K.relief('honey2', fx, fy, nx, ny, -0.05, 0.3, rect(1.7, BZ + 1.3 + j * 0.62, 0.16))
TURN_S = Matrix.Translation(PL.p(SX, SY, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z') @ Matrix.Translation(-PL.p(SX, SY, 0.0))
lathe('vlSpireBase', MATS['trim'], [(3.0 * S, 0.0), (3.0 * S, 1.6 * S), (2.7 * S, 1.8 * S)], PL.p(SX, SY, BZ + 7.0), segs=8, matrix=TURN_S)
lathe('vlSpire', MATS['honey2'], [(2.7 * S, 0.0), (0.35 * S, 23.0 * S), (0.0, 23.6 * S)], PL.p(SX, SY, BZ + 8.8), segs=8, matrix=TURN_S)
for k in range(4):                                 # the lucarnes at the spire's foot
    a = math.pi / 2 * k - math.pi / 2
    c, s_ = math.cos(a), math.sin(a)
    if seen(c, s_):
        px, py = SX + 2.35 * c, SY + 2.35 * s_
        K.relief('honey2', px, py, c, s_, -0.6, 0.6, [(-0.7, BZ + 9.2), (0.7, BZ + 9.2), (0.7, BZ + 11.0), (0.0, BZ + 12.0), (-0.7, BZ + 11.0)])
        K.relief('dark', px, py, c, s_, -0.6, 0.68, arch(0.6, BZ + 9.5, BZ + 10.6, 6))
for z in (BZ + 15.0, BZ + 22.0):                   # bands up the spire
    r = 2.7 - 2.35 * (z - BZ - 8.8) / 23.0
    lathe(f'vlSpireBand{z:.0f}', MATS['trim'], [((r + 0.25) * S, 0.0), ((r + 0.25) * S, 0.45 * S), ((r - 0.3) * S, 0.5 * S)], PL.p(SX, SY, z), segs=8, matrix=TURN_S)
lathe('vlSpireBall', MATS['gold'], [(0.0, 0.0), (0.3 * S, 0.15 * S), (0.32 * S, 0.45 * S), (0.0, 0.65 * S)], PL.p(SX, SY, BZ + 32.2), segs=12, smooth=True)
bar('vlSpireCross', MATS['gold'], PL.p(SX, SY, BZ + 32.8), PL.p(SX, SY, BZ + 34.4), 0.16 * S)
bar('vlSpireCrossH', MATS['gold'], PL.p(SX - 0.5, SY, BZ + 33.8), PL.p(SX + 0.5, SY, BZ + 33.8), 0.16 * S)


# ------------------------------------------------------------------ the boats: a luzzu with its painted eye, a dgħajsa
def hull(name, x, y, ang, L, B, D, rise, colours, scale=1.7, posts=1.0):
    """A double-ended wooden hull lofted through its stations, open with its floor inside: its sheer
    rising to the ends, painted strakes along its sides, the gunwale, thwarts, the stem and stern
    posts. Returns its frame and the hull's shape, for things painted on its sides."""
    m = Matrix.Translation(PL.p(x, y, 0.0)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Scale(scale, 4)
    hull_col, band1, band2, rail = colours
    sts = [-0.97 + 1.94 * k / 20 for k in range(21)]

    def sheer(t):
        return 0.55 + rise * t ** 4

    def half(t):
        return B / 2 * max(0.02, 1 - t * t) ** 0.55

    def keel(t):
        return -D * (1 - 0.45 * t * t)
    rings_ = []
    for t in sts:
        b, zg, zk = half(t), sheer(t), keel(t)
        o1, o2, zf = min(0.1, b * 0.35), min(0.2, b * 0.6), zg - min(0.5, 0.45 * (zg - zk))
        pts = [(b * math.cos(math.pi * j / 8), zg - (zg - zk) * math.sin(math.pi * j / 8)) for j in range(9)]
        pts += [(-b + o1, zg), (-b + o2, zf), (0.0, zf - 0.04), (b - o2, zf), (b - o1, zg)]
        rings_.append([m @ Vector((t * L / 2 * S, v * S, z * S)) for v, z in pts])
    loft(f'{name}Hull', hull_col, rings_, cap=True, smooth=True)
    for side in (-1, 1):
        for mat_, dz, r in ((band1, -0.2, 0.1), (band2, -0.42, 0.09), (rail, 0.03, 0.11)):
            tube(f'{name}Strake{side}{dz}', mat_, [m @ Vector((t * L / 2 * S, side * (half(t) + 0.02) * S, (sheer(t) + dz) * S)) for t in sts[1:-1]], r * S * scale)
    for k in (-0.4, 0.0, 0.4):                     # the thwarts
        b = half(k) - 0.12
        bm_ = bmesh.new()
        bmesh.ops.create_cube(bm_, size=1.0, matrix=m @ Matrix.Translation((k * L / 2 * S, 0.0, (sheer(k) - 0.22) * S)) @ Matrix.Diagonal((0.4 * S, 2 * b * S, 0.1 * S, 1)))
        finish(f'{name}Thwart{k}', bm_, rail, smooth_sides=False)
    for e in (-1, 1):                              # the stem and stern posts
        t = e * 0.97
        bm_ = bmesh.new()
        bmesh.ops.create_cube(bm_, size=1.0, matrix=m @ Matrix.Translation((t * L / 2 * S, 0.0, (sheer(t) + posts * 0.5 - 0.2) * S)) @ Matrix.Rotation(-e * 0.12, 4, 'Y') @ Matrix.Diagonal((0.24 * S, 0.22 * S, (posts + 0.4) * S, 1)))
        finish(f'{name}Post{e}', bm_, band2, smooth_sides=False)
    return m, half, sheer, keel


m, half, sheer, keel = hull('vlLuzzu', -6.0, -36.0, 0.35, 8.4, 2.7, 1.0, 0.9, (MATS['gal2'], MATS['gal3'], MATS['gal1'], MATS['gal0']))
t = 0.74
ze = sheer(t) - 0.62                               # the eye of Osiris on its bow, on the hull's side
sn = (sheer(t) - ze) / (sheer(t) - keel(t))
ye = half(t) * math.sqrt(1 - sn * sn)
for side in (-1, 1):
    eye = m @ Matrix.Translation((t * 4.2 * S, side * (ye - 0.02) * S, ze * S)) @ Matrix.Rotation(-side * math.pi / 2, 4, 'X')
    lathe(f'vlLuzzuEye{side}', M['white'], [(0.0, 0.0), (0.38 * S, 0.0), (0.38 * S, 0.08 * S), (0.0, 0.08 * S)], (0, 0, 0), segs=16, matrix=eye @ Matrix.Diagonal((1.5, 1.0, 1.0, 1.0)))
    lathe(f'vlLuzzuPupil{side}', M['hair'], [(0.0, 0.0), (0.17 * S, 0.0), (0.17 * S, 0.14 * S), (0.0, 0.14 * S)], (0, 0, 0), segs=12, matrix=eye)
hull('vlDghajsa', 21.0, -31.0, -0.45, 7.2, 1.8, 0.75, 0.5, (MATS['gal1'], MATS['gal3'], MATS['gal2'], MATS['gal0']), posts=1.6)

# ------------------------------------------------------------------ people on the walls
spots = [(-30.0, 2.5, TOP), (-14.0, 2.6, TOP), (4.0, 2.4, TOP), (12.0, 3.0, TOP), (26.0, 2.5, TOP), (-36.0, -6.0, TOP), (31.0, -6.0, TOP), (-52.0, 3.0, TOP),
         (48.0, 3.0, TOP), (-3.0, 3.2, TOP), (-19.0, 24.0, TOP), (19.0, 24.0, TOP), (5.0, 25.0, TOP), (47.0, 24.5, TOP)]
K.people(spots, PL.people_scale(1.5), seed=1566)
K.build(MATS, 'vl')

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('valletta')
