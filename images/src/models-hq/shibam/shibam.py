# Shibam in the high-quality look (hq.py), laid out in metres (the town drawn far smaller, with fewer and
# slimmer towers): "the Manhattan of the desert", its mud-brick tower houses five to nine storeys tall
# packed along narrow lanes on a low mound, their walls leaning in a little as they rise, rows of small
# windows in white frames, the upper storeys whitewashed and crowned with white parapets; the great mosque's
# white minaret among them; the mud wall round the town with its corner bastions, the gatehouse in the
# south wall and the sultan's palace beside it; the road out across the floor of Wadi Hadramaut through
# the date palms and the green fields, and the layered sandstone cliffs behind; people.
# Run: blender -b --factory-startup -P shibam.py -- shibam-1024.png 1024 shibam.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(1532)
M['shSand'] = material('shSand', '#d2b78c', 0.95, vary='#c4a77b', vary_scale=9, bump=0.25, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['shSand']
M['shRock'] = banded(material('shRock', '#b98a5c', 0.9, vary='#a5774c', vary_scale=6, bump=0.5, bump_scale=60), 'Z', 9.0, 0.8)
M['shCap'] = material('shCap', '#a9825c', 0.9, vary='#9c774f', vary_scale=8, bump=0.4, bump_scale=120)
M['shMud'] = material('shMud', '#a67a51', 0.9, vary='#9a6f48', vary_scale=40, bump=0.3, bump_scale=260)
M['shMud2'] = material('shMud2', '#b88d61', 0.9, vary='#ab8156', vary_scale=40, bump=0.3, bump_scale=260)
M['shLime'] = material('shLime', '#f1ede2', 0.75, vary='#e6e1d3', vary_scale=40, bump=0.15, bump_scale=260)
M['shWood'] = material('shWood', '#6b4a32', 0.8)
M['shField'] = material('shField', '#7fa046', 0.9, vary='#6c9039', vary_scale=20, bump=0.35, bump_scale=220)
M['shPalm'] = material('shPalm', '#5f8a3a', 0.8, vary='#4f7a30', vary_scale=14, bump=0.3, bump_scale=90)
M['shRoad'] = material('shRoad', '#bfa47c', 0.95, vary='#b2976f', vary_scale=20, bump=0.2, bump_scale=300)

S = 0.03                # metres to the tile's units
CX0, CY0 = 0.0, 5.0
RC = (PLINTH_R - 0.006) / S
L = 0.6
AC = 30.0                # the cliff's foot, measured away from the camera


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def cam(x, y):
    """(right, away) as the camera sees them, before the turn R."""
    return 0.707 * ((x - CX0) - (y - CY0)), 0.707 * ((x - CX0) + (y - CY0))


def world(r, a):
    return CX0 + 0.707 * (r + a), CY0 + 0.707 * (a - r)


def cliff_edge(r, k=0):
    return AC - 0.0045 * r * r + 0.8 * math.sin(r / 6.0 + 0.5 * k) + 0.4 * math.sin(r / 2.6 + 1.1 * k)


def H(x, y):
    r, a = cam(x, y)
    return L + 3.5 * smoothstep(cliff_edge(r) - 7.0, cliff_edge(r) + 0.5, a)


def ground(z, nz, x, y):
    return 0


land = terrain('wadi', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S * (1.0 - smoothstep(1.30, 1.49, math.hypot(xs, ys))),
               [M['shSand']], ground, rings=100, segs=300)
M['shRock2'] = material('shRock2', '#c99c6c', 0.9, vary='#b98d5f', vary_scale=6, bump=0.5, bump_scale=60)
LAYERS = [(0.0, 3.5), (0.3, 3.0), (0.6, 3.6), (2.2, 1.2), (2.5, 3.4), (2.8, 3.0), (4.6, 1.2), (4.9, 3.2), (6.8, 1.2)]
z = L - 0.6
for k, (back, h) in enumerate(LAYERS):                                     # the escarpment, layer on layer of sandstone
    Rm = (PLINTH_R - 0.02 - 0.004 * k) / S
    inside = [(r, cliff_edge(r, k) + back) for r in [-Rm + 0.5 * i for i in range(int(4 * Rm) + 1)]]
    inside = [(r, a) for r, a in inside if r * r + a * a < Rm * Rm]
    t0, t1 = math.atan2(inside[-1][1], inside[-1][0]), math.atan2(inside[0][1], inside[0][0])
    if t1 < t0:
        t1 += 2 * math.pi
    arc = [(Rm * math.cos(t0 + (t1 - t0) * i / 60), Rm * math.sin(t0 + (t1 - t0) * i / 60)) for i in range(1, 60)]
    poly = [world(r, a) for r, a in inside + arc]
    mat = M['shCap'] if k == len(LAYERS) - 1 else (M['shRock'] if k % 2 else M['shRock2'])
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x, y, z)) for x, y in poly], [bm.verts.new(P(x, y, z + h)) for x, y in poly])
    finish(f'stratum{k}', bm, mat, smooth_sides=False)
    z += h
BEFORE = set(bpy.data.objects)
MUD, MUD2, LIME, WOOD = (bmesh.new() for _ in range(4))
DARK = []


def prism(bm, pts, z0, z1, shrink=1.0):
    cx = sum(x for x, y in pts) / len(pts)
    cy = sum(y for x, y in pts) / len(pts)
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts],
              [bm.verts.new(P(cx + (x - cx) * shrink, cy + (y - cy) * shrink, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1, shrink=1.0):
    prism(bm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, shrink)


def dark(x, y, z, w, h, nrm, shape='rect'):
    q = P(x, y, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, nrm, shape))


ZM = L + 1.2                                                             # the town's mound
TX0, TX1, TY0, TY1 = -22.0, 22.0, -17.0, 15.0
slab('mound', M['shMud2'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in [(TX0 - 1.0, TY0 - 1.0), (TX1 + 1.0, TY0 - 1.0), (TX1 + 1.0, TY1 + 1.0), (TX0 - 1.0, TY1 + 1.0)]],
     G + (L - 0.3) * S, G + ZM * S, margin=0.05)
slab('lanes', M['shRoad'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]], G + (ZM - 0.05) * S, G + (ZM + 0.04) * S, margin=0.05)


def tower(x0, y0, x1, y1, top, bm=None):
    """A tower house: mud walls leaning in as they rise, the upper storeys whitewashed, rows of small
    windows on the faces towards the lanes, a white parapet with its corners raised."""
    bm = bm or (MUD if rng.random() < 0.55 else MUD2)
    h = top - ZM
    sh = 1.0 - 0.0035 * h
    zw = top - rng.uniform(1.6, 5.0) if rng.random() < 0.7 else top
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box(bm, x0, y0, x1, y1, ZM - 0.2, zw, 1.0 - 0.0035 * (zw - ZM))
    w0, d0 = (x1 - x0) * (1.0 - 0.0035 * (zw - ZM)), (y1 - y0) * (1.0 - 0.0035 * (zw - ZM))
    if zw < top:
        box(LIME, cx - w0 / 2, cy - d0 / 2, cx + w0 / 2, cy + d0 / 2, zw, top, sh / (1.0 - 0.0035 * (zw - ZM)))
    wt, dt = (x1 - x0) * sh, (y1 - y0) * sh
    for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):   # the parapet, its corners raised
        xa, ya, xb, yb = cx + ax * wt / 2, cy + ay * dt / 2, cx + bx * wt / 2, cy + by * dt / 2
        th = 0.35
        nx, ny = (0, -1) if ay == by == -1 else (1, 0) if ax == bx == 1 else (0, 1) if ay == by == 1 else (-1, 0)
        pts = [(xa, ya), (xb, yb), (xb - nx * th, yb - ny * th), (xa - nx * th, ya - ny * th)]
        prism(LIME, pts, top, top + 1.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(LIME, cx + sx * wt / 2 - (0.6 if sx > 0 else 0.0), cy + sy * dt / 2 - (0.6 if sy > 0 else 0.0),
                cx + sx * wt / 2 + (0.0 if sx > 0 else 0.6), cy + sy * dt / 2 + (0.0 if sy > 0 else 0.6), top + 1.0, top + 1.7)
    nfl = int((top - ZM - 3.0) / 3.1)
    for face in ((0, -1), (-1, 0)):
        ln = (x1 - x0) if face[1] else (y1 - y0)
        n = max(1, int(ln / 1.9))
        for j in range(nfl):
            z = ZM + 3.0 + 3.1 * j
            s_ = 1.0 - 0.0035 * (z - ZM)
            for i in range(n):
                t = -ln / 2 + ln * (i + 0.5) / n
                if face[1]:
                    x, y = cx + t * s_, cy - (y1 - y0) * s_ / 2
                else:
                    x, y = cx - (x1 - x0) * s_ / 2, cy + t * s_
                if rng.random() < 0.85:
                    dark(x, y, z, 0.6, 0.9 if j % 3 else 1.2, face)
                    if z > zw - 0.3:
                        continue
                    q = P(x, y, z - 0.15)
                    DARKF.append((q.x, q.y, q.z, 0.9 * S, (1.3 if j % 3 else 1.6) * S, face, 'rect'))
        if face == (0, -1):
            dark(cx, y0 - 0.02, ZM, 1.0, 1.9, face, 'round')
    TOWERS.append((x0, y0, x1, y1))


TOWERS, DARKF = [], []
GXW = 6.6
MOSQUE = (4.0, -2.0, 14.0, 6.0)
PALACE = (-14.0, -16.5, -3.0, -9.0)
xs = [TX0 + 0.8 + GXW * i for i in range(7)]
ys = [TY0 + 0.8 + GXW * j for j in range(5)]
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        w, d = rng.uniform(4.6, 5.8), rng.uniform(4.6, 5.8)
        xa, ya = x + rng.uniform(0.0, GXW - 0.9 - w), y + rng.uniform(0.0, GXW - 0.9 - d)
        xb, yb = min(xa + w, TX1 - 0.6), min(ya + d, TY1 - 0.6)
        if any(not (xb < a - 0.8 or xa > c + 0.8 or yb < b - 0.8 or ya > dd + 0.8) for a, b, c, dd in (MOSQUE, PALACE)):
            continue
        if abs((xa + xb) / 2) < 2.4 and ya < TY0 + 6.0:
            continue
        edge = min(i, j, len(xs) - 1 - i, len(ys) - 1 - j)
        top = ZM + rng.uniform(16.0, 21.0) + 3.0 * min(edge, 2) + rng.uniform(0, 3.0)
        tower(xa, ya, xb, yb, top)
for k in range(8):                                                       # a few half-towers squeezed in along the lanes
    x, y = rng.uniform(TX0 + 2, TX1 - 6), rng.uniform(TY0 + 3, TY1 - 6)
    if any(not (x + 3.2 < a - 0.6 or x > c + 0.6 or y + 3.2 < b - 0.6 or y > dd + 0.6) for a, b, c, dd in TOWERS + [MOSQUE, PALACE]):
        continue
    tower(x, y, x + 3.2, y + 3.2, ZM + rng.uniform(9.0, 13.0))

# ------------------------------------------------------------------ the great mosque and its minaret
mx0, my0, mx1, my1 = MOSQUE
box(LIME, mx0, my0, mx1, my1, ZM - 0.2, ZM + 6.5)
for k in range(int((mx1 - mx0) / 1.2)):
    x = mx0 + 0.3 + 1.2 * k
    box(LIME, x, my0, x + 0.55, my0 + 0.35, ZM + 6.5, ZM + 7.3)
for k in range(5):
    dark(mx0 + 1.2 + 1.9 * k, my0 - 0.02, ZM + 0.6, 1.2, 3.2, (0, -1), 'round')
dark(mx0 - 0.02, (my0 + my1) / 2, ZM + 0.6, 1.4, 3.4, (-1, 0), 'round')
MX, MY = mx0 + 1.8, my1 - 1.8
lathe('minaret', M['shLime'], [(1.5 * S, 0.0), (1.4 * S, 18.0 * S), (1.9 * S, 18.4 * S), (1.9 * S, 19.0 * S), (1.15 * S, 19.2 * S), (1.1 * S, 23.0 * S),
                                (1.4 * S, 23.3 * S), (1.4 * S, 23.7 * S), (0.85 * S, 23.9 * S), (0.85 * S, 25.4 * S), (0.95 * S, 25.6 * S), (0.6 * S, 26.6 * S), (0.1 * S, 27.6 * S), (0.0, 27.8 * S)],
      P(MX, MY, ZM - 0.2), segs=12, smooth=False)
for z in (ZM + 8.0, ZM + 13.0, ZM + 19.8, ZM + 24.2):
    for a in (-math.pi / 2, math.pi):
        r = 1.42 if z < ZM + 19 else 1.12 if z < ZM + 24 else 0.87
        dark(MX + r * math.cos(a), MY + r * math.sin(a), z, 0.45, 1.1, (math.cos(a), math.sin(a)), 'round')

# ------------------------------------------------------------------ the sultan's palace inside the gate
px0, py0, px1, py1 = PALACE
box(MUD2, px0, py0, px1, py1, ZM - 0.2, ZM + 11.0)
box(LIME, px0, py0, px1, py1, ZM + 11.0, ZM + 17.0)
for z in (ZM + 4.0, ZM + 8.0, ZM + 12.0, ZM + 15.0):
    for k in range(6):
        dark(px0 + 1.0 + 1.8 * k, py0 - 0.02, z, 0.7, 1.3, (0, -1))
    for k in range(4):
        dark(px0 - 0.02, py0 + 1.0 + 1.8 * k, z, 0.7, 1.3, (-1, 0))
for k in range(int((px1 - px0) / 1.1)):
    box(LIME, px0 + 1.1 * k, py0, px0 + 1.1 * k + 0.5, py0 + 0.35, ZM + 17.0, ZM + 17.8)
for sx in (px0, px1 - 2.4):
    for sy in (py0, py1 - 2.4):
        box(LIME, sx, sy, sx + 2.4, sy + 2.4, ZM + 17.0, ZM + 19.2)

# ------------------------------------------------------------------ the town wall, its bastions and gatehouse
WT, WH = 1.4, ZM + 6.0


def wall(xa, ya, xb, yb):
    ln = math.hypot(xb - xa, yb - ya)
    ux, uy = (xb - xa) / ln, (yb - ya) / ln
    nx, ny = -uy, ux
    pts = [(xa - nx * WT / 2, ya - ny * WT / 2), (xb - nx * WT / 2, yb - ny * WT / 2), (xb + nx * WT / 2, yb + ny * WT / 2), (xa + nx * WT / 2, ya + ny * WT / 2)]
    prism(MUD2, pts, L - 0.2, WH, 0.985)
    n = int(ln / 1.4)
    for i in range(n):
        x, y = xa + ux * (i + 0.2) * ln / n, ya + uy * (i + 0.2) * ln / n
        prism(MUD2, [(x - nx * 0.6, y - ny * 0.6), (x + ux * 0.7 - nx * 0.6, y + uy * 0.7 - ny * 0.6), (x + ux * 0.7 + nx * 0.6, y + uy * 0.7 + ny * 0.6), (x + nx * 0.6, y + ny * 0.6)], WH, WH + 0.9)


WX0, WX1, WY0, WY1 = TX0 - 1.2, TX1 + 1.2, TY0 - 1.2, TY1 + 1.2
wall(WX0, WY0, -4.0, WY0)
wall(4.0, WY0, WX1, WY0)
wall(WX1, WY0, WX1, WY1)
wall(WX1, WY1, WX0, WY1)
wall(WX0, WY1, WX0, WY0)
for x, y in ((WX0, WY0), (WX1, WY0), (WX1, WY1), (WX0, WY1)):
    lathe(f'bastion{x}{y}', M['shMud2'], [(3.0 * S, 0.0), (2.7 * S, (WH + 2.0 - L) * S), (0.0, (WH + 2.0 - L) * S)], P(x, y, L - 0.2), segs=20)
    for k in range(10):
        a = 2 * math.pi * k / 10
        box(MUD2, x + 2.55 * math.cos(a) - 0.3, y + 2.55 * math.sin(a) - 0.3, x + 2.55 * math.cos(a) + 0.3, y + 2.55 * math.sin(a) + 0.3, WH + 1.8, WH + 2.7)
box(MUD2, -4.5, WY0 - 2.0, 4.5, WY0 + 3.5, L - 0.2, ZM + 11.0, 0.98)       # the gatehouse
box(LIME, -4.4, WY0 - 1.9, 4.4, WY0 + 3.4, ZM + 11.0, ZM + 13.0, 0.99)
for k in range(8):
    box(LIME, -4.3 + 1.1 * k, WY0 - 1.9, -3.8 + 1.1 * k, WY0 - 1.5, ZM + 13.0, ZM + 13.9)
dark(0.0, WY0 - 2.02, L, 3.0, 5.0, (0, -1), 'round')
for x in (-2.4, 0.0, 2.4):
    dark(x, WY0 - 1.98, ZM + 7.0, 0.7, 1.3, (0, -1))
    dark(x, WY0 - 1.94, ZM + 11.2, 0.7, 1.2, (0, -1))
for k in range(5):
    box(WOOD, -1.3 + 0.55 * k, WY0 - 2.06, -1.1 + 0.55 * k, WY0 - 2.0, L + 0.1, L + 4.0)

# ------------------------------------------------------------------ the wadi: the road, the fields, the date palms
slab('road', M['shRoad'], clip_to_plinth([(P(x, y, 0).x, P(x, y, 0).y) for x, y in [(-3.2, -60.0), (3.2, -60.0), (3.2, WY0 - 1.8), (-3.2, WY0 - 1.8)]], 0.06),
     G + (L - 0.05) * S, G + (L + 0.05) * S, margin=0.06)
for k, (x0, y0, x1, y1) in enumerate(((-38.0, -26.0, -26.0, -20.0), (-36.0, -36.0, -24.0, -28.0), (-22.0, -40.0, -8.0, -26.0), (8.0, -38.0, 20.0, -27.0), (24.0, -30.0, 36.0, -22.0), (27.0, -16.0, 38.0, -6.0))):
    pts = clip_to_plinth([(P(x, y, 0).x, P(x, y, 0).y) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], 0.15)
    if len(pts) > 2:
        slab(f'field{k}', M['shField'], pts, G + (L - 0.05) * S, G + (L + 0.12) * S, margin=0.15)
        for i in range(int((x1 - x0) / 3.0)):
            xx = x0 + 3.0 * (i + 0.5)
            pts2 = clip_to_plinth([(P(x, y, 0).x, P(x, y, 0).y) for x, y in [(xx - 0.25, y0), (xx + 0.25, y0), (xx + 0.25, y1), (xx - 0.25, y1)]], 0.15)
            if len(pts2) > 2:
                slab(f'bund{k}{i}', M['shRoad'], pts2, G + (L + 0.05) * S, G + (L + 0.35) * S, margin=0.15)
PALMS, FRONDBM, TRUNKS = [], bmesh.new(), bmesh.new()
for _ in range(3000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    r_, a_ = cam(x, y)
    if rad(x, y) > RC - 6.0 or a_ > cliff_edge(r_) - 6.0:
        continue
    if WX0 - 5.0 < x < WX1 + 5.0 and WY0 - 5.0 < y < WY1 + 5.0:
        continue
    if abs(x) < 6.0 and y < WY0:
        continue
    right, away = cam(x, y)
    if away < -22.0 and abs(right) < 18.0:                                 # none right in front of the town
        continue
    if any(math.hypot(x - a, y - b) < 3.6 for a, b in PALMS):
        continue
    PALMS.append((x, y))
for x, y in PALMS:
    h = rng.uniform(7.5, 11.0)
    lean = (rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8))
    q0, q1 = P(x, y, L - 0.2), P(x + lean[0], y + lean[1], L + h)
    bar(f'palm{x:.1f}{y:.1f}', M['trunk'], q0, q1, 0.45 * S)
    for j in range(11):                                                   # its fronds, arched and drooping
        a = 2 * math.pi * j / 11 + rng.uniform(-0.2, 0.2)
        up = rng.uniform(-0.2, 0.5)
        ln = rng.uniform(3.0, 3.8)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        side = Vector((-math.sin(a), math.cos(a), 0.0))
        mid = q1 + d * ln * 0.5 * S + Vector((0, 0, (0.7 + up) * S))
        tip = q1 + d * ln * S + Vector((0, 0, (-0.9 + up * 2.0) * S))
        vs = [FRONDBM.verts.new(v) for v in (q1, mid - side * 0.5 * S, tip, mid + side * 0.5 * S)]
        FRONDBM.faces.new(vs)
    cone = Matrix.Translation(q1)
    bmesh.ops.create_cone(FRONDBM, cap_ends=True, segments=8, radius1=0.55 * S, radius2=0.2 * S, depth=0.9 * S, matrix=cone)
finish('fronds', FRONDBM, M['shPalm'], smooth_sides=False)
TRUNKS.free()
SC = 1.75 * S / 0.075 * 1.5
for k in range(10):
    x, y = rng.uniform(-2.6, 2.6), rng.uniform(-40.0, WY0 - 3.0)
    if rad(x, y) > RC - 5.0:
        continue
    q = P(x, y, L)
    person(f'walker{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

for bm, name, mat in ((MUD, 'mud', 'shMud'), (MUD2, 'mud2', 'shMud2'), (LIME, 'lime', 'shLime'), (WOOD, 'wood', 'shWood')):
    finish(name, bm, M[mat], smooth_sides=False)
windows('frames', M['shLime'], DARKF, depth=0.18 * S)
windows('openings', M['shadow'], DARK, depth=0.3 * S)

R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('shibam')
