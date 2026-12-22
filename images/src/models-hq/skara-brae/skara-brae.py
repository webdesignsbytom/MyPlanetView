# The Heart of Neolithic Orkney in the high-quality look (hq.py, parts.py), laid out in metres:
# Skara Brae, the Stone Age village by the Bay of Skaill, standing for the whole group. Its houses
# sunk into the grassy mound of their midden, open to the sky: rounded square rooms walled in thin
# courses of Orkney flagstone, each with its square hearth in the middle, the stone dresser of two
# shelves facing the door, a box bed of upright slabs on either side and little slab tanks in the
# floor; the winding passage that joins them, roofed in places with its flat lintel slabs, a short
# passage from it to each house's door. Round the mound the visitors' gravel path and the turf;
# behind, the beach, the sea wall and the bay.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P skara-brae.py -- skara-brae-1024.png 1024 skara-brae.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.065, origin=(3.5, 1.5))
S = PL.S
TOP = 2.3                                              # the mound's top, level with the walls
A, B, T = 2.7, 2.5, 1.3                                # a house's inner half length and width, its walls' thickness
P = 3.2                                                # the rooms' roundness (a superellipse's power)
# the houses: centre, the way their door faces (radians: 0 east, pi/2 north)
HOUSES = [(-10.5, -8.0, math.pi / 2), (-0.5, -8.5, math.pi / 2), (9.0, -8.0, math.pi / 2),
          (-11.0, 8.0, -math.pi / 2), (-1.5, 8.5, -math.pi / 2), (8.0, 8.5, -math.pi / 2), (17.5, 0.5, math.pi)]
SX0, SX1 = -18.5, 13.7                                 # the passage's west mouth, its east end at the last house


def spine_y(x):
    """The winding passage's middle line."""
    return 0.7 * math.sin(x / 6.0)


M['skStone'] = cavity(rubble('skStone', '#8d8070', '#6f655a', 0.9, 0.16, S, vary='#a09382'), 0.03, 0.45)
M['skSlab'] = cavity(material('skSlab', '#8a8274', 0.85, vary='#7d7568', vary_scale=20, bump=0.3, bump_scale=200), 0.02, 0.5)
M['skWall'] = cavity(rubble('skWall', '#7c7468', '#605950', 0.8, 0.3, S, vary='#8a8175'), 0.02, 0.5)
M['skGrass'] = material('skGrass', '#6f9a46', 0.9, vary='#7ca852', vary_scale=12, bump=0.3, bump_scale=200)
M['skFloor'] = material('skFloor', '#a39276', 0.9, vary='#988769', vary_scale=30, bump=0.3, bump_scale=260)
M['skPath'] = material('skPath', '#c4baa4', 0.95, vary='#b9af99', vary_scale=60, bump=0.3, bump_scale=320)
M['skSand'] = material('skSand', '#dacb9f', 0.95, vary='#d0c093', vary_scale=30, bump=0.2, bump_scale=300)
M['skDeep'] = material('skDeep', '#2a5f86', 0.3)


# ------------------------------------------------------------------ the ground: the midden mound with the houses and passages sunk in it, the path, the beach, the bay
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def shore(X):
    return 13.5 + 0.02 * (X - 3.5) ** 2


def in_floor(X, Y):
    """Whether (X, Y) is on the village's floor: inside a house (to just within its walls' outer
    face), its door passage or the winding passage."""
    for hx, hy, d in HOUSES:
        if (abs(X - hx) / (A + T - 0.45)) ** P + (abs(Y - hy) / (B + T - 0.45)) ** P <= 1.0:
            return True
        if abs(math.cos(d)) < 0.5:                                         # a door to the north or south, its passage running to the spine
            if abs(X - hx) < 0.9 and min(hy, spine_y(hx)) < Y < max(hy, spine_y(hx)):
                return True
        elif abs(Y - hy) < 0.9 and SX1 - 1.0 < X < hx:
            return True
    return SX0 < X < SX1 and abs(Y - spine_y(X)) < 1.1


def mound(X, Y):
    """The mound's height: level over the village, falling to the turf round it."""
    r = math.sqrt(((X - 3.5) / 22.0) ** 2 + (Y / 14.5) ** 2)
    t = min(1.0, max(0.0, (1.06 - r) / 0.16))
    return TOP * t * t * (3.0 - 2.0 * t)


def height_m(X, Y):
    if Y > shore(X):
        return -0.4 * min(1.0, (Y - shore(X)) / 3.0)
    if mound(X, Y) > 0.0 and in_floor(X, Y):
        return 0.0
    return mound(X, Y)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > shore(X) + 3.0:
        return 4
    if Y > shore(X) - 0.5:
        return 3
    r = math.sqrt(((X - 3.5) / 22.0) ** 2 + (Y / 14.5) ** 2)
    if r < 1.0 and z < 0.3 * S:
        return 1
    if 1.08 < r < 1.2 and Y < 12.0:
        return 2
    return 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['skGrass'], M['skFloor'], M['skPath'], M['skSand'], M['water'], M['skDeep']], pick,
                   rings=320, segs=960, side=lambda z, x, y: 5 if pick(z, 1.0, x, y) == 4 else pick(z, 1.0, x, y))   # the bay's edge in deep water's colour
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def room(cx, cy, a, b, n=36):
    """A house's rounded square outline."""
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        c, s = math.cos(t), math.sin(t)
        pts.append((cx + a * math.copysign(abs(c) ** (2 / P), c), cy + b * math.copysign(abs(s) ** (2 / P), s)))
    return pts


def house(cx, cy, door):
    """A house: its walls of flagstone courses round the room (their tops a little ragged), a gap for
    the door; the hearth, the dresser facing the door, a box bed either side, the floor's tanks."""
    inner, outer = room(cx, cy, A, B), room(cx, cy, A + T, B + T)
    n = len(inner)
    for k in range(n):
        j = (k + 1) % n
        mid = 2 * math.pi * (k + 0.5) / n
        if abs(math.atan2(math.sin(mid - door), math.cos(mid - door))) < 0.18:
            continue
        top = TOP + 0.12 + 0.14 * math.sin(k * 0.45 + cx)                 # its top rising and falling gently round the room
        K.solid('stone', [inner[k], inner[j], outer[j], outer[k]], -0.3, top)
    ux, uy = math.cos(door), math.sin(door)                                # towards the door, and across
    vx, vy = -uy, ux

    def at(u, v):
        return cx + ux * u + vx * v, cy + uy * u + vy * v

    def plate(u0, u1, v0, v1, z0, z1, role='slab'):
        xs = [at(u, v)[0] for u in (u0, u1) for v in (v0, v1)]
        ys = [at(u, v)[1] for u in (u0, u1) for v in (v0, v1)]
        K.box(role, min(xs), min(ys), max(xs), max(ys), z0, z1)

    plate(-0.65, 0.65, -0.65, -0.53, -0.1, 0.3)                            # the hearth's kerb: two long slabs, two short between them
    plate(-0.65, 0.65, 0.53, 0.65, -0.1, 0.3)
    plate(-0.65, -0.53, -0.53, 0.53, -0.1, 0.24)
    plate(0.53, 0.65, -0.53, 0.53, -0.1, 0.24)
    back = -(A if abs(ux) > 0.5 else B) + 0.15                             # the dresser against the back wall
    for v in (-0.95, 0.0, 0.95):
        plate(back, back + 0.5, v - 0.08, v + 0.08, -0.1, 1.45)
    for z in (0.62, 1.45):
        plate(back - 0.05, back + 0.55, -1.1, 1.1, z, z + 0.1)
    side = (B if abs(ux) > 0.5 else A) - 0.15                              # the box beds either side
    for sv in (-1, 1):
        v_wall, v_in = sv * side, sv * (side - 1.05)
        for u in (-0.95, 0.95):
            plate(u - 0.1, u + 0.1, v_in - 0.1, v_in + 0.1, -0.1, 1.15)       # its corner posts
        plate(-0.85, 0.85, v_in - 0.06, v_in + 0.06, -0.1, 0.75)             # its front slab
        for u in (-0.95, 0.95):
            va, vb = sorted((v_wall, v_in + sv * 0.12))                       # its end slabs, from the posts to the wall
            plate(u - 0.06, u + 0.06, va, vb, -0.1, 0.8)
    for u, v in ((-1.4, 1.6), (1.3, -1.55)):                                # the tanks set in the floor
        plate(u - 0.35, u + 0.35, v - 0.3, v - 0.24, -0.1, 0.18)
        plate(u - 0.35, u + 0.35, v + 0.24, v + 0.3, -0.1, 0.18)
        plate(u - 0.35, u - 0.29, v - 0.24, v + 0.24, -0.1, 0.18)
        plate(u + 0.29, u + 0.35, v - 0.24, v + 0.24, -0.1, 0.18)


# ------------------------------------------------------------------ the houses
for hx, hy, d in HOUSES:
    house(hx, hy, d)

# ------------------------------------------------------------------ the door passages and the winding passage, roofed in places with lintel slabs
doors = []
for hx, hy, d in HOUSES:
    if abs(math.cos(d)) < 0.5:                                             # north or south: a passage across to the spine
        y_door = hy + math.sin(d) * (B + 0.3)                               # from within the house's wall
        y_spine = spine_y(hx) - math.sin(d) * 0.8
        ya, yb = sorted((y_door, y_spine))
        for s in (-1, 1):
            xa, xb = sorted((hx + s * 0.6, hx + s * 1.3))
            K.box('stone', xa, ya, xb, yb, -0.3, TOP + 0.1 + 0.05 * s)
        doors.append(hx)
    else:                                                                  # the east house: the passage runs on into it
        for s in (-1, 1):
            ya, yb = sorted((hy + s * 0.8, hy + s * 1.5))
            K.box('stone', SX1, ya, hx - A - 0.2, yb, -0.3, TOP + 0.1)
xs = [SX0 + (SX1 - SX0) * k / 78 for k in range(79)]
for x0, x1 in zip(xs, xs[1:]):
    xm = (x0 + x1) / 2
    if any(abs(xm - dx) < 0.6 for dx in doors):
        continue
    top = TOP + 0.08 + 0.04 * math.sin(xm * 0.5) - 0.3 * max(0.0, -15.5 - x0)           # lower towards its mouth
    for s in (-1, 1):
        K.solid('stone', [(x0, spine_y(x0) + s * 0.8), (x1, spine_y(x1) + s * 0.8), (x1, spine_y(x1) + s * 1.5), (x0, spine_y(x0) + s * 1.5)], -0.3, top)
for x in (-14.0, -12.9, -7.0, -5.9, 3.5, 4.6, 11.5):                      # the lintel slabs still over it
    y = spine_y(x)
    K.turned_box('slab', x, y, 0.9, 3.3, TOP - 0.05, TOP + 0.13, math.atan(0.7 / 6.0 * math.cos(x / 6.0)))

# ------------------------------------------------------------------ the sea wall along the top of the beach
def clipped(poly):
    """A plan outline cut to the base's circle, so the wall runs out to the rim and no further."""
    cut = clip_to_plinth([((x - PL.ox) * S, (y - PL.oy) * S) for x, y in poly], margin=0.008)
    return [(x / S + PL.ox, y / S + PL.oy) for x, y in cut]


wall = [(x, shore(x) - 0.4) for x in range(-30, 37, 2)]
K.solid('wall', clipped(wall + [(x, y - 0.9) for x, y in reversed(wall)]), -0.6, TOP + 0.3)    # standing a little over the mound it shields

# ------------------------------------------------------------------ visitors on the path
spots = []
for k in range(9):
    t = math.pi * (1.1 + 0.8 * k / 8)
    spots.append((3.5 + 22.0 * 1.14 * math.cos(t), 14.5 * 1.14 * math.sin(t)))
K.people(spots, PL.people_scale(), seed=3100)
K.build({'stone': M['skStone'], 'slab': M['skSlab'], 'wall': M['skWall']})

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('skara-brae')
