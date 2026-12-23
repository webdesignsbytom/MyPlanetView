# Carthage in the high-quality look (hq.py), laid out in metres (the plan simplified and drawn smaller): the
# ruins of the Antonine Baths on the shore of the Gulf of Tunis, their thick walls of rubble stone broken
# off at every height, arched openings framed in brick, the great piers and the one brick arch still
# standing round the frigidarium, and in its middle the single grey granite column raised again, its white
# marble Corinthian capital and the block of entablature on it; fallen granite drums and capitals, the
# terrace wall along the sea, the park's dry lawns and paths, palms, visitors, and the blue gulf behind.
# Run: blender -b --factory-startup -P carthage.py -- carthage-1024.png 1024 carthage.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(162)
S = 0.034                # metres to the tile's units
CY0 = 7.5               # the plan's middle
RC = (PLINTH_R - 0.04) / S

M['cbStone'] = cavity(masonry('cbStone', '#d0b997', '#a38d6e', scale=1.0 / (0.8 * S), rough=0.9, vary='#c3aa86'), 0.03, 0.5)
M['cbBrick'] = cavity(ashlar('cbBrick', '#b8673f', '#d6c0a0', '#a85b38', 0.7, 0.28, S), 0.02, 0.5)
M['cbGranite'] = material('cbGranite', '#72767c', 0.45, vary='#62666b', vary_scale=60, bump=0.12, bump_scale=600)
M['cbMarble'] = material('cbMarble', '#efe9de', 0.5, vary='#e2dbcd', vary_scale=30, bump=0.1, bump_scale=200)
M['cbFloor'] = ashlar('cbFloor', '#d9ccb2', '#b7a98d', '#cdbfa4', 1.4, 1.0, S, rough=0.8)
M['cbGrass'] = material('cbGrass', '#9fae5c', 0.92, vary='#8c9e50', vary_scale=10, bump=0.3, bump_scale=300)
M['cbPath'] = material('cbPath', '#dcc9a5', 0.9, vary='#cfbb95', vary_scale=40, bump=0.3, bump_scale=400)
M['palmTrunk'] = banded(material('cbPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 900.0, strength=0.3)
M['frond'] = material('cbFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + (z - SEA) * S))    # heights over the sea, which lies at the base's top


def rad(x, y):
    return math.hypot(x, y - CY0)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the shore: the park's ground, the beach, the sea
ZL = 2.2                 # the park's level over the sea
YS = 24.0                # where the land ends


def hm(x, y):
    return ZL * (1.0 - sst(YS, YS + 4.0, y))


SEA = 0.6               # the sea's level in the heights above; it lies at the base's top, so the rim's band is the wood's height


def hz(x, y):
    """The ground's height (metres, as hm) coming down gently to the sea's level inside the rim, for the tile
    and for everything standing on it."""
    return max(hm(x, y) * sst(0.0, 0.35, 1.48 - rad(x, y) * S), SEA)


def H(xt, yt):
    return (hz(xt / S, yt / S + CY0) - SEA) * S


PATHS = [[(0.0, -50.0), (0.0, -14.0), (0.0, -9.0)], [(-40.0, -16.0), (40.0, -16.0)], [(-34.0, -16.0), (-34.0, 18.0)], [(34.0, -16.0), (34.0, 18.0)]]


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
    if my > YS and z < 0.05 * S:
        return 3
    if my > YS - 1.5:
        return 2
    if near_path(mx, my) < 1.7:
        return 1
    return 0


land = ground_tile(H, [M['cbGrass'], M['cbPath'], M['sand'], M['water']], pick, rings=320, segs=900)    # the park, the beach, the sea and the rim one piece
# the terrace wall along the sea
TW = bmesh.new()
for k in range(12):
    x0 = -36.0 + 6.0 * k
    if rad(x0 + 3.0, YS) > RC - 1.0:
        continue
    bmesh.ops.create_cube(TW, size=1.0, matrix=Matrix.Translation(P(x0 + 3.0, YS - 0.2, ZL / 2 - 0.2)) @ Matrix.Diagonal((6.0 * S, 1.6 * S, (ZL + 0.8) * S, 1)))
finish('terrace', TW, M['cbStone'], smooth_sides=False)

# ------------------------------------------------------------------ the baths' walls, broken off at every height
WALLS = bmesh.new()
ARCHES, RIMS = [], []


def wall(x0, y0, x1, y1, t, hmin, hmax, gaps=(), arches=()):
    """A wall from (x0, y0) to (x1, y1), t thick, in pieces of about 3.5 m each broken off between hmin and
    hmax; `gaps` (distances along it) left open, `arches` (distances) arched openings through it."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    a = math.atan2(uy, ux)
    n = max(1, int(round(L / 3.5)))
    for j in range(n):
        d0, d1 = L * j / n, L * (j + 1) / n
        mid = (d0 + d1) / 2
        if any(g0 <= mid <= g1 for g0, g1 in gaps):
            continue
        h = rng.uniform(hmin, hmax)
        cx, cy = x0 + ux * mid, y0 + uy * mid
        bmesh.ops.create_cube(WALLS, size=1.0, matrix=Matrix.Translation(P(cx, cy, ZL + h / 2 - 0.6)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal(((d1 - d0 + 0.02) * S, t * S, (h + 1.2) * S, 1)))
    nx, ny = -uy, ux
    ah = min(3.8, hmin - 1.0)
    if ah < 2.6:
        return
    for d in arches:
        for s in (-1, 1):
            cx, cy = x0 + ux * d + nx * s * (t / 2 + 0.05), y0 + uy * d + ny * s * (t / 2 + 0.05)
            c = P(cx, cy, ZL)
            ARCHES.append((c.x, c.y, c.z, min(2.4, ah * 0.66) * S, ah * S, (nx * s, ny * s), 'round'))


wall(-28.0, -8.0, 28.0, -8.0, 2.4, 1.8, 3.6, gaps=((24.5, 31.5),))
wall(-28.0, 20.0, 28.0, 20.0, 2.6, 5.0, 7.5, arches=(5.0, 14.0, 42.0, 51.0))
wall(-28.0, -8.0, -28.0, 20.0, 2.4, 4.0, 6.5, arches=(7.0, 21.0))
wall(28.0, -8.0, 28.0, 20.0, 2.4, 4.0, 6.5, arches=(7.0, 21.0))
for s in (-1, 1):
    wall(s * 10.0, -8.0, s * 10.0, 20.0, 2.6, 5.0, 7.5, arches=(5.0, 14.0, 23.0))
    wall(s * 19.0, -8.0, s * 19.0, 20.0, 2.2, 4.0, 5.5, arches=(7.0, 21.0))
    wall(s * 10.0, 6.0, s * 28.0, 6.0, 2.0, 2.4, 4.5)
finish('walls', WALLS, M['cbStone'], smooth_sides=False)
windows('arches', M['shadow'], ARCHES, depth=0.15 * S)
RIMS = [(x, y, z - 0.25 * S, w + 0.7 * S, h + 0.45 * S, nrm, shape) for x, y, z, w, h, nrm, shape in ARCHES]
windows('archBricks', M['cbBrick'], RIMS, depth=0.1 * S)

# ------------------------------------------------------------------ the frigidarium: its floor, the piers, the standing arch
slab('hallFloor', M['cbFloor'], [(x * S, (y - CY0) * S) for x, y in ((-8.7, -6.7), (8.7, -6.7), (8.7, 18.7), (-8.7, 18.7))], P(0, 0, ZL).z - 0.001, P(0, 0, ZL + 0.12).z)
for k, (x, y, h) in enumerate(((-6.5, -1.0, 6.5), (6.5, -1.0, 4.5), (-6.5, 13.0, 6.0), (6.5, 13.0, 6.0))):
    box(f'pier{k}', M['cbStone'], P(x, y, ZL + h / 2 - 0.3), (3.0 * S, 3.0 * S, (h + 0.6) * S), bevel=0.0005)
    box(f'pierCap{k}', M['cbBrick'], P(x, y, ZL + h - 0.3), (3.3 * S, 3.3 * S, 0.7 * S), bevel=0.0004)
# the brick arch from the back piers' tops over the hall
ZA, RA, TA = ZL + 6.0, 5.0, 1.1
bm = bmesh.new()
outer, inner = [], []
for i in range(25):
    a = math.pi * i / 24
    for lst, r in ((outer, RA + 1.6), (inner, RA)):
        lst.append((r * math.cos(a), ZA + r * math.sin(a)))
pts = outer + list(reversed(inner))
front = [bm.verts.new(P(u, 13.0 - 1.5, z)) for u, z in pts]
back = [bm.verts.new(P(u, 13.0 + 1.5, z)) for u, z in pts]
for i in range(len(pts)):
    j = (i + 1) % len(pts)
    bm.faces.new((front[i], front[j], back[j], back[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
finish('arch', bm, M['cbBrick'], smooth_sides=False)
# the granite column raised again: its marble base, the shaft, the Corinthian capital, the block over it
CX, CYc, CR = 0.0, 6.0, 0.78
ZC = ZL + 0.12
box('columnPlinth', M['cbMarble'], P(CX, CYc, ZC + 0.35), (2.3 * S, 2.3 * S, 0.7 * S), bevel=0.0005)
lathe('columnBase', M['cbMarble'], [(r * S, z * S) for r, z in ((1.1, 0.0), (1.1, 0.15), (1.0, 0.3), (0.9, 0.38), (0.95, 0.5), (0.84, 0.62), (0.0, 0.62))], P(CX, CYc, ZC + 0.7), segs=40, smooth=True)
ZS0, ZS1 = ZC + 1.3, ZC + 15.0
lathe('columnShaft', M['cbGranite'], [(r * S, z * S) for r, z in ((CR, 0.0), (CR * 1.02, 0.2), (CR * 0.98, 4.0), (CR * 0.9, 9.0), (CR * 0.84, ZS1 - ZS0 - 0.25), (CR * 0.9, ZS1 - ZS0 - 0.1), (CR * 0.9, ZS1 - ZS0), (0.0, ZS1 - ZS0))], P(CX, CYc, ZS0), segs=48, smooth=True)
rt = CR * 0.86
lathe('capitalBell', M['cbMarble'], [(r * S, z * S) for r, z in ((rt * 1.04, 0.0), (rt * 1.04, 0.12), (rt, 0.16), (rt * 1.08, 0.8), (rt * 1.25, 1.5), (rt * 1.32, 1.62), (0.0, 1.62))], P(CX, CYc, ZS1), segs=40, smooth=True)
CARVE = bmesh.new()
for row, (zr, out, n, ph) in enumerate(((0.42, 1.1, 8, 0.0), (0.95, 1.22, 8, math.pi / 8))):
    for k in range(n):
        a = ph + 2 * math.pi * k / n
        c = P(CX + rt * out * math.cos(a), CYc + rt * out * math.sin(a), ZS1 + zr)
        m = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-0.35, 4, 'Y') @ Matrix.Diagonal((0.2 * S, 0.28 * S, 0.48 * S, 1))
        bmesh.ops.create_icosphere(CARVE, subdivisions=1, radius=1.0, matrix=m)
for k in range(4):
    a = math.pi / 4 + math.pi / 2 * k
    c = P(CX + rt * 1.5 * math.cos(a), CYc + rt * 1.5 * math.sin(a), ZS1 + 1.45)
    bmesh.ops.create_icosphere(CARVE, subdivisions=1, radius=0.22 * S, matrix=Matrix.Translation(c))
finish('acanthus', CARVE, M['cbMarble'], smooth_all=True)
w = rt * 1.65
zt = ZS1 + 1.6
pts = []
for k in range(4):
    a0 = math.pi / 2 * k
    for t in (-1.0, -0.5, 0.0, 0.5, 1.0):
        sag = 0.16 * w * (1.0 - t * t) if abs(t) < 1.0 else 0.0
        u, v = w - sag, t * w
        ca, sa = math.cos(a0), math.sin(a0)
        pts.append((CX + u * ca - v * sa, CYc + u * sa + v * ca))
    pts.pop()
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(px, py, zt)) for px, py in pts], [bm.verts.new(P(px, py, zt + 0.35)) for px, py in pts])
finish('abacus', bm, M['cbMarble'], smooth_sides=False)
box('entablature', M['cbMarble'], P(CX, CYc, zt + 0.35 + 0.5), (3.0 * S, 2.3 * S, 1.0 * S), bevel=0.0006)
box('entablatureMoulding', M['cbMarble'], P(CX, CYc, zt + 0.35 + 1.08), (3.3 * S, 2.5 * S, 0.22 * S), bevel=0.0004)

# fallen granite drums, capitals and bases about the ruins
for k, (x, y, rot, l) in enumerate(((-4.0, -3.5, 0.3, 4.2), (4.5, 1.5, 1.2, 3.0), (-14.0, -14.0, -0.2, 3.6), (15.0, -13.0, 0.7, 4.0), (-23.0, 12.0, 1.4, 3.2), (22.5, 0.0, 0.1, 3.4))):
    z = ZL + 0.12 if abs(x) < 9 else hz(x, y)
    m = Matrix.Translation(P(x, y, z + CR * 0.95)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(f'drum{k}', M['cbGranite'], CR * 0.92 * S, l * S, (0, 0, -l / 2 * S), segs=32, matrix=m)
for k, (x, y, rot) in enumerate(((5.5, -4.5, 0.4), (-16.0, -11.5, 1.0), (13.0, 14.0, -0.3))):
    z = ZL + 0.12 if abs(x) < 9 else hz(x, y)
    box(f'fallenCapital{k}', M['cbMarble'], P(x, y, z + 0.6), (2.0 * S, 2.0 * S, 1.2 * S), rot_z=rot, bevel=0.0006)

# ------------------------------------------------------------------ palms, visitors


def palm(name, x, y, h=10.0):
    z = hz(x, y)
    lathe(name, M['palmTrunk'], [(0.45 * S, 0.0), (0.33 * S, h * 0.5 * S), (0.3 * S, h * S), (0.0, h * S)], P(x, y, z - 0.1), segs=10, smooth=True)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x
        tube(f'{name}Frond{f}', M['frond'], [P(x, y, z + h), P(x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), z + h + 0.9), P(x + 3.8 * math.cos(b), y + 3.8 * math.sin(b), z + h - 0.8)], 0.3 * S)


for k, (x, y, h) in enumerate(((-38.0, -6.0, 11.0), (-37.0, 10.0, 12.5), (38.0, -4.0, 12.0), (37.0, 12.0, 10.5), (-33.0, -22.0, 10.0), (34.0, -21.0, 11.0), (-40.0, 22.0, 9.5), (-31.0, -12.0, 11.5), (31.0, -11.0, 10.5), (-24.0, -27.0, 9.0), (25.0, -28.0, 10.0))):
    if rad(x, y) + 4.5 < RC and near_path(x, y) > 2.5:
        palm(f'palm{k}', x, y, h)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(600):
    zone = rng.random()
    if zone < 0.6:
        path = PATHS[rng.randrange(len(PATHS))]
        i = rng.randrange(len(path) - 1)
        t = rng.random()
        x = path[i][0] + (path[i + 1][0] - path[i][0]) * t + rng.uniform(-0.8, 0.8)
        y = path[i][1] + (path[i + 1][1] - path[i][1]) * t + rng.uniform(-0.8, 0.8)
        z = hz(x, y)
    else:
        x, y = rng.uniform(-7.5, 7.5), rng.uniform(-6.0, 18.0)
        if math.hypot(x - CX, y - CYc) < 2.0 or any(abs(x - px) < 2.2 and abs(y - py) < 2.2 for px, py in ((-6.5, -1.0), (6.5, -1.0), (-6.5, 13.0), (6.5, 13.0))):
            continue
        z = ZL + 0.12
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 24:
        break

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('carthage')
