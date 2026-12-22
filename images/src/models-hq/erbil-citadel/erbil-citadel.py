# Erbil Citadel in the high-quality look (hq.py, parts.py), laid out in metres: the south rim of the oval
# tell, drawn lower than it is, and its South Gate at the top of the ramp. The gate in buff brick: the
# deep pointed arch of its passage in two orders, the glazed inscription band and the row of little
# arched windows over it, the stepped merlons along its top and the Kurdistan flag; the two round
# towers either side on their battered feet, with their slits, corbelled tops and merlons. Along the
# rim either way the unbroken wall of old brick house fronts the citadel is known for, each its own
# height, on sloping buttressed feet, with small framed windows, arched ones, and wooden oriels on
# brackets; flat roofs behind their parapets, a few houses and the mosque's minaret inside. The ramp
# climbing straight up the slope between its walls with lamps; the dry grass of the slope; at the foot
# the paved square with its lawns, the long fountain pool in its kerb, trees and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P erbil-citadel.py -- erbil-citadel-1024.png 1024 erbil-citadel.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(6000)
PL = Plan(0.0275, origin=(0.0, -2.0))
S = PL.S

M['erBrick'] = cavity(ashlar('erBrick', '#d2b077', '#a88a59', '#c8a56c', 0.6, 0.25, S), 0.025, 0.45)
M['erBrickPale'] = cavity(ashlar('erBrickPale', '#dcc192', '#b39a6c', '#d3b783', 0.6, 0.25, S), 0.025, 0.45)
M['erBrickDark'] = cavity(ashlar('erBrickDark', '#bf9c63', '#97794b', '#b59258', 0.6, 0.25, S), 0.025, 0.45)
M['erTrim'] = cavity(material('erTrim', '#e4d2ac', 0.7, vary='#d9c59c', vary_scale=14, bump=0.06, bump_scale=220), 0.02, 0.55)
M['erTile'] = material('erTile', '#2f7f8a', 0.3, vary='#3a8f99', vary_scale=40)
M['erShade'] = material('erShade', '#3a3027', 0.9)
M['erDark'] = material('erDark', '#2a2622', 0.9)
M['erGlass'] = material('erGlass', '#44515c', 0.3, vary='#4f5e6b', vary_scale=4)
M['erWood'] = cavity(material('erWood', '#6a4529', 0.7, vary='#5a3a22', vary_scale=30), 0.02, 0.5)
M['erIron'] = material('erIron', '#2e3134', 0.5, metallic=0.6)
M['erTop'] = material('erTop', '#bcb19c', 0.9, vary='#b0a58f', vary_scale=30, bump=0.2, bump_scale=300)
M['erSlope'] = material('erSlope', '#a59a5f', 0.95, vary='#958b52', vary_scale=8, bump=0.5, bump_scale=160)
M['erPave'] = ashlar('erPave', '#c4beb2', '#a29b8f', '#bab4a7', 1.0, 0.8, S)
M['erLawn'] = material('erLawn', '#6aa246', 0.9, vary='#5c933b', vary_scale=12, bump=0.3, bump_scale=200)
M['erWater'] = material('erWater', '#4c92b8', 0.06, vary='#58a0c4', vary_scale=4, coat=0.8)
M['erRamp'] = ashlar('erRamp', '#cdbf9f', '#a89a7c', '#c3b595', 0.8, 0.5, S)
M['erRed'] = material('erRed', '#c8302b', 0.6)
M['erWhite'] = material('erWhite', '#f2efe8', 0.6)
M['erGreen'] = material('erGreen', '#2f8a3f', 0.6)
M['erSun'] = material('erSun', '#f2c230', 0.5)
M['erLampGlass'] = material('erLampGlass', '#f4e7c4', 0.3)

TOP = 13.0                               # the tell's top, drawn lower than it is
YC, A, B = 40.0, 85.0, 46.0              # the rim: an ellipse about (0, YC)
SLOPE = 15.0                             # the slope's run from the rim to its foot
GY = -9.0                                # the gate's front
RY0 = -27.0                              # the ramp's foot
POOL = (-18.0, -43.0, 18.0, -38.5)
LAWNS = [(-32.0, -42.0, -24.0, -33.0), (24.0, -42.0, 32.0, -33.0)]


def rim_e(x, y):
    return math.hypot(x / A, (y - YC) / B)


def height(x, y):
    e = rim_e(x, y)
    if e <= 1.0:
        return TOP
    d = math.hypot(x, y - YC) * (1.0 - 1.0 / e)
    s = min(1.0, d / SLOPE)
    return TOP * (1.0 - s) ** 1.5


# ------------------------------------------------------------------ the ground: the tell's top, its slope, the square at its foot
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if rim_e(X, Y) <= 1.0:
        return 0
    if z / S > 0.08:
        return 1
    x0, y0, x1, y1 = POOL
    if x0 < X < x1 and y0 < Y < y1:
        return 4
    if any(a < X < b and c < Y < d for a, c, b, d in LAWNS):
        return 3
    return 2


land = ground_tile(lambda x, y: height(*plan_of(x, y)) * S, [M['erTop'], M['erSlope'], M['erPave'], M['erLawn'], M['erWater']], pick, rings=360, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
x0, y0, x1, y1 = POOL
K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.3, 0.45, 0.5)                 # the pool's kerb
for a, c, b, d in LAWNS:
    K.band('trim', [(a, c), (b, c), (b, d), (a, d)], -0.1, 0.25, 0.25)


def rim_point(phi):
    return A * math.cos(phi), YC + B * math.sin(phi)


def rim_normal(x, y):
    nx, ny = x / A ** 2, (y - YC) / B ** 2
    n = math.hypot(nx, ny)
    return nx / n, ny / n


# ------------------------------------------------------------------ the wall of house fronts along the rim
def house_front(p0, p1, h, depth, set_back, oriel, arched):
    """A house on the rim from p0 to p1 (outer corners): its front set back a little, the sloping
    buttressed foot down the slope, its windows, a wooden oriel on brackets, and the parapet."""
    (ax, ay), (bx, by) = p0, p1
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length                     # outward, as the rim runs anticlockwise
    ax, ay, bx, by = ax - nx * set_back, ay - ny * set_back, bx - nx * set_back, by - ny * set_back
    poly = [(ax, ay), (bx, by), (bx - nx * depth, by - ny * depth), (ax - nx * depth, ay - ny * depth)]
    K.solid(rng.choice(('brick', 'brick', 'brickPale')), poly, TOP - 5.0, TOP + h)
    zt = TOP + h
    K.band('brickDark', offset_outline(poly, -0.35), zt - 0.1, zt + 0.7, 0.35)
    K.band('trim', poly, zt - 0.6, zt - 0.25, 0.15)
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    K.side_prism('brickDark', cx, cy, nx, ny, length - 0.2, [(-0.3, TOP - 5.0), (2.4, TOP - 5.0), (0.25, TOP + 1.6), (-0.3, TOP + 1.6)])
    floors = [TOP + 2.6 + 3.2 * f for f in range(max(1, int((h - 1.5) / 3.2)))]
    n = max(1, int(length / 3.0))
    tx, ty = (bx - ax) / length, (by - ay) / length
    for f, z in enumerate(floors):
        for k in range(n):
            t = (k + 0.5) / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            if oriel and f == len(floors) - 1 and k == n // 2:
                continue
            if rng.random() < 0.25:
                continue
            K.window(px, py, z, 0.9, 1.7 if arched else 1.5, nx, ny, shape='round' if arched else 'rect', frame='trim', glass='glass', sill=True,
                     bars=not arched, depth=0.25)
    if oriel and len(floors) > 1:
        z = floors[-1] - 0.6
        u = length * (n // 2 + 0.5) / n
        px, py = ax + tx * u, ay + ty * u
        K.side_prism('wood', px, py, nx, ny, 2.8, [(-0.2, z), (1.0, z), (1.0, z + 2.6), (-0.2, z + 2.6)])
        K.side_prism('wood', px, py, nx, ny, 3.1, [(-0.2, z + 2.6), (1.25, z + 2.6), (1.25, z + 2.85), (-0.2, z + 2.85)])
        for u in (-1.1, 1.1):
            K.side_prism('wood', px + tx * u, py + ty * u, nx, ny, 0.18, [(-0.1, z - 1.0), (0.1, z - 1.0), (0.9, z), (-0.1, z)])
        for u in (-0.75, 0.0, 0.75):
            K.window(px + nx * 1.0 + tx * u, py + ny * 1.0 + ty * u, z + 0.7, 0.5, 1.4, nx, ny, shape='rect', frame='wood', glass='glass', sill=False, bars=False,
                     depth=0.15)


def rim_run(phi0, phi1, sign):
    """Houses along the rim from the angle phi0 outward to phi1."""
    phi = phi0
    while (phi1 - phi) * sign > 0:
        x, y = rim_point(phi)
        step = rng.uniform(6.0, 9.0) / math.hypot(A * math.sin(phi), B * math.cos(phi))
        nphi = phi + step * sign
        if (nphi - phi1) * sign > 0:
            break
        p0, p1 = rim_point(phi), rim_point(nphi)
        if sign < 0:
            p0, p1 = p1, p0
        if max(PL.r(*p) for p in (p0, p1)) < PL.reach - 2.5:
            house_front(p0, p1, rng.choice((6.5, 7.5, 8.5, 9.5, 10.5)), 9.0, rng.uniform(0.0, 0.7), rng.random() < 0.45, rng.random() < 0.3)
        phi = nphi


rim_run(-math.pi / 2 + 0.135, 0.2, 1)
rim_run(-math.pi / 2 - 0.135, -math.pi - 0.2, -1)

# ------------------------------------------------------------------ the South Gate and its two round towers
GW, GB = 6.5, 3.0                        # the gate block's half width and its back
GH = TOP + 12.0
GATE = [(-GW, GY), (GW, GY), (GW, GB), (-GW, GB)]
K.box('brick', -GW, GY, GW, GB, TOP - 7.0, GH)
K.side_prism('brickDark', 0.0, GY, 0.0, -1.0, 2 * GW, [(-0.3, TOP - 7.0), (2.0, TOP - 7.0), (0.3, TOP - 0.2), (-0.3, TOP - 0.2)])
K.string_course('trim', GATE, TOP + 9.0, out=0.25, h=0.4)
K.cornice('trim', GATE, GH - 0.2, out=0.6, h=0.8)
K.portal(0.0, GY, TOP, 5.0, 8.0, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='brickDark', door='shade', step=0.5)
K.relief('tile', 0.0, GY, 0.0, -1.0, -0.1, 0.18, [(-4.6, TOP + 9.7), (4.6, TOP + 9.7), (4.6, TOP + 10.6), (-4.6, TOP + 10.6)])
K.relief('trim', 0.0, GY, 0.0, -1.0, -0.1, 0.14, [(-4.9, TOP + 9.5), (4.9, TOP + 9.5), (4.9, TOP + 10.8), (-4.9, TOP + 10.8)])
for u in (-3.4, 3.4):
    K.window(u, GY, TOP + 4.4, 0.8, 2.4, 0.0, -1.0, shape='pointed', frame='trim', glass='dark', sill=True, bars=False, depth=0.3)
K.merlons([(-GW, GY + 0.35), (GW, GY + 0.35), (GW, GB - 0.35), (-GW, GB - 0.35)], GH - 0.2, closed=True, w=1.0, h=1.3, step=1.8, depth=0.6, role='brick', caps='brickDark')
for sx in (-1, 1):
    tx, ty = sx * (GW + 1.8), GY + 3.2
    lathe(f'towerFoot{sx}', M['erBrickDark'], [(5.4 * S, 0.0), (4.1 * S, 7.6 * S), (0.0, 7.6 * S)], PL.p(tx, ty, TOP - 7.5), segs=40)
    lathe(f'tower{sx}', M['erBrick'], [(4.0 * S, 0.0), (4.0 * S, (GH + 1.4 - TOP) * S), (0.0, (GH + 1.4 - TOP) * S)], PL.p(tx, ty, TOP), segs=40)
    lathe(f'towerCourse{sx}', M['erTrim'], [(4.15 * S, 0.0), (4.15 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(tx, ty, TOP + 8.8), segs=40)
    lathe(f'towerCorbel{sx}', M['erTrim'], [(4.0 * S, 0.0), (4.5 * S, 0.7 * S), (4.5 * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(tx, ty, GH + 0.6), segs=40)
    for j in range(20):
        a = 2 * math.pi * (j + 0.5) / 20
        if math.sin(a) < 0.4:
            K.opening('shade', tx + 4.42 * math.cos(a), ty + 4.42 * math.sin(a), GH + 0.72, 0.45, 0.4, math.cos(a), math.sin(a), 'rect', 0.15)
    ring = [(tx + 4.1 * math.cos(2 * math.pi * k / 16), ty + 4.1 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    K.merlons(ring, GH + 1.55, closed=True, w=1.0, h=1.3, step=1.5, depth=0.6, role='brick', caps='brickDark')
    for a in (-2.2, -1.57, -0.9, 3.0, 0.2):
        ca, sa = math.cos(a), math.sin(a)
        K.opening('shade', tx + 4.0 * ca, ty + 4.0 * sa, TOP + 3.2, 0.3, 1.6, ca, sa, 'rect', 0.3)
        K.window(tx + 4.0 * ca, ty + 4.0 * sa, TOP + 10.2, 0.7, 1.4, ca, sa, shape='round', frame='trim', glass='dark', sill=True, bars=False, depth=0.3)

# the flag of Kurdistan over the gate
cylinder('flagPole', M['erIron'], 0.1 * S, 8.0 * S, PL.p(0.0, -3.0, GH - 0.2), segs=8)
for stripe, z in (('red', GH + 6.6), ('white', GH + 5.6), ('green', GH + 4.6)):
    K.box(stripe, 0.12, -3.05, 4.6, -2.95, z - 1.0, z)
lathe('flagSun', M['erSun'], [(0.42 * S, 0.0), (0.42 * S, 0.14 * S), (0.0, 0.14 * S)], (0, 0, 0), segs=21,
      matrix=Matrix.Translation(PL.p(2.36, -3.0, GH + 5.1)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))

# ------------------------------------------------------------------ the ramp up the slope between its walls
RW = 4.0


def ramp(role, xa, xb, ya, yb, za, zb, bottom_a, bottom_b):
    """A solid from y = ya to yb, xa to xb wide, its top sloping from za to zb and its bottom from
    bottom_a to bottom_b."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, ya, z)) for x, z in ((xa, bottom_a), (xb, bottom_a), (xb, za), (xa, za))],
              [bm.verts.new(PL.p(x, yb, z)) for x, z in ((xa, bottom_b), (xb, bottom_b), (xb, zb), (xa, zb))])


ramp('ramp', -RW, RW, RY0, GY + 0.3, 0.12, TOP + 0.05, -0.5, -0.5)
for sx in (-1, 1):
    xa, xb = sorted((sx * RW, sx * (RW + 0.6)))
    ramp('brick', xa, xb, RY0, GY + 0.2, 1.0, TOP + 1.0, -0.5, -0.5)
    ramp('trim', xa - 0.1, xb + 0.1, RY0, GY + 0.2, 1.15, TOP + 1.15, 0.9, TOP + 0.9)
    for k in range(3):
        t = (k + 0.5) / 3
        K.lamp(sx * (RW + 0.3), RY0 + (GY - RY0) * t, TOP * t + 4.6, 'iron')
for k in range(int((GY - RY0) / 0.9)):                                     # its steps, low treads up the slope
    y = RY0 + 0.9 * k + 0.45
    z = 0.12 + (TOP - 0.07) * (y - RY0) / (GY + 0.3 - RY0)
    K.box('trim', -RW + 0.05, y - 0.06, RW - 0.05, y + 0.06, z - 0.1, z + 0.06)

# ------------------------------------------------------------------ inside the rim: a few houses and the mosque's minaret
INSIDE = []
for gx in range(-6, 7):
    for gy in range(0, 6):
        hx0, hy0 = gx * 10.0 - 4.0 + rng.uniform(-0.8, 0.8), 12.0 + gy * 10.0 + rng.uniform(-0.8, 0.8)
        hx1, hy1 = hx0 + rng.uniform(6.5, 8.5), hy0 + rng.uniform(6.5, 8.5)
        corners = ((hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1))
        if gx == 0 or max(rim_e(x, y) for x, y in corners) > 0.86 or max(PL.r(x, y) for x, y in corners) > PL.reach - 3.0:
            continue
        if math.hypot((hx0 + hx1) / 2 - 12.0, (hy0 + hy1) / 2 - 26.0) < 7.0 or rng.random() < 0.2:
            continue
        INSIDE.append((hx0, hy0, hx1, hy1, rng.choice((5.5, 6.5, 7.5))))
for hx0, hy0, hx1, hy1, h in INSIDE:
    poly = [(hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1)]
    K.box(rng.choice(('brick', 'brickPale')), hx0, hy0, hx1, hy1, TOP - 0.3, TOP + h)
    K.band('brickDark', offset_outline(poly, -0.35), TOP + h - 0.1, TOP + h + 0.6, 0.35)
    for k in range(int((hx1 - hx0) / 3.0)):
        K.window(hx0 + 1.5 + 3.0 * k, hy0, TOP + 2.6, 0.9, 1.4, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
MX, MY = 12.0, 26.0
lathe('minaretFoot', M['erBrickDark'], [(2.2 * S, 0.0), (2.2 * S, 4.0 * S), (1.6 * S, 4.6 * S), (0.0, 4.6 * S)], PL.p(MX, MY, TOP - 0.2), segs=8)
lathe('minaret', M['erBrick'], [(1.45 * S, 0.0), (1.3 * S, 13.0 * S), (0.0, 13.0 * S)], PL.p(MX, MY, TOP + 4.4), segs=16)
lathe('minaretBalcony', M['erTrim'], [(1.3 * S, 0.0), (2.2 * S, 0.8 * S), (2.2 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(MX, MY, TOP + 13.2), segs=16)
lathe('minaretTop', M['erBrick'], [(1.0 * S, 0.0), (1.0 * S, 2.4 * S), (0.0, 2.4 * S)], PL.p(MX, MY, TOP + 14.8), segs=12)
lathe('minaretCap', M['erTile'], [(1.25 * S, 0.0), (1.1 * S, 0.9 * S), (0.5 * S, 2.2 * S), (0.0, 2.8 * S)], PL.p(MX, MY, TOP + 17.2), segs=16, smooth=True)

# ------------------------------------------------------------------ trees, lamps and people on the square
for k, (x, y) in enumerate(((-28.0, -37.5), (28.0, -37.5), (-36.0, -28.0), (36.0, -28.0), (-22.0, -24.0), (22.0, -24.0), (-44.0, -22.0), (44.0, -22.0))):
    if PL.r(x, y) < PL.reach - 4.5:
        c = PL.p(x, y, 0.0)
        tree(f'tree{k}', c.x, c.y, h=7.5 * S, r=3.2 * S, mat='leaf', z=c.z)
for x in (-24.0, -12.0, 12.0, 24.0):
    K.lamp(x, -31.0, 4.2, 'iron')
spots = [(rng.uniform(-30.0, 30.0), rng.uniform(-36.0, -28.0)) for _ in range(12)] + [(rng.uniform(-20.0, 20.0), rng.uniform(-48.0, -44.5)) for _ in range(6)]
ramp_people = [(rng.uniform(-2.5, 2.5), y, 0.12 + (TOP - 0.07) * (y - RY0) / (GY + 0.3 - RY0) + 0.06) for y in (-24.0, -19.5, -15.0, -12.0)]
K.people(spots + ramp_people + [(rng.uniform(-10.0, 10.0), rng.uniform(5.0, 10.0), TOP) for _ in range(4)], PL.people_scale(), seed=6000)
K.build({'brick': M['erBrick'], 'brickPale': M['erBrickPale'], 'brickDark': M['erBrickDark'], 'trim': M['erTrim'], 'tile': M['erTile'], 'shade': M['erShade'], 'dark': M['erDark'],
         'glass': M['erGlass'], 'wood': M['erWood'], 'iron': M['erIron'], 'ramp': M['erRamp'], 'red': M['erRed'], 'white': M['erWhite'], 'green': M['erGreen'],
         'lampGlass': M['erLampGlass']})

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('erbil-citadel')
