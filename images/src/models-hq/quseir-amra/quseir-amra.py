# Quseir Amra in the high-quality look (hq.py, parts.py), laid out in metres: the little Umayyad desert castle
# of the early 700s in Jordan's eastern desert, built of buff limestone. The audience hall's three barrel
# vaults side by side, their round ends on its front with the arched doorway and small windows; behind it
# the alcove and its two side rooms, lower and vaulted; beside it the bath house, its changing room under a
# barrel vault, the warm room under a cross vault and the hot room under its little dome on a drum, the
# furnace behind; in front, the well with the round walk of the animal that turned its water wheel, the
# wheel and the tank. Terebinth trees in the dry wadi's gravel, and visitors.
# Run: blender -b --factory-startup -P quseir-amra.py -- quseir-amra-1024.png 1024 quseir-amra.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline, wood_material

setup(top='sand')
rng = random.Random(711)
PL = Plan(0.075, origin=(3.0, 0.0))
S = PL.S
M['qaStone'] = cavity(ashlar('qaStone', '#c4a57a', '#cfb68f', '#b3966e', 1.5, 0.62, S, rough=0.9), 0.03, 0.45)
M['qaVault'] = cavity(ashlar('qaVault', '#cbae86', '#d4bd99', '#ba9e78', 1.1, 0.5, S, rough=0.9), 0.03, 0.45)
M['qaTrim'] = cavity(material('qaTrim', '#d6bf99', 0.88, vary='#c8b08a', vary_scale=18, bump=0.25, bump_scale=200), 0.03, 0.45)
M['qaDark'] = material('qaDark', '#3b2d22', 0.9)
M['qaGravel'] = material('qaGravel', '#d2c3a4', 0.95, vary='#bfae8c', vary_scale=60, bump=0.5, bump_scale=600)
M['qaStones'] = material('qaStones', '#b9a689', 0.9, vary='#a6937a', vary_scale=20, bump=0.4, bump_scale=200)
M['qaPath'] = material('qaPath', '#dcc69e', 0.95, vary='#cfb890', vary_scale=40, bump=0.2, bump_scale=400)
M['qaWood'] = wood_material('qaWood', '#7a5636', '#553a22')
M['qaWater'] = material('qaWater', '#4f7d86', 0.1, coat=0.6)
M['qaLeaf'] = material('qaLeaf', '#6f8a4c', 0.85, vary='#5f7a40', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arc(xc, zc, r, a0, a1, n=16):
    return [(xc + r * math.cos(a0 + (a1 - a0) * k / n), zc + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def vault_y(role, xa, xb, y0, y1, z0):
    """A barrel vault's extrados over the span xa..xb, running along y, springing at z0."""
    xc, r = (xa + xb) / 2, (xb - xa) / 2
    K.prism_y(role, y0, y1, [(xa, z0 - 0.1)] + arc(xc, z0, r, math.pi, 0.0) + [(xb, z0 - 0.1)])


def vault_x(role, ya, yb, x0, x1, z0):
    yc, r = (ya + yb) / 2, (yb - ya) / 2
    K.prism_x(role, x0, x1, [(yb, z0 - 0.1)] + arc(yc, z0, r, 0.0, math.pi) + [(ya, z0 - 0.1)])


# ------------------------------------------------------------------ the audience hall: three barrel vaults side by side
HX0, HX1, HY0, HY1, HW = -7.0, 7.0, -6.0, 6.0, 5.4
K.box('stone', HX0, HY0, HX1, HY1, -0.2, HW)
K.plinth('trim', rect(HX0, HY0, HX1, HY1), h=0.6, out=0.25)
K.band('trim', rect(HX0, HY0, HX1, HY1), HW - 0.35, HW, 0.18)
BAYS = [(-7.0, -2.33), (-2.33, 2.33), (2.33, 7.0)]
for k, (xa, xb) in enumerate(BAYS):
    vault_y('vault', xa - 0.18 if k == 0 else xa, xb + 0.18 if k == 2 else xb, HY0 - 0.18, HY1 + 0.18, HW - 0.05)
    xc = (xa + xb) / 2
    for y, ny in ((HY0 - 0.18, -1.0), (HY1 + 0.18, 1.0)):                                        # each vault's round end, its arch moulding and a window
        w = xb - xa
        K.relief('trim', xc, y, 0.0, ny, -0.1, 0.12, [(u, HW + v) for u, v in Kit.arch_band(w - 0.25, (w - 0.25) / 2 + 0.05, w - 0.85, (w - 0.85) / 2 + 0.05, 'round')])
        K.opening('dark', xc, y, HW + 0.2, 0.55, 1.0, 0.0, ny, 'round', 0.3)
# the doorway in the middle bay's end, its arch and lintel; small windows in the side bays
K.relief('trim', 0.0, HY0, 0.0, -1.0, -0.2, 0.3, [(u, v) for u, v in Kit.arch_band(2.6, 3.4, 1.7, 2.9, 'round')])
K.opening('door', 0.0, HY0, 0.0, 1.7, 2.9, 0.0, -1.0, 'round', 0.25)
for xc in (-4.66, 4.66):
    K.opening('dark', xc, HY0, 2.6, 0.5, 1.0, 0.0, -1.0, 'round', 0.3)
for y in (-3.0, 0.0, 3.0):
    K.opening('dark', HX0, y, 3.0, 0.45, 0.9, -1.0, 0.0, 'round', 0.3)
for xa in (-2.33, 2.33):                                                                          # the valleys between the vaults, drained by spouts
    K.relief('trim', xa, HY0 - 0.18, 0.0, -1.0, -0.1, 0.7, [(-0.12, HW + 0.1), (0.12, HW + 0.1), (0.12, HW + 0.32), (-0.12, HW + 0.32)])

# ------------------------------------------------------------------ the alcove and its side rooms behind the hall
K.box('stone', -2.2, HY1, 2.2, HY1 + 4.4, -0.2, 4.4)
vault_y('vault', -2.38, 2.38, HY1, HY1 + 4.6, 4.35)
for xa, xb in ((-6.6, -2.2), (2.2, 6.6)):
    K.box('stone', xa, HY1, xb, HY1 + 3.6, -0.2, 3.6)
    vault_y('vault', xa - 0.15, xb + 0.15, HY1, HY1 + 3.8, 3.55)

# ------------------------------------------------------------------ the bath house: changing room, warm room, hot room under its dome, furnace
BX0 = HX1
K.box('stone', BX0, -6.0, BX0 + 5.0, -0.8, -0.2, 4.2)                                             # the changing room, vaulted across
vault_x('vault', -6.18, -0.62, BX0 - 0.1, BX0 + 5.18, 4.15)
K.relief('trim', BX0 + 5.18, -3.4, 1.0, 0.0, -0.1, 0.12, [(u, 4.15 + v) for u, v in Kit.arch_band(5.0, 2.6, 4.3, 2.25, 'round')])
K.opening('dark', BX0 + 5.18, -3.4, 4.3, 0.5, 0.9, 1.0, 0.0, 'round', 0.3)
K.opening('door', BX0 + 2.5, -6.0, 0.0, 1.2, 2.3, 0.0, -1.0, 'round', 0.25)
K.relief('trim', BX0 + 2.5, -6.0, 0.0, -1.0, -0.2, 0.25, [(u, v) for u, v in Kit.arch_band(1.9, 2.7, 1.2, 2.3, 'round')])
K.box('stone', BX0, -0.8, BX0 + 4.0, 3.2, -0.2, 3.8)                                              # the warm room, under its cross vault
vault_x('vault', -0.95, 3.35, BX0 - 0.1, BX0 + 4.15, 3.75)
vault_y('vault', BX0 - 0.15, BX0 + 4.15, -0.95, 3.35, 3.75)
K.box('stone', BX0, 3.2, BX0 + 4.0, 7.2, -0.2, 4.0)                                               # the hot room and its dome
drum = [(BX0 + 2.0 + 1.9 * math.cos(math.pi / 8 + k * math.pi / 4), 5.2 + 1.9 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('trim', drum, 3.9, 4.7)
K.dome(BX0 + 2.0, 5.2, 4.65, 1.85, 1.9, M['qaVault'], name='hotRoomDome')
for k in range(1, 8, 2):                                                                         # the drum's little windows
    a = k * math.pi / 4
    K.opening('dark', BX0 + 2.0 + 1.76 * math.cos(a), 5.2 + 1.76 * math.sin(a), 4.05, 0.28, 0.5, math.cos(a), math.sin(a), 'round', 0.2)
K.box('stone', BX0 + 0.8, 7.2, BX0 + 3.2, 9.2, -0.2, 2.6)                                         # the furnace
vault_y('vault', BX0 + 0.65, BX0 + 3.35, 7.2, 9.35, 2.55)
K.box('stone', BX0 + 1.6, 8.6, BX0 + 2.4, 9.4, 2.4, 5.0)

# ------------------------------------------------------------------ the well, the animal's round walk, the water wheel and the tank
WX, WY = 12.5, -11.0
annulus('walk', M['qaStones'], 3.2 * S, 2.1 * S, PL.p(0, 0, -0.2).z, PL.p(0, 0, 0.35).z, segs=48, center=PL.xy(WX, WY))
annulus('wellCurb', M['qaTrim'], 1.4 * S, 0.9 * S, PL.p(0, 0, -0.2).z, PL.p(0, 0, 0.9).z, segs=32, center=PL.xy(WX - 3.6, WY + 1.6))
cylinder('wellWater', M['qaWater'], 0.92 * S, 0.05 * S, PL.p(WX - 3.6, WY + 1.6, 0.45), segs=24)
cylinder('wheelPost', M['qaWood'], 0.22 * S, 3.0 * S, PL.p(WX, WY, 0.0), segs=12)
bar('wheelSweep', M['qaWood'], PL.p(WX, WY, 2.5), PL.p(WX - 2.6, WY - 1.0, 2.3), 0.16 * S)                  # the beam the animal pulled
annulus('gearWheel', M['qaWood'], 1.2 * S, 0.95 * S, PL.p(0, 0, 2.15).z, PL.p(0, 0, 2.35).z, segs=32, center=PL.xy(WX, WY))
rot = Matrix.Rotation(math.radians(90.0), 4, 'X') @ Matrix.Rotation(0.0, 4, 'Z')
annulus('waterWheel', M['qaWood'], 1.5 * S, 1.25 * S, -0.12 * S, 0.12 * S, segs=32,
        matrix=Matrix.Translation(PL.p(WX - 3.6, WY + 1.6, 1.0)) @ Matrix.Rotation(math.radians(30.0), 4, 'Z') @ rot)
for k in range(8):                                                                                # its spokes and pots
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    tx, ty = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))
    bar(f'wheelSpoke{k}', M['qaWood'], PL.p(WX - 3.6, WY + 1.6, 1.0), PL.p(WX - 3.6 + tx * 1.35 * c, WY + 1.6 + ty * 1.35 * c, 1.0 + 1.35 * s_), 0.07 * S)
    K.blob('pot', WX - 3.6 + tx * 1.55 * c, WY + 1.6 + ty * 1.55 * c, 1.0 + 1.55 * s_, 0.18, 1.2)
bar('wheelAxle', M['qaWood'], PL.p(WX - 3.6, WY + 1.6, 1.0), PL.p(WX - 0.3, WY + 0.2, 2.25), 0.12 * S)
K.band('trim', rect(WX - 7.0, WY - 1.0, WX - 5.2, WY + 1.4), -0.2, 0.9, 0.3)                          # the tank
K.box('water', WX - 7.05, WY - 1.05, WX - 5.15, WY + 1.45, -0.1, 0.7)
K.turned_box('channel', WX - 4.4, WY + 1.0, 1.6, 0.45, -0.1, 0.55, math.atan2(-0.8, -1.6))

# ------------------------------------------------------------------ the wadi's gravel, terebinth trees, the path and visitors
WADI = [(-26.0, -6.0), (-16.0, -12.0), (-6.0, -17.0), (6.0, -22.0), (16.0, -26.0), (18.0, -21.0), (8.0, -17.0), (-4.0, -12.5), (-14.0, -8.0), (-26.0, -1.0)]
slab('wadi', M['qaGravel'], [PL.xy(x, y) for x, y in WADI], G - 0.003, G + 0.0004, margin=0.006)
for k in range(60):
    t = rng.uniform(0.0, 1.0)
    x = -26.0 + 44.0 * t
    y = -3.5 - 19.5 * t + rng.uniform(-2.5, 2.5)
    if PL.r(x, y) < PL.reach - 1.5:
        K.blob('stones', x, y, 0.0, rng.uniform(0.15, 0.4), 0.6)
slab('path', M['qaPath'], [PL.xy(x, y) for x, y in ((-1.0, HY0 - 0.3), (1.0, HY0 - 0.3), (2.6, -30.0), (-0.6, -30.0))], G - 0.003, G + 0.0006, margin=0.006)
for k, (x, y, h, r) in enumerate(((-12.5, 3.0, 5.0, 2.2), (-8.5, 10.5, 5.5, 2.2), (13.5, 6.0, 5.0, 2.2))):
    if PL.r(x, y) + r < PL.reach - 1.0:
        tree(f'terebinth{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='qaLeaf')
K.people([(rng.uniform(-0.5, 2.0), rng.uniform(-15.0, -8.5)) for _ in range(3)] + [(WX + rng.uniform(-1.0, 1.0), WY - 2.7) for _ in range(1)],
         PL.people_scale(), seed=711)

K.build({'stone': M['qaStone'], 'vault': M['qaVault'], 'trim': M['qaTrim'], 'dark': M['qaDark'], 'door': M['qaWood'], 'stones': M['qaStones'],
         'pot': M['terracotta'], 'water': M['qaWater'], 'channel': M['qaTrim']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('quseir-amra')
