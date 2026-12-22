# Neuschwanstein Castle in the high-quality look (hq.py, parts.py), laid out in metres (drawn a little
# shorter, to fit): the white limestone castle on its rock above the forest. The tall Palas with its
# string courses, its paired round-arched windows floor over floor and the Singers' Hall's arcade at the
# top, its steep coursed slate roof with dormers, the south gable over the Singers' Hall with its
# balcony, the slender round turrets at its west end; the stair tower behind it with its gallery and
# tall spire, the little stair turret; the square tower with its battlements, the Bower and its round
# tower, the Knights' House, the crenellated curtain wall; and the red-ochre gatehouse at the east end
# with its white bands and crenellated corner towers. The grey cliffs under the walls, the forested
# slopes of firs, the road climbing to the gate, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P neuschwanstein.py -- neuschwanstein-1024.png 1024 neuschwanstein.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1869)
PL = Plan(0.016, origin=(-1.0, -2.0))
S = PL.S
HR = 20.0                         # the rock's top over the base

M['nsLime'] = cavity(ashlar('nsLime', '#f3efe7', '#dcd5c8', '#ebe6dc', 1.2, 0.5, S), 0.03, 0.45)
M['nsTrim'] = cavity(material('nsTrim', '#fbf9f4', 0.55, vary='#efebe3', vary_scale=16), 0.02, 0.55)
M['nsSlate'] = cavity(material('nsSlate', '#5a6b84', 0.45, vary='#4e5d74', vary_scale=12, bump=0.1, bump_scale=240, metallic=0.1), 0.02, 0.5)
M['nsGate'] = cavity(ashlar('nsGate', '#c27b5c', '#a7664b', '#b8714f', 0.9, 0.35, S), 0.03, 0.45)
M['nsGlass'] = material('nsGlass', '#3f4f67', 0.2, vary='#4b5c75', vary_scale=4, metallic=0.2)
M['nsDark'] = material('nsDark', '#2e2b28', 0.9)
M['nsRock'] = cavity(banded(material('nsRock', '#8f8a80', 0.88, vary='#77726a', vary_scale=5, bump=0.6, bump_scale=50), 'Z', 0.314 / (1.2 * S), strength=0.5), 0.04, 0.4)
M['nsForest'] = material('nsForest', '#3e6b35', 0.92, vary='#355d2e', vary_scale=10, bump=0.3, bump_scale=200)
M['nsLawn'] = material('nsLawn', '#6f9a48', 0.9, vary='#638b40', vary_scale=12, bump=0.25, bump_scale=200)
M['nsCourt'] = ashlar('nsCourt', '#cfc6b4', '#b0a794', '#c4bba8', 1.0, 0.7, S)
M['nsRoad'] = material('nsRoad', '#cbbfa6', 0.9, vary='#bcb097', vary_scale=40, bump=0.2, bump_scale=300)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the rock: its level top, the cliffs, the forested slopes, the road up
RCX, RCY, RA, RB = -2.0, -2.0, 70.0, 25.0


def rock_d(x, y):
    """How far out (x, y) lies from the rock's top, in metres past its edge (0 on it)."""
    u, v = (x - RCX) / RA, (y - RCY) / RB
    d = (u ** 4 + v ** 4) ** 0.25
    return max(0.0, (d - 1.0) * RB)


def road_y(x):
    return -RB - 14.0 + 10.0 * ease((x - 40.0) / 40.0)


def on_road(x, y):
    return x > 30.0 and abs(y - road_y(x)) < 2.6


def gh(x, y):
    t = rock_d(x, y)
    n = 0.9 * math.sin(x / 3.1 + y * 0.7) + 0.6 * math.sin(x * 0.9 - y / 2.3)
    if t <= 0.0:
        return HR
    cliff = HR - 13.0 * ease(t / 6.0) + (n if t < 6.0 else 0.0)
    h = cliff if t < 6.0 else (HR - 13.0) * (1.0 - ease((t - 6.0) / 34.0)) + 0.4 * n
    if on_road(x, y):
        h = min(h, 4.0 + 10.0 * ease((x - 30.0) / 34.0))
    return max(0.0, h)


def tile_xy(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = tile_xy(x, y)
    if nz < 0.62:
        return 0
    if on_road(X, Y):
        return 3
    if rock_d(X, Y) <= 0.0:
        return 2
    return 1


land = ground_tile(lambda x, y: gh(*tile_xy(x, y)) * S, [M['nsRock'], M['nsForest'], M['nsCourt'], M['nsRoad']], pick, rings=420, segs=1100)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
Z = HR


def bifora(x, y, z, nx, ny, h=2.6):
    """A pair of round-arched lights under one frame, with a little column between them."""
    K.window(x, y, z, 1.9, h, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
    K.relief('trim', x, y, nx, ny, 0.0, 0.32, [(-0.1, z), (0.1, z), (0.1, z + h * 0.72), (-0.1, z + h * 0.72)])


def tower(name, x, y, r, z0, h, cap, windows=(), gallery=False, mat='nsLime'):
    """A round tower: its shaft, a white band, a corbelled ring at the top, windows facing the given
    angles, and its tall slate cone with a gilt finial; a gallery of little arches round the top."""
    lathe(name, M[mat], [(r * S, 0.0), (r * S, h * S)], PL.p(x, y, z0), segs=32)
    lathe(name + 'Band', M['nsTrim'], [((r + 0.2) * S, 0.0), ((r + 0.2) * S, 0.5 * S), (r * S, 0.5 * S)], PL.p(x, y, z0 + h * 0.45), segs=32)
    lathe(name + 'Corbel', M['nsTrim'], [(r * S, 0.0), ((r + 0.6) * S, 0.9 * S), ((r + 0.6) * S, 1.5 * S), (r * S, 1.5 * S)], PL.p(x, y, z0 + h - 1.5), segs=32)
    for a, zz in windows:
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        K.window(x + r * c, y + r * s_, z0 + zz, 0.9, 2.0, c, s_, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
    top = z0 + h
    if gallery:
        lathe(name + 'Gallery', M[mat], [((r + 0.6) * S, 0.0), ((r + 0.6) * S, 3.4 * S), ((r + 0.9) * S, 3.4 * S), ((r + 0.9) * S, 3.8 * S)], PL.p(x, y, top), segs=32)
        for k in range(14):
            a = 2 * math.pi * (k + 0.5) / 14
            K.opening('dark', x + (r + 0.6) * math.cos(a), y + (r + 0.6) * math.sin(a), top + 0.6, 0.9, 2.2, math.cos(a), math.sin(a), 'round', 0.4)
        top += 3.8
    lathe(name + 'Cap', M['nsSlate'], [((r + 1.0) * S, 0.0), ((r + 0.6) * S, 1.2 * S), (r * 0.35 * S, cap * 0.85 * S), (0.0, cap * S)], PL.p(x, y, top), segs=32, smooth=True)
    lathe(name + 'Finial', M['gold'], [(0.0, 0.0), (0.3 * S, 0.3 * S), (0.12 * S, 0.9 * S), (0.0, 2.2 * S)], PL.p(x, y, top + cap - 0.2), segs=10, smooth=True)


def wing(x0, y0, x1, y1, z0, h, rise, mat, faces, floors, bay=4.2):
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(mat, x0, y0, x1, y1, z0 - 4.0, z0 + h)
    K.band('trim', out, z0 - 4.0, z0 + 1.0, 0.3)
    for f in range(1, floors):
        K.string_course('trim', out, z0 + f * h / floors, out=0.25, h=0.4)
    K.cornice('trim', out, z0 + h, out=0.5, h=0.7)
    for nx, ny in faces:
        if ny:
            ya = y0 if ny < 0 else y1
            a, b = (x0, ya), (x1, ya)
        else:
            xa = x0 if nx < 0 else x1
            a, b = (xa, y0), (xa, y1)
        n = max(1, round(math.dist(a, b) / bay))
        for k in range(n):
            t = (k + 0.5) / n
            px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            for f in range(floors):
                bifora(px, py, z0 + f * h / floors + 1.3, nx, ny, h=min(2.8, h / floors - 2.0))
    top = z0 + h
    K.prism_x('slate', x0 - 0.6, x1 + 0.6, coursed_profile(y0 - 0.8, y1 + 0.8, top - 0.1, (y0 + y1) / 2, top + rise, max(6, int(rise)), lip=0.1))
    hw = (y1 - y0) / 2
    for x, nx in ((x0, -1.0), (x1, 1.0)):
        K.relief(mat, x, (y0 + y1) / 2, nx, 0.0, -0.6, 0.0, [(-hw, top), (hw, top), (0.0, top + rise - 0.6)])


# ------------------------------------------------------------------ the Palas
PX0, PX1, PY0, PY1, PH = -64.0, -20.0, -11.0, 11.0, 30.0
PALAS = [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)]
K.box('lime', PX0, PY0, PX1, PY1, Z - 6.0, Z + PH)
K.band('trim', PALAS, Z - 6.0, Z + 1.0, 0.4)
for f in range(1, 5):
    K.string_course('trim', PALAS, Z + 6.0 * f, out=0.3, h=0.45)
K.cornice('trim', PALAS, Z + PH, out=0.6, h=0.8)
for k in range(10):                                                     # the south front, floor over floor
    x = PX0 + (PX1 - PX0) * (k + 0.5) / 10
    if -50.0 < x < -40.0:
        continue
    for f in range(4):
        bifora(x, PY0, Z + 1.4 + 6.0 * f, 0.0, -1.0, h=3.0)
for k in range(20):                                                     # the Singers' Hall's arcade along the top
    x = PX0 + 1.2 + (PX1 - PX0 - 2.4) * (k + 0.5) / 20
    if -51.0 < x < -39.0:
        continue
    K.window(x, PY0, Z + 25.2, 1.0, 3.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
for k in range(4):                                                      # the west end
    y = PY0 + (PY1 - PY0) * (k + 0.5) / 4
    for f in range(5):
        bifora(PX0, y, Z + 1.4 + 6.0 * f, -1.0, 0.0, h=3.0)
K.prism_x('slate', PX0 - 0.7, PX1 + 0.7, coursed_profile(PY0 - 0.9, PY1 + 0.9, Z + PH - 0.1, 0.0, Z + PH + 16.0, 16, lip=0.12))
for x, nx in ((PX0, -1.0), (PX1, 1.0)):
    K.relief('lime', x, 0.0, nx, 0.0, -0.8, 0.0, [(-PY1, Z + PH), (PY1, Z + PH), (0.0, Z + PH + 15.4)])
    K.relief('trim', x, 0.0, nx, 0.0, -0.8, 0.35, [(-PY1 - 0.4, Z + PH), (-PY1, Z + PH), (0.0, Z + PH + 15.4), (PY1, Z + PH), (PY1 + 0.4, Z + PH), (0.0, Z + PH + 16.0)])
K.window(PX0, 0.0, Z + PH + 2.0, 2.4, 5.0, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.window(PX0, 0.0, Z + PH + 8.6, 1.2, 2.4, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)
for x in (-60.0, -32.0, -25.0):                                         # dormers on the south slope
    K.dormer(x, PY0 + 3.2, Z + PH + 4.2, 1.6, 2.2, 0.0, -1.0, wall='lime', roof='slate', glass='glass', out=2.4)
for x in (-56.0, -36.0):
    K.dormer(x, PY0 + 6.0, Z + PH + 8.4, 1.2, 1.6, 0.0, -1.0, wall='lime', roof='slate', glass='glass', out=1.6)
# the south gable over the Singers' Hall, its balcony
GX0, GX1 = -51.0, -39.0
K.box('lime', GX0, PY0 - 3.0, GX1, PY0 + 2.0, Z - 6.0, Z + PH)
K.cornice('trim', [(GX0, PY0 - 3.0), (GX1, PY0 - 3.0), (GX1, PY0), (GX0, PY0)], Z + PH, out=0.5, h=0.7)
K.prism_y('slate', PY0 - 3.6, PY0 + 8.0, coursed_profile(GX0 - 0.7, GX1 + 0.7, Z + PH - 0.1, (GX0 + GX1) / 2, Z + PH + 11.0, 11, lip=0.12))
K.relief('lime', (GX0 + GX1) / 2, PY0 - 3.0, 0.0, -1.0, -0.6, 0.0, [(-6.0, Z + PH), (6.0, Z + PH), (0.0, Z + PH + 10.4)])
K.relief('trim', (GX0 + GX1) / 2, PY0 - 3.0, 0.0, -1.0, -0.6, 0.35, [(-6.4, Z + PH), (-6.0, Z + PH), (0.0, Z + PH + 10.4), (6.0, Z + PH), (6.4, Z + PH), (0.0, Z + PH + 11.0)])
for f in range(4):
    for u in (-3.0, 3.0):
        bifora((GX0 + GX1) / 2 + u, PY0 - 3.0, Z + 1.4 + 6.0 * f, 0.0, -1.0, h=3.0)
K.window((GX0 + GX1) / 2, PY0 - 3.0, Z + 24.6, 5.0, 4.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)
K.window((GX0 + GX1) / 2, PY0 - 3.0, Z + PH + 2.2, 2.2, 4.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)
K.balcony((GX0 + GX1) / 2, PY0 - 3.0, Z + 18.2, 8.0, 0.0, -1.0, depth=1.4, slab='trim', rail='trim')
# the turrets at the west end
tower('turretSW', PX0 - 0.6, PY0 - 0.6, 2.4, Z + 14.0, PH - 8.0, 11.0, windows=((225, 6.0), (200, 12.0)))
tower('turretNW', PX0 - 0.8, PY1 + 0.8, 3.0, Z + 6.0, PH + 2.0, 13.0, windows=((200, 8.0), (180, 16.0), (220, 24.0)))
for k, (x, y, r, zc) in enumerate(((PX0 - 0.6, PY0 - 0.6, 2.4, Z + 10.0), (PX0 - 0.8, PY1 + 0.8, 3.0, Z + 2.0))):          # their corbels below
    lathe(f'turretCorbel{k}', M['nsLime'], [(0.0, 0.0), (r * 0.6 * S, 1.6 * S), (r * S, 4.0 * S)], PL.p(x, y, zc), segs=24, smooth=True)

# ------------------------------------------------------------------ the stair tower and its turret
tower('stairTower', -20.5, 14.0, 4.6, Z - 2.0, 52.0, 17.0, windows=((250, 8.0), (230, 14.0), (210, 20.0), (250, 26.0), (230, 32.0), (210, 38.0), (230, 44.0)), gallery=True)
tower('stairTurret', -15.0, 17.2, 2.0, Z + 18.0, 26.0, 8.0, windows=((270, 6.0), (270, 14.0)))

# ------------------------------------------------------------------ the square tower, the Knights' House, the Bower and its tower, the curtain wall
K.box('lime', -12.0, 2.0, -2.0, 12.0, Z - 1.0, Z + 34.0)
SQ = [(-12.0, 2.0), (-2.0, 2.0), (-2.0, 12.0), (-12.0, 12.0)]
K.band('trim', SQ, Z - 1.0, Z + 0.8, 0.3)
K.string_course('trim', SQ, Z + 17.0, out=0.3, h=0.45)
K.cornice('trim', SQ, Z + 33.0, out=0.9, h=1.2)
K.merlons([(-12.9, 1.1), (-1.1, 1.1), (-1.1, 12.9), (-12.9, 12.9)], Z + 33.0, closed=True, w=1.0, h=1.6, step=1.9, depth=0.6, role='lime')
for f in range(4):
    bifora(-7.0, 2.0, Z + 6.0 + 7.0 * f, 0.0, -1.0, h=2.8)
    bifora(-12.0, 7.0, Z + 6.0 + 7.0 * f, -1.0, 0.0, h=2.8)
wing(-2.0, 6.0, 26.0, 17.0, Z, 16.0, 9.0, 'lime', ((0, -1),), 3)
wing(0.0, -19.0, 20.0, -7.0, Z, 22.0, 10.0, 'lime', ((0, -1), (-1, 0)), 4)
tower('bowerTower', -1.0, -19.0, 4.0, Z - 5.0, 34.0, 13.0, windows=((225, 10.0), (225, 18.0), (200, 26.0), (250, 26.0)))
K.box('lime', 20.0, -21.0, 44.0, -19.0, Z - 4.0, Z + 9.0)
K.merlons([(20.0, -20.0), (44.0, -20.0)], Z + 9.0, closed=False, w=0.9, h=1.4, step=1.8, depth=2.4, role='lime')
for x in (24.0, 30.0, 36.0, 42.0):
    K.opening('dark', x, -21.0, Z + 4.0, 0.5, 1.4, 0.0, -1.0, 'round', 0.3)

# ------------------------------------------------------------------ the gatehouse in red ochre, its white bands and crenellated corner towers
G0X, G1X, G0Y, G1Y, GH = 44.0, 62.0, -18.0, 16.0, 20.0
GATE = [(G0X, G0Y), (G1X, G0Y), (G1X, G1Y), (G0X, G1Y)]
K.box('gate', G0X, G0Y, G1X, G1Y, Z - 6.0, Z + GH)
K.band('trim', GATE, Z - 6.0, Z + 1.0, 0.35)
for zz in (Z + 6.5, Z + 13.5):
    K.string_course('trim', GATE, zz, out=0.25, h=0.5)
K.cornice('trim', GATE, Z + GH, out=0.5, h=0.7)
K.prism_y('slate', G0Y + 1.0, G1Y - 1.0, coursed_profile(G0X - 0.8, G1X + 0.8, Z + GH - 0.1, (G0X + G1X) / 2, Z + GH + 10.0, 10, lip=0.12))
K.relief('gate', (G0X + G1X) / 2, G0Y + 1.0, 0.0, -1.0, -0.6, 0.0, [(-9.0, Z + GH), (9.0, Z + GH), (0.0, Z + GH + 9.4)])
K.relief('trim', (G0X + G1X) / 2, G0Y + 1.0, 0.0, -1.0, -0.6, 0.35, [(-9.4, Z + GH), (-9.0, Z + GH), (0.0, Z + GH + 9.4), (9.0, Z + GH), (9.4, Z + GH), (0.0, Z + GH + 10.0)])
K.window((G0X + G1X) / 2, G0Y + 1.0, Z + GH + 1.4, 1.6, 3.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)
for k in range(4):
    x = G0X + (G1X - G0X) * (k + 0.5) / 4
    for zz in (Z + 2.2, Z + 8.6, Z + 15.0):
        bifora(x, G0Y, zz, 0.0, -1.0, h=2.6)
for k in range(6):
    y = G0Y + (G1Y - G0Y) * (k + 0.5) / 6
    if abs(y) > 4.0:
        for zz in (Z + 8.6, Z + 15.0):
            bifora(G0X, y, zz, -1.0, 0.0, h=2.6)
K.portal(G0X, -1.0, Z, 4.0, 6.0, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='gate', door='dark', step=0.5)
for ty in (G0Y, G1Y):
    tw = [(G1X - 7.0, ty - 3.5), (G1X, ty - 3.5), (G1X, ty + 3.5), (G1X - 7.0, ty + 3.5)]
    K.box('gate', G1X - 7.0, ty - 3.5, G1X, ty + 3.5, Z - 6.0, Z + GH + 8.0)
    K.band('trim', tw, Z + 13.5, Z + 14.0, 0.25)
    K.cornice('trim', tw, Z + GH + 8.0, out=0.8, h=1.0)
    K.merlons([(G1X - 7.8, ty - 4.3), (G1X + 0.8, ty - 4.3), (G1X + 0.8, ty + 4.3), (G1X - 7.8, ty + 4.3)], Z + GH + 8.0, closed=True, w=1.0, h=1.5, step=1.8, depth=0.6, role='gate')
    for zz in (Z + 9.0, Z + 18.0, Z + 23.0):
        bifora(G1X - 3.5, ty - 3.5 if ty < 0 else ty + 3.5, zz, 0.0, -1.0 if ty < 0 else 1.0, h=2.4)
K.box('gate', G1X - 7.0, G0Y, G1X, G1Y, Z + GH, Z + GH + 2.0)

# ------------------------------------------------------------------ the forest: firs on the slopes round the rock
k = 0
for gx in range(-96, 97, 7):
    for gy in range(-96, 97, 7):
        x, y = gx + rng.uniform(-3.0, 3.0), gy + rng.uniform(-3.0, 3.0)
        t = rock_d(x, y)
        h = rng.uniform(13.0, 19.0)
        near_road = x > 26.0 and abs(y - road_y(x)) < 5.0
        before_rock = y < 0.0 and t < 24.0                                  # thinner below the rock's face, so it shows
        if t < 7.0 or PL.r(x, y) > PL.reach - 0.3 * h - 1.5 or near_road or rng.random() < (0.55 if before_rock else 0.25):
            continue
        c = PL.p(x, y, gh(x, y))
        fir(f'fir{k}', c.x, c.y, h=h * S, r=h * 0.3 * S, z=c.z - 0.3 * S)
        k += 1
K.people([(rng.uniform(-14.0, 40.0), rng.uniform(-6.0, 4.0), Z) for _ in range(8)] + [(x, road_y(x), gh(x, road_y(x))) for x in (40.0, 52.0, 66.0)],
         PL.people_scale(), seed=1869)
K.build({'lime': M['nsLime'], 'trim': M['nsTrim'], 'slate': M['nsSlate'], 'gate': M['nsGate'], 'glass': M['nsGlass'], 'dark': M['nsDark'],
         'door': M['door']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('neuschwanstein')
