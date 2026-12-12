# Buckingham Palace in the high-quality look (hq.py), laid out in metres (the memorial drawn nearer):
# the east front of Portland stone, Aston Webb's: the rusticated ground floor with its three arches
# into the quadrangle, the giant order of columns on the middle and end pavilions and pilasters between,
# the tall first-floor windows under their pediments, the second floor's, the entablature, cornice and
# balustrade, the middle pavilion's pediment with the royal arms, the end pavilions' attics, the balcony,
# the lead roofs and chimneys, the Royal Standard flying; the wings round the quadrangle behind; the
# forecourt of gravel inside its black and gilt railings and gates, the sentry boxes and the guards in
# their bearskins; the Victoria Memorial on its island of marble, its steps, basins and pedestal, the
# gilded Victory on top (the scanned Winged Victory of Samothrace in _sources/winged-victory/,
# CosmoWenman, CC BY 4.0); the red roads round it and the Mall, the Memorial Gardens' red beds, the
# parks' plane trees, and people.
# Run: blender -b --factory-startup -P buckingham-palace.py -- buckingham-palace-1024.png 1024 buckingham-palace.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1837)
S = 0.018               # metres to the tile's units
OY = -0.06              # the east front's face, on the tile
Z0 = G
RC = (PLINTH_R - 0.04) / S

M['portland'] = cavity(material('portlandBP', '#ece7db', 0.62, vary='#e0dace', vary_scale=22, bump=0.1, bump_scale=160), 0.02, 0.45)
M['rustic'] = cavity(banded(material('rusticBP', '#e2dccf', 0.66, vary='#d6cfc1', vary_scale=22, bump=0.1, bump_scale=160), 'Z', 140.0, strength=0.7), 0.02, 0.45)
M['bpFrame'] = cavity(material('bpFrame', '#f6f3ec', 0.5), 0.015, 0.5)
M['bpGlass'] = material('bpGlass', '#2b3846', 0.22, vary='#364556', vary_scale=30)
M['bpDark'] = material('bpDark', '#2a2624', 0.85)
M['bpLead'] = cavity(banded(material('bpLead', '#7c878f', 0.5, vary='#727d85', vary_scale=14, metallic=0.25), 'X', 260.0, strength=0.4), 0.02, 0.6)
M['railing'] = material('railingBlack', '#1d1f22', 0.45, metallic=0.5)
M['redRoad'] = material('redRoadBP', '#b14d38', 0.85, vary='#a34531', vary_scale=40, bump=0.1, bump_scale=300)
M['asphalt'] = material('asphaltBP', '#55565a', 0.9, vary='#4d4e52', vary_scale=40)
M['pavement'] = cavity(ashlar('pavementBP', '#bab5ab', '#a7a298', '#c3beb4', 1.2, 1.2, S, rough=0.85), 0.02, 0.6)
M['bpGravel'] = material('forecourtGravel', '#b09774', 0.92, vary='#a38966', vary_scale=60, bump=0.3, bump_scale=600)
M['memorialMarble'] = cavity(material('memorialMarble', '#f4f2ed', 0.35, vary='#e8e5de', vary_scale=18, bump=0.05, bump_scale=120, sss=0.04), 0.02, 0.45)
M['flowers'] = material('geraniums', '#c8233a', 0.7, vary='#e14a5c', vary_scale=90, bump=0.6, bump_scale=500)
M['standardRed'] = material('standardRed', '#c8202f', 0.6)
M['standardGold'] = material('standardGold', '#f0c22e', 0.6)
M['standardBlue'] = material('standardBlue', '#2c4fa3', 0.6)
M['guardRed'] = material('guardRed', '#c21f2a', 0.6)


def P(x, y, z):
    return Vector((x * S, OY + y * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x * S, OY + y * S) / S


def plan(pts):
    return [(x * S, OY + y * S) for x, y in pts]


def blk(bm, x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    c = P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def one(name, mat, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    blk(bm, x0, x1, y0, y1, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def balusters(bm, x0, x1, y, z0, h, step=0.75):
    n = max(1, int((x1 - x0) / step))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.2 * S, radius2=0.14 * S, depth=h * S, matrix=Matrix.Translation(P(x, y, z0 + h / 2)))


BEFORE = set(bpy.data.objects)
MY = -44.0              # the Victoria Memorial
RY = -18.0              # the forecourt's railings

# ------------------------------------------------------------------ the ground: roads, the forecourt, the gardens
slab('frontRoad', M['asphalt'], plan(((-90.0, -31.0), (90.0, -31.0), (90.0, -22.6), (-90.0, -22.6))), Z0 - 0.001, Z0 + 0.0018, margin=0.01)
slab('pavement', M['pavement'], plan(((-90.0, -22.6), (90.0, -22.6), (90.0, RY + 0.4), (-90.0, RY + 0.4))), Z0 - 0.001, Z0 + 0.0026, margin=0.01)
slab('forecourt', M['bpGravel'], plan(((-60.0, RY + 0.4), (60.0, RY + 0.4), (60.0, 2.0), (-60.0, 2.0))), Z0 - 0.001, Z0 + 0.0022, margin=0.01)
annulus('memorialRing', M['redRoad'], 21.0 * S, 12.6 * S, Z0 - 0.001, Z0 + 0.0021, segs=128, center=(0.0, P(0, MY, 0).y))
slab('mall', M['redRoad'], plan(((-10.0, MY - 12.0), (10.0, MY - 12.0), (11.5, -120.0), (-11.5, -120.0))), Z0 - 0.001, Z0 + 0.0019, margin=0.01)
for s in (-1, 1):
    slab(f'mallPath{s}', M['pavement'], plan(((s * 10.0, MY - 18.0), (s * 15.5, MY - 18.0), (s * 17.0, -120.0), (s * 11.5, -120.0))), Z0 - 0.001, Z0 + 0.0017, margin=0.01)
# the Memorial Gardens: beds of red geraniums in curves round the island, edged with low hedges
for s in (-1, 1):
    for a0, a1 in ((160.0, 190.0), (198.0, 226.0)):
        a0r, a1r = math.radians(a0), math.radians(a1)
        if s == 1:
            a0r, a1r = math.pi - a1r, math.pi - a0r
        pts = [(26.0 * math.cos(a0r + (a1r - a0r) * t / 16), MY + 26.0 * math.sin(a0r + (a1r - a0r) * t / 16)) for t in range(17)]
        pts += [(31.0 * math.cos(a1r - (a1r - a0r) * t / 16), MY + 31.0 * math.sin(a1r - (a1r - a0r) * t / 16)) for t in range(17)]
        slab(f'bed{s}{int(a0)}', M['flowers'], plan(pts), Z0 - 0.001, Z0 + 0.0045, margin=0.02)
        tube(f'hedge{s}{int(a0)}', M['leafDark'], [P(32.0 * math.cos(a0r + (a1r - a0r) * t / 16), MY + 32.0 * math.sin(a0r + (a1r - a0r) * t / 16), 0.5) for t in range(17)], 0.55 * S)

# ------------------------------------------------------------------ the east front
W, H = 108.0, 22.0
BAY = W / 21
SECTIONS = ((-W / 2, -W / 2 + 3 * BAY, 1.6), (-W / 2 + 3 * BAY, -W / 2 + 8 * BAY, 0.0), (-W / 2 + 8 * BAY, W / 2 - 8 * BAY, 2.4),
            (W / 2 - 8 * BAY, W / 2 - 3 * BAY, 0.0), (W / 2 - 3 * BAY, W / 2, 1.6))
CW = W / 2 - 8 * BAY    # the middle pavilion's half-width


def proj(x):
    for x0, x1, p in SECTIONS:
        if x0 - 0.01 <= x <= x1 + 0.01:
            return p
    return 0.0


one('mainBlock', M['portland'], -W / 2, W / 2, 0.0, 18.0, 0.0, H)
REL, RUS, BAL = bmesh.new(), bmesh.new(), bmesh.new()
for x0, x1, p in SECTIONS:
    if p:
        blk(REL, x0, x1, -p, 0.01, 0.0, H)                                          # the pavilions, stepped forward
    blk(RUS, x0 - (0.3 if x0 == -W / 2 else 0.0), x1 + (0.3 if x1 == W / 2 else 0.0), -p - 0.35, -p + 0.01, 0.0, 8.0)   # the rusticated ground floor
    blk(REL, x0, x1, -p - 0.6, -p, 8.0, 8.5)                                         # the string course
    blk(REL, x0, x1, -p - 0.5, -p, 20.2, 21.6)                                       # architrave and frieze
    blk(REL, x0 - 0.3, x1 + 0.3, -p - 1.3, -p + 0.2, 21.6, 22.5)                    # the cornice
    if not (p == 2.4):
        top = 22.5 if p == 0.0 else 25.2
        if p == 1.6:                                                               # the end pavilions' attics
            blk(REL, x0 + 0.2, x1 - 0.2, -p - 0.2, -p + 6.0, 22.5, 24.6)
            blk(REL, x0, x1, -p - 0.8, -p + 6.2, 24.6, 25.2)
        balusters(BAL, x0 + 0.3, x1 - 0.3, -p - 0.4, top, 1.0)
        blk(REL, x0, x1, -p - 0.75, -p - 0.05, top + 1.0, top + 1.3)
        blk(REL, x0, x1, -p - 0.75, -p - 0.05, top - 0.0001, top + 0.15)
# columns on the pavilions, pilasters between, their pedestals on the balustrade
COLS = []
for k in range(22):
    x = -W / 2 + BAY * k
    p = max(proj(x - 0.5), proj(x + 0.5))
    edge = k in (0, 21)
    xx = x + (1.0 if k == 0 else (-1.0 if k == 21 else 0.0))
    if p > 0.0 and (abs(x) <= CW + 0.1 or abs(x) >= W / 2 - 3 * BAY - 0.1):
        COLS.append((xx, -p))
    else:
        blk(REL, xx - 0.55, xx + 0.55, -p - 0.3, -p, 8.5, 20.2)
for k, (x, y) in enumerate(COLS):
    lathe(f'column{k}', M['portland'], [(r * S, z * S) for r, z in ((0.85, 0.0), (0.85, 0.5), (0.68, 0.7), (0.62, 1.0), (0.54, 10.4), (0.62, 10.6), (0.78, 11.2), (0.92, 11.7))], P(x, y - 0.7, 8.5), segs=16, smooth=True)
    blk(REL, x - 0.95, x + 0.95, y - 1.65, y + 0.01, 8.5, 8.8)
    blk(REL, x - 1.0, x + 1.0, y - 1.7, y + 0.01, 20.2, 20.4)
    if abs(x) > CW + 1.0:
        blk(REL, x - 0.7, x + 0.7, y - 0.95, y - 0.05, 22.5 if abs(x) < W / 2 - 3 * BAY - 0.1 else 25.2, (22.5 if abs(x) < W / 2 - 3 * BAY - 0.1 else 25.2) + 1.6)
# the middle pavilion's pediment, its raking cornice, the royal arms
bm = bmesh.new()
tri = [(-CW - 0.4, 22.5), (CW + 0.4, 22.5), (0.0, 28.0)]
add_prism(bm, [bm.verts.new(P(u, -2.4 - 0.4, z)) for u, z in tri], [bm.verts.new(P(u, 4.0, z)) for u, z in tri])
finish('pediment', bm, M['portland'], smooth_sides=False)
bm = bmesh.new()
for u0, z0, u1, z1 in ((-CW - 1.0, 22.4, 0.0, 28.6), (CW + 1.0, 22.4, 0.0, 28.6)):
    d = Vector((u1 - u0, 0, z1 - z0))
    ln = d.length
    rot = Matrix.Rotation(math.atan2(z1 - z0, u1 - u0), 4, 'Y')
    c = P((u0 + u1) / 2, -3.2, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(-math.atan2(z1 - z0, u1 - u0), 4, 'Y') @ Matrix.Diagonal((ln * S, 1.4 * S, 0.7 * S, 1)))
finish('rakingCornice', bm, M['portland'], smooth_sides=False)
lathe('arms', M['gold'], [(0.0, 0.0), (1.5 * S, 0.3 * S), (1.4 * S, 2.4 * S), (0.0, 2.8 * S)], P(0, -2.9, 23.3), segs=16, smooth=True, sy=0.3)
for s in (-1, 1):
    lathe(f'armsSupporter{s}', M['gold'], [(0.0, 0.0), (0.9 * S, 0.2 * S), (0.8 * S, 1.6 * S), (0.0, 1.9 * S)], P(s * 2.6, -2.9, 23.2), segs=12, smooth=True, sy=0.35)
# the windows: the ground floor's in the rustication, the first floor's under pediments, the second's
OPEN, DOORS, GATES = [], [], []
PED = bmesh.new()
for k in range(21):
    x = -W / 2 + BAY * (k + 0.5)
    p = proj(x)
    fy = -p
    if abs(x) > 9.0:
        q = P(x, fy - 0.35, 2.2)
        OPEN.append((q.x, q.y, q.z, 2.0 * S, 3.4 * S, (0, -1), 'rect'))
    q = P(x, fy, 9.4 if abs(x) > 9.0 else 8.8)
    if abs(x) < 9.0:
        DOORS.append((q.x, q.y, q.z, 2.2 * S, 5.4 * S, (0, -1), 'rect'))
    else:
        OPEN.append((q.x, q.y, q.z, 2.1 * S, 4.8 * S, (0, -1), 'rect'))
    q = P(x, fy, 16.4)
    OPEN.append((q.x, q.y, q.z, 2.0 * S, 3.0 * S, (0, -1), 'rect'))
    zt = 14.8
    if k % 2 == 0:
        tri = [(-1.7, zt), (1.7, zt), (0.0, zt + 1.1)]
        add_prism(PED, [PED.verts.new(P(x + u, fy - 0.75, z)) for u, z in tri], [PED.verts.new(P(x + u, fy + 0.01, z)) for u, z in tri])
    else:
        blk(PED, x - 1.7, x + 1.7, fy - 0.7, fy + 0.01, zt, zt + 0.55)
    for u in (-1.35, 1.35):
        blk(PED, x + u - 0.22, x + u + 0.22, fy - 0.45, fy + 0.01, zt - 0.9, zt)
finish('windowPediments', PED, M['portland'], smooth_sides=False)
for u in (-6.0, 0.0, 6.0):                                                         # the arches into the quadrangle
    q = P(u, -2.4 - 0.35, 0.0)
    GATES.append((q.x, q.y, q.z, 3.8 * S, 6.6 * S, (0, -1), 'round'))
windows('archFrames', M['portland'], [(x, y, z, w + 1.2 * S, h + 0.6 * S, f, s) for x, y, z, w, h, f, s in GATES], depth=0.6 * S)
windows('arches', M['bpDark'], GATES, depth=0.75 * S)
bm = bmesh.new()
for u in (-6.0, 0.0, 6.0):
    for j in range(9):
        x = u - 1.6 + 3.2 * j / 8
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, -2.4 - 0.8, 2.6)) @ Matrix.Diagonal((0.1 * S, 0.1 * S, 5.2 * S, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(u, -2.4 - 0.8, 3.0)) @ Matrix.Diagonal((3.6 * S, 0.12 * S, 0.14 * S, 1)))
finish('archGates', bm, M['railing'], smooth_sides=False)
glazed('windows', OPEN, M['bpFrame'], glass=None, depth=0.5 * S)
for ob in (bpy.data.objects['windows'],):
    ob.data.materials[0] = M['bpGlass']
glazed('balconyDoors', DOORS, M['bpFrame'], depth=0.5 * S)
bpy.data.objects['balconyDoors'].data.materials[0] = M['bpGlass']
# the balcony over the arches
blk(REL, -9.6, 9.6, -2.4 - 3.2, -2.4, 8.0, 8.7)
for u in (-8.9, -3.0, 3.0, 8.9):
    blk(REL, u - 0.35, u + 0.35, -2.4 - 2.8, -2.4, 6.6, 8.0)
blk(REL, -9.6, 9.6, -2.4 - 3.15, -2.4 - 2.6, 9.7, 10.0)
for s in (-1, 1):
    blk(REL, s * 9.35 - 0.25, s * 9.35 + 0.25, -2.4 - 3.15, -2.4, 8.7, 10.0)
balusters(BAL, -9.1, 9.1, -2.4 - 2.9, 8.7, 1.0, step=0.55)
finish('relief', REL, M['portland'], smooth_sides=False)
finish('rustication', RUS, M['rustic'], smooth_sides=False)
finish('balusters', BAL, M['portland'], smooth_all=True)
# the roofs and chimneys, the Royal Standard
hip_roof('roof', M['bpLead'], 0.0, OY + 9.0 * S, Z0 + 22.4 * S, (W - 4.0) * S, 15.0 * S, 4.5 * S, over=0.0)
bm = bmesh.new()
for x in (-44.0, -30.0, -18.0, 18.0, 30.0, 44.0):
    for y in (3.5, 14.5):
        blk(bm, x - 1.6, x + 1.6, y - 0.8, y + 0.8, 22.4, 28.0)
finish('chimneys', bm, M['portland'], smooth_sides=False)
bm = bmesh.new()
for x in (-44.0, -30.0, -18.0, 18.0, 30.0, 44.0):
    for y in (3.5, 14.5):
        blk(bm, x - 1.8, x + 1.8, y - 1.0, y + 1.0, 28.0, 28.5)
finish('chimneyCaps', bm, M['portland'], smooth_sides=False)
cylinder('flagstaff', M['bpFrame'], 0.2 * S, 14.0 * S, P(0, 9.0, 26.0), segs=8)
for k, (u, v, mat) in enumerate(((0, 0, 'standardRed'), (1, 0, 'standardGold'), (0, 1, 'standardBlue'), (1, 1, 'standardRed'))):
    one(f'standard{k}', M[mat], 0.3 + 2.6 * u, 0.3 + 2.6 * (u + 1), 8.95, 9.05, 39.6 - 1.7 * (v + 1), 39.6 - 1.7 * v)

# ------------------------------------------------------------------ the wings round the quadrangle
WIN2 = []
for s in (-1, 1):
    one(f'sideWing{s}', M['portland'], s * 36.0, s * 54.0, 18.0, 52.0, 0.0, 20.0)
    one(f'sideWingCornice{s}', M['portland'], s * 35.6, s * 54.4, 17.9, 52.4, 19.4, 20.2)
    hip_roof(f'sideWingRoof{s}', M['bpLead'], s * 45.0 * S, OY + 35.0 * S, Z0 + 20.2 * S, 16.0 * S, 32.0 * S, 4.0 * S, over=0.0)
    for k in range(8):
        y = 21.0 + 4.0 * k
        for z0, h in ((2.4, 3.0), (8.6, 4.0), (14.6, 3.0)):
            for xf, nx in ((s * 54.0, s), (s * 36.0, -s)):
                if xf == s * 36.0 and y > 38.0:
                    continue
                q = P(xf, y, z0)
                WIN2.append((q.x, q.y, q.z, 1.8 * S, h * S, (nx, 0), 'rect'))
one('westWing', M['portland'], -36.0, 36.0, 40.0, 52.0, 0.0, 20.0)
one('westWingCornice', M['portland'], -36.0, 36.0, 39.6, 52.4, 19.4, 20.2)
hip_roof('westWingRoof', M['bpLead'], 0.0, OY + 46.0 * S, Z0 + 20.2 * S, 72.0 * S, 12.0 * S, 3.4 * S, over=0.0)
for k in range(14):
    x = -33.0 + 66.0 * k / 13
    for z0, h in ((2.4, 3.0), (8.6, 4.0), (14.6, 3.0)):
        q = P(x, 40.0, z0)
        WIN2.append((q.x, q.y, q.z, 1.8 * S, h * S, (0, -1), 'rect'))
for x in range(-30, 31, 6):
    for z0, h in ((8.6, 4.0), (14.6, 3.0)):
        q = P(x, 18.0, z0)
        WIN2.append((q.x, q.y, q.z, 1.8 * S, h * S, (0, 1), 'rect'))
glazed('wingWindows', WIN2, M['bpFrame'], depth=0.5 * S)
bpy.data.objects['wingWindows'].data.materials[0] = M['bpGlass']
slab('quadrangle', M['bpGravel'], plan(((-36.0, 18.0), (36.0, 18.0), (36.0, 40.0), (-36.0, 40.0))), Z0 - 0.001, Z0 + 0.0024, margin=0.01)

# ------------------------------------------------------------------ the railings and gates, the sentry boxes and guards
bm = bmesh.new()
tips = bmesh.new()
GATE_X = (-30.0, 0.0, 30.0)
for k in range(int(120 / 0.7) + 1):
    x = -60.0 + 0.7 * k
    if any(abs(x - g) < (4.6 if g == 0.0 else 3.2) for g in GATE_X):
        continue
    blk(bm, x - 0.06, x + 0.06, RY - 0.06, RY + 0.06, 0.0, 2.8)
    blk(tips, x - 0.12, x + 0.12, RY - 0.12, RY + 0.12, 2.8, 3.05)
for s in (-1, 1):
    for k in range(int(18 / 0.7) + 1):
        y = RY + 0.7 * k
        blk(bm, s * 60.0 - 0.06, s * 60.0 + 0.06, y - 0.06, y + 0.06, 0.0, 2.8)
        blk(tips, s * 60.0 - 0.12, s * 60.0 + 0.12, y - 0.12, y + 0.12, 2.8, 3.05)
    blk(bm, s * 60.0 - 0.1, s * 60.0 + 0.1, RY, 0.0, 2.55, 2.7)
    blk(bm, s * 60.0 - 0.1, s * 60.0 + 0.1, RY, 0.0, 0.3, 0.45)
for x0, x1 in ((-60.0, -33.2), (-26.8, -4.6), (4.6, 26.8), (33.2, 60.0)):
    blk(bm, x0, x1, RY - 0.1, RY + 0.1, 2.55, 2.7)
    blk(bm, x0, x1, RY - 0.1, RY + 0.1, 0.3, 0.45)
for g in GATE_X:
    hw = 3.6 if g == 0.0 else 2.2
    n = int(2 * hw / 0.35)
    for j in range(n + 1):
        x = g - hw + 2 * hw * j / n
        h = 3.6 + (1.4 if g == 0.0 else 0.8) * (1 - (2 * (x - g) / (2 * hw)) ** 2)
        blk(bm, x - 0.06, x + 0.06, RY - 0.06, RY + 0.06, 0.0, h)
    blk(bm, g - hw, g + hw, RY - 0.1, RY + 0.1, 2.0, 2.2)
    blk(bm, g - hw, g + hw, RY - 0.1, RY + 0.1, 0.3, 0.5)
finish('railings', bm, M['railing'], smooth_sides=False)
finish('railingTips', tips, M['gold'], smooth_sides=False)
for g in GATE_X:
    hw = 3.6 if g == 0.0 else 2.2
    lathe(f'gateCrest{g}', M['gold'], [(0.0, 0.0), (1.1 * S, 0.3 * S), (0.9 * S, 1.7 * S), (0.0, 2.2 * S)], P(g, RY, (5.0 if g == 0.0 else 4.4)), segs=12, smooth=True, sy=0.3)
    for s in (-1, 1):
        px = g + s * (hw + 0.9)
        one(f'gatePier{g}{s}', M['portland'], px - 0.9, px + 0.9, RY - 0.9, RY + 0.9, 0.0, 5.6)
        one(f'gatePierCap{g}{s}', M['portland'], px - 1.1, px + 1.1, RY - 1.1, RY + 1.1, 5.6, 6.1)
        lathe(f'gateLamp{g}{s}', M['railing'], [(0.3 * S, 0.0), (0.55 * S, 0.4 * S), (0.6 * S, 1.3 * S), (0.2 * S, 1.6 * S), (0.0, 2.0 * S)], P(px, RY, 6.1), segs=8)
        lathe(f'gateLampTop{g}{s}', M['gold'], [(0.18 * S, 0.0), (0.0, 0.5 * S)], P(px, RY, 8.1), segs=8)
SC = 1.75 * S / 0.075 * 1.5
for k, x in enumerate((-22.0, -14.0, 14.0, 22.0)):
    one(f'sentryBox{k}', M['railing'], x - 0.8, x + 0.8, -7.4, -5.8, 0.0, 3.0)
    one(f'sentryBoxDoor{k}', M['bpDark'], x - 0.55, x + 0.55, -7.45, -6.8, 0.0, 2.4)
    hip_roof(f'sentryRoof{k}', M['railing'], x * S, OY - 6.6 * S, Z0 + 3.0 * S, 2.0 * S, 2.0 * S, 1.0 * S, over=0.0)
    lathe(f'sentryCrown{k}', M['gold'], [(0.25 * S, 0.0), (0.3 * S, 0.3 * S), (0.0, 0.6 * S)], P(x, -6.6, 4.0), segs=8)
    q = P(x, -9.0, 0.0)
    person(f'guard{k}', q.x, q.y, 0.0, 'guardRed', scale=SC, z=Z0 + 0.0022)
    bpy.data.objects[f'guard{k}legs'].data.materials[0] = M['railing']
    cylinder(f'bearskin{k}', M['railing'], 0.0085 * SC, 0.02 * SC, (q.x, q.y, Z0 + 0.0022 + 0.062 * SC), segs=12, r2=0.0075 * SC)

# ------------------------------------------------------------------ the Victoria Memorial
def square(name, mat, half, z0, z1, x=0.0, y=MY):
    lathe(name, mat, [(half * math.sqrt(2) * S, 0.0), (half * math.sqrt(2) * S, (z1 - z0) * S)], (0.0, 0.0, 0.0), segs=4, matrix=Matrix.Translation(P(x, y, z0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


lathe('memorialIsland', M['memorialMarble'], [(12.6 * S, 0.0), (12.6 * S, 0.45 * S), (11.8 * S, 0.45 * S), (11.8 * S, 0.9 * S), (11.0 * S, 0.9 * S), (11.0 * S, 1.3 * S), (0.0, 1.3 * S)], P(0, MY, 0.0), segs=96)
annulus('memorialBasin', M['water'], 10.0 * S, 7.4 * S, Z0 + 1.25 * S, Z0 + 1.6 * S, segs=96, center=(0.0, P(0, MY, 0).y))
annulus('basinLip', M['memorialMarble'], 10.7 * S, 10.0 * S, Z0 + 1.25 * S, Z0 + 2.1 * S, segs=96, center=(0.0, P(0, MY, 0).y))
annulus('basinInnerLip', M['memorialMarble'], 7.4 * S, 6.8 * S, Z0 + 1.25 * S, Z0 + 1.9 * S, segs=64, center=(0.0, P(0, MY, 0).y))
square('memorialStep1', M['memorialMarble'], 6.4, 1.25, 2.2)
square('memorialStep2', M['memorialMarble'], 5.6, 2.2, 3.2)
square('memorialPedestal', M['memorialMarble'], 4.4, 3.2, 9.6)
square('memorialCornice', M['memorialMarble'], 4.9, 9.6, 10.3)
square('memorialUpper', M['memorialMarble'], 3.2, 10.3, 14.0)
square('memorialUpperCornice', M['memorialMarble'], 3.6, 14.0, 14.6)
PAN = []
for a, nrm in ((0, (0, -1)), (1, (1, 0)), (2, (0, 1)), (3, (-1, 0))):
    nx, ny = nrm
    q = P(nx * 4.4, MY + ny * 4.4, 4.4)
    PAN.append((q.x, q.y, q.z, 5.0 * S, 4.2 * S, nrm, 'round'))
    q = P(nx * 3.2, MY + ny * 3.2, 11.0)
    PAN.append((q.x, q.y, q.z, 3.6 * S, 2.6 * S, nrm, 'rect'))
windows('memorialPanels', M['memorialMarble'], PAN, depth=0.6 * S)
windows('memorialPanelsInner', M['shadow'], [(x, y, z + 0.3 * S, w - 0.8 * S, h - 0.6 * S, f, s) for x, y, z, w, h, f, s in PAN], depth=0.3 * S)
lathe('memorialDrum', M['memorialMarble'], [(2.4 * S, 0.0), (2.4 * S, 1.8 * S), (2.7 * S, 2.0 * S), (2.7 * S, 2.4 * S), (1.6 * S, 2.6 * S), (1.4 * S, 3.2 * S), (0.0, 3.3 * S)], P(0, MY, 14.6), segs=32, smooth=True)
cylinder('memorialGoldBand', M['gold'], 2.45 * S, 0.4 * S, P(0, MY, 15.4), segs=32)
lathe('victoryGlobe', M['gold'], [(0.0, 0.0), (1.1 * S, 0.3 * S), (1.25 * S, 0.9 * S), (0.0, 1.1 * S)], P(0, MY, 17.8), segs=16, smooth=True)
src = import_model('winged-victory', 'victory')
if src is not None:
    stand_sourced(src, cut=0.1, turn=0.0, height=6.0 * S, z=Z0 + 18.8 * S, mat=M['gold'], report=False)
    src.data.transform(Matrix.Translation(P(0, MY, 0) - Vector((0, 0, Z0))))

# ------------------------------------------------------------------ the parks' plane trees, the Mall's rows, people
TREES = []
for y in range(-70, -125, -7):
    for s in (-1, 1):
        for xx in (13.0, 19.0):
            if rad(s * xx, y) < RC - 3.0:
                TREES.append((s * xx, y, 8.0, 3.0))
for k in range(4000):
    x, y = rng.uniform(-80.0, 80.0), rng.uniform(-90.0, 60.0)
    if rad(x, y) > RC - 4.0:
        continue
    if abs(x) < 64.0 and y > -34.0 or math.hypot(x, y - MY) < 36.0 or abs(x) < 24.0:
        continue
    if any(math.hypot(x - tx, y - ty) < 7.0 for tx, ty, h, r in TREES):
        continue
    TREES.append((x, y, rng.uniform(8.0, 10.0), rng.uniform(3.2, 4.0)))
    if len(TREES) >= 30:
        break
for k, (x, y, h, r) in enumerate(TREES):
    q = P(x, y, 0.0)
    tree(f'planeTree{k}', q.x, q.y, h=h * S, r=r * S, mat=rng.choice(('leaf', 'leafDark')), z=Z0)
SHIRTS = ('red', 'white', 'blue', 'yellow', 'green', 'denim')
k = 0
for t in range(2000):
    zone = t % 3
    if zone == 0:
        x, y, z = rng.uniform(-56.0, 56.0), rng.uniform(RY - 3.8, RY - 1.0), 0.15
        if any(abs(x - g) < 3.0 for g in GATE_X):
            continue
    elif zone == 1:
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(10.9, 12.3)
        x, y, z = rr * math.cos(a), MY + rr * math.sin(a), (0.9 if rr < 11.8 else 0.45)
    else:
        x, y, z = rng.uniform(-14.0, 14.0), rng.uniform(-110.0, MY - 24.0), 0.1
        if abs(x) < 11.0:
            continue
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi) if zone else math.pi / 2 + rng.uniform(-0.4, 0.4), rng.choice(SHIRTS), scale=SC, z=q.z + 0.0004)
    k += 1
    if k >= 30:
        break

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('buckingham-palace')
