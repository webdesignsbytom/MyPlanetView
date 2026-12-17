# The Palace of the Shaki Khans in the high-quality look (hq.py, parts.py), laid out in metres: the summer
# palace of 1797 inside Sheki's fortress, two storeys long and narrow under its deep wooden eaves on
# carved brackets and its hipped roof. Its front: the middle bay's great shebeke windows, a lattice of wood
# set with coloured glass, filling both storeys under arches of painted stalactites; the side bays' tall
# pointed niches with smaller shebeke windows, the walls between painted in blue, red and ochre; the beam
# between the storeys, the stone plinth; the pool before it with its fountain, the two old plane trees beside
# it, the garden's paths and roses, a stretch of the fortress wall of river stone with a round tower, people.
# Run: blender -b --factory-startup -P sheki.py -- sheki-1024.png 1024 sheki.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup(top='grass')
rng = random.Random(1797)
PL = Plan(0.056, origin=(0.0, -3.0))
S = PL.S
M['skPlaster'] = cavity(material('skPlaster', '#efe3c8', 0.85, vary='#e5d7b8', vary_scale=20, bump=0.08, bump_scale=300), 0.02, 0.55)
M['skStone'] = cavity(material('skStone', '#a89c8a', 0.9, vary='#968a78', vary_scale=60, bump=0.5, bump_scale=200), 0.02, 0.5)
M['skShebeke'] = mosaic('skShebeke', [(6, '#4a2f1c'), (2, '#b83a30'), (2, '#2b4f96'), (1, '#d9a63c'), (1, '#3a8a52'), (1, '#9fb8c0')], scale=1.0 / (0.11 * S), mortar='#3a2416', rough=0.2)
M['skPaint'] = mosaic('skPaint', [(7, '#efe3c8'), (2, '#2b56a3'), (1, '#b8622e'), (1, '#d9a63c')], scale=1.0 / (0.35 * S), mortar='#d8c8a6', rough=0.6)
M['skStalactite'] = mosaic('skStalactite', [(4, '#2b56a3'), (3, '#e4b54a'), (2, '#efe3c8'), (2, '#c8453a')], scale=1.0 / (0.2 * S), mortar='#1f3f7c', rough=0.5)
M['skWood'] = wood_material('skWood', '#7a4f2e', '#5a3820')
M['skRoof'] = banded(material('skRoof', '#5f6f63', 0.5, vary='#56655a', vary_scale=10, metallic=0.3), 'X', 1.0 / (0.6 * S), strength=0.3)
M['skRecess'] = material('skRecess', '#8a6a4a', 0.85)
M['skRiver'] = cavity(material('skRiver', '#a7a197', 0.9, vary='#8d877c', vary_scale=40, bump=0.6, bump_scale=160), 0.02, 0.45)
M['skPath'] = material('skPath', '#d9cdb4', 0.9, vary='#ccc0a5', vary_scale=40, bump=0.2, bump_scale=400)
M['skPool'] = material('skPool', '#3f8fb0', 0.05, vary='#4a9cbe', vary_scale=6, coat=0.8)
M['skPlane'] = material('skPlane', '#4f8a36', 0.85, vary='#5d9a40', vary_scale=14, bump=0.4, bump_scale=90)
M['skRose'] = mosaic('skRose', [(5, '#4f8a36'), (2, '#c8453a'), (1, '#e87aa0'), (1, '#f0c040')], scale=1.0 / (0.3 * S), mortar='#3f7a2c', rough=0.8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

X0, X1, Y0, Y1, FL, EAVES = -16.0, 16.0, -4.6, 4.6, 6.6, 13.0


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def stalactites(x, y, nx, ny, z, w, rows, cell=0.7):
    """Tiers of little painted pointed cells filling an arch's head, each tier narrower and further in."""
    for t in range(rows):
        n = max(1, int((w * (1.0 - t * 0.18)) / cell))
        span = w * (1.0 - t * 0.18)
        for k in range(n):
            u = -span / 2 + span * (k + 0.5) / n
            K.opening('stalactite', x - ny * u, y + nx * u, z + t * 0.6, span / n - 0.08, 0.55, nx, ny, 'pointed', 0.3 - 0.06 * t)


def shebeke(x, y, nx, ny, z, w, h, head=True):
    """A shebeke window: the glass lattice in its wooden frame with mullions, and, with `head`, an arch of
    painted stalactites over it inside a painted frame."""
    K.opening('wood', x, y, z - 0.25, w + 0.5, h + 0.5, nx, ny, 'rect', 0.3)
    K.opening('shebeke', x, y, z, w, h, nx, ny, 'rect', 0.36)
    for k in range(1, max(2, int(w / 1.4))):
        u = -w / 2 + w * k / max(2, int(w / 1.4))
        K.opening('wood', x - ny * u, y + nx * u, z, 0.12, h, nx, ny, 'rect', 0.42)
    K.opening('wood', x, y, z + h * 0.62, w, 0.12, nx, ny, 'rect', 0.42)
    if head:                                                                                       # a band of painted stalactites over it, framed in wood
        aw = w + 0.4
        K.opening('recess', x, y, z + h + 0.1, aw, 1.9, nx, ny, 'rect', 0.1)
        stalactites(x, y, nx, ny, z + h + 0.2, aw - 0.2, 3)
        K.relief('wood', x, y, nx, ny, -0.1, 0.22, [(u, z + h + v) for u, v in Kit.arch_band(aw + 0.5, 2.25, aw, 2.0, 'rect')])
        K.relief('paint', x, y, nx, ny, -0.1, 0.1, [(-aw / 2 - 0.9, z - 0.6), (aw / 2 + 0.9, z - 0.6), (aw / 2 + 0.9, z + h + 2.6), (-aw / 2 - 0.9, z + h + 2.6)])


# ------------------------------------------------------------------ the palace
K.box('plaster', X0, Y0, X1, Y1, -0.2, EAVES)
K.plinth('stone', rect(X0, Y0, X1, Y1), h=0.7, out=0.3)
K.band('wood', rect(X0, Y0, X1, Y1), FL - 0.25, FL + 0.25, 0.25)                                    # the beam between the storeys
K.band('wood', rect(X0, Y0, X1, Y1), EAVES - 0.7, EAVES - 0.4, 0.2)
for x in (-5.4, 5.4):                                                                               # the middle bay's framing piers
    K.relief('wood', x, Y0, 0.0, -1.0, -0.1, 0.3, [(-0.3, 0.7), (0.3, 0.7), (0.3, EAVES - 0.6), (-0.3, EAVES - 0.6)])
for z in (0.9, FL + 0.6):                                                                           # the middle bay: a great shebeke on each storey
    shebeke(0.0, Y0, 0.0, -1.0, z, 8.0, 3.0)
for u in (-13.0, -9.0, 9.0, 13.0):                                                                  # the side bays: tall niches with smaller shebekes
    for z, h in ((0.9, 2.6), (FL + 0.6, 2.6)):
        K.relief('paint', u, Y0, 0.0, -1.0, -0.1, 0.1, [(-1.8, z - 0.4), (1.8, z - 0.4), (1.8, z + 5.2), (-1.8, z + 5.2)])
        K.opening('recess', u, Y0, z, 2.8, 4.6, 0.0, -1.0, 'pointed', 0.25)
        K.relief('wood', u, Y0, 0.0, -1.0, -0.1, 0.25, [(uu, z + vv) for uu, vv in Kit.arch_band(3.2, 4.85, 2.8, 4.6, 'pointed')])
        shebeke(u, Y0 - 0.12, 0.0, -1.0, z + 0.2, 2.2, h, head=False)
        stalactites(u, Y0 - 0.1, 0.0, -1.0, z + h + 0.5, 2.6, 2, cell=0.6)
K.opening('door', -9.0, Y0 - 0.2, 0.9, 1.4, 2.2, 0.0, -1.0, 'rect', 0.2)
for y in (-2.0, 2.0):                                                                               # the ends: a niche and shebeke on each storey
    for x, nx in ((X0, -1.0), (X1, 1.0)):
        for z in (0.9, FL + 0.6):
            K.relief('paint', x, y, nx, 0.0, -0.1, 0.1, [(-1.5, z - 0.4), (1.5, z - 0.4), (1.5, z + 4.6), (-1.5, z + 4.6)])
            K.opening('recess', x, y, z, 2.2, 4.0, nx, 0.0, 'pointed', 0.25)
            shebeke(x + nx * 0.12, y, nx, 0.0, z + 0.2, 1.7, 2.3, head=False)
for x in (-12.0, -6.0, 0.0, 6.0, 12.0):                                                             # the plain back's small windows
    for z in (2.2, FL + 2.0):
        K.window(x, Y1, z, 1.2, 1.8, 0.0, 1.0, frame='wood', glass='glass', sill=True, bars=True)
# the deep eaves on their brackets, and the hipped roof
K.band('wood', rect(X0, Y0, X1, Y1), EAVES - 0.35, EAVES + 0.15, 2.3)
K.band('paint', rect(X0, Y0, X1, Y1), EAVES - 0.35, EAVES - 0.05, 2.25)
for k in range(27):
    x = X0 + 0.6 + k * (X1 - X0 - 1.2) / 26
    for y, ny in ((Y0, -1.0), (Y1, 1.0)):
        K.side_prism('wood', x, y, 0.0, ny, 0.25, [(-0.1, EAVES - 1.6), (0.3, EAVES - 1.6), (2.1, EAVES - 0.4), (-0.1, EAVES - 0.35)])
for k in range(8):
    y = Y0 + 0.6 + k * (Y1 - Y0 - 1.2) / 7
    for x, nx in ((X0, -1.0), (X1, 1.0)):
        K.side_prism('wood', x, y, nx, 0.0, 0.25, [(-0.1, EAVES - 1.6), (0.3, EAVES - 1.6), (2.1, EAVES - 0.4), (-0.1, EAVES - 0.35)])
K.hip('roof', X0, Y0, X1, Y1, EAVES + 0.15, 4.2, over=2.3)
for x in (-10.0, 10.0):
    K.chimney(x, 1.5, EAVES + 2.0, 3.4, w=0.9, role='stone', cap='wood')

# ------------------------------------------------------------------ the pool, fountain, garden and the two old plane trees
slab('path', M['skPath'], [PL.xy(x, y) for x, y in rect(-6.0, -30.0, 6.0, Y0 - 0.4)], G - 0.003, G, margin=0.006)
slab('frontPath', M['skPath'], [PL.xy(x, y) for x, y in rect(X0 - 1.0, Y0 - 3.2, X1 + 1.0, Y0 - 0.4)], G - 0.0025, G + 0.0004, margin=0.006)
K.box('stone', -3.6, -17.4, 3.6, -8.0, -0.2, 0.55)
K.box('stone', -3.0, -16.8, 3.0, -8.6, 0.0, 0.58)
slab('pool', M['skPool'], [PL.xy(x, y) for x, y in rect(-2.9, -16.7, 2.9, -8.7)], PL.p(0, 0, 0.6).z, PL.p(0, 0, 0.66).z, margin=0.004, ground=False)
lathe('fountain', M['skStone'], [(0.6 * S, 0.0), (0.4 * S, 0.5 * S), (0.18 * S, 0.6 * S), (0.18 * S, 1.3 * S), (0.5 * S, 1.45 * S), (0.0, 1.6 * S)],
      PL.p(0.0, -12.7, 0.62), segs=16)
lathe('jet', M['white'], [(0.08 * S, 0.0), (0.04 * S, 1.6 * S), (0.0, 1.8 * S)], PL.p(0.0, -12.7, 2.2), segs=8)
for x0, x1 in ((-15.0, -7.0), (7.0, 15.0)):                                                         # the rose beds
    slab(f'roses{x0:.0f}', M['skRose'], [PL.xy(x, y) for x, y in rect(x0, -16.0, x1, -9.0)], G - 0.002, G + 0.0012, margin=0.006, ground=False)
    K.band('stone', rect(x0, -16.0, x1, -9.0), 0.0, 0.3, 0.2)
for x, y in ((-20.0, -4.0), (19.5, -1.0)):                                                          # the two plane trees of 1530
    lathe(f'chinarTrunk{x:.0f}', M['trunk'], [(1.4 * S, 0.0), (1.0 * S, 3.0 * S), (0.8 * S, 9.0 * S), (0.0, 9.0 * S)], PL.p(x, y, 0.0), segs=16)
    tree(f'chinar{x:.0f}', *PL.xy(x, y), h=16.0 * S, r=4.8 * S, mat='skPlane')

# ------------------------------------------------------------------ a stretch of the fortress wall and its round tower
WALL = [(-22.0, 7.0), (-12.0, 16.0), (4.0, 20.0)]
for (ax, ay), (bx, by) in zip(WALL, WALL[1:]):
    length, a = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    K.turned_box('river', (ax + bx) / 2, (ay + by) / 2, length + 0.4, 2.0, -0.2, 7.0, a)
    K.turned_box('stone', (ax + bx) / 2, (ay + by) / 2, length + 0.6, 2.3, 6.7, 7.0, a)
K.merlons(WALL, 7.0, closed=False, w=0.9, h=1.1, step=1.8, depth=0.8, role='river')
lathe('tower', M['skRiver'], [(3.6 * S, 0.0), (3.3 * S, 9.0 * S), (0.0, 9.0 * S)], PL.p(-12.0, 16.0, -0.2), segs=24)
K.merlons([(-12.0 + 3.1 * math.cos(k * math.pi / 6), 16.0 + 3.1 * math.sin(k * math.pi / 6)) for k in range(12)], 8.8, closed=True, w=0.85, h=1.1,
          step=1.5, depth=0.7, role='river')
K.people([(rng.uniform(-5.0, 5.0), rng.uniform(-26.0, -18.0)) for _ in range(5)] + [(rng.uniform(-14.0, 14.0), rng.uniform(-7.0, -5.6)) for _ in range(4)],
         PL.people_scale(), seed=1797)

K.build({'plaster': M['skPlaster'], 'stone': M['skStone'], 'wood': M['skWood'], 'shebeke': M['skShebeke'], 'paint': M['skPaint'],
         'stalactite': M['skStalactite'], 'recess': M['skRecess'], 'roof': M['skRoof'], 'glass': M['window'], 'door': M['door'], 'river': M['skRiver'],
         'brick': M['skStone'], 'trim': M['skWood']})

TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('sheki')
