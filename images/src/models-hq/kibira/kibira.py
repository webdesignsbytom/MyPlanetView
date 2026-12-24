# Kibira National Park in the high-quality look (hq.py, parts.py), laid out in metres, after the toon:
# a piece of Burundi's montane rainforest on the Congo-Nile ridge. Two round hills at the back are thick
# with forest, crowns of many sizes and greens, a few tall trees standing over the canopy; along its edge
# the trunks show, grey and mossy, beard moss hanging in drapes from their limbs, and tree ferns and
# shrubs fringe it. Between the hills a stream comes down a wooded ravine and drops over a mossy rock
# step in two white strands into a plunge pool, then meanders out across the meadow, behind a few lone
# trees and down the open grass at the front right in loose bends, wider and narrower by turns, between
# low soft grassy banks: sedges in drifts and a few stones along its edges, three riffles where it runs
# white over stones, a pebble bar shelving out on the inside of its last bend; and so off the tile.
# A black-and-white colobus troop sits on the limbs of a tree over the pool, tails hanging to white plumes;
# a chimpanzee pair sits in a tree across from them and a mother with her young sits in the clearing
# below. On the gentle slope at the front left a tea estate's clipped bushes run along the contours in
# neat rows, bright new leaf on their tops, pickers among them with their baskets. A trail climbs from
# the front past the tea to a viewpoint by the pool and on into the forest, visitors and their guide
# on it; a branch crosses the stream on a plank bridge to the ranger's round thatched hut. The stream
# is cut clean at the tile's edge, its surface level to the rim over a matte section of water.
# Run: blender -b --factory-startup -P kibira.py -- kibira-1024.png 1024 kibira.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise
from mathutils.kdtree import KDTree

setup(base=False)
PL = Plan(0.04, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(5211)
R_EDGE = 1.495                                                    # the stream's section at the tile's edge (units)
W = 0.0                                                           # the stream's surface below the fall
LIP = 12.0                                                        # where the fall drops, y
DROP = 3.8                                                        # how far


def stream():
    """The stream: a clear mid blue-green, a sheen on it, the current drawing paler streaks."""
    mat = material('kbStream', '#4a857c', 0.1, coat=0.3, bump=0.06, bump_scale=0.6 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    stretch = n.new('ShaderNodeMapping')
    stretch.inputs['Scale'].default_value = (1.0 / (1.2 * S), 1.0 / (4.0 * S), 1.0)
    l.new(coord, stretch.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 3.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.5, 0.68
    l.new(tex.outputs['Fac'], span.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(span.outputs['Result'], mix.inputs[0])
    mix.inputs[6].default_value = lin('#4a857c')
    mix.inputs[7].default_value = lin('#62998f')
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


def stream_cut():
    """The stream in section at the tile's edge: matte blue-green darkening with depth; no shadow cast."""
    mat = material('kbStreamCut', '#2f524d', 0.75)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + (W - 0.9) * S
    span.inputs['From Max'].default_value = G + W * S
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#1f3936')
    ramp.color_ramp.elements[1].color = lin('#386560')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(bsdf.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def tea():
    """Clipped tea: dark glossy green down the sides, the bright yellow-green of the new flush on the plucking table."""
    mat = material('kbTea', '#3f7426', 0.6, coat=0.15)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.55, 0.9
    l.new(sep.outputs['Z'], span.inputs['Value'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (1.5 * S)
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    flush = n.new('ShaderNodeMix')
    flush.data_type = 'RGBA'
    l.new(tex.outputs['Fac'], flush.inputs[0])
    flush.inputs[6].default_value = lin('#7fae3a')
    flush.inputs[7].default_value = lin('#93bd45')
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(span.outputs['Result'], mix.inputs[0])
    mix.inputs[6].default_value = lin('#3f7426')
    l.new(flush.outputs[2], mix.inputs[7])
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


def falls():
    """Falling water: white, streaked down its length with the pale blue-green of the water through it."""
    mat = material('kbFalls', '#eef5f3', 0.4)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    stretch = n.new('ShaderNodeMapping')
    stretch.inputs['Scale'].default_value = (1.0 / (0.25 * S), 1.0 / (0.25 * S), 1.0 / (2.5 * S))
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], stretch.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 2.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.42, 0.56
    l.new(tex.outputs['Fac'], span.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(span.outputs['Result'], mix.inputs[0])
    mix.inputs[6].default_value = lin('#93b3ad')
    mix.inputs[7].default_value = lin('#f3f8f6')
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


def creased(mat, depth):
    """Darken a material down in its creases and hollows (ambient occlusion within `depth` metres)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = depth * S
    ao.only_local = True
    hollow = n.new('ShaderNodeMapRange')
    hollow.inputs['From Min'].default_value, hollow.inputs['From Max'].default_value = 1.0, 0.4
    l.new(ao.outputs['AO'], hollow.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    l.new(hollow.outputs['Result'], mix.inputs[0])
    l.new(col.links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = lin('#6f6a66')
    l.new(mix.outputs[2], col)
    return mat


M['kbStream'] = stream()
M['kbStreamCut'] = stream_cut()
M['kbTea'] = tea()
M['kbFalls'] = falls()
M['kbGrass'] = material('kbGrass', '#6e8f3b', 0.95, vary='#7c9a44', vary_scale=0.4 / S, bump=0.2, bump_scale=2.0 / S)
M['kbFloor'] = material('kbFloor', '#3d5229', 0.95, vary='#4a5d2f', vary_scale=0.4 / S)
M['kbSoil'] = material('kbSoil', '#6a5741', 0.95, vary='#5e4e3a', vary_scale=0.3 / S)
M['kbPath'] = material('kbPath', '#9a8463', 0.95, vary='#8e7a5b', vary_scale=0.3 / S)
M['kbRock'] = creased(material('kbRock', '#5d584f', 0.85, vary='#4d5a39', vary_scale=0.6 / S, bump=0.4, bump_scale=2.0 / S), 0.8)
M['kbBed'] = material('kbBed', '#4c4536', 0.9, vary='#585040', vary_scale=0.3 / S)
M['kbCut'] = material('kbCut', '#6b5236', 0.95)
M['kbPebble'] = material('kbPebble', '#a49b87', 0.9, vary='#8f8776', vary_scale=0.6 / S)
M['kbStone'] = material('kbStone', '#8b867a', 0.8, vary='#79746a', vary_scale=0.5 / S)
M['kbSedge'] = material('kbSedge', '#567a2c', 0.85)
M['kbSedgePale'] = material('kbSedgePale', '#7a8f3c', 0.85)
M['kbBark'] = material('kbBark', '#675b4c', 0.9, vary='#56603f', vary_scale=0.8 / S)
M['kbBeard'] = material('kbBeard', '#77845a', 0.9)
M['kbFernTrunk'] = material('kbFernTrunk', '#3d3128', 0.95)
M['kbFern'] = material('kbFern', '#4a8632', 0.8)
M['kbFernDry'] = material('kbFernDry', '#7a6a47', 0.9)
M['kbShrub'] = material('kbShrub', '#4f7530', 0.85, vary='#5a8036', vary_scale=0.3 / S)
M['kbCrownDark'] = material('kbCrownDark', '#2c4a24', 0.85)
M['kbCrownA'] = material('kbCrownA', '#3a6529', 0.85)
M['kbCrownB'] = material('kbCrownB', '#476f2e', 0.85)
M['kbCrownBlue'] = material('kbCrownBlue', '#365e44', 0.85)
M['kbCrownTall'] = material('kbCrownTall', '#55793a', 0.85)
M['kbChimp'] = material('kbChimp', '#2a2420', 0.8)
M['kbFace'] = material('kbFace', '#8a7260', 0.7)
M['kbColobus'] = material('kbColobus', '#1c1a19', 0.8)
M['kbMantle'] = material('kbMantle', '#efebe2', 0.9)
M['kbBasket'] = material('kbBasket', '#b39363', 0.9)
M['kbMud'] = material('kbMud', '#a9845c', 0.9)
M['kbThatch'] = material('kbThatch', '#9a8455', 0.95, vary='#8b774c', vary_scale=0.4 / S, bump=0.4, bump_scale=3.0 / S)
M['kbDoor'] = material('kbDoor', '#3a2e24', 0.8)
M['kbDeck'] = material('kbDeck', '#7d6146', 0.85)
M['kbFoam'] = material('kbFoam', '#eef5f4', 0.6)


# ------------------------------------------------------------------ the ground: two forested hills at the back, the stream's valley between, the gentle slope at the front
def sp(x):
    """A smooth ramp: 0 well below x = 0, x well above, rounded between."""
    return 0.5 * (x + math.sqrt(x * x + 0.5))


def smin(a, b, k):
    return 0.5 * (a + b - math.sqrt((a - b) ** 2 + k * k))


def smax(a, b, k):
    return 0.5 * (a + b + math.sqrt((a - b) ** 2 + k * k))


def natural(X, Y):
    base = 0.9 + 0.03 * (Y + 37.0) + 1.5 * sst(0.0, 30.0, Y)
    hills = 7.0 * math.exp(-1.6 * ((X + 13.0) ** 2 + (Y - 19.0) ** 2) / 15.0 ** 2) + 6.5 * math.exp(-1.6 * ((X - 13.0) ** 2 + (Y - 17.0) ** 2) / 15.0 ** 2)
    return base + hills + 0.35 * noise.noise((X / 9.0, Y / 9.0, 1.0))


def course(Y):
    """The stream's line from the back down to the pool's outlet at y = 0, x at y: down the ravine, over the fall, through the pool."""
    upper = 1.0 * math.sin((Y - LIP) / 5.0) + 0.06 * (Y - LIP)
    lower = 0.85 * sp(4.0 - Y) + 1.4 * math.sin(Y / 5.0) * sst(2.0, -6.0, Y)
    t = sst(LIP - 0.5, LIP + 0.5, Y)
    return lower + (upper - lower) * t


def turning(s):
    """How sharply the stream turns out on the meadow, s metres below the pool, in loose bends: across behind the
    lone trees, then winding down the open meadow at the front right, left and right, to the rim."""
    return sum(math.radians(deg) * math.exp(-((s - c) / w) ** 2) / (w * math.sqrt(math.pi))
               for deg, c, w in ((40.0, 8.0, 2.5), (-95.0, 16.5, 3.8), (85.0, 24.5, 3.8), (-70.0, 32.0, 3.5), (30.0, 37.5, 2.5)))


DS = 0.05                                                         # the stream's whole line, a point every DS metres
LINE = [(course(45.0 - DS * k), 45.0 - DS * k) for k in range(900)]
N_UP = len(LINE)
px, py = course(0.0), 0.0
head = math.atan2(-0.5, course(-0.25) - course(0.25))
for k in range(1000):                                             # on from the outlet, winding across the meadow and off the tile
    LINE.append((px, py))
    head += turning(DS * k) * DS
    px, py = px + DS * math.cos(head), py + DS * math.sin(head)
FRAME = []                                                        # each point with its left-hand normal and how far below the pool
TREE = KDTree(len(LINE))
for k, (px, py) in enumerate(LINE):
    ax, ay = LINE[max(k - 1, 0)]
    bx, by = LINE[min(k + 1, len(LINE) - 1)]
    L = math.hypot(bx - ax, by - ay)
    FRAME.append((px, py, (ay - by) / L, (bx - ax) / L, DS * (k - N_UP)))
    TREE.insert((px, py, 0.0), k)
TREE.balance()


def near(X, Y):
    """The nearest point of the stream's line: how far, which side (+ on the left looking downstream), how far below the pool."""
    _, k, d = TREE.find((X, Y, 0.0))
    fx, fy, nx, ny, s = FRAME[k]
    return d, (X - fx) * nx + (Y - fy) * ny, s


def across(X, Y):
    """How far from the stream's line."""
    _, _, d = TREE.find((X, Y, 0.0))
    return d


def stream_at(s):
    """The meadow stream s metres below the pool: where, its left-hand normal, s."""
    return FRAME[N_UP + round(s / DS)]


S_BAR = 32.0                                                      # the pebble bar, inside the last right-hand bend


def half_width(s):
    """The meadow stream's half width: varying along it, broadening round the bend with the pebble bar."""
    return 1.75 + 0.45 * noise.noise((s / 6.0, 2.0, 9.0)) + 0.9 * math.exp(-((s - S_BAR) / 3.5) ** 2)


V_BAR = -0.75 * half_width(S_BAR)                                 # on the bend's inside, the right looking downstream


def bar_r(s, v):
    """How far out on the pebble bar, 1 at its foot."""
    return math.hypot((s - S_BAR) / 3.4, (v - V_BAR) / 1.25)


def meadow(Y):
    """Below the pool, out on the meadow."""
    return sst(1.5, -2.0, Y)


def level(Y, d):
    """The water's level along the stream, stepping down at the fall; away from the stream the step spreads
    out over the valley's sides and fades, so the rock step ends among the slopes."""
    g = 0.25 + 0.6 * sp(d - 2.0)
    return W + DROP * sst(LIP - g, LIP + g, Y) + 0.03 * sp(Y - LIP)


def widen(Y):
    """The plunge pool, the stream broadening below the fall."""
    return 2.0 * sst(LIP - 8.0, LIP - 4.0, Y) * sst(LIP + 0.3, LIP - 1.0, Y)


def valley(X, Y):
    d, v, s = near(X, Y)
    narrow = 1.0 - 0.3 * sst(LIP, LIP + 3.0, Y)                   # narrower up in the ravine
    w = widen(Y)
    q = d / narrow
    bank = -0.7 * (1.0 - sst(1.0 + w, 2.2 + w, q)) + 0.6 * sp(q - 2.2 - w)
    e = d - half_width(s)                                         # out on the meadow: low soft banks, then the swale's gentle sides
    low = -0.5 + 0.5 * sst(-1.4, 0.1, e) + 0.3 * sst(-0.1, 0.9, e) + 0.22 * sp(e - 0.9)
    low = smax(low, 0.16 - 0.35 * bar_r(s, v) ** 2, 0.15)         # and the pebble bar shelving out from the bend's inside
    return level(Y, d) + bank + (low - bank) * meadow(Y)


def H(X, Y):
    return smin(natural(X, Y), valley(X, Y), 1.0 - 0.6 * meadow(Y))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def edge(X):
    """Where the forest begins, y at x: round the hills, held back over the fall, coming down the right side."""
    return 5.0 + 9.0 * math.exp(-(X / 6.0) ** 2) - 16.0 * sst(14.0, 26.0, X) + 2.2 * noise.noise((X / 6.0, 0.5, 2.0))


def seg_d(X, Y, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = min(1.0, max(0.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - ax - t * dx, Y - ay - t * dy)


def line_d(X, Y, pts):
    return min(seg_d(X, Y, pts[k], pts[k + 1]) for k in range(len(pts) - 1))


TRAIL = [(-6.5, -40.0), (-5.5, -24.0), (-4.0, -12.0), (-3.6, -2.0), (-4.6, 6.8)]   # up from the front to the viewpoint by the pool
FOREST_TRAIL = [(-4.6, 6.8), (-8.0, 10.0), (-11.0, 14.0), (-13.0, 19.0)]
BX, BY, BNX, BNY, _ = stream_at(4.6)                              # the plank bridge, square across the stream below the pool
BRIDGE_A, BRIDGE_B = (BX - 3.0 * BNX, BY - 3.0 * BNY), (BX + 3.0 * BNX, BY + 3.0 * BNY)
HUT = (18.0, -3.0)
SIDE_TRAIL = [(-3.8, -6.0), BRIDGE_A]
HUT_TRAIL = [BRIDGE_B, (13.0, -2.0), (HUT[0] - 2.5, HUT[1])]


def trail_d(X, Y):
    return min(line_d(X, Y, TRAIL), line_d(X, Y, FOREST_TRAIL), line_d(X, Y, SIDE_TRAIL), line_d(X, Y, HUT_TRAIL))


def trail_x(Y):
    """Where the trail up from the front runs, x at y."""
    for k in range(len(TRAIL) - 1):
        (x0, y0), (x1, y1) = TRAIL[k], TRAIL[k + 1]
        if y0 <= Y <= y1:
            return x0 + (x1 - x0) * (Y - y0) / (y1 - y0)
    return TRAIL[-1][0]


def tea_zone(X, Y):
    """The tea estate, on the left of the trail."""
    return Y < -1.0 + 1.5 * math.sin(X / 7.0) and X < trail_x(Y) - 1.6


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    d, v, s = near(X, Y)
    if bar_r(s, v) < 1.05 and W - 0.05 < Z < W + 0.35:
        return 7
    if d < 6.0 and Z < level(Y, d) + 0.12 - 0.1 * meadow(Y):
        return 5
    if nz < 0.6 and math.hypot(X - course(LIP), Y - LIP) < 8.0:
        return 4
    if trail_d(X, Y) < 0.7:
        return 3
    if Y > edge(X):
        return 1
    if tea_zone(X, Y):
        return 2
    return 0


def side(z, x, y):
    return 6


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['kbGrass'], M['kbFloor'], M['kbSoil'], M['kbPath'], M['kbRock'], M['kbBed'], M['kbCut'], M['kbPebble']],
                     pick, rings=330, segs=1050, side=side, side_rows=8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def water():
    """The stream below the fall: its surface level right to the tile's edge (the banks rise over it
    everywhere else), and there its section down to below its bed, a crisp square corner between the two."""
    NS = 720
    Rm = R_EDGE / S
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(rr * math.cos(2 * math.pi * k / NS), rr * math.sin(2 * math.pi * k / NS), W)) for k in range(NS)]
             for rr in (Rm * 0.25, Rm * 0.5, Rm * 0.75, Rm)]
    centre = bm.verts.new(PL.p(0.0, 0.0, W))
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    edge_ring = rings[-1]
    foot = [bm.verts.new(PL.p(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS), W - 0.9)) for k in range(NS)]
    for k in range(NS):
        bm.faces.new((edge_ring[k], foot[k], foot[(k + 1) % NS], edge_ring[(k + 1) % NS])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('stream', bm, [M['kbStream'], M['kbStreamCut']], smooth=False)


water()

# the stream above the fall, coming down the ravine: a ribbon at its level, its edges sunk in the banks
upper = bmesh.new()
rows = []
for k in range(63):
    Y = LIP + 0.25 + 0.3 * k
    slope = course(Y + 0.5) - course(Y - 0.5)
    nx, ny = 1.0 / math.sqrt(1.0 + slope * slope), -slope / math.sqrt(1.0 + slope * slope)
    rows.append([upper.verts.new(PL.p(course(Y) + v * nx, Y + v * ny, level(Y, 0.0))) for v in (-2.4, -1.2, 0.0, 1.2, 2.4)])
for k in range(len(rows) - 1):
    for j in range(4):
        upper.faces.new((rows[k][j], rows[k][j + 1], rows[k + 1][j + 1], rows[k + 1][j]))
finish('upperStream', upper, M['kbStream'], smooth_all=True)


# ------------------------------------------------------------------ sculpted shapes, placed in metres
def ellipsoid(bm, cx, cy, cz, rx, ry, rz, heading, pitch, segs):
    m = (Matrix.Translation(PL.p(cx, cy, cz)) @ Matrix.Rotation(heading, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y')
         @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0)))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs // 2), radius=1.0, matrix=m)


def local(x0, y0, a, u, v):
    """The point u ahead and v to the left of (x0, y0), facing a."""
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def limb(bm, p0, p1, r0, r1, segs):
    """A tapered round limb from p0 to p1, in metres."""
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


def boulder(bm, x0, y0, z0, rx, ry, rz, seed):
    """A rounded mossy boulder: a ball softly dented by noise."""
    m = Matrix.Translation(PL.p(x0, y0, z0)) @ Matrix.Rotation(seed, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    made = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Identity(4))
    for v in made['verts']:
        c = v.co.copy()
        k = 1.0 + 0.14 * noise.noise((c.x * 1.3 + seed, c.y * 1.3, c.z * 1.3))
        v.co = m @ Vector((c.x * k, c.y * k, c.z * k))


# ------------------------------------------------------------------ the fall: its curtain bowing out from the lip, white water churning in the pool below
FX = course(LIP)
curtain = bmesh.new()
for mid, half, seed in ((-0.45, 0.85, 4.0), (1.15, 0.3, 5.0)):        # the main strand, and a thin one beside it past a rock on the lip
    grid = []
    for i in range(11):
        t = i / 10
        spread = half * (1.0 + 0.45 * t)
        left = mid - spread * (1.0 + 0.25 * noise.noise((t * 4.0, 0.5, seed)))
        right = mid + spread * (1.0 + 0.25 * noise.noise((t * 4.0, 1.5, seed)))
        grid.append([curtain.verts.new(PL.p(FX + left + (right - left) * j / 4, LIP + 0.3 - 1.7 * math.sin(t * math.pi / 2) + 0.12 * noise.noise((j, t * 5.0, seed)),
                                            level(LIP + 0.3, 0.0) + 0.02 - (DROP + 0.05) * t)) for j in range(5)])
    for i in range(10):
        for j in range(4):
            curtain.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
finish('fall', curtain, M['kbFalls'], smooth_all=True)
churn = []
for k in range(9):                                                # one churned patch at its foot, trailing off down the pool
    a = -math.pi / 2 + rng.uniform(-0.9, 0.9)
    dd = 0.4 + 0.35 * k
    churn.append((PL.p(FX + dd * math.cos(a) * 0.8, LIP - 0.9 + dd * math.sin(a), W + 0.05), (1.3 - 0.08 * k) * S, 0.28))
blob_cloud('churn', M['kbFoam'], churn, subdivisions=3)
for k, (bx, by, r) in enumerate(((FX - 2.3, LIP + 0.6, 1.0), (FX + 2.4, LIP + 0.4, 1.2), (FX - 3.4, LIP - 0.4, 0.9), (FX + 3.6, LIP - 1.2, 1.0),
                                  (FX - 3.2, LIP - 4.0, 0.8), (FX + 3.0, LIP - 5.5, 0.7), (FX - 1.5, LIP - 7.5, 0.6))):
    boulder(part(M['kbRock']), bx, by, H(bx, by) + 0.2 * r, r * 1.2, r, r * 0.8, 7.0 + k)


# ------------------------------------------------------------------ the meadow stream: riffles of white water over stones, stones at its edges, sedges along its banks
RIFFLES = []
for n, s0 in enumerate((11.0, 21.0, 28.0)):                        # riffles on the straighter runs between the bends
    rx0, ry0, nx, ny, _ = stream_at(s0)
    tx, ty = ny, -nx                                              # downstream
    hw = half_width(s0)
    fr = random.Random(700 + n)
    for j in range(5):                                            # a line of stones across the stream, just breaking the surface
        u, v, r = fr.uniform(-0.3, 0.3), (-0.8 + 0.4 * j) * hw + fr.uniform(-0.15, 0.15), fr.uniform(0.28, 0.42)
        boulder(part(M['kbStone']), rx0 + u * tx + v * nx, ry0 + u * ty + v * ny, W - 0.06, 1.2 * r, r, 0.55 * r, 20.0 + 5 * n + j)
    for j in range(int(1.7 * hw / 0.32)):                         # the white water breaking over them, all the way across
        u, v = fr.uniform(0.35, 0.7), -0.85 * hw + 0.32 * j
        RIFFLES.append((PL.p(rx0 + u * tx + v * nx, ry0 + u * ty + v * ny, W), fr.uniform(0.32, 0.45) * S, 0.16))
    for j in range(4):                                            # and running on in ragged tongues through the gaps
        v, r = (-0.6 + 0.4 * j) * hw + fr.uniform(-0.15, 0.15), fr.uniform(0.3, 0.42)
        for i in range(1 + fr.randrange(4)):
            u, v = 0.85 + 0.3 * i, v + fr.uniform(-0.15, 0.15)
            RIFFLES.append((PL.p(rx0 + u * tx + v * nx, ry0 + u * ty + v * ny, W), (r - 0.05 * i) * S, 0.14))
blob_cloud('riffles', M['kbFoam'], RIFFLES, subdivisions=3)
EDGE_STONES = []
for _ in range(400):                                              # stones half in the water along its edges
    s, side = rng.uniform(1.5, 36.0), rng.choice((-1.0, 1.0))
    fx, fy, nx, ny, _ = stream_at(s)
    v = side * (half_width(s) + rng.uniform(-0.25, 0.05))
    X, Y = fx + v * nx, fy + v * ny
    if len(EDGE_STONES) < 16 and PL.r(X, Y) < PL.reach - 1.0 and bar_r(s, v) > 1.3 and abs(s - 4.6) > 2.0 \
            and all(math.hypot(X - ex, Y - ey) > 2.5 for ex, ey in EDGE_STONES):
        EDGE_STONES.append((X, Y))
for k, (X, Y) in enumerate(EDGE_STONES):
    r = 0.2 + 0.18 * random.Random(800 + k).random()
    boulder(part(M['kbStone']), X, Y, W - 0.03, 1.2 * r, r, 0.6 * r, 40.0 + k)


def sedge(bm, X, Y, seed):
    """A clump of sedge: stiff blades rising from a tussock, leaning out and arching over at their tips."""
    sr = random.Random(seed)
    z = H(X, Y) - 0.05
    for j in range(9):
        a = 2 * math.pi * j / 9 + sr.uniform(-0.3, 0.3)
        lean, tall = sr.uniform(0.15, 0.5), sr.uniform(0.7, 1.15)
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for i in range(4):
            t = i / 3
            out = (math.sin(lean) * t + 0.25 * t * t) * tall
            up = (math.cos(lean) * t - 0.2 * t * t) * tall
            half = 0.08 * (1.0 - t) + 0.01
            cx, cy = X + out * ca, Y + out * sa
            ring.append((bm.verts.new(PL.p(cx - half * sa, cy + half * ca, z + up)), bm.verts.new(PL.p(cx + half * sa, cy - half * ca, z + up))))
        for i in range(3):
            bm.faces.new((ring[i][0], ring[i][1], ring[i + 1][1], ring[i + 1][0]))


SEDGES = {M['kbSedge']: bmesh.new(), M['kbSedgePale']: bmesh.new()}
clumps = []
for _ in range(6000):                                             # in drifts along both banks, gaps of plain grass between
    s, side = rng.uniform(0.5, 37.0), rng.choice((-1.0, 1.0))
    fx, fy, nx, ny, _ = stream_at(s)
    v = side * (half_width(s) + rng.uniform(-0.2, 0.5))
    X, Y = fx + v * nx, fy + v * ny
    if len(clumps) < 120 and noise.noise((s / 3.0, side * 5.0, 4.0)) > -0.15 and PL.r(X, Y) < PL.reach - 1.2 and bar_r(s, v) > 1.25 \
            and abs(s - 4.6) > 1.8 and all(math.hypot(X - cx, Y - cy) > 0.6 for cx, cy in clumps) \
            and all(math.hypot(X - ex, Y - ey) > 0.6 for ex, ey in EDGE_STONES):
        clumps.append((X, Y))
for k, (X, Y) in enumerate(clumps):
    sedge(SEDGES[rng.choice((M['kbSedge'], M['kbSedge'], M['kbSedgePale']))], X, Y, 900 + k)
for mat, bm in SEDGES.items():
    finish(f'{mat.name}Clumps', bm, mat, smooth_all=True)


# ------------------------------------------------------------------ the tea estate: clipped bushes in rows along the contours, pickers among them
PROFILE = ((-0.5, -0.25), (-0.53, 0.45), (-0.44, 0.84), (-0.26, 1.0), (0.0, 1.04), (0.26, 1.0), (0.44, 0.84), (0.53, 0.45), (0.5, -0.25))
TEA = bmesh.new()


def row_y(k, X):
    return -30.0 + 1.65 * k + 1.4 * math.sin(X / 10.0)


def hedge(bm, pts):
    """A row of clipped tea along pts: rounded shoulders under a flat plucking table, a little uneven."""
    rings = []
    for k, (X, Y) in enumerate(pts):
        a, b = pts[max(k - 1, 0)], pts[min(k + 1, len(pts) - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty)
        nx, ny = -ty / L, tx / L
        z = H(X, Y)
        tall = 0.95 + 0.12 * noise.noise((X / 3.0, Y / 3.0, 30.0))
        wide = 1.0 + 0.08 * noise.noise((X / 2.0, Y / 2.0, 31.0))
        rings.append([bm.verts.new(PL.p(X + nx * u * wide, Y + ny * u * wide, z + h * tall)) for u, h in PROFILE])
    for k in range(len(rings) - 1):
        for j in range(len(PROFILE) - 1):
            bm.faces.new((rings[k][j], rings[k][j + 1], rings[k + 1][j + 1], rings[k + 1][j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


for k in range(19):
    run = []
    for i in range(81):                                           # the last point always falls outside the estate, ending the row
        X = -37.0 + 0.5 * i
        Y = row_y(k, X)
        if PL.r(X, Y) < PL.reach - 1.0 and tea_zone(X, Y) and abs(X + 19.0) > 0.9:
            run.append((X, Y))
            continue
        if len(run) > 2:
            hedge(TEA, run)
        run = []
finish('tea', TEA, M['kbTea'], smooth_all=True)
PICKERS = []
for X, k in ((-9.5, 14), (-13.0, 9), (-21.0, 5), (-16.5, 12), (-26.0, 9), (-11.0, 4)):
    Y = row_y(k, X) + 0.82
    PICKERS.append((X, Y, H(X, Y)))
    bx = X + 0.6                                                  # a picker's basket resting on the bushes beside them
    by = row_y(k, bx)
    bz = H(bx, by) + 0.95
    limb(part(M['kbBasket']), (bx, by, bz), (bx, by, bz + 0.5), 0.26, 0.33, 12)


# ------------------------------------------------------------------ the forest: crowns of many sizes and greens; at its edge the trunks, mossy, beard moss hanging
def frond(bm, base, a, L, lift, droop, width):
    """A frond: its midrib arching out and down from the crown, leaflets along both sides in a V."""
    ca, sa = math.cos(a), math.sin(a)
    prev = None
    for i in range(13):
        t = i / 12
        p = base + Vector((ca * L * t, sa * L * t, L * (lift * t - droop * t * t)))
        w = width * math.sin(math.pi * min(1.0, t * 1.1)) + 0.04
        left = p + Vector((-sa * w, ca * w, -0.3 * w))
        right = p + Vector((sa * w, -ca * w, -0.3 * w))
        cur = [bm.verts.new(PL.p(*q)) for q in (left, p, right)]
        if prev:
            bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
        prev = cur


CROWNS = {M['kbCrownDark']: [], M['kbCrownA']: [], M['kbCrownB']: [], M['kbCrownBlue']: [], M['kbCrownTall']: []}
BEARD = []
spaced = {}


def room(X, Y, Z, r):
    gx, gy = int(X // 8.0), int(Y // 8.0)
    near = [spaced.get((gx + i, gy + j), []) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    return not any(math.sqrt((X - ox) ** 2 + (Y - oy) ** 2 + (Z - oz) ** 2) < 0.62 * (r + orr) for cell in near for ox, oy, oz, orr in cell)


def tree(X, Y, h, r, mat, trunk, seed):
    """A forest tree: its crown a few rounded masses; at the forest's edge its trunk showing, beard moss hanging from it."""
    tr = random.Random(seed)
    z = H(X, Y)
    cz = z + h
    spaced.setdefault((int(X // 8.0), int(Y // 8.0)), []).append((X, Y, cz, r))
    CROWNS[mat].append((PL.p(X, Y, cz), r * S, tr.uniform(0.72, 0.9)))
    for _ in range(tr.randint(1, 3)):
        a, o = tr.uniform(0.0, 2 * math.pi), tr.uniform(0.4, 0.65) * r
        CROWNS[mat].append((PL.p(X + o * math.cos(a), Y + o * math.sin(a), cz - tr.uniform(0.1, 0.35) * r), r * tr.uniform(0.5, 0.7) * S, tr.uniform(0.7, 0.9)))
    if trunk:
        limb(part(M['kbBark']), (X, Y, z - 0.3), (X + tr.uniform(-0.4, 0.4), Y + tr.uniform(-0.4, 0.4), cz - 0.4 * r), 0.22 + 0.05 * r, 0.16, 10)
        for _ in range(tr.randint(2, 3)):
            a, o = tr.uniform(0.0, 2 * math.pi), tr.uniform(0.45, 0.65) * r
            BEARD.append((PL.p(X + o * math.cos(a), Y + o * math.sin(a), cz - 0.6 * r - 0.7), tr.uniform(0.11, 0.15) * S, 6.0))


# the two trees by the fall where the monkeys sit, their limbs reaching out over the pool and the viewpoint
CHIMP_TREE, COLOBUS_TREE = (-9.5, 9.5), (8.0, 10.0)
CHIMP_LIMBS = ((2.6, -3.0, 3.6, 0.7), (3.2, 0.4, 4.3, 0.8), (-2.0, -2.6, 4.8, 0.8))
COLOBUS_LIMBS = ((-3.2, -2.6, 3.4, 0.6), (-3.0, 0.8, 4.1, 0.7), (2.0, -2.2, 4.6, 0.7))
for (tx, ty), h, r, reach_out in ((CHIMP_TREE, 8.0, 3.2, CHIMP_LIMBS), (COLOBUS_TREE, 7.5, 2.9, COLOBUS_LIMBS)):
    z = H(tx, ty)
    limb(part(M['kbBark']), (tx, ty, z - 0.3), (tx, ty + 0.4, z + h - 0.3 * r), 0.55, 0.3, 14)
    for dx, dy, at, rise in reach_out:
        limb(part(M['kbBark']), (tx, ty, z + at), (tx + dx, ty + dy, z + at + rise), 0.24, 0.1, 10)
        t = rng.uniform(0.3, 0.8)                                   # a drape of beard moss somewhere along the limb
        BEARD.append((PL.p(tx + dx * t, ty + dy * t, z + at + rise * t - 0.75), 0.12 * S, 6.0))
    cx, cy = tx - 0.2, ty + 1.5
    for k in range(6):
        a = 2 * math.pi * k / 6
        CROWNS[M['kbCrownB']].append((PL.p(cx + 2.2 * math.cos(a), cy + 2.2 * math.sin(a), z + h + 0.6 * math.sin(3 * a)), r * 0.7 * S, 0.8))
    CROWNS[M['kbCrownB']].append((PL.p(cx, cy, z + h + 1.2), r * S, 0.8))
    spaced.setdefault((int(cx // 8.0), int(cy // 8.0)), []).append((cx, cy, z + h, r + 2.0))

made = 0
for _ in range(70000):
    X, Y = rng.uniform(-37.0, 37.0), rng.uniform(-14.0, 37.0)
    depth = Y - edge(X)
    if depth < 0.5 or made >= 800:
        continue
    d = across(X, Y)
    if d < 3.4 + widen(Y) and Y < 27.0:                           # the stream open to the sky, but for its head under the trees
        continue
    tall = rng.random() < 0.05
    r = 1.6 + 1.2 * rng.random() ** 1.3
    h = 0.5 * r + 1.5 + 2.5 * sst(0.0, 10.0, depth) + rng.uniform(-0.5, 0.8)
    mat = rng.choice((M['kbCrownA'], M['kbCrownB'], M['kbCrownA']))
    patch = noise.noise((X / 12.0, Y / 12.0, 40.0))
    if patch > 0.2:
        mat = M['kbCrownDark']
    if patch < -0.25:
        mat = M['kbCrownBlue']
    if tall:
        r, h, mat = r + 1.0, h + 3.5, M['kbCrownTall']
    if PL.r(X, Y) > PL.reach - 1.4 * r - 0.3 or trail_d(X, Y) < 1.5 or not room(X, Y, H(X, Y) + h, r):
        continue
    tree(X, Y, h, r, mat, depth < 3.0 or d < 5.5 + widen(Y), 1000 + made)
    made += 1
for k, (X, Y, r) in enumerate(((3.5, -21.0, 2.6), (-0.5, -29.0, 2.2), (9.0, -27.5, 2.4))):   # a few lone trees out on the meadow
    tree(X, Y, 2.2 + 1.3 * r, r, M['kbCrownA'], True, 90 + k)
for k, (mat, blobs) in enumerate(CROWNS.items()):
    blob_cloud(f'forest{k}', mat, blobs, subdivisions=2)
blob_cloud('beardMoss', M['kbBeard'], BEARD, subdivisions=2)

# tree ferns by the stream and along the forest's edge, shrubs fringing it
FERNS, DRYF = bmesh.new(), bmesh.new()
ferns = []
for _ in range(8000):
    X, Y = rng.uniform(-24.0, 26.0), rng.uniform(-16.0, 16.0)
    d, depth = across(X, Y), Y - edge(X)
    near_water = 3.0 + widen(Y) < d < 6.5 + widen(Y)
    if len(ferns) < 16 and (near_water or -3.0 < depth < 1.5) and PL.r(X, Y) < PL.reach - 4.0 and trail_d(X, Y) > 1.8 \
            and not tea_zone(X, Y) and all(math.hypot(X - fx, Y - fy) > 3.2 for fx, fy in ferns) \
            and math.hypot(X - CHIMP_TREE[0], Y - CHIMP_TREE[1]) > 3.0 and math.hypot(X - COLOBUS_TREE[0], Y - COLOBUS_TREE[1]) > 3.0 \
            and math.hypot(X - HUT[0], Y - HUT[1]) > 5.0:
        ferns.append((X, Y))
for k, (X, Y) in enumerate(ferns):
    fr = random.Random(600 + k)
    z = H(X, Y)
    top = Vector((X + fr.uniform(-0.3, 0.3), Y + fr.uniform(-0.3, 0.3), z + fr.uniform(2.6, 4.4)))
    limb(part(M['kbFernTrunk']), (X, Y, z - 0.2), (top.x, top.y, top.z), 0.2, 0.13, 8)
    for j in range(14):
        frond(FERNS, top, 2 * math.pi * j / 14 + fr.uniform(-0.15, 0.15), fr.uniform(2.0, 2.6), fr.uniform(0.35, 0.6), fr.uniform(0.8, 1.1), 0.42)
    for _ in range(4):
        frond(DRYF, top - Vector((0.0, 0.0, 0.3)), fr.uniform(0.0, 2 * math.pi), 1.6, -0.9, 0.2, 0.3)
finish('fernFronds', FERNS, M['kbFern'])
finish('fernSkirts', DRYF, M['kbFernDry'])
shrubs = []
BANK_K = [k for k, f in enumerate(FRAME) if 0.0 < f[1] < 8.0]   # round the pool; the meadow's banks are open grass
for _ in range(9000):
    X = rng.uniform(-36.0, 36.0)
    Y = edge(X) + rng.uniform(-2.5, 0.8)
    if rng.random() < 0.12:                                       # a few by the pool
        fx, fy, nx, ny, _ = FRAME[rng.choice(BANK_K)]
        v = rng.choice((-1.0, 1.0)) * (3.6 + widen(fy) + rng.uniform(0.0, 2.5))
        X, Y = fx + v * nx, fy + v * ny
    r = rng.uniform(0.7, 1.3)
    if len(shrubs) < 90 and PL.r(X, Y) < PL.reach - 1.5 * r - 0.5 and across(X, Y) > 2.8 + widen(Y) and trail_d(X, Y) > 1.5 \
            and not tea_zone(X, Y) and math.hypot(X - HUT[0], Y - HUT[1]) > 4.5 and all(math.hypot(X - sx, Y - sy) > 1.6 for sx, sy, _ in shrubs) \
            and all(math.hypot(X - fx, Y - fy) > 1.5 for fx, fy in ferns):
        shrubs.append((X, Y, r))
blob_cloud('shrubs', M['kbShrub'], [(PL.p(X + 0.4 * r * k, Y - 0.2 * r * k, H(X, Y) + (0.6 - 0.15 * k) * r), r * (1.0 - 0.3 * k) * S, 0.8)
                                    for X, Y, r in shrubs for k in range(2)], subdivisions=3)


# ------------------------------------------------------------------ the monkeys: a colobus troop and a chimpanzee pair in the trees, a mother and young in the clearing
def chimp(x, y, z, a, s):
    """A chimpanzee sitting hunched, arms down to its knees, facing a."""
    body, face = part(M['kbChimp']), part(M['kbFace'])

    def at(u, v, w):
        px, py = local(x, y, a, u * s, v * s)
        return px, py, z + w * s
    ellipsoid(body, *at(0.0, 0.0, 0.36), 0.24 * s, 0.22 * s, 0.34 * s, a, 0.25, 12)
    ellipsoid(body, *at(0.1, 0.0, 0.74), 0.13 * s, 0.13 * s, 0.13 * s, a, 0.0, 10)
    ellipsoid(face, *at(0.21, 0.0, 0.7), 0.07 * s, 0.09 * s, 0.07 * s, a, 0.0, 8)
    for v in (-1.0, 1.0):
        limb(body, at(0.04, 0.2 * v, 0.6), at(0.28, 0.2 * v, 0.12), 0.07 * s, 0.06 * s, 8)
        limb(body, at(0.0, 0.13 * v, 0.1), at(0.3, 0.2 * v, 0.3), 0.09 * s, 0.08 * s, 8)
        limb(body, at(0.3, 0.2 * v, 0.3), at(0.34, 0.18 * v, 0.0), 0.07 * s, 0.06 * s, 8)


def colobus(x, y, z, a):
    """An Angolan colobus sitting on a limb: black, the long white mantle down its flanks, a white brow and
    cheeks round its black face, its tail hanging down behind the limb to a white plume."""
    black, white = part(M['kbColobus']), part(M['kbMantle'])

    def at(u, v, w):
        px, py = local(x, y, a, u, v)
        return px, py, z + w
    ellipsoid(black, *at(0.0, 0.0, 0.24), 0.15, 0.13, 0.24, a, 0.2, 10)
    for v in (-1.0, 1.0):
        ellipsoid(white, *at(-0.02, 0.11 * v, 0.17), 0.15, 0.06, 0.2, a, -0.15, 8)
    ellipsoid(black, *at(0.07, 0.0, 0.52), 0.085, 0.085, 0.085, a, 0.0, 8)
    ellipsoid(white, *at(0.1, 0.0, 0.5), 0.05, 0.1, 0.1, a, 0.0, 8)
    ellipsoid(black, *at(0.14, 0.0, 0.49), 0.035, 0.05, 0.045, a, 0.0, 6)
    limb(black, at(-0.16, 0.0, 0.08), at(-0.22, 0.0, -0.45), 0.035, 0.03, 6)
    ellipsoid(white, *at(-0.23, 0.0, -0.68), 0.06, 0.06, 0.24, a, 0.0, 8)


FRONT = -math.pi / 2                                              # facing out of the tile's front
tx, ty = CHIMP_TREE
z = H(tx, ty)
for (dx, dy, at, rise), t, s, turn in ((CHIMP_LIMBS[0], 0.62, 1.0, 0.4), (CHIMP_LIMBS[1], 0.7, 0.95, -0.3)):
    chimp(tx + dx * t, ty + dy * t, z + at + rise * t + 0.16, FRONT + turn, s)
tx, ty = COLOBUS_TREE
z = H(tx, ty)
for (dx, dy, at, rise), t, turn in ((COLOBUS_LIMBS[0], 0.55, 0.3), (COLOBUS_LIMBS[0], 0.85, -0.2), (COLOBUS_LIMBS[1], 0.75, -0.6)):
    colobus(tx + dx * t, ty + dy * t, z + at + rise * t + 0.12, FRONT + turn)
for x, y, a, s in ((-10.0, 2.6, FRONT + 0.3, 1.0), (-9.2, 2.0, FRONT - 0.5, 0.5)):
    chimp(x, y, H(x, y) - 0.02, a, s)


# ------------------------------------------------------------------ the viewpoint, the bridge and the ranger's hut
VIEW = (-4.6, 6.8, math.atan2(LIP - 6.8, FX + 4.6))
vz = max(H(*p) for p in (local(*VIEW, u, v) for u in (-1.4, 1.4) for v in (-1.6, 1.6))) + 0.35
K.turned_box('deck', VIEW[0], VIEW[1], 2.8, 3.2, vz - 1.2, vz, VIEW[2])
for v in (-1.5, 1.5):
    K.turned_box('deck', *local(*VIEW, 1.35, v), 0.12, 0.12, vz, vz + 1.0, VIEW[2])
K.turned_box('deck', *local(*VIEW, 1.35, 0.0), 0.1, 3.1, vz + 0.92, vz + 1.02, VIEW[2])
ba = math.atan2(BRIDGE_B[1] - BRIDGE_A[1], BRIDGE_B[0] - BRIDGE_A[0])
bl = math.hypot(BRIDGE_B[0] - BRIDGE_A[0], BRIDGE_B[1] - BRIDGE_A[1])
BC = ((BRIDGE_A[0] + BRIDGE_B[0]) / 2, (BRIDGE_A[1] + BRIDGE_B[1]) / 2, ba)
bz = max(H(*BRIDGE_A), H(*BRIDGE_B)) + 0.2                       # the planks, a little over the low banks
K.turned_box('deck', BC[0], BC[1], bl + 0.6, 1.4, bz - 0.15, bz, ba)
for k in range(6):
    u = -bl / 2 + bl * k / 5
    for v in (-0.65, 0.65):
        K.turned_box('deck', *local(*BC, u, v), 0.12, 0.12, bz - 0.4, bz + 0.9, ba)
for v in (-0.65, 0.65):
    K.turned_box('deck', *local(*BC, 0.0, v), bl, 0.1, bz + 0.8, bz + 0.9, ba)
HX, HY = HUT
hz = H(HX, HY)
limb(part(M['kbMud']), (HX, HY, hz - 0.4), (HX, HY, hz + 2.1), 2.2, 2.15, 28)
limb(part(M['kbThatch']), (HX, HY, hz + 1.85), (HX, HY, hz + 4.5), 3.0, 0.1, 28)
K.box('door', HX - 0.45, HY - 2.26, HX + 0.45, HY - 2.0, hz - 0.1, hz + 1.75)

people = PICKERS + [(-5.2, 7.2, vz), (-4.0, 6.3, vz), (-5.7, 6.0, vz), (-4.7, 7.9, vz), (-6.0, 8.6, H(-6.0, 8.6)),
                    (-4.3, -10.0, H(-4.3, -10.0)), (-5.1, -19.0, H(-5.1, -19.0)), (-3.7, -3.5, H(-3.7, -3.5)),
                    (BC[0], BC[1], bz), (HX - 1.4, HY - 3.0, H(HX - 1.4, HY - 3.0))]
K.people(people, PL.people_scale(), seed=12)

for mat, bm in SHAPES.items():
    finish(f'{mat.name}Shapes', bm, mat, smooth_all=True)
K.build({'deck': M['kbDeck'], 'door': M['kbDoor']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('kibira')
