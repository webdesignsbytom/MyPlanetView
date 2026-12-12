# Rani ki Vav in the high-quality look (hq.py), laid out in metres: the Queen's Stepwell at Patan,
# a long trench of pale sandstone cut deep into the ground, its flights of steps going down stage by
# stage from the entrance in the east, pillared pavilions of stacked storeys over the landings, the
# side walls in storeys of cornices and rows of niches, the tank at the bottom with its green water and
# the round well shaft at the far end; the paved walk round the rim, the lawn and its grassy bank,
# trees and visitors. The hundreds of carved gods and figures in the niches are
# sculpture and are left out: the niches are shown empty.
# Run: blender -b --factory-startup -P rani-ki-vav.py -- rani-ki-vav-1024.png 1024 rani-ki-vav.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(710)
M['rkStone'] = masonry('rkStone', '#d6b884', '#bc9d6b', scale=30.0, vary='#caa874')
M['rkLight'] = material('rkLight', '#dcc193', 0.8, vary='#cbae7d', vary_scale=9, bump=0.3, bump_scale=150)
M['rkPave'] = masonry('rkPave', '#dcc7a0', '#c5ad82', scale=22.0)
M['rkLawn'] = material('rkLawn', '#67a842', 0.85, vary='#76b44e', vary_scale=8, bump=0.2, bump_scale=300)
M['rkEarth'] = material('rkEarth', '#5f9c3c', 0.85, vary='#6da846', vary_scale=8, bump=0.25, bump_scale=300)
M['rkWater'] = material('rkWater', '#4f7d5e', 0.08, vary='#5b8a68', vary_scale=4)
bpy.data.objects['turf'].data.materials[0] = M['rkLawn']

S = 0.036               # metres to the tile's units
CX0, CY0 = 1.5, 0.0
RC = (PLINTH_R - 0.006) / S
PZ = 11.5               # the lawn round the well, above the turf
W0 = 11.0               # half the trench's width at the top
XE = -30.0              # the first step down
RISE, TREAD, NSTEP, LAND, STAGES = (PZ - 0.6) / 25.0, 0.9, 5, 4.0, 5
XK = XE + STAGES * (NSTEP * TREAD + LAND)  # where the tank begins
XWEST = 22.0            # the tank's west wall
XWELL, RW = 29.5, 5.0   # the well shaft


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def cut(x, y):
    return XE - 0.5 < x < XWEST + 0.75 and abs(y) < W0 + 0.75 or math.hypot(x - XWELL, y) < RW + 0.75


def H(x, y):
    if cut(x, y):
        return 0.0
    return PZ * (1.0 - smoothstep(1.27, 1.48, rad(x, y) * S))


def ground(z, nz, x, y):
    x, y = x / S + CX0, y / S + CY0
    if z < 0.5 * S and cut(x, y):
        return 3
    if z < 0.7 * PZ * S:
        return 1 if nz < 0.5 else 0
    if -36.0 < x < 37.5 and abs(y) < W0 + 4.0 or abs(y) < 2.5 and x < -35.0:
        return 2
    return 0


land = terrain('ground', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['rkLawn'], M['rkEarth'], M['rkPave'], M['rkStone']], ground, rings=150, segs=480)
BEFORE = set(bpy.data.objects)
ST, LT = bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def floor_at(x):
    """The top of the steps at x."""
    if x < XE:
        return PZ + 0.12
    if x >= XK:
        return 0.6
    k = int((x - XE) // (NSTEP * TREAD + LAND))
    u = x - XE - k * (NSTEP * TREAD + LAND)
    i = min(NSTEP, int(u // TREAD) + 1)
    return PZ - RISE * (NSTEP * k + i)


# ------------------------------------------------------------------ the steps, the landings, the tank
box3(LT, XE - 3.0, -W0 - 0.3, XE, W0 + 0.3, 0.0, PZ + 0.12)                      # the entrance
LANDINGS = []
for k in range(STAGES):
    xs = XE + k * (NSTEP * TREAD + LAND)
    for i in range(NSTEP):
        box3(LT, xs + i * TREAD, -W0 - 0.3, xs + (i + 1) * TREAD, W0 + 0.3, 0.0, PZ - RISE * (NSTEP * k + i + 1))
    xa, xb = xs + NSTEP * TREAD, xs + NSTEP * TREAD + LAND
    zf = PZ - RISE * NSTEP * (k + 1)
    box3(LT, xa, -W0 - 0.3, xb, W0 + 0.3, 0.0, zf)
    LANDINGS.append((xa, xb, zf))
box3(ST, XK, -W0 - 0.3, XWEST + 0.3, W0 + 0.3, 0.0, 0.15)                          # the tank's floor
TW = bmesh.new()
box3(TW, XK + 1.5, -6.2, XWEST, 6.2, 0.15, 0.45)

# ------------------------------------------------------------------ the side walls: terraces stepping back, each with its gallery
ZT = [PZ - 2.8 * j for j in range(1, 4)]                                       # the terraces: 8.7, 5.9, 3.1
WB = [W0 - 1.6 * j for j in range(4)]                                          # each band's face: 11, 9.4, 7.8, 6.2
TOPS = [PZ + 0.15] + ZT                                                         # each band's top


def first_below(z):
    x = XE
    while x < XWEST and floor_at(x) > z:
        x += 0.1
    return x


NICHES = []
for sy in (-1, 1):
    for j in range(4):
        box3(ST, XE - 1.0, sy * WB[j], XWEST + 1.5, sy * (W0 + 1.5), 0.0, TOPS[j])
    box3(LT, XE - 1.2, sy * (W0 - 0.25), XWEST + 1.5, sy * (W0 + 1.75), PZ + 0.15, PZ + 0.45)       # the coping
    for j in range(4):
        lo = (ZT[j] if j < 3 else 0.6) + 0.45
        hi = (PZ if j == 0 else ZT[j - 1]) - 0.6
        x0 = first_below(lo - 0.1) + 0.6
        n = int((XWEST - 0.6 - x0) // 1.45)
        for i in range(n + 1):
            x = x0 + i * 1.45
            q = P(x, sy * WB[j], lo)
            NICHES.append((q.x, q.y, q.z, 0.85 * S, (hi - lo) * S, (0.0, -sy), 'rect'))
            if i < n:
                box3(LT, x + 0.55, sy * (WB[j] - 0.2), x + 0.9, sy * (WB[j] + 0.1), lo - 0.15, hi + 0.2)    # pilasters
        box3(LT, x0 - 0.6, sy * (WB[j] - 0.3), XWEST, sy * (WB[j] + 0.1), hi + 0.25, hi + 0.5)        # the cornice
    for j in range(1, 4):                                                       # the galleries on the terraces
        z = ZT[j - 1]
        x0 = first_below(z - 0.3) + 0.8
        y = sy * (WB[j] + 0.35)
        n = int((XWEST - 0.5 - x0) // 1.6)
        for i in range(n + 1):
            x = x0 + i * 1.6
            box3(LT, x - 0.3, y - 0.3, x + 0.3, y + 0.3, z, z + 0.25)
            box3(ST, x - 0.2, y - 0.2, x + 0.2, y + 0.2, z + 0.25, z + 1.9)
            box3(LT, x - 0.32, y - 0.32, x + 0.32, y + 0.32, z + 1.9, z + 2.1)
        box3(LT, x0 - 0.45, y - 0.36, XWEST, y + 0.36, z + 2.1, z + 2.4)                              # the lintel
box3(ST, XWEST, -W0 - 1.5, XWEST + 1.5, W0 + 1.5, 0.0, PZ + 0.15)              # the tank's west wall
box3(LT, XWEST - 0.25, -W0 - 1.75, XWEST + 1.75, W0 + 1.75, PZ + 0.15, PZ + 0.5)
for j in range(4):
    lo = (ZT[j] if j < 3 else 0.6) + 0.45
    hi = (PZ if j == 0 else ZT[j - 1]) - 0.6
    m = int(WB[j] // 1.8)
    for k in range(-m + 1, m):
        q = P(XWEST, k * 1.8, lo)
        NICHES.append((q.x, q.y, q.z, 0.9 * S, (hi - lo) * S, (-1.0, 0.0), 'rect'))

# ------------------------------------------------------------------ the pavilions over the landings
for k, (xa, xb, zf) in enumerate(LANDINGS):
    if k % 2 == 0:
        continue
    levels = [zf] + [z for z in reversed(ZT) if z > zf + 1.4] + [PZ]
    for zb, zt in zip(levels, levels[1:]):
        band = sum(1 for z in ZT if z > zb + 0.01)                              # the band this storey stands in
        wb = WB[band]
        ztop = zt - (0.1 if zt < PZ else 0.0)
        zc = ztop - 0.4
        for x in (xa + 0.6, xb - 0.6):
            for y in (-wb + 0.45, wb - 0.45):
                box3(LT, x - 0.38, y - 0.38, x + 0.38, y + 0.38, zb, zb + 0.28)                # base
                box3(ST, x - 0.27, y - 0.27, x + 0.27, y + 0.27, zb + 0.28, zc - 0.25)         # shaft
                box3(LT, x - 0.42, y - 0.42, x + 0.42, y + 0.42, zc - 0.25, zc)                # capital
            box3(LT, x - 0.34, -W0 - 0.3, x + 0.34, W0 + 0.3, zc, ztop)                        # the beam across

# ------------------------------------------------------------------ the well shaft
c = P(XWELL, 0.0, 0.0)
annulus('wellWall', M['rkStone'], (RW + 1.5) * S, RW * S, G, G + (PZ + 0.15) * S, segs=96, center=c[:2])
annulus('wellRim', M['rkLight'], (RW + 1.75) * S, (RW - 0.25) * S, G + (PZ + 0.15) * S, G + (PZ + 0.48) * S, segs=96, center=c[:2])
for z in ZT:
    annulus(f'wellLedge{z:.1f}', M['rkLight'], (RW + 0.2) * S, (RW - 0.35) * S, G + (z - 0.3) * S, G + z * S, segs=96, center=c[:2])
for z0, z1 in [((ZT[j] if j < 3 else 0.6) + 0.45, (PZ if j == 0 else ZT[j - 1]) - 0.6) for j in range(4)]:
    for k in range(24):
        a = 2 * math.pi * k / 24
        q = P(XWELL + RW * math.cos(a), RW * math.sin(a), z0)
        NICHES.append((q.x, q.y, q.z, 0.75 * S, (z1 - z0) * S, (-math.cos(a), -math.sin(a)), 'rect'))
cylinder('wellWater', M['rkWater'], RW * S, 0.6 * S, (c.x, c.y, G))
windows('niches', M['shadow'], NICHES, depth=0.35 * S)

# ------------------------------------------------------------------ trees and visitors
for k, (x, y) in enumerate([(-22.0, 18.0), (-8.0, 20.0), (6.0, 19.0), (20.0, 18.0), (31.5, 14.0), (36.0, 3.0), (34.0, -10.0), (22.0, -18.0)]):
    if rad(x, y) > RC - 6.0:
        continue
    q = P(x, y, PZ)
    tree(f'neem{k}', q.x, q.y, h=rng.uniform(8.5, 10.5) * S, r=rng.uniform(3.6, 4.4) * S, z=q.z)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(x, y, PZ) for x, y in [(rng.uniform(-34.5, -31.0), rng.uniform(-3.0, 3.0)) for _ in range(4)]] + \
        [(x, y, PZ) for x, y in [(rng.uniform(-28.0, 20.0), -(W0 + 2.8 + rng.uniform(-0.5, 0.5))) for _ in range(5)]] + \
        [(x, y, PZ) for x, y in [(rng.uniform(-28.0, 20.0), W0 + 2.8 + rng.uniform(-0.5, 0.5)) for _ in range(5)]]
for xa, xb, zf in LANDINGS[1:4]:
    for _ in range(2):
        SPOTS.append((rng.uniform(xa + 1.2, xb - 1.2), rng.uniform(-5.5, 5.5), zf))
for k, (x, y, z) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'yellow', 'blue', 'green', 'denim')), scale=SC, z=q.z)

finish('stone', ST, M['rkStone'], smooth_sides=False)
finish('stoneLight', LT, M['rkLight'], smooth_sides=False)
finish('tankWater', TW, M['rkWater'], smooth_sides=False)

R = Matrix.Rotation(math.radians(14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('rani-ki-vav')
