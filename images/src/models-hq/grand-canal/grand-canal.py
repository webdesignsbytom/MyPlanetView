# The Grand Canal at Hangzhou, China, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model: Gongchen Bridge in the middle, its three round stone arches (the middle one the
# widest) on two slender piers with their cutwaters, the arch rings of alternating voussoirs and their keystones,
# the humped roadway climbing in steps to its crown between low stone parapets and their posts; the canal running
# straight across the tile from the back left to the front right between quays of stone flags behind long
# kerbstones, with their railings and flights of water steps, which end inside the rim; a barge under its tarpaulin
# and a black-awning boat on it; along both banks rows of lime-washed houses under dark tile roofs with their
# courses, rolls and ridges, between horse-head walls climbing in steps under tiled copings with upturned ends,
# their doorways in stone frames under carved brick canopies, their small windows and wooden lattices under little
# tiled hoods, a balcony or two, and a covered walkway on wooden posts along one quay; willows in groups along the
# quays, the grass, and people on the bridge and the quays.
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
land = Land(grass=('#6f8f45', '#7b9a4f'), earth='#6c8c44', cut='#688842')
CANAL = meander_river(land, [(-2.0 * DX, -2.0 * DY), (2.0 * DX, 2.0 * DY)], width=CW * S, depth=0.03, level=LEVEL, wiggle=0.0, seed=5,
                      bar='pebble', reeds=0, riffles=0, colour='#4d837c')
land.build()
for ob in [o for o in bpy.data.objects if o.name.startswith('scRiverStones')]:
    bpy.data.objects.remove(ob, do_unlink=True)            # a canal between stone quays has no boulders half in the water at its edges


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
        'quay': material('gcQuay', '#b7b2a5', 0.9, vary='#aca799', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.05 * S)),
        'quay2': material('gcQuay2', '#aaa597', 0.9, vary='#a09b8e', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.05 * S)),
        'quay3': material('gcQuay3', '#c0bbae', 0.9, vary='#b4afa2', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.05 * S)),
        'kerb': cavity(material('gcKerb', '#9b968a', 0.88, vary='#8f8a7e', vary_scale=1.0 / (0.5 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)), 0.03, 0.6),
        'bed': material('gcBed', '#6f6b62', 0.95),
        'rail': material('gcRail', '#bfbaac', 0.85),
        'roof': cavity(material('gcRoof', '#4b4d50', 0.8, vary='#404245', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)), 0.04, 0.6),
        'cap': material('gcCap', '#3c3e41', 0.75, vary='#36383b', vary_scale=1.0 / (0.6 * S)),
        'plinth': material('gcPlinth', '#8e8b83', 0.9, vary='#7f7c75', vary_scale=1.0 / (0.5 * S), bump=0.35, bump_scale=1.0 / (0.04 * S)),
        'stone': cavity(material('gcStone', '#9d988d', 0.85, vary='#8c877c', vary_scale=1.0 / (0.4 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)), 0.03, 0.7),
        'brick': material('gcBrick', '#8d8981', 0.85, vary='#827e77', vary_scale=1.0 / (0.2 * S), bump=0.5, bump_scale=1.0 / (0.03 * S)),
        'wood': material('gcWood', '#5b3d2a', 0.75, vary='#523726', vary_scale=40),
        'lattice': material('gcLattice', '#6b4c33', 0.7),
        'door': material('gcDoor', '#4d3a2b', 0.7, vary='#433226', vary_scale=1.0 / (0.3 * S)),
        'shade': material('gcShade', '#2e2b28', 0.8),
        'hull': material('gcHull', '#3b3f42', 0.7),
        'cabin': material('gcCabin', '#b9b39f', 0.9, vary='#ada792', vary_scale=1.0 / (0.8 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)),
        'deckline': material('gcDeckline', '#8a6e52', 0.8, vary='#7b6249', vary_scale=1.0 / (0.3 * S)),
        'awning': material('gcAwning', '#2d2c2a', 0.9, vary='#383633', vary_scale=1.0 / (0.15 * S), bump=0.4, bump_scale=1.0 / (0.04 * S))}
for k, (c, v) in enumerate((('#efece4', '#d6d0c3'), ('#e9e5dc', '#d1cbbe'), ('#e2ded4', '#cac4b7'))):   # lime-wash, softly weathered
    MATS[f'w{k}'] = cavity(material(f'gcWall{k}', c, 0.9, vary=v, vary_scale=1.0 / (2.5 * S), bump=0.15, bump_scale=1.0 / (0.05 * S)), 0.03, 0.75)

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


# ------------------------------------------------------------------ the quays: kerbstones and stone flags along both banks, their railings and water steps, ending inside the rim
STEP = max(4, round(3.0 * S / CANAL.ds))
NK = len(CANAL.P)
RES = []                                                   # the ground kept clear of houses and grass: (x, y, r) metres
STAIRS = ((1, 17.0), (1, -31.0), (-1, -21.0))              # (bank, metres along): flights of steps down into the water
qr = random.Random(57)


def quay_in(pts):
    cx, cy = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    return all(math.hypot(x, y) <= PL.reach - 2.0 for x, y in pts) and not on_bridge(cx, cy, 0.4)


def stone(role, side, ka, kb, o0, o1, z0, z1, j):
    """A stone of a quay from sample ka to kb downstream, o0 to o1 metres back from the water, with joints j wide round it."""
    q = [edge(ka, side, o0 + j), edge(kb, side, o0 + j), edge(kb, side, o1 - j), edge(ka, side, o1 - j)]
    if not quay_in(q):
        return False
    q = [(x + DX * j, y + DY * j) if i in (0, 3) else (x - DX * j, y - DY * j) for i, (x, y) in enumerate(q)]
    K.solid(role, ccw(q), z0, z1)
    return True


for side in (1, -1):
    stairs = [CANAL.local(s * DX * S, s * DY * S)[0] for b, s in STAIRS if b == side]
    laid, run = set(), []
    for k in range(0, NK - STEP, STEP):
        if not stone('bed', side, k, k + STEP, -0.3, QW, ZW - 1.2, QT - 0.08, 0.0):   # the bed the stones are set in, seen in their joints
            if len(run) > 1:
                K.parapet(run, QT + 0.14, h=0.85, spacing=2.4, role='rail')
            run = []
            continue
        laid.add(k)
        stair = any(k <= ks < k + STEP for ks in stairs)
        for ka, kb in ((k, k + STEP // 2), (k + STEP // 2, k + STEP)):            # the kerb along the water, two stones to a stretch
            stone('kerb', side, ka, kb, -0.35, 0.5, ZW - 1.0, QT + (0.0 if stair else 0.14), 0.04)
        if stair:
            for i in range(3):
                stone('kerb', side, k, k + STEP, -0.85 - 0.5 * i, -0.35 - 0.5 * i, ZW - 1.0, QT - 0.13 - 0.12 * i, 0.03)
        if stair or on_bridge(*edge(k, side), 1.0):
            if len(run) > 1:
                K.parapet(run, QT + 0.14, h=0.85, spacing=2.4, role='rail')
            run = []
        else:
            run.append(edge(k, side, 0.05))
    if len(run) > 1:
        K.parapet(run, QT + 0.14, h=0.85, spacing=2.4, role='rail')
    ends = round(0.8 * S / CANAL.ds)                       # a kerb returning across each end of the quay, by the rim
    for ka in (min(laid), max(laid) + STEP - ends):
        stone('kerb', side, ka, ka + ends, -0.35, QW, ZW - 1.0, QT + 0.14, 0.04)
    for r in range(5):                                     # the flags in five courses, their joints staggered
        o0, o1 = 0.5 + (QW - 0.5) * r / 5, 0.5 + (QW - 0.5) * (r + 1) / 5
        k = qr.randrange(0, 8)
        while k < NK - 2:
            kb = min(NK - 1, k + max(4, round(qr.uniform(0.9, 2.0) * S / CANAL.ds)))
            if (k // STEP) * STEP in laid and ((kb - 1) // STEP) * STEP in laid:
                stone(qr.choice(('quay', 'quay', 'quay2', 'quay3')), side, k, kb, o0, o1, QT - 0.3, QT + qr.uniform(-0.015, 0.015), 0.045)
            k = kb

# ------------------------------------------------------------------ the houses on both banks, their length along the canal
WILLOWS = ((-41.0, -1, 6.0), (-41.0, 1, 6.0), (39.0, 1, 5.5))   # (along, bank, radius): at the rows' ends, upstream and downstream
WPOS = []
for s, side, r in WILLOWS:
    hw = abs(across(*edge(CANAL.local(s * DX * S, s * DY * S)[0], side)))
    x, y = s * DX + side * (hw + QW + 2.5 + 0.5 * r) * NX, s * DY + side * (hw + QW + 2.5 + 0.5 * r) * NY
    WPOS.append((x, y, r))
    RES.append((x, y, 0.5 * r))
WRES = [(x, y, 0.5 * r) for x, y, r in WPOS]


def roll(xa, ya, za, xb, yb, zb, ax, ay):
    """A tile roll down a roof's slope from (xa, ya, za) to (xb, yb, zb); (ax, ay) runs across it."""
    bm = K.bm('cap')
    ends = []
    for x, y, z in ((xa, ya, za), (xb, yb, zb)):
        ends.append([bm.verts.new(PL.p(x - ax * 0.1, y - ay * 0.1, z - 0.03)), bm.verts.new(PL.p(x + ax * 0.1, y + ay * 0.1, z - 0.03)),
                     bm.verts.new(PL.p(x + ax * 0.06, y + ay * 0.06, z + 0.13)), bm.verts.new(PL.p(x - ax * 0.06, y - ay * 0.06, z + 0.13))])
    add_prism(bm, ends[0], ends[1])


def coping(x, y, nx, ny, w, z, dc, half, lift=0.0, rise=0.25):
    """A wall's tiled coping, w long, its top at z: a little gabled cap overhanging both faces."""
    K.side_prism('cap', x, y, nx, ny, w, [(dc - half, z - 0.03 + lift), (dc + half, z - 0.03 + lift), (dc + half, z + 0.07 + lift),
                                          (dc, z + rise + lift), (dc - half, z + 0.07 + lift)])


def horse_wall(wall, cx, cy, nx, ny, half_w, foot, roofz, ridge, steps, t=0.5):
    """A horse-head gable wall on the house's face at (cx, cy), normal (nx, ny): it climbs in `steps` steps each side, each a
    little above the roof (roofz(u)) under it, to a top step over the ridge; every step capped in tile, its outer end turned up."""
    sw = half_w / (steps + 0.5)
    zs = [roofz(half_w - (i + 1) * sw) + 0.55 for i in range(steps)] + [ridge + 0.75]
    prof = [(-half_w, foot), (half_w, foot), (half_w, zs[0])]
    for i in range(steps):
        prof += [(half_w - (i + 1) * sw, zs[i]), (half_w - (i + 1) * sw, zs[i + 1])]
    prof.append((-(half_w - steps * sw), zs[steps]))
    for i in reversed(range(steps)):
        prof += [(-(half_w - (i + 1) * sw), zs[i]), (-(half_w - i * sw), zs[i])]
    K.relief(wall, cx, cy, nx, ny, -t, 0.05, prof)
    dc, half = (0.05 - t) / 2, (t + 0.05) / 2 + 0.14
    at = lambda u: (cx - ny * u, cy + nx * u)
    for i in range(steps):
        for s in (-1, 1):
            coping(*at(s * (half_w - (i + 0.5) * sw)), nx, ny, sw + 0.12, zs[i], dc, half)
    coping(*at(0.0), nx, ny, 2 * (half_w - steps * sw) + 0.12, zs[steps], dc, half)
    for i in range(steps + 1):
        for s in (-1, 1):
            coping(*at(s * (half_w - i * sw - 0.2)), nx, ny, 0.6, zs[i], dc, half + 0.04, lift=0.08, rise=0.34)


def gate(x, y, w=1.4, h=2.4, hood=True):
    """A doorway in its stone frame, its leaves, a stone step, and over it (with `hood`) a carved brick canopy under a tiled hood."""
    K.opening('stone', x, y, -0.05, w + 0.5, h + 0.3, 0.0, -1.0, 'rect', 0.36)
    K.opening('door', x, y, 0.0, w, h, 0.0, -1.0, 'rect', 0.44)
    K.opening('shade', x, y, 0.0, 0.05, h, 0.0, -1.0, 'rect', 0.5)
    K.box('stone', x - w / 2 - 0.45, y - 0.7, x + w / 2 + 0.45, y + 0.3, -0.25, 0.16)
    if not hood:
        return
    hb, z = w / 2 + 0.55, h + 0.3
    K.relief('brick', x, y, 0.0, -1.0, -0.1, 0.26, [(-hb, z), (hb, z), (hb, z + 0.95), (-hb, z + 0.95)])
    for zz in (z + 0.25, z + 0.62):
        K.relief('stone', x, y, 0.0, -1.0, -0.1, 0.32, [(-hb + 0.1, zz), (hb - 0.1, zz), (hb - 0.1, zz + 0.09), (-hb + 0.1, zz + 0.09)])
    top = z + 0.95
    K.side_prism('cap', x, y, 0.0, -1.0, 2 * hb + 0.9, [(-0.1, top - 0.02), (0.85, top - 0.18), (0.85, top - 0.06), (-0.1, top + 0.35)])
    for s in (-1, 1):
        K.side_prism('cap', x + s * (hb + 0.35), y, 0.0, -1.0, 0.3, [(-0.1, top + 0.02), (0.92, top - 0.12), (0.92, top + 0.06), (-0.1, top + 0.48)])


def win(x, y, z, w=0.8, h=0.9, lattice=False, nx=0.0, ny=-1.0):
    """A small window in a stone (or wooden) frame with a sill and bars, under a little tiled hood, on the wall facing (nx, ny)."""
    frame, n = ('lattice', 4) if lattice else ('stone', 2)
    K.window(x, y, z, w, h, nx, ny, shape='rect', frame=frame, glass='shade', sill=True, bars=False, depth=0.3)
    for k in range(1, n):
        u = -w / 2 + w * k / n
        K.opening(frame, x - ny * u, y + nx * u, z, 0.06, h, nx, ny, 'rect', 0.4)
    K.opening(frame, x, y, z + h * 0.55, w, 0.06, nx, ny, 'rect', 0.44)
    m = max(0.18, min(w, h) * 0.14)
    top = z + h + m + 0.12
    K.side_prism('cap', x, y, nx, ny, w + 2 * m + 0.6, [(-0.1, top - 0.02), (0.5, top - 0.12), (0.5, top - 0.02), (-0.1, top + 0.24)])


def huizhou(wall, W, D, H, kind, steps=2, door=0.5, wins=(), lattice=(), side_wins=(), foot=-0.6, balcony=None, walkway=False, quay=0.0, hood=True):
    """A canal-side house in the Huizhou manner about its own frame, its front to -y: white walls on a stone base, a black-tiled
    roof between horse-head walls. kind 'gable': the ridge runs back from the front, which is a stepped gable wall; 'eave': the
    ridge runs along the front, whose wall rises to a coped parapet, the stepped walls at its ends. Its door at `door` across
    the front (its canopy with `hood`); wins and lattice: (across, z) small and wooden lattice windows; side_wins: (back, z) on its downstream end;
    balcony: (across, z) a wooden balcony; walkway: a covered walkway on posts in front, on the quay at height `quay`."""
    x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    xm, ym = 0.0, 0.0
    K.box(wall, x0, y0, x1, y1, foot, H)
    K.band('plinth', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], foot, 0.55, 0.12)
    if kind == 'gable':
        ridge = H + 0.25 * W + 0.3
        half = W / 2 + 0.45
        roofz = lambda u: H - 0.1 + (ridge - H + 0.1) * (1 - abs(u) / half)
        zline = lambda x: H - 0.2 + (ridge - H + 0.2) * (1 - abs(x - xm) / half) + 0.06
        hwid = W / 2 + 0.5
        horse_wall(wall, xm, y0, 0.0, -1.0, hwid, foot, roofz, ridge, steps)
        horse_wall(wall, xm, y1, 0.0, 1.0, hwid, foot, roofz, ridge, steps)
        K.relief('plinth', xm, y0, 0.0, -1.0, 0.0, 0.14, [(-hwid - 0.04, foot), (hwid + 0.04, foot), (hwid + 0.04, 0.62), (-hwid - 0.04, 0.62)])
        K.prism_y('roof', y0 + 0.15, y1 - 0.15, coursed_profile(x0 - 0.45, x1 + 0.45, H - 0.2, xm, ridge, 7, 0.1))
        K.prism_y('cap', y0 + 0.15, y1 - 0.15, [(xm - 0.3, ridge - 0.12), (xm + 0.3, ridge - 0.12), (xm + 0.2, ridge + 0.22), (xm - 0.2, ridge + 0.22)])
        n = max(2, int((D - 1.0) / 0.65))
        for k in range(n):
            yr = y0 + 0.8 + (D - 1.6) * k / (n - 1)
            for s in (-1, 1):
                xe, xr = xm + s * (W / 2 + 0.35), xm + s * 0.3
                roll(xe, yr, zline(xe), xr, yr, zline(xr), 0.0, 1.0)
        end = x1
    else:
        ridge = H + 0.25 * D + 0.3
        roofz = lambda u: H - 0.1 + (ridge - H + 0.1) * (1 - abs(u) / (D / 2))
        zline = lambda y: H - 0.2 + (ridge - H + 0.2) * (y - y0 - 0.1) / (ym - y0 - 0.1) + 0.06
        for sx, nx in ((x0, -1.0), (x1, 1.0)):
            horse_wall(wall, sx, ym, nx, 0.0, D / 2 + 0.5, foot, roofz, ridge, steps)
        K.relief(wall, xm, y0, 0.0, -1.0, -0.3, 0.05, [(-W / 2 + 0.2, foot), (W / 2 - 0.2, foot), (W / 2 - 0.2, H + 0.6), (-W / 2 + 0.2, H + 0.6)])
        coping(xm, y0, 0.0, -1.0, W - 0.6, H + 0.6, -0.125, 0.315)
        K.prism_x('roof', x0 + 0.2, x1 - 0.2, coursed_profile(y0 + 0.1, y1 + 0.45, H - 0.2, ym, ridge, 7, 0.1))
        K.prism_x('cap', x0 + 0.2, x1 - 0.2, [(ym - 0.3, ridge - 0.12), (ym + 0.3, ridge - 0.12), (ym + 0.2, ridge + 0.22), (ym - 0.2, ridge + 0.22)])
        n = max(2, int((W - 1.5) / 0.65))
        for k in range(n):
            xr = x0 + 0.75 + (W - 1.5) * k / (n - 1)
            roll(xr, y0 + 0.35, zline(y0 + 0.35), xr, ym - 0.3, zline(ym - 0.3), 1.0, 0.0)
        end = x1 + 0.05
    face = y0 - 0.05
    gate(x0 + W * door, face, 1.4, 2.4, hood)
    for a, z in wins:
        win(x0 + W * a, face, z)
    for a, z in lattice:
        win(x0 + W * a, face, z, 1.5, 1.05, lattice=True)
    for b, z in side_wins:
        win(end, y0 + D * b, z, nx=1.0, ny=0.0)
    if balcony:
        a, z = balcony
        K.balcony(x0 + W * a, y0, z, 2.6, 0.0, -1.0, depth=0.9, slab='wood', rail='wood')
    if walkway:                                            # a covered walkway on the quay: wooden posts under a lean-to of tile
        yp, zb = y0 - 2.6, quay - 0.05
        n = max(2, round((W - 0.8) / 2.8))
        for k in range(n + 1):
            xp = x0 + 0.4 + (W - 0.8) * k / n
            K.box('wood', xp - 0.13, yp - 0.13, xp + 0.13, yp + 0.13, zb, 2.95)
        K.box('wood', x0 + 0.2, yp - 0.15, x1 - 0.2, yp + 0.15, 2.75, 2.95)
        K.prism_x('roof', x0 - 0.05, x1 + 0.05, ccw([(yp - 0.45, 2.85), (yp - 0.45, 3.05), (y0 - 0.05, 3.85), (y0 - 0.05, 3.65)]))
        K.prism_x('cap', x0 - 0.05, x1 + 0.05, ccw([(yp - 0.55, 2.8), (yp - 0.35, 2.8), (yp - 0.35, 3.1), (yp - 0.55, 3.0)]))
        n = max(2, int((W - 0.6) / 0.65))
        for k in range(n):
            xr = x0 + 0.3 + (W - 0.6) * k / (n - 1)
            roll(xr, yp - 0.4, 3.08, xr, y0 - 0.1, 3.88, 1.0, 0.0)


AH = PHI - math.pi / 2                                     # the houses' turn: their length along the canal, their fronts to the front left


def bank(s, side):
    """The water's edge on a bank, metres across from the canal's line, at s metres along it."""
    return abs(across(*edge(CANAL.local(s * DX * S, s * DY * S)[0], side)))


def outline(cx, cy, w, d):
    """A house's corners and the middles of its sides, metres."""
    c, s = math.cos(AH), math.sin(AH)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -d / 2), (0.0, -d / 2), (w / 2, -d / 2), (w / 2, 0.0),
                                                                     (w / 2, d / 2), (0.0, d / 2), (-w / 2, d / 2), (-w / 2, 0.0))]


def house_ok(pts, rad):
    if any(math.hypot(x, y) > PL.reach - 2.0 for x, y in pts):
        return False
    sides = [across(x, y) for x, y in pts]
    if min(sides) < 0.0 < max(sides):
        return False
    side = 1 if sides[0] > 0.0 else -1
    if any(abs(a) < bank(along(x, y), side) + QW + 0.5 for (x, y), a in zip(pts, sides)):
        return False
    for t in range(0, 25, 3):                                  # nothing between the camera and the arches, nor just before the ramps
        if any(on_bridge(x, y + t, 1.5) and (t < 13 or abs(across(x - BX, y + t - BY)) < T / 2 + 3.0) for x, y in pts):
            return False
    cx, cy = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    return not any(math.hypot(cx - x, cy - y) < rad + r * 0.8 for x, y, r in RES)


hr = random.Random(31)
HOUSES = []
for side, rows in ((1, 2), (-1, 1)):                       # two rows behind the back-right quay, one behind the front-left
    for row in range(rows):
        s = -72.0 + hr.uniform(0.0, 3.0) + row * 4.0
        while s < 72.0:
            kind = 'eave' if hr.random() < 0.6 else 'gable'
            w = hr.uniform(7.5, 10.5) if kind == 'eave' else hr.uniform(5.2, 6.6)
            d = hr.uniform(7.0, 8.4) if kind == 'eave' else hr.uniform(8.6, 10.0)
            front = max(bank(s + u, side) for u in (-w / 2, 0.0, w / 2)) + QW + 0.8 + row * 11.5
            cx, cy = s * DX + side * (front + d / 2) * NX, s * DY + side * (front + d / 2) * NY
            if not house_ok(outline(cx, cy, w, d), 0.5 * math.hypot(w, d)):
                s += 2.0
                continue
            HOUSES.append((cx, cy, w, d, kind, side, row, s))
            RES.append((cx, cy, 0.5 * math.hypot(w, d)))
            s += w + (hr.uniform(3.0, 4.0) if hr.random() < 0.25 else hr.uniform(0.5, 1.4))
for k, (cx, cy, w, d, kind, side, row, s) in enumerate(HOUSES):
    lo = min(gz(x, y) for x, y in outline(cx, cy, w, d) + [(cx, cy)])
    PL.set(cx, cy, AH, lo)
    h = (hr.uniform(5.8, 6.8) if kind == 'eave' else hr.uniform(6.4, 7.4)) + 1.2 * row
    walk = side == 1 and row == 0 and 8.0 < s < 50.0
    dpos = hr.choice((0.3, 0.5, 0.7)) if kind == 'eave' else 0.5
    if not walk:                                           # the windows clear of the door's canopy, or over it
        free = [a for a in (0.15, 0.5, 0.85) if abs(a - dpos) * w > 2.4]
        z1 = h - 2.2 if free else max(4.9, h - 2.0)
        free = free or [0.5]
    else:
        free, z1 = [0.2, 0.5, 0.8], max(h - 2.2, 4.3)
    lat, bal = [], None
    if k % 3 == 0:
        lat, wins = [(free[-1], z1 - 0.2)], [(a, z1) for a in free[:-1]]
        if not walk and kind == 'eave':
            bal = (free[-1], z1 - 0.45)
    else:
        wins = [(a, z1) for a in free]
    huizhou(f'w{(k * 2 + k // 3) % 3}', w, d, h, kind, 3 if w > 9.0 else 2, door=dpos, wins=wins, lattice=lat,
            side_wins=[(0.3, h - 2.0), (0.7, h - 2.0)] if d > 8.0 else [(0.5, h - 2.0)], balcony=bal, walkway=walk, quay=QT - lo, hood=not walk)
PL.set()
print('HOUSES', len(HOUSES))

# ------------------------------------------------------------------ boats on the canal: a barge under its tarpaulin, and a black-awning boat
def hull_plan(L, B):
    """A boat's plan about its own frame, x to the bow: the bow drawn to a blunt point, the stern rounded."""
    side = []
    for i in range(25):
        x = -L / 2 + L * i / 24
        side.append((x, B / 2 * min(1.0, (L / 2 - x) / (0.24 * L) + 0.04) ** 0.55 * min(1.0, (x + L / 2) / (0.07 * L) + 0.35) ** 0.5))
    return ccw([(x, -b) for x, b in side] + [(x, b) for x, b in reversed(side)])


def arch(r, z, h, n=12):
    """A half-round across a boat, r out to each side, its foot at z, h high."""
    return ccw([(r * math.cos(math.pi * i / n), z + h * math.sin(math.pi * i / n)) for i in range(n + 1)])


def boat(hull, deck, L, B, top):
    """A wooden hull, its deck of planks inside a gunwale, and a rubbing strake along its sides."""
    plan = hull_plan(L, B)
    K.solid(hull, plan, -0.4, top)
    K.solid(deck, offset_outline(plan, -0.14), top, top + 0.05)
    K.band(deck, plan, top - 0.02, top + 0.16, 0.07)
    K.band(deck, plan, 0.28, 0.42, 0.06)


A_BOAT = math.atan2(DY, DX)
PL.set(22.0 * DX - 5.0 * NX, 22.0 * DY - 5.0 * NY, A_BOAT, ZW)       # the barge: its hold under a roped tarpaulin, the cabin at the stern
boat('hull', 'deckline', 15.0, 5.1, 0.8)
K.prism_x('cabin', -3.4, 4.2, arch(2.0, 0.84, 1.15))
for x in (-2.6, -0.9, 0.8, 2.5, 4.0):
    K.prism_x('hull', x - 0.07, x + 0.07, arch(2.04, 0.84, 1.19))
K.box('wood', -6.4, -1.7, -4.0, 1.7, 0.84, 2.35)
for x in (-5.6, -4.8):
    K.window(x, -1.7, 1.25, 0.55, 0.6, 0.0, -1.0, frame='deckline', glass='shade', sill=False, bars=False, depth=0.16)
K.prism_x('cap', -6.7, -3.7, ccw([(-2.0, 2.3), (2.0, 2.3), (1.4, 2.62), (0.0, 2.74), (-1.4, 2.62)]))
PL.set(-24.0 * DX + 6.0 * NX, -24.0 * DY + 6.0 * NY, A_BOAT, ZW)     # the black-awning boat, its awnings of woven bamboo on hoops
boat('wood', 'deckline', 7.0, 1.7, 0.5)
for x0, x1 in ((-1.7, -0.2), (0.0, 1.0)):
    K.prism_x('awning', x0, x1, arch(0.8, 0.52, 0.95))
    for x in (x0, x1 - 0.08):
        K.prism_x('deckline', x, x + 0.08, arch(0.84, 0.52, 0.99))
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
grass_drifts(BANKS, open_ground, size=0.016, density=2.0, cap=800, seed=71, colours=('#62833d', '#71904a', '#5a7a38'))

# ------------------------------------------------------------------ people on the bridge and the quays
SPOTS = [(BX + u * NX + v * -DX, BY + u * NY + v * -DY, deck(u) + 0.12) for u, v in ((-21.0, 1.0), (-9.0, -1.2), (2.5, 0.8), (13.0, -0.9), (24.0, 1.3))]
for s, side in ((14.0, -1), (26.0, -1), (-16.0, 1), (18.0, 1)):
    x, y = edge(CANAL.local(s * DX * S, s * DY * S)[0], side, 2.0)
    SPOTS.append((x, y, QT))
SPOTS.append((-26.8 * DX + 6.0 * NX, -26.8 * DY + 6.0 * NY, ZW + 0.55))      # the boatman at the black-awning boat's stern
K.people(SPOTS, PL.people_scale(1.5), seed=1631)
R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the bridge's downstream face, the houses' fronts and their ends to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('grand-canal')
