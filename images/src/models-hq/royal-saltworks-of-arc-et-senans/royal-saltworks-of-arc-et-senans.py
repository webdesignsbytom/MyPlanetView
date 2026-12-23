# The Royal Saltworks of Arc-et-Senans, France, in the high-quality look (hq.py, parts.py, scenery.py).
# Ledoux's ideal factory of the 1770s, laid out as a half circle: on its straight side the Director's
# House, its portico of columns ringed in square and round drums under a pediment and an oculus, a
# belvedere on its tall roof, between the two long salt works under their great hipped roofs; round the
# arc, facing the portico across the courtyard, the coopers', the smiths' and the workers' houses and
# the gatehouse with its Doric portico and the dark grotto of its doorway (only part of the arc on the
# tile, its centre well off the tile's); the courtyard's lawn and gravel walks; woods behind.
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


PL = HPlan(0.015)
S = PL.S
K = Kit(PL)
PLB = HPlan(S * 1.6)                                      # the Director's House, drawn larger so it leads
KB = Kit(PLB)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


C0 = (-0.05, 0.38)                                        # the Director's House, on the half circle's straight side (tile units)
DA = math.radians(255.0)                                  # the way the portico and the courtyard face: toward the camera, a little right
DX, DY = math.cos(DA), math.sin(DA)
PX, PY = -DY, DX                                          # along the straight side
RA = 1.2                                                  # the arc's radius: only part of it falls on the tile


def tile(p, q):
    """The layout's axes (p along the straight side, q out across the courtyard; tile units) to tile units."""
    return C0[0] + p * PX + q * DX, C0[1] + p * PY + q * DY


def local(x, y):
    dx, dy = x - C0[0], y - C0[1]
    return dx * PX + dy * PY, dx * DX + dy * DY


def facing(nx, ny):
    """The frame's turn that puts a building's front (its -y side) toward (nx, ny)."""
    return math.atan2(nx, -ny)


FOOT = []                                                 # (x, y, half w, half d, turn), tile units, kept clear


def in_foot(x, y, m):
    for cx, cy, hw, hd, a in FOOT:
        c, s_ = math.cos(a), math.sin(a)
        dx, dy = x - cx, y - cy
        if abs(dx * c + dy * s_) < hw + m and abs(-dx * s_ + dy * c) < hd + m:
            return True
    return False


class Court:
    """The great courtyard's gravel walks: along the arc, the axis from the portico to the gate, along
    the straight side; they fade out before the rim."""
    order = 0

    def __init__(self, land):
        self.i_gravel = land.mat(material('asGravel', '#d8ccab', 0.95, vary='#cec2a1', vary_scale=60.0, bump=0.3, bump_scale=600.0))

    def shape(self, x, y, z):
        return z

    def walk(self, x, y):
        if math.hypot(x, y) > 1.3 + 0.05 * nz(x, y, 9.0):
            return False
        p, q = local(x, y)
        r = math.hypot(p, q)
        if q > -0.02 and abs(r - (RA - 0.07)) < 0.026:
            return True
        if abs(p) < 0.034 and 0.0 < q < RA:
            return True
        return 0.2 < q < 0.26 and r < RA - 0.05

    def pick(self, z, nzv, x, y):
        return self.i_gravel if self.walk(x, y) else None

    def clear(self, x, y, r):
        return not (self.walk(x, y) or in_foot(x, y, r))

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.0012 * nz(x, y, 1.3) + 0.0006 * nz(x, y, 6.0), grass=('#7fa24c', '#8aab55'), earth='#7fa24c', cut='#7fa24c')
land.add(Court(land))


def gz(X, Y):
    return land.z(X * S, Y * S) / S


def frame(x, y, a, plan=PL):
    X, Y = x / S, y / S
    if plan is PL:
        PL.set(X, Y, a, gz(X, Y))
    else:
        f = S / plan.S
        plan.set(X * f, Y * f, a, gz(X, Y) * f)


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


FA = facing(DX, DY)

# ------------------------------------------------------------------ the Director's House
frame(C0[0], C0[1], FA, plan=PLB)
DW, DD, DH = 14.0, 11.0, 12.0
KB.box('stone', -DW, -DD, DW, DD, -0.3, DH)
outline = [(-DW, -DD), (DW, -DD), (DW, DD), (-DW, DD)]
KB.plinth('stoneDark', outline, h=1.0, out=0.3)
KB.cornice('stone', outline, DH, out=0.7, h=1.0)
for xs in (-11.0, -7.5, 7.5, 11.0):                        # windows either side of the portico
    for z in (1.8, 7.0):
        KB.opening('dark', xs, -DD, z, 1.4, 2.6, 0.0, -1.0, 'rect', 0.25)
for ys in (-6.0, 0.0, 6.0):                                # and down its sides
    for z in (1.8, 7.0):
        KB.opening('dark', -DW, ys, z, 1.4, 2.6, -1.0, 0.0, 'rect', 0.25)
        KB.opening('dark', DW, ys, z, 1.4, 2.6, 1.0, 0.0, 'rect', 0.25)
KB.box('stone', -6.6, -DD - 5.0, 6.6, -DD + 0.2, -0.3, 0.9)                   # the portico's steps
for k in range(6):
    column(KB, -5.5 + 2.2 * k, -DD - 4.0, 0.9, 9.6, 0.75)
KB.box('stone', -6.6, -DD - 5.0, 6.6, -DD + 0.2, 10.5, 11.6)                  # its entablature and pediment
KB.prism_y('stone', -DD - 5.0, -DD + 0.2, [(-6.8, 11.55), (6.8, 11.55), (0.0, 15.0)])
KB.pediment(-6.8, -DD - 5.0, 6.8, -DD - 5.0, 11.6, 3.4, out=0.5, role='stone', fill='stone')
KB.opening('dark', 0.0, -DD - 5.05, 12.4, 1.6, 1.6, 0.0, -1.0, 'round', 0.2)      # the oculus
KB.opening('dark', 0.0, -DD, 0.9, 2.6, 5.0, 0.0, -1.0, 'round', 0.3)               # the door behind the columns
KB.hip('roof', -DW, -DD, DW, DD, DH, 8.0, over=0.7)
KB.box('stone', -2.2, -2.2, 2.2, 2.2, 16.5, 22.0)                               # the belvedere on the roof
KB.cornice('stone', [(-2.2, -2.2), (2.2, -2.2), (2.2, 2.2), (-2.2, 2.2)], 22.0, out=0.4, h=0.6)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    KB.opening('dark', nx * 2.2, ny * 2.2, 19.2, 1.4, 2.0, nx, ny, 'round', 0.2)
KB.hip('roof', -2.2, -2.2, 2.2, 2.2, 22.0, 2.2, over=0.4)
PLB.set()
FOOT.append((C0[0], C0[1], 15.0 * PLB.S, 17.0 * PLB.S, FA))


# ------------------------------------------------------------------ the two salt works, and the houses round the arc
def long_house(x, y, a, L, D, H, rise, pediment=True, role='stone'):
    frame(x, y, a)
    K.box(role, -L / 2, -D / 2, L / 2, D / 2, -0.3, H)
    ol = [(-L / 2, -D / 2), (L / 2, -D / 2), (L / 2, D / 2), (-L / 2, D / 2)]
    K.plinth('stoneDark', ol, h=0.8, out=0.25)
    K.cornice('stone', ol, H, out=0.6, h=0.8)
    n = max(2, int(L / 5.0))
    for k in range(n):
        xx = -L / 2 + L * (k + 0.5) / n
        if pediment and abs(xx) < 3.0:
            continue
        K.opening('dark', xx, -D / 2, 1.6, 1.2, 2.2, 0.0, -1.0, 'rect', 0.22)
        if H > 7.0:
            K.opening('dark', xx, -D / 2, H - 3.4, 1.0, 1.4, 0.0, -1.0, 'rect', 0.22)
    if pediment:                                           # the middle bay: a big arched doorway under a pediment
        K.box(role, -4.5, -D / 2 - 0.8, 4.5, -D / 2 + 0.2, -0.3, H + 0.2)
        K.opening('dark', 0.0, -D / 2 - 0.8, 0.0, 3.4, 5.4, 0.0, -1.0, 'round', 0.3)
        K.prism_y(role, -D / 2 - 0.8, -D / 2 + 0.2, [(-4.7, H + 0.15), (4.7, H + 0.15), (0.0, H + 2.8)])
        K.pediment(-4.7, -D / 2 - 0.8, 4.7, -D / 2 - 0.8, H + 0.2, 2.6, out=0.45, role='stone', fill=role)
    K.hip('roof', -L / 2, -D / 2, L / 2, D / 2, H, rise, over=0.7)
    for k in (-2, -1, 1, 2):                               # little dormers along the roof
        K.dormer(k * L / 5.5, -D / 2 + 2.4, H + 1.4, 1.2, 1.2, 0.0, -1.0, wall='stone', roof='roof', glass='dark')
    PL.set()
    FOOT.append((x, y, L / 2 * S + 0.01, D / 2 * S + 0.01, a))


SW_L, SW_D = 40.0, 24.0
for sp in (-1.0, 1.0):
    d = 15.0 * PLB.S + 0.06 + SW_L / 2 * S
    x, y = tile(sp * d, 0.02)
    long_house(x, y, FA, SW_L, SW_D, 9.0, 9.5)
ARC = []
for th in (6, 34, 62, 90, 118, 146, 174):                 # the arc's houses, where they fall wholly on the tile
    t = math.radians(th)
    nx, ny = math.cos(t) * PX + math.sin(t) * DX, math.cos(t) * PY + math.sin(t) * DY
    rc = RA + 7.0 * S
    x, y = tile(rc * math.cos(t), rc * math.sin(t))
    a = facing(nx, ny)
    gate = abs(th - 90) < 1
    L = 26.0 if gate else 30.0
    corners = [(x + (u * math.cos(a) - v * math.sin(a)) * S, y + (u * math.sin(a) + v * math.cos(a)) * S) for u in (-L / 2 - 1, L / 2 + 1) for v in (-12.5, 8.0)]
    if any(math.hypot(cx, cy) > 1.42 for cx, cy in corners):
        continue
    ARC.append(th)
    if not gate:
        long_house(x, y, a, L, 14.0, 7.0, 6.5, pediment=False)
        continue
    frame(x, y, a)                                         # the gatehouse: its Doric portico, the grotto of its doorway
    K.box('stone', -13.0, -8.0, 13.0, 8.0, -0.3, 8.0)
    gol = [(-13.0, -8.0), (13.0, -8.0), (13.0, 8.0), (-13.0, 8.0)]
    K.plinth('stoneDark', gol, h=0.8, out=0.25)
    K.cornice('stone', gol, 8.0, out=0.6, h=0.8)
    K.box('stone', -7.0, -12.5, 7.0, -7.8, -0.3, 0.7)
    for k in range(6):
        cx_ = -5.5 + 2.2 * k
        K.solid('stone', [(cx_ + 0.75 * math.cos(2 * math.pi * i / 16), -11.0 + 0.75 * math.sin(2 * math.pi * i / 16)) for i in range(16)], 0.7, 7.2)
        K.box('stone', cx_ - 0.9, -11.9, cx_ + 0.9, -10.1, 7.2, 7.6)
    K.box('stone', -7.0, -12.5, 7.0, -7.8, 7.6, 8.8)
    K.prism_y('stone', -12.5, -7.8, [(-7.2, 8.75), (7.2, 8.75), (0.0, 11.6)])
    K.pediment(-7.2, -12.5, 7.2, -12.5, 8.8, 2.8, out=0.45, role='stone', fill='stone')
    K.box('grotto', -2.6, -8.3, 2.6, -7.9, 0.0, 5.4)
    K.opening('dark', 0.0, -8.3, 0.0, 3.0, 4.4, 0.0, -1.0, 'round', 0.3)
    K.hip('roof', -13.0, -8.0, 13.0, 8.0, 8.0, 6.0, over=0.7)
    PL.set()
    FOOT.append((x, y, 13.5 * S, 12.5 * S, a))
print('SALINE arc houses at', ARC)

land.build()


# ------------------------------------------------------------------ the woods behind, the courtyard's lawn kept clear, drifts outside
def back(x, y):
    p, q = local(x, y)
    return 4.0 * (-q - 0.3) + 0.5 * nz(x, y, 2.2, 3.1)


wood(land, back, kind='broadleaf', size=0.065, density=2.0, cap=240, seed=21, gaps=0.08, colours=('#3f6a2c', '#4b7532', '#5a8238'))


def outside(x, y):
    p, q = local(x, y)
    return 4.0 * (math.hypot(p, q) - RA - 0.25) if q > 0.0 else -1.0


wood(land, outside, kind='broadleaf', size=0.055, density=2.0, cap=80, seed=23, gaps=0.08, colours=('#3f6a2c', '#4b7532', '#5a8238'))


def court(x, y, r):
    p, q = local(x, y)
    return q > -0.05 and math.hypot(p, q) < RA


grass_drifts(land, None, size=0.028, density=1.2, cap=320, seed=31, colours=('#739b45', '#83a74f', '#6a9140'), avoid=court)

SC = PL.people_scale(exaggerate=1.5)
spots = []
for k in range(9):
    x, y = tile(rng.uniform(-0.02, 0.02), rng.uniform(0.35, RA - 0.1))
    spots.append((x / S, y / S))
for k in range(5):
    t = math.radians(rng.uniform(15.0, 165.0))
    x, y = tile((RA - 0.07) * math.cos(t), (RA - 0.07) * math.sin(t))
    if math.hypot(x, y) < 1.3:
        spots.append((x / S, y / S))
K.people([(X, Y, gz(X, Y)) for X, Y in spots], SC, seed=19)

MATS = {'stone': cavity(rubble('asStone', '#e2d6b6', '#cdc1a1', 1.1, 0.45, S, vary='#d8cbab'), 0.02, 0.5),
        'stoneDark': material('asStoneDark', '#c9bc9b', 0.9),
        'grotto': material('asGrotto', '#b5a888', 0.95, bump=1.0, bump_scale=200.0),
        'roof': material('asRoof', '#8a5a44', 0.85, vary='#7d503c', vary_scale=50.0, bump=0.3, bump_scale=500.0),
        'dark': material('asDark', '#2d2924', 0.9)}
K.build(MATS)
KB.build(MATS, name='dir')
render('royal-saltworks-of-arc-et-senans')
