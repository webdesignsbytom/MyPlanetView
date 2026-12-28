# Zhangjiajie (Wulingyuan, Hunan) in the high-quality look (hq.py, parts.py), laid out in metres: a forest of
# quartz-sandstone pillars filling the tile, packed close, a few tall stars and smaller ones between and
# behind. Each pillar is a bundle of joint-bounded columns: sheer faces, deep vertical fissures between
# the columns and clefts down their faces, square-ish broken corners, its bedding stepping in and out as
# real ledges and overhangs with recessed joints between the beds, a rough crown. Pines with twisted
# trunks and flat cloud-like crowns grow on the tops and cling to ledges and clefts down the faces. At the
# back the First Bridge Under Heaven, a natural stone arch spanning between two pillar tops. In the middle
# the Bailong Elevator climbs the face of a broad cliff: its steel frame set in a bay of the rock, braced,
# its sides glazed, three double-deck glass cars on their guide rails, standing on a concrete footing on a
# rock spur (the lower half of the lift runs inside the mountain), the lower station at the cliff's foot,
# the upper station at the top bridged to a railed viewing terrace on the clifftop. The valley floor is
# forest, the Golden Whip Stream winding across it with boulders in its bed, a flagged path along it with
# visitors, a stone arch bridge and a branch up to the lower station.
# Run: blender -b --factory-startup -P zhangjiajie.py -- zhangjiajie-1024.png 1024 zhangjiajie.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import kdtree
from mathutils.bvhtree import BVHTree

setup(base=False)
PL = Plan(0.015, origin=(0.0, 0.0))
S = PL.S
R = PL.reach
K = Kit(PL)
rng = random.Random(32032)
CA, SA = math.cos(math.radians(32.0)), math.sin(math.radians(32.0))


def XY(u, v):
    """A spot given across the picture (u, to the right) and into it (v, away from the camera)."""
    return (CA * u + SA * v, -SA * u + CA * v)


def UV(x, y):
    return (CA * x - SA * y, SA * x + CA * y)


# ------------------------------------------------------------------ materials
def streaked(mat, layers):
    """Rain streaks and stains over a material: noise stretched down the rock."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    src = col.links[0].from_socket
    coord = n.new('ShaderNodeTexCoord')
    for colour, across, down, lo, hi, amount in layers:
        stretch = n.new('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = (1.0 / (across * S), 1.0 / (across * S), 1.0 / (down * S))
        l.new(coord.outputs['Object'], stretch.inputs[0])
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0
        tex.inputs['Detail'].default_value = 4.0
        l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = lo, (0.0, 0.0, 0.0, 1.0)
        ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = hi, (amount, amount, amount, 1.0)
        l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MIX'
        l.new(ramp.outputs['Color'], mix.inputs['Factor'])
        l.new(src, mix.inputs[6])
        mix.inputs[7].default_value = lin(colour)
        src = mix.outputs[2]
    l.new(src, col)
    return mat


def mossy(mat, colour, amount):
    """Moss and soil on the rock's upward faces (its ledges and crowns)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    src = col.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs[0])
    rng_ = n.new('ShaderNodeMapRange')
    rng_.inputs['From Min'].default_value, rng_.inputs['From Max'].default_value = 0.55, 0.9
    rng_.inputs['To Max'].default_value = amount
    l.new(sep.outputs['Z'], rng_.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(rng_.outputs['Result'], mix.inputs['Factor'])
    l.new(src, mix.inputs[6])
    mix.inputs[7].default_value = lin(colour)
    l.new(mix.outputs[2], col)
    return mat


M['zjRock'] = cavity(mossy(streaked(material('zjRock', '#a6987f', 0.9, vary='#bbae96', vary_scale=0.12 / S, bump=0.6, bump_scale=0.8 / S),
                                    (('#5a554d', 2.0, 24.0, 0.46, 0.66, 0.8), ('#cfc7b3', 3.0, 12.0, 0.50, 0.66, 0.55),
                                     ('#a7825a', 8.0, 20.0, 0.56, 0.72, 0.45), ('#3f4436', 1.3, 8.0, 0.58, 0.74, 0.6))),
                             '#617241', 0.75), 1.6 * S, 0.5)


def ground_and_stream():
    """The forest floor, and where the ground's 'water' attribute says so the Golden Whip Stream's clear
    jade water, matte, deeper green in its bed ('deep'), the waterline a smooth curve."""
    mat = material('zjGround', '#6a8c45', 0.92, vary='#5f8140', vary_scale=0.06 / S, bump=0.3, bump_scale=0.8 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    water = n.new('ShaderNodeBsdfPrincipled')
    water.inputs['Roughness'].default_value = 0.5
    deep = n.new('ShaderNodeAttribute')
    deep.attribute_name = 'deep'
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#74a898')
    ramp.color_ramp.elements[1].color = lin('#3f7a6c')
    l.new(deep.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], water.inputs['Base Color'])
    wetness = n.new('ShaderNodeAttribute')
    wetness.attribute_name = 'water'
    edge = n.new('ShaderNodeMapRange')
    edge.inputs['From Min'].default_value, edge.inputs['From Max'].default_value = 0.46, 0.54
    l.new(wetness.outputs['Fac'], edge.inputs['Value'])
    mix = n.new('ShaderNodeMixShader')
    l.new(edge.outputs['Result'], mix.inputs['Fac'])
    l.new(n['Principled BSDF'].outputs['BSDF'], mix.inputs[1])
    l.new(water.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], n['Material Output'].inputs['Surface'])
    return mat


M['zjGround'] = ground_and_stream()
PINE = [material(f'zjPine{k}', c, 0.85, vary=v, vary_scale=0.2 / S, bump=0.45, bump_scale=0.5 / S)
        for k, (c, v) in enumerate((('#32522e', '#3a5c34'), ('#3e6136', '#466a3c'), ('#294627', '#304f2d')))]
LEAF = [material(f'zjLeaf{k}', c, 0.85, vary=v, vary_scale=0.15 / S, bump=0.45, bump_scale=0.45 / S)
        for k, (c, v) in enumerate((('#4c7a37', '#55833f'), ('#5d8d40', '#669647'), ('#6e9b47', '#77a44f'), ('#426e39', '#4a7741')))]
SHRUB = [material(f'zjShrub{k}', c, 0.85, vary=v, vary_scale=0.25 / S, bump=0.4, bump_scale=0.5 / S)
         for k, (c, v) in enumerate((('#54803c', '#5d8943'), ('#6a9446', '#729c4c')))]
M['zjBoulder'] = cavity(material('zjBoulder', '#a7a092', 0.85, vary='#b8b2a5', vary_scale=0.5 / S, bump=0.4, bump_scale=1.5 / S), 0.6 * S, 0.6)
ROLES = {
    'steel': material('zjSteel', '#8e979b', 0.42, vary='#858e92', vary_scale=0.3 / S, metallic=0.35),
    'glass': material('zjGlass', '#4f7487', 0.22, vary='#5b8296', vary_scale=0.2 / S, metallic=0.15, coat=0.35),
    'car': material('zjCar', '#efefea', 0.5),
    'carGlass': material('zjCarGlass', '#8fb5c6', 0.18, vary='#a3c4d2', vary_scale=0.6 / S, metallic=0.1, coat=0.4),
    'wall': cavity(material('zjWall', '#d7d2c5', 0.8, vary='#cdc8bb', vary_scale=0.4 / S), 0.6 * S, 0.6),
    'trim': cavity(material('zjTrim', '#eceae3', 0.7), 0.4 * S, 0.65),
    'concrete': cavity(material('zjConcrete', '#bcb7ab', 0.85, vary='#b1ac9f', vary_scale=0.5 / S, bump=0.2, bump_scale=3.0 / S), 0.6 * S, 0.6),
    'paving': cavity(material('zjPaving', '#b9b2a2', 0.85, vary='#aca594', vary_scale=0.6 / S, bump=0.2, bump_scale=3.0 / S), 0.4 * S, 0.6),
    'flag': cavity(material('zjFlag', '#b8b0a0', 0.88, vary='#a29b8b', vary_scale=0.9 / S, bump=0.3, bump_scale=3.0 / S), 0.5 * S, 0.55),
    'stone': cavity(material('zjBridgeStone', '#aaa395', 0.86, vary='#b9b2a3', vary_scale=0.7 / S, bump=0.35, bump_scale=2.5 / S), 0.6 * S, 0.5),
    'rail': material('zjRail', '#596266', 0.45, metallic=0.4),
    'trunk': M['trunk'],
}


# ------------------------------------------------------------------ the stream and the paths
def catmull(ctrl, step=0.5):
    """Points every `step` metres or so along a Catmull-Rom curve through ctrl."""
    P = [Vector(ctrl[0])] + [Vector(c) for c in ctrl] + [Vector(ctrl[-1])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1].copy())
    return out


def line_tree(pts):
    t = kdtree.KDTree(len(pts))
    for i, q in enumerate(pts):
        t.insert((q.x, q.y, 0.0), i)
    t.balance()
    return t


STREAM_UV = ((-112, -12), (-86, -34), (-60, -48), (-34, -52), (-16, -54), (-6, -62), (0, -72), (12, -78), (36, -76), (58, -71), (78, -76), (98, -84))
STREAM = catmull([XY(u, v) for u, v in STREAM_UV], 0.5)
FLOW = line_tree(STREAM)
MAIN_UV = ((-104, -30), (-86, -46), (-60, -60), (-36, -63.5), (-15.5, -64.6), (5.5, -63.4), (24, -62), (46, -60), (66, -56), (86, -43), (104, -24))
BRANCH_UV = ((40, -60.5), (42, -46), (45.5, -30), (47, -18.5))
PATHS = [catmull([XY(u, v) for u, v in MAIN_UV], 0.4), catmull([XY(u, v) for u, v in BRANCH_UV], 0.4)]
PATH_PTS = [q for p in PATHS for q in p]
PATH_TREE = line_tree(PATH_PTS)


def wet(x, y):
    """How far (x, y) stands from the stream's water, in metres; below 0 in it."""
    co, i, d = FLOW.find((x, y, 0.0))
    return d - 4.8 - 0.8 * math.sin(i / 37.0)


def path_gap(x, y):
    return PATH_TREE.find((x, y, 0.0))[2]


# ------------------------------------------------------------------ the pillars' plan
# (name, u, v, width, depth, height, turn, columns across, columns deep, taper)
PILLARS = [
    ('First Bridge west pillar', -62, 50, 18, 16, 128, -9, 2, 2, 0.10),
    ('First Bridge east pillar', -24, 66, 18, 16, 126, -9, 2, 2, -0.04),
    ('Back pillar', 10, 76, 20, 16, 116, 20, 3, 2, 0.12),
    ('Back east pillar', 48, 62, 18, 15, 108, -15, 2, 2, 0.10),
    ('West pillar', -72, 14, 18, 16, 96, 25, 2, 2, 0.14),
    ('Slender star', -8, 40, 13, 12, 140, 5, 2, 1, 0.12),
    ('East star', 72, 24, 17, 15, 128, 10, 2, 2, 0.10),
    ('West front pillar', -62, -24, 15, 13, 70, 40, 2, 1, 0.12),
    ('Low pillar by the stream', -40, -30, 12, 11, 52, 15, 1, 2, 0.10),
    ('East front pillar', 62, -22, 14, 12, 80, -20, 2, 1, 0.14),
    ('East edge pillar', 80, 2, 11, 10, 96, 5, 1, 1, -0.05),
    ('Middle pillar', -28, 0, 11, 10, 84, -12, 1, 2, 0.10),
    ('Front spire', -8, -20, 9, 8, 46, 30, 1, 1, 0.16),
    ('Hidden west pillar', -46, 30, 12, 11, 74, 35, 2, 1, 0.12),
    ('West needle', -20, 20, 7, 6, 58, 12, 1, 1, 0.14),
    ('East needle', 58, 40, 8, 7, 70, -25, 1, 1, 0.14),
]
EC = XY(28, 16)                                     # the Bailong cliff's middle; it stands square, its face to the south
FOOTS = []                                          # (cx, cy, turn, half width, half depth): the forest and the ground keep to them

ROCK = bmesh.new()
LEDGES, CLEFTS, TOPS = [], [], []


def outline(rect, off, ch, jit, cut, inset):
    """A column's section: its rect pushed out by off (each side), its corners broken off by ch, each
    side's middle points nudged by jit, its cleft (cut: (fraction, half width, depth) or None; the same
    count of points whatever the depth) and the whole drawn in by inset (a bedding joint)."""
    x0, y0, x1, y1 = rect
    X0, X1 = x0 - off[3] + inset, x1 + off[1] - inset
    Y0, Y1 = y0 - off[0] + inset, y1 + off[2] - inset
    C = ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))
    pts = []
    for i in range(4):
        (ax, ay), (bx, by) = C[i], C[(i + 1) % 4]
        L = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / L, (by - ay) / L
        nx, ny = dy, -dx
        ca = min(ch[i] + inset * 0.5, L * 0.3)
        cb = min(ch[(i + 1) % 4] + inset * 0.5, L * 0.3)
        span = L - ca - cb
        row = [(ca, 0.0)]
        if cut[i] is None:
            row += [(ca + span * f, j) for f, j in zip((0.2, 0.4, 0.6, 0.8), jit[i])]
        else:
            f, hw, dep = cut[i]
            hw = min(hw, span * 0.12)
            t = ca + span * f
            row += [(ca + span * 0.1, jit[i][0]), (ca + span * 0.25, jit[i][1]), (t - hw, 0.0), (t - hw * 0.3, -dep), (t + hw * 0.3, -dep),
                    (t + hw, 0.0), (ca + span * 0.75, jit[i][2]), (ca + span * 0.9, jit[i][3])]
        row.append((L - cb, 0.0))
        pts += [(ax + dx * t + nx * n_, ay + dy * t + ny * n_) for t, n_ in row]
    return pts


SIDE = (((0, 0), (1, 0), (0, -1)), ((1, 0), (0, 1), (1, 0)), ((1, 1), (-1, 0), (0, 1)), ((0, 1), (0, -1), (-1, 0)))


def side_point(rect, i, t, out):
    """A point on side i of a rect (0 south, 1 east, 2 north, 3 west), t along it (0 to 1), out from it."""
    x0, y0, x1, y1 = rect
    (cx, cy), (dx, dy), (nx, ny) = SIDE[i]
    L = (x1 - x0) if i % 2 == 0 else (y1 - y0)
    sx, sy = (x0, x1)[cx], (y0, y1)[cy]
    return sx + dx * t * L + nx * out, sy + dy * t * L + ny * out


def rock_column(tw, rect, beds, seams, top, ext, rr, clamp=None, crown='rough', plants=(True, True, True, True), clefts=True, tops=True):
    """One joint-bounded column of a pillar: its beds stacked from below the ground to `top`, each a
    sheer block whose sides step out or in from the last (ledges over, overhangs under), a recessed joint
    at each bed's foot, its corners broken, clefts down its wider faces; a rough crown. ext: which sides
    face out (the rest are joints inside the pillar); clamp: limits on a side's step (the lift's bay)."""
    clamp = clamp or {}
    x0, y0, x1, y1 = rect
    Ls = (x1 - x0, y1 - y0, x1 - x0, y1 - y0)
    kind = []
    for a, b in ((3, 0), (0, 1), (1, 2), (2, 3)):
        kind.append('outer' if ext[a] and ext[b] else ('joint' if ext[a] or ext[b] else 'inner'))
    cj = [rr.uniform(1.0, 2.1) for _ in range(4)]
    cuts = []
    for i in range(4):
        if clefts and ext[i] and i not in clamp and Ls[i] > 6.0 and rr.random() < 0.85:
            cuts.append((rr.uniform(0.4, 0.6), rr.uniform(0.6, 1.1), rr.uniform(1.3, 2.4), rr.uniform(-6.0, top * 0.3), rr.uniform(top * 0.6, top + 6.0)))
        else:
            cuts.append(None)
    zs, ss = [], []
    for k, b in enumerate(beds):
        if b < top - 2.8:
            zs.append(b + (rr.uniform(-0.25, 0.25) if k else 0.0))
            ss.append(seams[k])
    zs.append(top)
    nb = len(zs) - 1

    def lim(i, o):
        lo, hi = clamp.get(i, (-0.9, 1.5))
        return max(lo, min(hi, o))

    rings = []

    def ring(z, o, ch, jit, cut, inset, zj=0.0):
        rings.append([(x, y, z + (rr.uniform(-zj, zj) if zj else 0.0)) for x, y in outline(rect, o, ch, jit, cut, inset)])

    off = [lim(i, rr.uniform(-0.2, 0.5)) if ext[i] else 0.0 for i in range(4)]
    prev = None
    for k in range(nb):
        zb, zt = zs[k], zs[k + 1]
        merged = k > 0 and ss[k] == 0.0              # no joint here: the face runs on unbroken from the bed below
        new = []
        for i in range(4):
            if merged:
                new.append(prev[i])
            elif ext[i]:
                o = 0.7 * off[i] + 0.3 * 0.25 + rr.gauss(0.0, 0.26)
                if rr.random() < 0.07:
                    o += rr.uniform(0.7, 1.3)          # a bed standing out: a ledge on it, an overhang under it
                new.append(lim(i, o))
            else:
                new.append(rr.gauss(0.0, 0.05))
        off = new
        oc = [lim(i, off[i] + rr.uniform(-0.2, 0.2)) if ext[i] else off[i] for i in range(4)]
        ch = []
        for c in range(4):
            if kind[c] == 'outer':
                ch.append(rr.uniform(2.6, 3.6) if rr.random() < 0.12 else rr.uniform(0.5, 1.9))
            elif kind[c] == 'joint':
                ch.append(max(0.5, cj[c] + rr.gauss(0.0, 0.15)))
            else:
                ch.append(0.3)
        jit = [tuple(rr.gauss(0.0, 0.24) for _ in range(4)) if ext[i] and i not in clamp else (0.0,) * 4 for i in range(4)]
        cut = [None if c is None else (c[0], c[1], c[2] if c[3] <= (zb + zt) / 2 <= c[4] else 0.0) for c in cuts]
        if k == 0:
            ring(zb, off, ch, jit, cut, 0.0)
        elif not merged:
            s = ss[k]
            sh = min(0.3 + s * 0.6, (zt - zb) * 0.3)
            ring(zb + 0.05, off, ch, jit, cut, s, 0.1)
            ring(zb + 0.05 + sh, off, ch, jit, cut, 0.0, 0.1)
            # what the bed below leaves bare in front of this one is a ledge: plants take to some
            for i in range(4):
                if ext[i] and plants[i] and prev[i] - off[i] > 0.55 and zb > 4.0:
                    t = rr.uniform(0.15, 0.85)
                    lx, ly = side_point(rect, i, t, (prev[i] + off[i]) / 2)
                    nx, ny = SIDE[i][2]
                    wx, wy = tw(lx, ly, zb)
                    qx, qy = tw(lx + nx, ly + ny, zb)
                    LEDGES.append((wx, wy, zb, qx - wx, qy - wy, prev[i] - off[i]))
        if zt - zb > 3.0:
            jit2 = [tuple(a + rr.gauss(0.0, 0.16) for a in j) if ext[i] and i not in clamp else j for i, j in enumerate(jit)]
            ring((zb + zt) / 2, [(off[i] + oc[i]) / 2 for i in range(4)], ch, jit2, cut, 0.0, 0.08)
        ring(zt, oc, ch, jit, cut, 0.0)
        for i, c in enumerate(cut):
            if c is not None and c[2] > 0.0 and plants[i] and zt > 6.0 and rr.random() < 0.25:
                lx, ly = side_point(rect, i, cuts[i][0], -c[2] * 0.3)
                nx, ny = SIDE[i][2]
                z = rr.uniform(zb + 0.5, zt - 0.3)
                wx, wy = tw(lx, ly, z)
                qx, qy = tw(lx + nx, ly + ny, z)
                CLEFTS.append((wx, wy, z, qx - wx, qy - wy))
            if ext[i] and plants[i] and zt > 8.0 and rr.random() < 0.06:  # a tuft rooted in a crack of the face
                lx, ly = side_point(rect, i, rr.uniform(0.15, 0.85), off[i] - 0.15)
                nx, ny = SIDE[i][2]
                z = rr.uniform(zb + 0.5, zt - 0.3)
                wx, wy = tw(lx, ly, z)
                qx, qy = tw(lx + nx, ly + ny, z)
                CLEFTS.append((wx, wy, z, qx - wx, qy - wy))
        prev = oc
    last_ch, last_jit, last_cut = ch, jit, [None if c is None else (c[0], c[1], 0.0) for c in cut]
    if crown == 'flat':
        ring(top, [o - 0.5 for o in prev], last_ch, last_jit, last_cut, 0.0)
        cz = top
    else:
        ins = min(rr.uniform(1.0, 2.2), min(Ls) * 0.25)
        ring(top + rr.uniform(0.4, 1.0), [o - ins for o in prev], last_ch, last_jit, last_cut, 0.0, 0.35)
        cz = top + rr.uniform(1.2, 2.2)
    vs = [[ROCK.verts.new(PL.p(*tw(x, y, z), z)) for x, y, z in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            ROCK.faces.new((a[k], a[j], b[j], b[k]))
    ROCK.faces.new(list(reversed(vs[0])))
    c = ROCK.verts.new(PL.p(*tw((x0 + x1) / 2, (y0 + y1) / 2, cz), cz))
    for k in range(n):
        ROCK.faces.new((vs[-1][k], vs[-1][(k + 1) % n], c))
    if tops:
        TOPS.append((tw, rect, top, rr.random()))


def frame(cx, cy, turn, h, taper, rr):
    """A pillar's placing: local metres to the tile, narrowing with height by taper, wandering a little."""
    a = math.radians(turn)
    ca, sa = math.cos(a), math.sin(a)
    ph = [rr.uniform(0.0, math.tau) for _ in range(2)]

    def tw(lx, ly, z):
        t = max(0.0, z) / h
        f = 1.0 - taper * t
        X = lx * f + 0.9 * math.sin(t * 2.6 + ph[0]) * min(1.0, t * 4)
        Y = ly * f + 0.8 * math.sin(t * 3.1 + ph[1]) * min(1.0, t * 4)
        return (cx + X * ca - Y * sa, cy + X * sa + Y * ca)
    return tw


def bedding(rr, h):
    beds = [-3.0]
    z = rr.uniform(1.5, 4.0)
    while z < h + 6.0:
        beds.append(z)
        z += rr.uniform(3.5, 9.5)
    seams = [0.0]
    for _ in beds[1:]:
        p = rr.random()
        seams.append(0.0 if p < 0.35 else (0.1 if p < 0.6 else (rr.uniform(0.25, 0.45) if p < 0.88 else rr.uniform(0.6, 0.9))))
    return beds, seams


def pillar(seed, name, u, v, w, d, h, turn, nx, ny, taper):
    rr = random.Random(seed)
    cx, cy = XY(u, v)
    FOOTS.append((cx, cy, math.radians(turn), w / 2, d / 2))
    tw = frame(cx, cy, turn, h, taper, rr)
    beds, seams = bedding(rr, h)
    xs = [-w / 2] + [-w / 2 + w * k / nx + rr.uniform(-0.1, 0.1) * w / nx for k in range(1, nx)] + [w / 2]
    ys = [-d / 2] + [-d / 2 + d * k / ny + rr.uniform(-0.1, 0.1) * d / ny for k in range(1, ny)] + [d / 2]
    g = rr.uniform(0.25, 0.45)
    cells = [(i, j) for i in range(nx) for j in range(ny)]
    tops = {c: h * rr.uniform(0.86, 0.99) for c in cells}
    tops[rr.choice(cells)] = h
    if len(cells) > 2 and rr.random() < 0.45:
        low = rr.choice([c for c in cells if tops[c] < h])
        tops[low] = h * rr.uniform(0.6, 0.8)
    core_top = min(tops.values()) - 3.0
    for (i, j) in cells:
        ext = (j == 0, i == nx - 1, j == ny - 1, i == 0)
        rect = (xs[i] + (0.0 if i == 0 else g), ys[j] + (0.0 if j == 0 else g), xs[i + 1] - (0.0 if i == nx - 1 else g), ys[j + 1] - (0.0 if j == ny - 1 else g))
        rock_column(tw, rect, beds, seams, tops[(i, j)], ext, rr)
    if nx * ny > 1:                                   # the pillar's heart behind its joints, so no light shows through low down
        m = 2.6
        rock_column(tw, (-w / 2 + m, -d / 2 + m, w / 2 - m, d / 2 - m), beds, seams, core_top, (False,) * 4, rr, crown='flat', clefts=False, tops=False)
    return tw


for k, spec in enumerate(PILLARS):
    pillar(400 + 37 * k, *spec)


# ------------------------------------------------------------------ the Bailong cliff and its bay
def ew(lx, ly, z):
    return (EC[0] + lx, EC[1] + ly)


FOOTS.append((EC[0], EC[1] - 5.0, 0.0, 20.0, 18.0))
er = random.Random(9090)
EB, ES = bedding(er, 150)
BAY = {1: (-0.8, 0.1)}
#            rect                         top    sides out (S, E, N, W)          clamp                 crown    plants (S, E, N, W)
for rect, top, ext, clamp, crown, plants in (
        ((-20.0, -13.0, -9.6, -1.35), 148.0, (True, True, False, True), {1: (-0.8, 0.1)}, 'rough', (True, False, True, True)),
        ((9.6, -13.0, 20.0, -1.35), 136.0, (True, False, False, True), {3: (-0.8, 0.1)}, 'rough', (True, True, True, False)),
        ((-20.0, -0.65, -9.95, 13.0), 144.0, (False, False, True, True), None, 'rough', (True,) * 4),
        ((9.95, -0.65, 20.0, 13.0), 142.0, (False, True, True, False), None, 'rough', (True,) * 4),
        ((-9.25, -9.2, 9.25, 13.0), 140.0, (True, False, True, False), {0: (-0.8, 0.0)}, 'flat', (False, True, True, True)),
        ((-9.25, -23.0, 9.25, -1.0), 40.0, (True, True, False, True), {0: (-0.5, 0.3)}, 'flat', (False, False, False, False))):
    rock_column(ew, rect, EB, ES, top, ext, er, clamp=clamp, crown=crown, plants=plants, tops=crown == 'rough')
rock_column(ew, (-17.4, -10.4, 17.4, 10.4), EB, ES, 37.0, (False,) * 4, er, crown='flat', clefts=False, tops=False)


# ------------------------------------------------------------------ the First Bridge Under Heaven
def first_bridge():
    """A natural stone arch between the two back pillars, its deck near their tops, thick at its ends
    and thin over the gap, broken by joints, shrubs and a pine on it."""
    br = random.Random(777)
    (ax, ay), (bx, by) = XY(-62, 50), XY(-24, 66)
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    nx, ny = -dy, dx
    s0, s1 = 6.0, L - 6.0
    rings = []
    N = 16
    for k in range(N + 1):
        t = k / N
        s = s0 + (s1 - s0) * t
        mid = 1.0 - (2 * t - 1) ** 2
        ztop = 104.0 + 1.2 * mid + br.uniform(-0.2, 0.2)
        thick = 3.2 + 9.0 * (2 * t - 1) ** 4 + br.uniform(-0.2, 0.2)
        hw = 2.8 + br.uniform(-0.3, 0.3) + 0.8 * (2 * t - 1) ** 2
        joint = 0.35 if k % 4 == 2 else 0.0
        sec = [(-hw, ztop - thick), (-hw * 0.8, ztop - thick - 0.5), (hw * 0.8, ztop - thick - 0.5), (hw, ztop - thick),
               (hw + 0.3 - joint, ztop - thick * 0.5), (hw - joint, ztop - 0.2), (hw * 0.6, ztop), (-hw * 0.6, ztop + 0.15),
               (-hw + joint, ztop - 0.2), (-hw - 0.25 + joint, ztop - thick * 0.5)]
        cx, cy = ax + dx * s, ay + dy * s
        rings.append([ROCK.verts.new(PL.p(cx + nx * q, cy + ny * q, z)) for q, z in sec])
        if 2 <= k <= N - 2 and br.random() < 0.7:
            LEDGES.append((cx + nx * br.uniform(-1.5, 1.5), cy + ny * br.uniform(-1.5, 1.5), ztop, 0.0, 0.0, 2.0))
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            ROCK.faces.new((a[k], a[j], b[j], b[k]))
    ROCK.faces.new(rings[0])
    ROCK.faces.new(list(reversed(rings[-1])))
    return (ax + dx * L / 2, ay + dy * L / 2)


BRIDGE_MID = first_bridge()


# ------------------------------------------------------------------ the ground
def foot_gap(x, y, pad=0.0):
    """How far (x, y) stands outside the nearest pillar's foot (below 0 inside it)."""
    best = 1e9
    for cx, cy, a, hw, hd in FOOTS:
        dx, dy = x - cx, y - cy
        lx = dx * math.cos(a) + dy * math.sin(a)
        ly = -dx * math.sin(a) + dy * math.cos(a)
        ox, oy = abs(lx) - hw - pad, abs(ly) - hd - pad
        d = math.hypot(max(ox, 0.0), max(oy, 0.0)) + min(max(ox, oy), 0.0)
        best = min(best, d)
    return best


def H(x, y):
    """The valley floor: the stream's bed at the turf's top, the banks rising from it, the floor gently
    rolling, a little talus banked against each pillar's foot."""
    w = wet(x, y)
    if w <= 0.0:
        return 0.0
    h = 1.15 * sst(0.0, 3.0, w) + 0.5 * sst(5.0, 22.0, w)
    h += (0.45 * math.sin(x / 15.0 + 1.3) * math.cos(y / 12.0) + 0.25 * math.sin((x - y) / 8.0) + 0.7) * sst(4.0, 14.0, w)
    g = foot_gap(x, y)
    if g < 12.0:
        h += 2.4 * math.exp(-(max(g, 0.0) / 5.0) ** 2) * sst(3.0, 10.0, w)
    return h


land = ground_tile(lambda x, y: H(x / S, y / S) * S, [M['zjGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
WETS = [wet(v.co.x / S, v.co.y / S) for v in land.data.vertices]
for key, values in (('deep', [sst(0.0, 3.5, -w) for w in WETS]), ('water', [min(1.0, max(0.0, 0.5 - w)) for w in WETS])):
    land.data.attributes.new(key, 'FLOAT', 'POINT').data.foreach_set('value', values)


# ------------------------------------------------------------------ the Bailong Elevator
def eb(role, x0, y0, x1, y1, z0, z1):
    K.box(role, EC[0] + x0, EC[1] + y0, EC[0] + x1, EC[1] + y1, z0, z1)


def strut(role, a, b, w, d=None):
    """A square member from a to b (E-local metres)."""
    pa = PL.p(EC[0] + a[0], EC[1] + a[1], a[2])
    pb = PL.p(EC[0] + b[0], EC[1] + b[1], b[2])
    v = pb - pa
    up = 'Y' if abs(v.normalized().y) < 0.9 else 'X'
    q = v.normalized().to_track_quat('Z', up).to_matrix().to_4x4()
    m = Matrix.Translation((pa + pb) / 2) @ q @ Matrix.Diagonal((w * S, (d or w) * S, v.length, 1.0))
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=m)


Z0, ZT = 40.9, 139.0
XC = (-8.5, -2.83, 2.83, 8.5)
YF, YB = -17.7, -9.7                                  # the frame's front and back faces
SHAFTS = (-5.67, 0.0, 5.67)
CY0, CY1 = -22.2, -18.3                               # the cars run outside the frame, in front of it
eb('concrete', -9.4, -22.8, 9.4, -9.3, 39.2, Z0)     # the footing and the bottom landing on the rock spur
for x in XC:
    eb('steel', x - 0.45, YF, x + 0.45, YF + 0.9, Z0 - 0.1, ZT + 0.05)
    eb('steel', x - 0.45, YB - 0.9, x + 0.45, YB, Z0 - 0.1, ZT + 0.05)
levels = [Z0 + 0.6 + 6.0 * k for k in range(17) if Z0 + 0.6 + 6.0 * k < ZT - 0.5]
for k, zz in enumerate(levels):
    eb('steel', -8.95, YF + 0.08, 8.95, YF + 0.82, zz - 0.35, zz + 0.35)
    eb('steel', -8.95, YB - 0.82, 8.95, YB - 0.08, zz - 0.35, zz + 0.35)
    for x in XC:
        eb('steel', x - 0.38, YF + 0.85, x + 0.38, YB - 0.85, zz - 0.3, zz + 0.3)
    if k % 2 == 0:
        for x in XC:                                  # ties back into the rock
            eb('steel', x - 0.25, YB - 0.2, x + 0.25, YB + 2.2, zz - 0.22, zz + 0.22)
    if zz + 6.0 < ZT:
        for x in (XC[0], XC[-1]):                     # the sides braced crosswise
            strut('steel', (x - 0.03, YF + 0.5, zz + 0.3), (x - 0.03, YB - 0.5, zz + 5.7), 0.34)
            strut('steel', (x + 0.03, YF + 0.5, zz + 5.7), (x + 0.03, YB - 0.5, zz + 0.3), 0.34)
        for a, b in zip(XC, XC[1:]):                  # the front braced crosswise, the shafts' glass set back behind
            strut('steel', (a + 0.45, YF + 0.42, zz + 0.35), (b - 0.45, YF + 0.42, zz + 5.65), 0.3)
            strut('steel', (a + 0.45, YF + 0.48, zz + 5.65), (b - 0.45, YF + 0.48, zz + 0.35), 0.3)
            eb('glass', a + 0.5, YF + 0.95, b - 0.5, YF + 1.1, zz + 0.36, zz + 5.64)
        for x in (XC[0], XC[-1]):                     # the sides glazed, set back behind the bracing
            gx = 8.0 if x > 0 else -8.1
            eb('glass', gx, YF + 0.95, gx + 0.1, YB - 0.95, zz + 0.32, zz + 5.68)
for x in SHAFTS:                                      # each car's pair of guide rails on the frame's front
    for g in (-1.7, 1.7):
        eb('steel', x + g - 0.16, CY1 - 0.05, x + g + 0.16, YF + 0.05, Z0, ZT)
for x in XC:                                          # brackets carrying the upper station out over the cars' landing
    strut('steel', (x, YF + 0.3, ZT - 7.5), (x, -22.7, ZT - 0.12), 0.4)


def car(x, z):
    """A double-deck panoramic car running outside the frame: floor and roof slabs, the machinery on
    its roof, the band at its upper deck, corner posts and mullions round panes set back from its
    edges, its sling on the two guide rails behind it."""
    y0, y1 = CY0, CY1
    eb('car', x - 2.25, y0, x + 2.25, y1, z, z + 0.4)
    eb('car', x - 2.25, y0, x + 2.25, y1, z + 6.4, z + 6.8)
    eb('steel', x - 1.2, y0 + 1.2, x + 1.2, y1 - 0.4, z + 6.78, z + 7.4)
    eb('car', x - 2.3, y0 - 0.05, x + 2.3, y1 - 0.02, z + 3.25, z + 3.55)
    for px in (x - 2.08, x + 2.08):
        for py in (y0 + 0.17, y1 - 0.17):
            eb('car', px - 0.15, py - 0.15, px + 0.15, py + 0.15, z + 0.38, z + 6.42)
    for mx in (x - 0.75, x + 0.75):
        eb('car', mx - 0.08, y0 + 0.08, mx + 0.08, y0 + 0.3, z + 0.38, z + 6.42)
    eb('carGlass', x - 2.05, y0 + 0.28, x + 2.05, y1 - 0.1, z + 0.36, z + 6.44)
    for g in (-1.7, 1.7):
        eb('steel', x + g - 0.2, y1 - 0.12, x + g + 0.2, y1 + 0.02, z - 0.6, z + 7.2)


for x, z in zip(SHAFTS, (58.0, 89.0, 114.0)):
    car(x, z)


def recessed_front(x0, x1, y, z0, z1, piers, role='wall', depth=0.6, mull='steel', transom=None, sill_role='trim'):
    """A glazed front facing south at y: piers standing proud of the glass by `depth`, each opening
    divided by a mullion (and a transom), with a sill; the glass itself is the building's core."""
    for px0, px1 in piers:
        eb(role, px0, y - depth - 0.02, px1, y + 0.3, z0, z1)
    for (a0, a1), (b0, b1) in zip(piers, piers[1:]):
        mid = (a1 + b0) / 2
        eb(mull, mid - 0.09, y - 0.22, mid + 0.09, y + 0.05, z0, z1)
        if transom:
            eb(mull, a1 - 0.02, y - 0.2, b0 + 0.02, y + 0.05, transom - 0.08, transom + 0.08)
        eb(sill_role, a1 - 0.05, y - 0.25, b0 + 0.05, y + 0.05, z0 - 0.02, z0 + 0.14)


def recessed_west(x, piers, z0, z1, role='wall', depth=0.6, mull='steel', transom=None, sill_role='trim'):
    """The same for a side facing west, its glass face at x; piers are (y0, y1) spans."""
    for py0, py1 in piers:
        eb(role, x - depth - 0.02, py0, x + 0.3, py1, z0, z1)
    for (a0, a1), (b0, b1) in zip(piers, piers[1:]):
        mid = (a1 + b0) / 2
        eb(mull, x - 0.22, mid - 0.09, x + 0.05, mid + 0.09, z0, z1)
        if transom:
            eb(mull, x - 0.2, a1 - 0.02, x + 0.05, b0 + 0.02, transom - 0.08, transom + 0.08)
        eb(sill_role, x - 0.25, a1 - 0.05, x + 0.05, b0 + 0.05, z0 - 0.02, z0 + 0.14)


# the lower station at the cliff's foot, in front of the rock spur
zg = max(H(EC[0] + x, EC[1] + y) for x in (-10, 0, 10) for y in (-32.0, -28.0, -24.3)) + 0.15
eb('concrete', -10.5, -32.5, 10.5, -23.9, zg - 1.4, zg + 0.45)
eb('glass', -9.3, -31.4, 9.3, -24.1, zg + 0.45, zg + 9.1)
FRONT_PIERS = ((-10.1, -9.2), (-5.95, -5.05), (5.05, 5.95), (9.2, 10.1))
WEST_PIERS = ((-32.1, -31.2), (-28.4, -27.5), (-25.1, -24.1))
for z0, z1, tr in ((zg + 0.45, zg + 4.5, zg + 3.3), (zg + 5.5, zg + 9.0, None)):
    recessed_front(-10.1, 10.1, -31.4, z0, z1, FRONT_PIERS, transom=tr)
    recessed_west(-9.3, WEST_PIERS, z0 + 0.02, z1 + 0.02, transom=tr)
eb('wall', -10.15, -32.22, 10.15, -31.1, zg + 4.5, zg + 5.5)          # the band between the floors
eb('wall', -10.18, -32.15, -9.1, -24.1, zg + 4.52, zg + 5.48)
eb('wall', -10.25, -32.32, 10.25, -31.05, zg + 9.0, zg + 10.2)        # the fascia
eb('wall', -10.3, -32.25, -9.05, -24.1, zg + 9.02, zg + 10.18)
eb('wall', -9.6, -31.2, 9.6, -24.1, zg + 9.05, zg + 10.18)
eb('trim', -10.5, -32.55, 10.5, -24.0, zg + 10.15, zg + 10.45)        # the roof's edge
eb('trim', -5.6, -35.5, 5.6, -31.8, zg + 4.1, zg + 4.45)              # the entrance canopy on two posts
for x in (-5.0, 5.0):
    eb('steel', x - 0.14, -35.2, x + 0.14, -34.92, zg + 0.3, zg + 4.12)
for x in (-1.6, 1.6):                                                   # the doors' frames
    eb('steel', x - 0.1, -31.62, x + 0.1, -31.35, zg + 0.45, zg + 3.3)
for k in range(9):                                                      # the roof's railing
    x = -9.8 + k * 19.6 / 8
    eb('rail', x - 0.06, -32.4, x + 0.06, -32.28, zg + 10.45, zg + 11.4)
eb('rail', -9.9, -32.43, 9.9, -32.25, zg + 11.35, zg + 11.48)

# the upper station on the frame, out over the cars' top landing, bridged to the clifftop terrace
UY = -23.2
eb('wall', -9.4, UY, 9.4, -9.9, ZT - 0.1, 140.4)
eb('glass', -8.6, UY + 0.8, 8.6, -10.0, 140.4, 145.6)
recessed_front(-9.2, 9.2, UY + 0.8, 140.6, 145.55, ((-9.25, -8.35), (-3.55, -2.65), (2.65, 3.55), (8.35, 9.25)), transom=143.6)
recessed_west(-8.6, ((UY + 0.15, UY + 1.05), (-18.9, -18.0), (-14.9, -14.0)), 140.62, 145.53, transom=143.62)
eb('wall', -9.45, UY - 0.1, 9.45, -9.9, 145.55, 146.7)
eb('trim', -9.6, UY - 0.25, 9.6, -9.85, 146.65, 146.95)
eb('trim', -9.45, UY - 0.15, 9.45, UY + 1.25, 140.3, 140.62)
eb('trim', -9.5, UY - 0.12, -8.15, -10.0, 140.32, 140.6)
for k in range(9):
    x = -9.3 + k * 18.6 / 8
    eb('rail', x - 0.06, UY - 0.15, x + 0.06, UY - 0.03, 146.95, 147.9)
eb('rail', -9.4, UY - 0.18, 9.4, UY, 147.85, 147.98)
eb('paving', -3.0, -10.3, 3.0, -9.0, 140.0, 140.6)                     # the walk across onto the rock
eb('paving', -8.4, -9.6, 8.4, 6.0, 139.8, 140.5)                       # the viewing terrace
TERRACE_RAIL = [(-8.2, -9.4), (-8.2, 5.8), (8.2, 5.8), (8.2, -9.4)]
for (ax, ay), (bx, by) in zip(TERRACE_RAIL, TERRACE_RAIL[1:]):
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L / 1.6))
    for k in range(n + 1):
        t = k / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        eb('rail', px - 0.07, py - 0.07, px + 0.07, py + 0.07, 140.5, 141.55)
    for zr, hh in ((141.5, 0.1), (140.98, 0.06)):
        eb('rail', min(ax, bx) - 0.08, min(ay, by) - 0.08, max(ax, bx) + 0.08, max(ay, by) + 0.08, zr, zr + hh)


# ------------------------------------------------------------------ paths of flagstones, and the stone bridge
BR0, BR1 = XY(-15.5, -64.6), XY(5.5, -63.4)


def on_bridge(x, y, pad=0.6):
    (ax, ay), (bx, by) = BR0, BR1
    L = math.hypot(bx - ax, by - ay)
    t = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / (L * L)
    if t < -0.02 or t > 1.02:
        return False
    px, py = ax + (bx - ax) * t, ay + (by - ay) * t
    return math.hypot(x - px, y - py) < 1.8 + pad


def flagstones(pts, width, seed):
    """Two or three flags across, laid along the path, each on the ground at its own spot."""
    fr = random.Random(seed)
    acc = 0.0
    k = 0
    while k < len(pts) - 1:
        a, b = pts[k], pts[min(k + 3, len(pts) - 1)]
        dirv = (b - a)
        if dirv.length < 1e-6:
            break
        ang = math.atan2(dirv.y, dirv.x)
        ln = fr.uniform(0.85, 1.25)
        cx, cy = a.x, a.y
        nx, ny = -math.sin(ang), math.cos(ang)
        cuts = sorted([fr.uniform(0.3, 0.45), fr.uniform(0.55, 0.72)])
        edges = [0.0] + cuts + [1.0]
        for e0, e1 in zip(edges, edges[1:]):
            w0 = -width / 2 + width * e0 + 0.06
            w1 = -width / 2 + width * e1 - 0.06
            mid = (w0 + w1) / 2
            x, y = cx + nx * mid, cy + ny * mid
            if PL.r(x, y) > R - 2.8 or wet(x, y) < 0.6 or on_bridge(x, y) or foot_gap(x, y) < 0.5:
                continue
            z = H(x, y)
            K.turned_box('flag', x, y, ln - 0.1, w1 - w0, z - 0.25, z + 0.16 + fr.uniform(-0.03, 0.03), ang + fr.uniform(-0.05, 0.05))
        step = ln
        acc = 0.0
        while k < len(pts) - 1 and acc < step:
            acc += (pts[k + 1] - pts[k]).length
            k += 1


flagstones(PATHS[0], 2.6, 11)
flagstones(PATHS[1], 2.4, 12)
for x in (-6.0, -2.0, 2.0, 6.0):                                       # the flagged step before the station's doors
    for k in range(3):
        y = -33.7 - k * 1.1
        eb('flag', x - 1.9, y - 0.5, x + 1.9, y + 0.5, H(EC[0] + x, EC[1] + y) - 0.25, zg + 0.12 - k * 0.08)


def stone_bridge():
    """A single stone arch over the stream: its barrel with an arch of voussoirs standing out on each
    face, parapets with coping along the deck."""
    (ax, ay), (bx, by) = BR0, BR1
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    nx, ny = -dy, dx
    mx, my = (ax + bx) / 2, (ay + by) / 2
    zend = max(H(ax, ay), H(bx, by)) + 0.15
    hw, a, rise, spring = 1.8, 6.6, 2.8, -0.3

    def deck(s):
        return zend + 1.8 * (1.0 - (2 * s / L) ** 2)

    def at(s, t, z):
        return PL.p(mx + dx * s + nx * t, my + dy * s + ny * t, z)
    prof = [(-L / 2, -1.0), (-a, -1.0)]
    prof += [(a * math.cos(math.pi * (1 - k / 14)), spring + rise * math.sin(math.pi * (1 - k / 14))) for k in range(15)]
    prof += [(a, -1.0), (L / 2, -1.0)]
    prof += [(L / 2 - k * L / 12, deck(L / 2 - k * L / 12)) for k in range(13)]
    bm = K.bm('stone')
    front = [bm.verts.new(at(s, -hw, z)) for s, z in prof]
    back = [bm.verts.new(at(s, hw, z)) for s, z in prof]
    add_prism(bm, front, back)
    for side in (-1, 1):                                                # the voussoirs
        for k in range(11):
            t0, t1 = math.pi * (1 - (k + 0.06) / 11), math.pi * (1 - (k + 0.94) / 11)
            ring_ = []
            for t in (t0, t1):
                ring_.append((a * math.cos(t), spring + rise * math.sin(t)))
            for t in (t1, t0):
                ring_.append(((a + 0.65) * math.cos(t), spring + (rise + 0.65) * math.sin(t)))
            tt0, tt1 = side * (hw - 0.05), side * (hw + 0.09)
            f = [bm.verts.new(at(s, tt0, z)) for s, z in ring_]
            b = [bm.verts.new(at(s, tt1, z)) for s, z in ring_]
            add_prism(bm, f, b)
    for side in (-1, 1):                                                # parapets and coping
        n = 10
        for k in range(n):
            s0 = -L / 2 + 0.3 + (L - 0.6) * k / n
            s1 = -L / 2 + 0.3 + (L - 0.6) * (k + 1) / n
            for t0, t1, h0, h1, role in ((hw - 0.38, hw, -0.1, 0.8, 'stone'), (hw - 0.45, hw + 0.06, 0.78, 0.94, 'stone')):
                tt0, tt1 = side * t0, side * t1
                quad = [(s0, tt0, deck(s0) + h0), (s1, tt0, deck(s1) + h0), (s1, tt1, deck(s1) + h0), (s0, tt1, deck(s0) + h0)]
                bb = K.bm(role)
                lo = [bb.verts.new(at(s, t, z)) for s, t, z in quad]
                hi = [bb.verts.new(at(s, t, z + (h1 - h0))) for s, t, z in quad]
                add_prism(bb, lo, hi)
    return deck


DECK = stone_bridge()


# ------------------------------------------------------------------ boulders in the stream's bed
boulders = []
for k in range(260):
    q = STREAM[rng.randrange(len(STREAM))]
    x, y = q.x + rng.uniform(-6.0, 6.0), q.y + rng.uniform(-6.0, 6.0)
    w = wet(x, y)
    if PL.r(x, y) > R - 4.0 or w > 1.2 or w < -3.2 or on_bridge(x, y, 2.0) or path_gap(x, y) < 1.8:
        continue
    r = rng.uniform(0.45, 1.3)
    boulders.append((PL.p(x, y, H(x, y) + r * 0.15), r * S, rng.uniform(0.5, 0.75)))
    if len(boulders) > 60:
        break
blob_cloud('Stream boulders', M['zjBoulder'], boulders, subdivisions=2)


# ------------------------------------------------------------------ the pines and the forest
TRUNKS = bmesh.new()
PADS = [[], [], []]
CROWNS = [[], [], [], []]
SHRUBS = [[], []]


def limb(points, r0, r1, sides=6):
    """A tapering round limb through points (metres) into the trunks' mesh."""
    P = [PL.p(*q) for q in points]
    rings = []
    for k, p in enumerate(P):
        t = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
        ref = Vector((1.0, 0.0, 0.0)) if abs(t.x) < 0.9 else Vector((0.0, 1.0, 0.0))
        a = t.cross(ref).normalized()
        b = t.cross(a)
        r = (r0 + (r1 - r0) * k / (len(P) - 1)) * S
        rings.append([TRUNKS.verts.new(p + (a * math.cos(math.tau * j / sides) + b * math.sin(math.tau * j / sides)) * r) for j in range(sides)])
    for A, B in zip(rings, rings[1:]):
        for j in range(sides):
            TRUNKS.faces.new((A[j], A[(j + 1) % sides], B[(j + 1) % sides], B[j]))


def pad(x, y, z, r, tone, rr):
    """A pine's flat cloud of needles: grouped squat crowns."""
    out = PADS[tone]
    out.append((PL.p(x, y, z), r * 0.56 * S, 0.5))
    for k in range(4 + int(r * 1.6)):
        a = rr.uniform(0.0, math.tau)
        d = r * rr.uniform(0.3, 0.62)
        out.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), z + rr.uniform(-0.12, 0.12) * r), r * rr.uniform(0.36, 0.5) * S, 0.46))


def pine(x, y, z, h, lx, ly, seed):
    """A cliff pine: a twisted trunk leaning out (lx, ly), branches reaching level, each ending in a flat
    pad of needles, the top pad broadest."""
    rr = random.Random(seed)
    ln = math.hypot(lx, ly)
    if ln > 1e-6:
        lx, ly = lx / ln, ly / ln
    lean = h * rr.uniform(0.15, 0.4)
    px, py = -ly, lx
    wig = rr.uniform(-1.0, 1.0) * h * 0.08
    P = [(x, y, z - 0.6), (x + lx * lean * 0.2 + px * wig, y + ly * lean * 0.2 + py * wig, z + h * 0.3),
         (x + lx * lean * 0.55 - px * wig, y + ly * lean * 0.55 - py * wig, z + h * 0.62), (x + lx * lean * 0.8, y + ly * lean * 0.8, z + h * 0.9)]
    r0 = 0.12 + h * 0.035
    limb(P, r0, r0 * 0.45)
    tone = rr.randrange(3)
    tx, ty, tz = P[-1]
    pad(tx, ty, tz + h * 0.06, h * rr.uniform(0.26, 0.34), tone, rr)
    for k in range(rr.randint(2, 4)):
        f = rr.uniform(0.45, 0.82)
        bx = x + lx * lean * f * 0.9
        by = y + ly * lean * f * 0.9
        bz = z + h * f
        a = math.atan2(ly, lx) + rr.uniform(-2.2, 2.2)
        reach = h * rr.uniform(0.25, 0.42)
        ex, ey, ez = bx + reach * math.cos(a), by + reach * math.sin(a), bz + rr.uniform(-0.05, 0.12) * h
        limb([(bx, by, bz), ((bx + ex) / 2, (by + ey) / 2, bz + 0.1 * h * rr.uniform(-1, 1)), (ex, ey, ez)], r0 * 0.5, r0 * 0.25, 5)
        pad(ex, ey, ez + 0.2, h * rr.uniform(0.18, 0.26), (tone + k + 1) % 3, rr)


def shrub(x, y, z, r, rr, tone=None):
    out = SHRUBS[rr.randrange(2) if tone is None else tone]
    for k in range(rr.randint(3, 5)):
        a = rr.uniform(0.0, math.tau)
        d = r * rr.uniform(0.0, 0.6)
        out.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), z + r * rr.uniform(0.15, 0.45)), r * rr.uniform(0.45, 0.7) * S, 0.72))


def leafy(x, y, h, r, rr, trunk=True):
    """A broadleaf tree of the valley forest: grouped smooth crowns on a short trunk."""
    z0 = H(x, y)
    tone = rr.randrange(4)
    cz = z0 + h - r * 0.7
    if trunk:
        limb([(x, y, z0 - 0.4), (x + rr.uniform(-0.4, 0.4), y + rr.uniform(-0.4, 0.4), cz - r * 0.3)], 0.32, 0.2, 5)
    out = CROWNS[tone]
    out.append((PL.p(x, y, cz), r * 0.62 * S, 0.86))
    for k in range(rr.randint(7, 10)):
        a = rr.uniform(0.0, math.tau)
        d = r * rr.uniform(0.3, 0.62)
        out.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), cz + r * rr.uniform(-0.45, 0.3)), r * rr.uniform(0.38, 0.55) * S, 0.84))
    for k in range(5):                                                  # the crown's full skirt, hanging low round the trunk
        a = k * math.tau / 5 + rr.uniform(-0.4, 0.4)
        d = r * rr.uniform(0.45, 0.6)
        out.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), cz - r * rr.uniform(0.5, 0.7)), r * rr.uniform(0.4, 0.5) * S, 0.8))


ROCK.normal_update()
BVH = BVHTree.FromBMesh(ROCK)
ROCK_OB = finish('Quartz sandstone pillars', ROCK, M['zjRock'], smooth_sides=False)
bev = ROCK_OB.modifiers.new('Weathered edges', 'BEVEL')
bev.width, bev.segments, bev.limit_method, bev.angle_limit = 0.22 * S, 1, 'ANGLE', math.radians(40.0)


def rock_top(x, y, z_hint):
    hit = BVH.ray_cast(PL.p(x, y, z_hint + 12.0), Vector((0.0, 0.0, -1.0)), 30.0 * S)
    if hit[0] is None or hit[1].z < 0.5:
        return None
    return (hit[0].z - G) / S


def keep_clear(x, y, z):
    """Nothing grows on the lift, its stations or the terrace."""
    lx, ly = x - EC[0], y - EC[1]
    if -11.5 < lx < 11.5 and -26.0 < ly < -8.4 and z > 30.0:
        return False
    if -9.5 < lx < 12.0 and -24.0 < ly < 7.5 and z > 120.0:
        return False
    return True


vr = random.Random(5150)
for tw, rect, top, luck in TOPS:                                        # pines and shrubs crowning every column
    x0, y0, x1, y1 = rect
    area = (x1 - x0) * (y1 - y0)
    for k in range(max(2, int(area / 4.5))):
        lx, ly = vr.uniform(x0 + 0.6, x1 - 0.6), vr.uniform(y0 + 0.6, y1 - 0.6)
        x, y = tw(lx, ly, top)
        z = rock_top(x, y, top + 3.0)
        if z is not None and keep_clear(x, y, z):
            shrub(x, y, z - 0.2, vr.uniform(0.9, 1.7), vr)
    for k in range(max(1, int(area / 28.0)) + (1 if luck > 0.5 else 0)):
        lx, ly = vr.uniform(x0 + 1.0, x1 - 1.0), vr.uniform(y0 + 1.0, y1 - 1.0)
        x, y = tw(lx, ly, top)
        z = rock_top(x, y, top + 3.0)
        if z is None or not keep_clear(x, y, z):
            continue
        cx, cy = tw((x0 + x1) / 2, (y0 + y1) / 2, top)
        pine(x, y, z, vr.uniform(5.5, 10.0), x - cx + vr.uniform(-1, 1), y - cy + vr.uniform(-1, 1), vr.randrange(10 ** 6))
for x, y, z, nx, ny, width in LEDGES:                                   # plants clinging to the ledges
    if not keep_clear(x, y, z):
        continue
    p = vr.random()
    if p < 0.16 and width > 0.7:
        pine(x, y, z, vr.uniform(3.0, 5.5), nx, ny, vr.randrange(10 ** 6))
    elif p < 0.8:
        shrub(x, y, z - 0.15, vr.uniform(0.6, 1.2) * min(1.6, 0.6 + width), vr)
for x, y, z, nx, ny in CLEFTS:                                          # and to the clefts
    if keep_clear(x, y, z):
        if vr.random() < 0.25:
            pine(x + nx * 0.5, y + ny * 0.5, z, vr.uniform(2.5, 4.5), nx, ny, vr.randrange(10 ** 6))
        else:
            shrub(x + nx * 0.4, y + ny * 0.4, z, vr.uniform(0.5, 0.9), vr)
pine(BRIDGE_MID[0] + 1.5, BRIDGE_MID[1], 105.0, 6.5, 0.3, -1.0, 4242)


def tree_room(x, y, r):
    """Whether a valley tree of crown radius r may stand at (x, y), and how tall it may be."""
    if PL.r(x, y) > R - 3.4 - r:
        return 0.0
    if wet(x, y) < 0.9 * r:
        return 0.0
    if path_gap(x, y) < 1.7 + 0.55 * r or on_bridge(x, y, r):
        return 0.0
    if foot_gap(x, y) < 0.35 * r:
        return 0.0
    lx, ly = x - EC[0], y - EC[1]
    if -12.0 < lx < 12.0 and -37.5 < ly < -22.0:
        return 0.0
    u, v = UV(x, y)
    if 26.0 < u < 64.0 and -40.0 < v < -10.0:                         # low before the lower station
        return 3.5 if v < -27.0 else 0.0
    sv = UV(*STREAM[FLOW.find((x, y, 0.0))[1]].xy)[1]
    if v < sv:                                                          # on the stream's near bank, low
        return 6.0
    return 16.0


trees = {}
placed = []
for k in range(15000):
    x, y = rng.uniform(-R, R), rng.uniform(-R, R)
    r = rng.uniform(3.2, 5.4)
    cap = tree_room(x, y, r)
    if cap <= 0.0:
        continue
    if cap < 8.0:
        r = min(r, rng.uniform(1.8, 3.2))
        if tree_room(x, y, r) <= 0.0:
            continue
    key = (int((x + 200) // 10), int((y + 200) // 10))
    near = [t for i in (-1, 0, 1) for j in (-1, 0, 1) for t in trees.get((key[0] + i, key[1] + j), [])]
    if any(math.hypot(x - tx, y - ty) < 0.62 * (r + tr) for tx, ty, tr in near):
        continue
    trees.setdefault(key, []).append((x, y, r))
    h = min(cap, rng.uniform(10.0, 15.0)) if cap > 8.0 else rng.uniform(cap * 0.7, cap)
    placed.append((x, y, min(max(h, r * 1.5), r * 1.6 + 2.2), r, cap))
for x, y, h, r, cap in placed:
    leafy(x, y, h, r, rng)
    if cap > 8.0:                                                       # the understory hiding the trunks
        for k in range(2):
            a = rng.uniform(0.0, math.tau)
            d = rng.uniform(0.6, 1.1) * r
            ux, uy = x + d * math.cos(a), y + d * math.sin(a)
            if tree_room(ux, uy, 1.6) > 0.0:
                shrub(ux, uy, H(ux, uy), rng.uniform(1.4, 2.4), rng)
for k in range(140):                                                    # undergrowth along the banks and the paths
    q = PATH_PTS[rng.randrange(len(PATH_PTS))]
    a = rng.uniform(0.0, math.tau)
    d = rng.uniform(2.6, 5.0)
    x, y = q.x + d * math.cos(a), q.y + d * math.sin(a)
    if PL.r(x, y) > R - 4.5 or wet(x, y) < 1.0 or path_gap(x, y) < 2.3 or on_bridge(x, y, 1.0) or foot_gap(x, y) < 0.5:
        continue
    lx, ly = x - EC[0], y - EC[1]
    if -12.0 < lx < 12.0 and -37.5 < ly < -22.0:
        continue
    shrub(x, y, H(x, y), rng.uniform(0.8, 1.5), rng)

for k in range(1500):                                                   # low scrub on the stream's near bank
    x, y = rng.uniform(-R, R), rng.uniform(-R, R)
    if PL.r(x, y) > R - 5.2 or wet(x, y) < 1.8 or path_gap(x, y) < 2.4 or on_bridge(x, y, 1.5) or foot_gap(x, y) < 1.0:
        continue
    if UV(x, y)[1] > UV(*STREAM[FLOW.find((x, y, 0.0))[1]].xy)[1]:
        continue
    shrub(x, y, H(x, y), rng.uniform(0.9, 1.7), rng)
for k in range(9000):                                                   # undergrowth filling the ground to the edge
    x, y = rng.uniform(-R, R), rng.uniform(-R, R)
    r = rng.uniform(1.0, 2.0)
    rr_ = PL.r(x, y)
    if rr_ < R - 18.0 or rr_ + 1.3 * r > R - 2.8 or wet(x, y) < 1.6 + 0.6 * r or path_gap(x, y) < 1.9 + 0.6 * r:
        continue
    if on_bridge(x, y, 1.5) or foot_gap(x, y) < 0.5:
        continue
    lx, ly = x - EC[0], y - EC[1]
    if -12.0 < lx < 12.0 and -40.0 < ly < -22.0:
        continue
    shrub(x, y, H(x, y), r, rng)
for k in range(2500):                                                   # scrub banked round the pillars' feet
    x, y = rng.uniform(-R, R), rng.uniform(-R, R)
    g = foot_gap(x, y)
    if not 0.2 < g < 4.5 or PL.r(x, y) > R - 5.0 or wet(x, y) < 2.0 or path_gap(x, y) < 2.4:
        continue
    lx, ly = x - EC[0], y - EC[1]
    if -12.0 < lx < 12.0 and -40.0 < ly < -22.0:
        continue
    shrub(x, y, H(x, y), rng.uniform(1.3, 2.4), rng)

finish('Pine and tree trunks', TRUNKS, M['trunk'], smooth_all=True)
for k, blobs in enumerate(PADS):
    if blobs:
        blob_cloud(f'Pine pads {k}', PINE[k], blobs, subdivisions=2)
for k, blobs in enumerate(CROWNS):
    if blobs:
        blob_cloud(f'Valley forest {k}', LEAF[k], blobs, subdivisions=2)
for k, blobs in enumerate(SHRUBS):
    if blobs:
        blob_cloud(f'Shrubs {k}', SHRUB[k], blobs, subdivisions=2)


# ------------------------------------------------------------------ visitors
spots = []
for i in (60, 110, 150, 230, 300, 360, 420, 470, 540):
    q = PATHS[0][min(i, len(PATHS[0]) - 1)]
    if PL.r(q.x, q.y) < R - 6.0:
        spots.append((q.x + rng.uniform(-0.6, 0.6), q.y + rng.uniform(-0.6, 0.6), H(q.x, q.y) + 0.16))
for i in (40, 90):
    q = PATHS[1][min(i, len(PATHS[1]) - 1)]
    spots.append((q.x, q.y, H(q.x, q.y) + 0.16))
for lx, ly in ((-3.0, -34.7), (2.5, -35.5)):
    spots.append((EC[0] + lx, EC[1] + ly, zg + 0.1))
bm_ = ((BR0[0] + BR1[0]) / 2, (BR0[1] + BR1[1]) / 2)
spots.append((bm_[0] + 0.5, bm_[1], DECK(0.0)))
for lx, ly in ((-5.5, -6.0), (-1.0, -7.8), (4.6, -6.6), (6.5, 2.0)):
    spots.append((EC[0] + lx, EC[1] + ly, 140.5))
K.people(spots, PL.people_scale(1.5), seed=5150)

K.build(ROLES)
print('ZJ counts: ledges', len(LEDGES), 'clefts', len(CLEFTS), 'tops', len(TOPS), 'trees', len(placed),
      'pads', sum(len(p) for p in PADS), 'crowns', sum(len(c) for c in CROWNS))
CROP = os.environ.get('ZJ_CROP')
if CROP:
    sc = bpy.context.scene
    sc.render.use_border, sc.render.use_crop_to_border = True, True
    sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = (float(q) for q in CROP.split(','))
render('zhangjiajie')
