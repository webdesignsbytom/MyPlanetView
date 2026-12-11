# Aachen Cathedral in the high-quality look (hq.py), laid out in metres (drawn nearer together):
# Charlemagne's Palatine Chapel, the octagon rising from its sixteen-sided ambulatory, the tall
# round-arched windows of the drum, the eight gables round the folded slate dome and the lantern with its
# cross; to the east the Gothic choir, the "glass house", its windows of slate-blue glass twenty-odd
# metres tall between buttresses crowned with pinnacles, the steep roof with its slender ridge turret;
# to the west the tower with its belfry, gables and needle spire; the Hungarian Chapel with its green
# copper dome; a Gothic chapel against the choir; the cloister round its lawn; the paved square, trees and
# people. The statues on the choir's buttresses are sculpture and are left out.
# Run: blender -b --factory-startup -P aachen-cathedral.py -- aachen-cathedral-1024.png 1024 aachen-cathedral.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(805)
M['acPave'] = masonry('acPave', '#cfcac0', '#aaa49a', scale=130.0, vary='#c4bfb4')
bpy.data.objects['turf'].data.materials[0] = M['acPave']
M['acOct'] = material('acOct', '#ddd6c6', 0.7, vary='#cfc6b2', vary_scale=14, bump=0.08, bump_scale=200)
M['acStone'] = material('acStone', '#d2c6ad', 0.75, vary='#bfb196', vary_scale=10, bump=0.12, bump_scale=160)
M['acDark'] = material('acDark', '#a99c84', 0.8, vary='#968a73', vary_scale=10, bump=0.12, bump_scale=160)
M['acSlateX'] = banded(material('acSlateX', '#4d5866', 0.55, vary='#434e5b', vary_scale=14), 'X', 110.0, strength=0.25)
M['acSlateY'] = banded(material('acSlateY', '#4d5866', 0.55, vary='#434e5b', vary_scale=14), 'Y', 110.0, strength=0.25)
M['acSlate'] = material('acSlate', '#4d5866', 0.55, vary='#434e5b', vary_scale=14, bump=0.1, bump_scale=200)
M['acLawn'] = material('acLawn', '#5fa63c', 0.85, vary='#6db348', vary_scale=10, bump=0.2, bump_scale=300)

S = 0.036               # metres to the tile's units
CX0, CY0 = 8.0, -4.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
OCT, STONE, DARKST, SLATEX, SLATEY, SLATE, GOLD = (bmesh.new() for _ in range(7))
GLASS, DARK, MULL = [], [], []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism_x(bm, x0, x1, prof):
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in prof], [bm.verts.new(P(x1, y, z)) for y, z in prof])


def prism_y(bm, y0, y1, prof):
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in prof], [bm.verts.new(P(x, y1, z)) for x, z in prof])


def spec(lst, x, y, z, w, h, nx, ny, shape):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def gothic_window(x, y, z0, w, h, nx, ny, mullions=3):
    """A tall pointed window of slate-blue glass with stone mullions."""
    spec(GLASS, x, y, z0, w, h, nx, ny, 'pointed')
    tx, ty = -ny, nx
    for k in range(mullions):
        u = -w / 2 + w * (k + 1) / (mullions + 1)
        spec(MULL, x + tx * u, y + ty * u, z0, 0.22, h - w * 0.55, nx, ny, 'rect')
    for zz in (z0 + h * 0.36, z0 + h * 0.62):
        spec(MULL, x, y, zz, w, 0.22, nx, ny, 'rect')


def radial_prism(bm, cx, cy, ang, r0, r1, prof):
    """A solid from an outline in (u across, z), running from radius r0 out to r1 along direction ang."""
    c, s_ = math.cos(ang), math.sin(ang)
    def pt(r, u, z):
        return P(cx + r * c - u * s_, cy + r * s_ + u * c, z)
    add_prism(bm, [bm.verts.new(pt(r0, u, z)) for u, z in prof], [bm.verts.new(pt(r1, u, z)) for u, z in prof])


def pinnacle(x, y, z0, h, r=0.7):
    lathe(f'pin{x:.1f}{y:.1f}', M['acStone'], [(r * S, 0.0), (r * S, 0.25 * h * S), (r * 0.55 * S, 0.3 * h * S), (0.0, h * S)], P(x, y, z0), segs=8)


# ------------------------------------------------------------------ the ambulatory and the octagon
AR, AZ = 15.5, 15.0
lathe('ambulatory', M['acOct'], [(AR * S, 0.0), (AR * S, (AZ + 0.2) * S)], P(0.0, 0.0, -0.2), segs=16)
lathe('ambulatoryRoof', M['acSlate'], [((AR + 0.6) * S, 0.0), ((AR + 0.6) * S, 0.35 * S), (8.6 * S, 4.6 * S), (8.0 * S, 4.6 * S)], P(0.0, 0.0, AZ), segs=16)
annulus('ambulatoryCornice', M['acStone'], (AR + 0.35) * S, (AR - 0.8) * S, P(0, 0, AZ - 0.6).z, P(0, 0, AZ + 0.05).z, segs=16, center=P(0, 0, 0)[:2])
ap = AR * math.cos(math.pi / 16)
for k in range(16):
    a = 2 * math.pi * k / 16
    box_ = (AR + 0.2)
    bmesh.ops.create_cube(STONE, size=1.0, matrix=Matrix.Translation(P(box_ * math.cos(a), box_ * math.sin(a), AZ / 2 - 0.3)) @ Matrix.Rotation(a, 4, 'Z') @
                          Matrix.Diagonal((0.7 * S, 0.9 * S, (AZ - 0.2) * S, 1)))
    am = a + math.pi / 16
    nx, ny = math.cos(am), math.sin(am)
    for z0, h in ((3.0, 4.4), (9.0, 4.0)):
        spec(GLASS, ap * nx, ap * ny, z0, 1.7, h, nx, ny, 'round')
OR_, DZ0, DZ1 = 9.2, AZ + 4.0, 31.0
lathe('drum', M['acOct'], [(OR_ * S, 0.0), (OR_ * S, (DZ1 - AZ + 0.2) * S)], P(0.0, 0.0, AZ - 0.2), segs=8)
annulus('drumCornice', M['acStone'], (OR_ + 0.4) * S, (OR_ - 1.0) * S, P(0, 0, DZ1 - 0.7).z, P(0, 0, DZ1).z, segs=8, center=P(0, 0, 0)[:2])
op = OR_ * math.cos(math.pi / 8)
for k in range(8):
    a = 2 * math.pi * k / 8
    bmesh.ops.create_cube(STONE, size=1.0, matrix=Matrix.Translation(P((OR_ + 0.15) * math.cos(a), (OR_ + 0.15) * math.sin(a), (DZ0 + DZ1) / 2 - 1.8)) @ Matrix.Rotation(a, 4, 'Z') @
                          Matrix.Diagonal((0.8 * S, 1.1 * S, (DZ1 - DZ0 + 3.2) * S, 1)))
    am = a + math.pi / 8
    nx, ny = math.cos(am), math.sin(am)
    spec(GLASS, op * nx, op * ny, DZ0 + 0.8, 3.4, 8.2, nx, ny, 'round')
    w = 2 * OR_ * math.sin(math.pi / 8)
    radial_prism(STONE, 0.0, 0.0, am, op - 0.2, op + 0.25, [(-w / 2 + 0.2, DZ1), (w / 2 - 0.2, DZ1), (0.0, DZ1 + 5.2)])      # the gables
    radial_prism(SLATE, 0.0, 0.0, am, 3.0, op + 0.12, [(-w / 2, DZ1 - 0.2), (w / 2, DZ1 - 0.2), (0.0, DZ1 + 5.6)])
    spec(DARK, (op + 0.26) * nx, (op + 0.26) * ny, DZ1 + 1.0, 1.0, 2.2, nx, ny, 'round')
DOME = [(OR_ + 0.3, 0.0), (OR_ - 0.1, 2.6), (7.6, 5.4), (5.4, 7.8), (2.8, 9.4), (1.3, 10.0)]
lathe('dome', M['acSlate'], [(r * S, z * S) for r, z in DOME], P(0.0, 0.0, DZ1 - 0.2), segs=8)
LZ = DZ1 + 9.8
lathe('lantern', M['acOct'], [(1.6 * S, 0.0), (1.6 * S, 2.6 * S), (1.9 * S, 2.6 * S), (1.9 * S, 3.0 * S), (0.0, 3.0 * S)], P(0.0, 0.0, LZ), segs=8)
lathe('lanternCap', M['acSlate'], [(1.8 * S, 0.0), (0.9 * S, 1.6 * S), (0.2 * S, 2.6 * S), (0.0, 2.8 * S)], P(0.0, 0.0, LZ + 3.0), segs=8)
cylinder('octCross', M['gold'], 0.12 * S, 2.6 * S, P(0.0, 0.0, LZ + 5.6), segs=6)
bar('octCrossBar', M['gold'], P(0.0, -0.8, LZ + 7.3), P(0.0, 0.8, LZ + 7.3), 0.22 * S)
lathe('octBall', M['gold'], [(0.0, 0.0), (0.45 * S, 0.2 * S), (0.45 * S, 0.5 * S), (0.0, 0.8 * S)], P(0.0, 0.0, LZ + 5.4), segs=12, smooth=True)

# ------------------------------------------------------------------ the Gothic choir
CX_A, CX_B, CW = 12.5, 40.0, 7.0
CZ = 31.0
box3(STONE, CX_A, -CW, CX_B, CW, -0.2, CZ)
APSE = [(CX_B + CW * math.cos(a), CW * math.sin(a)) for a in [-math.pi / 2 + math.pi * k / 5 for k in range(6)]]
bm_ = STONE
add_prism(bm_, [bm_.verts.new(P(x, y, -0.2)) for x, y in [(CX_B, -CW)] + APSE[1:-1] + [(CX_B, CW)]],
          [bm_.verts.new(P(x, y, CZ)) for x, y in [(CX_B, -CW)] + APSE[1:-1] + [(CX_B, CW)]])
box3(STONE, CX_A, -CW - 0.4, CX_B, -CW + 0.2, CZ, CZ + 1.3)
box3(STONE, CX_A, CW - 0.2, CX_B, CW + 0.4, CZ, CZ + 1.3)
BAYS = [CX_A + (CX_B - CX_A) * k / 4 for k in range(5)]
for k, x in enumerate(BAYS):                                                      # the buttresses, the windows between
    for sy in (-1, 1):
        ya, yb = sorted((sy * CW, sy * (CW + 2.4)))
        box3(DARKST, x - 0.7, ya, x + 0.7, yb, -0.2, 24.0)
        ya2, yb2 = sorted((sy * CW, sy * (CW + 1.5)))
        box3(DARKST, x - 0.6, ya2, x + 0.6, yb2, 24.0, CZ + 1.0)
        pinnacle(x, sy * (CW + 0.8), CZ + 1.0, 5.5)
    if k < 4:
        xm = (x + BAYS[k + 1]) / 2
        for sy in (-1, 1):
            gothic_window(xm, sy * CW, 5.5, 4.6, 24.0, 0.0, float(sy))
for k in range(5):                                                                # the apse
    (xa, ya), (xb, yb) = APSE[k], APSE[k + 1]
    xm, ym = (xa + xb) / 2, (ya + yb) / 2
    nrm = Vector((xm - CX_B, ym, 0.0)).normalized()
    gothic_window(xm, ym, 5.5, 3.6, 24.0, nrm.x, nrm.y, mullions=2)
    if 0 < k:
        ang = math.atan2(ya, xa - CX_B)
        bmesh.ops.create_cube(DARKST, size=1.0, matrix=Matrix.Translation(P(CX_B + (CW + 1.1) * math.cos(ang), (CW + 1.1) * math.sin(ang), 12.0)) @ Matrix.Rotation(ang, 4, 'Z') @
                              Matrix.Diagonal((2.4 * S, 1.3 * S, 24.4 * S, 1)))
        pinnacle(CX_B + (CW + 0.8) * math.cos(ang), (CW + 0.8) * math.sin(ang), CZ + 1.0, 5.5)
RZ = 45.0                                                                          # its roof
prism_x(SLATEX, CX_A - 0.5, CX_B, [(-CW - 0.6, CZ + 1.0), (CW + 0.6, CZ + 1.0), (0.0, RZ)])
apex = SLATE.verts.new(P(CX_B, 0.0, RZ))
ring = [SLATE.verts.new(P(CX_B + (CW + 0.6) * math.cos(a), (CW + 0.6) * math.sin(a), CZ + 1.0)) for a in [-math.pi / 2 + math.pi * k / 5 for k in range(6)]]
for a_, b_ in zip(ring, ring[1:]):
    SLATE.faces.new((a_, b_, apex))
lathe('ridgeTurret', M['acSlate'], [(1.2 * S, 0.0), (1.2 * S, 3.0 * S), (1.0 * S, 3.0 * S), (0.0, 11.0 * S)], P(17.0, 0.0, RZ - 6.0), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    spec(DARK, 17.0 + 1.1 * math.cos(a), 1.1 * math.sin(a), RZ - 4.8, 0.5, 1.6, math.cos(a), math.sin(a), 'pointed')
cylinder('turretCross', M['gold'], 0.08 * S, 1.6 * S, P(17.0, 0.0, RZ + 5.0), segs=6)

# ------------------------------------------------------------------ the west tower
WX0, WX1, WY = -28.5, -19.5, 4.5
box3(OCT, -19.5, -7.0, -12.0, 7.0, -0.2, 22.0)                                      # the Carolingian westwork
prism_y(SLATEY, -7.5, 7.5, [(-20.0, 21.8), (-11.5, 21.8), (-15.75, 25.5)])
box3(STONE, WX0, -WY, WX1, WY, -0.2, 40.0)
for sx in (WX0, WX1):
    for sy in (-WY, WY):
        box3(DARKST, sx - 0.75, sy - 0.75, sx + 0.75, sy + 0.75, -0.2, 38.0)
        pinnacle(sx, sy, 40.0, 7.0, 0.75)
for nx, ny, cx, cy in ((0.0, -1.0, (WX0 + WX1) / 2, -WY), (-1.0, 0.0, WX0, 0.0)):
    for z0, h, w in ((5.0, 6.0, 2.2), (16.0, 7.0, 2.2)):
        spec(GLASS, cx, cy, z0, w, h, nx, ny, 'pointed')
    for off in (-1.3, 1.3):
        spec(DARK, cx + off * abs(ny), cy + off * abs(nx), 28.0, 1.6, 8.5, nx, ny, 'pointed')
BX0, BX1, BW = WX0 + 1.2, WX1 - 1.2, WY - 1.2                                     # the belfry stage
box3(STONE, BX0, -BW, BX1, BW, 40.0, 49.0)
for nx, ny, cx, cy, half in ((0.0, -1.0, (BX0 + BX1) / 2, -BW, (BX1 - BX0) / 2), (-1.0, 0.0, BX0, 0.0, BW), (0.0, 1.0, (BX0 + BX1) / 2, BW, (BX1 - BX0) / 2), (1.0, 0.0, BX1, 0.0, BW)):
    for off in (-1.1, 1.1):
        spec(DARK, cx + off * abs(ny), cy + off * abs(nx), 41.0, 1.4, 6.4, nx, ny, 'pointed')
    ang = math.atan2(ny, nx)
    radial_prism(STONE, (BX0 + BX1) / 2, 0.0, ang, half - 0.3, half + 0.3, [(-half + 0.3, 49.0), (half - 0.3, 49.0), (0.0, 54.5)])
SPZ = 49.0
lathe('spire', M['acSlate'], [(3.6 * S, 0.0), (3.6 * S, 0.4 * S), (0.0, 24.0 * S)], P((BX0 + BX1) / 2, 0.0, SPZ), segs=8)
lathe('spireBall', M['gold'], [(0.0, 0.0), (0.5 * S, 0.25 * S), (0.5 * S, 0.6 * S), (0.0, 0.9 * S)], P((BX0 + BX1) / 2, 0.0, SPZ + 23.6), segs=12, smooth=True)
cylinder('spireCross', M['gold'], 0.1 * S, 2.4 * S, P((BX0 + BX1) / 2, 0.0, SPZ + 24.4), segs=6)
bar('spireCrossBar', M['gold'], P((BX0 + BX1) / 2, -0.7, SPZ + 26.0), P((BX0 + BX1) / 2, 0.7, SPZ + 26.0), 0.18 * S)

# ------------------------------------------------------------------ the Hungarian Chapel and a Gothic chapel
HX_, HY_ = -6.0, -19.0
box3(OCT, HX_ - 4.5, HY_ - 4.5, HX_ + 4.5, HY_ + 6.0, -0.2, 13.0)
box3(STONE, HX_ - 4.9, HY_ - 4.9, HX_ + 4.9, HY_ + 6.0, 12.4, 13.4)
for nx, ny, cx, cy in ((0.0, -1.0, HX_, HY_ - 4.5), (-1.0, 0.0, HX_ - 4.5, HY_)):
    spec(GLASS, cx, cy, 4.0, 2.2, 5.0, nx, ny, 'round')
    if nx:
        spec(DARK, cx, cy, 0.0, 1.8, 3.2, nx, ny, 'round')
lathe('hungarianDrum', M['acOct'], [(3.6 * S, 0.0), (3.6 * S, 2.2 * S)], P(HX_, HY_, 13.4), segs=8)
lathe('hungarianDome', M['copperGreen'], [(4.0 * S, 0.0), (4.0 * S, 0.3 * S), (3.6 * S, 2.0 * S), (2.6 * S, 3.6 * S), (1.0 * S, 4.6 * S), (0.5 * S, 5.0 * S)], P(HX_, HY_, 15.6), segs=8, smooth=False)
lathe('hungarianLantern', M['copperGreen'], [(0.7 * S, 0.0), (0.7 * S, 1.2 * S), (0.9 * S, 1.6 * S), (0.4 * S, 2.6 * S), (0.0, 3.2 * S)], P(HX_, HY_, 20.6), segs=8)
cylinder('hungarianCross', M['gold'], 0.08 * S, 1.4 * S, P(HX_, HY_, 23.8), segs=6)
box3(STONE, 23.0, -14.5, 33.0, -CW + 0.2, -0.2, 14.0)
prism_x(SLATEX, 22.6, 33.4, [(-15.0, 13.8), (-CW + 0.2, 13.8), (-CW + 0.2, 20.5)])
for x in (25.5, 30.5):
    gothic_window(x, -14.5, 3.5, 2.6, 8.5, 0.0, -1.0, mullions=1)

# ------------------------------------------------------------------ the cloister
KX0, KX1, KY0, KY1 = 9.0, 31.0, -36.0, -20.0
for x0, y0, x1, y1, inner in ((KX0, KY0, KX1, KY0 + 4.0, (0.0, 1.0)), (KX0, KY1 - 4.0, KX1, KY1, (0.0, -1.0)), (KX0, KY0, KX0 + 4.0, KY1, (1.0, 0.0)), (KX1 - 4.0, KY0, KX1, KY1, (-1.0, 0.0))):
    box3(STONE, x0, y0, x1, y1, -0.2, 6.0)
slab('cloisterLawn', M['acLawn'], [P(x, y, 0)[:2] for x, y in ((KX0 + 4.0, KY0 + 4.0), (KX1 - 4.0, KY0 + 4.0), (KX1 - 4.0, KY1 - 4.0), (KX0 + 4.0, KY1 - 4.0))], P(0, 0, 0).z - 0.003, P(0, 0, 0.3).z)
prism_x(SLATEX, KX0 - 0.4, KX1 + 0.4, [(KY0 - 0.4, 5.8), (KY0 + 4.4, 7.8), (KY0 + 4.4, 5.8)])
prism_x(SLATEX, KX0 - 0.4, KX1 + 0.4, [(KY1 + 0.4, 5.8), (KY1 - 4.4, 7.8), (KY1 - 4.4, 5.8)])
prism_y(SLATEY, KY0 + 4.4, KY1 - 4.4, [(KX0 - 0.4, 5.8), (KX0 + 4.4, 7.8), (KX0 + 4.4, 5.8)])
prism_y(SLATEY, KY0 + 4.4, KY1 - 4.4, [(KX1 + 0.4, 5.8), (KX1 - 4.4, 7.8), (KX1 - 4.4, 5.8)])
for k in range(8):                                                                 # the walks' arcades onto the lawn
    x = KX0 + 5.0 + (KX1 - KX0 - 10.0) * (k + 0.5) / 8
    spec(DARK, x, KY1 - 4.0, 0.6, 1.4, 3.6, 0.0, -1.0, 'round')
    spec(DARK, x, KY0 + 4.0, 0.6, 1.4, 3.6, 0.0, 1.0, 'round')
for k in range(4):
    y = KY0 + 5.0 + (KY1 - KY0 - 10.0) * (k + 0.5) / 4
    spec(DARK, KX1 - 4.0, y, 0.6, 1.4, 3.6, -1.0, 0.0, 'round')
    spec(DARK, KX0 + 4.0, y, 0.6, 1.4, 3.6, 1.0, 0.0, 'round')
for k in range(6):
    spec(GLASS, KX0 + 2.0 + (KX1 - KX0 - 4.0) * (k + 0.5) / 6, KY0, 2.0, 1.1, 2.4, 0.0, -1.0, 'round')
tree('cloisterTree', *P(KX0 + 11.0, (KY0 + KY1) / 2, 0)[:2], h=8.0 * S * 1.2, r=3.0 * S, mat='leaf')

# ------------------------------------------------------------------ trees and people
for x, y in ((-36.0, -20.0), (-33.0, -10.0), (-32.0, 14.0), (-20.0, 22.0), (-6.0, 27.0), (26.0, 20.0), (40.0, 14.0), (44.0, -14.0), (-24.0, -26.0)):
    if rad(x, y) < RC - 5.0:
        tree(f'tree{x:.0f}{y:.0f}', (x - CX0) * S, (y - CY0) * S, h=10.0 * S * 1.15, r=3.6 * S, mat='leaf')
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-30.0, -14.0), rng.uniform(-28.0, -12.0)) for _ in range(10)] + [(rng.uniform(-2.0, 8.0), rng.uniform(-34.0, -18.0)) for _ in range(6)] + \
        [(rng.uniform(34.0, 44.0), rng.uniform(-24.0, -10.0)) for _ in range(5)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 4.0:
        continue
    person(f'visitor{k}', (x - CX0) * S, (y - CY0) * S, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC)

for bm, name, mat in ((OCT, 'octagonStone', 'acOct'), (STONE, 'stone', 'acStone'), (DARKST, 'buttresses', 'acDark'), (SLATEX, 'slateX', 'acSlateX'),
                      (SLATEY, 'slateY', 'acSlateY'), (SLATE, 'slate', 'acSlate'), (GOLD, 'gilding', 'gold')):
    finish(name, bm, M[mat], smooth_sides=False)
windows('glass', M['window'], GLASS, depth=0.4 * S)
windows('mullions', M['acStone'], MULL, depth=0.55 * S)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('aachen-cathedral')
