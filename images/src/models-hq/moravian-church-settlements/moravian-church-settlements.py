# The Moravian Church Settlements: Christiansfeld, Denmark, in the high-quality look (hq.py, parts.py,
# scenery.py). The planned town of the Moravian Brethren: the Church Hall, white, its tall round-arched
# windows in two rows under a red-tiled hipped roof with its bell lantern, on the square planted with
# lime trees; the long yellow-brick Brethren's and Sisters' Houses either side; Lindegade with its houses
# of yellow brick and white plaster under red tiles, the lime avenues; God's Acre, the burial ground,
# its flat white stones laid in even rows in the grass between avenues of limes; gardens and orchards.
# Run: blender -b --factory-startup -P moravian-church-settlements.py -- moravian-church-settlements-1024.png 1024 moravian-church-settlements.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1773)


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


PL = HPlan(0.0115)
S = PL.S
K = Kit(PL)
PLB = HPlan(S * 1.5)                                      # the Church Hall, drawn larger so it leads
KB = Kit(PLB)
TA = -math.pi / 4                                         # the town's grid turned square to the camera
R2 = math.sqrt(0.5)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


def T(u, v):
    """The town's own axes (u across the picture, v back from the camera; tile units) to tile metres."""
    return R2 * (u + v) / S, R2 * (v - u) / S


def UV(x, y):
    """Tile units to the town's axes."""
    return R2 * (x - y), R2 * (x + y)


LINDE = (-0.66, -0.58)                                    # Lindegade, the main street (v from, to)
BACK = (0.58, 0.62)                                       # the street behind
LANE_U = 0.39                                             # the two lanes between them, at u = ±0.39
SQ = (-0.33, 0.33, -0.52, -0.08)                            # the square's lawn: u0, u1, v0, v1
FORE = (-0.33, 0.33, -0.08, 0.13)                           # the gravel before the Church Hall
GA = (-0.95, -0.12, -1.15, -0.74)                         # God's Acre
FOOT = []                                                 # (u0, u1, v0, v1) kept clear, town units


def in_foot(u, v, m):
    return any(u0 - m < u < u1 + m and v0 - m < v < v1 + m for u0, u1, v0, v1 in FOOT)


class Town:
    """The streets' setts, the gravel walks, the trodden forecourt."""
    order = 0

    def __init__(self, land):
        self.i_sett = land.mat(material('mcSett', '#9a958b', 0.9, vary='#8f8a80', vary_scale=90.0, bump=0.4, bump_scale=700.0))
        self.i_gravel = land.mat(material('mcGravel', '#d2c6a6', 0.95, vary='#c8bc9c', vary_scale=60.0, bump=0.3, bump_scale=600.0))

    def shape(self, x, y, z):
        return z

    def street(self, u, v):
        if LINDE[0] < v < LINDE[1] or BACK[0] < v < BACK[1]:
            return True
        return abs(abs(u) - LANE_U) < 0.018 and LINDE[0] < v < BACK[1]

    def walk(self, u, v):
        if FORE[0] < u < FORE[1] and FORE[2] < v < FORE[3]:
            return True
        if SQ[0] - 0.02 < u < SQ[1] + 0.02 and SQ[2] - 0.02 < v < SQ[3] + 0.02:
            inner = SQ[0] + 0.006 < u < SQ[1] - 0.006 and SQ[2] + 0.006 < v < SQ[3] - 0.006
            return not inner or abs(u) < 0.014 or abs(v - (SQ[2] + SQ[3]) / 2) < 0.012
        if GA[0] < u < GA[1] and GA[2] < v < GA[3]:
            return abs(u - (GA[0] + GA[1]) / 2) < 0.014 or u < GA[0] + 0.012 or u > GA[1] - 0.012 or v > GA[3] - 0.012 or v < GA[2] + 0.012
        return False

    def pick(self, z, nzv, x, y):
        u, v = UV(x, y)
        if self.street(u, v):
            return self.i_sett
        if self.walk(u, v):
            return self.i_gravel
        return None

    def clear(self, x, y, r):
        u, v = UV(x, y)
        return not (self.street(u, v) or self.walk(u, v) or in_foot(u, v, r))

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.0015 * nz(x, y, 1.3) + 0.0008 * nz(x, y, 6.0), grass=('#7aa04a', '#86a952'), earth='#7aa04a', cut='#7aa04a')
land.add(Town(land))


def gz(X, Y):
    return land.z(X * S, Y * S) / S


def frame(u, v, kit_plan=PL):
    X, Y = T(u, v)
    if kit_plan is PL:
        PL.set(X, Y, TA, gz(X, Y))
    else:
        f = S / kit_plan.S
        kit_plan.set(X * f, Y * f, TA, gz(X, Y) * f)


# ------------------------------------------------------------------ the Church Hall, big on its square
CU, CV = 0.0, 0.3
frame(CU, CV, PLB)
HW, HD, HH = 18.0, 10.0, 11.0
outline = [(-HW, -HD), (HW, -HD), (HW, HD), (-HW, HD)]
KB.box('plaster', -HW, -HD, HW, HD, -0.3, HH)
KB.plinth('socle', outline, h=0.9, out=0.25)
KB.cornice('trim', outline, HH, out=0.7, h=1.0)
KB.row('trim', -16.0, -HD, 16.0, -HD, 8, 1.2, 2.3, 4.4, 'round', 0.14)            # the lower windows, framed
KB.row('glass', -16.0, -HD, 16.0, -HD, 8, 1.4, 1.8, 4.0, 'round', 0.24)
KB.row('trim', -16.0, -HD, 16.0, -HD, 8, 6.6, 2.3, 3.4, 'round', 0.14)            # the upper windows
KB.row('glass', -16.0, -HD, 16.0, -HD, 8, 6.8, 1.8, 3.0, 'round', 0.24)
KB.box('trim', -2.6, -HD - 0.6, 2.6, -HD + 0.2, -0.3, 5.6)                         # the doorway's frame
KB.opening('door', 0.0, -HD - 0.6, 0.0, 2.4, 4.2, 0.0, -1.0, 'round', 0.3)
KB.pediment(-2.9, -HD - 0.6, 2.9, -HD - 0.6, 5.6, 1.4, out=0.4, role='trim', fill='trim')
KB.hip('roof', -HW, -HD, HW, HD, HH, 8.6, over=0.6)
KB.box('plaster', -1.7, -1.7, 1.7, 1.7, 17.0, 22.0)                                # the bell lantern on the ridge
KB.cornice('trim', [(-1.7, -1.7), (1.7, -1.7), (1.7, 1.7), (-1.7, 1.7)], 22.0, out=0.35, h=0.5)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    KB.opening('dark', nx * 1.7, ny * 1.7, 19.4, 1.0, 1.9, nx, ny, 'round', 0.2)
cap = material('mcCopper', '#5f8f7a', 0.6, vary='#56836f', vary_scale=40.0)
gold = material('mcGold', '#c9a54a', 0.35, metallic=0.8)
KB.dome(0.0, 0.0, 22.0, 1.9, 2.2, mat=cap, finial='ball', finial_mat=gold, name='mcLantern')
PLB.set()
FOOT.append((CU - 0.33, CU + 0.33, CV - 0.18, CV + 0.18))

# ------------------------------------------------------------------ the Brethren's House and the Sisters' House
for su in (-1.0, 1.0):
    U, V = su * 0.75, 0.02
    frame(U, V)
    K.house(-24.0, -6.5, 24.0, 6.5, 10.2, 'brick', roof='roof', trim='trim', front=(0.0, -1.0), roof_kind='hip', door='door',
            storey=3.2, glass='glass')
    K.pediment(-5.0, -6.5, 5.0, -6.5, 10.2, 2.8, out=0.5, role='trim', fill='brick')
    for dx in (-19.0, -13.0, -7.0, 7.0, 13.0, 19.0):
        K.dormer(dx, -4.4, 11.6, 1.5, 1.5, 0.0, -1.0, wall='trim', roof='roof', glass='glass')
    PL.set()
    FOOT.append((U - 0.285, U + 0.285, V - 0.08, V + 0.08))


# ------------------------------------------------------------------ the houses, their fronts to the camera
def town_row(u0, u1, v_front, seed, deep=10.0):
    hr = random.Random(seed)
    u = u0
    while True:
        w = hr.choice((13.0, 15.0, 16.0, 18.0, 20.0))
        uw = w * S
        if u + uw > u1:
            break
        um = u + uw / 2
        corners = [(um - uw / 2, v_front), (um + uw / 2, v_front), (um - uw / 2, v_front + deep * S), (um + uw / 2, v_front + deep * S)]
        if all(math.hypot(*T(cu, cv)) * S < 1.42 for cu, cv in corners):
            floors = hr.choice((2, 2, 2, 3))
            wall = hr.choice(('brick', 'brick', 'brick', 'plaster', 'ochre'))
            frame(um, v_front + deep * S / 2)
            K.house(-w / 2, -deep / 2, w / 2, deep / 2, 0.6 + floors * 3.1, wall, roof='roof', trim='trim', front=(0.0, -1.0),
                    roof_kind='gable', door='door', storey=3.1, glass='glass')
            if hr.random() < 0.4:
                K.chimney(hr.uniform(-w / 3, w / 3), 0.6, 0.6 + floors * 3.1, 4.2, 0.8, 'brickDark', 'trim')
            PL.set()
            FOOT.append((um - uw / 2, um + uw / 2, v_front, v_front + deep * S))
        u += uw + hr.choice((0.0, 0.0, 0.6, 1.2)) * S


town_row(-1.3, -0.42, -0.555, 1)                         # Lindegade, the side away from the camera
town_row(0.42, 1.3, -0.555, 2)
town_row(0.05, 1.1, -0.98, 3)                            # Lindegade's near side, past God's Acre
town_row(-1.2, -0.42, 0.665, 4)                          # the street behind
town_row(0.42, 1.2, 0.665, 5)
town_row(-0.36, 0.36, 0.665, 6)


# ------------------------------------------------------------------ the limes: avenues and rows
def lime(u, v, r=4.2):
    X, Y = T(u, v)
    if math.hypot(X, Y) * S + r * S > 1.42 or not land.clear(X * S, Y * S, 0.4 * r * S):
        return False
    z = gz(X, Y)
    role = 'lime' if rng.random() < 0.6 else 'lime2'
    K.blob(role, X, Y, z + 3.0 + r, r, 0.9)
    for k in range(3):
        a = rng.uniform(0.0, 2 * math.pi)
        K.blob(role, X + 0.55 * r * math.cos(a), Y + 0.55 * r * math.sin(a), z + 2.6 + r * rng.uniform(0.7, 1.0), r * rng.uniform(0.5, 0.65), 0.9)
    K.box('trunk', X - 0.3, Y - 0.3, X + 0.3, Y + 0.3, z - 0.2, z + 3.6)
    land.occupy(X * S, Y * S, r * S)
    return True


for v in (SQ[2] + 0.06, SQ[3] - 0.06):                    # the square's two rows
    for k in range(8):
        lime(-0.27 + 0.54 * k / 7, v, 3.6)
for k in range(30):                                        # Lindegade's avenue, on the near side
    lime(-1.3 + 2.6 * k / 29, LINDE[0] - 0.045, 4.0)
gm = (GA[0] + GA[1]) / 2
for k in range(9):                                         # God's Acre: the avenue down its middle and round it
    v = GA[2] + 0.04 + (GA[3] - GA[2] - 0.08) * k / 8
    lime(gm - 0.04, v, 3.4)
    lime(gm + 0.04, v, 3.4)
for k in range(14):
    u = GA[0] + 0.03 + (GA[1] - GA[0] - 0.06) * k / 13
    lime(u, GA[3] - 0.03, 3.4)
    lime(u, GA[2] + 0.03, 3.4)
for k in range(7):
    v = GA[2] + 0.04 + (GA[3] - GA[2] - 0.08) * k / 6
    lime(GA[0] + 0.03, v, 3.4)
    lime(GA[1] - 0.03, v, 3.4)

# ------------------------------------------------------------------ God's Acre: the flat stones in even rows, grass between
STONES = 0
row_v = GA[2] + 0.07
while row_v < GA[3] - 0.07:
    for side in (-1.0, 1.0):
        u = gm + side * 0.085
        while (u < GA[1] - 0.06) if side > 0 else (u > GA[0] + 0.06):
            X, Y = T(u, row_v)
            if math.hypot(X, Y) * S < 1.36:
                frame(u, row_v)
                K.box('stone', -0.9, -1.25, 0.9, 1.25, -0.1, 0.32)
                PL.set()
                STONES += 1
            u += side * 3.4 * S
    row_v += 5.2 * S
FOOT.append((GA[0], GA[1], GA[2], GA[3]))
print('CHRISTIANSFELD stones', STONES)

land.build()

# ------------------------------------------------------------------ gardens and orchards behind the houses, hedges in front
wood(land, lambda x, y: 4.0 * (UV(x, y)[1] - 0.8), kind='broadleaf', size=0.04, density=1.4, cap=160, seed=21, gaps=0.2,
     colours=('#4f7a34', '#5e8a3c', '#6a9442'))
def gardens(x, y):                                         # the gardens behind the houses either side of the church
    u, v = UV(x, y)
    return 1.0 if abs(u) > 0.43 and -0.42 < v < 0.56 else -1.0


wood(land, gardens, kind='broadleaf', size=0.04, density=1.3, cap=220, seed=25, gaps=0.25, colours=('#4f7a34', '#5e8a3c', '#6a9442'))
wood(land, lambda x, y: 4.0 * (-0.74 - UV(x, y)[1]) if UV(x, y)[0] > 0.0 else -1.0, kind='broadleaf', size=0.034, density=1.3, cap=60,
     seed=23, gaps=0.2, colours=('#4f7a34', '#5e8a3c', '#6a9442'))
def lawn_kept(x, y, r):
    u, v = UV(x, y)
    return (GA[0] < u < GA[1] and GA[2] < v < GA[3]) or (SQ[0] < u < SQ[1] and SQ[2] < v < SQ[3])


grass_drifts(land, None, size=0.02, density=0.8, cap=200, seed=31, colours=('#6f9a43', '#7fa34a', '#628f3c'), avoid=lawn_kept)

SC = PL.people_scale(exaggerate=1.5)
spots = []
for k in range(14):
    u, v = rng.uniform(-1.0, 1.0), rng.uniform(*LINDE)
    spots.append(T(u, v))
for k in range(4):                                         # on the forecourt, and walking the square's middle path
    spots.append(T(rng.uniform(-0.35, 0.35), rng.uniform(FORE[2] + 0.01, FORE[3] - 0.03)))
    spots.append(T(rng.uniform(-0.01, 0.01), rng.uniform(SQ[2], SQ[3])))
for k in range(3):
    spots.append(T(gm + rng.uniform(-0.01, 0.01), rng.uniform(GA[2] + 0.05, GA[3] - 0.05)))
K.people([(X, Y, gz(X, Y)) for X, Y in spots], SC, seed=19)

MATS = {'plaster': material('mcPlaster', '#f3efe6', 0.9, vary='#ebe6dc', vary_scale=30.0),
        'socle': material('mcSocle', '#c9c4ba', 0.9),
        'trim': material('mcTrim', '#f6f3ec', 0.8),
        'brick': cavity(material('mcBrick', '#d9b86a', 0.9, vary='#cdab5e', vary_scale=40.0, bump=0.3, bump_scale=600.0), 0.02, 0.6),
        'brickDark': material('mcBrickDark', '#b8955a', 0.9),
        'ochre': material('mcOchre', '#e3c88a', 0.9, vary='#d9bd7e', vary_scale=30.0),
        'roof': material('mcRoof', '#a65a3e', 0.85, vary='#984f36', vary_scale=50.0, bump=0.3, bump_scale=500.0),
        'door': material('mcDoor', '#3f5a4a', 0.7),
        'glass': material('mcGlass', '#3b4650', 0.25),
        'dark': material('mcDark', '#2b2723', 0.9),
        'stone': material('mcStone', '#efede6', 0.8),
        'lime': material('mcLime', '#5f8a3a', 0.9, vary='#567f34', vary_scale=30.0),
        'lime2': material('mcLime2', '#6a9442', 0.9, vary='#60893b', vary_scale=30.0),
        'trunk': material('mcTrunk', '#5a4634', 0.9)}
K.build(MATS)
KB.build(MATS, name='hall')
render('moravian-church-settlements')
