# The Rideau Canal in the high-quality look (hq.py, parts.py), laid out in metres, its locks drawn
# shorter than they are. A flight of four locks climbing from the river up the low hillside, as at
# Ottawa: the stone lock walls of grey limestone ashlar with their pale coping, stepping up gate by
# gate, wet and dark at the waterline; at each step the dark timber mitre gates closed against the
# higher water, with their catwalks, hand rails and long balance beams reaching out over the banks,
# and the iron winches beside them; the water standing level in each chamber, one step above the
# next, a white cabin cruiser in the second lock; the wing walls opening to the river below and the
# canal running on above the top gates; on the bank the lockmaster's house of limestone rubble with
# pale quoins, white windows, dormers and a shingled roof between its chimneys; gravel walks beside
# the locks, lawns, maples and white pines, the rocky river bank, the lock staff and visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P rideau-canal.py -- rideau-canal-1024.png 1024 rideau-canal.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.055, origin=(0.0, 0.0))
S = PL.S
M['rcGrass'] = material('rcGrass', '#88b35c', 0.9, vary='#7ba753', vary_scale=16, bump=0.5, bump_scale=420)
M['rcPath'] = material('rcPath', '#d2c9b2', 0.92, vary='#c4bba2', vary_scale=60, bump=0.4, bump_scale=700)
M['rcRock'] = cavity(material('rcRock', '#a19c8f', 0.88, vary='#8a8579', vary_scale=8, bump=0.8, bump_scale=120), 0.03, 0.5)
M['rcSoil'] = material('rcSoil', '#8a7458', 0.95, vary='#7a664c', vary_scale=20, bump=0.4, bump_scale=200)
M['rcBed'] = material('rcBed', '#5f5a4c', 0.95)
M['rcStone'] = cavity(ashlar('rcStone', '#b3ad9e', '#a39d8f', '#a59f91', 2.1, 0.62, S), 0.03, 0.5)
M['rcCoping'] = cavity(material('rcCoping', '#d6d1c4', 0.75, vary='#c9c3b5', vary_scale=30, bump=0.3, bump_scale=200), 0.02, 0.6)
M['rcWet'] = material('rcWet', '#5f6a54', 0.7, vary='#535d49', vary_scale=40)
M['rcWater'] = material('rcWater', '#3d7891', 0.08, vary='#467f96', vary_scale=4, bump=0.05, bump_scale=40, coat=0.4)
M['rcGate'] = banded(material('rcGate', '#4f3c2c', 0.8, vary='#43331f', vary_scale=40), 'Z', 0.314 / (0.3 * S), strength=0.5)
M['rcBeam'] = material('rcBeam', '#5a4532', 0.8, vary='#4c3a2a', vary_scale=40)
M['rcPlank'] = material('rcPlank', '#86705a', 0.85)
M['rcIron'] = material('rcIron', '#2d3230', 0.55)
M['rcHull'] = material('rcHull', '#f3f3ef', 0.35, coat=0.3)
M['rcStripe'] = material('rcStripe', '#2f5f9e', 0.4)
M['rcDeck'] = material('rcDeck', '#a77d55', 0.7)
M['rcCanopy'] = material('rcCanopy', '#2b3e5c', 0.8)
M['rcHouse'] = cavity(rubble('rcHouse', '#b9ae98', '#d8d1c1', 2.6, 1.8, S, vary='#a99e88'), 0.03, 0.5)
M['rcQuoin'] = material('rcQuoin', '#d9d3c3', 0.75, vary='#cec8b7', vary_scale=30)
M['rcRoof'] = cavity(banded(material('rcRoof', '#5b6066', 0.75, vary='#52575c', vary_scale=14), 'Z', 0.314 / (0.22 * S), strength=0.5), 0.02, 0.6)
M['rcTrim'] = material('rcTrim', '#f4f2ea', 0.55)
M['rcDoor'] = material('rcDoor', '#3e5a45', 0.55)
M['rcHut'] = boarded(material('rcHut', '#f1efe8', 0.7), 0.18 * S, strength=0.3)
M['rcHutRoof'] = cavity(banded(material('rcHutRoof', '#4f6f55', 0.55, metallic=0.2), 'X', 0.314 / (0.35 * S), strength=0.5), 0.02, 0.6)
M['rcMaple'] = material('rcMaple', '#4f8a3c', 0.85, vary='#5d9844', vary_scale=12, bump=0.5, bump_scale=140)
M['rcPine'] = material('rcPine', '#2f5a39', 0.85, vary='#386541', vary_scale=12, bump=0.6, bump_scale=160)

FX = -2.0                                          # the flight's middle line, along y
W2, WO = 4.5, 6.6                                  # half the chambers' width; out to the walls' backs
MITRE = math.radians(18.0)                         # how far the closed gates point up the flight
D = W2 * math.tan(MITRE)
LEAF = W2 / math.cos(MITRE)
LIFT, FREE, ZR = 2.0, 0.8, -0.5                    # each lock's lift, the walls above the water, the river
YG = [-18.5 + 10.4 * k for k in range(5)]          # the gates, from the river up
YS = [YG[0] - 0.5] + [y - 2.2 for y in YG[1:4]]    # where the walls step up, a little below each gate
BANK = 2.0
HX0, HX1, HY0, HY1 = FX + 12.5, FX + 20.5, -7.0, -1.0       # the lockmaster's house


def lv(k):
    """The water in chamber k (1 to 4, the river 0, the canal above as the top chamber)."""
    return ZR + k * LIFT


def wt(k):
    """The top of chamber k's walls."""
    return lv(k) + FREE


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def river_edge(mx):
    return -22.5 + 0.012 * (mx - FX) ** 2


def chamber(y):
    """Which chamber's water lies at y along the flight."""
    return 1 + sum(1 for g in YG[1:4] if y >= g)


def terrace(y):
    """The banks beside the locks, level with the walls' tops and stepping up with them."""
    return wt(1) + LIFT * sum(smooth((y - s) / 0.5 + 0.5) for s in YS[1:])


def hill(mx, my):
    return wt(1) - 0.4 + (wt(4) - wt(1) + 0.6) * smooth((my + 16.0) / 40.0) + 0.35 * math.sin(0.2 * mx + 1.1) * math.sin(0.17 * my + 0.3)


def flare(y):
    """How far the wing walls open out, below the lowest gates."""
    return max(0.0, (YS[0] - y) * 2.0 / 4.1)


def ground(mx, my):
    """The hillside the flight climbs, terraced beside the locks, the chambers' floors under their water,
    and the rocky bank down to the river."""
    ax = abs(mx - FX)
    if ax < W2 + 0.15 + flare(my) and my > river_edge(mx) - 3.0:
        return (lv(chamber(my) - 1) if my >= YG[0] else ZR) - 1.4
    g = terrace(my) + (hill(mx, my) - terrace(my)) * smooth((ax - 8.0) / 6.0)
    return ZR - 0.8 + (g - ZR + 0.8) * smooth((my - river_edge(mx)) / BANK)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z / S < ZR - 0.1:
        return 4
    if nz < 0.72:
        return 2
    ax = abs(mx - FX)
    if ax < WO + 1.6 + flare(my) or (FX + WO < mx < HX1 and HY0 - 2.2 < my < HY0 - 0.2):
        return 1
    return 0


NAMES = ['rcGrass', 'rcPath', 'rcRock', 'rcSoil', 'rcBed']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=3)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(1832)

# ------------------------------------------------------------------ the lock walls, the wing walls, the water
for k in range(1, 5):
    y0, y1 = YS[k - 1], (YS[k] if k < 4 else PL.reach + 2.0)
    for sx in (-1.0, 1.0):
        xi, xo = FX + sx * W2, FX + sx * WO
        K.clipped('stone', [(xi, y0), (xo, y0), (xo, y1), (xi, y1)], ZR - 1.4, wt(k) - 0.3)
        K.clipped('coping', [(xi - sx * 0.15, y0), (xo + sx * 0.1, y0), (xo + sx * 0.1, y1), (xi - sx * 0.15, y1)], wt(k) - 0.3, wt(k) + 0.05)
for sx in (-1.0, 1.0):
    y0, y1 = YS[0], YS[0] - 4.1
    K.solid('stone', [(FX + sx * W2, y0), (FX + sx * WO, y0), (FX + sx * (WO + 2.0), y1), (FX + sx * (W2 + 2.0), y1)], ZR - 1.4, wt(1) - 0.3)
    K.solid('coping', [(FX + sx * (W2 - 0.15), y0), (FX + sx * (WO + 0.1), y0), (FX + sx * (WO + 2.1), y1), (FX + sx * (W2 + 1.85), y1)],
            wt(1) - 0.3, wt(1) + 0.05)
for k in range(1, 5):
    a, b = YG[k - 1], (YG[k] if k < 4 else PL.reach + 2.0)
    shape = [(FX - W2, a), (FX, a + D), (FX + W2, a)]
    shape += [(FX + W2, b), (FX, b + D), (FX - W2, b)] if k < 4 else [(FX + W2, b), (FX - W2, b)]
    K.clipped('water', shape, lv(k) - 1.6, lv(k))
    for sx in (-1.0, 1.0):
        x = FX + sx * W2
        K.clipped('wet', [(x, a + 0.1), (x - sx * 0.04, a + 0.1), (x - sx * 0.04, b - 0.1), (x, b - 0.1)], lv(k) - 0.1, lv(k) + 0.3)
K.clipped('water', [(-40.0, -6.0), (40.0, -6.0), (40.0, -45.0), (-40.0, -45.0)], ZR - 1.2, ZR)     # the river, its shore where the bank meets it


for k in range(1, 4):                              # the banks' stone steps beside the walls, where they step up
    for sx in (-1.0, 1.0):
        us = [sx * (WO - 0.1 + 0.5 * j) for j in range(15)]
        prof = [(u, ground(FX + u, YS[k] - 0.45) - 0.2) for u in us] + [(u, ground(FX + u, YS[k] + 0.45) + 0.12) for u in reversed(us)]
        K.relief('stone', FX, YS[k], 0.0, -1.0, -0.3, 0.3, prof)
        K.relief('coping', FX, YS[k], 0.0, -1.0, -0.38, 0.38, [(u, ground(FX + u, YS[k] + 0.45) + 0.06) for u in us] +
                 [(u, ground(FX + u, YS[k] + 0.45) + 0.2) for u in reversed(us)])

# ------------------------------------------------------------------ the gates: leaves, catwalks, rails, balance beams, winches
def gate(k):
    """The pair of mitre gates at YG[k], closed, pointing up the flight against the higher water."""
    yg = YG[k]
    top = wt(min(k + 1, 4)) - 0.1
    bottom = (lv(k) if k else ZR) - 0.6
    for side in (-1.0, 1.0):
        hx = FX + side * W2
        dx, dy = -side * math.cos(MITRE), math.sin(MITRE)
        a = math.atan2(dy, dx)
        cx, cy = hx + dx * LEAF / 2, yg + dy * LEAF / 2
        px, py = -dy * side, dx * side                       # across the leaf, towards the lower water
        K.turned_box('gate', cx, cy, LEAF, 0.36, bottom, top, a)
        K.turned_box('plank', cx + px * 0.2, cy + py * 0.2, LEAF, 0.6, top, top + 0.07, a)
        K.turned_box('iron', cx + px * 0.45, cy + py * 0.45, LEAF, 0.06, top + 0.95, top + 1.02, a)
        for t in (-0.45, 0.0, 0.45):
            K.turned_box('iron', cx + dx * LEAF * t + px * 0.45, cy + dy * LEAF * t + py * 0.45, 0.06, 0.06, top + 0.07, top + 0.98, a)
        K.turned_box('beam', hx - dx * 2.25, yg - dy * 2.25, 6.5, 0.36, top + 0.1, top + 0.48, a)
        wx, wy = hx + side * 1.0, yg - 1.0
        K.box('iron', wx - 0.22, wy - 0.22, wx + 0.22, wy + 0.22, top, top + 0.85)
        K.box('iron', wx - 0.35, wy - 0.08, wx + 0.35, wy + 0.08, top + 0.55, top + 0.75)


for k in range(5):
    gate(k)

# ------------------------------------------------------------------ the cabin cruiser in the second lock
BX, BY, BZ = FX + 0.8, -6.4, lv(2)
HULL = [(BX - 1.4, BY), (BX + 1.4, BY), (BX + 1.4, BY + 6.2), (BX + 0.55, BY + 8.1), (BX, BY + 8.5), (BX - 0.55, BY + 8.1), (BX - 1.4, BY + 6.2)]
K.solid('hull', HULL, BZ - 0.4, BZ + 0.85)
K.solid('stripe', [(x + (0.04 if x > BX else -0.04), y + (0.04 if y > BY + 6.0 else -0.04)) for x, y in HULL], BZ + 0.38, BZ + 0.52)
K.solid('deck', [(x + (-0.15 if x > BX else 0.15), y + (-0.15 if y > BY + 6.0 else 0.15)) for x, y in HULL], BZ + 0.85, BZ + 0.9)
K.box('hull', BX - 1.05, BY + 2.6, BX + 1.05, BY + 6.0, BZ + 0.85, BZ + 2.0)
K.box('glass', BX - 1.08, BY + 3.0, BX + 1.08, BY + 5.6, BZ + 1.35, BZ + 1.75)
K.box('glass', BX - 0.85, BY + 5.97, BX + 0.85, BY + 6.03, BZ + 1.3, BZ + 1.8)
K.box('hull', BX - 1.15, BY + 2.5, BX + 1.15, BY + 6.1, BZ + 2.0, BZ + 2.1)
K.box('canopy', BX - 1.25, BY + 0.4, BX + 1.25, BY + 2.5, BZ + 2.05, BZ + 2.17)
for x, y in ((BX - 1.15, BY + 0.5), (BX + 1.15, BY + 0.5)):
    K.box('iron', x - 0.03, y - 0.03, x + 0.03, y + 0.03, BZ + 0.9, BZ + 2.05)

# ------------------------------------------------------------------ the lockmaster's house
HYC = (HY0 + HY1) / 2
ZH = max(ground(x, y) for x in (HX0, HX1) for y in (HY0, HY1)) + 0.3
ZW = ZH + 4.4
K.box('house', HX0, HY0, HX1, HY1, min(ground(x, y) for x in (HX0, HX1) for y in (HY0, HY1)) - 0.5, ZW)
K.prism_x('house', HX0, HX1, [(HY0, ZW), (HY1, ZW), (HYC, ZW + 2.6)])
K.prism_x('roof', HX0 - 0.4, HX1 + 0.4, [(HY0 - 0.45, ZW - 0.3), (HYC, ZW + 2.62), (HY1 + 0.45, ZW - 0.3), (HY1 + 0.45, ZW - 0.12), (HYC, ZW + 2.82),
                                          (HY0 - 0.45, ZW - 0.12)])
for x0 in (HX0 + 0.2, HX1 - 1.0):
    K.box('house', x0, HYC - 0.4, x0 + 0.8, HYC + 0.4, ZW + 1.5, ZW + 3.6)
    K.box('quoin', x0 - 0.1, HYC - 0.5, x0 + 0.9, HYC + 0.5, ZW + 3.6, ZW + 3.75)
for cx, cy, sx, sy in ((HX0, HY0, 1, 1), (HX1, HY0, -1, 1), (HX0, HY1, 1, -1), (HX1, HY1, -1, -1)):
    for i in range(int((ZW - ZH) / 0.5)):
        z0 = ZH + 0.5 * i
        la, lb = (0.75, 0.4) if i % 2 else (0.4, 0.75)
        K.box('quoin', cx - sx * 0.04, cy - sy * 0.04, cx + sx * la, cy + sy * lb, z0 + 0.03, z0 + 0.47)
XC = (HX0 + HX1) / 2
for x in (HX0 + 1.3, HX0 + 2.7, HX1 - 2.7, HX1 - 1.3):
    K.window(x, HY0, ZH + 0.9, 0.85, 1.45, 0.0, -1.0, frame='trim', glass='glass')
K.opening('trim', XC, HY0, ZH, 1.5, 2.95, 0.0, -1.0, depth=0.26)
K.opening('door', XC, HY0, ZH, 1.1, 2.25, 0.0, -1.0, depth=0.32)
K.opening('glass', XC, HY0, ZH + 2.38, 1.0, 0.42, 0.0, -1.0, depth=0.3)
K.box('quoin', XC - 1.0, HY0 - 1.0, XC + 1.0, HY0, ZH - 0.6, ZH - 0.02)
for x in (XC - 1.9, XC + 1.9):
    for i in range(4):
        K.blob('shrub', x + 0.4 * math.cos(1.6 * i), HY0 - 0.6 + 0.25 * math.sin(1.6 * i), ZH - 0.1, 0.45, 0.8)

# ------------------------------------------------------------------ the lock office: a white boarded hut by the lowest lock
OX0, OX1, OY0, OY1 = FX - 15.5, FX - 11.5, -15.5, -12.0
ZO = max(ground(x, y) for x in (OX0, OX1) for y in (OY0, OY1)) + 0.15
K.box('hut', OX0, OY0, OX1, OY1, ZO - 0.8, ZO + 2.6)
K.prism_x('hut', OX0, OX1, [(OY0, ZO + 2.6), (OY1, ZO + 2.6), ((OY0 + OY1) / 2, ZO + 3.7)])
K.prism_x('hutRoof', OX0 - 0.3, OX1 + 0.3, [(OY0 - 0.35, ZO + 2.45), ((OY0 + OY1) / 2, ZO + 3.82), (OY1 + 0.35, ZO + 2.45), (OY1 + 0.35, ZO + 2.6),
                                             ((OY0 + OY1) / 2, ZO + 3.97), (OY0 - 0.35, ZO + 2.6)])
K.opening('door', OX0 + 1.0, OY0, ZO, 0.9, 2.0, 0.0, -1.0, depth=0.28)
K.window(OX1 - 1.2, OY0, ZO + 0.95, 0.9, 1.0, 0.0, -1.0, frame='door', glass='glass', sill=False)
K.window(OX1, (OY0 + OY1) / 2, ZO + 0.95, 1.0, 1.0, 1.0, 0.0, frame='door', glass='glass', sill=False)
for x, y in ((FX - 9.0, -3.0), (FX + 9.5, 11.0)):
    z = ground(x, y)
    K.box('beam', x - 0.25, y - 0.8, x + 0.25, y + 0.8, z - 0.2, z + 0.45)
    K.box('beam', x + (0.2 if x < FX else -0.3), y - 0.8, x + (0.3 if x < FX else -0.2), y + 0.8, z + 0.45, z + 0.95)
for x in (HX0 + 2.0, HX1 - 2.0):
    K.dormer(x, HY0 + 1.5, ZW + 0.35, 1.2, 1.2, 0.0, -1.0, wall='trim', roof='roof', glass='glass', out=1.2)
for x, nx in ((HX0, -1.0), (HX1, 1.0)):
    K.window(x, HYC, ZH + 0.9, 0.85, 1.45, nx, 0.0, frame='trim', glass='glass')
    K.window(x, HYC, ZW + 0.3, 0.7, 1.0, nx, 0.0, frame='trim', glass='glass')
for x in (HX0 + 2.2, HX1 - 2.2):
    K.window(x, HY1, ZH + 0.9, 0.85, 1.45, 0.0, 1.0, frame='trim', glass='glass')


# ------------------------------------------------------------------ maples and white pines on the banks
def maple(j, x, y, h, cr):
    z = ground(x, y)
    cylinder(f'mapleTrunk{j}', M['trunk'], 0.25 * S, (h - 1.5) * S, PL.p(x, y, z - 0.2).to_tuple(), segs=10, r2=0.15 * S)
    for i in range(8):
        b = 2 * math.pi * i / 8 + rnd.uniform(-0.3, 0.3)
        CROWNS.append((PL.p(x + cr * 0.55 * math.cos(b), y + cr * 0.55 * math.sin(b), z + h - cr * rnd.uniform(0.45, 0.7)),
                       cr * rnd.uniform(0.5, 0.62) * S, 0.8))
    CROWNS.append((PL.p(x, y, z + h - cr * 0.3), cr * 0.65 * S, 0.85))


def pine(j, x, y, h):
    """A white pine: a dark, ragged cone on a bare trunk."""
    z = ground(x, y)
    cylinder(f'pineTrunk{j}', M['trunk'], 0.22 * S, 0.4 * h * S, PL.p(x, y, z - 0.2).to_tuple(), segs=10, r2=0.16 * S)
    prof = [(0.0, 0.25), (1.9, 0.3), (2.3, 0.42), (1.6, 0.5), (2.0, 0.58), (1.3, 0.68), (1.5, 0.76), (0.8, 0.86), (0.0, 1.0)]
    lathe(f'pine{j}', M['rcPine'], [(r * S, f * h * S) for r, f in prof], PL.p(x, y, z).to_tuple(), segs=14, smooth=True)


CROWNS = []
for j, (x, y, h, cr) in enumerate(((-21.0, -6.0, 10.0, 3.3), (-16.5, 9.0, 10.5, 3.3), (11.0, 7.0, 10.0, 3.3), (20.0, -10.0, 9.0, 3.0),
                                    (9.0, 16.0, 9.5, 3.0))):
    maple(j, x, y, h, cr)
for j, (x, y, h) in enumerate(((-20.0, 1.0, 12.0), (-17.0, 15.0, 11.5), (-13.0, 20.0, 11.0), (18.0, 4.0, 12.0), (14.0, 17.0, 11.5))):
    pine(j, x, y, h)
blob_cloud('mapleCrowns', M['rcMaple'], CROWNS, subdivisions=2)

SPOTS = [(FX + WO + 0.8, YG[1] + 1.5, terrace(YG[1] + 1.5)), (FX - WO - 0.7, -3.0, terrace(-3.0)), (FX - WO - 0.6, 7.0, terrace(7.0)),
         (FX + WO + 0.7, 10.0, terrace(10.0)), (FX + WO + 0.6, 20.0, terrace(20.0)), (FX - WO - 0.8, -15.0, terrace(-15.0)),
         (BX - 0.6, BY + 1.0, BZ + 0.9), (BX + 0.6, BY + 1.6, BZ + 0.9), (XC + 2.5, HY0 - 1.8, ground(XC + 2.5, HY0 - 1.8))]
K.people(SPOTS, PL.people_scale(1.0), seed=1832)
K.build({'stone': M['rcStone'], 'coping': M['rcCoping'], 'water': M['rcWater'], 'wet': M['rcWet'], 'gate': M['rcGate'], 'plank': M['rcPlank'],
         'iron': M['rcIron'], 'beam': M['rcBeam'], 'hull': M['rcHull'], 'stripe': M['rcStripe'], 'deck': M['rcDeck'], 'glass': M['window'],
         'canopy': M['rcCanopy'], 'house': M['rcHouse'], 'quoin': M['rcQuoin'], 'roof': M['rcRoof'], 'trim': M['rcTrim'], 'door': M['rcDoor'],
         'shrub': M['rcMaple'], 'hut': M['rcHut'], 'hutRoof': M['rcHutRoof']})

# turned a little, so the gates look towards the camera and the flight climbs away up the tile
R_TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('rideau-canal')
