# Røros in the high-quality look (hq.py, parts.py), laid out in metres: Bergstadens Ziir, the mining
# town's white stone church of 1784, standing for it. Its long body with chamfered corners, plinth and
# corner pilasters, the lower and upper rows of round-arched windows in their frames for the galleries
# inside, pilaster strips between the bays, the cornice and the broken mansard roof of dark slate with
# its dormers; the side door in its pedimented surround. The west tower: its stone stages with quoins and
# string courses, the main door, the clock faces, the arched belfry openings with louvres and the
# cornice; the black Baroque helm over it, a bell-shaped cap, the open lantern on its posts, a second cap
# and the spire with its gilt ball and vane. The churchyard round it: the lawn, the gravel paths and the
# road, rows of gravestones and iron crosses, the stone wall with its coping and the gates, birches, and
# the dark slag heaps of the copper works behind.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P roros.py -- roros-1024.png 1024 roros.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1784)
PL = Plan(0.039, origin=(-4.0, 1.0))
S = PL.S
L, W, C = 20.0, 11.0, 4.0     # the body's half length and half width, its corners' chamfer
WH = 13.0                     # its walls' height
TX0, TX1, TW = -L - 8.5, -L + 0.5, 4.25   # the tower's west and east faces and half its width
TH = 27.0                     # the stone tower's top

M['roWall'] = cavity(material('roWall', '#f3f0e8', 0.7, vary='#e9e5da', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.5)
M['roTrim'] = cavity(material('roTrim', '#c9c4b6', 0.7, vary='#bdb8aa', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.5)
M['roSlate'] = cavity(banded(material('roSlate', '#45484c', 0.7, vary='#3b3e42', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['roHelm'] = cavity(material('roHelm', '#36383d', 0.55, vary='#35363a', vary_scale=10, bump=0.05, bump_scale=160), 0.02, 0.5)
M['roStone'] = cavity(rubble('roStone', '#8e8a82', '#6d6a64', 0.7, 0.4, S, vary='#9a958c'), 0.03, 0.45)
M['roShade'] = material('roShade', '#2f2b27', 0.85)
M['roLantern'] = material('roLantern', '#5b544c', 0.85)
M['roGlass'] = material('roGlass', '#43505a', 0.3, vary='#4f5d68', vary_scale=4)
M['roDoor'] = material('roDoor', '#6a3b26', 0.7, vary='#5b3220', vary_scale=30)
M['roClock'] = material('roClock', '#f7f3e6', 0.4)
M['roIron'] = material('roIron', '#2e3134', 0.5, metallic=0.6)
M['roGrave'] = material('roGrave', '#8d8a85', 0.7, vary='#7d7a75', vary_scale=20, bump=0.1, bump_scale=200)
M['roLawn'] = material('roLawn', '#77a24f', 0.9, vary='#699244', vary_scale=12, bump=0.3, bump_scale=200)
M['roGravel'] = material('roGravel', '#c9bfa9', 0.95, vary='#bdb39c', vary_scale=60, bump=0.3, bump_scale=300)
M['roRoad'] = material('roRoad', '#a49a88', 0.9, vary='#968c7a', vary_scale=40, bump=0.2, bump_scale=300)
M['roSlag'] = cavity(material('roSlag', '#4b4846', 0.9, vary='#3c3a39', vary_scale=8, bump=0.6, bump_scale=80), 0.04, 0.4)
M['roBirch'] = material('roBirch', '#e8e4da', 0.7)


# ------------------------------------------------------------------ the ground: the churchyard's lawn and paths, the road, the slag heaps behind
YARD = (-34.0, -18.0, 25.0, 18.0)          # the churchyard wall's corners


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def heap(x, y):
    """The slag heaps beyond the churchyard, kept low."""
    h = 0.0
    for hx, hy, r, top in ((-12.0, 28.0, 7.5, 3.2), (9.0, 27.0, 6.5, 2.6)):
        d = math.hypot(x - hx, (y - hy) * 1.2) / r
        if d < 1.0:
            h = max(h, top * (1 - d * d) ** 0.8)
    return h


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z / S > 0.15:
        return 3
    x0, y0, x1, y1 = YARD
    if Y < y0 - 2.0:
        return 2 if Y < y0 - 5.0 else 0
    if not (x0 < X < x1 and y0 < Y < y1):
        return 0
    if abs(Y + 1.0) < 1.4 and X < TX0 or abs(X) < 1.4 and Y < -W:
        return 1
    if abs(Y) < W + 2.0 and -L - 2.0 < X < L + 2.0 or TX0 - 2.0 < X < TX1 and abs(Y) < TW + 2.0:
        return 1
    return 0


land = ground_tile(lambda x, y: heap(*plan_of(x, y)) * S, [M['roLawn'], M['roGravel'], M['roRoad'], M['roSlag']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the church's body: chamfered corners, two rows of round-arched windows, pilasters
BODY = [(-L + C, -W), (L - C, -W), (L, -W + C), (L, W - C), (L - C, W), (-L + C, W), (-L, W - C), (-L, -W + C)]
K.solid('wall', BODY, -0.2, WH)
K.band('trim', BODY, -0.2, 0.9, 0.3)
K.band('trim', BODY, 0.88, 1.05, 0.15)
K.string_course('trim', BODY, 5.6, out=0.15, h=0.3)
K.cornice('trim', BODY, WH, out=0.8, h=0.9)
for k in range(8):                                                        # the corner pilasters
    (ax, ay), (bx, by) = BODY[k], BODY[(k + 1) % 8]
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    for t in (0.0, 1.0):
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        u = 0.55 if t == 0.0 else -0.55
        K.relief('trim', px + (bx - ax) / length * u, py + (by - ay) / length * u, nx, ny, -0.2, 0.25, [(-0.55, 0.9), (0.55, 0.9), (0.55, WH - 0.9), (-0.55, WH - 0.9)])
    if length > 10.0:
        bays = 6
        for j in range(bays):
            t = (j + 0.5) / bays
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if j in (2, 3) and ny < 0:
                continue
            K.window(x, y, 1.9, 1.5, 2.4, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=True)
            K.window(x, y, 6.6, 1.9, 4.6, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=True)
        for j in range(1, bays):
            if j == 3 and ny < 0:
                continue
            t = j / bays
            K.relief('trim', ax + (bx - ax) * t, ay + (by - ay) * t, nx, ny, -0.2, 0.18, [(-0.4, 0.9), (0.4, 0.9), (0.4, WH - 0.9), (-0.4, WH - 0.9)])
    elif abs(nx) < 0.99 or bx > 0:
        x, y = (ax + bx) / 2, (ay + by) / 2
        K.window(x, y, 1.9, 1.4, 2.4, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=True)
        K.window(x, y, 6.6, 1.7, 4.6, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=True)
K.relief('trim', 0.0, -W, 0.0, -1.0, -0.2, 0.3, [(-3.4, 0.9), (3.4, 0.9), (3.4, 9.2), (-3.4, 9.2)])            # the side door's surround
K.portal(0.0, -W - 0.3, 0.0, 2.2, 3.8, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='wall', door='door', step=0.4)
K.window(0.0, -W - 0.3, 5.4, 2.0, 3.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=True)
K.pediment(-3.7, -W - 0.3, 3.7, -W - 0.3, 9.2, 2.2, out=0.5, role='trim', fill='wall')

# ------------------------------------------------------------------ the broken mansard roof of slate, its dormers
LOW = offset_outline(BODY, 0.7)
UP = offset_outline(BODY, -3.6)
ZB, ZM, ZR = WH - 0.1, WH + 4.2, WH + 7.6
bm = K.bm('slate')
lo = [bm.verts.new(PL.p(x, y, ZB)) for x, y in LOW]
up = [bm.verts.new(PL.p(x, y, ZM)) for x, y in UP]
for k in range(8):
    j = (k + 1) % 8
    bm.faces.new((lo[k], lo[j], up[j], up[k]))
bm.faces.new(list(reversed(lo)))
ridge = {s: bm.verts.new(PL.p(s * (L - 3.6 - (W - 3.6)), 0.0, ZR)) for s in (-1, 1)}
for k in range(8):
    j = (k + 1) % 8
    a, b = ridge[1 if UP[k][0] > 0 else -1], ridge[1 if UP[j][0] > 0 else -1]
    bm.faces.new([up[k], up[j], b] if a is b else [up[k], up[j], b, a])
K.band('trim', UP, ZM - 0.15, ZM + 0.1, 0.25)
for s in (-1, 1):
    for x in (-10.0, 0.0, 10.0):
        y = s * (W - 1.6)
        K.dormer(x, y, ZB + 1.4, 1.4, 1.5, 0.0, float(s), wall='wall', roof='slate', glass='glass', out=1.2)

# ------------------------------------------------------------------ the west tower: quoins, string courses, door, clocks, belfry, cornice
TOW = [(TX0, -TW), (TX1, -TW), (TX1, TW), (TX0, TW)]
K.box('wall', TX0, -TW, TX1, TW, -0.2, TH)
K.band('trim', TOW, -0.2, 0.95, 0.3)
for z in (9.5, 18.5):
    K.string_course('trim', TOW, z, out=0.25, h=0.4)
K.cornice('trim', TOW, TH, out=0.8, h=1.0)
for x, y in TOW:                                                          # quoins up its corners
    sx, sy = (1 if x > -L - 4.0 else -1), (1 if y > 0 else -1)
    for k in range(int(TH / 1.1)):
        z = 1.0 + k * 1.1
        if z + 0.55 > TH - 1.0:
            break
        long_x = k % 2 == 0
        K.box('trim', x - sx * (1.3 if long_x else 0.8), y - sy * (0.8 if long_x else 1.3), x + sx * 0.08, y + sy * 0.08, z, z + 0.55)
for cx, cy, nx, ny in ((TX0, 0.0, -1.0, 0.0), (-L - 4.0, -TW, 0.0, -1.0), (-L - 4.0, TW, 0.0, 1.0)):
    K.window(cx, cy, 11.0, 1.3, 2.6, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=True)
    K.window(cx, cy, 19.6, 2.0, 3.6, nx, ny, shape='round', frame='trim', glass='dark', sill=True, bars=False)
    for j in range(5):
        K.opening('trim', cx, cy, 19.9 + j * 0.6, 1.9, 0.12, nx, ny, 'rect', 0.38)
    c = PL.p(cx + nx * 0.25, cy + ny * 0.25, 24.8)
    rot = Matrix.Rotation(math.atan2(ny, nx) - math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cylinder(f'clockRim{cx:.0f}{cy:.0f}', M['roHelm'], 1.45 * S, 0.3 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(c) @ rot)
    face = c + Vector((nx, ny, 0)) * 0.12 * S
    cylinder(f'clockFace{cx:.0f}{cy:.0f}', M['roClock'], 1.25 * S, 0.3 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(face) @ rot)
    hub = face + Vector((nx, ny, 0)) * 0.2 * S
    for ang, ln in ((0.5, 0.95), (2.6, 0.7)):
        tip = hub + (Vector((-ny, nx, 0)) * math.sin(ang) + Vector((0, 0, 1)) * math.cos(ang)) * ln * S
        bar(f'hand{cx:.0f}{cy:.0f}{ang:.1f}', M['roHelm'], hub, tip, 0.1 * S)
K.portal(TX0, 0.0, 0.0, 2.4, 4.2, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='wall', door='door', step=0.4)
K.pediment(TX0, 2.3, TX0, -2.3, 5.6, 1.4, out=0.6, role='trim', fill='wall')
K.window(TX0, 0.0, 6.6, 1.2, 1.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)

# ------------------------------------------------------------------ the black Baroque helm: bell-shaped cap, open lantern, second cap, spire
HX = -L - 4.0
bell = [(4.0, 0.0), (4.0, 0.4), (3.7, 1.4), (2.9, 2.8), (2.2, 4.0), (1.9, 4.9), (2.1, 5.3), (2.1, 5.6), (0.0, 5.6)]
lathe('helmBell', M['roHelm'], [(r / math.cos(math.pi / 8) * S, z * S) for r, z in bell], (0, 0, 0), segs=8,
      matrix=Matrix.Translation(PL.p(HX, 0.0, TH)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
LZ0, LZ1 = TH + 5.6, TH + 9.4
for k in range(8):                                                        # the lantern's posts and arches
    a = 2 * math.pi * k / 8
    x, y = HX + 1.8 * math.cos(a), 1.8 * math.sin(a)
    K.box('helm', x - 0.2, y - 0.2, x + 0.2, y + 0.2, LZ0, LZ1)
lathe('lanternCore', M['roLantern'], [(1.55 * S, 0.0), (1.55 * S, (LZ1 - LZ0) * S)], PL.p(HX, 0.0, LZ0), segs=8)
lathe('lanternRail', M['roHelm'], [(2.25 * S, 0.0), (2.25 * S, 0.9 * S), (2.1 * S, 0.9 * S), (2.1 * S, 0.05 * S), (0.0, 0.05 * S)], PL.p(HX, 0.0, LZ0), segs=8)
lathe('lanternTop', M['roHelm'], [(2.3 * S, 0.0), (2.3 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(HX, 0.0, LZ1), segs=8)
cap = [(2.1, 0.0), (1.9, 0.7), (1.2, 1.6), (0.75, 2.4), (0.9, 2.7), (0.9, 3.0), (0.0, 3.0)]
lathe('helmCap', M['roHelm'], [(r * S, z * S) for r, z in cap], PL.p(HX, 0.0, LZ1 + 0.5), segs=8)
SZ = LZ1 + 3.5
lathe('helmSpire', M['roHelm'], [(0.7 * S, 0.0), (0.0, 7.0 * S)], PL.p(HX, 0.0, SZ), segs=8)
lathe('helmBall', M['gold'], [(0.0, 0.0), (0.5 * S, 0.25 * S), (0.5 * S, 0.7 * S), (0.0, 1.0 * S)], PL.p(HX, 0.0, SZ + 4.4), segs=12, smooth=True)
cylinder('helmRod', M['roIron'], 0.07 * S, 4.0 * S, PL.p(HX, 0.0, SZ + 5.2), segs=6)
bar('helmVane', M['gold'], PL.p(HX, 0.0, SZ + 8.4), PL.p(HX + 1.4, 0.0, SZ + 8.4), 0.45 * S)

# ------------------------------------------------------------------ the churchyard: its wall and gate, gravestones, crosses, birches; people
x0, y0, x1, y1 = YARD


def wall(ax, ay, bx, by, dz):
    """A stretch of the stone wall with its coping, lifted dz so no two stretches' tops lie on each other at a corner."""
    a = math.atan2(by - ay, bx - ax)
    length = math.hypot(bx - ax, by - ay)
    K.turned_box('stone', (ax + bx) / 2, (ay + by) / 2, length + 0.7, 0.7, -0.2, 1.2 + dz, a)
    K.turned_box('trim', (ax + bx) / 2, (ay + by) / 2, length + 0.9, 0.9, 1.2 + dz, 1.4 + dz, a)


def gate(ax, ay, bx, by, name):
    """A gate: two plastered posts with stone caps and balls, its two iron leaves between them."""
    for k, (x, y) in enumerate(((ax, ay), (bx, by))):
        K.box('wall', x - 0.5, y - 0.5, x + 0.5, y + 0.5, -0.2, 2.4)
        K.box('trim', x - 0.6, y - 0.6, x + 0.6, y + 0.6, 2.4, 2.65)
        lathe(f'{name}Ball{k}', M['roTrim'], [(0.0, 0.0), (0.35 * S, 0.2 * S), (0.35 * S, 0.5 * S), (0.0, 0.7 * S)], PL.p(x, y, 2.65), segs=12, smooth=True)
    a = math.atan2(by - ay, bx - ax)
    leaf = math.hypot(bx - ax, by - ay) / 2 - 0.6
    for t in (0.27, 0.73):
        K.turned_box('iron', ax + (bx - ax) * t, ay + (by - ay) * t, leaf, 0.1, 0.1, 1.3, a)


for a, b in (((x0, y0), (-3.0, y0)), ((3.0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, 1.5)), ((x0, -3.5), (x0, y0))):
    wall(*a, *b, 0.05 if a[0] == b[0] else 0.0)                         # the stretches along y a hair higher
gate(-3.0, y0, 3.0, y0, 'southGate')
gate(x0, -3.5, x0, 1.5, 'westGate')
for k in range(70):
    gx, gy = rng.uniform(x0 + 2.0, x1 - 2.0), rng.uniform(y0 + 2.0, y1 - 2.0)
    if abs(gy) < W + 3.0 and -L - 3.0 < gx < L + 3.0 or TX0 - 3.0 < gx < TX1 and abs(gy) < TW + 3.0 or abs(gy + 1.0) < 2.5 or abs(gx) < 2.5 and gy < 0:
        continue
    gx, gy = round(gx / 2.6) * 2.6, round(gy / 3.0) * 3.0
    if rng.random() < 0.7:
        K.box('grave', gx - 0.45, gy - 0.1, gx + 0.45, gy + 0.1, -0.1, 0.9)
        K.blob('grave', gx, gy, 0.9, 0.45, 0.25)
    else:
        K.box('iron', gx - 0.05, gy - 0.05, gx + 0.05, gy + 0.05, -0.1, 1.2)
        K.box('iron', gx - 0.35, gy - 0.05, gx + 0.35, gy + 0.05, 0.85, 0.95)
for k, (x, y) in enumerate(((-31.0, -15.0), (21.0, -15.0), (-31.0, 15.0), (21.0, 15.0), (10.0, 15.5))):
    c = PL.p(x, y, 0.0)
    cylinder(f'birchTrunk{k}', M['roBirch'], 0.22 * S, 5.0 * S, c, segs=8, r2=0.12 * S)
    tree(f'birch{k}', c.x, c.y, h=9.0 * S, r=2.8 * S, mat='leaf', z=c.z)
spots = [(rng.uniform(-30.0, 22.0), rng.uniform(-29.0, -23.0)) for _ in range(9)] + [(rng.uniform(-33.0, -30.0), rng.uniform(-2.0, 0.0)) for _ in range(3)]
spots += [(rng.uniform(-1.0, 1.0), rng.uniform(-20.0, -13.0)) for _ in range(3)]
K.people(spots, PL.people_scale(), seed=1784)
K.build({'wall': M['roWall'], 'trim': M['roTrim'], 'slate': M['roSlate'], 'helm': M['roHelm'], 'iron': M['roIron'], 'stone': M['roStone'],
         'shade': M['roShade'], 'dark': M['roShade'], 'glass': M['roGlass'], 'door': M['roDoor'], 'grave': M['roGrave']})

R = Matrix.Rotation(math.radians(20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('roros')
