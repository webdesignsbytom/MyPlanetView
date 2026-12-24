# Vilnius Cathedral Square in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres with north up
# and seen from the south-west: the white neoclassical cathedral, its west portico of six Doric columns on their
# steps under the triglyph frieze and the pediment, the group of Noah's sacrifice in the tympanum, St Helena with
# her gilded cross on the top and St Stanislaus and St Casimir on the corners, the doors and saints in their niches
# in the wall behind; the Doric colonnade down the south side with the saints in the niches behind it and panels
# over them; the low tin roof behind the attic; St Casimir's chapel at the south-east corner, its drum with windows
# and pilasters, the green copper dome, the lantern and the gilded crown; the white bell tower standing apart in
# the square, its round lower part with bands, the three octagonal tiers with pilasters, arched openings and the
# clocks, their skirts of roof, the spire and cross. Behind the cathedral the Palace of the Grand Dukes, white
# round its courtyard: its plinth, quoins, string courses and cornice, the arched windows of its ground floor and
# the framed ones over them, the door on its steps under the balcony, the gateway facing the cathedral, the arcade
# in the courtyard, its red roofs laid in courses of tiles with dormers and chimneys. Across the street the Old
# Arsenal, its windows, doors, cornice, round window in the gable and high tiled roof; along the square's south
# side the old town's houses in their colours, each with its framed windows and door, cornice, tiled roof, dormers
# and chimney. The square paved in granite out to the street and its kerbs, lamps and benches, people. Gediminas
# Hill behind the palace, wooded all over its steep slopes, the path up it, the Upper Castle's ruined walls and
# Gediminas Tower on the top in red brick with the flag; the Neris past its grassy bank and groups of trees. Every
# pilaster, frame, panel, niche, triglyph, quoin, cornice, dormer and opening stands proud or is set back in real
# depth. The statues are the scanned St John of Nepomuk in _sources/nepomuk/ (CC0) and the scanned Madonnina in
# _sources/madonnina/ (UBICA.srl, CC BY 4.0), in white stone. The hill is drawn lower than the real one (24
# metres, not 48) and everything nearer together, the bell tower a little nearer the portico, the arsenal moved
# west of its real place beside the hill so that it shows beside the cathedral.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P vilnius.py -- vilnius-1024.png 1024 vilnius.blend [samples]
import itertools, math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline, import_model, stand_sourced
from parts import *
from scenery import *
import scenery

setup(base=False)
T0 = (-4.0, 0.0)                                  # the plan's point at the tile's middle (metres, the cathedral's middle at -6, 0)
PL = Plan(0.0166, origin=T0)
S = PL.S
UID = itertools.count()
rng = random.Random(1387)


def nm(prefix):
    return f'{prefix}{next(UID)}'


# ------------------------------------------------------------------ the plan, in metres (x east, y north)
CW, CE, CS, CN = -32.0, 20.0, -15.0, 15.0        # the cathedral's walls
B = (-68.0, -18.0)                                 # the bell tower
H = (46.0, 46.0)                                   # Gediminas Hill's middle
HILL_H, HILL_P, HILL_R = 24.0, 8.0, 32.0           # its height over the square, its flat top's radius, its foot's
TG = (44.0, 47.5)                                  # Gediminas Tower
PX0, PX1, PY0, PY1, PD, PH = 30.0, 66.0, -20.0, 16.0, 11.0, 16.6   # the palace round its courtyard, its wings' depth, its eaves
AX0, AX1, AY0, AY1, AH = -66.0, -40.0, 33.0, 42.0, 9.6             # the Old Arsenal and its eaves
SXW, SX1, SY0, SY1 = -74.0, 20.0, 24.0, 31.0       # the street: its ends and its kerbs
RECTS = [(-43.6, -14.7, CW, 14.7), (CW, -21.7, CE, CN), (6.0, -25.0, CE, CS)]
CIRCLES = [(B[0], B[1], 7.2)]
BUILT = RECTS + [(PX0, PY0, PX1, PY1), (AX0, AY0, AX1, AY1)]      # the houses join it as they are built
HILL_PATH = [(22.0, 27.0), (31.0, 22.0), (44.0, 20.5), (55.0, 25.0), (56.0, 33.5), (48.0, 37.5)]
RIVER_PLAN = [(-112.0, 40.0), (-84.0, 48.0), (-60.0, 53.0), (-42.0, 58.0), (-30.0, 66.0), (-24.0, 82.0), (-20.0, 110.0)]   # the Neris
FRONT = -54.0                                      # the old town's houses' fronts on the square
hr = random.Random(2207)
ROW = []                                           # each run of houses: its ends, its back on the lane, its colour
x0, colour = -46.0, 0
while x0 < 31.0:
    x1 = min(x0 + hr.uniform(7.5, 10.5), 38.0)
    colour = (colour + hr.randrange(1, 7)) % 7
    ROW.append((x0, x1, hr.uniform(0.0, 0.6) - math.sqrt(76.0 ** 2 - max(abs(x0 - T0[0]), abs(x1 - T0[0])) ** 2), colour))
    x0 = x1


def sdbox(xm, ym, x0, y0, x1, y1, r):
    """The signed distance from a box with rounded corners (below 0 inside)."""
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    dx, dy = abs(xm - cx) - hx, abs(ym - cy) - hy
    return math.hypot(max(dx, 0.0), max(dy, 0.0)) + min(max(dx, dy), 0.0) - r


def hill_d(xm, ym):
    dx, dy = xm - H[0], (ym - H[1]) / 1.1
    return math.hypot(dx, dy) * (1.0 + 0.05 * math.sin(3.0 * math.atan2(dy, dx) + 0.7))


def hill_m(xm, ym, x, y):
    """Gediminas Hill's height in metres at plan (xm, ym), tile (x, y), its foot cut level round the palace."""
    h = HILL_H * (1.0 - sst(HILL_P, HILL_R, hill_d(xm, ym) + 1.5 * scenery._nz(x * 1.2, y * 1.2, 2.2)))
    return h * sst(2.0, 9.0, sdbox(xm, ym, PX0, PY0, PX1, PY1, 1.0))


def base(x, y):
    """The square's level paving and the river's bank, Gediminas Hill rising steeply behind the palace, its top
    flat, its foot back to the square's level short of the rim (tile units in and out)."""
    xm, ym = x / S + T0[0], y / S + T0[1]
    rim = 1.0 - sst(PLINTH_R - 0.17, PLINTH_R - 0.03, math.hypot(x, y))
    return hill_m(xm, ym, x, y) * S * rim + 0.0015 * scenery._nz(x * 2.0, y * 2.0, 1.3) * sst(SY1 + 1.0, SY1 + 6.0, ym)


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def near_built(xm, ym, m):
    return (any(x0 - m < xm < x1 + m and y0 - m < ym < y1 + m for x0, y0, x1, y1 in BUILT)
            or any(math.hypot(xm - cx, ym - cy) < r + m for cx, cy, r in CIRCLES))


def path_d(xm, ym):
    return min(seg_d(xm, ym, *a, *b) for a, b in zip(HILL_PATH, HILL_PATH[1:]))


def lane(xm, ym):
    """Whether plan (xm, ym) lies behind the old town's houses, in the lane along their backs (or under them)."""
    return any(seg[0] <= xm <= seg[1] and ym < seg[2] + 0.8 for seg in ROW)


def paving(xm, ym, x, y):
    """What paves plan (xm, ym), tile (x, y): the street's asphalt ('street') between its kerbs, the cobbles of the lane
    behind the houses ('cobbles'), the square's granite ('flags') everywhere else south of the street, round the palace
    and the arsenal; None on the hill and the river's bank."""
    if hill_m(xm, ym, x, y) > 0.35 + 0.3 * scenery._nz(x * 2.5, y * 2.5, 7.7):
        return None
    if SXW < xm < SX1 and SY0 < ym < SY1:
        return 'street'
    if lane(xm, ym):
        return 'cobbles'
    if ym < SY0 + 0.5 or sdbox(xm, ym, AX0, AY0, AX1, AY1, 0.5) < 2.6 + 0.8 * scenery._nz(x * 2.0, y * 2.0, 8.1):
        return 'flags'
    if (xm >= SX1 and ym < SY1 + 3.0 + 1.5 * scenery._nz(x * 1.5, y * 1.5, 3.3)) or (xm <= SXW and ym < SY1 + 1.5 * scenery._nz(x * 1.5, y * 1.5, 4.4)):
        return 'flags'
    return None


class Site:
    """The square's granite flags, the lane's cobbles, the street's asphalt and the gravel path up the hill; nothing
    grows there."""
    order = 0

    def __init__(self, land_):
        self.mats = {'flags': land_.mat(ashlar('viFlags', '#b5afa4', '#948e84', '#aca69a', 1.4, 1.4, S)),
                     'cobbles': land_.mat(ashlar('viCobbles', '#958d81', '#726b62', '#8b8377', 0.9, 0.6, S)),
                     'street': land_.mat(material('viAsphalt', '#5f6163', 0.85, vary='#57595c', vary_scale=1.0 / (3.0 * S), bump=0.15,
                                                  bump_scale=1.0 / (0.2 * S)))}
        self.gravel = land_.mat(material('viGravel', '#c9b98f', 0.95, vary='#bcab80', vary_scale=1.0 / S, bump=0.4, bump_scale=1.0 / (0.08 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        xm, ym = x / S + T0[0], y / S + T0[1]
        kind = paving(xm, ym, x, y)
        if kind:
            return self.mats[kind]
        if path_d(xm, ym) < 1.2 + 0.15 * math.sin(0.5 * xm + 0.8 * ym):
            return self.gravel
        return None

    def clear(self, x, y, r):
        xm, ym, rr = x / S + T0[0], y / S + T0[1], r / S
        return not near_built(xm, ym, rr + 2.5) and not paving(xm, ym, x, y) and path_d(xm, ym) > rr + 1.5

    def dress(self):
        """Nothing to lay: the flags, the cobbles, the street and the gravel are their colours."""


land = Land(base=base, grass=('#5a8939', '#679641'))
land.add(Site(land))
meander_river(land, [PL.xy(x, y) for x, y in RIVER_PLAN], width=0.17, depth=0.03, level=-0.025, wiggle=0.3, seed=11, bar='sand', reeds=16, riffles=0)
land.build()


def gz(x, y):
    """The ground's height in metres at plan (x, y)."""
    tx, ty = PL.xy(x, y)
    return land.z(tx, ty) / S


SAMPLES = [(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for x0, y0, x1, y1 in RECTS for i in range(5) for j in range(5)]
SAMPLES += [(cx + r * math.cos(a * math.pi / 4), cy + r * math.sin(a * math.pi / 4)) for cx, cy, r in CIRCLES for a in range(8)]
FLOOR = max(gz(x, y) for x, y in SAMPLES) + 0.05
TOWER_Z = min(gz(TG[0] + 6.0 * math.cos(a * math.pi / 4), TG[1] + 6.0 * math.sin(a * math.pi / 4)) for a in range(8)) - FLOOR
CB = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ materials
WALL = cavity(material('viPlaster', '#ece7dc', 0.68, vary='#e1dccf', vary_scale=1.0 / (2.0 * S), bump=0.06, bump_scale=1.0 / (0.2 * S)), 0.02, 0.42)
RELIEF = cavity(material('viRelief', '#f6f3ec', 0.55, vary='#ece8df', vary_scale=1.0 / (2.0 * S), bump=0.05, bump_scale=1.0 / (0.2 * S)), 0.015, 0.45)
RECESS = material('viRecess', '#c2bcae', 0.8, vary='#b5afa1', vary_scale=1.0 / S)
STEPS = cavity(material('viSteps', '#cdc7ba', 0.75, vary='#c1bbad', vary_scale=1.0 / S, bump=0.1, bump_scale=1.0 / (0.1 * S)), 0.015, 0.5)
STONE = material('viStatue', '#e6e1d4', 0.7, vary='#d8d2c3', vary_scale=1.0 / S, bump=0.1, bump_scale=1.0 / (0.05 * S))
TIN = cavity(banded(material('viTin', '#7d8487', 0.45, vary='#737a7d', vary_scale=1.0 / (2.0 * S), metallic=0.3), 'X', 50.0, strength=0.25), 0.015, 0.6)
SPIRE = cavity(material('viSpire', '#4a5056', 0.45, vary='#535a60', vary_scale=1.0 / (2.0 * S), metallic=0.3, bump=0.2, bump_scale=1.0 / (0.3 * S)), 0.015, 0.6)
COPPER = cavity(material('viCopper', '#4f9a7f', 0.45, vary='#5aa88b', vary_scale=1.0 / (2.0 * S), bump=0.05, bump_scale=1.0 / (0.2 * S),
                         metallic=0.2), 0.015, 0.6)
GOLD = material('viGold', '#e3ae36', 0.3, metallic=0.9)
DIAL = material('viDial', '#2b2d31', 0.4)
BRICK = cavity(ashlar('viBrick', '#a8503a', '#b98f78', '#b45c46', 0.8, 0.4, S, rough=0.85), 0.02, 0.5)
BRICKD = cavity(material('viBrickDark', '#8c4232', 0.85, vary='#7f3a2b', vary_scale=1.0 / S, bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.02, 0.55)
GLASS = material('viGlass', '#2c3540', 0.22, vary='#38434f', vary_scale=1.0 / (2.0 * S))
DARK = material('viDark', '#24221f', 0.85)
DOOR = material('viDoor', '#4b3527', 0.7, vary='#3e2b20', vary_scale=1.0 / (0.3 * S))
POLE = material('viPole', '#2d2f30', 0.5, metallic=0.6)
ROLES = {'wall': WALL, 'relief': RELIEF, 'trim': RELIEF, 'recess': RECESS, 'steps': STEPS, 'tin': TIN, 'spire': SPIRE, 'copper': COPPER,
         'gold': GOLD, 'brick': BRICK, 'brickD': BRICKD, 'glass': GLASS, 'dark': DARK, 'shade': DARK, 'door': DOOR}


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def octagon(cx, cy, r):
    return [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def arch(role, x, y, z, nx, ny, wo, ho, wi, hi, d1, shape='round'):
    K.relief(role, x, y, nx, ny, -0.15, d1, [(u, z + v) for u, v in K.arch_band(wo, ho, wi, hi, shape)])


def frame(role, x, y, nx, ny, u0, z0, u1, z1, t, d1):
    """A rectangular frame t wide standing d1 proud of a wall: four bars round (u0, z0)-(u1, z1)."""
    for a, b, c, d in ((u0 - t, z0 - t, u1 + t, z0), (u0 - t, z1, u1 + t, z1 + t), (u0 - t, z0, u0, z1), (u1, z0, u1 + t, z1)):
        K.relief(role, x, y, nx, ny, -0.1, d1, quad(a, b, c, d))


def rwin(x, y, z, w, h, nx, ny, shape='round', role='relief', glass='glass'):
    """A window in real depth: its frame standing proud, the reveal stepping in, the glass set back, a sill under it
    and a keystone or a little cornice over it."""
    if shape == 'rect':
        frame(role, x, y, nx, ny, -w / 2, z, w / 2, z + h, 0.35, 0.4)
        K.relief(role, x, y, nx, ny, -0.1, 0.55, quad(-w / 2 - 0.55, z + h + 0.4, w / 2 + 0.55, z + h + 0.75))
    else:
        arch(role, x, y, z, nx, ny, w + 0.7, h + 0.35, w, h, 0.4, shape)
        K.blob(role, x + nx * 0.35, y + ny * 0.35, z + h + 0.05, 0.3, 1.3)
    K.relief('recess', x, y, nx, ny, -0.1, 0.18, [(u, z + v) for u, v in K.arch_band(w, h, w - 0.3, h - 0.15, shape)])
    K.opening(glass, x, y, z, w - 0.3, h - 0.15, nx, ny, shape, 0.08)
    K.relief(role, x, y, nx, ny, -0.1, 0.5, quad(-w / 2 - 0.45, z - 0.35, w / 2 + 0.45, z))


# ------------------------------------------------------------------ the statues: two scans, their meshes shared
def scan_mesh(folder, cut):
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=0.0, height=S, z=0.0, mat=STONE, report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIGURES = {'nepomuk': scan_mesh('nepomuk', 0.2), 'madonnina': scan_mesh('madonnina', 0.34)}


def statue(figure, x, y, z, height, facing):
    """A statue `height` metres tall standing at (x, y, z), facing `facing` radians (0 east)."""
    ob = bpy.data.objects.new(nm('viStatue'), FIGURES[figure])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(height, 4)


def niche(x, y, z, w, h, nx, ny, figure, sh):
    """A round-headed niche set back in its frame, a console in it and a saint on the console."""
    arch('relief', x, y, z, nx, ny, w + 0.7, h + 0.35, w, h, 0.35)
    K.relief('relief', x, y, nx, ny, -0.1, 0.35, quad(-w / 2 - 0.35, z - 0.3, w / 2 + 0.35, z))
    K.relief('recess', x, y, nx, ny, -0.1, 0.05, [(u, z + v) for u, v in window_outline(w, h, 'round')])
    K.relief('relief', x, y, nx, ny, -0.1, 0.6, quad(-w * 0.32, z, w * 0.32, z + 0.3))
    statue(figure, x + nx * 0.45, y + ny * 0.45, z + 0.3, sh, math.atan2(ny, nx))


def column(x, y, z0, h, r):
    """A Doric column: its base, the shaft swelling and tapering, the necking, the echinus and the square abacus."""
    prof = [(1.3, 0.0), (1.3, 0.22), (1.18, 0.3), (1.12, 0.42), (1.02, 0.52), (1.0, 0.62), (0.99, 0.35 * h), (0.86, h - 1.05), (0.9, h - 1.0),
            (0.9, h - 0.88), (0.86, h - 0.84), (0.92, h - 0.76), (1.14, h - 0.5), (1.18, h - 0.42)]
    lathe(nm('viColumn'), RELIEF, [(a * r * S, b * S) for a, b in prof], PL.p(x, y, z0), segs=24, smooth=True)
    K.box('relief', x - 1.3 * r, y - 1.3 * r, x + 1.3 * r, y + 1.3 * r, z0 + h - 0.44, z0 + h)
    K.box('relief', x - 1.35 * r, y - 1.35 * r, x + 1.35 * r, y + 1.35 * r, z0 - 0.3, z0 + 0.02)


def triglyphs(x, y, nx, ny, u0, u1, z0, z1, step):
    """The triglyphs along a frieze: each three upright bars standing out, the frieze showing between them."""
    n = int(round((u1 - u0) / step))
    for k in range(n + 1):
        u = u0 + (u1 - u0) * k / n
        for du in (-0.36, 0.0, 0.36):
            K.relief('relief', x, y, nx, ny, -0.1, 0.22, quad(u + du - 0.13, z0, u + du + 0.13, z1))
        K.relief('relief', x, y, nx, ny, -0.1, 0.28, quad(u - 0.55, z1 - 0.12, u + 0.55, z1 + 0.05))
        if k < n:
            K.blob('relief', x - ny * (u + (u1 - u0) / n / 2) + nx * 0.12, y + nx * (u + (u1 - u0) / n / 2) + ny * 0.12, (z0 + z1) / 2, 0.24, 1.0)


def entablature(ol, z0, z1):
    """An entablature round a building: the architrave stepping out, the frieze, the cornice in three mouldings."""
    K.band('relief', ol, z0, z0 + 0.5, 0.12)
    K.band('relief', ol, z0 + 0.5, z0 + 1.0, 0.2)
    K.band('relief', ol, z0 + 1.0, z0 + 1.2, 0.28)
    K.cornice('relief', ol, z1, out=0.9, h=1.0)


# ------------------------------------------------------------------ the cathedral's body, roof and attic
CH, AT = 19.4, 21.6
BODY = [(CW, CS), (CE, CS), (CE, CN), (CW, CN)]
K.box('wall', CW, CS, CE, CN, -0.8, AT)
K.plinth('relief', BODY, h=1.2, out=0.35)
entablature(BODY, 16.4, CH)
K.band('relief', BODY, AT - 0.35, AT, 0.3)
K.hip('tin', CW + 0.8, CS + 0.8, CE - 0.8, CN - 0.8, AT - 0.5, 4.6, over=0.0)
triglyphs(0.0, CS, 0.0, -1.0, CW + 1.2, CE - 0.8, 17.6, 18.4, 2.6)
K.relief('relief', CW + 0.9, CS, 0.0, -1.0, -0.1, 0.4, quad(-0.9, 1.2, 0.9, 16.4))       # the corner pilaster
for k in range(11):                                 # the attic's panels
    frame('relief', -27.0 + 4.0 * k, CS, 0.0, -1.0, -1.3, 19.95, 1.3, 20.95, 0.18, 0.15)
for y in (CS + 0.9, CN - 0.9):
    K.relief('relief', CW, y, -1.0, 0.0, -0.1, 0.4, quad(-0.9, 1.2, 0.9, 16.4))

# the west portico: its steps, six columns, entablature and pediment, its sculpture and saints
for k, (x0, half, z) in enumerate(((-43.6, 14.6, 0.4), (-42.8, 14.1, 0.8), (-42.0, 13.6, 1.2))):
    K.box('steps', x0, -half, CW, half, -0.8 if k == 0 else 0.0, z)
PX = -38.8
for k in range(6):
    column(PX, (k - 2.5) * 4.8, 1.2, 15.2, 0.95)
K.box('relief', -40.0, -13.2, CW, 13.2, 16.4, 17.6)                 # the architrave
K.box('wall', -39.8, -13.0, CW, 13.0, 17.6, 18.7)                   # the frieze
triglyphs(-39.8, 0.0, -1.0, 0.0, 12.0, -12.0, 17.6, 18.5, 2.4)
triglyphs(CW, -13.0, 0.0, -1.0, -39.0 - CW, -1.2, 17.6, 18.5, 2.4)
K.box('relief', -40.4, -13.6, CW, 13.6, 18.7, 19.2)                 # the cornice
K.box('relief', -40.9, -14.1, CW, 14.1, 19.2, 19.6)
K.prism_x('wall', -39.5, CW, [(-13.0, 19.55), (13.0, 19.55), (0.0, 25.6)])            # the tympanum
K.prism_x('relief', -40.9, -39.0, [(-14.1, 19.5), (0.0, 26.4), (14.1, 19.5), (12.8, 19.5), (0.0, 25.5), (-12.8, 19.5)])   # the raking cornices
K.prism_x('tin', -39.0, CW, [(-13.8, 19.55), (0.0, 26.0), (13.8, 19.55)])
for dy, h, figure in ((0.0, 3.8, 'nepomuk'), (-3.6, 3.0, 'madonnina'), (3.6, 3.0, 'madonnina'), (-6.9, 2.1, 'nepomuk'), (6.9, 2.1, 'nepomuk'),
                      (-9.6, 1.3, 'madonnina'), (9.6, 1.3, 'madonnina')):
    statue(figure, -40.05, dy, 19.6, h, math.pi)                     # Noah's sacrifice in the tympanum
K.box('relief', -41.0, -0.8, -39.4, 0.8, 25.3, 27.2)                # St Helena's pedestal, her and her cross
statue('nepomuk', -40.2, 0.0, 27.2, 4.4, math.pi)
K.box('gold', -40.35, 1.15, -40.05, 1.45, 28.0, 33.6)
K.box('gold', -40.35, 0.2, -40.05, 2.4, 32.0, 32.3)
for y, figure in ((-13.4, 'madonnina'), (13.4, 'nepomuk')):        # St Casimir to the south, St Stanislaus to the north
    K.box('relief', -41.0, y - 0.7, -39.2, y + 0.7, 19.6, 20.9)
    statue(figure, -40.1, y, 20.9, 4.0, math.pi)
# the west wall in the portico: the great door, the side doors and the saints in their niches
for y, w, h in ((0.0, 3.6, 7.4), (-8.6, 2.2, 5.0), (8.6, 2.2, 5.0)):
    arch('relief', CW, y, 1.2, -1.0, 0.0, w + 1.0, h + 0.5, w, h, 0.4)
    K.opening('door', CW, y, 1.2, w, h, -1.0, 0.0, 'round', 0.2)
    K.relief('relief', CW, y, -1.0, 0.0, -0.1, 0.6, quad(-w / 2 - 0.8, 1.2 + h + 0.7, w / 2 + 0.8, 1.2 + h + 1.1))
    rwin(CW, y, 10.0 if y else 11.0, 1.8 if y else 1.6, 3.0 if y else 2.6, -1.0, 0.0, shape='rect')
for y, figure in ((-4.8, 'nepomuk'), (4.8, 'nepomuk'), (-12.0, 'madonnina'), (12.0, 'madonnina')):
    niche(CW, y, 3.0, 1.9, 4.8, -1.0, 0.0, figure, 3.4)
frame('relief', CW, 0.0, -1.0, 0.0, -3.2, 14.3, 3.2, 15.9, 0.3, 0.35)
K.relief('recess', CW, 0.0, -1.0, 0.0, -0.1, 0.06, quad(-3.2, 14.3, 3.2, 15.9))

# the Doric colonnade down the south side, the saints in the wall behind it, the panels over them
K.box('steps', -28.6, -21.7, 4.6, CS, -0.8, 0.3)
K.box('steps', -28.1, -21.2, 4.1, CS, 0.3, 0.6)
for k in range(8):
    column(-26.0 + 4.0 * k, -19.2, 0.6, 11.4, 0.62)
K.box('relief', -27.4, -20.0, 3.4, CS, 12.0, 12.8)
K.box('wall', -27.3, -19.9, 3.3, CS, 12.8, 13.7)
triglyphs(-27.3, -19.9, 0.0, -1.0, -26.0 - (-27.3), 2.0 - (-27.3), 12.8, 13.6, 2.0)
K.box('relief', -27.8, -20.4, 3.8, CS, 13.7, 14.1)
K.box('relief', -28.1, -20.7, 4.1, CS, 14.1, 14.4)
K.prism_x('tin', -28.0, 4.0, [(-20.6, 14.35), (CS + 0.05, 15.5), (CS + 0.05, 14.35)])
K.pilasters(-26.0, CS, 2.0, CS, 7, 1.2, 11.8, w=0.9, out=0.3, role='relief')
for k in range(7):
    x = -24.0 + 4.0 * k
    niche(x, CS, 1.8, 1.7, 4.4, 0.0, -1.0, ('nepomuk', 'madonnina')[k % 2], 3.0)
    frame('relief', x, CS, 0.0, -1.0, -1.1, 7.6, 1.1, 10.6, 0.25, 0.32)
    K.relief('recess', x, CS, 0.0, -1.0, -0.1, 0.06, quad(-1.1, 7.6, 1.1, 10.6))

# St Casimir's chapel at the south-east corner: its walls, drum, copper dome, lantern and crown
KX0, KX1, KY0 = 6.0, CE, -25.0
KC = ((KX0 + KX1) / 2, (KY0 + CS) / 2)
CHAPEL = [(KX0, KY0), (KX1, KY0), (KX1, CS), (KX0, CS)]
K.box('wall', KX0, KY0, KX1, CS + 0.5, -0.8, 17.2)
K.plinth('relief', CHAPEL, h=1.2, out=0.35)
entablature(CHAPEL, 14.0, 16.6)
K.band('relief', CHAPEL, 16.9, 17.2, 0.25)
for u in (KX0 + 0.9, KC[0], KX1 - 0.9):
    K.relief('relief', u, KY0, 0.0, -1.0, -0.1, 0.4, quad(-0.8, 1.2, 0.8, 14.0))
for u in (KY0 + 0.9, KC[1]):
    K.relief('relief', KX0, u, -1.0, 0.0, -0.1, 0.4, quad(-0.8, 1.2, 0.8, 14.0))
for x in (9.95, 16.05):
    rwin(x, KY0, 4.6, 2.1, 6.4, 0.0, -1.0)
rwin(KX0, KY0 + 3.2, 4.6, 2.0, 6.4, -1.0, 0.0)
DRUM_R = 5.0
lathe('viDrum', WALL, [(DRUM_R * S, 0.0), (DRUM_R * S, 6.2 * S)], PL.p(KC[0], KC[1], 17.0), segs=48)
lathe('viDrumBase', RELIEF, [((DRUM_R + 0.5) * S, 0.0), ((DRUM_R + 0.5) * S, 0.8 * S), ((DRUM_R + 0.2) * S, 0.8 * S)], PL.p(KC[0], KC[1], 17.0), segs=48)
lathe('viDrumCornice', RELIEF, [((DRUM_R + 0.15) * S, 0.0), ((DRUM_R + 0.6) * S, 0.5 * S), ((DRUM_R + 0.6) * S, 0.9 * S), (DRUM_R * S, 0.9 * S)],
      PL.p(KC[0], KC[1], 22.4), segs=48)
for k in range(8):
    a = k * math.pi / 4 + math.pi / 8
    c, s_ = math.cos(a), math.sin(a)
    rwin(KC[0] + DRUM_R * c, KC[1] + DRUM_R * s_, 18.8, 1.2, 2.8, c, s_)
    b = a + math.pi / 8
    K.relief('relief', KC[0] + DRUM_R * math.cos(b), KC[1] + DRUM_R * math.sin(b), math.cos(b), math.sin(b), -0.1, 0.3, quad(-0.35, 17.8, 0.35, 22.4))
DOME = ((5.5, 0.0), (5.35, 1.2), (4.7, 3.0), (3.5, 4.6), (2.0, 5.7), (1.2, 6.1))
lathe('viDome', COPPER, [(r * S, z * S) for r, z in DOME], PL.p(KC[0], KC[1], 23.3), segs=48, smooth=True)
for k in range(8):                                  # the dome's ribs
    a = k * math.pi / 4
    pts = [(5.45, 0.1), (5.3, 1.2), (4.65, 3.0), (3.45, 4.6), (1.95, 5.7), (1.2, 6.05)]
    for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
        bar(nm('viRib'), COPPER, PL.p(KC[0] + r0 * math.cos(a), KC[1] + r0 * math.sin(a), 23.3 + z0),
            PL.p(KC[0] + r1 * math.cos(a), KC[1] + r1 * math.sin(a), 23.3 + z1), 0.3 * S)
cylinder('viLantern', WALL, 1.15 * S, 2.4 * S, PL.p(KC[0], KC[1], 29.3), segs=16)
for k in range(6):
    a = k * math.pi / 3
    c, s_ = math.cos(a), math.sin(a)
    K.relief('relief', KC[0] + 1.15 * c, KC[1] + 1.15 * s_, c, s_, -0.1, 0.18, [(u, 29.7 + v) for u, v in K.arch_band(0.75, 1.65, 0.45, 1.45, 'round')])
    K.opening('dark', KC[0] + 1.15 * c, KC[1] + 1.15 * s_, 29.7, 0.45, 1.45, c, s_, 'round', 0.1)
lathe('viLanternDome', COPPER, [(r * S, z * S) for r, z in ((1.45, 0.0), (1.25, 0.5), (0.65, 1.0), (0.2, 1.3))], PL.p(KC[0], KC[1], 31.7), segs=24, smooth=True)
annulus('viCrown', GOLD, 0.78 * S, 0.55 * S, PL.p(0, 0, 32.9).z, PL.p(0, 0, 33.45).z, segs=24, center=PL.xy(*KC))
for k in range(8):
    a = k * math.pi / 4
    cylinder(nm('viCrownPoint'), GOLD, 0.13 * S, 0.55 * S, PL.p(KC[0] + 0.66 * math.cos(a), KC[1] + 0.66 * math.sin(a), 33.45), segs=6, r2=0.02 * S)
K.blob('gold', KC[0], KC[1], 33.75, 0.36)
K.box('gold', KC[0] - 0.09, KC[1] - 0.09, KC[0] + 0.09, KC[1] + 0.09, 34.0, 35.8)
K.box('gold', KC[0] - 0.5, KC[1] - 0.09, KC[0] + 0.5, KC[1] + 0.09, 35.1, 35.3)

# ------------------------------------------------------------------ the bell tower standing apart in the square
BX, BY = B
lathe('viBellBase', WALL, [(6.3 * S, 0.0), (6.3 * S, 21.8 * S)], PL.p(BX, BY, -0.8), segs=48)
for z0, z1, r in ((-0.8, 1.0, 6.7), (10.0, 10.6, 6.6), (20.0, 21.0, 6.9)):
    lathe(nm('viBellBand'), RELIEF, [(r * S, 0.0), (r * S, (z1 - z0) * S)], PL.p(BX, BY, z0), segs=48)
for k in range(6):
    a = k * math.pi / 3 + 0.3
    c, s_ = math.cos(a), math.sin(a)
    for z in (3.6, 13.0):
        rwin(BX + 6.3 * c, BY + 6.3 * s_, z, 0.8, 2.6, c, s_, glass='dark')
a = math.radians(225.0)
arch('relief', BX + 6.3 * math.cos(a), BY + 6.3 * math.sin(a), 1.0, math.cos(a), math.sin(a), 3.0, 4.5, 2.2, 4.0, 0.4)
K.opening('door', BX + 6.3 * math.cos(a), BY + 6.3 * math.sin(a), 1.0, 2.2, 4.0, math.cos(a), math.sin(a), 'round', 0.2)
# the three octagonal tiers, each on its skirt of roof: arched openings, the clocks, little openings
TIERS = [(21.0, 31.4, 5.0, 'openings', 6.9, 1.6), (31.4, 40.6, 4.0, 'clocks', 5.6, 1.2), (40.6, 45.6, 2.9, 'little', 4.5, 1.0)]
for z0, z1, r, kind, skirt, rise in TIERS:
    segs, phase = (48, 0.0) if kind == 'openings' else (8, math.pi / 8)
    r1 = r * math.cos(math.pi / 8) - 0.1
    lathe(nm('viSkirt'), SPIRE, [(skirt * S, 0.0), (skirt * S, 0.15 * S), (r1 * S, rise * S), (r1 * S, (rise + 0.15) * S)], (0.0, 0.0, 0.0), segs=segs,
          matrix=Matrix.Translation(PL.p(BX, BY, z0)) @ Matrix.Rotation(phase, 4, 'Z'))
    K.solid('wall', octagon(BX, BY, r), z0, z1)
    K.band('relief', octagon(BX, BY, r), z1 - 0.7, z1 - 0.35, 0.25)
    K.band('relief', octagon(BX, BY, r), z1 - 0.35, z1, 0.5)
    ap, cr = r * math.cos(math.pi / 8), 0.06 * r
    for j, q in enumerate(octagon(BX, BY, r)):
        cylinder(nm('viBellColumn'), RELIEF, cr * S, (z1 - z0 - 0.7) * S, PL.p(q[0], q[1], z0), segs=10)
        a = j * math.pi / 4
        c, s_ = math.cos(a), math.sin(a)
        cx, cy = BX + ap * c, BY + ap * s_
        if kind == 'openings':
            arch('relief', cx, cy, z0 + 2.6, c, s_, 2.4, 5.8, 1.7, 5.4, 0.35)
            K.relief('recess', cx, cy, c, s_, -0.1, 0.12, [(u, z0 + 2.6 + v) for u, v in K.arch_band(1.7, 5.4, 1.4, 5.25, 'round')])
            K.opening('dark', cx, cy, z0 + 2.6, 1.4, 5.25, c, s_, 'round', 0.1)
            K.relief('relief', cx, cy, c, s_, -0.1, 0.45, quad(-1.3, z0 + 2.2, 1.3, z0 + 2.6))
        elif kind == 'clocks' and j % 2 == 0:
            m = Matrix.Translation(PL.p(cx, cy, z0 + 4.4)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
            K.relief('relief', cx, cy, c, s_, -0.1, 0.25, quad(-1.15, z0 + 2.9, 1.15, z0 + 5.9))
            cylinder(nm('viDial'), DIAL, S, 0.5 * S, (0.0, 0.0, 0.0), segs=40, matrix=m)
            annulus(nm('viDialRim'), GOLD, 1.12 * S, 0.92 * S, 0.0, 0.6 * S, segs=40, matrix=m)
            hc = (cx + 0.55 * c, cy + 0.55 * s_)
            bar(nm('viHand'), GOLD, PL.p(hc[0], hc[1], z0 + 4.4), PL.p(hc[0], hc[1], z0 + 5.1), 0.14 * S)
            bar(nm('viHand'), GOLD, PL.p(hc[0], hc[1], z0 + 4.4), PL.p(hc[0] - 0.85 * s_, hc[1] + 0.85 * c, z0 + 4.4), 0.11 * S)
        elif kind == 'clocks':
            arch('relief', cx, cy, z0 + 3.0, c, s_, 1.5, 2.9, 0.9, 2.6, 0.3)
            K.opening('dark', cx, cy, z0 + 3.0, 0.9, 2.6, c, s_, 'round', 0.1)
        else:
            arch('relief', cx, cy, z0 + 1.2, c, s_, 1.3, 2.5, 0.8, 2.2, 0.3)
            K.opening('dark', cx, cy, z0 + 1.2, 0.8, 2.2, c, s_, 'round', 0.1)
lathe('viBellSpire', SPIRE, [(r * S, z * S) for r, z in ((3.2, 0.0), (2.5, 1.0), (1.3, 3.8), (0.35, 8.6), (0.08, 9.8))], (0.0, 0.0, 0.0), segs=8,
      matrix=Matrix.Translation(PL.p(BX, BY, 45.6)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
K.blob('gold', BX, BY, 55.6, 0.42)
K.box('gold', BX - 0.08, BY - 0.08, BX + 0.08, BY + 0.08, 55.8, 58.2)
K.box('gold', BX - 0.6, BY - 0.08, BX + 0.6, BY + 0.08, 57.3, 57.46)

# ------------------------------------------------------------------ the Upper Castle on the hill: Gediminas Tower and the ruined walls
GX, GY = TG
Z = TOWER_Z
SQ = [(GX - 4.7, GY - 4.7), (GX + 4.7, GY - 4.7), (GX + 4.7, GY + 4.7), (GX - 4.7, GY + 4.7)]
K.box('brick', GX - 4.7, GY - 4.7, GX + 4.7, GY + 4.7, Z - 2.0, Z + 7.0)               # the square lower storey
K.band('brickD', SQ, Z + 6.3, Z + 7.0, 0.3)
K.band('brickD', SQ, Z - 2.0, Z + 0.6, 0.25)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    x, y = GX + nx * 4.7, GY + ny * 4.7
    arch('brickD', x, y, Z + 2.4, nx, ny, 1.9, 3.0, 1.1, 2.6, 0.3)
    K.opening('dark', x, y, Z + 2.4, 1.1, 2.6, nx, ny, 'round', 0.1)
OCT = octagon(GX, GY, 5.2)
K.solid('brick', OCT, Z + 7.0, Z + 19.0)                                                # the two octagonal storeys
for z0, z1 in ((7.0, 13.2), (13.2, 19.0)):
    K.band('brickD', OCT, Z + z1 - 0.6, Z + z1, 0.25)
    ap = 5.2 * math.cos(math.pi / 8)
    for j in range(8):
        a = j * math.pi / 4
        c, s_ = math.cos(a), math.sin(a)
        arch('brickD', GX + ap * c, GY + ap * s_, Z + z0 + 1.6, c, s_, 1.7, 3.1, 0.95, 2.7, 0.28, 'pointed')
        K.opening('glass', GX + ap * c, GY + ap * s_, Z + z0 + 1.6, 0.95, 2.7, c, s_, 'pointed', 0.1)
K.merlons(octagon(GX, GY, 5.0), Z + 19.0, closed=True, w=1.0, h=1.4, step=1.6, depth=0.6, role='brick')
K.band('brickD', OCT, Z + 18.6, Z + 19.0, 0.3)
cylinder('viFlagpole', POLE, 0.12 * S, 9.0 * S, PL.p(GX, GY, Z + 19.0), segs=8)
for k, colour in enumerate(('#f2bf1b', '#1f7a3e', '#c1272d')):
    K.box(f'flag{k}', GX - 0.05, GY - 4.2, GX + 0.05, GY - 0.1, Z + 26.3 - k * 1.0, Z + 27.3 - k * 1.0)
    ROLES[f'flag{k}'] = material(f'viFlag{k}', colour, 0.6)
for a0, a1 in ((20.0, 75.0), (100.0, 150.0), (205.0, 245.0)):                            # the Upper Castle's ruined walls on the hill's top
    n = int((a1 - a0) / 6.0)
    for k in range(n):
        a, b = math.radians(a0 + (a1 - a0) * k / n), math.radians(a0 + (a1 - a0) * (k + 1) / n)
        p0 = (H[0] + 7.6 * math.cos(a), H[1] + 1.1 * 7.6 * math.sin(a))
        p1 = (H[0] + 7.6 * math.cos(b), H[1] + 1.1 * 7.6 * math.sin(b))
        if math.hypot((p0[0] + p1[0]) / 2 - GX, (p0[1] + p1[1]) / 2 - GY) < 7.5:
            continue
        zb = min(gz(*p0), gz(*p1)) - FLOOR - 1.0
        top = zb + 1.0 + rng.uniform(1.6, 4.4)
        K.turned_box('brick', (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, math.hypot(p1[0] - p0[0], p1[1] - p0[1]) + 0.1, 1.4, zb, top,
                     math.atan2(p1[1] - p0[1], p1[0] - p0[0]))


# ------------------------------------------------------------------ the town round the square: its materials and parts
ROLES.update({'palace': cavity(material('viPalace', '#f1ebdd', 0.7, vary='#e7e0d0', vary_scale=1.0 / (2.0 * S), bump=0.06, bump_scale=1.0 / (0.2 * S)),
                               0.02, 0.42),
              'ptrim': cavity(material('viPalaceTrim', '#d9d0bc', 0.7, vary='#cec4ae', vary_scale=1.0 / S, bump=0.08, bump_scale=1.0 / (0.1 * S)),
                              0.015, 0.5),
              'arsenal': cavity(material('viArsenal', '#eee2c8', 0.72, vary='#e3d7bc', vary_scale=1.0 / (2.0 * S), bump=0.06,
                                         bump_scale=1.0 / (0.2 * S)), 0.02, 0.42),
              'iron': POLE, 'lampGlass': material('viLampGlass', '#f4ecd0', 0.3),
              'bench': material('viBench', '#6b4f36', 0.7, vary='#5e4430', vary_scale=1.0 / (0.3 * S))})
for k, colour in enumerate(('#bf5a3a', '#a94d31')):
    ROLES[f'tiles{k}'] = cavity(material(f'viTiles{k}', colour, 0.75, vary=scenery._shade(colour, 0.9), vary_scale=1.0 / (1.5 * S), bump=0.12,
                                         bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)
HOUSE_COLOURS = ('#e7b65a', '#a8c49a', '#9fbad4', '#f0e2bf', '#efe9dc', '#f1d27a', '#e8c9a0')
for k, colour in enumerate(HOUSE_COLOURS):
    ROLES[f'house{k}'] = cavity(material(f'viHouse{k}', colour, 0.75, vary=scenery._shade(colour, 0.94), vary_scale=1.0 / (2.0 * S), bump=0.06,
                                         bump_scale=1.0 / (0.2 * S)), 0.02, 0.45)


def gable_roof(wall, tiles, x0, y0, x1, y1, z, rise, along_x, courses, over, verge):
    """A tiled gable roof on the walls (x0, y0)-(x1, y1) from their eaves at z, its ridge along x or along y: the
    gables under its ends in the walls' plaster, its slopes laid in courses of tiles as a shell overhanging the
    walls `over` metres and the gables `verge` metres, capping tiles along the ridge."""
    b0, b1, l0, l1 = (y0, y1, x0, x1) if along_x else (x0, x1, y0, y1)
    prism = K.prism_x if along_x else K.prism_y
    mid = (b0 + b1) / 2
    ze = z - over * rise / (mid - b0)
    prism(wall, l0, l1, [(b0, z - 0.05), (b1, z - 0.05), (mid, z + rise - 0.42)])
    prism(tiles, l0 - verge, l1 + verge, coursed_profile(b0 - over, b1 + over, ze, mid, z + rise, courses)
          + [(b1 + over, ze - 0.32), (mid, z + rise - 0.4), (b0 - over, ze - 0.32)])
    prism(tiles, l0 - verge, l1 + verge, [(mid - 0.24, z + rise - 0.1), (mid + 0.24, z + rise - 0.1), (mid + 0.18, z + rise + 0.22),
                                          (mid - 0.18, z + rise + 0.22)])


def dormer(x, y, z, w, h, nx, ny, wall, trim, tiles, slope, out=1.1):
    """A dormer standing out of a roof rising `slope` (up per across), its front out from (x, y): its cheeks in the
    walls' plaster, the window set back in its frame, a little tiled gable over it running back into the roof, the
    plaster gable inside the tiles' verge."""
    K.side_prism(wall, x, y, nx, ny, w, [(-0.6, z - 0.6), (out, z - 0.6), (out, z + h), (-0.6, z + h)])
    hw = w / 2 + 0.3
    K.relief(tiles, x, y, nx, ny, -0.6 - (hw * 0.9 + 0.3) / slope, out + 0.3, [(-hw, z + h - 0.12), (hw, z + h - 0.12), (0.0, z + h - 0.12 + hw * 0.9)])
    K.relief(wall, x, y, nx, ny, out, out + 0.33, [(0.3 - hw, z + h - 0.12), (hw - 0.3, z + h - 0.12), (0.0, z + h - 0.12 + (hw - 0.3) * 0.9)])
    fx, fy = x + nx * out, y + ny * out
    frame(trim, fx, fy, nx, ny, 0.35 - w / 2, z + 0.3, w / 2 - 0.35, z + h - 0.3, 0.16, 0.16)
    K.opening('glass', fx, fy, z + 0.3, w - 0.7, h - 0.6, nx, ny, 'rect', 0.04)


def quoins(x, y, nx, ny, side, z0, z1, role):
    """The quoins up a corner, long and short stones in turn standing out of the plaster, wrapping the corner."""
    n = int((z1 - z0) / 0.85)
    for k in range(n):
        za, zb = z0 + (z1 - z0) * k / n + 0.05, z0 + (z1 - z0) * (k + 1) / n - 0.05
        length = (0.65, 1.0)[k % 2]
        K.relief(role, x, y, nx, ny, -0.1, 0.14, quad(-0.14, za, length, zb) if side > 0 else quad(-length, za, 0.14, zb))


def portal(x, y, nx, ny, w, h, inner, role):
    """A round-headed doorway on the plinth: two steps up to it, its frame of stone and keystone, the door (or the
    dark of a passage) set back in it."""
    K.side_prism('steps', x, y, nx, ny, w + 2.4, [(-0.1, -0.3), (1.4, -0.3), (1.4, 0.45), (-0.1, 0.45)])
    K.side_prism('steps', x, y, nx, ny, w + 1.6, [(-0.1, 0.45), (0.7, 0.45), (0.7, 1.1), (-0.1, 1.1)])
    arch(role, x, y, 1.1, nx, ny, w + 1.2, h + 0.6, w, h, 0.45)
    K.blob(role, x + nx * 0.45, y + ny * 0.45, 1.1 + h + 0.15, 0.45, 1.3)
    K.opening(inner, x, y, 1.1, w, h, nx, ny, 'round', 0.2)


def oculus(x, y, z, r, nx, ny, role):
    """A round window: its ring of stone standing out, the glass set back inside it."""
    ring = [(math.cos(2.0 * math.pi * k / 16), math.sin(2.0 * math.pi * k / 16)) for k in range(17)]
    for (ca, sa), (cb, sb) in zip(ring, ring[1:]):
        K.relief(role, x, y, nx, ny, -0.1, 0.3, [(r * ca, z + r * sa), (r * cb, z + r * sb), ((r + 0.3) * cb, z + (r + 0.3) * sb),
                                                 ((r + 0.3) * ca, z + (r + 0.3) * sa)])
    K.relief('glass', x, y, nx, ny, -0.1, 0.03, [(r * c, z + r * s_) for c, s_ in ring[:16]])


# ------------------------------------------------------------------ the Palace of the Grand Dukes round its courtyard
CX0, CY0, CX1, CY1 = PX0 + PD, PY0 + PD, PX1 - PD, PY1 - PD          # the courtyard
MIDX, MIDY = (PX0 + PX1) / 2, (PY0 + PY1) / 2
OUT = [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)]
COURT = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
for x0, y0, x1, y1 in ((PX0, PY0, PX1, CY0), (PX0, CY1, PX1, PY1), (PX0, CY0, CX0, CY1), (CX1, CY0, PX1, CY1)):
    K.box('palace', x0, y0, x1, y1, -0.8, PH)
K.plinth('ptrim', OUT, h=0.9, out=0.3)
K.plinth('ptrim', COURT, h=0.9, out=-0.3)
for z in (5.6, 10.4):
    K.string_course('ptrim', OUT, z, out=0.22, h=0.32)
    K.string_course('ptrim', COURT, z, out=-0.22, h=0.32)
K.cornice('ptrim', OUT, PH, out=0.9, h=1.1)
K.cornice('ptrim', COURT, PH, out=-0.7, h=0.9)
for x, y, nx, ny, side in ((PX0, PY0, 0.0, -1.0, 1), (PX1, PY0, 0.0, -1.0, -1), (PX0, PY0, -1.0, 0.0, -1), (PX0, PY1, -1.0, 0.0, 1)):
    quoins(x, y, nx, ny, side, 1.1, PH - 1.1, 'ptrim')
for k in range(9):                                  # the south front and the west front facing the cathedral, nine bays each
    for x, y, nx, ny in ((MIDX + 3.9 * (k - 4), PY0, 0.0, -1.0), (PX0, MIDY + 3.9 * (k - 4), -1.0, 0.0)):
        if k == 4:
            portal(x, y, nx, ny, 2.2 if ny else 3.2, 3.6, 'door' if ny else 'dark', 'ptrim')
        else:
            rwin(x, y, 1.9, 1.5, 2.5, nx, ny, 'round', 'ptrim')
        rwin(x, y, 6.5, 1.5, 2.5, nx, ny, 'rect', 'ptrim')
        rwin(x, y, 11.4, 1.5, 2.2, nx, ny, 'rect', 'ptrim')
K.balcony(MIDX, PY0, 6.2, 3.6, 0.0, -1.0, depth=1.1, slab='ptrim', rail='iron')
for k in range(3):                                  # the courtyard's arcade and windows on the faces that show
    for x, y, nx, ny in ((CX0 + 3.5 + 3.5 * k, CY1, 0.0, -1.0), (CX1, CY0 + 3.5 + 3.5 * k, -1.0, 0.0)):
        arch('ptrim', x, y, 0.9, nx, ny, 3.0, 4.2, 2.4, 3.9, 0.35)
        K.opening('dark', x, y, 0.9, 2.4, 3.9, nx, ny, 'round', 0.1)
        rwin(x, y, 6.5, 1.4, 2.4, nx, ny, 'rect', 'ptrim')
        rwin(x, y, 11.4, 1.4, 2.1, nx, ny, 'rect', 'ptrim')
RISE = 5.0
for y0, y1 in ((PY0, CY0), (CY1, PY1)):             # the south and north wings' roofs, then the west and east wings' meeting them
    gable_roof('palace', 'tiles0', PX0, y0, PX1, y1, PH, RISE, True, 9, 0.5, 0.4)
for x0 in (PX0, CX1):
    gable_roof('palace', 'tiles0', x0, PY0 + PD / 2, x0 + PD, PY1 - PD / 2, PH, RISE, False, 9, 0.5, 0.0)
DZ = PH + RISE * 1.6 / (PD / 2) + 0.3               # a dormer's sill, its front 1.6 metres in from the wall below
for k in (1, 3, 5, 7):
    dormer(MIDX + 3.9 * (k - 4), PY0 + 2.7, DZ, 1.6, 1.6, 0.0, -1.0, 'palace', 'ptrim', 'tiles0', RISE / (PD / 2))
for u in (-3.5, 3.5):
    dormer(MIDX + u, CY1 + 2.7, DZ, 1.6, 1.6, 0.0, -1.0, 'palace', 'ptrim', 'tiles0', RISE / (PD / 2))
    dormer(CX1 + 2.7, MIDY + u, DZ, 1.6, 1.6, -1.0, 0.0, 'palace', 'ptrim', 'tiles0', RISE / (PD / 2))
for x, y in ((38.0, PY0 + PD / 2), (58.0, PY0 + PD / 2), (40.0, PY1 - PD / 2), (62.0, PY1 - PD / 2), (PX0 + PD / 2, -3.0), (PX1 - PD / 2, 2.0)):
    K.chimney(x, y, PH + RISE - 0.8, 2.8, 1.0, role='palace', cap='ptrim')

# ------------------------------------------------------------------ the Old Arsenal across the street
A_OUT = [(AX0, AY0), (AX1, AY0), (AX1, AY1), (AX0, AY1)]
AMID = (AX0 + AX1) / 2
K.box('arsenal', AX0, AY0, AX1, AY1, -0.8, AH)
K.plinth('ptrim', A_OUT, h=0.8, out=0.25)
K.string_course('ptrim', A_OUT, 4.95, out=0.2, h=0.3)
K.cornice('ptrim', A_OUT, AH, out=0.75, h=0.9)
for x, y, nx, ny, side in ((AX0, AY0, 0.0, -1.0, 1), (AX1, AY0, 0.0, -1.0, -1), (AX0, AY0, -1.0, 0.0, -1), (AX0, AY1, -1.0, 0.0, 1)):
    quoins(x, y, nx, ny, side, 1.0, AH - 0.9, 'ptrim')
for k in range(7):
    x = AMID + 3.5 * (k - 3)
    if k in (1, 5):
        portal(x, AY0, 0.0, -1.0, 1.8, 3.0, 'door', 'ptrim')
    else:
        rwin(x, AY0, 1.6, 1.3, 2.1, 0.0, -1.0, 'round', 'ptrim')
    rwin(x, AY0, 6.0, 1.3, 1.9, 0.0, -1.0, 'rect', 'ptrim')
for y in (AY0 + 2.5, AY1 - 2.5):                   # the west gable
    rwin(AX0, y, 1.6, 1.3, 2.1, -1.0, 0.0, 'round', 'ptrim')
    rwin(AX0, y, 6.0, 1.3, 1.9, -1.0, 0.0, 'rect', 'ptrim')
oculus(AX0, (AY0 + AY1) / 2, AH + 2.0, 0.85, -1.0, 0.0, 'ptrim')
ARISE = 5.2
gable_roof('arsenal', 'tiles1', AX0, AY0, AX1, AY1, AH, ARISE, True, 8, 0.55, 0.4)
for x in (AMID - 7.0, AMID, AMID + 7.0):
    dormer(x, AY0 + 2.6, AH + ARISE * 1.5 / ((AY1 - AY0) / 2) + 0.3, 1.5, 1.4, 0.0, -1.0, 'arsenal', 'ptrim', 'tiles1', ARISE / ((AY1 - AY0) / 2))
for x in (AX0 + 4.0, AX1 - 4.0):
    K.chimney(x, (AY0 + AY1) / 2, AH + ARISE - 0.8, 2.4, 0.9, role='brick', cap='ptrim')

# ------------------------------------------------------------------ the old town's houses along the square's south side
def town_house(x0, x1, y0, y1, storeys, wall, tiles, low):
    """A house of the old town, its back (y0) on the lane: plinth, string course, cornice, framed windows on its back
    above `low` metres and its door on steps, its tiled gable roof along the row with a dormer or two and a chimney."""
    h = 4.2 + 3.3 * (storeys - 1) + 0.8
    ol = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(wall, x0, y0, x1, y1, -0.8, h)
    K.band('trim', ol, -0.2, 0.6, 0.12)
    K.string_course('trim', ol, 4.0, out=0.15, h=0.25)
    K.cornice('trim', ol, h, out=0.55, h=0.6)
    n = max(2, int((x1 - x0) / 2.8))
    door = hr.randrange(n)
    for j in range(n):
        x = x0 + (x1 - x0) * (j + 0.5) / n
        if low <= 0.0 and j == door:
            frame('trim', x, y0, 0.0, -1.0, -0.65, 0.6, 0.65, 3.0, 0.3, 0.35)
            K.opening('door', x, y0, 0.6, 1.3, 2.4, 0.0, -1.0, 'rect', 0.2)
            K.box('steps', x - 0.95, y0 - 0.6, x + 0.95, y0, -0.3, 0.6)
        elif low <= 0.0:
            rwin(x, y0, 1.1, 1.2, 1.8, 0.0, -1.0, 'rect', 'trim')
        for f in range(1, storeys):
            if 5.0 + 3.3 * (f - 1) > low:
                rwin(x, y0, 5.0 + 3.3 * (f - 1), 1.1, 1.7, 0.0, -1.0, 'rect', 'trim')
    rise = (y1 - y0) * hr.uniform(0.38, 0.46)
    gable_roof(wall, tiles, x0, y0, x1, y1, h, rise, True, 6, 0.45, 0.25)
    for j in range(n):
        if n == 2 or j % 2:
            dormer(x0 + (x1 - x0) * (j + 0.5) / n, y0 + 2.6, h + rise * 1.5 / ((y1 - y0) / 2) + 0.3, 1.4, 1.3, 0.0, -1.0, wall, 'trim', tiles,
                   rise / ((y1 - y0) / 2))
    K.chimney(x0 + (x1 - x0) * hr.uniform(0.25, 0.75), y0 + (y1 - y0) * 0.4, h + rise * 0.8 - 0.3, 1.8 + rise * 0.2, 0.8, role='brick', cap='trim')
    BUILT.append((x0, y0, x1, y1))
    return h


for k, (x0, x1, back, colour) in enumerate(ROW):    # one house deep at the row's ends, two (back to back) in its middle
    if FRONT - back > 15.0:
        mid = back + round((FRONT - back) / 2.0, 1)
        eaves = town_house(x0, x1, back, mid, hr.choice((2, 3)), f'house{colour}', f'tiles{k % 2}', 0.0)
        town_house(x0, x1, mid, FRONT, hr.choice((3, 4)), f'house{(colour + 3) % 7}', f'tiles{(k + 1) % 2}', eaves + 1.0)
    else:
        town_house(x0, x1, back, FRONT, hr.choice((2, 3, 3)), f'house{colour}', f'tiles{k % 2}', 0.0)
west = ROW[0]                                       # the windows in the west end of the row
for y in (west[2] + 2.6, FRONT - 2.6):
    rwin(west[0], y, 1.1, 1.2, 1.8, -1.0, 0.0, 'rect', 'trim')
    rwin(west[0], y, 5.0, 1.1, 1.7, -1.0, 0.0, 'rect', 'trim')

# ------------------------------------------------------------------ the street's kerbs, lamps and benches on the square
for y in (SY0, SY1):
    K.box('steps', SXW - 0.25, y - 0.25, SX1 + 0.25, y + 0.25, -0.3, 0.15)
for x in (SXW, SX1):
    K.box('steps', x - 0.25, SY0, x + 0.25, SY1, -0.3, 0.15)
for x, y in ((-66.0, 22.4), (-48.0, 22.4), (-30.0, 22.4), (-12.0, 22.4), (6.0, 22.4), (-78.0, -8.0), (-66.0, -40.0), (-40.0, -47.0), (-16.0, -48.0),
             (8.0, -48.0), (30.0, -47.0), (24.0, -26.0), (62.0, -27.0)):
    K.box('iron', x - 0.22, y - 0.22, x + 0.22, y + 0.22, -0.2, 0.7)
    K.lamp(x, y, 4.2, 'iron')


def bench(x, y, a):
    """A bench: its seat and back of wood on iron ends, facing a + 90 degrees."""
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('bench', x, y, 1.9, 0.45, 0.42, 0.5, a)
    K.turned_box('bench', x + s_ * 0.22, y - c * 0.22, 1.9, 0.07, 0.55, 0.95, a)
    for u in (-0.85, 0.85):
        K.turned_box('iron', x + c * u, y + s_ * u, 0.07, 0.5, 0.0, 0.92, a)


for x, y, a in ((-56.0, -32.0, 0.0), (-76.0, -16.0, -math.pi / 2), (-36.0, -44.0, 0.0), (-4.0, -44.0, 0.0), (20.0, -44.0, 0.0),
                (50.0, -34.0, 0.0), (-58.0, 20.5, math.pi)):
    bench(x, y, a)

K.build(ROLES, 'vi')
M_ = Matrix.Translation(Vector((0.0, 0.0, FLOOR * S)))         # everything set on the square's floor
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = M_ @ ob.matrix_world


# ------------------------------------------------------------------ the wooded hill, groups of trees on the river's bank, grass, people
def avoid(x, y, r):
    return not land.clear(x, y, r) or math.hypot(x / S + T0[0] - TG[0], y / S + T0[1] - TG[1]) < r / S + 7.5


def hill_slopes(x, y):
    """The band of the hill's slopes, under its flat top down to its foot."""
    d = hill_d(x / S + T0[0], y / S + T0[1])
    return min(d - HILL_P - 1.0, HILL_R - 2.0 - d) / 6.0


wood(land, hill_slopes, kind='broadleaf', size=0.05, density=2.2, cap=150, seed=17, edge=0.15, gaps=0.08, avoid=avoid)
for k, (x, y, r, cap) in enumerate(((-30.0, 46.0, 7.0, 6), (-14.0, 54.0, 9.0, 8), (2.0, 44.0, 8.0, 6), (-6.0, 70.0, 7.0, 5))):
    wood(land, (*PL.xy(x, y), r * S), kind='broadleaf', size=0.05, density=1.6, cap=cap, seed=31 + 3 * k, edge=0.1, gaps=0.15, avoid=avoid)
wood(land, None, kind='broadleaf', size=0.022, density=0.6, cap=36, seed=41, edge=0.3, gaps=0.7, colours=('#4f7a34', '#5d8a3c', '#46702f'), avoid=avoid)
grass_drifts(land, None, size=0.028, density=1.5, cap=600, seed=23, avoid=avoid)
pr = random.Random(5426)
SPOTS = []
while len(SPOTS) < 60:
    x, y = pr.uniform(-86.0, 72.0), pr.uniform(-82.0, 23.0)
    if (PL.r(x, y) < PL.reach - 12.0 and not near_built(x, y, 1.5) and math.hypot(x - B[0], y - B[1]) > 8.5
            and paving(x, y, *PL.xy(x, y)) in ('flags', 'cobbles')):
        SPOTS.append((x, y))
K.people([(x, y, gz(x, y)) for x, y in SPOTS], PL.people_scale(1.5), seed=5426)

render('vilnius')
