# The Kasbah of Algiers in the high-quality look (hq.py, parts.py), laid out in metres: a stretch of the
# old town on its hillside, the whitewashed cubic houses stepping down the slope in rows along their
# alleys, the stepped lane running straight down through them; each house with its flat roof terrace
# behind a coped parapet, some with the light well of the patio inside, the little stair-head huts on
# the roofs, small barred windows and wooden moucharabieh bays, round-arched doorways with blue, green
# and brown doors, and upper storeys jutting over the alleys on rows of cedar-log corbels; in the
# middle a mosque: its walled court with the fountain and an orange tree, the prayer hall's arcaded
# porch under green glazed tiles and its white domes, and the square minaret with its bands of glazed
# tiles, blind arches, stepped merlons and the lantern with its brass finial; people in the lanes and
# on the terraces.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P kasbah-of-algiers.py -- kasbah-of-algiers-1024.png 1024 kasbah-of-algiers.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1516)
PL = Plan(0.042, origin=(0.0, 0.0))
S = PL.S

PAINTS = ('#f5f3ed', '#f2ecdf', '#e8eef1', '#f4efe2', '#ece4cf', '#f6f4ef')
for k, c in enumerate(PAINTS):
    M[f'kaPaint{k}'] = cavity(material(f'kaPaint{k}', c, 0.8, vary=c, vary_scale=10, bump=0.12, bump_scale=160), 0.025, 0.55)
DOORS = ('#2f5d8c', '#2f7356', '#6b4529')
for k, c in enumerate(DOORS):
    M[f'kaDoor{k}'] = material(f'kaDoor{k}', c, 0.6, vary=c, vary_scale=30)
M['kaTrim'] = cavity(material('kaTrim', '#e4e1d9', 0.7, vary='#d9d5cb', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.5)
M['kaFrame'] = material('kaFrame', '#5f86a6', 0.6, vary='#557b9a', vary_scale=30)
M['kaWood'] = cavity(material('kaWood', '#6d4e33', 0.8, vary='#5d412a', vary_scale=20), 0.02, 0.5)
M['kaShade'] = material('kaShade', '#2c2a28', 0.9)
M['kaIron'] = material('kaIron', '#2e3134', 0.5, metallic=0.6)
M['kaFaience'] = chequer('kaFaience', '#2f7d62', '#efece2', scale=160.0, rough=0.3)
M['kaTile'] = cavity(banded(material('kaTile', '#3f8a5e', 0.35, vary='#347a51', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.28 * S), strength=0.35), 0.02, 0.5)
M['kaMarble'] = cavity(ashlar('kaMarble', '#eeebe3', '#c9c4b8', '#e6e2d8', 0.7, 0.7, S), 0.02, 0.5)
M['kaBrass'] = material('kaBrass', '#d7a83f', 0.3, metallic=0.85)
M['kaWater'] = material('kaWater', '#7fb0c0', 0.08, coat=0.8)
M['kaLane'] = ashlar('kaLane', '#a8a091', '#847c6e', '#9c9486', 0.55, 0.4, S)
M['kaStep'] = cavity(material('kaStep', '#b9b2a4', 0.85, vary='#aaa395', vary_scale=20, bump=0.2, bump_scale=200), 0.02, 0.5)
M['kaFruit'] = material('kaFruit', '#e8892b', 0.6)
M['kaPalm'] = material('kaPalm', '#4f8a3a', 0.8, vary='#5c9a44', vary_scale=30)
M['kaEarth'] = material('kaEarth', '#a08a6a', 0.95, vary='#907a5b', vary_scale=10, bump=0.4, bump_scale=120)

SLOPE = 0.26
ALLEY = (-5.0, -2.0)                        # the stepped lane straight down the hill
ROWS = ((-33.0, -14.0), (-11.0, 8.0), (11.0, 30.0))      # the blocks between the lanes along the slope
MOSQUE = (2.5, 17.5)                        # the mosque's block, in the front row
STOREY = 3.1


def gh(Y):
    """The hillside: rising from the front edge to the back."""
    return SLOPE * (Y + 35.0) - 0.3


# ------------------------------------------------------------------ the ground: the lanes' setts and the hill's cut
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    return 0


land = ground_tile(lambda x, y: gh(plan_of(x, y)[1]) * S, [M['kaLane'], M['kaEarth']], pick, rings=320, segs=960,
                   side=lambda z, x, y: 1 if z > 0.02 else 0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def inset(x0, y0, x1, y1, d):
    return [(x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d)]


def dar(x0, y0, x1, y1, storeys, paint, lane):
    """A Kasbah house facing down the hill: its whitewashed cube stepped into the slope, the roof terrace
    behind its coped parapet, the patio's light well, a stair-head hut, barred windows in blue frames,
    a moucharabieh or two, the arched doorway onto its lane, and maybe the top storey jutting out on its
    cedar-log corbels."""
    low, high = gh(y0), gh(y1)
    top = high + storeys * STOREY
    K.box(paint, x0, y0, x1, y1, low - 0.8, top)
    K.band(paint, inset(x0, y0, x1, y1, 0.3), top - 0.05, top + 0.85, 0.3)
    K.band('trim', inset(x0, y0, x1, y1, 0.32), top + 0.84, top + 0.98, 0.36)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if (x1 - x0) > 5.8 and rng.random() < 0.5:                                    # the patio's light well
        K.box('shade', cx - 1.0, cy - 1.0, cx + 1.0, cy + 1.0, top - 0.03, top + 0.03)
        K.band('trim', inset(cx - 1.0, cy - 1.0, cx + 1.0, cy + 1.0, 0.0), top - 0.05, top + 0.55, 0.2)
    elif rng.random() < 0.6:                                                       # the stair-head hut on the terrace
        hx = x0 + 0.9 if rng.random() < 0.5 else x1 - 2.5
        K.box(paint, hx, y1 - 2.2, hx + 1.6, y1 - 0.6, top - 0.05, top + 2.3)
        K.box('trim', hx - 0.08, y1 - 2.28, hx + 1.68, y1 - 0.52, top + 2.25, top + 2.4)
        K.opening(f'door{rng.randrange(3)}', hx + 0.8, y1 - 2.2, top, 0.7, 1.8, 0.0, -1.0, 'round', 0.2)
    jut = storeys >= 2 and rng.random() < 0.45
    ceiling = top - STOREY if jut else top
    width = x1 - x0
    n = max(1, round(width / 2.2))
    door = rng.randrange(n)
    for k in range(n):
        x = x0 + width * (k + 0.5) / n
        if lane and k == door:
            K.portal(x, y0, low, 1.1, 2.3, 0.0, -1.0, orders=1, shape='round', frame='trim', inner=paint, door=f'door{rng.randrange(3)}', step=0.35)
        elif lane:
            K.window(x, y0, low + 1.4, 0.6, 0.8, 0.0, -1.0, frame='frame', glass='shade', sill=False, bars=True, depth=0.2)
        f = 1
        while low + 0.9 + f * STOREY + 1.4 < ceiling:
            z = low + 0.9 + f * STOREY
            f += 1
            if rng.random() < 0.2:                                                 # a moucharabieh bay
                K.side_prism('wood', x, y0, 0.0, -1.0, 1.3, [(-0.1, z - 0.3), (0.6, z - 0.15), (0.6, z + 1.4), (-0.1, z + 1.55)])
                for u in (-0.42, -0.14, 0.14, 0.42):
                    K.box('shade', x + u - 0.07, y0 - 0.66, x + u + 0.07, y0 - 0.55, z, z + 1.2)
            elif rng.random() < 0.85:
                K.window(x, y0, z, 0.85, 1.15, 0.0, -1.0, frame='frame', glass='shade', sill=True, bars=True, depth=0.2)
    if jut:                                                                        # the top storey on its cedar-log corbels
        zj = top - STOREY
        yo = y0 - 0.9
        K.box(paint, x0 + 0.3, yo, x1 - 0.3, y0 + 0.02, zj, top - 0.04)
        K.box(paint, x0 + 0.3, yo, x1 - 0.3, yo + 0.3, top - 0.06, top + 0.84)
        K.box('trim', x0 + 0.26, yo - 0.04, x1 - 0.26, yo + 0.34, top + 0.83, top + 0.97)
        u = x0 + 0.55
        while u < x1 - 0.5:
            K.box('wood', u - 0.11, y0 - 0.45, u + 0.11, y0 + 0.02, zj - 0.62, zj - 0.4)
            K.box('wood', u - 0.11, y0 - 0.88, u + 0.11, y0 + 0.02, zj - 0.32, zj - 0.06)
            u += 0.45
        m = max(1, int((width - 0.6) / 2.2))
        for k in range(m):
            K.window(x0 + 0.3 + (width - 0.6) * (k + 0.5) / m, yo, zj + 0.9, 0.85, 1.15, 0.0, -1.0, frame='frame', glass='shade', sill=True, bars=True, depth=0.2)
    for xs, nx in ((x0, -1.0), (x1, 1.0)):                                        # a window or two on the sides, over the lanes
        f = 0
        while high + 1.0 + f * STOREY + 1.2 < top:
            if rng.random() < 0.45:
                K.window(xs, cy, high + 1.0 + f * STOREY, 0.65, 0.9, nx, 0.0, frame='frame', glass='shade', sill=False, bars=True, depth=0.2)
            f += 1


def fits(x0, y0, x1, y1, margin=1.3):
    return all(PL.r(x, y) < PL.reach - margin for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))


# ------------------------------------------------------------------ the houses, in bands down the hill, each looking over the one below
for r, (ya, yb) in enumerate(ROWS):
    d = (yb - ya) / 3
    for b in range(3):
        y0, y1 = ya + b * d, ya + (b + 1) * d
        for side in (-1, 1):
            x = ALLEY[1] if side > 0 else ALLEY[0]
            while True:
                w = rng.uniform(5.0, 8.0)
                xa, xb = sorted((x, x + side * w))
                if not fits(xa, y0 - 0.9, xb, y1):
                    break
                if not (r == 0 and xb > MOSQUE[0] - 4.5 and xa < MOSQUE[1]):
                    dar(xa, y0, xb, y1, rng.choice((2, 2, 3, 3, 3)), f'paint{rng.randrange(len(PAINTS))}', b == 0)
                x += side * w
dar(ALLEY[1], -22.4, MOSQUE[0] + 0.4, -14.0, 3, 'paint3', False)                   # the house behind the minaret
for y in [ROWS[0][0] - 2.0 + 1.2 * k for k in range(70)]:                        # the stepped lane's risers
    if y > ROWS[-1][1] + 3.0:
        break
    if fits(ALLEY[0], y, ALLEY[1], y + 0.3, 0.6):
        K.box('step', ALLEY[0], y, ALLEY[1], y + 0.3, gh(y) - 0.4, gh(y) + 0.14)

# ------------------------------------------------------------------ the mosque: its walled court, fountain and orange tree, the prayer hall, domes and porch
MX0, MX1 = MOSQUE[0] + 0.5, MOSQUE[1] - 0.5
CY0, CY1, HY1 = -27.0, -21.5, -14.3
CZ = gh(CY1) + 0.1
K.box('marble', MX0, CY0, MX1, CY1, gh(CY0) - 0.8, CZ)
for xa, ya, xb, yb in ((MX0, CY0, MX1, CY0 + 0.6), (MX0, CY0, MX0 + 0.6, CY1), (MX1 - 0.6, CY0, MX1, CY1)):
    K.box('paint0', xa, ya, xb, yb, gh(CY0) - 0.8, CZ + 3.2)
for xa, ya, xb, yb, zt in ((MX0 - 0.05, CY0 - 0.05, MX1 + 0.05, CY0 + 0.65, 3.45), (MX0 - 0.05, CY0 - 0.05, MX0 + 0.65, CY1, 3.43),
                           (MX1 - 0.65, CY0 - 0.05, MX1 + 0.05, CY1, 3.43)):                # the walls' green-tiled coping
    K.box('tile', xa, ya, xb, yb, CZ + 3.15, CZ + zt)
K.portal(12.0, CY0, gh(CY0), 1.8, 3.2, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='paint0', door='door1', step=0.35)
annulus('fountainBasin', M['kaMarble'], 1.6 * S, 1.3 * S, PL.p(0, 0, CZ - 0.1).z, PL.p(0, 0, CZ + 0.55).z, segs=24, center=PL.xy(13.5, -24.4))
cylinder('fountainWater', M['kaWater'], 1.32 * S, 0.5 * S, PL.p(13.5, -24.4, CZ - 0.05), segs=24)
lathe('fountainBowl', M['kaMarble'], [(0.0, 0.0), (0.2 * S, 0.0), (0.2 * S, 0.9 * S), (0.7 * S, 1.1 * S), (0.75 * S, 1.3 * S), (0.0, 1.3 * S)], PL.p(13.5, -24.4, CZ), segs=16)
tree('courtOrange', *PL.xy(7.5, -24.2), h=4.5 * S, r=1.9 * S, mat='leafDark', z=PL.p(0, 0, CZ).z)
for k in range(8):
    a = 2 * math.pi * k / 8
    K.blob('fruit', 7.5 + 1.6 * math.cos(a), -24.2 + 1.6 * math.sin(a), 3.0 + 0.4 * math.sin(3 * a), 0.2)
HZ = gh(HY1) + 7.5
K.box('paint0', MX0, CY1, MX1, HY1, gh(CY1) - 0.8, HZ)
K.cornice('trim', [(MX0, CY1), (MX1, CY1), (MX1, HY1), (MX0, HY1)], HZ, out=0.4, h=0.6)
K.band('paint0', inset(MX0, CY1, MX1, HY1, 0.3), HZ - 0.05, HZ + 0.8, 0.3)
K.box('paint0', MX0 + 0.6, CY1 - 2.2, MX1 - 0.6, CY1, CZ + 3.4, CZ + 4.2)         # the porch: its arcade under green tiles
for k in range(6):
    x = MX0 + 0.6 + (MX1 - MX0 - 1.2) * k / 5
    K.box('paint0', x - 0.25, CY1 - 2.2, x + 0.25, CY1 - 1.7, CZ - 0.05, CZ + 3.45)
for k in range(5):
    x = MX0 + 0.6 + (MX1 - MX0 - 1.2) * (k + 0.5) / 5
    K.opening('shade', x, CY1, CZ, 2.4, 3.0, 0.0, -1.0, 'round', 0.25)
    K.relief('paint0', x, CY1 - 2.2, 0.0, -1.0, -0.5, 0.0, [(u, CZ + v) for u, v in Kit.arch_band((MX1 - MX0 - 1.2) / 5, 3.42, 2.8, 3.0, 'round')])
K.side_prism('tile', (MX0 + MX1) / 2, CY1, 0.0, -1.0, MX1 - MX0 - 0.8, [(0.0, CZ + 5.4), (2.7, CZ + 4.1), (2.7, CZ + 3.95), (0.0, CZ + 5.2)])
K.dome((MX0 + MX1) / 2, (CY1 + HY1) / 2, HZ + 0.8, 2.9, 2.8, M['kaPaint0'], drum=1.4, drum_mat=M['kaPaint0'], cornice_mat=M['kaTrim'], drum_windows=8, frame='trim', glass='shade',
       lantern_mat=M['kaPaint0'], finial='ball', finial_mat=M['kaBrass'], name='mosqueDome')
for x in (MX0 + 2.2, MX1 - 2.2):
    lathe(f'smallDome{x:.0f}', M['kaPaint0'], [(1.5 * S * math.cos(t * math.pi / 2), 1.4 * S * math.sin(t * math.pi / 2)) for t in [k / 8 for k in range(9)]],
          PL.p(x, (CY1 + HY1) / 2, HZ + 0.8), segs=24, smooth=True)

# ------------------------------------------------------------------ the minaret: its bands of glazed tiles, blind arches, merlons and lantern
NX0, NX1, NY0, NY1 = MX0 - 4.2, MX0 + 0.4, CY0 - 0.2, CY0 + 4.4
NZ0, NZ1 = gh(NY0) - 0.8, gh(NY1) + 23.0
SHAFT = [(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)]
K.box('paint1', NX0, NY0, NX1, NY1, NZ0, NZ1)
K.band('trim', SHAFT, NZ0, gh(NY1) + 1.0, 0.15)
for z0, z1 in ((NZ1 - 9.2, NZ1 - 8.4), (NZ1 - 4.2, NZ1 - 3.4), (NZ1 - 1.2, NZ1 - 0.4)):
    K.band('faience', SHAFT, z0, z1, 0.06)
NCX, NCY = (NX0 + NX1) / 2, (NY0 + NY1) / 2
for nx, ny, cx, cy in ((0.0, -1.0, NCX, NY0), (1.0, 0.0, NX1, NCY), (0.0, 1.0, NCX, NY1), (-1.0, 0.0, NX0, NCY)):
    K.relief('faience', cx, cy, nx, ny, -0.1, 0.08, [(-1.5, NZ1 - 8.2), (1.5, NZ1 - 8.2), (1.5, NZ1 - 4.4), (-1.5, NZ1 - 4.4)])
    for u in (-0.75, 0.75):                                                       # the paired blind arches on the tiled panel
        K.opening('paint1', cx - ny * u, cy + nx * u, NZ1 - 7.9, 1.0, 3.1, nx, ny, 'round', 0.22)
        K.opening('shade', cx - ny * u, cy + nx * u, NZ1 - 7.6, 0.55, 2.5, nx, ny, 'round', 0.3)
    K.opening('paint1', cx, cy, NZ1 - 3.2, 2.8, 1.8, nx, ny, 'round', 0.18)
    for z in (gh(NY1) + 4.0, gh(NY1) + 9.0, NZ1 - 13.0):
        K.window(cx, cy, z, 0.45, 1.3, nx, ny, shape='round', frame='trim', glass='shade', sill=False, bars=False, depth=0.2)
K.cornice('trim', SHAFT, NZ1 + 0.6, out=0.5, h=0.6)
K.merlons(inset(NX0 - 0.3, NY0 - 0.3, NX1 + 0.3, NY1 + 0.3, 0.3), NZ1 + 0.6, w=0.7, h=0.9, step=1.15, depth=0.45, role='paint1', caps='paint1')
LX0, LX1, LY0, LY1 = NCX - 1.2, NCX + 1.2, NCY - 1.2, NCY + 1.2
K.box('paint1', LX0, LY0, LX1, LY1, NZ1 + 0.5, NZ1 + 4.6)
K.band('faience', [(LX0, LY0), (LX1, LY0), (LX1, LY1), (LX0, LY1)], NZ1 + 3.8, NZ1 + 4.3, 0.05)
for nx, ny, cx, cy in ((0.0, -1.0, NCX, LY0), (1.0, 0.0, LX1, NCY), (0.0, 1.0, NCX, LY1), (-1.0, 0.0, LX0, NCY)):
    K.window(cx, cy, NZ1 + 1.2, 0.8, 2.0, nx, ny, shape='round', frame='trim', glass='shade', sill=False, bars=False, depth=0.2)
K.cornice('trim', [(LX0, LY0), (LX1, LY0), (LX1, LY1), (LX0, LY1)], NZ1 + 4.9, out=0.3, h=0.4)
lathe('lanternDome', M['kaPaint1'], [(1.15 * S * math.cos(t * math.pi / 2), 1.2 * S * math.sin(t * math.pi / 2)) for t in [k / 8 for k in range(9)]],
      PL.p(NCX, NCY, NZ1 + 4.85), segs=24, smooth=True)
bar('finialRod', M['kaBrass'], PL.p(NCX, NCY, NZ1 + 5.9), PL.p(NCX, NCY, NZ1 + 8.2), 0.1 * S)
for z, r in ((NZ1 + 6.4, 0.38), (NZ1 + 7.1, 0.3), (NZ1 + 7.7, 0.22)):
    K.blob('brass', NCX, NCY, z, r)

# ------------------------------------------------------------------ people in the lanes and on the terraces
K.palm(6.0, -30.5, 8.5, z=gh(-30.5), name='plazaPalm')                           # the little square before the mosque
K.palm(15.5, -31.0, 7.5, z=gh(-31.0), name='plazaPalm2')
spots = [(-3.5, y, gh(y) + 0.1) for y in (-29.0, -19.0, -6.0, 4.0, 18.0)] + [(x, -12.5, gh(-12.5)) for x in (-20.0, -9.0, 4.0, 22.0)] + \
        [(x, 9.5, gh(9.5)) for x in (-16.0, 14.0)] + [(9.0, -31.5, gh(-31.5)), (11.5, -30.0, gh(-30.0)), (2.0, -31.0, gh(-31.0)), (14.5, -25.8, CZ), (10.0, -22.6, CZ)]
K.people(spots, PL.people_scale(), seed=1516)
roles = {f'paint{k}': M[f'kaPaint{k}'] for k in range(len(PAINTS))}
roles.update({f'door{k}': M[f'kaDoor{k}'] for k in range(len(DOORS))})
roles.update({'trim': M['kaTrim'], 'frame': M['kaFrame'], 'wood': M['kaWood'], 'shade': M['kaShade'], 'iron': M['kaIron'], 'faience': M['kaFaience'],
              'tile': M['kaTile'], 'marble': M['kaMarble'], 'brass': M['kaBrass'], 'step': M['kaStep'], 'fruit': M['kaFruit'], 'palm': M['kaPalm'], 'dark': M['kaShade']})
K.build(roles)

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('kasbah-of-algiers')
