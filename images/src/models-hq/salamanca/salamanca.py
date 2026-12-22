# The Cathedrals of Salamanca in the high-quality look (hq.py), laid out in metres with north up and
# turned to show the west front: the New Cathedral in golden Villamayor sandstone, its carved west
# front with three portals in deep arches between pinnacled buttresses, its nave, aisles and chapels
# stepping down under balustrades and pinnacles, the baroque dome over the crossing, and the great
# bell tower at the south-west corner rising to its octagonal belfry, dome and lantern; beside it to
# the south the Romanesque Old Cathedral with its three round apses and the Torre del Gallo, the
# crossing tower with its two tiers of arcades, its four corner turrets and its scaled stone dome
# with the cockerel on top; the cloister and its garden, the Plaza de Anaya's trees, the old town's
# houses round about (the Roman bridge over the Tormes is left out), people.
# Run: blender -b --factory-startup -P salamanca.py -- salamanca-1024.png 1024 salamanca.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1513)
S = 0.0145
TURN = math.radians(20.0)

M['stone'] = cavity(ashlar('villamayor', '#dcb878', '#c49f63', '#d3ad6d', 1.4, 0.6, S, rough=0.82), 0.03, 0.4)
M['stoneLight'] = cavity(ashlar('villamayorLight', '#e6c78d', '#cfae76', '#dcbd80', 1.4, 0.6, S, rough=0.82), 0.03, 0.4)
M['carved'] = material('plateresque', '#d6b06f', 0.85, vary='#c39c5c', vary_scale=60, bump=0.7, bump_scale=260)
M['scales'] = banded(material('gallo', '#cfab6c', 0.8, vary='#bf9a5c', vary_scale=40, bump=0.45, bump_scale=420), 'Z', 0.314 / (0.7 * S), strength=0.5)
M['roofTile'] = banded(material('salamancaTile', '#b9673f', 0.7, vary='#a55a36', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.5 * S), strength=0.3)
M['plaza'] = masonry('salamancaPlaza', '#d9cbb0', '#b3a588', scale=95, rough=0.85, vary='#cdbfa3')
M['frame'] = material('windowFrame', '#f1ead8', 0.45)
HOUSE = [material(f'salamancaHouse{k}', c, 0.85, vary=v, vary_scale=16, bump=0.08, bump_scale=200) for k, (c, v) in enumerate((
    ('#e2c48d', '#d6b780'), ('#efe2c2', '#e2d5b5'), ('#d8a56d', '#cb9860'), ('#e8d3a6', '#dbc699'), ('#c9955f', '#bc8852')))]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


BEFORE = set(bpy.data.objects)
PIN = bmesh.new()       # every pinnacle, as one object
BAL = bmesh.new()       # every balustrade


def pinnacle(x, y, z, r, h):
    bmesh.ops.create_cube(PIN, size=1.0, matrix=Matrix.Translation(P(x, y, z + h * 0.15)) @ Matrix.Diagonal((r * 2 * S, r * 2 * S, h * 0.3 * S, 1)))
    bmesh.ops.create_cone(PIN, cap_ends=True, segments=4, radius1=r * 1.1 * S, radius2=0.0, depth=h * 0.7 * S,
                          matrix=Matrix.Translation(P(x, y, z + h * 0.3 + h * 0.35)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


def balustrade(x0, y0, x1, y1, z, h=1.4):
    a, b = Vector((x0, y0)), Vector((x1, y1))
    d = b - a
    n = max(1, int(d.length / 0.9))
    ang = math.atan2(d.y, d.x)
    mid = (a + b) / 2
    bmesh.ops.create_cube(BAL, size=1.0, matrix=Matrix.Translation(P(mid.x, mid.y, z + h - 0.15)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((d.length * S, 0.5 * S, 0.3 * S, 1)))
    bmesh.ops.create_cube(BAL, size=1.0, matrix=Matrix.Translation(P(mid.x, mid.y, z + 0.1)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((d.length * S, 0.5 * S, 0.2 * S, 1)))
    for i in range(n + 1):
        p = a + d * (i / n)
        bmesh.ops.create_cube(BAL, size=1.0, matrix=Matrix.Translation(P(p.x, p.y, z + h / 2)) @ Matrix.Diagonal((0.3 * S, 0.3 * S, h * S, 1)))


def ring_balustrade(x0, x1, y0, y1, z):
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        balustrade(*a, *b, z)


# ------------------------------------------------------------------ the New Cathedral: chapels, aisles and nave stepping up
NX0, NX1 = -50.0, 52.0
TIERS = ((2.0, 50.0, 20.0), (9.0, 43.0, 29.0), (17.0, 35.0, 38.0))       # (y0, y1, height): chapels, aisles, nave
for k, (y0, y1, h) in enumerate(TIERS):
    block(f'newTier{k}', M['stone'], NX0, NX1, y0, y1, -0.5, h)
    block(f'newTierCornice{k}', M['stoneLight'], NX0 - 0.4, NX1 + 0.4, y0 - 0.4, y1 + 0.4, h - 0.8, h + 0.08)
    ring_balustrade(NX0, NX1, y0, y1, h)
BAY = 10.2
NEW_WIN = []
for i in range(10):                                      # the buttresses, their pinnacles, the windows of each tier
    x = NX0 + 5.0 + i * BAY
    for sy, edge in ((-1, 2.0), (1, 50.0)):
        yb = edge + sy * 1.0
        block(f'buttress{i}{sy}', M['stone'], x - 1.1, x + 1.1, *sorted((yb - sy * 1.0, yb + sy * 1.4)), -0.5, 21.5)
        pinnacle(x, yb + sy * 0.2, 21.5, 0.9, 6.5)
        for (ya, yt, ht) in ((9.0, 43.0, 29.0), (17.0, 35.0, 38.0)):
            yy = ya if sy < 0 else yt
            pinnacle(x, yy + sy * 0.3, ht, 0.7, 5.0)
        if i < 9:
            xm = x + BAY / 2
            c = P(xm, edge + sy * 0.02, 0)
            NEW_WIN.append((c.x, c.y, G + 6.0 * S, 3.2 * S, 10.0 * S, (0, sy), 'pointed'))
            yy = 9.0 if sy < 0 else 43.0
            c = P(xm, yy + sy * 0.02, 0)
            NEW_WIN.append((c.x, c.y, G + 21.6 * S, 3.0 * S, 6.0 * S, (0, sy), 'pointed'))
            yy = 17.0 if sy < 0 else 35.0
            c = P(xm, yy + sy * 0.02, 0)
            NEW_WIN.append((c.x, c.y, G + 30.0 * S, 3.4 * S, 7.0 * S, (0, sy), 'pointed'))
for y in (8.0, 18.0, 26.0, 34.0, 44.0):                  # the flat east end's windows
    c = P(NX1 + 0.02, y, 0)
    NEW_WIN.append((c.x, c.y, G + (24.0 if 17 < y < 35 else 8.0) * S, 3.0 * S, 9.0 * S, (1, 0), 'pointed'))
glazed('newWindows', NEW_WIN, M['stoneLight'], depth=0.4 * S, bars=False)

# ------------------------------------------------------------------ the west front: three portals in deep arches, buttresses, the carved panels, the cresting
FX = NX0 - 1.6
block('westFront', M['stone'], FX, NX0 + 0.2, 2.0, 50.0, -0.5, 24.0)
block('westFrontNave', M['stone'], FX, NX0 + 0.2, 13.0, 39.0, 24.0, 40.0)
ring_balustrade(FX, NX0 + 0.2, 13.0, 39.0, 40.0)
for yb in (2.6, 13.0, 21.5, 30.5, 39.0, 49.4):
    hb = 40.0 if 12.0 < yb < 40.0 else 24.0
    block(f'frontButtress{yb}', M['stoneLight'], FX - 2.2, FX + 0.3, yb - 1.2, yb + 1.2, -0.5, hb + 1.5)
    pinnacle(FX - 1.0, yb, hb + 1.5, 1.1, 8.0)
PORTALS = ((26.0, 8.4, 21.0), (17.25, 5.0, 15.0), (34.75, 5.0, 15.0), (8.0, 4.6, 13.0), (44.0, 4.6, 13.0))
REC = []
for y, w, h in PORTALS:
    c = P(FX - 0.02, y, 0)
    REC.append((c.x, c.y, G - 0.2 * S, (w + 3.0) * S, (h + 2.4) * S, (-1, 0), 'round'))
windows('portalRecesses', M['carved'], REC, depth=0.9 * S)
DOORS = []
for y, w, h in PORTALS:
    c = P(FX - 0.5, y, 0)
    DOORS.append((c.x, c.y, G - 0.2 * S, w * 0.62 * S, h * 0.55 * S, (-1, 0), 'round'))
glazed('westDoors', DOORS, M['stoneLight'], glass=M['door'], depth=1.3 * S, bars=False)
PANEL = []
for y, w, h in PORTALS[:3]:                              # the carved reliefs over the doors, and the window above the middle one
    c = P(FX - 0.9, y, 0)
    PANEL.append((c.x, c.y, G + (h * 0.6) * S, w * 0.7 * S, h * 0.3 * S, (-1, 0), 'rect'))
windows('portalReliefs', M['stoneLight'], PANEL, depth=1.2 * S)
c = P(FX - 0.03, 26.0, 0)
glazed('westRose', [(c.x, c.y, G + 26.0 * S, 6.0 * S, 10.0 * S, (-1, 0), 'pointed')], M['stoneLight'], depth=0.4 * S, bars=False)

# ------------------------------------------------------------------ the crossing dome: square base, drum, ribbed dome, lantern
DX, DYC = 16.0, 26.0
block('domeBase', M['stone'], DX - 10.0, DX + 10.0, DYC - 10.0, DYC + 10.0, 37.0, 44.0)
ring_balustrade(DX - 10.0, DX + 10.0, DYC - 10.0, DYC + 10.0, 44.0)
for ex in (-1, 1):
    for ey in (-1, 1):
        pinnacle(DX + ex * 9.3, DYC + ey * 9.3, 44.0, 1.0, 7.0)
lathe('domeDrum', M['stone'], [(8.2 * S, 0.0), (8.2 * S, 9.0 * S), (8.8 * S, 9.4 * S), (8.8 * S, 10.4 * S)], P(DX, DYC, 44.0), segs=16)
DRUM = []
for f in range(16):
    a = 2 * math.pi * (f + 0.5) / 16
    c = P(DX + 8.2 * math.cos(math.pi / 16) * math.cos(a), DYC + 8.2 * math.cos(math.pi / 16) * math.sin(a), 0)
    DRUM.append((c.x, c.y, G + 46.0 * S, 1.6 * S, 5.0 * S, (math.cos(a), math.sin(a)), 'round'))
glazed('drumWindows', DRUM, M['stoneLight'], depth=0.35 * S, bars=False)
lathe('dome', M['stoneLight'], [(8.6 * S * math.cos(a), 8.6 * S * math.sin(a) * 1.15) for a in [math.pi / 2 * k / 12 for k in range(13)]], P(DX, DYC, 54.4), segs=16, smooth=True)
RIB = bmesh.new()
for f in range(8):
    a = 2 * math.pi * f / 8
    pts = []
    for k in range(13):
        t = math.pi / 2 * k / 12
        r, z = 8.75 * math.cos(t), 8.75 * math.sin(t) * 1.15
        pts.append(P(DX + r * math.cos(a), DYC + r * math.sin(a), 54.4 + z))
    for p0, p1 in zip(pts, pts[1:-2]):
        d = p1 - p0
        rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cube(RIB, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((0.7 * S, 0.7 * S, d.length + 0.3 * S, 1)))
finish('domeRibs', RIB, M['stone'], smooth_sides=False)
lathe('lantern', M['stone'], [(2.2 * S, 0.0), (2.2 * S, 5.0 * S), (2.7 * S, 5.4 * S), (2.7 * S, 6.0 * S), (1.6 * S, 7.6 * S), (0.4 * S, 9.4 * S), (0.0, 10.4 * S)], P(DX, DYC, 63.8), segs=8, smooth=False)
LW = []
for f in range(8):
    a = 2 * math.pi * (f + 0.5) / 8
    c = P(DX + 2.05 * math.cos(a), DYC + 2.05 * math.sin(a), 0)
    LW.append((c.x, c.y, G + 64.8 * S, 0.9 * S, 3.0 * S, (math.cos(a), math.sin(a)), 'round'))
glazed('lanternWindows', LW, M['stoneLight'], glass=M['shadow'], depth=0.3 * S, bars=False)

# ------------------------------------------------------------------ the bell tower at the south-west corner
TX0, TX1, TY0, TY1 = -56.0, -41.0, -13.0, 2.0
TXC, TYC = (TX0 + TX1) / 2, (TY0 + TY1) / 2
block('bellTower', M['stone'], TX0, TX1, TY0, TY1, -0.5, 54.0)
for zc in (20.0, 38.0):
    block(f'towerCourse{zc}', M['stoneLight'], TX0 - 0.4, TX1 + 0.4, TY0 - 0.4, TY1 + 0.4, zc, zc + 1.0)
for ex, ey in ((TX0, TY0), (TX1, TY0), (TX0, TY1), (TX1, TY1)):
    block(f'towerCornerPier{ex}{ey}', M['stoneLight'], ex - 1.3, ex + 1.3, ey - 1.3, ey + 1.3, -0.5, 54.0)
block('belfry', M['stone'], TX0 + 0.6, TX1 - 0.6, TY0 + 0.6, TY1 - 0.6, 54.0, 66.0)
block('belfryCornice', M['stoneLight'], TX0 - 0.6, TX1 + 0.6, TY0 - 0.6, TY1 + 0.6, 66.0, 67.4)
ring_balustrade(TX0 - 0.4, TX1 + 0.4, TY0 - 0.4, TY1 + 0.4, 67.4)
for ex in (TX0, TX1):
    for ey in (TY0, TY1):
        pinnacle(ex, ey, 67.4, 1.3, 8.5)
TOWER_OPEN = []
for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    for u in (-3.3, 3.3):
        x = TXC + nx * (TX1 - TX0 - 1.2) / 2 + (0 if nx else u)
        y = TYC + ny * (TY1 - TY0 - 1.2) / 2 + (u if nx else 0)
        c = P(x + nx * 0.02, y + ny * 0.02, 0)
        TOWER_OPEN.append((c.x, c.y, G + 56.0 * S, 3.6 * S, 8.4 * S, (nx, ny), 'round'))
    x = TXC + nx * (TX1 - TX0) / 2
    y = TYC + ny * (TY1 - TY0) / 2
    c = P(x + nx * 0.02, y + ny * 0.02, 0)
    TOWER_OPEN.append((c.x, c.y, G + 26.0 * S, 1.8 * S, 6.0 * S, (nx, ny), 'round'))
    TOWER_OPEN.append((c.x, c.y, G + 42.0 * S, 2.4 * S, 8.0 * S, (nx, ny), 'round'))
glazed('towerOpenings', TOWER_OPEN, M['stoneLight'], glass=M['shadow'], depth=0.5 * S, bars=False)
C8 = math.cos(math.pi / 8)


def octo(name, mat, profile, z0, smooth=False):
    return lathe(name, mat, [(a / C8 * S, h * S) for a, h in profile], (0.0, 0.0, P(0, 0, z0).z), segs=8, smooth=smooth,
                 matrix=Matrix.Translation((TXC * S, TYC * S, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))


octo('towerOctagon', M['stone'], [(5.2, 0.0), (5.2, 9.0)], 67.4)
octo('towerOctagonCornice', M['stoneLight'], [(5.6, 0.0), (5.6, 1.0)], 76.4)
OCT = []
for f in range(8):
    a = math.pi / 4 * f
    c = P(TXC + 5.22 * math.cos(a), TYC + 5.22 * math.sin(a), 0)
    OCT.append((c.x, c.y, G + 69.0 * S, 2.0 * S, 6.0 * S, (math.cos(a), math.sin(a)), 'round'))
glazed('octagonOpenings', OCT, M['stoneLight'], glass=M['shadow'], depth=0.4 * S, bars=False)
lathe('towerDome', M['stoneLight'], [(5.4 * S * math.cos(a), 6.4 * S * math.sin(a)) for a in [math.pi / 2 * k / 10 for k in range(11)]], P(TXC, TYC, 77.4), segs=16, smooth=True)
lathe('towerLantern', M['stone'], [(1.4 * S, 0.0), (1.4 * S, 3.6 * S), (1.8 * S, 4.0 * S), (0.9 * S, 5.4 * S), (0.2 * S, 9.0 * S), (0.0, 9.6 * S)], P(TXC, TYC, 83.4), segs=8)
lathe('towerCross', M['iron'], [(0.0, 0.0), (0.5 * S, 0.3 * S), (0.0, 0.8 * S)], P(TXC, TYC, 92.9), segs=8)

# ------------------------------------------------------------------ the Old Cathedral, its apses and the Torre del Gallo
OX0, OX1 = -40.0, 22.0
OY0, OY1 = -26.0, -3.0
OYC = (OY0 + OY1) / 2
block('oldNave', M['stone'], OX0, OX1, OYC - 6.0, OYC + 6.0, -0.5, 18.0)
gable_roof('oldNaveRoof', M['roofTile'], OX0 * S, OX1 * S, (OYC - 6.4) * S, (OYC + 6.4) * S, G + 18.0 * S, 4.2 * S, over=0.0, along='x')
for sy in (-1, 1):
    y0, y1 = sorted((OYC + sy * 6.0, OYC + sy * 11.5))
    block(f'oldAisle{sy}', M['stone'], OX0, OX1 - 4.0, y0, y1, -0.5, 12.0)
    bm = bmesh.new()
    yo, yi = OYC + sy * 11.9, OYC + sy * 6.0
    prof = [(yo, 12.0), (yi, 12.0), (yi, 14.2)]
    add_prism(bm, [bm.verts.new(P(OX0, y, z)) for y, z in prof], [bm.verts.new(P(OX1 - 4.0, y, z)) for y, z in prof])
    finish(f'oldAisleRoof{sy}', bm, M['roofTile'], smooth_sides=False)
block('oldTransept', M['stone'], 0.0, 11.0, OYC - 13.0, OYC + 13.0, -0.5, 16.5)
gable_roof('oldTranseptRoof', M['roofTile'], 0.0, 11.0 * S, (OYC - 13.4) * S, (OYC + 13.4) * S, G + 16.5 * S, 3.6 * S, over=0.0, along='y')
for r, y, h in ((5.6, OYC, 14.0), (3.4, OYC - 8.6, 10.0), (3.4, OYC + 8.6, 10.0)):
    lathe(f'apse{y}', M['stone'], [(r * S, 0.0), (r * S, (h + 0.5) * S), ((r + 0.4) * S, (h + 1.0) * S)], P(OX1 - 0.5, y, -0.5), segs=24)
    lathe(f'apseRoof{y}', M['roofTile'], [((r + 0.6) * S, 0.0), (0.2 * S, r * 0.4 * S)], P(OX1 - 0.5, y, h + 0.5), segs=24)
OLD_WIN = []
for i in range(5):
    x = OX0 + 5.0 + i * 8.6
    c = P(x, OYC - 11.52, 0)
    OLD_WIN.append((c.x, c.y, G + 4.0 * S, 1.6 * S, 4.2 * S, (0, -1), 'round'))
    c = P(x, OYC - 6.02, 0)
    OLD_WIN.append((c.x, c.y, G + 13.0 * S, 1.6 * S, 3.4 * S, (0, -1), 'round'))
    block(f'oldButtress{i}', M['stoneLight'], x - 4.3 - 0.7, x - 4.3 + 0.7, OYC - 12.6, OYC - 11.4, -0.5, 11.5)
for r, y in ((5.6, OYC), (3.4, OYC - 8.6), (3.4, OYC + 8.6)):
    for a in ((-0.6, 0.0, 0.6) if r > 4 else (0.0,)):
        c = P(OX1 - 0.5 + r * math.cos(a) + 0.02, y + r * math.sin(a), 0)
        OLD_WIN.append((c.x, c.y, G + (6.0 if r > 4 else 4.0) * S, 1.3 * S, 3.6 * S, (math.cos(a), math.sin(a)), 'round'))
glazed('oldWindows', OLD_WIN, M['stoneLight'], depth=0.3 * S, bars=False)

GX, GY = 5.5, OYC        # the Torre del Gallo over the crossing
block('galloBase', M['stone'], GX - 6.2, GX + 6.2, GY - 6.2, GY + 6.2, 16.0, 21.0)
lathe('galloDrum', M['stone'], [(5.0 * S, 0.0), (5.0 * S, 5.0 * S), (5.3 * S, 5.4 * S), (5.3 * S, 5.9 * S), (4.8 * S, 6.2 * S), (4.8 * S, 10.6 * S), (5.1 * S, 11.0 * S), (5.1 * S, 11.6 * S)], P(GX, GY, 21.0), segs=16)
GAL = []
for tier, (z, rr, h) in enumerate(((22.2, 5.0, 3.4), (28.0, 4.8, 3.0))):
    for f in range(16):
        a = 2 * math.pi * (f + 0.5) / 16
        c = P(GX + rr * math.cos(math.pi / 16) * math.cos(a), GY + rr * math.cos(math.pi / 16) * math.sin(a), 0)
        GAL.append((c.x, c.y, G + z * S, 1.1 * S, h * S, (math.cos(a), math.sin(a)), 'round'))
for ex in (-1, 1):                                       # the four corner turrets with their arcades and cones
    for ey in (-1, 1):
        cx, cy = GX + ex * 5.2, GY + ey * 5.2
        lathe(f'galloTurret{ex}{ey}', M['stone'], [(1.9 * S, 0.0), (1.9 * S, 11.0 * S), (2.2 * S, 11.4 * S), (2.2 * S, 11.9 * S)], P(cx, cy, 16.0), segs=16)
        lathe(f'galloTurretCone{ex}{ey}', M['scales'], [(2.3 * S, 0.0), (1.6 * S, 2.4 * S), (0.6 * S, 4.8 * S), (0.0, 5.8 * S)], P(cx, cy, 27.9), segs=16, smooth=True)
        lathe(f'galloTurretKnob{ex}{ey}', M['stoneLight'], [(0.0, 0.0), (0.4 * S, 0.3 * S), (0.0, 0.9 * S)], P(cx, cy, 33.6), segs=8, smooth=True)
        for f in range(6):
            a = 2 * math.pi * f / 6 + 0.3
            c = P(cx + 1.92 * math.cos(a), cy + 1.92 * math.sin(a), 0)
            GAL.append((c.x, c.y, G + 22.6 * S, 0.7 * S, 2.8 * S, (math.cos(a), math.sin(a)), 'round'))
glazed('galloArcades', GAL, M['stoneLight'], glass=M['shadow'], depth=0.3 * S, bars=False)
prof = [(5.3 * S, 0.0)]
for k in range(1, 13):
    t = k / 12
    prof.append((5.3 * S * (1 - t ** 1.5) ** 0.85, 11.0 * S * t))
lathe('galloDome', M['scales'], prof, P(GX, GY, 32.6), segs=32, smooth=True)
RIB = bmesh.new()
for f in range(8):
    a = 2 * math.pi * f / 8
    pts = [P(GX + (r / S + 0.15) * math.cos(a), GY + (r / S + 0.15) * math.sin(a), 32.6 + z / S) for r, z in prof]
    for p0, p1 in zip(pts, pts[1:]):
        d = p1 - p0
        rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cube(RIB, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((0.5 * S, 0.5 * S, d.length + 0.2 * S, 1)))
finish('galloRibs', RIB, M['stoneLight'], smooth_sides=False)
cylinder('galloRod', M['iron'], 0.12 * S, 3.0 * S, P(GX, GY, 43.4), segs=6)
bm = bmesh.new()                                         # the cockerel
cock = [(-1.0, 0.0), (0.6, 0.0), (1.1, 0.6), (0.8, 1.6), (0.3, 0.9), (-0.3, 1.0), (-1.2, 1.8), (-0.9, 0.6)]
add_prism(bm, [bm.verts.new(P(GX + x, GY - 0.12, 45.0 + z)) for x, z in cock], [bm.verts.new(P(GX + x, GY + 0.12, 45.0 + z)) for x, z in cock])
finish('galloCockerel', bm, M['iron'], smooth_sides=False)

# ------------------------------------------------------------------ the cloister and its garden, south of the Old Cathedral
CX0, CX1, CY0, CY1 = -30.0, 14.0, -58.0, -30.0
for name, (x0, x1, y0, y1) in (('cloisterN', (CX0, CX1, CY1 - 6.0, CY1)), ('cloisterS', (CX0, CX1, CY0, CY0 + 6.0)),
                               ('cloisterW', (CX0, CX0 + 6.0, CY0 + 6.0, CY1 - 6.0)), ('cloisterE', (CX1 - 6.0, CX1, CY0 + 6.0, CY1 - 6.0))):
    block(name, M['stone'], x0, x1, y0, y1, -0.5, 8.0)
    along = 'x' if (x1 - x0) > (y1 - y0) else 'y'
    gable_roof(name + 'Roof', M['roofTile'], x0 * S, x1 * S, y0 * S, y1 * S, G + 8.0 * S, 2.6 * S, over=0.4 * S, along=along)
slab('cloisterGarden', M['lawn'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in ((CX0 + 6.0, CY0 + 6.0), (CX1 - 6.0, CY0 + 6.0), (CX1 - 6.0, CY1 - 6.0), (CX0 + 6.0, CY1 - 6.0))], G, G + 0.3 * S, margin=0.02)
ARC = []
for i in range(7):
    x = CX0 + 9.0 + i * (CX1 - CX0 - 18.0) / 6
    for y, n in ((CY1 - 6.02, (0, -1)), (CY0 + 6.02, (0, 1)), (CY0 - 0.02, (0, -1))):
        c = P(x, y, 0)
        ARC.append((c.x, c.y, G + 0.0, 2.6 * S, 5.0 * S, n, 'round'))
for j in range(3):
    y = CY0 + 9.0 + j * (CY1 - CY0 - 18.0) / 2
    for x, n in ((CX0 + 6.02, (1, 0)), (CX1 - 6.02, (-1, 0)), (CX0 - 0.02, (-1, 0))):
        c = P(x, y, 0)
        ARC.append((c.x, c.y, G + 0.0, 2.6 * S, 5.0 * S, n, 'round'))
glazed('cloisterArches', ARC, M['stoneLight'], glass=M['shadow'], depth=0.4 * S, bars=False)
for x, y in ((CX0 + 11.0, CY0 + 10.0), (CX1 - 11.0, CY1 - 10.0), (CX0 + 11.0, CY1 - 10.0), (CX1 - 11.0, CY0 + 10.0)):
    c = P(x, y, 0)
    cypress(f'cloisterCypress{x}{y}', c.x, c.y, h=12.0 * S, r=1.6 * S)

# ------------------------------------------------------------------ the town round about: the Plaza de Anaya's trees, the houses, people
R_EDGE = 1.43
TAKEN = [(-62.0, 57.0, -16.0, 54.0), (-44.0, 31.0, -31.0, 1.0), (CX0 - 3.0, CX1 + 3.0, CY0 - 3.0, CY1 + 1.0),
         (-46.0, 62.0, 54.0, 76.0), (-200.0, -60.0, -60.0, 66.0)]
WIN, HDOORS = [], []


def house(k, x0, x1, y0, y1, h, mat):
    c = P((x0 + x1) / 2, (y0 + y1) / 2, 0)
    box(f'house{k}', mat, (c.x, c.y, c.z + h * S / 2 - 0.25 * S), ((x1 - x0) * S, (y1 - y0) * S, (h + 0.5) * S), bevel=0.0015)
    if (x1 - x0) > (y1 - y0) * 1.3:
        gable_roof(f'houseRoof{k}', M['roofTile'], x0 * S, x1 * S, y0 * S, y1 * S, c.z + h * S, 4.0 * S, over=0.4 * S, along='x')
    else:
        hip_roof(f'houseRoof{k}', M['roofTile'], c.x, c.y, c.z + h * S, (x1 - x0 + 0.8) * S, (y1 - y0 + 0.8) * S, 3.6 * S, over=0.0)
    floors = int(h / 3.3)
    for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        length = (y1 - y0) if nx else (x1 - x0)
        n = max(1, int(length / 3.6))
        for f in range(floors):
            for i in range(n):
                u = (y0 if nx else x0) + length * (i + 0.5) / n
                xx = (x1 if nx > 0 else x0) + nx * 0.03 if nx else u
                yy = u if nx else (y1 if ny > 0 else y0) + ny * 0.03
                c2 = P(xx, yy, 0)
                if f == 0:
                    if i == n // 2 and ny == -1:
                        HDOORS.append((c2.x, c2.y, G, 1.4 * S, 2.5 * S, (nx, ny), 'rect'))
                    continue
                WIN.append((c2.x, c2.y, G + (f * 3.3 + 0.6) * S, 1.1 * S, 1.7 * S, (nx, ny), 'rect'))


k = 0
y = -124.0
while y < 124.0:
    y0, y1 = y, y + 13.0
    y += 17.0
    x = -124.0 + rng.uniform(0.0, 8.0)
    while x < 124.0:
        w = rng.uniform(9.0, 15.0)
        xa, xb = x, x + w - 0.8
        x += w + (5.0 if rng.random() < 0.15 else 0.0)
        corners = [(xx * S, yy * S) for xx in (xa, xb) for yy in (y0, y1)]
        if max(math.hypot(*c) for c in corners) > R_EDGE - 0.02 or any(not (xb < a or xa > b or y1 < c_ or y0 > d) for a, b, c_, d in TAKEN):
            continue
        front = ((xa + xb) / 2 * 0.79 + (y0 + y1) / 2 * 0.62) < -30.0
        house(k, xa, xb, y0, y1, rng.choice((8.0, 9.0, 10.0)) if front else rng.choice((10.0, 12.0, 13.0, 15.0)), HOUSE[k % len(HOUSE)])
        k += 1
glazed('houseWindows', WIN, M['frame'], depth=0.25 * S)
glazed('houseDoors', HDOORS, M['frame'], glass=M['door'], depth=0.3 * S, bars=False)
blobs, blobs2 = [], []
for j in range(5):                                       # the Plaza de Anaya's trees, north of the New Cathedral
    for i in range(9):
        x, y = -40.0 + i * 11.0 + rng.uniform(-1.5, 1.5), 57.5 + j * 1.6
        if j > 0 or math.hypot(x * S, y * S) > 1.36:
            continue
        r = rng.uniform(3.2, 4.0)
        (blobs if i % 3 else blobs2).append(((x * S, y * S, G + (2.6 + r * 0.9) * S), r * S, 0.95))
for x, y in [(-70.0, 52.0 - 9.0 * i) for i in range(8)] + [(-50.0 + 9.0 * i, -24.0 - (i % 2) * 2.0) for i in range(0)] + [(-62.0, -40.0), (-52.0, -48.0), (-70.0, -30.0), (-44.0, -40.0)]:
    r = rng.uniform(3.0, 3.8)
    (blobs if x < 0 else blobs2).append(((x * S, y * S, G + (2.6 + r * 0.9) * S), r * S, 0.95))
for b in blobs + blobs2:
    cylinder(f'trunk{b[0][0]:.3f}{b[0][1]:.3f}', M['trunk'], 0.35 * S, 3.0 * S, (b[0][0], b[0][1], G), segs=8)
ground_tile(lambda x, y: 0.0, [M['plaza'], M['lawn']], lambda z, nz, x, y: 1 if (-200.0 * S <= x <= -80.0 * S and -58.0 * S <= y <= 64.0 * S) else 0,
            rings=320, segs=900)     # one piece with the base: the garden runs out over the edge
for k2 in range(900):                                    # the garden by the old walls, west of the cathedrals
    x, y = rng.uniform(-110.0, -82.0), rng.uniform(-56.0, 62.0)
    if math.hypot(x * S, y * S) > 1.36 or rng.random() > 0.35:
        continue
    r = rng.uniform(2.6, 3.6)
    (blobs if rng.random() < 0.55 else blobs2).append(((x * S, y * S, G + (2.4 + r * 0.9) * S), r * S, 0.95))
for x, y in ((-70.0, -40.0), (-58.0, -52.0), (-48.0, -38.0), (-66.0, -26.0), (-54.0, -24.0), (-40.0, -50.0), (-76.0, -52.0)):
    r = rng.uniform(3.0, 3.8)
    (blobs if rng.random() < 0.6 else blobs2).append(((x * S, y * S, G + (2.6 + r * 0.9) * S), r * S, 0.95))
    cylinder(f'patioTrunk{x}{y}', M['trunk'], 0.35 * S, 3.0 * S, (x * S, y * S, G), segs=8)
blob_cloud('plazaTrees', M['leaf'], blobs)
blob_cloud('plazaTreesDark', M['leafDark'], blobs2)
for k2 in range(26):
    x, y = rng.uniform(-75.0, 62.0), rng.uniform(-66.0, 64.0)
    if any(a <= x <= b and c_ <= y <= d for a, b, c_, d in TAKEN) or math.hypot(x * S, y * S) > 1.3:
        continue
    c = P(x, y, 0)
    person(f'p{k2}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k2 % 6], z=G, scale=0.5)

finish('pinnacles', PIN, M['stoneLight'], smooth_sides=False)
finish('balustrades', BAL, M['stoneLight'], smooth_sides=False)
R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('salamanca')
