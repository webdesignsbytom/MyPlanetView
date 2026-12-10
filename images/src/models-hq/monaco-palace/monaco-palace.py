# The Prince's Palace of Monaco in the high-quality look (hq.py), laid out in metres: the Grimaldis'
# palace on the Rock, from the Place du Palais: the long pale ochre façade under its crenellations, its
# rows of white-framed windows and string courses, the raised middle bay and the main portal of white
# marble with its paired columns and broken pediment; the crenellated Tour Sainte-Marie at its west end
# flying the red and white flag, the square tower and the round bastion at the east; the terracotta roofs
# round the Court of Honour behind; and in front the paved square with its crenellated ramparts, the
# bronze cannons on their carriages and the piles of cannonballs, the striped sentry boxes and the guards
# in white. The Grimaldi arms over the portal and the statues are sculpture and are left out (a plain
# cartouche stands where the arms are).
# Run: blender -b --factory-startup -P monaco-palace.py -- monaco-palace-1024.png 1024 monaco-palace.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1297)
M['mcWall'] = material('mcWall', '#e9d4a9', 0.75, vary='#ddc697', vary_scale=30, bump=0.05, bump_scale=200)
M['mcWall2'] = material('mcWall2', '#e0c591', 0.75, vary='#d3b784', vary_scale=30, bump=0.06, bump_scale=200)
M['mcTrim'] = material('mcTrim', '#f4efe3', 0.55, vary='#e8e2d3', vary_scale=30)
M['mcRoof'] = banded(material('mcRoof', '#bf6a45', 0.7, vary='#ac5a39', vary_scale=12, bump=0.1, bump_scale=160), 'Z', 230.0, 0.3)
M['mcPave'] = masonry('mcPave', '#dad3c6', '#b8af9f', scale=56.0)
M['mcCourt'] = mosaic('mcCourt', ((0.45, '#ddd5c4'), (0.3, '#8c8478'), (0.25, '#b9ae99')), scale=160.0, mortar='#cfc7b6', rough=0.7)
M['mcDark'] = material('mcDark', '#2a2420', 0.7)
M['mcCannon'] = material('mcCannon', '#5d4a2e', 0.35, vary='#4c3c25', vary_scale=20, metallic=0.85)
M['mcCarriage'] = material('mcCarriage', '#4b3524', 0.75)
M['mcBall'] = material('mcBall', '#3b3a38', 0.45, metallic=0.7)
M['mcRed'] = material('mcRed', '#c8202e', 0.6)
M['mcFlagWhite'] = material('mcFlagWhite', '#f4f2ee', 0.6)
M['mcSentry'] = striped('mcSentry', ('#c8202e', '#f4f2ee'), 'DIAGONAL', 36.0, rough=0.5)

S = 0.033               # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = -0.5, 5.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism_xz(bm, pts, y0, y1):
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in pts], [bm.verts.new(P(x, y1, z)) for x, z in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def rbox(bm, x, y, ang, sx, sy, z0, z1):
    """A box sx x sy turned by ang about its middle (x, y)."""
    c = P(x, y, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, (z1 - z0) * S, 1.0)))


def crenels_x(bm, x0, x1, y, z, t=0.5):
    """A parapet along x (y .. y + t) with its merlons."""
    box(bm, x0, y, x1, y + t, z, z + 0.9)
    n = max(1, int((x1 - x0) / 2.0))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        box(bm, x - 0.55, y, x + 0.55, y + t, z + 0.9, z + 1.9)


def crenels_y(bm, y0, y1, x, z, t=0.5):
    box(bm, x, y0, x + t, y1, z, z + 0.9)
    n = max(1, int((y1 - y0) / 2.0))
    for k in range(n):
        y = y0 + (y1 - y0) * (k + 0.5) / n
        box(bm, x, y - 0.55, x + t, y + 0.55, z + 0.9, z + 1.9)


def crown(bm, x0, y0, x1, y1, z):
    """A tower's top: the machicolated parapet stepping out on corbels, crenellated all round."""
    for k in range(int((x1 - x0) / 1.2) + 1):
        x = x0 + 0.3 + (x1 - x0 - 0.6) * k / int((x1 - x0) / 1.2)
        box(bm, x - 0.22, y0 - 0.5, x + 0.22, y0 + 0.1, z - 0.9, z)
        box(bm, x - 0.22, y1 - 0.1, x + 0.22, y1 + 0.5, z - 0.9, z)
    for k in range(int((y1 - y0) / 1.2) + 1):
        y = y0 + 0.3 + (y1 - y0 - 0.6) * k / int((y1 - y0) / 1.2)
        box(bm, x0 - 0.5, y - 0.22, x0 + 0.1, y + 0.22, z - 0.9, z)
        box(bm, x1 - 0.1, y - 0.22, x1 + 0.5, y + 0.22, z - 0.9, z)
    box(bm, x0 - 0.6, y0 - 0.6, x1 + 0.6, y1 + 0.6, z, z + 1.3)
    zc = z + 1.3
    crenels_x(bm, x0 - 0.6, x1 + 0.6, y0 - 0.6, zc)
    crenels_x(bm, x0 - 0.6, x1 + 0.6, y1 + 0.1, zc)
    crenels_y(bm, y0 - 0.1, y1 + 0.1, x0 - 0.6, zc)
    crenels_y(bm, y0 - 0.1, y1 + 0.1, x1 + 0.1, zc)


BEFORE = set(bpy.data.objects)
WALL, WALL2, TRIM, MARBLE, ROOFS, IRON, WOODB = (bmesh.new() for _ in range(7))
WIN, DOORS = [], []


def win(x, y, z, w, h, nrm, shape='rect'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, nrm, shape))


# ------------------------------------------------------------------ the main wing on the square: three storeys, string courses, crenellations
H1 = 16.0
box(WALL, -33.0, 0.0, 30.0, 10.0, 0.0, H1)
for z in (6.0, 11.0):
    box(TRIM, -33.15, -0.15, 30.15, 10.15, z - 0.2, z + 0.2)
box(TRIM, -33.3, -0.3, 30.3, 10.3, H1 - 0.5, H1)
crenels_x(WALL, -33.0, -7.0, 0.0, H1)
crenels_x(WALL, 7.0, 30.0, 0.0, H1)
crenels_y(WALL, 0.5, 10.0, -33.0, H1)
for k in range(15):
    x = -31.0 + 4.2 * k
    if x > 23.0:
        continue
    if abs(x) > 7.5:
        win(x, 0.0, 1.6, 1.6, 3.0, (0, -1), 'round')
        win(x, 0.0, 7.1, 1.5, 2.8, (0, -1))
        box(TRIM, x - 1.15, -0.35, x + 1.15, 0.0, 10.1, 10.45)
    win(x, 0.0, 12.6, 1.3, 2.0, (0, -1))
# the raised middle bay and the portal of white marble
box(WALL2, -7.0, -0.6, 7.0, 0.0, 0.0, 18.2)
box(TRIM, -7.3, -0.9, 7.3, 0.0, H1 - 0.5, H1)
for z in (6.0, 11.0):
    box(TRIM, -7.15, -0.75, 7.15, 0.0, z - 0.2, z + 0.2)
crenels_x(WALL2, -7.0, 7.0, -0.6, 18.2)
win(0.0, -0.6, 11.6, 1.6, 3.0, (0, -1), 'round')
box(MARBLE, -5.2, -1.4, 5.2, -0.6, 0.0, 9.0)
q = P(0.0, -1.4, 0.3)
DOORS.append((q.x, q.y, q.z, 3.4 * S, 5.8 * S, (0, -1), 'round'))
for s in (-1, 1):
    box(MARBLE, s * 2.4, -2.3, s * 5.1, -1.4, 0.0, 0.5)
    for x in (2.9, 4.4):
        c = P(s * x, -1.85, 0.5)
        column(f'portalColumn{s}{x:.0f}', M['whiteMarble'], c.x, c.y, c.z, 6.3 * S, 0.34 * S, segs=16)
box(MARBLE, -5.5, -2.4, 5.5, -0.6, 6.8, 7.8)
for s in (-1, 1):                                                    # the broken pediment
    prism_xz(MARBLE, [(s * 5.6, 7.8), (s * 1.4, 7.8), (s * 1.4, 9.5), (s * 5.6, 8.2)], -2.3, -0.7)
lathe('cartouche', M['whiteMarble'], [(0.0, 0.0), (0.85 * S, 0.4 * S), (1.0 * S, 1.2 * S), (0.8 * S, 2.0 * S), (0.0, 2.4 * S)], P(0.0, -1.5, 7.85), segs=24, sy=0.22, smooth=True)
for s in (-1, 1):                                                    # the striped sentry boxes
    c = P(s * 7.6, -2.8, 0.0)
    box_m(f'sentry{s}', M['mcSentry'], Matrix.Translation((c.x, c.y, c.z + 1.25 * S)), (1.3 * S, 1.3 * S, 2.5 * S))
    pyramid(f'sentryRoof{s}', M['mcRed'], c.x, c.y, c.z + 2.5 * S, 1.6 * S, 0.8 * S)
    q = P(s * 7.6, -3.46, 0.15)
    DOORS.append((q.x, q.y, q.z, 0.7 * S, 1.9 * S, (0, -1), 'rect'))

# ------------------------------------------------------------------ the Tour Sainte-Marie, its flag; the east tower and the round bastion
TX0, TX1, TY0, TY1 = -42.0, -33.0, -3.0, 6.0
box(WALL2, TX0, TY0, TX1, TY1, 0.0, 21.0)
crown(WALL2, TX0, TY0, TX1, TY1, 21.0)
for z in (2.5, 7.5, 12.5, 17.0):
    win((TX0 + TX1) / 2, TY0, z, 1.0, 1.9, (0, -1), 'round')
    win(TX0, (TY0 + TY1) / 2, z, 1.0, 1.9, (-1, 0), 'round')
FX, FY = -37.5, 1.5
cylinder('flagpole', M['mcFlagWhite'], 0.12 * S, 8.4 * S, P(FX, FY, 22.3), segs=10)
box(TILE := bmesh.new(), FX + 0.1, FY - 0.04, FX + 3.4, FY + 0.04, 28.9, 29.9)
finish('flagRed', TILE, M['mcRed'], smooth_sides=False)
FLAGW = bmesh.new()
box(FLAGW, FX + 0.1, FY - 0.04, FX + 3.4, FY + 0.04, 27.9, 28.9)
finish('flagWhite', FLAGW, M['mcFlagWhite'], smooth_sides=False)
EX0, EX1, EY0, EY1 = 24.0, 31.0, -2.0, 6.0
box(WALL2, EX0, EY0, EX1, EY1, 0.0, 19.0)
crown(WALL2, EX0, EY0, EX1, EY1, 19.0)
for z in (2.5, 7.5, 12.5):
    win((EX0 + EX1) / 2, EY0, z, 1.0, 1.9, (0, -1), 'round')
BX, BY, BR = 36.0, 8.0, 5.0
box(WALL, 29.5, 6.0, 33.0, 12.0, 0.0, 11.0)
cylinder('bastion', M['mcWall2'], BR * S, 12.0 * S, P(BX, BY, 0.0), segs=56)
cylinder('bastionCornice', M['mcTrim'], (BR + 0.3) * S, 0.6 * S, P(BX, BY, 11.6), segs=56)
c = P(BX, BY, 0.0)
annulus('bastionParapet', M['mcWall2'], (BR + 0.3) * S, (BR - 0.3) * S, Z0 + 12.2 * S, Z0 + 13.0 * S, segs=56, center=(c.x, c.y))
for k in range(16):
    a = 2 * math.pi * k / 16
    rbox(WALL2, BX + BR * math.cos(a), BY + BR * math.sin(a), a, 0.6, 1.1, 13.0, 14.0)
for a in (-2.1, -1.6, -1.1, 3.0):
    win(BX + BR * math.cos(a), BY + BR * math.sin(a), 6.0, 0.9, 1.6, (math.cos(a), math.sin(a)), 'round')

# ------------------------------------------------------------------ the wings round the Court of Honour, the roofs
box(WALL, -33.0, 10.0, -23.0, 26.0, 0.0, 14.0)
box(WALL, 20.0, 10.0, 30.0, 26.0, 0.0, 14.0)
box(WALL, -23.0, 20.0, 20.0, 26.0, 0.0, 13.0)
box(bmc := bmesh.new(), -23.0, 10.0, 20.0, 20.0, -0.1, 0.1)
finish('court', bmc, M['mcCourt'], smooth_sides=False)
for y in (13.0, 17.2, 21.4):
    for z in (1.5, 6.0, 10.3):
        win(-33.0, y, z, 1.3, 2.3, (-1, 0))
for x in (-20.0, -15.8, -11.6, -7.4, -3.2, 1.0, 5.2, 9.4, 13.6, 17.8):
    for z in (1.5, 5.7, 9.6):
        win(x, 20.0, z, 1.3, 2.2, (0, -1))
for y in (12.6, 16.6):
    for z in (1.5, 6.0, 10.3):
        win(20.0, y, z, 1.3, 2.3, (-1, 0))
for name, (cx, cy, w, d, z, rise) in {'mainRoof': (-1.5, 5.0, 62.0, 9.0, H1, 2.8), 'westRoof': (-28.0, 18.0, 10.8, 16.8, 14.0, 3.0),
                                      'eastRoof': (25.0, 18.0, 10.8, 16.8, 14.0, 3.0), 'northRoof': (-1.5, 23.0, 44.0, 6.8, 13.0, 2.4),
                                      'linkRoof': (31.25, 9.0, 4.3, 6.8, 11.0, 1.6)}.items():
    c = P(cx, cy, z)
    hip_roof(name, M['mcRoof'], c.x, c.y, c.z, w * S, d * S, rise * S, over=0.0)

# ------------------------------------------------------------------ the square: paving to the edge, the ramparts, cannons, cannonballs, lamps
pts = [(1.488 * math.cos(2 * math.pi * k / 160), 1.488 * math.sin(2 * math.pi * k / 160)) for k in range(160)]
slab('square', M['mcPave'], pts, G, Z0 + 0.05 * S, margin=0.004)
RW = RC - 1.6
steps = 36
for k in range(steps):
    a0, a1 = math.radians(150.0 + 105.0 * k / steps), math.radians(150.0 + 105.0 * (k + 1) / steps)
    am = (a0 + a1) / 2
    x, y = CX0 + RW * math.cos(am), CY0 + RW * math.sin(am)
    chord = 2 * RW * math.sin((a1 - a0) / 2) + 0.05
    rbox(WALL2, x, y, am + math.pi / 2, chord, 0.7, -0.1, 1.1)
    if k % 2 == 0:
        rbox(WALL2, x, y, am + math.pi / 2, chord * 0.8, 0.7, 1.1, 1.8)


def cannon(x, y, ang, name):
    rbox(WOODB, x, y, ang, 1.8, 0.8, 0.35, 0.95)
    for s in (-1, 1):
        px, py = x + 0.45 * math.cos(ang) - s * 0.55 * math.sin(ang), y + 0.45 * math.sin(ang) + s * 0.55 * math.cos(ang)
        c = P(px, py, 0.55)
        m = Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        cylinder(f'{name}wheel{s}', M['mcCarriage'], 0.55 * S, 0.16 * S, (0, 0, -0.08 * S), segs=16, matrix=m)
    b = P(x - 0.9 * math.cos(ang), y - 0.9 * math.sin(ang), 1.15)
    m = Matrix.Translation(b) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(math.radians(84.0), 4, 'Y')
    cylinder(f'{name}barrel', M['mcCannon'], 0.3 * S, 2.8 * S, (0, 0, 0), segs=16, r2=0.21 * S, matrix=m)
    lathe(f'{name}breech', M['mcCannon'], [(0.0, -0.2 * S), (0.24 * S, -0.12 * S), (0.3 * S, 0.0)], (0, 0, 0), segs=16, matrix=m, smooth=True)


for k, a in enumerate((162.0, 198.0, 214.0, 230.0, 246.0)):
    r = RC - 5.0
    cannon(CX0 + r * math.cos(math.radians(a)), CY0 + r * math.sin(math.radians(a)), math.radians(a), f'cannon{k}')
BALLS = []
for a in (206.0, 222.0, 238.0):
    r = RC - 6.5
    bx, by = CX0 + r * math.cos(math.radians(a)), CY0 + r * math.sin(math.radians(a))
    for L in range(4):
        n = 4 - L
        for i in range(n):
            for j in range(n):
                q = P(bx + (i - (n - 1) / 2) * 0.34, by + (j - (n - 1) / 2) * 0.34, 0.2 + L * 0.27)
                BALLS.append((q.to_tuple(), 0.17 * S, 1.0))
blob_cloud('cannonballs', M['mcBall'], BALLS, subdivisions=1)
for k, (x, y) in enumerate(((-14.0, -14.0), (14.0, -14.0), (-20.0, -28.0), (20.0, -28.0))):
    cylinder(f'lamp{k}', M['iron'], 0.12 * S, 4.2 * S, P(x, y, 0.0), segs=10, r2=0.08 * S)
    box(IRON, x - 0.3, y - 0.3, x + 0.3, y + 0.3, 4.2, 5.0)
    c = P(x, y, 5.0)
    pyramid(f'lampTop{k}', M['iron'], c.x, c.y, c.z, 0.8 * S, 0.5 * S)

# ------------------------------------------------------------------ trees on the square's east side, the guards and visitors
LEAF = []
for k, (x, y) in enumerate(((31.0, -12.0), (37.0, -3.0), (27.0, -22.0))):
    if rad(x, y) > RC - 5.0:
        continue
    cylinder(f'trunk{k}', M['trunk'], 0.35 * S, 4.2 * S, P(x, y, 0.0), segs=8)
    for j in range(6):
        q = P(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), 5.8 + rng.uniform(0.0, 2.4))
        LEAF.append((q.to_tuple(), rng.uniform(1.7, 2.4) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
GUARDS = [(-7.6, -4.2), (7.6, -4.2), (-3.0, -9.0), (-1.0, -9.0), (1.0, -9.0), (3.0, -9.0)]
for k, (x, y) in enumerate(GUARDS):
    q = P(x, y, 0.05)
    person(f'guard{k}', q.x, q.y, -math.pi / 2, 'white', scale=SC, z=q.z)
for k in range(16):
    x, y = rng.uniform(-26.0, 24.0), rng.uniform(-30.0, -11.0)
    if rad(x, y) > RC - 7.0 or (abs(x) < 5.0 and y > -11.0):
        continue
    q = P(x, y, 0.05)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

# ------------------------------------------------------------------ the parts built in bulk
finish('walls', WALL, M['mcWall'], smooth_sides=False)
finish('towers', WALL2, M['mcWall2'], smooth_sides=False)
finish('trim', TRIM, M['mcTrim'], smooth_sides=False)
finish('marble', MARBLE, M['whiteMarble'], smooth_sides=False)
finish('lanterns', IRON, M['mcDark'], smooth_sides=False)
finish('carriages', WOODB, M['mcCarriage'], smooth_sides=False)
glazed('windows', WIN, M['mcTrim'], depth=0.14 * S)
windows('doors', M['mcDark'], DOORS, depth=0.3 * S)

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('monaco-palace')
