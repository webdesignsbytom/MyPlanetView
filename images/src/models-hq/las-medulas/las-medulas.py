# Las Médulas in the high-quality look (hq.py, parts.py, scenery.py): the Roman gold mine's ruined
# mountain, its peaks of dusty terracotta-ochre clay and gravel left standing when the hillside was
# washed away, rough and gullied, the walls fluted from top to foot by the rain, crests jagged, heath
# on the gentler tops and shelves, a debris fan at each foot; the tall ones joined by knife-edged ridges
# into the amphitheatre at the back, lone pinnacles standing out in front; chestnut woods in groves on
# the floor between them; the village of Las Médulas at the front, stone houses with slate roofs and
# wooden balconies, the red earth track winding past it up to the peaks; visitors on the track.
# The ground is one piece with the base.
# Run: blender -b --factory-startup -P las-medulas.py -- las-medulas-1024.png 1024 las-medulas.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.01
PK = Plan(S)
AZ = math.radians(32.0)
DX, DY = math.sin(AZ), math.cos(AZ)           # away from the camera
LX, LY = math.cos(AZ), -math.sin(AZ)          # to the camera's right


def ld(l, d):
    """Tile units from (to the right, away from the camera)."""
    return (l * LX + d * DX, l * LY + d * DY)


def N(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


# ------------------------------------------------------------------ the peaks and ridges
class Peak:
    """A peak of the mine's clay: an uneven outline stretched along its axis, near-vertical walls fluted
    from top to foot with gullies notched down them, a jagged crest with teeth, a debris fan at its foot."""

    def __init__(self, l, d, r, h, e, turn, seed, sharp=0.0):
        self.cx, self.cy = ld(l, d)
        a = math.atan2(LY, LX) + math.radians(turn)
        self.ca, self.sa = math.cos(a), math.sin(a)
        self.r, self.h, self.e, self.sd, self.sharp = r, h, e, seed * 7.31, sharp
        rng = random.Random(seed)
        self.gullies = [(rng.uniform(-math.pi, math.pi), rng.uniform(0.2, 0.38), rng.uniform(0.12, 0.22)) for _ in range(rng.randint(3, 5))]
        self.reach = r * e * 1.85
        self.f1 = 18.0 * r
        self.fj = 2.4 / r

    def z(self, x, y):
        dx, dy = x - self.cx, y - self.cy
        if abs(dx) > self.reach or abs(dy) > self.reach:
            return 0.0
        u = (dx * self.ca + dy * self.sa) / self.e
        v = -dx * self.sa + dy * self.ca
        rho = math.hypot(u, v) / self.r
        if rho > 1.8:
            return 0.0
        phi = math.atan2(v, u)
        c, s, sd = math.cos(phi), math.sin(phi), self.sd
        k = 1.0 + 0.17 * N(c * 1.1 + sd, s * 1.1, sd) + 0.08 * N(c * 2.6, s * 2.6 + sd, sd + 1.0)
        k -= 0.1 * (1.0 - abs(N(c * self.f1, s * self.f1, sd + 2.0 + 0.7 * rho))) ** 4          # flutes down the walls
        k -= 0.05 * (1.0 - abs(N(c * 2.0 * self.f1, s * 2.0 * self.f1, sd + 3.0 + 1.2 * rho))) ** 4
        for pg, w, dep in self.gullies:
            dp = abs((phi - pg + math.pi) % (2 * math.pi) - math.pi)
            if dp < w:
                k -= dep * (1.0 - dp / w) * sst(0.15, 0.7, rho)
        t = rho / max(0.35, k)
        core = 0.0
        if t < 1.0:
            teeth = (1.0 - abs(N(x * self.fj, y * self.fj, sd + 4.0))) ** 2
            core = (1.0 - t ** 2.6) ** 0.45 * (0.64 + 0.44 * teeth + 0.06 * u / self.r) + self.sharp * (1.0 - t) ** 3
        fan = 0.14 * (1.0 - sst(0.85, 1.7, rho + 0.12 * N(x * 9.0, y * 9.0, sd + 6.0))) ** 1.5
        z = self.h * max(core, fan)
        return z + 0.01 * self.h * N(x * 45.0, y * 45.0, sd + 5.0) * sst(0.02, 0.1, z / self.h)


class Ridge:
    """A knife-edged ridge joining two peaks, its faces fluted down to their fans."""

    def __init__(self, a, b, h0, h1, w, seed):
        self.x0, self.y0 = a.cx, a.cy
        self.sx, self.sy = b.cx - a.cx, b.cy - a.cy
        self.L = math.hypot(self.sx, self.sy)
        self.h0, self.h1, self.w, self.sd = h0, h1, w, seed * 5.17

    def z(self, x, y):
        px, py = x - self.x0, y - self.y0
        t = (px * self.sx + py * self.sy) / (self.L * self.L)
        if t < -0.05 or t > 1.05:
            return 0.0
        d = (px * self.sy - py * self.sx) / self.L
        if abs(d) > 1.9 * self.w:
            return 0.0
        a, side, sd = t * self.L, (1.0 if d > 0 else -1.0), self.sd
        k = 1.0 + 0.25 * N(a * 7.0, side * 3.1, sd) - 0.12 * (1.0 - abs(N(a * 14.0, side * 5.3, sd + 1.0 + 0.8 * abs(d) / self.w))) ** 4
        q = abs(d) / self.w / max(0.35, k)
        crest = (self.h0 + (self.h1 - self.h0) * min(1.0, max(0.0, t))) * sst(-0.05, 0.1, t) * (1.0 - sst(0.9, 1.05, t))
        core = 0.0
        if q < 1.0:
            teeth = (1.0 - abs(N(x * 16.0, y * 16.0, sd + 4.0))) ** 2
            core = (1.0 - q * q) ** 0.5 * (0.78 + 0.3 * teeth)
        fan = 0.2 * (1.0 - sst(0.85, 1.8, abs(d) / self.w + 0.1 * N(x * 9.0, y * 9.0, sd + 6.0))) ** 1.5
        return crest * max(core, fan)


A = Peak(0.02, 0.5, 0.27, 1.0, 1.5, 0, 1, 0.3)             # the tallest, in the middle of the amphitheatre
B = Peak(-0.52, 0.62, 0.2, 0.78, 1.3, 25, 2, 0.12)
C = Peak(0.7, 0.3, 0.19, 0.74, 1.35, -20, 3, 0.2)
BACK = Peak(0.4, 0.88, 0.14, 0.66, 1.4, 10, 7, 0.1)
F = Peak(-0.9, 0.38, 0.15, 0.58, 1.3, -30, 6)
CR = Peak(0.98, -0.12, 0.12, 0.45, 1.25, 15, 8, 0.1)
D = Peak(-0.3, 0.0, 0.11, 0.5, 1.15, 40, 4, 0.45)          # the lone needle in front
E = Peak(0.45, -0.3, 0.1, 0.36, 1.2, 10, 5)
H = Peak(-0.98, -0.12, 0.12, 0.42, 1.25, -10, 9, 0.05)
PEAKS = [A, B, C, BACK, F, CR, D, E, H]
RIDGES = [Ridge(A, B, 0.52, 0.46, 0.075, 1), Ridge(A, C, 0.5, 0.44, 0.075, 2), Ridge(A, BACK, 0.55, 0.48, 0.07, 3),
          Ridge(B, F, 0.42, 0.36, 0.065, 4)]


def field(x, y):
    return max(max(p.z(x, y) for p in PEAKS), max(r.z(x, y) for r in RIDGES))


# ------------------------------------------------------------------ the track and the village
TRACK = [ld(-0.12, -1.38), ld(-0.28, -1.02), ld(-0.5, -0.82), ld(-0.62, -0.62)]
SPUR = [ld(-0.28, -1.02), ld(-0.05, -0.62), ld(-0.12, -0.3)]
VC = ld(-0.62, -0.74)
HOUSES = [  # (offset right, offset back) in metres from VC, width, depth, eave, roof rise, turn (degrees), balcony
    (0.0, 0.0, 9.0, 7.0, 5.6, 2.6, -8.0, True),
    (-15.0, 6.0, 7.5, 6.0, 4.8, 2.3, 12.0, False),
    (13.5, 9.5, 8.0, 6.5, 5.2, 2.4, -22.0, True),
    (-7.5, -14.0, 6.5, 5.0, 3.8, 2.0, 25.0, False),
]


def house_spot(h):
    ox, oy = ld(h[0] * S, h[1] * S)
    return VC[0] + ox, VC[1] + oy


def seg_d(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - a[0] - t * dx, y - a[1] - t * dy), t


def track_w(x, y):
    """How far inside the track's edge (tile units): its width tapers to nothing before the rim and at the spur's head."""
    best = -1.0
    for line, end_taper in ((TRACK, False), (SPUR, True)):
        n = len(line) - 1
        for i, (a, b) in enumerate(zip(line, line[1:])):
            d, t = seg_d(x, y, a, b)
            w = 0.022 * (1.0 - sst(1.2, 1.38, math.hypot(x, y)))
            if end_taper and i == n - 1:
                w *= 1.0 - sst(0.4, 1.0, t)
            w *= 1.0 + 0.25 * N(x * 12.0, y * 12.0, 8.0)
            best = max(best, w - d)
    return best


def in_village(x, y, m=0.0):
    for h in HOUSES:
        hx, hy = house_spot(h)
        if math.hypot(x - hx, y - hy) < 0.6 * math.hypot(h[2], h[3]) * S * 1.35 + m:
            return True
    return False


class Mine:
    """The peaks and ridges raised from the floor; rock on the walls in upright streaks, heath on the tops and
    shelves, debris on the fans; the track's red earth."""
    order = 0

    def __init__(self, land):
        self.rock = [land.mat(scenery_rock('mdRockA', '#ae7a50', dark='#a26f4b', scale=0.06, bump=0.6)),
                     land.mat(scenery_rock('mdRockB', '#a26b4a', dark='#96644a', scale=0.06, bump=0.6)),
                     land.mat(scenery_rock('mdRockPale', '#c09672', dark='#b48a68', scale=0.05, bump=0.5))]
        self.scrub = land.mat(material('mdHeath', '#5e7238', 0.93, vary='#6b7d40', vary_scale=30.0, bump=0.4, bump_scale=300.0))
        self.scree = land.mat(scenery_rock('mdScree', '#b38b68', dark='#a8825f', scale=0.03, bump=0.8, ao=0.015))
        self.track = land.mat(material('mdTrack', '#ac8a6c', 0.95, vary='#a28064', vary_scale=60.0, bump=0.35, bump_scale=400.0))

    def shape(self, x, y, z):
        return z + field(x, y)

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        fz = field(x, y)
        if fz < 0.012:
            return self.track if track_w(x, y) > 0.0 else None
        if nzv < 0.7:
            if N(x * 19.0, y * 19.0, 12.0) > 0.36:
                return self.rock[2]
            return self.rock[1] if N(x * 7.0, y * 7.0, 11.0) > 0.05 else self.rock[0]
        if fz > 0.09:
            return self.scrub if nzv > (0.62 if fz > 0.3 else 0.8) else self.rock[0]
        if fz > 0.03 and nzv < 0.93 and N(x * 5.0, y * 5.0, 13.0) > 0.05:
            return self.scree
        return None

    def clear(self, x, y, r):
        return field(x, y) < 0.05 and track_w(x, y) < -(r + 0.01) and not in_village(x, y, r + 0.03)

    def dress(self):
        pass


def floor(x, y):
    """The valley floor, undulating a little and rising toward the back, coming down inside the rim."""
    d = x * DX + y * DY
    z = 0.012 * N(x * 1.5, y * 1.5, 2.0) + 0.025 * sst(-0.4, 1.0, d) + 0.004 * N(x * 6.0, y * 6.0, 3.0)
    return z * (1.0 - sst(1.1, 1.42, math.hypot(x, y)))


land = Land(base=floor, grass=('#6f8d45', '#7c9850'), earth='#8a6a4e')
mine = land.add(Mine(land))
land.build(rings=380, segs=1200)


# ------------------------------------------------------------------ the village: stone houses, slate roofs, wooden balconies
STONE = cavity(material('mdStone', '#8d7c69', 0.9, vary='#7d6d5b', vary_scale=1.0 / (0.8 * S), bump=0.5, bump_scale=1.0 / (0.08 * S)), 0.03, 0.55)
SLATE = cavity(banded(material('mdSlate', '#4e5359', 0.7, vary='#44484e', vary_scale=1.0 / (1.5 * S)), 'Z', 1.0 / (0.35 * S), strength=0.25), 0.03, 0.6)
WOOD = cavity(material('mdWood', '#6b4a32', 0.8, vary='#5e412c', vary_scale=1.0 / (0.5 * S)), 0.02, 0.5)
GLASS = material('mdGlass', '#2f3337', 0.4)
DOOR = material('mdDoor', '#5a3d28', 0.8)
MATS = {'wall': STONE, 'roof': SLATE, 'wood': WOOD, 'glass': GLASS, 'door': DOOR}


HSC = 1.35                                  # the houses drawn a little larger, so they read beside the peaks
PKH = Plan(S * HSC)


def house(w, dp, eave, rise, balcony):
    def build():
        K = Kit(PKH)
        K.box('wall', -w / 2, -dp / 2, w / 2, dp / 2, -1.0, eave)
        K.prism_x('roof', -w / 2 - 0.45, w / 2 + 0.45, [(-dp / 2 - 0.55, eave - 0.35), (dp / 2 + 0.55, eave - 0.35), (0.0, eave + rise)])
        K.box('wall', w * 0.22, 0.5, w * 0.22 + 0.9, 1.4, eave, eave + rise + 0.8)
        K.window(-w * 0.27, -dp / 2, 0.0, 1.0, 2.0, 0.0, -1.0, frame='wood', glass='door', sill=False, bars=False)
        K.window(w * 0.18, -dp / 2, 0.9, 0.9, 1.0, 0.0, -1.0, frame='wood', glass='glass', sill=True, bars=True)
        if eave > 4.5:
            for xs in (-w * 0.25, w * 0.22):
                K.window(xs, -dp / 2, 3.1, 0.9, 1.1, 0.0, -1.0, frame='wood', glass='glass', sill=True, bars=True)
        K.window(-w / 2, 0.0, 1.0 if eave < 4.5 else 3.1, 0.8, 0.9, -1.0, 0.0, frame='wood', glass='glass', sill=True, bars=True)
        if balcony:
            y0 = -dp / 2 - 1.1
            K.box('wood', -w / 2 + 0.6, y0, w / 2 - 0.6, -dp / 2 + 0.3, 2.7, 2.9)
            for k in range(7):
                xp = -w / 2 + 0.75 + k * (w - 1.5) / 6
                K.box('wood', xp - 0.07, y0 + 0.05, xp + 0.07, y0 + 0.19, 2.9, 3.85)
            K.box('wood', -w / 2 + 0.6, y0, w / 2 - 0.6, y0 + 0.24, 3.85, 4.0)
        K.build(MATS)
    return build


def place_at(build, x, y, z, ang):
    before = set(bpy.data.objects)
    build()
    mw = Matrix.Translation((x, y, z)) @ Matrix.Rotation(ang, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


for h in HOUSES:
    hx, hy = house_spot(h)
    zg = min(land.z(hx + i * h[2] * 0.5 * S * HSC, hy + j * h[3] * 0.5 * S * HSC) for i in (-1, 1) for j in (-1, 1))
    place_at(house(h[2], h[3], h[4], h[5], h[7]), hx, hy, zg, -AZ + math.radians(h[6]))


# ------------------------------------------------------------------ heath and scrub on the gentler shelves high on the peaks
HEATH = [material('mdHeathBush', c, 0.9, vary=v, vary_scale=60.0, bump=0.4, bump_scale=200.0) for c, v in (('#4f6a31', '#5a7536'), ('#5d7738', '#687f3e'))]


def heath():
    rng = random.Random(4141)
    blobs = [[], []]
    for p in PEAKS:
        spots = []
        for _ in range(500):
            if len(spots) >= 8:
                break
            rho, phi = rng.uniform(0.0, 0.8) * p.r, rng.uniform(-math.pi, math.pi)
            u, v = rho * p.e * math.cos(phi), rho * math.sin(phi)
            x, y = p.cx + u * p.ca - v * p.sa, p.cy + u * p.sa + v * p.ca
            if field(x, y) < 0.5 * p.h or land.slope(x, y) > 1.7 or any(math.hypot(x - a, y - b) < 0.06 for a, b in spots):
                continue
            spots.append((x, y))
            for k in range(rng.randint(4, 6)):
                bx, by = x + rng.uniform(-0.03, 0.03), y + rng.uniform(-0.03, 0.03)
                r = rng.uniform(0.018, 0.03)
                blobs[k % 2].append((Vector((bx, by, G + land.ground(bx, by, r) + 0.35 * r)), r, 0.7))
    for mat, b in zip(HEATH, blobs):
        if b:
            blob_cloud('mdHeathClumps', mat, b, subdivisions=2)
    print('HEATH', sum(len(b) for b in blobs))


heath()


# ------------------------------------------------------------------ chestnut groves on the floor, the meadow, the visitors
def groves(groups):
    pts = [(*ld(l, d), r) for l, d, r in groups]

    def mask(x, y):
        return max(1.0 - math.hypot(x - cx, y - cy) / r for cx, cy, r in pts) + 0.25 * N(x * 2.4, y * 2.4, 6.6)
    return mask


GROVES = [(0.1, -0.82, 0.3), (0.75, -0.55, 0.2), (-0.6, -0.15, 0.24), (-0.25, 0.3, 0.18), (0.35, 0.05, 0.22),
          (0.12, 0.98, 0.15), (-0.25, 1.02, 0.15), (-1.0, -0.55, 0.15), (-0.25, -1.12, 0.15), (1.0, 0.35, 0.14)]
CHESTNUT = ('#4d7431', '#5b8238', '#41672b')
wood(land, groves(GROVES), kind='broadleaf', size=0.06, density=1.9, cap=480, seed=61, colours=CHESTNUT, gaps=0.12, edge=0.0)
grass_drifts(land, None, size=0.016, density=2.2, cap=900, seed=29, colours=('#62813d', '#71904a', '#5a7a38'))

KP = Kit(PK)
spots = []
for l, d in ((-0.2, -1.18), (-0.36, -0.93), (-0.12, -0.55), (-0.1, -0.4), (-0.56, -0.66), (-0.44, -0.85)):
    x, y = ld(l, d)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=696803)

render('las-medulas')
