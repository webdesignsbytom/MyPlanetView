# The Royal Capetian Fortresses: Quéribus, in the Corbières (France), in the high-quality look (hq.py,
# parts.py, scenery.py). The last Cathar stronghold, made a royal fortress on the frontier with Aragon:
# grey limestone walls crowning a sheer pinnacle of rock, three enclosures stepping down its ridge, each
# behind its crenellated wall, to the polygonal keep at the summit with its pillar hall; the gate
# towers, the path climbing the flank in zigzags; the garrigue scrub on the slopes below, visitors.
# Run: blender -b --factory-startup -P royal-capetian-fortresses-queribus.py -- royal-capetian-fortresses-queribus-1024.png 1024 royal-capetian-fortresses-queribus.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1255)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a building's own frame (centre, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = HPlan(0.021)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


def seg_dist(x, y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


PATH = []                                                  # filled once the summit is known (tile units)


class Track:
    """The visitors' path, pale trodden earth and stone, up the flank to the lowest gate."""
    order = 0

    def __init__(self, land):
        self.i_path = land.mat(material('quPath', '#cbbf9f', 0.95, vary='#c0b494', vary_scale=60.0, bump=0.4, bump_scale=500.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if PATH and math.hypot(x, y) < 1.3 + 0.05 * nz(x, y, 9.0, 2.2) and seg_dist(x, y, PATH) < 0.016 + 0.003 * nz(x, y, 30.0):
            return self.i_path
        return None

    def clear(self, x, y, r):
        return not PATH or seg_dist(x, y, PATH) > 0.016 + r

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.003 * nz(x, y, 1.4) + 0.0015 * nz(x, y, 5.0), grass=('#9c9a5e', '#8f9255'), earth='#9c9a5e', cut='#9c9a5e')
crag = mountain(land, (0.0, 0.12), radius=0.9, height=0.62, seed=254, snowline=9.0, ribs=5,
                rock=('#b5aa95', '#ab9f8a'), scree='#b0a590')          # the pinnacle's top: warm grey-tan limestone, a faint mottle, no beds
land.add(Track(land))

# the summit: the highest ground, found on a grid
best = (-1.0, 0.0, 0.0)
for i in range(-40, 41):
    for j in range(-40, 41):
        x, y = 0.0 + i * 0.015, 0.12 + j * 0.015
        z = land.z(x, y)
        if z > best[0]:
            best = (z, x, y)
ZS, SXT, SYT = best
CA = 2.355                                                  # the crest runs across the picture
print('QUERIBUS summit', round(SXT, 3), round(SYT, 3), round(ZS, 3))
SX, SY = SXT / S, SYT / S
cc, cs = math.cos(CA), math.sin(CA)


def along(d, off=0.0):
    """A point d metres along the crest from the summit, off metres to its side (tile metres)."""
    return SX + cc * d - cs * off, SY + cs * d + cc * off


def ground_span(cx, cy, hw, hd, a):
    zs = []
    c, s_ = math.cos(a), math.sin(a)
    for u in (-hw, 0.0, hw):
        for v in (-hd, 0.0, hd):
            X, Y = cx + c * u - s_ * v, cy + s_ * u + c * v
            zs.append(land.z(X * S, Y * S) / S)
    return min(zs), max(zs)


# ------------------------------------------------------------------ the enclosures, stepping down the ridge to the keep
WALLS = []                                                 # (cx, cy, hw, hd) footprints, tile metres, kept clear


def enclosure(d, off, w, dd, h, gate_side=0.0):
    """A walled court on the ridge: its four curtain walls with their merlons, a level floor inside at
    the wall walk, a gate tower at one corner. Walls go down into the rock to meet it on every side."""
    cx, cy = along(d, off)
    zlo, zhi = ground_span(cx, cy, w / 2 + 1.5, dd / 2 + 1.5, CA)
    floor = zhi + 1.0 + 0.25 * h                           # the court's floor, levelled on the rock
    top = floor + 3.0                                      # the curtain's parapet, low over the court
    PL.set(cx, cy, CA, 0.0)
    t = 1.8
    for x0, y0, x1, y1 in ((-w / 2, -dd / 2, w / 2, -dd / 2 + t), (-w / 2, dd / 2 - t, w / 2, dd / 2),
                           (-w / 2, -dd / 2, -w / 2 + t, dd / 2), (w / 2 - t, -dd / 2, w / 2, dd / 2)):
        K.box('wall', x0, y0, x1, y1, zlo - 4.0, top)
    K.box('floor', -w / 2 + t - 0.1, -dd / 2 + t - 0.1, w / 2 - t + 0.1, dd / 2 - t + 0.1, zlo - 4.0, floor)
    K.band('course', [(-w / 2, -dd / 2), (w / 2, -dd / 2), (w / 2, dd / 2), (-w / 2, dd / 2)], top - 0.9, top - 0.2, 0.18)
    K.merlons([(-w / 2, -dd / 2), (w / 2, -dd / 2), (w / 2, dd / 2), (-w / 2, dd / 2)], top, closed=True, w=1.3, h=1.3, step=2.6, depth=1.0, role='wall')
    for k in range(int(w / 7.0)):                          # arrow slits along the face to the camera
        K.opening('dark', -w / 2 + 3.5 + 7.0 * k, -dd / 2, top - 4.6, 0.5, 2.4, 0.0, -1.0, 'rect', 0.2)
        K.opening('dark', -w / 2 + 3.5 + 7.0 * k, -dd / 2, top - 9.5, 0.5, 2.4, 0.0, -1.0, 'rect', 0.2)
    if gate_side:
        gx = gate_side * (w / 2 - 2.5)
        K.box('wall', gx - 3.0, -dd / 2 - 1.2, gx + 3.0, -dd / 2 + 4.0, zlo - 4.0, top + 3.5)
        K.band('course', [(gx - 3.0, -dd / 2 - 1.2), (gx + 3.0, -dd / 2 - 1.2), (gx + 3.0, -dd / 2 + 4.0), (gx - 3.0, -dd / 2 + 4.0)], top + 2.6, top + 3.3, 0.18)
        K.merlons([(gx - 3.0, -dd / 2 - 1.2), (gx + 3.0, -dd / 2 - 1.2), (gx + 3.0, -dd / 2 + 4.0), (gx - 3.0, -dd / 2 + 4.0)], top + 3.5,
                  closed=True, w=1.1, h=1.2, step=2.2, depth=0.9, role='wall')
        zg = land.z(*[v * S for v in along(d + gx * 1.0, off - dd / 2 - 1.2)]) / S
        K.opening('dark', gx, -dd / 2 - 1.2, max(zg, zlo) + 0.2, 2.2, 3.4, 0.0, -1.0, 'pointed', 0.3)
    PL.set()
    WALLS.append((cx, cy, w / 2 + 1.0, dd / 2 + 1.0))
    return top


# the keep at the summit: a polygonal tower of grey ashlar, its top crenellated, a turret on its corner
KX, KY = along(0.0, 0.0)
zlo, zhi = ground_span(KX, KY, 8.0, 7.0, CA)
KTOP = zhi + 19.0
PL.set(KX, KY, CA, 0.0)
KEEP = [(-8.0, -5.0), (-5.0, -7.5), (6.0, -7.5), (8.5, -3.5), (8.5, 5.0), (5.0, 7.5), (-6.0, 7.5), (-8.0, 4.0)]
K.solid('keep', KEEP, zlo - 4.0, KTOP)
K.band('course', KEEP, KTOP - 1.2, KTOP - 0.2, 0.3)                          # a darker course under the merlons
K.merlons(KEEP, KTOP, closed=True, w=1.4, h=1.4, step=2.8, depth=1.1, role='keep')
for z in (KTOP - 14.0, KTOP - 8.0):                                           # arrow slits and windows
    K.opening('dark', -1.0, -7.5, z, 1.5, 3.9, 0.0, -1.0, 'round', 0.25)
    K.opening('dark', -5.0, -7.5, z + 1.0, 0.75, 3.6, 0.0, -1.0, 'rect', 0.25)
    K.opening('dark', 3.0, -7.5, z + 1.0, 0.75, 3.6, 0.0, -1.0, 'rect', 0.25)
K.box('wall', -4.6, -8.6, 2.6, -7.3, zhi + 2.4, zhi + 3.0)                    # the raised doorway, its sill and its arch
K.opening('dark', -1.0, -7.5, zhi + 3.0, 3.0, 5.1, 0.0, -1.0, 'round', 0.3)
K.opening('course', -1.0, -7.5, zhi + 2.8, 4.35, 6.0, 0.0, -1.0, 'round', 0.18)
K.box('keep', 3.5, -9.5, 9.5, -3.5, zlo - 4.0, KTOP + 4.0)                     # the stair turret on its corner
K.merlons([(3.5, -9.5), (9.5, -9.5), (9.5, -3.5), (3.5, -3.5)], KTOP + 4.0, closed=True, w=1.1, h=1.2, step=2.2, depth=0.9, role='keep')
K.band('course', [(3.5, -9.5), (9.5, -9.5), (9.5, -3.5), (3.5, -3.5)], KTOP + 3.0, KTOP + 3.8, 0.2)
for z in (KTOP - 10.0, KTOP - 4.0, KTOP + 0.5):
    K.opening('dark', 6.5, -9.5, z, 0.75, 3.3, 0.0, -1.0, 'rect', 0.2)
PL.set()
WALLS.append((KX, KY, 10.5, 10.5))

# the enclosures down the ridge on the one side, a bastion on the other
T1 = enclosure(-14.0, 0.5, 15.0, 12.0, 7.0)
T2 = enclosure(-26.5, 1.0, 14.0, 12.0, 6.0)
T3 = enclosure(-38.0, 1.5, 13.0, 11.0, 5.0, gate_side=-1.0)
T4 = enclosure(13.5, 0.0, 12.0, 10.0, 6.0)
T5 = enclosure(24.5, 0.5, 10.0, 9.0, 5.0)
print('QUERIBUS tops', round(KTOP, 1), round(T1, 1), round(T2, 1), round(T3, 1), round(T4, 1), round(T5, 1))

# the path: from the front of the tile up the flank in zigzags to the lowest gate
GX, GY = along(-38.0 - 4.0, 1.5 - 5.5 - 4.0)
P0 = (0.3, -1.36)
gx_t, gy_t = GX * S, GY * S
L0 = math.hypot(gx_t - P0[0], gy_t - P0[1])
px, py = -(gy_t - P0[1]) / L0, (gx_t - P0[0]) / L0
PATH.append(P0)
for k in range(1, 5):                                      # zigzags up the flank
    t, side = k / 5.0, (0.13 if k % 2 else -0.13)
    PATH.append((P0[0] + (gx_t - P0[0]) * t + px * side, P0[1] + (gy_t - P0[1]) * t + py * side))
PATH.append((gx_t, gy_t))
print('QUERIBUS path', [(round(a, 2), round(b, 2)) for a, b in PATH])

land.build()


# ------------------------------------------------------------------ the garrigue on the slopes, the drifts of dry grass
def near_walls(x, y, r):
    X, Y = x / S, y / S
    for cx, cy, hw, hd in WALLS:
        u, v = (X - cx) * cc + (Y - cy) * cs, -(X - cx) * cs + (Y - cy) * cc
        if abs(u) < hw + 3.0 + r / S and abs(v) < hd + 3.0 + r / S:
            return True
    return False


wood(land, lambda x, y: 4.0 * (0.24 - land.z(x, y)) + 0.6 * nz(x, y, 2.4, 6.1), kind='broadleaf', size=0.075, density=2.4, cap=320, seed=21, gaps=0.05,
     colours=('#5d6b3a', '#6b7743', '#4f5d33'), avoid=near_walls)       # the garrigue in clumps, down to the rim
grass_drifts(land, None, size=0.026, density=1.0, cap=320, seed=31, colours=('#9a9558', '#8b8a4f', '#a7a163'), avoid=near_walls)
grass_drifts(land, lambda x, y: 5.0 * (math.hypot(x, y) - 1.05), size=0.032, density=1.8, cap=320, seed=33,
             colours=('#a39d5e', '#918f52', '#b0a96a'), avoid=near_walls)        # dry grass along the rim

SC = PL.people_scale(exaggerate=1.5)
spots = []
for k in range(7):
    (ax, ay), (bx, by) = PATH[k % (len(PATH) - 1)], PATH[k % (len(PATH) - 1) + 1]
    t = rng.random()
    X, Y = (ax + (bx - ax) * t) / S, (ay + (by - ay) * t) / S
    spots.append((X, Y, land.z(X * S, Y * S) / S))
for d, top in ((-14.0, T1), (-26.5, T2)):
    X, Y = along(d + rng.uniform(-4.0, 4.0), rng.uniform(-2.0, 2.0))
    spots.append((X, Y, top - 3.0))
K.people(spots, SC, seed=19)

K.build({'wall': cavity(rubble('quWall', '#a69c88', '#8f8675', 0.8, 0.4, S, vary='#9c927f'), 0.02, 0.5),
         'keep': cavity(rubble('quKeep', '#ada38f', '#958c7a', 1.0, 0.5, S, vary='#a39985'), 0.02, 0.5),
         'course': material('quCourse', '#7d7465', 0.9),
         'floor': material('quFloor', '#a9a291', 0.95, vary='#9f9888', vary_scale=40.0, bump=0.4, bump_scale=400.0),
         'dark': material('quDark', '#2a2622', 0.95)})
render('royal-capetian-fortresses-queribus')
