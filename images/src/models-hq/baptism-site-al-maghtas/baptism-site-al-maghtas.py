# The Baptism Site, Bethany beyond the Jordan (Al-Maghtas), Jordan, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres and kept low, as a museum model. The Jordan winds slow and green between thickets of
# tamarisk and reeds across the pale marl of the valley floor. On its east bank a stone terrace under a timber shade
# steps down into the water, where pilgrims stand to be baptised. Paths lead off across the marl: to the Greek
# Orthodox church of St John the Baptist, a cross-in-square of honey limestone with its gabled arms, apse and narthex,
# and its great gold dome on an arcaded drum with two small gold domes before it; and down to the excavated Byzantine
# church, its low broken walls, column stumps and apse round a pale floor, with the cross-shaped baptismal pool beside it.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P baptism-site-al-maghtas.py -- baptism-site-al-maghtas-1024.png 1024 baptism-site-al-maghtas.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.055, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1219)
LEVEL = -0.025                                      # the Jordan's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
WATER = '#628c7c'


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def outline(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


class Paths:
    """The pilgrims' paths of pale gravel across the marl: worn a hair into the ground, kept clear of trees and tufts,
    the marl again at the rim."""
    order = 0

    def __init__(self, land_, lines, half):
        self.lines, self.half = lines, half
        self.i = land_.mat(material('bsPath', '#e6dcc4', 0.95, vary='#dcd1b6', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def near(self, x, y):
        return min(to_line(pts, x, y) for pts in self.lines)

    def shape(self, x, y, z):
        return z - 0.002 * smooth((self.half - self.near(x, y)) / (0.5 * self.half))

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > sc.RIM_IN or self.near(x, y) > self.half:
            return None
        return self.i

    def clear(self, x, y, r):
        return self.near(x, y) > self.half + r

    def dress(self):
        """Nothing to lay: a path is its colour and its hollow."""


# ------------------------------------------------------------------ the ground: the marl, the Jordan, the paths
land = Land(grass=('#d6c8a4', '#c4b48e'), earth='#cdbd97')            # the marl, mottled in two tones
riv = meander_river(land, [(-0.45, 1.8), (-0.6, 1.2), (-0.95, 0.75), (-0.95, 0.15), (-0.78, -0.4), (-0.8, -0.95), (-1.05, -1.35), (-1.0, -1.8)],
                    width=0.36, level=LEVEL, wiggle=0.5, seed=31, bar='sand', reeds=90, riffles=0, colour=WATER)
land.mats[riv.i_bank] = material('bsBank', '#c2b08a', 0.95, vary='#b6a47e', vary_scale=60.0, bump=0.4, bump_scale=260.0)   # the cut banks in the marl's tone
KE = min(range(len(riv.P)), key=lambda j: math.hypot(riv.P[j][0] + 0.9, riv.P[j][1]))
EX, EY = max((riv.at(KE, riv.hwIn[KE]), riv.at(KE, -riv.hwOut[KE])), key=lambda p: p[0])
EX, EY = EX / S, EY / S                             # the east bank's waterline by the baptism terrace, metres
TX0, TX1, TY0, TY1 = EX + 1.2, EX + 6.0, EY - 3.0, EY + 3.0
CHURCH = (-5.4, -0.9, 20.7, 12.9)                   # the church's ground, metres, as drawn 1.15 times over
RUINS = (-6.0, -15.6, 17.0, -6.8)                   # the excavated church and its pool
PATHS = [[(TX1 - 0.5, EY), (-6.6, 3.0), (-4.7, 6.0)], [(TX0 + 3.0, TY0), (-6.5, -6.0), (-2.0, -7.6)],
         [(7.5, -14.8), (9.0, -20.0), (10.5, -27.0)], [(8.0, 0.0), (7.6, -4.0), (8.2, -7.9)]]
land.add(Paths(land, [[PL.xy(x, y) for x, y in pts] for pts in PATHS], 1.1 * S))
land.build()
K = Kit(PL)
KC = Kit(PL)                                        # the church's own kit, built and scaled on its own


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


def built(x, y, r):
    """True when (x, y) metres lies within r of the church, the ruins or the baptism terrace."""
    return any(a - r < x < c + r and b - r < y < d + r for a, b, c, d in (CHURCH, RUINS, (TX0 - 3.0, TY0, TX1, TY1)))


# ------------------------------------------------------------------ materials
STONE = material('bsStone', '#dcc9a3', 0.85, vary='#d2be97', vary_scale=40, bump=0.2, bump_scale=500)
TRIM = material('bsTrim', '#cbb68d', 0.85, vary='#c1ab82', vary_scale=40)
GOLD = material('bsGold', '#d8aa3e', 0.3, metallic=0.85)
TIMBER = material('bsTimber', '#7a5a3c', 0.85, vary='#6e5136', vary_scale=60)
COLUMN = material('bsColumn', '#d9cdb3', 0.85, vary='#cfc2a7', vary_scale=40)
SPOTS = []


def dome(name, x, y, z, r, rise, segs=32):
    """A gold dome: a smooth half-dome on its drum, closing in a point at its crown."""
    lathe(name, GOLD, [(r * math.cos(t * math.pi / 20) * S, rise * math.sin(t * math.pi / 20) * S) for t in range(11)], PL.p(x, y, z),
          segs=segs, smooth=True)


def gold_cross(x, y, z, h):
    KC.box('gold', x - 0.06 * h, y - 0.06 * h, x + 0.06 * h, y + 0.06 * h, z, z + h)
    KC.box('gold', x - 0.3 * h, y - 0.06 * h, x + 0.3 * h, y + 0.06 * h, z + 0.6 * h, z + 0.72 * h)


# ------------------------------------------------------------------ the church of St John the Baptist
CH_BEFORE = set(bpy.data.objects)
CX0, CX1, CY0, CY1 = 1.0, 15.0, 1.0, 11.0
CXC, CYC = 8.0, 6.0
block = outline(CX0, CY0, CX1, CY1)
KC.box('stone', CX0, CY0, CX1, CY1, -1.0, 8.0)
KC.band('trim', block, -0.5, 0.7, 0.2)
KC.string_course('trim', block, 4.2, 0.15, 0.3)
KC.cornice('trim', block, 8.0, 0.4, 0.6)
KC.box('roofFlat', CX0 + 0.2, CY0 + 0.2, CX1 - 0.2, CY1 - 0.2, 7.9, 8.12)
KC.prism_x('stone', CX0, CX1, [(CYC - 2.3, 8.0), (CYC + 2.3, 8.0), (CYC, 10.1)])        # the cross's arms: gables, their lead roofs
KC.prism_y('stone', CY0, CY1, [(CXC - 2.3, 8.0), (CXC + 2.3, 8.0), (CXC, 10.1)])
KC.prism_x('lead', CX0 - 0.3, CX1 + 0.3, [(CYC - 2.6, 8.0), (CYC + 2.6, 8.0), (CYC, 10.4)])
KC.prism_y('lead', CY0 - 0.3, CY1 + 0.3, [(CXC - 2.6, 8.0), (CXC + 2.6, 8.0), (CXC, 10.4)])
for x in (2.6, 5.3, 10.7, 13.4):                    # the south front: tall arched windows, the door, the gable's oculus
    KC.opening('dark', x, CY0, 1.6, 1.0, 2.2, 0.0, -1.0, 'round', 0.3)
KC.row('dark', CX0, CY0, CX1, CY0, 5, 5.0, 0.8, 1.8, 'round', 0.3)
KC.opening('trim', CXC, CY0, -0.1, 2.6, 4.0, 0.0, -1.0, 'round', 0.3)
KC.opening('dark', CXC, CY0, 0.0, 1.8, 3.3, 0.0, -1.0, 'round', 0.4)
KC.opening('dark', CXC, CY0, 8.5, 1.1, 1.1, 0.0, -1.0, 'round', 0.3)
for y in (2.6, 9.4):
    KC.opening('dark', CX1, y, 1.8, 0.9, 2.0, 1.0, 0.0, 'round', 0.3)
KC.apse(CX1, CYC, 3.2, 6.8, 1.3, 0.0, wall='stone', roof='lead', trim='trim', recess='dark', sides=5, windows=(-40, 0, 40), plinth=0.7)

lathe('drum', STONE, [(2.5 * S, 0.0), (2.5 * S, 4.2 * S), (0.0, 4.2 * S)], PL.p(CXC, CYC, 9.6), segs=32)   # the crossing's drum and great dome
lathe('drumCornice', TRIM, [(2.85 * S, 0.0), (2.85 * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(CXC, CYC, 13.55), segs=32)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    KC.opening('dark', CXC + 2.5 * math.cos(a), CYC + 2.5 * math.sin(a), 10.9, 0.7, 1.7, math.cos(a), math.sin(a), 'round', 0.35)
dome('dome', CXC, CYC, 13.85, 2.65, 2.8)
gold_cross(CXC, CYC, 16.5, 1.8)

NX0, NX1, NY0, NY1 = -2.6, 1.0, 1.8, 10.2           # the narthex to the west, its two small domes
narthex = outline(NX0, NY0, NX1, NY1)
KC.box('stone', NX0, NY0, NX1, NY1, -1.0, 6.4)
KC.band('trim', narthex, -0.5, 0.7, 0.2)
KC.cornice('trim', narthex, 6.4, 0.35, 0.5)
KC.box('roofFlat', NX0 + 0.2, NY0 + 0.2, NX1 - 0.2, NY1 - 0.2, 6.3, 6.52)
KC.opening('trim', NX0, CYC, -0.1, 2.8, 4.0, -1.0, 0.0, 'round', 0.3)
KC.opening('dark', NX0, CYC, 0.0, 2.0, 3.4, -1.0, 0.0, 'round', 0.4)
KC.row('dark', NX0, NY0, NX1, NY0, 2, 1.6, 0.8, 1.8, 'round', 0.3)
for k, y in enumerate((3.6, 8.4)):
    lathe(f'smallDrum{k}', STONE, [(S, 0.0), (S, 1.2 * S), (0.0, 1.2 * S)], PL.p(-0.8, y, 6.3), segs=24)
    dome(f'smallDome{k}', -0.8, y, 7.45, 1.05, 1.1, 24)
    gold_cross(-0.8, y, 8.45, 0.9)
KC.build({'stone': STONE, 'trim': TRIM, 'gold': GOLD, 'lead': material('bsLead', '#8e9396', 0.6, vary='#858a8d', vary_scale=60),
          'roofFlat': material('bsRoofFlat', '#c9b892', 0.9, vary='#bfae88', vary_scale=60), 'dark': material('bsDark', '#3a3631', 0.85)}, name='church')
CH_PIVOT = PL.p(CXC, CYC, 0.0)                     # the church drawn 1.15 times over, about its crossing, so it holds the middle
CH_SCALE = Matrix.Translation(CH_PIVOT) @ Matrix.Scale(1.15, 4) @ Matrix.Translation(-CH_PIVOT)
for ob in set(bpy.data.objects) - CH_BEFORE:
    ob.matrix_world = CH_SCALE @ ob.matrix_world
SPOTS += [(-5.6, 5.0, gz(-5.6, 5.0)), (8.9, -0.8, gz(8.9, -0.8))]

# ------------------------------------------------------------------ the excavated Byzantine church and its cross-shaped pool
RX0, RX1, RY0, RY1 = 2.0, 13.0, -14.2, -8.4
RYC = (RY0 + RY1) / 2
K.box('floor', RX0 + 0.3, RY0 + 0.3, RX1 - 0.3, RY1 - 0.3, -0.3, 0.08)
for (ax, ay), (bx, by) in zip(outline(RX0, RY0, RX1, RY1), outline(RX0, RY0, RX1, RY1)[1:] + [(RX0, RY0)]):
    length, a = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    n = max(2, int(length / 2.4))
    for k in range(n):                              # the walls broken to uneven heights, gaps where they have fallen
        if (ax, ay) == (RX1, RY0) and k == n // 2:
            continue                                # the apse opens from the east wall
        if rng.random() < 0.18:
            continue
        t0, t1 = k / n, (k + 1) / n
        mx, my = ax + (bx - ax) * (t0 + t1) / 2, ay + (by - ay) * (t0 + t1) / 2
        K.turned_box('ruin', mx, my, length / n + 0.35, 0.7, -0.3, rng.uniform(0.5, 1.5), a)
for k in range(6):                                  # the apse's curve
    a = -math.pi / 2 + math.pi * (k + 0.5) / 6
    K.turned_box('ruin', RX1 + 2.4 * math.cos(a), RYC + 2.4 * math.sin(a), 1.35, 0.7, -0.3, rng.uniform(0.6, 1.3), a + math.pi / 2)
for k, (x, y) in enumerate((x, y) for y in (RY0 + 1.9, RY1 - 1.9) for x in (4.0, 6.2, 8.4, 10.6)):
    lathe(f'column{k}', COLUMN, [(0.42 * S, 0.0), (0.42 * S, 0.25 * S), (0.32 * S, 0.3 * S), (0.32 * S, rng.uniform(0.6, 1.8) * S)], PL.p(x, y, 0.0),
          segs=16)
PX, PY, PA, PLEN = -2.0, -11.3, 1.0, 3.0             # the pool: arms 2 m wide, 6 m across
pool = [(PX + PA, PY - PLEN), (PX + PA, PY - PA), (PX + PLEN, PY - PA), (PX + PLEN, PY + PA), (PX + PA, PY + PA), (PX + PA, PY + PLEN),
        (PX - PA, PY + PLEN), (PX - PA, PY + PA), (PX - PLEN, PY + PA), (PX - PLEN, PY - PA), (PX - PA, PY - PA), (PX - PA, PY - PLEN)]
K.band('ruin', pool, -0.3, 0.55, 0.5)
K.solid('poolFloor', pool, -0.3, 0.06)
SPOTS += [(0.4, -8.4, gz(0.4, -8.4)), (6.0, -15.6, gz(6.0, -15.6)), (11.8, -7.6, gz(11.8, -7.6)), (4.8, -11.2, 0.08)]

# ------------------------------------------------------------------ the baptism terrace on the Jordan, its steps and shade
K.box('deck', TX0, TY0, TX1, TY1, ZW - 0.6, 0.55)
for k in range(4):
    K.box('deck', TX0 - 0.55 * (k + 1), EY - 1.6, TX0, EY + 1.6, ZW - 0.8, 0.55 - 0.3 * (k + 1))
for s in (-1.0, 1.0):
    y = EY + 1.75 * s
    tube(f'stepRail{s:+.0f}', TIMBER, [PL.p(TX0 - 2.2, y, ZW + 0.7), PL.p(TX0, y, 1.5), PL.p(TX0 + 1.0, y, 1.5)], 0.06 * S)
    for x in (TX0 - 2.0, TX0 - 0.9):
        K.box('timber', x - 0.07, y - 0.07, x + 0.07, y + 0.07, ZW - 0.3, 1.5 - 0.57 * (TX0 - x))
for x in (TX0 + 0.6, (TX0 + TX1) / 2, TX1 - 0.6):
    for y in (TY0 + 0.6, TY1 - 0.6):
        K.box('timber', x - 0.13, y - 0.13, x + 0.13, y + 0.13, 0.5, 3.6)
K.box('timber', TX0 + 0.2, TY0 + 0.2, TX1 - 0.2, TY1 - 0.2, 3.6, 3.82)
for k in range(7):                                  # the shade's slats over its frame
    y = TY0 + 0.4 + (TY1 - TY0 - 0.8) * k / 6
    K.box('timber', TX0, y - 0.12, TX1, y + 0.12, 3.82, 3.98)
SPOTS += [(TX0 + 2.6, EY + 1.6, 0.55), (TX0 + 4.8, EY - 1.4, 0.55), (TX0 - 0.6, EY - 0.4, 0.55 - 0.3 * 2), (EX - 0.7, EY + 0.6, ZW - 0.45)]
SPOTS += [(-7.0, -2.0, gz(-7.0, -2.0)), (8.3, -22.0, gz(8.3, -22.0))]

# ------------------------------------------------------------------ tamarisk and reeds along the Jordan, date palms, dry tufts
TAMARISK = ('#7d8f62', '#6f8457', '#899a6c')
wood(land, lambda x, y: (0.7 - riv.local(x, y)[1]) / 0.2, kind='broadleaf', size=0.05, cap=280, seed=41, colours=TAMARISK,
     avoid=lambda x, y, r: built(x / S, y / S, r / S + 1.0))
for k, area in enumerate(((0.45, 1.1, 0.32), (1.12, 0.78, 0.3), (1.08, -0.62, 0.24))):       # scrub across the back, a clump at the front right
    wood(land, area, kind='broadleaf', size=0.05, cap=45, seed=42 + k, colours=TAMARISK, avoid=lambda x, y, r: built(x / S, y / S, r / S + 1.0))
for k, (px, py, ph) in enumerate(((21.6, 1.0, 8.5), (18.8, 13.2, 7.5), (22.0, 5.4, 9.0), (-6.6, 13.4, 8.0), (-8.4, 11.6, 7.0), (16.4, -4.8, 7.0))):
    K.palm(px, py, ph, gz(px, py, 0.6), name=f'palm{k}')
    land.occupy(px * S, py * S, 1.5 * S)
grass_drifts(land, None, size=0.03, density=0.9, cap=320, seed=43, colours=('#b5ad7a', '#a7a06e', '#c0b787'),
             avoid=lambda x, y, r: built(x / S, y / S, r / S + 0.6))

K.people(SPOTS, PL.people_scale(1.5), seed=1219)
K.build({'timber': TIMBER, 'palm': material('bsPalm', '#5d7f3c', 0.8, vary='#547536', vary_scale=40),
         'ruin': material('bsRuin', '#c2ad86', 0.9, vary='#b5a07a', vary_scale=60, bump=0.4, bump_scale=300),
         'floor': material('bsFloor', '#bfa47c', 0.9, vary='#b39871', vary_scale=20),
         'poolFloor': material('bsPoolFloor', '#a89272', 0.9, vary='#9d8768', vary_scale=40),
         'deck': material('bsDeck', '#e3d7bd', 0.85, vary='#d9ccb1', vary_scale=40)})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the church's south front and the terrace to the camera, the Jordan down the left
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('baptism-site-al-maghtas')
