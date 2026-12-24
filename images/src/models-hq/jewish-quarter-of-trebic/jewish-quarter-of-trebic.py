# The Jewish quarter and St Procopius' Basilica in Trebic in the high-quality look (hq.py, parts.py, scenery.py):
# on its rise the basilica, Romanesque and Gothic, its long nave over lower aisles, its choir and round apse
# with the little arches under the eaves, its west front between the two baroque-Gothic towers under their
# coursed spires, the monastery's wing behind. Below it the packed Jewish quarter: narrow lanes of rendered
# houses, cream, ochre and pale pink, under steep tile roofs, their fronts to the lane; the Rear Synagogue
# under its tall roof; a lane running through an arched passage under a house. Woods on the bank's ends and
# behind, a path climbing the bank, visitors. Drawn closer together than they stand, so they fit the tile.
# Run: blender -b --factory-startup -P jewish-quarter-of-trebic.py -- jewish-quarter-of-trebic-1024.png 1024 jewish-quarter-of-trebic.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.0209
PK = Plan(S)
TH = math.radians(-6.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.0, 0.0
HILL = 10.0
BSC = 1.15                                     # the basilica drawn bigger than the town, so it leads
BASILICA = (-2.0, 30.0)
SYNAGOGUE = (27.0, -17.0)
PASSAGE = (9.4, -44.8)
FORECOURT = (-52.0, -38.0, 16.0, 38.0)
CLIMB = ((-30.0, -4.0), (-44.0, 18.0))
ROWS = [-1.0, -12.4, -21.2, -36.0, -44.8, -57.0]    # the houses' rows: one at the bank's foot, then back to back in pairs, lanes between
LANES = [((-30.0, 2.0), (-34.0, -80.0)), ((8.5, 2.0), (9.5, -80.0)), ((44.0, 2.0), (48.0, -80.0))]
MONUMENTS = [(-42.0, 44.0, 13.0, 57.0),       # the basilica and the monastery's wing
             (16.0, 38.0, -25.0, -9.0),       # the Rear Synagogue
             (3.0, 15.0, -51.0, -39.0)]       # the house over the passage, in the front row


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
    """The basilica's rise behind the quarter, coming down again inside the rim."""
    u, v = to_local(x, y)
    rise = sst(-3.0, 13.0, v + 2.0 * mnoise.noise(Vector((x * 2.0, y * 2.0, 1.3))))
    return HILL * S * rise * (1.0 - sst(1.2, 1.44, math.hypot(x, y))) + 0.004 * mnoise.noise(Vector((x * 1.6, y * 1.6, 3.7)))


def in_quarter(u, v, x, y):
    return (v < 3.0 + 2.0 * mnoise.noise(Vector((x * 3.0, y * 3.0, 5.1)))
            and math.hypot(x, y) < 1.23 + 0.04 * mnoise.noise(Vector((x * 4.0, y * 4.0, 2.2))))


def on_climb(u, v):
    return seg_d(u, v, *CLIMB) < 2.0


class Site:
    """The quarter's cobbles, its lanes fading into the grass before the rim; the gravel before the basilica
    and the path up the bank; the rest grass."""
    order = 0

    def __init__(self, land):
        self.cobble = land.mat(ashlar('tbCobble', '#aaa398', '#908a7f', '#b4ada2', 0.5, 0.35, S))
        self.gravel = land.mat(material('tbGravel', '#c0b6a2', 0.95, vary='#b1a793', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if in_quarter(u, v, x, y):
            return self.cobble
        if in_rect(u, v, FORECOURT) or on_climb(u, v):
            return self.gravel
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.0
        if in_quarter(u, v, x, y) or in_rect(u, v, FORECOURT, m) or seg_d(u, v, *CLIMB) < 2.0 + m:
            return False
        return not any(in_rect(u, v, k, 2.0 + m) for k in MONUMENTS)

    def dress(self):
        pass


land = Land(base=hill, grass=('#6f9443', '#86a551'), earth='#7d6a4f')
site = land.add(Site(land))
land.build(rings=340, segs=1080)

# ------------------------------------------------------------------ materials
STONE = ashlar('tbStone', '#d2c8b2', '#b5ab95', '#dbd1bb', 0.9, 0.45, S)
TILE = material('tbTile', '#93604c', 0.75, vary='#84563f', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
TILE2 = material('tbTile2', '#8d6452', 0.75, vary='#7f5a49', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
TILE3 = material('tbTile3', '#87675a', 0.75, vary='#7a5d51', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
SLATE = material('tbSlate', '#565c62', 0.6, vary='#4d5359', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.15 * S))


def render_mat(name, hexa, hexb):
    return cavity(material(name, hexa, 0.85, vary=hexb, vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.25 * S)), 0.02, 0.6)


CREAM = render_mat('tbCream', '#efe5cc', '#e4d9be')
OCHRE = render_mat('tbOchre', '#dec48e', '#d3b882')
PINK = render_mat('tbPink', '#e9cdc1', '#dfc2b5')
YELLOW = render_mat('tbYellow', '#ebdca8', '#e0d09b')
WHITE = render_mat('tbWhite', '#f0ece2', '#e6e1d5')
SHADE = material('tbShade', '#2b2724', 0.95)
MATS = {'stone': STONE, 'tile': TILE, 'tile2': TILE2, 'tile3': TILE3, 'slate': SLATE, 'cream': CREAM, 'ochre': OCHRE, 'pink': PINK,
        'yellow': YELLOW, 'white': WHITE, 'shade': SHADE, 'dark': SHADE, 'trim': STONE, 'glass': SHADE}


def lathe_m(name, mat, prof, cx, cy, segs=8, rot=22.5, smooth=False):
    base = PK.p(cx, cy, 0.0)
    m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-base)
    lathe(name, mat, [(r * S, z * S) for r, z in prof], base, segs=segs, matrix=m, smooth=smooth)


def pyramid(name, mat, cx, cy, z0, z1, R0, course, lip, segs=8, rot=22.5):
    """A spire laid in courses, each course's foot a lip proud of the one above."""
    n = max(3, int(round((z1 - z0) / course)))
    prof = []
    for j in range(n):
        za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        prof += [(R0 * (1.0 - j / n) + lip, za), (R0 * (1.0 - (j + 1) / n) + 0.02, zb)]
    prof.append((0.0, z1))
    lathe_m(name, mat, prof, cx, cy, segs=segs, rot=rot)


def roof_y(K, role, wall, x0, x1, y0, y1, h, rise):
    """A gable to -y (ridge along y): its wall's triangle, the roof over it as two slabs."""
    c = (x0 + x1) / 2
    K.prism_y(wall, y0, y1, [(x0, h - 0.1), (x1, h - 0.1), (c, h + rise - 0.1)])
    K.prism_y(role, y0 - 0.5, y1 + 0.5, [(x0 - 0.5, h - 0.75), (c, h + rise - 0.05), (x1 + 0.5, h - 0.75),
                                         (x1 + 0.5, h - 0.4), (c, h + rise + 0.3), (x0 - 0.5, h - 0.4)])


def roof_x(K, role, wall, x0, x1, y0, y1, h, rise):
    """The same with its ridge along x, its gables to the ends."""
    c = (y0 + y1) / 2
    K.prism_x(wall, x0, x1, [(y0, h - 0.1), (y1, h - 0.1), (c, h + rise - 0.1)])
    K.prism_x(role, x0 - 0.5, x1 + 0.5, [(y0 - 0.6, h - 0.75), (c, h + rise - 0.05), (y1 + 0.6, h - 0.75),
                                         (y1 + 0.6, h - 0.4), (c, h + rise + 0.3), (y0 - 0.6, h - 0.4)])


def place(build, u, v, a=0.0, r=0.0, z=None, sc=1.0):
    """Builds a piece round its own origin, turns it by a in the scene's frame and sets it at (u, v) on the
    lowest ground under its footprint (radius r metres), or at z."""
    before = set(bpy.data.objects)
    build()
    x, y = to_tile(u, v)
    zz = land.ground(x, y, r * S) if z is None else z
    mw = (Matrix.Translation((x, y, zz)) @ Matrix.Rotation(TH + a, 4, 'Z') @ Matrix.Translation((0.0, 0.0, G))
          @ Matrix.Scale(sc, 4) @ Matrix.Translation((0.0, 0.0, -G)))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ St Procopius' Basilica
def basilica():
    K = Kit(PK)
    K.box('stone', -24.0, -7.0, 22.0, 7.0, -1.5, 19.0)                  # the nave
    K.box('stone', -24.0, -11.0, 22.0, -7.0, -1.5, 10.0)                # the aisles
    K.box('stone', -24.0, 7.0, 22.0, 11.0, -1.5, 10.0)
    K.prism_x('tile2', -24.3, 22.3, [(-11.6, 9.6), (-7.0, 9.6), (-7.0, 12.4)])
    K.prism_x('tile2', -24.3, 22.3, [(7.0, 9.6), (11.6, 9.6), (7.0, 12.4)])
    roof_x(K, 'tile', 'stone', -24.0, 22.0, -7.0, 7.0, 19.0, 9.5)
    for x in range(-20, 22, 6):
        K.box('stone', x - 0.6, -12.4, x + 0.6, -11.0, -1.5, 8.6)       # buttresses
        K.box('stone', x - 0.6, -11.8, x + 0.6, -11.0, 8.6, 9.6)
        K.window(x + 3.0, -11.0, 3.2, 1.2, 3.6, 0.0, -1.0, 'round', frame='trim', glass='glass', sill=False, bars=False)
        K.opening('shade', x + 3.0, -7.0, 13.0, 1.2, 3.4, 0.0, -1.0, 'round', 0.3)
    K.box('stone', -8.0, -12.6, 0.0, -11.0, -1.5, 8.4)                  # the portal, its arches stepped
    K.box('stone', -7.0, -13.2, -1.0, -12.6, -1.5, 7.2)
    K.opening('shade', -4.0, -13.2, 0.0, 2.6, 5.0, 0.0, -1.0, 'round', 0.6)
    K.box('stone', 22.0, -6.0, 32.0, 6.0, -1.5, 17.0)                   # the choir and its apse
    roof_x(K, 'tile', 'stone', 22.0, 32.0, -6.0, 6.0, 17.0, 8.0)
    for x in (25.0, 29.0):
        K.opening('shade', x, -6.0, 8.0, 1.2, 4.0, 0.0, -1.0, 'round', 0.3)
    K.apse(32.0, 0.0, 5.5, 14.0, 4.0, 0.0, wall='stone', roof='tile', trim='stone', recess='shade', bays=5, windows=(-36.0, 0.0, 36.0), frieze=4)
    # the west front between the two towers, its portal and rose
    K.box('stone', -32.0, -4.0, -24.0, 4.0, -1.5, 22.0)
    K.prism_x('stone', -32.0, -24.0, [(-4.0, 21.9), (4.0, 21.9), (0.0, 26.5)])
    K.opening('shade', -32.0, 0.0, 0.0, 3.0, 6.0, -1.0, 0.0, 'round', 0.8)
    K.opening('shade', -32.0, 0.0, 12.5, 3.2, 3.2, -1.0, 0.0, 'round', 0.4)
    for ty in (-7.5, 7.5):
        x0, x1, y0, y1 = -32.5, -25.0, ty - 3.75, ty + 3.75
        K.box('stone', x0, y0, x1, y1, -1.5, 33.0)
        for z in (11.0, 22.5):
            K.box('stone', x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, z, z + 0.6)
        K.box('stone', x0 - 0.4, y0 - 0.4, x1 + 0.4, y1 + 0.4, 32.6, 33.4)
        for nx, ny in ((-1.0, 0.0), (0.0, -1.0 if ty < 0 else 1.0)):
            cx = x0 if nx else (x0 + x1) / 2
            cy = ty if nx else (y0 if ty < 0 else y1)
            K.opening('shade', cx, cy, 25.5, 1.8, 5.2, nx, ny, 'round', 0.4)
            K.opening('shade', cx, cy, 15.0, 1.0, 3.0, nx, ny, 'round', 0.3)
        for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):           # the corner pinnacles
            K.box('stone', px - 0.45, py - 0.45, px + 0.45, py + 0.45, 33.4, 35.6)
            pyramid(f'tbPin{int(px)}{int(py)}', STONE, px, py, 35.6, 37.8, 0.6, 0.7, 0.08, segs=4, rot=45.0)
        pyramid(f'tbSpire{int(ty)}', SLATE, (x0 + x1) / 2, ty, 33.3, 48.0, 4.3, 1.25, 0.3)
    # the monastery's wing behind, now the chateau
    K.box('cream', -10.0, 14.0, 14.0, 22.0, -1.5, 12.0)
    K.hip('tile3', -10.0, 14.0, 14.0, 22.0, 12.0, 5.0, over=0.5)
    K.build(MATS, 'tbBasilica')


# ------------------------------------------------------------------ the quarter
def synagogue():
    """The Rear Synagogue: a plain rendered hall under a tall hipped roof, its tall arched windows."""
    K = Kit(PK)
    K.box('white', -10.0, -7.0, 10.0, 7.0, -2.0, 11.0)
    K.box('white', -10.3, -7.3, 10.3, 7.3, 10.6, 11.2)
    K.hip('tile2', -10.0, -7.0, 10.0, 7.0, 11.1, 7.5, over=0.6)
    for x in (-6.0, -2.0, 2.0, 6.0):
        K.window(x, -7.0, 3.2, 1.4, 5.2, 0.0, -1.0, 'round', frame='trim', glass='glass', sill=True, bars=False)
    for y in (-3.5, 0.0, 3.5):
        K.window(-10.0, y, 3.2, 1.4, 5.2, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=True, bars=False)
    K.box('cream', -15.0, -4.0, -10.0, 4.0, -2.0, 6.0)                   # the entrance hall
    K.hip('tile', -15.0, -4.0, -10.0, 4.0, 6.0, 2.2, over=0.4)
    K.opening('shade', -15.0, 0.0, 0.0, 1.6, 2.8, -1.0, 0.0, 'round', 0.4)
    K.build(MATS, 'tbSynagogue')


def passage():
    """A house over the lane, the lane running through its arched passage."""
    K = Kit(PK)
    K.box('pink', -5.5, -5.0, 5.5, 5.0, -2.0, 9.5)
    roof_y(K, 'tile', 'pink', -5.5, 5.5, -5.0, 5.0, 9.5, 6.0)
    K.opening('shade', 0.0, -5.0, -0.2, 3.4, 4.0, 0.0, -1.0, 'round', 0.8)
    K.box('stone', -2.1, -5.3, 2.1, -5.0, 3.8, 4.3)
    for x in (-3.6, 0.0, 3.6):
        K.window(x, -5.0, 5.6, 0.9, 1.5, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=False)
    K.opening('shade', 0.0, -5.0, 10.8, 0.8, 1.3, 0.0, -1.0, 'rect', 0.3)
    K.build(MATS, 'tbPassage')


def house(w, d, h, pitch, wall, roof, gable, seed):
    """A rendered house about its own origin, its front to -y: a steep tile roof, its ridge along the front or
    (gable) a gable to the lane; door, windows, a dormer or a chimney."""
    def build():
        K = Kit(PK)
        K.box(wall, -w / 2, -d / 2, w / 2, d / 2, -2.5, h)
        K.box(wall, -w / 2 - 0.15, -d / 2 - 0.15, w / 2 + 0.15, d / 2 + 0.15, h - 0.4, h)       # the eaves' moulding
        if gable:
            rise = w / 2 * math.tan(math.radians(pitch))
            roof_y(K, roof, wall, -w / 2, w / 2, -d / 2, d / 2, h, rise)
            K.opening('shade', 0.0, -d / 2, h + rise * 0.3, 0.8, 1.2, 0.0, -1.0, 'rect', 0.3)
        else:
            rise = d / 2 * math.tan(math.radians(pitch))
            roof_x(K, roof, wall, -w / 2, w / 2, -d / 2, d / 2, h, rise)
            if seed % 2:
                K.box(roof, -1.1, -d / 2 + 0.6, 1.1, -d / 2 + 2.2, h - 0.2, h + 1.9)
                K.opening('shade', 0.0, -d / 2 + 0.6, h + 0.2, 1.0, 1.2, 0.0, -1.0, 'rect', 0.25)
        K.box('stone', w * 0.2, -0.5, w * 0.2 + 0.9, 0.5, h, h + rise + 0.8)
        floors = 2 if h < 8.5 else 3
        for nx, ny, L in ((0.0, -1.0, w), (-1.0, 0.0, d)):
            n = max(2, int(L / 2.7))
            for f in range(floors):
                for c in range(n):
                    t = -L / 2 + L * (c + 0.5) / n
                    x, y = (t, -d / 2) if nx == 0.0 else (-w / 2, t)
                    if f == 0 and c == n // 2 and nx == 0.0:
                        K.opening('shade', x, y, 0.0, 1.3, 2.4, nx, ny, 'round', 0.3)
                    else:
                        K.window(x, y, 0.9 + 2.9 * f, 0.9, 1.4, nx, ny, 'rect', frame='trim', glass='glass', sill=True, bars=False)
        K.build(MATS, f'tbHouse{seed}')
    return build


place(basilica, *BASILICA, 0.0, r=25.0, sc=BSC)
place(synagogue, *SYNAGOGUE, 0.0, r=8.0)
place(passage, *PASSAGE, 0.0, r=5.0)

rng = random.Random(16988075)
seed = 0
for j, row in enumerate(ROWS):
    for i in range(-10, 11):
        u = i * 8.8 + rng.uniform(-0.5, 0.5) + (3.0 if j % 2 else 0.0)
        v = row + rng.uniform(-0.3, 0.3)
        x, y = to_tile(u, v)
        if not in_quarter(u, v, x, y) or math.hypot(x, y) > 1.19:
            continue
        if any(in_rect(u, v, m, 4.6) for m in MONUMENTS) or any(seg_d(u, v, a, b) < 5.6 for a, b in LANES):
            continue
        if -10.0 < u < 16.0 and v < -50.0:                              # the view of the passage's arch kept open
            continue
        seed += 1
        gable = rng.random() < 0.45
        w = rng.uniform(6.4, 7.6) if gable else rng.uniform(7.6, 8.6)
        d = rng.uniform(8.0, 8.6) if gable else rng.uniform(7.4, 8.4)
        wall = rng.choice(('cream', 'cream', 'ochre', 'pink', 'yellow', 'white'))
        roof = rng.choice(('tile', 'tile', 'tile2', 'tile3'))
        place(house(w, d, rng.uniform(6.8, 9.6), rng.uniform(48.0, 54.0), wall, roof, gable, seed), u, v, rng.uniform(-0.04, 0.04), r=4.5)


# ------------------------------------------------------------------ woods on the bank's ends and behind, grass, visitors
def woods(x, y):
    u, v = to_local(x, y)
    if v < 2.0 or any(in_rect(u, v, m, 5.0) for m in MONUMENTS) or in_rect(u, v, FORECOURT, 4.0):
        return -1.0
    if -62.0 < u < 46.0 and v < 20.0:                                    # the bank before the basilica and its path kept open
        return -1.0
    join = 0.5 if (v > 46.0 or abs(u) > 50.0) else -0.1
    return (mnoise.noise(Vector((x * 1.2, y * 1.2, 8.8))) + join) * 7.0


wood(land, woods, kind='broadleaf', size=0.06, density=3.2, cap=380, seed=53, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.026, density=1.8, cap=900, seed=19, colours=('#6a8c3c', '#86a04c', '#5f8236'))
grass_drifts(land, None, size=0.02, density=1.6, cap=600, seed=59, colours=('#7d9a46', '#94a656', '#6f8f3e'))

KP = Kit(PK)
spots = []
for u, v in ((-12.0, -27.5), (-10.5, -28.5), (22.0, -28.0), (9.5, -30.0), (9.0, -42.0), (-31.0, -40.0), (46.0, -40.0),
             (-44.0, 24.0), (-42.0, 28.0), (-37.0, 7.0), (2.0, -6.5)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=16988075)
KP.build({'dark': SHADE}, 'tbPeople')

render('jewish-quarter-of-trebic')
