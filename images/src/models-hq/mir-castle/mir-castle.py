# Mir Castle in Belarus in the high-quality look (hq.py), laid out in metres (the courtyard smaller than
# it is, the gate tower turned to the front, the pond brought close): the red-brick square of curtain
# walls under their covered wall-walks, the four corner towers storey by storey with their white
# plaster bands, blind arcades, niches and loopholes, one rising to an octagon, under dark tented
# roofs; the gate tower in the middle of the front with its pointed gateway, the drawbridge's slots,
# the coat of arms and its lantern; inside, the Renaissance palace's plastered north range with its
# wooden gallery and its east wing under red tiles, the cobbled courtyard and its well; the pond with
# water lilies and reeds, the lawns, the gravel paths and the park's trees, people.
# Run: blender -b --factory-startup -P mir-castle.py -- mir-castle-1024.png 1024 mir-castle.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup(top='grass')
rng = random.Random(1395)
S = 0.026
TURN = math.radians(-8.0)
L0 = 1.2                                              # the ground's height over the turf: the pond sinks below it

M['brick'] = cavity(ashlar('mirBrick', '#a03d28', '#c99a85', '#8d3421', 0.9, 0.42, S, rough=0.85), 0.02, 0.45)
M['brickTrim'] = cavity(material('mirBrickTrim', '#8b3424', 0.8, vary='#7a2d1e', vary_scale=40, bump=0.2, bump_scale=300), 0.02, 0.5)
M['plaster'] = material('mirPlaster', '#efe7d6', 0.8, vary='#e4dac6', vary_scale=30, bump=0.05, bump_scale=300)
M['palace'] = cavity(material('mirPalace', '#ebe0cb', 0.8, vary='#e0d4bd', vary_scale=30, bump=0.05, bump_scale=300), 0.02, 0.6)
M['shingle'] = banded(material('mirShingle', '#4b3e38', 0.75, vary='#3f342f', vary_scale=40, bump=0.2, bump_scale=300), 'Z', 1 / (0.35 * S), 0.3)
M['tiles'] = banded(material('mirTiles', '#b4532f', 0.7, vary='#a0482a', vary_scale=40, bump=0.2, bump_scale=300), 'Z', 1 / (0.3 * S), 0.3)
M['cobbles'] = masonry('mirCobbles', '#9a9188', '#746c64', scale=1 / (0.45 * S), rough=0.85, vary='#8e857b')
M['gravel'] = material('mirGravel', '#c4b69c', 0.9, vary='#b5a78d', vary_scale=60, bump=0.2, bump_scale=400)
M['bank'] = material('pondBank', '#56783a', 0.9, vary='#648743', vary_scale=40, bump=0.3, bump_scale=200)
M['timber'] = material('mirTimber', '#5c3d27', 0.75, vary='#4d3320', vary_scale=40, bump=0.2, bump_scale=300)
M['recess'] = material('mirRecess', '#2a2220', 0.85)
M['herald'] = material('mirHerald', '#b3262a', 0.6)
M['gold'] = material('mirGold', '#cf9f3a', 0.3, metallic=0.9)
M['iron'] = material('mirIron', '#2e2e30', 0.5, metallic=0.6)
M['lily'] = material('lilyPad', '#3d7b33', 0.6, vary='#4a8a3c', vary_scale=40)
M['reed'] = material('reeds', '#7a8a3e', 0.8, vary='#8f9a4a', vary_scale=40)


def P(x, y, z):
    return Vector((x * S, y * S, G + (z + L0) * S))


def Z(z):
    return G + (z + L0) * S


def xy(x, y):
    return (x * S, y * S)


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Face:
    """A wall's face: (cx, cy) on its surface and its outward normal (nx, ny); u runs along it, d out of it."""

    def __init__(self, cx, cy, nx, ny):
        self.cx, self.cy, self.nx, self.ny = cx, cy, nx, ny
        self.tx, self.ty = -ny, nx

    def at(self, u, d=0.0):
        return (self.cx + self.tx * u + self.nx * d, self.cy + self.ty * u + self.ny * d)

    def v(self, bm, u, z, d):
        return bm.verts.new(P(*self.at(u, d), z))


def fprism(bm, F, outline, d0, d1):
    """An outline in the face's (u, z), standing out of it from d0 to d1."""
    add_prism(bm, [F.v(bm, u, z, d1) for u, z in outline], [F.v(bm, u, z, d0) for u, z in outline])


def fbox(bm, F, u0, u1, z0, z1, d0, d1):
    fprism(bm, F, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], d0, d1)


def along_wall(bm, F, u0, u1, section):
    """A section in (d, z) across a wall, run along it from u0 to u1."""
    add_prism(bm, [F.v(bm, u0, z, d) for d, z in section], [F.v(bm, u1, z, d) for d, z in section])


BEFORE = set(bpy.data.objects)
WIN, OPEN, PLASTER, DOOR = [], [], [], []
PLB, BTRIM, TIMB = bmesh.new(), bmesh.new(), bmesh.new()   # plaster bands, brick dressings, timber


def spec(kind, F, u, z, w, h, shape, d):
    x, y = F.at(u, d)
    kind.append((*xy(x, y), Z(z), w * S, h * S, (F.nx, F.ny), shape))


def plaster(F, u, z, w, h, shape='rect'):
    """A white plastered niche on the brick."""
    spec(PLASTER, F, u, z, w, h, shape, 0.02)


def slit(F, u, z, h, d=0.05):
    spec(OPEN, F, u, z, 0.3, h, 'rect', d)


def window(F, u, z, w, h, shape='rect', d=0.08):
    spec(WIN, F, u, z, w, h, shape, d)


# ------------------------------------------------------------------ the ground: lawns, the pond sunk into them, gravel paths
PX, PY, PRX, PRY, PA = -22.0, -38.5, 14.0, 7.5, math.radians(8.0)
WATER = 0.55                                          # the pond's surface over the turf (the lawns stand at L0)


def pond_e(x, y):
    dx, dy = x - PX, y - PY
    c, s_ = math.cos(PA), math.sin(PA)
    return ((dx * c + dy * s_) / PRX) ** 2 + ((-dx * s_ + dy * c) / PRY) ** 2


def ground(x, y):
    g = L0 * (1.0 - smooth((1.05 - pond_e(x, y)) / 0.5))
    return g * smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.1)


def on_path(x, y):
    return (abs(x - 3.0) < 2.6 and y < -28.5) or (x > 5.0 and -36.5 < y < -34.0)


def in_court(x, y):
    return -22.5 < x < 28.5 and -19.5 < y < 31.5


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if pond_e(xm, ym) < 1.0:
        return 3
    if in_court(xm, ym):
        return 2
    if on_path(xm, ym):
        return 1
    return 0


terrain('ground', lambda x, y: ground(x / S, y / S) * S + 0.0006, [M['grass'], M['gravel'], M['cobbles'], M['bank']], pick, rings=200, segs=640)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['grass'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['gravel'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    mx, my = sum(q.x for q in rim) / len(rim), sum(q.y for q in rim) / len(rim)
    poly.material_index = 1 if on_path(mx / S, my / S) else 0

# the pond's water, below the lawns, its edge running into the banks; water lilies and reeds
bm = bmesh.new()
ring_lo, ring_hi = [], []
for k in range(96):
    a = 2 * math.pi * k / 96
    ex, ey = PRX * 0.92 * math.cos(a), PRY * 0.92 * math.sin(a)
    x = PX + ex * math.cos(PA) - ey * math.sin(PA)
    y = PY + ex * math.sin(PA) + ey * math.cos(PA)
    ring_lo.append(bm.verts.new((x * S, y * S, G + (WATER - 0.3) * S)))
    ring_hi.append(bm.verts.new((x * S, y * S, G + WATER * S)))
add_prism(bm, ring_hi, ring_lo)
finish('pond', bm, M['water'], smooth_sides=False)
for k in range(26):
    a, rr = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(0.15, 0.55))
    ex, ey = PRX * rr * math.cos(a), PRY * rr * math.sin(a)
    x = PX + ex * math.cos(PA) - ey * math.sin(PA)
    y = PY + ex * math.sin(PA) + ey * math.cos(PA)
    cylinder(f'lily{k}', M['lily'], rng.uniform(0.35, 0.6) * S, 0.04 * S, (x * S, y * S, G + (WATER + 0.005) * S), segs=14)
    if k % 4 == 0:
        lathe(f'lilyFlower{k}', M['white'], [(0.16 * S, 0.0), (0.2 * S, 0.12 * S), (0.0, 0.18 * S)], (x * S + 0.1 * S, y * S, G + (WATER + 0.04) * S), segs=8)
REEDS = bmesh.new()
for k in range(260):
    a = rng.uniform(math.radians(100), math.radians(330))          # the far and left shores
    rr = math.sqrt(rng.uniform(0.84, 0.97))
    ex, ey = PRX * rr * math.cos(a), PRY * rr * math.sin(a)
    x = PX + ex * math.cos(PA) - ey * math.sin(PA)
    y = PY + ex * math.sin(PA) + ey * math.cos(PA)
    h = rng.uniform(1.0, 1.8)
    bmesh.ops.create_cone(REEDS, cap_ends=True, cap_tris=False, segments=5, radius1=0.07 * S, radius2=0.0, depth=h * S,
                          matrix=Matrix.Translation((x * S, y * S, G + (WATER + h / 2) * S)) @ Matrix.Rotation(rng.uniform(-0.15, 0.15), 4, 'X'))
finish('reeds', REEDS, M['reed'], smooth_sides=False)

# ------------------------------------------------------------------ the curtain walls, their covered wall-walks and dressings
CX0, CX1, CY0, CY1 = -25.0, 31.0, -22.0, 34.0         # the walls' outer faces
WT, ZW, ZP = 2.5, 12.0, 13.0                          # their thickness, the wall-walk and the parapet's top
TH, ZT = 5.25, 25.0                                   # the corner towers' half width and cornice
WALLS, ROOFS = bmesh.new(), bmesh.new()
for x0, x1, y0, y1 in ((CX0, CX1, CY0, CY0 + WT), (CX0, CX1, CY1 - WT, CY1), (CX0, CX0 + WT, CY0, CY1), (CX1 - WT, CX1, CY0, CY1)):
    cube(WALLS, (x0 + x1) / 2, (y0 + y1) / 2, ZW / 2, x1 - x0, y1 - y0, ZW)
FS, FN, FW, FE = Face(3.0, CY0, 0, -1), Face(3.0, CY1, 0, 1), Face(CX0, 6.0, -1, 0), Face(CX1, 6.0, 1, 0)
for F in (FS, FN, FW, FE):
    fbox(WALLS, F, -28.0, 28.0, ZW, ZP, -0.7, 0.0)                                   # the parapet
    along_wall(ROOFS, F, -28.0, 28.0, [(0.45, ZP - 0.1), (0.45, ZP + 0.25), (-WT - 0.3, ZW + 0.3), (-WT - 0.3, ZW - 0.05)])
finish('walls', WALLS, M['brick'], smooth_sides=False)
finish('wallWalkRoofs', ROOFS, M['shingle'], smooth_sides=False)


def wall_dressing(F, u0, u1):
    """A stretch of curtain wall between towers: a battered foot, plaster bands, a blind arcade, loopholes and windows."""
    along_wall(BTRIM, F, u0, u1, [(0.0, 0.0), (0.6, 0.0), (0.0, 2.0)])
    fbox(PLB, F, u0, u1, 8.5, 8.85, 0.0, 0.1)
    fbox(PLB, F, u0, u1, 11.35, 11.6, 0.0, 0.1)
    n = int((u1 - u0) // 2.0)
    for k in range(n):
        plaster(F, u0 + (u1 - u0) * (k + 0.5) / n, 9.3, 1.0, 1.75, 'round')
    n = int((u1 - u0) // 3.4)
    for k in range(n):
        u = u0 + (u1 - u0) * (k + 0.5) / n
        if k % 2:
            plaster(F, u, 5.0, 1.5, 2.2)
            window(F, u, 5.3, 0.8, 1.5)
        else:
            slit(F, u, 3.8, 1.4)


wall_dressing(FS, -22.75, -6.0)
wall_dressing(FS, 6.0, 22.75)
wall_dressing(FW, -22.75, 22.75)


# ------------------------------------------------------------------ the corner towers
def tower_face(F):
    """A corner tower's face, u from -TH to TH, storey by storey: loopholes, a plastered panel, arched
    niches with windows, a plastered band with loopholes, a blind arcade under the cornice."""
    for u in (-2.0, 2.0):
        slit(F, u, 4.2, 1.4)
    plaster(F, 0.0, 8.0, 2.4, 3.0)
    for u in (-3.6, 3.6):
        slit(F, u, 8.8, 1.2)
    for u in (-1.9, 1.9):
        plaster(F, u, 12.8, 1.6, 3.4, 'round')
        window(F, u, 13.9, 0.7, 1.4)
    plaster(F, 0.0, 17.7, 8.6, 2.5)
    for u in (-2.6, 0.0, 2.6):
        slit(F, u, 18.2, 1.4, d=0.07)
    for u in (-3.6, -1.8, 0.0, 1.8, 3.6):
        plaster(F, u, 21.5, 1.15, 2.6, 'round')


def finial(x, y, z, h):
    cylinder(f'spire{x}{y}', M['iron'], 0.1 * S, h * S, (x * S, y * S, Z(z)), segs=6)
    lathe(f'spireBall{x}{y}', M['gold'], [(0.0, 0.0), (0.3 * S, 0.25 * S), (0.0, 0.55 * S)], (x * S, y * S, Z(z + h * 0.45)), segs=12, smooth=True)


def corner_tower(name, cx, cy, kind):
    cylinder(name + 'Foot', M['brickTrim'], (TH + 0.6) * math.sqrt(2) * S, 3.0 * S, (0, 0, 0), segs=4, r2=TH * math.sqrt(2) * S,
             matrix=Matrix.Translation(P(cx, cy, 0.0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    block(name, M['brick'], cx - TH, cx + TH, cy - TH, cy + TH, 0.0, ZT)
    for z in (7.4, 12.2, 17.2, 21.0):
        cube(PLB, cx, cy, z, 2 * TH + 0.24, 2 * TH + 0.24, 0.4)
    for F in (Face(cx - TH, cy, -1, 0), Face(cx, cy - TH, 0, -1)):
        tower_face(F)
    cube(BTRIM, cx, cy, ZT + 0.3, 2 * TH + 0.8, 2 * TH + 0.8, 0.6)
    if kind == 'tent':
        hip_roof(name + 'Roof', M['shingle'], *xy(cx, cy), Z(ZT + 0.6), (2 * TH + 0.8) * S, (2 * TH + 0.8) * S, 9.5 * S, over=0.4 * S)
        finial(cx, cy, ZT + 9.6, 2.6)
        return
    # an octagonal storey over the square, under its own tented roof
    hip_roof(name + 'Roof', M['shingle'], *xy(cx, cy), Z(ZT + 0.6), (2 * TH + 0.8) * S, (2 * TH + 0.8) * S, 1.8 * S, over=0.4 * S)
    ap = TH - 0.8
    r8 = ap / math.cos(math.pi / 8)
    turn8 = Matrix.Translation(P(cx, cy, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z')
    cylinder(name + 'Octagon', M['brick'], r8 * S, 6.0 * S, (0, 0, (ZT + 0.6) * S), segs=8, matrix=turn8)
    cylinder(name + 'OctBand', M['plaster'], (r8 + 0.12) * S, 0.4 * S, (0, 0, (ZT + 3.6) * S), segs=8, matrix=turn8)
    cylinder(name + 'OctCornice', M['brickTrim'], (r8 + 0.4) * S, 0.5 * S, (0, 0, (ZT + 6.6) * S), segs=8, matrix=turn8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        F = Face(cx + ap * math.cos(a), cy + ap * math.sin(a), math.cos(a), math.sin(a))
        plaster(F, 0.0, ZT + 2.4, 1.3, 2.8, 'round')
        window(F, 0.0, ZT + 3.9, 0.6, 1.1)
    cylinder(name + 'OctRoof', M['shingle'], (r8 + 0.6) * S, 7.5 * S, (0, 0, (ZT + 7.1) * S), segs=8, r2=0.0, matrix=turn8)
    finial(cx, cy, ZT + 14.4, 2.4)


corner_tower('towerSW', CX0, CY0, 'tent')
corner_tower('towerSE', CX1, CY0, 'oct')
corner_tower('towerNW', CX0, CY1, 'tent')
corner_tower('towerNE', CX1, CY1, 'tent')

# ------------------------------------------------------------------ the gate tower in the middle of the front
GX0, GX1, GY0, GY1, ZG = -3.0, 9.0, -29.0, -15.0, 30.0
GCX, GCY = (GX0 + GX1) / 2, (GY0 + GY1) / 2
gfoot = [(GX0 - 0.6, GY0 - 0.6), (GX1 + 0.6, GY0 - 0.6), (GX1 + 0.6, GY1), (GX0 - 0.6, GY1)]
gtop = [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)]
add_prism(BTRIM, [BTRIM.verts.new(P(x, y, 3.0)) for x, y in gtop], [BTRIM.verts.new(P(x, y, 0.0)) for x, y in gfoot])
block('gateTower', M['brick'], GX0, GX1, GY0, GY1, 0.0, ZG)
for z in (8.0, 13.4, 18.4, 23.4, 27.0):
    cube(PLB, GCX, GCY, z, GX1 - GX0 + 0.24, GY1 - GY0 + 0.24, 0.4)
GFRONT = Face(GCX, GY0, 0, -1)
plaster(GFRONT, 0.0, 0.0, 5.4, 7.0, 'pointed')
spec(OPEN, GFRONT, 0.0, 0.0, 4.2, 6.2, 'pointed', 0.05)
for u in (-3.4, 3.4):
    spec(OPEN, GFRONT, u, 2.6, 0.35, 5.0, 'rect', 0.05)                      # the drawbridge's slots
plaster(GFRONT, 0.0, 8.7, 3.6, 4.1)
HERALD = bmesh.new()
shield = [(-1.1, 12.2), (1.1, 12.2), (1.1, 10.4), (0.8, 9.6), (0.0, 9.15), (-0.8, 9.6), (-1.1, 10.4)]
fprism(HERALD, GFRONT, shield, 0.02, 0.16)
finish('coatOfArms', HERALD, M['herald'], smooth_sides=False)
GOLD = bmesh.new()
fbox(GOLD, GFRONT, -0.12, 0.12, 9.6, 11.8, 0.16, 0.22)
fbox(GOLD, GFRONT, -0.8, 0.8, 10.9, 11.15, 0.16, 0.22)
fbox(GOLD, GFRONT, -1.25, 1.25, 12.2, 12.45, 0.0, 0.22)
finish('coatOfArmsGold', GOLD, M['gold'], smooth_sides=False)
for u in (-4.2, 4.2):
    slit(GFRONT, u, 9.4, 1.6)
for u in (-3.6, 0.0, 3.6):
    plaster(GFRONT, u, 14.0, 1.7, 3.8, 'round')
    window(GFRONT, u, 15.0, 0.8, 1.8, 'round')
plaster(GFRONT, 0.0, 19.0, 10.6, 3.0)
for u in (-3.9, -1.3, 1.3, 3.9):
    slit(GFRONT, u, 19.6, 1.7, d=0.07)
for k in range(6):
    plaster(GFRONT, -4.5 + 1.8 * k, 23.9, 1.2, 2.5, 'round')
for u in (-3.0, 0.0, 3.0):
    window(GFRONT, u, 27.9, 0.8, 1.4)
GSIDE = Face(GX0, GCY, -1, 0)                         # u runs to the front: 7 at the front corner, -7 in the courtyard
for u in (2.5, 5.0):
    slit(GSIDE, u, 4.2, 1.4)
plaster(GSIDE, 3.75, 8.7, 2.6, 3.6)
for u in (-4.5, 0.0, 4.5):
    plaster(GSIDE, u, 14.0, 1.7, 3.8, 'round')
    window(GSIDE, u, 15.0, 0.8, 1.8, 'round')
plaster(GSIDE, 0.0, 19.0, 12.6, 3.0)
for u in (-4.5, -1.5, 1.5, 4.5):
    slit(GSIDE, u, 19.6, 1.7, d=0.07)
for k in range(7):
    plaster(GSIDE, -5.4 + 1.8 * k, 23.9, 1.2, 2.5, 'round')
for u in (-3.5, 0.0, 3.5):
    window(GSIDE, u, 27.9, 0.8, 1.4)
cube(BTRIM, GCX, GCY, ZG + 0.3, GX1 - GX0 + 0.8, GY1 - GY0 + 0.8, 0.6)
hip_roof('gateRoof', M['shingle'], *xy(GCX, GCY), Z(ZG + 0.6), (GX1 - GX0 + 0.8) * S, (GY1 - GY0 + 0.8) * S, 6.2 * S, over=0.4 * S)
LZ = ZG + 5.4                                          # the lantern on the roof
cylinder('lanternFloor', M['brickTrim'], 1.7 * S, 0.6 * S, (GCX * S, GCY * S, Z(LZ)), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    column(f'lanternCol{k}', M['plaster'], *xy(GCX + 1.35 * math.cos(a), GCY + 1.35 * math.sin(a)), Z(LZ + 0.6), 2.4 * S, 0.14 * S, segs=8)
cylinder('lanternCap', M['brickTrim'], 1.8 * S, 0.45 * S, (GCX * S, GCY * S, Z(LZ + 3.0)), segs=8)
cylinder('lanternRoof', M['shingle'], 1.9 * S, 4.6 * S, (GCX * S, GCY * S, Z(LZ + 3.45)), segs=8, r2=0.0)
finial(GCX, GCY, LZ + 7.8, 2.2)


# ------------------------------------------------------------------ the palace inside: the north range with its gallery, the east wing
def pitched(name, x0, x1, y0, y1, z, rise, along, wall_mat, over=0.5):
    """Gable walls of wall_mat under two tiled slopes over the rectangle, the ridge along x or y."""
    if along == 'x':
        s0, s1, u0, u1 = x0, x1, y0, y1

        def pt(s, u, zz):
            return P(s, u, zz)
    else:
        s0, s1, u0, u1 = y0, y1, x0, x1

        def pt(s, u, zz):
            return P(u, s, zz)
    um = (u0 + u1) / 2
    k = rise / (um - u0)
    gab, rf = bmesh.new(), bmesh.new()
    sec = [(u0, z), (u1, z), (um, z + rise)]
    add_prism(gab, [gab.verts.new(pt(s1, u, zz)) for u, zz in sec], [gab.verts.new(pt(s0, u, zz)) for u, zz in sec])
    for ue in (u0 - over, u1 + over):
        ze = z - over * k
        sec = [(ue, ze), (um, z + rise), (um, z + rise + 0.4), (ue, ze + 0.4)]
        add_prism(rf, [rf.verts.new(pt(s1 + over, u, zz)) for u, zz in sec], [rf.verts.new(pt(s0 - over, u, zz)) for u, zz in sec])
    finish(name + 'Gables', gab, wall_mat, smooth_sides=False)
    finish(name + 'Roof', rf, M['tiles'], smooth_sides=False)


def frame(F, u, z, w, h):
    """A brick-red surround and sill round a window on the plaster."""
    fbox(BTRIM, F, u - w / 2 - 0.18, u + w / 2 + 0.18, z + h, z + h + 0.22, 0.0, 0.1)
    fbox(BTRIM, F, u - w / 2 - 0.18, u - w / 2, z, z + h, 0.0, 0.1)
    fbox(BTRIM, F, u + w / 2, u + w / 2 + 0.18, z, z + h, 0.0, 0.1)
    fbox(BTRIM, F, u - w / 2 - 0.28, u + w / 2 + 0.28, z - 0.2, z, 0.0, 0.16)


NX0, NX1, NY0, NY1, NZ, NR = -19.5, 25.5, 22.5, 31.5, 15.0, 5.5
EX0, EX1, EY0, EY1, EZ, ER = 20.0, 28.5, -16.5, 22.5, 13.5, 4.5
block('palaceNorth', M['palace'], NX0, NX1, NY0, NY1, 0.0, NZ)
block('palaceEast', M['palace'], EX0, EX1, EY0, EY1, 0.0, EZ)
pitched('palaceNorth', NX0, NX1, NY0, NY1, NZ, NR, 'x', M['palace'])
pitched('palaceEast', EX0, EX1, EY0, EY1, EZ, ER, 'y', M['palace'])
FNW = Face(3.0, NY0, 0, -1)                           # the north range's courtyard front, u = x - 3
for z, h in ((1.2, 2.2), (6.0, 2.3), (10.8, 2.2)):
    for j in range(11):
        u = -21.0 + 3.6 * j
        if z < 2 and j % 3 == 1:
            spec(DOOR, FNW, u, 0.0, 1.3, 3.0, 'round', 0.08)
            continue
        frame(FNW, u, z, 1.2, h)
        window(FNW, u, z, 1.2, h, d=0.06)
for z in (4.6, 9.4):
    fbox(BTRIM, FNW, -22.5, 17.0, z, z + 0.25, 0.0, 0.12)
fbox(BTRIM, FNW, -22.6, 17.0, NZ - 0.45, NZ, 0.0, 0.35)
FNG = Face(NX0, (NY0 + NY1) / 2, -1, 0)               # its west gable end
for u in (-2.0, 2.0):
    frame(FNG, u, 6.0, 1.1, 2.1)
    window(FNG, u, 6.0, 1.1, 2.1, d=0.06)
frame(FNG, 0.0, 16.4, 1.0, 1.6)
window(FNG, 0.0, 16.4, 1.0, 1.6, d=0.06)
FEW = Face(EX0, 3.0, -1, 0)                           # the east wing's courtyard front, u = 3 - y
for z, h in ((1.0, 2.0), (5.4, 2.1), (9.6, 2.0)):
    for j in range(11):
        u = -17.5 + 3.6 * j
        if z < 2 and j % 4 == 2:
            spec(DOOR, FEW, u, 0.0, 1.3, 2.9, 'round', 0.08)
            continue
        frame(FEW, u, z, 1.15, h)
        window(FEW, u, z, 1.15, h, d=0.06)
for z in (4.3, 8.6):
    fbox(BTRIM, FEW, -19.5, 19.5, z, z + 0.25, 0.0, 0.12)
fbox(BTRIM, FEW, -19.5, 19.6, EZ - 0.45, EZ, 0.0, 0.35)
FEG = Face((EX0 + EX1) / 2, EY0, 0, -1)               # its south gable end, over the front wall
frame(FEG, 0.0, 14.6, 0.9, 1.4)
window(FEG, 0.0, 14.6, 0.9, 1.4, d=0.06)
for x, y, z0, h in ((-12.0, 29.0, NZ + 2.0, 6.5), (6.0, 29.0, NZ + 2.0, 6.5), (24.0, -8.0, EZ + 2.0, 5.5), (24.0, 10.0, EZ + 2.0, 5.5)):
    block(f'chimney{x}{y}', M['brick'], x - 0.6, x + 0.6, y - 0.6, y + 0.6, z0, z0 + h)
    cube(BTRIM, x, y, z0 + h + 0.15, 1.5, 1.5, 0.3)

# the wooden gallery along the north range: posts, the upper walk with its railing, a lean-to roof
GALX0, GALX1, GALY = -19.2, 19.2, 20.6
for j in range(12):
    x = GALX0 + (GALX1 - GALX0) * j / 11
    cube(TIMB, x, GALY, 4.9, 0.32, 0.32, 9.8)
cube(TIMB, (GALX0 + GALX1) / 2, (GALY + NY0) / 2, 4.75, GALX1 - GALX0 + 0.4, NY0 - GALY + 0.3, 0.3)       # the upper walk
cube(TIMB, (GALX0 + GALX1) / 2, GALY, 5.9, GALX1 - GALX0 + 0.3, 0.14, 0.12)                              # its rail
x = GALX0 + 0.3
while x < GALX1 - 0.2:
    cube(TIMB, x, GALY, 5.4, 0.08, 0.08, 1.0)
    x += 0.45
cube(TIMB, (GALX0 + GALX1) / 2, GALY, 9.65, GALX1 - GALX0 + 0.4, 0.3, 0.3)                               # the plate under the roof
GROOF = bmesh.new()
sec = [(NY0 + 0.05, 10.75), (GALY - 0.55, 9.75), (GALY - 0.55, 10.05), (NY0 + 0.05, 11.05)]
add_prism(GROOF, [GROOF.verts.new(P(GALX1 + 0.5, y, z)) for y, z in sec], [GROOF.verts.new(P(GALX0 - 0.5, y, z)) for y, z in sec])
finish('galleryRoof', GROOF, M['tiles'], smooth_sides=False)

# the well in the courtyard
WX, WY = -9.0, 0.0
annulus('well', M['brick'], 1.5 * S, 1.1 * S, Z(0.0), Z(1.1), segs=24, center=xy(WX, WY))
for s in (-1, 1):
    cube(TIMB, WX + s * 1.25, WY, 2.2, 0.22, 0.22, 2.2)
cube(TIMB, WX, WY, 2.9, 2.8, 0.18, 0.18)
gable_roof('wellRoof', M['tiles'], (WX - 1.7) * S, (WX + 1.7) * S, (WY - 1.2) * S, (WY + 1.2) * S, Z(3.2), 1.0 * S, over=0.05 * S, along='x')

# ------------------------------------------------------------------ the park's trees, benches by the pond, people
TREES = [(-15.0, 47.0, 11.0, 3.6), (-3.0, 48.5, 12.0, 3.8), (10.0, 48.0, 11.0, 3.6), (22.0, 46.0, 10.5, 3.4), (-27.0, 44.0, 10.0, 3.4),
         (40.0, 30.0, 10.0, 3.2), (-38.0, -8.0, 10.5, 3.4), (-40.0, 4.0, 11.0, 3.4), (-38.0, 16.0, 10.0, 3.2), (-37.0, 28.0, 10.5, 3.4),
         (-40.0, -20.0, 9.5, 3.0), (44.0, -8.0, 10.0, 3.2), (45.0, 6.0, 10.5, 3.2), (43.0, 18.0, 10.0, 3.2), (42.0, -22.0, 9.5, 3.0),
         (20.0, -44.0, 8.5, 3.0), (32.0, -40.5, 9.0, 3.0), (12.0, -48.0, 8.0, 2.8), (-8.0, -48.0, 8.0, 2.8), (-36.0, -26.0, 8.5, 2.8)]
for k, (x, y, h, r) in enumerate(TREES):
    tree(f'tree{k}', *xy(x, y), h * S, r * S, mat=('leaf', 'leafDark')[k % 2], z=Z(0.0))
for k, (x, y, rot) in enumerate(((-12.0, -30.2, 0.0), (-30.0, -29.4, 0.15))):
    m = Matrix.Translation(P(x, y, 0.0)) @ Matrix.Rotation(rot, 4, 'Z')
    for dx in (-0.8, 0.8):
        box_m(f'benchLeg{k}{dx}', M['iron'], m @ Matrix.Translation((dx * S, 0, 0.22 * S)), (0.08 * S, 0.5 * S, 0.44 * S))
    box_m(f'benchSeat{k}', M['timber'], m @ Matrix.Translation((0, 0, 0.47 * S)), (2.0 * S, 0.55 * S, 0.07 * S))
    box_m(f'benchBack{k}', M['timber'], m @ Matrix.Translation((0, 0.26 * S, 0.8 * S)), (2.0 * S, 0.06 * S, 0.45 * S))

SPOTS = [(2.5, -46.0), (4.0, -38.0), (2.0, -31.0), (14.0, -35.2), (24.0, -35.4), (-4.0, 6.0), (6.0, 12.0), (-14.0, 15.0), (12.0, -8.0),
         (-2.0, 19.5), (10.0, 19.0), (16.0, 2.0), (-11.5, -31.2), (-33.0, -31.0), (-6.0, -36.0)]
for k, (x, y) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], scale=0.74, z=Z(0.0) + 0.0006)

finish('plasterBands', PLB, M['plaster'], smooth_sides=False)
finish('brickDressings', BTRIM, M['brickTrim'], smooth_sides=False)
finish('timber', TIMB, M['timber'], smooth_sides=False)
windows('plasterNiches', M['plaster'], PLASTER, depth=0.04 * S)
windows('loopholes', M['recess'], OPEN, depth=0.06 * S)
glazed('windows', WIN, M['brickTrim'], glass=M['window'], depth=0.08 * S)
glazed('doors', DOOR, M['brickTrim'], glass=M['door'], depth=0.1 * S, bars=False)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('mir-castle')
