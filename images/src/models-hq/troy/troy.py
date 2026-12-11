# Troy in the high-quality look (hq.py), laid out in metres: the great wooden horse that stands at the
# site, its plank body and windows on four thick legs, the ladder up between them into its belly, its neck
# and head and plank mane, on a wheeled platform; behind it the mound of Hisarlık held up by the sloping
# stone walls of Troy VI with their setbacks, broken by the paved ramp climbing to the citadel; on the
# mound the low walls of excavated houses, the canopy over the dig, standing and fallen columns; olive
# trees on the dry grass, the gravel paths, and visitors. Turned a little towards the camera.
# Run: blender -b --factory-startup -P troy.py -- troy-1024.png 1024 troy.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1975)
S = 0.046               # metres to the tile's units
CY0 = 2.0               # the plan's middle
RC = (PLINTH_R - 0.04) / S

M['tyWall'] = cavity(masonry('tyWall', '#cdbf9f', '#9e9076', scale=1.0 / (0.9 * S), rough=0.88, vary='#c0b291'), 0.03, 0.5)
M['tyRuin'] = cavity(masonry('tyRuin', '#bfb393', '#948970', scale=1.0 / (0.7 * S), rough=0.9, vary='#b2a587'), 0.03, 0.5)
M['tyGrass'] = material('tyGrass', '#b3a96a', 0.92, vary='#9d9a5a', vary_scale=10, bump=0.3, bump_scale=300)
M['tyEarth'] = material('tyEarth', '#c4ab80', 0.92, vary='#b39a70', vary_scale=20, bump=0.3, bump_scale=300)
M['tyPath'] = material('tyPath', '#d6c7a6', 0.9, vary='#c8b896', vary_scale=40, bump=0.3, bump_scale=400)
M['tyRamp'] = ashlar('tyRamp', '#c9bda2', '#9f937a', '#bdb196', 1.1, 0.8, S)
M['tyHorse'] = banded(material('tyHorse', '#a8733f', 0.7, vary='#93612f', vary_scale=20), 'Z', 1.0 / (0.5 * S), strength=0.6)
M['tyPost'] = material('tyPost', '#86582f', 0.7, vary='#7a4f2a', vary_scale=20)
M['tyMane'] = material('tyMane', '#6e4524', 0.7)
M['tyMarble'] = material('tyMarble', '#e4ddcf', 0.6, vary='#d6cebe', vary_scale=30, bump=0.15, bump_scale=200)
M['tyRoof'] = material('tyRoof', '#e9e7e0', 0.5)
M['olive'] = material('tyOlive', '#7f9160', 0.85, vary='#6f8254', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['tyGrass']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the mound and the walls round its edge
MC, MR = Vector((0.0, 34.0)), 25.0        # the citadel's circle: its walls along the near side
ZM = 4.6                                  # the mound's top over the plain
A0, A1 = math.radians(210.0), math.radians(330.0)
GATE = (math.radians(240.0), math.radians(249.0))


def inside(x, y):
    return (Vector((x, y)) - MC).length < MR


def hm(x, y):
    d = (Vector((x, y)) - MC).length
    return ZM * (1.0 - sst(MR - 0.6, MR + 0.6, d)) + 0.6 * sst(MR - 4.0, MR - 14.0, d) * math.sin(x * 0.2) * math.sin(y * 0.17)


_U = Vector((math.cos(math.radians(244.0)), math.sin(math.radians(244.0))))
RAMP = (tuple(MC + _U * (MR + 7.0)), tuple(MC + _U * (MR - 4.0)))      # the ramp: its foot on the plain, its head on the mound


def ramp_t(x, y):
    a, b = Vector(RAMP[0]), Vector(RAMP[1])
    d = b - a
    t = (Vector((x, y)) - a).dot(d) / d.length_squared
    side = abs((Vector((x, y)) - a).cross(d.normalized()))
    return t, side


def H(xt, yt):
    rim = sst(0.0, 0.25, 1.48 - math.hypot(xt, yt))
    x, y = xt / S, yt / S + CY0
    return hm(x, y) * S * rim


PATHS = [[(22.0, -30.0), (10.0, -16.0), (1.0, -3.0), (-14.0, 4.5)], [(-27.0, -20.0), (-16.0, -15.0), (-11.0, -12.0)], [(10.0, -16.0), (18.0, 1.0), (22.0, 6.0)]]


def near_path(x, y):
    best = 99.0
    for path in PATHS:
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            d = Vector((bx - ax, by - ay))
            t = max(0.0, min(1.0, Vector((x - ax, y - ay)).dot(d) / d.length_squared))
            best = min(best, (Vector((x, y)) - Vector((ax + d.x * t, ay + d.y * t))).length)
    return best


def pick(z, nz, x, y):
    mx, my = x / S, y / S + CY0
    if near_path(mx, my) < 1.6 and not inside(mx, my):
        return 1
    return 0


land = terrain('ground', H, [M['tyGrass'], M['tyPath'], M['tyEarth']], pick, rings=140, segs=360)

# the walls: a battered outer face, a flat ruined top, set back a little every few metres
WALL = bmesh.new()
segs = 30
for k in range(segs):
    a0 = A0 + (A1 - A0) * k / segs
    a1 = A0 + (A1 - A0) * (k + 1) / segs
    if a1 > GATE[0] and a0 < GATE[1]:
        continue
    jog = 0.35 * (k % 3 == 0)
    if max(rad(*(MC + Vector((math.cos(a), math.sin(a))) * (MR + 1.9))) for a in (a0, a1)) > RC - 0.6:
        continue
    pts = []
    for a in (a0, a1):
        u = Vector((math.cos(a), math.sin(a)))
        pts.append(u)
    top = ZM + 0.2 + rng.uniform(0.2, 1.3)
    ring = []
    for u in pts:
        base = MC + u * (MR + 1.6 + jog)
        topo = MC + u * (MR + 0.2 + jog)
        inner = MC + u * (MR - 1.6)
        ring.append([(base, -0.8), (topo, top), (inner, top), (inner, ZM - 0.6)])
    vs = [[WALL.verts.new(P(p.x, p.y, z)) for p, z in r] for r in ring]
    for i in range(4):
        j = (i + 1) % 4
        WALL.faces.new((vs[0][i], vs[1][i], vs[1][j], vs[0][j]))
    WALL.faces.new(list(reversed(vs[0])))
    WALL.faces.new(vs[1])
bmesh.ops.recalc_face_normals(WALL, faces=WALL.faces)
finish('walls', WALL, M['tyWall'], smooth_sides=False)
# fallen and loose stones along the walls' tops and feet
STONES = bmesh.new()
for k in range(140):
    a = rng.uniform(A0, A1)
    if GATE[0] - 0.03 < a < GATE[1] + 0.03:
        continue
    u = Vector((math.cos(a), math.sin(a)))
    if rng.random() < 0.55:
        p = MC + u * (MR + rng.uniform(-1.0, 0.6))
        z = ZM + 0.9 + rng.uniform(0.0, 0.6)
    else:
        p = MC + u * (MR + rng.uniform(2.0, 4.5))
        z = 0.15
    if rad(p.x, p.y) > RC - 1.5:
        continue
    s = rng.uniform(0.35, 0.8)
    bmesh.ops.create_cube(STONES, size=1.0, matrix=Matrix.Translation(P(p.x, p.y, z)) @ Matrix.Rotation(rng.uniform(0, math.pi), 4, 'Z') @ Matrix.Diagonal((s * 1.5 * S, s * S, s * 0.7 * S, 1)))
finish('stones', STONES, M['tyRuin'], smooth_sides=False)

# the ramp up through the gap: paved, with low walls at its sides
a, b = Vector(RAMP[0]), Vector(RAMP[1])
d = (b - a).normalized()
nrm = Vector((-d.y, d.x))
RB = bmesh.new()
W = 3.2
q = [a - nrm * W / 2, a + nrm * W / 2, b + nrm * W / 2, b - nrm * W / 2]
zs = [0.05, 0.05, ZM + 0.05, ZM + 0.05]
top = [RB.verts.new(P(p.x, p.y, z)) for p, z in zip(q, zs)]
bot = [RB.verts.new(P(p.x, p.y, -1.0)) for p in q]
add_prism(RB, bot, top)
finish('ramp', RB, M['tyRamp'], smooth_sides=False)
for s in (-1, 1):
    SW = bmesh.new()
    o = nrm * s * (W / 2 + 0.45)
    q = [a + o - nrm * 0.45, a + o + nrm * 0.45, b + o + nrm * 0.45, b + o - nrm * 0.45]
    zs = [0.9, 0.9, ZM + 0.9, ZM + 0.9]
    add_prism(SW, [SW.verts.new(P(p.x, p.y, -1.0)) for p in q], [SW.verts.new(P(p.x, p.y, z)) for p, z in zip(q, zs)])
    finish(f'rampSide{s}', SW, M['tyRuin'], smooth_sides=False)

# ------------------------------------------------------------------ on the mound: the excavated houses, the dig's canopy, columns
HOUSES = bmesh.new()


def low_wall(bm, x0, y0, x1, y1, h, t=0.7):
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    z = hm((x0 + x1) / 2, (y0 + y1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, z + h / 2 - 0.3)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((L * S, t * S, (h + 0.6) * S, 1)))


for (cx, cy, w, dd, rot) in ((-1.0, 16.5, 7.0, 5.0, 0.15), (6.0, 19.5, 5.5, 6.0, -0.1), (-5.0, 23.0, 5.0, 4.0, 0.3), (1.5, 25.0, 6.0, 5.0, 0.0), (12.0, 23.5, 5.0, 5.0, -0.2), (-13.5, 26.0, 5.5, 4.0, 0.4), (7.5, 28.0, 5.0, 4.0, 0.1)):
    if rad(cx, cy) + 5.0 > RC or not inside(cx, cy):
        continue
    c, s = math.cos(rot), math.sin(rot)
    corners = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w / 2, -dd / 2), (w / 2, -dd / 2), (w / 2, dd / 2), (-w / 2, dd / 2))]
    for i in range(4):
        if i == 0 and rng.random() < 0.5:
            mid = ((corners[0][0] + corners[1][0]) / 2, (corners[0][1] + corners[1][1]) / 2)
            low_wall(HOUSES, *corners[0], mid[0] - 0.8 * c, mid[1] - 0.8 * s, rng.uniform(0.8, 1.4))
            low_wall(HOUSES, mid[0] + 0.8 * c, mid[1] + 0.8 * s, *corners[1], rng.uniform(0.8, 1.4))
            continue
        low_wall(HOUSES, *corners[i], *corners[(i + 1) % 4], rng.uniform(0.7, 1.6))
finish('houses', HOUSES, M['tyRuin'], smooth_sides=False)
# the canopy roof over the dig (the megaron's): a pale sheet on slender posts
CX, CYc, CW, CD, CZ = -8.5, 18.5, 10.0, 7.5, 5.0
z0 = hm(CX, CYc)
for sx in (-1, 1):
    for sy in (-1, 1):
        cylinder(f'canopyPost{sx}{sy}', M['steel'] if 'steel' in M else M['white'], 0.12 * S, (CZ + 0.3) * S, P(CX + sx * (CW / 2 - 0.4), CYc + sy * (CD / 2 - 0.4), z0 - 0.2), segs=8)
bm = bmesh.new()
pts = [(-CW / 2, -CD / 2, 0.0), (CW / 2, -CD / 2, 0.0), (CW / 2, CD / 2, 1.4), (-CW / 2, CD / 2, 1.4)]
add_prism(bm, [bm.verts.new(P(CX + u, CYc + v, z0 + CZ + w)) for u, v, w in pts], [bm.verts.new(P(CX + u, CYc + v, z0 + CZ + w + 0.25)) for u, v, w in pts])
finish('canopy', bm, M['tyRoof'], smooth_sides=False)
slab('dig', M['tyEarth'], [((CX + u) * S, (CYc + v - CY0) * S) for u, v in ((-CW / 2 + 0.8, -CD / 2 + 0.8), (CW / 2 - 0.8, -CD / 2 + 0.8), (CW / 2 - 0.8, CD / 2 - 0.8), (-CW / 2 + 0.8, CD / 2 - 0.8))], G + (z0 - 0.05) * S, G + (z0 + 0.12) * S)
# columns of the temple of Athena: three standing, drums and a capital fallen
for k, (x, y, h) in enumerate(((9.5, 15.0, 5.2), (12.0, 16.0, 3.4), (14.5, 17.5, 4.4))):
    z = hm(x, y)
    lathe(f'column{k}', M['tyMarble'], [(0.55 * S, 0.0), (0.5 * S, h * S), (0.0, h * S)], P(x, y, z - 0.2), segs=20)
    box(f'columnBase{k}', M['tyMarble'], P(x, y, z - 0.05), (1.5 * S, 1.5 * S, 0.4 * S), bevel=0.0005)
for k, (x, y, rot) in enumerate(((13.5, 19.5, 0.3), (15.5, 20.5, 1.1), (11.0, 20.5, -0.4))):
    z = hm(x, y)
    m = Matrix.Translation(P(x, y, z + 0.5)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(f'drum{k}', M['tyMarble'], 0.52 * S, 1.3 * S, (0, 0, -0.65 * S), segs=20, matrix=m)
box('capital', M['tyMarble'], P(8.5, 18.8, hm(8.5, 18.8) + 0.3), (1.5 * S, 1.5 * S, 0.6 * S), rot_z=0.4, bevel=0.0005)

# ------------------------------------------------------------------ the wooden horse
HX, HY, HA = -4.0, -10.0, math.radians(-8.0)       # where it stands, which way it faces (along +x)


def HP(x, y, z):
    c, s = math.cos(HA), math.sin(HA)
    return P(HX + c * x - s * y, HY + s * x + c * y, z)


def hbox(name, mat, x, y, z, sx, sy, sz, tilt=0.0):
    c, s = math.cos(HA), math.sin(HA)
    m = Matrix.Translation(HP(x, y, z)) @ Matrix.Rotation(HA, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y')
    return box_m(name, mat, m, (sx * S, sy * S, sz * S), bevel=0.0006)


# the platform on its wheels
ZP = 1.4
hbox('platform', M['tyPost'], 0.0, 0.0, ZP - 0.35, 12.5, 5.6, 0.7)
for i, x in enumerate((-4.6, 4.6)):
    for sgn in (-1, 1):
        m = Matrix.Translation(HP(x, sgn * 2.95, 0.72)) @ Matrix.Rotation(HA, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        cylinder(f'wheel{i}{sgn}', M['tyPost'], 0.72 * S, 0.45 * S, (0, 0, -0.22 * S), segs=24, matrix=m)
        cylinder(f'hub{i}{sgn}', M['tyMane'], 0.22 * S, 0.6 * S, (0, 0, -0.3 * S), segs=12, matrix=m)
# four legs, wider at the hoof
for x in (-3.4, 3.2):
    for y in (-1.45, 1.45):
        hbox(f'leg{x}{y}', M['tyPost'], x, y, ZP + 2.45, 0.95, 0.95, 4.9)
        hbox(f'hoof{x}{y}', M['tyMane'], x, y, ZP + 0.3, 1.35, 1.35, 0.6)
# the body: a lofted plank barrel
ZB = ZP + 7.2
rings = []
for x, w, h, dz in ((-5.2, 2.2, 2.4, 0.3), (-4.6, 3.4, 3.6, 0.1), (-2.5, 3.9, 4.0, 0.0), (1.5, 3.9, 4.0, 0.0), (3.8, 3.5, 3.8, 0.25), (4.7, 2.6, 3.2, 0.6)):
    ring = []
    for k in range(16):
        t = 2 * math.pi * k / 16
        cy, cz = math.cos(t), math.sin(t)
        sy = math.copysign(abs(cy) ** 0.6, cy) * w / 2
        sz = math.copysign(abs(cz) ** 0.6, cz) * h / 2
        ring.append(HP(x, sy, ZB + dz + sz))
    rings.append(ring)
body = loft('body', M['tyHorse'], rings, smooth=False)
# the neck rising forward, the head on it
NECK = [(3.4, 0.0, ZB + 0.6, 2.4, 2.8), (5.0, 0.0, ZB + 3.0, 1.9, 2.2), (6.2, 0.0, ZB + 5.6, 1.6, 1.8)]
rings = []
for x, _, z, w, h in NECK:
    ring = []
    for k in range(12):
        t = 2 * math.pi * k / 12
        cy, cz = math.cos(t), math.sin(t)
        ring.append(HP(x + 0.35 * cz, math.copysign(abs(cy) ** 0.6, cy) * w / 2, z + math.copysign(abs(cz) ** 0.6, cz) * h / 2))
    rings.append(ring)
loft('neck', M['tyHorse'], rings, smooth=False)
rings = []
for x, w, h, z in ((5.4, 1.5, 1.9, ZB + 6.3), (6.4, 1.6, 2.0, ZB + 6.4), (8.0, 1.2, 1.4, ZB + 5.7), (8.9, 1.0, 1.1, ZB + 5.35)):
    ring = []
    for k in range(12):
        t = 2 * math.pi * k / 12
        cy, cz = math.cos(t), math.sin(t)
        ring.append(HP(x, math.copysign(abs(cy) ** 0.6, cy) * w / 2, z + math.copysign(abs(cz) ** 0.6, cz) * h / 2))
    rings.append(ring)
loft('head', M['tyHorse'], rings, smooth=False)
for sgn in (-1, 1):
    bm = bmesh.new()
    base = [bm.verts.new(HP(5.6 + u, sgn * 0.5 + v, ZB + 7.15)) for u, v in ((-0.35, -0.25), (0.35, -0.25), (0.0, 0.25))]
    tip = bm.verts.new(HP(5.4, sgn * 0.55, ZB + 8.4))
    bm.faces.new(base)
    for i in range(3):
        bm.faces.new((base[i], base[(i + 1) % 3], tip))
    finish(f'ear{sgn}', bm, M['tyMane'], smooth_sides=False)
    c = HP(7.2, sgn * 0.78, ZB + 6.3)
    windows(f'eye{sgn}', M['shadow'], [(c.x, c.y, c.z, 0.35 * S, 0.35 * S, (math.cos(HA + sgn * math.pi / 2), math.sin(HA + sgn * math.pi / 2)), 'rect')], depth=0.12 * S)
# the frame's battens down its sides
for x in (-4.0, -2.0, 0.0, 2.0, 3.6):
    for sgn in (-1, 1):
        hbox(f'batten{x}{sgn}', M['tyMane'], x, sgn * 1.99, ZB, 0.22, 0.12, 3.7)
# the mane: planks standing along the neck's top, and the tail
for k in range(9):
    t = k / 8
    x = 3.6 + 2.6 * t
    z = ZB + 1.9 + 4.9 * t
    hbox(f'mane{k}', M['tyMane'], x - 0.5, 0.0, z + 0.4, 0.5, 0.3, 1.3, tilt=-0.55)
hbox('tail', M['tyMane'], -5.6, 0.0, ZB - 1.8, 0.7, 0.5, 3.6, tilt=0.5)
# windows in its sides, a hatch below, the ladder up into it
WINS = []
for x in (-2.8, -0.6, 1.6):
    for sgn in (-1, 1):
        c = HP(x, sgn * 1.98, ZB - 0.4)
        WINS.append((c.x, c.y, c.z, 0.9 * S, 0.8 * S, (math.cos(HA + sgn * math.pi / 2), math.sin(HA + sgn * math.pi / 2)), 'rect'))
glazed('horseWindows', WINS, M['tyMane'], glass=M['shadow'], depth=0.12 * S, bars=False)
hbox('hatch', M['shadow'], 0.4, 0.0, ZB - 1.97, 1.6, 1.2, 0.08)
for sgn in (-1, 1):
    bar(f'ladderRail{sgn}', M['tyMane'], HP(-1.2, sgn * 0.5, ZP), HP(0.4, sgn * 0.5, ZB - 2.0), 0.12 * S)
for k in range(9):
    t = (k + 0.5) / 9
    bar(f'rung{k}', M['tyMane'], HP(-1.2 + 1.6 * t, -0.5, ZP + (ZB - 2.0 - ZP) * t), HP(-1.2 + 1.6 * t, 0.5, ZP + (ZB - 2.0 - ZP) * t), 0.08 * S)
# a rail round the platform's edge and a little stair up to it
for (x0, y0, x1, y1) in ((-6.2, -2.75, 6.2, -2.75), (-6.2, 2.75, 6.2, 2.75), (6.2, -2.75, 6.2, 2.75)):
    bar(f'rail{x0}{y0}{x1}', M['tyPost'], HP(x0, y0, ZP + 1.0), HP(x1, y1, ZP + 1.0), 0.09 * S)
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 1.5))
    for j in range(n + 1):
        t = j / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        bar(f'baluster{x0}{y0}{j}', M['tyPost'], HP(x, y, ZP), HP(x, y, ZP + 1.0), 0.08 * S)
for k in range(4):
    hbox(f'step{k}', M['tyPost'], -6.9 - 0.45 * k, 0.0, (ZP - 0.35 * k) - 0.17, 0.5, 2.0, 0.34)

# ------------------------------------------------------------------ olive trees, people
OLIVES = [(-22.5, -3.0), (-19.5, -18.0), (-25.0, 6.5), (-15.0, -23.5), (19.0, -12.0), (24.0, -4.5), (17.0, -22.0), (7.0, -26.0), (-5.0, -26.5), (26.0, 4.0)]
for k, (x, y) in enumerate(OLIVES):
    if rad(x, y) + 3.5 > RC or near_path(x, y) < 3.0:
        continue
    z = hm(x, y)
    c = P(x, y, z)
    cylinder(f'oliveTrunk{k}', M['trunk'], 0.35 * S, 2.6 * S, (c.x, c.y, c.z - 0.1 * S), segs=10, r2=0.25 * S)
    blob_cloud(f'olive{k}', M['olive'], [(P(x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), z + rng.uniform(3.0, 4.0)), rng.uniform(1.3, 1.9) * S, 0.7) for _ in range(6)])
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(600):
    zone = rng.random()
    if zone < 0.55:
        path = PATHS[rng.randrange(len(PATHS))]
        i = rng.randrange(len(path) - 1)
        t = rng.random()
        x = path[i][0] + (path[i + 1][0] - path[i][0]) * t + rng.uniform(-0.8, 0.8)
        y = path[i][1] + (path[i + 1][1] - path[i][1]) * t + rng.uniform(-0.8, 0.8)
    elif zone < 0.75:
        a = rng.uniform(0, 2 * math.pi)
        x, y = HX + math.cos(a) * rng.uniform(8.0, 11.0), HY + math.sin(a) * rng.uniform(5.0, 7.0)
    else:
        x, y = rng.uniform(-6.0, 10.0), rng.uniform(14.0, 23.0)
        if not inside(x, y):
            continue
    if rad(x, y) > RC - 2.0 or (abs(x - HX) < 7.5 and abs(y - HY) < 4.0):
        continue
    q = P(x, y, hm(x, y))
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 22:
        break

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('troy')
