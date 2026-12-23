# The Alhambra in the high-quality look (hq.py, parts.py), seen from the north as from the Albaicín, laid out in metres:
# the red fortress-palace filling the top of its hill, its walls of warm red-ochre rammed earth, crenellated, with
# their square towers; the Alcazaba at the western point with the Torre de la Vela and its bell, the keep, the Torre
# Quebrada and the barracks' ruins on its parade ground; the Comares Tower over the Nasrid palaces, the Court of the
# Myrtles with its long pool between hedges and porticoes, the Court of the Lions in its arcade with its pavilions and
# fountain, the halls round them under tiled roofs and lanterns; the Palace of Charles V, square round its circular court
# of two storeys of columns; the Partal's tower, portico and pool; the church of Santa María and the houses of the Calle
# Real; terraced gardens with hedges and cypresses. Behind, on its higher hill, the Generalife: its long water-garden
# court with the channel, the jets and the flower beds, its pavilions, the gallery, the mirador, the parterres in front
# and the cypress walk down towards the walls. The Alhambra woods in groves on the slopes below the walls, with dry
# scrub and bushes between.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P alhambra.py -- alhambra-1024.png 1024 alhambra.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.0096, origin=(66.0, 20.0))
S = PL.S
rng = random.Random(1238)
ZP = 30.0                                    # the hilltop inside the walls
ZG = 38.0                                    # the Generalife's hilltop, higher, behind
# The line of the walls round the hilltop (x metres to the west, y to the south), from the Alcazaba's point.
OUTLINE = [(200.0, 0.0), (185.0, -28.0), (150.0, -44.0), (105.0, -54.0), (60.0, -58.0), (15.0, -53.0), (-30.0, -52.0), (-52.0, -44.0),
           (-64.0, -18.0), (-62.0, 14.0), (-50.0, 40.0), (-20.0, 54.0), (20.0, 58.0), (75.0, 56.0), (125.0, 46.0), (168.0, 30.0)]
EDGES = list(zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]))
GX, GY = 15.0, 98.0                          # the middle of the Generalife's court
GEN = (GX - 3.0, GY - 6.0)                   # the middle of its hilltop
AVE_X = GX - 34.0                            # the cypress walk down from it towards the walls
CV = (110.0, 16.0)                           # the Palace of Charles V's middle
# Gardens with hedges and beds: x0, y0, x1, y1; the first six, inside the walls, get parterres.
GARDENS = [(-50.0, -20.0, -4.0, 12.0), (-48.0, -42.0, -30.0, -24.0), (-10.0, -45.0, 2.0, -22.0), (14.0, -52.0, 44.0, -47.5), (36.0, -6.0, 50.0, 6.0),
           (80.0, -22.0, 96.0, -13.0), (GX - 24.0, GY - 26.5, GX + 18.0, GY - 13.5), (GX - 22.0, GY - 5.4, GX + 22.0, GY + 5.4)]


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


def outside(px, py):
    """How far (metres) a point lies outside the walls' line; below 0 inside it."""
    inside = False
    best = 1e9
    for (ax, ay), (bx, by) in EDGES:
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            inside = not inside
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return -best if inside else best



def gen_r(x, y):
    """How far (metres, a little squeezed east to west) a point lies from the Generalife's hilltop's middle."""
    return math.hypot((x - GEN[0]) / 1.45, y - GEN[1])


def in_garden(x, y):
    """How deep inside one of the gardens a point lies, 0 to 1."""
    return max(smooth(min(x - g[0], g[2] - x, y - g[1], g[3] - y) / 0.6) for g in GARDENS)


# ------------------------------------------------------------------ the ground: the hill and the Generalife's hill behind
def site(x, y):
    """The ground at (x, y): (height, how far outside the walls). The hilltop is level inside the walls and falls away
    outside them, the Generalife's higher hill rising behind; everything above a metre rounds down to the base's edge."""
    d = outside(x, y)
    rough = vnoise(x / 11.0, y / 11.0) - 0.5
    if d <= 0.0:
        z = ZP + 0.3 * rough
    else:
        g = gen_r(x, y)
        z = max(ZP * (1.0 - smooth(d / 80.0)) + 2.5 * rough * smooth(d / 8.0),
                ZG * (1.0 - smooth((g - 24.0) / 48.0)) + 2.0 * rough * smooth((g - 26.0) / 8.0))
    if z > 1.0:
        z = 1.0 + (z - 1.0) * (0.12 + 0.88 * smooth((PL.reach - PL.r(x, y)) / min(45.0, 10.0 + 0.35 * z)))
    return z, d


def ground(x, y):
    return site(x, y)[0]


def wooded(x, y, z, d):
    """Whether the Alhambra woods grow at (x, y): in groves with gaps between, on the slopes just below the walls, not on
    the Generalife's hilltop or across the cypress walk."""
    if d < 5.0 or d > 46.0 or z < 2.0 or gen_r(x, y) < 31.0 or (abs(x - AVE_X) < 6.0 and y > 58.0):
        return False
    return vnoise(x / 24.0 + 3.0, y / 24.0) > 0.5


def paint(x, y):
    """The ground's attributes at (x, y), each 0 to 1, in the order of NAMES."""
    z, d = site(x, y)
    garden = in_garden(x, y)
    avenue = (1.0 - smooth((abs(x - AVE_X) - 1.6) / 0.6)) * smooth((y - 63.0) / 1.0) * smooth((GY - 10.0 - y) / 1.0)
    top = max(1.0 - smooth((d + 0.5) / 1.0), 1.0 - smooth((gen_r(x, y) - 24.0) / 2.0), avenue)
    wood = 1.0 if wooded(x, y, z, d) else 0.0
    scrub = smooth((d - 2.0) / 4.0) * (1.0 - wood) * (1.0 - top) * (0.35 + 0.65 * vnoise(x / 30.0 + 7.0, y / 30.0))
    return top * (1.0 - garden), garden, wood, scrub


NAMES = ('sand', 'garden', 'wood', 'scrub')


# ------------------------------------------------------------------ materials
def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    m.inputs[7].default_value = lin(colour)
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



def attribute(mat, name):
    at = mat.node_tree.nodes.new('ShaderNodeAttribute')
    at.attribute_name = name
    return at.outputs['Fac']


def times(mat, a, b):
    m = mat.node_tree.nodes.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    mat.node_tree.links.new(a, m.inputs[0])
    mat.node_tree.links.new(b, m.inputs[1])
    return m.outputs['Value']


def ground_mat():
    """The ground, painted by its attributes: the slopes' grass; the gravel of the hilltops ('sand'); the gardens' beds;
    the woods' shaded floor; the dry scrub between."""
    mat = material('alGround', '#78874a', 0.95, vary='#6d7d43', vary_scale=8, bump=0.35, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 6.0, 1.0, 3.0), 0.5, 0.64, 0.5), '#9a9461')
    sand = attribute(mat, 'sand')
    mix_in(mat, sand, '#c9ad80')
    mix_in(mat, times(mat, sand, ranged(mat, noise(mat, 3.0, 1.0, 3.0), 0.5, 0.65, 0.5)), '#b99c70')
    mix_in(mat, attribute(mat, 'garden'), '#5d7a37')
    mix_in(mat, attribute(mat, 'wood'), '#4b5a2e')
    scrub = attribute(mat, 'scrub')
    mix_in(mat, scrub, '#8d8b64')
    mix_in(mat, times(mat, scrub, ranged(mat, noise(mat, 25.0, 1.0, 4.0), 0.48, 0.62, 0.7)), '#76794f')
    return cavity(mat, 0.02, 0.6)


def tapial(name, colour, vary):
    """Rammed earth: warm red-ochre, patchy with weather, its formwork's courses faint and broken."""
    mat = material(name, colour, 0.9, vary=vary, vary_scale=40, bump=0.35, bump_scale=300)
    mix_in(mat, ranged(mat, noise(mat, 4.0, 1.0, 3.0), 0.5, 0.66, 0.5), '#c98f63')
    mix_in(mat, ranged(mat, noise(mat, 2.5, 0.14, 2.0), 0.55, 0.7, 0.3), '#a5643f')
    mix_in(mat, ranged(mat, noise(mat, 1.5, 1.0, 4.0), 0.58, 0.72, 0.35), '#9a5d3d')
    return cavity(mat, 0.015, 0.55)


def tiles(name, colour, vary):
    mat = material(name, colour, 0.75, vary=vary, vary_scale=60, bump=0.3, bump_scale=700)
    mix_in(mat, ranged(mat, noise(mat, 2.0, 1.0, 3.0), 0.52, 0.68, 0.45), '#8e5a3c')
    return cavity(mat, 0.01, 0.6)


M['alGround'] = ground_mat()
M['alCutSoil'] = material('alCutSoil', '#7f6a52', 0.95, vary='#735f49', vary_scale=6, bump=0.4, bump_scale=200)
M['alCutRock'] = material('alCutRock', '#a1968a', 0.9, vary='#948a7e', vary_scale=6, bump=0.5, bump_scale=120)
M['alTapial'] = tapial('alTapial', '#b76f47', '#a8623e')
M['alRuin'] = tapial('alRuin', '#c99a71', '#bb8c64')
M['alPalace'] = cavity(material('alPalace', '#d9bf96', 0.85, vary='#ccb089', vary_scale=40, bump=0.25, bump_scale=400), 0.015, 0.55)
M['alPlaster'] = cavity(material('alPlaster', '#efe5d2', 0.8, vary='#e5d9c3', vary_scale=40, bump=0.15, bump_scale=500), 0.015, 0.5)
M['alMarble'] = material('alMarble', '#f1ede3', 0.35, vary='#e6e0d3', vary_scale=30)
M['alTiles'] = tiles('alTiles', '#b06a43', '#a15f3c')
M['alCharles'] = cavity(ashlar('alCharles', '#d9c59d', '#a8977a', '#ccb78c', 1.6, 0.7, S), 0.015, 0.55)
M['alRustic'] = cavity(ashlar('alRustic', '#cbb68c', '#8c7c62', '#bea880', 2.2, 1.0, S, rough=0.9), 0.015, 0.5)
M['alPaving'] = material('alPaving', '#ddd2bc', 0.8, vary='#d1c5ad', vary_scale=40)
M['alWhite'] = cavity(material('alWhite', '#f3efe7', 0.85, vary='#e9e4da', vary_scale=40, bump=0.15, bump_scale=500), 0.015, 0.5)
M['alOchre'] = cavity(material('alOchre', '#e1c99c', 0.85, vary='#d6bd8f', vary_scale=40, bump=0.15, bump_scale=500), 0.015, 0.5)
M['alDark'] = material('alDark', '#2b2723', 0.5)
M['alPool'] = material('alPool', '#3a6d70', 0.05, vary='#447a7c', vary_scale=3, coat=0.7)
M['alSpray'] = material('alSpray', '#e8f5f7', 0.2)
M['alHedge'] = material('alHedge', '#3d6634', 0.85, vary='#355c2e', vary_scale=30, bump=0.6, bump_scale=300)
M['alCypress'] = material('alCypress', '#2e4a2a', 0.85, vary='#283f25', vary_scale=20, bump=0.6, bump_scale=200)
M['alBark'] = material('alBark', '#5e5040', 0.9, vary='#544737', vary_scale=60)
M['alFruit'] = material('alFruit', '#e58f2c', 0.5)
M['alFlowerY'] = material('alFlowerY', '#e9c64a', 0.7)
M['alFlowerW'] = material('alFlowerW', '#f2efe6', 0.7)
M['alFlowerV'] = material('alFlowerV', '#7c69ad', 0.7)
LEAVES = []
for k, (c, v) in enumerate((('#3d672e', '#37602a'), ('#4b7836', '#446f31'), ('#5a8540', '#517a3a'), ('#34592c', '#2e5127'))):
    LEAVES.append(material(f'alLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


def pick(z, nz, x, y):
    """The whole top is one material, painted by its attributes."""
    return 0


def side_cut(z, x, y):
    """The cut at the base's edge: soil over rock."""
    return 1 if z > ground(x / S + PL.ox, y / S + PL.oy) * S - 3.0 * S else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['alGround'], M['alCutSoil'], M['alCutRock']], pick,
                   rings=300, segs=900, side=side_cut, side_rows=6)
PAINT = [paint(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
for k, name in enumerate(NAMES):
    land.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', [row[k] for row in PAINT])
K = Kit(PL)


# ------------------------------------------------------------------ helpers for the buildings
def corners(cx, cy, w, d, a, grow=0.0):
    c, s_ = math.cos(a), math.sin(a)
    hw, hd = w / 2 + grow, d / 2 + grow
    return [(cx + c * u - s_ * v, cy + s_ * u + c * v) for u, v in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]


def tower(cx, cy, w, d, h, a, side, roof=False, pairs=1):
    """A tower of rammed earth w by d, rising h above the hilltop, turned by a; side (1 or -1) says which of its long
    faces looks out. Crenellated, or under a tiled pyramid; arched windows in pairs high on its outer face."""
    K.turned_box('tapial', cx, cy, w, d, ZP - 20.0, ZP + h, a)
    if roof:
        K.band('tapial', corners(cx, cy, w, d, a), ZP + h - 0.7, ZP + h, 0.4)
        K.polygon_roof('tiles', corners(cx, cy, w, d, a, 0.7), (cx, cy, ZP + h + 0.4 * min(w, d)), ZP + h - 0.05)
    else:
        K.merlons(corners(cx, cy, w, d, a, -0.45), ZP + h, closed=True, w=1.2, h=1.4, step=2.6, depth=0.8, role='tapial')
    nx, ny = -math.sin(a) * side, math.cos(a) * side
    fx, fy = cx + nx * d / 2, cy + ny * d / 2
    k = 0
    while k < pairs:
        u = (k - (pairs - 1) / 2) * 3.4
        for v in (-0.75, 0.75):
            K.window(fx + math.cos(a) * (u + v), fy + math.sin(a) * (u + v), ZP + h * 0.5, 1.1, 2.4, nx, ny, shape='round', frame='plaster',
                     glass='dark', sill=False, bars=False, depth=0.4)
        k += 1
    K.opening('dark', fx, fy, ZP - 4.0, 0.9, 1.4, nx, ny, 'rect', 0.4)


def hall(x0, y0, x1, y1, h, wall='palace', roof='tiles', lantern=False, z0=ZP):
    """A hall standing on ground at z0 under its hipped roof of tiles; with a lantern, a raised square of roof over its
    middle."""
    K.box(wall, x0, y0, x1, y1, z0 - 1.0, z0 + h)
    K.hip(roof, x0, y0, x1, y1, z0 + h - 0.05, min(x1 - x0, y1 - y0) * 0.3, over=0.5)
    if lantern:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        q = min(x1 - x0, y1 - y0) * 0.3
        K.box(wall, cx - q, cy - q, cx + q, cy + q, z0 + h, z0 + h + 4.0)
        for nx, ny in ((0.0, -1.0), (1.0, 0.0), (-1.0, 0.0)):
            K.opening('dark', cx + nx * q, cy + ny * q, z0 + h + 2.3, 0.9, 1.2, nx, ny, 'round', 0.3)
        K.polygon_roof(roof, corners(cx, cy, 2 * q, 2 * q, 0.0, 0.5), (cx, cy, z0 + h + 4.0 + 0.9 * q), z0 + h + 3.95)


def facing_windows(x0, y0, x1, y1, z, n, nx, ny, w=1.0, h=1.6, shape='round'):
    """n small dark openings spread along a wall."""
    k = 0
    while k < n:
        t = (k + 0.5) / n
        K.opening('dark', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, w, h, nx, ny, shape, 0.3)
        k += 1


def column(x, y, z0, z1, r=0.35, role='marble'):
    K.box(role, x - r, y - r, x + r, y + r, z0, z1)


def arcade(name, pts, z_spring, height, arch, thick=0.8, inward=False, centre=(0.0, 0.0), col=0.3, z0=ZP):
    """An arcade on columns along points (metres): its arched band and a column under each point."""
    arcade_path(name, M['alPlaster'], [PL.xy(x, y) for x, y in pts], thick * S, PL.p(0, 0, z_spring).z, height * S, arch * S,
                inward=inward, closed_center=PL.xy(*centre))
    for x, y in pts:
        column(x, y, z0 - 0.3, z_spring + 0.1, col)


# ------------------------------------------------------------------ the walls along the line, crenellated, and their towers
for k, ((ax, ay), (bx, by)) in enumerate(EDGES):
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    nx, ny = -(by - ay) / L, (bx - ax) / L                           # the side towards the hilltop
    if outside((ax + bx) / 2 + nx * 3.0, (ay + by) / 2 + ny * 3.0) > 0.0:
        nx, ny = -nx, -ny
    side = -1 if nx * -math.sin(a) + ny * math.cos(a) > 0.0 else 1   # which way the towers' faces look out
    K.turned_box('tapial', (ax + bx) / 2 + nx * 1.4, (ay + by) / 2 + ny * 1.4, L + 1.0, 2.8, ZP - 16.0, ZP + 9.5, a)
    K.merlons([(ax + nx * 0.45, ay + ny * 0.45), (bx + nx * 0.45, by + ny * 0.45)], ZP + 9.5, closed=False, w=1.2, h=1.4, step=2.6, depth=0.8,
              role='tapial')
    n_t = int(L / 38.0)
    j = 1
    while j <= n_t:
        t = j / (n_t + 1)
        tx, ty = ax + (bx - ax) * t - nx * 1.8, ay + (by - ay) * t - ny * 1.8
        if not (k == 4 and 28.0 < tx < 40.0) and not (k == 5 and -26.0 < tx < -10.0):
            tower(tx, ty, 8.5, 8.0, rng.uniform(13.5, 16.5), a, side)
        j += 1
    if 0 < k and k != 4:
        tower(ax - nx * 1.0, ay - ny * 1.0, 10.0, 10.0, rng.uniform(15.0, 19.0), a, side, pairs=2 if k in (6, 7, 8) else 1)

# ------------------------------------------------------------------ the Alcazaba: the Torre de la Vela, the keep, the Torre Quebrada, the barracks' ruins
K.box('tapial', 184.5, -7.5, 199.5, 5.5, ZP - 22.0, ZP + 27.0)
K.merlons(corners(192.0, -1.0, 15.0, 13.0, 0.0, -0.45), ZP + 27.0, closed=True, w=1.2, h=1.4, step=2.6, depth=0.8, role='tapial')
for z in (ZP - 6.0, ZP + 6.0, ZP + 13.0, ZP + 20.0):
    for x in (188.0, 192.0, 196.0):
        K.window(x, -7.5, z, 1.1, 1.8, 0.0, -1.0, frame='plaster', glass='dark', sill=False, bars=False, depth=0.4)
    for y in (-4.0, 2.0):
        K.window(199.5, y, z, 1.1, 1.8, 1.0, 0.0, frame='plaster', glass='dark', sill=False, bars=False, depth=0.4)
K.box('plaster', 192.5, -2.6, 198.5, -1.2, ZP + 27.0, ZP + 32.5)
K.opening('dark', 195.5, -2.6, ZP + 28.0, 2.6, 3.2, 0.0, -1.0, 'round', 0.4)
K.prism_x('tiles', 192.2, 198.8, [(-3.0, ZP + 32.4), (-0.8, ZP + 32.4), (-1.9, ZP + 33.6)])
BELL = [(r * S, z * S) for r, z in ((1.1, 0.0), (0.9, 0.6), (0.55, 1.6), (0.0, 1.8))]
lathe('velaBell', M['bronze'], BELL, PL.p(195.5, -3.0, ZP + 28.6), segs=16, smooth=True)
tower(164.0, 24.0, 10.0, 10.0, 26.0, 0.0, 1, pairs=1)
tower(163.0, -37.5, 9.0, 8.0, 21.0, math.atan2(-16.0, -35.0), 1, pairs=1)
# the Alcazaba's own wall across the hilltop, facing the Plaza de los Aljibes, and its towers
K.box('tapial', 149.6, -43.0, 152.4, 31.0, ZP - 4.0, ZP + 10.5)
K.merlons([(150.0, -43.0), (150.0, 31.0)], ZP + 10.5, closed=False, w=1.2, h=1.4, step=2.6, depth=0.8, role='tapial')
tower(150.0, -14.0, 8.0, 8.0, 17.0, math.pi / 2, 1)
tower(150.0, 12.0, 8.0, 8.0, 16.0, math.pi / 2, 1)
for i in range(4):
    for j in range(6):
        x, y = 158.0 + 7.0 * i, -24.0 + 7.0 * j
        if rng.random() < 0.85:
            K.box('ruin', x, y - 0.35, x + 7.0, y + 0.35, ZP - 0.5, ZP + rng.uniform(0.8, 2.6))
        if rng.random() < 0.85:
            K.box('ruin', x - 0.35, y, x + 0.35, y + 7.0, ZP - 0.5, ZP + rng.uniform(0.8, 2.6))

# ------------------------------------------------------------------ the Comares Tower and the Nasrid palaces
K.box('tapial', 54.0, -58.0, 70.0, -44.0, ZP - 24.0, ZP + 26.0)
K.merlons(corners(62.0, -51.0, 16.0, 14.0, 0.0, -0.45), ZP + 26.0, closed=True, w=1.2, h=1.4, step=2.6, depth=0.8, role='tapial')
for x in (57.0, 62.0, 67.0):
    for v in (-0.8, 0.8):
        K.window(x + v, -58.0, ZP + 13.0, 1.2, 3.2, 0.0, -1.0, shape='round', frame='plaster', glass='dark', sill=False, bars=False, depth=0.4)
    K.opening('dark', x, -58.0, ZP - 6.0, 1.0, 1.6, 0.0, -1.0, 'rect', 0.4)
for y in (-54.0, -48.0):
    for x, nx in ((54.0, -1.0), (70.0, 1.0)):
        K.window(x, y, ZP + 13.0, 1.2, 3.0, nx, 0.0, shape='round', frame='plaster', glass='dark', sill=False, bars=False, depth=0.4)
HALLS = [(50.0, -44.0, 74.0, -42.5, 11.0, False), (74.0, -52.0, 96.0, -38.0, 11.0, False), (74.0, -38.0, 96.0, -24.0, 9.0, False),
         (74.0, -24.0, 80.0, -6.0, 10.0, False), (44.0, -42.0, 50.0, -6.0, 10.0, False), (50.0, -8.0, 74.0, -2.0, 9.0, False),
         (44.0, -56.0, 54.0, -42.0, 7.0, True), (18.0, -46.0, 36.0, -34.0, 12.0, True), (18.0, -18.0, 36.0, -8.0, 11.0, True),
         (3.0, -34.0, 11.0, -18.0, 9.0, False), (3.0, -46.0, 18.0, -34.0, 8.0, False), (36.0, -46.0, 44.0, -34.0, 8.0, False),
         (3.0, -18.0, 18.0, -8.0, 8.0, False), (36.0, -18.0, 44.0, -8.0, 8.0, False), (24.0, -50.0, 30.0, -46.0, 10.0, False)]
for x0, y0, x1, y1, h, lantern in HALLS:
    hall(x0, y0, x1, y1, h, lantern=lantern)
facing_windows(74.0, -52.0, 96.0, -52.0, ZP + 5.0, 5, 0.0, -1.0)
facing_windows(24.0, -50.0, 30.0, -50.0, ZP + 4.0, 2, 0.0, -1.0)
# the Court of the Myrtles: the long pool between its hedges, the porticoes at its ends
K.box('marble', 50.0, -42.5, 74.0, -8.0, ZP - 0.5, ZP + 0.15)
K.box('marble', 58.0, -38.0, 66.0, -12.0, ZP - 0.5, ZP + 0.4)
K.box('pool', 58.6, -37.4, 65.4, -12.6, ZP - 0.5, ZP + 0.32)
for x in (55.6, 66.6):
    K.box('hedge', x, -37.0, x + 1.8, -13.0, ZP, ZP + 1.4)
arcade('myrtlesNorth', [(51.5 + 3.0 * k, -41.2) for k in range(8)], ZP + 4.4, 1.8, 1.3)
arcade('myrtlesSouth', [(51.5 + 3.0 * k, -9.3) for k in range(8)], ZP + 4.4, 1.8, 1.3)
K.prism_x('tiles', 50.0, 74.0, [(-42.6, ZP + 6.2), (-40.4, ZP + 6.2), (-42.6, ZP + 7.2)])
K.prism_x('tiles', 50.0, 74.0, [(-10.1, ZP + 6.2), (-7.9, ZP + 6.2), (-7.9, ZP + 7.2)])
facing_windows(50.0, -38.0, 50.0, -12.0, ZP + 5.5, 6, 1.0, 0.0)
facing_windows(74.0, -24.0, 74.0, -10.0, ZP + 5.5, 3, -1.0, 0.0)
# the Court of the Lions: its arcade, the pavilions at its ends, the fountain and its channels
RING = [(12.3, -32.7), (41.7, -32.7), (41.7, -19.3), (12.3, -19.3), (12.3, -32.7)]
LIONS = []
for (ax, ay), (bx, by) in zip(RING, RING[1:]):
    n = max(2, int(math.hypot(bx - ax, by - ay) / 2.45))
    LIONS += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
arcade('lionsArcade', LIONS + LIONS[:1], ZP + 3.4, 1.5, 0.95, inward=True, centre=(27.0, -26.0), col=0.28)
K.band('tiles', [(12.3, -32.7), (41.7, -32.7), (41.7, -19.3), (12.3, -19.3)], ZP + 4.9, ZP + 5.4, 1.6)
for x0, x1 in ((12.3, 16.3), (37.7, 41.7)):
    for x in (x0, x1):
        for y in (-28.8, -23.2):
            column(x, y, ZP - 0.3, ZP + 3.6, 0.3)
    K.box('plaster', x0 - 0.3, -29.1, x1 + 0.3, -22.9, ZP + 3.6, ZP + 5.4)
    K.polygon_roof('tiles', [(x0 - 0.6, -29.4), (x1 + 0.6, -29.4), (x1 + 0.6, -22.6), (x0 - 0.6, -22.6)], ((x0 + x1) / 2, -26.0, ZP + 8.6), ZP + 5.35)
K.box('pool', 12.3, -26.25, 41.7, -25.75, ZP - 0.3, ZP + 0.08)
K.box('pool', 26.75, -32.7, 27.25, -19.3, ZP - 0.3, ZP + 0.08)
lathe('lionsFountain', M['alMarble'], [(r * S, z * S) for r, z in ((1.6, 0.0), (1.2, 0.5), (0.4, 1.2), (1.4, 1.4), (1.3, 1.7), (0.2, 1.8), (0.15, 2.6),
                                                                    (0.0, 2.7))], PL.p(27.0, -26.0, ZP), segs=24, smooth=True)
for k in range(12):
    a = 2 * math.pi * k / 12
    K.blob('marble', 27.0 + 1.9 * math.cos(a), -26.0 + 1.9 * math.sin(a), ZP + 0.45, 0.45, 1.1)
# the Peinador de la Reina: its open loggia on a tower over the wall
K.turned_box('tapial', 34.0, -55.2, 7.0, 7.0, ZP - 18.0, ZP + 13.0, -0.11)
K.turned_box('plaster', 34.0, -55.2, 5.6, 5.6, ZP + 13.0, ZP + 16.8, -0.11)
K.opening('dark', 34.0 - 0.3, -58.0, ZP + 13.6, 3.0, 2.6, 0.0, -1.0, 'round', 0.4)
K.polygon_roof('tiles', corners(34.0, -55.2, 5.6, 5.6, -0.11, 0.7), (34.0, -55.2, ZP + 19.6), ZP + 16.75)
# the Partal: the Ladies' Tower, its portico and pool
K.box('tapial', -24.0, -56.5, -12.0, -48.5, ZP - 20.0, ZP + 13.0)
K.hip('tiles', -24.0, -56.5, -12.0, -48.5, ZP + 12.95, 3.6, over=0.6)
facing_windows(-24.0, -56.5, -12.0, -56.5, ZP + 7.0, 3, 0.0, -1.0)
arcade('partalPortico', [(-23.0 + 2.5 * k, -47.6) for k in range(5)], ZP + 3.8, 1.6, 1.0)
K.prism_x('tiles', -24.0, -12.0, [(-48.5, ZP + 6.4), (-46.8, ZP + 5.4), (-48.5, ZP + 5.4)])
K.box('marble', -24.6, -44.6, -11.4, -35.4, ZP - 0.5, ZP + 0.35)
K.box('pool', -24.0, -44.0, -12.0, -36.0, ZP - 0.5, ZP + 0.3)
K.box('white', -4.0, -51.0, 4.0, -46.0, ZP - 1.0, ZP + 6.0)
K.hip('tiles', -4.0, -51.0, 4.0, -46.0, ZP + 5.95, 1.6, over=0.4)

# ------------------------------------------------------------------ the Palace of Charles V: square, round its circular court of columns
HALF, RIN, RCOL = 27.0, 15.0, 12.0
N = 64
OUTER, INNER, MID = [], [], []
for k in range(N):
    a = 2 * math.pi * (k + 0.5) / N
    c, s_ = math.cos(a), math.sin(a)
    q = HALF / max(abs(c), abs(s_))
    OUTER.append((CV[0] + q * c, CV[1] + q * s_))
    INNER.append((CV[0] + RIN * c, CV[1] + RIN * s_))
    MID.append((CV[0] + (q + RCOL) / 2 * c, CV[1] + (q + RCOL) / 2 * s_))
bm = K.bm('charles')
ob_ = [bm.verts.new(PL.p(x, y, ZP - 1.0)) for x, y in OUTER]
ot = [bm.verts.new(PL.p(x, y, ZP + 17.0)) for x, y in OUTER]
ib = [bm.verts.new(PL.p(x, y, ZP - 1.0)) for x, y in INNER]
it = [bm.verts.new(PL.p(x, y, ZP + 17.0)) for x, y in INNER]
for k in range(N):
    j = (k + 1) % N
    bm.faces.new((ob_[k], ob_[j], ot[j], ot[k]))
    bm.faces.new((ib[j], ib[k], it[k], it[j]))
    bm.faces.new((ot[k], ot[j], it[j], it[k]))
    bm.faces.new((ib[k], ib[j], ob_[j], ob_[k]))
bm = K.bm('tiles')
eave = [bm.verts.new(PL.p(CV[0] + (x - CV[0]) * (HALF + 0.6) / HALF, CV[1] + (y - CV[1]) * (HALF + 0.6) / HALF, ZP + 17.0)) for x, y in OUTER]
ridge = [bm.verts.new(PL.p(x, y, ZP + 20.0)) for x, y in MID]
inner = [bm.verts.new(PL.p(CV[0] + RCOL * math.cos(2 * math.pi * (k + 0.5) / N), CV[1] + RCOL * math.sin(2 * math.pi * (k + 0.5) / N), ZP + 16.3))
         for k in range(N)]
for k in range(N):
    j = (k + 1) % N
    bm.faces.new((eave[k], eave[j], ridge[j], ridge[k]))
    bm.faces.new((ridge[k], ridge[j], inner[j], inner[k]))
SQUARE = [(CV[0] - HALF, CV[1] - HALF), (CV[0] + HALF, CV[1] - HALF), (CV[0] + HALF, CV[1] + HALF), (CV[0] - HALF, CV[1] + HALF)]
K.band('rustic', SQUARE, ZP - 1.0, ZP + 8.0, 0.3)
K.string_course('charles', SQUARE, ZP + 8.3, out=0.6, h=0.6)
K.cornice('charles', SQUARE, ZP + 17.0, out=0.9, h=1.2)
for (x0, y0), (x1, y1) in zip(SQUARE, SQUARE[1:] + SQUARE[:1]):
    K.pilasters(x0, y0, x1, y1, 10, ZP + 8.6, ZP + 15.8, w=0.9, out=0.35, role='charles')
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    for k in range(10):
        t = (k + 0.5) / 10
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if k in (4, 5) and ny < -0.5:
            continue
        K.window(x, y, ZP + 2.0, 1.8, 2.6, nx, ny, frame='charles', glass='dark', sill=False, bars=False, depth=0.7)
        K.opening('dark', x, y, ZP + 5.6, 1.1, 1.1, nx, ny, 'round', 0.7)
        K.window(x, y, ZP + 10.4, 1.9, 3.0, nx, ny, frame='charles', glass='dark', hood='pediment', bars=False, depth=0.7)
K.opening('dark', CV[0], CV[1] - HALF, ZP - 0.5, 3.4, 5.6, 0.0, -1.0, 'round', 0.9)
for u in (-3.2, 3.2):
    K.relief('charles', CV[0] + u, CV[1] - HALF, 0.0, -1.0, -0.2, 1.0, [(-0.5, ZP - 0.5), (0.5, ZP - 0.5), (0.5, ZP + 7.6), (-0.5, ZP + 7.6)])
cylinder('cvCourt', M['alPaving'], RCOL * S, 0.25 * S, PL.p(CV[0], CV[1], ZP - 0.1), segs=64)
for z0, z1, r in ((ZP - 0.2, ZP + 6.6, 0.5), (ZP + 8.4, ZP + 14.9, 0.4)):
    for k in range(32):
        a = 2 * math.pi * k / 32
        column(CV[0] + (RCOL + 0.6) * math.cos(a), CV[1] + (RCOL + 0.6) * math.sin(a), z0, z1, r, 'charles')
c = PL.p(CV[0], CV[1], 0.0)
for z0, z1 in ((ZP + 6.6, ZP + 7.9), (ZP + 14.9, ZP + 16.3)):
    annulus(f'cvEntablature{z0}', M['alCharles'], (RCOL + 1.4) * S, RCOL * S, PL.p(0, 0, z0).z, PL.p(0, 0, z1).z, segs=64, center=(c.x, c.y))
annulus('cvGallery', M['alCharles'], RIN * S, RCOL * S, PL.p(0, 0, ZP + 7.8).z, PL.p(0, 0, ZP + 8.4).z, segs=64, center=(c.x, c.y))
annulus('cvBalustrade', M['alCharles'], (RCOL + 1.0) * S, (RCOL + 0.3) * S, PL.p(0, 0, ZP + 8.4).z, PL.p(0, 0, ZP + 9.4).z, segs=64, center=(c.x, c.y))

# ------------------------------------------------------------------ Santa María, the Calle Real's houses, the Parador
K.box('ochre', 52.0, 8.0, 76.0, 20.0, ZP - 1.0, ZP + 14.0)
K.prism_x('tiles', 51.6, 76.4, [(7.4, ZP + 13.95), (20.6, ZP + 13.95), (14.0, ZP + 18.6)])
K.box('ochre', 47.0, 10.0, 52.0, 18.0, ZP - 1.0, ZP + 11.0)
K.hip('tiles', 47.0, 10.0, 52.0, 18.0, ZP + 10.95, 2.4, over=0.4)
facing_windows(52.0, 8.0, 76.0, 8.0, ZP + 9.0, 4, 0.0, -1.0, 1.0, 2.2)
K.opening('dark', 76.0, 14.0, ZP - 0.5, 2.6, 4.6, 1.0, 0.0, 'round', 0.4)
K.box('ochre', 76.0, 18.0, 81.0, 23.0, ZP - 1.0, ZP + 24.0)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0)):
    K.opening('dark', 78.5 + nx * 2.5, 20.5 + ny * 2.5, ZP + 19.5, 1.4, 2.6, nx, ny, 'round', 0.4)
K.polygon_roof('tiles', corners(78.5, 20.5, 5.0, 5.0, 0.0, 0.5), (78.5, 20.5, ZP + 27.0), ZP + 23.95)


def house(x0, y0, x1, y1, h, wall='white', front=(0.0, -1.0)):
    """A house: its walls standing from the lowest ground under it, windows on its front, its door, a tiled roof."""
    zs = [ground(x, y) for x in (x0, x1) for y in (y0, y1)]
    zb, zt = min(zs) - 0.8, max(zs) + h
    K.box(wall, x0, y0, x1, y1, zb, zt)
    K.hip('tiles', x0, y0, x1, y1, zt - 0.05, min(x1 - x0, y1 - y0) * 0.32, over=0.5)
    fx, fy = front
    if fy:
        ya = y0 if fy < 0 else y1
        a, b = (x0, ya), (x1, ya)
    else:
        xa = x0 if fx < 0 else x1
        a, b = (xa, y0), (xa, y1)
    z0 = ground((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    floors = max(1, int((zt - z0 - 0.6) / 3.0))
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.6))
    for f in range(floors):
        facing_windows(a[0], a[1], b[0], b[1], z0 + 1.1 + 3.0 * f, n, fx, fy, 0.9, 1.3, 'rect')
    K.opening('door', (a[0] + b[0]) / 2 + 0.4 * fy, (a[1] + b[1]) / 2 - 0.4 * fx, z0 - 0.1, 1.2, 2.1, fx, fy, 'rect', 0.35)
    BLOCKS.append((x0, y0, x1, y1))


BLOCKS = []
x = 70.0
while x - 13.0 > -30.0:
    w = rng.uniform(9.0, 13.0)
    house(x - w, 35.0, x - 0.5, 43.0 + rng.uniform(-1.0, 1.5), rng.uniform(6.5, 8.5), rng.choice(('white', 'ochre')))
    x -= w + rng.uniform(1.0, 3.5)
x = 44.0
while x > -40.0:
    w = rng.uniform(9.0, 12.0)
    if not 0.0 < x < 6.0:
        house(x - w, 16.0 + rng.uniform(-1.0, 1.0), x - 0.5, 25.0, rng.uniform(6.5, 8.0), rng.choice(('white', 'ochre')), front=(0.0, 1.0))
    x -= w + rng.uniform(1.0, 3.0)
BLOCKS.append((47.0, 8.0, 81.0, 23.0))
# the Torre de los Siete Suelos and the gate of Justice, bigger towers on the south wall
tower(-38.8, 47.3, 13.0, 11.0, 17.0, math.atan2(14.0, 30.0), 1)
tower(124.0, 47.5, 12.0, 12.0, 18.0, math.atan2(-10.0, -50.0), -1)

# ------------------------------------------------------------------ the Generalife: the court of the water channel, its pavilions, gallery, gardens
hall(GX - 31.0, GY - 12.0, GX - 23.0, GY + 12.0, 9.0, wall='white', z0=ZG)
hall(GX + 23.0, GY - 12.0, GX + 30.0, GY + 12.0, 10.0, wall='white', z0=ZG)
facing_windows(GX - 31.0, GY - 12.0, GX - 23.0, GY - 12.0, ZG + 5.0, 3, 0.0, -1.0, 1.0, 1.6)
facing_windows(GX + 23.0, GY - 12.0, GX + 30.0, GY - 12.0, ZG + 5.5, 3, 0.0, -1.0, 1.0, 1.6)
facing_windows(GX + 30.0, GY - 12.0, GX + 30.0, GY + 12.0, ZG + 5.5, 6, 1.0, 0.0, 1.0, 1.6)
# the mirador: a tower at the hall's corner, looking out over the Alhambra
K.box('white', GX - 36.0, GY - 12.0, GX - 30.0, GY - 6.0, ZG - 1.0, ZG + 14.0)
K.hip('tiles', GX - 36.0, GY - 12.0, GX - 30.0, GY - 6.0, ZG + 13.95, 2.6, over=0.5)
facing_windows(GX - 36.0, GY - 12.0, GX - 30.0, GY - 12.0, ZG + 10.0, 2, 0.0, -1.0, 1.0, 1.8)
facing_windows(GX - 36.0, GY - 12.0, GX - 36.0, GY - 6.0, ZG + 10.0, 2, -1.0, 0.0, 1.0, 1.8)
# the long wing at the back of the court, its windows on the court
K.box('white', GX - 23.0, GY + 6.0, GX + 23.0, GY + 14.0, ZG - 1.0, ZG + 8.0)
K.prism_x('tiles', GX - 23.4, GX + 23.4, [(GY + 5.5, ZG + 7.95), (GY + 14.5, ZG + 7.95), (GY + 10.0, ZG + 10.8)])
facing_windows(GX - 23.0, GY + 6.0, GX + 23.0, GY + 6.0, ZG + 4.5, 12, 0.0, -1.0, 1.0, 1.6)
arcade('genEast', [(GX - 22.4, GY + 5.0 - 2.75 * k) for k in range(5)], ZG + 3.6, 1.6, 1.0, z0=ZG)
arcade('genWest', [(GX + 22.4, GY + 3.5 - 3.5 * k) for k in range(3)], ZG + 3.6, 1.6, 1.3, z0=ZG)
# the gallery along the court's front, on its arches under a lean-to roof of tiles
arcade('genGallery', [(GX - 23.0 + 46.0 * k / 18, GY - 6.2) for k in range(19)], ZG + 3.4, 1.5, 0.95, z0=ZG)
K.prism_x('tiles', GX - 23.0, GX + 23.0, [(GY - 7.2, ZG + 4.9), (GY - 5.4, ZG + 4.9), (GY - 5.4, ZG + 5.9)])
# the channel down the court's middle, the jets arching over it from both sides, the flower beds in their hedges
K.box('marble', GX - 22.5, GY - 1.1, GX + 22.5, GY + 1.1, ZG - 0.4, ZG + 0.25)
K.box('pool', GX - 22.5, GY - 0.5, GX + 22.5, GY + 0.5, ZG - 0.4, ZG + 0.3)
x = GX - 21.5
while x < GX + 22.0:
    for y0 in (GY - 2.7, GY + 2.7):
        for f in (0.2, 0.45, 0.7, 0.92):
            K.blob('spray', x, y0 + (GY - y0) * f, ZG + 0.4 + 2.4 * 4.0 * f * (1.0 - f), 0.22)
    x += 2.4
for y0, y1 in ((GY - 5.4, GY - 1.6), (GY + 1.6, GY + 5.4)):
    K.box('hedge', GX - 22.0, y0, GX + 22.0, y0 + 0.5, ZG - 0.2, ZG + 0.6)
    K.box('hedge', GX - 22.0, y1 - 0.5, GX + 22.0, y1, ZG - 0.2, ZG + 0.6)
    K.box('hedge', GX - 22.0, y0, GX - 21.5, y1, ZG - 0.2, ZG + 0.6)
    K.box('hedge', GX + 21.5, y0, GX + 22.0, y1, ZG - 0.2, ZG + 0.6)
    x = GX - 21.1
    while x < GX + 21.0:
        K.blob(rng.choice(('flowerY', 'flowerW', 'flowerV', 'hedge')), x, rng.uniform(y0 + 0.9, y1 - 0.9), ZG + 0.35, rng.uniform(0.45, 0.8), 0.8)
        x += rng.uniform(0.8, 1.4)
BLOCKS.append((GX - 38.0, GY - 28.0, GX + 31.0, GY + 15.0))


def parterre(x0, y0, x1, y1, z):
    """A garden bed of hedges round flowers and a little pool, a cypress at each corner."""
    K.box('hedge', x0, y0, x1, y0 + 0.6, z - 0.2, z + 0.9)
    K.box('hedge', x0, y1 - 0.6, x1, y1, z - 0.2, z + 0.9)
    K.box('hedge', x0, y0, x0 + 0.6, y1, z - 0.2, z + 0.9)
    K.box('hedge', x1 - 0.6, y0, x1, y1, z - 0.2, z + 0.9)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    K.box('marble', cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2, z - 0.3, z + 0.3)
    K.box('pool', cx - 0.8, cy - 0.8, cx + 0.8, cy + 0.8, z - 0.3, z + 0.32)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        K.blob(rng.choice(('flowerY', 'flowerW', 'flowerV')), cx + (x1 - x0) * 0.3 * math.cos(a), cy + (y1 - y0) * 0.3 * math.sin(a), z + 0.3, 0.7, 0.7)
    for x, y in ((x0 + 0.8, y0 + 0.8), (x1 - 0.8, y0 + 0.8), (x0 + 0.8, y1 - 0.8), (x1 - 0.8, y1 - 0.8)):
        CYPRESS.append((x, y, z, rng.uniform(7.0, 9.0)))


CYPRESS = []
x0 = GX - 24.0
while x0 < GX + 18.0:
    parterre(x0, GY - 26.5, x0 + 13.0, GY - 13.5, ZG)
    x0 += 14.5
y = GY - 14.0
while y > 64.0:
    for x in (AVE_X - 2.8, AVE_X + 2.8):
        CYPRESS.append((x, y, ground(x, y), rng.uniform(9.0, 12.0)))
    y -= 3.2
for x, y in ((GX - 38.0, GY + 13.0), (GX + 32.0, GY + 13.0), (GX - 38.0, GY + 4.0), (GX + 32.0, GY + 2.0)):
    CYPRESS.append((x, y, ZG, rng.uniform(11.0, 14.0)))
for x0, y0, x1, y1 in GARDENS[:6]:
    nx_ = max(1, int((x1 - x0) / 11.0))
    ny_ = max(1, int((y1 - y0) / 11.0))
    for i in range(nx_):
        for j in range(ny_):
            parterre(x0 + (x1 - x0) * i / nx_ + 0.5, y0 + (y1 - y0) * j / ny_ + 0.5, x0 + (x1 - x0) * (i + 1) / nx_ - 0.5,
                     y0 + (y1 - y0) * (j + 1) / ny_ - 0.5, ZP)


def taken(x, y, gap):
    return any(b[0] - gap < x < b[2] + gap and b[1] - gap < y < b[3] + gap for b in BLOCKS)


# ------------------------------------------------------------------ trees: the Alhambra woods in groves, bushes in the scrub, cypresses, orange trees
CROWNS = ([], [], [], [])
n = int(PL.reach / 6.5) + 1
for gx in range(-n, n + 1):
    for gy in range(-n, n + 1):
        x, y = gx * 6.5 + rng.uniform(-2.4, 2.4) + PL.ox, gy * 6.5 + rng.uniform(-2.4, 2.4) + PL.oy
        r = rng.uniform(3.0, 5.0)
        if PL.r(x, y) > PL.reach - r - 0.5 or taken(x, y, r):
            continue
        z, d = site(x, y)
        if not wooded(x, y, z, d - r):
            continue
        zt = z + 0.55 * r + rng.uniform(1.0, 2.5)
        tone = min(3, int(4.0 * vnoise(x / 45.0, y / 45.0 + 6.0)))
        CROWNS[tone].append((PL.p(x, y, zt), r * S, 0.8))
        if rng.random() < 0.45:
            a = rng.uniform(0.0, 2 * math.pi)
            CROWNS[tone].append((PL.p(x + 0.55 * r * math.cos(a), y + 0.55 * r * math.sin(a), zt - 0.3 * r), 0.65 * r * S, 0.8))
tries = 0
while tries < 700:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    if PL.r(x, y) > PL.reach - 4.0 or taken(x, y, 3.0) or (abs(x - AVE_X) < 5.0 and y > 58.0):
        continue
    z, d = site(x, y)
    if d < 6.0 or gen_r(x, y) < 30.0 or wooded(x, y, z, d) or vnoise(x / 9.0 + 5.0, y / 9.0) < 0.45:
        continue
    tone = rng.randrange(4)
    j = rng.randint(3, 5)
    while j > 0:
        r = rng.uniform(0.8, 1.5)
        u, v = x + rng.uniform(-2.2, 2.2), y + rng.uniform(-2.2, 2.2)
        CROWNS[tone].append((PL.p(u, v, ground(u, v) + 0.5 * r), r * S, 0.75))
        j -= 1
for x, y, z, h in CYPRESS:
    if PL.r(x, y) < PL.reach - 2.0:
        K.blob('cypress', x, y, z + h * 0.5, h * 0.13, 3.8)
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'trees{k}', LEAVES[k], crowns, subdivisions=2)
# orange trees in the Calle Real's gardens and by the Plaza de los Aljibes
for x, y in ((140.0, 30.0), (144.0, 36.0), (140.0, -30.0), (36.0, 30.0), (10.0, 29.5), (-20.0, 30.5), (-46.0, 29.0)):
    K.blob('hedge', x, y, ZP + 2.4, 1.8, 0.85)
    K.box('bark', x - 0.2, y - 0.2, x + 0.2, y + 0.2, ZP - 0.2, ZP + 1.2)
    for k in range(5):
        a = 2 * math.pi * k / 5
        K.blob('fruit', x + 1.6 * math.cos(a), y + 1.6 * math.sin(a), ZP + 2.6, 0.3)

# ------------------------------------------------------------------ people: in the courts, on the Vela, along the Calle Real, in the Generalife, on the walk
SPOTS = [(60.0, -24.0, ZP + 0.15), (63.5, -32.0, ZP + 0.15), (20.0, -24.0, ZP), (33.0, -29.0, ZP), (25.0, -21.0, ZP), (106.0, 10.0, ZP + 0.15),
         (115.0, 21.0, ZP + 0.15), (110.0, 6.0, ZP + 0.15), (143.0, -10.0, ZP), (144.0, 8.0, ZP), (141.0, 22.0, ZP), (190.0, -4.0, ZP + 27.0),
         (195.0, 2.0, ZP + 27.0), (172.0, -4.0, ZP), (178.0, 6.0, ZP), (30.0, 30.0, ZP), (0.0, 29.0, ZP), (-30.0, 31.0, ZP), (-36.0, 22.0, ZP),
         (-18.0, -33.0, ZP), (-26.0, -32.0, ZP), (GX - 15.0, GY - 10.0, ZG), (GX + 2.0, GY - 10.5, ZG), (GX + 12.0, GY - 9.5, ZG),
         (GX - 26.0, GY - 9.0, ZG), (GX + 26.5, GY - 14.0, ZG)]
SPOTS += [(AVE_X + u, y, ground(AVE_X + u, y)) for u, y in ((0.4, 80.0), (-0.5, 73.0), (0.3, 67.0))]
K.people(SPOTS, PL.people_scale(1.5), seed=1238)

K.build({'tapial': M['alTapial'], 'ruin': M['alRuin'], 'palace': M['alPalace'], 'plaster': M['alPlaster'], 'marble': M['alMarble'],
         'tiles': M['alTiles'], 'charles': M['alCharles'], 'rustic': M['alRustic'], 'white': M['alWhite'], 'ochre': M['alOchre'],
         'dark': M['alDark'], 'door': M['door'], 'pool': M['alPool'], 'spray': M['alSpray'], 'hedge': M['alHedge'],
         'cypress': M['alCypress'], 'bark': M['alBark'], 'fruit': M['alFruit'], 'flowerY': M['alFlowerY'], 'flowerW': M['alFlowerW'],
         'flowerV': M['alFlowerV']})
# Turned so the north front faces the camera squarely, as the Alhambra is seen from the Albaicín.
R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in bpy.data.objects:
    if ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = R_TURN @ ob.matrix_world
render('alhambra')
