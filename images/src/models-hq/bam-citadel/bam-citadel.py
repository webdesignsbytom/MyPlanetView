# Arg-e Bam in the high-quality look (hq.py), laid out in metres: the mud-brick town inside its battered
# crenellated walls with round towers, the twin-towered gate in the south wall and the bazaar street
# running from it to the citadel; the town's houses of mud brick with flat roofs, barrel vaults, little
# domes and wind catchers, and the mosque's dome; at the north the citadel rising in battered tiers, each
# ringed with crenels and round towers, to the governor's quarters on top, the Chahar Fasl with its
# arched loggia and the tall round watchtower; the ramp climbing to the citadel's gate; date palms in the
# groves outside the walls, and visitors in the street.
# Run: blender -b --factory-startup -P bam-citadel.py -- bam-citadel-1024.png 1024 bam-citadel.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(43277)
M['bmGround'] = material('bmGround', '#c4aa82', 0.92, vary='#b39a72', vary_scale=5, bump=0.25, bump_scale=300)
M['bmMud'] = material('bmMud', '#c69a69', 0.95, vary='#b28456', vary_scale=14, bump=0.6, bump_scale=260)
M['bmMudLight'] = material('bmMudLight', '#d3ab7c', 0.95, vary='#c0966a', vary_scale=14, bump=0.55, bump_scale=260)
M['bmMudDark'] = material('bmMudDark', '#b5865a', 0.95, vary='#a2744b', vary_scale=14, bump=0.6, bump_scale=260)
M['bmStreet'] = material('bmStreet', '#dcc39d', 0.92, vary='#cfb58e', vary_scale=6, bump=0.2, bump_scale=300)
M['bmPalm'] = material('bmPalm', '#5f8a3b', 0.8, vary='#4f7a32', vary_scale=14, bump=0.3, bump_scale=90)
M['bmTile'] = material('bmTile', '#3f8aa0', 0.45, vary='#357a90', vary_scale=20)
bpy.data.objects['turf'].data.materials[0] = M['bmGround']

S = 0.0198              # metres to the tile's units
CX0, CY0 = 0.0, -1.0
RC = (PLINTH_R - 0.006) / S
XW, YS, YN = 52.0, -37.0, 33.0        # the town wall's line
CY = 15.0                             # the citadel's middle


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
MU, ML, MD, ST = (bmesh.new() for _ in range(4))


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def obox(bm, cx, cy, ang, w, d, z0, z1):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def wall(bm, ax, ay, bx, by, t, z0, h, bat=0.6, crenels=True):
    """A battered wall along A-B, its outer side on the left of A->B, crenels on its top."""
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    nx, ny = -ty, tx
    out = [(-t / 2 - bat, z0), (t / 2 + bat, z0), (t / 2, z0 + h), (-t / 2, z0 + h)]
    add_prism(bm, [bm.verts.new(P(ax + nx * u, ay + ny * u, z)) for u, z in out], [bm.verts.new(P(bx + nx * u, by + ny * u, z)) for u, z in out])
    if crenels:
        n = int(L // 1.35)
        for i in range(n):
            u = (L - n * 1.35) / 2 + 1.35 * (i + 0.5)
            obox(ML, ax + tx * u + nx * (t / 2 - 0.3), ay + ty * u + ny * (t / 2 - 0.3), math.atan2(ty, tx), 0.75, 0.55, z0 + h, z0 + h + 1.0)


def round_tower(x, y, z0, r, h, name):
    lathe(name, M['bmMud'], [(u * S, v * S) for u, v in ((r * 1.14, 0.0), (r, h), (r * 1.08, h), (r * 1.08, h + 0.5), (r * 0.9, h + 0.5), (r * 0.9, h - 0.3))],
          P(x, y, z0), segs=28)
    for k in range(10):
        a = 2 * math.pi * k / 10
        obox(ML, x + r * 0.99 * math.cos(a), y + r * 0.99 * math.sin(a), a + math.pi / 2, 0.8, 0.5, z0 + h + 0.5, z0 + h + 1.5)


WIN = []


def win(x, y, z0, w, h, nx, ny, shape='rect'):
    q = P(x, y, z0)
    WIN.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def vault(bm, x0, y0, x1, y1, z, along='x', rise=None):
    """A barrel vault roof over a rectangle."""
    if along == 'x':
        half = (y1 - y0) / 2
        rise = rise or half * 0.8
        out = [(y0 + half - half * math.cos(math.pi * k / 10), z + rise * math.sin(math.pi * k / 10)) for k in range(11)]
        add_prism(bm, [bm.verts.new(P(x0, y, zz)) for y, zz in out], [bm.verts.new(P(x1, y, zz)) for y, zz in out])
    else:
        half = (x1 - x0) / 2
        rise = rise or half * 0.8
        out = [(x0 + half - half * math.cos(math.pi * k / 10), z + rise * math.sin(math.pi * k / 10)) for k in range(11)]
        add_prism(bm, [bm.verts.new(P(x, y0, zz)) for x, zz in out], [bm.verts.new(P(x, y1, zz)) for x, zz in out])


def dome(name, x, y, z, r, h, mat='bmMudLight'):
    lathe(name, M[mat], [(r * S, 0.0)] + [(r * S * math.cos(t), h * S * math.sin(t)) for t in [math.pi / 2 * k / 9 for k in range(1, 10)]], P(x, y, z), segs=24, smooth=True)


# ------------------------------------------------------------------ the town wall, its towers and the south gate
CORNERS = [(-XW, YS), (XW, YS), (XW, YN), (-XW, YN)]
for (ax, ay), (bx, by) in zip(CORNERS, CORNERS[1:] + CORNERS[:1]):
    if ay == YS and by == YS:                                                    # the south wall, open at the gate
        wall(MU, ax, ay, -4.5, ay, 3.0, 0.0, 8.0)
        wall(MU, 4.5, ay, bx, by, 3.0, 0.0, 8.0)
    else:
        wall(MU, ax, ay, bx, by, 3.0, 0.0, 8.0)
TW = 0
for (ax, ay), (bx, by) in zip(CORNERS, CORNERS[1:] + CORNERS[:1]):
    L = math.hypot(bx - ax, by - ay)
    n = max(2, round(L / 17.0))
    for i in range(n):
        x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
        if ay == YS and by == YS and abs(x) < 12.0:
            continue
        if (x / 30.5) ** 2 + ((y - CY) / 21.5) ** 2 < 1.0:
            continue
        round_tower(x, y, 0.0, 3.0, 10.0, f'tower{TW}')
        TW += 1
for sx in (-1, 1):                                                               # the gate's twin towers
    round_tower(sx * 6.5, YS - 0.5, 0.0, 4.0, 13.0, f'gateTower{sx}')
box3(MU, -5.0, YS - 2.0, 5.0, YS + 2.0, 0.0, 11.0)
for i in range(6):
    obox(ML, -3.75 + i * 1.5, YS - 1.7, 0.0, 0.75, 0.55, 11.0, 12.0)
win(0.0, YS - 2.02, 0.0, 3.6, 6.2, 0.0, -1.0, 'pointed')
box3(ML, -2.6, YS - 2.4, 2.6, YS - 2.0, 7.0, 7.6)
win(0.0, YS - 2.42, 8.0, 1.0, 1.6, 0.0, -1.0, 'pointed')

# ------------------------------------------------------------------ the citadel in its tiers
N = 120


def ring(a, b, cy, z, cx=0.0):
    return [P(cx + a * math.cos(2 * math.pi * k / N), cy + b * math.sin(2 * math.pi * k / N), z) for k in range(N)]


def crenel_ring(a, b, cy, z, step=1.35):
    per = 2 * math.pi * math.sqrt((a * a + b * b) / 2)
    n = int(per // step)
    for k in range(n):
        t = 2 * math.pi * k / n
        x, y = a * math.cos(t), cy + b * math.sin(t)
        if abs(x) < 3.0 and y < cy:
            continue
        obox(ML, x, y, math.atan2(b * math.cos(t), -a * math.sin(t)), 0.75, 0.55, z, z + 1.0)


TIERS = [(27.0, 18.0, CY, 0.0, 10.0), (17.5, 11.5, CY + 4.0, 10.0, 19.5), (10.5, 7.5, CY + 6.5, 19.5, 26.0)]
for i, (a, b, cy, z0, z1) in enumerate(TIERS):
    bat = 1.6 if i < 2 else 0.8
    loft(f'tier{i}', M['bmMudDark' if i == 0 else 'bmMud'], [ring(a + bat, b + bat, cy, z0 - 0.3), ring(a, b, cy, z1)], smooth=True)
    crenel_ring(a - 0.3, b - 0.3, cy, z1)
    nt = (9, 6, 0)[i]
    for k in range(nt):
        t = 2 * math.pi * (k + 0.5) / nt
        x, y = (a + 0.6) * math.cos(t), cy + (b + 0.6) * math.sin(t)
        if abs(x) < 6.0 and y < cy:
            continue
        round_tower(x, y, z0, 2.8, z1 - z0 + 2.0, f'citadelTower{i}{k}')
box3(MU, -3.6, CY - 21.4, 3.6, CY - 17.0, 0.0, 9.0)                              # the citadel's lower gate
for i in range(5):
    obox(ML, -2.8 + i * 1.4, CY - 21.1, 0.0, 0.75, 0.55, 9.0, 10.0)
win(0.0, CY - 21.42, 0.0, 2.8, 4.8, 0.0, -1.0, 'pointed')
for sx in (-1, 1):
    round_tower(sx * 5.4, CY - 20.4, 0.0, 2.6, 11.5, f'citadelGate{sx}')
for x in (-21.0, -14.0, 14.0, 21.0):                                             # slits in the tiers' fronts
    yy = CY - 18.85 * math.sqrt(max(0.0, 1 - (x / 27.85) ** 2))
    win(x, yy - 0.06, 4.5, 0.45, 1.9, 0.0, -1.0)
for x in (-11.0, -6.0, 6.0, 11.0):
    yy = CY + 4.0 - 12.5 * math.sqrt(max(0.0, 1 - (x / 18.5) ** 2))
    win(x, yy - 0.06, 13.5, 0.55, 2.2, 0.0, -1.0, 'pointed')
# the ramp up the second tier's face, with its parapet
RAMP = [(-14.0, CY - 5.0, 10.0), (-2.0, CY - 7.4, 19.5)]
for (x0, y0, z0), (x1, y1, z1) in zip(RAMP, RAMP[1:]):
    add_prism(MU, [MU.verts.new(P(x0, y0 + v, z)) for v, z in ((-1.3, z0 - 3.0), (1.3, z0 - 3.0), (1.3, z0), (-1.3, z0))],
              [MU.verts.new(P(x1, y1 + v, z)) for v, z in ((-1.3, z1 - 3.0), (1.3, z1 - 3.0), (1.3, z1), (-1.3, z1))])
    add_prism(ML, [ML.verts.new(P(x0, y0 + v, z)) for v, z in ((-1.3, z0), (-0.8, z0), (-0.8, z0 + 1.0), (-1.3, z0 + 1.0))],
              [ML.verts.new(P(x1, y1 + v, z)) for v, z in ((-1.3, z1), (-0.8, z1), (-0.8, z1 + 1.0), (-1.3, z1 + 1.0))])
# on the first tier: barracks and stables
for x0, y0, x1, y1 in ((-25.0, 10.0, -20.5, 20.0), (20.5, 9.0, 25.0, 19.0)):
    box3(MD, x0, y0, x1, y1, 10.0, 13.6)
    vault(MU, x0, y0, x1, y1, 13.6, along='y' if y1 - y0 > x1 - x0 else 'x', rise=1.2)
# on the second: the governor's quarters, the Chahar Fasl and the watchtower
box3(MU, -7.0, CY - 5.5, 7.0, CY - 2.3, 19.5, 23.2)                              # the governor's quarters
for i in range(10):
    obox(ML, -6.3 + i * 1.4, CY - 5.25, 0.0, 0.75, 0.5, 23.2, 24.0)
for x in (-4.5, -1.5, 1.5, 4.5):
    win(x, CY - 5.52, 20.3, 1.2, 2.0, 0.0, -1.0, 'pointed')

box3(ML, -4.5, CY + 5.0, 4.5, CY + 13.0, 26.0, 33.0)                            # the Chahar Fasl
box3(MU, -4.9, CY + 4.6, 4.9, CY + 13.4, 33.0, 33.6)
for i in range(4):                                                               # its loggia's piers
    for j in range(4):
        if 0 < i < 3 and 0 < j < 3:
            continue
        box3(ML, -4.5 + i * 2.6, CY + 5.0 + j * 2.4, -3.6 + i * 2.6, CY + 5.9 + j * 2.4, 33.6, 37.0)
box3(MU, -4.9, CY + 4.6, 4.9, CY + 13.4, 37.0, 37.8)
box3(ML, -4.9, CY + 4.6, 4.9, CY + 4.9, 37.8, 38.6)
box3(ML, -4.9, CY + 13.1, 4.9, CY + 13.4, 37.8, 38.6)
box3(ML, -4.9, CY + 4.6, -4.6, CY + 13.4, 37.8, 38.6)
box3(ML, 4.6, CY + 4.6, 4.9, CY + 13.4, 37.8, 38.6)
for x in (-2.6, 0.0, 2.6):
    win(x, CY + 4.98, 28.0, 1.1, 2.6, 0.0, -1.0, 'pointed')
box3(MD, -3.7, CY + 5.6, 3.7, CY + 12.4, 33.6, 36.8)
lathe('watchtower', M['bmMudLight'], [(u * S, v * S) for u, v in ((2.6, 0.0), (2.1, 18.0), (2.5, 18.0), (2.5, 19.4), (2.0, 19.4), (2.0, 19.0))],
      P(8.5, CY + 10.0, 19.5), segs=28)

for k in range(9):
    a = 2 * math.pi * k / 9
    obox(ML, 8.5 + 2.15 * math.cos(a), CY + 10.0 + 2.15 * math.sin(a), a + math.pi / 2, 0.7, 0.45, 38.9, 39.8)
win(8.5, CY + 10.0 - 2.25, 33.0, 0.5, 1.8, 0.0, -1.0, 'pointed')
win(8.5 - 2.25, CY + 10.0, 33.0, 0.5, 1.8, -1.0, 0.0, 'pointed')

# ------------------------------------------------------------------ the bazaar street, the mosque, the town's houses


def in_citadel(x, y, m=0.0):
    return (x / (27.0 + 1.6 + m)) ** 2 + ((y - CY) / (18.0 + 1.6 + m)) ** 2 < 1.0


box3(ST, -3.2, YS + 1.5, 3.2, CY - 18.5, 0.0, 0.08)
for sx in (-1, 1):                                                               # the bazaar's shops along the street
    for k in range(8):
        y0 = YS + 3.0 + k * 4.4
        if y0 + 4.0 > CY - 19.5:
            break
        x0, x1 = sorted((sx * 3.4, sx * 7.6))
        box3(MU, x0, y0, x1, y0 + 4.0, 0.0, 4.2)
        dome(f'bazaarDome{sx}{k}', (x0 + x1) / 2, y0 + 2.0, 4.2, 1.7, 1.3)
        win(sx * 3.38, y0 + 2.0, 0.0, 1.6, 2.4, -sx, 0.0, 'pointed')
box3(MU, -24.0, -22.0, -12.0, -10.0, 0.0, 5.2)                                   # the mosque
box3(ML, -21.5, -21.0, -14.5, -11.0, 5.2, 5.4)
box3(MU, -19.5, -10.0, -16.5, -7.0, 0.0, 8.0)
dome('mosqueDome', -18.0, -16.0, 5.2, 3.6, 3.6, 'bmMudLight')
dome('mosqueDomeTile', -18.0, -16.0, 8.75, 0.6, 0.9, 'bmTile')
win(-18.0, -22.02, 0.0, 2.8, 4.4, 0.0, -1.0, 'pointed')
HOUSES = []
for gx in range(-9, 10):
    for gy in range(-7, 8):
        x, y = gx * 5.6 + rng.uniform(-0.7, 0.7), gy * 5.6 + rng.uniform(-0.7, 0.7) - 2.0
        w, d = rng.uniform(4.0, 5.2), rng.uniform(4.0, 5.2)
        if abs(x) > XW - 4.0 - w / 2 or y < YS + 3.5 or y > YN - 3.5:
            continue
        if abs(x) < 8.5 + w / 2 or in_citadel(x, y, 2.5):
            continue
        if -26.5 < x < -9.5 and -24.0 < y < -4.5:
            continue
        if rng.random() < 0.1:
            continue
        HOUSES.append((x, y, w, d))
for n, (x, y, w, d) in enumerate(HOUSES):
    h = rng.uniform(3.2, 6.0)
    bm_ = (MU, MD, ML)[n % 3]
    box3(bm_, x - w / 2, y - d / 2, x + w / 2, y + d / 2, 0.0, h)
    roof = rng.random()
    if roof < 0.35:
        vault(MU if bm_ is not MU else MD, x - w / 2, y - d / 2, x + w / 2, y + d / 2, h, along='x' if rng.random() < 0.5 else 'y', rise=1.1)
    elif roof < 0.5:
        dome(f'houseDome{n}', x, y, h, min(w, d) * 0.42, min(w, d) * 0.36)
    else:
        for (ax, ay, bx, by) in ((x - w / 2, y - d / 2, x + w / 2, y - d / 2 + 0.3), (x - w / 2, y + d / 2 - 0.3, x + w / 2, y + d / 2),
                                 (x - w / 2, y - d / 2, x - w / 2 + 0.3, y + d / 2), (x + w / 2 - 0.3, y - d / 2, x + w / 2, y + d / 2)):
            box3(ML, ax, ay, bx, by, h, h + 0.6)
    if rng.random() < 0.16:                                                      # a wind catcher
        box3(ML, x + w / 2 - 1.8, y - d / 2 + 0.3, x + w / 2 - 0.3, y - d / 2 + 1.8, h, h + 3.2)
        for k in range(2):
            win(x + w / 2 - 1.05, y - d / 2 + 0.28, h + 1.4, 0.3, 1.4, 0.0, -1.0) if k == 0 else win(x + w / 2 - 0.28, y - d / 2 + 1.05, h + 1.4, 0.3, 1.4, 1.0, 0.0)
    win(x, y - d / 2 - 0.02, 0.0, 1.0, 2.0, 0.0, -1.0, 'pointed')

# ------------------------------------------------------------------ palm groves outside the walls
FRONDS = []
PALMS = []
for _ in range(4000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 3.5 or len(PALMS) >= 40:
        continue
    if -XW - 6.0 < x < XW + 6.0 and YS - 6.0 < y < YN + 6.0:
        continue
    if abs(x) < 15.0 and y < YS:
        continue
    if any(math.hypot(x - a, y - b) < 4.4 for a, b in PALMS):
        continue
    PALMS.append((x, y))
for k, (x, y) in enumerate(PALMS):
    h = rng.uniform(7.0, 10.5)
    lx, ly = rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8)
    tube(f'palm{k}', M['trunk'], [P(x, y, 0.0), P(x + lx * 0.4, y + ly * 0.4, h * 0.5), P(x + lx, y + ly, h)], 0.3 * S)
    top = P(x + lx, y + ly, h)
    for j in range(11):
        a = 2 * math.pi * j / 11 + rng.uniform(-0.2, 0.2)
        for t in (0.2, 0.4, 0.6, 0.8, 1.0):
            FRONDS.append(((top.x + math.cos(a) * 3.6 * t * S, top.y + math.sin(a) * 3.6 * t * S, top.z - (2.8 * t * t - 0.4) * S), (0.75 - 0.45 * t) * S, 0.42))

blob_cloud('fronds', M['bmPalm'], FRONDS, subdivisions=1)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-2.4, 2.4), rng.uniform(YS + 2.0, CY - 20.0), 0.0) for _ in range(9)]
SPOTS += [(rng.uniform(-12.0, 12.0), rng.uniform(YS - 12.0, YS - 5.0), 0.0) for _ in range(7)]
SPOTS += [(rng.uniform(-14.0, 14.0), rng.uniform(CY - 12.0, CY - 9.0), 10.0) for _ in range(4)]
for k, (x, y, z) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

windows('openings', M['shadow'], WIN, depth=0.004)
finish('mud', MU, M['bmMud'], smooth_sides=False)
finish('mudLight', ML, M['bmMudLight'], smooth_sides=False)
finish('mudDark', MD, M['bmMudDark'], smooth_sides=False)
finish('street', ST, M['bmStreet'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')

for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bam-citadel')
