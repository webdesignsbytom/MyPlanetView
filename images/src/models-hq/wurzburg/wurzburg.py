# The Würzburg Residence in the high-quality look (hq.py), laid out in metres (drawn smaller than it is):
# Balthasar Neumann's palace of yellow sandstone round its court of honour, three storeys of windows,
# round-headed below, tall on the piano nobile, square above; the centre of the court front stepping
# forward with its columns, three doors and pediment; the wings' fronts on the square with their own
# pediments; the cornices and the grey slate mansard roofs hipped at every end, with rows of dormers;
# the inner light courts of the wings; the cobbled Residenzplatz in front, lamps and people. The statues on
# the roofline and the Frankonia Fountain are sculpture and are left out.
# Run: blender -b --factory-startup -P wurzburg.py -- wurzburg-1024.png 1024 wurzburg.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1744)
M['wrCobble'] = masonry('wrCobble', '#cdc6b6', '#a9a292', scale=260.0, vary='#c2bbaa')
bpy.data.objects['turf'].data.materials[0] = M['wrCobble']
M['wrStone'] = material('wrStone', '#e6cf9d', 0.72, vary='#dbc28c', vary_scale=12, bump=0.08, bump_scale=200)
M['wrTrim'] = material('wrTrim', '#f2e6c9', 0.6, vary='#e8d9b6', vary_scale=14)
M['wrSlate'] = material('wrSlate', '#56606c', 0.55, vary='#4b5561', vary_scale=18, bump=0.15, bump_scale=300)
M['wrCourt'] = material('wrCourt', '#d6cdb9', 0.85, vary='#cbc1aa', vary_scale=40, bump=0.2, bump_scale=500)

S = 0.0185              # metres to the tile's units
CX0, CY0 = 0.0, -1.0
RC = (PLINTH_R - 0.006) / S
WX, WI, Y0, Y1, YC = 68.0, 22.0, -42.0, 34.0, -6.0
ZE = 22.5               # the eaves


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
STONE, TRIM, SLATE = bmesh.new(), bmesh.new(), bmesh.new()
GLASS, DARK = [], []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def spec(lst, x, y, z, w, h, nx, ny, shape):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def mansard(x0, y0, x1, y1, z=ZE):
    """A hipped mansard roof of slate over a rectangle: the steep lower slope, then the low upper one."""
    o = 0.5
    def ring(ix, iy, zz):
        return [P(x, y, zz) for x, y in ((x0 - o + ix, y0 - o + iy), (x1 + o - ix, y0 - o + iy), (x1 + o - ix, y1 + o - iy), (x0 - o + ix, y1 + o - iy))]
    w, d = x1 - x0 + 2 * o, y1 - y0 + 2 * o
    m = min(w, d) / 2 - 0.15
    rings = [ring(0.0, 0.0, z), ring(2.4, 2.4, z + 5.2), ring(m, m, z + 8.0)]
    vs = [[SLATE.verts.new(p) for p in r] for r in rings]
    for a_, b_ in zip(vs, vs[1:]):
        for k in range(4):
            j = (k + 1) % 4
            SLATE.faces.new((a_[k], a_[j], b_[j], b_[k]))
    SLATE.faces.new(list(reversed(vs[0])))
    SLATE.faces.new(vs[-1])


def tract(x0, y0, x1, y1):
    box3(STONE, x0, y0, x1, y1, -0.2, ZE)
    box3(TRIM, x0 - 0.45, y0 - 0.45, x1 + 0.45, y1 + 0.45, ZE - 1.1, ZE + 0.05)
    box3(TRIM, x0 - 0.2, y0 - 0.2, x1 + 0.2, y1 + 0.2, 6.9, 7.4)
    mansard(x0, y0, x1, y1)


def facade(axis, c, a0, a1, nrm, bay=3.8, skip=()):
    """Three storeys of windows along a face, and a dormer above each bay."""
    n = max(1, int((a1 - a0) / bay))
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        if any(s0 < a < s1 for s0, s1 in skip):
            continue
        x, y = (a, c) if axis == 'x' else (c, a)
        nx, ny = (0.0, nrm) if axis == 'x' else (nrm, 0.0)
        spec(GLASS, x, y, 1.4, 1.5, 3.8, nx, ny, 'round')
        spec(GLASS, x, y, 8.3, 1.8, 4.9, nx, ny, 'round')
        spec(GLASS, x, y, 15.8, 1.5, 3.0, nx, ny, 'rect')
        if axis == 'x':
            box3(TRIM, a - 1.25, c + min(0.0, nrm * 0.25), a + 1.25, c + max(0.0, nrm * 0.25), 13.5, 13.9)
            ya, yb = sorted((c - nrm * 0.2, c - nrm * 1.8))
            box3(STONE, a - 0.75, ya, a + 0.75, yb, ZE + 1.2, ZE + 3.0)
            spec(DARK, a, c - nrm * 0.2, ZE + 1.5, 0.8, 1.1, nx, ny, 'round')
        else:
            box3(TRIM, c + min(0.0, nrm * 0.25), a - 1.25, c + max(0.0, nrm * 0.25), a + 1.25, 13.5, 13.9)
            xa, xb = sorted((c - nrm * 0.2, c - nrm * 1.8))
            box3(STONE, xa, a - 0.75, xb, a + 0.75, ZE + 1.2, ZE + 3.0)
            spec(DARK, c - nrm * 0.2, a, ZE + 1.5, 0.8, 1.1, nx, ny, 'round')


def front_pavilion(cx, cy, half, depth, apex, doors=1):
    """An avant-corps facing -y: it steps forward, columns up its upper storeys, a pediment."""
    box3(STONE, cx - half, cy - depth, cx + half, cy + 0.5, -0.2, ZE + 0.6)
    box3(TRIM, cx - half - 0.5, cy - depth - 0.5, cx + half + 0.5, cy + 0.5, ZE - 0.6, ZE + 0.6)
    prism = [(cx - half - 0.4, ZE + 0.6), (cx + half + 0.4, ZE + 0.6), (cx, apex)]
    add_prism(TRIM, [TRIM.verts.new(P(x, cy - depth - 0.4, z)) for x, z in prism], [TRIM.verts.new(P(x, cy + 0.5, z)) for x, z in prism])
    inner = [(cx - half + 1.2, ZE + 1.1), (cx + half - 1.2, ZE + 1.1), (cx, apex - 1.0)]
    add_prism(STONE, [STONE.verts.new(P(x, cy - depth - 0.55, z)) for x, z in inner], [STONE.verts.new(P(x, cy - depth, z)) for x, z in inner])
    n = 5
    for i in range(n + 1):
        x = cx - half + 2 * half * i / n
        cylinder(f'col{cx:.0f}{i}', M['wrTrim'], 0.55 * S, (ZE - 0.6 - 7.4) * S, P(x, cy - depth - 0.2, 7.4), segs=14)
    for i in range(n):
        x = cx - half + 2 * half * (i + 0.5) / n
        if doors and abs(x - cx) < half * 0.62:
            spec(DARK, x, cy - depth, 0.0, 2.3, 4.9, 0.0, -1.0, 'round')
        else:
            spec(GLASS, x, cy - depth, 1.4, 1.5, 3.8, 0.0, -1.0, 'round')
        spec(GLASS, x, cy - depth, 8.3, 1.8, 5.0, 0.0, -1.0, 'round')
        spec(GLASS, x, cy - depth, 15.8, 1.5, 3.0, 0.0, -1.0, 'rect')


# ------------------------------------------------------------------ the wings, with their light courts
for sx in (-1, 1):
    def T(xa, ya, xb, yb):
        a, b = sorted((sx * xa, sx * xb))
        tract(a, ya, b, yb)
    T(WI, Y0, WX, Y0 + 11.0)
    T(WI, -8.0, WX, 4.0)
    T(WI, Y1 - 11.0, WX, Y1)
    T(WX - 11.0, Y0, WX, Y1)
    T(WI, Y0, WI + 11.0, Y1)
    a0, a1 = sorted((sx * WI, sx * WX))
    facade('x', Y0, a0, a1, -1.0, skip=[(sx * 45.0 - 10.0, sx * 45.0 + 10.0)])
    front_pavilion(sx * 45.0, Y0, 9.5, 1.6, ZE + 6.0, doors=0)
facade('y', -WX, Y0, Y1, -1.0)
facade('y', WI, Y0, YC, -1.0)
facade('y', -WI, Y0, YC, 1.0)
facade('y', WX, Y0, Y1, 1.0)

# ------------------------------------------------------------------ the corps de logis on the court
tract(-WI, YC, WI, Y1)
facade('x', YC, -WI, WI, -1.0, skip=[(-10.5, 10.5)])
front_pavilion(0.0, YC, 10.0, 2.6, ZE + 7.5, doors=1)
box3(STONE, -7.0, YC, 7.0, YC + 12.0, ZE, ZE + 3.2)                             # its raised attic behind the pediment
mansard(-7.0, YC, 7.0, YC + 12.0, ZE + 3.2)

# ------------------------------------------------------------------ the court and the square: paving, lamps, people
slab('court', M['wrCourt'], [P(x, y, 0)[:2] for x, y in ((-WI, Y0), (WI, Y0), (WI, YC), (-WI, YC))], G - 0.004, G + 0.001)
LAMPS = bmesh.new()
for x in (-30.0, -15.0, 15.0, 30.0):
    for y in (-51.0, -64.0):
        if rad(x, y) < RC - 3.0:
            q = P(x, y, 0.0)
            bmesh.ops.create_cone(LAMPS, cap_ends=True, segments=8, radius1=0.12 * S, radius2=0.1 * S, depth=4.5 * S, matrix=Matrix.Translation((q.x, q.y, q.z + 2.25 * S)))
            bmesh.ops.create_cone(LAMPS, cap_ends=True, segments=8, radius1=0.4 * S, radius2=0.2 * S, depth=0.8 * S, matrix=Matrix.Translation((q.x, q.y, q.z + 4.8 * S)))
finish('lamps', LAMPS, M['iron'], smooth_sides=False)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-60.0, 60.0), rng.uniform(-76.0, -44.0)) for _ in range(40)] + [(rng.uniform(-19.0, 19.0), rng.uniform(-40.0, -11.0)) for _ in range(16)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('stone', STONE, M['wrStone'], smooth_sides=False)
finish('trim', TRIM, M['wrTrim'], smooth_sides=False)
finish('slate', SLATE, M['wrSlate'], smooth_sides=False)
glazed('windows', GLASS, M['wrTrim'], depth=0.35 * S, bars=False)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('wurzburg')
