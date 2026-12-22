# El Morro (Castillo San Felipe del Morro) at San Juan in the high-quality look (hq.py), laid out in
# metres (drawn nearer together): the fortress stepping down its headland to the sea like a ship's prow,
# tier below tier of sloping sandstone walls, each with its rounded cordon and its parapet cut with
# embrasures, the round stone sentry boxes (garitas) with their domed tops perched at the corners; the
# lighthouse on the upper level, flags; on the landward side the high wall, its two pointed bastions, the
# dry moat and the bridge to the gate; the great green lawn of the esplanade with people flying kites,
# and Old San Juan's pastel houses beyond; palms along the bay, the rocks, the Atlantic and the harbour mouth.
# Run: blender -b --factory-startup -P el-morro.py -- el-morro-1024.png 1024 el-morro.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1539)
M['emStone'] = masonry('emStone', '#ccb38b', '#b09872', scale=150.0, vary='#bea57d')
M['emTop'] = masonry('emTop', '#d8c7a6', '#bfae8d', scale=120.0, vary='#cfbe9c')
M['emDome'] = material('emDome', '#b9a07a', 0.85, vary='#ad946e', vary_scale=20, bump=0.15, bump_scale=200)
M['emRock'] = material('emRock', '#8a8377', 0.9, vary='#77716a', vary_scale=18, bump=0.6, bump_scale=60)
M['emLawn'] = material('emLawn', '#6fa743', 0.85, vary='#7bb34e', vary_scale=12, bump=0.3, bump_scale=200)
M['emStreet'] = masonry('emStreet', '#7d8aa0', '#5f6a7c', scale=180.0, vary='#73809a')   # the blue cobbles (adoquines)
M['emLight'] = material('emLight', '#efe5cb', 0.6, vary='#e6dbbf', vary_scale=20)
M['emLantern'] = material('emLantern', '#2a2d30', 0.4, metallic=0.6)
M['emGlass'] = material('emGlass', '#cfe6ee', 0.05, metallic=0.2, coat=0.6)
M['emFlagRed'] = material('emFlagRed', '#c8202a', 0.7)
M['emFlagBlue'] = material('emFlagBlue', '#2a64c0', 0.7)
FRONTS = [material(f'emFront{k}', c, 0.85, vary=c, vary_scale=14, bump=0.1, bump_scale=160)
          for k, c in enumerate(('#e7b3c0', '#f2cf62', '#8fc3e8', '#9ed3a0', '#f0a070', '#c7a6e0', '#f3e1b0'))]
KITES = [material(f'emKite{k}', c, 0.5) for k, c in enumerate(('#e0302a', '#f2c418', '#2a74d0', '#2fae5a', '#e8509a'))]

S = 0.025               # metres to the tile's units
CX0, CY0 = -6.0, -2.0
RC = (PLINTH_R - 0.006) / S
W = 0.5                 # the sea
HP = 12.0               # the headland's top
XE = 22.0               # the moat's outer edge
XW = 14.0               # the fort's landward wall


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def y_north(x):
    return 26.0 + 0.55 * max(0.0, x - 24.0) + 1.2 * math.sin(x / 7.0)


def y_south(x):
    return -24.0 - 0.9 * max(0.0, x - 16.0) + 1.0 * math.sin(x / 5.5 + 1.0)


def H0(x, y):
    z = W
    inside = min(y_north(x) - y, y - y_south(x), x - XW + 6.0)
    z = max(z, W + (HP - W) * smoothstep(-11.0, 0.0, inside))            # the headland, its grassy slopes
    if XW < x < XE and inside > 3.0:                                    # the dry moat
        z = 5.0 + (HP - 5.0) * smoothstep(XE - 1.2, XE, x)
    e = ((x + 16.0) / 37.0) ** 2 + (y / 21.0) ** 2                       # the rocks the fort stands on
    z = max(z, W + (2.4 + 0.7 * math.sin(x * 0.7) * math.cos(y * 0.9)) * smoothstep(1.07, 0.9, e))
    return z


def H(x, y):
    """The ground, the land easing down to the sea's level at the base's edge (never below it), so the sea
    stays level out to the rim."""
    h = H0(x, y)
    return max(W, W + (h - W) * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))) if h > W else W


def ground(z, nz, x, y):
    x, y, zm = x / S + CX0, y / S + CY0, z / S
    if H0(x, y) < W + 0.12:
        return 1                                              # the sea only where the sea is
    if zm < W + 0.12:
        return 2                                              # land eased down at the edge: rock, never water
    if nz < 0.4 or zm < 3.4:
        return 2
    if x > 36.5:
        return 3
    if XE < x < 36.5 and abs(y) < 1.8:
        return 3
    return 0


land = ground_tile(lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['emLawn'], M['water'], M['emRock'], M['emStreet']], ground, rings=340, segs=960)
BEFORE = set(bpy.data.objects)
STONE, TOP, DOMES, LIGHT, DARKBM, WHITEBM = (bmesh.new() for _ in range(6))
FRONTBM = [bmesh.new() for _ in FRONTS]
DARK = []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def spec(x, y, z, w, h, nx, ny, shape='rect'):
    q = P(x, y, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def inset(poly, d):
    """A convex, anticlockwise outline moved in by d."""
    n = len(poly)
    lines = []
    for i in range(n):
        a, b = Vector(poly[i]), Vector(poly[(i + 1) % n])
        t = (b - a).normalized()
        nrm = Vector((-t.y, t.x))
        lines.append((a + nrm * d, t))
    out = []
    for i in range(n):
        (p1, t1), (p2, t2) = lines[i - 1], lines[i]
        den = t1.x * t2.y - t1.y * t2.x
        s = ((p2.x - p1.x) * t2.y - (p2.y - p1.y) * t2.x) / den
        q = p1 + t1 * s
        out.append((q.x, q.y))
    return out


def prism(bm, poly, z0, z1, poly_top=None):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in poly], [bm.verts.new(P(x, y, z1)) for x, y in (poly_top or poly)])


def garita(x, y, z, out):
    """A round stone sentry box on its corbel, its dome and slit windows, at a rampart's corner."""
    q = P(x, y, z)
    lathe(f'garitaCorbel{x:.0f}{y:.0f}', M['emStone'], [(0.0, -1.8 * S), (0.35 * S, -1.7 * S), (0.75 * S, -1.0 * S), (1.05 * S, -0.3 * S), (1.1 * S, 0.0), (0.0, 0.0)], q, segs=20)
    cylinder(f'garitaBody{x:.0f}{y:.0f}', M['emStone'], 0.95 * S, 2.4 * S, q, segs=24)
    lathe(f'garitaRing{x:.0f}{y:.0f}', M['emStone'], [(1.08 * S, 0.0), (1.08 * S, 0.25 * S), (0.0, 0.25 * S)], P(x, y, z + 2.35), segs=24)
    lathe(f'garitaDome{x:.0f}{y:.0f}', M['emDome'], [(1.0 * S, 0.0), (0.95 * S, 0.35 * S), (0.75 * S, 0.75 * S), (0.4 * S, 1.02 * S), (0.0, 1.12 * S)], P(x, y, z + 2.6), segs=24, smooth=True)
    lathe(f'garitaFinial{x:.0f}{y:.0f}', M['emStone'], [(0.16 * S, 0.0), (0.24 * S, 0.2 * S), (0.0, 0.6 * S)], P(x, y, z + 3.68), segs=10)
    a0 = math.atan2(out[1], out[0])
    for da in (-1.1, 0.0, 1.1):
        a = a0 + da
        spec(x + 0.95 * math.cos(a), y + 0.95 * math.sin(a), z + 0.8, 0.22, 0.9, math.cos(a), math.sin(a))


def rampart(name, poly, z1, batter, garitas=(), skip_edges=(), cordon=True):
    """A tier: sloping walls up from the rocks, a cordon, a parapet cut with embrasures, garitas."""
    top = inset(poly, batter)
    prism(STONE, poly, -0.3, z1, top)
    if cordon:
        prism(STONE, inset(poly, batter - 0.35), z1 - 0.7, z1 - 0.2, inset(poly, batter - 0.3))
    prism(TOP, inset(top, 0.05), z1, z1 + 0.12)
    n = len(top)
    for i in range(n):
        if i in skip_edges:
            continue
        a, b = Vector(top[i]), Vector(top[(i + 1) % n])
        t = b - a
        ln = t.length
        t.normalize()
        nrm = Vector((-t.y, t.x))
        k = max(1, int(ln / 4.2))
        step = ln / k
        for j in range(k):
            s0, s1 = j * step + (0.55 if j else 1.2), (j + 1) * step - (0.55 if j < k - 1 else 1.2)
            if s1 - s0 < 0.6:
                continue
            quad = [a + t * s0, a + t * s1, a + t * s1 + nrm * 1.0, a + t * s0 + nrm * 1.0]
            prism(STONE, [(p.x, p.y) for p in quad], z1 + 0.1, z1 + 1.35)
    cx = sum(p[0] for p in top) / n
    cy = sum(p[1] for p in top) / n
    for i in garitas:
        vx, vy = top[i]
        o = Vector((vx - cx, vy - cy)).normalized()
        garita(vx + o.x * 0.45, vy + o.y * 0.45, z1 + 0.1, (o.x, o.y))


# ------------------------------------------------------------------ the fortress: three tiers, the bastions, the landward wall
T1 = [(-48.0, 0.0), (-36.0, -12.0), (-20.0, -16.0), (-20.0, 16.0), (-36.0, 12.0)]
T2 = [(-33.0, 0.0), (-22.0, -13.0), (-4.0, -14.0), (-4.0, 14.0), (-22.0, 13.0)]
T3 = [(-17.0, 0.0), (-8.0, -11.0), (XW, -11.0), (XW, 12.0), (-8.0, 12.0)]
rampart('waterBattery', T1, 6.0, 0.8, garitas=(0, 1, 4), skip_edges=(2,))
rampart('middle', T2, 13.5, 1.3, garitas=(0, 1, 4), skip_edges=(2,))
rampart('upper', T3, 21.0, 1.4, garitas=(0,), skip_edges=())
B1 = [(9.0, -11.0), (XW, -16.5), (20.0, -13.5), (XW, -7.0)]
B2 = [(XW, 8.0), (20.0, 14.5), (XW, 17.5), (9.0, 12.0)]
rampart('bastionSouth', B1, 21.0, 1.0, garitas=(2,), skip_edges=(3, 0))
rampart('bastionNorth', B2, 21.0, 1.0, garitas=(1,), skip_edges=(2, 3))
GZ = HP                                                                   # the gate and its bridge over the moat
spec(XW + 0.05, 0.0, GZ, 3.0, 4.2, 1.0, 0.0, 'round')
box3(STONE, XW - 0.2, -3.2, XW + 0.6, 3.2, GZ - 0.2, GZ + 5.4)
box3(TOP, XW, -2.0, XE + 0.4, 2.0, GZ - 1.0, GZ + 0.1)
box3(STONE, XW, -2.4, XE + 0.4, -2.0, GZ - 1.0, GZ + 1.0)
box3(STONE, XW, 2.0, XE + 0.4, 2.4, GZ - 1.0, GZ + 1.0)
for x in (XW + 2.6, XW + 5.4):
    box3(STONE, x - 0.6, -2.0, x + 0.6, 2.0, 4.8, GZ - 0.9)
for y in (-7.5, -4.5, 4.5, 7.5):                                           # embrasures and windows on the landward wall
    spec(XW + 0.05, y, 17.0, 0.9, 1.1, 1.0, 0.0)
for x, y, nx, ny in ((-10.0, -11.0, 0.0, -1.0), (-2.0, -11.0, 0.0, -1.0), (6.0, -11.0, 0.0, -1.0), (-16.0, -13.0, 0.0, -1.0), (-10.0, -13.8, 0.0, -1.0)):
    spec(x, y + (0.05 if y > -12 else 0.0), 9.0 if y < -12 else 16.0, 0.9, 1.1, nx, ny)

# ------------------------------------------------------------------ on top: the barracks round the plaza, the lighthouse, flags
box3(STONE, -6.0, 5.5, 11.0, 10.5, 21.0, 24.2)
box3(TOP, -6.3, 5.2, 11.3, 10.8, 24.2, 24.5)
for x in (-4.0, -1.0, 2.0, 5.0, 8.0):
    spec(x, 5.5, 21.1, 1.4, 2.4, 0.0, -1.0, 'round')
LX, LY = 3.0, -3.0
box3(LIGHT, LX - 2.6, LY - 2.6, LX + 2.6, LY + 2.6, 21.0, 25.0)
box3(LIGHT, LX - 2.9, LY - 2.9, LX + 2.9, LY + 2.9, 25.0, 25.4)
box3(LIGHT, LX - 1.8, LY - 1.8, LX + 1.8, LY + 1.8, 25.4, 33.0)
box3(LIGHT, LX - 2.3, LY - 2.3, LX + 2.3, LY + 2.3, 33.0, 33.5)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
    spec(LX + 1.8 * nx, LY + 1.8 * ny, 27.0, 0.7, 1.4, nx, ny, 'round')
    spec(LX + 1.8 * nx, LY + 1.8 * ny, 30.2, 0.7, 1.4, nx, ny, 'round')
    spec(LX + 2.6 * nx, LY + 2.6 * ny, 21.1, 1.1, 2.2, nx, ny, 'round')
lathe('lanternBase', M['emLantern'], [(1.35 * S, 0.0), (1.35 * S, 0.5 * S), (0.0, 0.5 * S)], P(LX, LY, 33.5), segs=8)
lathe('lanternGlass', M['emGlass'], [(1.1 * S, 0.0), (1.1 * S, 1.8 * S), (0.0, 1.8 * S)], P(LX, LY, 34.0), segs=8)
lathe('lanternRoof', M['emLantern'], [(1.4 * S, 0.0), (1.2 * S, 0.4 * S), (0.6 * S, 1.0 * S), (0.15 * S, 1.3 * S), (0.0, 1.9 * S)], P(LX, LY, 35.8), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    bar(f'lanternBar{k}', M['emLantern'], P(LX + 1.12 * math.cos(a), LY + 1.12 * math.sin(a), 34.0), P(LX + 1.12 * math.cos(a), LY + 1.12 * math.sin(a), 35.8), 0.1 * S)


def flag(x, y, z0, kind):
    cylinder(f'flagPole{x:.0f}', M['emLantern'], 0.1 * S, 7.0 * S, P(x, y, z0), segs=6)
    z1, z2 = z0 + 5.2, z0 + 7.0
    if kind == 'pr':                                                     # Puerto Rico: stripes and the blue triangle
        box3(DARKBM, x + 0.1, y - 0.04, x + 2.9, y + 0.04, z1, z2)
        for k in (1, 3):
            box3(WHITEBM, x + 0.1, y - 0.06, x + 2.9, y + 0.06, z1 + (z2 - z1) * k / 5, z1 + (z2 - z1) * (k + 1) / 5)
        tri = [(x + 0.1, z1), (x + 1.6, (z1 + z2) / 2), (x + 0.1, z2)]
        add_prism(BLUEBM, [BLUEBM.verts.new(P(u, y - 0.08, z)) for u, z in tri], [BLUEBM.verts.new(P(u, y + 0.08, z)) for u, z in tri])
    else:                                                                # the Cross of Burgundy
        box3(WHITEBM, x + 0.1, y - 0.04, x + 2.9, y + 0.04, z1, z2)
        for s in (-1, 1):
            c, h = (x + 1.5, (z1 + z2) / 2), 1.6
            a = math.atan2((z2 - z1), 2.8) * s
            pts = [(c[0] + math.cos(a) * u - math.sin(a) * v, c[1] + math.sin(a) * u + math.cos(a) * v) for u, v in ((-h, -0.14), (h, -0.14), (h, 0.14), (-h, 0.14))]
            add_prism(DARKBM, [DARKBM.verts.new(P(u, y - 0.07, z)) for u, z in pts], [DARKBM.verts.new(P(u, y + 0.07, z)) for u, z in pts])


BLUEBM = bmesh.new()
flag(-11.0, -6.0, 21.1, 'pr')
flag(-27.0, 0.0, 13.6, 'burgundy')

# ------------------------------------------------------------------ Old San Juan: pastel houses along the esplanade
for k in range(14):
    y = -28.0 + 5.4 * k + rng.uniform(-0.3, 0.3)
    if y > y_north(40.0) - 3.0 or y < y_south(40.0) + 3.0:
        continue
    x0, x1, y0, y1 = 38.0, 38.0 + rng.uniform(8.0, 10.0), y - 2.6, y + 2.6
    if rad(x1, y1) > RC - 4.0 or rad(x1, y0) > RC - 4.0:
        continue
    floors = rng.choice((2, 2, 3))
    top = HP + 0.6 + 3.4 * floors
    bm = FRONTBM[k % len(FRONTBM)]
    box3(bm, x0, y0, x1, y1, HP - 0.5, top)
    box3(WHITEBM, x0 - 0.12, y0 - 0.05, x1, y1 + 0.05, top - 0.5, top + 0.4)
    for f in range(floors):
        for yy in (y - 1.4, y + 1.4):
            spec(x0, yy, HP + 1.0 + 3.4 * f, 1.1, 2.2 if f else 2.4, -1.0, 0.0)
        if f:
            box3(WHITEBM, x0 - 0.9, y - 2.2, x0, y + 2.2, HP + 0.6 + 3.4 * f, HP + 0.8 + 3.4 * f)
            box3(WHITEBM, x0 - 0.9, y - 2.2, x0 - 0.75, y + 2.2, HP + 0.8 + 3.4 * f, HP + 1.8 + 3.4 * f)

# ------------------------------------------------------------------ palms, the kites, people
PALMBM = bmesh.new()                                                     # palms along the bay below the esplanade
for x in (8.0, 14.0, 20.0, 26.0, 31.0, 37.0):
    y = y_south(x) - 7.5 + rng.uniform(-1.0, 1.0)
    if rad(x, y) > RC - 6.0:
        continue
    z0 = H0(x, y) - 0.3
    q0, q1 = P(x, y, z0), P(x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), z0 + rng.uniform(7.5, 9.5))
    bar(f'palm{x:.0f}', M['trunk'], q0, q1, 0.4 * S)
    for j in range(11):
        a = 2 * math.pi * j / 11 + rng.uniform(-0.2, 0.2)
        up = rng.uniform(-0.2, 0.5)
        ln = rng.uniform(3.0, 3.8)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        side = Vector((-math.sin(a), math.cos(a), 0.0))
        mid = q1 + d * ln * 0.5 * S + Vector((0, 0, (0.7 + up) * S))
        tip = q1 + d * ln * S + Vector((0, 0, (-0.9 + up * 2.0) * S))
        PALMBM.faces.new([PALMBM.verts.new(v) for v in (q1, mid - side * 0.5 * S, tip, mid + side * 0.5 * S)])
    bmesh.ops.create_cone(PALMBM, cap_ends=True, segments=8, radius1=0.55 * S, radius2=0.2 * S, depth=0.9 * S, matrix=Matrix.Translation(q1))
finish('palms', PALMBM, M['leaf'], smooth_sides=False)
SC = 1.75 * S / 0.075 * 1.5
KITEBM = [bmesh.new() for _ in KITES]
STRINGS = bmesh.new()
for k, (x, y, kx, ky, kz) in enumerate(((27.0, -14.0, 24.0, -21.0, 28.0), (32.0, -4.0, 29.0, -11.0, 32.0), (29.0, 9.0, 26.0, 3.0, 30.0),
                                        (33.0, 16.0, 30.0, 11.0, 34.0), (34.0, -20.0, 31.0, -27.0, 27.0), (25.0, 19.0, 22.0, 14.0, 28.0))):
    q = P(x, y, HP)
    person(f'flier{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green')), scale=SC, z=q.z)
    c = P(kx, ky, kz)
    side = Vector((0.707, -0.707, 0.0))
    up = Vector((0.25, 0.25, 0.94)).normalized()
    vs = [KITEBM[k % 5].verts.new(v) for v in (c + up * 1.6 * S, c + side * 1.1 * S, c - up * 2.2 * S, c - side * 1.1 * S)]
    KITEBM[k % 5].faces.new(vs)
    KITEBM[k % 5].faces.new(list(reversed([KITEBM[k % 5].verts.new(v - Vector((0.6, 0.6, 0.0)) * 0.05 * S) for v in (c + up * 1.6 * S, c + side * 1.1 * S, c - up * 2.2 * S, c - side * 1.1 * S)])))
    a, b = P(x, y, HP + 1.4), c - up * 2.2 * S
    d = (b - a)
    n = 10
    pts = [a + d * (j / n) - Vector((0, 0, 0.12 * math.sin(math.pi * j / n) * d.length)) for j in range(n + 1)]
    for p0, p1 in zip(pts, pts[1:]):
        bmesh.ops.create_cone(STRINGS, cap_ends=False, segments=4, radius1=0.035 * S, radius2=0.035 * S, depth=(p1 - p0).length,
                              matrix=Matrix.Translation((p0 + p1) / 2) @ (p1 - p0).to_track_quat('Z', 'Y').to_matrix().to_4x4())
for k, bm in enumerate(KITEBM):
    finish(f'kites{k}', bm, KITES[k], smooth_sides=False)
finish('strings', STRINGS, M['white'], smooth_sides=False)
SPOTS = [(rng.uniform(XE + 2.0, 36.0), rng.uniform(-26.0, 24.0)) for _ in range(30)] + [(rng.uniform(-8.0, 10.0), rng.uniform(-9.0, 4.0)) for _ in range(7)] + \
        [(rng.uniform(-28.0, -8.0), rng.uniform(-11.0, 10.0)) for _ in range(5)] + [(rng.uniform(XW + 0.5, XE), rng.uniform(-1.6, 1.6)) for _ in range(3)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 5.0:
        continue
    if x > XE:
        z = H0(x, y)
        if z < HP - 0.5:
            continue
    elif x > XW:
        z = GZ + 0.1
    elif x > -9.0 or (x > -17.0 and abs(y) < 11.0 + (x + 17.0)):
        z = 21.12
        if -6.0 < x < 11.0 and 5.0 < y < 11.0 or (abs(x - LX) < 3.0 and abs(y - LY) < 3.0):
            continue
    else:
        z = 13.62
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

for k, bm in enumerate(FRONTBM):
    finish(f'fronts{k}', bm, FRONTS[k], smooth_sides=False)
for bm, name, mat in ((STONE, 'stone', M['emStone']), (TOP, 'tops', M['emTop']), (DOMES, 'domes', M['emDome']), (LIGHT, 'lighthouse', M['emLight']),
                      (DARKBM, 'flagRed', M['emFlagRed']), (WHITEBM, 'whites', M['white']), (BLUEBM, 'flagBlue', M['emFlagBlue'])):
    finish(name, bm, mat, smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.3 * S)

R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('el-morro')
