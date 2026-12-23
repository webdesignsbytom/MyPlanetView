# The Amalfi Coast: the town of Amalfi on its stretch of the coast, in the high-quality look (hq.py, parts.py),
# laid out in metres and drawn compact. A slice of the steep coast cut like a museum model, its cut ends
# showing the limestone's beds, and the town stacked up it on terraces: houses in cream, ochre, pale yellow
# and white, flat-roofed behind their parapets or vaulted, shuttered and balconied; the Cathedral of
# Sant'Andrea at the top of its great stair, its striped front with the arcaded porch and the gold mosaic in
# its gable, and its bell tower crowned with four turrets and a dome of green and yellow majolica; lemon
# groves under their pergolas on the terraces either side, pines on the top. Along the foot of the cliff the
# coast road on its arches, a bus on it; below, the square with its fountain, the pebble beach of the Marina
# Grande with its rows of umbrellas, boats with proper hulls pulled up on it and moored by the little pier,
# and people on the beach, the stair and the square.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P amalfi-coast.py -- amalfi-coast-1024.png 1024 amalfi-coast.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.017, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1131)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def hash2(i, j):
    return math.sin(i * 127.1 + j * 311.7) * 43758.5453 % 1.0


def vnoise(x, y):
    """Smooth value noise, 0 to 1, its features about a unit apart."""
    i, j = math.floor(x), math.floor(y)
    fx, fy = smooth(x - i), smooth(y - j)
    a, b, c, d = hash2(i, j), hash2(i + 1, j), hash2(i, j + 1), hash2(i + 1, j + 1)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


# ------------------------------------------------------------------ materials
def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex or a socket) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    if isinstance(colour, str):
        m.inputs[7].default_value = lin(colour)
    else:
        l.new(colour, m.inputs[7])
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def noise(mat, size, stretch=1.0, detail=3.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def upward(mat):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs['Vector'])
    return sep.outputs['Z']


def water():
    """The sea: clear, refracting, its colour deepening the farther light goes through it; shadows pass."""
    mat = material('afSea', '#f4fcfb', 0.02, bump=0.05, bump_scale=60, transmission=1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf, out = n['Principled BSDF'], n['Material Output']
    bsdf.inputs['IOR'].default_value = 1.12
    clear = n.new('ShaderNodeBsdfTransparent')
    path = n.new('ShaderNodeLightPath')
    mix = n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Shadow Ray'], mix.inputs['Fac'])
    l.new(bsdf.outputs['BSDF'], mix.inputs[1])
    l.new(clear.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    vol = n.new('ShaderNodeVolumeAbsorption')
    vol.inputs['Color'].default_value = lin('#3aa6cc')
    vol.inputs['Density'].default_value = 7.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def seabed():
    """The sea floor: pale pebbles and sand by the shore, deep blue farther out (the attribute 'deep')."""
    mat = material('afSeabed', '#aaa392', 0.9, vary='#9c9585', vary_scale=20, bump=0.3, bump_scale=300)
    n = mat.node_tree.nodes
    at = n.new('ShaderNodeAttribute')
    at.attribute_name = 'deep'
    mix_in(mat, at.outputs['Fac'], '#22597e')
    return mat


def stripes(name, light, dark, period, share):
    """Stone laid in level courses: `light`, a course of `dark` every `period` metres, `share` of each period."""
    mat = cavity(material(name, light, 0.7, vary=light, vary_scale=30, bump=0.2, bump_scale=300), 0.02, 0.5)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs['Vector'])
    m = n.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    m.inputs[1].default_value = 1.0 / (period * S)
    l.new(sep.outputs['Z'], m.inputs[0])
    fr = n.new('ShaderNodeMath')
    fr.operation = 'FRACT'
    l.new(m.outputs['Value'], fr.inputs[0])
    mix_in(mat, ranged(mat, fr.outputs['Value'], 1.0 - share - 0.02, 1.0 - share + 0.02, 1.0), dark)
    return mat


def majolica():
    """Glazed tiles, green and yellow, set diagonally."""
    mat = material('afMajolica', '#2c7a47', 0.2, vary='#287042', vary_scale=40, coat=0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.6, 0.0, 0.785)
    mp.inputs['Scale'].default_value = (1.0 / (0.75 * S),) * 3
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    ch = n.new('ShaderNodeTexChecker')
    ch.inputs['Scale'].default_value = 1.0
    l.new(mp.outputs['Vector'], ch.inputs['Vector'])
    mix_in(mat, ch.outputs['Fac'], '#e4bf35')
    return mat


def hull_paint(name, colour, vary):
    """A boat's paint, its deck boards where it faces up."""
    mat = material(name, colour, 0.35, vary=vary, vary_scale=30, coat=0.5)
    mix_in(mat, ranged(mat, upward(mat), 0.75, 0.9, 1.0), '#a3825a')
    return mat


M['afSea'] = water()
M['afSeabed'] = seabed()
M['afPebble'] = material('afPebble', '#aca595', 0.9, vary='#9e9786', vary_scale=12, bump=0.5, bump_scale=700)
M['afRock'] = cavity(material('afRock', '#beb39c', 0.9, vary='#b5a991', vary_scale=8, bump=0.4, bump_scale=60), 0.02, 0.4)
mix_in(M['afRock'], ranged(M['afRock'], noise(M['afRock'], 30.0, 0.08, 1.0), 0.42, 0.56, 0.85), '#978a73')
mix_in(M['afRock'], ranged(M['afRock'], noise(M['afRock'], 18.0, 0.05, 1.0), 0.55, 0.62, 0.6), '#d1c6ae')
M['afRetain'] = cavity(material('afRetain', '#a39479', 0.9, vary='#978a70', vary_scale=14, bump=0.6, bump_scale=400), 0.02, 0.45)
M['afGarden'] = material('afGarden', '#6c7c42', 0.95, vary='#5f7039', vary_scale=10, bump=0.5, bump_scale=200)
M['afScrub'] = material('afScrub', '#5f6d3c', 0.95, vary='#6c7845', vary_scale=8, bump=0.5, bump_scale=200)
M['afPave'] = cavity(material('afPave', '#cbbfa8', 0.8, vary='#bfb39b', vary_scale=40, bump=0.3, bump_scale=500), 0.02, 0.5)
M['afTrim'] = cavity(material('afTrim', '#f3efe4', 0.6, vary='#e9e4d6', vary_scale=40), 0.02, 0.5)
M['afGlass'] = material('afGlass', '#28323c', 0.15, coat=0.6)
M['afDark'] = material('afDark', '#2a2622', 0.9)
M['afDoor'] = material('afDoor', '#5b4634', 0.7, vary='#4e3c2c', vary_scale=60)
M['afShutter'] = material('afShutter', '#4b6b49', 0.6, vary='#557652', vary_scale=40)
M['afIron'] = material('afIron', '#2d2d2b', 0.5, metallic=0.6)
M['afVault'] = cavity(material('afVault', '#f2efe7', 0.7, vary='#e8e4da', vary_scale=30, bump=0.2, bump_scale=300), 0.02, 0.5)
WALLS = []
for name, c, v in (('afCream', '#efe2c0', '#e6d8b4'), ('afOchre', '#d9ab60', '#cfa057'), ('afYellow', '#eed689', '#e5cc7e'),
                   ('afWhite', '#f2eee4', '#e8e3d7'), ('afSand', '#e6cfa0', '#dcc595'), ('afLtOchre', '#e5c07c', '#dbb672')):
    M[name] = cavity(material(name, c, 0.85, vary=v, vary_scale=25, bump=0.2, bump_scale=300), 0.02, 0.5)
    WALLS.append(name)
M['afStripe'] = stripes('afStripe', '#eee9da', '#3b403d', 1.1, 0.38)
M['afMajolica'] = majolica()
M['afGold'] = material('afGold', '#cf9f32', 0.4, vary='#c0912b', vary_scale=60, metallic=0.2)
M['afMosaicBlue'] = material('afMosaicBlue', '#2d4d6e', 0.5, vary='#36597c', vary_scale=60)
M['afGilt'] = material('afGilt', '#d3ac4c', 0.3, metallic=0.8)
M['afRecess'] = material('afRecess', '#b9b2a2', 0.8)
M['afNave'] = cavity(material('afNave', '#e9dcc0', 0.85, vary='#dfd1b3', vary_scale=25, bump=0.2, bump_scale=300), 0.02, 0.5)
M['afTower'] = cavity(material('afTower', '#dcc79d', 0.85, vary='#d1bb90', vary_scale=25, bump=0.3, bump_scale=300), 0.02, 0.5)
M['afRoof'] = cavity(material('afRoof', '#8c7e6a', 0.85, vary='#7f725f', vary_scale=40, bump=0.5, bump_scale=600), 0.02, 0.5)
M['afMarble'] = cavity(material('afMarble', '#e9e6de', 0.5, vary='#dcd8cf', vary_scale=40), 0.02, 0.5)
M['afAsphalt'] = material('afAsphalt', '#55575a', 0.9, vary='#4c4e51', vary_scale=40, bump=0.2, bump_scale=600)
M['afViaduct'] = cavity(material('afViaduct', '#cfc2a5', 0.85, vary='#c4b698', vary_scale=20, bump=0.4, bump_scale=400), 0.02, 0.5)
M['afPole'] = material('afPole', '#6d5841', 0.85, vary='#5f4c38', vary_scale=60)
M['afLemonLeaf'] = material('afLemonLeaf', '#3f6b2c', 0.85, vary='#4c7834', vary_scale=10, bump=0.5, bump_scale=200)
M['afLemon'] = material('afLemon', '#f0d23c', 0.5, vary='#e8c832', vary_scale=40)
M['afPine'] = material('afPine', '#3e5a2c', 0.9, vary='#4a6633', vary_scale=10, bump=0.5, bump_scale=200)
M['afGardenLeaf'] = material('afGardenLeaf', '#4f7a3a', 0.9, vary='#5c8642', vary_scale=10, bump=0.5, bump_scale=200)
M['afMacchia'] = material('afMacchia', '#55703a', 0.9, vary='#617c42', vary_scale=10, bump=0.5, bump_scale=200)
M['afTrunk'] = material('afTrunk', '#6a5544', 0.9)
M['afPierStone'] = cavity(material('afPierStone', '#bab3a2', 0.85, vary='#aea795', vary_scale=30, bump=0.4, bump_scale=400), 0.02, 0.5)
M['afHullWhite'] = hull_paint('afHullWhite', '#f3f1eb', '#ebe8e0')
M['afHullBlue'] = hull_paint('afHullBlue', '#2f5f99', '#2a568c')
M['afHullGreen'] = hull_paint('afHullGreen', '#3a7a5c', '#347152')
M['afBand'] = material('afBand', '#2c5f9c', 0.4)
M['afBandGreen'] = material('afBandGreen', '#2f6e52', 0.4)
M['afBus'] = material('afBus', '#2f5fa6', 0.35, coat=0.5)
M['afCarWhite'] = material('afCarWhite', '#eeeeea', 0.3, coat=0.6)
M['afCarGrey'] = material('afCarGrey', '#8d9296', 0.3, coat=0.6)
M['afSunbed'] = material('afSunbed', '#f1efe9', 0.6)
M['afPool'] = material('afPool', '#4f9fc4', 0.1, coat=0.8)
UMBRELLAS = []
for name, c in (('afUmbBlue', '#2f6db1'), ('afUmbYellow', '#e8c444'), ('afUmbTeal', '#2a958b'), ('afUmbWhite', '#f1efe8')):
    M[name] = material(name, c, 0.7, vary=c, vary_scale=30)
    UMBRELLAS.append(name)

# ------------------------------------------------------------------ the slice of coast: its terraces, the square, the cut
NT = 8                                       # retaining walls, the first rising from the square
ZP = 7.0                                     # the square and the road, over the sea
BOT = -4.0                                   # the slice's foot, under the sea floor
NOTCH = 12.5                                 # half the width kept clear of houses for the cathedral


def tz(k):
    """The level of terrace k; -1 is the square."""
    return ZP + 6.0 + 5.5 * k if k >= 0 else ZP


def riser(k, x):
    """Where terrace k's retaining wall stands (its foot), in metres: arcs round the bay, a little uneven
    away from the cathedral."""
    return -26.0 + 8.0 * k + 0.0025 * x * x + 1.0 * (vnoise(x / 14.0 + 3.0 * k, 0.7 * k) - 0.5) * smooth((abs(x) - 10.0) / 6.0)


def yf(x):
    """The square's front, where the road runs along on its arches."""
    return riser(0, x) - 16.0


def yback(x):
    return max(47.0, riser(NT - 1, x) + 5.0)


def shore(x):
    return -63.0 + 0.008 * x * x


# the cut ends: lines through (point, point), the slice kept on the inner side
CUTS = []
for (ax, ay), (bx, by) in (((-56.0, -44.0), (-72.0, 46.0)), ((56.0, -44.0), (72.0, 46.0))):
    dx, dy = bx - ax, by - ay
    k = math.hypot(dx, dy)
    nx, ny = -dy / k, dx / k
    if nx * (-ax) + ny * (-ay) > 0.0:                                                      # point the normal away from the middle
        nx, ny = -nx, -ny
    CUTS.append((ax, ay, nx, ny))


def outside(x, y):
    """How far (x, y) lies outside the slice's cut ends, in metres (inside, below 0)."""
    return max((x - ax) * nx + (y - ay) * ny for ax, ay, nx, ny in CUTS)


def cut(bm):
    """Slices a mesh of closed solids at the cut ends, closing each cut with a face; returns those faces."""
    filled = []
    for ax, ay, nx, ny in CUTS:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=PL.p(ax, ay, 0.0), plane_no=(nx, ny, 0.0), clear_outer=True)
        filled += bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)['faces']
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return filled


def profile(x):
    """The slice's outline across the coast at x, as (y, z): up the sea wall to the square, up each retaining
    wall and across its terrace, over the top to the back, down the back and along the foot."""
    pts = [(yf(x), BOT), (yf(x), ZP)]
    yb = yback(x)
    for k in range(NT):
        y0 = riser(k, x)
        y1 = riser(k + 1, x) if k + 1 < NT else yb
        pts += [(y0, tz(k - 1)), (y0 + 0.3, tz(k))]
        steps = 3 if k + 1 < NT else 8
        for j in range(1, steps):
            f = j / steps
            yy = y0 + 0.3 + (y1 - y0 - 0.3) * f
            rise = 0.0 if k + 1 < NT else 4.0 * smooth(f / 0.7) + 1.5 * vnoise(x / 9.0, yy / 9.0)
            pts.append((yy, tz(k) + rise))
    pts += [(yb, tz(NT - 1) + 4.0 + 1.5 * vnoise(x / 9.0, yb / 9.0)), (yb, BOT)]
    return pts


land = bmesh.new()
cols = []
for i in range(421):
    x = -84.0 + 0.4 * i
    cols.append([land.verts.new(PL.p(x, y, z)) for y, z in profile(x)])
for a, b in zip(cols, cols[1:]):
    for k in range(len(a)):
        j = (k + 1) % len(a)
        land.faces.new((a[k], a[j], b[j], b[k]))
land.faces.new(cols[0])
land.faces.new(list(reversed(cols[-1])))
for f in land.faces:
    f.normal_update()
    c = f.calc_center_median()
    mx, my, mz = c.x / S + PL.ox, c.y / S + PL.oy, (c.z - G) / S
    if f.normal.z > 0.7:
        f.material_index = 3 if mz < ZP + 0.5 else (4 if my > riser(NT - 1, mx) + 0.5 else 0)
    elif abs(f.normal.y) > 0.9 and my > yback(mx) - 0.5:
        f.material_index = 2
    else:
        f.material_index = 1
for f in cut(land):
    f.material_index = 2
multi('coast', land, [M['afGarden'], M['afRetain'], M['afRock'], M['afPave'], M['afScrub']], smooth=False)


# ------------------------------------------------------------------ the sea floor, the beach and the sea
def ground(x, y):
    """The beach rising from the sea between the cut ends, the sea floor shelving off round the slice."""
    d = max(shore(x) - y, outside(x, y))
    if d > 0.0:
        return -3.5 * smooth(d / 8.0)
    return 1.4 * smooth(-d / 6.0)


def pick(z, nz, x, y):
    return 1 if z > 0.02 * S else 0


floor = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['afSeabed'], M['afPebble']], pick, rings=300, segs=900, side=0)
deep = floor.data.attributes.new('deep', 'FLOAT', 'POINT')
deep.data.foreach_set('value', [smooth(-(v.co.z - G) / S / 3.0) for v in floor.data.vertices])
K = Kit(PL)
K.clipped('sea', [((PL.reach + 2.0) * math.cos(2 * math.pi * k / 96), (PL.reach + 2.0) * math.sin(2 * math.pi * k / 96)) for k in range(96)], -3.6, 0.0)

# ------------------------------------------------------------------ the coast road on its arches, cut with the slice
ROAD = Kit(PL)
SPRING = 3.2                                 # where the arches spring, and the deck's underside
XR = [-70.0 + 0.5 * i for i in range(281)]
front = [(x, yf(x) - 7.5) for x in XR]
ROAD.solid('asphalt', front + [(x, yf(x) + 0.5) for x in reversed(XR)], ZP - 0.6, ZP)
ROAD.solid('trim', [(x, y - 0.1) for x, y in front] + [(x, yf(x) - 7.0) for x in reversed(XR)], ZP - 0.8, ZP + 1.0)
for i in range(20):
    xa, xb = -70.0 + 7.0 * i, -63.0 + 7.0 * i
    ya, yb_ = yf(xa) - 7.5, yf(xb) - 7.5
    half = math.hypot(xb - xa, yb_ - ya) / 2
    tx, ty = (xb - xa) / (2 * half), (yb_ - ya) / (2 * half)
    nx, ny = ty, -tx
    r = half - 0.7
    arc = [(r * math.cos(math.pi * (1 - j / 14)), SPRING + r * math.sin(math.pi * (1 - j / 14))) for j in range(15)]
    ROAD.relief('viaduct', (xa + xb) / 2, (ya + yb_) / 2, nx, ny, -1.3, 0.0, [(-half, ZP - 0.5), (-half, SPRING)] + arc + [(half, SPRING), (half, ZP - 0.5)])
    ROAD.turned_box('viaduct', xa - nx * 0.65, ya - ny * 0.65, 1.4, 1.3, BOT, SPRING, math.atan2(ty, tx))
    ROAD.turned_box('trim', xa - nx * 0.65, ya - ny * 0.65, 1.8, 1.6, SPRING - 0.35, SPRING, math.atan2(ty, tx))
for x in [-66.0 + 6.0 * i for i in range(23)]:                                           # the line down the middle
    y = yf(x) - 3.75
    a = math.atan2(yf(x + 0.5) - yf(x - 0.5), 1.0)
    ROAD.turned_box('trim', x, y, 2.6, 0.18, ZP - 0.1, ZP + 0.03, a)
for bm in ROAD.solids.values():
    cut(bm)
ROAD.build({'asphalt': M['afAsphalt'], 'trim': M['afTrim'], 'viaduct': M['afViaduct']}, name='road')


def on_road(x, lane):
    """A point in a lane of the road at x (lane: metres towards the sea from the middle), and the road's heading."""
    return x, yf(x) - 3.75 - lane, math.atan2(yf(x + 0.5) - yf(x - 0.5), 1.0)


# a bus and two cars on the road
x, y, a = on_road(16.0, -1.8)
K.turned_box('bus', x, y, 11.5, 2.5, ZP + 0.45, ZP + 3.2, a)
K.turned_box('glass', x, y, 11.6, 2.6, ZP + 1.6, ZP + 2.7, a)
K.turned_box('carWhite', x, y, 11.2, 2.3, ZP + 3.2, ZP + 3.4, a)
for u in (-3.8, 3.6):
    K.turned_box('dark', x + math.cos(a) * u, y + math.sin(a) * u, 1.0, 2.6, ZP, ZP + 0.8, a)
for x0, lane, role in ((-24.0, 1.8, 'carWhite'), (38.0, -1.8, 'carGrey')):
    x, y, a = on_road(x0, lane)
    K.turned_box(role, x, y, 4.2, 1.8, ZP + 0.3, ZP + 1.1, a)
    K.turned_box('glass', x - math.cos(a) * 0.3, y - math.sin(a) * 0.3, 2.3, 1.7, ZP + 1.1, ZP + 1.6, a)
    K.turned_box(role, x - math.cos(a) * 0.3, y - math.sin(a) * 0.3, 2.1, 1.6, ZP + 1.6, ZP + 1.7, a)
    K.turned_box('dark', x, y, 3.0, 1.85, ZP, ZP + 0.5, a)

# ------------------------------------------------------------------ the Cathedral of Sant'Andrea
Z0 = tz(0)
PF = -25.4                                   # the porch's front
FY = -21.0                                   # the front wall's face
# the great stair up from the square, its walls either side
RUN, RISE = 9.0 / 16, (Z0 - ZP) / 16
stair = [(-35.0, ZP - 0.3)]
for i in range(16):
    stair += [(-35.0 + RUN * i, ZP + RISE * (i + 1)), (-35.0 + RUN * (i + 1), ZP + RISE * (i + 1))]
stair += [(PF + 0.5, Z0), (PF + 0.5, ZP - 0.3)]
K.prism_x('marble', -8.0, 8.0, stair)
for x0 in (-9.0, 8.0):
    K.prism_x('trim', x0, x0 + 1.0, [(-35.3, ZP - 0.3), (PF + 0.5, ZP - 0.3), (PF + 0.5, Z0 + 1.0), (-35.3, ZP + 1.0)])
# the porch: its arcade of pointed arches, a frieze of blind arches over it, the balustrade on its roof
K.box('stripe', -10.5, PF, 10.5, FY + 0.2, Z0 - 0.3, Z0 + 8.0)
for xa in (-8.0, -4.0, 0.0, 4.0, 8.0):
    K.portal(xa, PF, Z0, 2.4, 5.0, 0.0, -1.0, orders=1, shape='pointed', frame='trim', inner='recess', door='dark')
K.row('recess', -10.2, PF, 10.2, PF, 14, Z0 + 6.0, 1.0, 1.2, 'pointed', 0.25)
K.band('trim', [(-10.5, PF), (10.5, PF), (10.5, FY), (-10.5, FY)], Z0 + 7.6, Z0 + 8.0, 0.3)
K.parapet([(-10.5, PF - 0.1), (10.5, PF - 0.1)], Z0 + 8.0, h=1.0, spacing=0.9, role='trim')
# the front wall: its windows between string courses, a band of blind arches, the gable with its mosaic
FRONT = [(-10.5, FY), (10.5, FY), (10.5, FY + 1.5), (-10.5, FY + 1.5)]
K.box('stripe', -10.5, FY, 10.5, FY + 1.5, Z0 - 0.3, Z0 + 20.0)
K.string_course('trim', FRONT, Z0 + 8.6)
K.string_course('trim', FRONT, Z0 + 19.7)
K.gothic_window(0.0, FY, Z0 + 10.5, 3.0, 6.5, 0.0, -1.0, lights=3, frame='trim', glass='glass')
for xa in (-6.2, 6.2):
    K.gothic_window(xa, FY, Z0 + 11.5, 1.6, 4.4, 0.0, -1.0, lights=2, frame='trim', glass='glass')
K.row('recess', -10.3, FY, 10.3, FY, 12, Z0 + 17.4, 1.1, 1.4, 'pointed', 0.25)
ZG, RISE_G = Z0 + 20.0, 7.0                 # the gable: its foot and its rise
K.relief('stripe', 0.0, FY, 0.0, -1.0, -1.5, 0.0, [(-10.5, ZG - 0.2), (10.5, ZG - 0.2), (0.0, ZG + RISE_G)])
K.relief('gold', 0.0, FY, 0.0, -1.0, -0.2, 0.35, [(-9.6, ZG + 0.4), (9.6, ZG + 0.4), (0.0, ZG + RISE_G - 0.5)])
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.3, 0.75, [(-10.9, ZG - 0.2), (10.9, ZG - 0.2), (10.9, ZG + 0.4), (-10.9, ZG + 0.4)])
for sg in (-1, 1):
    K.relief('trim', 0.0, FY, 0.0, -1.0, -0.3, 0.75, [(sg * 10.9, ZG + 0.4), (0.0, ZG + RISE_G - 0.5), (0.0, ZG + RISE_G + 0.3), (sg * 10.9, ZG + 1.2)])
K.relief('mosaicBlue', 0.0, FY, 0.0, -1.0, 0.2, 0.45, [(1.2 * math.sin(2 * math.pi * j / 20), ZG + 2.7 + 1.8 * math.cos(2 * math.pi * j / 20))
                                                       for j in range(20)])
K.relief('trim', 0.0, FY, 0.0, -1.0, 0.2, 0.5, [(0.45 * math.sin(2 * math.pi * j / 12), ZG + 4.9 + 0.45 * math.cos(2 * math.pi * j / 12)) for j in range(12)])
for xa in (-3.8, 3.8):
    K.relief('mosaicBlue', xa, FY, 0.0, -1.0, 0.2, 0.45, [(0.55 * math.sin(2 * math.pi * j / 14), ZG + 1.9 + 1.0 * math.cos(2 * math.pi * j / 14))
                                                          for j in range(14)])
for xa in (-10.6, 10.6):
    K.pinnacle(xa, FY - 0.2, Z0 + 20.0, 6.5, 1.4, shaft='stripe', top='trim')
K.spire(0.0, FY - 0.3, ZG + RISE_G + 0.2, 0.35, 0.9, M['afTrim'], sides=8, finial='cross', finial_mat=M['afGilt'], name='apexCross')
# the nave behind, its roof and cornice, its arched windows
NAVE = [(-10.0, FY + 1.5), (10.0, FY + 1.5), (10.0, 4.0), (-10.0, 4.0)]
K.box('nave', -10.0, FY + 1.5, 10.0, 4.0, Z0 - 0.3, Z0 + 17.0)
K.cornice('trim', NAVE, Z0 + 17.0, out=0.6, h=0.9)
K.prism_y('roof', FY + 1.5, 4.4, [(-10.7, Z0 + 16.9), (10.7, Z0 + 16.9), (0.0, Z0 + 22.4)])
for ya in (FY + 4.5, FY + 9.0, FY + 13.5):
    for xa, nx in ((-10.0, -1.0), (10.0, 1.0)):
        K.window(xa, ya, Z0 + 11.5, 1.4, 3.2, nx, 0.0, 'round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
# the bell tower: its storeys between string courses, paired arched windows above, and its crown: the drum
# ringed with arches of majolica, the four round turrets, the domes of green and yellow tiles
TX, TY = -17.5, -20.5
ZT = Z0 + 30.0
TOWER = [(TX - 3.5, TY - 3.5), (TX + 3.5, TY - 3.5), (TX + 3.5, TY + 3.5), (TX - 3.5, TY + 3.5)]
K.box('tower', TX - 3.5, TY - 3.5, TX + 3.5, TY + 3.5, Z0 - 0.3, ZT)
K.band('trim', TOWER, Z0 - 0.3, Z0 + 1.2, 0.3)
for zz in (Z0 + 8.0, Z0 + 15.0, Z0 + 22.0):
    K.string_course('trim', TOWER, zz)
K.cornice('trim', TOWER, ZT, out=0.6, h=0.9)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    fx, fy = TX + 3.5 * nx, TY + 3.5 * ny
    for zz in (Z0 + 16.3, Z0 + 23.3):
        K.opening('trim', fx, fy, zz - 0.35, 3.0, 3.4, nx, ny, 'round', 0.3)
        for u in (-0.72, 0.72):
            K.window(fx - ny * u, fy + nx * u, zz, 0.85, 2.3, nx, ny, 'round', frame='trim', glass='dark', sill=False, bars=False, depth=0.36)
    K.window(fx, fy, Z0 + 9.5, 0.6, 1.8, nx, ny, 'round', frame='trim', glass='dark', sill=True, bars=False, depth=0.3)
cylinder('towerDrum', M['afTower'], 2.9 * S, 6.0 * S, PL.p(TX, TY, ZT).to_tuple(), segs=40)
for j in range(12):
    a = 2 * math.pi * (j + 0.5) / 12
    K.opening('majolica', TX + 2.9 * math.cos(a), TY + 2.9 * math.sin(a), ZT + 0.8, 1.25, 3.6, math.cos(a), math.sin(a), 'round', 0.26)
    K.opening('dark', TX + 2.9 * math.cos(a), TY + 2.9 * math.sin(a), ZT + 1.3, 0.6, 2.4, math.cos(a), math.sin(a), 'round', 0.32)
lathe('towerDrumCornice', M['afTrim'], [(3.15 * S, 0.0), (3.15 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(TX, TY, ZT + 5.6), segs=40)
lathe('towerDomeBand', M['afMajolica'], [(3.0 * S, 0.0), (3.0 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(TX, TY, ZT + 6.0), segs=40)
K.dome(TX, TY, ZT + 6.5, 3.0, 3.8, M['afMajolica'], name='towerDome')
K.spire(TX, TY, ZT + 10.1, 0.2, 0.9, M['afTrim'], sides=8, finial='cross', finial_mat=M['afGilt'], name='towerCross')
for j, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    px, py = TX + 3.1 * sx, TY + 3.1 * sy
    cylinder(f'turret{j}', M['afTower'], 1.05 * S, 4.4 * S, PL.p(px, py, ZT).to_tuple(), segs=20)
    K.opening('dark', px + 1.05 * sx * 0.707, py + 1.05 * sy * 0.707, ZT + 1.3, 0.55, 1.8, sx * 0.707, sy * 0.707, 'round', 0.2)
    K.dome(px, py, ZT + 4.4, 1.05, 1.5, M['afMajolica'], name=f'turretDome{j}')
# the fountain of Sant'Andrea in the square
lathe('fountainBasin', M['afMarble'], [(0.0, 0.0), (2.3 * S, 0.0), (2.3 * S, 0.8 * S), (1.95 * S, 0.8 * S), (1.95 * S, 0.45 * S), (0.0, 0.45 * S)],
      PL.p(0.0, -39.0, ZP), segs=32)
cylinder('fountainWater', M['afPool'], 1.95 * S, 0.3 * S, PL.p(0.0, -39.0, ZP + 0.4).to_tuple(), segs=32)
cylinder('fountainShaft', M['afMarble'], 0.35 * S, 2.6 * S, PL.p(0.0, -39.0, ZP).to_tuple(), segs=12)
K.blob('marble', 0.0, -39.0, ZP + 3.3, 0.55, 1.7)


# ------------------------------------------------------------------ the houses stacked up the terraces
def inside_all(pts, margin):
    return all(outside(x, y) < -margin for x, y in pts)


def frame(cx, k, setback):
    """The front's middle on terrace k's wall at x, the wall's heading and its outward normal."""
    a = math.atan2(riser(k, cx + 0.5) - riser(k, cx - 0.5), 1.0)
    return riser(k, cx) + setback, a, math.cos(a), math.sin(a)


def stretches(k):
    """The spans of terrace k the houses fill: the town's width, less the cathedral and its tower."""
    xt = 58.0 - 4.0 * k
    if k <= 1:
        return [(-xt, -22.0), (NOTCH, xt)]
    return [(-xt, -NOTCH), (NOTCH, xt)] if k <= 3 else [(-xt, xt)]


def spans(x0, x1):
    """Houses' widths and the gaps after them, packed along x0 to x1."""
    out, x = [], x0 + rng.uniform(0.0, 0.8)
    while x1 - x > 4.5:
        w = rng.uniform(6.5, 10.0)
        if x1 - x - w < 5.0:
            w = min(x1 - x, 11.5)
        gap = rng.uniform(1.6, 2.4) if rng.random() < 0.12 else rng.uniform(0.15, 0.6)
        out.append((x, w))
        x += w + gap
    return out


HOUSES = 0
BUILT = {k: [] for k in range(NT)}                                                          # each terrace's houses, as x spans
for k in range(NT - 1):
    last = None
    for x, w in [sp for x0, x1 in stretches(k) for sp in spans(x0, x1)]:
        cx = x + w / 2
        flush = rng.random() < 0.8
        sb = -0.15 if flush else 0.3 + rng.uniform(0.8, 2.0)
        fy, a, tx, ty = frame(cx, k, sb)
        nx, ny = ty, -tx
        d = rng.uniform(5.5, 7.0) if flush else min(rng.uniform(5.0, 6.5), 8.0 - sb - 0.6)
        zb = tz(k - 1) if flush else tz(k) - 0.3
        top = tz(k) + (rng.uniform(2.8, 8.0) if flush else rng.uniform(4.5, 8.5))
        ccx, ccy = cx - nx * d / 2, fy - ny * d / 2
        box = [(ccx + tx * u - ty * v, ccy + ty * u + tx * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
        if not inside_all(box, 1.0):
            continue
        wall = rng.choice([c for c in WALLS if c != last])
        last = wall
        HOUSES += 1
        BUILT[k].append((x - 0.3, x + w + 0.3))
        K.turned_box(wall, ccx, ccy, w, d, zb - 0.5, top, a)
        roof = rng.random()
        if roof < 0.3:                                                                     # a barrel vault along it
            r = d / 2 - 0.35
            K.band(wall, box, top - 0.3, top + 0.3, 0.12)
            K.relief('vault', ccx, ccy, tx, ty, -w / 2 + 0.3, w / 2 - 0.3,
                     [(r * math.cos(math.pi * j / 12), top - 0.1 + min(r, 2.4) * 0.75 * math.sin(math.pi * j / 12)) for j in range(13)])
        elif roof < 0.42:                                                                  # a little cupola
            K.band(wall, box, top - 0.3, top + 0.6, 0.12)
            K.dome(ccx, ccy, top - 0.1, min(w, d) / 2 - 1.0, (min(w, d) / 2 - 1.0) * 0.85, M['afVault'], name=f'cupola{HOUSES}')
        else:                                                                              # a flat roof behind its parapet
            K.band(wall, box, top - 0.3, top + 0.85, 0.15)
            K.band('trim', box, top + 0.85, top + 1.0, 0.2)
            if rng.random() < 0.35:
                hx, hy = ccx + tx * rng.uniform(-w / 4, w / 4) + ty * 0.8, ccy + ty * rng.uniform(-w / 4, w / 4) - tx * 0.8
                K.turned_box(wall, hx, hy, 2.4, 2.2, top, top + 2.5, a)
                K.turned_box('trim', hx, hy, 2.7, 2.5, top + 2.5, top + 2.7, a)
        n = max(1, int(w / 2.6))
        shutters = rng.random() < 0.55
        balcony = rng.random() < 0.35
        floors = [zb + 1.0 + 3.0 * f for f in range(12) if zb + 1.0 + 3.0 * f + 1.6 < top - 0.7]
        loggia = rng.random() < 0.18 and len(floors) >= 2
        for f, zf in enumerate(floors):
            for j in range(n):
                u = -w / 2 + w * (j + 0.5) / n
                px, py = cx + tx * u, fy + ty * u
                if f == 0 and j == n // 2:
                    K.opening('trim', px, py, zf - 1.0, 1.6, 2.65, nx, ny, 'round' if k == 0 else 'rect', 0.26)
                    K.opening('door', px, py, zf - 1.0, 1.2, 2.4, nx, ny, 'round' if k == 0 else 'rect', 0.32)
                    continue
                if loggia and f == len(floors) - 1:
                    K.opening('trim', px, py, zf - 0.45, 2.0, 2.6, nx, ny, 'round', 0.3)
                    K.opening('dark', px, py, zf - 0.3, 1.6, 2.25, nx, ny, 'round', 0.36)
                    continue
                K.window(px, py, zf, 1.0, 1.5, nx, ny, frame='trim', glass='glass', sill=True, bars=False, depth=0.25)
                if shutters:
                    for sg in (-1, 1):
                        K.opening('shutter', px + tx * sg * 0.85, py + ty * sg * 0.85, zf - 0.05, 0.55, 1.6, nx, ny, 'rect', 0.22)
                if balcony and f == len(floors) - 1 and f > 0:
                    K.balcony(px, py, zf - 0.15, 1.9, nx, ny, depth=0.8, slab='trim', rail='iron')

# ------------------------------------------------------------------ gardens in the gaps, lemon groves under their pergolas, the top
for k in range(NT - 1):                                                                    # shrubs and little trees where no house stands
    for i in range(70):
        x = -60.0 + 1.75 * i + rng.uniform(-0.4, 0.4)
        if abs(x) > 60.0 - 4.0 * k or any(x0 < x < x1 for x0, x1 in BUILT[k]) or (k <= 3 and abs(x) < 10.8) or (k <= 1 and -21.6 < x < -13.4):
            continue
        y = riser(k, x) + 0.3 + rng.uniform(0.9, 2.2)
        if outside(x, y) > -1.5:
            continue
        r = rng.uniform(1.1, 1.7)
        K.blob('garden' if i % 3 else 'lemonLeaf', x, y, tz(k) + 0.7 * r, r, 0.8)
        if i % 4 == 0:
            yy = y + rng.uniform(2.0, 3.5)
            tube(f'gardenTree{k}x{i}', M['afTrunk'], [PL.p(x, yy, tz(k) - 0.2), PL.p(x + 0.2, yy, tz(k) + 3.0)], 0.15 * S)
            K.blob('garden', x + 0.2, yy, tz(k) + 3.6, 1.8, 0.8)
for k in range(1, NT - 1):
    for i in range(48):
        x = -76.0 + 3.2 * i
        if abs(x) < 58.0 - 4.0 * k + 2.0:
            continue
        y0, y1 = riser(k, x) + 1.2, riser(k + 1, x) - 0.6
        rows = [y0 + 2.6 * j for j in range(4) if y0 + 2.6 * j < y1]
        if not inside_all([(x - 1.8, y0), (x + 1.8, y0), (x - 1.8, rows[-1]), (x + 1.8, rows[-1])], 1.5):
            continue
        a = math.atan2(riser(k, x + 0.5) - riser(k, x - 0.5), 1.0)
        for y in rows:
            K.box('pole', x - 0.09, y - 0.09, x + 0.09, y + 0.09, tz(k), tz(k) + 2.4)
            K.turned_box('pole', x + 1.6, y + 1.6 * math.tan(a), 3.3, 0.12, tz(k) + 2.25, tz(k) + 2.4, a)
            K.blob('lemonLeaf', x + 1.6 + rng.uniform(-0.3, 0.3), y + 1.3, tz(k) + 2.75, rng.uniform(1.5, 1.8), 0.4)
            for lx, ly in ((0.6, 0.5), (1.9, 1.8), (2.8, 0.9)):
                K.blob('lemon', x + lx + rng.uniform(-0.3, 0.3), y + ly + rng.uniform(-0.3, 0.3), tz(k) + 3.05 + rng.uniform(-0.1, 0.15), 0.3)
            K.blob('lemon', x + rng.uniform(0.4, 2.8), y - 0.15, tz(k) + 2.25, 0.28)
# the top: maquis, stone pines and a few cypresses
for i in range(90):
    for j in range(5):
        x = -76.0 + 1.7 * i + rng.uniform(-0.6, 0.6)
        y0 = riser(NT - 1, x) + 1.5
        y = y0 + (yback(x) - y0 - 1.2) * (j + rng.random()) / 5
        if outside(x, y) > -1.5:
            continue
        zt = tz(NT - 1) + 4.0 * smooth((y - y0 + 1.2) / 0.7 / (yback(x) - y0 + 1.2)) + 1.5 * vnoise(x / 9.0, y / 9.0)
        K.blob('macchia', x, y, zt + 0.4, rng.uniform(0.9, 1.6), 0.7)
PINES = [(-47.0, 38.5), (-31.0, 42.5), (-24.0, 40.0), (-3.0, 43.0), (17.0, 39.5), (35.0, 43.5), (51.0, 39.5)]
for k, (x, y) in enumerate(PINES):
    if outside(x, y) > -3.0:
        continue
    zt = tz(NT - 1) + 3.0 + 1.5 * vnoise(x / 9.0, y / 9.0)
    h = rng.uniform(9.0, 12.0)
    tube(f'pineTrunk{k}', M['afTrunk'], [PL.p(x, y, zt - 0.5), PL.p(x + 0.4, y, zt + 0.6 * h), PL.p(x + 0.9, y + 0.3, zt + h)], 0.28 * S)
    for j in range(7):
        aa = 2 * math.pi * j / 7
        K.blob('pine', x + 0.9 + 2.3 * math.cos(aa), y + 0.3 + 2.3 * math.sin(aa), zt + h + 0.3, 2.0, 0.45)
    K.blob('pine', x + 0.9, y + 0.3, zt + h + 0.8, 2.4, 0.5)
for k, (x, y) in enumerate(((-38.0, 34.0), (-36.0, 35.5), (30.0, 33.5), (14.0, 35.0))):
    lathe(f'cypress{k}', M['afPine'], [(0.0, 0.0), (0.9 * S, 1.5 * S), (1.0 * S, 4.0 * S), (0.6 * S, 8.0 * S), (0.0, 10.0 * S)],
          PL.p(x, y, tz(NT - 1) + 1.5), segs=12, smooth=True)

# ------------------------------------------------------------------ the beach: its umbrellas and sunbeds; the pier and the boats
UMB = {name: bmesh.new() for name in UMBRELLAS}
POLES = bmesh.new()
for row, colour in enumerate(('afUmbBlue', 'afUmbTeal', 'afUmbYellow', 'afUmbWhite')):
    for i in range(26):
        x = -40.0 + 3.3 * i + (1.6 if row % 2 else 0.0)
        y = shore(x) + 3.5 + 2.9 * row
        if y > yf(x) - 9.5 or outside(x, y) > -2.0 or abs(x) < 3.5:
            continue
        z = ground(x, y)
        bmesh.ops.create_cone(POLES, cap_ends=True, segments=6, radius1=0.05 * S, radius2=0.05 * S, depth=2.4 * S,
                              matrix=Matrix.Translation(PL.p(x, y, z + 1.2)))
        bmesh.ops.create_cone(UMB[colour if (i + row) % 5 else 'afUmbWhite'], cap_ends=True, segments=10, radius1=1.2 * S, radius2=0.06 * S,
                              depth=0.5 * S, matrix=Matrix.Translation(PL.p(x, y, z + 2.35)))
        for sg in (-1, 1):
            K.box('sunbed', x + sg * 0.95 - 0.33, y - 0.95, x + sg * 0.95 + 0.33, y + 0.95, z, z + 0.35)
for name, bm in UMB.items():
    finish(f'umbrellas{name}', bm, M[name])
finish('umbrellaPoles', POLES, M['afTrim'])


def hull(name, x, y, a, length, beam, depth, z, paint, band):
    """A boat's hull: its transom stern, its full middle and its sharp bow sheering up, the deck between its
    gunwales, a band of colour along each gunwale."""
    c, s_ = math.cos(a), math.sin(a)

    def at(u, v, w):
        return PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z + w)
    rings, sides = [], ([], [])
    for i in range(15):
        t = i / 14
        b = max(0.03, 0.5 * beam * (0.8 + 0.2 * smooth(t / 0.4)) * math.sqrt(max(0.0, 1.0 - (max(0.0, t - 0.5) / 0.5) ** 2)))
        sh = depth * (1.0 + 0.35 * t ** 3)
        kz = -0.4 * depth * (1.0 - 0.6 * t)
        u = length * (t - 0.5)
        rings.append([at(u, v, w) for v, w in ((-b, sh), (-0.96 * b, 0.45 * sh), (-0.6 * b, 0.25 * kz), (0.0, kz),
                                                (0.6 * b, 0.25 * kz), (0.96 * b, 0.45 * sh), (b, sh))])
        sides[0].append(at(u, -b, sh))
        sides[1].append(at(u, b, sh))
    loft(name, paint, rings, cap=True, smooth=True)
    for sg, pts in enumerate(sides):
        tube(f'{name}Band{sg}', band, pts, 0.09 * S)


BOATS = [(-31.0, shore(-31.0) + 2.0, -1.45, 6.5, 2.2, 0.8, 'afHullBlue', 'afTrim'), (-27.0, shore(-27.0) + 2.6, -1.62, 6.0, 2.1, 0.8, 'afHullWhite', 'afBand'),
         (-23.0, shore(-23.0) + 2.1, -1.5, 6.5, 2.2, 0.8, 'afHullGreen', 'afTrim')]
for k, (x, y, a, ln, bm_, dp, paint, band) in enumerate(BOATS):
    hull(f'beachBoat{k}', x, y, a, ln, bm_, dp, ground(x, y) + 0.25, M[paint], M[band])
# the pier and its light, the boats moored by it and out in the bay
PIER = [(29.0, -57.0), (34.0, -56.0), (37.5, -74.0), (32.5, -75.0)]
K.solid('pierStone', PIER, -3.6, 1.7)
K.band('trim', PIER, 1.5, 1.95, 0.15)
for t in (0.2, 0.45, 0.7, 0.92):
    for (ax, ay), (bx, by) in (((29.0, -57.0), (32.5, -75.0)), ((34.0, -56.0), (37.5, -74.0))):
        K.box('dark', ax + (bx - ax) * t - 0.2, ay + (by - ay) * t - 0.2, ax + (bx - ax) * t + 0.2, ay + (by - ay) * t + 0.2, 1.7, 2.3)
cylinder('pierLight', M['afTrim'], 0.7 * S, 4.5 * S, PL.p(35.0, -73.0, 1.7).to_tuple(), segs=16)
cylinder('pierLamp', M['afHullGreen'], 0.5 * S, 1.0 * S, PL.p(35.0, -73.0, 6.2).to_tuple(), segs=16)
MOORED = [(26.0, -63.0, 1.4, 6.5, 2.2, 0.8, 'afHullWhite', 'afBand'), (26.5, -67.5, 1.4, 7.0, 2.4, 0.85, 'afHullBlue', 'afTrim'),
          (27.5, -72.0, 1.45, 6.0, 2.1, 0.8, 'afHullWhite', 'afBandGreen'), (41.5, -64.0, 1.65, 9.5, 3.0, 1.0, 'afHullWhite', 'afBand'),
          (-14.0, -72.0, 0.3, 11.0, 3.4, 1.1, 'afHullWhite', 'afBand'), (2.0, -78.0, -0.4, 6.5, 2.2, 0.8, 'afHullGreen', 'afTrim'),
          (-34.0, -66.0, 2.6, 6.0, 2.1, 0.8, 'afHullWhite', 'afBandGreen')]
for k, (x, y, a, ln, bm_, dp, paint, band) in enumerate(MOORED):
    hull(f'boat{k}', x, y, a, ln, bm_, dp, -0.3, M[paint], M[band])
    if ln > 9.0:
        c, s_ = math.cos(a), math.sin(a)
        K.turned_box('carWhite', x - c * 0.8, y - s_ * 0.8, 0.35 * ln, 0.55 * bm_, dp - 0.1, dp + 1.5, a)
        K.turned_box('glass', x - c * 0.8, y - s_ * 0.8, 0.35 * ln + 0.1, 0.55 * bm_ + 0.1, dp + 0.7, dp + 1.2, a)
    else:
        c, s_ = math.cos(a), math.sin(a)
        K.turned_box('dark', x - c * 0.5 * ln, y - s_ * 0.5 * ln, 0.5, 0.45, dp - 0.4, dp + 0.4, a)

# ------------------------------------------------------------------ people on the beach, the square, the stair and the pier
SPOTS = []
for i in range(14):
    x = -34.0 + 5.0 * i + rng.uniform(-1.0, 1.0)
    y = shore(x) + rng.uniform(0.8, 9.0)
    if y < yf(x) - 9.0 and outside(x, y) < -3.0:
        SPOTS.append((x, y, ground(x, y)))
SPOTS += [(x, y, ZP) for x, y in ((-5.0, -40.5), (3.5, -41.0), (6.0, -38.0), (-12.0, -37.5), (14.0, -39.5), (-3.0, -36.5))]
SPOTS += [(x, -35.0 + RUN * i + 0.3, ZP + RISE * (i + 1)) for x, i in ((-3.0, 3), (2.5, 7), (-1.0, 11), (4.0, 14))]
SPOTS += [(x, y, 1.7) for x, y in ((32.5, -62.0), (33.8, -68.0))]
SPOTS += [(x, y, Z0 + 8.0) for x, y in ((-6.0, PF + 1.6), (5.0, PF + 2.0))]
K.people(SPOTS, PL.people_scale(1.3), seed=1131)

K.build({'sea': M['afSea'], 'bus': M['afBus'], 'glass': M['afGlass'], 'carWhite': M['afCarWhite'], 'carGrey': M['afCarGrey'], 'dark': M['afDark'],
         'marble': M['afMarble'], 'trim': M['afTrim'], 'stripe': M['afStripe'], 'recess': M['afRecess'], 'door': M['afDoor'],
         'gold': M['afGold'], 'mosaicBlue': M['afMosaicBlue'], 'nave': M['afNave'], 'roof': M['afRoof'], 'tower': M['afTower'],
         'majolica': M['afMajolica'], 'vault': M['afVault'], 'shutter': M['afShutter'], 'iron': M['afIron'], 'pole': M['afPole'],
         'lemonLeaf': M['afLemonLeaf'], 'lemon': M['afLemon'], 'macchia': M['afMacchia'], 'garden': M['afGardenLeaf'], 'pine': M['afPine'],
         'sunbed': M['afSunbed'],
         'pierStone': M['afPierStone'], **{name: M[name] for name in WALLS}})

R_TURN = Matrix.Rotation(math.radians(-30.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('amalfi-coast')
