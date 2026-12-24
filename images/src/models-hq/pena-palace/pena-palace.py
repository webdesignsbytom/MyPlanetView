# The Pena Palace in the high-quality look (hq.py, parts.py), laid out in metres on its granite peak above Sintra: the red
# former monastery, crenellated, with its clock tower and the onion cupola on top; the grey Manueline chapel with its
# buttresses, pinnacles and tracery window; the ochre-yellow palace with its band of tiles and battlements, its corner
# turrets under onion domes, and the big round yellow tower under its tiled dome; the Triton gateway, its great arch with
# the carved triton and coral over it; the Moorish entrance gate with its tiles; the walkway terraces round the summit on
# their granite ramparts, with turrets at the corners and visitors along them. Granite boulders break out of the slopes
# among grouped woods of smooth crowns, the park's forest.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P pena-palace.py -- pena-palace-1024.png 1024 pena-palace.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.032, origin=(-1.0, -1.0))
S = PL.S
rng = random.Random(1854)
TOPZ = 14.0                                  # the summit's terraces above the base
DROP = 7.0                                   # the ramparts' height above the slope at their foot
# The terraces' ramparts round the summit.
RAMP = [(-38.0, -14.0), (-22.0, -25.0), (14.0, -26.0), (34.0, -21.0), (38.0, -2.0), (36.0, 18.0), (-30.0, 22.0), (-40.0, 6.0)]
TOWER = (24.0, -13.0, 7.0)                   # the round tower: middle and radius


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


EDGES = list(zip(RAMP, RAMP[1:] + RAMP[:1]))


def outside(px, py):
    """How far (metres) a point lies outside the ramparts; below 0 inside."""
    inside = False
    best = 1e9
    for (ax, ay), (bx, by) in EDGES:
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            inside = not inside
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return -best if inside else best


# ------------------------------------------------------------------ the peak: granite, falling from the ramparts' foot to the base's edge
def ground(x, y):
    d = outside(x, y)
    if d <= 0.0:
        z = TOPZ - 0.2
    else:
        z = (TOPZ - DROP) * (1.0 - smooth((d - 1.0) / 16.0)) + 2.5 * (vnoise(x / 6.0, y / 6.0) - 0.5) * smooth(d / 4.0) + 1.2
    if z > 1.0:
        z = 1.0 + (z - 1.0) * (0.12 + 0.88 * smooth((PL.reach - PL.r(x, y)) / 7.0))
    return z


def paint(x, y, nz):
    """The ground's attributes: bare granite where it is steep ('rock'), the woods' floor elsewhere."""
    rock = smooth((0.66 - nz) / 0.15) * smooth((vnoise(x / 5.0 + 7.0, y / 5.0) - 0.35) / 0.2)
    return (rock * smooth((outside(x, y) - 0.3) / 0.5),)


def mix_in(mat, fac, colour):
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
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def times(mat, a, b):
    m = mat.node_tree.nodes.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    mat.node_tree.links.new(a, m.inputs[0])
    mat.node_tree.links.new(b, m.inputs[1])
    return m.outputs['Value']


def ground_mat():
    mat = material('peGround', '#55693a', 0.95, vary='#4c6034', vary_scale=8, bump=0.4, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 4.0, 1.0, 3.0), 0.5, 0.65, 0.5), '#6c6f45')
    at = mat.node_tree.nodes.new('ShaderNodeAttribute')
    at.attribute_name = 'rock'
    mix_in(mat, at.outputs['Fac'], '#858277')
    mix_in(mat, times(mat, at.outputs['Fac'], ranged(mat, noise(mat, 1.5, 1.0, 4.0), 0.5, 0.66, 0.6)), '#73706a')
    return cavity(mat, 0.04, 0.55)


def stucco(name, colour, vary):
    mat = material(name, colour, 0.8, vary=vary, vary_scale=40, bump=0.15, bump_scale=500)
    mix_in(mat, ranged(mat, noise(mat, 1.5, 1.0, 3.0), 0.55, 0.7, 0.25), vary)
    return cavity(mat, 0.02, 0.55)


M['peGround'] = ground_mat()
M['peCutSoil'] = material('peCutSoil', '#6f5c48', 0.95, vary='#64533f', vary_scale=6, bump=0.4, bump_scale=200)
M['peCutRock'] = material('peCutRock', '#958f85', 0.9, vary='#878177', vary_scale=6, bump=0.5, bump_scale=120)
M['peRed'] = stucco('peRed', '#b04a3a', '#a24233')
M['peYellow'] = stucco('peYellow', '#e3b54e', '#d6a843')
M['peGrey'] = cavity(rubble('peGrey', '#a39e94', '#6f6a62', 1.1, 0.55, S, vary='#938e85'), 0.02, 0.5)
M['peCarved'] = cavity(material('peCarved', '#b4aea2', 0.85, vary='#a49e92', vary_scale=60, bump=0.6, bump_scale=600), 0.02, 0.45)
M['peWhite'] = material('peWhite', '#f1ece2', 0.6, vary='#e7e1d5', vary_scale=40)
M['peAzulejo'] = chequer('peAzulejo', '#e9d9a6', '#2f62a8', scale=520.0)
M['peDome'] = mosaic('peDome', ((4, '#d9b44a'), (2.4, '#2f62a8'), (0.8, '#f2efe6'), (0.6, '#7da34f')), scale=260.0, mortar='#e9dcb8')
M['peMauve'] = stucco('peMauve', '#9b84a8', '#907a9c')
M['peSlate'] = material('peSlate', '#6d7076', 0.6, vary='#62656b', vary_scale=60, bump=0.2, bump_scale=600)
M['peGranite'] = material('peGranite', '#9b978d', 0.9, vary='#8a867c', vary_scale=12, bump=0.6, bump_scale=200)
M['pePaving'] = material('pePaving', '#cfc7b6', 0.85, vary='#c3baa7', vary_scale=40)
LEAVES = []
for k, (c, v) in enumerate((('#2f5a2e', '#2a5229'), ('#3d6b35', '#376231'), ('#4b7a3c', '#447036'), ('#28502a', '#234726'))):
    LEAVES.append(material(f'peLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


def pick(z, nz, x, y):
    """The whole top is one material, painted by its attributes."""
    return 0


def side_cut(z, x, y):
    return 1 if z > ground(x / S + PL.ox, y / S + PL.oy) * S - 1.2 * S else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['peGround'], M['peCutSoil'], M['peCutRock']], pick,
                   rings=300, segs=900, side=side_cut, side_rows=6)
PAINT = [paint(v.co.x / S + PL.ox, v.co.y / S + PL.oy, v.normal.z) for v in land.data.vertices]
land.data.attributes.new('rock', 'FLOAT', 'POINT').data.foreach_set('value', [row[0] for row in PAINT])
K = Kit(PL)


def corners(cx, cy, w, d, grow=0.0):
    return [(cx - w / 2 - grow, cy - d / 2 - grow), (cx + w / 2 + grow, cy - d / 2 - grow), (cx + w / 2 + grow, cy + d / 2 + grow),
            (cx - w / 2 - grow, cy + d / 2 + grow)]


ROLE_MATS = {'yellow': 'peYellow', 'red': 'peRed', 'grey': 'peGrey', 'mauve': 'peMauve'}


def onion(name, x, y, z, r, h, mat='peDome'):
    """An onion dome r at its widest, h tall, from z, with a gilt finial."""
    prof = [(0.85, 0.0), (1.0, 0.18), (1.04, 0.36), (0.8, 0.6), (0.42, 0.8), (0.16, 0.92), (0.07, 1.0)]
    lathe(name, M[mat], [(r * a * S, h * b * S) for a, b in prof], PL.p(x, y, z), segs=24, smooth=True)
    lathe(name + 'Finial', M['gold'], [(0.0, 0.0), (0.28 * S, 0.4 * S), (0.1 * S, 0.9 * S), (0.0, 1.6 * S)], PL.p(x, y, z + h), segs=8, smooth=True)


def turret(name, x, y, z, r, h, role='yellow', dome_h=None):
    """A little round turret corbelled out at a corner: its corbel, drum, merlons and onion dome."""
    lathe(name + 'Corbel', M['peGrey'], [(0.25 * S, 0.0), (r * S, 2.0 * S)], PL.p(x, y, z - 2.0), segs=16)
    cylinder(name, M[ROLE_MATS[role]], r * S, h * S, PL.p(x, y, z), segs=20)
    n = max(6, int(2 * math.pi * r / 1.3))
    for k in range(n):
        a = 2 * math.pi * k / n
        K.turned_box(role, x + (r - 0.3) * math.cos(a), y + (r - 0.3) * math.sin(a), 0.55, 0.55, z + h - 0.1, z + h + 0.8, a)
    onion(name + 'Dome', x, y, z + h, r * 0.82, dome_h or r * 2.2)


def battlements(role, outline, z, step=1.5, w=0.75, h=1.0):
    K.merlons(outline, z, closed=True, w=w, h=h, step=step, depth=0.6, role=role)


def windows_along(x0, y0, x1, y1, zs, n, nx, ny, w=1.3, h=2.3, shape='round', frame='white'):
    k = 0
    while k < n:
        t = (k + 0.5) / n
        for z in zs:
            K.window(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, w, h, nx, ny, shape=shape, frame=frame, glass='glass', bars=False, depth=0.35)
        k += 1


# ------------------------------------------------------------------ the ramparts and their terraces, turrets at the corners
K.solid('grey', RAMP, TOPZ - DROP - 6.0, TOPZ - 0.05)
K.solid('paving', offset_outline(RAMP, -0.8), TOPZ - 0.5, TOPZ + 0.05)
K.band('grey', offset_outline(RAMP, -0.7), TOPZ, TOPZ + 1.1, 0.7)
K.band('grey', RAMP, TOPZ - 1.0, TOPZ - 0.5, 0.35)
battlements('grey', offset_outline(RAMP, -0.35), TOPZ + 1.1, step=1.6, w=0.8, h=0.9)
for k, (x, y) in enumerate(RAMP):
    turret(f'rampTurret{k}', x, y, TOPZ - 0.4, 1.7, 3.6, role='grey' if k % 2 else 'yellow')

# ------------------------------------------------------------------ the red former monastery and its clock tower
K.box('red', -30.0, 0.0, -8.0, 18.0, TOPZ - 0.5, TOPZ + 13.0)
K.band('white', corners(-19.0, 9.0, 22.0, 18.0), TOPZ + 11.6, TOPZ + 12.2, 0.3)
battlements('red', corners(-19.0, 9.0, 22.0, 18.0, -0.35), TOPZ + 13.0)
K.box('paving', -29.6, 0.4, -8.4, 17.6, TOPZ + 12.8, TOPZ + 13.05)
windows_along(-30.0, 0.0, -15.5, 0.0, (TOPZ + 2.0, TOPZ + 7.2), 4, 0.0, -1.0)
windows_along(-30.0, 0.0, -30.0, 18.0, (TOPZ + 2.0, TOPZ + 7.2), 4, -1.0, 0.0)
K.box('red', -15.0, -7.0, -8.0, 0.0, TOPZ - 0.5, TOPZ + 20.0)
K.box('yellow', -15.0, -7.0, -8.0, 0.0, TOPZ + 20.0, TOPZ + 25.0)
K.band('white', corners(-11.5, -3.5, 7.0, 7.0), TOPZ + 19.6, TOPZ + 20.2, 0.3)
battlements('yellow', corners(-11.5, -3.5, 7.0, 7.0, -0.3), TOPZ + 25.0, step=1.4, w=0.7)
for z in (TOPZ + 3.0, TOPZ + 9.0, TOPZ + 14.5):
    K.window(-11.5, -7.0, z, 1.3, 2.4, 0.0, -1.0, shape='round', frame='white', glass='glass', bars=False, depth=0.35)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)):
    lathe(f'clockFace{nx}{ny}', M['peWhite'], [(0.0, 0.0), (1.5 * S, 0.0), (1.5 * S, 0.25 * S), (0.0, 0.25 * S)], (0, 0, 0), segs=24,
          matrix=Matrix.Translation(PL.p(-11.5 + nx * 3.55, -3.5 + ny * 3.55, TOPZ + 22.4)) @ Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z')
          @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    K.relief('dark', -11.5 + nx * 3.5, -3.5 + ny * 3.5, nx, ny, 0.1, 0.45,
             [(-0.08, TOPZ + 22.4), (0.08, TOPZ + 22.4), (0.08, TOPZ + 23.5), (-0.08, TOPZ + 23.5)])
cylinder('cupolaDrum', M['peYellow'], 2.3 * S, 2.2 * S, PL.p(-11.5, -3.5, TOPZ + 25.0), segs=20)
onion('cupola', -11.5, -3.5, TOPZ + 27.2, 2.8, 5.6)

# ------------------------------------------------------------------ the grey Manueline chapel
K.box('grey', -8.0, 2.0, 5.0, 18.0, TOPZ - 0.5, TOPZ + 12.5)
K.prism_y('slate', 1.6, 18.4, [(-8.5, TOPZ + 12.45), (5.5, TOPZ + 12.45), (-1.5, TOPZ + 17.0)])
K.gothic_window(-1.5, 2.0, TOPZ + 3.5, 3.4, 7.0, 0.0, -1.0, lights=3, frame='carved', glass='glass')
for x in (-8.0, 5.0):
    K.buttress(x, 2.0, 0.0, -1.0, 1.4, 1.6, TOPZ + 10.0, steps=2, role='grey', z0=TOPZ - 0.5)
    K.box('carved', x - 0.5, 1.3, x + 0.5, 2.3, TOPZ + 10.0, TOPZ + 16.0)
    lathe(f'pinnacle{x}', M['peCarved'], [(0.7 * S, 0.0), (0.0, 2.6 * S)], PL.p(x, 1.8, TOPZ + 16.0), segs=8)
K.box('grey', 1.5, 15.0, 5.0, 18.5, TOPZ + 12.0, TOPZ + 15.0)
onion('chapelTurret', 3.25, 16.75, TOPZ + 15.0, 1.7, 3.6)

# ------------------------------------------------------------------ the yellow palace, its tiles and battlements, its turrets
K.box('yellow', 5.0, -2.0, 30.0, 16.0, TOPZ - 0.5, TOPZ + 15.0)
K.band('azulejo', corners(17.5, 7.0, 25.0, 18.0), TOPZ + 11.4, TOPZ + 12.8, 0.12)
K.band('white', corners(17.5, 7.0, 25.0, 18.0), TOPZ + 13.4, TOPZ + 13.9, 0.3)
battlements('yellow', corners(17.5, 7.0, 25.0, 18.0, -0.35), TOPZ + 15.0)
K.box('paving', 5.4, -1.6, 29.6, 15.6, TOPZ + 14.8, TOPZ + 15.05)
windows_along(5.0, -2.0, 17.0, -2.0, (TOPZ + 2.5, TOPZ + 7.5), 3, 0.0, -1.0, 1.4, 2.6)
windows_along(30.0, -2.0, 30.0, 16.0, (TOPZ + 2.5, TOPZ + 7.5), 4, 1.0, 0.0, 1.4, 2.6)
for k, (x, y) in enumerate(((5.0, -2.0), (30.0, 16.0), (30.0, -2.0))):
    turret(f'palaceTurret{k}', x, y, TOPZ + 12.5, 1.5, 3.4)
# the great round tower, its tiles, cornice and battlements, under its tiled dome
TX, TY, TR = TOWER
cylinder('roundTower', M['peYellow'], TR * S, (24.0 + DROP) * S, PL.p(TX, TY, TOPZ - DROP - 1.0), segs=48)
cylinder('roundTowerTiles', M['peAzulejo'], (TR + 0.12) * S, 1.4 * S, PL.p(TX, TY, TOPZ + 17.4), segs=48)
lathe('roundTowerCornice', M['peWhite'], [(TR * S, 0.0), ((TR + 0.7) * S, 0.6 * S), ((TR + 0.7) * S, 1.1 * S), ((TR - 0.2) * S, 1.1 * S)],
      PL.p(TX, TY, TOPZ + 22.0), segs=48)
n = int(2 * math.pi * TR / 1.5)
for k in range(n):
    a = 2 * math.pi * k / n
    K.turned_box('yellow', TX + (TR + 0.1) * math.cos(a), TY + (TR + 0.1) * math.sin(a), 0.8, 0.7, TOPZ + 22.9, TOPZ + 24.0, a + math.pi / 2)
cylinder('domeDrum', M['peYellow'], 5.2 * S, 3.0 * S, PL.p(TX, TY, TOPZ + 23.0), segs=40)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.opening('glass', TX + 5.2 * math.cos(a), TY + 5.2 * math.sin(a), TOPZ + 23.6, 0.9, 1.6, math.cos(a), math.sin(a), 'round', 0.3)
lathe('roundTowerDome', M['peDome'], [(5.4 * S, 0.0), (5.7 * S, 1.4 * S), (5.0 * S, 3.4 * S), (3.4 * S, 5.0 * S), (1.4 * S, 6.2 * S), (0.0, 6.6 * S)],
      PL.p(TX, TY, TOPZ + 26.0), segs=48, smooth=True)
cylinder('lantern', M['peYellow'], 1.1 * S, 2.0 * S, PL.p(TX, TY, TOPZ + 32.4), segs=12)
onion('lanternCap', TX, TY, TOPZ + 34.4, 1.2, 2.4)
for k in range(9):
    a = -math.pi / 2 + (k - 4) * 0.33
    for z in (TOPZ - 4.0, TOPZ + 3.0, TOPZ + 10.0):
        K.window(TX + TR * math.cos(a), TY + TR * math.sin(a), z, 1.1, 2.4, math.cos(a), math.sin(a), shape='round', frame='white', glass='glass',
                 sill=False, bars=False, depth=0.4)

# ------------------------------------------------------------------ the Triton gateway: its great arch, the carved triton and coral over it
K.box('grey', -6.0, -12.0, 7.0, -8.0, TOPZ - 0.5, TOPZ + 10.0)
battlements('grey', corners(0.5, -10.0, 13.0, 4.0, -0.3), TOPZ + 10.0, step=1.4, w=0.7)
K.opening('dark', 0.5, -12.0, TOPZ - 0.2, 4.4, 5.6, 0.0, -1.0, 'round', 0.6)
K.relief('carved', 0.5, -12.0, 0.0, -1.0, -0.1, 0.55, [(-3.4, TOPZ - 0.2), (-2.6, TOPZ - 0.2), (-2.6, TOPZ + 3.4)]
         + [(-2.6 * math.cos(math.pi * f / 10), TOPZ + 3.4 + 2.6 * math.sin(math.pi * f / 10)) for f in range(1, 10)]
         + [(2.6, TOPZ + 3.4), (2.6, TOPZ - 0.2), (3.4, TOPZ - 0.2), (3.4, TOPZ + 3.4)]
         + [(3.4 * math.cos(math.pi * f / 10), TOPZ + 3.4 + 3.4 * math.sin(math.pi * f / 10)) for f in range(1, 10)] + [(-3.4, TOPZ + 3.4)])
K.blob('carved', 0.5, -12.9, TOPZ + 8.0, 1.0, 1.3)
K.blob('carved', 0.5, -13.2, TOPZ + 9.6, 0.65)
for u, v in ((-1.3, 8.4), (1.3, 8.4), (-2.0, 7.6), (2.0, 7.6)):
    K.blob('carved', 0.5 + u, -12.7, TOPZ + v, 0.45)
tube('tritonTail', M['peCarved'], [PL.p(0.5 + 1.2 * math.cos(f * 0.9), -12.6, TOPZ + 7.2 - 0.55 * f) for f in range(7)], 0.4 * S)
CORAL = [(-3.6, 7.2), (-3.0, 6.0), (-4.2, 6.4), (3.6, 7.2), (3.0, 6.0), (4.2, 6.4), (-2.4, 9.2), (2.4, 9.2), (-3.4, 8.6), (3.4, 8.6)]
for u, v in CORAL:
    K.blob('carved', 0.5 + u, -12.4, TOPZ + v, rng.uniform(0.35, 0.55), 1.2)
K.gothic_window(0.5, -12.0, TOPZ + 10.6, 1.6, 2.6, 0.0, -1.0, lights=2, frame='carved', glass='glass')
K.box('grey', -1.5, -12.0, 2.5, -9.0, TOPZ + 10.0, TOPZ + 14.0)
battlements('grey', corners(0.5, -10.5, 4.0, 3.0, -0.25), TOPZ + 14.0, step=1.2, w=0.6)
for x in (-6.0, 7.0):
    turret(f'tritonTurret{x}', x, -12.0, TOPZ + 7.0, 1.1, 3.0, role='yellow')

# ------------------------------------------------------------------ the Moorish entrance gate with its tiles
K.box('grey', -27.0, -25.5, -17.0, -20.0, TOPZ - DROP - 2.0, TOPZ + 6.5)
K.relief('azulejo', -22.0, -25.5, 0.0, -1.0, -0.1, 0.15, [(-4.6, TOPZ + 3.4), (4.6, TOPZ + 3.4), (4.6, TOPZ + 5.2), (-4.6, TOPZ + 5.2)])
K.opening('dark', -22.0, -25.5, TOPZ - DROP + 1.0, 3.2, 4.8, 0.0, -1.0, 'pointed', 0.5)
battlements('grey', corners(-22.0, -22.75, 10.0, 5.5, -0.3), TOPZ + 6.5, step=1.4, w=0.7)
for x in (-27.0, -17.0):
    turret(f'gateTurret{x}', x, -25.5, TOPZ + 3.0, 1.2, 3.4, role='mauve')

# ------------------------------------------------------------------ granite boulders and grouped woods on the slopes
BLOCKS = []


def boulder(bm_, x, y, z, w, d, h, a):
    """A granite boulder, rounded but faceted: the hull of points scattered through an ellipsoid w by d by h."""
    ca, sa = math.cos(a), math.sin(a)
    verts = []
    while len(verts) < 18:
        u, v, f = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
        n = math.sqrt(u * u + v * v + f * f)
        if n < 0.2 or n > 1.0:
            continue
        u, v, f = u / n, v / n, f / n
        verts.append(bm_.verts.new(PL.p(x + (u * w * ca - v * d * sa) / 2, y + (u * w * sa + v * d * ca) / 2, z + f * h / 2)))
    hull = bmesh.ops.convex_hull(bm_, input=verts)
    spare = dict.fromkeys(g for g in hull['geom_interior'] + hull['geom_unused'] if isinstance(g, bmesh.types.BMVert))
    bmesh.ops.delete(bm_, geom=list(spare), context='VERTS')


ROCKS = bmesh.new()
placed = 0
while placed < 400 and len(BLOCKS) < 26:
    placed += 1
    x, y = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    s_ = rng.uniform(4.0, 8.0)
    if PL.r(x, y) > PL.reach - s_ - 0.8 or outside(x, y) < 1.5 + s_ * 0.3 or any(math.hypot(x - b[0], y - b[1]) < b[2] + s_ for b in BLOCKS):
        continue
    BLOCKS.append((x, y, s_ * 0.5))
    left = rng.randint(1, 3)
    while left > 0:
        left -= 1
        bx, by, ss = x + rng.uniform(-0.6, 0.6) * s_, y + rng.uniform(-0.6, 0.6) * s_, s_ * rng.uniform(0.5, 1.0)
        boulder(ROCKS, bx, by, ground(bx, by) + 0.15 * ss, ss, ss * rng.uniform(0.7, 1.0), ss * rng.uniform(0.6, 0.9), rng.uniform(0.0, math.pi))
finish('boulders', ROCKS, M['peGranite'], smooth_sides=False)
CROWNS = ([], [], [], [])
for gx in range(-19, 20):
    for gy in range(-19, 20):
        x, y = gx * 2.6 + rng.uniform(-1.0, 1.0) + PL.ox, gy * 2.6 + rng.uniform(-1.0, 1.0) + PL.oy
        r = rng.uniform(2.6, 4.2)
        if PL.r(x, y) > PL.reach - r - 0.4 or outside(x, y) < 0.7 * r + 0.5 or any(math.hypot(x - b[0], y - b[1]) < b[2] + r for b in BLOCKS) \
                or vnoise(x / 9.0 + 2.0, y / 9.0) < 0.2:
            continue
        z = ground(x, y)
        zt = z + 0.7 * r + rng.uniform(1.5, 3.0)
        tone = min(3, int(4.0 * vnoise(x / 14.0, y / 14.0 + 6.0)))
        CROWNS[tone].append((PL.p(x, y, zt), r * S, 0.85))
        if rng.random() < 0.4:
            a = rng.uniform(0.0, 2 * math.pi)
            CROWNS[tone].append((PL.p(x + 0.5 * r * math.cos(a), y + 0.5 * r * math.sin(a), zt - 0.3 * r), 0.65 * r * S, 0.85))
        K.box('bark', x - 0.2, y - 0.2, x + 0.2, y + 0.2, z - 0.3, zt - 0.6 * r)
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'woods{k}', LEAVES[k], crowns, subdivisions=2)

# ------------------------------------------------------------------ visitors on the terraces
SPOTS = [(x, y, TOPZ + 0.05) for x, y in ((-34.0, -8.0), (-30.0, -14.0), (-20.0, -20.0), (-12.0, -21.5), (-6.0, -17.0), (4.0, -16.0), (8.0, -22.0),
                                            (12.0, -18.5), (-24.0, -10.0), (-16.0, -12.0), (33.0, 2.0), (32.0, 10.0), (-34.0, 10.0), (0.0, -6.0),
                                            (10.0, -7.0), (-20.0, -3.0), (34.0, -10.0))]
K.people(SPOTS, PL.people_scale(1.5), seed=1854)
K.build({'grey': M['peGrey'], 'paving': M['pePaving'], 'red': M['peRed'], 'yellow': M['peYellow'], 'white': M['peWhite'], 'mauve': M['peMauve'],
         'azulejo': M['peAzulejo'], 'carved': M['peCarved'], 'slate': M['peSlate'], 'glass': M['glass'], 'dark': M['door'], 'bark': M['trunk']})

R_TURN = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in bpy.data.objects:
    if ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = R_TURN @ ob.matrix_world
render('pena-palace')
