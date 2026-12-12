# The Shore Temple at Mahabalipuram in the high-quality look (hq.py), laid out in metres: the Pallava
# temple of weathered granite on the shore of the Bay of Bengal, its two towered shrines, the taller
# facing the sea and the smaller facing the land, each a stepped pyramid of storeys ringed with little
# shrines, square ones with domes at the corners and oblong ones with barrel roofs between, crowned by an
# octagonal dome and its finial; the flat-roofed shrine between them; the walls with their pilasters, the
# plinth and the low enclosure wall; the beach, the breakwater of boulders and the sea; lawns, palms
# and visitors. The Nandi bulls on the enclosure wall and the carved lions and figures are
# sculpture and are left out.
# Run: blender -b --factory-startup -P shore-temple.py -- shore-temple-1024.png 1024 shore-temple.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(700)
M['stGranite'] = material('stGranite', '#9b8b7b', 0.82, vary='#857667', vary_scale=7, bump=0.3, bump_scale=120)
M['stGraniteLight'] = material('stGraniteLight', '#ad9d8b', 0.8, vary='#968676', vary_scale=7, bump=0.3, bump_scale=120)
M['stLawn'] = material('stLawn', '#63a83f', 0.85, vary='#71b44a', vary_scale=8, bump=0.2, bump_scale=300)
M['stSand'] = material('stSand', '#e4d0a2', 0.9, vary='#d8c08c', vary_scale=5, bump=0.2, bump_scale=300)
M['stPath'] = material('stPath', '#d6c7a8', 0.9, vary='#c8b896', vary_scale=30, bump=0.2, bump_scale=400)
M['stRock'] = material('stRock', '#8a8580', 0.85, vary='#6f6a65', vary_scale=4, bump=0.5, bump_scale=40)
M['stPalm'] = material('stPalm', '#5d8f3a', 0.8, vary='#4e7f31', vary_scale=14, bump=0.3, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['stSand']

S = 0.056               # metres to the tile's units
CX0, CY0 = 0.5, 0.0
RC = (PLINTH_R - 0.006) / S
L = 0.8                 # the land
XS = 19.5               # where the sea begins


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def shore(y):
    return XS + 2.0 * math.sin(y / 9.0) + 1.0 * math.sin(y / 3.7)


def H(x, y):
    xs = shore(y)
    z = L - (L - 0.12) * smoothstep(xs - 9.0, xs, x)
    return z * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


def ground(z, nz, x, y):
    x, y = x / S + CX0, y / S + CY0
    if x > shore(y) - 0.3:
        return 1
    if x > shore(y) - 10.0 or abs(y) < 13.5 and x > -22.0:
        return 2 if not (abs(y) < 2.6 and x < -21.0) else 3
    if abs(y) < 2.6:
        return 3
    return 0


land = terrain('ground', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['stLawn'], M['water'], M['stSand'], M['stPath']], ground, rings=150, segs=480)
BEFORE = set(bpy.data.objects)
GR, GRL = bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def kuta(x, y, z, s):
    """A little square shrine with an octagonal dome (at a storey's corner)."""
    box3(GR, x - s / 2, y - s / 2, x + s / 2, y + s / 2, z, z + s * 0.9)
    box3(GRL, x - s * 0.6, y - s * 0.6, x + s * 0.6, y + s * 0.6, z + s * 0.9, z + s * 1.05)
    lathe(f'kuta{x:.1f}{y:.1f}{z:.1f}', M['stGranite'], [(s * 0.55 * S, 0.0), (s * 0.5 * S, s * 0.35 * S), (s * 0.28 * S, s * 0.62 * S), (0.0, s * 0.75 * S)],
          P(x, y, z + s * 1.05), segs=8)


def sala(x, y, z, length, s, along):
    """A little oblong shrine with a barrel roof (along a storey's edge)."""
    if along == 'x':
        box3(GR, x - length / 2, y - s / 2, x + length / 2, y + s / 2, z, z + s * 0.9)
        box3(GRL, x - length / 2 - 0.1, y - s * 0.6, x + length / 2 + 0.1, y + s * 0.6, z + s * 0.9, z + s * 1.05)
        rot = Matrix.Rotation(math.pi / 2, 4, 'Y')
    else:
        box3(GR, x - s / 2, y - length / 2, x + s / 2, y + length / 2, z, z + s * 0.9)
        box3(GRL, x - s * 0.6, y - length / 2 - 0.1, x + s * 0.6, y + length / 2 + 0.1, z + s * 0.9, z + s * 1.05)
        rot = Matrix.Rotation(math.pi / 2, 4, 'X')
    q = P(x, y, z + s * 1.05)
    bmesh.ops.create_cone(GR, cap_ends=True, cap_tris=False, segments=12, radius1=s * 0.5 * S, radius2=s * 0.5 * S, depth=length * S,
                          matrix=Matrix.Translation(q) @ rot)


def vimana(cx, cy, half, z0, wall, tiers, stupi):
    """A Pallava tower: the walled shrine, then storeys each ringed with little shrines, the dome on top."""
    box3(GR, cx - half, cy - half, cx + half, cy + half, z0 - 0.3, z0 + wall)
    for k in range(5):                                                         # pilasters
        u = -half + 2 * half * k / 4
        for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
            px, py = cx + nx * half + u * abs(ny), cy + ny * half + u * abs(nx)
            box3(GRL, px - 0.3 - 0.15 * abs(nx), py - 0.3 - 0.15 * abs(ny), px + 0.3 + 0.15 * abs(nx), py + 0.3 + 0.15 * abs(ny), z0, z0 + wall - 0.4)
    box3(GRL, cx - half - 0.55, cy - half - 0.55, cx + half + 0.55, cy + half + 0.55, z0 + wall - 0.4, z0 + wall + 0.3)
    z = z0 + wall + 0.3
    h = half
    for k, (dh, tz) in enumerate(tiers):
        s = 0.95 - 0.12 * k
        for sx in (-1, 1):
            for sy in (-1, 1):
                kuta(cx + sx * (h - s / 2), cy + sy * (h - s / 2), z, s)
        inner = h - s
        n = max(1, int(round(2 * inner / 2.6)))
        for i in range(n):
            u = -inner + 2 * inner * (i + 0.5) / n
            ln = 2 * inner / n - 0.5
            sala(cx + u, cy - h + s / 2, z, ln, s, 'x')
            sala(cx + u, cy + h - s / 2, z, ln, s, 'x')
            sala(cx - h + s / 2, cy + u, z, ln, s, 'y')
            sala(cx + h - s / 2, cy + u, z, ln, s, 'y')
        h2 = h - dh
        box3(GR, cx - h2, cy - h2, cx + h2, cy + h2, z - 0.2, z + tz - 0.1)
        box3(GRL, cx - h2 - 0.35, cy - h2 - 0.35, cx + h2 + 0.35, cy + h2 + 0.35, z + tz - 0.35, z + tz)
        z += tz
        h = h2
    r, ht = stupi
    lathe(f'griva{cx:.0f}', M['stGranite'], [(r * 0.75 * S, 0.0), (r * 0.75 * S, 0.7 * S), (r * 1.05 * S, 0.8 * S), (r * 1.05 * S, 1.0 * S)], P(cx, cy, z), segs=8)
    lathe(f'stupi{cx:.0f}', M['stGranite'], [(r * 1.1 * S, 0.0), (r * 1.15 * S, 0.3 * ht * S), (r * 0.9 * S, 0.65 * ht * S), (r * 0.45 * S, 0.9 * ht * S), (0.0, ht * S)], P(cx, cy, z + 1.0), segs=8)
    zt = z + 1.0 + ht
    lathe(f'finial{cx:.0f}', M['stGraniteLight'], [(0.0, 0.0), (0.35 * S, 0.1 * S), (0.42 * S, 0.45 * S), (0.18 * S, 0.8 * S), (0.24 * S, 1.0 * S), (0.0, 1.6 * S)],
          P(cx, cy, zt - 0.1), segs=10, smooth=True)


# ------------------------------------------------------------------ the plinth, the two towers, the shrine between
Z0 = L + 1.2
box3(GRL, -17.0, -7.5, 14.5, 7.5, L - 0.3, Z0)
box3(GR, -17.4, -7.9, 14.9, 7.9, L - 0.3, L + 0.25)
vimana(8.5, 0.0, 4.6, Z0, 5.4, [(0.85, 3.1), (0.8, 2.8), (0.75, 2.5), (0.7, 2.2)], (1.45, 2.8))
vimana(-12.5, 0.0, 3.2, Z0, 4.4, [(0.7, 2.4), (0.65, 2.1), (0.55, 1.8)], (1.05, 2.0))
box3(GR, -9.0, -4.0, 3.5, 4.0, Z0 - 0.3, Z0 + 4.2)                                 # the shrine between
box3(GRL, -9.5, -4.5, 4.0, 4.5, Z0 + 4.2, Z0 + 4.9)
for x in (-7.4, -4.6, -1.8, 1.0):
    box3(GRL, x - 0.35, -4.3, x + 0.35, -3.9, Z0, Z0 + 4.2)
for k, x in enumerate((-8.2, -5.4, -2.6, 0.2, 3.0)):
    kuta(x, -4.0, Z0 + 4.9, 0.8) if k in (0, 4) else sala(x, -4.0, Z0 + 4.9, 1.8, 0.8, 'x')
    kuta(x, 4.0, Z0 + 4.9, 0.8) if k in (0, 4) else sala(x, 4.0, Z0 + 4.9, 1.8, 0.8, 'x')
DOORS = []
for (x, y, nx, ny, w, h) in ((13.5, 0.0, 1.0, 0.0, 1.6, 3.0), (-15.9, 0.0, -1.0, 0.0, 1.3, 2.4), (-2.8, -4.0, 0.0, -1.0, 1.2, 2.6)):
    q = P(x, y, Z0)
    DOORS.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), 'rect'))
windows('doors', M['shadow'], DOORS, depth=0.5 * S)
for i in range(4):
    box3(GRL, 14.5 + 0.45 * i, -2.0, 15.0 + 0.45 * i, 2.0, L - 0.3, Z0 - 0.3 * i)

# ------------------------------------------------------------------ the enclosure wall
for x0, y0, x1, y1 in ((-22.0, -12.0, 17.0, -11.0), (-22.0, 11.0, 17.0, 12.0), (-22.0, -12.0, -21.0, -2.8), (-22.0, 2.8, -21.0, 12.0), (16.0, -12.0, 17.0, -2.5), (16.0, 2.5, 17.0, 12.0)):
    top = L + 2.0 if x1 - x0 > y1 - y0 else L + 2.06
    box3(GR, x0, y0, x1, y1, L - 0.3, L + 1.7)
    box3(GRL, x0 - 0.2, y0 - 0.2, x1 + 0.2, y1 + 0.2, L + 1.7, top)

# ------------------------------------------------------------------ the breakwater, palms, casuarinas, people
ROCKS = []
for k in range(260):
    y = rng.uniform(-30.0, 30.0)
    x = shore(y) + rng.uniform(-1.5, 2.5)
    if rad(x, y) > RC - 2.5:
        continue
    r = rng.uniform(0.8, 1.7)
    ROCKS.append((P(x, y, H(x, y) + r * 0.35).to_tuple(), r * S, rng.uniform(0.55, 0.85)))
blob_cloud('breakwater', M['stRock'], ROCKS, subdivisions=1)
FRONDS = bmesh.new()
PALMS = [(-14.0, 17.0), (-4.0, 19.5), (7.0, 17.5), (13.0, 15.0), (-17.5, 14.5)]
for x, y in PALMS:
    if rad(x, y) > RC - 4.2:
        continue
    h = rng.uniform(9.0, 12.0)
    lean = (rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0))
    q0, q1 = P(x, y, L - 0.2), P(x + lean[0], y + lean[1], L + h)
    bar(f'palm{x:.0f}{y:.0f}', M['trunk'], q0, q1, 0.45 * S)
    for j in range(12):
        a = 2 * math.pi * j / 12 + rng.uniform(-0.2, 0.2)
        up = rng.uniform(-0.2, 0.5)
        ln = rng.uniform(3.2, 4.0)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        side = Vector((-math.sin(a), math.cos(a), 0.0))
        mid = q1 + d * ln * 0.5 * S + Vector((0, 0, (0.8 + up) * S))
        tip = q1 + d * ln * S + Vector((0, 0, (-1.0 + up * 2.0) * S))
        vs = [FRONDS.verts.new(v) for v in (q1, mid - side * 0.5 * S, tip, mid + side * 0.5 * S)]
        FRONDS.faces.new(vs)
    bmesh.ops.create_cone(FRONDS, cap_ends=True, segments=8, radius1=0.55 * S, radius2=0.2 * S, depth=0.9 * S, matrix=Matrix.Translation(q1))
finish('fronds', FRONDS, M['stPalm'], smooth_sides=False)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-21.0, -18.0), rng.uniform(-2.5, 2.5)) for _ in range(3)] + [(rng.uniform(-19.0, 14.0), rng.uniform(-10.5, -8.6)) for _ in range(7)] + \
        [(rng.uniform(-19.0, 14.0), rng.uniform(8.6, 10.5)) for _ in range(3)] + [(rng.uniform(13.0, 17.0), rng.uniform(-20.0, -13.0)) for _ in range(5)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, H(x, y))
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'yellow', 'blue', 'green', 'denim')), scale=SC, z=q.z)

finish('granite', GR, M['stGranite'], smooth_sides=False)
finish('graniteLight', GRL, M['stGraniteLight'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('shore-temple')
