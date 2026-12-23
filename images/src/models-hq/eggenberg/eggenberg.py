# Schloss Eggenberg, Graz, Austria, in the high-quality look (hq.py, parts.py), laid out in metres: the
# Eggenbergs' palace of the 1620s and 30s, a square of four wings round the arcaded courtyard, built as a
# picture of the cosmos with its many windows, in pale render with stone-grey dressings under red-brown
# tiles. Its long fronts of three storeys: rows of framed windows between the string courses, those of the
# state rooms under little cornices, the deep cornice, the ring of hipped roofs; the four corner towers
# standing a storey higher under their tall pyramid roofs with gilt finials; the entrance front's middle
# bay brought forward round the portal with its columns, the balcony over it and the pediment above the
# cornice; and over the entrance the middle tower rising from the roofs, its clock, its octagon and its
# baroque onion with lantern. In the courtyard the three storeys of arcades. Before the entrance front the
# formal garden: the gravel forecourt, the parterre of lawns in clipped box with beds of lavender and white
# flowers, yew cones, the round basin and its jet on the main axis. The lawns and old trees of the park
# round about, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P eggenberg.py -- eggenberg-1024.png 1024 eggenberg.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1625)
PL = Plan(0.023, origin=(0.0, -12.0))
S = PL.S

M['egWall'] = material('egWall', '#efe7d7', 0.85, vary='#e6ddcb', vary_scale=22, bump=0.1, bump_scale=220)
M['egTrim'] = material('egTrim', '#cfc6b4', 0.7, vary='#c3baa8', vary_scale=20, bump=0.15, bump_scale=240)
M['egShade'] = material('egShade', '#d9d0be', 0.8, vary='#cec5b3', vary_scale=20, bump=0.1, bump_scale=220)
M['egTile'] = banded(material('egTile', '#8f4c37', 0.8, vary='#7f4331', vary_scale=16, bump=0.2, bump_scale=200), 'Z', 64.0, 0.25)
M['egOnion'] = material('egOnion', '#4f5560', 0.55, vary='#454b55', vary_scale=14, bump=0.12, bump_scale=200)
M['egDark'] = material('egDark', '#36322f', 0.8, vary='#2c2926', vary_scale=30)
M['egDoor'] = material('egDoor', '#5b4030', 0.7, vary='#4d3626', vary_scale=40)
M['egGlass'] = material('egGlass', '#33404f', 0.3, vary='#3d4a5b', vary_scale=8)
M['egClock'] = material('egClock', '#f2ede2', 0.5)
M['egJet'] = material('egJet', '#e4eef0', 0.2)
M['egGravel'] = material('egGravel', '#d9ccae', 0.95, vary='#ccbf9f', vary_scale=40, bump=0.3, bump_scale=380)
M['egLawn'] = material('egLawn', '#74a049', 0.95, vary='#83ac53', vary_scale=14, bump=0.3, bump_scale=200)
M['egLawn2'] = material('egLawn2', '#86b355', 0.95, vary='#93bc60', vary_scale=16, bump=0.3, bump_scale=200)
M['egCourt'] = material('egCourt', '#bdb4a4', 0.9, vary='#b0a797', vary_scale=50, bump=0.3, bump_scale=380)
M['egBox'] = material('egBox', '#3f6a30', 0.85, vary='#4a7838', vary_scale=40, bump=0.5, bump_scale=300)
M['egYew'] = material('egYew', '#36592b', 0.85, vary='#406533', vary_scale=30, bump=0.4, bump_scale=200)
M['egLavender'] = material('egLavender', '#9a8ccc', 0.9, vary='#b3a8dc', vary_scale=60, bump=0.4, bump_scale=300)
M['egWhiteBed'] = material('egWhiteBed', '#ecebe2', 0.9, vary='#d9dccb', vary_scale=60, bump=0.4, bump_scale=300)
M['egLeaf'] = material('egLeaf', '#4d7d38', 0.85, vary='#5d8c42', vary_scale=16, bump=0.45, bump_scale=120)
M['egLeaf2'] = material('egLeaf2', '#628d3e', 0.85, vary='#729a48', vary_scale=16, bump=0.45, bump_scale=120)

B, C = 36.0, 22.0                          # the wings' outer walls and the courtyard, half widths
TC, TH = 31.5, 6.0                         # the corner towers: their middles and half width
PT = (-32.0, -63.0, 32.0, -46.0)           # the parterre
PX, PY, AX = 0.0, -54.5, 7.0               # its basin on the main axis, and the gravel either side of the axis


# ------------------------------------------------------------------ the ground: lawns, gravel, the parterre, the courtyard
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X) < C and abs(Y) < C:
        return 2
    if abs(X) < B + 4.0 and -B - 9.0 < Y < B + 4.0:                               # the gravel round the palace and the forecourt
        return 1
    if PT[0] < X < PT[2] and PT[1] < Y < PT[3]:
        if abs(X) < AX or abs(X) > PT[2] - 2.0 or abs(Y - PY) < 1.5 or Y > PT[3] - 2.0 or Y < PT[1] + 2.0:
            return 1
        return 3
    if abs(X) < 2.5 and Y < PT[1]:
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['egLawn'], M['egGravel'], M['egCourt'], M['egLawn2']], pick, rings=340, segs=1000, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def side_points(x0, y0, x1, y1, n):
    """n points spread along a wall, at the middles of n equal parts."""
    return [(x0 + (x1 - x0) * (k + 0.5) / n, y0 + (y1 - y0) * (k + 0.5) / n) for k in range(n)]


def oct_lathe(name, mat, profile, x, y, z):
    """An octagonal solid of revolution about (x, y) from z, (radius, height) in metres, its faces square
    to the plan's axes."""
    b = PL.p(x, y, z)
    turn = Matrix.Translation(b) @ Matrix.Rotation(math.radians(22.5), 4, 'Z') @ Matrix.Translation(-b)
    lathe(name, mat, [(r * S, h * S) for r, h in profile], b, segs=8, matrix=turn)


def gilt_finial(name, x, y, z, h=2.6):
    lathe(f'{name}Ball', M['gold'], [(0.0, 0.0), (0.4 * S, 0.2 * S), (0.4 * S, 0.6 * S), (0.0, 0.85 * S)], PL.p(x, y, z - 0.1), segs=12, smooth=True)
    cylinder(f'{name}Spike', M['gold'], 0.08 * S, h * S, PL.p(x, y, z + 0.6), segs=6, r2=0.0)


def clock(name, x, y, z, r, nx, ny):
    """A clock's white face, dark rim and hands on a wall facing (nx, ny)."""
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    at = Matrix.Translation(PL.p(x, y, z)) @ rot
    cylinder(f'{name}Face', M['egClock'], r * S, 0.3 * S, (0, 0, 0), segs=32, matrix=at)
    annulus(f'{name}Rim', M['egDark'], r * S, (r - 0.2) * S, 0.0, 0.4 * S, segs=32, matrix=at)
    c = PL.p(x + nx * 0.36, y + ny * 0.36, z)
    bar(f'{name}Hour', M['egDark'], c, PL.p(x + nx * 0.36, y + ny * 0.36, z + r * 0.55), 0.12 * S)
    bar(f'{name}Minute', M['egDark'], c, PL.p(x + nx * 0.36 - ny * r * 0.7, y + ny * 0.36 + nx * r * 0.7, z + r * 0.2), 0.09 * S)


# ------------------------------------------------------------------ the four wings
OUT = rect(-B, -B, B, B)
for x0, y0, x1, y1 in ((-B, -B, B, -C), (-B, C, B, B), (-B, -C, -C, C), (C, -C, B, C)):
    K.box('wall', x0, y0, x1, y1, -0.2, 18.0)
K.plinth('trim', OUT, 1.0, 0.25)
for z in (6.6, 12.4):
    K.string_course('trim', OUT, z, out=0.2, h=0.3)
K.cornice('trim', OUT, 18.0, out=0.9, h=1.1)
K.cornice('trim', rect(-C, -C, C, C), 18.0, out=-0.6, h=0.9)
SIDES = ((-TC + TH, -B, TC - TH, -B, 0.0, -1.0), (B, -TC + TH, B, TC - TH, 1.0, 0.0), (TC - TH, B, -TC + TH, B, 0.0, 1.0), (-B, TC - TH, -B, -TC + TH, -1.0, 0.0))
for x0, y0, x1, y1, nx, ny in SIDES:
    for j, (x, y) in enumerate(side_points(x0, y0, x1, y1, 15)):
        if ny < 0 and 6 <= j <= 8:                                                # the middle bay of the entrance front
            continue
        K.window(x, y, 2.0, 1.3, 2.3, nx, ny, frame='trim', glass='glass', depth=0.3)
        K.window(x, y, 8.0, 1.4, 2.7, nx, ny, frame='trim', glass='glass', hood='cornice', depth=0.3)
        K.window(x, y, 13.8, 1.4, 2.5, nx, ny, frame='trim', glass='glass', depth=0.3)

# the courtyard's three storeys of arcades
for x0, y0, x1, y1, nx, ny in ((-C, C, C, C, 0.0, -1.0), (C, -C, -C, -C, 0.0, 1.0), (-C, -C, -C, C, 1.0, 0.0), (C, C, C, -C, -1.0, 0.0)):
    for x, y in side_points(x0, y0, x1, y1, 10):
        for z0 in (0.0, 6.4, 12.2):
            K.relief('trim', x, y, nx, ny, -0.1, 0.2, [(u, z0 + 0.5 + v) for u, v in K.arch_band(3.5, 4.7, 3.0, 4.4, 'round')])
            K.opening('dark', x, y, z0 + 0.5, 3.0, 4.4, nx, ny, 'round', 0.3)
            if z0:
                K.opening('trim', x, y, z0 + 0.5, 3.0, 1.0, nx, ny, 'rect', 0.4)

bm = K.bm('tile')                                                                 # the ring of roofs
rings = []
for hx, z in ((B + 1.0, 17.85), ((B + C) / 2, 25.5), (C - 0.8, 17.85)):
    rings.append([bm.verts.new(PL.p(x, y, z)) for x, y in rect(-hx, -hx, hx, hx)])
    rings.append([bm.verts.new(PL.p(x, y, z - 0.4)) for x, y in rect(-hx, -hx, hx, hx)])
ot, ob, rt, rb, it, ib = rings
for k in range(4):
    j = (k + 1) % 4
    bm.faces.new((ot[k], ot[j], rt[j], rt[k]))
    bm.faces.new((rt[k], rt[j], it[j], it[k]))
    bm.faces.new((ob[k], rb[k], rb[j], ob[j]))
    bm.faces.new((rb[k], ib[k], ib[j], rb[j]))
    bm.faces.new((ot[k], ob[k], ob[j], ot[j]))
    bm.faces.new((it[k], it[j], ib[j], ib[k]))

# the entrance front's middle bay: the portal, its columns and balcony, the pediment
K.box('wall', -4.5, -B - 0.6, 4.5, -B, -0.2, 18.0)
RIS = rect(-4.5, -B - 0.6, 4.5, -B)
for z in (6.6, 12.4):
    K.string_course('trim', RIS, z, out=0.2, h=0.3)
K.cornice('trim', RIS, 18.25, out=0.9, h=1.1)
K.pediment(-4.5, -B - 0.6, 4.5, -B - 0.6, 18.25, 3.6, out=0.6, role='trim', fill='wall')
K.prism_y('tile', -B - 0.6, -B + 6.0, [(-5.0, 18.2), (5.0, 18.2), (0.0, 22.6)])
K.portal(0.0, -B - 0.6, 0.0, 3.0, 4.8, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', door='door')
for s in (-1.0, 1.0):
    K.box('trim', s * 2.9 - 0.55, -B - 1.95, s * 2.9 + 0.55, -B - 0.85, -0.2, 0.8)
    cylinder(f'portalColumn{s:+.0f}', M['egTrim'], 0.36 * S, 5.4 * S, PL.p(s * 2.9, -B - 1.4, 0.8), segs=14)
    K.box('trim', s * 2.9 - 0.55, -B - 1.95, s * 2.9 + 0.55, -B - 0.85, 6.2, 6.4)
    for z in (8.0, 13.8):
        K.window(s * 2.6, -B - 0.6, z, 1.3, 2.6, 0.0, -1.0, frame='trim', glass='glass', depth=0.3)
K.box('trim', -3.8, -B - 2.3, 3.8, -B - 0.6, 6.4, 6.9)
K.parapet([(-3.55, -B - 0.75), (-3.55, -B - 2.05), (3.55, -B - 2.05), (3.55, -B - 0.75)], 6.9, h=1.0, spacing=0.4, role='trim')
K.window(0.0, -B - 0.6, 6.9, 1.4, 3.0, 0.0, -1.0, frame='trim', glass='glass', sill=False, depth=0.3)
K.window(0.0, -B - 0.6, 13.8, 1.4, 2.5, 0.0, -1.0, frame='trim', glass='glass', depth=0.3)


# ------------------------------------------------------------------ the corner towers
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        cx, cy = sx * TC, sy * TC
        x0, y0, x1, y1 = cx - TH, cy - TH, cx + TH, cy + TH
        T = rect(x0, y0, x1, y1)
        K.box('wall', x0, y0, x1, y1, -0.2, 24.0)
        K.plinth('trim', T, 1.1, 0.3)
        for z in (6.6, 12.4, 18.2):
            K.string_course('trim', T, z, out=0.25, h=0.4)
        K.cornice('trim', T, 24.0, out=0.9, h=1.1)
        K.hip('tile', x0, y0, x1, y1, 23.9, 8.5, over=0.9)
        gilt_finial(f'tower{sx:+.0f}{sy:+.0f}', cx, cy, 32.4)
        for fx, fy, nx, ny in ((cx, y0, 0.0, -1.0), (x1, cy, 1.0, 0.0), (cx, y1, 0.0, 1.0), (x0, cy, -1.0, 0.0)):
            heights = (2.0, 8.0, 13.8, 19.6) if nx == sx or ny == sy else (19.6,)
            for u in (-2.6, 2.6):
                for z in heights:
                    K.window(fx - ny * u, fy + nx * u, z, 1.3, 2.4, nx, ny, frame='trim', glass='glass', depth=0.3)


# ------------------------------------------------------------------ the middle tower over the entrance
MTX, MTY = 0.0, -27.0
K.box('wall', MTX - 4.5, MTY - 4.5, MTX + 4.5, MTY + 4.5, -0.2, 31.0)
K.cornice('trim', rect(MTX - 4.5, MTY - 4.5, MTX + 4.5, MTY + 4.5), 31.0, out=0.7, h=0.9)
K.string_course('trim', rect(MTX - 4.5, MTY - 4.5, MTX + 4.5, MTY + 4.5), 25.6, out=0.2, h=0.35)
clock('middleClockS', MTX, MTY - 4.5, 28.0, 1.7, 0.0, -1.0)
clock('middleClockN', MTX, MTY + 4.5, 28.0, 1.7, 0.0, 1.0)
for x, nx in ((MTX - 4.5, -1.0), (MTX + 4.5, 1.0)):
    K.window(x, MTY, 26.6, 1.3, 2.6, nx, 0.0, frame='trim', glass='glass', depth=0.3)
a = 3.6
R = a / math.cos(math.pi / 8)
oct_lathe('middleDrum', M['egWall'], [(R, 0.0), (R, 5.0), (0.0, 5.0)], MTX, MTY, 31.0)
oct_lathe('middleDrumCornice', M['egTrim'], [(R + 0.35, 4.7), (R + 0.35, 5.2), (0.0, 5.2)], MTX, MTY, 31.0)
for k in range(8):
    t = math.radians(45.0 * k)
    K.opening('trim', MTX + a * math.cos(t), MTY + a * math.sin(t), 31.8, 1.3, 2.8, math.cos(t), math.sin(t), 'round', 0.3)
    K.opening('dark', MTX + a * math.cos(t), MTY + a * math.sin(t), 32.0, 0.9, 2.4, math.cos(t), math.sin(t), 'round', 0.4)
oct_lathe('middleOnion', M['egOnion'], [(R + 0.2, 0.0), (R + 0.6, 0.8), (R + 0.3, 2.4), (2.6, 4.2), (1.2, 5.2), (0.9, 5.6), (0.0, 5.6)], MTX, MTY, 36.2)
oct_lathe('middleLantern', M['egWall'], [(1.0, 0.0), (1.0, 2.2), (0.0, 2.2)], MTX, MTY, 41.8)
for k in range(8):
    t = math.radians(45.0 * k)
    K.opening('dark', MTX + 0.92 * math.cos(t), MTY + 0.92 * math.sin(t), 42.2, 0.4, 1.3, math.cos(t), math.sin(t), 'round', 0.2)
oct_lathe('middleCap', M['egOnion'], [(1.25, 0.0), (1.35, 0.4), (0.95, 1.2), (0.3, 1.9), (0.0, 2.2)], MTX, MTY, 44.0)
gilt_finial('middle', MTX, MTY, 46.2, h=2.4)


# ------------------------------------------------------------------ the formal garden before the entrance front
for xa, xb in ((PT[0] + 2.0, -AX), (AX, PT[2] - 2.0)):
    for ya, yb in ((PT[1] + 2.0, PY - 1.5), (PY + 1.5, PT[3] - 2.0)):
        K.clipped('box', [(xa, ya), (xb, ya), (xb, ya + 0.5), (xa, ya + 0.5)], 0.0, 0.7)
        K.clipped('box', [(xa, yb - 0.5), (xb, yb - 0.5), (xb, yb), (xa, yb)], 0.0, 0.7)
        K.clipped('box', [(xa, ya + 0.5), (xa + 0.5, ya + 0.5), (xa + 0.5, yb - 0.5), (xa, yb - 0.5)], 0.0, 0.7)
        K.clipped('box', [(xb - 0.5, ya + 0.5), (xb, ya + 0.5), (xb, yb - 0.5), (xb - 0.5, yb - 0.5)], 0.0, 0.7)
        K.clipped('lavender', [(xa + 1.2, ya + 1.0), (xb - 1.2, ya + 1.0), (xb - 1.2, ya + 1.5), (xa + 1.2, ya + 1.5)], 0.0, 0.4)
        K.clipped('white', [(xa + 1.2, yb - 1.5), (xb - 1.2, yb - 1.5), (xb - 1.2, yb - 1.0), (xa + 1.2, yb - 1.0)], 0.0, 0.4)
        for x, y in ((xa, ya), (xb, ya), (xa, yb), (xb, yb)):
            if PL.r(x, y) < PL.reach - 2.0:
                lathe(f'yew{x:+.0f}{y:+.0f}', M['egYew'], [(0.9 * S, 0.0), (0.9 * S, 0.3 * S), (0.0, 3.4 * S)], PL.p(x, y, 0.0), segs=12)
c = PL.p(PX, PY, 0.0)
lathe('basin', M['egTrim'], [(4.2 * S, 0.0), (4.2 * S, 0.7 * S), (3.8 * S, 0.7 * S), (3.8 * S, 0.25 * S), (0.0, 0.25 * S)], c, segs=40)
cylinder('basinWater', M['water'], 3.85 * S, 0.55 * S, c, segs=40)
lathe('basinJet', M['egJet'], [(0.45 * S, 0.0), (0.22 * S, 2.0 * S), (0.08 * S, 4.2 * S), (0.0, 4.4 * S)], PL.p(PX, PY, 0.5), segs=12, smooth=True)


# ------------------------------------------------------------------ the park's trees, and people
k = 0
for ring_r, step in ((PL.reach - 4.5, 7.0), (PL.reach - 11.0, 8.0)):
    n = int(2 * math.pi * ring_r / step)
    for i in range(n):
        a = 2 * math.pi * i / n
        deg = math.degrees(a) % 360.0
        if 190.0 < deg < 320.0:                                                    # keep the garden front open
            continue
        x = PL.ox + ring_r * math.cos(a) + rng.uniform(-1.5, 1.5)
        y = PL.oy + ring_r * math.sin(a) + rng.uniform(-1.5, 1.5)
        rr = rng.uniform(4.0, 5.0)
        if PL.r(x, y) + rr > PL.reach - 0.6 or (abs(x) < B + 6.0 and -B - 11.0 < y < B + 6.0) or (PT[0] - 3.0 < x < PT[2] + 3.0 and y < PT[3] + 3.0):
            continue
        c = PL.p(x, y, 0.0)
        tree(f'tree{k}', c.x, c.y, h=rng.uniform(13.0, 17.0) * S, r=rr * S, mat=rng.choice(('egLeaf', 'egLeaf2')), z=c.z)
        k += 1
for x, y in ((48.0, -36.0), (51.0, -22.0)):
    c = PL.p(x, y, 0.0)
    tree(f'parkTree{x:+.0f}{y:+.0f}', c.x, c.y, h=14.0 * S, r=4.4 * S, mat='egLeaf', z=c.z)

SPOTS = [(-8.0, -40.0), (6.0, -42.0), (14.0, -39.5), (-18.0, -41.5), (26.0, -43.0), (-30.0, -40.0), (1.0, -49.0), (-1.5, -60.0), (12.0, -54.5),
         (-20.0, -54.5), (-31.0, -50.0), (31.0, -58.0), (38.0, -20.0), (-38.5, 0.0)]
K.people(SPOTS, PL.people_scale(), seed=1635)
K.build({'wall': M['egWall'], 'trim': M['egTrim'], 'shade': M['egShade'], 'tile': M['egTile'], 'dark': M['egDark'], 'door': M['egDoor'],
         'glass': M['egGlass'], 'box': M['egBox'], 'lavender': M['egLavender'], 'white': M['egWhiteBed']})

# turned so the entrance front and its garden face the camera
R = Matrix.Rotation(math.radians(-17.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('eggenberg')
