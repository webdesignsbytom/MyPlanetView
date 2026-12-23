# The Early Christian Necropolis of Pécs (Sopianae), Hungary, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres and kept low, as a museum model of the burial ground under the cathedral hill: the
# cathedral of St Peter and St Paul across the back with its four corner towers under steep slate pyramids, their
# belfries and Lombard bands, the long nave with its two tiers of round-arched windows and its dwarf gallery, the
# west front with its rose window and portal; the paved Dóm tér before it; in Szent István tér below, the Cella
# Septichora's seven-lobed walls open under a glass canopy on slender posts and the necropolis's glass entrance
# pavilion; the Bishop's Palace and the chapter houses at the sides; plane trees and lawns, visitors on the square.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P early-christian-necropolis-of-pecs.py -- early-christian-necropolis-of-pecs-1024.png 1024 early-christian-necropolis-of-pecs.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.022)
S = PL.S
NAVE = (-35.0, 11.0, 35.0, 33.0)                    # the nave's walls, metres: x0, y0, x1, y1
TOWER = 9.0                                          # the corner towers' side, metres
SEPT = (14.0, -22.0)                                 # the Cella Septichora's middle, metres
PAVILION = (-20.0, -17.0)                            # the necropolis's entrance pavilion, metres

# ------------------------------------------------------------------ materials
LIME = material('pcLimestone', '#e2dac8', 0.7, vary='#d8cfbb', vary_scale=50, bump=0.1, bump_scale=300)
TRIM = material('pcTrim', '#cbc1ab', 0.7, vary='#c0b59e', vary_scale=60, bump=0.15, bump_scale=400)
SLATE = banded(material('pcSlate', '#585c63', 0.6, vary='#4e5258', vary_scale=150), 'Z', 0.314 / (0.45 * S), strength=0.3)   # the slates' courses
DARK = material('pcDark', '#2b2a2c', 0.9)
RECESS = material('pcRecess', '#a99f8b', 0.85)
RUIN = material('pcRuin', '#cdbfa3', 0.85, vary='#bfb194', vary_scale=200, bump=0.5, bump_scale=900)
CONCRETE = material('pcConcrete', '#9a9893', 0.7, vary='#8f8d88', vary_scale=80)
PALACE = material('pcPalace', '#e6d6a4', 0.65, vary='#dccb97', vary_scale=40)
OCHRE = material('pcOchre', '#d9b46a', 0.65)
ROOF = material('pcRoof', '#a95c3c', 0.75, vary='#9c5435', vary_scale=120, bump=0.3, bump_scale=600)
GLASS_ROOF = material('pcGlassRoof', '#d3e0e4', 0.04, coat=0.6, transmission=0.9)

# ------------------------------------------------------------------ the ground: the cathedral hill's top, lawns
land = Land(grass=('#5a8a36', '#4e7c2f'), earth='#4d6f33', cut='#4a6a31')
land.build()
K = Kit(PL)


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(x * S, y * S) / S


# ------------------------------------------------------------------ the cathedral: the nave, the west front, the four towers
x0, y0, x1, y1 = NAVE
NAVE_OUT = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
K.box('lime', x0, y0, x1, y1, -0.3, 24.0)
K.plinth('trim', NAVE_OUT, h=1.4, out=0.35)
K.string_course('trim', NAVE_OUT, 8.0, out=0.3, h=0.4)
K.lombard(NAVE_OUT, 23.0, size=1.4, h=0.8, role='trim', recess='recess')
K.cornice('trim', NAVE_OUT, 24.0, out=0.7, h=1.0)
K.prism_x('slate', x0 + 0.3, x1 - 0.3, [(y0 - 0.8, 23.9), (y1 + 0.8, 23.9), ((y0 + y1) / 2, 33.5)])
K.box('trim', x0 + 4.5, (y0 + y1) / 2 - 0.2, x1 - 4.5, (y0 + y1) / 2 + 0.2, 33.3, 33.9)            # the ridge's cresting
for dx in (-22.5, -13.5, -4.5, 4.5, 13.5, 22.5):                    # the dormers down the south slope
    K.box('lime', dx - 1.0, 14.0, dx + 1.0, 17.0, 26.9, 29.5)
    K.prism_y('slate', 13.8, 17.6, [(dx - 1.3, 29.4), (dx + 1.3, 29.4), (dx, 30.6)])
    K.window(dx, 14.0, 27.3, 0.9, 1.4, 0.0, -1.0, frame='trim', glass='glass', sill=False, bars=False)
for (ax, ay, bx, by) in ((x0 + 6.0, y0, x1 - 6.0, y0), (x1 - 6.0, y1, x0 + 6.0, y1)):
    n = 9
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    for k in range(n):
        t = (k + 0.5) / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        K.window(px, py, 2.6, 1.6, 3.6, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
        K.window(px, py, 10.0, 2.0, 4.6, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
    K.row('dark', ax, ay, bx, by, 24, 18.2, 0.8, 2.2, shape='round', depth=0.5)     # the dwarf gallery under the eaves
    K.pilasters(ax, ay, bx, by, 9, 1.4, 22.0, w=0.8, out=0.25, role='trim', capitals=False)
# the west front between the west towers: the rose, the portal with its gable, a gallery over it; the east end the same, plainer
for xe, nx, grand in ((x0, -1.0, True), (x1, 1.0, False)):
    yc = (y0 + y1) / 2
    K.rose(xe, yc, 19.5, 3.2 if grand else 2.4, nx, 0.0, TRIM, M['glass'], spokes=12, name=f'pcRose{nx:+.0f}')
    if grand:
        K.portal(xe, yc, 0.0, 3.6, 6.0, nx, 0.0, orders=3, shape='round', frame='trim', inner='recess', door='door', gable=3.0, step=0.5)
        K.row('dark', xe, yc + 6.0 * nx, xe, yc - 6.0 * nx, 5, 12.0, 1.0, 2.6, shape='round', depth=0.5)
    K.relief('lime', xe, yc, nx, 0.0, -0.4, 0.3, [(-11.6, 23.9), (11.6, 23.9), (0.0, 33.9)])   # the gable over the end wall, the roof behind it


def tower(cx, cy):
    """A corner tower: the square shaft with corner lesenes, string courses and Lombard bands, round-arched
    windows, the belfry with paired openings on each face, the cornice and the steep slate pyramid with its cross."""
    h = TOWER / 2
    out = [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]
    K.box('lime', cx - h, cy - h, cx + h, cy + h, -0.3, 41.0)
    K.plinth('trim', out, h=1.4, out=0.35)
    for z in (8.0, 16.5, 27.0):
        K.string_course('trim', out, z, out=0.3, h=0.4)
    K.lombard(out, 33.0, size=1.1, h=0.7, role='trim', recess='recess')
    K.lombard(out, 41.0, size=1.1, h=0.7, role='trim', recess='recess', course=False)
    K.cornice('trim', out, 41.6, out=0.6, h=0.8)
    for (ax, ay), (bx, by) in zip(out, out[1:] + out[:1]):
        K.pilasters(ax, ay, bx, by, 1, 1.4, 40.0, w=1.0, out=0.3, role='trim', capitals=False)
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        mx, my = (ax + bx) / 2, (ay + by) / 2
        K.window(mx, my, 20.0, 1.3, 3.2, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
        for u in (-1.3, 1.3):
            K.window(mx - ny * u, my + nx * u, 34.4, 1.4, 4.4, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False)
    K.hip('slate', cx - h, cy - h, cx + h, cy + h, 41.5, 13.0, over=0.6)
    K.box('trim', cx - 0.15, cy - 0.15, cx + 0.15, cy + 0.15, 54.3, 57.0)
    K.box('trim', cx - 0.9, cy - 0.15, cx + 0.9, cy + 0.15, 55.8, 56.1)


for cx in (x0, x1):
    for cy in (y0, y1):
        tower(cx, cy)

# ------------------------------------------------------------------ the Bishop's Palace on the west, the chapter houses on the east
K.house(-57.0, 4.0, -45.0, 22.0, 13.0, 'palace', roof='slate', trim='trim', front=(0.0, -1.0), roof_kind='hip', door='door', storey=4.0)
K.house(45.0, 2.0, 55.0, 14.0, 10.0, 'ochre', roof='roof', trim='trim', front=(0.0, -1.0), roof_kind='hip', door='door')
K.house(44.0, 18.0, 52.0, 30.0, 10.0, 'palace', roof='roof', trim='trim', front=(0.0, -1.0), roof_kind='hip', door='door')

# ------------------------------------------------------------------ the necropolis: the Cella Septichora open under its glass canopy, the entrance pavilion
sx_, sy_ = SEPT
for k in range(7):
    a = 2 * math.pi * k / 7 + math.pi / 2
    lx, ly = sx_ + 5.0 * math.cos(a), sy_ + 5.0 * math.sin(a)
    for j in range(9):
        b = a - math.pi / 2 + math.pi * (j + 0.5) / 9
        if k == 1 and 3 <= j <= 5:
            continue                                                     # the gap where the visitors' walk comes in
        K.turned_box('ruin', lx + 2.3 * math.cos(b), ly + 2.3 * math.sin(b), 0.95, 0.75, -0.3, 2.2 + 0.4 * ((k + j) % 3) / 2, b + math.pi / 2)
K.box('ruin', sx_ - 1.6, sy_ - 1.6, sx_ + 1.6, sy_ + 1.6, -0.3, 0.6)                  # the sarcophagus base in the middle
for k in range(6):
    a = 2 * math.pi * k / 6
    px, py = sx_ + 9.0 * math.cos(a), sy_ + 9.0 * math.sin(a)
    K.box('steel', px - 0.15, py - 0.15, px + 0.15, py + 0.15, -0.3, 5.0)
K.solid('canopy', [(sx_ + 9.6 * math.cos(2 * math.pi * k / 6), sy_ + 9.6 * math.sin(2 * math.pi * k / 6)) for k in range(6)], 5.0, 5.2)
px_, py_ = PAVILION
K.box('concrete', px_ - 5.0, py_ - 4.0, px_ + 5.0, py_ + 4.0, -0.3, 0.6)
K.box('glassbox', px_ - 4.6, py_ - 3.6, px_ + 4.6, py_ + 3.6, 0.6, 3.8)
K.box('concrete', px_ - 5.2, py_ - 4.2, px_ + 5.2, py_ + 4.2, 3.8, 4.3)
K.build({'lime': LIME, 'trim': TRIM, 'slate': SLATE, 'dark': DARK, 'recess': RECESS, 'glass': M['glass'], 'door': M['door'],
         'palace': PALACE, 'ochre': OCHRE, 'roof': ROOF, 'ruin': RUIN, 'steel': CONCRETE, 'canopy': GLASS_ROOF, 'concrete': CONCRETE,
         'glassbox': M['glass']}, 'pc')

# ------------------------------------------------------------------ the squares' paving and paths, the plane trees and lawns
paving_strip('pcDom', -44.0 * S, 1.5 * S, 44.0 * S, 1.5 * S, 15.0 * S, tile=2.2 * S, gap=0.15 * S)
paving_strip('pcWalk', -20.0 * S, -10.5 * S, 14.0 * S, -10.5 * S, 4.0 * S, tile=1.4 * S, gap=0.12 * S)
paving_strip('pcSeptWalk', 0.0, -10.5 * S, 0.0, -48.0 * S, 4.0 * S, tile=1.4 * S, gap=0.12 * S)
BUILT = [(-46.0, -6.5, 46.0, 37.0), (-58.0, 3.0, -44.0, 23.0), (43.0, 1.0, 56.0, 31.0), (sx_ - 10.5, sy_ - 10.5, sx_ + 10.5, sy_ + 10.5),
         (px_ - 6.5, py_ - 5.5, px_ + 6.5, py_ + 5.5), (-22.0, -13.0, 16.0, -8.0), (-2.5, -50.0, 2.5, -10.0)]


def outside(x, y, bx0, by0, bx1, by1):
    """How far tile point (x, y) is outside a rectangle given in metres, tile units."""
    return max(bx0 * S - x, x - bx1 * S, by0 * S - y, y - by1 * S)


def lawn(x, y):
    """Above 0 on the open lawns, clear of the buildings, the paving, the ruin and the pavilion."""
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02] + [outside(x, y, *b) / 0.02 for b in BUILT])


CLUMPS = [(-46.0, -14.0, 6.5), (-38.0, -32.0, 7.0), (-14.0, -36.0, 6.5), (20.0, -44.0, 7.0), (40.0, -20.0, 7.0), (8.0, -56.0, 5.0)]   # metres


def clump(cx, cy, r):
    """Above 0 in a clump of plane trees, kept a crown back from the walks, the ruin and the pavilion."""
    return lambda x, y: min(1.0 - math.hypot(x - cx * S, y - cy * S) / (r * S), lawn(x, y) - 2.5)


for k, (cx, cy, r) in enumerate(CLUMPS):
    wood(land, clump(cx, cy, r), kind='broadleaf', size=0.075, density=1.8, cap=9, gaps=0.05, edge=0.05, seed=40 + k,
         colours=('#4a7634', '#55803a', '#3f6b2e'))
wood(land, lambda x, y: min(lawn(x, y), y - 40.0 * S, 1.0 - math.hypot(x, y) / (PL.reach * S)), kind='broadleaf', size=0.07, density=1.2, cap=60,
     gaps=0.2, edge=0.1, seed=12, colours=('#3f6b2e', '#4a7634', '#365f2a'))      # the trees on the hill behind the cathedral
grass_drifts(land, lawn, size=0.03, cap=2500, seed=31, density=10.0, colours=('#4f7a30', '#5a8636', '#46702b'))
grass_drifts(land, lambda x, y: min(lawn(x, y), (math.hypot(x, y) - 1.3) / 0.03), size=0.018, cap=1200, seed=33, density=25.0,
             colours=('#4f7a30', '#5a8636', '#46702b'))                 # short tufts out to the rim

# ------------------------------------------------------------------ visitors on the square, the walks and at the ruin
SPOTS = [(-12.0, 0.0), (-9.5, 1.5), (6.0, -2.0), (18.0, 2.5), (-4.0, -12.0), (0.8, -30.0), (sx_ + 2.0, sy_ - 2.5), (px_ + 6.0, py_ + 1.0), (-30.0, -1.0)]
K.people([(x, y, gz(x, y) + 0.1) for x, y in SPOTS], PL.people_scale(1.5), seed=313)
R_TURN = Matrix.Rotation(math.radians(-15.0), 4, 'Z')   # the cathedral's south side to the camera, its west front at the left
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('early-christian-necropolis-of-pecs')
