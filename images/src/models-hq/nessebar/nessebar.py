# Nessebar, Bulgaria, in the high-quality look (hq.py, parts.py), laid out in metres: the Church of Christ
# Pantocrator, the best kept of the old town's medieval churches. Its walls of white stone striped with
# bands of red brick; down its long sides the tall blind arches framed in brick, the round green and
# yellow ceramic discs between them; the cross arms' gables rising over the middle, the dome on its
# eight-sided drum of arched windows; the three apses at the east end under their half-cone roofs; the
# narthex at the west end and the square bell tower over it, its belfry arches and pyramid roof; red
# tiled roofs over all. The little square round it, paved, with plane trees and people.
# The town's houses are left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P nessebar.py -- nessebar-1024.png 1024 nessebar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5301)
PL = Plan(0.088, origin=(0.7, 1.0))
S = PL.S
M['nsStone'] = material('nsStone', '#e2d6bd', 0.85, vary='#d3c5a8', vary_scale=30, bump=0.35, bump_scale=300)
M['nsBrick'] = banded(material('nsBrick', '#86392a', 0.85, vary='#763224', vary_scale=40, bump=0.3, bump_scale=300), 'Z', 1.0 / (0.12 * S), strength=0.25)
M['nsNiche'] = material('nsNiche', '#c9b896', 0.9, vary='#bba985', vary_scale=30, bump=0.3, bump_scale=300)
M['nsTile'] = banded(material('nsTile', '#b9603f', 0.7, vary='#a85536', vary_scale=20, bump=0.2, bump_scale=200), 'Z', 1.0 / (0.25 * S), strength=0.3)
M['nsGreen'] = material('nsGreen', '#3f8a6a', 0.35, vary='#357a5c', vary_scale=20)
M['nsYellow'] = material('nsYellow', '#d6a842', 0.35, vary='#c8983a', vary_scale=20)
M['nsPave'] = material('nsPave', '#cdbfa6', 0.9, vary='#b9aa90', vary_scale=8, bump=0.5, bump_scale=500)
M['nsLawn'] = material('nsLawn', '#8aae55', 0.9, vary='#7ca04a', vary_scale=6, bump=0.3, bump_scale=400)
M['nsWall'] = material('nsWall', '#d8cdb6', 0.88, vary='#c8bca2', vary_scale=20, bump=0.4, bump_scale=300)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def g(x, y):
    """Metres: the square level round the church, the lawn behind rising a little."""
    return 0.3 + 0.5 * smooth((y - 9.0) / 6.0)


def H(x, y):
    return g(x / S + PL.ox, y / S + PL.oy) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    return 1 if my > 9.5 or (mx < -11.5 and my > 3.0) else 0


land = ground_tile(H, [M['nsPave'], M['nsLawn']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
Z0 = 0.3

# ------------------------------------------------------------------ the walls: naos, narthex, the cross arms
NAOS = (-6.0, -4.0, 6.0, 4.0)
NARTHEX = (6.0, -4.0, 10.4, 4.0)
ZE = 8.0
K.box('stone', -6.0, -4.0, 10.4, 4.0, Z0 - 0.4, Z0 + ZE)
CX0, CX1, ZC = -2.6, 2.6, 10.2
K.box('stone', CX0, -4.4, CX1, 4.4, Z0 - 0.4, Z0 + ZC)
for x0, y0, x1, y1, top in ((-6.0, -4.0, 10.4, 4.0, ZE), (CX0, -4.4, CX1, 4.4, ZC)):
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    z = 1.2
    while z < top - 0.4:
        K.band('brick', out, Z0 + z, Z0 + z + 0.42, 0.05)
        z += 1.15
    K.band('brick', out, Z0 + top - 0.35, Z0 + top + 0.05, 0.22)
    K.band('stone', out, Z0 - 0.4, Z0 + 0.5, 0.2)

# ------------------------------------------------------------------ the blind arches down the long sides, the discs between them
ARCH_X = [-5.0, -3.7, 3.7, 5.0, 7.1, 9.3]
for sy in (-1, 1):
    y = sy * 4.0
    for k, x in enumerate(ARCH_X):
        w = 1.0 if abs(x) < 6.0 else 1.5
        K.opening('brick', x, y, Z0 + 0.9, w + 0.5, 6.4, 0.0, float(sy), 'round', 0.22)
        K.opening('niche', x, y, Z0 + 0.9, w, 6.0, 0.0, float(sy), 'round', 0.28)
        if k in (1, 4):
            K.opening('glass', x, y, Z0 + 3.6, 0.5, 1.5, 0.0, float(sy), 'round', 0.34)
        if k < len(ARCH_X) - 1 and abs(ARCH_X[k + 1] - x) < 2.5:
            xm = (x + ARCH_X[k + 1]) / 2
            K.opening('green' if k % 2 else 'yellow', xm, y, Z0 + 7.25, 0.45, 0.45, 0.0, float(sy), 'round', 0.3)
    # the cross arm's gable end: its tall arched window, the discs round it
    y = sy * 4.4
    K.opening('brick', 0.0, y, Z0 + 0.9, 3.4, 8.4, 0.0, float(sy), 'round', 0.22)
    K.opening('niche', 0.0, y, Z0 + 0.9, 2.8, 8.0, 0.0, float(sy), 'round', 0.28)
    K.opening('glass', 0.0, y, Z0 + 4.4, 0.9, 2.8, 0.0, float(sy), 'round', 0.34)
    for u, z in ((-1.85, 9.6), (1.85, 9.6), (-1.95, 7.6), (1.95, 7.6)):
        K.opening('yellow' if z > 9 else 'green', u, y, Z0 + z, 0.42, 0.42, 0.0, float(sy), 'round', 0.3)

# ------------------------------------------------------------------ the roofs: the long gable, the cross arms' gable, the narthex
K.prism_x('tile', -6.5, 10.9, [(-4.5, Z0 + ZE - 0.1), (4.5, Z0 + ZE - 0.1), (4.5, Z0 + ZE + 0.15), (0.0, Z0 + ZE + 2.2), (-4.5, Z0 + ZE + 0.15)])
K.prism_y('stone', -4.4, 4.4, [(CX0, Z0 + ZC - 0.05), (CX1, Z0 + ZC - 0.05), (0.0, Z0 + ZC + 1.7)])
K.prism_y('tile', -4.8, 4.8, [(CX0 - 0.45, Z0 + ZC - 0.1), (CX1 + 0.45, Z0 + ZC - 0.1), (CX1 + 0.45, Z0 + ZC + 0.15), (0.0, Z0 + ZC + 2.0), (CX0 - 0.45, Z0 + ZC + 0.15)])
for sy in (-1, 1):
    K.opening('green', 0.0, sy * 4.4, Z0 + ZC + 0.4, 0.5, 0.5, 0.0, float(sy), 'round', 0.3)

# ------------------------------------------------------------------ the dome on its eight-sided drum
ZD = Z0 + ZC + 1.2
DR, DH = 2.3, 3.6
lathe('drum', M['nsStone'], [(DR * S, 0.0), (DR * S, DH * S), (0.0, DH * S)], PL.p(0.0, 0.0, ZD), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    c, s_ = math.cos(a), math.sin(a)
    rr = DR * math.cos(math.pi / 8)
    K.opening('brick', rr * c, rr * s_, ZD + 0.5, 1.3, 2.6, c, s_, 'round', 0.22)
    K.opening('glass', rr * c, rr * s_, ZD + 0.8, 0.7, 2.0, c, s_, 'round', 0.3)
lathe('drumBand', M['nsBrick'], [((DR + 0.25) * S, 0.0), ((DR + 0.25) * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(0.0, 0.0, ZD + DH - 0.1), segs=8)
prof = [((DR + 0.35) * math.cos(t * math.pi / 2) ** 0.8, DH + 0.3 + 1.9 * math.sin(t * math.pi / 2)) for t in [k / 10 for k in range(11)]]
lathe('dome', M['nsTile'], [(r * S, z * S) for r, z in prof], PL.p(0.0, 0.0, ZD), segs=48, smooth=True)
K.spire(0.0, 0.0, ZD + DH + 2.15, 0.12, 0.6, M['iron'], sides=6, finial='cross', finial_mat=M['iron'])

# ------------------------------------------------------------------ the three apses at the east end
K.apse(-6.0, 0.0, 2.7, 6.6, 1.6, 180.0, wall='stone', roof='tile', trim='brick', recess='niche', sides=5, windows=(0.0,), plinth=0.5)
for sy in (-1, 1):
    K.apse(-6.0, sy * 2.95, 0.85, 5.2, 0.9, 180.0, wall='stone', roof='tile', trim='brick', recess='niche', sides=0, plinth=0.5)

# ------------------------------------------------------------------ the bell tower over the narthex
TX0, TX1, TY = 6.6, 10.4, 1.9
ZT0, ZT1 = Z0 + ZE, Z0 + 17.2
K.box('stone', TX0, -TY, TX1, TY, ZT0 - 0.5, ZT1)
tout = [(TX0, -TY), (TX1, -TY), (TX1, TY), (TX0, TY)]
for z in (ZT0 + 1.2, ZT0 + 2.6, ZT0 + 4.0):
    K.band('brick', tout, z, z + 0.4, 0.05)
K.band('brick', tout, ZT0 + 4.9, ZT0 + 5.3, 0.25)
K.band('brick', tout, ZT1 - 0.4, ZT1, 0.3)
tc = ((TX0 + TX1) / 2, 0.0)
for nx, ny, half in ((0, -1, TY), (0, 1, TY), (-1, 0, (TX1 - TX0) / 2), (1, 0, (TX1 - TX0) / 2)):
    for u in (-0.85, 0.85):
        x, y = tc[0] + nx * half - ny * u, tc[1] + ny * half + nx * u
        K.opening('brick', x, y, ZT0 + 5.6, 1.3, 2.8, float(nx), float(ny), 'round', 0.22)
        K.opening('shade', x, y, ZT0 + 5.75, 0.95, 2.45, float(nx), float(ny), 'round', 0.3)
    x, y = tc[0] + nx * half, tc[1] + ny * half
    K.opening('niche', x, y, ZT0 + 1.6, 1.0, 2.2, float(nx), float(ny), 'round', 0.26)
    K.opening('green', x, y, ZT0 + 4.35, 0.42, 0.42, float(nx), float(ny), 'round', 0.3)
K.hip('tile', TX0 - 0.35, -TY - 0.35, TX1 + 0.35, TY + 0.35, ZT1, 2.4, over=0.0)
K.spire((TX0 + TX1) / 2, 0.0, ZT1 + 2.3, 0.1, 0.5, M['iron'], sides=6, finial='cross', finial_mat=M['iron'])
K.opening('door', 10.4, 0.0, Z0 + 0.1, 1.5, 2.6, 1.0, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ the square: trees, people
for k, (x, y) in enumerate(((-11.0, 7.0), (11.8, 7.2), (3.0, 11.5), (-5.5, 11.0))):
    if PL.r(x, y) < PL.reach - 3.0:
        bx, by = PL.xy(x, y)
        h = rng.uniform(6.0, 7.2)
        tree(f'tree{k}', bx, by, h=h * S, r=h * 0.42 * S, z=G + (g(x, y) - 0.2) * S)
K.people([(rng.uniform(-6.0, 11.0), rng.uniform(-10.0, -6.0), Z0) for _ in range(6)],
         PL.people_scale(), seed=5301)

K.build({'stone': M['nsStone'], 'brick': M['nsBrick'], 'niche': M['nsNiche'], 'tile': M['nsTile'], 'green': M['nsGreen'], 'yellow': M['nsYellow'],
         'glass': M['glass'], 'shade': M['shadow'], 'door': M['door'], 'lowwall': M['nsWall'], 'recess': M['nsNiche'], 'trim': M['nsBrick'], 'dark': M['shadow']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('nessebar')
