# Kernavė, Lithuania's first capital, in the high-quality look (hq.py, parts.py, scenery.py): the hill-forts
# over the Neris valley. Four great grassy mounds stand in a row along the valley's edge, steep-sided and
# flat-topped, each with the terrace its defenders cut round it: the Altar Hill, the Throne of Mindaugas,
# the Castle Hill (the biggest) and Lizdeika's Hill; wooden stairs with handrails climb the Throne and
# the Castle Hill, visitors on their tops. Below them the valley meadow with its tussock grass, gravel
# paths across it, and the reconstructed medieval homestead inside its palisade, log houses under
# thatch; the Neris meanders across the front with its bars, banks and sedges, running off the tile at
# both sides. Behind, on the plateau, the village: the red-brick neo-Gothic church of the Virgin Mary
# with its spire, wooden houses round it; groups of oaks and limes on the slopes between the mounds.
# Run: blender -b --factory-startup -P kernave.py -- kernave-1024.png 1024 kernave.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import thatch, wood_material
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1365)


class ZPlan(Plan):
    """A Plan in metres (100 to the tile unit) whose solids can be lifted onto the ground (zoff metres)."""

    def __init__(self, scale):
        super().__init__(scale)
        self.zoff = 0.0

    def p(self, x, y, z=0.0):
        return Vector(((x - self.ox) * self.S, (y - self.oy) * self.S, G + (z + self.zoff) * self.S))


PL = ZPlan(0.01)
S = PL.S
K = Kit(PL)
M['knLog'] = wood_material('knLog', '#8f6c47', '#6e5236')
M['knStone'] = material('knStone', '#e4dccb', 0.8, vary='#d8cfbc', vary_scale=40.0)
M['knSpire'] = material('knSpire', '#4b5552', 0.6, vary='#424c49', vary_scale=40.0, bump=0.3, bump_scale=400.0)
M['knRailWood'] = material('knRailWood', '#7a5a3c', 0.8)

# the mounds, in tile units: centre, height, flat top's radius, foot's radius, stretch along x
MOUNDS = [(-0.85, 0.02, 0.19, 0.1, 0.42, 1.1), (-0.3, -0.06, 0.21, 0.1, 0.44, 1.15), (0.25, -0.02, 0.24, 0.14, 0.48, 1.2), (0.82, 0.12, 0.19, 0.09, 0.41, 1.05)]


def nz(x, y, f=1.0, s=0.37):
    return mnoise.noise(Vector((x * f, y * f, s)))


def mound(x, y, m):
    cx, cy, H, rt, rb, st = m
    d = math.hypot((x - cx) / st, y - cy) + 0.006 * nz(x, y, 6.0)
    if d >= rb:
        return 0.0
    if d <= rt:
        return H
    t = (d - rt) / (rb - rt)
    return H * (1.0 - t) ** 1.6                       # a crisp shoulder round the flat top, the slope easing out at the foot


def base(x, y):
    r = math.hypot(x, y)
    plateau = 0.12 * sst(0.15, 0.5, y + 0.05 * nz(x, 0.0, 2.0)) * sst(1.42, 1.15, r)
    meadow = 0.006 * nz(x * 1.6, y * 1.6, 1.0, 3.7)
    return max([plateau + meadow, meadow] + [mound(x, y, m) for m in MOUNDS])


class Paths:
    """Gravel paths painted on the ground; trees and grass keep off them."""
    order = 2

    def __init__(self, land, lines, width, colour):
        self.lines, self.w = lines, width
        self.i = land.mat(material('knGravel', colour, 0.95, vary='#b5a684', vary_scale=60.0, bump=0.3, bump_scale=400.0))

    def dist(self, x, y):
        best = 1e9
        for line in self.lines:
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                dx, dy = bx - ax, by - ay
                t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
                best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
        return best

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        return self.i if self.dist(x, y) < self.w / 2 + 0.002 * nz(x, y, 40.0) else None

    def clear(self, x, y, r):
        return self.dist(x, y) > self.w / 2 + r + 0.01

    def dress(self):
        pass


STAIR_B = [(-0.3, -0.56), (-0.3, -0.15)]               # the stairs up the Throne and the Castle Hill
STAIR_C = [(0.25, -0.55), (0.25, -0.15)]
PATHS = [[(-1.42, -0.42), (-0.95, -0.58), (-0.5, -0.62), (-0.03, -0.58), (0.35, -0.64), (0.6, -0.74)],
         [(-0.3, -0.61), STAIR_B[0], STAIR_B[1]], [(0.25, -0.6), STAIR_C[0], STAIR_C[1]],
         [(-0.03, -0.58), (-0.02, -0.25), (0.05, 0.25), (0.2, 0.62)]]
class MownTops:
    """The mounds' flat tops, mown short and lighter than their slopes."""
    order = 1

    def __init__(self, land):
        self.i = land.mat(material('knMown', '#8dba5e', 0.9, vary='#82ad55', vary_scale=40.0, bump=0.1, bump_scale=300.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        for cx, cy, H, rt, rb, st in MOUNDS:
            if math.hypot((x - cx) / st, y - cy) + 0.006 * nz(x, y, 6.0) <= rt + 0.002:
                return self.i
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        pass


land = Land(base=base, grass=('#6f9a43', '#79a34a'))
land.add(MownTops(land))
meander_river(land, [(-1.7, -0.86), (-0.8, -1.02), (0.1, -0.98), (0.9, -1.1), (1.7, -0.92)], width=0.15, wiggle=0.6, seed=4, bar='sand', reeds=120)
land.add(Paths(land, PATHS, 0.028, '#c4b592'))
land.build()


def gz(x, y):
    """The ground's height in metres at plan (x, y) metres."""
    return land.z(x * S, y * S) / S


# ------------------------------------------------------------------ the stairs up the mounds
for (ax, ay), (bx, by) in (STAIR_B, STAIR_C):
    x = ax / S
    y = ay / S
    while y < by / S:
        z = gz(x, y + 0.6)
        if z > 0.6:
            K.box('step', x - 1.1, y, x + 1.1, y + 1.3, z - 0.8, z + 0.12)
        if int(y) % 3 == 0:
            for sx in (-1.3, 1.3):
                K.box('rail', x + sx - 0.06, y, x + sx + 0.06, y + 0.12, z, z + 1.0)
        y += 1.2
    for sx in (-1.3, 1.3):
        pts = [PL.p(x + sx, yy / S, gz(x + sx, yy / S) + 1.0) for yy in [ay + (by - ay) * k / 30 for k in range(31)]]
        tube(f'rail{ax:.1f}{sx:.1f}', M['knRailWood'], pts, 0.06 * S)


# ------------------------------------------------------------------ the reconstructed homestead in its palisade
HX, HY, HR = 62.0, -60.0, 13.0
for k in range(72):
    a = 2 * math.pi * k / 72
    if abs(((a - math.radians(-80)) + math.pi) % (2 * math.pi) - math.pi) < 0.12:
        continue                                                        # its gate
    x, y = HX + HR * math.cos(a), HY + HR * math.sin(a)
    z = gz(x, y)
    h = 2.6 + 0.3 * rng.random()
    cylinder(f'stake{k}', M['knLog'], 0.32 * S, (h + 0.5) * S, PL.p(x, y, z - 0.5), segs=7)
    lathe(f'stakeTip{k}', M['knLog'], [(0.32 * S, 0.0), (0.0, 0.5 * S)], PL.p(x, y, z + h), segs=7)
for k, (x, y, w, d, a) in enumerate(((HX - 4.0, HY + 3.5, 7.0, 5.0, 0.2), (HX + 5.0, HY + 2.0, 5.5, 4.5, -0.3), (HX + 0.5, HY - 5.5, 6.0, 4.5, 0.05))):
    z = gz(x, y)
    PL.zoff = z
    K.turned_box('log', x, y, w, d, -0.3, 2.2, a)
    c, s_ = math.cos(a), math.sin(a)
    bm = K.bm('thatch')
    for e in (-1, 1):
        q = [(x + c * u - s_ * v, y + s_ * u + c * v) for u, v in ((-w / 2 - 0.5, e * (d / 2 + 0.6)), (w / 2 + 0.5, e * (d / 2 + 0.6)), (w / 2 + 0.5, 0.0), (-w / 2 - 0.5, 0.0))]
        zz = (1.9, 1.9, 4.6, 4.6)
        add_prism(bm, [bm.verts.new(PL.p(px, py, pz)) for (px, py), pz in zip(q, zz)],
                  [bm.verts.new(PL.p(px, py, pz + 0.45)) for (px, py), pz in zip(q, zz)])
    PL.zoff = 0.0


# ------------------------------------------------------------------ the church of the Virgin Mary and the village on the plateau
CX0, CY0, CX1, CY1 = 22.0, 82.0, 34.0, 108.0                            # the nave, its tower at the south end
PL.zoff = min(gz(x, y) for x in (CX0, CX1) for y in (CY0 - 8.0, CY1))
nave = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.box('brick', CX0, CY0, CX1, CY1, -1.0, 11.0)
K.plinth('stone', nave, 0.9, 0.25)
K.cornice('stone', nave, 11.0, 0.4, 0.6)
K.prism_y('roof', CY0 - 0.4, CY1 + 0.5, [(CX0 - 0.6, 10.9), (CX1 + 0.6, 10.9), ((CX0 + CX1) / 2, 18.0)])
for k in range(5):
    y = CY0 + 3.0 + k * 5.2
    for x, nx in ((CX0, -1.0), (CX1, 1.0)):
        K.gothic_window(x, y, 3.0, 1.5, 5.0, nx, 0.0, lights=2, frame='stone', glass='glass')
        K.buttress(x, y + 2.6, nx, 0.0, 0.8, 1.0, 9.0, steps=2, role='brick')
        K.pinnacle(x + nx * 0.5, y + 2.6, 11.0, 2.4, 0.55, shaft='brick', top='stone')
K.apse((CX0 + CX1) / 2, CY1, 5.0, 10.0, 3.6, 90.0, wall='brick', roof='roof', trim='stone', recess='dark', sides=5, windows=(-36, 0, 36))
TX0, TY0, TX1, TY1 = (CX0 + CX1) / 2 - 3.6, CY0 - 7.0, (CX0 + CX1) / 2 + 3.6, CY0 + 0.3
tower = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('brick', TX0, TY0, TX1, TY1, -1.0, 26.0)
K.plinth('stone', tower, 1.0, 0.3)
for z in (11.0, 19.0):
    K.string_course('stone', tower, z, 0.25, 0.4)
K.cornice('stone', tower, 26.0, 0.4, 0.6)
K.portal((CX0 + CX1) / 2, TY0, 0.0, 2.8, 5.2, 0.0, -1.0, orders=3, shape='pointed', frame='stone', inner='dark', door='door', gable=2.2)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    fx, fy = (TX0 + TX1) / 2 + nx * 3.6, (TY0 + TY1) / 2 + ny * 3.65
    K.gothic_window(fx, fy, 20.5, 1.8, 3.6, nx, ny, lights=2, frame='stone', glass='dark')
    if ny < 0:
        K.rose(fx, fy, 14.5, 1.2, nx, ny, M['knStone'], M['glass'], spokes=8, name='knRose')
for sx in (TX0, TX1):
    for sy in (TY0, TY1):
        K.pinnacle(sx, sy, 26.0, 4.0, 0.8, shaft='brick', top='stone', crockets='stone')
K.spire((TX0 + TX1) / 2, (TY0 + TY1) / 2, 26.0, 3.4, 16.0, M['knSpire'], sides=8, crockets=None, finial='cross', finial_mat=M['gold'], name='knSpire')
PL.zoff = 0.0
VILLAGE = [(-5.0, 88.0, 9.0, 7.0), (-18.0, 97.0, 10.0, 7.5), (52.0, 86.0, 9.0, 7.0), (60.0, 100.0, 10.0, 7.0), (8.0, 112.0, 9.0, 7.0), (-32.0, 84.0, 9.5, 7.0),
           (72.0, 74.0, 8.5, 6.5)]
for k, (x, y, w, d) in enumerate(VILLAGE):
    if math.hypot(x, y) + 9.0 > PL.reach - 4.0:
        continue
    PL.zoff = min(gz(px, py) for px in (x - w / 2, x + w / 2) for py in (y - d / 2, y + d / 2))
    K.house(x - w / 2, y - d / 2, x + w / 2, y + d / 2, 3.6, 'logWall', roof='roof2' if k % 2 else 'roof3', trim='white', front=(0.0, -1.0),
            roof_kind='gable', shutters='shutter', door='door', glass='glass')
    PL.zoff = 0.0


# ------------------------------------------------------------------ trees in groups, grass, people
TOPS = [(m[0], m[1], m[4] * 0.95 * max(1.0, m[5] * 0.8)) for m in MOUNDS]


def keep_clear(x, y, r):
    if any(math.hypot((x - cx), (y - cy)) < rr * 0.75 + r for cx, cy, rr in TOPS):
        return True
    if math.hypot(x - HX * S, y - HY * S) < HR * S + 0.04 + r:
        return True
    if CX0 * S - 0.1 - r < x < CX1 * S + 0.1 + r and TY0 * S - 0.1 - r < y < CY1 * S + 0.12 + r:
        return True
    return any(abs(x - vx * S) < vw * S / 2 + 0.05 + r and abs(y - vy * S) < vd * S / 2 + 0.07 + r for vx, vy, vw, vd in VILLAGE)


for k, area in enumerate(((0.02, 0.3, 0.15), (-0.62, 0.42, 0.16), (0.62, 0.0, 0.14), (1.1, 0.0, 0.16), (-1.15, 0.45, 0.18), (-0.6, 0.85, 0.22),
                          (0.75, 0.78, 0.2), (-1.12, -0.5, 0.14), (-0.7, -0.78, 0.12), (1.05, -0.5, 0.14), (-0.15, -0.72, 0.09))):
    wood(land, area, kind='broadleaf', size=0.04, cap=45, seed=40 + k, avoid=keep_clear)
grass_drifts(land, area=lambda x, y: 1.0 if y < -0.48 else -1.0, cap=260, seed=9, avoid=keep_clear)
SC = PL.people_scale(exaggerate=1.5)
spots = []
for m in MOUNDS:
    for k in range(3):
        a, rr = rng.uniform(0, 2 * math.pi), rng.uniform(0.0, m[3] * 0.7)
        x, y = (m[0] + rr * math.cos(a) * m[5]) / S, (m[1] + rr * math.sin(a)) / S
        spots.append((x, y, gz(x, y)))
for k in range(10):
    line = PATHS[0]
    j = rng.randrange(len(line) - 1)
    t = rng.random()
    x, y = (line[j][0] + (line[j + 1][0] - line[j][0]) * t) / S, (line[j][1] + (line[j + 1][1] - line[j][1]) * t) / S
    spots.append((x, y, gz(x, y)))
for y in (-48.0, -38.0, -28.0):
    spots.append((25.0, y, gz(25.0, y) + 0.12))
K.people(spots, SC, seed=13)

K.build({'step': wood_material('knStep', '#a07a52', '#7f5f40'),
         'rail': material('knRail', '#7a5a3c', 0.8),
         'log': wood_material('knLogWall', '#8a6845', '#6b4f33'),
         'thatch': thatch('knThatch', '#b89a62', '#8d7448'),
         'brick': cavity(material('knBrick', '#a85a3e', 0.85, vary='#985036', vary_scale=40.0, bump=0.25, bump_scale=300.0), 0.02, 0.5),
         'stone': M['knStone'],
         'roof': material('knRoof', '#7b3f33', 0.7, vary='#6d382d', vary_scale=60.0, bump=0.3, bump_scale=500.0),
         'roof2': material('knRoof2', '#8e9294', 0.6, vary='#83878a', vary_scale=60.0, metallic=0.3),
         'roof3': material('knRoof3', '#9c5a40', 0.8, vary='#8d5139', vary_scale=60.0, bump=0.3, bump_scale=500.0),
         'logWall': wood_material('knHouse', '#9c7b55', '#7c5e3e'),
         'white': material('knWhite', '#f2efe6', 0.75),
         'shutter': material('knShutter', '#4f6b55', 0.75),
         'door': material('knDoor', '#5a3f2a', 0.7),
         'glass': material('knGlass', '#384249', 0.3),
         'dark': material('knDark', '#2f2c29', 0.9),
         'lampGlass': material('knLampGlass', '#f1e8c8', 0.4)})
render('kernave')
