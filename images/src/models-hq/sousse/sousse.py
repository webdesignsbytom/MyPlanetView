# The Medina of Sousse, Tunisia, in the high-quality look (hq.py, parts.py), laid out in metres: the
# Ribat standing for it, the eighth-century fortress-monastery of ochre sandstone ashlar. Its square
# walls with their slits and crenellations, round towers at three corners and half-round towers
# mid-wall; at the south-east corner the nador, the tall round watchtower on its square base, its
# banded shaft lit by slits and crowned with merlons; the gate tower on the south front, its horseshoe
# arch between two marble columns and the slot over it, the little dome over the entrance; inside, the
# courtyard ringed by the two storeys of arcaded cells; the paved square round it, palms, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P sousse.py -- sousse-1024.png 1024 sousse.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(821)
PL = Plan(0.044, origin=(0.0, -1.0))
S = PL.S

M['srStone'] = cavity(ashlar('srStone', '#d4b688', '#c9ac80', '#cba97a', 2.2, 0.75, S), 0.03, 0.7)
M['srPave'] = ashlar('srPave', '#cdbfa4', '#a69a82', '#c2b59a', 0.9, 0.6, S)
M['srCourt'] = ashlar('srCourt', '#dccfb3', '#b5a98f', '#d1c4a8', 0.8, 0.8, S)
M['srMarble'] = cavity(material('srMarble', '#efebe3', 0.5, vary='#e3ded4', vary_scale=16), 0.02, 0.55)
M['srShade'] = material('srShade', '#3a2f26', 0.9)
M['srLeaf'] = material('srLeaf', '#4f8a3a', 0.8, vary='#5c9a44', vary_scale=20)
M['srLawn'] = material('srLawn', '#7da452', 0.9, vary='#6f9548', vary_scale=12, bump=0.25, bump_scale=200)

W, T, HW = 19.5, 2.0, 8.5            # the walls' half-width, thickness and height
CI = 11.5                            # the courtyard's half-width
BEDS = [(-26.0, -10.0), (-26.0, 6.0), (26.0, 8.0)]


# ------------------------------------------------------------------ the ground: the paved square, the courtyard, palm beds
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X) < CI and abs(Y) < CI:
        return 1
    if any(math.hypot(X - bx, Y - by) < 2.2 for bx, by in BEDS):
        return 2
    return 0


land = ground_tile(lambda x, y: 0.0, [M['srPave'], M['srCourt'], M['srLawn']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring(x, y, r, n=16, a0=0.0):
    return [(x + r * math.cos(a0 + 2 * math.pi * k / n), y + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def tower(x, y, r, h, name):
    """A round tower: its shaft, a moulded course, a parapet of merlons, slits facing out."""
    lathe(name, M['srStone'], [(r * S, 0.0), (r * S, h * S), (0.0, h * S)], PL.p(x, y, -0.3), segs=32)
    lathe(name + 'Course', M['srStone'], [((r + 0.15) * S, 0.0), ((r + 0.15) * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(x, y, h - 1.6), segs=32)
    K.merlons(ring(x, y, r - 0.25), h - 0.3, closed=True, w=0.8, h=1.1, step=1.4, depth=0.5, role='stone')
    for k in range(3):
        a = math.atan2(y, x) + (k - 1) * 0.7
        K.opening('shade', x + r * math.cos(a), y + r * math.sin(a), 3.5 + 1.5 * k, 0.25, 1.4, math.cos(a), math.sin(a), 'rect', 0.3)


# ------------------------------------------------------------------ the walls and the cells round the courtyard
OUTL = [(-W, -W), (W, -W), (W, W), (-W, W)]
for x0, y0, x1, y1 in ((-W, -W, W, -CI), (-W, CI, W, W), (-W, -CI, -CI, CI), (CI, -CI, W, CI)):
    K.box('stone', x0, y0, x1, y1, -0.3, HW)
K.band('stone', OUTL, -0.3, 0.8, 0.25)
K.string_course('stone', OUTL, HW - 0.5, out=0.15, h=0.3)
K.merlons(OUTL, HW, closed=True, w=0.9, h=1.2, step=1.6, depth=0.6, role='stone')
for (ax, ay), (bx, by) in zip(OUTL, OUTL[1:] + OUTL[:1]):                 # slits along the walls
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    for k in range(9):
        t = (k + 0.5) / 9
        if abs(t - 0.5) > 0.08 and 0.12 < t < 0.88:
            K.opening('shade', ax + (bx - ax) * t, ay + (by - ay) * t, 3.2, 0.22, 1.3, nx, ny, 'rect', 0.3)
for (x0, y0), (x1, y1), (nx, ny) in (((-CI, -CI), (CI, -CI), (0.0, 1.0)), ((CI, CI), (-CI, CI), (0.0, -1.0)),
                                     ((-CI, CI), (-CI, -CI), (1.0, 0.0)), ((CI, -CI), (CI, CI), (-1.0, 0.0))):
    for k in range(6):                                                      # the two storeys of arcades round the courtyard
        t = (k + 0.5) / 6
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        K.opening('shade', x, y, 0.0, 2.3, 3.2, nx, ny, 'round', 0.5)
        K.opening('shade', x, y, 4.3, 2.0, 2.7, nx, ny, 'round', 0.5)
    K.parapet([(x0 + nx * 0.2, y0 + ny * 0.2), (x1 + nx * 0.2, y1 + ny * 0.2)], HW, h=0.9, spacing=1.2, role='stone')
K.string_course('stone', [(-CI, -CI), (CI, -CI), (CI, CI), (-CI, CI)], 4.0, out=-0.2, h=0.3)

# ------------------------------------------------------------------ the towers: three round corners, the half-round ones mid-wall
for k, (x, y) in enumerate(((-W, -W), (W, W), (-W, W))):
    tower(x, y, 3.1, 10.2, f'corner{k}')
for k, (x, y) in enumerate(((-W, 0.0), (W, 0.0), (0.0, W))):
    tower(x, y, 2.4, 9.6, f'mid{k}')

# ------------------------------------------------------------------ the nador on its square base at the south-east corner
NXc, NYc = W - 2.5, -W + 2.5
K.box('stone', NXc - 3.6, NYc - 3.6, NXc + 3.6, NYc + 3.6, -0.3, 10.5)
K.band('stone', [(NXc - 3.6, NYc - 3.6), (NXc + 3.6, NYc - 3.6), (NXc + 3.6, NYc + 3.6), (NXc - 3.6, NYc + 3.6)], 10.0, 10.5, 0.2)
lathe('nador', M['srStone'], [(2.9 * S, 0.0), (2.75 * S, 19.0 * S), (0.0, 19.0 * S)], PL.p(NXc, NYc, 10.5), segs=40)
for z in (15.0, 20.5, 26.0):
    lathe(f'nadorBand{z:.0f}', M['srStone'], [(3.0 * S, 0.0), (3.0 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(NXc, NYc, z), segs=40)
lathe('nadorCorbel', M['srStone'], [(2.75 * S, 0.0), (3.3 * S, 0.8 * S), (3.3 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(NXc, NYc, 29.0), segs=40)
K.merlons(ring(NXc, NYc, 3.0, 14), 30.2, closed=True, w=0.75, h=1.1, step=1.3, depth=0.45, role='stone')
for k in range(8):                                                          # the slits lighting its stair
    a = -1.2 + 0.55 * k
    z = 12.0 + 2.1 * k
    K.opening('shade', NXc + 2.8 * math.cos(a), NYc + 2.8 * math.sin(a), z, 0.25, 1.2, math.cos(a), math.sin(a), 'rect', 0.3)

# ------------------------------------------------------------------ the gate tower, its arch and columns, the dome over the entrance
GY = -W - 3.5
K.box('stone', -3.6, GY, 3.6, -W + 0.5, -0.3, 10.2)
K.band('stone', [(-3.6, GY), (3.6, GY), (3.6, -W + 0.5), (-3.6, -W + 0.5)], 9.4, 9.7, 0.15)
K.merlons([(-3.6, -W), (-3.6, GY), (3.6, GY), (3.6, -W)], 10.2, closed=False, w=0.85, h=1.1, step=1.5, depth=0.55, role='stone')
K.portal(0.0, GY, 0.0, 2.6, 4.4, 0.0, -1.0, orders=1, shape='round', frame='stone', inner='shade', door='shade')
for x in (-1.75, 1.75):
    cylinder(f'gateColumn{x:+.0f}', M['srMarble'], 0.22 * S, 3.0 * S, PL.p(x, GY - 0.35, 0.0), segs=12)
    K.box('marble', x - 0.35, GY - 0.7, x + 0.35, GY, 3.0, 3.3)
K.opening('shade', 0.0, GY, 6.6, 1.4, 0.5, 0.0, -1.0, 'rect', 0.4)
K.relief('stone', 0.0, GY, 0.0, -1.0, -0.1, 0.2, [(-2.4, 7.6), (2.4, 7.6), (2.4, 8.0), (-2.4, 8.0)])
K.dome(0.0, -W + 4.5, HW, 2.2, 2.0, M['srStone'], drum=1.2, drum_mat=M['srStone'], cornice_mat=M['srStone'], name='entranceDome')

# ------------------------------------------------------------------ palms in their beds on the square, people
for k, (x, y) in enumerate(BEDS):
    K.band('stone', [(x - 2.2, y - 2.2), (x + 2.2, y - 2.2), (x + 2.2, y + 2.2), (x - 2.2, y + 2.2)], -0.1, 0.3, 0.2)
    K.palm(x, y, rng.uniform(9.0, 11.0), 0.0, name=f'palm{k}')
spots = [(rng.uniform(-18.0, 18.0), rng.uniform(-30.0, -24.5)) for _ in range(9)] + [(rng.uniform(-9.0, 9.0), rng.uniform(-9.0, 9.0)) for _ in range(5)] \
    + [(rng.uniform(-18.0, -12.5), -W + 1.0, HW) for _ in range(2)]
K.people([s for s in spots if abs(s[0]) > 1.0 or s[1] > -W], PL.people_scale(), seed=821)
K.build({'stone': M['srStone'], 'marble': M['srMarble'], 'shade': M['srShade'], 'dark': M['srShade'], 'glass': M['srShade'], 'trim': M['srStone'],
         'palm': M['srLeaf']})

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sousse')
