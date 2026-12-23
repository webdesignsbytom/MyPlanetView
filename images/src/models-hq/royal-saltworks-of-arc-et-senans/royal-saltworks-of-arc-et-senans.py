# The Royal Saltworks of Arc-et-Senans, France, in the high-quality look (hq.py, parts.py, scenery.py).
# Ledoux's ideal factory of the 1770s, laid out as a half circle: on its straight side the Director's
# House, its portico of columns ringed in square and round drums under a pediment and an oculus, a
# belvedere on its tall roof, between the two long salt works under their great hipped roofs; round the
# arc the coopers', the smiths' and the workers' houses, and at its middle the gatehouse with its Doric
# portico and the dark grotto of its doorway; the lawn of the great courtyard and its gravel walks; the
# gardens in rings of clipped hedges outside the arc, and woods behind.
# Run: blender -b --factory-startup -P royal-saltworks-of-arc-et-senans.py -- royal-saltworks-of-arc-et-senans-1024.png 1024 royal-saltworks-of-arc-et-senans.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1779)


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


PL = HPlan(0.011)
S = PL.S
K = Kit(PL)
PLB = HPlan(S * 1.6)                                      # the Director's House, drawn larger so it leads
KB = Kit(PLB)
TA = -math.pi / 4                                         # the half circle turned square to the camera
R2 = math.sqrt(0.5)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


def T(u, v):
    """The site's own axes (u across the picture, v back from the camera; tile units) to tile metres."""
    return R2 * (u + v) / S, R2 * (v - u) / S


def UV(x, y):
    return R2 * (x - y), R2 * (x + y)


C0 = (0.0, 0.3)                                           # the half circle's centre, on its straight side
RA = 1.02                                                 # the arc's radius (to the buildings' inner faces)
FOOT = []                                                 # (u, v, half w, half d, angle) kept clear


def in_foot(u, v, m):
    for cu, cv, hw, hd, a in FOOT:
        c, s_ = math.cos(a), math.sin(a)
        du, dv = u - cu, v - cv
        if abs(du * c + dv * s_) < hw + m and abs(-du * s_ + dv * c) < hd + m:
            return True
    return False


class Court:
    """The great courtyard's gravel walks: the ring inside the arc, the axis from the gate to the
    Director's House, the walk along the straight side; the gardens' paths outside the arc."""
    order = 0

    def __init__(self, land):
        self.i_gravel = land.mat(material('asGravel', '#d8ccab', 0.95, vary='#cec2a1', vary_scale=60.0, bump=0.3, bump_scale=600.0))

    def shape(self, x, y, z):
        return z

    def walk(self, u, v, x, y):
        du, dv = u - C0[0], v - C0[1]
        r = math.hypot(du, dv)
        if dv < 0.02 and abs(r - (RA - 0.06)) < 0.022:
            return True
        if abs(du) < 0.03 and -RA - 0.02 < dv < 0.0:
            return True
        if -0.18 < dv < -0.13 and r < RA - 0.05:
            return True
        if abs(du) < 0.022 and dv < -RA and math.hypot(x, y) < 1.3 + 0.05 * nz(x, y, 9.0):
            return True
        return False

    def pick(self, z, nzv, x, y):
        u, v = UV(x, y)
        return self.i_gravel if self.walk(u, v, x, y) else None

    def clear(self, x, y, r):
        u, v = UV(x, y)
        return not (self.walk(u, v, x, y) or in_foot(u, v, r))

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.0012 * nz(x, y, 1.3) + 0.0006 * nz(x, y, 6.0), grass=('#7fa24c', '#8aab55'), earth='#7fa24c', cut='#7fa24c')
land.add(Court(land))


def gz(X, Y):
    return land.z(X * S, Y * S) / S


def frame(u, v, a=0.0, plan=PL):
    X, Y = T(u, v)
    if plan is PL:
        PL.set(X, Y, TA + a, gz(X, Y))
    else:
        f = S / plan.S
        plan.set(X * f, Y * f, TA + a, gz(X, Y) * f)


def column(kit, x, y, z0, h, r, ringed=True):
    """A column of drums, round ones and square ones in turn as Ledoux drew them, on a square plinth."""
    kit.box('stone', x - r * 1.25, y - r * 1.25, x + r * 1.25, y + r * 1.25, z0, z0 + 0.6)
    n = 7
    for k in range(n):
        za, zb = z0 + 0.6 + (h - 1.4) * k / n, z0 + 0.6 + (h - 1.4) * (k + 1) / n
        if ringed and k % 2:
            kit.box('stone', x - r * 0.98, y - r * 0.98, x + r * 0.98, y + r * 0.98, za, zb)
        else:
            kit.solid('stone', [(x + r * math.cos(2 * math.pi * i / 16), y + r * math.sin(2 * math.pi * i / 16)) for i in range(16)], za, zb)
    kit.box('stone', x - r * 1.2, y - r * 1.2, x + r * 1.2, y + r * 1.2, z0 + h - 0.8, z0 + h)


# ------------------------------------------------------------------ the Director's House, at the middle of the straight side
frame(C0[0], C0[1] + 0.06, plan=PLB)
DW, DD, DH = 14.0, 11.0, 12.0
KB.box('stone', -DW, -DD, DW, DD, -0.3, DH)
outline = [(-DW, -DD), (DW, -DD), (DW, DD), (-DW, DD)]
KB.plinth('stoneDark', outline, h=1.0, out=0.3)
KB.cornice('stone', outline, DH, out=0.7, h=1.0)
for xs in (-11.0, -7.5, 7.5, 11.0):                        # windows either side of the portico
    for z in (1.8, 7.0):
        KB.opening('dark', xs, -DD, z, 1.4, 2.6, 0.0, -1.0, 'rect', 0.25)
KB.box('stone', -6.6, -DD - 5.0, 6.6, -DD + 0.2, -0.3, 0.9)                   # the portico's steps
for k in range(6):
    column(KB, -5.5 + 2.2 * k, -DD - 4.0, 0.9, 9.6, 0.75)
KB.box('stone', -6.6, -DD - 5.0, 6.6, -DD + 0.2, 10.5, 11.6)                  # its entablature
KB.pediment(-6.8, -DD - 5.0, 6.8, -DD - 5.0, 11.6, 3.4, out=0.5, role='stone', fill='stone')
KB.prism_y('stone', -DD - 5.0, -DD + 0.2, [(-6.8, 11.55), (6.8, 11.55), (0.0, 15.0)])
KB.opening('dark', 0.0, -DD - 5.05, 12.4, 1.6, 1.6, 0.0, -1.0, 'round', 0.2)      # the oculus
KB.opening('dark', 0.0, -DD, 0.9, 2.6, 5.0, 0.0, -1.0, 'round', 0.3)               # the door behind the columns
KB.hip('roof', -DW, -DD, DW, DD, DH, 8.0, over=0.7)
KB.box('stone', -2.2, -2.2, 2.2, 2.2, 16.5, 22.0)                               # the belvedere on the roof
KB.cornice('stone', [(-2.2, -2.2), (2.2, -2.2), (2.2, 2.2), (-2.2, 2.2)], 22.0, out=0.4, h=0.6)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    KB.opening('dark', nx * 2.2, ny * 2.2, 19.2, 1.4, 2.0, nx, ny, 'round', 0.2)
KB.hip('roof', -2.2, -2.2, 2.2, 2.2, 22.0, 2.2, over=0.4)
PLB.set()
FOOT.append((C0[0], C0[1] + 0.06, 15.0 * PLB.S, 17.0 * PLB.S, 0.0))


# ------------------------------------------------------------------ the two salt works either side
def long_house(u, v, a, L, D, H, rise, pediment=True, role='stone'):
    frame(u, v, a)
    K.box(role, -L / 2, -D / 2, L / 2, D / 2, -0.3, H)
    ol = [(-L / 2, -D / 2), (L / 2, -D / 2), (L / 2, D / 2), (-L / 2, D / 2)]
    K.plinth('stoneDark', ol, h=0.8, out=0.25)
    K.cornice('stone', ol, H, out=0.6, h=0.8)
    n = max(2, int(L / 5.0))
    for k in range(n):
        x = -L / 2 + L * (k + 0.5) / n
        if pediment and abs(x) < 3.0:
            continue
        K.opening('dark', x, -D / 2, 1.6, 1.2, 2.2, 0.0, -1.0, 'rect', 0.22)
        if H > 7.0:
            K.opening('dark', x, -D / 2, H - 3.4, 1.0, 1.4, 0.0, -1.0, 'rect', 0.22)
    if pediment:                                           # the middle bay: a big arched doorway under a pediment
        K.box(role, -4.5, -D / 2 - 0.8, 4.5, -D / 2 + 0.2, -0.3, H + 0.2)
        K.opening('dark', 0.0, -D / 2 - 0.8, 0.0, 3.4, 5.4, 0.0, -1.0, 'round', 0.3)
        K.pediment(-4.7, -D / 2 - 0.8, 4.7, -D / 2 - 0.8, H + 0.2, 2.6, out=0.45, role='stone', fill=role)
    K.hip('roof', -L / 2, -D / 2, L / 2, D / 2, H, rise, over=0.7)
    for k in range(-2, 3):                                 # little dormers along the roof
        if k:
            K.dormer(k * L / 5.5, -D / 2 + 2.4, H + 1.4, 1.2, 1.2, 0.0, -1.0, wall='stone', roof='roof', glass='dark')
    PL.set()
    FOOT.append((u, v, L / 2 * S + 0.01, D / 2 * S + 0.01, a))


for su in (-1.0, 1.0):
    long_house(su * 0.62, C0[1] + 0.04, 0.0, 62.0, 24.0, 9.0, 9.5)

# ------------------------------------------------------------------ round the arc: the gatehouse at its middle, the houses either side
for k, ang in enumerate((-64.0, -32.0, 32.0, 64.0)):
    a = math.radians(-90.0 + ang)
    D = 14.0
    u, v = C0[0] + (RA + D / 2 * S) * math.cos(a), C0[1] + (RA + D / 2 * S) * math.sin(a)
    long_house(u, v, a + math.pi / 2, 30.0, D, 7.0, 6.5, pediment=False)
GU, GV = C0[0], C0[1] - RA - 8.0 * S
frame(GU, GV)
K.box('stone', -13.0, -8.0, 13.0, 8.0, -0.3, 8.0)
gol = [(-13.0, -8.0), (13.0, -8.0), (13.0, 8.0), (-13.0, 8.0)]
K.plinth('stoneDark', gol, h=0.8, out=0.25)
K.cornice('stone', gol, 8.0, out=0.6, h=0.8)
K.box('stone', -7.0, -12.5, 7.0, -7.8, -0.3, 0.7)
for k in range(6):                                         # the Doric portico before the gate
    x = -5.5 + 2.2 * k
    K.solid('stone', [(x + 0.75 * math.cos(2 * math.pi * i / 16), -11.0 + 0.75 * math.sin(2 * math.pi * i / 16)) for i in range(16)], 0.7, 7.2)
    K.box('stone', x - 0.9, -11.9, x + 0.9, -10.1, 7.2, 7.6)
K.box('stone', -7.0, -12.5, 7.0, -7.8, 7.6, 8.8)
K.pediment(-7.2, -12.5, 7.2, -12.5, 8.8, 2.8, out=0.45, role='stone', fill='stone')
K.prism_y('stone', -12.5, -7.8, [(-7.2, 8.75), (7.2, 8.75), (0.0, 11.6)])
K.box('grotto', -2.6, -8.3, 2.6, -7.9, 0.0, 5.4)                                  # the grotto round the doorway
K.opening('dark', 0.0, -8.3, 0.0, 3.0, 4.4, 0.0, -1.0, 'round', 0.3)
K.hip('roof', -13.0, -8.0, 13.0, 8.0, 8.0, 6.0, over=0.7)
PL.set()
FOOT.append((GU, GV - 2.0 * S, 13.5 * S, 10.5 * S, 0.0))


# ------------------------------------------------------------------ the gardens outside the arc, in rings of clipped hedge
def hedge_arc(r, a0, a1, h=1.6, t=1.1):
    n = max(2, int((a1 - a0) * r / S / 3.2))
    for k in range(n):
        aa, ab = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
        ua, va = C0[0] + r * math.cos(aa), C0[1] + r * math.sin(aa)
        ub, vb = C0[0] + r * math.cos(ab), C0[1] + r * math.sin(ab)
        if max(math.hypot(*T(ua, va)), math.hypot(*T(ub, vb))) * S > 1.41:
            continue
        frame((ua + ub) / 2, (va + vb) / 2, math.atan2(vb - va, ub - ua))
        K.box('hedge', -math.hypot(ub - ua, vb - va) / S / 2 - 0.1, -t / 2, math.hypot(ub - ua, vb - va) / S / 2 + 0.1, t / 2, -0.2, h)
        PL.set()
        X, Y = T((ua + ub) / 2, (va + vb) / 2)
        land.occupy(X * S, Y * S, 1.8 * S)


for r in (RA + 0.24, RA + 0.36, RA + 0.48):
    for a0, a1 in ((math.radians(-178.0), math.radians(-96.0)), (math.radians(-84.0), math.radians(-2.0))):
        hedge_arc(r, a0, a1)

land.build()


# ------------------------------------------------------------------ the woods behind, the drifts in the gardens
def back(x, y):
    u, v = UV(x, y)
    return 4.0 * (v - C0[1] - 0.2)


wood(land, back, kind='broadleaf', size=0.06, density=1.7, cap=220, seed=21, gaps=0.12, colours=('#3f6a2c', '#4b7532', '#5a8238'))


def court(x, y, r):
    u, v = UV(x, y)
    return math.hypot(u - C0[0], v - C0[1]) < RA and v < C0[1] + 0.2


grass_drifts(land, None, size=0.026, density=1.0, cap=300, seed=31, colours=('#739b45', '#83a74f', '#6a9140'), avoid=court)

SC = PL.people_scale(exaggerate=1.5)
spots = []
for k in range(10):
    t = rng.uniform(0.05, 0.95)
    spots.append(T(C0[0] + rng.uniform(-0.015, 0.015), C0[1] - RA * t))
for k in range(6):
    a = math.radians(rng.uniform(-170.0, -10.0))
    spots.append(T(C0[0] + (RA - 0.06) * math.cos(a), C0[1] + (RA - 0.06) * math.sin(a)))
K.people([(X, Y, gz(X, Y)) for X, Y in spots], SC, seed=19)

MATS = {'stone': cavity(rubble('asStone', '#e2d6b6', '#cdc1a1', 1.1, 0.45, S, vary='#d8cbab'), 0.02, 0.5),
        'stoneDark': material('asStoneDark', '#c9bc9b', 0.9),
        'grotto': material('asGrotto', '#b5a888', 0.95, bump=1.0, bump_scale=200.0),
        'roof': material('asRoof', '#8a5a44', 0.85, vary='#7d503c', vary_scale=50.0, bump=0.3, bump_scale=500.0),
        'dark': material('asDark', '#2d2924', 0.9),
        'hedge': material('asHedge', '#4a7432', 0.9, vary='#426a2d', vary_scale=40.0, bump=0.6, bump_scale=500.0)}
K.build(MATS)
KB.build(MATS, name='dir')
render('royal-saltworks-of-arc-et-senans')
