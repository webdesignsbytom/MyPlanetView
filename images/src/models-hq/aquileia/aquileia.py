# Aquileia in the high-quality look (hq.py, parts.py, scenery.py): the Patriarchal Basilica and the Roman town.
# The basilica's long Romanesque nave and aisles in warm stone under terracotta roofs, round-arched clerestory
# and aisle windows, the oculus in its west gable; the transept and the polygonal apse to the east; before it
# the low portico, the "Chiesa dei Pagani" and the broken octagon of the baptistery's walls. Beside it the
# campanile, 73 metres of pale stone from the Roman amphitheatre: its shaft marked by string courses and slits,
# the belfry's paired arches, an octagonal drum and a coursed eight-sided spire. In front, smaller, on their
# slab-paved strip, the Roman forum's re-erected columns, a few still carrying their architrave. Lawns with
# cypresses and clumps of trees, visitors on the piazza; the paving stops well short of the rim. The forum
# brought nearer the basilica than it stands so all fits.
# Cypresses stand in the two rows of an alley behind the basilica, joined woods beyond; the front kept open.
# Run: blender -b --factory-startup -P aquileia.py -- aquileia-1024.png 1024 aquileia.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.02
PA = Plan(S)
TH = math.radians(-20.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.2, 0.1                       # the basilica's frame origin on the tile
CAMP = (-38.0, 17.0)                    # the campanile's centre
BAPT = (-53.0, 0.0)                     # the baptistery's octagon
FORUM_Y = -34.0


def to_tile(u, v):
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST, -u * ST + v * CT)


APRONS = [(-63.0, 36.0, -16.0, 20.0), (CAMP[0] - 8.0, CAMP[0] + 8.0, 12.0, 26.0)]   # paving round the buildings
FORUM = (-30.0, 30.0, FORUM_Y - 6.0, FORUM_Y + 5.0)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


class Site:
    """The piazza's paving round the buildings and the forum's great slabs."""
    order = 0

    def __init__(self, land):
        self.pave = land.mat(ashlar('aqPaving', '#bcb5a6', '#a39c8e', '#c6bfb0', 1.0, 0.7, S))
        self.slabs = land.mat(ashlar('aqSlabs', '#cfc8b8', '#aca596', '#d8d1c2', 2.4, 1.6, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if in_rect(u, v, FORUM):
            return self.slabs
        if any(in_rect(u, v, r) for r in APRONS):
            return self.pave
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.0
        return not (in_rect(u, v, FORUM, m) or any(in_rect(u, v, q, m) for q in APRONS))

    def dress(self):
        pass


land = Land(grass=('#6f9443', '#88a754'), earth='#7d6a4f')
land.add(Site(land))
land.build(rings=320, segs=1000)
ZC = land.z(OX, OY)

# ------------------------------------------------------------------ materials
WALL = ashlar('aqWall', '#d3c3a1', '#b5a584', '#dccdab', 0.8, 0.4, S)
WALL2 = ashlar('aqWall2', '#c8b48f', '#ab9a78', '#d1be9a', 0.7, 0.35, S)
TOWER = ashlar('aqTower', '#d9d3c6', '#bcb5a7', '#e2dccf', 1.0, 0.5, S)
RUIN = ashlar('aqRuin', '#b8ac95', '#9c917c', '#c2b7a0', 0.6, 0.3, S)
ROOF = material('aqRoof', '#a95c3c', 0.7, vary='#984f33', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
TRIM = material('aqTrim', '#e3dccb', 0.8, vary='#d8d0bf', vary_scale=1.0 / (1.0 * S))
ROMAN = cavity(material('aqRoman', '#d6cfc1', 0.75, vary='#c7bfaf', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.08 * S)), 0.02, 0.5)
SHADE = material('aqShade', '#2b2724', 0.95)
MATS = {'wall': WALL, 'wall2': WALL2, 'tower': TOWER, 'ruin': RUIN, 'roof': ROOF, 'trim': TRIM, 'roman': ROMAN, 'shade': SHADE,
        'dark': SHADE, 'recess': SHADE, 'glass': SHADE}


def spire(name, mat, cx, cy, z0, z1, R0, course, lip=0.12):
    """An eight-sided spire laid in courses, each course's foot a lip proud of the one above, so every course
    throws a line of shadow."""
    n = max(4, int(round((z1 - z0) / course)))
    prof = []
    for j in range(n):
        za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        prof += [(R0 * (1.0 - j / n) + lip * (1.0 - j / n), za), (R0 * (1.0 - (j + 1) / n) + 0.02, zb)]
    prof.append((0.0, z1))
    m = Matrix.Translation(PA.p(cx, cy, 0.0)) @ Matrix.Rotation(math.radians(22.5), 4, 'Z') @ Matrix.Translation(-PA.p(cx, cy, 0.0))
    lathe(name, mat, [(r * S, z * S) for r, z in prof], PA.p(cx, cy, 0.0), segs=8, matrix=m)


def buildings():
    K = Kit(Plan(S))
    # ---- the basilica: nave, aisles, their roofs and windows
    K.box('wall', -26.0, -5.5, 20.0, 5.5, -1.0, 19.5)
    K.box('wall', -26.0, -11.0, 20.0, -5.5, -1.0, 10.5)
    K.box('wall', -26.0, 5.5, 20.0, 11.0, -1.0, 10.5)
    K.prism_x('roof', -26.2, 20.4, [(-11.6, 10.3), (-5.3, 10.3), (-5.3, 13.0)])
    K.prism_x('roof', -26.2, 20.4, [(5.3, 10.3), (11.6, 10.3), (5.3, 13.0)])
    K.prism_x('roof', -25.8, 20.4, [(-6.2, 19.3), (6.2, 19.3), (0.0, 23.5)])
    K.prism_x('wall', -26.3, -25.7, [(-5.5, 19.3), (5.5, 19.3), (0.0, 23.0)])          # the west gable
    K.prism_x('trim', -26.5, -25.9, [(-6.0, 19.2), (6.0, 19.2), (6.0, 19.6), (0.0, 23.6), (-6.0, 19.6)])
    for i in range(9):
        x = -22.0 + 4.6 * i
        for s in (-1.0, 1.0):
            K.opening('shade', x, 5.5 * s, 13.4, 1.2, 2.7, 0.0, s, 'round', 0.4)
            K.opening('shade', x, 11.0 * s, 4.2, 1.0, 2.4, 0.0, s, 'round', 0.4)
    K.opening('shade', -26.0, 0.0, 14.3, 2.6, 2.6, -1.0, 0.0, 'round', 0.45)                # the oculus
    for s in (-1.0, 1.0):
        K.opening('shade', -26.0, 8.3 * s, 11.6, 0.9, 2.0, -1.0, 0.0, 'round', 0.4)
    # ---- the transept and the apse
    K.box('wall', 20.0, -16.0, 30.0, 16.0, -1.0, 17.5)
    K.prism_y('roof', -16.4, 16.4, [(19.4, 17.3), (30.6, 17.3), (25.0, 21.6)])
    for s in (-1.0, 1.0):
        y0, y1 = sorted((15.7 * s, 16.3 * s))
        K.prism_y('wall', y0, y1, [(20.0, 17.3), (30.0, 17.3), (25.0, 21.3)])
        K.opening('shade', 25.0, 16.0 * s, 8.0, 1.6, 4.0, 0.0, s, 'round', 0.4)
        K.opening('shade', 25.0, 16.0 * s, 17.6, 1.4, 1.4, 0.0, s, 'round', 0.4)
        K.opening('shade', 30.0, 11.5 * s, 8.0, 1.3, 3.4, 1.0, 0.0, 'round', 0.4)
    K.apse(30.0, 0.0, 6.5, 13.5, 3.8, 0.0, wall='wall', roof='roof', trim='trim', recess='shade', sides=7, windows=(-38.0, 0.0, 38.0))
    # ---- the portico before the west front, the Chiesa dei Pagani and the baptistery's ruined octagon
    K.box('wall', -32.0, -9.0, -26.0, 9.0, -1.0, 8.0)
    K.prism_y('roof', -9.4, 9.4, [(-32.4, 7.8), (-25.9, 7.8), (-25.9, 10.6)])
    for x in (-30.4, -27.6):
        K.opening('shade', x, -9.0, 0.0, 2.0, 4.6, 0.0, -1.0, 'round', 0.5)
    K.box('wall2', -44.0, -7.0, -32.0, 7.0, -1.0, 10.0)
    K.prism_x('roof', -44.4, -31.6, [(-7.6, 9.8), (7.6, 9.8), (0.0, 13.0)])
    for x in (-41.0, -38.0, -35.0):
        K.opening('shade', x, -7.0, 5.6, 1.0, 2.2, 0.0, -1.0, 'round', 0.4)
    K.opening('shade', -38.0, -7.0, 0.0, 1.8, 3.2, 0.0, -1.0, 'rect', 0.4)
    rng = random.Random(825)
    bx, by = BAPT
    R = 8.0
    ap = R * math.cos(math.radians(22.5))
    L = 2 * R * math.sin(math.radians(22.5))
    for k in range(8):
        a = math.radians(45 * k)
        h = rng.uniform(0.8, 2.8) if k != 0 else 0.5
        K.turned_box('ruin', bx + ap * math.cos(a), by + ap * math.sin(a), L * rng.uniform(0.7, 1.0), 1.0, -1.0, h, a + math.pi / 2)
    K.box('ruin', bx - 2.2, by - 2.2, bx + 2.2, by + 2.2, -1.0, 0.5)                     # the font's rim
    K.box('shade', bx - 1.6, by - 1.6, bx + 1.6, by + 1.6, 0.45, 0.52)
    # ---- the campanile
    cx, cy = CAMP
    hw = 4.75
    K.box('tower', cx - hw, cy - hw, cx + hw, cy + hw, -1.0, 55.0)
    for z in (13.0, 27.0, 41.0):
        K.box('trim', cx - hw - 0.25, cy - hw - 0.25, cx + hw + 0.25, cy + hw + 0.25, z, z + 0.45)
    for nx, ny in ((0.0, -1.0), (0.0, 1.0), (1.0, 0.0), (-1.0, 0.0)):
        for z in (8.0, 21.0, 35.0, 48.0):
            K.opening('shade', cx + hw * nx, cy + hw * ny, z, 0.45, 2.2, nx, ny, 'rect', 0.4)
        for o in (-1.6, 1.6):                                                       # the belfry's paired arches
            K.opening('shade', cx + hw * nx - o * ny, cy + hw * ny + o * nx, 56.4, 1.5, 4.0, nx, ny, 'round', 0.6)
    K.box('trim', cx - hw - 0.3, cy - hw - 0.3, cx + hw + 0.3, cy + hw + 0.3, 54.6, 55.2)
    K.box('tower', cx - hw, cy - hw, cx + hw, cy + hw, 55.0, 62.0)
    K.box('trim', cx - hw - 0.4, cy - hw - 0.4, cx + hw + 0.4, cy + hw + 0.4, 62.0, 62.8)
    m = Matrix.Translation(PA.p(cx, cy, 0.0)) @ Matrix.Rotation(math.radians(22.5), 4, 'Z') @ Matrix.Translation(-PA.p(cx, cy, 0.0))
    lathe('aqDrum', TOWER, [(3.9 * S, 62.6 * S), (3.9 * S, 64.6 * S), (4.2 * S, 64.9 * S), (0.0, 64.9 * S)], PA.p(cx, cy, 0.0), segs=8, matrix=m)
    spire('aqSpire', TOWER, cx, cy, 64.8, 71.5, 4.1, 0.42)
    # ---- the forum's columns on their stylobate, a few with their architrave: smaller than the basilica, secondary
    K.box('roman', -26.0, FORUM_Y - 1.6, 26.0, FORUM_Y + 1.6, -1.0, 0.6)
    K.colonnade(-24.0, FORUM_Y, 24.0, FORUM_Y, 9, 0.6, 8.0, 0.5, ROMAN, cap_mat=ROMAN, name='aqCol')
    K.box('roman', -18.6, FORUM_Y - 0.8, -5.4, FORUM_Y + 0.8, 8.6, 9.6)
    K.box('roman', 5.4, FORUM_Y - 0.8, 12.6, FORUM_Y + 0.8, 8.6, 9.6)
    for x, y, a in ((-14.0, FORUM_Y + 3.6, 0.3), (9.0, FORUM_Y - 3.8, -0.4), (20.0, FORUM_Y + 3.2, 1.2)):   # fallen drums
        K.turned_box('roman', x, y, 2.4, 1.0, 0.0, 1.0, a)
    K.build(MATS, 'aq')


before = set(bpy.data.objects)
buildings()
MW = Matrix.Translation((OX, OY, ZC)) @ Matrix.Rotation(TH, 4, 'Z')
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = MW @ ob.matrix_world


# ------------------------------------------------------------------ cypresses behind, clumps of trees, grass, visitors
def keep_off(u, v, m):
    return in_rect(u, v, FORUM, m) or any(in_rect(u, v, q, m) for q in APRONS)


ALLEY = (-25.0, 35.0, 29.5, 34.5)              # the cypress alley's two rows behind the basilica: u from, u to, row, row
FRONT = (-36.0, 42.0, -90.0, -14.0)              # open from the basilica's south side out past the forum: drifts only


def cypress(x, y):
    u, v = to_local(x, y)
    if keep_off(u, v, 3.0) or not ALLEY[0] < u < ALLEY[1]:
        return -1.0
    return max((1.3 - abs(v - ALLEY[2])) / 0.5, (1.3 - abs(v - ALLEY[3])) / 0.5)


def clumps(x, y):
    """Broadleaf woods: joined masses behind the alley, clumps at the sides, none in front."""
    u, v = to_local(x, y)
    if keep_off(u, v, 3.0) or in_rect(u, v, FRONT) or in_rect(u, v, (ALLEY[0] - 4.0, ALLEY[1] + 4.0, ALLEY[2] - 4.0, ALLEY[3] + 4.0)):
        return -1.0
    join = 0.4 if v > ALLEY[3] + 4.0 else 0.15
    return (mnoise.noise(Vector((x * 1.2, y * 1.2, 7.7))) + join) * 7.0


wood(land, cypress, kind='conifer', size=0.038, density=2.6, cap=60, seed=13, colours=('#2f4f2c', '#365a32', '#2a4728'), gaps=0.1, edge=0.0)
wood(land, clumps, kind='broadleaf', size=0.065, density=2.6, cap=190, seed=29, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.1, edge=0.0)
grass_drifts(land, None, size=0.028, density=1.8, cap=900, seed=5, colours=('#6a8c3c', '#86a04c', '#5f8236'))
grass_drifts(land, None, size=0.018, density=1.6, cap=600, seed=31, colours=('#7d9a46', '#94a656', '#6f8f3e'))

KP = Kit(PA)
spots = []
for u, v in ((-30.0, -13.0), (-28.5, -14.0), (-12.0, -14.5), (8.0, -14.0), (-48.0, -10.0), (-36.0, 10.5), (2.0, FORUM_Y + 3.5), (-6.0, FORUM_Y - 3.6)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PA.people_scale(1.5), seed=3575761)
KP.build({'dark': SHADE}, 'aqPeople')

render('aquileia')
