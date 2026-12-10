# Great Zimbabwe in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit):
# the Great Enclosure's sweeping oval of mortarless granite, its wall battered on the outside and
# rising to its highest where the chevron band of stones runs along its top, its rounded entrances;
# inside, the narrow parallel passage and the solid Conical Tower with the little one beside it; the
# Hill Complex behind on its granite kopje, its walls built between and over the great boulders; the
# dry savanna grass, msasa trees in their bronze and green, the paths (the soapstone birds, being
# sculpture, left out), and visitors.
# Run: blender -b --factory-startup -P great-zimbabwe.py -- great-zimbabwe-1024.png 1024 great-zimbabwe.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1450)
S = 0.02                        # scene units per metre


def ashlar(name, base, mortar, vary, w, h, rough=0.82):
    """Coursed ashlar on every face: blocks w x h metres, laid on x and z on the faces turned to y, on
    y and z on those turned to x, and as paving on the tops."""
    mat = material(name, base, rough, vary=vary, vary_scale=12)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    cols, facs = [], []
    for a, b in (('X', 'Z'), ('Y', 'Z'), ('X', 'Y')):
        comb = n.new('ShaderNodeCombineXYZ')
        l.new(sep.outputs[a], comb.inputs['X'])
        l.new(sep.outputs[b], comb.inputs['Y'])
        br = n.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = (1, 1, 1, 1)
        br.inputs['Color2'].default_value = (0.86, 0.85, 0.83, 1)
        br.inputs['Mortar'].default_value = lin(mortar)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = 0.07 * S
        br.inputs['Brick Width'].default_value = w * S
        br.inputs['Row Height'].default_value = h * S
        l.new(comb.outputs['Vector'], br.inputs['Vector'])
        cols.append(br.outputs['Color'])
        facs.append(br.outputs['Fac'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])           # the object's own normal, as the blocks are laid in its space
    pick = []
    for axis in ('X', 'Z'):
        ab = n.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        l.new(nsep.outputs[axis], ab.inputs[0])
        gt = n.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = 0.5
        l.new(ab.outputs[0], gt.inputs[0])
        pick.append(gt.outputs[0])

    def choose(kind, outs):
        m1 = n.new('ShaderNodeMix')
        m1.data_type = kind
        l.new(pick[0], m1.inputs['Factor'])
        key = 'A' if kind == 'RGBA' else 2
        sa, sb = (m1.inputs['A'], m1.inputs['B']) if kind == 'RGBA' else (m1.inputs[2], m1.inputs[3])
        l.new(outs[0], sa)
        l.new(outs[1], sb)
        m2 = n.new('ShaderNodeMix')
        m2.data_type = kind
        l.new(pick[1], m2.inputs['Factor'])
        ta, tb = (m2.inputs['A'], m2.inputs['B']) if kind == 'RGBA' else (m2.inputs[2], m2.inputs[3])
        l.new(m1.outputs['Result'] if kind == 'RGBA' else m1.outputs[0], ta)
        l.new(outs[2], tb)
        return m2.outputs['Result'] if kind == 'RGBA' else m2.outputs[0]

    colour = choose('RGBA', cols)
    fac = choose('FLOAT', facs)
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    src = bsdf.inputs['Base Color'].links[0].from_socket
    l.new(src, mul.inputs['A'])
    l.new(colour, mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.55
    bump.inputs['Distance'].default_value = 0.0015
    l.new(fac, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['granite'] = ashlar('graniteCourses', '#8e8576', '#6e665a', '#a29988', 0.8, 0.3)
M['chevron'] = material('chevronStones', '#9d9381', 0.85, vary='#8a8170', vary_scale=200, bump=0.5, bump_scale=900)
M['boulder'] = material('kopjeGranite', '#7f796c', 0.9, vary='#968f7f', vary_scale=12, bump=0.8, bump_scale=200)
M['savanna'] = material('savannaGrass', '#a49c5e', 0.95, vary='#918b50', vary_scale=40, bump=0.4, bump_scale=700)
M['kopje'] = material('kopjeSlope', '#8e8c5c', 0.95, vary='#7f7d52', vary_scale=30, bump=0.6, bump_scale=500)
M['path'] = material('earthPath', '#a8865e', 0.95, vary='#9a7a54', vary_scale=60)
M['msasa'] = material('msasaBronze', '#a5582f', 0.7, vary='#b8693a', vary_scale=60, bump=0.4, bump_scale=300)
M['msasaGreen'] = material('msasaGreen', '#6c8a3a', 0.7, vary='#7c9946', vary_scale=60, bump=0.4, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['savanna']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, -10.0               # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def strip(bm, pts, t0, t1, flip=False):
    """A dry-stone wall along points (x, y, z base, height, outward normal (nx, ny)): its inner face
    upright, its outer face battered from t0 thick at the foot to t1 at the top; ends closed."""
    rows = []
    for x, y, zb, h, (nx, ny) in pts:
        if flip:
            nx, ny = -nx, -ny
        ib = P(x - nx * t0 / 2, y - ny * t0 / 2, zb)
        it = P(x - nx * t0 / 2, y - ny * t0 / 2, zb + h)
        ob = P(x + nx * t0 / 2, y + ny * t0 / 2, zb)
        ot = P(x + nx * (t1 - t0 / 2), y + ny * (t1 - t0 / 2), zb + h)
        rows.append([bm.verts.new(v) for v in (ob, ot, it, ib)])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((a[k], b[k], b[j], a[j]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))


def ellipse_pts(cx, cy, a, b, th0, th1, hf, zb=0.0, step=1.5):
    n = max(2, int(abs(th1 - th0) * (a + b) / 2 / step))
    out = []
    for i in range(n + 1):
        t = th0 + (th1 - th0) * i / n
        x, y = cx + a * math.cos(t), cy + b * math.sin(t)
        nx, ny = math.cos(t) / a, math.sin(t) / b
        L = math.hypot(nx, ny)
        out.append((x, y, zb, hf(t), (nx / L, ny / L)))
    return out


wall = bmesh.new()
chev = bmesh.new()

# ------------------------------------------------------------------ the Great Enclosure
EX, EY, EA, EB = 0.0, -5.0, 46.0, 34.0
THC = math.radians(-60.0)                      # where the wall is highest, the chevrons along it


def height(t):
    return 6.0 + 5.0 * max(0.0, math.cos(t - THC)) ** 3 + 0.6 * math.sin(3.0 * t)


GAPS = [math.radians(d) for d in (100.0, 190.0, 214.0)]
gw = 3.0 / ((EA + EB) / 2)
for g0, g1 in zip(GAPS, GAPS[1:] + [GAPS[0] + 2 * math.pi]):
    strip(wall, ellipse_pts(EX, EY, EA, EB, g0 + gw, g1 - gw, height), 5.2, 3.6)
# the chevron band, a double zigzag of set stones along the top of the highest stretch
for t in [THC + math.radians(-34.0 + 68.0 * i / 260) for i in range(261)]:
    x, y = EX + EA * math.cos(t), EY + EB * math.sin(t)
    nx, ny = math.cos(t) / EA, math.sin(t) / EB
    L = math.hypot(nx, ny)
    nx, ny = nx / L, ny / L
    h = height(t)
    s = (t - THC) * (EA + EB) / 2
    for row in (0.0, 0.7):
        w = abs(((s / 1.6) % 2.0) - 1.0)
        z = h - 2.6 + row + 0.9 * w
        tz = 5.2 / 2 - (5.2 - 3.6) * (z / h)
        q = P(x + nx * (tz + 0.12), y + ny * (tz + 0.12), z)
        bmesh.ops.create_cube(chev, size=1.0, matrix=Matrix.Translation(q) @ Matrix.Rotation(math.atan2(ny, nx), 4, 'Z') @ Matrix.Diagonal((0.32 * S, 0.62 * S, 0.24 * S, 1)))
# the parallel passage's inner wall, the inner enclosures
strip(wall, ellipse_pts(EX, EY, EA - 7.5, EB - 7.5, math.radians(-62.0), math.radians(24.0), lambda t: 7.4), 2.6, 1.8)
strip(wall, ellipse_pts(EX + 30.0, EY + 4.0, 9.0, 7.5, math.radians(60.0), math.radians(250.0), lambda t: 3.6), 1.8, 1.3)
strip(wall, ellipse_pts(EX - 8.0, EY + 4.0, EA - 22.0, EB - 16.0, math.radians(110.0), math.radians(260.0), lambda t: 3.2), 1.8, 1.3)
strip(wall, ellipse_pts(EX - 16.0, EY - 6.0, 8.0, 6.0, math.radians(-40.0), math.radians(200.0), lambda t: 2.6), 1.6, 1.2)
finish('enclosureWalls', wall, M['granite'], smooth_sides=True)
finish('chevrons', chev, M['chevron'], smooth_sides=False)
TX, TY = EX + 33.5, EY + 3.6                    # the Conical Tower and the little one
lathe('conicalTower', M['granite'], [(2.8 * S, 0.0), (2.55 * S, 3.0 * S), (1.9 * S, 7.0 * S), (1.15 * S, 9.4 * S), (1.0 * S, 9.6 * S), (0.0, 9.6 * S)], P(TX, TY, 0.0), segs=40)
lathe('littleTower', M['granite'], [(1.2 * S, 0.0), (0.95 * S, 2.0 * S), (0.55 * S, 3.4 * S), (0.0, 3.4 * S)], P(TX - 5.5, TY - 3.0, 0.0), segs=24)

# ------------------------------------------------------------------ the Hill Complex on its kopje
KX, KY, KR, KH = -30.0, 50.0, 20.0, 24.0


def mound(d):
    f = max(0.0, 1.0 - (d / KR) ** 2)
    return KH * f ** 0.75


lathe('kopje', M['kopje'], [((KR * (1 - i / 24)) * S, mound(KR * (1 - i / 24)) * S) for i in range(25)], P(KX, KY, 0.0), segs=64, sx=1.15, sy=0.85, smooth=True)
rocks = []
for k in range(90):
    a = rng.uniform(0, 2 * math.pi)
    d = KR * math.sqrt(rng.uniform(0.0, 0.95))
    x, y = KX + 1.15 * d * math.cos(a), KY + 0.85 * d * math.sin(a)
    r = rng.uniform(2.2, 5.5) * (1.35 - d / KR)
    q = P(x, y, mound(d) + r * 0.15)
    rocks.append(((q.x, q.y, q.z), r * S, rng.uniform(0.55, 0.85)))
blob_cloud('boulders', M['boulder'], rocks, subdivisions=2)
hill = bmesh.new()
for path, h in (([(-13.0, 3.0), (-9.0, 7.0), (-3.0, 9.0), (3.0, 9.4), (9.0, 7.0), (12.5, 2.0)], 4.6),
                ([(-10.0, -4.0), (-4.0, -7.5), (3.0, -8.0), (9.0, -4.0)], 3.8)):
    pts = []
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 1.5))
        for i in range(n + (1 if (bx, by) == path[-1] else 0)):
            f = i / n
            x, y = ax + (bx - ax) * f, ay + (by - ay) * f
            dx, dy = bx - ax, by - ay
            L = math.hypot(dx, dy)
            d = math.hypot(x / 1.15, y / 0.85)
            pts.append((KX + x, KY + y, mound(d) - 0.8, h + 0.8, (dy / L, -dx / L)))
    strip(hill, pts, 2.6, 1.8)
finish('hillWalls', hill, M['granite'], smooth_sides=True)

# ------------------------------------------------------------------ paths, msasa trees, visitors
for k, path in enumerate(([(-70.0, -48.0), (-50.0, -40.0), (-38.0, -33.0), (-34.0, -27.0)],
                          [(-50.0, -40.0), (-56.0, -12.0), (-52.0, 14.0), (-42.0, 30.0)])):
    left, right = [], []
    for n, (x, y) in enumerate(path):
        segs = []
        if n > 0:
            segs.append((x - path[n - 1][0], y - path[n - 1][1]))
        if n < len(path) - 1:
            segs.append((path[n + 1][0] - x, path[n + 1][1] - y))
        nx = sum(-dy / math.hypot(dx, dy) for dx, dy in segs)
        ny = sum(dx / math.hypot(dx, dy) for dx, dy in segs)
        L = math.hypot(nx, ny)
        nx, ny = nx / L, ny / L
        c = sum((-dy * nx + dx * ny) / math.hypot(dx, dy) for dx, dy in segs) / len(segs)
        w = 1.6 / max(0.5, c)
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    slab(f'path{k}', M['path'], [Q(x, y) for x, y in left + list(reversed(right))], Z0, Z0 + (0.1 + 0.03 * k) * S, margin=0.01)
shrubs, stones = [], []
for n in range(900):
    x, y = rng.uniform(-80.0, 80.0), rng.uniform(-80.0, 80.0)
    if math.hypot(x + XO, y + YO) > RC - 3.0:
        continue
    if ((x - EX) / (EA + 4.0)) ** 2 + ((y - EY) / (EB + 4.0)) ** 2 < 1.0 and ((x - EX) / (EA - 4.0)) ** 2 + ((y - EY) / (EB - 4.0)) ** 2 > 1.0:
        continue
    if ((x - KX) / (KR * 1.15)) ** 2 + ((y - KY) / (KR * 0.85)) ** 2 < 1.0:
        continue
    if rng.random() < 0.8:
        r = rng.uniform(0.7, 1.5)
        q = P(x, y, r * 0.4)
        shrubs.append(((q.x, q.y, q.z), r * S, 0.75))
    elif n % 3 == 0:
        r = rng.uniform(1.0, 2.6)
        q = P(x, y, r * 0.1)
        stones.append(((q.x, q.y, q.z), r * S, 0.55))
blob_cloud('shrubs', M['msasaGreen'], shrubs, subdivisions=1)
blob_cloud('stones', M['boulder'], stones, subdivisions=2)


def open_ground(x, y, m):
    if ((x - EX) / (EA + m)) ** 2 + ((y - EY) / (EB + m)) ** 2 < 1.0:
        return False
    if ((x - KX) / (KR * 1.15 + m * 0.4)) ** 2 + ((y - KY) / (KR * 0.85 + m * 0.4)) ** 2 < 1.0:
        return False
    return math.hypot(x + XO, y + YO) < RC - 6.0


k = 0
for n in range(400):
    x, y = rng.uniform(-110.0, 110.0), rng.uniform(-110.0, 110.0)
    if open_ground(x, y, 8.0):
        q = P(x, y, 0.0)
        tree(f'msasa{k}', q.x, q.y, rng.uniform(7.0, 10.0) * S, rng.uniform(3.2, 4.6) * S, 'msasa' if k % 3 == 0 else 'msasaGreen', z=Z0)
        k += 1
        if k >= 22:
            break
for i, (x, y, rot, shirt) in enumerate(((-44.0, -37.0, 1.0, 'red'), (-41.0, -35.5, 4.0, 'white'), (-4.0, -8.0, 1.6, 'blue'), (20.0, -12.0, 0.4, 'yellow'),
                                        (26.0, 4.0, 2.4, 'green'), (-55.0, -4.0, 1.4, 'denim'), (-48.0, -30.0, 0.8, 'white'))):
    q = P(x, y, 0.0)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=Z0)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('great-zimbabwe')
