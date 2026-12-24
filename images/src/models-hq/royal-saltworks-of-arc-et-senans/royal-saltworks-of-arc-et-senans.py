# The Royal Saltworks of Arc-et-Senans, France, in the high-quality look (hq.py, parts.py, scenery.py).
# Ledoux's ideal factory of the 1770s, seen from its gate: on the straight side the Director's House, its
# portico of columns ringed in square and round drums under a pediment and an oculus, a belvedere on its
# tall roof, between the two long salt works under their great hipped roofs, all across the tile; in front
# the gatehouse with its Doric portico and the dark grotto of its doorway; between them the courtyard as
# its gardens are now, hedged kitchen-garden plots between the walks that fan out from the portico, limes
# down its sides; woods behind, clumps of trees either side of the gate.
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


PL = HPlan(0.024)
S = PL.S
K = Kit(PL)
PLB = HPlan(S * 1.25)                                     # the Director's House, drawn larger so it leads
KB = Kit(PLB)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


DA = math.radians(245.0)                                  # the way the portico, the court and the gate face: toward the camera, a little right
DX, DY = math.cos(DA), math.sin(DA)
PX, PY = -DY, DX                                          # along the straight side


def tile(p, q):
    """The layout's axes (p along the straight side, q out toward the gate; tile units, from the tile's centre) to tile units."""
    return p * PX + q * DX, p * PY + q * DY


def local(x, y):
    return x * PX + y * PY, x * DX + y * DY


def facing(nx, ny):
    """The frame's turn that puts a building's front (its -y side) toward (nx, ny)."""
    return math.atan2(nx, -ny)


FA = facing(DX, DY)
Q0 = -0.40                                                # the Director's House's centre
QS = -0.36                                                # the salt works' centres
QF = 0.025                                                # the gravel apron before them ends here
PV = 0.09                                                 # the portico's front, where the walks fan out
QX = 0.50                                                 # the cross walk
PL_ = 1.08                                                # the lime walks down the court's two sides
QC = 0.86                                                 # the court's front: the gatehouse's back
QG = 1.05                                                 # the gatehouse
RC = 1.27                                                 # the court stops short of the rim
DIAG = math.radians(50.0)                                 # the two walks fanning out from the portico
SD, CD = math.sin(DIAG), math.cos(DIAG)

FOOT = []                                                 # (x, y, half w, half d, turn), tile units, kept clear


def in_foot(x, y, m):
    for cx, cy, hw, hd, a in FOOT:
        c, s_ = math.cos(a), math.sin(a)
        dx, dy = x - cx, y - cy
        if abs(dx * c + dy * s_) < hw + m and abs(-dx * s_ + dy * c) < hd + m:
            return True
    return False


def walk_pq(p, q, m=0.0):
    """The court's gravel: the apron before the buildings, the axis from portico to gate, the cross walk,
    the lime walks down its sides and the two walks fanning out (m widens them, to keep crops off the hedges)."""
    if -0.08 < q < QF + m and abs(p) < 1.32:
        return True
    if abs(p) < 0.25 + m and q < 0.125 + m:
        return True
    if abs(p) < 0.034 + m and 0.0 < q < QC + 0.03:
        return True
    if abs(q - QX) < 0.024 + m:
        return True
    if abs(abs(p) - PL_) < 0.03 + m and q > 0.0:
        return True
    return q > PV and abs(abs(p) * CD - (q - PV) * SD) < 0.026 + m


def court_pq(p, q, x, y):
    return QF - 0.01 < q < QC + 0.02 and math.hypot(p, q) < RC + 0.03 * nz(x, y, 6.0)


class Court:
    """The courtyard: gravel walks fading before the rim, the garden plots' soil between them."""
    order = 0

    def __init__(self, land):
        self.i_gravel = land.mat(material('asGravel', '#d8ccab', 0.95, vary='#cec2a1', vary_scale=60.0, bump=0.3, bump_scale=600.0))
        self.i_soil = land.mat(material('asSoil', '#86684a', 0.95, vary='#7a5d41', vary_scale=40.0, bump=0.5, bump_scale=500.0))

    def shape(self, x, y, z):
        return z

    def walk(self, x, y):
        if math.hypot(x, y) > RC + 0.04 * nz(x, y, 9.0):
            return False
        return walk_pq(*local(x, y))

    def bed(self, x, y):
        p, q = local(x, y)
        return court_pq(p, q, x, y) and not walk_pq(p, q)

    def pick(self, z, nzv, x, y):
        if self.walk(x, y):
            return self.i_gravel
        return self.i_soil if self.bed(x, y) else None

    def clear(self, x, y, r):
        p, q = local(x, y)
        return not (self.walk(x, y) or court_pq(p, q, x, y) or in_foot(x, y, r))

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.0012 * nz(x, y, 1.3) + 0.0006 * nz(x, y, 6.0), grass=('#7fa24c', '#8aab55'), earth='#7fa24c', cut='#7fa24c')
COURT = Court(land)
land.add(COURT)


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


# ------------------------------------------------------------------ the Director's House
x0, y0 = tile(0.0, Q0)
frame(x0, y0, FA, plan=PLB)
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
FOOT.append((x0, y0, 15.0 * PLB.S, 17.0 * PLB.S, FA))


# ------------------------------------------------------------------ the two salt works, either side, across the tile
def long_house(x, y, a, L, D, H, rise, role='stone'):
    frame(x, y, a)
    K.box(role, -L / 2, -D / 2, L / 2, D / 2, -0.3, H)
    ol = [(-L / 2, -D / 2), (L / 2, -D / 2), (L / 2, D / 2), (-L / 2, D / 2)]
    K.plinth('stoneDark', ol, h=0.8, out=0.25)
    K.cornice('stone', ol, H, out=0.6, h=0.8)
    n = max(2, int(L / 5.0))
    for k in range(n):
        xx = -L / 2 + L * (k + 0.5) / n
        if abs(xx) < 3.0:
            continue
        K.opening('dark', xx, -D / 2, 1.6, 1.2, 2.2, 0.0, -1.0, 'rect', 0.22)
        K.opening('dark', xx, -D / 2, H - 3.4, 1.0, 1.4, 0.0, -1.0, 'rect', 0.22)
    K.box(role, -4.5, -D / 2 - 0.8, 4.5, -D / 2 + 0.2, -0.3, H + 0.2)        # the middle bay: a big arched doorway under a pediment
    K.opening('dark', 0.0, -D / 2 - 0.8, 0.0, 3.4, 5.4, 0.0, -1.0, 'round', 0.3)
    K.prism_y(role, -D / 2 - 0.8, -D / 2 + 0.2, [(-4.7, H + 0.15), (4.7, H + 0.15), (0.0, H + 2.8)])
    K.pediment(-4.7, -D / 2 - 0.8, 4.7, -D / 2 - 0.8, H + 0.2, 2.6, out=0.45, role='stone', fill=role)
    K.hip('roof', -L / 2, -D / 2, L / 2, D / 2, H, rise, over=0.7)
    for k in (-2, -1, 1, 2):                               # little dormers along the roof
        K.dormer(k * L / 5.5, -D / 2 + 2.4, H + 1.4, 1.2, 1.2, 0.0, -1.0, wall='stone', roof='roof', glass='dark')
    PL.set()
    FOOT.append((x, y, L / 2 * S + 0.01, D / 2 * S + 0.01, a))


SW_L, SW_D = 32.0, 24.0
for sp in (-1.0, 1.0):
    d = 14.0 * PLB.S + 0.04 + SW_L / 2 * S
    x, y = tile(sp * d, QS)
    long_house(x, y, FA, SW_L, SW_D, 9.0, 9.5)
    print('SALINE salt works far corner r', round(math.hypot(*tile(sp * (d + SW_L / 2 * S), QS - SW_D / 2 * S)), 3))

# ------------------------------------------------------------------ the gatehouse: its Doric portico, the grotto of its doorway
xg, yg = tile(0.0, QG)
frame(xg, yg, FA)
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
FOOT.append((xg, yg, 13.5 * S, 12.5 * S, FA))

land.build()


# ------------------------------------------------------------------ the court's gardens: plots of crops in rows, hedges along the walks
def bed_ok(p, q, m):
    x, y = tile(p, q)
    return court_pq(p, q, x, y) and not walk_pq(p, q, m) and not in_foot(x, y, 0.012)


CROPS = (('crop0', 0.7), ('crop1', 0.45), ('crop2', 0.9), ('crop3', 0.6), ('crop4', 0.8), ('crop5', 0.7))
CW, CH = 0.26, 0.155                                      # one plot, one crop


def crop_run(role, h, pa, pb, q):
    pm = (pa + pb) / 2
    x, y = tile(pm, q)
    frame(x, y, FA)
    L = (pb - pa) / S
    K.prism_x(role, -L / 2, L / 2, [(-0.45, -0.15), (0.45, -0.15), (0.4, 0.35 * h), (0.22, 0.85 * h), (0.0, h), (-0.22, 0.85 * h), (-0.4, 0.35 * h)])
    PL.set()


n_runs = 0
q = QF + 0.045
while q < QC - 0.025:
    run, cell = [], None
    p = -1.3
    while p <= 1.3 + 1e-6:
        ci = int(math.floor((p + 1.3) / CW))
        ok = bed_ok(p, q, 0.03) and ((p + 1.3) % CW) > 0.014
        if ok and (cell is None or cell == ci):
            run.append(p)
            cell = ci
        else:
            if len(run) >= 3:
                role, h = CROPS[random.Random(cell * 31 + int((q - QF) / CH) * 7).randrange(len(CROPS))]
                crop_run(role, h, run[0], run[-1], q)
                n_runs += 1
            run, cell = ([p], ci) if ok else ([], None)
        p += 0.008
    if len(run) >= 3:
        role, h = CROPS[random.Random(cell * 31 + int((q - QF) / CH) * 7).randrange(len(CROPS))]
        crop_run(role, h, run[0], run[-1], q)
        n_runs += 1
    q += 0.036
print('SALINE crop runs', n_runs)


def hedge_line(a, b, h=1.3, t=0.9):
    """A clipped hedge from a to b ((p, q) points), in pieces where it runs through a bed."""
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.01))
    pts = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
    run = []
    for pp in pts + [None]:
        if pp is not None and bed_ok(pp[0], pp[1], 0.003):
            run.append(pp)
            continue
        if len(run) >= 3:
            (pa, qa), (pb, qb) = run[0], run[-1]
            xa, ya = tile(pa, qa)
            xb, yb = tile(pb, qb)
            Xm, Ym = (xa + xb) / 2 / S, (ya + yb) / 2 / S
            z = gz(Xm, Ym)
            K.turned_box('hedge', Xm, Ym, math.hypot(xb - xa, yb - ya) / S + 0.4, t, z - 0.2, z + h, math.atan2(yb - ya, xb - xa))
        run = []


for sp in (-1.0, 1.0):
    hedge_line((sp * 0.05, 0.13), (sp * 0.05, QC))                          # along the axis
    hedge_line((sp * (PL_ - 0.047), 0.03), (sp * (PL_ - 0.047), QC))         # inside the lime walks
    for off in (-0.042, 0.042):                                            # along the walks fanning out
        hedge_line((sp * (off * CD), PV - off * SD), (sp * (1.3 * SD + off * CD), PV + 1.3 * CD - off * SD))
for qh in (QF + 0.016, QX - 0.04, QX + 0.04, QC - 0.004):                  # before the apron, either side of the cross walk, the court's front
    hedge_line((-1.3, qh), (1.3, qh))


# ------------------------------------------------------------------ the limes down the court's sides
def lime(p, q, r=3.4):
    x, y = tile(p, q)
    if math.hypot(x, y) + r * S > 1.36:
        return
    X, Y = x / S, y / S
    z = gz(X, Y)
    role = 'lime' if rng.random() < 0.6 else 'lime2'
    zc = z + 2.2 + 0.85 * r                                # a low round head on a short trunk
    K.blob(role, X, Y, zc, r, 0.85)
    a0 = rng.uniform(0.0, 2 * math.pi)
    for k in range(3):
        a = a0 + 2.1 * k
        K.blob(role, X + 0.5 * r * math.cos(a), Y + 0.5 * r * math.sin(a), zc - 0.3 * r, r * 0.62, 0.85)
    K.box('trunk', X - 0.3, Y - 0.3, X + 0.3, Y + 0.3, z - 0.2, z + 2.6)
    land.occupy(x, y, r * S)


for sp in (-1.0, 1.0):
    for q in (0.12, 0.34, 0.56):
        lime(sp * PL_, q)


# ------------------------------------------------------------------ woods behind, clumps either side of the gate, drifts outside the court
def back(x, y):
    p, q = local(x, y)
    return 4.0 * (-q - 0.62) + 0.5 * nz(x, y, 2.2, 3.1)


wood(land, back, kind='broadleaf', size=0.06, density=2.0, cap=200, seed=21, gaps=0.06, colours=('#3f6a2c', '#4b7532', '#5a8238'),
     avoid=lambda x, y, r: in_foot(x, y, r))


def front(x, y):
    p, q = local(x, y)
    if q < 0.0:
        return -1.0
    if abs(p) < 0.48:
        return -1.0
    return max(4.0 * (q - QC - 0.06), 4.0 * (abs(p) - 1.16)) + 0.7 * nz(x, y, 3.2, 5.7) + 0.15


wood(land, front, kind='broadleaf', size=0.045, density=2.2, cap=140, seed=23, gaps=0.1, colours=('#3f6a2c', '#4b7532', '#5a8238'),
     avoid=lambda x, y, r: in_foot(x, y, r + 0.04))


def keep_off(x, y, r):
    p, q = local(x, y)
    return court_pq(p, q, x, y) or COURT.walk(x, y) or in_foot(x, y, r + 0.01)


grass_drifts(land, None, size=0.028, density=1.7, cap=400, seed=31, colours=('#739b45', '#83a74f', '#6a9140'), avoid=keep_off)


def front_band(x, y):
    p, q = local(x, y)
    return 4.0 * (q - QC - 0.04) + 3.0 * (math.hypot(x, y) - 1.3)


for seed in (37, 41):                                     # two passes, their drifts falling in different places, so the front rim is covered
    grass_drifts(land, front_band, size=0.05, density=4.0, cap=260, seed=seed, colours=('#5d8836', '#8ea64c', '#a0a457'), avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = []
for k in range(6):
    x, y = tile(rng.uniform(-0.015, 0.015), rng.uniform(0.15, 0.75))
    spots.append((x / S, y / S))
for k in range(6):
    x, y = tile(rng.uniform(-1.0, 1.0), QX + rng.uniform(-0.01, 0.01))
    if math.hypot(x, y) < 1.2:
        spots.append((x / S, y / S))
for k in range(4):
    x, y = tile(rng.uniform(-1.0, 1.0), rng.uniform(-0.05, 0.0))
    if not in_foot(x, y, 0.01):
        spots.append((x / S, y / S))
K.people([(X, Y, gz(X, Y)) for X, Y in spots], SC, seed=19)

MATS = {'stone': cavity(rubble('asStone', '#e2d6b6', '#cdc1a1', 1.1, 0.45, S, vary='#d8cbab'), 0.02, 0.5),
        'stoneDark': material('asStoneDark', '#c9bc9b', 0.9),
        'grotto': material('asGrotto', '#b5a888', 0.95, bump=1.0, bump_scale=200.0),
        'roof': material('asRoof', '#8a5a44', 0.85, vary='#7d503c', vary_scale=50.0, bump=0.3, bump_scale=500.0),
        'dark': material('asDark', '#2d2924', 0.9),
        'hedge': material('asHedge', '#476f30', 0.9, vary='#3f652b', vary_scale=40.0, bump=0.6, bump_scale=500.0),
        'lime': material('asLime', '#5f8a3a', 0.9, vary='#567f34', vary_scale=30.0),
        'lime2': material('asLime2', '#6a9442', 0.9, vary='#60893b', vary_scale=30.0),
        'trunk': material('asTrunk', '#5a4634', 0.9),
        'crop0': material('asCabbage', '#86a58a', 0.85, vary='#7a9a80', vary_scale=60.0, bump=0.6, bump_scale=600.0),
        'crop1': material('asLettuce', '#9cc35a', 0.85, vary='#90b852', vary_scale=60.0, bump=0.6, bump_scale=600.0),
        'crop2': material('asLeek', '#5f8445', 0.85, vary='#567a3e', vary_scale=60.0, bump=0.6, bump_scale=600.0),
        'crop3': material('asSquash', '#6e9a3a', 0.85, vary='#648f35', vary_scale=60.0, bump=0.6, bump_scale=600.0),
        'crop4': material('asMarigold', '#d8bf4c', 0.85, vary='#cdb244', vary_scale=60.0, bump=0.6, bump_scale=600.0),
        'crop5': material('asLavender', '#8f80b4', 0.85, vary='#8576aa', vary_scale=60.0, bump=0.6, bump_scale=600.0)}
K.build(MATS)
KB.build(MATS, name='dir')
render('royal-saltworks-of-arc-et-senans')
