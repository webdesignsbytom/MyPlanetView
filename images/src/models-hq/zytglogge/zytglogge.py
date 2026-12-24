# The Zytglogge in Bern in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen
# as in the photographs from down the Kramgasse: the medieval clock tower standing out into the street from
# the end of the south row, joined on its left to a house of that row. Its shaft in grey-green Bern
# sandstone with long-and-short quoins; the gate's plain arch at the bottom; over it the lower stage, the
# red and blue astronomical clock under its painted frieze, the figure play's niche with its canopy to the
# right, the slim stair turret with its pointed roof in the corner on the left; over the stage's cornice
# the upper stage's pale panel with the great black clock face, its gilded numerals, ring and sun-hand,
# the carved swag under it and two small windows over it; the pierced band under the wide eaves; the
# steep, flared red-brown hipped roof with its dormer; the small dark open belfry with its bell and the
# gilded striker, and the slender green copper spire with its gilded ball. Down the street from it the
# south row's houses with the Lauben at street level, the first one's corner oriel under a dark dome; the
# row running on behind the tower; houses on the right beyond the lane past the tower; the Zahringer
# fountain's bear in the street; people; a little sett paving in front, grass and trees round about.
# Run: blender -b --factory-startup -P zytglogge.py -- zytglogge-1024.png 1024 zytglogge.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1530)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a frame (centre, turn, floor) in place."""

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


PL = HPlan(0.04)
S = PL.S
K = Kit(PL)
R_M = (PLINTH_R - 0.006) / S                              # the base's radius in metres


def nz(x, y, f=1.0, s=0.29):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.pi / 4                                         # the frame whose x runs across the picture, -y toward the camera
BA = TA - math.radians(30.0)                              # turned so the camera stands down the street, right of the south row
CB, SB = math.cos(BA), math.sin(BA)


def T(x, y):
    """The town's frame (metres) to tile units."""
    return (x * CB - y * SB) * S, (x * SB + y * CB) * S


def F(x, y):
    """Tile units to the town's frame (metres)."""
    X, Y = x / S, y / S
    return X * CB + Y * SB, -X * SB + Y * CB


TW, TY0, TY1, SH = 6.0, -4.0, 7.0, 27.0                    # the tower: half width, east (front) and west faces, the eaves' band
TYC = (TY0 + TY1) / 2
XL = -TW                                                  # the south row's fronts, in line with the tower's left side
FOOT = []                                                 # (x0, y0, x1, y1) in the frame, kept clear


def in_foot(x, y, m):
    for x0, y0, x1, y1 in FOOT:
        if x0 - m < x < x1 + m and y0 - m < y < y1 + m:
            return True
    return False


class Setts:
    """A little sett paving: the street before the tower, the Lauben's pavement, the lane on the right."""
    order = 5

    def __init__(self, land):
        self.i = land.mat(cavity(ashlar('ztSett', '#a8a59c', '#96938a', '#a09d94', 0.34, 0.3, S, rough=0.88), 0.015, 0.75))

    def shape(self, x, y, z):
        return z

    def paved(self, x, y):
        if math.hypot(x, y) > 1.3:
            return False
        fx, fy = F(x, y)
        n = 2.0 * nz(x, y, 2.6, 3.1) + 0.8 * nz(x, y, 9.0)
        if XL - 3.6 < fx < 9.5 + n and -20.0 + n < fy < 30.0:          # the street before the tower, the gate, the street behind
            return True
        if XL - 3.6 < fx < XL + 1.4 and -27.5 + n < fy < 30.0:          # the pavement under and before the south row's Lauben
            return True
        return TW < fx < 31.0 + n and -2.4 + 0.5 * n < fy < 7.6          # the lane before the houses on the right, and their Lauben

    def pick(self, z, nzv, x, y):
        return self.i if self.paved(x, y) else None

    def clear(self, x, y, r):
        return True

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.0008 * nz(x, y, 1.3) + 0.0003 * nz(x, y, 6.0), grass=('#7ea24b', '#87aa53'), earth='#7ea24b', cut='#7ea24b')
SETTS = land.add(Setts(land))
land.build()
ZC = land.z(0.0, 0.0) / S
PL.set(0.0, 0.0, BA, ZC)

MATS = {'tower': cavity(ashlar('ztStone', '#a6ac93', '#959b83', '#9ea48b', 1.7, 0.8, S), 0.02, 0.5),
        'quoin': cavity(material('ztQuoin', '#bcc0a9', 0.8, vary='#b1b59e', vary_scale=40.0, bump=0.2, bump_scale=500.0), 0.02, 0.5),
        'tTrim': material('ztTrim', '#b6bba3', 0.8, vary='#adb29a', vary_scale=40.0),
        'troof': material('ztTowerRoof', '#8c4a36', 0.72, vary='#7d412f', vary_scale=60.0, bump=0.45, bump_scale=800.0),
        'slate': material('ztTurretRoof', '#5a524c', 0.75, vary='#4f4842', vary_scale=60.0, bump=0.4, bump_scale=800.0),
        'copper': material('ztCopper', '#5f9d86', 0.55, vary='#6ba893', vary_scale=40.0, bump=0.2, bump_scale=600.0),
        'belfry': material('ztBelfry', '#2f3934', 0.6),
        'panel': material('ztPanel', '#e4d6b0', 0.85, vary='#dccea7', vary_scale=40.0),
        'swag': material('ztSwag', '#8e937d', 0.8),
        'gold': material('ztGold', '#d6aa45', 0.3, metallic=0.85),
        'clockBlack': material('ztClockBlack', '#1d1c1b', 0.45),
        'astroBlack': material('ztAstroBlack', '#262423', 0.5),
        'astroRed': material('ztAstroRed', '#a63a36', 0.55),
        'astro': material('ztAstro', '#2c4f92', 0.5),
        'astroPanel': material('ztAstroPanel', '#7aa3a6', 0.75),
        'dial': material('ztDial', '#1f2a4d', 0.5),
        'friezeBase': material('ztFrieze', '#97aeae', 0.8),
        'fz0': material('ztFz0', '#a65a4a', 0.8), 'fz1': material('ztFz1', '#c99d55', 0.8), 'fz2': material('ztFz2', '#4f6f9b', 0.8),
        'fz3': material('ztFz3', '#6c8b5c', 0.8), 'fz4': material('ztFz4', '#d8cba6', 0.8),
        'niche': material('ztNiche', '#5d5949', 0.6, metallic=0.2),
        'moon': material('ztMoon', '#d9dbe0', 0.4, metallic=0.4),
        'shade': material('ztShade', '#3a3631', 0.9),
        'fig1': material('ztFig1', '#7a5a3a', 0.7),
        'fig2': material('ztFig2', '#3f5f8f', 0.7),
        'glass': material('ztGlass', '#3a434b', 0.3),
        'shop': material('ztShop', '#4a5560', 0.25),
        'door': material('ztDoor', '#5b4636', 0.7),
        'hatch': material('ztHatch', '#6b513b', 0.75),
        'surr': material('ztSurround', '#d2d1be', 0.75),
        'barge': material('ztBarge', '#8a857b', 0.8),
        'chim': material('ztChimney', '#c9c2b0', 0.85),
        'dome': material('ztDome', '#4b4e52', 0.55, metallic=0.25),
        'fstone': material('ztFountain', '#bdbcaa', 0.8, vary='#b2b19f', vary_scale=40.0),
        'water': material('ztWater', '#4d7f86', 0.15),
        'bear': material('ztBear', '#6a4a30', 0.8),
        'banner': material('ztBanner', '#b33b2f', 0.7),
        'iron': material('ztIron', '#2f3133', 0.5, metallic=0.5),
        'lampGlass': material('ztLampGlass', '#f1e8c8', 0.4)}
for k, (c, v) in enumerate((('#a9ae95', '#a2a78e'), ('#b5b299', '#adaa91'), ('#a0a68e', '#999f87'))):   # smooth Bern sandstone
    MATS[f'h{k}'] = cavity(material(f'ztHouse{k}', c, 0.85, vary=v, vary_scale=30.0, bump=0.15, bump_scale=500.0), 0.02, 0.5)
for k, c in enumerate(('#e3d8bd', '#dcd2b8')):
    MATS[f'p{k}'] = cavity(material(f'ztRender{k}', c, 0.85, vary=c, vary_scale=40.0, bump=0.2, bump_scale=600.0), 0.02, 0.6)
for k, c in enumerate(('#a6573e', '#9c5039', '#b06247')):
    MATS[f'r{k}'] = material(f'ztTile{k}', c, 0.72, vary=c, vary_scale=60.0, bump=0.45, bump_scale=800.0)


def disc(role, x, y, nx, ny, uc, zc, r, d1, n=28, d0=0.0):
    K.relief(role, x, y, nx, ny, d0, d1, [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)])


def bar(role, x, y, nx, ny, u0, z0, u1, z1, w, d1, d0=0.0):
    """A straight strip on a wall from (u0, z0) to (u1, z1), w wide."""
    du, dz = u1 - u0, z1 - z0
    L = math.hypot(du, dz)
    pu, pz = -dz / L * w / 2, du / L * w / 2
    K.relief(role, x, y, nx, ny, d0, d1, [(u0 - pu, z0 - pz), (u1 - pu, z1 - pz), (u1 + pu, z1 + pz), (u0 + pu, z0 + pz)])


def strip(role, x, y, nx, ny, u0, u1, z0, z1, d1, d0=0.0):
    u0, u1 = min(u0, u1), max(u0, u1)
    K.relief(role, x, y, nx, ny, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def front(role, u0, u1, z0, z1, d1, d0=0.0):
    """A strip on the tower's front."""
    strip(role, 0.0, TY0, 0.0, -1.0, u0, u1, z0, z1, d1, d0)


def fdisc(role, uc, zc, r, d1, n=28):
    disc(role, 0.0, TY0, 0.0, -1.0, uc, zc, r, d1, n)


def fbar(role, u0, z0, u1, z1, w, d1):
    bar(role, 0.0, TY0, 0.0, -1.0, u0, z0, u1, z1, w, d1)


# ------------------------------------------------------------------ the tower: its piers, the gate's vault, the shaft, the quoins
AR, AS = 2.6, 5.2                                          # the gate's arch: radius, springing
ZS0 = AS + AR + 0.6                                        # where the shaft runs whole over the vault
ZK = 15.6                                                  # the cornice between the lower stage and the upper
for xa, xb in ((-TW, -AR), (AR, TW)):
    K.box('tower', xa, TY0, xb, TY1, -0.3, ZS0)
    K.band('tTrim', [(xa, TY0), (xb, TY0), (xb, TY1), (xa, TY1)], -0.3, 0.75, 0.16)
arc = [(AR * math.cos(math.pi * (1 - j / 16)), AS + AR * math.sin(math.pi * (1 - j / 16))) for j in range(17)]
K.prism_y('tower', TY0, TY1, arc + [(AR, ZS0), (-AR, ZS0)])
K.box('tower', -TW, TY0, TW, TY1, ZS0, SH)
tol = [(-TW, TY0), (TW, TY0), (TW, TY1), (-TW, TY1)]
K.string_course('tTrim', tol, 8.85, out=0.22, h=0.28)
K.cornice('tTrim', tol, ZK, out=0.5, h=0.7)
for cx, cy, sx, sy in ((TW, TY0, 1, -1), (-TW, TY0, -1, -1), (TW, TY1, 1, 1), (-TW, TY1, -1, 1)):   # the quoins, long and short in turn
    for k in range(int((SH - 1.9) / 0.86)):
        a, b = (1.25, 0.7) if k % 2 == 0 else (0.7, 1.25)
        z0 = 0.8 + k * 0.86
        xs = sorted((cx - sx * a, cx + sx * 0.06))
        ys = sorted((cy - sy * b, cy + sy * 0.06))
        K.box('quoin', xs[0], ys[0], xs[1], ys[1], z0, z0 + 0.8)
for yf, nf in ((TY0, -1.0), (TY1, 1.0)):                   # the gate's plain moulded ring and its imposts
    ri, ro = AR, AR + 0.55
    pts = [(ro * math.cos(math.pi * (1 - j / 20)), AS + ro * math.sin(math.pi * (1 - j / 20))) for j in range(21)]
    pts += [(ri * math.cos(math.pi * j / 20), AS + ri * math.sin(math.pi * j / 20)) for j in range(21)]
    if nf > 0:
        pts = [(-u, z) for u, z in pts][::-1]
    K.relief('tTrim', 0.0, yf, 0.0, nf, 0.0, 0.12, pts)
    for s in (-1.0, 1.0):
        strip('tTrim', 0.0, yf, 0.0, nf, s * AR, s * (AR + 0.7), AS - 0.3, AS, 0.18)

# ------------------------------------------------------------------ the lower stage: the astronomical clock under its painted frieze, the figure niche
ZA = 11.55
front('astroPanel', -2.7, 2.7, 9.15, 13.9, 0.05)
fdisc('gold', 0.0, ZA, 2.3, 0.09, n=36)
fdisc('astroBlack', 0.0, ZA, 2.15, 0.11, n=36)
fdisc('astroRed', 0.0, ZA, 1.7, 0.13, n=32)
fdisc('astro', 0.0, ZA, 1.25, 0.15)
fdisc('gold', 0.22, ZA + 0.22, 1.05, 0.17)                 # the zodiac ring, off its centre
fdisc('dial', 0.22, ZA + 0.22, 0.86, 0.19)
for k in range(24):                                        # the hours round the black ring
    a = 2 * math.pi * k / 24
    fbar('gold', 1.78 * math.cos(a), ZA + 1.78 * math.sin(a), 2.06 * math.cos(a), ZA + 2.06 * math.sin(a), 0.12 if k % 2 == 0 else 0.075, 0.12)
ah = math.radians(50.0)
fbar('gold', 0.0, ZA, 1.55 * math.cos(ah), ZA + 1.55 * math.sin(ah), 0.13, 0.21)
fdisc('gold', 1.25 * math.cos(ah), ZA + 1.25 * math.sin(ah), 0.24, 0.23, n=16)   # the sun on its hand
fdisc('moon', 1.0 * math.cos(ah + math.pi), ZA + 1.0 * math.sin(ah + math.pi), 0.2, 0.21, n=16)
fdisc('gold', 0.0, ZA, 0.2, 0.25, n=12)
front('friezeBase', -3.35, 2.95, 13.95, 14.85, 0.05)        # the painted frieze over it
for k in range(9):
    u0 = -3.2 + k * 0.68
    front(f'fz{k % 5}', u0, u0 + 0.5, 14.08 + 0.05 * (k % 2), 14.72 - 0.04 * (k % 3), 0.075)
NX = 3.65                                                  # the figure play's housing on its corbel, under its canopy
K.box('niche', NX - 0.6, TY0 - 0.55, NX + 0.6, TY0, 9.6, 13.4)
K.prism_x('niche', NX - 0.6, NX + 0.6, [(TY0, 8.9), (TY0, 9.6), (TY0 - 0.55, 9.6)])
K.hip('niche', NX - 0.7, TY0 - 0.65, NX + 0.7, TY0 + 0.05, 13.4, 0.8, over=0.0)
strip('gold', NX, TY0 - 0.55, 0.0, -1.0, -0.6, 0.6, 13.08, 13.28, 0.03)
K.relief('shade', NX, TY0 - 0.55, 0.0, -1.0, 0.0, 0.02,
         [(-0.4, 10.2), (0.4, 10.2)] + [(0.4 * math.cos(math.pi * j / 10), 11.9 + 0.4 * math.sin(math.pi * j / 10)) for j in range(11)])
for du, role in ((-0.2, 'fig1'), (0.2, 'fig2')):            # the bears and the jester
    K.blob(role, NX + du, TY0 - 0.68, 10.75, 0.16, 1.7)
    K.blob('bear' if role == 'fig1' else 'gold', NX + du, TY0 - 0.68, 11.2, 0.12, 1.0)
K.blob('gold', NX, TY0 - 0.68, 11.85, 0.13, 1.2)
K.blob('gold', NX, TY0 - 0.3, 14.45, 0.22, 1.1)             # the gilded rooster on the canopy
K.blob('gold', NX + 0.17, TY0 - 0.3, 14.72, 0.1, 1.0)

# ------------------------------------------------------------------ the stair turret in the corner on the left, under its pointed roof
UX0, UX1, UY0, UZ = -TW, -3.4, TY0 - 2.6, 15.0
uol = [(UX0, UY0), (UX1, UY0), (UX1, TY0), (UX0, TY0)]
K.box('tower', UX0, UY0, UX1, TY0, -0.3, UZ)
K.band('tTrim', uol, -0.3, 0.75, 0.16)
K.cornice('tTrim', uol, UZ, out=0.22, h=0.45)
for k in range(int((UZ - 1.3) / 0.86)):
    a, b = (1.0, 0.55) if k % 2 == 0 else (0.55, 1.0)
    z0 = 0.8 + k * 0.86
    K.box('quoin', UX1 - a, UY0 - 0.06, UX1 + 0.06, UY0 + b, z0, z0 + 0.8)
for zw in (3.2, 7.4, 11.4):
    K.window(-4.7, UY0, zw, 0.32, 1.0, 0.0, -1.0, frame='tTrim', glass='shade', sill=False, bars=False, depth=0.2)
for zw in (5.2, 9.4, 13.0):
    K.window(UX1, (UY0 + TY0) / 2, zw, 0.32, 1.0, 1.0, 0.0, frame='tTrim', glass='shade', sill=False, bars=False, depth=0.2)
K.window(UX1, (UY0 + TY0) / 2, 0.0, 0.9, 2.1, 1.0, 0.0, frame='tTrim', glass='door', sill=False, bars=False, depth=0.2)
K.hip('slate', UX0, UY0, UX1, TY0, UZ, 3.2, over=0.2)
K.blob('gold', (UX0 + UX1) / 2, (UY0 + TY0) / 2, UZ + 3.3, 0.13)

# ------------------------------------------------------------------ the upper stage: the pale panel, the great clock, its swag, the windows over it
front('panel', -4.7, 4.7, 16.2, 25.6, 0.04)
ZG = 20.7
fdisc('gold', 0.0, ZG, 3.25, 0.10, n=40)
fdisc('clockBlack', 0.0, ZG, 3.0, 0.13, n=40)
fdisc('gold', 0.0, ZG, 1.95, 0.15, n=32)
fdisc('clockBlack', 0.0, ZG, 1.8, 0.17, n=32)
for hr in range(1, 13):                                    # the gilded numerals, I to XII in strokes
    a = math.radians(90 - 30 * hr)
    cnt = (1, 2, 3, 3, 2, 3, 4, 4, 3, 2, 3, 4)[hr - 1]
    for j in range(cnt):
        off = (j - (cnt - 1) / 2) * 0.17
        fbar('gold', 2.12 * math.cos(a) - off * math.sin(a), ZG + 2.12 * math.sin(a) + off * math.cos(a),
             2.72 * math.cos(a) - off * math.sin(a), ZG + 2.72 * math.sin(a) + off * math.cos(a), 0.085, 0.16)
ah = math.radians(90 - 30 * 7.2)                           # the sun-hand toward seven, the minute hand toward ten
fbar('gold', 0.0, ZG, 2.0 * math.cos(ah), ZG + 2.0 * math.sin(ah), 0.17, 0.19)
sx_, sz_ = 1.4 * math.cos(ah), ZG + 1.4 * math.sin(ah)
for k in range(8):
    b = 2 * math.pi * k / 8 + 0.2
    fbar('gold', sx_ + 0.3 * math.cos(b), sz_ + 0.3 * math.sin(b), sx_ + 0.62 * math.cos(b), sz_ + 0.62 * math.sin(b), 0.09, 0.2)
fdisc('gold', sx_, sz_, 0.36, 0.21, n=20)
am = math.radians(150.0)
fbar('gold', 0.0, ZG, 2.75 * math.cos(am), ZG + 2.75 * math.sin(am), 0.1, 0.18)
K.relief('gold', 0.0, TY0, 0.0, -1.0, 0.0, 0.23,
         [((0.5 if k % 2 == 0 else 0.22) * math.cos(math.pi * k / 8), ZG + (0.5 if k % 2 == 0 else 0.22) * math.sin(math.pi * k / 8)) for k in range(16)])
SW = 3.3                                                   # the carved swag under the clock, its drops, bows and cartouche
top = [(u, 17.05 + 0.85 * (u / SW) ** 2 + (0.21 - 0.085 * (u / SW) ** 2)) for u in [-SW + 2 * SW * j / 24 for j in range(25)]]
bot = [(u, 17.05 + 0.85 * (u / SW) ** 2 - (0.21 - 0.085 * (u / SW) ** 2)) for u in [SW - 2 * SW * j / 24 for j in range(25)]]
K.relief('swag', 0.0, TY0, 0.0, -1.0, 0.0, 0.11, top + bot)
for s in (-1.0, 1.0):
    front('swag', s * 3.32, s * 3.6, 16.95, 18.05, 0.11)
    fdisc('swag', s * 3.46, 18.15, 0.22, 0.14, n=12)
    fdisc('swag', s * 2.75, 24.55, 0.26, 0.10, n=14)        # the scrolls by the windows
    fdisc('swag', s * 2.45, 24.3, 0.14, 0.12, n=10)
    K.window(s * 1.25, TY0, 24.2, 0.7, 0.85, 0.0, -1.0, frame='tTrim', glass='glass', sill=True, bars=True, depth=0.3)
fdisc('swag', 0.0, 16.72, 0.48, 0.15, n=20)
fdisc('panel', 0.0, 16.72, 0.3, 0.17, n=16)

# the side toward the camera: its windows up the shaft
for zw in (10.0, 12.9):
    K.window(TW, TYC, zw, 0.85, 1.5, 1.0, 0.0, frame='tTrim', glass='glass', sill=True, bars=True, depth=0.3)
for yy in (TYC - 2.4, TYC + 2.4):
    for zw in (18.3, 21.6):
        K.window(TW, yy, zw, 0.85, 1.5, 1.0, 0.0, frame='tTrim', glass='glass', sill=True, bars=True, depth=0.3)
    K.window(TW, yy, 24.3, 0.75, 0.9, 1.0, 0.0, frame='tTrim', glass='glass', sill=True, bars=True, depth=0.3)

# ------------------------------------------------------------------ the top: the pierced band, the wide eaves, the flared red-brown roof, the belfry, the spire
K.band('tTrim', tol, SH - 1.25, SH - 0.25, 0.15)
for k in range(10):
    u = -5.4 + k * 1.2
    strip('shade', 0.0, TY0, 0.0, -1.0, u - 0.27, u + 0.27, SH - 1.0, SH - 0.5, 0.165, 0.15)
for k in range(9):
    u = TY0 + 0.65 + k * 1.2
    strip('shade', TW, 0.0, 1.0, 0.0, u - 0.27, u + 0.27, SH - 1.0, SH - 0.5, 0.165, 0.15)
K.cornice('tTrim', tol, SH + 0.6, out=1.15, h=0.85)
K.hip('troof', -TW, TY0, TW, TY1, SH + 0.55, 2.6, over=1.75)   # the eaves' flare
K.hip('troof', -TW, TY0, TW, TY1, SH + 0.85, 8.3, over=0.55)   # the steep roof over it
K.dormer(0.0, TY0 + 2.3, SH + 3.2, 1.3, 1.5, 0.0, -1.0, wall='tTrim', roof='troof', glass='glass', out=1.3)
ZB = SH + 0.85 + 8.3 - 0.55
K.box('belfry', -1.45, TYC - 1.45, 1.45, TYC + 1.45, ZB, ZB + 0.55)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.box('belfry', sx * 1.2 - 0.17, TYC + sy * 1.2 - 0.17, sx * 1.2 + 0.17, TYC + sy * 1.2 + 0.17, ZB + 0.55, ZB + 3.3)
K.box('belfry', -1.6, TYC - 1.6, 1.6, TYC + 1.6, ZB + 3.3, ZB + 3.75)
lathe('ztBell', MATS['gold'], [(0.66 * S, 0.0), (0.62 * S, 0.12 * S), (0.4 * S, 0.5 * S), (0.35 * S, 0.85 * S), (0.16 * S, 0.98 * S), (0.0, 1.0 * S)],
      PL.p(-0.3, TYC + 0.25, ZB + 1.55), segs=24)
K.blob('gold', 0.55, TYC - 0.55, ZB + 1.2, 0.3, 1.7)        # Hans von Thann, gilded, his hammer raised to the bell
K.blob('gold', 0.55, TYC - 0.55, ZB + 1.95, 0.19, 1.0)
K.box('gold', 0.25, TYC - 0.62, 0.36, TYC - 0.48, ZB + 1.5, ZB + 2.5)
K.box('gold', 0.1, TYC - 0.66, 0.5, TYC - 0.44, ZB + 2.45, ZB + 2.68)
K.spire(0.0, TYC, ZB + 3.75, 1.15, 10.5, MATS['copper'], sides=8, finial='ball', finial_mat=MATS['gold'], name='ztSpire')
FOOT.append((-TW - 1.0, UY0 - 1.0, TW + 1.0, TY1 + 1.0))


# ------------------------------------------------------------------ the houses of the Kramgasse and the Marktgasse, the Lauben at street level
def row_set(O, u):
    """PL to a row's frame: origin O (frame metres), local x along u, the street at local -y."""
    X, Y = T(*O)
    PL.set(X / S, Y / S, BA + math.atan2(u[1], u[0]), ZC)


def to_frame(O, u, lx, ly):
    return O[0] + u[0] * lx - u[1] * ly, O[1] + u[1] * lx + u[0] * ly


AH, FH = 4.2, 3.15                                         # the arcade's height, a storey's


def arcade_piece(bw, aw):
    zs = AH - 0.55 - aw / 2
    pts = [(-bw / 2, -0.3), (-aw / 2, -0.3), (-aw / 2, zs)]
    pts += [(aw / 2 * math.cos(math.pi * (1 - j / 14)), zs + aw / 2 * math.sin(math.pi * (1 - j / 14))) for j in range(1, 14)]
    return pts + [(aw / 2, zs), (aw / 2, -0.3), (bw / 2, -0.3), (bw / 2, AH), (-bw / 2, AH)], zs


def ring_piece(aw, zs, t):
    ri, ro = aw / 2, aw / 2 + t
    outer = [(ro * math.cos(math.pi * (1 - j / 14)), zs + ro * math.sin(math.pi * (1 - j / 14))) for j in range(15)]
    inner = [(ri * math.cos(math.pi * j / 14), zs + ri * math.sin(math.pi * j / 14)) for j in range(15)]
    return (outer + inner)[::-1]


def house(x0, x1, D, floors, wall, roof, lo_left, lo_right, end_left, end_right, front=True, eave=1.35, bay=None):
    """A Bern house in a row's frame: its front on the street at y = 0, D deep, the Lauben's arches at
    street level, its upper floors' framed windows, cornice, eaves to the street, dormers and chimneys.
    lo_left / lo_right: whether the neighbour there is lower (or missing), so its gable end shows;
    end_left / end_right: whether there is no neighbour, so that end wall gets its windows and mouldings;
    front: False where the tower stands against its front, so no front is drawn; eave: the roof's overhang
    on the street; bay: where its corner oriel stands, the front windows behind the oriel left out."""
    w = x1 - x0
    xc = (x0 + x1) / 2
    h = AH + floors * FH + 0.45
    nb = 2 if w > 6.8 else 1
    bw = w / nb
    aw = bw - 1.0
    piece, zs = arcade_piece(bw, aw)
    if front:
        for k in range(nb):                                # the arcade's arches, their rings, the shops behind
            bc = x0 + (k + 0.5) * bw
            K.relief(wall, bc, 0.0, 0.0, -1.0, -0.9, 0.0, piece)
            K.relief('surr', bc, 0.0, 0.0, -1.0, 0.0, 0.08, ring_piece(aw, zs, 0.32))
            K.window(bc, 3.3, 0.35, min(2.4, aw - 0.6), 2.4, 0.0, -1.0, frame='door', glass='shop', sill=False, bars=True, depth=0.2)
        strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, AH - 0.05, AH + 0.38, 0.22)      # the ledge over the arcade
    K.box(wall, x0, 3.3 if front else 0.0, x1, D, -0.3, AH)
    K.box(wall, x0, 0.0, x1, D, AH, h)
    nw = max(2, int(w / 2.25))
    for f in range(floors):
        zf = AH + 0.75 + f * FH
        if front:
            strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, zf - 0.32, zf - 0.12, 0.1)    # the sill course
        for k in range(nw):
            u = -w / 2 + (k + 0.5) * w / nw
            if front and not (bay is not None and f <= 2 and abs(xc + u - bay) < 2.3):
                K.window(xc + u, 0.0, zf, 1.05, 1.75, 0.0, -1.0, frame='surr', glass='glass', sill=True, hood='cornice' if f == 0 else None, bars=True, depth=0.28)
            K.window(xc + u, D, zf, 1.0, 1.6, 0.0, 1.0, frame='surr', glass='glass', sill=True, bars=True, depth=0.25)
    for k in range(nw):
        K.window(xc - w / 2 + (k + 0.5) * w / nw, D, 1.2, 1.0, 1.6, 0.0, 1.0, frame='surr', glass='glass', sill=True, bars=True, depth=0.25)
    for ex, ne, open_end in ((x0, -1.0, end_left), (x1, 1.0, end_right)):   # an end wall with no neighbour: windows, courses, cornice
        if not open_end:
            continue
        ny_ = max(2, int(D / 3.4))
        span = lambda dd: (-D / 2, D / 2 + dd) if ne < 0 else (-D / 2 - dd, D / 2)   # u along the end wall, run out to the front's mouldings
        for f in range(floors):
            zf = AH + 0.75 + f * FH
            strip('surr', ex, D / 2, ne, 0.0, *span(0.1), zf - 0.32, zf - 0.12, 0.1)
            for k in range(ny_):
                K.window(ex, 1.4 + (k + 0.5) * (D - 1.4) / ny_, zf, 1.0, 1.6, ne, 0.0, frame='surr', glass='glass', sill=True, bars=True, depth=0.25)
        nyg = max(1, int((D - 3.3) / 3.6))
        for k in range(nyg):
            K.window(ex, 3.3 + (k + 0.5) * (D - 3.3) / nyg, 1.1, 1.0, 1.7, ne, 0.0, frame='surr', glass='glass', sill=True, bars=True, depth=0.25)
        K.window(ex, D / 2, h + 0.8, 0.85, 1.1, ne, 0.0, frame='surr', glass='glass', sill=True, bars=True, depth=0.25)
        strip('surr', ex, D / 2, ne, 0.0, *span(0.22), AH - 0.05, AH + 0.38, 0.22)
        for (za, zb, dd) in ((h - 0.95, h - 0.6, 0.14), (h - 0.6, h - 0.3, 0.3), (h - 0.3, h + 0.02, 0.48)):
            strip('surr', ex, D / 2, ne, 0.0, *span(dd), za, zb, dd)
    if front:
        strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, h - 0.95, h - 0.6, 0.14)          # the cornice in three steps
        strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, h - 0.6, h - 0.3, 0.3)
        strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, h - 0.3, h + 0.02, 0.48)
    rise, of, ob, t = 0.45 * D, eave, 0.6, 0.26              # the roof, its eave over the street
    df, db = rise * of / (D / 2), rise * ob / (D / 2)
    prof = [(-of, h - df), (D / 2, h + rise), (D + ob, h - db), (D + ob, h - db + t), (D / 2, h + rise + t), (-of, h - df + t)]
    K.prism_x(wall, x0, x1, [(0.0, h - 0.02), (D, h - 0.02), (D / 2, h + rise - 0.2)])
    K.prism_x(roof, x0, x1, prof)
    g = 0.05
    big = [(-of - g, h - df - g), (D / 2, h + rise - g), (D + ob + g, h - db - g), (D + ob + g, h - db + t + g), (D / 2, h + rise + t + g), (-of - g, h - df + t + g)]
    if lo_left:
        K.prism_x('barge', x0 - 0.06, x0 + 0.14, big)
    if lo_right:
        K.prism_x('barge', x1 - 0.14, x1 + 0.06, big)
    nd = 1 if w < 7.5 else 2                               # dormers on the street's slope, chimneys by the ridge
    kf = (rise + df) / (D / 2 + of)
    for k in range(nd if front else 0):
        xd = x0 + (k + 0.5) * w / nd
        yd = 2.6
        zd = h - df + (yd - 1.4 + of) * kf + t
        K.dormer(xd, yd, zd, 1.25, 1.45, 0.0, -1.0, wall='surr', roof=roof, glass='glass', out=1.4)
    kb = (rise + db) / (D / 2 + ob)
    for k in range(1 if rng.random() < 0.6 else 2):
        xh = x0 + rng.uniform(0.25, 0.75) * w
        yh = D / 2 + 1.3
        zr = h + rise + t - (yh - D / 2) * kb
        K.chimney(xh, yh, zr - 0.6, 2.3, w=0.85, role='chim', cap='surr')
    if bay is not None:
        oriel(bay, wall)
    if front and rng.random() < 0.7:                       # a cellar door on the pavement
        bc = x0 + (rng.randrange(nb) + 0.5) * bw
        K.prism_x('hatch', bc - 0.65, bc + 0.65, [(-1.9, -0.1), (0.0, -0.1), (0.0, 0.82), (-1.9, 0.14)])
        K.prism_x('surr', bc - 0.8, bc - 0.65, [(-1.95, -0.1), (0.0, -0.1), (0.0, 0.9), (-1.95, 0.2)])
        K.prism_x('surr', bc + 0.65, bc + 0.8, [(-1.95, -0.1), (0.0, -0.1), (0.0, 0.9), (-1.95, 0.2)])
    return h


def oriel(xo, wall):
    """The corner oriel on two storeys over the Lauben, in a row's frame: its corbel, its windows on three
    sides, the band between its storeys, and its small dark dome with a knob."""
    r = 1.55

    def octo(rr):
        return [(xo + rr * math.cos(math.radians(22.5 + 45 * k)), rr * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    z0, z1 = AH + 0.45, AH + 2 * FH + 0.35
    K.solid(wall, octo(r), z0, z1)
    K.solid('surr', octo(r + 0.1), z0 - 0.35, z0)
    K.solid('surr', octo(r * 0.72), z0 - 0.9, z0 - 0.35)
    K.solid('surr', octo(r * 0.42), z0 - 1.5, z0 - 0.9)
    K.band('surr', octo(r), AH + FH + 0.3, AH + FH + 0.62, 0.08)
    K.band('surr', octo(r), z1 - 0.3, z1, 0.14)
    ap = r * math.cos(math.radians(22.5))
    for a in (-135.0, -90.0, -45.0):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        for f in range(2):
            K.window(xo + ap * ca, ap * sa, AH + 0.75 + f * FH, 0.72, 1.55, ca, sa, frame='surr', glass='glass', sill=True, bars=True, depth=0.22)
    lathe('ztOrielDome', MATS['dome'], [((r + 0.15) * S, 0.0), ((r + 0.1) * S, 0.22 * S), (r * 0.88 * S, 0.7 * S), (r * 0.6 * S, 1.15 * S),
                                        (r * 0.25 * S, 1.5 * S), (0.1 * S, 1.72 * S), (0.0, 2.25 * S)], PL.p(xo, 0.0, z1), segs=16)
    K.blob('dome', xo, 0.0, z1 + 2.3, 0.13)


def build_row(O, u, plan, hidden=(), bay=None, walls=None, eaves=None):
    """Builds a row of houses along u from O: plan is (s0, s1, depth, floors) for each; hidden: those whose
    front the tower covers; bay: (index, where) for the house with the corner oriel; walls: index -> material."""
    for p in plan:
        for lx in (p[0], p[1]):
            for ly in (-2.0, p[2] + 0.8):
                px, py = to_frame(O, u, lx, ly)
                if math.hypot(px, py) > R_M - 3.2:
                    print('ZYT house past the edge', O, p, round(math.hypot(px, py), 1))
    row_set(O, u)
    hs = [AH + p[3] * FH + 0.45 + 0.45 * p[2] for p in plan]  # their ridges
    for k, p in enumerate(plan):
        hl = hs[k - 1] if k > 0 else None
        hr = hs[k + 1] if k + 1 < len(hs) else None
        wall = (walls or {}).get(k) or (f'h{rng.randrange(3)}' if rng.random() < 0.78 else f'p{rng.randrange(2)}')
        house(p[0], p[1], p[2], p[3], wall, f'r{rng.randrange(3)}', hl is None or hl < hs[k], hr is None or hr < hs[k], hl is None, hr is None,
              front=k not in hidden, eave=(eaves or {}).get(k, 1.35), bay=bay[1] if bay and bay[0] == k else None)
        a = to_frame(O, u, p[0], -2.0)
        b = to_frame(O, u, p[1], p[2] + 0.8)
        FOOT.append((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])))
    PL.set(0.0, 0.0, BA, ZC)


# the south row: down the street toward the camera from the tower, the house joined to the tower's side, on behind it
build_row((XL, -36.0), (0.0, 1.0), [(9.5, 16.5, 11.0, 3), (16.5, 24.0, 13.0, 4), (24.0, 32.0, 15.0, 4), (32.0, 43.0, 15.0, 4),
                                    (43.0, 50.5, 15.0, 3), (50.5, 57.5, 13.0, 4), (57.5, 64.5, 11.0, 3)],
          hidden=(3,), bay=(2, 27.6), walls={2: 'h1'}, eaves={2: 0.3, 3: 0.3})
# the houses on the right, beyond the lane past the tower, their fronts and Lauben to the camera
build_row((9.5, 4.0), (1.0, 0.0), [(0.0, 7.0, 13.0, 4), (7.0, 14.0, 11.0, 3), (14.0, 20.5, 11.0, 4)])

# ------------------------------------------------------------------ the Zahringer fountain in the street
FX, FY = 3.8, -16.5
oct8 = [(FX + 2.3 * math.cos(math.pi / 8 + math.pi * k / 4), FY + 2.3 * math.sin(math.pi / 8 + math.pi * k / 4)) for k in range(8)]
K.band('fstone', oct8, -0.3, 0.95, 0.32)
K.band('fstone', oct8, 0.95, 1.12, 0.42)
K.solid('water', [(FX + (x - FX) * 0.985, FY + (y - FY) * 0.985) for x, y in oct8], -0.3, 0.72)
oc = lambda r: [(FX + r * math.cos(math.pi / 8 + math.pi * k / 4), FY + r * math.sin(math.pi / 8 + math.pi * k / 4)) for k in range(8)]
K.solid('fstone', oc(0.75), 0.72, 1.5)
K.solid('fstone', oc(0.42), 1.5, 5.3)
K.solid('fstone', oc(0.62), 5.3, 5.55)
K.solid('fstone', oc(0.75), 5.55, 5.85)
for sx in (-1.0, 1.0):                                    # its spouts
    K.box('iron', FX + sx * 0.4, FY - 0.07, FX + sx * 1.05, FY + 0.07, 1.95, 2.08)
K.blob('bear', FX - 0.1, FY, 6.35, 0.26, 2.0)               # the bear in his gilded armour, his banner, the cub at his feet
K.blob('bear', FX + 0.12, FY, 6.35, 0.26, 2.0)
K.blob('gold', FX, FY, 7.05, 0.5, 1.25)
K.blob('bear', FX, FY - 0.08, 7.85, 0.34, 1.0)
K.blob('bear', FX, FY - 0.36, 7.78, 0.17, 0.9)
K.blob('gold', FX, FY + 0.04, 8.05, 0.3, 0.8)
K.box('iron', FX + 0.62, FY - 0.04, FX + 0.7, FY + 0.04, 5.85, 9.4)
K.box('banner', FX + 0.7, FY - 0.03, FX + 1.75, FY + 0.03, 8.3, 9.3)
K.blob('bear', FX - 0.55, FY - 0.25, 6.05, 0.2, 1.0)
FOOT.append((FX - 3.0, FY - 3.0, FX + 3.0, FY + 3.0))

for x, y in ((XL + 1.6, -13.5), (XL + 1.6, -22.0), (8.6, -7.5), (12.5, 2.4), (21.0, 2.4)):   # lamps by the Lauben and the lane
    K.lamp(x, y, 4.2, role='iron')

# ------------------------------------------------------------------ grass and trees round about, people in the street
PL.set()


CLUMPS = ((19.0, -17.0, 6.0), (31.0, -7.0, 3.5), (-3.0, -30.0, 4.0), (-25.0, -16.0, 4.5))   # four separate groups (frame x, y, radius)


def trees(x, y):
    fx, fy = F(x, y)
    return max((rc - math.hypot(fx - cx, fy - cy)) / 2.5 for cx, cy, rc in CLUMPS) + 0.5 * nz(x, y, 3.0, 6.3)


def keep_off(x, y, r):
    fx, fy = F(x, y)
    return in_foot(fx, fy, r / S + 0.8) or SETTS.paved(x, y)


wood(land, trees, kind='broadleaf', size=0.05, density=2.2, cap=160, seed=29, gaps=0.1, colours=('#3f6a2c', '#4b7532', '#5a8238'), avoid=keep_off)
grass_drifts(land, None, size=0.026, density=1.0, cap=240, seed=33, colours=('#6f9a42', '#7fa44c', '#66903d'), avoid=keep_off)
grass_drifts(land, lambda x, y: math.hypot(x, y) - 1.12, size=0.024, density=1.2, cap=140, seed=35, colours=('#6f9a42', '#7fa44c', '#66903d'), avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = [(-0.8, -1.5), (1.0, 4.2), (0.5, -7.5), (4.4, -6.2), (-2.6, -10.5), (7.6, -10.8), (0.8, -13.0), (-3.8, -16.2), (7.9, -19.0),
         (0.2, -19.5), (-5.2, -24.5), (10.5, -0.6), (15.5, 0.6), (20.0, -0.9), (25.5, 0.4), (8.2, -2.6)]
pts = []
for x, y in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.3:
        pts.append((X / S, Y / S, land.z(X, Y) / S))
K.people(pts, SC, seed=23)
K.build(MATS)
render('zytglogge')
