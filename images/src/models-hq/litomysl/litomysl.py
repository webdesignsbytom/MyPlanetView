# Litomyšl Castle in the high-quality look (hq.py, parts.py), laid out in metres: the Renaissance castle of
# the 1560s and 1570s, its walls covered in sgraffito panels; the two side wings ending on the front in tall
# stepped gables with obelisks, the back wing's gables on its ends, their steep tiled roofs and dormers; the
# lower gate range between the side wings with its portal; the courtyard's arcades in three storeys on the
# back and east wings, the ground floor on piers, the upper two behind balustrades; the framed windows of
# every storey; the paved courtyard, the garden in front with its lawns, hedges and gravel, trees and people.
# Run: blender -b --factory-startup -P litomysl.py -- litomysl-1024.png 1024 litomysl.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(901)
PL = Plan(0.041, origin=(0.0, -3.0))
S = PL.S
M['ltSgraf'] = cavity(ashlar('ltSgraf', '#ebe6da', '#77746c', '#e2ddd0', 0.42, 0.26, S), 0.02, 0.45)
M['ltTrim'] = cavity(material('ltTrim', '#f4f0e7', 0.6, vary='#ebe6db', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
M['ltRoof'] = banded(material('ltRoof', '#a3543a', 0.7, vary='#944b33', vary_scale=12), 'Z', 130.0, strength=0.3)
M['ltGravel'] = material('ltGravel', '#ddd2bc', 0.95, vary='#d1c5ad', vary_scale=60, bump=0.15, bump_scale=400)
M['ltHedge'] = material('ltHedge', '#4f7d3c', 0.9, vary='#456f34', vary_scale=30, bump=0.3, bump_scale=200)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

W, D, WD, H, RISE = 26.0, 20.0, 10.0, 17.0, 8.5                                                  # half width, half depth, wings' depth, eaves, roof rise
CY0, CY1, FH = -12.0, D - WD, 10.0                                                               # the courtyard's ends, the gate range's eaves
STOREYS = ((2.4, 2.4), (7.6, 2.6), (12.6, 2.6))


def obelisk(x, y, z, h=2.2, w=0.45):
    lathe(f'obelisk{x:.1f}{y:.1f}{z:.1f}', M['ltTrim'], [(w * S, 0.0), (w * S, 0.3 * S), (w * 0.6 * S, 0.3 * S), (0.0, h * S)], PL.p(x, y, z), segs=4)
    lathe(f'obeliskBall{x:.1f}{y:.1f}{z:.1f}', M['ltTrim'], [(0.0, 0.0), (0.16 * S, 0.1 * S), (0.0, 0.3 * S)], PL.p(x, y, z + h), segs=8, smooth=True)


def gable(x0, y0, x1, y1):
    """A stepped Renaissance gable on a wing's end, with obelisks on its steps."""
    K.stepped_gable('sgraf', x0, y0, x1, y1, H, RISE + 0.6, steps=4, d0=-0.4, d1=0.4, coping='trim')
    length = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = ty, -tx
    for u, z in ((0.0, H), (0.25, H + RISE * 0.5), (0.75, H + RISE * 0.5), (1.0, H)):
        obelisk(x0 + tx * length * u + nx * 0.1, y0 + ty * length * u + ny * 0.1, z + 0.6)
    obelisk((x0 + x1) / 2 + nx * 0.1, (y0 + y1) / 2 + ny * 0.1, H + RISE + 1.2, 2.8, 0.5)
    for u in (0.3, 0.7):
        K.window(x0 + tx * length * u, y0 + ty * length * u, H + 1.6, 1.0, 2.0, nx, ny, frame='trim', glass='glass', depth=0.3)
    K.window((x0 + x1) / 2, (y0 + y1) / 2, H + 5.2, 0.9, 1.6, nx, ny, frame='trim', glass='glass', depth=0.3)


def windows_along(x0, y0, x1, y1, n, storeys=STOREYS):
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    for k in range(n):
        t = (k + 0.5) / n
        for z, h in storeys:
            K.window(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, 1.3, h, nx, ny, frame='trim', glass='glass', depth=0.3)


# ------------------------------------------------------------------ the wings, their roofs and gables
for x0, y0, x1, y1 in ((-W, -D, -W + WD, CY1), (W - WD, -D, W, CY1), (-W, CY1, W, D)):
    K.box('sgraf', x0, y0, x1, y1, -0.2, H)
K.plinth('trim', [(-W, -D), (-W + WD, -D), (-W + WD, CY1), (W - WD, CY1), (W - WD, -D), (W, -D), (W, D), (-W, D)], h=1.0, out=0.25)
for z in (5.4, 10.6):
    K.string_course('trim', [(-W, -D), (-W + WD, -D), (-W + WD, CY1), (W - WD, CY1), (W - WD, -D), (W, -D), (W, D), (-W, D)], z, out=0.2, h=0.3)
K.prism_x('roof', -W, W, [(CY1 - 0.5, H - 0.2), (D + 0.5, H - 0.2), ((CY1 + D) / 2, H + RISE)])
for x0, x1 in ((-W, -W + WD), (W - WD, W)):
    K.prism_y('roof', -D, (CY1 + D) / 2, [(x0 - 0.5, H - 0.2), (x1 + 0.5, H - 0.2), ((x0 + x1) / 2, H + RISE)])
gable(-W, -D, -W + WD, -D)
gable(W - WD, -D, W, -D)
gable(-W, D, -W, CY1)
gable(W, CY1, W, D)
for x0, x1 in ((-W, -W + WD), (W - WD, W)):                                                     # dormers on the side wings' roofs
    xs = x0 - 0.2 if x0 < 0 else x1 + 0.2
    nx = -1.0 if x0 < 0 else 1.0
    for y in (-12.0, -5.0, 2.0):
        K.dormer(xs - nx * 2.2, y, H + 2.2, 1.0, 1.3, nx, 0.0, wall='trim', roof='roof', glass='glass', out=1.0)
for x in (-18.0, -9.0, 0.0, 9.0, 18.0):
    K.dormer(x, CY1 + 2.0, H + 2.2, 1.0, 1.3, 0.0, -1.0, wall='trim', roof='roof', glass='glass', out=1.0)
windows_along(-W, -D, -W + WD, -D, 3)
windows_along(W - WD, -D, W, -D, 3)
windows_along(-W, D, -W, -D, 10)
windows_along(W, -D, W, D, 10)

# ------------------------------------------------------------------ the gate range and its portal
GX = W - WD
K.box('sgraf', -GX, -D, GX, CY0, -0.2, FH)
K.prism_x('roof', -GX, GX, [(-D - 0.5, FH - 0.2), (CY0 + 0.5, FH - 0.2), ((CY0 - D) / 2, FH + 5.4)])
K.plinth('trim', [(-GX, -D), (GX, -D), (GX, CY0), (-GX, CY0)], h=1.0, out=0.25)
K.cornice('trim', [(-GX, -D), (GX, -D), (GX, CY0), (-GX, CY0)], FH, out=0.4, h=0.6)
windows_along(-GX, -D, -3.0, -D, 4, ((2.4, 2.4), (6.4, 2.4)))
windows_along(3.0, -D, GX, -D, 4, ((2.4, 2.4), (6.4, 2.4)))
K.portal(0.0, -D, 0.0, 3.2, 4.4, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', step=0.35)
K.relief('trim', 0.0, -D, 0.0, -1.0, -0.2, 0.3, [(-2.6, 5.4), (2.6, 5.4), (2.6, 8.0), (0.0, 9.2), (-2.6, 8.0)])
for x in (-6.0, 6.0):
    K.dormer(x, -D + 1.6, FH + 1.6, 1.0, 1.2, 0.0, -1.0, wall='trim', roof='roof', glass='glass', out=1.0)

# ------------------------------------------------------------------ the courtyard's arcades on the back and east wings
def arcades(x0, y0, x1, y1, n):
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    K.row('dark', x0, y0, x1, y1, n, 0.0, 2.6, 4.0, shape='round', depth=0.8)
    K.row('dark', x0, y0, x1, y1, n, 6.0, 2.4, 3.6, shape='round', depth=0.8)
    K.row('dark', x0, y0, x1, y1, n, 11.2, 2.4, 3.4, shape='round', depth=0.8)
    for z in (5.4, 10.6):
        K.parapet([(x0 + nx * 0.6, y0 + ny * 0.6), (x1 + nx * 0.6, y1 + ny * 0.6)], z, h=1.0, spacing=0.5)
    for k in range(n + 1):                                                                       # the columns between the upper arches
        t = k / n
        cx, cy = x0 + (x1 - x0) * t + nx * 0.35, y0 + (y1 - y0) * t + ny * 0.35
        for z0, z1 in ((6.0, 9.4), (11.2, 14.4)):
            cylinder(f'arcadeCol{cx:.1f}{cy:.1f}{z0:.0f}', M['ltTrim'], 0.25 * S, (z1 - z0) * S, PL.p(cx, cy, z0), segs=10)


arcades(-GX, CY1, GX, CY1, 11)
arcades(GX, CY1, GX, CY0, 7)
windows_along(-GX, CY0, -GX, CY1, 7)
slab('courtyard', M['paving'], [PL.xy(x, y) for x, y in ((-GX, CY0), (GX, CY0), (GX, CY1), (-GX, CY1))], G - 0.003, G, margin=0.005)

# ------------------------------------------------------------------ the garden in front, trees and people
slab('gravel', M['ltGravel'], [PL.xy(x, y) for x, y in ((-36.0, -50.0), (36.0, -50.0), (36.0, -D), (-36.0, -D))], G - 0.003, G, margin=0.005)
for x0, x1 in ((-20.0, -4.0), (4.0, 20.0)):
    slab(f'lawn{x0:.0f}', M['lawn'], [PL.xy(x, y) for x, y in ((x0, -31.0), (x1, -31.0), (x1, -24.5), (x0, -24.5))], G - 0.002, G + 0.004, margin=0.005)
    K.band('hedge', [(x0, -31.0), (x1, -31.0), (x1, -24.5), (x0, -24.5)], -0.2, 0.9, 0.7)
for x, y in ((-31.0, -26.0), (31.0, -26.0), (-32.0, 8.0), (32.0, 6.0)):
    if PL.r(x, y) < PL.reach - 3.5:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=9.0 * S, r=3.2 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-3.0, 3.0), rng.uniform(-32.0, -22.0)) for _ in range(5)] + [(rng.uniform(-28.0, 28.0), rng.uniform(-24.0, -21.5)) for _ in range(6)]
         + [(rng.uniform(-12.0, 12.0), rng.uniform(-10.0, 6.0)) for _ in range(5)], PL.people_scale(), seed=901)

K.build({'sgraf': M['ltSgraf'], 'trim': M['ltTrim'], 'roof': M['ltRoof'], 'hedge': M['ltHedge'], 'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'],
         'door': M['door'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('litomysl')
