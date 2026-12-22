# Cyrene, Libya, in the high-quality look (hq.py, parts.py), laid out in metres: the Sanctuary of Apollo on
# its terrace under the limestone cliff of the Jebel Akhdar. The Temple of Apollo on its three steps, the
# row of tall fluted Doric columns along its side raised again, three still carrying their architrave
# blocks, the rest of its columns broken stumps of drums, the cella's footings, fallen drums lying about;
# the long altar before its east end; the Greek propylon's four Doric columns under their beam; the cliff
# behind in its bands of rock, the Sacred Fountain's dark spring tunnel and the fountain wall with its
# niches and basin; the terrace's worn paving and dry grass, the slope falling away in front, Aleppo
# pines and cypresses on the slopes and the cliff top, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P cyrene.py -- cyrene-1024.png 1024 cyrene.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(631)
PL = Plan(0.042, origin=(2.0, 3.0))
S = PL.S

M['cyStone'] = cavity(material('cyStone', '#d9cbb0', 0.85, vary='#cbbb9d', vary_scale=10, bump=0.35, bump_scale=140), 0.03, 0.45)
M['cyBlock'] = cavity(ashlar('cyBlock', '#d6c7aa', '#b3a487', '#cbbb9d', 1.6, 0.7, S), 0.03, 0.45)
M['cyPave'] = ashlar('cyPave', '#d2c4a6', '#a99b80', '#c6b799', 1.5, 1.1, S)
M['cyRock'] = cavity(banded(material('cyRock', '#c2ad8c', 0.95, vary='#ae9978', vary_scale=6, bump=0.6, bump_scale=60), 'Z', 0.314 / (1.4 * S), strength=0.3), 0.03, 0.5)
M['cyRockDark'] = cavity(material('cyRockDark', '#a8916f', 0.95, vary='#98815f', vary_scale=6, bump=0.6, bump_scale=60), 0.03, 0.5)
M['cyGrass'] = material('cyGrass', '#b5aa6a', 0.95, vary='#a39a5c', vary_scale=10, bump=0.35, bump_scale=180)
M['cyScrub'] = material('cyScrub', '#6f7f44', 0.95, vary='#7e8c4c', vary_scale=8, bump=0.5, bump_scale=120)
M['cyWater'] = material('cyWater', '#4f8086', 0.06, vary='#5a8c90', vary_scale=4, coat=0.8)

CY = 18.0                                   # the cliff's foot
HX, HY = 14.0, 6.5                          # the temple's half-length and half-width on its top step


# ------------------------------------------------------------------ the ground: the terrace, the cliff and its top, the slope in front
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def gh(X, Y):
    foot = CY + 1.2 * math.sin(X * 0.18) + 0.6 * math.sin(X * 0.5 + 1.0)
    h = 14.0 * ease((Y - foot) / 2.6) + ease((Y - foot - 3.0) / 6.0) * (1.5 * math.sin(X * 0.3) + 1.0 * math.sin(Y * 0.5 + X * 0.2))
    h -= 7.0 * ease((-15.0 - Y) / 14.0)
    return h


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if nz < 0.55:
        return 1
    if Y > CY + 3.0:
        return 3
    if -22.0 < X < 24.0 and -12.0 < Y < 12.0:
        return 0
    return 3 if Y < -17.0 and math.sin(X * 0.6) + math.sin(Y * 0.8) > 0.2 else 2


def side(z, x, y):
    return 1 if int(z / S / 1.6) % 2 == 0 else 4


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['cyPave'], M['cyRock'], M['cyGrass'], M['cyScrub'], M['cyRockDark']], pick,
                   rings=320, segs=960, side=side, side_rows=6)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def doric(x, y, z0, h, r0, top=True):
    """A fluted Doric column with its swelling shaft (20 flutes), and if whole, the echinus and abacus."""
    bm = K.bm('stone')
    rings = []
    for t in (0.0, 0.15, 0.35, 0.55, 0.75, 0.9, 1.0):
        r = r0 * (1.0 - 0.18 * t * h / 8.5 + 0.03 * math.sin(math.pi * t))
        rings.append([bm.verts.new(PL.p(x + r * (1.0 if k % 2 == 0 else 0.92) * math.cos(math.pi * k / 20),
                                         y + r * (1.0 if k % 2 == 0 else 0.92) * math.sin(math.pi * k / 20), z0 + h * t)) for k in range(40)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(40):
            bm.faces.new((a_[k], a_[(k + 1) % 40], b_[(k + 1) % 40], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    if top:
        lathe(f'echinus{x:.0f}_{y:.0f}', M['cyStone'], [(r0 * 0.8 * S, 0.0), (r0 * 1.3 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(x, y, z0 + h), segs=24)
        K.box('stone', x - r0 * 1.35, y - r0 * 1.35, x + r0 * 1.35, y + r0 * 1.35, z0 + h + 0.5, z0 + h + 0.85)


# ------------------------------------------------------------------ the Temple of Apollo: its steps, the raised columns, the stumps, the cella
for i in range(3):
    e = 0.55 * (3 - i)
    K.box('block', -HX - e, -HY - e, HX + e, HY + e, 0.45 * i - 0.4, 0.45 * (i + 1))
SZ = 1.35
CH, CR = 8.2, 0.85
standing = {0: CH, 1: CH, 2: CH, 3: CH, 4: CH, 6: CH, 7: 3.4, 9: 1.6}
for i in range(11):
    x = -HX + 1.0 + (2 * HX - 2.0) * i / 10
    h = standing.get(i, rng.choice((0.9, 1.3, 2.1)))
    doric(x, -HY + 1.0, SZ, h, CR, top=h == CH)
    stump = rng.choice((0.0, 0.9, 1.4))
    if stump:
        doric(x, HY - 1.0, SZ, stump, CR, top=False)
for y in (-HY + 3.4, HY - 3.4):
    for x in (-HX + 1.0, HX - 1.0):
        doric(x, y, SZ, rng.choice((0.8, 1.6)), CR, top=False)
AX0 = -HX + 1.0 + (2 * HX - 2.0) * 2 / 10
AX1 = -HX + 1.0 + (2 * HX - 2.0) * 4 / 10
K.box('stone', AX0 - 1.1, -HY + 0.1, AX1 + 1.1, -HY + 1.9, SZ + CH + 0.85, SZ + CH + 2.2)
K.box('stone', AX0 - 1.1, -HY, AX1 + 1.1, -HY + 0.25, SZ + CH + 2.2, SZ + CH + 2.45)
for i in range(3):
    xa = AX0 - 1.1 + (AX1 - AX0 + 2.2) * (i + 0.5) / 3
    for dx in (-0.35, 0.35):
        K.box('stone', xa + dx - 0.12, -HY + 0.02, xa + dx + 0.12, -HY + 0.12, SZ + CH + 1.0, SZ + CH + 2.0)
for x0, y0, x1, y1 in ((-HX + 4.0, -HY + 3.6, HX - 4.0, -HY + 4.4), (-HX + 4.0, HY - 4.4, HX - 4.0, HY - 3.6), (-HX + 4.0, -HY + 3.6, -HX + 4.8, HY - 3.6),
                       (HX - 4.8, -HY + 3.6, HX - 4.0, HY - 3.6), (-HX + 8.0, -HY + 3.6, -HX + 8.8, HY - 3.6)):
    K.box('block', x0, y0, x1, y1, SZ - 0.2, SZ + rng.uniform(0.6, 1.3))
for k in range(9):                                           # fallen drums
    x, y = rng.uniform(-HX, HX + 8.0), rng.choice((rng.uniform(-11.0, -9.0), rng.uniform(8.5, 11.0)))
    a = rng.uniform(0.0, math.pi)
    p0, p1 = PL.p(x - 0.7 * math.cos(a), y - 0.7 * math.sin(a), 0.8), PL.p(x + 0.7 * math.cos(a), y + 0.7 * math.sin(a), 0.8)
    bar(f'drum{k}', M['cyStone'], p0, p1, 1.6 * S, bevel=0.1 * S)

# ------------------------------------------------------------------ the altar before the east end, the propylon
K.box('block', HX + 4.0, -4.5, HX + 6.5, 4.5, -0.2, 1.6)
K.box('stone', HX + 3.8, -4.7, HX + 6.7, 4.7, 1.6, 1.85)
for y in (-3.0, 0.0, 3.0):
    K.opening('shade', HX + 4.0, y, 0.4, 1.2, 0.7, -1.0, 0.0, 'rect', 0.2)
PX, PY = -18.0, -9.0
K.box('block', PX - 5.0, PY - 1.5, PX + 5.0, PY + 1.5, -0.3, 0.5)
for x in (PX - 3.6, PX - 1.2, PX + 1.2, PX + 3.6):
    doric(x, PY, 0.5, 5.0, 0.5)
K.box('stone', PX - 4.4, PY - 0.75, PX + 4.4, PY + 0.75, 6.0, 7.0)
K.box('stone', PX - 4.6, PY - 0.9, PX + 4.6, PY + 0.9, 7.0, 7.35)

# ------------------------------------------------------------------ the Sacred Fountain in the cliff: the spring tunnel, the fountain wall, the basin
FX = -4.0
K.box('block', FX - 6.0, CY - 1.4, FX + 6.0, CY + 1.0, -0.3, 4.2)
K.cornice('stone', [(FX - 6.0, CY - 1.4), (FX + 6.0, CY - 1.4), (FX + 6.0, CY + 1.0), (FX - 6.0, CY + 1.0)], 4.2, out=0.25, h=0.35)
for x in (FX - 4.0, FX - 2.0, FX + 2.0, FX + 4.0):
    K.opening('shade', x, CY - 1.4, 1.2, 1.1, 2.0, 0.0, -1.0, 'round', 0.4)
K.opening('shade', FX, CY - 1.4, 0.4, 2.2, 3.2, 0.0, -1.0, 'round', 0.8)
K.box('block', FX - 4.5, CY - 4.0, FX + 4.5, CY - 1.4, -0.3, 0.7)
box('fountainWater', M['cyWater'], PL.p(FX, CY - 2.7, 0.62), (8.4 * S, 2.2 * S, 0.04 * S))
K.opening('shade', FX + 9.0, CY + 1.2, 1.0, 2.0, 2.6, 0.0, -1.0, 'round', 0.6)

# ------------------------------------------------------------------ pines, cypresses, people
for k, (x, y) in enumerate(((-26.0, 25.0), (-14.0, 26.0), (10.0, 25.5), (22.0, 23.0), (-30.0, -2.0), (28.0, -6.0), (-6.0, -24.0), (14.0, -22.0))):
    p = PL.p(x, y, gh(x, y))
    tree(f'pine{k}', p.x, p.y, h=rng.uniform(7.0, 9.0) * S, r=rng.uniform(2.4, 3.0) * S, z=p.z, mat='leafDark')
for k, (x, y) in enumerate(((24.0, 10.0), (25.5, 12.0), (-27.0, 9.0), (-25.5, 12.5), (6.0, 15.0))):
    p = PL.p(x, y, gh(x, y))
    cypress(f'cypress{k}', p.x, p.y, h=rng.uniform(8.0, 10.0) * S, r=1.0 * S, z=p.z)
K.people([(-6.0, -11.0), (-3.5, -12.0), (4.0, -10.5), (20.0, -3.0), (-17.0, -6.5), (-4.0, 12.5), (-2.0, 13.5), (9.0, 10.0)], PL.people_scale(), seed=631)
K.build({'stone': M['cyStone'], 'block': M['cyBlock'], 'shade': M['shadow'], 'trim': M['cyStone'], 'dark': M['shadow']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('cyrene')
