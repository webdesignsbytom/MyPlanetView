# Goslar and the Rammelsberg in the high-quality look (hq.py, parts.py, scenery.py): the Kaiserpfalz, the long
# Romanesque imperial hall of pale sandstone, its upper hall lit by arcades of three under each bay, the middle
# risen into a gable over the stair, a steep slate roof; beside it the Ulrichskapelle, square below and
# eight-sided above under its slate spire; before it the lawn, the two riders on their plinths, the porch of the
# lost cathedral. Round it the old town's roofs, steep and slate, over timber-framed, slate-hung and rendered
# fronts, and the Market Church's two unlike towers. Behind, the wooded slope of the Rammelsberg, the ore plant
# stepping down it, the headframe over the shaft, the Malakoff tower. Drawn closer together than they stand.
# Run: blender -b --factory-startup -P goslar.py -- goslar-1024.png 1024 goslar.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.0187
PK = Plan(S)
TH = math.radians(-6.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.0, 0.0
HILL = 22.0
PFALZ = (0.0, 10.0)
CHAPEL = (44.0, 8.0)
PORCH = (-19.0, -36.0)
LAWN = (-26.0, 22.0, -42.0, 0.0)
LANES = [((0.0, -42.0), (3.0, -72.0)), ((31.0, 0.0), (35.0, -72.0)), ((-33.0, -6.0), (-37.0, -72.0)), ((22.0, -34.0), (72.0, -30.0))]
MARKT = (-52.0, 4.0)
PLANT = (20.0, 30.0)
HEAD = (-6.0, 46.0)
MALAKOFF = (48.0, 36.0)
STATUES = [(-14.0, -19.0), (13.0, -19.0)]
MONUMENTS = [(-28.0, 37.0, -27.0, 18.0),      # the Kaiserhaus, its wing and stair
             (35.0, 53.0, -1.0, 17.0),        # the Ulrichskapelle
             (-26.0, -12.0, -41.0, -31.0),    # the cathedral porch
             (-62.0, -42.0, -1.0, 26.0),      # the Market Church
             (4.0, 36.0, 28.0, 56.0),         # the ore plant
             (-10.0, 14.0, 40.0, 52.0),       # the headframe
             (42.0, 55.0, 30.0, 43.0)]        # the Malakoff tower


def to_tile(u, v):
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST, -u * ST + v * CT)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy)


def hill(x, y):
    """The Rammelsberg's foot rising behind the town, coming down again inside the rim."""
    u, v = to_local(x, y)
    rise = sst(16.0, 52.0, v + 5.0 * mnoise.noise(Vector((x * 2.0, y * 2.0, 1.3))))
    return HILL * S * rise * (1.0 - sst(1.08, 1.42, math.hypot(x, y))) + 0.006 * mnoise.noise(Vector((x * 1.6, y * 1.6, 3.7)))


def in_lawn(u, v):
    return in_rect(u, v, LAWN)


def in_town(u, v, x, y):
    return (v < 20.0 + 3.0 * mnoise.noise(Vector((x * 3.0, y * 3.0, 5.1))) and not in_lawn(u, v)
            and math.hypot(x, y) < 1.24 + 0.03 * mnoise.noise(Vector((x * 4.0, y * 4.0, 2.2))))


def in_court(u, v):
    return abs(u) < 7.5 and -17.0 < v < 0.5


def on_path(u, v):
    """The walk down the lawn, narrowing to nothing before the rim."""
    return -66.0 < v <= -12.0 and abs(u - 0.1 * max(0.0, -42.0 - v)) < 2.2 * min(1.0, (v + 66.0) / 22.0)


class Site:
    """The town's cobbles, the gravel before the hall, the walk down the lawn; the rest grass."""
    order = 0

    def __init__(self, land):
        self.cobble = land.mat(ashlar('gsCobble', '#a9a399', '#8f897f', '#b3ada3', 0.5, 0.35, S))
        self.gravel = land.mat(material('gsGravel', '#c2b9a5', 0.95, vary='#b3aa96', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if in_court(u, v) or on_path(u, v):
            return self.gravel
        if in_town(u, v, x, y):
            return self.cobble
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.0
        if in_town(u, v, x, y) or in_court(u, v) or on_path(u, v):
            return False
        if any(math.hypot(u - a, v - b) < 5.0 + m for a, b in STATUES):
            return False
        return not any(in_rect(u, v, k, 2.0 + m) for k in MONUMENTS)

    def dress(self):
        pass


land = Land(base=hill, grass=('#6f9443', '#86a551'), earth='#7d6a4f')
site = land.add(Site(land))
land.build(rings=340, segs=1080)

# ------------------------------------------------------------------ materials
SAND = ashlar('gsSand', '#cfc3a6', '#b0a488', '#d8ccb0', 0.9, 0.45, S)
SLATE = material('gsSlate', '#555b62', 0.6, vary='#4c5259', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.15 * S))
SLATE2 = material('gsSlate2', '#61666c', 0.6, vary='#585d63', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.15 * S))
RENDER = cavity(material('gsRender', '#ebe3cf', 0.85, vary='#e0d7c1', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.25 * S)), 0.02, 0.6)
OCHRE = cavity(material('gsOchre', '#dcc69c', 0.85, vary='#d1ba8f', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.25 * S)), 0.02, 0.6)
HUNG = material('gsHung', '#6d737a', 0.55, vary='#646a71', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.1 * S))
TIMBER = material('gsTimber', '#5a3b27', 0.8)
GRANITE = material('gsGranite', '#8f8a83', 0.8, vary='#858079', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.1 * S))
BRONZE = material('gsBronze', '#61705c', 0.45, vary='#586652', vary_scale=1.0 / (0.3 * S), metallic=0.4)
MINE = material('gsMine', '#8e7d69', 0.85, vary='#827260', vary_scale=1.0 / (1.5 * S), bump=0.25, bump_scale=1.0 / (0.2 * S))
STEEL = material('gsSteel', '#5d6369', 0.5, metallic=0.3)
SHADE = material('gsShade', '#2b2724', 0.95)
MATS = {'sand': SAND, 'stone': SAND, 'slate': SLATE, 'slate2': SLATE2, 'render': RENDER, 'ochre': OCHRE, 'hung': HUNG,
        'timber': TIMBER, 'granite': GRANITE, 'bronze': BRONZE, 'mine': MINE, 'steel': STEEL, 'shade': SHADE, 'dark': SHADE,
        'trim': SAND, 'glass': SHADE}


def lathe_m(name, mat, prof, cx, cy, segs=8, rot=22.5, smooth=False):
    base = PK.p(cx, cy, 0.0)
    m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-base)
    lathe(name, mat, [(r * S, z * S) for r, z in prof], base, segs=segs, matrix=m, smooth=smooth)


def pyramid(name, mat, cx, cy, z0, z1, R0, course, lip, segs=8, rot=22.5):
    """A slate spire laid in courses, each course's foot a lip proud of the one above."""
    n = max(3, int(round((z1 - z0) / course)))
    prof = []
    for j in range(n):
        za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        prof += [(R0 * (1.0 - j / n) + lip, za), (R0 * (1.0 - (j + 1) / n) + 0.02, zb)]
    prof.append((0.0, z1))
    lathe_m(name, mat, prof, cx, cy, segs=segs, rot=rot)


def gable_roof(K, role, wall, x0, x1, y0, y1, h, rise):
    """A gable to -y: its wall's triangle, the roof over it as two slabs (never a solid that paints the gable)."""
    hw, c = (x1 - x0) / 2, (x0 + x1) / 2
    K.prism_y(wall, y0, y1, [(x0, h - 0.1), (x1, h - 0.1), (c, h + rise - 0.1)])
    K.prism_y(role, y0 - 0.5, y1 + 0.5, [(x0 - 0.5, h - 0.75), (c, h + rise - 0.05), (x1 + 0.5, h - 0.75),
                                         (x1 + 0.5, h - 0.4), (c, h + rise + 0.3), (x0 - 0.5, h - 0.4)])


def place(build, u, v, a=0.0, r=0.0, z=None):
    """Builds a piece round its own origin, turns it by a in the scene's frame and sets it at (u, v) on the
    lowest ground under its footprint (radius r metres), or at z."""
    before = set(bpy.data.objects)
    build()
    x, y = to_tile(u, v)
    zz = land.ground(x, y, r * S) if z is None else z
    mw = Matrix.Translation((x, y, zz)) @ Matrix.Rotation(TH + a, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ the Kaiserpfalz
def kaiserhaus():
    K = Kit(PK)
    K.box('sand', -27.0, -8.0, 27.0, 8.0, -1.5, 15.0)
    K.box('sand', -27.3, -8.3, 27.3, 8.3, 6.4, 7.0)                     # the string course between the floors
    K.box('sand', -27.4, -8.4, 27.4, 8.4, 14.6, 15.3)                   # the eaves
    K.hip('slate', -27.0, -8.0, 27.0, 8.0, 15.2, 8.5, over=0.6)
    for bx in (-22.5, -16.5, -10.5, 10.5, 16.5, 22.5):                  # the hall's arcades of three, the low windows under
        for dx in (-1.6, 0.0, 1.6):
            K.opening('shade', bx + dx, -8.0, 8.2, 1.2, 4.4, 0.0, -1.0, 'round', 0.4)
        K.opening('shade', bx, -8.0, 2.2, 1.0, 2.0, 0.0, -1.0, 'round', 0.3)
    for y in (-4.0, 0.0, 4.0):
        K.opening('shade', -27.0, y, 8.2, 1.2, 4.0, -1.0, 0.0, 'round', 0.4)
        K.opening('shade', -27.0, y, 2.2, 1.0, 2.0, -1.0, 0.0, 'round', 0.3)
    for x in (-18.0, -6.0, 6.0, 18.0):                                   # dormers on the roof
        K.box('slate', x - 1.2, -7.6, x + 1.2, -5.0, 15.6, 18.6)
        K.opening('shade', x, -7.6, 16.4, 1.1, 1.5, 0.0, -1.0, 'rect', 0.25)
    # the middle risen into a gable over the stair
    K.box('sand', -6.5, -10.0, 6.5, -8.0, -1.5, 15.0)
    gable_roof(K, 'slate', 'sand', -6.5, 6.5, -10.0, 1.0, 15.0, 7.5)
    K.opening('shade', 0.0, -10.0, 6.6, 2.6, 4.6, 0.0, -1.0, 'round', 0.6)
    for dx in (-3.8, 3.8):
        K.opening('shade', dx, -10.0, 8.2, 1.2, 4.0, 0.0, -1.0, 'round', 0.4)
    K.opening('shade', 0.0, -10.0, 16.2, 1.4, 2.6, 0.0, -1.0, 'round', 0.3)
    K.opening('shade', 0.0, -10.0, 0.0, 2.0, 3.2, 0.0, -1.0, 'round', 0.4)
    # the stair up to the hall
    K.box('sand', -4.5, -14.0, 4.5, -10.0, -1.5, 6.5)
    for k in range(13):
        K.box('sand', -4.0, -14.0 - (k + 1) * 0.9, 4.0, -14.0 - k * 0.9, -1.5, 6.5 - 0.5 * (k + 1))
    for x0 in (-4.6, 4.0):
        K.prism_x('sand', x0, x0 + 0.6, [(-25.7, -1.5), (-10.0, -1.5), (-10.0, 7.5), (-14.0, 7.5), (-25.7, 1.0)])
    # the south wing, lower, joining the chapel
    K.box('sand', 27.0, -6.0, 36.0, 8.0, -1.5, 12.0)
    K.box('sand', 26.8, -6.3, 36.3, 8.3, 11.6, 12.2)
    K.hip('slate2', 27.0, -6.0, 36.0, 8.0, 12.1, 5.5, over=0.5)
    for x in (29.5, 33.5):
        for z in (2.2, 7.6):
            K.opening('shade', x, -6.0, z, 1.0, 2.0, 0.0, -1.0, 'round', 0.3)
    K.build(MATS, 'gsKaiserhaus')


def chapel():
    """The Ulrichskapelle: a cross below, an octagon above, its slate spire laid in courses."""
    K = Kit(PK)
    K.box('sand', -5.5, -5.5, 5.5, 5.5, -1.5, 8.5)
    K.box('sand', -8.0, -3.2, 8.0, 3.2, -1.5, 7.0)
    K.box('sand', -3.2, -8.0, 3.2, 8.0, -1.5, 7.0)
    K.hip('slate', -8.0, -3.2, 8.0, 3.2, 7.0, 2.2, over=0.35)
    K.hip('slate', -3.2, -8.0, 3.2, 8.0, 7.0, 2.2, over=0.35)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
        K.opening('shade', 8.0 * nx, 8.0 * ny, 2.0, 1.0, 2.2, nx, ny, 'round', 0.3)
    lathe_m('gsUlrichOct', SAND, [(5.0, 7.0), (5.0, 15.0), (5.5, 15.0), (5.5, 15.6), (0.0, 15.6)], 0.0, 0.0)
    for f in range(8):
        a = math.radians(45.0 * f)
        K.opening('shade', 4.62 * math.cos(a), 4.62 * math.sin(a), 10.5, 0.9, 2.2, math.cos(a), math.sin(a), 'round', 0.3)
    pyramid('gsUlrichRoof', SLATE, 0.0, 0.0, 15.4, 24.0, 6.0, 1.1, 0.32)
    K.build(MATS, 'gsChapel')


def porch():
    """The porch of the lost collegiate church: three arches, a gable, slate."""
    K = Kit(PK)
    K.box('sand', -6.0, -3.5, 6.0, 3.5, -1.5, 9.0)
    gable_roof(K, 'slate', 'sand', -6.0, 6.0, -3.5, 3.5, 9.0, 4.5)
    for x in (-3.4, 0.0, 3.4):
        K.opening('shade', x, -3.5, 0.0, 1.8, 3.8, 0.0, -1.0, 'round', 0.5)
    K.opening('shade', 0.0, -3.5, 5.0, 6.0, 2.0, 0.0, -1.0, 'rect', 0.3)
    K.build(MATS, 'gsPorch')


def statue():
    """A rider on his plinth."""
    K = Kit(PK)
    K.box('granite', -2.0, -3.2, 2.0, 3.2, -1.0, 3.2)
    K.box('granite', -2.3, -3.5, 2.3, 3.5, 3.2, 3.6)
    K.box('bronze', -0.6, -1.6, 0.6, 1.6, 5.0, 6.4)
    for x in (-0.4, 0.4):
        for y in (-1.2, 1.2):
            K.box('bronze', x - 0.16, y - 0.16, x + 0.16, y + 0.16, 3.6, 5.1)
    K.box('bronze', -0.35, -2.2, 0.35, -1.4, 6.0, 7.4)
    K.box('bronze', -0.3, -2.9, 0.3, -2.0, 7.0, 7.6)
    K.box('bronze', -0.45, -0.6, 0.45, 0.4, 6.4, 8.0)
    K.blob('bronze', 0.0, -0.1, 8.35, 0.35)
    K.build(MATS, 'gsStatue')


# ------------------------------------------------------------------ the Market Church
def markt():
    K = Kit(PK)
    for tx in (-5.5, 5.5):
        K.box('sand', tx - 4.0, -4.0, tx + 4.0, 4.0, -1.5, 34.0)
        K.box('sand', tx - 4.3, -4.3, tx + 4.3, 4.3, 33.6, 34.3)
        for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)):
            for dz, w in ((28.5, 1.4), (19.0, 0.9)):
                K.opening('shade', tx + 4.0 * nx, 4.0 * ny, dz, w, 2.8, nx, ny, 'round', 0.3)
    K.box('sand', -1.5, -3.5, 1.5, 3.5, -1.5, 24.0)
    K.opening('shade', 0.0, -3.5, 0.0, 2.2, 4.2, 0.0, -1.0, 'round', 0.5)
    K.opening('shade', 0.0, -3.5, 10.0, 1.4, 4.0, 0.0, -1.0, 'round', 0.3)
    pyramid('gsMarktSpireL', SLATE, -5.5, 0.0, 34.1, 52.0, 4.9, 1.3, 0.32)
    lathe_m('gsMarktHelm', SLATE, [(4.9, 34.1), (4.9, 34.8), (2.8, 38.0), (3.4, 40.2), (2.2, 42.4), (1.1, 43.0), (1.1, 45.2), (1.7, 46.2),
                                   (0.9, 47.4), (0.35, 50.5), (0.0, 50.8)], 5.5, 0.0)
    K.box('sand', -8.0, 4.0, 8.0, 18.0, -1.5, 16.0)
    K.prism_y('slate', 4.0, 18.5, [(-8.6, 16.0), (8.6, 16.0), (0.0, 24.5)])
    for y in (8.0, 13.0):
        K.opening('shade', -8.0, y, 5.0, 1.4, 6.0, -1.0, 0.0, 'round', 0.3)
    K.build(MATS, 'gsMarkt')


# ------------------------------------------------------------------ the Rammelsberg's mine
def hall():
    """One of the ore plant's halls, under a lean-to slate roof, a row of windows; each set on the slope where
    it stands, so the plant steps down the hill and none is buried in it."""
    K = Kit(PK)
    K.box('mine', -14.0, 0.0, 14.0, 6.2, -9.0, 9.0)
    K.prism_x('slate2', -14.4, 14.4, [(-0.5, 8.8), (6.2, 8.8), (6.2, 11.0)])
    for i in range(10):
        K.opening('shade', -12.6 + 2.8 * i, 0.0, 5.4, 1.8, 2.2, 0.0, -1.0, 'rect', 0.3)
    K.opening('shade', -14.0, 3.1, 5.4, 3.0, 2.2, -1.0, 0.0, 'rect', 0.3)
    K.build(MATS, 'gsHall')


def bunker():
    K = Kit(PK)
    K.box('mine', -3.0, -3.0, 3.0, 3.0, -9.0, 14.0)
    K.hip('slate2', -3.0, -3.0, 3.0, 3.0, 14.0, 2.5, over=0.4)
    K.opening('shade', 0.0, -3.0, 9.0, 2.4, 2.4, 0.0, -1.0, 'rect', 0.3)
    K.build(MATS, 'gsBunker')


def foot(u, v, half):
    """The lowest ground along a piece's front."""
    return min(land.z(*to_tile(u + du, v)) for du in (-half, 0.0, half))


def headframe():
    """The steel headframe over the shaft: four legs, rings and crossed braces, the sheaves on top, the
    winding house beside it."""
    K = Kit(PK)
    H, a = 26.0, 1.9
    for x in (-a, a):
        for y in (-a, a):
            K.box('steel', x - 0.25, y - 0.25, x + 0.25, y + 0.25, -1.0, H)
    for k in range(4):
        z0, z1 = 2.0 + 6.0 * k, 8.0 + 6.0 * k
        K.box('steel', -a, -a - 0.15, a, -a + 0.15, z1 - 0.3, z1)
        K.box('steel', -a, a - 0.15, a, a + 0.15, z1 - 0.3, z1)
        K.box('steel', -a - 0.15, -a, -a + 0.15, a, z1 - 0.3, z1)
        K.box('steel', a - 0.15, -a, a + 0.15, a, z1 - 0.3, z1)
        for y in (-a, a):                                               # the crossed braces on the faces
            K.prism_y('steel', y - 0.1, y + 0.1, [(-a, z0), (-a + 0.5, z0), (a, z1 - 0.5), (a, z1)])
            K.prism_y('steel', y - 0.1, y + 0.1, [(a - 0.5, z0), (a, z0), (-a, z1), (-a, z1 - 0.5)])
        for x in (-a, a):
            K.prism_x('steel', x - 0.1, x + 0.1, [(-a, z0), (-a + 0.5, z0), (a, z1 - 0.5), (a, z1)])
            K.prism_x('steel', x - 0.1, x + 0.1, [(a - 0.5, z0), (a, z0), (-a, z1), (-a, z1 - 0.5)])
    K.box('steel', -a - 0.4, -a - 0.4, a + 0.4, a + 0.4, H, H + 0.4)
    for y in (-0.9, 0.9):                                               # the sheaves, standing on edge
        base = PK.p(0.0, y, H + 2.2)
        m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(90.0), 4, 'X') @ Matrix.Translation(-base)
        lathe(f'gsSheave{int(y * 10)}', STEEL, [(1.7 * S, -0.15 * S), (1.7 * S, 0.15 * S), (0.0, 0.15 * S)], base, segs=20, matrix=m)
        K.box('steel', -0.2, y - 0.2, 0.2, y + 0.2, H + 0.4, H + 2.2)
    K.box('mine', 5.0, -4.0, 15.0, 4.0, -1.5, 9.0)                      # the winding house
    K.hip('slate2', 5.0, -4.0, 15.0, 4.0, 9.0, 3.0, over=0.4)
    for nx, ny, x, y in ((0.0, -1.0, 8.0, -4.0), (0.0, -1.0, 12.0, -4.0), (-1.0, 0.0, 5.0, 0.0)):
        K.opening('shade', x, y, 3.0, 1.4, 3.0, nx, ny, 'round', 0.3)
    K.build(MATS, 'gsHeadframe')


def malakoff():
    """The Malakoff tower: a square stone winding tower under a slate pyramid."""
    K = Kit(PK)
    K.box('sand', -4.0, -4.0, 4.0, 4.0, -4.0, 17.0)
    K.box('sand', -4.3, -4.3, 4.3, 4.3, 16.6, 17.3)
    K.hip('slate', -4.0, -4.0, 4.0, 4.0, 17.2, 4.5, over=0.5)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
        for z in (5.0, 11.5):
            K.opening('shade', 4.0 * nx, 4.0 * ny, z, 1.2, 2.4, nx, ny, 'round', 0.3)
    K.build(MATS, 'gsMalakoff')


# ------------------------------------------------------------------ the old town's houses
def house(w, d, h, pitch, kind, gable, seed):
    """A house about its own origin, its front to -y: timber-framed, slate-hung, or rendered; a steep slate roof,
    its ridge along the front, or (gable) running back so a gable faces the lane; door and windows."""
    def build():
        K = Kit(PK)
        wall = {'timber': 'render', 'hung': 'hung', 'ochre': 'ochre', 'render': 'render'}[kind]
        roof = 'slate' if seed % 3 else 'slate2'
        K.box(wall, -w / 2, -d / 2, w / 2, d / 2, -2.5, h)
        if gable:
            rise = w / 2 * math.tan(math.radians(pitch))
            gable_roof(K, roof, wall, -w / 2, w / 2, -d / 2, d / 2, h, rise)
            K.box('sand', -w * 0.3, d * 0.15, -w * 0.3 + 0.9, d * 0.15 + 0.9, h, h + rise * 0.7 + 1.0)
        else:
            rise = d / 2 * math.tan(math.radians(pitch))
            K.prism_x(wall, -w / 2, w / 2, [(-d / 2, h - 0.1), (d / 2, h - 0.1), (0.0, h + rise - 0.1)])       # the gable ends in the wall's colour
            K.prism_x(roof, -w / 2 - 0.5, w / 2 + 0.5, [(-d / 2 - 0.6, h - 0.75), (0.0, h + rise - 0.05), (d / 2 + 0.6, h - 0.75),
                                                        (d / 2 + 0.6, h - 0.4), (0.0, h + rise + 0.3), (-d / 2 - 0.6, h - 0.4)])
            K.box('sand', w * 0.2, -0.6, w * 0.2 + 1.0, 0.6, h, h + rise * 0.8 + 1.0)
            if seed % 2:                                                # a dormer
                K.box(roof, -1.1, -d / 2 + 0.4, 1.1, -d / 2 + 2.0, h - 0.3, h + 1.9)
                K.opening('shade', 0.0, -d / 2 + 0.4, h + 0.1, 1.0, 1.3, 0.0, -1.0, 'rect', 0.25)
        floors = 3 if h > 9.0 else 2
        cols = max(2, int(w / 2.6))
        for nx, ny, L in ((0.0, -1.0, w), (-1.0, 0.0, d)):
            if kind == 'timber':
                n = max(3, int(L / 1.6))
                for i in range(n + 1):
                    t = -L / 2 + 0.15 + (L - 0.3) * i / n
                    x, y = (t, -d / 2) if nx == 0.0 else (-w / 2, t)
                    K.box('timber', x - 0.14 + 0.07 * nx, y - 0.14 + 0.07 * ny, x + 0.14 + 0.07 * nx, y + 0.14 + 0.07 * ny, 0.0, h)
                for z in [3.1 * f for f in range(floors)] + [h - 0.3]:
                    if nx == 0.0:
                        K.box('timber', -w / 2, -d / 2 - 0.14, w / 2, -d / 2, z, z + 0.3)
                    else:
                        K.box('timber', -w / 2 - 0.14, -d / 2, -w / 2, d / 2, z, z + 0.3)
            n = cols if nx == 0.0 else max(2, int(d / 2.6))
            for f in range(floors):
                for c in range(n):
                    t = -L / 2 + L * (c + 0.5) / n
                    x, y = (t, -d / 2) if nx == 0.0 else (-w / 2, t)
                    if f == 0 and c == n // 2 and nx == 0.0:
                        K.opening('timber', x, y, 0.0, 1.3, 2.4, nx, ny, 'rect', 0.3)
                    else:
                        K.opening('shade', x, y, 0.9 + 3.1 * f, 0.9, 1.4, nx, ny, 'rect', 0.3)
        if gable:
            K.opening('shade', 0.0, -d / 2, h + rise * 0.3, 0.8, 1.2, 0.0, -1.0, 'rect', 0.3)
        K.build(MATS, f'gsHouse{seed}')
    return build


# ------------------------------------------------------------------ placing it all
place(kaiserhaus, *PFALZ, 0.0, r=24.0)
place(chapel, *CHAPEL, 0.0, r=7.0)
place(porch, *PORCH, 0.0, r=5.0)
for su, sv in STATUES:
    place(statue, su, sv, 0.0, r=3.0)
place(markt, *MARKT, 0.0, r=9.0)
for k in range(3):
    place(hall, PLANT[0], PLANT[1] + 6.0 * k, 0.0, z=foot(PLANT[0], PLANT[1] + 6.0 * k, 14.0))
place(bunker, PLANT[0] + 9.0, PLANT[1] + 21.0, 0.0, z=foot(PLANT[0] + 9.0, PLANT[1] + 18.0, 3.0))
place(headframe, *HEAD, 0.0, r=4.0)
place(malakoff, *MALAKOFF, 0.0, r=4.0)

rng = random.Random(10649093)
seed = 0
for j in range(-8, 3):
    for i in range(-9, 10):
        u = i * 9.6 + rng.uniform(-0.8, 0.8) + (4.0 if j % 2 else 0.0)
        v = j * 10.0 + rng.uniform(-0.8, 0.8)
        x, y = to_tile(u, v)
        if not in_town(u, v, x, y) or math.hypot(x, y) > 1.18 or v > 16.0 or in_court(u, v):
            continue
        if any(in_rect(u, v, m, 5.5) for m in MONUMENTS) or any(math.hypot(u - a, v - b) < 9.0 for a, b in STATUES):
            continue
        if in_rect(u, v, LAWN, 5.0) or any(seg_d(u, v, a, b) < 4.6 for a, b in LANES):   # the lawn, the lanes between the clusters
            continue
        seed += 1
        kind = rng.choice(('timber', 'timber', 'timber', 'hung', 'hung', 'ochre', 'render'))
        gable = rng.random() < 0.4
        w = rng.uniform(6.2, 7.6) if gable else rng.uniform(7.5, 9.2)
        d = rng.uniform(8.5, 9.8) if gable else rng.uniform(7.5, 8.8)
        h = rng.uniform(6.5, 8.0) if v < -40.0 else rng.uniform(7.0, 10.5)                 # lower along the front
        place(house(w, d, h, rng.uniform(50.0, 56.0), kind, gable, seed), u, v, rng.uniform(-0.05, 0.05), r=5.0)


# ------------------------------------------------------------------ the Rammelsberg's woods, grass, visitors
def slope_wood(x, y):
    u, v = to_local(x, y)
    if v < 24.0 or any(in_rect(u, v, m, 4.0) for m in MONUMENTS[3:]):
        return -1.0
    return (mnoise.noise(Vector((x * 1.1, y * 1.1, 8.8))) + 0.55) * 7.0


wood(land, slope_wood, kind='mixed', size=0.06, density=3.2, cap=420, seed=41, colours=('#3f6232', '#4b6f37', '#36552d'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.026, density=1.8, cap=900, seed=17, colours=('#6a8c3c', '#86a04c', '#5f8236'))
grass_drifts(land, None, size=0.02, density=1.6, cap=600, seed=47, colours=('#7d9a46', '#94a656', '#6f8f3e'))

KP = Kit(PK)
spots = []
for u, v in ((-3.0, -30.0), (-1.5, -31.0), (2.0, -44.0), (-18.0, -6.0), (15.0, -4.0), (-10.0, -24.0), (9.0, -26.0), (24.0, -8.0), (32.5, -22.0), (-35.0, -30.0), (1.5, -56.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=10649093)
KP.build({'dark': SHADE}, 'gsPeople')

render('goslar')
