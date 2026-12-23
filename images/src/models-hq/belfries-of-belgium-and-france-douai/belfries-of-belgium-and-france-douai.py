# The Belfry of Douai, France, one of the Belfries of Belgium and France, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres and kept low, as a museum model: the pale stone Gothic belfry in the middle, its
# square shaft with stepped corner buttresses, string courses, tall pointed windows and the bell stage's louvred
# openings, the clock, the parapet gallery with its pinnacles and four corner turrets under slate spires, the steep
# slate pyramid with its dormers in two tiers, the lantern and its spirelet with a gilt finial; the Gothic town hall
# wings either side with tall pointed windows, slate roofs, dormers and a crow-stepped west gable; the paved square
# before it, Flemish brick houses with stepped gables round it, lime trees, and townspeople on the square.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P belfries-of-belgium-and-france-douai.py -- belfries-of-belgium-and-france-douai-1024.png 1024 belfries-of-belgium-and-france-douai.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.026)
S = PL.S
BX, BY, HW = 0.0, 12.0, 6.0                          # the belfry's middle and half width, metres
SHAFT = 36.0                                         # the shaft's top, under the parapet gallery
ROOF0, ROOF_H = 37.8, 14.5                           # the slate pyramid's foot and height

# ------------------------------------------------------------------ materials
STONE = material('dwStone', '#ddd6c6', 0.75, vary='#d1c9b7', vary_scale=60, bump=0.15, bump_scale=400)
TRIM = material('dwTrim', '#cfc6b2', 0.7, vary='#c3b9a4', vary_scale=60, bump=0.15, bump_scale=400)
SLATE = banded(material('dwSlate', '#555a62', 0.55, vary='#4b5058', vary_scale=150), 'Z', 0.314 / (0.45 * S), strength=0.3)   # the slates' courses
DARK = material('dwDark', '#2a2a2c', 0.9)
RECESS = material('dwRecess', '#b2a993', 0.85)
BRICK = material('dwBrick', '#a65f43', 0.85, vary='#985639', vary_scale=200, bump=0.2, bump_scale=900)
BRICK2 = material('dwBrickDark', '#8e4f3a', 0.85, vary='#82482f', vary_scale=200, bump=0.2, bump_scale=900)
TILE = material('dwTile', '#6f3626', 0.75, vary='#663122', vary_scale=120)   # darker than the brick, so the roofs read
WHITE = material('dwWhite', '#f0ece2', 0.6)
FACE = material('dwClock', '#e9e2cf', 0.5)

# ------------------------------------------------------------------ the ground: the town's square and lawns
land = Land(grass=('#5a8a36', '#4e7c2f'), earth='#4d6f33', cut='#4a6a31')
land.build()
K = Kit(PL)


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(x * S, y * S) / S


# ------------------------------------------------------------------ the belfry: the shaft, its buttresses, windows and clock
OUT = [(BX - HW, BY - HW), (BX + HW, BY - HW), (BX + HW, BY + HW), (BX - HW, BY + HW)]
FACES = [((BX, BY - HW), (0.0, -1.0)), ((BX + HW, BY), (1.0, 0.0)), ((BX, BY + HW), (0.0, 1.0)), ((BX - HW, BY), (-1.0, 0.0))]
K.box('stone', BX - HW, BY - HW, BX + HW, BY + HW, -0.3, SHAFT)
K.plinth('trim', OUT, h=1.6, out=0.4)
for z in (12.0, 22.0, 30.0):
    K.string_course('trim', OUT, z, out=0.35, h=0.45)
for cx, cy in OUT:                                                    # stepped buttresses either side of each corner
    ex, ey = math.copysign(1.0, cx - BX), math.copysign(1.0, cy - BY)
    K.buttress(cx, cy - ey, ex, 0.0, 1.4, 1.5, 29.0, steps=3, role='stone')
    K.buttress(cx - ex, cy, 0.0, ey, 1.4, 1.5, 29.0, steps=3, role='stone')
for (fx, fy), (nx, ny) in FACES:
    K.gothic_window(fx, fy, 14.0, 2.4, 6.4, nx, ny, lights=2, frame='trim', glass='glass', depth=0.45)
    K.gothic_window(fx, fy, 23.2, 3.0, 5.8, nx, ny, lights=2, frame='trim', glass='dark', depth=0.45)
    K.opening('recess', fx, fy, 2.0, 2.6, 7.0, nx, ny, 'pointed', 0.3)
    c = PL.p(fx + nx * 0.3, fy + ny * 0.3, 32.8)
    q = Vector((nx, ny, 0.0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cylinder(f'dwClockRing{nx:+.0f}{ny:+.0f}', M['gold'], 2.0 * S, 0.12 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(c) @ q)
    cylinder(f'dwClock{nx:+.0f}{ny:+.0f}', FACE, 1.75 * S, 0.2 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(c) @ q)
    tx, ty = -ny, nx
    bar(f'dwHandA{nx:+.0f}{ny:+.0f}', DARK, PL.p(fx + nx * 0.55, fy + ny * 0.55, 32.8), PL.p(fx + nx * 0.55 + tx, fy + ny * 0.55 + ty, 33.3), 0.18 * S)
    bar(f'dwHandB{nx:+.0f}{ny:+.0f}', DARK, PL.p(fx + nx * 0.55, fy + ny * 0.55, 32.8), PL.p(fx + nx * 0.55, fy + ny * 0.55, 34.3), 0.18 * S)

# the parapet gallery on its corbels, pinnacles at the middle of each side, the corner turrets and their spires
G0 = [(BX - HW - 0.7, BY - HW - 0.7), (BX + HW + 0.7, BY - HW - 0.7), (BX + HW + 0.7, BY + HW + 0.7), (BX - HW - 0.7, BY + HW + 0.7)]
K.band('trim', OUT, SHAFT - 0.6, SHAFT, 0.35)
K.band('trim', OUT, SHAFT, SHAFT + 0.4, 0.75)
K.parapet(G0, SHAFT + 0.4, closed=True, h=1.3, spacing=0.75, role='trim')
for (fx, fy), (nx, ny) in FACES:
    K.pinnacle(fx + nx * 0.7, fy + ny * 0.7, SHAFT + 0.4, 5.5, 0.8, shaft='trim', top='trim')
for cx, cy in OUT:
    tx, ty = cx + (0.9 if cx > BX else -0.9), cy + (0.9 if cy > BY else -0.9)
    lathe(f'dwTurret{cx:+.0f}{cy:+.0f}', STONE, [(0.4 * S, 0.0), (1.7 * S, 2.2 * S), (1.7 * S, 9.6 * S), (1.95 * S, 9.9 * S), (1.95 * S, 10.3 * S)],
          PL.p(tx, ty, SHAFT - 6.0), segs=8)
    K.spire(tx, ty, SHAFT + 4.3, 2.0, 7.5, SLATE, sides=8, finial='ball', finial_mat=M['gold'], name=f'dwTurretSpire{cx:+.0f}{cy:+.0f}')

# the slate pyramid with dormers in two tiers, the lantern and its spirelet
K.hip('slate', BX - HW, BY - HW, BX + HW, BY + HW, ROOF0, ROOF_H, over=0.2)
for (fx, fy), (nx, ny) in FACES:
    for z, w, h in ((ROOF0 + 2.6, 1.8, 2.4), (ROOF0 + 7.4, 1.3, 1.8)):
        inset = (z - ROOF0) / ROOF_H * (HW + 0.2)
        K.dormer(fx - nx * inset, fy - ny * inset, z, w, h, nx, ny, wall='trim', roof='slate', glass='dark', out=1.5)
LZ = ROOF0 + ROOF_H - 2.4
K.box('trim', BX - 1.7, BY - 1.7, BX + 1.7, BY + 1.7, LZ, LZ + 3.6)
for (fx, fy), (nx, ny) in FACES:
    K.opening('dark', BX + nx * 1.7, BY + ny * 1.7, LZ + 0.8, 1.2, 2.2, nx, ny, 'pointed', 0.3)
K.band('trim', [(BX - 1.7, BY - 1.7), (BX + 1.7, BY - 1.7), (BX + 1.7, BY + 1.7), (BX - 1.7, BY + 1.7)], LZ + 3.6, LZ + 4.0, 0.3)
K.spire(BX, BY, LZ + 4.0, 2.0, 6.5, SLATE, sides=8, finial='ball', finial_mat=M['gold'], name='dwLanternSpire')


# ------------------------------------------------------------------ the town hall wings either side: Gothic windows, slate roofs, dormers, the stepped west gable
def wing(x0, x1, h, ridge):
    """A town hall wing from x0 to x1, its front on y = 6 to the square, h high to the eaves, its slate roof ridged at
    `ridge` with dormers along the front."""
    y0, y1 = BY - 6.0, BY + 6.0
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone', x0, y0, x1, y1, -0.3, h)
    K.plinth('trim', out, h=1.2, out=0.3)
    K.string_course('trim', out, 5.6, out=0.25, h=0.35)
    K.cornice('trim', out, h, out=0.6, h=0.8)
    K.prism_x('slate', x0 + 0.2, x1 - 0.2, coursed_profile(y0 - 0.7, y1 + 0.7, h - 0.1, (y0 + y1) / 2, ridge, 9, lip=0.14))
    n = max(2, int(abs(x1 - x0) / 4.2))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        K.gothic_window(x, y0, 1.6, 1.6, 3.4, 0.0, -1.0, lights=2, frame='trim', glass='glass', depth=0.4)
        K.gothic_window(x, y0, 6.6, 1.8, h - 8.2, 0.0, -1.0, lights=2, frame='trim', glass='glass', depth=0.4)
        if k % 2 == 0:
            K.dormer(x, y0 + 1.8, h + 1.2, 1.4, 2.0, 0.0, -1.0, wall='trim', roof='slate', glass='glass', out=1.6)


wing(-30.0, -HW, 13.0, 23.0)
wing(HW, 24.0, 12.0, 21.5)
K.stepped_gable('stone', -30.0, BY + 6.0, -30.0, BY - 6.0, 13.0, 10.0, steps=5, d0=-0.4, d1=0.25, coping='trim')
K.gothic_window(-30.0, BY, 4.0, 2.4, 6.5, -1.0, 0.0, lights=2, frame='trim', glass='glass', depth=0.4)
K.portal(BX, BY - HW, 0.0, 2.4, 4.2, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='recess', door='door', step=0.4)


# ------------------------------------------------------------------ Flemish brick houses round the square, their stepped gables to the camera
def house(fx, fy, w, d, h, gh, wall):
    """A Flemish town house, its front centred on (fx, fy) facing the camera: brick with stone bands, cross
    windows in their pointed recesses, a door, the crow-stepped gable with its coping and the tiled roof behind."""
    K.box(wall, fx - w / 2, fy, fx + w / 2, fy + d, -0.3, h)
    K.stepped_gable(wall, fx - w / 2, fy, fx + w / 2, fy, h, gh, steps=5, d0=-0.5, d1=0.12, coping='trim')
    K.prism_y('tile', fy + 0.4, fy + d, coursed_profile(fx - w / 2 + 0.1, fx + w / 2 - 0.1, h - 0.05, fx, h + gh - 0.6, 7, lip=0.12))
    K.relief('trim', fx, fy, 0.0, -1.0, -0.1, 0.2, [(-w / 2, h - 0.25), (w / 2, h - 0.25), (w / 2, h + 0.05), (-w / 2, h + 0.05)])
    floors = max(1, int((h - 3.2) / 3.1))
    for u in ((-w * 0.24, w * 0.24) if w > 6.2 else (0.0,)):
        K.opening('recessB', fx + u, fy, 3.1, 2.1, floors * 3.1 + 0.4, 0.0, -1.0, 'pointed', 0.24)
        for f in range(floors):
            K.window(fx + u, fy, 3.5 + 3.1 * f, 1.15, 2.0, 0.0, -1.0, frame='white', glass='glass', sill=False, bars=True, depth=0.3)
    K.opening('door', fx, fy, 0.0, 1.2, 2.4, 0.0, -1.0, 'round', 0.3)
    K.window(fx, fy, h + gh * 0.28, 0.8, 1.4, 0.0, -1.0, shape='round', frame='white', glass='glass', sill=False, bars=False, depth=0.3)


for k, (fx, w, h, gh) in enumerate(((-40.0, 7.0, 10.0, 6.0), (-32.5, 6.0, 11.5, 5.5), (-25.5, 6.5, 9.5, 5.5), (25.5, 6.5, 10.5, 5.5), (32.5, 6.0, 9.5, 6.0), (40.0, 7.0, 11.0, 6.0))):
    house(fx, -22.0 + 0.8 * (k % 2), w, 10.0, h, gh, 'brick' if k % 3 else 'brick2')
for k, (fx, fy, w, h) in enumerate(((-44.0, -4.0, 7.0, 10.5), (-37.0, -4.5, 6.5, 9.5), (37.5, -4.5, 6.5, 10.0), (44.0, -4.0, 6.5, 9.0))):
    house(fx, fy, w, 9.0, h, 5.5, 'brick2' if k % 2 else 'brick')
K.build({'stone': STONE, 'trim': TRIM, 'slate': SLATE, 'dark': DARK, 'recess': RECESS, 'recessB': RECESS, 'glass': M['glass'], 'door': M['door'],
         'brick': BRICK, 'brick2': BRICK2, 'tile': TILE, 'white': WHITE}, 'dw')

# ------------------------------------------------------------------ the square's paving, the lime trees, the lawns
paving_strip('dwSquare', -21.0 * S, -9.0 * S, 21.0 * S, -9.0 * S, 28.0 * S, tile=2.0 * S, gap=0.15 * S)
paving_strip('dwStreet', -43.0 * S, -27.0 * S, 43.0 * S, -27.0 * S, 7.0 * S, tile=1.5 * S, gap=0.12 * S)
BUILT = [(-31.0, -24.0, 25.0, 19.0), (-44.5, -23.0, -21.5, -11.0), (21.5, -23.0, 44.5, -11.0), (-48.5, -5.5, -33.0, 5.5), (33.0, -5.5, 48.0, 5.5),
         (-43.5, -31.0, 43.5, -23.0)]


def outside(x, y, bx0, by0, bx1, by1):
    """How far tile point (x, y) is outside a rectangle given in metres, tile units."""
    return max(bx0 * S - x, x - bx1 * S, by0 * S - y, y - by1 * S)


def lawn(x, y):
    """Above 0 on the open lawns, clear of the buildings, the square and the street."""
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02] + [outside(x, y, *b) / 0.02 for b in BUILT])


for k, (cx, cy, r) in enumerate(((-16.0, -40.0, 7.0), (14.0, -42.0, 7.0), (-4.0, -49.0, 4.5), (-38.0, 22.0, 7.5), (34.0, 26.0, 7.5), (0.0, 36.0, 8.0), (-48.0, 10.0, 5.0), (48.0, 12.0, 5.0))):
    wood(land, lambda x, y, cx=cx, cy=cy, r=r: min(1.0 - math.hypot(x - cx * S, y - cy * S) / (r * S), lawn(x, y) - 2.0), kind='broadleaf', size=0.07,
         density=1.8, cap=9, gaps=0.05, edge=0.05, seed=40 + k, colours=('#4a7634', '#55803a', '#3f6b2e'))
grass_drifts(land, lawn, size=0.03, cap=3400, seed=31, density=14.0, colours=('#4f7a30', '#5a8636', '#46702b'))
grass_drifts(land, lambda x, y: min(lawn(x, y), (math.hypot(x, y) - 1.3) / 0.03), size=0.018, cap=1200, seed=33, density=25.0,
             colours=('#4f7a30', '#5a8636', '#46702b'))                 # short tufts out to the rim

# ------------------------------------------------------------------ townspeople on the square and the street
SPOTS = [(-8.0, -6.0), (-5.5, -7.0), (6.0, -12.0), (12.0, -4.0), (-14.0, -16.0), (2.0, -20.0), (-30.0, -27.0), (24.0, -28.0), (-2.0, -1.5)]
K.people([(x, y, gz(x, y) + 0.1) for x, y in SPOTS], PL.people_scale(1.5), seed=1380)
R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the belfry's front and the square to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('belfries-of-belgium-and-france-douai')
