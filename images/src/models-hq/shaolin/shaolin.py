# The Shaolin Monastery at the foot of Mount Song in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres and drawn big: the temple's axis of courts stepping up the slope and the Pagoda Forest beside it fill the tile.
# The mountain gate on its coursed stone platform at the head of its stair: red columns on stone bases, the red walls
# over their grey dado, the deep doorway with its studded doors set back in the wall, its frame and door pins, the black
# name board in its gilt frame over it, the painted beams and bracket sets (dougong) under the tiled hip-and-gable roof
# with its rolled tiles, upturned corners, ridge beasts and dragon-tail ridge ends. The red compound walls under their
# corbelled cornices and tiled copings. The Hall of the Heavenly Kings on its terrace with balustrade and stair, its
# lattice doors and windows set between the columns over brick sill walls; the drum tower (west) and the bell tower
# (east), each a coursed brick podium with an arched passage through it, a pavilion with lattice doors under a skirt
# roof, and an open upper storey with its drum or bell under a hip-and-gable roof; the bronze censer on the axis; the
# Mahavira Hall on its high terrace with its double roof, porch, lattice front and clerestory. The courts paved in stone
# flags, the walk up the middle, steles and old cypresses. To the west the Pagoda Forest: monks' stupas of brick and
# stone, dense-eaved towers of many corbelled brick eaves (a saw-tooth course in each), single-storey ones with their
# stepped eaves and crowns, bell-shaped ones with their niches and ring spires; every one on its sumeru plinth with
# corner posts, a doorway or niche cut deep into its body, blind windows, finials of lotus, bowl, rings and jewel. Old
# pines and cypresses among them; the wooded slopes of Mount Song rising behind; people.
# The ground is one piece with the base (scenery.Land / ground_tile).
# Run: blender -b --factory-startup -P shaolin.py -- shaolin-1024.png 1024 shaolin.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import Land, wood, grass_drifts
import scenery

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.031)
S = PL.S
K = Kit(PL)
rng = random.Random(4952)
TURN = math.radians(8.0)                 # the whole set turned so the axis climbs away to the upper left


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def ngon(cx, cy, n, R, rot=0.0):
    return [(cx + R * math.cos(rot + 2 * math.pi * k / n), cy + R * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def cyl(role, x, y, z0, z1, r0, r1=None, segs=12):
    """A round drum or frustum into the kit's role."""
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, cap_tris=False, segments=segs, radius1=r0 * S, radius2=(r0 if r1 is None else r1) * S,
                          depth=(z1 - z0) * S, matrix=Matrix.Translation(PL.p(x, y, (z0 + z1) / 2)))


# ------------------------------------------------------------------ the plan, in metres (x east, y north up the slope; the camera looks from the south-west)
AX = 10.0                                # the temple's axis
FRONT, MID1, MID2, BACK = -27.0, 3.0, 20.0, 37.5
HW1, HW3 = 20.0, 16.0                    # the compound's half widths, front courts and back court
LP, LG, L1, LT, L2, L3, LM = 0.3, 2.6, 2.3, 3.6, 3.3, 4.3, 5.6
GATE_P = (AX - 11.0, -37.0, AX + 11.0, -24.0)
PLAZA = (AX - 17.0, -60.0, AX + 17.0, FRONT)


def court_level(y):
    return L1 if y < MID1 else (L2 if y < MID2 else L3)


def in_rect(x, y, r, m=0.0):
    return r[0] - m <= x <= r[2] + m and r[1] - m <= y <= r[3] + m


def d_rect(x, y, r):
    return math.hypot(max(r[0] - x, 0.0, x - r[2]), max(r[1] - y, 0.0, y - r[3]))


C1 = (AX - HW1, FRONT, AX + HW1, MID2)
C3 = (AX - HW3, MID2, AX + HW3, BACK)


def in_compound(x, y, m=0.0):
    return in_rect(x, y, C1, m) or in_rect(x, y, C3, m)


def d_compound(x, y):
    return min(d_rect(x, y, C1), d_rect(x, y, C3), d_rect(x, y, GATE_P))


def natural(x, y):
    return 0.25 + 0.034 * max(0.0, y + 38.0) + 0.3 * scenery._nz(x * 0.05, y * 0.05, 2.3)


def hill(x, y):
    """Mount Song's wooded foothills round the back of the tile, from the north-west round to the east: rising from
    their foot to a crest a few metres inside the rim, then dropping behind it (out of sight) to the rim."""
    r = math.hypot(x, y)
    hd = math.degrees(math.atan2(x, y))
    wa = smooth((hd + 45.0) / 30.0) * smooth((128.0 - hd) / 30.0)
    if wa <= 0.0:
        return 0.0
    r0 = 32.0 - 6.0 * smooth((hd - 40.0) / 40.0)
    rise = smooth((r - r0) / 13.5)
    fall = smooth((47.2 - r) / 3.4)
    crest = 8.5 + 3.2 * scenery._nz(hd * 0.045, 1.7, 0.4) + 1.6 * scenery._nz(hd * 0.14, 4.1, 0.9)
    rib = 1.0 + 0.2 * scenery._nz(hd * 0.22, r * 0.09, 5.3)
    return wa * rise * fall * crest * rib


def hg(x, y):
    """The ground's height in metres: the courts' bed under their paving inside the walls, the gate's plaza, the slope
    and the hills outside."""
    if in_compound(x, y):
        return court_level(y) - 0.35
    if in_rect(x, y, GATE_P):
        return LG - 0.4
    nat = natural(x, y)
    pz = d_rect(x, y, PLAZA)
    nat = LP + (nat - LP) * smooth((pz - 0.5) / 4.0)
    return nat + hill(x, y) * smooth((d_compound(x, y) - 2.5) / 7.0)


# ------------------------------------------------------------------ materials
def mt(name, c, rough, v, m, bump=0.0, bm=0.1, metallic=0.0):
    return material(name, c, rough, vary=v, vary_scale=1.0 / (m * S), bump=bump, bump_scale=1.0 / (bm * S), metallic=metallic)


ROLES = {
    'plaster': mt('slPlaster', '#ad4231', 0.82, '#9f3a2b', 1.6, 0.12, 0.25),
    'col': mt('slCol', '#a9372b', 0.5, '#9a3126', 0.8),
    'lat': mt('slLat', '#7d4b31', 0.6, '#71432b', 0.6, 0.1, 0.1),
    'latb': mt('slLatB', '#a06a40', 0.55, '#93603a', 0.5),
    'shade': material('slShade', '#45372d', 0.9),
    'door': mt('slDoor', '#97372b', 0.45, '#8a3127', 0.8, 0.1, 0.15),
    'gilt': material('slGilt', '#c9a147', 0.35, metallic=0.65),
    'board': material('slBoard', '#1f2026', 0.4),
    'dgG': mt('slDgG', '#2f6d5c', 0.6, '#2a6253', 0.5),
    'dgB': mt('slDgB', '#365d8d', 0.6, '#30547f', 0.5),
    'beamB': mt('slBeamB', '#2f5684', 0.6, '#2a4d77', 0.7),
    'beamG': mt('slBeamG', '#2d6a59', 0.6, '#285f50', 0.7),
    'stone': cavity(ashlar('slStone', '#c3bcaa', '#958e7f', '#b8b19f', 1.1, 0.5, S), 0.02, 0.6),
    'stonej': material('slStoneJ', '#8d877a', 0.92),
    'rail': cavity(mt('slRail', '#cfc9bb', 0.8, '#c2bcad', 0.6, 0.15, 0.06), 0.015, 0.6),
    'pave': ashlar('slPave', '#c7c1b2', '#9d978a', '#bdb7a7', 1.2, 0.8, S),
    'walk': ashlar('slWalk', '#b4ad9d', '#8c8678', '#a9a292', 0.9, 0.6, S),
    'dado': cavity(ashlar('slDado', '#8e8b85', '#6c6964', '#85827c', 0.5, 0.24, S), 0.02, 0.6),
    'pbrick': cavity(ashlar('slPodium', '#8c8984', '#6a6762', '#827f7a', 0.48, 0.2, S), 0.02, 0.6),
    'tile': mt('slTile', '#5d6266', 0.6, '#53585c', 1.0, 0.25, 0.12),
    'ridge': mt('slRidge', '#4d5154', 0.6, '#45494b', 0.6),
    'beast': material('slBeast', '#474b4e', 0.5),
    'gable': mt('slGable', '#913327', 0.6, '#852e24', 0.8),
    'bronze': mt('slBronze', '#6d5a3e', 0.45, '#5e4d35', 0.4, metallic=0.55),
    'hide': mt('slHide', '#d9c7a2', 0.7, '#cdbb96', 0.3),
    'bark': mt('slBark', '#5a4535', 0.9, '#4d3a2c', 0.5, 0.4, 0.08),
}
PAG = {f'pg{k}': cavity(mt(f'slPag{k}', c, 0.88, v, 0.9, 0.3, 0.05), 0.02, 0.62) for k, (c, v) in enumerate(
    (('#b49c80', '#a68f73'), ('#a39079', '#95836d'), ('#c2b49d', '#b4a68f'), ('#9c958a', '#8f887d'), ('#bca88c', '#ad997e'), ('#c9c3b6', '#bcb6a9')))}
ROLES.update(PAG)
ROLES['pdoor'] = mt('slPagDoor', '#5b4636', 0.8, '#4f3d2f', 0.4)
ROLES['soil'] = mt('slSoil', '#6e5c45', 0.95, '#62523e', 0.4, 0.3, 0.06)
ROLES['lotus'] = cavity(mt('slLotus', '#c6bba6', 0.85, '#b9ae99', 0.4), 0.015, 0.6)
FOL = {k: mt(f'slFol{k}', c, 0.85, v, 0.7, 0.35, 0.12) for k, (c, v) in enumerate(
    (('#4a6c3d', '#416036'), ('#567746', '#4c6a3e'), ('#44623f', '#3c5738'), ('#4e6c46', '#45603e')))}

# ------------------------------------------------------------------ the ground: one piece with the base
GRASS = ('#6e8a44', '#78924d')
land = Land(base=lambda tx, ty: hg(tx / S, ty / S) * S, grass=GRASS, earth='#8b7a5d', cut='#6f604a')
FLAGS = land.mat(ashlar('slFlags', '#c4beaf', '#9a9487', '#bab4a4', 1.3, 0.85, S))
FLOOR = land.mat(mt('slFloor', '#8a8a5f', 0.95, '#7f7f56', 1.5, 0.3, 0.1))
ROCK = land.mat(mt('slRock', '#6d6b58', 0.92, '#5f5d4c', 1.5, 0.6, 0.3))
HILLG = land.mat(mt('slHillTurf', '#5c7a3b', 0.92, '#526e35', 3.0, 0.2, 0.1))
PATH = land.mat(mt('slPath', '#a8987b', 0.95, '#9a8a6e', 2.0, 0.3, 0.1))


def forest_zone(x, y):
    return (x < -12.0 or (x < -7.5 and y < FRONT - 1.0)) and hill(x, y) < 1.0


class Site:
    """The plaza's flags, the worn floor of the Pagoda Forest and its paths, rock on the hills' steep faces."""
    order = 0

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        xm, ym = x / S, y / S
        if d_rect(xm, ym, PLAZA) < 0.01:
            return FLAGS
        if in_compound(xm, ym, 0.8) or in_rect(xm, ym, GATE_P, 0.8):
            return 1
        hh = hill(xm, ym)
        if hh > 2.8 and nzv < 0.25:
            return ROCK
        if hh > 0.8 and math.hypot(xm, ym) < 46.5:
            return HILLG
        if -14.0 < xm < -10.6 and ym > FRONT - 1.0:
            return PATH
        if forest_zone(xm, ym) and math.hypot(xm, ym) < 46.0 and scenery._nz(xm * 0.5, ym * 0.5, 7.7) + 0.6 * scenery._nz(xm * 1.4, ym * 1.4, 2.1) > -0.2:
            return FLOOR
        return None

    def clear(self, x, y, r):
        xm, ym, rm = x / S, y / S, r / S
        return d_compound(xm, ym) > rm + 1.5 and d_rect(xm, ym, PLAZA) > rm + 1.0

    def dress(self):
        """Nothing to lay: the flags and paths are their colour."""


land.add(Site())
land.build()


# ------------------------------------------------------------------ shared building parts
def coursed(role, outline, z0, z1, pitch=0.55, joint=0.07, out=0.07):
    """Masonry in courses over a core in the joints' colour: rings standing proud, a recessed joint under each."""
    n = max(1, round((z1 - z0) / pitch))
    p = (z1 - z0) / n
    for i in range(n):
        K.band(role, outline, z0 + p * i, z0 + p * (i + 1) - joint, out)


def terrace(outline, z0, z1):
    """A stone terrace: its core in the joints' colour, a plinth course, courses standing proud, the moulded coping
    whose top is the floor."""
    K.solid('stonej', outline, z0, z1 - 0.28)
    K.band('stone', outline, z0, z0 + 0.75, 0.2)
    coursed('stone', outline, z0 + 0.75, z1 - 0.3, 0.5, 0.06, 0.08)
    K.solid('stone', offset_outline(outline, 0.16), z1 - 0.3, z1)


def balustrade(ax, ay, bx, by, z, step=1.8):
    """A stone balustrade: posts with capitals and a ball, a solid panel below, little balusters, the hand rail."""
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    n = max(1, round(L / step))
    for k in range(n + 1):
        t = k / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        K.turned_box('rail', px, py, 0.26, 0.26, z - 0.05, z + 1.02, a)
        K.turned_box('rail', px, py, 0.33, 0.33, z + 1.02, z + 1.1, a)
        K.blob('rail', px, py, z + 1.22, 0.14, 1.15)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        cx, cy = ax + (bx - ax) * (t0 + t1) / 2, ay + (by - ay) * (t0 + t1) / 2
        seg = L / n - 0.22
        K.turned_box('rail', cx, cy, seg, 0.13, z - 0.05, z + 0.5, a)
        K.turned_box('rail', cx, cy, seg + 0.01, 0.2, z + 0.5, z + 0.56, a)
        K.turned_box('rail', cx, cy, seg + 0.02, 0.19, z + 0.8, z + 0.92, a)
        for f in (0.25, 0.5, 0.75):
            t = t0 + (t1 - t0) * f
            K.turned_box('rail', ax + (bx - ax) * t, ay + (by - ay) * t, 0.12, 0.12, z + 0.55, z + 0.81, a)


def stair_y(xc, width, y_edge, z0, z1, sgn=-1, tread=0.46, cheeks=True):
    """Steps from z0 up to the edge of a terrace at y_edge (the stair runs out toward sgn), between sloping cheek walls."""
    n = max(2, round((z1 - z0) / 0.25))
    far = y_edge + sgn * tread * n
    for i in range(n):
        zt = z0 + (z1 - z0) * (i + 1) / n - (0.012 if i == n - 1 else 0.0)
        ya = y_edge + sgn * tread * (n - i)
        w = width / 2 - 0.004 * i
        K.box('stone', xc - w, min(ya, y_edge - sgn * 0.3), xc + w, max(ya, y_edge - sgn * 0.3), z0 - 0.3, zt)
    if cheeks:
        for s in (-1, 1):
            xa, xb = sorted((xc + s * width / 2, xc + s * (width / 2 + 0.55)))
            K.prism_x('stone', xa, xb, [(far + sgn * 0.3, z0 - 0.3), (y_edge - sgn * 0.3, z0 - 0.3), (y_edge - sgn * 0.3, z1 + 0.28),
                                        (y_edge, z1 + 0.28), (far, z0 + 0.32), (far + sgn * 0.3, z0 + 0.32)])
    return far


def stair_x(yc, width, x_edge, z0, z1, sgn=-1, tread=0.46):
    n = max(2, round((z1 - z0) / 0.25))
    far = x_edge + sgn * tread * n
    for i in range(n):
        zt = z0 + (z1 - z0) * (i + 1) / n - (0.012 if i == n - 1 else 0.0)
        xa = x_edge + sgn * tread * (n - i)
        w = width / 2 - 0.004 * i
        K.box('stone', min(xa, x_edge - sgn * 0.3), yc - w, max(xa, x_edge - sgn * 0.3), yc + w, z0 - 0.3, zt)
    for s in (-1, 1):
        ya, yb = sorted((yc + s * width / 2, yc + s * (width / 2 + 0.5)))
        K.prism_y('stone', ya, yb, [(far + sgn * 0.3, z0 - 0.3), (x_edge - sgn * 0.3, z0 - 0.3), (x_edge - sgn * 0.3, z1 + 0.25),
                                    (x_edge, z1 + 0.25), (far, z0 + 0.3), (far + sgn * 0.3, z0 + 0.3)])
    return far


def columns(pts, z0, z1, r):
    """Red columns, tapering a little, each on a round stone base over a square plinth stone."""
    for x, y in pts:
        cyl('col', x, y, z0 + 0.3, z1, r, r * 0.88, segs=14)
        cyl('stone', x, y, z0 - 0.02, z0 + 0.34, r * 1.6, r * 1.32, segs=14)
        K.box('stone', x - r * 1.9, y - r * 1.9, x + r * 1.9, y + r * 1.9, z0 - 0.08, z0 + 0.06)


def beams(outline, z):
    """The painted beams along the column heads: the architrave in blue under the green plate, both a ring."""
    inner = offset_outline(outline, -0.32)
    K.band('beamB', inner, z - 0.82, z - 0.36, 0.64)
    K.band('beamG', inner, z - 0.38, z, 0.66)


def bracket(x, y, nx, ny, z, s=1.0):
    """One bracket set (dougong) on the beam, facing out: the bearing block, three tiers each of an arm along the
    wall crossed by an arm reaching out, little blocks on their ends, each tier reaching further."""
    a = math.atan2(ny, nx)
    tx, ty = -ny, nx
    K.turned_box('dgG', x, y, 0.62 * s, 0.62 * s, z, z + 0.3 * s, a)
    zb = z + 0.3 * s
    for k in range(3):
        along, out = (0.95 + 0.24 * k) * s, (0.6 + 0.42 * k) * s
        ra, rb = ('dgB', 'dgG') if k % 2 == 0 else ('dgG', 'dgB')
        K.turned_box(ra, x, y, 0.22 * s, along, zb, zb + 0.2 * s, a)
        c = out / 2 - 0.1 * s
        K.turned_box(ra, x + nx * c, y + ny * c, out + 0.2 * s, 0.24 * s, zb + 0.012, zb + 0.2 * s + 0.012, a)
        for sg in (-1, 1):
            e = sg * (along / 2 - 0.13 * s)
            K.turned_box(rb, x + tx * e, y + ty * e, 0.28 * s, 0.28 * s, zb + 0.2 * s, zb + 0.36 * s, a)
        tip = out - 0.14 * s
        K.turned_box(rb, x + nx * tip, y + ny * tip, 0.3 * s, 0.3 * s, zb + 0.2 * s + 0.012, zb + 0.36 * s + 0.012, a)
        zb += 0.36 * s
    return zb


def bracket_ring(x0, y0, x1, y1, z, s, step=1.55):
    """Bracket sets round a hall's column line, the corner ones turned out; returns the top of the sets and how
    far they reach."""
    def spread(a, b):
        n = max(1, round(abs(b - a) / step))
        return [a + (b - a) * i / n for i in range(1, n)]
    for x in spread(x0, x1):
        bracket(x, y0, 0.0, -1.0, z, s)
        bracket(x, y1, 0.0, 1.0, z, s)
    for y in spread(y0, y1):
        bracket(x0, y, -1.0, 0.0, z, s)
        bracket(x1, y, 1.0, 0.0, z, s)
    for x, y, sx, sy in ((x0, y0, -1, -1), (x1, y0, 1, -1), (x1, y1, 1, 1), (x0, y1, -1, 1)):
        top = bracket(x, y, sx * 0.7071, sy * 0.7071, z, s * 1.08)
    reach = (0.6 + 0.84) * s
    o = rect(x0, y0, x1, y1)
    K.band('beamB', offset_outline(o, -0.3 * s), z + 1.38 * s - 0.02, z + 1.38 * s + 0.3 * s, 0.6 * s)
    K.band('beamG', offset_outline(o, reach - 0.3 * s), z + 1.38 * s - 0.02, z + 1.38 * s + 0.26 * s, 0.32 * s)
    return z + 1.38 * s + 0.3 * s


def braces(xs, y, ny, z):
    """The carved braces (queti) under the architrave either side of each column head on a front."""
    for i, x in enumerate(xs):
        for sg in (-1, 1):
            if (i == 0 and sg < 0) or (i == len(xs) - 1 and sg > 0):
                continue
            prof = [(x + sg * 0.25, z), (x + sg * 1.25, z), (x + sg * 1.0, z - 0.14), (x + sg * 0.62, z - 0.32), (x + sg * 0.25, z - 0.62)]
            if sg < 0:
                prof = list(reversed(prof))
            K.relief('dgG', 0.0, y, 0.0, ny, -0.09, 0.09, [(u * (-ny), zz) for u, zz in prof])


def lattice(x, y, nx, ny, w, z0, z1, leaves=4, door=True):
    """Lattice doors (door=True) or windows in a bay, its front plane through (x, y) facing (nx, ny): the dark room
    behind, the frame of stiles and rails, the lattice of bars set back inside it, sunk panels low on the doors,
    the head rail over it."""
    K.relief('shade', x, y, nx, ny, -0.52, -0.4, quad(-w / 2 - 0.05, z0, w / 2 + 0.05, z1))
    K.relief('lat', x, y, nx, ny, -0.34, 0.02, quad(-w / 2 - 0.05, z1, w / 2 + 0.05, z1 + 0.3))
    K.relief('lat', x, y, nx, ny, -0.34, 0.04, quad(-w / 2 - 0.05, z0 - 0.04, w / 2 + 0.05, z0 + 0.14))
    lw = w / leaves
    zm = z0 + 0.4 * (z1 - z0) if door else z0 + 0.14
    for i in range(leaves + 1):
        u = -w / 2 + lw * i
        K.relief('lat', x, y, nx, ny, -0.3, 0.0, quad(u - 0.07, z0, u + 0.07, z1))
    for zz in ((z0 + 0.14, zm - 0.07, zm + 0.12, z1 - 0.14) if door else (z1 - 0.14,)):
        K.relief('lat', x, y, nx, ny, -0.3, 0.0, quad(-w / 2, zz - 0.07, w / 2, zz + 0.07))
    for i in range(leaves):
        u0, u1 = -w / 2 + lw * i + 0.07, -w / 2 + lw * (i + 1) - 0.07
        if door:
            K.relief('lat', x, y, nx, ny, -0.3, -0.17, quad(u0, z0 + 0.2, u1, zm - 0.12))
            K.relief('latb', x, y, nx, ny, -0.3, -0.1, quad(u0 + 0.1, z0 + 0.35, u1 - 0.1, zm - 0.27))
        ztop, zbot = z1 - 0.21, (zm + 0.19 if door else zm + 0.05)
        nv = max(1, round((u1 - u0) / 0.3))
        for j in range(1, nv):
            u = u0 + (u1 - u0) * j / nv
            K.relief('latb', x, y, nx, ny, -0.28, -0.12, quad(u - 0.035, zbot, u + 0.035, ztop))
        nh = max(1, round((ztop - zbot) / 0.32))
        for j in range(1, nh):
            zz = zbot + (ztop - zbot) * j / nh
            K.relief('latb', x, y, nx, ny, -0.28, -0.12, quad(u0, zz - 0.035, u1, zz + 0.035))


def sill_window(x, y, nx, ny, w, zf, z0, z1, leaves=4):
    """Lattice windows over a brick sill wall with its wooden sill board."""
    K.relief('dado', x, y, nx, ny, -0.5, 0.1, quad(-w / 2 - 0.05, zf - 0.05, w / 2 + 0.05, z0 - 0.06))
    K.relief('lat', x, y, nx, ny, -0.4, 0.16, quad(-w / 2 - 0.05, z0 - 0.08, w / 2 + 0.05, z0 + 0.02))
    lattice(x, y, nx, ny, w, z0 + 0.02, z1, leaves, door=False)


def solid_wall(x0, y0, x1, y1, zf, z1, lift=0.0):
    """A red plastered wall over its grey dado (lift: where two walls meet, one dado a hair higher)."""
    K.box('plaster', x0, y0, x1, y1, zf - 0.1, z1)
    K.box('dado', x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, zf - 0.1, zf + 1.05 + lift)
    K.box('dado', x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, zf + 1.05 + lift, zf + 1.15 + lift)


def pierced_wall(ax, ay, bx, by, th, zf, ztop, wins, dado=True, leaves=4):
    """A red wall along the line a->b (its middle), th thick, its outer face to the right of a->b, cut through by
    window openings [(u along it from a, w, z0, z1)]: lattice windows set back in each, a stone sill under it."""
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    nx, ny = ty, -tx

    def piece(u0, u1, z0, z1, role='plaster', o=0.0):
        h = th / 2 + o
        K.solid(role, [(ax + tx * u0 + nx * h, ay + ty * u0 + ny * h), (ax + tx * u1 + nx * h, ay + ty * u1 + ny * h),
                       (ax + tx * u1 - nx * h, ay + ty * u1 - ny * h), (ax + tx * u0 - nx * h, ay + ty * u0 - ny * h)], z0, z1)
    u = 0.0
    for uc, w, z0, z1 in sorted(wins):
        piece(u, uc - w / 2, zf - 0.1, ztop)
        piece(uc - w / 2, uc + w / 2, zf - 0.1, z0)
        piece(uc - w / 2, uc + w / 2, z1, ztop)
        u = uc + w / 2
        fx, fy = ax + tx * uc + nx * (th / 2 - 0.24), ay + ty * uc + ny * (th / 2 - 0.24)
        lattice(fx, fy, nx, ny, w, z0 + 0.02, z1 - 0.3, leaves, door=False)
        K.relief('stone', ax + tx * uc + nx * th / 2, ay + ty * uc + ny * th / 2, nx, ny, -0.3, 0.14, quad(-w / 2 - 0.15, z0 - 0.14, w / 2 + 0.15, z0 + 0.02))
    piece(u, L, zf - 0.1, ztop)
    if dado:
        piece(-0.06, L + 0.06, zf - 0.1, zf + 1.05, 'dado', 0.06)
        piece(-0.1, L + 0.1, zf + 1.05, zf + 1.15, 'dado', 0.1)


def beasts(cx, cy, z0, w, d, ridge, h, kick, gable, ridge_h, n, r):
    """The little glazed beasts down each hip from the upturned corner, the first one larger, each with its head."""
    for e in (1, 3):
        for u in (-1, 1):
            for k in range(n):
                px, py, pz = Kit.east_roof_point(0.04 + 0.05 * k, e, u, w, d, ridge, h, kick, 1.5, gable)
                rr = r * (1.3 if k == 0 else 1.0)
                L = math.hypot(px, py) or 1.0
                K.blob('beast', cx + px, cy + py, z0 + pz + ridge_h * 0.45 + rr * 0.9, rr, 1.25)
                K.blob('beast', cx + px * (1 + rr * 0.9 / L), cy + py * (1 + rr * 0.9 / L), z0 + pz + ridge_h * 0.45 + rr * 1.9, rr * 0.6, 1.1)


def gable_fish(cx, cy, z0, w, ridge, h, gable):
    """The gilt hanging fish at the apex of each gable of a hip-and-gable roof."""
    half = w / 2 - (w / 2 - ridge / 2) * gable
    zc = z0 + h * 0.86
    for sx in (-1, 1):
        K.relief('gilt', cx + sx * (half + 0.18), cy, sx, 0.0, -0.06, 0.1,
                 [(-0.3, zc - 0.5), (0.3, zc - 0.5), (0.42, zc - 0.15), (0.0, zc + 0.35), (-0.42, zc - 0.15)])
        K.relief('gilt', cx + sx * (half + 0.18), cy, sx, 0.0, -0.06, 0.08, [(-0.1, zc - 1.3), (0.1, zc - 1.3), (0.1, zc - 0.5), (-0.1, zc - 0.5)])


CHIWEN = [(-0.25, 0.0), (1.5, 0.0), (1.25, 0.5), (0.9, 0.9), (0.8, 1.5), (0.95, 1.9), (1.25, 2.1), (1.45, 1.95), (1.5, 2.25), (1.2, 2.55),
          (0.75, 2.5), (0.35, 2.2), (0.1, 2.6), (-0.15, 2.3), (-0.3, 1.6), (-0.3, 0.6)]


def chiwen(cx, cy, z0, w, ridge, h, gable, ridge_h):
    """The dragon-tail ornaments on the ridge's ends, curling up and in."""
    half = w / 2 - (w / 2 - ridge / 2) * gable
    k = ridge_h / 1.4 * 0.95
    zb = z0 + h + ridge_h * 0.7
    for sx in (-1, 1):
        K.relief('ridge', cx + sx * (half - 0.1), cy, 0.0, -1.0, -0.3 * k, 0.3 * k, [(-sx * u * k, zb + z * k) for u, z in CHIWEN])
        K.relief('ridge', cx + sx * (half - 0.1), cy, 0.0, -1.0, -0.38 * k, 0.38 * k, [(-sx * u * k, zb + z * k) for u, z in
                                                                                       ((0.2, 0.0), (1.3, 0.0), (1.2, 0.35), (0.3, 0.35))])


def hall_roof(name, cx, cy, z0, w, d, ridge, h, kick, ridge_h=1.4, beast_n=5, beast_r=0.24, roll_step=1.0):
    K.east_roof(name, ROLES['tile'], cx, cy, z0, w, d, ridge, h, kick, ridge_h=ridge_h, roll_step=roll_step, roll_r=0.2,
                gable=0.5, gable_mat=ROLES['gable'])
    chiwen(cx, cy, z0, w, ridge, h, 0.5, ridge_h)
    beasts(cx, cy, z0, w, d, ridge, h, kick, 0.5, ridge_h, beast_n, beast_r)
    gable_fish(cx, cy, z0, w, ridge, h, 0.5)


def cum(x0, widths):
    out = [x0]
    for b in widths:
        out.append(out[-1] + b)
    return out


# ------------------------------------------------------------------ the courts: paving, the walk up the middle, the steps between them
K.box('pave', AX - HW1 + 0.2, FRONT + 0.2, AX + HW1 - 0.2, MID1 + 0.3, L1 - 0.6, L1)
K.box('pave', AX - HW1 + 0.2, MID1, AX + HW1 - 0.2, MID2 + 0.3, L1 - 0.6, L2)
K.box('pave', AX - HW3 + 0.2, MID2, AX + HW3 - 0.2, BACK - 0.2, L2 - 0.6, L3)
K.box('walk', AX - 2.0, -24.5, AX + 2.0, -12.0, L1 - 0.2, L1 + 0.12)
K.box('walk', AX - 2.0, 3.0, AX + 2.0, 11.0, L2 - 0.2, L2 + 0.12)
for sx in (-1, 1):                                       # the retaining edges between the courts, their balustrades and side stairs
    stair_y(AX + sx * 16.2, 2.6, MID1 - 0.18, L1, L2, sgn=-1)
    for u0, u1 in ((12.35, 14.3), (18.1, HW1 - 0.3)):
        xa, xb = sorted((AX + sx * u0, AX + sx * u1))
        K.box('stone', xa, MID1 - 0.18, xb, MID1 + 0.12, L1 - 0.3, L2 + 0.06)
        balustrade(xa + 0.2, MID1 - 0.03, xb - 0.2, MID1 - 0.03, L2 + 0.06, 1.7)
    xa, xb = sorted((AX + sx * 14.5, AX + sx * (HW3 - 0.3)))
    K.box('stone', xa, MID2 - 0.18, xb, MID2 + 0.12, L2 - 0.3, L3 + 0.06)


# ------------------------------------------------------------------ the compound's red walls
def ground_min(pts):
    return min(hg(x, y) for x, y in pts)


def red_wall(x0, y0, x1, y1, zi, top, lift=0.0):
    """A wall along x or y: its grey brick dado, the red plastered body, the corbelled cornice and the tiled coping
    with its courses and ridge. zi: the court's floor inside."""
    along_x = abs(x1 - x0) > abs(y1 - y0)
    samples = [(x0 + (x1 - x0) * t / 6, y0 + (y1 - y0) * t / 6) for t in range(7)]
    off = [(x + (0 if along_x else s * 1.2), y + (s * 1.2 if along_x else 0)) for x, y in samples for s in (-1, 1)]
    zb = min(ground_min(off), zi) - 0.4
    K.box('plaster', x0, y0, x1, y1, zb, top)
    K.box('dado', x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, zb, zi + 0.9 + lift)
    K.box('dado', x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, top - 0.34, top - 0.18)
    K.box('dado', x0 - 0.22, y0 - 0.22, x1 + 0.22, y1 + 0.22, top - 0.18, top)
    if along_x:
        yc = (y0 + y1) / 2
        K.prism_x('tile', x0 - 0.35, x1 + 0.35, coursed_profile(yc - 0.95, yc + 0.95, top - 0.02, yc, top + 0.8, 3, lip=0.07))
        K.box('ridge', x0 - 0.35, yc - 0.14, x1 + 0.35, yc + 0.14, top + 0.62, top + 0.95)
    else:
        xc = (x0 + x1) / 2
        K.prism_y('tile', y0 - 0.35, y1 + 0.35, coursed_profile(xc - 0.95, xc + 0.95, top - 0.02, xc, top + 0.8, 3, lip=0.07))
        K.box('ridge', xc - 0.14, y0 - 0.35, xc + 0.14, y1 + 0.35, top + 0.62, top + 0.95)


WT = 0.5                                                 # the walls' half thickness
for sx in (-1, 1):
    xa, xb = sorted((AX + sx * 7.3, AX + sx * (HW1 + WT + 0.04)))
    red_wall(xa, FRONT - WT, xb, FRONT + WT, L1, L1 + 3.2)
    xw = AX + sx * HW1
    red_wall(xw - WT, FRONT - WT + 0.03, xw + WT, MID1 + 0.02, L1, L1 + 3.21, lift=0.02)
    red_wall(xw - WT - 0.01, MID1 - 0.02, xw + WT + 0.01, MID2 + WT - 0.03, L2, L2 + 3.2)
    xa, xb = sorted((AX + sx * (HW3 - WT), AX + sx * (HW1 + WT + 0.05)))
    red_wall(xa, MID2 - WT, xb, MID2 + WT, L2, L2 + 3.22, lift=0.02)
    xw = AX + sx * HW3
    red_wall(xw - WT, MID2 - 0.02, xw + WT, BACK + WT - 0.03, L3, L3 + 3.2)
red_wall(AX - HW3 - WT - 0.03, BACK - WT, AX + HW3 + WT + 0.03, BACK + WT, L3, L3 + 3.21, lift=0.02)

# ------------------------------------------------------------------ the mountain gate
terrace(rect(*GATE_P), LP - 0.4, LG)
stair_far = stair_y(AX, 7.0, GATE_P[1], LP, LG, sgn=-1)
for sx in (-1, 1):
    xa, xb = sorted((AX + sx * 4.1, AX + sx * 10.7))
    balustrade(xa, GATE_P[1] + 0.25, xb, GATE_P[1] + 0.25, LG, 1.65)
    xe = AX + sx * 10.75
    balustrade(xe, GATE_P[1] + 0.25, xe, FRONT - 0.6, LG, 1.65)
GY0, GY1 = -34.1, -26.9                                  # the gate's front and back column lines
GXS = [AX - 7.0, AX - 3.0, AX + 3.0, AX + 7.0]
GH = 5.2
columns([(x, y) for x in GXS for y in (GY0, (GY0 + GY1) / 2, GY1)], LG, LG + GH, 0.34)
GF = GY0 + 1.2                                           # the front wall's face, behind the porch
DW, DH = 3.0, 3.5                                        # the doorway
K.box('plaster', AX - 7.0, GF, AX - DW / 2, GF + 1.0, LG - 0.1, LG + GH - 0.8)
K.box('plaster', AX + DW / 2, GF, AX + 7.0, GF + 1.0, LG - 0.1, LG + GH - 0.8)
K.box('plaster', AX - DW / 2, GF, AX + DW / 2, GF + 1.0, LG + DH + 0.35, LG + GH - 0.8)
for xa, xb in ((AX - 6.55, AX - DW / 2 - 0.45), (AX + DW / 2 + 0.45, AX + 6.55)):
    K.box('dado', xa, GF - 0.07, xb, GF + 0.5, LG - 0.1, LG + 1.05)
    K.box('dado', xa, GF - 0.11, xb, GF + 0.5, LG + 1.05, LG + 1.15)
# the doorway: its stone pier blocks, the wooden frame and lintel standing proud, the door pins, the threshold, the
# two studded doors set back in the wall, their bronze knockers
K.relief('lat', AX, GF, 0.0, -1.0, -0.05, 0.14, [(u, LG + v) for u, v in Kit.arch_band(DW + 0.7, DH + 0.42, DW, DH, 'rect')])
for sg in (-1, 1):
    K.box('stone', AX + sg * (DW / 2 + 0.05) - 0.3, GF - 0.45, AX + sg * (DW / 2 + 0.05) + 0.3, GF + 0.2, LG - 0.05, LG + 0.7)
    K.relief('gilt', AX + sg * 0.75, GF, 0.0, -1.0, 0.1, 0.38, [(-0.17, LG + DH + 0.06), (0.17, LG + DH + 0.06), (0.17, LG + DH + 0.36), (-0.17, LG + DH + 0.36)])
K.relief('lat', AX, GF, 0.0, -1.0, -0.72, -0.4, quad(-DW / 2, LG - 0.05, DW / 2, LG + 0.42))
K.relief('shade', AX, GF, 0.0, -1.0, -1.0, -0.62, quad(-DW / 2, LG, DW / 2, LG + DH))
for sg in (-1, 1):
    u0, u1 = sorted((sg * 0.02, sg * (DW / 2 - 0.02)))
    K.relief('door', AX, GF, 0.0, -1.0, -0.66, -0.52, quad(u0, LG + 0.42, u1, LG + DH - 0.02))
    for i in range(4):
        for j in range(7):
            K.blob('gilt', AX + sg * (0.3 + 0.3 * i), GF + 0.52, LG + 0.75 + 0.38 * j, 0.075, 0.8)
    K.blob('bronze', AX + sg * 0.22, GF + 0.46, LG + 1.9, 0.16, 0.7)
# the name board over the door, hung in front of the architrave: black, in its gilt frame, the three gilt characters
PZ = LG + GH - 0.62
PY = GY0 - 0.42
K.relief('board', AX, PY, 0.0, -1.0, -0.12, 0.08, quad(-2.1, PZ - 0.78, 2.1, PZ + 0.78))
for q in (quad(-2.32, PZ - 0.98, 2.32, PZ - 0.78), quad(-2.32, PZ + 0.78, 2.32, PZ + 0.98), quad(-2.32, PZ - 0.78, -2.1, PZ + 0.78),
          quad(2.1, PZ - 0.78, 2.32, PZ + 0.78)):
    K.relief('gilt', AX, PY, 0.0, -1.0, -0.1, 0.16, q)
STROKES = (  # 少 林 寺 in strokes on a unit square (u, v), each stroke a bar from one point to another
    [((0.5, 0.95), (0.5, 0.42)), ((0.22, 0.78), (0.32, 0.6)), ((0.78, 0.78), (0.68, 0.6)), ((0.82, 0.5), (0.15, 0.05))],
    [((0.04, 0.72), (0.44, 0.72)), ((0.24, 0.95), (0.24, 0.05)), ((0.22, 0.6), (0.05, 0.25)), ((0.26, 0.6), (0.42, 0.42)),
     ((0.54, 0.72), (0.96, 0.72)), ((0.75, 0.95), (0.75, 0.05)), ((0.73, 0.6), (0.54, 0.22)), ((0.77, 0.6), (0.96, 0.25))],
    [((0.3, 0.84), (0.7, 0.84)), ((0.12, 0.64), (0.88, 0.64)), ((0.5, 0.97), (0.5, 0.64)), ((0.06, 0.44), (0.94, 0.44)),
     ((0.66, 0.56), (0.66, 0.04)), ((0.66, 0.04), (0.52, 0.12)), ((0.3, 0.32), (0.4, 0.2))])
for c, strokes in enumerate(STROKES):
    u0 = 1.25 - c * 1.25 - 0.5                           # read from the right, as the board is
    for (a0, b0), (a1, b1) in strokes:
        ua, za, ub, zb_ = u0 + a0, PZ - 0.5 + b0, u0 + a1, PZ - 0.5 + b1
        L = math.hypot(ub - ua, zb_ - za) or 1.0
        pu, pz = -(zb_ - za) / L * 0.065, (ub - ua) / L * 0.065
        K.relief('gilt', AX, PY, 0.0, -1.0, 0.0, 0.14, [(ua + pu, za + pz), (ub + pu, zb_ + pz), (ub - pu, zb_ - pz), (ua - pu, za - pz)])
# the side walls and the back wall with its doorway
for sx in (-1, 1):
    xa, xb = sorted((AX + sx * 6.6, AX + sx * 7.4))
    solid_wall(xa, GF + 0.02, xb, GY1 + 0.37, LG, LG + GH - 0.8, lift=0.02)
K.box('plaster', AX - 7.0, GY1 - 0.4, AX - DW / 2, GY1 + 0.37, LG - 0.1, LG + GH - 0.8)
K.box('plaster', AX + DW / 2, GY1 - 0.4, AX + 7.0, GY1 + 0.37, LG - 0.1, LG + GH - 0.8)
K.box('plaster', AX - DW / 2, GY1 - 0.4, AX + DW / 2, GY1 + 0.37, LG + DH + 0.3, LG + GH - 0.8)
K.relief('shade', AX, GY1 + 0.37, 0.0, 1.0, -0.9, -0.3, quad(-DW / 2, LG, DW / 2, LG + DH))
beams(rect(AX - 7.0, GY0, AX + 7.0, GY1), LG + GH)
braces(GXS, GY0, -1.0, LG + GH - 0.82)
zt = bracket_ring(AX - 7.0, GY0, AX + 7.0, GY1, LG + GH, 1.0)
hall_roof('gateRoof', AX, (GY0 + GY1) / 2, zt + 0.42, 14.0 + 4.3, 7.2 + 4.3, 7.0, 4.4, 1.4, ridge_h=1.25, beast_n=4, beast_r=0.22, roll_step=0.95)
stair_y(AX, 5.0, GY1 + 2.6, L1, LG, sgn=1, cheeks=False)   # steps down from the gate into the first court


def paifang(xc, yc, k):
    """A stone memorial archway across the plaza, its passages running east-west: four square pillars clasped by drum
    stones, the tall middle opening between lower side ones, beams with the inscribed panel between them, little
    stone bracket blocks and a carved tiled roof over each opening."""
    z0 = LP
    ys, hs = (-4.2, -1.6, 1.6, 4.2), (4.7, 6.3, 6.3, 4.7)
    for y_, h_ in zip(ys, hs):
        K.box('rail', xc - 0.32, yc + y_ - 0.32, xc + 0.32, yc + y_ + 0.32, z0 - 0.3, z0 + h_)
        K.box('rail', xc - 0.4, yc + y_ - 0.4, xc + 0.4, yc + y_ + 0.4, z0 - 0.3, z0 + 0.35)
        for s_ in (-1, 1):
            xa, xb = sorted((xc + s_ * 0.3, xc + s_ * 1.25))
            K.box('rail', xa, yc + y_ - 0.2, xb, yc + y_ + 0.2, z0 - 0.1, z0 + 0.62)
            K.blob('rail', xc + s_ * 0.72, yc + y_, z0 + 1.0, 0.4, 1.0)
    for (ya, yb, zl, zh) in ((ys[1], ys[2], 4.3, 5.9), (ys[0], ys[1], 3.3, 4.3), (ys[2], ys[3], 3.3, 4.3)):
        K.box('rail', xc - 0.28, yc + ya, xc + 0.28, yc + yb, z0 + zl, z0 + zl + 0.42)
        K.box('rail', xc - 0.28, yc + ya, xc + 0.28, yc + yb, z0 + zh - 0.38, z0 + zh)
        K.box('stonej', xc - 0.2, yc + ya + 0.3, xc + 0.2, yc + yb - 0.3, z0 + zl + 0.4, z0 + zh - 0.36)
        for s_ in (-1, 1):
            K.box('rail', xc + s_ * 0.18 - 0.05, yc + ya + 0.3, xc + s_ * 0.18 + 0.05, yc + yb - 0.3, z0 + zl + 0.4, z0 + zl + 0.52)
            K.box('rail', xc + s_ * 0.18 - 0.05, yc + ya + 0.3, xc + s_ * 0.18 + 0.05, yc + yb - 0.3, z0 + zh - 0.48, z0 + zh - 0.36)
        n = max(2, round((yb - ya) / 0.55))
        for j in range(n):
            y_ = yc + ya + (yb - ya) * (j + 0.5) / n
            K.box('rail', xc - 0.36, y_ - 0.13, xc + 0.36, y_ + 0.13, z0 + zh, z0 + zh + 0.22)
        before = set(bpy.data.objects)
        mid = (ya + yb) / 2
        K.east_roof(f'paifangRoof{k}{zl}', ROLES['rail'], xc, yc + mid, z0 + zh + 0.55, (yb - ya) + 1.4, 1.7, (yb - ya) - 0.2, 0.85, 0.35,
                    ridge_h=0.32, roll_step=0.42, roll_r=0.09)
        turn = Matrix.Translation(PL.p(xc, yc + mid, 0.0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation(-PL.p(xc, yc + mid, 0.0))
        for ob in set(bpy.data.objects) - before:
            ob.matrix_world = turn @ ob.matrix_world


paifang(AX - 13.5, -36.5, 0)
paifang(AX + 13.5, -36.5, 1)


def lion(xc, yc, side, k=1.35):
    """A stone guardian lion at the stair's foot, facing out over the plaza: a moulded plinth, the seated beast with its
    haunches, chest and straight forelegs, the big head ringed with curls of mane, a ball under the male's paw (east)
    and a cub under the female's (west). k scales it up to read at map size."""
    def bx(role, x0, y0, x1, y1, z0_, z1_):
        K.box(role, xc + x0 * k, yc + y0 * k, xc + x1 * k, yc + y1 * k, LP + z0_ * k, LP + z1_ * k)

    def bl(dx, dy, dz, r, sq):
        K.blob('rail', xc + dx * k, yc + dy * k, LP + dz * k, r * k, sq)

    bx('stone', -0.9, -0.65, 0.9, 0.65, -0.15, 0.32)
    bx('stonej', -0.76, -0.52, 0.76, 0.52, 0.3, 0.8)
    bx('stone', -0.86, -0.6, 0.86, 0.6, 0.78, 1.0)
    zt = 1.0
    bl(0.0, 0.2, zt + 0.42, 0.52, 0.85)                                  # the haunches
    for s_ in (-1, 1):
        bl(s_ * 0.38, 0.18, zt + 0.3, 0.3, 0.9)                         # the hind legs folded under
    bl(0.0, -0.08, zt + 0.95, 0.42, 1.35)                               # the chest, upright
    for s_ in (-1, 1):
        cyl('rail', xc + s_ * 0.22 * k, yc - 0.36 * k, LP + (zt - 0.02) * k, LP + (zt + 0.82) * k, 0.13 * k, 0.11 * k, segs=8)   # the forelegs
        bl(s_ * 0.22, -0.44, zt + 0.08, 0.15, 0.7)                      # the paws
    zh = zt + 1.6
    bl(0.0, -0.2, zh, 0.4, 1.0)                                         # the head
    bl(0.0, -0.56, zh - 0.1, 0.19, 0.8)                                 # the muzzle
    for s_ in (-1, 1):
        bl(s_ * 0.16, -0.5, zh + 0.1, 0.09, 1.0)                        # the brows over the eyes
    for j in range(11):                                                 # the curled mane round the head
        a = math.pi * (-0.1 + 1.2 * j / 10)
        bl(0.4 * math.cos(a), -0.08 + 0.26 * math.sin(a), zh - 0.05 + 0.3 * math.sin(a) ** 2, 0.13, 1.0)
    for j in range(4):
        bl((j - 1.5) * 0.17, 0.08, zh - 0.42, 0.12, 1.0)                # the curls down the back of the neck
    bl(-side * 0.2, 0.62, zt + 0.5, 0.16, 1.2)                          # the curled tail
    if side > 0:
        bl(0.3, -0.52, zt + 0.17, 0.17, 1.0)                            # the ball
    else:
        bl(-0.32, -0.42, zt + 0.16, 0.16, 0.9)                          # the cub
        bl(-0.32, -0.55, zt + 0.32, 0.11, 1.0)


lion(AX - 5.9, -39.5, -1)
lion(AX + 5.9, -39.5, 1)

# the great bronze incense burner on the axis in front of the gate: a round moulded stand, three legs, the bowl with its
# handles, and a two-tier pavilion lid
PX_, PY_ = AX, -43.5
cyl('stone', PX_, PY_, LP - 0.2, LP + 0.42, 1.55, segs=16)
cyl('stonej', PX_, PY_, LP + 0.4, LP + 0.72, 1.3, segs=16)
cyl('stone', PX_, PY_, LP + 0.7, LP + 0.88, 1.42, segs=16)
for j in range(3):
    a = 2 * math.pi * j / 3 - math.pi / 2
    cyl('bronze', PX_ + 0.72 * math.cos(a), PY_ + 0.72 * math.sin(a), LP + 0.86, LP + 1.75, 0.18, 0.13, segs=8)
    K.blob('bronze', PX_ + 0.72 * math.cos(a), PY_ + 0.72 * math.sin(a), LP + 1.02, 0.22, 0.8)
lathe('slCenserBig', ROLES['bronze'], [(0.35 * S, 0.0), (0.95 * S, 0.12 * S), (1.2 * S, 0.5 * S), (1.24 * S, 0.95 * S), (1.08 * S, 1.2 * S),
                                        (1.28 * S, 1.28 * S), (1.28 * S, 1.42 * S), (0.92 * S, 1.42 * S)], PL.p(PX_, PY_, LP + 1.65), segs=24, smooth=True)
for s_ in (-1, 1):
    K.box('bronze', PX_ + s_ * 1.18 - 0.07, PY_ - 0.3, PX_ + s_ * 1.18 + 0.07, PY_ + 0.3, LP + 3.0, LP + 3.62)
cyl('bronze', PX_, PY_, LP + 3.05, LP + 3.55, 0.72)
for j in range(4):                                                                   # the lid's four little posts
    a = math.pi / 4 + j * math.pi / 2
    cyl('bronze', PX_ + 1.05 * math.cos(a), PY_ + 1.05 * math.sin(a), LP + 3.0, LP + 4.17, 0.07, segs=6)
K.east_roof('slCenserBigLid', ROLES['bronze'], PX_, PY_, LP + 4.15, 2.0, 2.0, 0.0, 0.7, 0.3, rolls=False, ridge_h=0.22)
cyl('bronze', PX_, PY_, LP + 4.7, LP + 5.1, 0.36)
K.east_roof('slCenserBigLid2', ROLES['bronze'], PX_, PY_, LP + 5.35, 1.3, 1.3, 0.0, 0.5, 0.22, rolls=False, ridge_h=0.16)
K.blob('bronze', PX_, PY_, LP + 6.0, 0.18, 1.2)

# ------------------------------------------------------------------ the Hall of the Heavenly Kings
TCY = -3.0
TXS = cum(AX - 9.3, [3.2, 3.8, 4.6, 3.8, 3.2])
TY0, TYW, TY1 = TCY - 4.8, TCY - 3.2, TCY + 4.8
TP = rect(AX - 12.2, -10.6, AX + 12.2, MID1)
terrace(TP, L1 - 0.4, LT)
stair_y(AX, 6.0, TP[0][1], L1, LT, sgn=-1)
for sx in (-1, 1):
    xa, xb = sorted((AX + sx * 3.6, AX + sx * 11.95))
    balustrade(xa, TP[0][1] + 0.25, xb, TP[0][1] + 0.25, LT, 1.7)
    xe = AX + sx * 11.95
    balustrade(xe, TP[0][1] + 0.25, xe, MID1 - 0.4, LT, 1.75)
TH = 5.4
columns([(x, y) for x in TXS for y in (TY0, TY1)] + [(x, TYW) for x in TXS] + [(x, y) for x in (TXS[0], TXS[-1]) for y in (TCY + 1.4,)], LT, LT + TH, 0.33)
for i in range(5):
    xc, bw = (TXS[i] + TXS[i + 1]) / 2, TXS[i + 1] - TXS[i] - 0.5
    if i in (1, 2, 3):
        lattice(xc, TYW, 0.0, -1.0, bw, LT + 0.02, LT + TH - 1.15, leaves=4)
    else:
        sill_window(xc, TYW, 0.0, -1.0, bw, LT, LT + 1.1, LT + TH - 1.15, leaves=4)
for x in TXS:                                            # the porch's tie beams from the front columns to the wall
    K.box('beamG', x - 0.16, TY0, x + 0.16, TYW, LT + TH - 1.05, LT + TH - 0.82)
xa, xb = TXS[0], TXS[-1]
pierced_wall(xa, TY1, xa, TYW, 0.8, LT, LT + TH - 0.8, [(TY1 - (TCY + 1.4 + TYW) / 2, 2.6, LT + 1.4, LT + TH - 1.0), (TY1 - (TCY + 1.4 + TY1) / 2, 1.8, LT + 1.4, LT + TH - 1.0)], leaves=2)
pierced_wall(xb, TYW, xb, TY1, 0.8, LT, LT + TH - 0.8, [((TCY + 1.4 + TYW) / 2 - TYW, 2.6, LT + 1.4, LT + TH - 1.0), ((TCY + 1.4 + TY1) / 2 - TYW, 1.8, LT + 1.4, LT + TH - 1.0)], leaves=2)
solid_wall(xa, TY1 - 0.4, xb, TY1 + 0.4, LT, LT + TH - 0.8, lift=0.02)
beams(rect(TXS[0], TY0, TXS[-1], TY1), LT + TH)
braces(TXS, TY0, -1.0, LT + TH - 0.82)
zt = bracket_ring(TXS[0], TY0, TXS[-1], TY1, LT + TH, 1.0)
hall_roof('tianwangRoof', AX, TCY, zt + 0.42, 18.6 + 4.4, 9.6 + 4.4, 9.0, 5.4, 1.5, ridge_h=1.35, beast_n=5)

# ------------------------------------------------------------------ the drum tower (west) and the bell tower (east)
for k, sx in enumerate((-1, 1)):
    cx, cy = AX + sx * 13.0, 11.5
    PT = L2 + 4.2
    x0, x1, y0, y1 = cx - 4.0, cx + 4.0, cy - 4.0, cy + 4.0
    AW, AS = 1.3, L2 + 2.2                               # the passage's half width and its arch's springing
    K.box('pbrick', x0, y0, cx - AW, y1, L2 - 0.3, PT - 0.6)
    K.box('pbrick', cx + AW, y0, x1, y1, L2 - 0.3, PT - 0.6)
    arc = [(cx + AW * math.cos(math.pi * i / 12), AS + AW * math.sin(math.pi * i / 12)) for i in range(13)]
    K.prism_y('pbrick', y0, y1, arc + [(cx - AW - 0.02, PT - 0.6), (cx + AW + 0.02, PT - 0.6)])
    for xa, xb in ((x0, cx - AW), (cx + AW, x1)):
        K.band('stone', rect(xa, y0, xb, y1), L2 - 0.3, L2 + 0.55, 0.14)
    for yy, ny in ((y0, -1.0), (y1, 1.0)):
        hi = AS + AW - (L2 - 0.3)
        K.relief('stone', cx, yy, 0.0, ny, -0.05, 0.16, [(u * (-ny), L2 - 0.3 + v) for u, v in Kit.arch_band(2 * AW + 0.9, hi + 0.45, 2 * AW, hi, 'round')])
    K.band('stone', rect(x0, y0, x1, y1), PT - 0.62, PT - 0.3, 0.16)
    K.box('stone', x0 - 0.28, y0 - 0.28, x1 + 0.28, y1 + 0.28, PT - 0.32, PT)
    for (ax_, ay_), (bx_, by_) in zip(rect(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05), rect(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05)[1:] + [(x0 + 0.05, y0 + 0.05)]):
        balustrade(ax_, ay_, bx_, by_, PT, 1.35)
    # the pavilion's lower storey: lattice doors in the middle bays, windows in the side bays, the skirt roof
    PV, CH = 3.0, 3.3
    columns([(cx + a, cy + b) for a in (-PV, -1.0, 1.0, PV) for b in (-PV, PV)] + [(cx + a, cy + b) for a in (-PV, PV) for b in (-1.0, 1.0)], PT, PT + CH, 0.24)
    WL = 2.45
    K.box('plaster', cx - WL + 0.75, cy - WL + 0.75, cx + WL - 0.75, cy + WL - 0.75, PT - 0.1, PT + CH)
    for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
        fx, fy = cx + nx * WL, cy + ny * WL
        tx, ty = -ny, nx
        lattice(fx, fy, nx, ny, 1.7, PT + 0.02, PT + CH - 0.75, leaves=2)
        for u in (-1.75, 1.75):
            sill_window(fx + tx * u, fy + ty * u, nx, ny, 1.3, PT, PT + 0.9, PT + CH - 0.75, leaves=2)
        for u in (-2.45, -0.95, 0.95, 2.45):
            K.relief('lat', fx + tx * u, fy + ty * u, nx, ny, -0.55, 0.04, quad(-0.16, PT, 0.16, PT + CH - 0.45))
    beams(rect(cx - PV, cy - PV, cx + PV, cy + PV), PT + CH)
    zt = bracket_ring(cx - PV, cy - PV, cx + PV, cy + PV, PT + CH, 0.6, step=1.0)
    zs = zt + 0.4
    K.east_roof(f'towerSkirt{k}', ROLES['tile'], cx, cy, zs, 2 * PV + 3.4, 2 * PV + 3.4, 0.0, 2.4, 0.8, ridge_h=0.8, roll_step=0.8, roll_r=0.17)
    # the open upper storey: its floor, balustrade, columns, the drum or the bell, the hip-and-gable roof
    ZU = zs + 1.35
    K.box('plaster', cx - 2.25, cy - 2.25, cx + 2.25, cy + 2.25, zs + 0.3, ZU - 0.2)
    K.box('beamG', cx - 2.45, cy - 2.45, cx + 2.45, cy + 2.45, ZU - 0.2, ZU)
    UH = 2.7
    upts = [(cx + a, cy + b) for a in (-2.1, 0.0, 2.1) for b in (-2.1, 2.1)] + [(cx + a, cy) for a in (-2.1, 2.1)]
    for x, y in upts:
        cyl('col', x, y, ZU - 0.02, ZU + UH, 0.19, 0.17, segs=12)
    sq = rect(cx - 2.1, cy - 2.1, cx + 2.1, cy + 2.1)
    for (ax_, ay_), (bx_, by_) in zip(sq, sq[1:] + sq[:1]):
        balustrade(ax_, ay_, bx_, by_, ZU, 1.05)
    K.box('beamB', cx - 2.3, cy - 0.12, cx + 2.3, cy + 0.12, ZU + UH - 0.55, ZU + UH - 0.3)
    if sx > 0:                                           # the bell hung from its beam
        lathe('slBell', ROLES['bronze'], [(0.0, 0.0), (0.82 * S, 0.0), (0.86 * S, 0.12 * S), (0.7 * S, 0.5 * S), (0.6 * S, 1.2 * S), (0.55 * S, 1.45 * S),
                                          (0.3 * S, 1.6 * S), (0.0, 1.62 * S)], PL.p(cx, cy, ZU + 0.4), segs=24, smooth=True)
        K.box('bronze', cx - 0.08, cy - 0.08, cx + 0.08, cy + 0.08, ZU + 1.95, ZU + UH - 0.4)
    else:                                                # the drum on its stand
        for s_ in (-1, 1):
            K.box('lat', cx - 0.8, cy + s_ * 0.55 - 0.08, cx + 0.8, cy + s_ * 0.55 + 0.08, ZU - 0.02, ZU + 0.5)
        rot = Matrix.Rotation(math.pi / 2, 4, 'Y')
        cylinder('slDrum', ROLES['door'], 0.78 * S, 1.0 * S, (0, 0, 0), segs=28, r2=0.78 * S, matrix=Matrix.Translation(PL.p(cx - 0.5, cy, ZU + 1.25)) @ rot)
        for s_ in (-1, 1):
            cylinder(f'slDrumHide{s_}', ROLES['hide'], 0.7 * S, 0.04 * S, (0, 0, 0), segs=28, matrix=Matrix.Translation(PL.p(cx + s_ * 0.52 - 0.02, cy, ZU + 1.25)) @ rot)
    beams(rect(cx - 2.1, cy - 2.1, cx + 2.1, cy + 2.1), ZU + UH)
    zt = bracket_ring(cx - 2.1, cy - 2.1, cx + 2.1, cy + 2.1, ZU + UH, 0.5, step=0.9)
    hall_roof(f'towerRoof{k}', cx, cy, zt + 0.4, 4.2 + 3.4, 4.2 + 3.4, 2.4, 3.3, 1.0, ridge_h=0.95, beast_n=3, beast_r=0.17, roll_step=0.75)

# the bronze censer on the axis: its stone stand, three legs, the bowl, the two-tier lid
CX, CY = AX, 7.0
K.box('stone', CX - 1.6, CY - 1.6, CX + 1.6, CY + 1.6, L2 - 0.1, L2 + 0.4)
K.box('stone', CX - 1.25, CY - 1.25, CX + 1.25, CY + 1.25, L2 + 0.38, L2 + 0.66)
for j in range(3):
    a = 2 * math.pi * j / 3 + math.pi / 2
    cyl('bronze', CX + 0.7 * math.cos(a), CY + 0.7 * math.sin(a), L2 + 0.64, L2 + 1.5, 0.17, 0.13, segs=8)
lathe('slCenser', ROLES['bronze'], [(0.35 * S, 0.0), (0.95 * S, 0.12 * S), (1.2 * S, 0.5 * S), (1.22 * S, 0.95 * S), (1.05 * S, 1.2 * S), (1.25 * S, 1.28 * S),
                                    (1.25 * S, 1.42 * S), (0.9 * S, 1.42 * S)], PL.p(CX, CY, L2 + 1.4), segs=24, smooth=True)
for s_ in (-1, 1):
    K.box('bronze', CX + s_ * 1.15 - 0.07, CY - 0.3, CX + s_ * 1.15 + 0.07, CY + 0.3, L2 + 2.75, L2 + 3.35)
cyl('bronze', CX, CY, L2 + 2.8, L2 + 3.3, 0.7)
K.east_roof('slCenserLid', ROLES['bronze'], CX, CY, L2 + 3.5, 2.0, 2.0, 0.0, 0.7, 0.3, rolls=False, ridge_h=0.22)
cyl('bronze', CX, CY, L2 + 4.05, L2 + 4.5, 0.38)
K.east_roof('slCenserLid2', ROLES['bronze'], CX, CY, L2 + 4.75, 1.3, 1.3, 0.0, 0.5, 0.22, rolls=False, ridge_h=0.16)
K.blob('bronze', CX, CY, L2 + 5.4, 0.18, 1.2)

# ------------------------------------------------------------------ the Mahavira Hall: double roof, porch, clerestory
MCY = 28.0
MXS = cum(AX - 12.1, [2.2, 3.6, 4.0, 4.6, 4.0, 3.6, 2.2])
MY0, MYW, MY1 = MCY - 5.6, MCY - 4.4, MCY + 5.6
MP = rect(AX - 14.3, 16.0, AX + 14.3, 35.6)
terrace(MP, L2 - 0.35, LM)
stair_y(AX, 7.0, MP[0][1], L2, LM, sgn=-1)
for sx in (-1, 1):
    xa, xb = sorted((AX + sx * 4.1, AX + sx * 14.05))
    balustrade(xa, MP[0][1] + 0.25, xb, MP[0][1] + 0.25, LM, 1.75)
    xe = AX + sx * 14.05
    balustrade(xe, MP[0][1] + 0.25, xe, MP[2][1] - 0.25, LM, 1.8)
balustrade(AX - 14.05, MP[2][1] - 0.25, AX + 14.05, MP[2][1] - 0.25, LM, 1.8)
MH = 5.6
outer = [(x, y) for x in MXS for y in (MY0, MY1)] + [(x, y) for x in (MXS[0], MXS[-1]) for y in (MCY - 3.4, MCY, MCY + 3.4)]
columns(outer, LM, LM + MH, 0.36)
columns([(x, MYW) for x in MXS[1:-1]], LM, LM + MH, 0.33)
for i in range(7):
    xc, bw = (MXS[i] + MXS[i + 1]) / 2, MXS[i + 1] - MXS[i] - 0.45
    if i in (2, 3, 4):
        lattice(xc, MYW, 0.0, -1.0, bw, LM + 0.02, LM + MH - 1.15, leaves=4)
    elif i in (1, 5):
        sill_window(xc, MYW, 0.0, -1.0, bw, LM, LM + 1.1, LM + MH - 1.15, leaves=4)
    else:
        solid_wall(MXS[i] - (0.43 if i == 0 else -0.05), MYW - 0.4, MXS[i + 1] + (0.43 if i == 6 else -0.05), MYW + 0.4, LM, LM + MH - 0.8, lift=0.02)
for x in MXS:
    K.box('beamG', x - 0.16, MY0, x + 0.16, MYW, LM + MH - 1.05, LM + MH - 0.82)
xa, xb = MXS[0], MXS[-1]
WIN_Y = (MCY - 1.7, MCY + 1.7)                           # lattice windows in the side walls' middle bays
pierced_wall(xa, MY1 + 0.4, xa, MYW, 0.8, LM, LM + MH - 0.8, [(MY1 + 0.4 - y, 2.4, LM + 1.5, LM + MH - 1.0) for y in WIN_Y], leaves=2)
pierced_wall(xb, MYW, xb, MY1 + 0.4, 0.8, LM, LM + MH - 0.8, [(y - MYW, 2.4, LM + 1.5, LM + MH - 1.0) for y in WIN_Y], leaves=2)
solid_wall(xa + 0.4, MY1 - 0.4, xb - 0.4, MY1 + 0.4, LM, LM + MH - 0.8, lift=0.02)
beams(rect(MXS[0], MY0, MXS[-1], MY1), LM + MH)
braces(MXS, MY0, -1.0, LM + MH - 0.82)
zt = bracket_ring(MXS[0], MY0, MXS[-1], MY1, LM + MH, 1.0)
ZL = zt + 0.42
K.east_roof('mahaviraSkirt', ROLES['tile'], AX, MCY, ZL, 24.2 + 4.4, 11.2 + 4.4, 13.0, 3.0, 1.3, ridge_h=1.0, roll_step=1.0, roll_r=0.2)
beasts(AX, MCY, ZL, 24.2 + 4.4, 11.2 + 4.4, 13.0, 3.0, 1.3, None, 1.0, 3, 0.22)
# the upper storey: its red walls standing out of the skirt roof, engaged columns, the clerestory of lattice windows
UX0, UX1, UY0, UY1 = MXS[1], MXS[-2], MCY - 3.4, MCY + 3.4
ZU0, ZU1 = ZL + 0.2, ZL + 4.1
WZ0, WZ1 = ZL + 1.75, ZL + 3.35
uxs = MXS[1:-1]
pierced_wall(UX0 - 0.38, UY0, UX1 + 0.38, UY0, 0.7, ZU0, ZU1, [((uxs[i] + uxs[i + 1]) / 2 - UX0 + 0.38, uxs[i + 1] - uxs[i] - 0.9, WZ0, WZ1)
                                                     for i in range(len(uxs) - 1)], dado=False)
pierced_wall(UX1 + 0.38, UY1, UX0 - 0.38, UY1, 0.7, ZU0, ZU1, [], dado=False)
pierced_wall(UX0, UY1, UX0, UY0, 0.7, ZU0, ZU1, [], dado=False)
pierced_wall(UX1, UY0, UX1, UY1, 0.7, ZU0, ZU1, [], dado=False)
for x in uxs:
    for y in (UY0, UY1):
        cyl('col', x, y, ZU0, ZU1, 0.33, 0.31, segs=14)
for y in (MCY,):
    for x in (UX0, UX1):
        cyl('col', x, y, ZU0, ZU1, 0.33, 0.31, segs=14)
beams(rect(UX0, UY0, UX1, UY1), ZU1)
braces(uxs, UY0, -1.0, ZU1 - 0.82)
zt = bracket_ring(UX0, UY0, UX1, UY1, ZU1, 0.95)
hall_roof('mahaviraRoof', AX, MCY, zt + 0.42, (UX1 - UX0) + 5.2, (UY1 - UY0) + 5.2, 12.0, 5.8, 1.7, ridge_h=1.55, beast_n=6, beast_r=0.26)

# ------------------------------------------------------------------ steles in the first court
for k, (x, y) in enumerate(((AX - 15.5, -21.0), (AX - 15.5, -15.5), (AX + 15.5, -21.0), (AX + 15.5, -15.5), (AX - 15.5, -10.0))):
    nx = 1.0 if x < AX else -1.0
    K.box('stone', x - 0.75, y - 1.05, x + 0.75, y + 1.05, L1 - 0.1, L1 + 0.32)
    K.box('stone', x - 0.6, y - 0.9, x + 0.6, y + 0.9, L1 + 0.3, L1 + 0.75)
    K.box('stone', x - 0.7, y - 1.0, x + 0.7, y + 1.0, L1 + 0.73, L1 + 0.95)
    K.relief('stone', x, y, nx, 0.0, -0.17, 0.17, [(u, L1 + 0.9 + v) for u, v in window_outline(1.3, 3.3, 'round', steps=10)])
    K.relief('rail', x, y, nx, 0.0, -0.21, 0.21, [(u, L1 + 0.9 + v) for u, v in Kit.arch_band(1.42, 3.42, 1.3, 3.3, 'round')][:])


# ------------------------------------------------------------------ the Pagoda Forest
def course(role, cx, cy, n, R, z0, z1, rot):
    K.solid(role, ngon(cx, cy, n, R, rot), z0, z1)


def sumeru(role, cx, cy, n, R, z0, rot, sc=1.0, posts=True):
    """A sumeru plinth: base courses, mouldings stepping in to the waist with its corner posts, stepping out to the top."""
    prof = ((1.36, -0.6, 0.28), (1.27, 0.28, 0.42), (1.17, 0.42, 0.53), (1.05, 0.53, 0.98), (1.16, 0.98, 1.09), (1.26, 1.09, 1.2), (1.33, 1.2, 1.32))
    for f, a, b in prof:
        course(role, cx, cy, n, R * f, z0 + a * sc - 0.01, z0 + b * sc, rot)
    if posts:
        for vx, vy in ngon(cx, cy, n, R * 1.05, rot):
            K.turned_box(role, vx, vy, 0.2, 0.2, z0 + 0.52 * sc, z0 + 0.99 * sc, math.atan2(vy - cy, vx - cx))
    return z0 + 1.32 * sc


def faced_body(role, cx, cy, n, R, z0, z1, rot, ops, t=0.45):
    """A polygonal body whose faces are slabs t thick over a core, so each opening is cut right through a face into a
    real recess: ops {face: (shape, w, h, zb, kind)}, kind 'door' (a wooden door at the back, a stone frame round it)
    or 'win' (a blind window of upright bars)."""
    ca = math.cos(math.pi / n)
    outer = ngon(cx, cy, n, R, rot)
    inner = ngon(cx, cy, n, R - t / ca, rot)
    K.solid(role, ngon(cx, cy, n, R - (t - 0.04) / ca, rot), z0, z1)
    for k in range(n):
        a, b = outer[k], outer[(k + 1) % n]
        ai, bi = inner[k], inner[(k + 1) % n]
        if k not in ops:
            K.solid(role, [a, b, bi, ai], z0, z1)
            continue
        shape, w, h, zb, kind = ops[k]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nx, ny = ty, -tx
        P = lambda u, d: (mx + tx * u - nx * d, my + ty * u - ny * d)
        K.solid(role, [a, P(-w / 2, 0.0), P(-w / 2, t), ai], z0, z1)
        K.solid(role, [P(w / 2, 0.0), b, bi, P(w / 2, t)], z0, z1)
        if zb > z0 + 0.02:
            K.solid(role, [P(-w / 2, 0.0), P(w / 2, 0.0), P(w / 2, t), P(-w / 2, t)], z0, zb)
        head = [(u, zb + v) for u, v in window_outline(w, h, shape, steps=10)[2:]]
        K.relief(role, mx, my, nx, ny, -t, 0.0, head + [(-w / 2, z1), (w / 2, z1)])
        K.relief('lotus', mx, my, nx, ny, -0.04, 0.09, [(u, zb + v) for u, v in Kit.arch_band(w + 0.32, h + 0.16, w, h, shape)])
        if kind == 'door':
            K.relief('pdoor', mx, my, nx, ny, -t - 0.02, -t + 0.12, [(u, zb + v) for u, v in window_outline(w, h, shape, steps=10)])
            K.relief('lotus', mx, my, nx, ny, -0.05, 0.12, quad(-w / 2 - 0.25, zb - 0.14, w / 2 + 0.25, zb + 0.02))
        else:
            K.relief('shade', mx, my, nx, ny, -t - 0.02, -t + 0.06, [(u, zb + v) for u, v in window_outline(w, h, shape)])
            for j in range(1, 5):
                u = -w / 2 + w * j / 5
                K.relief(role, mx + tx * u, my + ty * u, nx, ny, -t, -0.12, quad(-0.045, zb, 0.045, zb + h))
            K.relief('lotus', mx, my, nx, ny, -0.05, 0.12, quad(-w / 2 - 0.2, zb - 0.12, w / 2 + 0.2, zb + 0.02))


def posts(role, cx, cy, n, R, z0, z1, rot):
    """Engaged corner posts and the architrave across each face at the body's head."""
    for vx, vy in ngon(cx, cy, n, R, rot):
        K.turned_box(role, vx, vy, 0.26, 0.26, z0, z1 - 0.02, math.atan2(vy - cy, vx - cx))
    K.band(role, ngon(cx, cy, n, R, rot), z1 - 0.42, z1 - 0.2, 0.07)


def eave(role, cx, cy, n, r, z, rot, k=1.0, dentil=True, outs=(0.08, 0.16, 0.25, 0.35), ins=(0.27, 0.18, 0.09)):
    """One brick eave: courses corbelled out (a saw-tooth course of bricks set on the corner among them), then
    courses stepping back in."""
    h = 0.15 * k
    for i, o in enumerate(outs):
        course(role, cx, cy, n, r + o * k, z + i * h - 0.01, z + (i + 1) * h, rot)
        if dentil and i == 1:
            verts = ngon(cx, cy, n, r + o * k, rot)
            for j in range(n):
                (ax_, ay_), (bx_, by_) = verts[j], verts[(j + 1) % n]
                L = math.hypot(bx_ - ax_, by_ - ay_)
                m = max(2, int(L / 0.32))
                ang = math.atan2(by_ - ay_, bx_ - ax_)
                for q in range(m):
                    tq = (q + 0.5) / m
                    K.turned_box(role, ax_ + (bx_ - ax_) * tq, ay_ + (by_ - ay_) * tq, 0.15 * k, 0.15 * k, z + h + 0.012, z + 2 * h - 0.012, ang + math.pi / 4)
    z += len(outs) * h
    for i, o in enumerate(ins):
        course(role, cx, cy, n, r + o * k, z + i * h * 0.75 - 0.01, z + (i + 1) * h * 0.75, rot)
    return z + len(ins) * h * 0.75


def finial(role, cx, cy, z, r, rings=5):
    """A finial: its drum, a ring of lotus petals, the bowl, the stack of rings, the jewel on top."""
    cyl(role, cx, cy, z - 0.02, z + 0.22, r * 1.05, r * 0.95)
    for j in range(8):
        a = 2 * math.pi * j / 8
        K.blob('lotus', cx + r * 0.85 * math.cos(a), cy + r * 0.85 * math.sin(a), z + 0.34, r * 0.36, 0.75)
    cyl('lotus', cx, cy, z + 0.2, z + 0.5, r * 0.72, r * 0.8)
    cyl(role, cx, cy, z + 0.48, z + 0.75, r * 0.82, r * 0.58)
    zz = z + 0.75
    for j in range(rings):
        rr = r * (0.62 - 0.07 * j)
        cyl(role, cx, cy, zz, zz + 0.11, rr, rr, segs=10)
        cyl(role, cx, cy, zz + 0.1, zz + 0.2, rr * 0.55, rr * 0.55, segs=8)
        zz += 0.2
    K.blob('lotus', cx, cy, zz + 0.18, r * 0.36, 1.35)
    K.blob('lotus', cx, cy, zz + 0.48, r * 0.2, 1.4)
    return zz + 0.6


def front_rot(n, jit):
    return -math.pi / 2 - math.pi / n + jit


def dense_pagoda(cx, cy, z, n, R, storeys, role):
    rot = front_rot(n, rng.uniform(-0.15, 0.15))
    z = sumeru(role, cx, cy, n, R, z, rot, 0.85)
    H1 = rng.uniform(2.3, 2.9)
    ops = {0: ('round', 0.78, 1.5, z + 0.22, 'door')}
    if n >= 6:
        ops[1] = ops[n - 1] = ('rect', 0.66, 0.72, z + 0.8, 'win')
    faced_body(role, cx, cy, n, R, z, z + H1, rot, ops)
    posts(role, cx, cy, n, R, z, z + H1, rot)
    z += H1
    r = R
    for j in range(storeys):
        z = eave(role, cx, cy, n, r, z, rot, k=0.9 + 0.1 * (R / 1.8))
        r *= 0.985 if j < storeys * 0.35 else 0.95
        course(role, cx, cy, n, r, z - 0.01, z + 0.3, rot)
        z += 0.3
    return finial(role, cx, cy, z, max(0.4, r * 0.42), rings=4)


def single_pagoda(cx, cy, z, n, R, role):
    rot = front_rot(n, rng.uniform(-0.15, 0.15))
    z = sumeru(role, cx, cy, n, R, z, rot, 0.9)
    H1 = rng.uniform(2.1, 2.6)
    ops = {0: ('round' if rng.random() < 0.6 else 'rect', 0.8, 1.55, z + 0.2, 'door')}
    if n == 4:
        ops[1] = ops[3] = ('rect', 0.7, 0.75, z + 0.8, 'win')
    elif n >= 6:
        ops[1] = ops[n - 1] = ('rect', 0.66, 0.72, z + 0.8, 'win')
    faced_body(role, cx, cy, n, R, z, z + H1, rot, ops)
    posts(role, cx, cy, n, R, z, z + H1, rot)
    z += H1
    z = eave(role, cx, cy, n, R, z, rot, k=1.15, outs=(0.08, 0.17, 0.27, 0.38, 0.5), ins=(0.4, 0.3, 0.2, 0.1, 0.0))
    z = sumeru(role, cx, cy, n, R * 0.55, z, rot, 0.45, posts=False)
    lathe(f'pagBowl{next(UID)}', ROLES[role], [(0.0, 0.0), (R * 0.62 * S, 0.0), (R * 0.66 * S, 0.25 * S), (R * 0.55 * S, 0.62 * S), (R * 0.3 * S, 0.82 * S),
                                               (0.0, 0.86 * S)], PL.p(cx, cy, z - 0.02), segs=20, smooth=True)
    return finial(role, cx, cy, z + 0.78, max(0.32, R * 0.28), rings=rng.randint(4, 6))


def bell_stupa(cx, cy, z, R, role):
    rot = front_rot(4, rng.uniform(-0.12, 0.12))
    z = sumeru(role, cx, cy, 4, R * 1.05, z, rot, 0.85)
    z = sumeru(role, cx, cy, 4, R * 0.86, z - 0.05, rot, 0.5, posts=False)
    for j in range(12):                                  # the lotus seat
        a = 2 * math.pi * j / 12
        K.blob('lotus', cx + R * 0.88 * math.cos(a), cy + R * 0.88 * math.sin(a), z + 0.14, R * 0.2, 0.7)
    cyl('lotus', cx, cy, z - 0.02, z + 0.3, R * 0.95, R * 0.98, segs=20)
    z += 0.28
    bh = R * 1.75
    lathe(f'pagBell{next(UID)}', ROLES[role], [(0.0, 0.0), (R * 0.95 * S, 0.0), (R * 1.04 * S, 0.3 * R * S), (R * 1.08 * S, 0.7 * R * S), (R * 1.02 * S, 1.1 * R * S),
                                               (R * 0.84 * S, 1.42 * R * S), (R * 0.55 * S, 1.66 * R * S), (0.0, 1.75 * R * S)], PL.p(cx, cy, z), segs=32, smooth=True)
    # the niche (the "eye-light door") in a block on the bell's front, cut deep into it
    na = rot + math.pi / 4
    nx, ny = math.cos(na), math.sin(na)
    w, h, zb = 0.62, 0.95, z + 0.35 * R
    bx, by = cx + nx * (R * 1.08 + 0.3), cy + ny * (R * 1.08 + 0.3)
    tx, ty = -ny, nx
    for u0, u1 in ((-0.55, -w / 2), (w / 2, 0.55)):
        K.relief(role, bx, by, nx, ny, -0.6, 0.12, quad(u0, zb - 0.25, u1, zb + h + 0.3))
    K.relief(role, bx, by, nx, ny, -0.6, 0.12, [(u, zb + v) for u, v in window_outline(w, h, 'round', steps=10)[2:]] + [(-w / 2, zb + h + 0.3), (w / 2, zb + h + 0.3)])
    K.relief(role, bx, by, nx, ny, -0.6, 0.12, quad(-w / 2, zb - 0.25, w / 2, zb))
    K.relief('pdoor', bx, by, nx, ny, -0.6, -0.22, [(u, zb + v) for u, v in window_outline(w, h, 'round', steps=10)])
    K.relief('lotus', bx, by, nx, ny, 0.05, 0.2, [(u, zb + v) for u, v in Kit.arch_band(w + 0.28, h + 0.14, w, h, 'round')])
    K.relief(role, bx, by, nx, ny, 0.05, 0.3, quad(-0.65, zb + h + 0.3, 0.65, zb + h + 0.45))
    z += bh
    z = sumeru(role, cx, cy, 4, R * 0.42, z - 0.12, rot, 0.4, posts=False)
    zz = z
    for j in range(rng.randint(7, 10)):                  # the spire of rings
        rr = R * (0.36 - 0.018 * j)
        cyl(role, cx, cy, zz - 0.01, zz + 0.16, rr, rr * 0.97, segs=14)
        cyl(role, cx, cy, zz + 0.15, zz + 0.24, rr * 0.78, rr * 0.78, segs=12)
        zz += 0.24
    cyl('lotus', cx, cy, zz - 0.01, zz + 0.1, R * 0.48, R * 0.5, segs=16)
    for j in range(10):                                  # the canopy's fringe
        a2 = 2 * math.pi * j / 10
        K.blob('lotus', cx + R * 0.46 * math.cos(a2), cy + R * 0.46 * math.sin(a2), zz - 0.06, 0.09, 1.5)
    K.blob(role, cx, cy, zz + 0.32, R * 0.2, 1.2)
    K.blob('lotus', cx, cy, zz + 0.62, R * 0.12, 1.5)
    return zz + 0.8


UID = iter(range(100000))
PAGODAS = []
for j in range(15):
    yy = -42.5 + 6.0 * j
    for i in range(6):
        x = -16.5 - 6.1 * i + (3.0 if j % 2 else 0.0) + rng.uniform(-1.2, 1.2)
        y = yy + rng.uniform(-1.1, 1.1)
        if x > (-10.0 if y < FRONT - 3.0 else -15.5) or math.hypot(x, y) > 44.0 or hill(x, y) > 0.5:
            continue
        PAGODAS.append((x, y))
TREES_PF = []
rng.shuffle(PAGODAS)
for k in range(5):
    TREES_PF.append(PAGODAS.pop())
PAGODAS.sort(key=lambda p: -p[1])
for k, (x, y) in enumerate(PAGODAS):
    role = f'pg{rng.randrange(6)}'
    near = smooth((-x - 15.0) / 14.0)                    # the tall ones away from the temple's wall
    kind = rng.random()
    z = min(hg(x + dx, y + dy) for dx, dy in ((0, 0), (2.2, 0), (-2.2, 0), (0, 2.2), (0, -2.2))) - 0.05
    if kind < 0.45:
        n = rng.choice((6, 6, 6, 4, 8))
        R = rng.uniform(1.35, 1.9) * (1.0 if n != 8 else 0.95)
        dense_pagoda(x, y, z, n, R, rng.randint(3, 4) + round(3 * near * rng.random()), role)
        rr = R * 1.36
    elif kind < 0.75:
        n = rng.choice((6, 4, 4, 6, 8))
        R = rng.uniform(1.25, 1.7)
        single_pagoda(x, y, z, n, R, role)
        rr = R * 1.36
    else:
        R = rng.uniform(1.05, 1.4)
        bell_stupa(x, y, z, R, role)
        rr = R * 1.05 * 1.36 * 1.41
    land.occupy(*PL.xy(x, y), rr * S)


# ------------------------------------------------------------------ trees: old cypresses and pines, their crowns grouped on real trunks
FOL[4] = mt('slFol4', '#7d9c48', 0.85, '#6f8d3f', 0.7, 0.35, 0.12)          # the ginkgo's lighter green
TREE_BLOBS = {k: [] for k in FOL}


def limb(pts, r0, r1):
    """A trunk or bough: a tapering chain of round segments through (x, y, z) points, a knuckle at each joint."""
    n = len(pts) - 1
    for i in range(n):
        a, b = PL.p(*pts[i]), PL.p(*pts[i + 1])
        ra, rb = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        dv = b - a
        if dv.length < 1e-7:
            continue
        rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(K.bm('bark'), cap_ends=True, cap_tris=False, segments=8, radius1=ra * S, radius2=rb * S, depth=dv.length,
                              matrix=Matrix.Translation((a + b) / 2) @ rot)
        if i:
            K.blob('bark', *pts[i], ra * 1.02, 1.0)


def crown(tone, x, y, z, r, squat, n, spread, rr):
    TREE_BLOBS[tone].append((PL.p(x, y, z), r * S, squat))
    for j in range(n):
        a = rr.uniform(0.0, 2 * math.pi)
        o = rr.uniform(0.45, 0.85) * spread
        TREE_BLOBS[tone].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), z + rr.uniform(-0.25, 0.2) * r), r * S * rr.uniform(0.55, 0.78), squat * rr.uniform(0.9, 1.1)))


def pine(x, y, z, h, seed, tone=0):
    """A Chinese pine: a leaning trunk, boughs out to flat pads of foliage in tiers, the widest pad on top."""
    rr = random.Random(seed)
    a = rr.uniform(0.0, 2 * math.pi)
    lean = rr.uniform(0.4, 1.4)
    tx, ty = x + lean * math.cos(a), y + lean * math.sin(a)
    mid = (x + lean * 0.35 * math.cos(a) + rr.uniform(-0.3, 0.3), y + lean * 0.35 * math.sin(a) + rr.uniform(-0.3, 0.3), z + h * 0.38)
    top = (tx, ty, z + h * 0.8)
    limb([(x, y, z - 0.4), mid, top], 0.034 * h, 0.014 * h)
    pads = rr.randint(3, 4)
    for k in range(pads):
        f = 0.4 + 0.36 * k / pads
        b = rr.uniform(0.0, 2 * math.pi)
        reach = h * rr.uniform(0.17, 0.24) * (1.1 - f)
        sx_, sy_, sz_ = (mid[0] + (tx - mid[0]) * (f - 0.38) / 0.42, mid[1] + (ty - mid[1]) * (f - 0.38) / 0.42, z + h * f)
        px, py, pz = sx_ + reach * math.cos(b), sy_ + reach * math.sin(b), sz_ + h * 0.06
        limb([(sx_, sy_, sz_), (px, py, pz)], 0.013 * h, 0.007 * h)
        pr = h * rr.uniform(0.085, 0.11)
        crown(tone, px, py, pz + pr * 0.25, pr, 0.48, 4, pr * 1.3, rr)
    pr = h * 0.13
    crown(tone, tx, ty, z + h * 0.86, pr, 0.5, 6, pr * 1.5, rr)


def old_cypress(x, y, z, h, seed, tone=2):
    """An old cypress: a thick gnarled trunk splitting into leaders, each carrying a tall lumpy column of foliage."""
    rr = random.Random(seed)
    base = (x, y, z - 0.4)
    knee = (x + rr.uniform(-0.4, 0.4), y + rr.uniform(-0.4, 0.4), z + h * 0.24)
    limb([base, (x + rr.uniform(-0.2, 0.2), y + rr.uniform(-0.2, 0.2), z + h * 0.12), knee], 0.05 * h, 0.036 * h)
    leaders = rr.randint(2, 3)
    for k in range(leaders):
        a = 2 * math.pi * k / leaders + rr.uniform(-0.4, 0.4)
        o = h * rr.uniform(0.08, 0.13)
        lx, ly = knee[0] + o * math.cos(a), knee[1] + o * math.sin(a)
        ztop = z + h * rr.uniform(0.82, 1.0)
        limb([knee, (lx, ly, z + h * 0.45)], 0.03 * h, 0.018 * h)
        nb = 4
        for j in range(nb):
            f = j / (nb - 1)
            zc = z + h * 0.42 + (ztop - z - h * 0.42) * f
            r = h * (0.12 - 0.045 * f) * rr.uniform(0.9, 1.1)
            crown(tone, lx + rr.uniform(-0.3, 0.3), ly + rr.uniform(-0.3, 0.3), zc, r, 1.25, 2, r * 0.9, rr)


# in the courts: cypresses beside the walls, clear of the halls' fronts as seen
for k, (x, y, h) in enumerate(((AX + 16.0, -22.0, 11.0), (AX + 16.5, -13.5, 12.5), (AX - 17.0, -24.0, 9.5), (AX + 17.0, 18.0, 11.5),
                               (AX + 13.0, 36.0, 12.0), (AX - 13.0, 36.0, 11.0))):
    old_cypress(x, y, court_level(y), h, 70 + k, tone=2 + k % 2)


def ginkgo(x, y, z, h, seed, tone=4):
    """An old ginkgo: a straight thick trunk, boughs angled up all round, a broad uneven crown of grouped blobs."""
    rr = random.Random(seed)
    top = (x + rr.uniform(-0.3, 0.3), y + rr.uniform(-0.3, 0.3), z + h * 0.66)
    limb([(x, y, z - 0.4), (x, y, z + h * 0.3), top], 0.045 * h, 0.026 * h)
    for k in range(5):
        a = 2 * math.pi * k / 5 + rr.uniform(-0.3, 0.3)
        sz = z + h * (0.36 + 0.05 * k)
        reach = h * rr.uniform(0.17, 0.23)
        px, py, pz = x + reach * math.cos(a), y + reach * math.sin(a), sz + h * 0.2
        limb([(x, y, sz), (px, py, pz)], 0.017 * h, 0.009 * h)
        pr = h * rr.uniform(0.11, 0.13)
        crown(tone, px, py, pz + pr * 0.3, pr, 0.85, 4, pr * 1.2, rr)
    pr = h * 0.15
    crown(tone, top[0], top[1], z + h * 0.84, pr, 0.9, 6, pr * 1.3, rr)


def tree_bed(x, y, z, hw):
    """A raised stone bed round an old tree on the plaza: kerbs with a coping, the soil inside."""
    for s_ in (-1, 1):
        K.box('stone', x - hw, y + s_ * hw - 0.15, x + hw, y + s_ * hw + 0.15, z - 0.2, z + 0.55)
        K.box('stone', x + s_ * hw - 0.15, y - hw + 0.15, x + s_ * hw + 0.15, y + hw - 0.15, z - 0.2, z + 0.55)
        K.box('rail', x - hw - 0.06, y + s_ * hw - 0.21, x + hw + 0.06, y + s_ * hw + 0.21, z + 0.55, z + 0.68)
        K.box('rail', x + s_ * hw - 0.21, y - hw + 0.21, x + s_ * hw + 0.21, y + hw - 0.21, z + 0.55, z + 0.68)
    K.box('soil', x - hw + 0.15, y - hw + 0.15, x + hw - 0.15, y + hw - 0.15, z - 0.1, z + 0.42)


# on the plaza: an old ginkgo east of the right archway and an old cypress west of the left one, each in its stone bed
tree_bed(AX + 16.6, -30.4, LP, 1.5)
ginkgo(AX + 16.6, -30.4, LP + 0.42, 11.5, 151)
tree_bed(AX - 15.5, -29.6, LP, 1.4)
old_cypress(AX - 15.5, -29.6, LP + 0.42, 10.0, 152, tone=3)
# among the pagodas: old pines and cypresses
for k, (x, y) in enumerate(TREES_PF):
    if k % 2:
        pine(x, y, hg(x, y), rng.uniform(10.0, 13.0), 90 + k, tone=k % 2)
    else:
        old_cypress(x, y, hg(x, y), rng.uniform(9.0, 12.0), 90 + k, tone=2)
# on the slopes: pines standing out of the wood
HILL_PINES = []
for t in range(400):
    if len(HILL_PINES) >= 16:
        break
    a = rng.uniform(-45.0, 125.0)
    r = rng.uniform(33.0, 44.0)
    x, y = r * math.sin(math.radians(a)), r * math.cos(math.radians(a))
    if hill(x, y) < 2.0 or d_compound(x, y) < 4.0 or any(math.hypot(x - px, y - py) < 5.5 for px, py in HILL_PINES):
        continue
    HILL_PINES.append((x, y))
    hz = min(hg(x + dx, y + dy) for dx, dy in ((0, 0), (0.8, 0), (-0.8, 0), (0, 0.8), (0, -0.8)))
    pine(x, y, hz, rng.uniform(9.0, 13.0), 200 + t, tone=rng.randrange(2))
    land.occupy(*PL.xy(x, y), 3.0 * S)
# on the slopes: clumps of broadleaf wood round the pines, over the steep faces too, a few glades left open
HILL_WOOD = []
for t in range(15000):
    if len(HILL_WOOD) >= 320:
        break
    a = rng.uniform(-45.0, 128.0)
    r = rng.uniform(27.0, 43.5)
    x, y = r * math.sin(math.radians(a)), r * math.cos(math.radians(a))
    rad = rng.uniform(1.5, 3.0)
    if hill(x, y) < 0.8 or d_compound(x, y) < 1.0 + 1.2 * rad or r + 1.7 * rad > 46.8:
        continue
    if any(math.hypot(x - px, y - py) < 0.72 * (rad + pr) for px, py, pr in HILL_WOOD) or any(math.hypot(x - px, y - py) < 0.5 * rad + 0.5 for px, py in HILL_PINES):
        continue
    HILL_WOOD.append((x, y, rad))
    hz = min(hg(x + dx, y + dy) for dx, dy in ((0, 0), (rad, 0), (-rad, 0), (0, rad), (0, -rad)))
    limb([(x, y, hz - 0.3), (x, y, hz + rad * 1.0)], 0.26, 0.16)
    crown(rng.choice((0, 1, 3)), x, y, hz + rad * 1.15, rad, 0.8, 4, rad * 1.1, rng)
    land.occupy(*PL.xy(x, y), rad * S)
for tone, blobs in TREE_BLOBS.items():
    if blobs:
        blob_cloud(f'slCrowns{tone}', FOL[tone], blobs, subdivisions=2)


def avoid(x, y, r):
    xm, ym = x / S, y / S
    return d_compound(xm, ym) < 3.0 + r / S or d_rect(xm, ym, PLAZA) < 1.5 + r / S or (forest_zone(xm, ym) and hill(xm, ym) < 0.8)


def hill_mask(x, y):
    return (hill(x / S, y / S) - 1.0) / 4.0


wood(land, hill_mask, kind='broadleaf', size=0.06, density=1.8, cap=480, seed=57, avoid=avoid, gaps=0.15, edge=0.2,
     colours=('#3f6a2f', '#4b7534', '#365a2b'))
grass_drifts(land, lambda x, y: 0.3 if forest_zone(x / S, y / S) or hill(x / S, y / S) > 0.5 else -1.0, size=0.022, density=0.55, cap=160, seed=37,
             avoid=avoid, colours=('#748a44', '#82944d', '#6a823e'))

# ------------------------------------------------------------------ people: on the plaza and the stair, in the courts, among the pagodas
SC = PL.people_scale(1.5)
SPOTS = [(AX - 9.0, -44.0, LP), (AX - 4.5, -46.5, LP), (AX + 5.5, -42.8, LP), (AX + 8.0, -45.0, LP), (AX + 13.0, -41.0, LP), (AX - 13.0, -38.5, LP),
         (AX + 1.2, -39.6, LP + 0.8), (AX - 2.0, -38.4, LP + 1.6), (AX + 16.5, -34.5, LP), (AX - 16.5, -33.5, LP),
         (AX - 4.0, -20.0, L1), (AX + 4.5, -17.0, L1), (AX - 7.5, -14.0, L1), (AX + 9.0, -21.5, L1), (AX + 1.0, -11.8, L1 + 0.5),
         (AX - 5.0, 6.0, L2), (AX + 4.0, 9.5, L2), (AX - 1.5, 13.5, L2 + 0.4), (AX + 7.0, 4.0, L2),
         (AX - 6.0, 17.8, LM), (AX + 5.5, 18.6, LM), (AX - 3.0, -31.5, LG), (AX + 4.5, -35.6, LG),
         (-12.5, -20.0, hg(-12.5, -20.0)), (-12.2, 4.0, hg(-12.2, 4.0)), (-25.0, -33.4, hg(-25.0, -33.4)), (-31.0, -33.6, hg(-31.0, -33.6))]
K.people(SPOTS, SC, seed=4953)

K.build(ROLES, 'sl')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = Matrix.Rotation(TURN, 4, 'Z') @ ob.matrix_world
for ob in bpy.data.objects:
    if ob.type == 'CURVE':
        ob.data.use_fill_caps = True
render('shaolin')
