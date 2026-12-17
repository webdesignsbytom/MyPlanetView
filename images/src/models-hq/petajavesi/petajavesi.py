# Petäjävesi Old Church in the high-quality look (hq.py, parts.py), laid out in metres: the Lutheran log
# church of the 1760s on an equal-armed cross, its walls of tarred logs with their ends crossing at every
# corner, small windows and doors, the steep shingled roofs over the four arms with their boarded gables;
# over the crossing the octagonal log drum, its bell-shaped shingle roof, the lantern with its openings,
# the cupola and cross; the bell tower of 1821 against the west arm, boarded, its octagonal belfry, its
# roof, lantern and spire; the churchyard's fieldstone wall and its roofed gate, the lake behind, spruces,
# birches and a few people.
# Run: blender -b --factory-startup -P petajavesi.py -- petajavesi-1024.png 1024 petajavesi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(584)
PL = Plan(0.0515, origin=(-2.0, -1.0))
S = PL.S
M['pjLogs'] = banded(material('pjLogs', '#7a5840', 0.8, vary='#6c4d37', vary_scale=30, bump=0.3, bump_scale=200), 'Z', 1.0 / (0.26 * S), strength=0.5)
M['pjBoards'] = banded(material('pjBoards', '#86654a', 0.8, vary='#785a41', vary_scale=30, bump=0.2, bump_scale=200), 'X', 1.0 / (0.22 * S), strength=0.35)
M['pjBoardsY'] = banded(material('pjBoardsY', '#86654a', 0.8, vary='#785a41', vary_scale=30, bump=0.2, bump_scale=200), 'Y', 1.0 / (0.22 * S), strength=0.35)
M['pjShingle'] = banded(material('pjShingle', '#5e4d40', 0.85, vary='#544437', vary_scale=14, bump=0.2, bump_scale=300), 'Z', 1.0 / (0.2 * S), strength=0.4)
M['pjFrame'] = material('pjFrame', '#d9cdb5', 0.6)
M['pjWall'] = cavity(material('pjWall', '#8d877c', 0.9, vary='#7d776c', vary_scale=40, bump=0.5, bump_scale=90), 0.02, 0.5)
M['pjSand'] = material('pjSand', '#cbbf9f', 0.95, vary='#c0b393', vary_scale=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

HW, ARM, WH, RIDGE = 4.0, 11.0, 6.5, 12.6                                                        # an arm's half width, its end, the eaves and ridge


def octagon(cx, cy, rv):
    return [(cx + rv * math.cos(math.pi / 8 + k * math.pi / 4), cy + rv * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def oct_faces(cx, cy, rv):
    rf = rv * math.cos(math.pi / 8)
    return [(cx + rf * math.cos((k + 1) * math.pi / 4), cy + rf * math.sin((k + 1) * math.pi / 4), math.cos((k + 1) * math.pi / 4), math.sin((k + 1) * math.pi / 4)) for k in range(8)]


def roof_rings(role, rings):
    """Quads between successive octagonal rings of (x, y, z) points, a cap on the last."""
    bm, pl = K.bm(role), K.pl
    vs = [[bm.verts.new(pl.p(*p)) for p in ring] for ring in rings]
    for a, b in zip(vs, vs[1:]):
        for k in range(8):
            bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
    bm.faces.new(vs[-1])


def log_ends(x, y, h):
    """The crossing log ends at a corner."""
    for k in range(int(h / 0.52)):
        z = 0.1 + 0.52 * k
        K.box('logs', x - 0.45, y - 0.13, x + 0.45, y + 0.13, z, z + 0.24)
        K.box('logs', x - 0.13, y - 0.45, x + 0.13, y + 0.45, z + 0.26, z + 0.5)


# ------------------------------------------------------------------ the four arms
ARMS = ((-ARM, -HW, -HW, HW), (HW, -HW, ARM, HW), (-HW, -ARM, HW, -HW), (-HW, HW, HW, ARM))
for x0, y0, x1, y1 in ARMS:
    K.box('logs', x0, y0, x1, y1, -0.2, WH)
K.box('logs', -HW, -HW, HW, HW, -0.2, WH)
K.prism_x('shingle', -ARM - 0.5, ARM + 0.5, [(-HW - 0.6, WH - 0.1), (HW + 0.6, WH - 0.1), (0.0, RIDGE)])
K.prism_y('shingle', -ARM - 0.5, ARM + 0.5, [(-HW - 0.6, WH - 0.1), (HW + 0.6, WH - 0.1), (0.0, RIDGE)])
for x, y, nx, ny, bm in ((-ARM - 0.5, 0.0, -1.0, 0.0, 'boardsY'), (ARM + 0.5, 0.0, 1.0, 0.0, 'boardsY'), (0.0, -ARM - 0.5, 0.0, -1.0, 'boards'), (0.0, ARM + 0.5, 0.0, 1.0, 'boards')):
    K.relief(bm, x, y, nx, ny, -0.3, 0.08, [(-HW - 0.2, WH - 0.1), (HW + 0.2, WH - 0.1), (0.0, RIDGE - 0.35)])
    K.window(x, y, WH + 1.8, 0.8, 1.2, nx, ny, frame='frame', glass='glass', sill=False, depth=0.3)
for x, y in ((-ARM, -HW), (-ARM, HW), (ARM, -HW), (ARM, HW), (-HW, -ARM), (HW, -ARM), (-HW, ARM), (HW, ARM),
             (-HW, -HW), (HW, -HW), (-HW, HW), (HW, HW)):
    log_ends(x, y, WH)
for x0, y0, x1, y1 in ARMS:                                                                       # windows down each arm's sides
    if x1 - x0 > y1 - y0:
        for y, ny in ((y0, -1.0), (y1, 1.0)):
            K.window((x0 + x1) / 2, y, 2.4, 1.1, 1.6, 0.0, ny, frame='frame', glass='glass', depth=0.3)
    else:
        for x, nx in ((x0, -1.0), (x1, 1.0)):
            K.window(x, (y0 + y1) / 2, 2.4, 1.1, 1.6, nx, 0.0, frame='frame', glass='glass', depth=0.3)
K.portal(0.0, -ARM, 0.0, 1.6, 2.8, 0.0, -1.0, orders=1, shape='rect', frame='frame', inner='shade', step=0.25)
K.box('boards', -1.6, -ARM - 1.6, 1.6, -ARM, 2.9, 3.1)                                          # the little roof over the south door
K.prism_y('shingle', -ARM - 1.8, -ARM, [(-1.8, 3.1), (1.8, 3.1), (0.0, 4.2)])

# ------------------------------------------------------------------ the drum, its roof, lantern and cupola over the crossing
DRUM = octagon(0.0, 0.0, 4.4)
K.solid('logs', DRUM, WH, 14.0)
for mx, my, nx, ny in oct_faces(0.0, 0.0, 4.4):
    K.window(mx, my, 12.2, 0.7, 1.1, nx, ny, frame='frame', glass='glass', sill=False, depth=0.3)
roof_rings('shingle', [[(x, y, 13.95) for x, y in octagon(0.0, 0.0, 5.0)], [(x, y, 15.2) for x, y in octagon(0.0, 0.0, 3.8)],
                       [(x, y, 16.6) for x, y in octagon(0.0, 0.0, 1.7)]])
LAN = octagon(0.0, 0.0, 1.55)
K.solid('boards', LAN, 16.5, 18.4)
for mx, my, nx, ny in oct_faces(0.0, 0.0, 1.55):
    K.opening('dark', mx, my, 16.9, 0.45, 1.1, nx, ny, 'round', 0.3)
lathe('cupola', M['pjShingle'], [(r * S, z * S) for r, z in ((1.85, 0.0), (1.9, 0.3), (1.5, 1.1), (0.8, 1.8), (0.35, 2.4), (0.18, 2.9))], PL.p(0.0, 0.0, 18.4), segs=8, smooth=True)
cylinder('crossStem', M['iron'], 0.06 * S, 1.6 * S, PL.p(0.0, 0.0, 21.2), segs=6)
bar('crossBar', M['iron'], PL.p(-0.45, 0.0, 22.2), PL.p(0.45, 0.0, 22.2), 0.09 * S)

# ------------------------------------------------------------------ the bell tower against the west arm
TX0, TX1, TW, TH = -ARM - 5.0, -ARM - 0.3, 2.35, 9.0
TCX = (TX0 + TX1) / 2
K.box('boardsY', TX0, -TW, TX1, TW, -0.2, TH)
K.portal(TX0, 0.0, 0.0, 1.4, 2.6, -1.0, 0.0, orders=1, shape='rect', frame='frame', inner='shade', step=0.25)
K.window(TCX, -TW, 4.6, 0.7, 1.1, 0.0, -1.0, frame='frame', glass='glass', sill=False, depth=0.3)
K.band('shingle', [(TX0, -TW), (TX1, -TW), (TX1, TW), (TX0, TW)], TH - 0.3, TH + 0.1, 0.5)
BEL = octagon(TCX, 0.0, 2.5)
K.solid('boards', BEL, TH, 12.8)
for mx, my, nx, ny in oct_faces(TCX, 0.0, 2.5):
    K.opening('frame', mx, my, 9.6, 0.95, 2.4, nx, ny, 'round', 0.3)
    K.opening('dark', mx, my, 9.75, 0.65, 2.1, nx, ny, 'round', 0.4)
roof_rings('shingle', [[(x, y, 12.75) for x, y in octagon(TCX, 0.0, 3.0)], [(x, y, 14.3) for x, y in octagon(TCX, 0.0, 1.3)]])
TLAN = octagon(TCX, 0.0, 1.15)
K.solid('boards', TLAN, 14.2, 15.8)
for mx, my, nx, ny in oct_faces(TCX, 0.0, 1.15):
    K.opening('dark', mx, my, 14.5, 0.35, 0.9, nx, ny, 'round', 0.3)
lathe('towerSpire', M['pjShingle'], [(1.35 * S, 0.0), (1.35 * S, 0.2 * S), (0.6 * S, 1.2 * S), (0.12 * S, 4.4 * S)], PL.p(TCX, 0.0, 15.8), segs=8, smooth=True)
cylinder('towerCross', M['iron'], 0.05 * S, 1.4 * S, PL.p(TCX, 0.0, 20.0), segs=6)
bar('towerCrossBar', M['iron'], PL.p(TCX - 0.4, 0.0, 20.9), PL.p(TCX + 0.4, 0.0, 20.9), 0.08 * S)

# ------------------------------------------------------------------ the churchyard, its wall and gate, the lake, trees and people
CX0, CY0, CX1, CY1 = -22.0, -18.0, 15.0, 15.0
for x0, y0, x1, y1 in ((CX0, CY0, -1.6, CY0 + 1.0), (1.6, CY0, CX1, CY0 + 1.0), (CX0, CY1 - 1.0, CX1, CY1), (CX0, CY0, CX0 + 1.0, CY1), (CX1 - 1.0, CY0, CX1, CY1)):
    K.box('wall', x0, y0, x1, y1, -0.2, 1.1)
for x in (-1.9, 1.5):                                                                             # the roofed gate
    K.box('boards', x, CY0 - 0.2, x + 0.4, CY0 + 1.2, -0.2, 2.8)
K.prism_y('shingle', CY0 - 0.6, CY0 + 1.6, [(-2.5, 2.7), (2.5, 2.7), (0.0, 4.0)])
slab('path', M['pjSand'], [PL.xy(x, y) for x, y in ((-1.4, -40.0), (1.4, -40.0), (1.4, -ARM - 1.6), (-1.4, -ARM - 1.6))], G - 0.003, G, margin=0.005)
slab('lake', M['water'], [PL.xy(x, y) for x, y in ((18.5, 40.0), (18.5, -4.0), (22.0, -12.0), (28.0, -20.0), (60.0, -20.0), (60.0, 40.0))], G - 0.003, G, margin=0.005)
slab('shore', M['pjSand'], [PL.xy(x, y) for x, y in ((16.5, 40.0), (16.5, -4.5), (20.2, -13.0), (26.4, -21.5), (28.0, -20.0), (22.0, -12.0), (18.5, -4.0), (18.5, 40.0))], G - 0.003, G, margin=0.005)
for x, y in ((-26.0, -6.0), (-24.0, 12.0), (-12.0, 20.0), (4.0, 21.0), (-18.0, -22.0), (12.0, -22.0)):
    if PL.r(x, y) < PL.reach - 3.0:
        fir(f'spruce{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(10.0, 13.0) * S, r=2.6 * S)
for x, y in ((-16.0, 9.0), (9.0, -14.0), (10.0, 10.0)):
    tree(f'birch{x:.0f}{y:.0f}', *PL.xy(x, y), h=8.0 * S, r=2.2 * S, mat='leaf')
K.people([(rng.uniform(-1.0, 1.0), rng.uniform(-26.0, -14.0)) for _ in range(3)] + [(rng.uniform(-18.0, 10.0), rng.uniform(-16.0, -13.0)) for _ in range(4)],
         PL.people_scale(), seed=584)

K.build({'logs': M['pjLogs'], 'boards': M['pjBoards'], 'boardsY': M['pjBoardsY'], 'shingle': M['pjShingle'], 'frame': M['pjFrame'], 'wall': M['pjWall'],
         'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('petajavesi')
