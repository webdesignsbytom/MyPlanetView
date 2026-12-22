# Melk Abbey in the high-quality look (hq.py, parts.py), laid out in metres (its length shortened), from
# the Danube: the Baroque Benedictine abbey on its rock above the river, ochre yellow and white under
# green copper. The church's west front between its two towers, their belfries, clocks, balustrades and
# Baroque helmets, the curved gable with its statues; the nave and transept under seamed copper, the
# great dome on its windowed drum with its lantern; the curved terrace wing and its great arch joining
# the Marble Hall and the library; the long imperial wing along the cliff with its pilasters, framed
# windows, dormers and middle pavilion; the Prelates' courtyard's wings behind. The rock's stratified
# cliffs with a ledge of trees, the town's houses along the quay at its foot, lamps, a boat on the river.
# The ground is one piece with the base (ground_tile), the rock's cut showing in the rim.
# Run: blender -b --factory-startup -P wachau.py -- wachau-1024.png 1024 wachau.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1736)
PL = Plan(0.0185, origin=(-21.0, -7.0))
S = PL.S
H = 24.0                 # the rock's top over the quay
WL = -0.35               # the Danube's surface
RIVER_Y = -66.0          # the quay's edge
Z = H

M['mkOchre'] = cavity(material('mkOchre', '#e8c066', 0.75, vary='#dcb35a', vary_scale=14, bump=0.08, bump_scale=220), 0.02, 0.5)
M['mkTrim'] = cavity(material('mkTrim', '#f3eee2', 0.6, vary='#e9e2d2', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['mkCu'] = cavity(material('mkCu', '#79a893', 0.5, vary='#88b6a0', vary_scale=9, bump=0.08, bump_scale=160, metallic=0.25), 0.02, 0.55)
M['mkCuRib'] = material('mkCuRib', '#9cc4b0', 0.45, metallic=0.3)
M['mkCuX'] = cavity(banded(material('mkCuX', '#79a893', 0.5, vary='#88b6a0', vary_scale=9, metallic=0.25), 'X', 0.314 / (0.7 * S), strength=0.3), 0.02, 0.55)
M['mkCuY'] = cavity(banded(material('mkCuY', '#79a893', 0.5, vary='#88b6a0', vary_scale=9, metallic=0.25), 'Y', 0.314 / (0.7 * S), strength=0.3), 0.02, 0.55)
M['mkGlass'] = material('mkGlass', '#42566a', 0.3, vary='#50687c', vary_scale=4)
M['mkDark'] = material('mkDark', '#3a332a', 0.9)
M['mkDoor'] = material('mkDoor', '#5b3b24', 0.7, vary='#4f3320', vary_scale=12)
M['mkStatue'] = material('mkStatue', '#ebe6da', 0.7, vary='#ddd6c6', vary_scale=20)
M['mkClock'] = material('mkClock', '#2f3a48', 0.5)
M['mkRock'] = cavity(banded(material('mkRock', '#9d907a', 0.9, vary='#7d7260', vary_scale=5, bump=0.7, bump_scale=60), 'Z', 0.314 / (1.1 * S), strength=0.6), 0.04, 0.4)
M['mkLawn'] = material('mkLawn', '#7aa451', 0.9, vary='#6c9447', vary_scale=12, bump=0.25, bump_scale=200)
M['mkCourt'] = material('mkCourt', '#d8ccb0', 0.85, vary='#cbbd9f', vary_scale=40, bump=0.2, bump_scale=300)
M['mkPave'] = ashlar('mkPave', '#bdb3a2', '#9c9282', '#b3a998', 0.8, 0.5, S)
M['mkQuay'] = ashlar('mkQuay', '#a89f90', '#857c6e', '#9d9485', 1.2, 0.6, S)
M['mkRiver'] = material('mkDanube', '#4d7d8e', 0.06, vary='#5a8a9a', vary_scale=4, coat=0.7, bump=0.08, bump_scale=40)
M['mkTile'] = cavity(banded(material('mkTile', '#a85a3c', 0.75, vary='#964f35', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['mkShutter'] = material('mkShutter', '#4f6f52', 0.7)
M['mkIron'] = material('mkIron', '#2e3134', 0.5, metallic=0.6)
M['mkLampGlass'] = material('mkLampGlass', '#f4e7c4', 0.3)
M['mkHull'] = material('mkHull', '#f2f2ee', 0.4)
M['mkDeck'] = material('mkDeck', '#2f4f6f', 0.6)
TOWN = ('#f1e6cf', '#ecd7a8', '#f4eee2', '#e6cfa6', '#efdcbc', '#e9d3b8')
for k, c in enumerate(TOWN):
    M[f'mkTown{k}'] = cavity(material(f'mkTown{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=200), 0.02, 0.55)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the rock, its cliff and ledge, the quay, the river
def cliff_top(x):
    return -38.5 + 1.4 * math.sin(x / 9.0) + 0.7 * math.sin(x / 3.7 + 1.0)


def cliff_foot(x):
    return -48.5 + 1.6 * math.sin(x / 6.3 + 0.4) + 0.6 * math.sin(x / 2.9)


def gh(x, y):
    top, foot = cliff_top(x), cliff_foot(x)
    if y >= top:
        return H - 7.0 * ease((y - 44.0) / 26.0)                   # the rock's back easing down behind the abbey
    if y >= foot:
        t = (y - foot) / (top - foot)
        rough = (1.3 * math.sin(x / 2.3 + y * 0.8) + 0.8 * math.sin(x / 1.1 - y * 1.7) + 0.5 * math.sin(x * 2.7 + y * 0.4)) * math.sin(math.pi * t)
        return H * (0.42 * ease(t / 0.4) + 0.58 * ease((t - 0.55) / 0.45)) + rough
    return 0.0 if y >= RIVER_Y else WL


COURTS = ((-76.0, -16.0, -50.0, 16.0), (24.0, -20.0, 34.0, 20.0))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    zm = z / S
    if Y < RIVER_Y and zm < WL + 0.05:
        return 3
    if nz < 0.5 and zm < 0.4:
        return 4                                                    # the quay's wall
    if nz < 0.72:
        return 1                                                    # the cliff
    if zm > H - 1.0 and any(x0 < X < x1 and y0 < Y < y1 for x0, y0, x1, y1 in COURTS):
        return 5
    if zm < 0.3 and Y < cliff_foot(X) - 1.0:
        return 2                                                    # the quay's paving
    return 0


def side(z, x, y):
    return 3 if plan_of(x, y)[1] < RIVER_Y else 1


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['mkLawn'], M['mkRock'], M['mkPave'], M['mkRiver'], M['mkQuay'], M['mkCourt']], pick,
                   rings=420, segs=1100, side=side, side_rows=8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the abbey's wings
def face_line(x0, y0, x1, y1, nx, ny):
    """The wall facing (nx, ny), as a line with that normal to its right."""
    if ny:
        ya = y0 if ny < 0 else y1
        return ((x0, ya), (x1, ya)) if ny < 0 else ((x1, ya), (x0, ya))
    xa = x0 if nx < 0 else x1
    return ((xa, y1), (xa, y0)) if nx < 0 else ((xa, y0), (xa, y1))


def wing(x0, y0, x1, y1, h, faces, bay=3.4, rise=5.0, dormers=True, chimneys=2):
    """An abbey wing: ochre walls on a white plinth, a string course over the ground floor, white
    pilasters between the bays, framed windows (pediments and cornices over the main floor's), the
    cornice, and its hipped copper roof with dormers and chimneys."""
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('ochre', x0, y0, x1, y1, Z - 0.5, Z + h)
    K.band('trim', out, Z - 0.5, Z + 1.0, 0.3)
    K.band('trim', out, Z + 3.9, Z + 4.3, 0.22)
    K.cornice('trim', out, Z + h, out=0.8, h=1.1)
    floors = int((h - 2.0) / 4.0)
    depth = min(x1 - x0, y1 - y0)
    for nx, ny in faces:
        a, b = face_line(x0, y0, x1, y1, nx, ny)
        n = max(1, round(math.dist(a, b) / bay))
        K.pilasters(*a, *b, n, Z + 4.3, Z + h - 1.1, w=0.7, out=0.22, role='trim')
        for k in range(n):
            t = (k + 0.5) / n
            px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            for f in range(floors):
                hood = ('pediment' if k % 2 == 0 else 'cornice') if f == 1 else None
                K.window(px, py, Z + 1.3 + 4.0 * f, 1.3, 2.4 if f else 2.0, nx, ny, frame='trim', glass='glass', hood=hood, depth=0.3)
            if dormers and k % 2 == 1:
                K.dormer(px - nx * 2.4, py - ny * 2.4, Z + h + 1.0, 1.3, 1.6, nx, ny, wall='trim', roof='cu', glass='glass', out=2.2)
    K.hip('cu', x0, y0, x1, y1, Z + h, rise, over=0.7)
    for j in range(chimneys):
        t = (j + 1) / (chimneys + 1)
        if x1 - x0 >= y1 - y0:
            K.chimney(x0 + (x1 - x0) * t, (y0 + y1) / 2 + depth * 0.18, Z + h + rise * 0.4, rise * 0.75, w=0.9, role='ochre', cap='trim')
        else:
            K.chimney((x0 + x1) / 2 + depth * 0.18, y0 + (y1 - y0) * t, Z + h + rise * 0.4, rise * 0.75, w=0.9, role='ochre', cap='trim')


def helmet(name, x, y, z, r):
    """A Baroque tower helmet: a bell-shaped cap, a pierced lantern, a bulb, a spike, ball and cross."""
    lathe(name, M['mkCu'], [(p * r * S, q * r * S) for p, q in ((1.1, 0.0), (1.1, 0.1), (0.96, 0.18), (1.04, 0.52), (0.82, 0.92), (0.46, 1.2), (0.42, 1.28))],
          PL.p(x, y, z), segs=32, smooth=True)
    lathe(name + 'Lantern', M['mkOchre'], [(0.4 * r * S, 0.0), (0.4 * r * S, 0.62 * r * S)], PL.p(x, y, z + 1.28 * r), segs=16)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        K.opening('dark', x + 0.4 * r * math.cos(a), y + 0.4 * r * math.sin(a), z + 1.36 * r, 0.18 * r, 0.42 * r, math.cos(a), math.sin(a), 'round', 0.2)
    lathe(name + 'Bulb', M['mkCu'], [(p * r * S, q * r * S) for p, q in ((0.55, 0.0), (0.58, 0.1), (0.52, 0.32), (0.3, 0.55), (0.14, 0.75), (0.12, 1.0), (0.0, 1.25))],
          PL.p(x, y, z + 1.9 * r), segs=24, smooth=True)
    lathe(name + 'Ball', M['gold'], [(0.0, 0.0), (0.16 * r * S, 0.12 * r * S), (0.0, 0.3 * r * S)], PL.p(x, y, z + 3.1 * r), segs=12, smooth=True)
    cylinder(name + 'Cross', M['gold'], 0.04 * r * S, 0.8 * r * S, PL.p(x, y, z + 3.35 * r), segs=6)
    bar(name + 'CrossBar', M['gold'], PL.p(x - 0.18 * r, y, z + 3.95 * r), PL.p(x + 0.18 * r, y, z + 3.95 * r), 0.07 * r * S)


def statue(x, y, z, h=2.4):
    K.box('trim', x - 0.6, y - 0.6, x + 0.6, y + 0.6, z, z + 0.9)
    K.blob('statue', x, y, z + 0.9 + h * 0.5, h * 0.3, 1.9)


def clock(x, y, z, nx, ny, r=1.5):
    K.side_prism('trim', x, y, nx, ny, 2 * r + 0.5, [(-0.1, z - r - 0.25), (0.2, z - r - 0.25), (0.2, z + r + 0.25), (-0.1, z + r + 0.25)])
    n = Vector((nx, ny, 0))
    c = PL.p(x + nx * 0.25, y + ny * 0.25, z)
    cylinder(f'clock{x:.0f}{y:.0f}', M['mkClock'], r * S, 0.1 * S, (0, 0, 0), segs=28, matrix=Matrix.Translation(c) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    tx, ty = -ny, nx
    bar(f'clockHand{x:.0f}{y:.0f}', M['gold'], PL.p(x + nx * 0.4, y + ny * 0.4, z), PL.p(x + nx * 0.4 + tx * r * 0.55, y + ny * 0.4 + ty * r * 0.55, z + r * 0.45), 0.16 * S)
    bar(f'clockHandB{x:.0f}{y:.0f}', M['gold'], PL.p(x + nx * 0.4, y + ny * 0.4, z), PL.p(x + nx * 0.4, y + ny * 0.4, z + r * 0.8), 0.16 * S)


# ------------------------------------------------------------------ the church: the west front and its towers
FX = -50.0
for sy in (-1, 1):
    ty = sy * 10.0
    tw = [(FX, ty - 3.5), (FX + 7.0, ty - 3.5), (FX + 7.0, ty + 3.5), (FX, ty + 3.5)]
    K.box('ochre', FX, ty - 3.5, FX + 7.0, ty + 3.5, Z - 0.5, Z + 46.0)
    K.band('trim', tw, Z - 0.5, Z + 1.2, 0.35)
    for zz in (Z + 16.0, Z + 31.0):
        K.string_course('trim', tw, zz, out=0.35, h=0.6)
    K.cornice('trim', tw, Z + 46.0, out=0.9, h=1.2)
    K.parapet([(FX - 0.6, ty - 4.1), (FX + 7.6, ty - 4.1), (FX + 7.6, ty + 4.1), (FX - 0.6, ty + 4.1)], Z + 46.0, closed=True, h=1.2, spacing=0.75, role='trim')
    for (ax, ay), (bx, by), nx, ny in (((FX, ty + 3.5), (FX, ty - 3.5), -1.0, 0.0), ((FX, ty + sy * 3.5), (FX + 7.0, ty + sy * 3.5), 0.0, float(sy))):
        if sy > 0 and ny:
            ax, bx = bx, ax                                        # keep the face's normal to the line's right
        K.pilasters(ax, ay, bx, by, 1, Z + 1.2, Z + 44.8, w=1.0, out=0.35, role='trim')
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        K.window(cx, cy, Z + 18.5, 1.7, 4.2, nx, ny, shape='round', frame='trim', glass='glass', sill=True, hood='cornice', bars=False)
        clock(cx, cy, Z + 28.0, nx, ny)
        K.relief('trim', cx, cy, nx, ny, -0.2, 0.3, [(-1.7, Z + 33.0), (1.7, Z + 33.0), (1.7, Z + 40.6), (0.0, Z + 41.8), (-1.7, Z + 40.6)])
        K.opening('dark', cx, cy, Z + 33.6, 2.3, 6.8, nx, ny, 'round', 0.8)
        K.window(cx, cy, Z + 6.0, 1.5, 3.2, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
    helmet(f'helmet{sy}', FX + 3.5, ty, Z + 47.2, 4.4)

# the front between the towers: portal, great window, curved gable and statues
K.box('ochre', FX + 0.6, -6.5, FX + 6.0, 6.5, Z - 0.5, Z + 32.0)
K.band('trim', [(FX + 0.6, -6.5), (FX + 6.0, -6.5), (FX + 6.0, 6.5), (FX + 0.6, 6.5)], Z - 0.5, Z + 1.2, 0.3)
K.pilasters(FX + 0.6, 6.5, FX + 0.6, -6.5, 3, Z + 1.2, Z + 30.8, w=0.9, out=0.35, role='trim')
K.portal(FX + 0.6, 0.0, Z, 3.4, 5.8, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='ochre', door='door', step=0.45)
K.relief('trim', FX + 0.6, 0.0, -1.0, 0.0, -0.2, 0.9, [(-3.2, Z + 8.4), (3.2, Z + 8.4), (3.2, Z + 9.1), (-3.2, Z + 9.1)])
K.balcony(FX + 0.6, 0.0, Z + 9.3, 5.0, -1.0, 0.0, depth=1.0, slab='trim', rail='iron')
K.window(FX + 0.6, 0.0, Z + 12.0, 3.8, 7.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', hood='pediment', bars=False)
K.window(FX + 0.6, 0.0, Z + 23.8, 2.6, 4.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)
K.cornice('trim', [(FX + 0.6, -6.5), (FX + 6.0, -6.5), (FX + 6.0, 6.5), (FX + 0.6, 6.5)], Z + 32.0, out=0.9, h=1.1)
GABLE = [(-6.5, Z + 32.0), (6.5, Z + 32.0), (6.5, Z + 33.2), (5.2, Z + 33.6), (4.4, Z + 35.4), (3.0, Z + 36.4), (2.4, Z + 38.4), (1.2, Z + 39.4),
         (0.0, Z + 39.7), (-1.2, Z + 39.4), (-2.4, Z + 38.4), (-3.0, Z + 36.4), (-4.4, Z + 35.4), (-5.2, Z + 33.6), (-6.5, Z + 33.2)]
K.relief('ochre', FX + 0.6, 0.0, -1.0, 0.0, -5.2, 0.15, GABLE)
K.relief('trim', FX + 0.6, 0.0, -1.0, 0.0, -0.1, 0.35, [(u * 1.06, z + 0.3) for u, z in GABLE[2:]] + [(u, z) for u, z in reversed(GABLE[2:])])
K.window(FX + 0.6, 0.0, Z + 34.2, 1.4, 2.4, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)
for u, zz in ((-5.6, Z + 32.9), (5.6, Z + 32.9), (0.0, Z + 39.6)):
    statue(FX + 0.2, u, zz, h=2.6 if u else 3.2)
for u in (-6.0, 6.0):
    statue(FX - 0.6, u * 1.0, Z + 9.2, h=2.2)

# the nave, the transept, the chancel, and the dome over the crossing
NX0, NX1 = FX + 6.0, -6.0
K.box('ochre', NX0, -11.0, NX1, 11.0, Z - 0.5, Z + 28.0)
K.cornice('trim', [(NX0, -11.0), (NX1, -11.0), (NX1, 11.0), (NX0, 11.0)], Z + 28.0, out=0.8, h=1.1)
K.band('trim', [(NX0, -11.0), (NX1, -11.0), (NX1, 11.0), (NX0, 11.0)], Z - 0.5, Z + 1.2, 0.3)
K.pilasters(NX0, -11.0, NX1, -11.0, 6, Z + 1.2, Z + 26.9, w=1.0, out=0.3, role='trim')
for k in range(6):
    x = NX0 + (NX1 - NX0) * (k + 0.5) / 6
    K.window(x, -11.0, Z + 13.0, 2.4, 7.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', hood='cornice', bars=False)
    K.window(x, -11.0, Z + 4.0, 1.6, 3.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', bars=False)
K.prism_x('cuX', NX0 + 5.0, NX1 + 0.5, [(-11.9, Z + 27.9), (11.9, Z + 27.9), (0.0, Z + 36.0)])
TX0, TX1 = -6.0, 8.0
K.box('ochre', TX0, -17.0, TX1, 17.0, Z - 0.5, Z + 28.0)
K.cornice('trim', [(TX0, -17.0), (TX1, -17.0), (TX1, 17.0), (TX0, 17.0)], Z + 28.0, out=0.8, h=1.1)
K.pilasters(TX0, -17.0, TX1, -17.0, 2, Z + 1.2, Z + 26.9, w=1.0, out=0.3, role='trim')
K.window(1.0, -17.0, Z + 12.0, 3.0, 8.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', hood='pediment', bars=False)
K.prism_y('cuY', -17.9, 17.9, [(TX0 - 0.9, Z + 27.9), (TX1 + 0.9, Z + 27.9), (1.0, Z + 35.0)])
K.pediment(TX0, -17.0, TX1, -17.0, Z + 28.0, 6.4, out=0.7, role='trim', fill='ochre')
K.box('ochre', TX1, -8.0, 16.0, 8.0, Z - 0.5, Z + 26.0)
K.cornice('trim', [(TX1, -8.0), (16.0, -8.0), (16.0, 8.0), (TX1, 8.0)], Z + 26.0, out=0.7, h=1.0)
K.hip('cu', TX1, -8.0, 16.0, 8.0, Z + 26.0, 5.5, over=0.7)
K.dome(1.0, 0.0, Z + 29.0, 8.6, 9.6, M['mkCu'], ribs=16, rib_mat=M['mkCuRib'], drum=12.5, drum_mat=M['mkOchre'], cornice_mat=M['mkTrim'],
       drum_windows=8, frame='trim', glass='glass', lantern_mat=M['mkOchre'], finial='cross', finial_mat=M['gold'], name='dome')

# ------------------------------------------------------------------ the west: the Marble Hall and the library, the curved terrace wing and its arch
wing(-76.0, -30.0, -54.0, -16.0, 18.0, ((0, -1), (-1, 0)), bay=3.6, rise=7.0, chimneys=1)
wing(-76.0, 16.0, -54.0, 30.0, 18.0, ((-1, 0),), bay=3.6, rise=7.0, chimneys=1)
AC, AR = (-66.0, 0.0), 17.5
arc = []
for k in range(17):
    a0, a1 = math.radians(100 + 160 * k / 17), math.radians(100 + 160 * (k + 1) / 17)
    am = (a0 + a1) / 2
    arc.append((AC[0] + (AR + 1.6) * math.cos(a0), AC[1] + (AR + 1.6) * math.sin(a0)))
    if k == 8:
        continue
    x, y = AC[0] + AR * math.cos(am), AC[1] + AR * math.sin(am)
    seg = AR * (a1 - a0) + 0.3
    K.turned_box('ochre', x, y, seg, 3.0, Z - 0.5, Z + 9.0, am + math.pi / 2)
    K.turned_box('trim', x, y, seg, 3.4, Z - 0.5, Z + 1.0, am + math.pi / 2)
    K.turned_box('trim', x, y, seg + 0.1, 3.6, Z + 8.6, Z + 9.5, am + math.pi / 2)
    c, s_ = math.cos(am), math.sin(am)
    K.relief('trim', x + 1.5 * c, y + 1.5 * s_, c, s_, -0.2, 0.25, [(-1.2, Z + 1.6), (1.2, Z + 1.6), (1.2, Z + 6.6), (0.0, Z + 7.6), (-1.2, Z + 6.6)])
    K.opening('dark', x + 1.5 * c, y + 1.5 * s_, Z + 1.8, 1.7, 5.0, c, s_, 'round', 0.6)
arc.append((AC[0] + (AR + 1.6) * math.cos(math.radians(260)), AC[1] + (AR + 1.6) * math.sin(math.radians(260))))
K.parapet(arc[:9], Z + 9.5, h=1.1, spacing=0.8, role='trim')
K.parapet(arc[9:], Z + 9.5, h=1.1, spacing=0.8, role='trim')
AX = AC[0] - AR - 1.6                                                 # the great arch, looking west over the river
K.box('ochre', AX, -5.0, AX + 4.0, 5.0, Z - 0.5, Z + 13.0)
K.band('trim', [(AX, -5.0), (AX + 4.0, -5.0), (AX + 4.0, 5.0), (AX, 5.0)], Z - 0.5, Z + 1.2, 0.3)
K.pilasters(AX, 5.0, AX, -5.0, 1, Z + 1.2, Z + 12.0, w=1.1, out=0.4, role='trim')
K.relief('trim', AX, 0.0, -1.0, 0.0, -0.2, 0.45, [(u, Z + v) for u, v in K.arch_band(7.0, 11.2, 5.6, 10.2, 'round')])
K.opening('dark', AX, 0.0, Z + 0.2, 5.6, 10.2, -1.0, 0.0, 'round', 4.2)
K.cornice('trim', [(AX, -5.0), (AX + 4.0, -5.0), (AX + 4.0, 5.0), (AX, 5.0)], Z + 13.0, out=0.8, h=1.0)
K.pediment(AX, 5.0, AX, -5.0, Z + 13.0, 3.0, out=0.6, role='trim', fill='ochre')
statue(AX + 2.0, 0.0, Z + 16.4, h=2.4)

# ------------------------------------------------------------------ the imperial wing along the cliff, its pavilion; the courtyard wings
KY0, KY1 = -34.0, -20.0
wing(-34.0, KY0, 44.0, KY1, 20.0, ((0, -1), (-1, 0)), bay=3.5, rise=6.0, chimneys=5)
PX0, PX1 = 12.0, 28.0
pav = [(PX0, KY0 - 1.4), (PX1, KY0 - 1.4), (PX1, KY0 + 4.0), (PX0, KY0 + 4.0)]
K.box('ochre', PX0, KY0 - 1.4, PX1, KY0 + 4.0, Z - 0.5, Z + 24.0)
K.band('trim', pav, Z - 0.5, Z + 1.0, 0.3)
K.band('trim', pav, Z + 3.9, Z + 4.3, 0.22)
K.pilasters(PX0, KY0 - 1.4, PX1, KY0 - 1.4, 4, Z + 4.3, Z + 22.9, w=1.0, out=0.35, role='trim')
for k in range(4):
    x = PX0 + (PX1 - PX0) * (k + 0.5) / 4
    K.window(x, KY0 - 1.4, Z + 1.3, 1.4, 2.0, 0.0, -1.0, frame='trim', glass='glass', depth=0.3)
    K.window(x, KY0 - 1.4, Z + 5.4, 1.6, 4.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', hood='pediment', bars=False, depth=0.3)
    K.window(x, KY0 - 1.4, Z + 12.0, 1.5, 2.6, 0.0, -1.0, frame='trim', glass='glass', hood='cornice', depth=0.3)
    K.window(x, KY0 - 1.4, Z + 16.6, 1.4, 2.2, 0.0, -1.0, frame='trim', glass='glass', depth=0.3)
K.cornice('trim', pav, Z + 24.0, out=0.9, h=1.1)
K.pediment(PX0, KY0 - 1.4, PX1, KY0 - 1.4, Z + 24.0, 3.6, out=0.7, role='trim', fill='ochre')
clock((PX0 + PX1) / 2, KY0 - 1.4, Z + 25.6, 0.0, -1.0, r=1.0)
K.hip('cu', PX0, KY0 - 1.4, PX1, KY0 + 4.0, Z + 24.0, 4.2, over=0.7)
for u in (PX0 + 1.2, PX1 - 1.2, (PX0 + PX1) / 2):
    statue(u, KY0 - 1.8, Z + 24.4, h=2.0)
wing(-34.0, 20.0, 44.0, 32.0, 18.0, ((0, -1),), bay=3.5, rise=5.0, chimneys=4)
wing(34.0, -20.0, 44.0, 20.0, 18.0, ((-1, 0),), bay=3.5, rise=4.5, dormers=False, chimneys=2)
wing(16.0, -20.0, 24.0, 20.0, 18.0, (), rise=3.5, dormers=False, chimneys=1)

# ------------------------------------------------------------------ the town along the quay at the rock's foot
k = 0
x = -44.0
while x < 40.0:
    w = rng.uniform(7.0, 9.5)
    d = rng.uniform(8.0, 10.0)
    y1 = cliff_foot(x + w / 2) - 1.5
    y0 = y1 - d
    if max(PL.r(xx, yy) for xx in (x, x + w) for yy in (y0, y1)) < PL.reach - 4.0 and y0 > RIVER_Y + 4.0:
        K.house(x, y0, x + w, y1, rng.uniform(9.0, 13.0), f'town{k % len(TOWN)}', roof='tile', trim='trim', front=(0.0, -1.0),
                roof_kind='hip' if k % 3 == 1 else 'gable', shutters='shutter', door='door', glass='glass')
        k += 1
    x += w + rng.uniform(0.4, 1.4)
for j in range(11):                                                   # lamps and trees along the quay
    x = -48.0 + 9.0 * j
    if PL.r(x, RIVER_Y + 1.6) < PL.reach - 3.0:
        K.lamp(x, RIVER_Y + 1.2, h=4.2, role='iron')
        if j % 2:
            c = PL.p(x + 4.5, RIVER_Y + 2.6, 0.0)
            tree(f'quayTree{j}', c.x, c.y, h=7.0 * S, r=2.4 * S, mat='leaf', z=c.z)
for j in range(22):                                                   # trees on the cliff's ledge and on the rock behind
    x = -70.0 + 6.4 * j + rng.uniform(-1.5, 1.5)
    y = cliff_foot(x) + (cliff_top(x) - cliff_foot(x)) * 0.47
    if PL.r(x, y) < PL.reach - 4.0:
        c = PL.p(x, y, gh(x, y))
        tree(f'ledgeTree{j}', c.x, c.y, h=rng.uniform(6.0, 8.0) * S, r=rng.uniform(2.2, 3.0) * S, mat='leafDark' if j % 3 else 'leaf', z=c.z - 0.3 * S)
for j, (x, y) in enumerate(((-86.0, 24.0), (-84.0, -24.0), (-52.0, 40.0), (-20.0, 42.0), (10.0, 42.0), (40.0, 40.0), (54.0, 6.0), (52.0, -22.0), (-90.0, 0.0))):
    if PL.r(x, y) < PL.reach - 4.0:
        c = PL.p(x, y, gh(x, y))
        tree(f'rockTree{j}', c.x, c.y, h=8.0 * S, r=3.0 * S, mat='leafDark' if j % 2 else 'leaf', z=c.z - 0.3 * S)
K.boat(-30.0, RIVER_Y - 12.0, 0.08, length=18.0, hull='hull', cabin='deck')
K.people([(-70.0, -6.0, Z), (-64.0, 4.0, Z), (-60.0, -10.0, Z), (-57.0, 8.0, Z), (-72.0, 10.0, Z), (-62.0, 0.0, Z), (28.0, -6.0, Z), (30.0, 10.0, Z),
          (-30.0, RIVER_Y + 2.4), (-12.0, RIVER_Y + 3.0), (6.0, RIVER_Y + 2.2), (22.0, RIVER_Y + 2.8)], PL.people_scale(), seed=1736)
K.build({'ochre': M['mkOchre'], 'trim': M['mkTrim'], 'cu': M['mkCu'], 'cuX': M['mkCuX'], 'cuY': M['mkCuY'], 'glass': M['mkGlass'], 'dark': M['mkDark'],
         'door': M['mkDoor'], 'statue': M['mkStatue'], 'tile': M['mkTile'], 'shutter': M['mkShutter'], 'iron': M['mkIron'], 'lampGlass': M['mkLampGlass'],
         'hull': M['mkHull'], 'deck': M['mkDeck'], **{f'town{k}': M[f'mkTown{k}'] for k in range(len(TOWN))}})

# turned so the church's west front, the terrace and the long imperial wing all face the camera
R = Matrix.Rotation(math.radians(25.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('wachau')
