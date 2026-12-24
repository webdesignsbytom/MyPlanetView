# The Ming Tombs (Changling, the tomb of the Yongle Emperor), in the high-quality look (hq.py,
# parts.py), laid out in metres along its axis. In front the Hall of Eminent Favour (Ling'en Hall),
# nine bays by five, its red columns on carved bases, lattice doors in its front, red walls round its
# sides and back, the painted beams and the brackets under the eaves, its double hipped roof of yellow
# glazed tiles with the tile rolls, the hips and the dragon ends on the ridge, and the blue name board
# under the upper eave. It stands on the three-tiered white marble terrace with its balustrades and
# dragon-head spouts, the stairs at the front with the carved ramp up their middle. Behind it, the
# square walled platform of grey brick with its battlements and the arched tunnel, the Soul Tower on
# it with its red walls, arched doorways and double hip-and-gable roof, and the round wall of the burial
# mound with its trees. The paved court, old pines and cypresses, visitors.
# Run: blender -b --factory-startup -P ming-tombs.py -- ming-tombs-1024.png 1024 ming-tombs.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1424)
PL = Plan(0.031, origin=(0.0, 12.0))
S = PL.S


def lattice(name, base, line, cell, unit):
    """Lattice doors and windows: a fine square grid of light bars over the dark leaves (`unit`: metres to the tile's units)."""
    mat = material(name, base, 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    comb = n.new('ShaderNodeCombineXYZ')
    add = n.new('ShaderNodeMath')
    add.operation = 'ADD'
    l.new(sep.outputs['X'], add.inputs[0])
    l.new(sep.outputs['Y'], add.inputs[1])
    l.new(add.outputs['Value'], comb.inputs['X'])
    l.new(sep.outputs['Z'], comb.inputs['Y'])
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.0
    br.inputs['Color1'].default_value = lin(base)
    br.inputs['Color2'].default_value = lin(base)
    br.inputs['Mortar'].default_value = lin(line)
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.035 * unit
    br.inputs['Brick Width'].default_value = cell * unit
    br.inputs['Row Height'].default_value = cell * unit
    l.new(comb.outputs['Vector'], br.inputs['Vector'])
    l.new(br.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['mtMarble'] = cavity(material('mtMarble', '#eceae3', 0.6, vary='#dedbd2', vary_scale=8, bump=0.15, bump_scale=80), 0.03, 0.6)
M['mtCarve'] = cavity(material('mtCarve', '#e8e6de', 0.7, vary='#d3d0c6', vary_scale=5, bump=0.9, bump_scale=7), 0.05, 0.5)
M['mtRed'] = material('mtRed', '#7a4a3a', 0.8, vary='#714436', vary_scale=6, bump=0.1, bump_scale=60)
M['mtColumn'] = material('mtColumn', '#7a4a3a', 0.6, vary='#6f4335', vary_scale=4)
M['mtLattice'] = lattice('mtLattice', '#6e4334', '#a8773b', 0.3, S)
M['mtTile'] = material('mtTile', '#e1b232', 0.35, vary='#d2a12a', vary_scale=10, coat=0.3)
M['mtBlue'] = material('mtBlue', '#2e6577', 0.6)
M['mtGreen'] = material('mtGreen', '#3d7a55', 0.6)
M['mtGold'] = material('mtGold', '#d4a649', 0.4, metallic=0.3)
M['mtBrick'] = ashlar('mtBrick', '#9c988f', '#dedad2', '#918d85', 0.9, 0.45, S)
M['mtPave'] = ashlar('mtPave', '#b5afa5', '#e2ddd4', '#aaa498', 1.2, 1.2, S)
M['mtPath'] = ashlar('mtPath', '#d3cfc6', '#e6e2da', '#c9c4ba', 2.0, 1.4, S)
M['mtDark'] = material('mtDark', '#2b2420', 0.9)
M['mtGrass'] = material('mtGrass', '#86a957', 0.88, vary='#95b462', vary_scale=12, bump=0.35, bump_scale=200)
M['mtPine'] = material('mtPine', '#2f5b3a', 0.8, vary='#3a6a44', vary_scale=16, bump=0.5, bump_scale=200)
M['mtLeaf'] = material('mtLeaf', '#4b7d3a', 0.8, vary='#5a8c45', vary_scale=16, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the ground: the paved court, grass, the burial mound
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


MX, MY, MR = 0.0, 66.0, 20.0                      # the burial mound inside its round wall


def H(X, Y):
    d = math.hypot(X - MX, Y - MY)
    return 7.0 * smooth((MR - 1.0 - d) / 9.0) + 0.04 * math.sin(X / 3.0) * math.sin(Y / 3.6)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X) < 3.0 and Y < -25.4:
        return 2
    return 1 if abs(X) < 36.0 and Y < 31.0 else 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['mtGrass'], M['mtPave'], M['mtPath']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the three-tiered marble terrace, its balustrades, spouts and stairs
TIERS = [(31.0, -22.6, 18.0, 1.1), (29.2, -19.8, 16.2, 2.2), (27.4, -17.0, 14.4, 3.3)]    # half width, front, back, top
Z1 = TIERS[-1][3]
for k, (X, yf, yb, zt) in enumerate(TIERS):
    zb = zt - 1.1
    K.box('marble', -X, yf, X, yb, zb, zb + 0.15)
    K.box('marble', -X + 0.15, yf + 0.15, X - 0.15, yb - 0.15, zb + 0.14, zt - 0.2)
    K.box('marble', -X, yf, X, yb, zt - 0.21, zt)
    K.parapet([(-5.9, yf + 0.25), (-X + 0.25, yf + 0.25), (-X + 0.25, yb - 0.25), (X - 0.25, yb - 0.25), (X - 0.25, yf + 0.25), (5.9, yf + 0.25)],
              zt, h=1.0, spacing=1.6, role='marble')
    for (ax, ay), (bx, by), (nx, ny) in (((-X, yf), (X, yf), (0.0, -1.0)), ((X, yf), (X, yb), (1.0, 0.0)), ((X, yb), (-X, yb), (0.0, 1.0)),
                                         ((-X, yb), (-X, yf), (-1.0, 0.0))):
        n = max(1, round(math.hypot(bx - ax, by - ay) / 2.6))
        for j in range(n + 1):
            px, py = ax + (bx - ax) * j / n, ay + (by - ay) * j / n
            if ny < 0 and abs(px) < 6.0:
                continue
            K.blob('marble', px + nx * 0.4, py + ny * 0.4, zt - 0.32, 0.24, 0.75)       # a dragon-head spout
    for j in range(7):                            # the stairs, each tier's flight, the carved ramp up the middle
        y0, y1 = yf - 2.8 + 0.4 * j, yf - 2.8 + 0.4 * (j + 1)
        for s in (-1, 1):
            K.box('marble', s * 1.8, y0, s * 5.5, y1, zb, zb + 1.1 * (j + 1) / 7)
    for s in (-1, 1):
        K.box('marble', s * 5.5, yf - 2.8, s * 5.95, yf, zb, zt + 0.25)
    K.prism_x('carve', -1.8, 1.8, [(yf - 2.8, zb), (yf, zb), (yf, zt), (yf - 2.8, zb + 0.18)])

# ------------------------------------------------------------------ the Hall of Eminent Favour
CX = [-23.0, -18.2, -13.4, -8.4, -3.0, 3.0, 8.4, 13.4, 18.2, 23.0]
CY = [-10.5, -6.3, -2.1, 2.1, 6.3, 10.5]
ZC = Z1 + 9.6                                     # the columns' tops
ZU = ZC + 6.6                                     # the upper storey's walls' top


def column(x, y, z0, z1, r, name):
    lathe(f'{name}Base', M['mtMarble'], [((r + 0.4) * S, 0.0), ((r + 0.4) * S, 0.22 * S), ((r + 0.15) * S, 0.42 * S), (0.0, 0.42 * S)], PL.p(x, y, z0), segs=16)
    lathe(name, M['mtColumn'], [(r * S, 0.0), (r * S, (z1 - z0 - 0.42) * S), (0.0, (z1 - z0 - 0.42) * S)], PL.p(x, y, z0 + 0.42), segs=20, smooth=True)


for x in CX:
    for y in (CY[0], CY[-1]):
        column(x, y, Z1, ZC, 0.58, f'col{int(x * 10)}y{int(y * 10)}')
for y in CY[1:-1]:
    for x in (CX[0], CX[-1]):
        column(x, y, Z1, ZC, 0.58, f'col{int(x * 10)}y{int(y * 10)}')
for a, b in zip(CX, CX[1:]):                      # the front: lattice doors, the end bays windows over a low wall
    end = a == CX[0] or b == CX[-1]
    K.box('red', a + 0.5, -10.6, b - 0.5, -10.3, Z1, Z1 + (3.2 if end else 0.45))
    K.box('lattice', a + 0.5, -10.5, b - 0.5, -10.3, Z1 + (3.2 if end else 0.45), ZC - 1.4)
    K.box('red', a + 0.5, -10.6, b - 0.5, -10.3, ZC - 1.4, ZC - 1.0)
    K.box('lattice', a + 0.5, -10.5, b - 0.5, -10.3, ZC - 1.0, ZC)
    if not end:
        K.box('red', (a + b) / 2 - 0.08, -10.62, (a + b) / 2 + 0.08, -10.45, Z1 + 0.45, ZC - 1.4)
for s in (-1, 1):                                 # red walls round the sides and back
    K.box('red', s * 23.3, -10.5, s * 22.7, 10.5, Z1, ZC)
    K.box('marble', s * 23.45, -10.3, s * 22.9, 10.3, Z1, Z1 + 0.9)
K.box('red', -23.0, 10.2, 23.0, 10.8, Z1, ZC)
K.box('marble', -22.8, 10.35, 22.8, 10.95, Z1, Z1 + 0.9)
K.box('red', -22.7, -10.3, 22.7, 10.2, Z1, ZC)
OUT = [(-22.4, -9.9), (22.4, -9.9), (22.4, 9.9), (-22.4, 9.9)]
K.band('blue', OUT, ZC, ZC + 0.55, 1.15)
K.band('green', OUT, ZC + 0.55, ZC + 1.05, 1.25)


def brackets(x0, y0, x1, y1, z, nx, ny, step=1.55):
    """A row of bracket sets along a wall facing (nx, ny), standing from z: block, arm and cap, green and blue."""
    n = max(1, round(math.hypot(x1 - x0, y1 - y0) / step))
    for j in range(n + 1):
        x, y = x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n
        for k, (w, d, h) in enumerate(((0.5, 0.5, 0.3), (1.0, 0.7, 0.3), (1.4, 0.95, 0.35))):
            role = ('green', 'blue', 'green')[k]
            zz = z + (0.0, 0.3, 0.6)[k]
            if ny:
                K.box(role, x - w / 2, y - ny * 0.3, x + w / 2, y + ny * (d - 0.3), zz, zz + h)
            else:
                K.box(role, x - nx * 0.3, y - w / 2, x + nx * (d - 0.3), y + w / 2, zz, zz + h)


brackets(-23.4, -11.2, 23.4, -11.2, ZC + 1.05, 0.0, -1.0)
brackets(-23.4, 11.2, 23.4, 11.2, ZC + 1.05, 0.0, 1.0)
for s in (-1, 1):
    brackets(s * 23.75, -9.7, s * 23.75, 9.7, ZC + 1.05, s, 0.0)
K.box('red', -22.6, -10.0, 22.6, 10.0, ZC, ZC + 2.0)
K.east_roof('lowerRoof', M['mtTile'], 0.0, 0.0, ZC + 2.0, 53.5, 28.5, 25.0, 3.6, 1.1, roll_step=1.3, roll_r=0.2, ridge_h=0.8)
K.box('red', -18.9, -6.7, 18.9, 6.7, ZC + 2.0, ZU)
for x in CX[1:-1]:
    for y in (-6.7, 6.7):
        column(x, y, ZC + 2.4, ZU, 0.45, f'upCol{int(x * 10)}y{int(y * 10)}')
for s in (-1, 1):
    column(s * 18.9, 0.0, ZC + 2.4, ZU, 0.45, f'upColSide{s + 1}')
for a, b in zip(CX[1:-1], CX[2:-1]):
    K.box('lattice', a + 0.45, -6.85, b - 0.45, -6.7, ZC + 4.1, ZU - 0.4)
UP = [(-18.6, -6.4), (18.6, -6.4), (18.6, 6.4), (-18.6, 6.4)]
K.band('blue', UP, ZU, ZU + 0.5, 0.9)
K.band('green', UP, ZU + 0.5, ZU + 0.95, 1.0)
brackets(-19.4, -7.6, 19.4, -7.6, ZU + 0.95, 0.0, -1.0, 1.45)
brackets(-19.4, 7.6, 19.4, 7.6, ZU + 0.95, 0.0, 1.0, 1.45)
for s in (-1, 1):
    brackets(s * 19.7, -6.6, s * 19.7, 6.6, ZU + 0.95, s, 0.0, 1.45)
K.box('red', -18.6, -6.4, 18.6, 6.4, ZU, ZU + 1.95)
K.east_roof('upperRoof', M['mtTile'], 0.0, 0.0, ZU + 1.95, 46.0, 21.5, 24.0, 6.0, 1.4, roll_step=1.3, roll_r=0.22, ridge_h=1.5, ends='chiwen',
            ends_mat=M['mtTile'])
K.box('gold', -1.35, -7.75, 1.35, -7.5, ZU - 1.0, ZU + 1.9)           # the name board
K.box('blue', -1.1, -7.85, 1.1, -7.7, ZU - 0.8, ZU + 1.7)
for k in range(3):
    K.box('gold', -0.35, -7.9, 0.35, -7.8, ZU + 1.05 - 0.6 * k, ZU + 1.4 - 0.6 * k)

# ------------------------------------------------------------------ the square walled platform and the Soul Tower on it
FY0, FY1, FZ = 34.0, 52.0, 11.0
K.box('marble', -12.25, FY0 - 0.25, 12.25, FY1 + 0.25, -0.2, 0.9)
K.box('brick', -12.0, FY0, 12.0, FY1, 0.85, FZ)
K.box('brick', -12.2, FY0 - 0.2, 12.2, FY1 + 0.2, FZ - 0.05, FZ + 0.25)
K.merlons([(-11.9, FY0 + 0.1), (11.9, FY0 + 0.1), (11.9, FY1 - 0.1), (-11.9, FY1 - 0.1)], FZ + 0.25, True, 0.9, 1.2, 1.8, 0.55, 'brick')
K.opening('dark', 0.0, FY0, 0.0, 4.6, 6.4, 0.0, -1.0, 'round', 0.3)
K.relief('marble', 0.0, FY0, 0.0, -1.0, -0.05, 0.18, K.arch_band(5.6, 6.9, 4.6, 6.4, 'round'))
K.box('marble', -7.4, 36.1, 7.4, 49.9, FZ + 0.25, FZ + 1.0)
K.box('red', -7.0, 36.5, 7.0, 49.5, FZ + 1.0, 18.4)
TY = 43.0
for nx, ny, x, y in ((0.0, -1.0, 0.0, 36.5), (-1.0, 0.0, -7.0, TY), (1.0, 0.0, 7.0, TY)):
    K.opening('dark', x, y, FZ + 1.0, 2.8, 4.2, nx, ny, 'round', 0.3)
    K.relief('marble', x, y, nx, ny, -0.05, 0.16, K.arch_band(3.6, 4.6, 2.8, 4.2, 'round'))
    K.relief('marble', x, y, nx, ny, -0.05, 0.12, [(-2.4, FZ + 1.0), (2.4, FZ + 1.0), (2.4, FZ + 1.3), (-2.4, FZ + 1.3)])
TO = [(-6.8, 36.7), (6.8, 36.7), (6.8, 49.3), (-6.8, 49.3)]
K.band('blue', TO, 17.6, 18.2, 0.45)
K.band('green', TO, 18.2, 18.6, 0.55)
brackets(-7.3, 36.0, 7.3, 36.0, 18.6, 0.0, -1.0, 1.25)
brackets(-7.3, 50.0, 7.3, 50.0, 18.6, 0.0, 1.0, 1.25)
for s in (-1, 1):
    brackets(s * 7.5, 36.7, s * 7.5, 49.3, 18.6, s, 0.0, 1.25)
K.box('red', -6.8, 36.7, 6.8, 49.3, 18.4, 19.55)
K.east_roof('towerLower', M['mtTile'], 0.0, TY, 19.55, 17.5, 17.5, 2.0, 2.4, 0.7, roll_step=1.2, roll_r=0.18, ridge_h=0.6)
K.box('red', -5.2, TY - 4.7, 5.2, TY + 4.7, 19.55, 22.5)
TU = [(-5.0, TY - 4.5), (5.0, TY - 4.5), (5.0, TY + 4.5), (-5.0, TY + 4.5)]
K.band('blue', TU, 22.5, 22.9, 0.5)
brackets(-5.6, TY - 5.3, 5.6, TY - 5.3, 22.9, 0.0, -1.0, 1.2)
for s in (-1, 1):
    brackets(s * 5.6, TY - 4.4, s * 5.6, TY + 4.4, 22.9, s, 0.0, 1.2)
K.box('red', -5.0, TY - 4.5, 5.0, TY + 4.5, 22.5, 23.85)
K.east_roof('towerUpper', M['mtTile'], 0.0, TY, 23.85, 15.0, 15.0, 7.0, 5.0, 0.9, roll_step=1.2, roll_r=0.2, ridge_h=1.1, ends='chiwen', ends_mat=M['mtTile'],
            gable=0.45, gable_mat=M['mtRed'])
K.box('gold', -1.0, TY - 5.05, 1.0, TY - 4.85, 19.9, 22.3)              # the tower's name board
K.box('blue', -0.8, TY - 5.15, 0.8, TY - 5.0, 20.1, 22.1)

# the round wall of the burial mound, from the platform's sides back to the tile's edge
for s in (-1, 1):
    a = math.radians(33.0)
    while a < math.radians(56.0):
        b = a + math.radians(3.0)
        p0 = (MX + s * MR * math.sin(a), MY - MR * math.cos(a))
        p1 = (MX + s * MR * math.sin(b), MY - MR * math.cos(b))
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        K.turned_box('brick', mx, my, math.hypot(p1[0] - p0[0], p1[1] - p0[1]) + 0.05, 1.4, 0.0, 7.0, ang)
        K.turned_box('brick', mx, my, 0.55, 0.5, 7.0, 8.0, ang)
        a = b


# ------------------------------------------------------------------ old pines and cypresses, visitors
def pine(x, y, h, seed, k):
    """An old pine: a leaning trunk and flat layers of needles; k its spread."""
    lr = random.Random(seed)
    z = H(x, y)
    top = (x + lr.uniform(-0.8, 0.8) * k, y + lr.uniform(-0.8, 0.8) * k, z + h)
    tube(f'pineTrunk{seed}', M['trunk'], [PL.p(x, y, z - 0.3), PL.p(*top)], 0.45 * k * S)
    for j in range(5):
        a = lr.uniform(0.0, 2 * math.pi)
        r = lr.uniform(1.2, 2.2) * k
        K.blob('pine', top[0] + r * math.cos(a), top[1] + r * math.sin(a), z + h * (0.55 + 0.1 * j), (2.6 - 0.3 * j) * k, 0.45)
    K.blob('pine', top[0], top[1], top[2] + 0.5, 2.0 * k, 0.5)


def cypress(x, y, h, seed, k):
    z = H(x, y)
    tube(f'cypTrunk{seed}', M['trunk'], [PL.p(x, y, z - 0.3), PL.p(x, y, z + h * 0.4)], 0.4 * k * S)
    for j in range(4):
        K.blob('leaf', x, y, z + h * (0.4 + 0.15 * j), (2.3 - 0.4 * j) * k, 1.3)


for k, (x, y, h, sc) in enumerate(((35.0, -8.0, 15.0, 1.25), (36.5, 7.0, 16.0, 1.2), (34.0, 21.0, 15.0, 1.25), (29.0, 30.0, 14.0, 1.2), (-30.0, 30.0, 15.0, 1.25),
                                   (-22.0, 40.0, 15.0, 1.2), (22.0, 40.0, 15.0, 1.25), (-11.0, 52.5, 10.0, 0.9), (10.0, 53.0, 10.0, 0.9), (2.0, 55.0, 11.0, 0.8),
                                   (-4.0, 54.5, 10.0, 0.9))):
    (pine if k % 2 == 0 else cypress)(x, y, h, k, sc)


def furnace(x, y, name):
    """The glazed burner where the silk offerings were burnt: green tiled walls with an arched mouth and a little yellow hip-and-gable roof."""
    K.box('marble', x - 2.3, y - 1.8, x + 2.3, y + 1.8, -0.2, 0.55)
    K.box('green', x - 1.8, y - 1.3, x + 1.8, y + 1.3, 0.55, 3.3)
    K.box('blue', x - 1.95, y - 1.45, x + 1.95, y + 1.45, 0.55, 0.85)
    K.opening('dark', x, y - 1.3, 0.95, 1.3, 1.6, 0.0, -1.0, 'round', 0.2)
    K.box('blue', x - 1.95, y - 1.45, x + 1.95, y + 1.45, 3.0, 3.35)
    K.east_roof(name, M['mtTile'], x, y, 3.35, 4.9, 3.9, 2.2, 1.7, 0.35, roll_step=0.9, roll_r=0.12, ridge_h=0.4, gable=0.5, gable_mat=M['mtGreen'])


furnace(-22.0, -27.0, 'furnaceRoofW')
furnace(22.0, -27.0, 'furnaceRoofE')

spots = [(-9.0, -15.5), (4.0, -14.8), (14.0, -16.0), (-8.0, -24.5), (8.0, -28.0), (-14.0, -27.0), (20.0, -25.0), (-20.0, -15.0), (0.0, -30.0)]
K.people([(x, y, Z1 if y > -17.0 else (TIERS[1][3] if y > -19.8 else (TIERS[0][3] if y > -22.6 else H(x, y)))) for x, y in spots], PL.people_scale(1.4), seed=1424)

K.build({'marble': M['mtMarble'], 'carve': M['mtCarve'], 'red': M['mtRed'], 'lattice': M['mtLattice'], 'blue': M['mtBlue'], 'green': M['mtGreen'],
         'gold': M['mtGold'], 'brick': M['mtBrick'], 'dark': M['mtDark'], 'pine': M['mtPine'], 'leaf': M['mtLeaf']})
render('ming-tombs')
