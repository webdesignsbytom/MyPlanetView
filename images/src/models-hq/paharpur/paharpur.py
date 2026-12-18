# Paharpur in the high-quality look (hq.py, parts.py), laid out in metres: Somapura Mahavihara in
# Bangladesh, the great Buddhist monastery of the Pala kings. In the middle of its courtyard the temple's
# ruin rising in three terraces, each cross-shaped with its corners stepped, its walls banded with rows of
# terracotta plaques and cornices, parapets round the walks on each terrace, the great stair up its northern
# arm, and the ruined shrine on top; round it the square of monks' cells in red brick, their walls standing
# a little way up, the gateway in the middle of the front; votive stupas' bases in the courtyard, the lawn,
# the brick path, a few trees and people. The square is drawn much smaller than it is round the temple.
# Run: blender -b --factory-startup -P paharpur.py -- paharpur-1024.png 1024 paharpur.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(781)
PL = Plan(0.0262, origin=(0.0, 0.0))
S = PL.S
M['phBrick'] = cavity(masonry('phBrick', '#a8553b', '#8c7b6c', scale=200, rough=0.88, vary='#8f4630'), 0.03, 0.4)
M['phBrickOld'] = cavity(masonry('phBrickOld', '#94503a', '#7e6f62', scale=200, rough=0.9, vary='#6e3f30'), 0.03, 0.4)
M['phPlaque'] = cavity(masonry('phPlaque', '#c0714c', '#7d5a46', scale=55, rough=0.85, vary='#a95f3f'), 0.03, 0.4)
M['phPath'] = masonry('phPath', '#b56a4d', '#9a8c7d', scale=120, rough=0.9, vary='#a25d42')
M['phLeaf'] = material('phLeaf', '#3f7d34', 0.8, vary='#356d2b', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def cross(a, e, st):
    """A cross-shaped outline about the middle: arms a either side of the axes reaching e, each re-entrant
    corner stepped out twice by st."""
    quad = [(e, a), (a + 2 * st, a), (a + 2 * st, a + st), (a + st, a + st), (a + st, a + 2 * st), (a, a + 2 * st), (a, e)]
    pts = []
    for r in range(4):
        c, s_ = round(math.cos(r * math.pi / 2)), round(math.sin(r * math.pi / 2))
        pts += [(c * x - s_ * y, s_ * x + c * y) for x, y in quad]
    return pts


# ------------------------------------------------------------------ the temple: three cross-shaped terraces, the stair, the shrine
TERRACES = [(15.0, 27.0, 3.0, 0.0, 5.2), (11.0, 20.0, 2.5, 5.2, 10.2), (7.5, 13.5, 2.0, 10.2, 15.0)]
for i, (a, e, st, z0, z1) in enumerate(TERRACES):
    out = cross(a, e, st)
    K.solid('brick', out, z0 - (0.2 if i == 0 else 0.05), z1)
    for zb in ((z0 + 1.1, z0 + 2.2), (z0 + 2.9, z0 + 3.7)) if i < 2 else ((z0 + 1.2, z0 + 2.2),):
        K.band('plaque', out, zb[0], zb[1], 0.12)                                                  # the rows of terracotta plaques
    K.band('brickOld', out, z1 - 0.7, z1 - 0.25, 0.3)                                              # the cornice
    K.band('brickOld', out, z1 - 0.25, z1, 0.5)
    K.band('brick', offset_outline(out, -0.9), z1 - 0.05, z1 + 1.1, 0.5)                           # the parapet round the walk on top
K.solid('brickOld', [(-4.5, -4.5), (4.5, -4.5), (4.5, 4.5), (-4.5, 4.5)], 15.0 - 0.05, 15.4)
for k, (x0, y0, x1, y1, h) in enumerate(((-4.5, -4.5, 4.5, -3.0, 4.6), (3.0, -3.0, 4.5, 4.5, 3.4), (-4.5, 3.0, 3.0, 4.5, 4.9), (-4.5, -3.0, -3.0, 3.0, 3.9))):
    K.box('brickOld', x0, y0, x1, y1, 15.35, 15.4 + h)                                             # the shrine's broken walls
    for j in range(3):
        u = (j + 0.5) / 3
        bx, by = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        K.box('brickOld', bx - 0.6, by - 0.6, bx + 0.6, by + 0.6, 15.4 + h - 0.05, 15.4 + h + rng.uniform(0.3, 1.2))
K.opening('dark', 0.0, -4.5, 15.4, 1.6, 2.8, 0.0, -1.0, 'rect', 0.2)
prof = [(-27.0 - 9.0, -0.2)]                                                                       # the stair up the northern arm, drawn at the front
for j in range(13):
    prof += [(-27.0 - 9.0 + 9.0 * j / 13, 5.2 * j / 13), (-27.0 - 9.0 + 9.0 * (j + 1) / 13, 5.2 * j / 13)]
prof += [(-26.8, 5.2), (-26.8, -0.2)]
prof = [p for k, p in enumerate(prof) if k == 0 or p != prof[k - 1]]
K.prism_x('brick', -4.5, 4.5, prof)
for sx in (-1, 1):                                                                                 # its side walls, sloping with it
    x0, x1 = sorted((sx * 4.45, sx * 5.4))
    K.prism_x('brickOld', x0, x1, [(-36.6, -0.2), (-26.8, -0.2), (-26.8, 6.0), (-36.6, 0.8)])

# ------------------------------------------------------------------ the square of monks' cells, its gateway
Q, QD = 40.0, 8.0                                                                                   # the cells' outer half width, their depth
CELL = 4.0
for e, (nx, ny) in enumerate(((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))):
    tx, ty = -ny, nx
    n = int(2 * Q / CELL)
    for k in range(n):
        u0, u1 = -Q + CELL * k - 0.02, -Q + CELL * (k + 1) + 0.02
        um = (u0 + u1) / 2
        if PL.r(nx * Q + tx * um, ny * Q + ty * um) > PL.reach - 1.2:
            continue
        if e == 0 and abs(um) < 8.0:
            continue
        h_out, h_in, h_part = rng.uniform(2.0, 3.2), rng.uniform(1.2, 2.4), rng.uniform(1.0, 2.2)
        for (d0, d1, h) in ((Q - 0.9, Q, h_out), (Q - QD, Q - QD + 0.8, h_in)):
            pts = [(nx * d + tx * u, ny * d + ty * u) for d, u in ((d0, u0), (d1, u0), (d1, u1), (d0, u1))]
            K.solid('brickOld' if k % 3 == 0 else 'brick', pts, -0.2, h)
        if not (Q - QD < abs(um) < Q):                                                             # a partition between this cell and the next
            pts = [(nx * d + tx * u, ny * d + ty * u) for d, u in ((Q - QD + 0.7, u1 - 0.42), (Q - 0.8, u1 - 0.42), (Q - 0.8, u1 + 0.38), (Q - QD + 0.7, u1 + 0.38))]
            K.solid('brick', pts, -0.2, h_part)
K.box('brick', -8.0, -Q - 2.0, -4.0, -Q + QD, -0.2, 4.6)                                           # the gateway's two halls either side of the passage
K.box('brick', 4.0, -Q - 2.0, 8.0, -Q + QD, -0.2, 4.6)
for x in (-6.0, 6.0):
    K.band('brickOld', [(x - 2.0, -Q - 2.0), (x + 2.0, -Q - 2.0), (x + 2.0, -Q + QD), (x - 2.0, -Q + QD)], 4.0, 4.6, 0.3)
for x in (-2.6, 0.0, 2.6):
    for y in (-Q - 1.0, -Q + 3.0, -Q + 7.0):
        K.box('brickOld', x - 0.5, y - 0.5, x + 0.5, y + 0.5, -0.2, 0.6)                           # the bases of its pillars

# ------------------------------------------------------------------ the path, votive stupas, trees, people
slab('path', M['phPath'], [PL.xy(x, y) for x, y in ((-3.0, -Q - 2.0), (3.0, -Q - 2.0), (3.0, -36.0), (-3.0, -36.0))], G - 0.003, G + 0.0008,
     margin=0.006, ground=False)
for (x, y) in ((-14.0, -28.0), (14.0, -28.0), (-28.0, -14.0), (28.0, -16.0), (-22.0, 22.0)):
    K.box('brickOld', x - 1.6, y - 1.6, x + 1.6, y + 1.6, -0.2, 0.9)
    lathe(f'stupaBase{x}{y}', M['phBrickOld'], [(1.2 * S, 0.0), (1.2 * S, 0.8 * S), (0.6 * S, 1.6 * S), (0.0, 1.7 * S)], PL.p(x, y, 0.85), segs=20, smooth=True)
LEAVES = []
for k, (x, y) in enumerate(((-30.0, 26.0), (26.0, 28.0), (31.0, -4.0))):
    tube(f'treeTrunk{k}', M['trunk'], [PL.p(x, y, 0.0), PL.p(x + 0.4, y, 3.5), PL.p(x - 0.3, y + 0.3, 6.0)], 0.4 * S)
    for j in range(16):
        a = rng.uniform(0.0, 6.283)
        d = rng.uniform(0.0, 3.0)
        LEAVES.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), 6.5 + rng.uniform(-1.2, 1.6)).to_tuple(), rng.uniform(1.4, 2.0) * S, 0.8))
blob_cloud('trees', M['phLeaf'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-2.5, 2.5), rng.uniform(-44.0, -37.0)) for _ in range(3)] + [(rng.uniform(-14.0, 14.0), rng.uniform(-34.0, -30.0)) for _ in range(3)],
         PL.people_scale(), seed=781)

K.build({'brick': M['phBrick'], 'brickOld': M['phBrickOld'], 'plaque': M['phPlaque'], 'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('paharpur')
