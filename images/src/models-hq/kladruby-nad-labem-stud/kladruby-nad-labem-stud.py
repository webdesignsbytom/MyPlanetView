# Kladruby nad Labem Stud, Czech Republic, in the high-quality look (hq.py, parts.py, scenery.py): the
# imperial stud on the Elbe where the grey and the black Kladruber carriage horses have been bred since
# 1579. The white baroque château with its middle risalit and pediment and the clock turret on its roof,
# its two long white stable wings reaching forward round the courtyard, their gables to the front; the
# church's tower beside it; in the courtyard a coach and four greys; before it the fenced paddocks, the
# greys in one and the blacks in the other; oaks and woods round about.
# Run: blender -b --factory-startup -P kladruby-nad-labem-stud.py -- kladruby-nad-labem-stud-1024.png 1024 kladruby-nad-labem-stud.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1579)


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


PL = HPlan(0.027)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.pi / 4                                         # the frame whose x runs across the picture, -y toward the camera
BA = TA + math.radians(12.0)                              # the stud's: the courtyard open toward the camera, turned a little
CB, SB = math.cos(BA), math.sin(BA)


def T(x, y):
    """The stud's frame (metres) to tile units."""
    return (x * CB - y * SB) * S, (x * SB + y * CB) * S


def F(x, y):
    """Tile units to the stud's frame (metres)."""
    X, Y = x / S, y / S
    return X * CB + Y * SB, -X * SB + Y * CB


CY0 = 20.0                                                # the château's centre
CW, CD, CH = 23.0, 7.0, 11.0                              # its half length, half depth, eaves
WX0, WX1, WY0, WY1, WH = 22.0, 33.0, -24.0, 13.0, 6.8     # the stable wings (x mirrored), their eaves
PY0, PY1, PX0, PX1 = -44.0, -29.0, 4.5, 23.0              # the paddocks (x mirrored)
FOOT = []                                                 # (x0, y0, x1, y1) in the frame, kept clear


def in_foot(x, y, m):
    for x0, y0, x1, y1 in FOOT:
        if x0 - m < x < x1 + m and y0 - m < y < y1 + m:
            return True
    return False


class Ground:
    """The courtyard's gravel and the drive out between the paddocks, fading before the rim."""
    order = 0

    def __init__(self, land):
        self.i_gravel = land.mat(material('klGravel', '#d6cdb4', 0.95, vary='#ccc3a9', vary_scale=60.0, bump=0.3, bump_scale=600.0))

    def shape(self, x, y, z):
        return z

    def gravel(self, x, y):
        if math.hypot(x, y) > 1.32 + 0.05 * nz(x, y, 9.0):
            return False
        fx, fy = F(x, y)
        if abs(fx) < WX0 and WY0 - 2.5 < fy < CY0 - CD:
            return True
        return abs(fx) < 2.6 and fy < WY0

    def pick(self, z, nzv, x, y):
        return self.i_gravel if self.gravel(x, y) else None

    def clear(self, x, y, r):
        fx, fy = F(x, y)
        return not (self.gravel(x, y) or in_foot(fx, fy, r / S))

    def dress(self):
        pass


MATS = {'white': cavity(material('klWhite', '#eee9dd', 0.85, vary='#e6e0d2', vary_scale=40.0, bump=0.2, bump_scale=600.0), 0.02, 0.6),
        'trim': material('klTrim', '#d8cfbb', 0.8),
        'ochre': material('klOchre', '#e2cf9c', 0.85),
        'roof': material('klRoof', '#8c5644', 0.7, vary='#7f4d3d', vary_scale=60.0, bump=0.5, bump_scale=700.0),
        'glass': material('klGlass', '#3d4850', 0.25),
        'dark': material('klDark', '#2b2825', 0.9),
        'grey': material('klGrey', '#ebe9e3', 0.7),
        'greyDark': material('klGreyDark', '#a9a59c', 0.75),
        'black': material('klBlack', '#2a2827', 0.5),
        'hoof': material('klHoof', '#3a3633', 0.8),
        'coach': material('klCoach', '#263028', 0.4, coat=0.4),
        'wheel': material('klWheel', '#e0c060', 0.6),
        'rail': material('klRail', '#f2efe7', 0.7),
        'oak': material('klOak', '#4d7a32', 0.9, vary='#456f2d', vary_scale=30.0),
        'oak2': material('klOak2', '#5a8738', 0.9, vary='#517d33', vary_scale=30.0),
        'trunk': material('klTrunk', '#5a4634', 0.9)}
COPPER = material('klCopper', '#6f9a86', 0.5, metallic=0.3)
GOLD = material('klGold', '#c9a64a', 0.35, metallic=0.8)

land = Land(base=lambda x, y: 0.0010 * nz(x, y, 1.3) + 0.0005 * nz(x, y, 6.0), grass=('#82a64c', '#8cae54'), earth='#82a64c', cut='#82a64c')
GROUND = Ground(land)
land.add(GROUND)
ZC = land.z(0.0, 0.0) / S
PL.set(0.0, 0.0, BA, ZC)


def windows_on(x0, y0, x1, y1, nx, ny, floors, fh, z0, n, w, h, shape='rect', skip=None):
    L = math.hypot(x1 - x0, y1 - y0)
    for f in range(floors):
        for k in range(n):
            t = (k + 0.5) / n
            if skip is not None and f == 0 and abs(L * t - skip[0]) < skip[1]:
                continue
            K.window(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + f * fh, w, h, nx, ny, shape=shape, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)


# ------------------------------------------------------------------ the château
yF, yB = CY0 - CD, CY0 + CD
K.box('white', -CW, yF, CW, yB, -0.3, CH)
ol = [(-CW, yF), (CW, yF), (CW, yB), (-CW, yB)]
K.plinth('ochre', ol, h=0.9, out=0.2)
K.cornice('trim', ol, CH, out=0.6, h=0.8)
K.band('trim', ol, 5.3, 5.6, 0.15)
windows_on(-CW, yF, CW, yF, 0.0, -1.0, 2, 4.8, 1.6, 13, 1.3, 2.4, skip=(CW, 2.0))
windows_on(-CW, yB, -CW, yF, -1.0, 0.0, 2, 4.8, 1.6, 4, 1.3, 2.4)
windows_on(CW, yF, CW, yB, 1.0, 0.0, 2, 4.8, 1.6, 4, 1.3, 2.4)
K.box('white', -6.5, yF - 0.9, 6.5, yF + 0.2, -0.3, CH + 0.3)                  # the middle risalit, its pediment and door
K.band('trim', [(-6.5, yF - 0.9), (6.5, yF - 0.9), (6.5, yF + 0.2), (-6.5, yF + 0.2)], CH - 0.5, CH + 0.3, 0.4)
K.prism_y('white', yF - 0.9, yF + 0.2, [(-6.6, CH + 0.25), (6.6, CH + 0.25), (0.0, CH + 3.4)])
K.pediment(-6.7, yF - 0.9, 6.7, yF - 0.9, CH + 0.3, 3.1, out=0.45, role='trim', fill='white')
K.opening('dark', 0.0, yF - 0.9, CH + 1.2, 1.3, 1.3, 0.0, -1.0, 'round', 0.2)
K.opening('dark', 0.0, yF - 0.9, 0.0, 2.4, 3.8, 0.0, -1.0, 'round', 0.3)
for xs in (-6.5, -2.2, 2.2, 6.5):                                            # its pilasters
    K.box('trim', xs - 0.4, yF - 1.1, xs + 0.4, yF - 0.8, 0.6, CH - 0.5)
K.hip('roof', -CW, yF, CW, yB, CH, 6.6, over=0.7)
for xd in (-17.0, -11.0, 11.0, 17.0):
    K.dormer(xd, yF + 2.0, CH + 1.2, 1.3, 1.5, 0.0, -1.0, wall='white', roof='roof', glass='glass')
K.box('white', -1.9, CY0 - 1.9, 1.9, CY0 + 1.9, CH + 4.0, CH + 8.6)                 # the clock turret on the ridge
K.cornice('trim', [(-1.9, CY0 - 1.9), (1.9, CY0 - 1.9), (1.9, CY0 + 1.9), (-1.9, CY0 + 1.9)], CH + 8.6, out=0.35, h=0.5)
K.opening('dark', 0.0, CY0 - 1.9, CH + 6.0, 1.5, 1.5, 0.0, -1.0, 'round', 0.2)
K.opening('dark', -1.9, CY0, CH + 6.0, 1.5, 1.5, -1.0, 0.0, 'round', 0.2)
K.dome(0.0, CY0, CH + 8.6, 2.0, 3.2, mat=COPPER, finial='ball', finial_mat=GOLD, name='klTurret')
FOOT.append((-CW - 1.5, yF - 2.0, CW + 1.5, yB + 1.5))


# ------------------------------------------------------------------ the stable wings, their gables to the front
def gable_roof_y(y0, y1, x0, x1, h, rise, over=0.7, t=0.35):
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.prism_y('white', y0, y1, [(xc - hw, h - 0.05), (xc + hw, h - 0.05), (xc, h + rise - 0.25)])
    e = hw + over
    drop = rise * over / hw
    K.prism_y('roof', y0 - over, y1 + over, [(xc - e, h - drop), (xc, h + rise), (xc + e, h - drop), (xc + e, h - drop + t), (xc, h + rise + t), (xc - e, h - drop + t)])


for sx in (-1.0, 1.0):
    x0, x1 = sorted((sx * WX0, sx * WX1))
    K.box('white', x0, WY0, x1, WY1, -0.3, WH)
    wl = [(x0, WY0), (x1, WY0), (x1, WY1), (x0, WY1)]
    K.plinth('ochre', wl, h=0.7, out=0.15)
    K.band('trim', wl, WH - 0.5, WH, 0.35)
    xin, xout = (x1, x0) if sx < 0 else (x0, x1)
    windows_on(xin, WY0, xin, WY1, -sx, 0.0, 1, 0.0, 2.0, 9, 1.2, 2.3, shape='round', skip=(18.5, 2.0))
    windows_on(xout, WY1, xout, WY0, sx, 0.0, 1, 0.0, 2.0, 9, 1.2, 2.3, shape='round')
    K.opening('dark', xin, (WY0 + WY1) / 2, 0.0, 2.8, 4.0, -sx, 0.0, 'round', 0.3)   # the stable door to the courtyard
    gable_roof_y(WY0, WY1, x0, x1, WH, 4.4)
    xc = (x0 + x1) / 2
    K.pediment(x0 - 0.1, WY0, x1 + 0.1, WY0, WH, 4.2, out=0.35, role='trim', fill='white')
    K.opening('dark', xc, WY0, 0.0, 2.6, 3.6, 0.0, -1.0, 'round', 0.3)              # the gable end: its door and oculus
    K.opening('dark', xc, WY0, WH + 1.0, 1.2, 1.2, 0.0, -1.0, 'round', 0.2)
    for xw in (xc - 3.3, xc + 3.3):
        K.window(xw, WY0, 2.0, 1.2, 2.3, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
    FOOT.append((x0 - 1.5, WY0 - 1.5, x1 + 1.5, WY1))

# ------------------------------------------------------------------ the church of St Wenceslas and Leopold, its tower
NX0, NX1, NY0, NY1 = -45.0, -37.0, 4.0, 19.0
K.box('white', NX0, NY0, NX1, NY1, -0.3, 8.0)
nl = [(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)]
K.plinth('ochre', nl, h=0.7, out=0.15)
K.cornice('trim', nl, 8.0, out=0.45, h=0.6)
windows_on(NX1, NY0, NX1, NY1, 1.0, 0.0, 1, 0.0, 2.4, 3, 1.3, 3.2, shape='round')
windows_on(NX0, NY1, NX0, NY0, -1.0, 0.0, 1, 0.0, 2.4, 3, 1.3, 3.2, shape='round')
gable_roof_y(NY0, NY1, NX0, NX1, 8.0, 4.0)
TX0, TX1, TY0, TY1 = -43.4, -38.6, -0.6, 4.2
K.box('white', TX0, TY0, TX1, TY1, -0.3, 16.0)
tl = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.plinth('ochre', tl, h=0.7, out=0.15)
K.band('trim', tl, 8.0, 8.3, 0.15)
K.cornice('trim', tl, 16.0, out=0.4, h=0.6)
K.opening('dark', (TX0 + TX1) / 2, TY0, 0.0, 1.6, 2.8, 0.0, -1.0, 'round', 0.3)
for nx, ny, xx, yy in ((0.0, -1.0, (TX0 + TX1) / 2, TY0), (-1.0, 0.0, TX0, (TY0 + TY1) / 2), (1.0, 0.0, TX1, (TY0 + TY1) / 2)):
    K.opening('dark', xx, yy, 12.0, 1.1, 2.2, nx, ny, 'round', 0.2)
K.dome((TX0 + TX1) / 2, (TY0 + TY1) / 2, 16.0, 2.3, 3.4, mat=COPPER, finial='ball', finial_mat=GOLD, name='klBell')
FOOT.append((NX0 - 1.5, TY0 - 1.5, NX1 + 1.5, NY1 + 1.5))
print('KLADRUBY reach', round(max(math.hypot(*T(x, y)) for x, y in ((-CW, yB), (CW, yB), (-WX1, WY0), (WX1, WY0), (NX0, NY1), (NX0, TY0), (-PX1, PY0), (PX1, PY0))), 3))


# ------------------------------------------------------------------ the horses
def horse(x, y, a, c=1.5, coat='grey'):
    """A carriage horse (frame metres, facing a), grey or black."""
    X, Y = T(x, y)
    PL.set(X / S, Y / S, BA + a, land.z(X, Y) / S)
    leg = 'greyDark' if coat == 'grey' else coat
    K.blob(coat, -0.5 * c, 0.0, 1.35 * c, 0.5 * c, 0.78)
    K.blob(coat, 0.35 * c, 0.0, 1.4 * c, 0.54 * c, 0.78)
    K.blob(coat, 0.95 * c, 0.0, 1.85 * c, 0.3 * c, 1.0)
    K.blob(coat, 1.22 * c, 0.0, 2.2 * c, 0.25 * c, 0.9)
    K.blob(coat, 1.45 * c, 0.0, 2.0 * c, 0.17 * c, 1.0)
    for lx in (-0.68, 0.55):
        for ly in (-0.19, 0.19):
            K.box(leg, (lx - 0.08) * c, (ly - 0.08) * c, (lx + 0.08) * c, (ly + 0.08) * c, 0.12 * c, 1.0 * c)
            K.box('hoof', (lx - 0.09) * c, (ly - 0.09) * c, (lx + 0.09) * c, (ly + 0.09) * c, -0.1, 0.14 * c)
    K.box(leg, -1.05 * c, -0.06 * c, -0.92 * c, 0.06 * c, 0.6 * c, 1.35 * c)
    PL.set(0.0, 0.0, BA, ZC)


def paddock(x0, x1, coat, n, seed):
    """A paddock's white rails, and n horses grazing loose in it."""
    if x0 > x1:
        x0, x1 = x1, x0
    corners = [(x0, PY0), (x1, PY0), (x1, PY1), (x0, PY1)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        L = math.hypot(bx - ax, by - ay)
        m = max(1, int(L / 3.0))
        for k in range(m + 1):
            px, py = ax + (bx - ax) * k / m, ay + (by - ay) * k / m
            K.box('rail', px - 0.15, py - 0.15, px + 0.15, py + 0.15, -0.2, 1.55)
        for zr in (0.7, 1.3):
            K.box('rail', min(ax, bx) - 0.08, min(ay, by) - 0.08, max(ax, bx) + 0.08, max(ay, by) + 0.08, zr, zr + 0.16)
    hr = random.Random(seed)
    got = []
    tries = 0
    while len(got) < n and tries < 4000:
        tries += 1
        x, y = hr.uniform(x0 + 2.5, x1 - 2.5), hr.uniform(PY0 + 2.5, PY1 - 2.5)
        if math.hypot(*T(x, y)) > 1.3 or any(math.hypot(x - ox, y - oy) < 4.2 for ox, oy in got):
            continue
        got.append((x, y))
        horse(x, y, hr.uniform(0.0, 2 * math.pi), 1.5, coat)
    FOOT.append((x0 - 0.5, PY0 - 0.5, x1 + 0.5, PY1 + 0.5))
    return len(got)


print('KLADRUBY greys', paddock(-PX1, -PX0, 'grey', 9, 3), 'blacks', paddock(PX0, PX1, 'black', 8, 4))

# a coach and four greys in the courtyard, coming out toward the paddocks
CX, CYc = -7.0, -4.0
K.box('coach', CX - 0.95, CYc, CX + 0.95, CYc + 3.6, 1.1, 2.9)
K.box('coach', CX - 1.1, CYc - 0.15, CX + 1.1, CYc + 3.75, 2.9, 3.15)
for yy, zz in ((CYc + 0.8, 1.6), (CYc + 2.6, 1.6)):
    for sx in (-1.0, 1.0):
        K.box('glass', CX + sx * 0.97 - 0.02, yy - 0.45, CX + sx * 0.97 + 0.02, yy + 0.45, zz + 0.2, zz + 1.0)
K.box('coach', CX - 0.8, CYc - 1.4, CX + 0.8, CYc, 1.6, 2.2)                    # the coachman's box
for wy, wr in ((CYc - 0.7, 0.65), (CYc + 3.0, 0.85)):
    for sx in (-1.0, 1.0):
        K.prism_x('wheel', CX + sx * 1.05 - 0.09, CX + sx * 1.05 + 0.09, [(wy + wr * math.cos(2 * math.pi * k / 14), wr + wr * math.sin(2 * math.pi * k / 14)) for k in range(14)])
for k, (dx, dy) in enumerate(((-0.75, -4.6), (0.75, -4.6), (-0.75, -8.4), (0.75, -8.4))):
    horse(CX + dx, CYc + dy, -math.pi / 2, 1.3, 'grey')
FOOT.append((CX - 2.0, CYc - 11.0, CX + 2.0, CYc + 4.5))

land.build()


# ------------------------------------------------------------------ oaks and woods round about, grass by the rim, people
def oak(x, y, r=4.2):
    X, Y = T(x, y)
    if math.hypot(X, Y) + r * S > 1.38:
        return
    Xm, Ym = X / S, Y / S
    z = land.z(X, Y) / S
    PL.set()
    role = 'oak' if rng.random() < 0.6 else 'oak2'
    zc = z + 3.2 + 0.85 * r
    K.blob(role, Xm, Ym, zc, r, 0.85)
    a0 = rng.uniform(0.0, 2 * math.pi)
    for k in range(4):
        a = a0 + 1.6 * k
        K.blob(role, Xm + 0.55 * r * math.cos(a), Ym + 0.55 * r * math.sin(a), zc - 0.25 * r, r * 0.6, 0.85)
    K.box('trunk', Xm - 0.35, Ym - 0.35, Xm + 0.35, Ym + 0.35, z - 0.2, z + 3.4)
    PL.set(0.0, 0.0, BA, ZC)
    land.occupy(X, Y, r * S)


for x, y in ((-31.0, -36.0), (31.0, -35.0), (40.0, -14.0)):                   # solitary oaks in the pasture, clear of the paddocks
    oak(x, y)


def woods(x, y):
    fx, fy = F(x, y)
    back = (fy - 31.0) / 4.0
    sides = (abs(fx) - 37.0) / 4.0 if fy > -22.0 else -9.0
    corner = min((abs(fx) - 27.0) / 3.0, (-fy - 28.0) / 3.0)
    return max(back, sides, corner) + 0.7 * nz(x, y, 2.8, 3.3) + 0.05


wood(land, woods, kind='broadleaf', size=0.055, density=2.2, cap=260, seed=29, gaps=0.08, colours=('#3f6a2c', '#4b7532', '#5a8238'),
     avoid=lambda x, y, r: in_foot(*F(x, y), r / S + 0.5))


def keep_off(x, y, r):
    return GROUND.gravel(x, y) or in_foot(*F(x, y), r / S + 0.3)


grass_drifts(land, None, size=0.026, density=1.4, cap=320, seed=31, colours=('#6f9a42', '#7fa44c', '#66903d'), avoid=keep_off)


def rim_band(x, y):
    return (math.hypot(x, y) - 1.12) * 6.0


for seed in (37, 41, 43):                                 # three passes by the rim, their drifts falling in different places
    grass_drifts(land, rim_band, size=0.045, density=4.0, cap=220, seed=seed, colours=('#5d8836', '#8ea64c', '#a0a457'), avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = [(CX + 1.6, CYc - 9.5), (4.0, 2.0), (-12.0, 6.0), (1.5, -27.0), (-4.0, -40.0), (12.0, -27.5)]
pts = []
for x, y in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.3:
        pts.append((X / S, Y / S, land.z(X, Y) / S))
PL.set()
K.people(pts, SC, seed=23)
K.build(MATS)
render('kladruby-nad-labem-stud')
