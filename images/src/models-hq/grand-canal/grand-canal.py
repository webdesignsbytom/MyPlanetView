# The Grand Canal at Hangzhou, China, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model: Gongchen Bridge in the middle, its three round stone arches (the middle one the widest)
# on two slender piers with their cutwaters, the arch rings of alternating voussoirs and their keystones, the humped
# roadway climbing in steps to its crown between low stone parapets and their posts; the canal running straight
# across the tile from the back left to the front right between quays of stone flags with their railings, which end
# inside the rim; a barge and a small boat on it; on both banks rows of white-rendered houses under dark tile roofs,
# their stepped gable walls (the horse-head walls) with their doors and lattice windows to the camera; willows in
# groups along the quays, the grass, and people on the bridge and the quays.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P grand-canal.py -- grand-canal-1024.png 1024 grand-canal.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)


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


def ccw(poly):
    """The outline turned anticlockwise."""
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return poly if a > 0 else poly[::-1]


PL = HPlan(0.027)
S = PL.S
K = Kit(PL)
PHI = math.radians(35.0)                                   # the canal's line, turned from the view's axis
DX, DY = math.sin(PHI), -math.cos(PHI)                     # downstream, towards the front right
NX, NY = -DY, DX                                           # across it, towards the back-right bank
LEVEL = -0.02                                              # the water, tile units under the ground
ZW = LEVEL / S                                             # the water, metres
CW = 34.0                                                  # the canal's width, metres
QW = 6.5                                                   # the quays' depth, metres
QT = -0.35                                                 # the quays' top, metres

# ------------------------------------------------------------------ the land and the canal
land = Land(grass=('#618d47', '#568041'), earth='#5e8b46', cut='#5c8644')
CANAL = meander_river(land, [(-2.0 * DX, -2.0 * DY), (2.0 * DX, 2.0 * DY)], width=CW * S, depth=0.03, level=LEVEL, wiggle=0.0, seed=5,
                      bar='pebble', reeds=0, riffles=0, colour='#4d837c')
land.build()


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(x * S, y * S) / S


def edge(k, side, off=0.0):
    """The point `off` metres back from the water's edge on a bank (+1 the back right, -1 the front left) at sample k."""
    f = CANAL.F[k]
    v = side * (1.0 if f[2] * NX + f[3] * NY >= 0.0 else -1.0)
    hw = CANAL.hwIn[k] if v * CANAL.ins[k] > 0.0 else CANAL.hwOut[k]
    return f[0] / S + f[2] * v * (hw / S + off), f[1] / S + f[3] * v * (hw / S + off)


def across(x, y):
    """Metres from the canal's line towards the back-right bank."""
    return x * NX + y * NY


def along(x, y):
    """Metres along the canal, downstream from the bridge's line."""
    return x * DX + y * DY


# ------------------------------------------------------------------ materials
MATS = {'bridge': material('gcBridge', '#a9a597', 0.88, vary='#9e9a8c', vary_scale=70, bump=0.5, bump_scale=700),
        'ringA': material('gcRingA', '#9a9586', 0.88, vary='#908b7d', vary_scale=60, bump=0.4, bump_scale=700),
        'ringB': material('gcRingB', '#8c877a', 0.88, vary='#837e71', vary_scale=60, bump=0.4, bump_scale=700),
        'key': material('gcKey', '#bdb8a9', 0.85),
        'para': material('gcParapet', '#b8b3a5', 0.88, vary='#aca799', vary_scale=60, bump=0.3, bump_scale=600),
        'step': material('gcStep', '#aeaa9c', 0.9, vary='#a29e90', vary_scale=60, bump=0.3, bump_scale=600),
        'step2': material('gcStep2', '#a3a092', 0.9, vary='#989588', vary_scale=60, bump=0.3, bump_scale=600),
        'foot': material('gcFoot', '#848276', 0.9, vary='#7a786d', vary_scale=50, bump=0.4, bump_scale=600),
        'quay': material('gcQuay', '#b7b2a5', 0.9, vary='#aca799', vary_scale=50, bump=0.25, bump_scale=600),
        'quay2': material('gcQuay2', '#aaa597', 0.9, vary='#a09b8e', vary_scale=50, bump=0.25, bump_scale=600),
        'rail': material('gcRail', '#bfbaac', 0.85),
        'tile': material('gcTile', '#474c52', 0.8, vary='#3f4449', vary_scale=40, bump=0.3, bump_scale=500),
        'ridge': material('gcRidge', '#35393e', 0.8),
        'plinth': material('gcPlinth', '#8f8c85', 0.9, vary='#86837c', vary_scale=40, bump=0.3, bump_scale=500),
        'wood': material('gcWood', '#5b3d2a', 0.75, vary='#523726', vary_scale=40),
        'lattice': material('gcLattice', '#2f2a26', 0.9),
        'door': material('gcDoor', '#4a3222', 0.8),
        'hull': material('gcHull', '#3b3f42', 0.7),
        'cabin': material('gcCabin', '#d6d1c6', 0.8),
        'deckline': material('gcDeckline', '#9a9078', 0.8),
        'dark': material('gcDark', '#262423', 0.95)}
for k, c in enumerate(('#ebe7de', '#e2ddd2', '#d8d3c8')):
    MATS[f'w{k}'] = material(f'gcWall{k}', c, 0.85, vary=c, vary_scale=40, bump=0.15, bump_scale=600)

# ------------------------------------------------------------------ Gongchen Bridge: three arches over the canal, its humped road in steps
K0 = CANAL.local(0.0, 0.0)[0]
UP, UM = across(*edge(K0, 1)), across(*edge(K0, -1))
UC, T = (UP + UM) / 2, UP - UM                             # the water's middle along the bridge, and the span between its banks
F = T / 39.1
PW = 2.8 * F                                               # the piers' width
SS = (T - 2 * PW) / 3.35                                   # the side arches' span, the middle one 1.35 times it
RC, RS = 1.35 * SS / 2, SS / 2
ZSC, ZSS = ZW + 2.5 * F, ZW + 2.0 * F                       # the springings of the middle arch and of the side arches
ZB = ZW - 2.2                                              # the bridge's foot, under the canal's bed
ZC, Z0, UE, W, RT = ZW + 11.3 * F, 0.25, 36.0, 7.0, 0.75
BX, BY = UC * NX, UC * NY                                  # the bridge's middle


def deck(u):
    """The roadway's height over the ground, metres, at u along the bridge from its middle."""
    return Z0 + (ZC - Z0) * math.cos(math.pi * min(abs(u), UE) / (2 * UE)) ** 1.2


def arc(cu, r, zs, n=24):
    return [(cu + r * math.cos(math.pi * (1 - i / n)), zs + r * math.sin(math.pi * (1 - i / n))) for i in range(n + 1)]


ARCHES = [(-(RC + PW + RS), RS, ZSS), (0.0, RC, ZSC), (RC + PW + RS, RS, ZSS)]   # (middle along the bridge, radius, springing)
print('BRIDGE span', round(T, 1), 'arches', round(2 * RS, 1), round(2 * RC, 1), 'clearance',
      round(min(deck(cu + (r + RT) * math.cos(t)) - zs - (r + RT) * math.sin(t) for cu, r, zs in ARCHES for t in [i * math.pi / 20 for i in range(21)]), 2))
PL.set(BX, BY, PHI)
prof = [(-UE, ZB)]
for cu, r, zs in ARCHES:
    prof += [(cu - r, ZB)] + arc(cu, r, zs) + [(cu + r, ZB)]
prof += [(UE, ZB)] + [(UE - 2 * UE * i / 96, deck(UE - 2 * UE * i / 96)) for i in range(97)]
K.relief('bridge', 0.0, -W / 2, 0.0, -1.0, -W, 0.0, prof)
for cu, r, zs in ARCHES:                                   # the rings of voussoirs, a keystone at the top, on both faces
    n = 17 if r > 6.0 else 13
    for i in range(n):
        t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
        q = [(cu + r * math.cos(t), zs + r * math.sin(t)) for t in (t0, t1)] + [(cu + (r + RT) * math.cos(t), zs + (r + RT) * math.sin(t)) for t in (t1, t0)]
        role = 'key' if i == n // 2 else ('ringA' if i % 2 else 'ringB')
        K.relief(role, 0.0, -W / 2, 0.0, -1.0, -0.06, 0.18, ccw(q))
        K.relief(role, 0.0, W / 2, 0.0, 1.0, -0.06, 0.18, ccw([(-u, z) for u, z in q]))
for sx in (-1, 1):                                         # the piers' cutwaters, in the darker stone of the waterline
    a, b = sorted((sx * RC, sx * (RC + PW)))
    for fy in (-1, 1):
        K.solid('foot', ccw([(a, fy * W / 2), ((a + b) / 2, fy * (W / 2 + 0.9 * PW)), (b, fy * W / 2)]), ZB, ZW + 1.4 * F)
US = [-UE + 2 * UE * i / 96 for i in range(97)]
band = [(u, deck(u)) for u in US] + [(u, deck(u) + 0.85) for u in reversed(US)]
K.relief('para', 0.0, -W / 2, 0.0, -1.0, -0.35, 0.05, band)
K.relief('para', 0.0, W / 2, 0.0, 1.0, -0.35, 0.05, ccw([(-u, z) for u, z in band]))
u = -UE + 1.2
while u < UE - 1.0:                                        # the parapets' posts and their caps
    for fy in (-1, 1):
        y0, y1 = sorted((fy * (W / 2 + 0.1), fy * (W / 2 - 0.4)))
        K.box('para', u - 0.2, y0, u + 0.2, y1, deck(u), deck(u) + 1.15)
        K.box('key', u - 0.26, y0 - 0.06, u + 0.26, y1 + 0.06, deck(u) + 1.15, deck(u) + 1.3)
    u += 2.4
u, k = -UE + 0.5, 0
while u < UE:                                              # the steps up to the crown
    K.box('step' if k % 2 else 'step2', u - 0.42, -W / 2 + 0.38, u + 0.42, W / 2 - 0.38, deck(u) - 0.5, deck(u) + 0.1)
    u += 0.85
    k += 1
PL.set()


def on_bridge(x, y, pad):
    """Whether (x, y) metres falls on the bridge, or pad metres round it."""
    u, v = across(x - BX, y - BY), -along(x - BX, y - BY)
    return abs(u) < UE + pad and abs(v) < W / 2 + pad


# ------------------------------------------------------------------ the quays: stone flags along both banks, their railings, ending inside the rim
STEP = max(4, round(3.0 * S / CANAL.ds))
RES = []                                                   # the ground kept clear of houses and grass: (x, y, r) metres
for side in (1, -1):
    run = []
    for k in range(0, len(CANAL.P) - STEP, STEP):
        ok = False
        for row in range(2):
            o0, o1 = -0.3 + row * QW / 2, -0.3 + (row + 1) * QW / 2
            quad = [edge(k, side, o0), edge(k + STEP, side, o0), edge(k + STEP, side, o1), edge(k, side, o1)]
            cx, cy = sum(x for x, _ in quad) / 4, sum(y for _, y in quad) / 4
            if any(math.hypot(x, y) > PL.reach - 3.5 for x, y in quad) or on_bridge(cx, cy, 0.4):
                continue
            ok = True
            flag = [(cx + (x - cx) * 0.97, cy + (y - cy) * 0.96) for x, y in quad]
            K.solid('quay' if (k // STEP + row) % 3 else 'quay2', ccw(flag), ZW - 1.2 if row == 0 else ZW - 0.6, QT)
        if ok and not on_bridge(*edge(k, side), 1.0):
            run.append(edge(k, side, 0.05))
        elif len(run) > 1:
            K.parapet(run, QT, h=0.85, spacing=2.4, role='rail')
            run = []
        else:
            run = []
    if len(run) > 1:
        K.parapet(run, QT, h=0.85, spacing=2.4, role='rail')

# ------------------------------------------------------------------ the houses on both banks, their horse-head gables to the camera
WILLOWS = ((-41.0, -1, 6.0), (-41.0, 1, 6.0), (39.0, 1, 5.5))   # (along, bank, radius): at the rows' ends, upstream and downstream
WPOS = []
for s, side, r in WILLOWS:
    hw = abs(across(*edge(CANAL.local(s * DX * S, s * DY * S)[0], side)))
    x, y = s * DX + side * (hw + QW + 2.5 + 0.5 * r) * NX, s * DY + side * (hw + QW + 2.5 + 0.5 * r) * NY
    WPOS.append((x, y, r))
    RES.append((x, y, 0.5 * r))
WRES = [(x, y, 0.5 * r) for x, y, r in WPOS]


def jiangnan(k, w, d, h, tone):
    """A canal-side house about its own frame: white walls on a stone plinth, the dark tile roof along it, the stepped
    gable walls rising over it at both ends, the door and the lattice windows in the gable to the camera."""
    x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    rise = 0.3 * w
    K.box(tone, x0, y0, x1, y1, -0.4, h)
    K.band('plinth', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.4, 0.55, 0.06)
    roof = [(x0 - 0.45, h - 0.15), (x0 - 0.45, h + 0.05), (-0.5 * w, h + 0.05), (-0.25 * w, h + 0.42 * rise), (0.0, h + rise),
            (0.25 * w, h + 0.42 * rise), (x1 + 0.45, h + 0.05), (x1 + 0.45, h - 0.15), (0.0, h + rise - 0.35)]
    K.prism_y('tile', y0 + 0.2, y1 - 0.2, ccw(roof))
    K.box('ridge', -0.2, y0 + 0.2, 0.2, y1 - 0.2, h + rise - 0.05, h + rise + 0.3)
    for xa, ya, xb in ((x0 - 0.1, y0, x1 + 0.1), (x1 + 0.1, y1, x0 - 0.1)):
        K.stepped_gable(tone, xa, ya, xb, ya, h, rise + 1.3, steps=2, d0=-0.25, d1=0.25, coping='tile')
    if k % 3 == 1 and w > 6.6:                                  # a shopfront of boards on the canal, else a door and two little windows
        K.relief('wood', 0.0, y0, 0.0, -1.0, -0.05, 0.1, [(x0 + 0.5, 0.55), (x1 - 0.5, 0.55), (x1 - 0.5, 3.0), (x0 + 0.5, 3.0)])
        for i in range(1, int(w - 1.0)):
            K.relief('door', x0 + 0.5 + i, y0, 0.0, -1.0, 0.1, 0.14, [(-0.05, 0.6), (0.05, 0.6), (0.05, 2.95), (-0.05, 2.95)])
        K.opening('dark', 0.0, y0, 0.55, 1.4, 2.2, 0.0, -1.0, 'rect', 0.2)
    else:
        K.opening('door', 0.0, y0, 0.0, 1.3, 2.4, 0.0, -1.0, 'rect', 0.25)
        K.relief('plinth', 0.0, y0, 0.0, -1.0, -0.05, 0.14, [(-0.95, 0.0), (0.95, 0.0), (0.95, 2.7), (-0.95, 2.7)])
        for sx in (-1, 1):
            K.window(sx * w * 0.3, y0, 1.3, 0.7, 0.9, 0.0, -1.0, frame='wood', glass='lattice', sill=False, bars=True, depth=0.15)
    K.prism_x('tile', -1.5, 1.5, ccw([(y0 - 0.9, 3.0), (y0, 3.4), (y0, 3.6), (y0 - 0.9, 3.2)]))
    for sx in (-1, 1):
        K.window(sx * w * 0.24, y0, 4.3, 1.0, 1.1, 0.0, -1.0, frame='wood', glass='lattice', sill=False, bars=True, depth=0.15)


def house_ok(x0, y0, x1, y1):
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if any(math.hypot(x, y) > PL.reach - 2.0 for x, y in corners):
        return False
    sides = [across(x, y) for x, y in corners]
    if min(sides) < 0.0 < max(sides):
        return False
    side = 1 if sides[0] > 0.0 else -1
    k = CANAL.local((x0 + x1) / 2 * S, (y0 + y1) / 2 * S)[0]
    if min(abs(a) for a in sides) < abs(across(*edge(k, side))) + QW + 0.5:
        return False
    for t in range(0, 25, 3):                                  # nothing between the camera and the arches, nor just before the ramps
        if any(on_bridge(x, y + t, 1.5) and (t < 13 or abs(across(x - BX, y + t - BY)) < T / 2 + 3.0) for x, y in corners):
            return False
    cx, cy, rad = (x0 + x1) / 2, (y0 + y1) / 2, 0.5 * math.hypot(x1 - x0, y1 - y0)
    return not any(math.hypot(cx - x, cy - y) < rad + r * 0.8 for x, y, r in RES)


hr = random.Random(31)
HOUSES = []
for side in (1, -1):                                       # rows along the canal behind each quay, the houses stepping back with it
    for j in range(3):
        s = -75.0 + 5.75 * j + hr.uniform(-1.0, 1.0)
        while s < 75.0:
            w, d = hr.uniform(7.0, 8.6), hr.uniform(8.0, 9.2)
            k = CANAL.local(s * DX * S, s * DY * S)[0]
            a = abs(across(*edge(k, side))) + QW + 0.8 + 0.5 * (NX * w + NY * d) + j * 13.0
            cx, cy = s * DX + side * a * NX, s * DY + side * a * NY
            if house_ok(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2):
                HOUSES.append((cx, cy, w, d))
                RES.append((cx, cy, 0.5 * math.hypot(w, d)))
            s += 11.5 + hr.uniform(0.0, 1.5)
for k, (cx, cy, w, d) in enumerate(HOUSES):
    lo = min(gz(cx + sx * w / 2, cy + sy * d / 2) for sx in (-1, 0, 1) for sy in (-1, 0, 1))
    PL.set(cx, cy, 0.0, lo)
    jiangnan(k, w, d, hr.choice((5.8, 6.2, 6.6)), f'w{(k * 2 + k // 3) % 3}')
PL.set()
print('HOUSES', len(HOUSES))

# ------------------------------------------------------------------ boats on the canal
PL.set(0.0, 0.0, 0.0, ZW)
for s, off, length, cabin in ((22.0, -5.0, 15.0, 'cabin'), (-24.0, 6.0, 7.0, 'wood')):
    K.boat(s * DX + off * NX, s * DY + off * NY, math.atan2(DY, DX), length=length, hull='hull', cabin=cabin)
K.turned_box('deckline', 22.0 * DX - 5.0 * NX, 22.0 * DY - 5.0 * NY, 15.1, 15.0 * 0.34 + 0.1, 0.72, 0.92, math.atan2(DY, DX))   # the barge's rubbing strake
PL.set()
K.build(MATS, 'gc')

# ------------------------------------------------------------------ the willows in groups, the grass
class Banks:
    """The land as the willows and the grass see it: its own heights and slopes, but kept off the canal by the quays'
    mask below rather than by the whole width of its valley, which on a canal this wide would leave the banks bare."""

    def __init__(self, base, river):
        self._land, self._river = base, river

    def __getattr__(self, name):
        return getattr(self._land, name)

    def clear(self, x, y, r=0.0, margin=0.03):
        feats = self._land.feats
        self._land.feats = [f for f in feats if f is not self._river]
        try:
            return self._land.clear(x, y, r, margin)
        finally:
            self._land.feats = feats


BANKS = Banks(land, CANAL)
GRID = {}
for rx, ry, rr in RES:
    for i in range(int((rx - rr) // 8.0), int((rx + rr) // 8.0) + 1):
        for j in range(int((ry - rr) // 8.0), int((ry + rr) // 8.0) + 1):
            GRID.setdefault((i, j), []).append((rx, ry, rr))


def open_ground(x, y):
    """Above 0 on open grass, clear of the canal and its quays, the bridge and the houses (tile units in)."""
    X, Y = x / S, y / S
    k = CANAL.local(x, y)[0]
    side = 1 if across(X, Y) > 0.0 else -1
    q = abs(across(X, Y)) - abs(across(*edge(k, side))) - QW - 0.6
    near = [(rx, ry, rr) for rx, ry, rr in GRID.get((int(X // 8.0), int(Y // 8.0)), ()) if (rx, ry, rr) not in WRES]
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02, q * S / 0.02, -1.0 if on_bridge(X, Y, 1.5) else 1.0] +
               [(math.hypot(X - rx, Y - ry) - rr) * S / 0.02 for rx, ry, rr in near])


for k, (cx, cy, r) in enumerate(WPOS):
    wood(BANKS, lambda x, y, cx=cx, cy=cy, r=r: min(1.0 - math.hypot(x - cx * S, y - cy * S) / (r * S), open_ground(x, y)), kind='broadleaf', size=0.06,
         density=3.0, cap=12, gaps=0.02, edge=0.02, seed=140 + k, colours=('#8cad58', '#7ea24e', '#99b862'))
grass_drifts(BANKS, open_ground, size=0.028, cap=2600, seed=71, density=10.0, colours=('#598241', '#648e48', '#4f753b'))
grass_drifts(BANKS, lambda x, y: min(open_ground(x, y), (math.hypot(x, y) - 1.3) / 0.03), size=0.018, cap=1000, seed=73, density=25.0,
             colours=('#598241', '#648e48', '#4f753b'))                 # short tufts out to the rim

# ------------------------------------------------------------------ people on the bridge and the quays
SPOTS = [(BX + u * NX + v * -DX, BY + u * NY + v * -DY, deck(u) + 0.12) for u, v in ((-21.0, 1.0), (-9.0, -1.2), (2.5, 0.8), (13.0, -0.9), (24.0, 1.3))]
for s, side in ((14.0, -1), (26.0, -1), (-16.0, 1), (18.0, 1)):
    x, y = edge(CANAL.local(s * DX * S, s * DY * S)[0], side, 2.0)
    SPOTS.append((x, y, QT))
K.people(SPOTS, PL.people_scale(1.5), seed=1631)
R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the canal's downstream face of the bridge, and the houses' gables, to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('grand-canal')
