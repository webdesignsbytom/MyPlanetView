# Schokland in the high-quality look (hq.py, parts.py), laid out in metres: Middelbuurt on the old island
# in the Zuiderzee, left high and dry when the Noordoostpolder was drained round it. On its terp on the
# ridge of the former island, the little white church of 1834, a hall church closed in three sides at its
# east end, tall round-arched windows of small panes, a tarred plinth, its roof of dark glazed tiles and a
# wooden roof turret with its spire and weathercock; the wider presbytery against its west end. In front
# of them, along the foot of the ridge where the sea once broke, the rows of oak piles of the palisade with
# boulders at their feet; to the right the old harbour, its walls of piles and planks round still water and
# a Zuiderzee botter moored in it, a tarred fisherman's house above; elms behind; the flat green polder in
# front with its track and straight ditch, sheep grazing, visitors.
# Run: blender -b --factory-startup -P schokland.py -- schokland-1024.png 1024 schokland.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1859)
PL = Plan(0.060, origin=(0.0, 0.0))
S = PL.S

M['scRidge'] = material('scRidge', '#7d9650', 0.95, vary='#71894a', vary_scale=12, bump=0.35, bump_scale=220)
M['scPolder'] = material('scPolder', '#8cab58', 0.95, vary='#7f9e4f', vary_scale=9, bump=0.3, bump_scale=240)
M['scGravel'] = material('scGravel', '#c9bea6', 0.95, vary='#bdb197', vary_scale=40, bump=0.3, bump_scale=300)
M['scMud'] = material('scMud', '#6c624d', 0.95, vary='#625843', vary_scale=20)
M['scWater'] = material('scWater', '#4c7f88', 0.06, vary='#588c93', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['scWhite'] = material('scWhite', '#f3f1ea', 0.85, vary='#ebe8df', vary_scale=6, bump=0.08, bump_scale=160)
M['scCream'] = material('scCream', '#ebe4d3', 0.85, vary='#e2dac7', vary_scale=6, bump=0.08, bump_scale=160)
M['scCornice'] = material('scCornice', '#dcd9cf', 0.7)
M['scPlinth'] = material('scPlinth', '#35383a', 0.8)
M['scRoof'] = banded(material('scRoof', '#4b525a', 0.45, vary='#434a52', vary_scale=14, coat=0.3), 'Z', 2 * math.pi / (20.0 * 0.32 * S), strength=0.5)
M['scRoof2'] = banded(material('scRoof2', '#5a5f63', 0.55, vary='#51565a', vary_scale=14), 'Z', 2 * math.pi / (20.0 * 0.3 * S), strength=0.5)
M['scSlate'] = material('scSlate', '#3f454b', 0.5)
M['scFrame'] = material('scFrame', '#f6f5f0', 0.5)
M['scGlass'] = material('scGlass', '#26323a', 0.1, coat=0.6)
M['scDoor'] = material('scDoor', '#2f5546', 0.5)
M['scGold'] = material('scGold', '#c9a24a', 0.3, metallic=0.9)
M['scDark'] = material('scDark', '#22262a', 0.9)
M['scPile'] = material('scPile', '#6d5d4b', 0.9, vary='#5d4f40', vary_scale=40, bump=0.5, bump_scale=300)
M['scPlank'] = banded(material('scPlank', '#5f5244', 0.9, vary='#54483b', vary_scale=30), 'Z', 2 * math.pi / (20.0 * 0.3 * S), strength=0.5)
M['scTar'] = boarded(material('scTar', '#2e2a27', 0.8, vary='#383330', vary_scale=20), 0.22 * S, 0.4)
M['scGranite'] = material('scGranite', '#8b857e', 0.85, vary='#9a938a', vary_scale=40, bump=0.4, bump_scale=120)
M['scBark'] = material('scBark', '#584a3d', 0.9)
M['scLeafA'] = material('scLeafA', '#5b7d38', 0.85, vary='#678a40', vary_scale=14)
M['scLeafB'] = material('scLeafB', '#4f7234', 0.85, vary='#5d8039', vary_scale=14)
M['scReed'] = material('scReed', '#b5a76a', 0.9, vary='#9f9a5a', vary_scale=20)
M['scWool'] = material('scWool', '#ece6d6', 0.95)
M['scSail'] = material('scSail', '#a08c6a', 0.9)
M['scVarnish'] = material('scVarnish', '#8a6a45', 0.45)
M['scDeck'] = material('scDeck', '#a38d6d', 0.8)


# ------------------------------------------------------------------ the ground: the ridge of the old island, its terp, the polder, the ditch, the harbour
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


ZR = 2.8                                          # the ridge above the polder
HX0, HX1, HY1 = 11.0, 18.0, 1.0                   # the old harbour's walls
DY = -18.7                                        # the ditch


def edge(X):
    """The old shoreline at the foot of the ridge."""
    return -12.5 + 0.8 * math.sin(X / 7.0 + 0.5)


def in_harbour(X, Y):
    return HX0 < X < HX1 and Y < HY1


def H(X, Y):
    e = edge(X)
    if in_harbour(X, Y) and Y > e - 1.5:
        return -0.8 * smooth((Y - e + 1.5) / 1.5)
    h = ZR * smooth((Y - e) / 4.5)
    q = math.hypot((X + 3.0) / 16.0, (Y - 2.0) / 9.0)
    h += 0.7 * smooth((1.5 - q) / 0.6) * smooth((Y - e) / 4.5)
    d = abs(Y - DY)
    if d < 1.4:
        h -= 0.9 * smooth((1.4 - d) / 0.6)
    return h


ZC = H(-3.0, 2.0)                                 # the church's floor on its terp


def on_path(X, Y):
    return abs(Y + 15.5) < 1.1 or (abs(X) < 0.9 and -15.5 < Y < -2.0) or (abs(Y + 4.6) < 0.75 and -16.5 < X < 10.5)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z < -0.15 * S:
        return 3
    if on_path(X, Y):
        return 2
    if Y < edge(X) + 0.3:
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['scRidge'], M['scPolder'], M['scGravel'], M['scMud']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.clipped('water', [(-40.0, DY - 0.75), (40.0, DY - 0.75), (40.0, DY + 0.75), (-40.0, DY + 0.75)], -1.0, -0.3)
K.clipped('water', [(HX0, edge(14.5) - 0.9), (HX1, edge(14.5) - 0.9), (HX1, HY1), (HX0, HY1)], -0.9, -0.25)
for k in range(90):                               # reeds along the ditch
    x = rng.uniform(-26.0, 26.0)
    y = DY + rng.choice((-1, 1)) * rng.uniform(0.55, 0.9)
    if PL.r(x, y) < PL.reach - 0.8 and abs(x) > 1.5:
        K.blob('reed', x, y, -0.1, rng.uniform(0.22, 0.32), 2.6)


# ------------------------------------------------------------------ the church, its three-sided east end, the roof turret
CX0, CE, CY0, CY1, CW, RISE = -7.0, 7.0, -2.0, 6.0, 6.2, 4.6
CYM = (CY0 + CY1) / 2
ZE = ZC + CW - 0.05
NAVE = [(CX0, CY0), (CE, CY0), (CE, CY1), (CX0, CY1)]
K.box('white', CX0, CY0, CE, CY1, ZC - 0.6, ZC + CW)
K.band('plinth', NAVE, ZC - 0.6, ZC + 0.6, 0.14)
K.band('cornice', NAVE, ZC + CW - 0.35, ZC + CW, 0.25)
K.apse(CE, CYM, 3.464, ZC + CW, RISE, 0.0, wall='white', roof='roof', trim='cornice', recess='dark', sides=3, plinth=0)
APSE = [(CE, CY0), (CE + 3.464, CYM - 2.0), (CE + 3.464, CYM + 2.0), (CE, CY1)]
K.band('plinth', APSE, ZC - 0.6, ZC + 0.6, 0.14)
K.prism_x('roof', CX0 - 0.3, CE, [(CY0 - 0.5, ZE - 0.25), (CY1 + 0.5, ZE - 0.25), (CY1 + 0.5, ZE), (CYM, ZE + RISE), (CY0 - 0.5, ZE)])


def church_window(x, y, nx, ny):
    """A tall round-arched window of small panes in a white frame, its sill."""
    z, w, h = ZC + 1.7, 1.25, 3.0
    K.window(x, y, z, w, h, nx, ny, 'round', frame='frame', glass='glass', sill=True, bars=False, depth=0.26)
    K.opening('frame', x, y, z, 0.07, h + w / 2 - 0.05, nx, ny, 'rect', 0.38)
    for j in range(1, 6):
        K.opening('frame', x, y, z + 0.6 * j, w, 0.06, nx, ny, 'rect', 0.38)


for x in (-4.9, -2.5, 2.5, 4.9):
    church_window(x, CY0, 0.0, -1.0)
for a in (-60.0, 0.0, 60.0):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    church_window(CE + 3.464 * c, CYM + 3.464 * s_, c, s_)
K.opening('cornice', 0.0, CY0, ZC, 2.2, 3.6, 0.0, -1.0, 'round', 0.26)        # the door, its fanlight
K.opening('glass', 0.0, CY0, ZC, 1.6, 3.3, 0.0, -1.0, 'round', 0.32)
K.opening('door', 0.0, CY0, ZC, 1.6, 2.5, 0.0, -1.0, 'rect', 0.34)
K.opening('frame', 0.0, CY0, ZC + 2.5, 1.6, 0.1, 0.0, -1.0, 'rect', 0.38)
K.opening('frame', 0.0, CY0, ZC + 2.6, 0.06, 0.7, 0.0, -1.0, 'rect', 0.38)
K.opening('plinth', 0.0, CY0, ZC, 0.05, 2.5, 0.0, -1.0, 'rect', 0.38)
K.box('granite', -1.5, CY0 - 1.0, 1.5, CY0, ZC - 0.6, ZC + 0.12)
K.box('granite', -1.8, CY0 - 1.5, 1.8, CY0 - 0.9, ZC - 0.6, ZC - 0.06)

TX, TZ = -5.4, ZE + RISE                          # the roof turret on the ridge
K.box('white', TX - 0.8, CYM - 0.8, TX + 0.8, CYM + 0.8, TZ - 1.6, TZ + 1.4)
K.box('cornice', TX - 0.95, CYM - 0.95, TX + 0.95, CYM + 0.95, TZ + 1.4, TZ + 1.6)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    K.opening('dark', TX + 0.8 * nx, CYM + 0.8 * ny, TZ + 0.2, 0.7, 1.0, nx, ny, 'round', 0.2)
    for j in range(4):
        K.opening('white', TX + 0.8 * nx, CYM + 0.8 * ny, TZ + 0.3 + 0.22 * j, 0.7, 0.06, nx, ny, 'rect', 0.24)
lathe('scLantern', M['scWhite'], [(0.0, 0.0), (0.62 * S, 0.0), (0.62 * S, 1.0 * S), (0.72 * S, 1.05 * S), (0.72 * S, 1.18 * S), (0.0, 1.18 * S)], PL.p(TX, CYM, TZ + 1.6), segs=8)
lathe('scSpire', M['scSlate'], [(0.0, 0.0), (0.78 * S, 0.0), (0.55 * S, 0.5 * S), (0.12 * S, 2.6 * S), (0.0, 2.7 * S)], PL.p(TX, CYM, TZ + 2.78), segs=8)
lathe('scBall', M['scGold'], [(0.0, 0.0), (0.12 * S, 0.06 * S), (0.17 * S, 0.17 * S), (0.12 * S, 0.29 * S), (0.0, 0.34 * S)], PL.p(TX, CYM, TZ + 5.45), segs=12, smooth=True)
K.box('dark', TX - 0.04, CYM - 0.04, TX + 0.04, CYM + 0.04, TZ + 5.75, TZ + 6.6)
K.relief('gold', TX, CYM, 0.0, -1.0, -0.03, 0.03, [(-0.45, 6.25 + TZ), (0.2, 6.15 + TZ), (0.45, 6.4 + TZ), (0.2, 6.5 + TZ), (-0.1, 6.65 + TZ), (-0.45, 6.4 + TZ)])
for x in (TX - 0.75, TX + 0.75):                  # the turret's corner boards
    K.box('cornice', x - 0.06, CYM - 0.86, x + 0.06, CYM - 0.74, TZ - 1.6, TZ + 1.4)

# the presbytery, wider and lower, against the church's west end
PX0, PX1, PY0, PY1, PH = -16.0, CX0, -3.5, 7.5, 4.6
PO = [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)]
K.box('cream', PX0, PY0, PX1, PY1, ZC - 0.6, ZC + PH)
K.band('plinth', PO, ZC - 0.6, ZC + 0.55, 0.12)
K.band('cornice', PO, ZC + PH - 0.35, ZC + PH, 0.25)
K.hip('roof2', PX0, PY0, PX1, PY1, ZC + PH - 0.05, 4.2, over=0.5)
for x in (-14.6, -12.7, -8.9):
    K.window(x, PY0, ZC + 1.0, 1.1, 2.0, 0.0, -1.0, frame='frame', glass='glass', depth=0.22)
    for s in (-1, 1):
        K.opening('door', x + s * 0.9, PY0, ZC + 0.95, 0.55, 2.1, 0.0, -1.0, 'rect', 0.24)
K.opening('frame', -10.8, PY0, ZC, 1.5, 2.9, 0.0, -1.0, 'rect', 0.24)
K.opening('door', -10.8, PY0, ZC, 1.1, 2.3, 0.0, -1.0, 'rect', 0.3)
K.opening('glass', -10.8, PY0, ZC + 2.4, 1.1, 0.4, 0.0, -1.0, 'rect', 0.3)
K.box('granite', -11.8, PY0 - 0.9, -9.8, PY0, ZC - 0.6, ZC + 0.12)
for y in (-0.6, 4.6):
    K.window(PX0, y, ZC + 1.0, 1.1, 2.0, -1.0, 0.0, frame='frame', glass='glass', depth=0.22)
for x in (PX0 + 2.0, PX1 - 2.6):
    K.chimney(x, (PY0 + PY1) / 2, ZC + PH + 2.2, 3.0, 0.8, 'cream', 'cornice')

# the white fence of the churchyard, the boulders on the ridge
for x0, x1 in ((-17.0, -1.2), (1.2, 10.4)):
    y = -6.2
    n = int((x1 - x0) / 1.8)
    for j in range(n + 1):
        x = x0 + (x1 - x0) * j / n
        K.box('frame', x - 0.07, y - 0.07, x + 0.07, y + 0.07, H(x, y) - 0.3, H(x, y) + 1.05)
    for z in (0.45, 0.9):
        K.box('frame', x0, y - 0.04, x1, y + 0.04, H(x0, y) + z, H(x0, y) + z + 0.1)
for x, y, r in ((-19.5, -7.0, 0.9), (-18.2, -7.6, 0.6), (8.8, -8.4, 0.7), (-21.0, 2.0, 1.0), (4.0, -8.8, 0.55)):
    K.blob('granite', x, y, H(x, y) + 0.1, r, 0.6)


# ------------------------------------------------------------------ the palisade along the old shoreline, the harbour's walls
def pile(x, y, z0, z1, r=0.15):
    K.solid('pile', [(x + r * math.cos(math.pi * k / 3), y + r * math.sin(math.pi * k / 3)) for k in range(6)], z0, z1)


x = -26.0
while x < HX0 - 0.4:
    for row, dy in enumerate((-0.6, -0.25)):
        xx = x + 0.17 * row
        y = edge(xx) + dy
        if PL.r(xx, y) < PL.reach - 0.5 and not (abs(xx) < 1.2):
            pile(xx, y, H(xx, y) - 0.6, H(xx, y) + rng.uniform(0.9, 1.7) - 0.3 * row)
    y = edge(x) - 1.1
    if rng.random() < 0.5 and PL.r(x, y) < PL.reach - 1.0 and abs(x) > 1.5:
        K.blob('granite', x, y, H(x, y) + 0.05, rng.uniform(0.3, 0.55), 0.6)
    x += 0.34
x = HX1 + 0.6
while x < 26.0:
    y = edge(x) - 0.5
    if PL.r(x, y) < PL.reach - 0.5:
        pile(x, y, H(x, y) - 0.6, H(x, y) + rng.uniform(0.9, 1.6))
    x += 0.34


def pile_wall(ax, ay, bx, by, nx, ny):
    """A harbour wall: planks behind, piles on the water side, their heads above the ridge's edge."""
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    n = int(L / 0.38)
    for j in range(n + 1):
        t = j / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        top = max(0.4, H(px - nx * 0.8, py - ny * 0.8)) + 0.35 + 0.08 * (j % 3)
        pile(px + nx * 0.16, py + ny * 0.16, -0.95, top, 0.16)
    for k in range(4):
        t0, t1 = k / 4, (k + 1) / 4
        x0, y0 = ax + (bx - ax) * t0, ay + (by - ay) * t0
        x1, y1 = ax + (bx - ax) * t1, ay + (by - ay) * t1
        top = max(0.4, H(x0 - nx * 0.8, y0 - ny * 0.8), H(x1 - nx * 0.8, y1 - ny * 0.8))
        K.turned_box('plank', (x0 + x1) / 2 - nx * 0.1, (y0 + y1) / 2 - ny * 0.1, math.hypot(x1 - x0, y1 - y0) + 0.05, 0.2, -0.95, top + 0.1, a)


EH = edge(14.5) - 1.0
pile_wall(HX0, EH, HX0, HY1, 1.0, 0.0)
pile_wall(HX1, EH, HX1, HY1, -1.0, 0.0)
pile_wall(HX0, HY1, HX1, HY1, 0.0, -1.0)
for x, y in ((12.6, -3.0), (16.4, -7.5), (12.6, -9.0)):   # mooring posts
    pile(x, y, -0.95, 1.0, 0.18)

# the botter, a Zuiderzee fishing boat, moored in the harbour
BX, BY, BL, BB = 14.6, -4.6, 9.0, 3.0
HULL = []
for k in range(24):
    t = 2 * math.pi * k / 24
    c, s_ = math.cos(t), math.sin(t)
    HULL.append((BX + BB / 2 * math.copysign(abs(c) ** 0.7, c), BY + BL / 2 * math.copysign(abs(s_) ** 0.55, s_)))
K.solid('tar', offset_outline(HULL, -0.35), -0.75, -0.1)       # the hull, flaring out to its tarred sides
K.solid('tar', HULL, -0.1, 0.45)
BOW = [(x, y) for x, y in HULL if y > BY + BL / 2 - 1.7]
K.solid('tar', BOW, 0.45, 0.8)                    # the high, bluff bow
K.band('varnish', HULL, 0.22, 0.38, 0.05)        # the varnished strake
K.solid('deck', offset_outline(HULL, -0.2), 0.45, 0.5)
for sd in (-1, 1):                                # the leeboards, hauled up
    K.relief('tar', BX + sd * BB / 2, BY + 0.9, float(sd), 0.0, 0.03, 0.15, [(-0.45, 0.6), (0.45, 0.6), (1.1, -0.3), (-1.1, -0.3)])
K.box('tar', BX - 0.08, BY - BL / 2 - 0.45, BX + 0.08, BY - BL / 2 + 0.15, -0.6, 0.75)      # the rudder and tiller
tube('scTiller', M['scVarnish'], [PL.p(BX, BY - BL / 2 - 0.2, 0.75), PL.p(BX, BY - BL / 2 + 1.6, 1.05)], 0.05 * S)
K.box('dark', BX - 0.6, BY - 2.9, BX + 0.6, BY - 2.0, 0.5, 0.8)                             # the hatch
MZ = 9.2                                          # the mast, the boom and gaff lowered with the sail furled between
column('scMast', M['scVarnish'], *PL.xy(BX, BY + 1.6), PL.p(0, 0, 0.5).z, MZ * S, 0.11 * S, segs=10)
tube('scBoom', M['scVarnish'], [PL.p(BX, BY + 1.5, 1.45), PL.p(BX, BY - 3.6, 1.6)], 0.07 * S)
tube('scSail', M['scSail'], [PL.p(BX, BY + 1.45, 1.62), PL.p(BX, BY - 1.0, 1.72), PL.p(BX, BY - 3.4, 1.78)], 0.15 * S)
tube('scGaff', M['scVarnish'], [PL.p(BX, BY + 1.5, 1.95), PL.p(BX, BY - 2.4, 2.0)], 0.06 * S)
for ex, ey, ez in ((BX, BY + BL / 2 - 0.1, 0.8), (BX - BB / 2 + 0.1, BY + 1.3, 0.45), (BX + BB / 2 - 0.1, BY + 1.3, 0.45), (BX, BY - BL / 2 + 0.3, 0.5)):
    tube(f'scStay{ex:.1f}{ey:.1f}', M['scDark'], [PL.p(BX, BY + 1.6, 0.5 + MZ - 0.3), PL.p(ex, ey, ez)], 0.025 * S)
K.relief('sail', BX, BY + 1.6, 1.0, 0.0, -0.02, 0.02, [(-0.05, 0.5 + MZ - 0.1), (-1.1, 0.5 + MZ - 0.25), (-0.05, 0.5 + MZ - 0.4)])

# the fisherman's house above the harbour, tarred boards, white windows
FX0, FX1, FY0, FY1 = 11.5, 17.5, 4.5, 9.5
zf = min(H(FX0, FY0), H(FX1, FY0), H(FX0, FY1), H(FX1, FY1))
K.box('tar', FX0, FY0, FX1, FY1, zf - 0.5, zf + 2.9)
K.band('plinth', [(FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1)], zf - 0.5, zf + 0.4, 0.1)
K.prism_x('roof2', FX0 - 0.35, FX1 + 0.35, [(FY0 - 0.4, zf + 2.75), (FY1 + 0.4, zf + 2.75), (FY1 + 0.4, zf + 2.9), ((FY0 + FY1) / 2, zf + 2.9 + (FY1 - FY0) * 0.55), (FY0 - 0.4, zf + 2.9)])
for x in (12.8, 16.2):
    K.window(x, FY0, zf + 0.9, 0.9, 1.2, 0.0, -1.0, frame='frame', glass='glass', depth=0.2)
K.opening('frame', 14.5, FY0, zf, 1.2, 2.2, 0.0, -1.0, 'rect', 0.22)
K.opening('door', 14.5, FY0, zf, 0.9, 2.0, 0.0, -1.0, 'rect', 0.28)
K.relief('frame', FX0, (FY0 + FY1) / 2, -1.0, 0.0, -0.05, 0.08, [(-2.6, zf + 2.85), (2.6, zf + 2.85), (0.0, zf + 2.9 + (FY1 - FY0) * 0.55)])
K.relief('tar', FX0, (FY0 + FY1) / 2, -1.0, 0.0, -0.05, 0.1, [(-2.35, zf + 2.95), (2.35, zf + 2.95), (0.0, zf + 2.75 + (FY1 - FY0) * 0.5)])
K.chimney(FX1 - 1.0, (FY0 + FY1) / 2, zf + 4.6, 1.4, 0.6, 'plinth', 'frame')


# ------------------------------------------------------------------ elms behind, sheep, visitors
LEAVES = {'A': [], 'B': []}                       # the crowns' blobs, made smoother than the kit's


def elm(x, y, seed):
    """An elm: a trunk forking into a high, rounded crown."""
    lr = random.Random(seed)
    z = H(x, y)
    sc = lr.uniform(1.25, 1.5)
    tube(f'scTrunk{seed}', M['scBark'], [PL.p(x, y, z - 0.3), PL.p(x + 0.2, y - 0.1, z + 2.6 * sc), PL.p(x - 0.1, y + 0.2, z + 3.8 * sc)], 0.3 * S)
    for k in range(7):
        a = 2 * math.pi * k / 7 + lr.uniform(-0.3, 0.3)
        LEAVES[lr.choice('AB')].append((PL.p(x + 1.1 * sc * math.cos(a), y + 1.1 * sc * math.sin(a), z + 4.6 * sc + lr.uniform(-0.3, 0.5)), lr.uniform(1.15, 1.4) * sc * S, 0.85))
    LEAVES['A'].append((PL.p(x, y, z + 5.6 * sc), 1.3 * sc * S, 0.8))


TREES = [(-21.0, 6.0), (-18.0, 12.0), (-12.5, 14.0), (-6.5, 12.5), (-1.0, 14.5), (5.0, 12.5), (10.5, 14.0), (-14.0, 19.5), (-7.0, 19.0), (0.0, 20.0),
         (7.0, 19.0), (14.0, 17.0), (19.5, 11.0), (-22.5, -1.0), (20.5, 5.0)]
for k, (x, y) in enumerate(TREES):
    if PL.r(x, y) < PL.reach - 3.2:
        elm(x, y, 40 + k)
for key, blobs in LEAVES.items():
    blob_cloud('scLeaf' + key, M['scLeaf' + key], blobs, subdivisions=3)


def sheep(x, y, a):
    z = H(x, y)
    c, s_ = math.cos(a), math.sin(a)
    for u in (-0.28, 0.22):
        K.blob('wool', x + u * c, y + u * s_, z + 0.72, 0.44, 0.8)
    K.blob('dark', x + 0.72 * c, y + 0.72 * s_, z + 0.82, 0.2, 1.1)
    for u in (-0.4, 0.35):
        for v in (-0.18, 0.18):
            px, py = x + u * c - v * s_, y + u * s_ + v * c
            K.box('dark', px - 0.05, py - 0.05, px + 0.05, py + 0.05, z - 0.1, z + 0.45)


for x, y, a in ((-14.0, -21.5, 0.4), (-11.5, -22.6, 2.6), (-6.0, -21.2, 1.2), (6.5, -21.8, -0.5), (9.5, -22.5, 3.0), (-18.0, -13.2, 1.0), (-8.5, -9.6, 2.2),
                (21.0, -9.0, 0.3), (-20.5, -4.5, -1.2)):
    if PL.r(x, y) < PL.reach - 1.2:
        sheep(x, y, a)

spots = [(0.3, -9.0, H(0.3, -9.0)), (-0.4, -12.5, H(-0.4, -12.5)), (-4.0, -4.6, H(-4.0, -4.6)), (5.5, -4.6, H(5.5, -4.6)), (8.6, -15.4, H(8.6, -15.4)),
         (-8.0, -15.6, H(-8.0, -15.6)), (12.0, 1.8, H(12.0, 2.2))]
K.people(spots, PL.people_scale(1.0), seed=1859)

K.build({'white': M['scWhite'], 'cream': M['scCream'], 'cornice': M['scCornice'], 'plinth': M['scPlinth'], 'roof': M['scRoof'], 'roof2': M['scRoof2'],
         'frame': M['scFrame'], 'glass': M['scGlass'], 'door': M['scDoor'], 'gold': M['scGold'], 'dark': M['scDark'], 'pile': M['scPile'],
         'plank': M['scPlank'], 'tar': M['scTar'], 'granite': M['scGranite'], 'reed': M['scReed'],
         'wool': M['scWool'], 'water': M['scWater'], 'varnish': M['scVarnish'], 'deck': M['scDeck'], 'sail': M['scSail']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the church's long side turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('schokland')
