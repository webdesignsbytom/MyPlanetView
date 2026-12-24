# The Zytglogge in Bern in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the
# medieval clock tower at the head of the Kramgasse, its grey-green Bern sandstone in ashlar with quoins,
# the gate's arch through it facing the camera in a ring of voussoirs, the blue and gold astronomical
# clock over the arch with the niche of the figure play beside it, above them the great gilded clock
# face, the cornice, the steep dark tiled roof with its dormers and, on top, the little open belfry with
# its bell under a spire, gilded ball and vane. Down the Kramgasse on its right the old town's sandstone
# houses, the arcades of the Lauben at street level with the shops in them and the cellar doors on the
# pavement, cornices, framed windows, red tile roofs with dormers and chimneys; behind the tower the
# street runs on with its houses; the Zahringer fountain's painted bear in the street; people; the sett
# paving fraying out to grass and trees before the rim.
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
BA = TA + math.radians(38.0)                              # the street turned so the right-hand houses' fronts show
CB, SB = math.cos(BA), math.sin(BA)


def T(x, y):
    """The town's frame (metres) to tile units."""
    return (x * CB - y * SB) * S, (x * SB + y * CB) * S


def F(x, y):
    """Tile units to the town's frame (metres)."""
    X, Y = x / S, y / S
    return X * CB + Y * SB, -X * SB + Y * CB


XS = 11.0                                                 # the street's half width, façade to façade
TW, TY0, TY1, SH = 6.0, -4.0, 7.0, 27.0                    # the tower: half width, east and west faces, cornice
TYC = (TY0 + TY1) / 2
FOOT = []                                                 # (x0, y0, x1, y1) in the frame, kept clear


def in_foot(x, y, m):
    for x0, y0, x1, y1 in FOOT:
        if x0 - m < x < x1 + m and y0 - m < y < y1 + m:
            return True
    return False


class Setts:
    """The street's fine setts, fraying out to grass before the rim."""
    order = 5

    def __init__(self, land):
        self.i = land.mat(cavity(ashlar('ztSett', '#a19d94', '#77736c', '#958f86', 0.34, 0.3, S, rough=0.88), 0.02, 0.6))

    def shape(self, x, y, z):
        return z

    def paved(self, x, y):
        fx, fy = F(x, y)
        lim = 1.16 + 0.12 * nz(x, y, 2.2, 3.1) + 0.05 * nz(x, y, 9.0) + (0.12 if abs(fx) < XS else 0.0)   # the street's setts run on furthest
        return math.hypot(x, y) < min(lim, 1.36)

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
        'archStone': material('ztArch', '#c5c8b2', 0.8),
        'troof': material('ztTowerRoof', '#4a4441', 0.75, vary='#3f3a37', vary_scale=60.0, bump=0.5, bump_scale=800.0),
        'gold': material('ztGold', '#d6aa45', 0.3, metallic=0.85),
        'dial': material('ztDial', '#1f2a4d', 0.5),
        'astro': material('ztAstro', '#2c4f92', 0.5),
        'frame': material('ztFrame', '#cdbb93', 0.7),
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


# ------------------------------------------------------------------ the tower: its piers, the gate's vault, the shaft
AR, AS = 2.6, 5.2                                          # the gate's arch: radius, springing
ZS0 = AS + AR + 0.6                                        # where the shaft runs whole over the vault
for xa, xb in ((-TW, -AR), (AR, TW)):
    K.box('tower', xa, TY0, xb, TY1, -0.3, ZS0)
    K.band('tTrim', [(xa, TY0), (xb, TY0), (xb, TY1), (xa, TY1)], -0.3, 0.75, 0.16)
arc = [(AR * math.cos(math.pi * (1 - j / 16)), AS + AR * math.sin(math.pi * (1 - j / 16))) for j in range(17)]
K.prism_y('tower', TY0, TY1, arc + [(AR, ZS0), (-AR, ZS0)])
K.box('tower', -TW, TY0, TW, TY1, ZS0, SH)
tol = [(-TW, TY0), (TW, TY0), (TW, TY1), (-TW, TY1)]
K.string_course('tTrim', tol, 8.75, out=0.25, h=0.32)
K.string_course('tTrim', tol, 16.55, out=0.25, h=0.32)
K.cornice('tTrim', tol, SH, out=0.75, h=1.05)
for cx, cy, sx, sy in ((TW, TY0, 1, -1), (-TW, TY0, -1, -1), (TW, TY1, 1, 1), (-TW, TY1, -1, 1)):   # the quoins, long and short in turn
    for k in range(int((SH - 1.9) / 0.86)):
        a, b = (1.25, 0.7) if k % 2 == 0 else (0.7, 1.25)
        z0 = 0.8 + k * 0.86
        xs = sorted((cx - sx * a, cx + sx * 0.06))
        ys = sorted((cy - sy * b, cy + sy * 0.06))
        K.box('quoin', xs[0], ys[0], xs[1], ys[1], z0, z0 + 0.8)
for yf, nf in ((TY0, -1.0), (TY1, 1.0)):                   # the arch's ring of voussoirs, a keystone, the imposts
    for j in range(13):
        a0, a1 = math.pi * (1 - j / 13), math.pi * (1 - (j + 1) / 13)
        ri, ro = AR, AR + (0.75 if j == 6 else 0.6)
        pts = [(ri * math.cos(a0), AS + ri * math.sin(a0)), (ri * math.cos(a1), AS + ri * math.sin(a1)),
               (ro * math.cos(a1), AS + ro * math.sin(a1)), (ro * math.cos(a0), AS + ro * math.sin(a0))]
        if nf > 0:
            pts = [(-u, z) for u, z in pts][::-1]
        K.relief('archStone' if j % 2 == 0 else 'quoin', 0.0, yf, 0.0, nf, 0.0, 0.14 + (0.04 if j == 6 else 0.0), pts)
    for s in (-1.0, 1.0):
        strip('archStone', 0.0, yf, 0.0, nf, s * AR, s * (AR + 0.75), AS - 0.32, AS, 0.2)

# the astronomical clock over the arch, in its painted frame, the figure play's niche beside it
ZA = 12.4
strip('frame', 0.0, TY0, 0.0, -1.0, -3.0, 3.0, 9.3, 15.6, 0.06)
strip('astro', 0.0, TY0, 0.0, -1.0, -2.65, 2.65, 9.65, 15.25, 0.1)
disc('gold', 0.0, TY0, 0.0, -1.0, 0.0, ZA, 2.45, 0.13)
disc('astro', 0.0, TY0, 0.0, -1.0, 0.0, ZA, 2.22, 0.16)
disc('gold', 0.0, TY0, 0.0, -1.0, 0.35, ZA + 0.35, 1.45, 0.19)                # the zodiac ring, off its centre
disc('dial', 0.0, TY0, 0.0, -1.0, 0.35, ZA + 0.35, 1.22, 0.22)
disc('astro', 0.0, TY0, 0.0, -1.0, 0.0, ZA, 0.62, 0.25)
bar('gold', 0.0, TY0, 0.0, -1.0, 0.0, ZA, 1.5, ZA + 1.4, 0.16, 0.28)
disc('gold', 0.0, TY0, 0.0, -1.0, 1.15, ZA + 1.07, 0.3, 0.31, n=16)          # the sun on its hand
bar('gold', 0.0, TY0, 0.0, -1.0, 0.0, ZA, -1.2, ZA - 1.3, 0.12, 0.29)
disc('moon', 0.0, TY0, 0.0, -1.0, -0.95, ZA - 1.03, 0.24, 0.31, n=16)
for k in range(24):                                        # the hours round the rim
    a = 2 * math.pi * k / 24
    bar('dial', 0.0, TY0, 0.0, -1.0, 2.26 * math.cos(a), ZA + 2.26 * math.sin(a), 2.42 * math.cos(a), ZA + 2.42 * math.sin(a), 0.07, 0.15)
for s in (-1.0, 1.0):
    disc('gold', 0.0, TY0, 0.0, -1.0, s * 2.35, 14.85, 0.22, 0.14, n=12)
NX = -3.95                                                 # the figure play's arched niche, its bears, jester and rooster
K.window(NX, TY0, 10.2, 1.1, 3.2, 0.0, -1.0, shape='round', frame='frame', glass='shade', sill=True, bars=False, depth=0.3)
for k, (du, role) in enumerate(((-0.33, 'fig1'), (0.0, 'fig2'), (0.33, 'fig1'))):
    K.blob(role, NX + du, TY0 - 0.25, 10.75, 0.17, 1.7)
    K.blob('bear' if role == 'fig1' else 'gold', NX + du, TY0 - 0.25, 11.15, 0.13, 1.0)
K.blob('gold', NX, TY0 - 0.35, 14.05, 0.26, 1.1)
K.blob('gold', NX + 0.2, TY0 - 0.35, 14.3, 0.12, 1.0)
K.window(-NX, TY0, 10.4, 0.95, 2.2, 0.0, -1.0, shape='round', frame='tTrim', glass='glass', sill=True, bars=True, depth=0.3)

# the great clock, gilded, in its frame
ZG = 20.9
strip('frame', 0.0, TY0, 0.0, -1.0, -3.45, 3.45, 17.3, 24.6, 0.06)
disc('gold', 0.0, TY0, 0.0, -1.0, 0.0, ZG, 3.0, 0.12, n=36)
disc('dial', 0.0, TY0, 0.0, -1.0, 0.0, ZG, 2.7, 0.15, n=36)
for k in range(12):
    a = 2 * math.pi * k / 12
    bar('gold', 0.0, TY0, 0.0, -1.0, 2.05 * math.cos(a), ZG + 2.05 * math.sin(a), 2.5 * math.cos(a), ZG + 2.5 * math.sin(a), 0.2 if k % 3 else 0.32, 0.19)
bar('gold', 0.0, TY0, 0.0, -1.0, 0.0, ZG, 1.15, ZG + 1.05, 0.26, 0.23)
bar('gold', 0.0, TY0, 0.0, -1.0, 0.0, ZG, -0.35, ZG + 2.25, 0.18, 0.25)
disc('gold', 0.0, TY0, 0.0, -1.0, 0.0, ZG, 0.42, 0.27, n=16)
for s in (-1.0, 1.0):
    disc('gold', 0.0, TY0, 0.0, -1.0, s * 2.95, 24.0, 0.25, 0.1, n=12)
    K.window(s * 4.15, TY0, 24.85, 0.7, 0.8, 0.0, -1.0, frame='tTrim', glass='glass', sill=True, bars=True, depth=0.3)

# the side toward the camera: windows up the shaft and a second clock
for zw in (9.6, 13.2):
    for yy in (TYC - 2.6, TYC + 2.6):
        K.window(-TW, yy, zw, 0.85, 1.5, -1.0, 0.0, frame='tTrim', glass='glass', sill=True, bars=True, depth=0.3)
disc('gold', -TW, TYC, -1.0, 0.0, 0.0, ZG, 2.3, 0.12, n=32)
disc('dial', -TW, TYC, -1.0, 0.0, 0.0, ZG, 2.05, 0.15, n=32)
for k in range(12):
    a = 2 * math.pi * k / 12
    bar('gold', -TW, TYC, -1.0, 0.0, 1.55 * math.cos(a), ZG + 1.55 * math.sin(a), 1.9 * math.cos(a), ZG + 1.9 * math.sin(a), 0.16, 0.19)
bar('gold', -TW, TYC, -1.0, 0.0, 0.0, ZG, 0.85, ZG + 0.8, 0.2, 0.23)
bar('gold', -TW, TYC, -1.0, 0.0, 0.0, ZG, -0.3, ZG + 1.7, 0.14, 0.25)
for yy in (TYC - 2.6, TYC + 2.6):
    K.window(-TW, yy, 24.3, 0.8, 1.1, -1.0, 0.0, frame='tTrim', glass='glass', sill=True, bars=True, depth=0.3)
for zw in (9.6, 13.2, 19.0):
    K.window(TW, TYC, zw, 0.85, 1.5, 1.0, 0.0, frame='tTrim', glass='glass', sill=True, bars=True, depth=0.3)

# the steep roof, its dormers, the open belfry with its bell, the spire, ball and vane
RR = 9.6
K.hip('troof', -TW, TY0, TW, TY1, SH - 0.05, RR, over=0.55)
K.dormer(0.0, TY0 + 2.6, SH + 3.0, 1.4, 1.6, 0.0, -1.0, wall='tTrim', roof='troof', glass='glass', out=1.4)
K.dormer(-TW + 2.6, TYC, SH + 3.0, 1.4, 1.6, -1.0, 0.0, wall='tTrim', roof='troof', glass='glass', out=1.4)
K.dormer(TW - 2.6, TYC, SH + 3.0, 1.2, 1.4, 1.0, 0.0, wall='tTrim', roof='troof', glass='glass', out=1.4)
ZB = SH + RR - 0.6
K.box('tTrim', -1.85, TYC - 1.85, 1.85, TYC + 1.85, ZB, ZB + 0.6)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.box('tTrim', sx * 1.55 - 0.2, TYC + sy * 1.55 - 0.2, sx * 1.55 + 0.2, TYC + sy * 1.55 + 0.2, ZB + 0.6, ZB + 3.7)
K.box('tTrim', -1.95, TYC - 1.95, 1.95, TYC + 1.95, ZB + 3.7, ZB + 4.1)
lathe('ztBell', MATS['gold'], [(0.82 * S, 0.0), (0.78 * S, 0.14 * S), (0.5 * S, 0.62 * S), (0.44 * S, 1.05 * S), (0.2 * S, 1.2 * S), (0.0, 1.22 * S)],
      PL.p(0.0, TYC, ZB + 1.6), segs=28)
K.box('tTrim', -0.08, TYC - 0.08, 0.08, TYC + 0.08, ZB + 2.8, ZB + 3.7)
K.blob('gold', 1.0, TYC - 0.4, ZB + 1.6, 0.22, 2.2)                         # the gilded striker beside the bell
K.blob('gold', 1.0, TYC - 0.4, ZB + 2.25, 0.16, 1.0)
K.spire(0.0, TYC, ZB + 4.1, 1.9, 6.8, MATS['troof'], sides=8, finial='ball', finial_mat=MATS['gold'], name='ztSpire')
K.box('gold', -0.04, TYC - 0.04, 0.04, TYC + 0.04, ZB + 10.6, ZB + 12.2)
K.box('gold', 0.04, TYC - 0.02, 0.85, TYC + 0.02, ZB + 11.5, ZB + 12.05)
FOOT.append((-TW - 1.0, TY0 - 1.0, TW + 1.0, TY1 + 1.0))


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


def house(x0, x1, D, floors, wall, roof, lo_left, lo_right, end_left, end_right):
    """A Bern house in a row's frame: its front on the street at y = 0, D deep, the Lauben's arches at
    street level, its upper floors' framed windows, cornice, eaves to the street, dormers and chimneys.
    lo_left / lo_right: whether the neighbour there is lower (or missing), so its gable end shows;
    end_left / end_right: whether there is no neighbour, so that end wall gets its windows and mouldings."""
    w = x1 - x0
    xc = (x0 + x1) / 2
    h = AH + floors * FH + 0.45
    nb = 2 if w > 6.8 else 1
    bw = w / nb
    aw = bw - 1.0
    piece, zs = arcade_piece(bw, aw)
    for k in range(nb):                                    # the arcade's arches, their rings, the shops behind
        bc = x0 + (k + 0.5) * bw
        K.relief(wall, bc, 0.0, 0.0, -1.0, -0.9, 0.0, piece)
        K.relief('surr', bc, 0.0, 0.0, -1.0, 0.0, 0.08, ring_piece(aw, zs, 0.32))
        K.window(bc, 3.3, 0.35, min(2.4, aw - 0.6), 2.4, 0.0, -1.0, frame='door', glass='shop', sill=False, bars=True, depth=0.2)
    K.box(wall, x0, 3.3, x1, D, -0.3, AH)
    K.box(wall, x0, 0.0, x1, D, AH, h)
    strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, AH - 0.05, AH + 0.38, 0.22)          # the ledge over the arcade
    nw = max(2, int(w / 2.25))
    for f in range(floors):
        zf = AH + 0.75 + f * FH
        strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, zf - 0.32, zf - 0.12, 0.1)        # the sill course
        for k in range(nw):
            u = -w / 2 + (k + 0.5) * w / nw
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
    strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, h - 0.95, h - 0.6, 0.14)              # the cornice in three steps
    strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, h - 0.6, h - 0.3, 0.3)
    strip('surr', xc, 0.0, 0.0, -1.0, -w / 2, w / 2, h - 0.3, h + 0.02, 0.48)
    rise, of, ob, t = 0.45 * D, 1.35, 0.6, 0.26              # the roof, its deep eave over the street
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
    for k in range(nd):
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
    if rng.random() < 0.7:                                 # a cellar door on the pavement
        bc = x0 + (rng.randrange(nb) + 0.5) * bw
        K.prism_x('hatch', bc - 0.65, bc + 0.65, [(-1.9, -0.1), (0.0, -0.1), (0.0, 0.82), (-1.9, 0.14)])
        K.prism_x('surr', bc - 0.8, bc - 0.65, [(-1.95, -0.1), (0.0, -0.1), (0.0, 0.9), (-1.95, 0.2)])
        K.prism_x('surr', bc + 0.65, bc + 0.8, [(-1.95, -0.1), (0.0, -0.1), (0.0, 0.9), (-1.95, 0.2)])
    return h


def build_row(O, u, L, skip=None):
    """Plans and builds a row of houses along u from O, L long; skip: (s0, s1) along it left open."""
    plan, s = [], 0.0
    while s < L - 5.5:
        w = rng.uniform(6.2, 8.8)
        if skip and s + w > skip[0] and s < skip[1]:
            s = skip[1]
            plan.append(None)
            continue
        for D in (15.0, 13.0, 11.0):
            cs = [to_frame(O, u, lx, ly) for lx in (s, s + w) for ly in (-2.0, D + 0.8)]
            if all(math.hypot(px, py) < R_M - 3.2 for px, py in cs):
                plan.append((s, s + w, D, 3 if rng.random() < 0.55 else 4))
                break
        else:
            plan.append(None)
        s += w
    row_set(O, u)
    hs = []
    for k, p in enumerate(plan):
        if p is None:
            hs.append(None)
            continue
        hs.append(AH + p[3] * FH + 0.45 + 0.45 * p[2])         # its ridge
    n = 0
    for k, p in enumerate(plan):
        if p is None:
            continue
        hl = hs[k - 1] if k > 0 else None
        hr = hs[k + 1] if k + 1 < len(hs) else None
        wall = f'h{rng.randrange(3)}' if rng.random() < 0.78 else f'p{rng.randrange(2)}'
        house(p[0], p[1], p[2], p[3], wall, f'r{rng.randrange(3)}', hl is None or hl < hs[k], hr is None or hr < hs[k], hl is None, hr is None)
        a = to_frame(O, u, p[0], -2.0)
        b = to_frame(O, u, p[1], p[2] + 0.8)
        FOOT.append((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])))
        n += 1
    PL.set(0.0, 0.0, BA, ZC)
    return n


NR = build_row((XS, 36.0), (0.0, -1.0), 72.0)                  # the right-hand row, fronts to the camera
NL = build_row((-XS, -36.0), (0.0, 1.0), 72.0, skip=(0.0, 42.0))  # the left-hand row only beside and behind the tower, so the tower stands clear
print('ZYT houses right', NR, 'left', NL)

# ------------------------------------------------------------------ the Zahringer fountain in the street
FX, FY = 4.6, -19.0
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

for x, y in ((XS - 1.4, -9.0), (XS - 1.4, 9.5), (-XS + 1.4, 12.0), (-14.5, -9.0), (-21.0, -17.5)):   # lamps by the arcades and on the square
    K.lamp(x, y, 4.2, role='iron')

# ------------------------------------------------------------------ grass and trees beyond the town, people in the street
PL.set()


CLUMPS = ((-27.0, -19.0, 7.0), (-31.0, 13.0, 4.5), (30.0, -13.0, 5.5), (15.0, -31.0, 4.0))   # four separate groups (frame x, y, radius)


def trees(x, y):
    fx, fy = F(x, y)
    return max((rc - math.hypot(fx - cx, fy - cy)) / 2.5 for cx, cy, rc in CLUMPS) + 0.5 * nz(x, y, 3.0, 6.3)


def keep_off(x, y, r):
    fx, fy = F(x, y)
    return in_foot(fx, fy, r / S + 0.8) or (abs(fx) < XS - 0.5 and math.hypot(x, y) < 1.3) or SETTS.paved(x, y)


wood(land, trees, kind='broadleaf', size=0.05, density=2.2, cap=160, seed=29, gaps=0.1, colours=('#3f6a2c', '#4b7532', '#5a8238'), avoid=keep_off)
grass_drifts(land, None, size=0.026, density=1.0, cap=200, seed=33, colours=('#6f9a42', '#7fa44c', '#66903d'), avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = [(-1.0, -1.0), (1.2, 3.5), (7.5, -7.0), (8.4, -13.5), (-3.0, -11.0), (1.5, -15.5), (-6.5, -20.0), (8.0, -24.5),
         (-2.5, -27.0), (3.0, -30.0), (8.6, 3.0), (-8.5, 13.0), (2.0, 15.0), (-9.0, -6.5),
         (-15.5, -12.5), (-22.5, -7.0), (-18.0, -22.0), (-13.0, -25.5), (-25.0, -12.0)]
pts = []
for x, y in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.3:
        pts.append((X / S, Y / S, land.z(X, Y) / S))
K.people(pts, SC, seed=23)
K.build(MATS)
render('zytglogge')
