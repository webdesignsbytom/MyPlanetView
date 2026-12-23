# The Pskov School churches in the high-quality look (hq.py, parts.py, scenery.py): the Pskov Krom and the white
# churches of its school. Inside the kremlin's grey limestone walls (thick, under their timber walkway roofs,
# round towers under tall eight-sided timber tents laid in courses) the Trinity Cathedral: a white cube on its
# high arcaded basement and galleries, pilasters, a cornice and two tiers of windows, a green roof, five gilt
# onion domes on drums (ribbed in their panels, never smooth bulbs), the middle one tallest, three apses to
# the east; beside it the white bell tower, tier on tier to a gilt dome. Outside the walls two small churches
# of the Pskov school: whitewashed cubes under crossing gables, an apse, a low porch, a single drum and a
# silver aspen-shingle dome, and on the west gable the open belfry wall, the zvonnitsa, with its bells'
# arches. Lawns, trees in clumps, visitors. All drawn closer together than they stand so they fit.
# Run: blender -b --factory-startup -P pskov-school-churches.py -- pskov-school-churches-1024.png 1024 pskov-school-churches.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.0165
PK = Plan(S)
TH = math.radians(-12.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.0, 0.02
CATH = (6.0, 18.0)
BELFRY = (-24.0, 34.0)
WALL = [(-62.0, 34.0), (-55.0, -6.0), (-36.0, -30.0), (-4.0, -38.0), (30.0, -32.0), (50.0, -12.0), (56.0, 24.0)]
TOWERS = [(-62.0, 34.0), (-55.0, -6.0), (-4.0, -38.0), (50.0, -12.0), (56.0, 24.0)]
CHURCHES = [(-28.0, -64.0, 0.15), (26.0, -64.0, -0.2)]
CH_SC = 1.3
GATE = (-4.0, -46.0)


def to_tile(u, v):
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST, -u * ST + v * CT)


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy)


def wall_d(u, v):
    return min(seg_d(u, v, a, b) for a, b in zip(WALL, WALL[1:]))


def inside(u, v):
    """Inside the kremlin: the walls' line closed across the back."""
    c = False
    for (ax, ay), (bx, by) in zip(WALL, WALL[1:] + WALL[:1]):
        if (ay > v) != (by > v) and u < ax + (v - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


class Site:
    """The paths: from the gate to the cathedral, and round the churches outside."""
    order = 0

    def __init__(self, land):
        self.path = land.mat(material('pkPath', '#bdb3a0', 0.95, vary='#b0a692', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.15 * S)))

    def shape(self, x, y, z):
        return z

    def apron(self, u, v):
        if abs(u - CATH[0]) < 25.0 and abs(v - CATH[1]) < 24.0:
            return True
        if seg_d(u, v, (CATH[0] - 4.0, CATH[1] - 24.0), GATE) < 3.2:
            return True
        return any(seg_d(u, v, GATE, (cx, cy)) < 2.0 for cx, cy, _ in CHURCHES)     # short paths to the churches' doors

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        return self.path if self.apron(u, v) else None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.5
        if self.apron(u, v) or wall_d(u, v) < 4.0 + m or any(math.hypot(u - tx, v - ty) < 8.0 + m for tx, ty in TOWERS):
            return False
        if math.hypot(u - BELFRY[0], v - BELFRY[1]) < 7.0 + m:
            return False
        return all(math.hypot(u - cx, v - cy) > 17.0 + m for cx, cy, _ in CHURCHES)

    def dress(self):
        pass


land = Land(grass=('#6f9443', '#88a754'), earth='#7d6a4f')
site = land.add(Site(land))
land.build(rings=330, segs=1050)
ZC = land.z(OX, OY)

# ------------------------------------------------------------------ materials
WHITE = cavity(material('pkWhite', '#eee9df', 0.85, vary='#e3ddd0', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.25 * S)), 0.02, 0.6)
LIME = cavity(material('pkLime', '#c7c1b4', 0.9, vary='#b8b2a5', vary_scale=1.0 / (1.0 * S), bump=0.45, bump_scale=1.0 / (0.12 * S)), 0.02, 0.5)
TIMBER = material('pkTimber', '#7b6c5c', 0.85, vary='#6e604f', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
GREEN = material('pkGreen', '#4d7d5f', 0.5, vary='#447254', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.3 * S))
GOLD = material('pkGold', '#d4a84a', 0.3, vary='#c39740', vary_scale=1.0 / (0.6 * S), metallic=0.75)
ASPEN = material('pkAspen', '#a3a6a4', 0.75, vary='#959896', vary_scale=1.0 / (0.3 * S), bump=0.35, bump_scale=1.0 / (0.1 * S))
SHADE = material('pkShade', '#2b2724', 0.95)
MATS = {'white': WHITE, 'lime': LIME, 'timber': TIMBER, 'green': GREEN, 'gold': GOLD, 'aspen': ASPEN, 'shade': SHADE, 'dark': SHADE,
        'trim': WHITE, 'glass': SHADE}


def lathe_m(name, mat, prof, cx, cy, segs=8, rot=22.5, smooth=False):
    base = PK.p(cx, cy, 0.0)
    m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-base)
    lathe(name, mat, [(r * S, z * S) for r, z in prof], base, segs=segs, matrix=m, smooth=smooth)


def tent(name, mat, cx, cy, z0, z1, R0, course, lip=0.12):
    """An eight-sided tent laid in courses, each course's foot a lip proud of the one above, a flare at its foot."""
    def rad(z):
        t = (z - z0) / (z1 - z0)
        return R0 * (1.0 - t) * (1.0 + 0.25 * (1.0 - t) ** 8) / 1.25
    n = max(4, int(round((z1 - z0) / course)))
    prof = []
    for j in range(n):
        za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        prof += [(rad(za) + lip * (1.0 - j / n), za), (rad(zb) + 0.02, zb)]
    prof.append((0.0, z1))
    lathe_m(name, mat, prof, cx, cy)


def onion(name, mat, K, cx, cy, z0, r0, cross=True):
    """An onion dome on its neck, ribbed in sixteen flat panels, never a smooth bulb; a gilt cross on top."""
    prof = [(r0 * 0.95, 0.0), (r0 * 1.3, 0.5 * r0), (r0 * 1.45, 1.05 * r0), (r0 * 1.32, 1.55 * r0), (r0 * 0.95, 2.05 * r0),
            (r0 * 0.5, 2.55 * r0), (r0 * 0.2, 2.95 * r0), (r0 * 0.1, 3.3 * r0), (0.0, 3.35 * r0)]
    lathe_m(name, mat, [(r, z0 + z) for r, z in prof], cx, cy, segs=16, rot=0.0)
    if cross:
        zt = z0 + 3.3 * r0
        K.box('gold', cx - 0.1, cy - 0.1, cx + 0.1, cy + 0.1, zt, zt + 0.8 * r0 + 0.8)
        K.box('gold', cx - 0.1, cy - 0.35 * r0 - 0.2, cx + 0.1, cy + 0.35 * r0 + 0.2, zt + 0.5 * r0 + 0.4, zt + 0.5 * r0 + 0.6)


def drum(name, K, cx, cy, z0, z1, r, n, dome_mat):
    lathe_m(name, WHITE, [(r, z0), (r, z1), (r + 0.25, z1 + 0.2), (r + 0.25, z1 + 0.5), (0.0, z1 + 0.5)], cx, cy, segs=20, rot=0.0)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        K.opening('shade', cx + r * math.cos(a), cy + r * math.sin(a), z0 + (z1 - z0) * 0.3, 0.6, (z1 - z0) * 0.45,
                  math.cos(a), math.sin(a), 'round', 0.25)
    onion(name + 'Dome', dome_mat, K, cx, cy, z1 + 0.45, r * 0.92)


def place(build, u, v, a, sc=1.0):
    """Builds a piece round its own origin, then scales it by sc from its foot, turns it by a and sets it at
    (u, v) in the scene's frame."""
    before = set(bpy.data.objects)
    build()
    mw = (Matrix.Translation((u * S, v * S, 0.0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0.0, 0.0, G))
          @ Matrix.Scale(sc, 4) @ Matrix.Translation((0.0, 0.0, -G)))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ the Trinity Cathedral and its bell tower
def cathedral():
    K = Kit(Plan(S))
    K.box('white', -20.0, -18.0, 20.0, 18.0, -2.0, 6.0)                 # the high basement and its galleries
    K.box('green', -20.4, -18.4, 20.4, 18.4, 6.0, 6.5)
    for i in range(9):
        t = -16.0 + 4.0 * i
        K.opening('shade', t, -18.0, 0.6, 2.4, 3.8, 0.0, -1.0, 'round', 0.5)
        K.opening('shade', -20.0, t * 0.9, 0.6, 2.4, 3.8, -1.0, 0.0, 'round', 0.5)
    K.box('white', -13.0, -13.0, 13.0, 13.0, 6.0, 28.0)
    for t in (-13.0, -4.3, 4.3, 13.0):
        for nx, ny in ((0.0, -1.0), (0.0, 1.0), (1.0, 0.0), (-1.0, 0.0)):
            x, y = (t, 13.0 * ny) if nx == 0.0 else (13.0 * nx, t)
            K.box('white', x - 0.5 + 0.3 * nx, y - 0.5 + 0.3 * ny, x + 0.5 + 0.3 * nx, y + 0.5 + 0.3 * ny, 6.5, 27.2)
    K.box('white', -13.6, -13.6, 13.6, 13.6, 27.0, 28.2)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0)):
        for t in (-8.6, 0.0, 8.6):
            x, y = (t, 13.0 * ny) if nx == 0.0 else (13.0 * nx, t)
            for z in (10.0, 19.5):
                K.window(x, y, z, 1.6, 3.2, nx, ny, 'round', frame='trim', glass='glass', sill=True, hood='pediment' if z > 15 else None, bars=False)
    K.hip('green', -13.0, -13.0, 13.0, 13.0, 28.1, 4.0, over=0.7)
    drum('pkDrumC', K, 0.0, 0.0, 30.0, 41.0, 3.6, 12, GOLD)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            drum(f'pkDrum{int(sx)}{int(sy)}', K, 7.6 * sx, 7.6 * sy, 29.0, 35.5, 2.4, 8, GOLD)
    for cy, r, h in ((0.0, 5.5, 22.0), (-7.6, 3.6, 18.0), (7.6, 3.6, 18.0)):     # the apses to the east
        lathe_m(f'pkApse{int(cy)}', WHITE, [(r, 5.0), (r, h), (r + 0.3, h + 0.3), (0.0, h + 0.3)], 13.0, cy, segs=16, rot=0.0)
        tent(f'pkApseRoof{int(cy)}', GREEN, 13.0, cy, h + 0.25, h + 0.25 + r * 0.55, r + 0.5, 0.45)
    for k in range(8):                                                      # the broad stair up to the south gallery
        K.box('white', -4.0, -18.0 - 1.0 * (k + 1), 4.0, -18.0 - 1.0 * k, -1.0, 6.0 - 0.75 * (k + 1))
    K.build(MATS, 'pkCathedral')


def belfry():
    K = Kit(Plan(S))
    K.box('white', -5.0, -5.0, 5.0, 5.0, -1.0, 15.0)
    K.box('white', -5.4, -5.4, 5.4, 5.4, 14.6, 15.4)
    K.box('white', -4.2, -4.2, 4.2, 4.2, 15.0, 23.0)
    K.box('white', -4.6, -4.6, 4.6, 4.6, 22.6, 23.4)
    for nx, ny in ((0.0, -1.0), (0.0, 1.0), (1.0, 0.0), (-1.0, 0.0)):
        K.opening('shade', 5.0 * nx, 5.0 * ny, 6.0, 1.2, 2.4, nx, ny, 'round', 0.4)
        for o in (-1.6, 1.6):
            K.opening('shade', 4.2 * nx - o * ny, 4.2 * ny + o * nx, 16.4, 1.4, 4.4, nx, ny, 'round', 0.5)
    lathe_m('pkBelfryOct', WHITE, [(3.4, 23.0), (3.4, 28.0), (3.8, 28.4), (0.0, 28.4)], 0.0, 0.0)
    for f in range(8):
        a = math.radians(45 * f)
        K.opening('shade', 3.4 * 0.924 * math.cos(a), 3.4 * 0.924 * math.sin(a), 24.0, 1.0, 2.8, math.cos(a), math.sin(a), 'round', 0.45)
    onion('pkBelfryDome', GOLD, K, 0.0, 0.0, 28.3, 1.9)
    K.build(MATS, 'pkBelfry')


# ------------------------------------------------------------------ the kremlin's walls and towers
def wall_seg(L):
    def build():
        K = Kit(Plan(S))
        K.box('lime', 0.0, -2.6, L, 2.6, -1.5, 8.0)
        K.box('lime', 0.0, -2.9, L, -2.3, 7.6, 9.4)                       # the parapet on the field side
        K.prism_x('timber', -0.4, L + 0.4, [(-3.0, 8.8), (3.0, 8.8), (0.0, 11.0)])
        for i in range(max(1, int(L / 6.0))):
            K.opening('shade', 3.0 + 6.0 * i, -2.9, 8.0, 0.5, 0.9, 0.0, -1.0, 'rect', 0.3)
        K.build(MATS, 'pkWall')
    return build


def tower():
    K = Kit(Plan(S))
    lathe_m('pkTower', LIME, [(7.2, -1.5), (7.0, 6.0), (6.6, 14.0), (7.0, 14.4), (7.0, 15.0), (0.0, 15.0)], 0.0, 0.0, segs=20, rot=0.0)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        for z in (4.0, 10.0):
            K.opening('shade', 6.8 * math.cos(a), 6.8 * math.sin(a), z, 0.5, 1.4, math.cos(a), math.sin(a), 'rect', 0.35)
    tent('pkTowerTent', TIMBER, 0.0, 0.0, 14.8, 28.0, 8.4, 1.45, lip=0.42)       # few deep courses, so they read at map size
    K.build(MATS, 'pkTowerK')


# ------------------------------------------------------------------ a small church of the Pskov school, with its zvonnitsa
def church(seed):
    def build():
        K = Kit(Plan(S))
        K.box('white', -5.0, -5.0, 5.0, 5.0, -1.0, 9.0)
        K.prism_x('timber', -5.6, 5.6, [(-5.6, 8.8), (5.6, 8.8), (0.0, 12.4)])
        K.prism_y('timber', -5.6, 5.6, [(-5.6, 8.8), (5.6, 8.8), (0.0, 12.4)])
        for nx, ny in ((0.0, -1.0), (0.0, 1.0)):
            K.opening('shade', 0.0, 5.0 * ny, 4.2, 1.0, 2.2, nx, ny, 'round', 0.35)
        lathe_m('pkChApse', WHITE, [(3.6, -1.0), (3.6, 6.5), (3.9, 6.8), (0.0, 6.8)], 5.0, 0.0, segs=16, rot=0.0)
        tent('pkChApseRoof', TIMBER, 5.0, 0.0, 6.7, 8.6, 4.2, 0.4)
        K.box('white', -9.5, -4.0, -5.0, 4.0, -1.0, 4.6)                  # the low porch
        K.prism_y('timber', -4.4, 4.4, [(-9.9, 4.4), (-5.0, 4.4), (-5.0, 6.6)])
        K.opening('shade', -9.5, 0.0, 0.0, 1.6, 2.6, -1.0, 0.0, 'round', 0.4)
        drum('pkChDrum', K, 0.0, 0.0, 11.0, 14.5, 1.7, 8, ASPEN)
        # the zvonnitsa: the open belfry wall on the west gable, its arches for the bells, a little gable on top
        K.box('white', -5.6, -4.8, -4.4, 4.8, 8.0, 15.0)
        K.prism_y('timber', -5.2, 5.2, [(-5.9, 14.9), (-4.1, 14.9), (-5.0, 16.4)])
        for y in (-2.6, 0.0, 2.6):
            K.opening('shade', -5.6, y, 10.6, 1.6, 2.8, -1.0, 0.0, 'round', 1.4)
        K.build(MATS, f'pkChurch{seed}')
    return build


before = set(bpy.data.objects)
place(cathedral, *CATH, 0.0)
place(belfry, *BELFRY, 0.0)
for (ax, ay), (bx, by) in zip(WALL, WALL[1:]):
    place(wall_seg(math.hypot(bx - ax, by - ay)), ax, ay, math.atan2(by - ay, bx - ax))
for tx, ty in TOWERS:
    place(tower, tx, ty, 0.0)
for k, (cx, cy, a) in enumerate(CHURCHES):
    place(church(k), cx, cy, a, CH_SC)
MW = Matrix.Translation((OX, OY, ZC)) @ Matrix.Rotation(TH, 4, 'Z')
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = MW @ ob.matrix_world


# ------------------------------------------------------------------ trees in clumps, grass, visitors
def clumps(x, y):
    u, v = to_local(x, y)
    if site.apron(u, v) or inside(u, v) or wall_d(u, v) < 9.0 or any(math.hypot(u - cx, v - cy) < 20.0 for cx, cy, _ in CHURCHES):
        return -1.0
    if any(math.hypot(u - tx, v - ty) < 14.0 for tx, ty in TOWERS):
        return -1.0
    if y < -0.4 and abs(x) < 0.95:                                         # the front kept open before the churches
        return -1.0
    join = 0.5 if v > 38.0 else -0.05                                       # joined masses behind, a few clumps at the sides
    return (mnoise.noise(Vector((x * 1.1, y * 1.1, 6.6))) + join) * 7.0


wood(land, clumps, kind='broadleaf', size=0.065, density=3.4, cap=420, seed=23, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.026, density=1.8, cap=900, seed=11, colours=('#6a8c3c', '#86a04c', '#5f8236'))
grass_drifts(land, None, size=0.02, density=1.6, cap=600, seed=29, colours=('#7d9a46', '#94a656', '#6f8f3e'))

KP = Kit(PK)
spots = []
for u, v in ((-6.0, -45.5), (-4.0, -47.0), (-2.0, -22.0), (-16.0, -4.0), (24.0, 0.0), (-15.0, -55.0), (11.0, -55.0), (-14.0, 22.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=66053233)
KP.build({'dark': SHADE}, 'pkPeople')

render('pskov-school-churches')
