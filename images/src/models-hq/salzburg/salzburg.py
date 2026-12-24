# Salzburg in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres with the town and the hill drawn
# closer together, to fit, as a museum model. Hohensalzburg along the top of the Festungsberg: the long white north
# range over the town with its rows of framed windows on a battered stone footing, buttresses running down the rock
# beneath it; the Hoher Stock rising behind with its windows, quoins, cornice and dormered hipped roof; the round
# bell tower, the square keep, the Reckturm with its corbelled gallery and corner turrets under a tall roof, the
# square tower, the round corner bastions with their gun ports and low caps, and the curtain walls round the back
# under their roofed wall-walks. The hill in two steps of Nagelfluh cliff, the wooded slopes between and round its
# ends. Below, the old town: the cathedral's pale front between its twin towers, their belfry stages with louvred
# arches, clock faces and onion caps, the three portals, the nave and transept with their round-headed windows, the
# apses, and over the crossing the octagonal drum with its windows and the ribbed green dome and lantern; the
# Kollegienkirche's towers and dome; the Residenz fountain; rows of tall pastel houses, their windows framed with sills,
# string courses and cornices, arcades on some ground floors, roofs in courses with dormers and chimneys. The Salzach
# between stone embankments with their copings and railings, the Makartsteg arching over it, trees on the far bank's
# promenade, and people. The ground is one piece with the base (ground_tile, through scenery.py's Land).
# Run: blender -b --factory-startup -P salzburg.py -- salzburg-1024.png 1024 salzburg.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery
import hq

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.0145)
S = PL.S
YR, HWR = -68.0, 11.0                           # the Salzach's line and half its width (metres)
LEVEL = -0.045                                  # the water, tile units below the town
ZWm = LEVEL / S                                 # the water, metres
YQ, YF = YR + HWR - 1.2, YR - HWR + 1.2         # the faces of the town's and the far bank's embankment walls, standing in the water
XQ, XF = 70.0, 44.0                             # how far each wall runs either way from the middle
FX, DX, DY = -40.0, 4.0, -12.0                  # the cathedral: its front, the crossing's middle
KX, KY = -68.0, 4.0                             # the Kollegienkirche
BX = 22.0                                       # the Makartsteg
CL_LO = [(-24.0, 20.0), (-9.0, 18.8), (6.0, 19.6)]                                           # the lower step of cliff
CL_HI = [(-40.0, 31.0), (-22.0, 29.5), (-4.0, 29.0), (14.0, 29.5), (30.0, 31.0), (40.0, 34.0)]   # the upper, the fortress above it
ROCKS, TALUS = ('#8e8676', '#82796a', '#988f7f'), '#8a8273'                                 # Nagelfluh, a grey-brown conglomerate


def base(x, y):
    """The town's flat, and the Festungsberg rising behind it, long along the river, coming down to the town's level
    inside the rim (tile units in and out)."""
    X, Y = x / S, y / S
    n = scenery._nz(x * 1.3, y * 1.3, 2.3)
    d = math.hypot(X * 0.62, Y - 54.0)
    hill = (18.0 + 2.5 * n) * sst(60.0, 30.0, d) * sst(17.0, 36.0, Y + 3.0 * n)
    return hill * S * (1.0 - sst(PLINTH_R - 0.42, PLINTH_R - 0.07, math.hypot(x, y)))


class Town:
    """The town's paving and the promenades, the quays made up level behind their walls."""
    order = 2

    def __init__(self, land_):
        self.mats = [land_.mat(ashlar('sbPave', '#bdb6a9', '#a39c90', '#b5aea1', 1.6, 1.6, S)),
                     land_.mat(material('sbCobble', '#aaa293', 0.9, vary='#9d9587', vary_scale=1.0 / (0.5 * S), bump=0.4, bump_scale=1.0 / (0.12 * S)))]

    @staticmethod
    def quay(X, Y):
        """How far (0 to 1) the ground at (X, Y) metres is made up to the town's level behind a wall."""
        if Y > YQ:
            return 1.0 - sst(XQ - 1.0, XQ + 6.0, abs(X))
        if Y < YF:
            return 1.0 - sst(XF - 1.0, XF + 6.0, abs(X))
        return 0.0

    @staticmethod
    def kind(X, Y, r=0.0):
        """0 the paving, 1 the cobbled promenade by the river, or None."""
        if math.hypot(X, Y) * S > scenery.RIM_IN - 0.02:
            return None
        if YQ - r < Y < YQ + 6.0 + r and abs(X) < XQ + r:
            return 1
        if YF - 7.0 - r < Y < YF + r and abs(X) < XF + r:
            return 1
        if YQ + 6.0 - r <= Y < 22.0 + r and base(X * S, Y * S) < 0.6 * S:
            return 0
        return None

    def shape(self, x, y, z):
        q = self.quay(x / S, y / S)
        return z + (max(z, 0.0) - z) * q

    def pick(self, z, nzv, x, y):
        k = self.kind(x / S, y / S)
        return None if k is None else self.mats[k]

    def clear(self, x, y, r):
        return self.kind(x / S, y / S, r / S) is None

    def dress(self):
        """Nothing to lay: each surface is its colour."""


land = Land(base=base, grass=('#6f9a43', '#79a34a'), earth='#8d8574')
LOWER = cliff(land, [(x * S, y * S) for x, y in CL_LO], height=9.0 * S, seed=23, colours=ROCKS, talus=TALUS, fade=0.3, back=0.16)
UPPER = cliff(land, [(x * S, y * S) for x, y in CL_HI], height=16.0 * S, seed=21, colours=ROCKS, talus=TALUS, fade=0.25, back=0.55)
for rock_ in (LOWER, UPPER):                        # conglomerate: thick beds, broad joints, rounded relief
    rock_.beds = [(-0.05 * rock_.H + 0.34 * rock_.H * i, 0.34 * rock_.H, i % 2 == 0, i % 3) for i in range(5)]
    rock_.R = 0.07 * rock_.H
    rock_.jw = 0.05
RIVER = meander_river(land, [(-2.0, YR * S), (2.0, YR * S)], width=2 * HWR * S, depth=0.03, level=LEVEL, wiggle=0.0, seed=5,
                      bar='pebble', reeds=0, riffles=0, colour='#5d8a83')
TOWN = land.add(Town(land))
land.build()
for ob in [o for o in bpy.data.objects if o.name.startswith('scRiverStones')]:
    bpy.data.objects.remove(ob, do_unlink=True)        # a river between embankments has no boulders at its edges


def gz(x, y):
    """The ground's height in metres at (x, y) metres."""
    return land.z(x * S, y * S) / S


def zrange(x0, y0, x1, y1):
    zs = [gz(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for i in range(5) for j in range(5)]
    return min(zs), max(zs)


def keep(x, y, r):
    land.occupy(x * S, y * S, r * S)


def keep_rect(x0, y0, x1, y1):
    """Keeps trees and grass off a rectangle, metres."""
    nx, ny = max(1, int((x1 - x0) / 3.0)), max(1, int((y1 - y0) / 3.0))
    for i in range(nx + 1):
        for j in range(ny + 1):
            keep(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 2.2)


def lift(before, z):
    """Sets everything made since `before` up by z metres."""
    M_ = Matrix.Translation(Vector((0.0, 0.0, z * S)))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = M_ @ ob.matrix_world


def ring(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ materials
TILE = cavity(banded(material('sbTile', '#a6533c', 0.72, vary='#954a35', vary_scale=14, bump=0.3, bump_scale=300), 'Z', 0.314 / (0.45 * S), strength=0.35), 0.02, 0.5)
ROLES = {'render': cavity(material('sbRender', '#f0ebe0', 0.9, vary='#e3ddcf', vary_scale=4, bump=0.3, bump_scale=1.0 / (0.12 * S)), 0.02, 0.5),
         'rubble': rubble('sbRubble', '#a19a8c', '#6c665b', 1.2, 0.7, S, vary='#8e877a'),
         'footing': cavity(material('sbFooting', '#e0dbcf', 0.9, vary='#d2ccbe', vary_scale=4, bump=0.35, bump_scale=1.0 / (0.12 * S)), 0.03, 0.5),
         'trim': cavity(material('sbTrim', '#d8d1c2', 0.7, vary='#cbc4b4', vary_scale=24, bump=0.1, bump_scale=260), 0.015, 0.5),
         'white': material('sbWhiteTrim', '#f7f4ec', 0.6),
         'tile': TILE,
         'tile2': cavity(material('sbTile2', '#93513d', 0.75, vary='#844735', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5),
         'tile3': cavity(material('sbTile3', '#b0614a', 0.75, vary='#a05641', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5),
         'ridge': material('sbRidge', '#6a3a2b', 0.7),
         'slate': cavity(material('sbSlate', '#6d7072', 0.7, vary='#62656a', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5),
         'copper': material('sbCopper', '#5e9a83', 0.5, vary='#6aa58e', vary_scale=1.0 / (3.0 * S), metallic=0.3),
         'copperRib': material('sbCopperRib', '#7cb39c', 0.45, metallic=0.3),
         'marble': cavity(material('sbMarble', '#ebe4d4', 0.6, vary='#ded6c4', vary_scale=1.0 / (2.0 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5),
         'marbleT': cavity(material('sbMarbleTrim', '#d6ccb7', 0.6, vary='#cabfa9', vary_scale=1.0 / (2.0 * S)), 0.015, 0.5),
         'glass': material('sbGlass', '#3d4750', 0.3), 'door': material('sbDoor', '#5a4636', 0.7),
         'dark': material('sbDark', '#35302b', 0.9), 'louvre': material('sbLouvre', '#6b5b48', 0.8),
         'gold': M['gold'], 'steel': material('sbSteel', '#7c8387', 0.45, metallic=0.6), 'iron': material('sbIron', '#3e4245', 0.5, metallic=0.5),
         'stone': cavity(ashlar('sbBastion', '#cbc1ac', '#8f8676', '#bfb5a0', 1.5, 0.75, S), 0.02, 0.55),
         'quay': cavity(ashlar('sbQuay', '#b9b2a4', '#8c8579', '#aea799', 1.4, 0.7, S), 0.02, 0.55),
         'kerb': cavity(material('sbKerb', '#a59e91', 0.85, vary='#999285', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.02, 0.6),
         'water': material('sbFountainWater', '#6e9c98', 0.1),
         'bronze': material('sbBronze', '#4f7d6c', 0.45, metallic=0.4)}
WALLS = ('#f1dca0', '#e9c7c0', '#f4eedd', '#cfe0c5', '#f0d2a6', '#e4dcef', '#f5e6b8', '#e7b9a3', '#d9e4ea')
for k, c in enumerate(WALLS):
    ROLES[f'wall{k}'] = cavity(material(f'sbHouse{k}', c, 0.85, vary=c, vary_scale=16, bump=0.08, bump_scale=1.0 / (0.15 * S)), 0.02, 0.55)


# ------------------------------------------------------------------ openings: windows in their frames with sills, doors in their surrounds
def framed(K, x, y, z, w, h, nx, ny, frame='trim', out=0.2, fw=0.2, cross=True, shape='rect', hood=False):
    """A window set in its frame standing out of the wall, the sill below, mullion and transom across, and a hood
    moulding over it if asked."""
    K.opening('glass', x, y, z, w, h, nx, ny, shape, 0.04)
    K.relief(frame, x, y, nx, ny, -0.05, out, [(u, z + v) for u, v in K.arch_band(w + 2 * fw, h + fw, w, h, shape)])
    hw = w / 2 + fw + 0.1
    K.relief(frame, x, y, nx, ny, -0.05, out + 0.12, [(-hw, z - 0.22), (hw, z - 0.22), (hw, z + 0.01), (-hw, z + 0.01)])
    if cross and shape == 'rect':
        K.relief(frame, x, y, nx, ny, -0.05, out * 0.55, [(-0.06, z), (0.06, z), (0.06, z + h), (-0.06, z + h)])
        K.relief(frame, x, y, nx, ny, -0.05, out * 0.55 + 0.02, [(-w / 2, z + h * 0.62 - 0.06), (w / 2, z + h * 0.62 - 0.06), (w / 2, z + h * 0.62 + 0.06), (-w / 2, z + h * 0.62 + 0.06)])
    if hood:
        K.relief(frame, x, y, nx, ny, -0.05, out + 0.2, [(-hw, z + h + fw + 0.12), (hw, z + h + fw + 0.12), (hw + 0.1, z + h + fw + 0.36), (-hw - 0.1, z + h + fw + 0.36)])


def doorway(K, x, y, nx, ny, w, h, frame='trim', shape='rect', z=0.0):
    """A door set back in its surround, a step before it."""
    K.opening('door', x, y, z, w, h, nx, ny, shape, 0.06)
    K.relief(frame, x, y, nx, ny, -0.05, 0.3, [(u, z + v) for u, v in K.arch_band(w + 0.6, h + 0.3, w, h, shape)])
    K.relief(frame, x, y, nx, ny, -0.05, 0.6, [(-w / 2 - 0.4, z - 0.3), (w / 2 + 0.4, z - 0.3), (w / 2 + 0.4, z + 0.02), (-w / 2 - 0.4, z + 0.02)])


def loophole(K, x, y, z, nx, ny, w=0.6, h=1.0, d0=-0.3, d=0.45):
    """A gun port deep in the wall: a stone surround standing out round its dark slot."""
    K.relief('trim', x, y, nx, ny, d0, d, [(u, z + v) for u, v in Kit.arch_band(w + 0.5, h + 0.3, w, h, 'round')])
    K.relief('dark', x, y, nx, ny, d0, 0.0, [(-w / 2, z), (w / 2, z), (w / 2, z + h - w / 2), (0.0, z + h), (-w / 2, z + h - w / 2)])


def hip_rolls(K, x0, y0, x1, y1, z, rise, over=0.6, r=0.16, name='r'):
    """The ridge and hip rolls of a hipped roof built by Kit.hip with the same figures."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy, half = (xa + xb) / 2, (ya + yb) / 2, abs((xb - xa) - (yb - ya)) / 2
    if xb - xa >= yb - ya:
        t0, t1 = (cx - half, cy), (cx + half, cy)
    else:
        t0, t1 = (cx, cy - half), (cx, cy + half)
    zt = z + rise
    pts = lambda a, b: [tuple(PL.p(a[0], a[1], a[2])), tuple(PL.p(b[0], b[1], b[2]))]
    if half > 0.05:
        tube(f'{name}Ridge', ROLES['ridge'], pts((*t0, zt + 0.05), (*t1, zt + 0.05)), r * S)
    wide = xb - xa >= yb - ya
    for k, ((ex, ey), (tx, ty)) in enumerate((((xa, ya), t0), ((xb, ya), t1 if wide else t0), ((xb, yb), t1), ((xa, yb), t0 if wide else t1))):
        tube(f'{name}Hip{k}', ROLES['ridge'], pts((ex, ey, z + 0.05), (tx, ty, zt + 0.05)), r * S)


def quoins(K, x0, y0, x1, y1, z0, z1, out=0.14, course=0.8, role='trim'):
    """Corner quoins up a block: long and short stones by turns, standing out from both faces."""
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        for i in range(int((z1 - z0) / course)):
            za, zb = z0 + i * course, z0 + i * course + course - 0.14
            la, lb = (1.3, 0.7) if i % 2 else (0.7, 1.3)
            K.box(role, cx - sx * out, cy - sy * out, cx + sx * la, cy + sy * 0.3, za, zb)
            K.box(role, cx - sx * out, cy - sy * out, cx + sx * 0.3, cy + sy * lb, za, zb)


def dormer(K, xd, yf, zb, roof, wall, frame='white'):
    """A dormer standing on a roof's front slope: its cheeks, its own little gabled roof, its window."""
    K.box(wall, xd - 0.75, yf, xd + 0.75, yf + 2.4, zb - 0.9, zb + 1.35)
    K.prism_y(roof, yf - 0.35, yf + 2.4, [(xd - 1.05, zb + 1.25), (xd + 1.05, zb + 1.25), (xd, zb + 2.25)])
    framed(K, xd, yf, zb + 0.1, 0.75, 0.95, 0.0, -1.0, frame, out=0.12, fw=0.12, cross=False)


# ------------------------------------------------------------------ the old town's houses
def town_house(n, w, d, h, wall, roof, arcade, side, rng):
    """A tall town house about its own origin, its front to -y: the ground floor arcaded behind round arches on piers,
    or a door and shop windows over a plinth; string course, framed windows with sills on each floor (hoods on some),
    the cornice; a roof in courses, its ridge along the front, the gable walls, a chimney and dormers."""
    K = Kit(Plan(S))
    hw, hd = w / 2, d / 2
    out = ring(-hw, -hd, hw, hd)
    GF = 4.0
    if arcade:
        K.box(wall, -hw, -hd + 2.6, hw, hd, -1.5, GF)
        K.box(wall, -hw, -hd, hw, hd, GF, h)
        bays = max(2, int(round(w / 3.4)))
        bw = w / bays
        for b in range(bays):
            xb = -hw + bw * (b + 0.5)
            K.relief(wall, xb, -hd, 0.0, -1.0, -2.6, 0.0, Kit.arch_band(bw + 0.02, GF, bw - 1.0, GF - 0.8, 'round'))
            K.relief('white', xb, -hd, 0.0, -1.0, -0.05, 0.14, Kit.arch_band(bw - 0.7, GF - 0.5, bw - 1.0, GF - 0.8, 'round'))
            K.opening('glass', xb, -hd + 2.6, 0.5, bw - 1.8, 2.2, 0.0, -1.0, 'rect', 0.06)
        K.band('trim', [(-hw, -hd + 2.6), (hw, -hd + 2.6), (hw, hd), (-hw, hd)], -0.2, 0.4, 0.1)
    else:
        K.box(wall, -hw, -hd, hw, hd, -1.5, h)
        K.band('trim', out, -0.2, 0.6, 0.14)
        cols = max(2, int(w / 2.6))
        for c in range(cols):
            xc = -hw + w * (c + 0.5) / cols
            if c == cols // 2:
                doorway(K, xc, -hd, 0.0, -1.0, 1.3, 2.6, 'white', 'round' if rng.random() < 0.5 else 'rect')
            else:
                framed(K, xc, -hd, 0.8, 1.5, 2.1, 0.0, -1.0, 'white', out=0.16, cross=False)
    K.band('trim', out, GF - 0.1, GF + 0.25, 0.16)
    hood = rng.random() < 0.5
    floors = []
    z = GF + 0.9
    while z + 1.8 < h - 1.0:
        floors.append(z)
        z += 3.2
    cols = max(2, int(w / 2.4))
    for f, zf in enumerate(floors):
        for c in range(cols):
            framed(K, -hw + w * (c + 0.5) / cols, -hd, zf, 1.05, 1.75 if f < 2 else 1.55, 0.0, -1.0, 'white', hood=hood and f == 0)
        if side:
            ns = max(2, int(d / 2.8))
            for c in range(ns):
                framed(K, hw, -hd + d * (c + 0.5) / ns, zf, 1.0, 1.6, 1.0, 0.0, 'white')
    K.cornice('trim', out, h, out=0.6, h=0.9)
    s = math.tan(math.radians(rng.uniform(33.0, 40.0)))
    T, EO = 0.3, 0.6
    rise = hd * s
    top = coursed_profile(-hd - EO, hd + EO, h - s * EO + T, 0.0, h + rise + T, max(5, int(rise / 0.5)), 0.17)
    K.prism_x(roof, -hw - 0.05, hw + 0.05, top + [(hd + EO, h - s * EO), (0.0, h + rise), (-hd - EO, h - s * EO)])
    K.prism_x(wall, -hw + 0.01, hw - 0.01, [(-hd + 0.01, h - 0.05), (hd - 0.01, h - 0.05), (0.0, h + rise - 0.05)])
    K.box('ridge', -hw - 0.05, -0.2, hw + 0.05, 0.2, h + rise + T - 0.15, h + rise + T + 0.16)
    K.chimney(hw * rng.uniform(-0.6, 0.6), rng.uniform(0.6, 1.6), h - 0.5, rise + T + 1.4, w=0.85, role=wall, cap='trim')
    nd = 1 if w < 8.6 else 2
    for i in range(nd):
        xd = 0.0 if nd == 1 else (-w / 4 if i == 0 else w / 4)
        yf = -hd + 1.0
        dormer(K, xd, yf, h + s + T, roof, wall)
    K.build(ROLES, f'sbHouse{n}')


HOUSE_N = [0]


def house_row(x0, x1, yf, d, hlo, hhi, seed, arcades=0.3, side_end=True):
    """A row of houses side by side from x0 to x1, their fronts on yf, each its own width, height, colour and roof."""
    rng = random.Random(seed)
    spans, x = [], x0
    while x1 - x > 6.0:
        w = rng.uniform(7.4, 10.6)
        if x1 - x - w < 6.5:
            w = x1 - x
        spans.append((x, w))
        x += w
    for i, (xa, w) in enumerate(spans):
        n = HOUSE_N[0]
        HOUSE_N[0] += 1
        h = rng.uniform(hlo, hhi)
        cy = yf + d / 2 + rng.uniform(-0.3, 0.3)
        cx = xa + w / 2
        before = set(bpy.data.objects)
        town_house(n, w - 0.02, d, h, f'wall{(n * 4 + seed) % len(WALLS)}', ('tile', 'tile2', 'tile3')[rng.randrange(3)],
                   rng.random() < arcades, side_end and i == len(spans) - 1, rng)
        zg = zrange(xa, cy - d / 2, xa + w, cy + d / 2)[1]
        mw = Matrix.Translation((cx * S, cy * S, zg * S))
        for ob in set(bpy.data.objects) - before:
            ob.matrix_world = mw @ ob.matrix_world
        keep_rect(xa - 1.0, cy - d / 2 - 1.0, xa + w + 1.0, cy + d / 2 + 1.0)


house_row(-76.0, -30.0, YQ + 6.5, 11.0, 14.0, 19.0, 11, arcades=0.35)          # along the quay, the Rudolfskai
house_row(-24.0, 16.0, YQ + 6.5, 11.0, 14.0, 19.0, 12, arcades=0.35)
house_row(28.0, 72.0, YQ + 6.5, 11.0, 14.0, 18.0, 13, arcades=0.35)
house_row(-78.0, -44.0, -37.0, 10.0, 13.0, 17.0, 14, arcades=0.0)              # behind it, round the squares
house_row(36.0, 74.0, -36.0, 10.0, 13.0, 17.0, 15, arcades=0.2)
house_row(40.0, 74.0, -21.0, 10.0, 12.0, 16.0, 16, arcades=0.0)
house_row(40.0, 66.0, -6.0, 10.0, 12.0, 15.0, 17, arcades=0.0)
house_row(-34.0, -8.0, 9.0, 9.0, 11.0, 14.0, 18, arcades=0.0)
house_row(-95.0, -79.0, -23.0, 10.0, 12.0, 15.0, 19, arcades=0.0)              # the town's ends, out to the rim
house_row(77.0, 93.0, -24.0, 10.0, 12.0, 15.0, 20, arcades=0.0)

# ------------------------------------------------------------------ the cathedral
KD = Kit(PL)
CB = set(bpy.data.objects)


def round_window(K, x, y, z, nx, ny, w, h, frame='marbleT'):
    framed(K, x, y, z, w, h, nx, ny, frame, out=0.25, fw=0.3, cross=False, shape='round')


def pilasters(K, x, y, nx, ny, us, z0, z1, role='marbleT', wid=0.9, out=0.35):
    for u in us:
        K.relief(role, x, y, nx, ny, -0.05, out, [(u - wid / 2, z0), (u + wid / 2, z0), (u + wid / 2, z1), (u - wid / 2, z1)])


def onion(name, x, y, z, r, mat, tall=1.0):
    """A copper onion cap on a square tower: its eaves, the bulb, the neck, the lantern with its openings, a second
    small bulb, the spike, the gold ball and cross."""
    prof = [(r + 0.3, 0.0), (r + 0.35, 0.35), (r * 0.9, 0.6), (r * 1.02, 1.6 * tall), (r * 0.95, 2.6 * tall), (r * 0.62, 3.7 * tall),
            (r * 0.3, 4.5 * tall), (r * 0.26, 5.1 * tall), (0.0, 5.15 * tall)]
    lathe(f'{name}Bulb', mat, [(a * S, b * S) for a, b in prof], PL.p(x, y, z), segs=8, smooth=False)
    zl = z + 5.0 * tall
    lathe(f'{name}LanternFloor', ROLES['marbleT'], [(a * S, b * S) for a, b in ((r * 0.42, 0.0), (r * 0.42, 0.25))], PL.p(x, y, zl), segs=8)
    cylinder(f'{name}LanternCore', ROLES['dark'], r * 0.24 * S, 2.2 * S, PL.p(x, y, zl + 0.25), segs=8)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        cylinder(f'{name}LanternPost{k}', ROLES['marble'], 0.16 * S, 2.2 * S, PL.p(x + r * 0.36 * math.cos(a), y + r * 0.36 * math.sin(a), zl + 0.25), segs=6)
    zt = zl + 2.45
    lathe(f'{name}Top', mat, [(a * S, b * S) for a, b in ((r * 0.46, 0.0), (r * 0.48, 0.3), (r * 0.36, 0.5), (r * 0.4, 1.1), (r * 0.2, 1.8),
                                                         (0.12, 2.3), (0.1, 3.6), (0.0, 3.65))], PL.p(x, y, zt), segs=8)
    lathe(f'{name}Ball', ROLES['gold'], [(a * S, b * S) for a, b in ((0.0, 0.0), (0.3, 0.1), (0.38, 0.38), (0.3, 0.66), (0.0, 0.76))], PL.p(x, y, zt + 3.4), segs=16, smooth=True)
    box_m(f'{name}Cross', ROLES['gold'], Matrix.Translation(PL.p(x, y, zt + 5.0)), (0.16 * S, 0.16 * S, 2.2 * S))
    box_m(f'{name}CrossArm', ROLES['gold'], Matrix.Translation(PL.p(x, y, zt + 5.4)), (1.1 * S, 0.16 * S, 0.16 * S))


NH = 24.0                                                                 # the nave's eaves
# the nave, the transept and the choir, round-headed windows between pilasters, the cornice, roofs in courses
for x0, x1, y0, y1, along in ((FX + 9.0, DX - 9.0, DY - 10.0, DY + 10.0, 'x'), (DX - 9.0, DX + 9.0, DY - 18.0, DY + 18.0, 'y'),
                               (DX + 9.0, DX + 21.0, DY - 10.0, DY + 10.0, 'x')):
    KD.box('marble', x0, y0, x1, y1, -1.0, NH)
    KD.band('marbleT', ring(x0, y0, x1, y1), -0.2, 1.2, 0.4)
    KD.cornice('marbleT', ring(x0, y0, x1, y1), NH, out=0.9, h=1.3)
    rise = (y1 - y0 if along == 'x' else x1 - x0) / 2 * 0.62
    if along == 'x':
        half = (y1 - y0) / 2
        top = coursed_profile(y0 - 0.8, y1 + 0.8, NH - 0.2, (y0 + y1) / 2, NH + rise, 10, 0.18)
        KD.prism_x('slate', x0 - 0.3, x1 + 0.3, top + [(y1 + 0.8, NH - 0.5), ((y0 + y1) / 2, NH + rise - 0.3), (y0 - 0.8, NH - 0.5)])
        bays = int((x1 - x0) / 5.0)
        for b in range(bays):
            xb = x0 + (x1 - x0) * (b + 0.5) / bays
            round_window(KD, xb, y0, 7.0, 0.0, -1.0, 2.0, 5.0)
            round_window(KD, xb, y0, 15.5, 0.0, -1.0, 1.8, 4.2)
        pilasters(KD, x0 + (x1 - x0) / 2, y0, 0.0, -1.0, [-(x1 - x0) / 2 + (x1 - x0) * b / bays for b in range(bays + 1)], 1.2, NH - 1.3)
    else:
        top = coursed_profile(x0 - 0.8, x1 + 0.8, NH - 0.2, (x0 + x1) / 2, NH + rise, 10, 0.18)
        KD.prism_y('slate', y0 - 0.3, y1 + 0.3, top + [(x1 + 0.8, NH - 0.5), ((x0 + x1) / 2, NH + rise - 0.3), (x0 - 0.8, NH - 0.5)])
        for xb in (x0 + 4.5, x1 - 4.5):
            round_window(KD, xb, y0 + 2.0, 8.0, 0.0, -1.0, 1.8, 4.5)
# the apses at the transept's ends and the choir's: half-round, their windows, their half-domed roofs
for k, (ax, ay, r) in enumerate(((DX, DY - 18.0, 8.6), (DX, DY + 18.0, 8.6), (DX + 21.0, DY, 9.6))):
    lathe(f'domApse{k}', ROLES['marble'], [(r * S, -1.0 * S), (r * S, NH * S)], PL.p(ax, ay, 0.0), segs=40)
    annulus(f'domApseCornice{k}', ROLES['marbleT'], (r + 0.9) * S, (r - 0.5) * S, G + (NH - 0.7) * S, G + NH * S, segs=40, center=PL.xy(ax, ay))
    annulus(f'domApsePlinth{k}', ROLES['marbleT'], (r + 0.4) * S, (r - 0.5) * S, G - 0.2 * S, G + 1.2 * S, segs=40, center=PL.xy(ax, ay))
    lathe(f'domApseRoof{k}', ROLES['slate'], [(a * S, b * S) for a, b in ((r + 1.0, -0.2), (r + 1.0, 0.1)) + tuple((r + 0.8 - (r + 0.8) * i / 6 + 0.15 * (i % 2), 0.1 + 4.4 * i / 6) for i in range(1, 6)) + ((0.0, 4.6),)],
          PL.p(ax, ay, NH), segs=40)
    out_a = math.atan2(ay - DY, ax - DX)
    for j in (-1, 0, 1):
        a = out_a + j * 0.6
        round_window(KD, ax + r * math.cos(a), ay + r * math.sin(a), 8.0, math.cos(a), math.sin(a), 1.8, 4.6)
# the crossing: the octagonal drum, its windows between pilasters, the cornice; the ribbed dome; the lantern
D0, D1, RD = 30.5, 38.5, 9.4
lathe('domDrum', ROLES['marble'], [(RD * S, (NH - 2.0) * S), (RD * S, D1 * S)], PL.p(DX, DY, 0.0), segs=8)
for z0, z1, o in ((D0 - 0.4, D0 + 0.3, 0.5), (D1 - 0.9, D1, 0.8)):
    lathe(f'domDrumBand{z0:.0f}', ROLES['marbleT'], [((RD + o) * S, z0 * S), ((RD + o) * S, z1 * S)], PL.p(DX, DY, 0.0), segs=8)
ap = RD * math.cos(math.pi / 8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    round_window(KD, DX + ap * math.cos(a), DY + ap * math.sin(a), D0 + 1.4, math.cos(a), math.sin(a), 2.0, 4.6)
    ac = 2 * math.pi * k / 8
    KD.relief('marbleT', DX + RD * math.cos(ac), DY + RD * math.sin(ac), math.cos(ac), math.sin(ac), -0.4, 0.45, [(-0.6, D0 + 0.3), (0.6, D0 + 0.3), (0.6, D1 - 0.9), (-0.6, D1 - 0.9)])
DOME = [(RD + 0.3, 0.0), (RD + 0.1, 1.2), (RD - 0.6, 3.2), (RD - 2.0, 5.4), (RD - 4.0, 7.4), (RD - 6.4, 8.9), (2.4, 9.6)]
lathe('domDome', ROLES['copper'], [(a * S, (D1 + b) * S) for a, b in DOME + [(2.4, 9.9), (0.0, 9.9)]], PL.p(DX, DY, 0.0), segs=48, smooth=True)
for k in range(8):                                                       # the ribs, standing out of the dome
    a = 2 * math.pi * k / 8
    c_, s_ = math.cos(a), math.sin(a)
    KD.side_prism('copperRib', DX, DY, c_, s_, 0.7, [(r_ + 0.45, D1 + z) for r_, z in DOME] + [(r_ - 0.3, D1 + z) for r_, z in reversed(DOME)])
ZL = D1 + 9.9
lathe('domLantern', ROLES['marble'], [(2.2 * S, 0.0), (2.2 * S, 4.2 * S)], PL.p(DX, DY, ZL), segs=8)
lathe('domLanternCornice', ROLES['marbleT'], [(2.6 * S, 3.9 * S), (2.6 * S, 4.4 * S)], PL.p(DX, DY, ZL), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    ar = 2.2 * math.cos(math.pi / 8)
    KD.relief('dark', DX + ar * math.cos(a), DY + ar * math.sin(a), math.cos(a), math.sin(a), -0.2, 0.05,
              [(u, ZL + 0.8 + v) for u, v in hq.window_outline(0.8, 2.3, 'round')])
lathe('domLanternCap', ROLES['copper'], [(a * S, b * S) for a, b in ((2.5, 0.0), (2.2, 0.8), (1.2, 2.0), (0.4, 3.0), (0.12, 3.4), (0.1, 4.6), (0.0, 4.7))],
      PL.p(DX, DY, ZL + 4.4), segs=8)
lathe('domLanternBall', ROLES['gold'], [(a * S, b * S) for a, b in ((0.0, 0.0), (0.32, 0.1), (0.4, 0.4), (0.32, 0.7), (0.0, 0.8))], PL.p(DX, DY, ZL + 8.0), segs=16, smooth=True)
# the front: the middle bay and its pediment, three portals, the two towers in stages
FW = 9.0
KD.box('marble', FX, DY - 6.0, FX + FW, DY + 6.0, -1.0, 31.0)
KD.prism_x('marble', FX, FX + FW, [(DY - 6.0, 31.0), (DY + 6.0, 31.0), (DY, 36.0)])
KD.prism_x('marbleT', FX - 0.8, FX + 0.4, [(DY - 6.6, 30.6), (DY + 6.6, 30.6), (DY + 6.6, 31.4), (DY, 36.6), (DY - 6.6, 31.4)])
for sy in (-1.0, 1.0):
    KD.prism_x('marbleT', FX - 0.8, FX + 0.4, [(DY, 36.3), (DY + sy * 6.6, 31.2), (DY + sy * 6.6, 31.9), (DY, 37.0)])
for zc in (NH, 31.0):
    KD.box('marbleT', FX - 0.7, DY - 6.0, FX + 0.2, DY + 6.0, zc - 1.0, zc)
pilasters(KD, FX, DY, -1.0, 0.0, [-5.4, -1.8, 1.8, 5.4], 1.2, NH - 1.0, wid=1.0, out=0.45)
KD.portal(FX, DY, 0.0, 3.6, 7.2, -1.0, 0.0, orders=3, shape='round', frame='marbleT', inner='dark', door='door', step=0.45)
round_window(KD, FX, DY, 12.5, -1.0, 0.0, 2.4, 5.4)
round_window(KD, FX, DY, 25.0, -1.0, 0.0, 1.8, 3.6)
for k in range(3):                                                          # the statues on the pediment
    y_, z_ = ((DY - 6.0, 31.4), (DY, 37.0), (DY + 6.0, 31.4))[k]
    KD.box('marbleT', FX - 0.2, y_ - 0.6, FX + 1.0, y_ + 0.6, z_, z_ + 0.8)
    lathe(f'domStatue{k}', ROLES['marble'], [(a * S, b * S) for a, b in ((0.45, 0.0), (0.5, 1.2), (0.38, 2.0), (0.25, 2.3), (0.32, 2.7), (0.0, 3.1))],
          PL.p(FX + 0.4, y_, z_ + 0.8), segs=10, smooth=True)
TH = 40.0                                                                   # the towers' tops
for sy in (-1.0, 1.0):
    y0, y1 = (DY - 15.0, DY - 6.0) if sy < 0 else (DY + 6.0, DY + 15.0)
    yc = (y0 + y1) / 2
    xc = FX + FW / 2
    tr = ring(FX, y0, FX + FW, y1)
    KD.box('marble', FX, y0, FX + FW, y1, -1.0, NH)                         # the lower stage, with its portal and windows
    KD.band('marbleT', tr, -0.2, 1.2, 0.4)
    KD.cornice('marbleT', tr, NH, out=0.8, h=1.2)
    quoins(KD, FX, y0, FX + FW, y1, 1.2, NH - 1.2, out=0.12, course=1.0, role='marbleT')
    KD.portal(FX, yc, 0.0, 2.6, 5.6, -1.0, 0.0, orders=2, shape='round', frame='marbleT', inner='dark', door='door', step=0.4)
    round_window(KD, FX, yc, 11.0, -1.0, 0.0, 1.8, 4.0)
    round_window(KD, FX, yc, 17.5, -1.0, 0.0, 1.6, 3.4)
    round_window(KD, xc, y0 if sy < 0 else y1, 11.0, 0.0, sy, 1.8, 4.0)
    round_window(KD, xc, y0 if sy < 0 else y1, 17.5, 0.0, sy, 1.6, 3.4)
    b = 0.4                                                                 # the belfry: louvred arches between pilasters
    KD.box('marble', FX + b, y0 + b, FX + FW - b, y1 - b, NH, 33.0)
    KD.cornice('marbleT', ring(FX + b, y0 + b, FX + FW - b, y1 - b), 33.0, out=0.7, h=1.0)
    for nx, ny, px, py in ((-1.0, 0.0, FX + b, yc), (0.0, -1.0, xc, y0 + b), (0.0, 1.0, xc, y1 - b), (1.0, 0.0, FX + FW - b, yc)):
        KD.relief('dark', px, py, nx, ny, -0.6, 0.02, [(u, NH + 1.4 + v) for u, v in hq.window_outline(2.6, 6.0, 'round')])
        KD.relief('marbleT', px, py, nx, ny, -0.05, 0.3, [(u, NH + 1.4 + v) for u, v in Kit.arch_band(3.4, 6.4, 2.6, 6.0, 'round')])
        for j in range(7):
            zj = NH + 1.8 + 0.62 * j
            KD.relief('louvre', px, py, nx, ny, -0.5, -0.1, [(-1.3, zj), (1.3, zj), (1.3, zj + 0.18), (-1.3, zj + 0.3)])
        pilasters(KD, px, py, nx, ny, [-3.4, 3.4], NH + 0.2, 32.0, wid=0.8, out=0.35)
    b2 = 0.8                                                                # the clock stage, its dials on every face
    KD.box('marble', FX + b2, y0 + b2, FX + FW - b2, y1 - b2, 33.0, TH)
    KD.cornice('marbleT', ring(FX + b2, y0 + b2, FX + FW - b2, y1 - b2), TH, out=0.6, h=0.8)
    for nx, ny, px, py in ((-1.0, 0.0, FX + b2, yc), (0.0, -1.0, xc, y0 + b2), (0.0, 1.0, xc, y1 - b2), (1.0, 0.0, FX + FW - b2, yc)):
        circ = [(1.5 * math.cos(2 * math.pi * i / 20), 36.4 + 1.5 * math.sin(2 * math.pi * i / 20)) for i in range(20)]
        KD.relief('gold', px, py, nx, ny, -0.05, 0.2, circ)
        KD.relief('marbleT', px, py, nx, ny, -0.05, 0.28, [(u * 0.82, 36.4 + (v - 36.4) * 0.82) for u, v in circ])
        for hand in ((0.0, 0.0, 0.0, 1.1), (0.0, 0.0, 0.8, -0.3)):
            KD.relief('iron', px, py, nx, ny, -0.05, 0.36, [(hand[0] - 0.09, 36.4 + hand[1]), (hand[2] + 0.09, 36.4 + hand[3]), (hand[2] - 0.09, 36.4 + hand[3])])
    onion(f'domTower{int(sy)}', xc, yc, TH, 3.4, ROLES['copper'])
KD.people([(FX - 6.0, DY - 4.0), (FX - 9.0, DY + 3.0), (FX - 4.0, DY + 11.0), (FX - 14.0, DY - 12.0)], PL.people_scale(1.5), seed=31)
KD.build(ROLES, name='dom')
keep_rect(FX - 1.0, DY - 28.0, DX + 32.0, DY + 28.0)

# ------------------------------------------------------------------ the Kollegienkirche: its front between two towers, the drum and dome
KK = Kit(PL)
k0, k1, ky0, ky1 = KX - 9.0, KX + 9.0, KY - 12.0, KY + 13.0
KK.box('marble', k0, ky0, k1, ky1, -1.0, 21.0)
KK.band('marbleT', ring(k0, ky0, k1, ky1), -0.2, 1.0, 0.35)
KK.cornice('marbleT', ring(k0, ky0, k1, ky1), 21.0, out=0.8, h=1.1)
top = coursed_profile(k0 - 0.7, k1 + 0.7, 20.8, KX, 26.5, 8, 0.16)
KK.prism_y('slate', ky0 + 0.5, ky1 + 0.3, top + [(k1 + 0.7, 20.5), (KX, 26.2), (k0 - 0.7, 20.5)])
KK.portal(KX, ky0, 0.0, 3.0, 6.4, 0.0, -1.0, orders=2, shape='round', frame='marbleT', inner='dark', door='door', step=0.4)
round_window(KK, KX, ky0, 10.5, 0.0, -1.0, 2.2, 4.8)
pilasters(KK, KX, ky0, 0.0, -1.0, [-4.0, -2.2, 2.2, 4.0], 1.0, 20.0, wid=0.8, out=0.4)
KK.prism_x('marble', k0 + 3.0, k1 - 3.0, [(ky0, 21.0), (ky0 + 1.2, 21.0), (ky0 + 1.2, 25.0), (ky0, 25.0)])
KK.cornice('marbleT', ring(k0 + 3.0, ky0, k1 - 3.0, ky0 + 1.2), 25.0, out=0.5, h=0.7)
for sx in (-1.0, 1.0):
    tx = KX + sx * 7.0
    tr = ring(tx - 2.6, ky0, tx + 2.6, ky0 + 5.2)
    KK.box('marble', tx - 2.6, ky0, tx + 2.6, ky0 + 5.2, 21.0, 31.0)
    KK.cornice('marbleT', tr, 31.0, out=0.5, h=0.7)
    for nx, ny, px, py in ((0.0, -1.0, tx, ky0), (sx, 0.0, tx + sx * 2.6, ky0 + 2.6)):
        KK.relief('dark', px, py, nx, ny, -0.5, 0.02, [(u, 23.0 + v) for u, v in hq.window_outline(1.6, 4.4, 'round')])
        KK.relief('marbleT', px, py, nx, ny, -0.05, 0.25, [(u, 23.0 + v) for u, v in Kit.arch_band(2.2, 4.7, 1.6, 4.4, 'round')])
    onion(f'kollegienTower{int(sx)}', tx, ky0 + 2.6, 31.0, 1.9, ROLES['copper'], tall=0.7)
for k in range(5):
    round_window(KK, k1, ky0 + 4.0 + 4.0 * k, 8.0, 1.0, 0.0, 1.8, 4.6)
lathe('kollegienDrum', ROLES['marble'], [(6.2 * S, 20.0 * S), (6.2 * S, 27.5 * S)], PL.p(KX, KY + 3.0, 0.0), segs=8)
lathe('kollegienDrumCornice', ROLES['marbleT'], [(6.8 * S, 26.8 * S), (6.8 * S, 27.6 * S)], PL.p(KX, KY + 3.0, 0.0), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    round_window(KK, KX + 5.73 * math.cos(a), KY + 3.0 + 5.73 * math.sin(a), 22.4, math.cos(a), math.sin(a), 1.4, 3.2)
KDOME = [(6.5, 0.0), (6.3, 1.0), (5.4, 3.0), (3.8, 5.0), (1.6, 6.2)]
lathe('kollegienDome', ROLES['copper'], [(a * S, (27.6 + b) * S) for a, b in KDOME + [(1.6, 6.5), (0.0, 6.5)]], PL.p(KX, KY + 3.0, 0.0), segs=40, smooth=True)
for k in range(8):
    a = 2 * math.pi * k / 8
    KK.side_prism('copperRib', KX, KY + 3.0, math.cos(a), math.sin(a), 0.55, [(r_ + 0.35, 27.6 + z) for r_, z in KDOME] + [(r_ - 0.3, 27.6 + z) for r_, z in reversed(KDOME)])
lathe('kollegienLantern', ROLES['marble'], [(1.5 * S, 0.0), (1.5 * S, 2.6 * S), (1.8 * S, 2.6 * S), (1.8 * S, 2.9 * S)], PL.p(KX, KY + 3.0, 34.1), segs=8)
lathe('kollegienLanternCap', ROLES['copper'], [(a * S, b * S) for a, b in ((1.8, 0.0), (1.2, 1.0), (0.4, 1.8), (0.1, 2.2), (0.08, 3.0), (0.0, 3.05))],
      PL.p(KX, KY + 3.0, 37.0), segs=8)
KK.build(ROLES, name='kollegien')
keep_rect(k0 - 1.0, ky0 - 1.0, k1 + 1.0, ky1 + 1.0)

# ------------------------------------------------------------------ the Residenz fountain in its octagonal basin on Residenzplatz
RX, RY = -4.0, -35.0
KF = Kit(PL)
lathe('fountainBasin', ROLES['marbleT'], [(a * S, b * S) for a, b in ((6.0, -0.2), (6.2, 0.5), (6.0, 0.9), (5.5, 0.9), (5.5, 0.3), (0.0, 0.3))], PL.p(RX, RY, 0.0), segs=8)
cylinder('fountainWater', ROLES['water'], 5.45 * S, 0.1 * S, PL.p(RX, RY, 0.55), segs=8)
lathe('fountainShaft', ROLES['marble'], [(a * S, b * S) for a, b in ((1.6, 0.0), (1.6, 1.6), (1.0, 2.0), (0.8, 3.4), (1.2, 3.6), (2.8, 3.9), (3.0, 4.2), (2.5, 4.4), (0.6, 4.5),
                                                                    (0.5, 6.2), (0.9, 6.4), (1.7, 6.6), (1.8, 6.85), (1.4, 7.0), (0.4, 7.1), (0.35, 7.8), (0.0, 7.85))],
      PL.p(RX, RY, 0.4), segs=24, smooth=True)
for k in range(4):                                                         # the horses about the shaft's foot
    a = math.pi / 4 + k * math.pi / 2
    c_, s_ = math.cos(a), math.sin(a)
    KF.blob('bronze', RX + 2.0 * c_, RY + 2.0 * s_, 1.6, 0.75, 1.3)
    KF.blob('bronze', RX + 2.7 * c_, RY + 2.7 * s_, 2.2, 0.45, 1.2)
KF.blob('bronze', RX, RY, 8.9, 0.55, 1.6)                                    # the Triton on top
KF.build(ROLES, name='fountain')
keep(RX, RY, 6.5)

# ------------------------------------------------------------------ the embankments: walls of ashlar, copings, railings; the Makartsteg
KQ = Kit(PL)
for face, xmax, sgn in ((YQ, XQ, 1.0), (YF, XF, -1.0)):
    yb = face + sgn * 2.4
    KQ.box('quay', -xmax, min(face, yb), xmax, max(face, yb), ZWm - 1.2, 0.25)
    KQ.box('kerb', -xmax - 0.2, min(face - sgn * 0.3, yb), xmax + 0.2, max(face - sgn * 0.3, yb), 0.25, 0.55)
    for sx in (-1.0, 1.0):                                                 # the walls' ends turned back into the bank
        KQ.box('quay', sx * xmax - 1.2, min(face, face + sgn * 8.0), sx * xmax + 1.2, max(face, face + sgn * 8.0), ZWm - 1.2, 0.3)
    for k in range(int(2 * xmax / 2.2)):                                   # the railing's posts on the coping
        xk = -xmax + 1.0 + 2.2 * k
        if abs(xk - BX) < 2.6:
            continue
        KQ.box('iron', xk - 0.07, face - sgn * 0.05 - 0.07, xk + 0.07, face - sgn * 0.05 + 0.07, 0.55, 1.6)
    for z in (1.05, 1.55):
        for xa, xb in ((-xmax + 1.0, BX - 2.6), (BX + 2.6, xmax - 1.0)):
            if xb > xa:
                tube(f'rail{face:.0f}{z:.0f}{xa:.0f}', ROLES['iron'], [tuple(PL.p(xa, face + sgn * 0.02, z)), tuple(PL.p(xb, face + sgn * 0.02, z))], 0.06 * S)
    for k in range(int(2 * xmax / 9.0)):                                   # mooring rings and steps down the wall's face
        xk = -xmax + 4.5 + 9.0 * k
        KQ.relief('iron', xk, face, 0.0, -sgn, -0.05, 0.12, [(0.45 * math.cos(2 * math.pi * i / 10), ZWm + 1.6 + 0.45 * math.sin(2 * math.pi * i / 10)) for i in range(10)])
# the stairs down to the water on the town side
for sx in (-1.0, 1.0):
    xs = sx * 46.0
    for k in range(8):
        zt = 0.25 - (0.25 - ZWm - 0.3) * (k + 1) / 8
        KQ.box('kerb', xs - 0.6 * (k + 1) * sx - 0.6, YQ - 1.4, xs - 0.6 * (k + 1) * sx + 0.6, YQ, zt - 0.3, zt)
# the Makartsteg: its deck arching over the river on two slim steel girders, the parapets of mesh, the handrails
YA, YB = YF - 1.0, YQ + 1.0
def arc_z(y):
    t = (y - YA) / (YB - YA)
    return 0.55 + 1.6 * math.sin(math.pi * t)
NA = 24
deck_top = [(YA + (YB - YA) * i / NA, arc_z(YA + (YB - YA) * i / NA)) for i in range(NA + 1)]
KQ.prism_x('kerb', BX - 2.3, BX + 2.3, deck_top + [(y, z - 0.35) for y, z in reversed(deck_top)])
for sx in (-1.0, 1.0):
    KQ.prism_x('steel', BX + sx * 2.3 - 0.25, BX + sx * 2.3 + 0.25, [(y, z + 0.1) for y, z in deck_top] + [(y, z - 1.2 + 0.5 * math.sin(math.pi * (y - YA) / (YB - YA))) for y, z in reversed(deck_top)])
    KQ.prism_x('iron', BX + sx * 2.35 - 0.04, BX + sx * 2.35 + 0.04, [(y, z + 0.1) for y, z in deck_top] + [(y, z + 1.15) for y, z in reversed(deck_top)])
    tube(f'makartRail{int(sx)}', ROLES['steel'], [tuple(PL.p(BX + sx * 2.35, y, z + 1.2)) for y, z in deck_top], 0.09 * S)
    for i in range(0, NA + 1, 2):
        y, z = deck_top[i]
        KQ.box('steel', BX + sx * 2.35 - 0.08, y - 0.08, BX + sx * 2.35 + 0.08, y + 0.08, z, z + 1.2)
KQ.build(ROLES, name='quay')

# ------------------------------------------------------------------ Hohensalzburg, built about its courtyard's level, then set up on the hill
FL = zrange(-30.0, 46.0, 30.0, 68.0)[1] + 0.3
FB = set(bpy.data.objects)
KC = Kit(PL)


def low(x0, y0, x1, y1):
    """How far below the courtyard the ground under a footprint falls (metres, negative)."""
    return zrange(x0, y0, x1, y1)[0] - FL


def footing(x0, y0, x1, y1, top=3.0):
    """A battered footing of rough stone: three courses stepping in, down to the rock."""
    lo = low(x0, y0, x1, y1) - 1.0
    for k, o in enumerate((1.2, 0.8, 0.4)):
        za = lo if k == 0 else lo + (top - lo) * k / 3
        KC.box('rubble' if k == 0 else 'footing', x0 - o, y0 - o, x1 + o, y1 + o, za, lo + (top - lo) * (k + 1) / 3)
    KC.band('trim', ring(x0, y0, x1, y1), top - 0.2, top + 0.3, 0.55)


def block(x0, y0, x1, y1, h, rise, name, roof='tile', faces=(), rows=(), wstep=3.4, ww=1.0, wh=1.6, q=False, dormers=0):
    """A range or palace block: its footing, the rendered walls, framed windows in rows on the faces asked
    ((nx, ny)), quoins if asked, the cornice, a hipped roof with its rolls and dormers."""
    footing(x0, y0, x1, y1)
    KC.box('render', x0, y0, x1, y1, 3.0, h)
    KC.cornice('trim', ring(x0, y0, x1, y1), h, out=0.7, h=0.9)
    if q:
        quoins(KC, x0, y0, x1, y1, 3.3, h - 1.0)
    for nx, ny in faces:
        L = (x1 - x0) if ny else (y1 - y0)
        n = max(1, int(L / wstep))
        for c in range(n):
            u = (c + 0.5) / n
            px = x0 + (x1 - x0) * u if ny else (x0 if nx < 0 else x1)
            py = y0 + (y1 - y0) * u if nx else (y0 if ny < 0 else y1)
            for z in rows:
                framed(KC, px, py, z, ww, wh, nx, ny, 'trim', out=0.2, fw=0.2)
    KC.hip(roof, x0, y0, x1, y1, h - 0.05, rise, over=0.7)
    hip_rolls(KC, x0, y0, x1, y1, h - 0.05, rise, over=0.7, name=name)
    s = rise / ((y1 - y0) / 2 + 0.7)
    for i in range(dormers):
        xd = x0 + (x1 - x0) * (i + 0.5) / dormers
        dormer(KC, xd, y0 + 0.4, h + s * 1.1, roof, 'render', frame='trim')


def round_tower(name, x, y, r, h, cap_rise, cap_over=0.7, segs=48, ports=0, wins=(), plinth=0):
    """A round tower or bastion: rough stone below, white render above, cordon and eaves, gun ports and windows,
    its tiled cap and finial. A bastion (`plinth` gun ports) stands on a battered plinth of dressed stone with a
    rounded cordon on top and its gun ports, the render above it."""
    lo = low(x - r, y - r, x + r, y + r) - 1.0
    rb = r + 0.5 + 0.12 * (3.0 - lo)                                   # battered
    if plinth:
        zc, rc = lo + 0.6 * (3.0 - lo), r + 0.9
        lathe(f'{name}Plinth', ROLES['stone'], [(rb * S, lo * S), (rc * S, zc * S)], PL.p(x, y, 0.0), segs=segs)
        lathe(f'{name}Cordon', ROLES['trim'], [(a * S, b * S) for a, b in ((rc - 0.2, zc - 0.45), (rc + 0.25, zc - 0.32), (rc + 0.42, zc),
                                                                          (rc + 0.25, zc + 0.32), (rc - 0.35, zc + 0.45))],
              PL.p(x, y, 0.0), segs=segs, smooth=True)
        lathe(f'{name}Base', ROLES['footing'], [((rc - 0.12) * S, zc * S), ((r + 0.5) * S, 3.0 * S)], PL.p(x, y, 0.0), segs=segs)
        zp = lo + 0.55 * (zc - lo)
        rp = rb + (rc - rb) * (zp + 0.35 - lo) / (zc - lo)
        for k in range(plinth):
            a = math.radians(212.0 + 116.0 * k / max(1, plinth - 1))
            ca, sa = math.cos(a), math.sin(a)
            KC.relief('trim', x + rp * ca, y + rp * sa, ca, sa, -0.6, 0.4, [(u, zp + v) for u, v in Kit.arch_band(1.5, 1.05, 0.95, 0.7, 'round')])
            KC.relief('dark', x + rp * ca, y + rp * sa, ca, sa, -0.6, 0.12, [(u, zp + v) for u, v in hq.window_outline(0.95, 0.7, 'round')])
    else:
        lathe(f'{name}Base', ROLES['footing'], [(rb * S, lo * S), ((r + 0.5) * S, 3.0 * S)], PL.p(x, y, 0.0), segs=segs)
    lathe(f'{name}Skirt', ROLES['rubble'], [((rb + 0.3) * S, lo * S), ((rb + 0.05) * S, min(3.0, lo + 2.5) * S)], PL.p(x, y, 0.0), segs=segs)
    lathe(f'{name}', ROLES['render'], [(r * S, 3.0 * S), (r * S, h * S)], PL.p(x, y, 0.0), segs=segs)
    for z0, z1, o in ((2.8, 3.4, 0.75), (h - 0.5, h, 0.35)):
        annulus(f'{name}Band{z0:.0f}', ROLES['trim'], (r + o) * S, (r - 0.3) * S, G + z0 * S, G + z1 * S, segs=segs, center=PL.xy(x, y))
    for k in range(ports):
        a = math.radians(200.0 + 140.0 * k / max(1, ports - 1))
        loophole(KC, x + r * math.cos(a), y + r * math.sin(a), 4.6, math.cos(a), math.sin(a))
    for a_deg, z in wins:
        a = math.radians(a_deg)
        framed(KC, x + r * math.cos(a), y + r * math.sin(a), z, 0.9, 1.4, math.cos(a), math.sin(a), 'trim', out=0.25)
    ro = r + cap_over
    lathe(f'{name}Cap', TILE, [(a * S, b * S) for a, b in ((r - 0.2, -0.25), (ro, -0.25), (ro, 0.05), (ro - 0.15, 0.25), (0.78 * ro, 0.3 * cap_rise),
                                                         (0.42 * ro, 0.72 * cap_rise), (0.18, cap_rise), (0.0, cap_rise + 0.05))], PL.p(x, y, h - 0.1), segs=segs)
    lathe(f'{name}Finial', ROLES['gold'], [(a * S, b * S) for a, b in ((0.25, 0.0), (0.34, 0.22), (0.25, 0.46), (0.07, 0.55), (0.06, 1.8), (0.0, 1.9))],
          PL.p(x, y, h - 0.15 + cap_rise), segs=12, smooth=True)


# the north range over the town: its long front of windows on the cliff's brink, buttresses down the rock
NX0, NX1, NY0, NY1 = -38.0, 32.0, 34.0, 44.0
block(NX0, NY0, NX1, NY1, 20.0, 6.5, 'north', faces=((0.0, -1.0), (1.0, 0.0)), rows=(5.5, 9.0, 12.5, 16.0), wstep=3.5, dormers=6)
for k, x in enumerate((-33.0, -21.0, -9.0, 3.0, 15.0, 27.0)):
    KC.side_prism('footing', x, NY0, 0.0, -1.0, 3.4, [(-0.5, 7.0), (0.9, 7.0), (5.5, -20.0), (-0.5, -20.0)])
    KC.side_prism('trim', x, NY0, 0.0, -1.0, 3.8, [(-0.5, 7.0), (1.1, 7.0), (1.1, 7.5), (-0.5, 7.9)])
# the Hoher Stock behind it, the palace, tallest of all
block(-8.0, 48.0, 14.0, 62.0, 31.0, 9.0, 'hoherStock', roof='tile2', faces=((0.0, -1.0), (1.0, 0.0)), rows=(13.0, 17.0, 21.0, 25.0), wstep=3.0,
      ww=1.2, wh=1.9, q=True, dormers=3)
for z in (9.0, 13.0, 17.0, 21.0, 25.0):
    KC.band('trim', ring(-8.0, 48.0, 14.0, 62.0), z - 0.45, z - 0.2, 0.18)
# the square keep, the back ranges
block(-28.0, 48.0, -19.0, 57.0, 27.0, 6.0, 'keep', faces=((0.0, -1.0), (1.0, 0.0)), rows=(14.0, 18.0, 22.0), wstep=3.0, q=True)
block(-38.0, 60.0, -16.0, 69.0, 14.0, 4.6, 'backW', faces=((0.0, -1.0), (1.0, 0.0)), rows=(6.0, 9.5), wstep=3.5)
block(18.0, 62.0, 36.0, 70.0, 13.0, 4.2, 'backE', faces=((0.0, -1.0), (1.0, 0.0)), rows=(6.0, 9.5), wstep=3.5)
# the square tower at the back
block(27.0, 62.0, 34.0, 69.0, 22.0, 6.5, 'sqTower', faces=((0.0, -1.0), (1.0, 0.0)), rows=(12.0, 16.0), wstep=3.5, q=True)
# the round bell tower, its belfry openings; the round bastions at the front corners
round_tower('bellTower', 24.0, 52.0, 4.2, 31.0, 8.0, cap_over=0.6, segs=40, wins=((250.0, 14.0), (300.0, 14.0), (250.0, 19.0), (300.0, 19.0)))
for k in range(6):
    a = 2 * math.pi * k / 6 + 0.3
    KC.relief('dark', 24.0 + 4.2 * math.cos(a), 52.0 + 4.2 * math.sin(a), math.cos(a), math.sin(a), -0.4, 0.02, [(u, 25.0 + v) for u, v in hq.window_outline(1.2, 3.2, 'round')])
    KC.relief('trim', 24.0 + 4.2 * math.cos(a), 52.0 + 4.2 * math.sin(a), math.cos(a), math.sin(a), -0.05, 0.25, [(u, 25.0 + v) for u, v in Kit.arch_band(1.7, 3.45, 1.2, 3.2, 'round')])
round_tower('bastionW', -46.0, 40.0, 7.0, 13.0, 4.5, segs=56, ports=6, wins=((230.0, 9.0), (270.0, 9.0), (310.0, 9.0)), plinth=4)
round_tower('bastionE', 42.0, 44.0, 6.0, 15.0, 4.5, segs=48, ports=5, wins=((250.0, 10.5), (300.0, 10.5), (340.0, 10.5)), plinth=3)
# the Reckturm: tall and square, its corbelled gallery, the turrets at its corners, a tall roof
RX0, RY0, RA, RH = -50.0, 58.0, 7.5, 32.0
footing(RX0, RY0, RX0 + RA, RY0 + RA)
KC.box('render', RX0, RY0, RX0 + RA, RY0 + RA, 3.0, RH)
quoins(KC, RX0, RY0, RX0 + RA, RY0 + RA, 3.3, RH - 1.0)
for nx, ny, px, py in ((0.0, -1.0, RX0 + RA / 2, RY0), (1.0, 0.0, RX0 + RA, RY0 + RA / 2)):
    for z in (12.0, 18.0, 24.0):
        framed(KC, px, py, z, 0.9, 1.4, nx, ny, 'trim', out=0.2)
for k, (z0, z1, o) in enumerate(((RH - 1.6, RH - 1.0, 0.35), (RH - 1.0, RH - 0.4, 0.7), (RH - 0.4, RH, 1.05))):
    KC.band('trim', ring(RX0, RY0, RX0 + RA, RY0 + RA), z0, z1, o)
g0 = ring(RX0 - 1.0, RY0 - 1.0, RX0 + RA + 1.0, RY0 + RA + 1.0)
KC.box('render', RX0 - 1.0, RY0 - 1.0, RX0 + RA + 1.0, RY0 + RA + 1.0, RH, RH + 3.0)
for nx, ny, px, py in ((0.0, -1.0, RX0 + RA / 2, RY0 - 1.0), (1.0, 0.0, RX0 + RA + 1.0, RY0 + RA / 2), (-1.0, 0.0, RX0 - 1.0, RY0 + RA / 2)):
    for u in (-2.0, 0.0, 2.0):
        KC.relief('dark', px - ny * u, py + nx * u, nx, ny, -0.4, 0.02, [(-0.5, RH + 0.9), (0.5, RH + 0.9), (0.5, RH + 2.3), (-0.5, RH + 2.3)])
KC.band('trim', g0, RH + 2.8, RH + 3.2, 0.3)
KC.hip('tile2', RX0 - 1.0, RY0 - 1.0, RX0 + RA + 1.0, RY0 + RA + 1.0, RH + 3.1, 10.0, over=0.5)
hip_rolls(KC, RX0 - 1.0, RY0 - 1.0, RX0 + RA + 1.0, RY0 + RA + 1.0, RH + 3.1, 10.0, over=0.5, name='reck')
lathe('reckFinial', ROLES['gold'], [(a * S, b * S) for a, b in ((0.3, 0.0), (0.4, 0.25), (0.3, 0.5), (0.07, 0.6), (0.06, 2.2), (0.0, 2.3))],
      PL.p(RX0 + RA / 2, RY0 + RA / 2, RH + 13.0), segs=12, smooth=True)
for cx, cy in ((RX0 - 1.0, RY0 - 1.0), (RX0 + RA + 1.0, RY0 - 1.0), (RX0 + RA + 1.0, RY0 + RA + 1.0), (RX0 - 1.0, RY0 + RA + 1.0)):
    lathe(f'reckTurret{cx:.0f}{cy:.0f}', ROLES['render'], [(0.4 * S, (RH - 2.6) * S), (1.3 * S, (RH - 0.6) * S), (1.3 * S, (RH + 3.4) * S)], PL.p(cx, cy, 0.0), segs=24)
    annulus(f'reckTurretBand{cx:.0f}{cy:.0f}', ROLES['trim'], 1.5 * S, 1.0 * S, G + (RH + 3.2) * S, G + (RH + 3.5) * S, segs=24, center=PL.xy(cx, cy))
    lathe(f'reckTurretCap{cx:.0f}{cy:.0f}', TILE, [(a * S, b * S) for a, b in ((1.6, 0.0), (1.2, 1.2), (0.5, 3.0), (0.0, 3.9))], PL.p(cx, cy, RH + 3.45), segs=24)
# the curtain walls round the back, under their roofed wall-walks, with loopholes
CUR = [(-38.0, 44.5), (-53.0, 47.0), (-57.0, 57.0), (-52.0, 67.0), (-24.0, 73.0), (14.0, 73.0), (40.0, 69.0), (49.0, 57.0), (47.0, 47.0), (32.0, 44.5)]
inner = offset_outline(CUR, -2.4)
lo_c = min(gz(x, y) for x, y in CUR) - FL - 1.0
KC.band('render', inner, lo_c, 11.0, 2.4)
KC.band('footing', CUR, lo_c, 2.6, 0.6)
for (ax, ay), (bx, by) in zip(CUR, CUR[1:] + CUR[:1]):
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    nx, ny = ty, -tx
    mx, my = (ax + bx) / 2, (ay + by) / 2
    if nx * mx + ny * (my - 56.0) < 0.0:
        nx, ny = -nx, -ny
    if my < 45.5:
        continue                                                          # behind the north range
    KC.side_prism('tile', mx, my, nx, ny, L + 1.2, [(0.6, 10.7), (-1.2, 12.7), (-3.0, 10.7)])
    for k in range(max(1, int(L / 6.0))):
        u = -L / 2 + L * (k + 0.5) / max(1, int(L / 6.0))
        loophole(KC, mx - ny * u, my + nx * u, 7.0, nx, ny, w=0.5, h=0.9)
# the courtyard's paving
KC.box('rubble', -36.0, 44.0, 40.0, 68.0, low(-36.0, 44.0, 40.0, 68.0) - 0.5, 0.15)
KC.people([(0.0, 46.0, 0.15), (18.0, 58.0, 0.15), (-14.0, 58.0, 0.15)], PL.people_scale(1.5), seed=77)
KC.build(ROLES, name='fortress')
lift(FB, FL)
keep_rect(-58.0, 30.0, 52.0, 75.0)

# ------------------------------------------------------------------ trees: the hill's slopes and ledge, the far bank's promenade; grass
def avoid(x, y, r):
    return not land.clear(x, y, r)


def hillside(x, y):
    X, Y = x / S, y / S
    if Y < 9.0:
        return -1.0
    return min(1.0, (gz(X, Y) - 0.4) / 1.2)


def ledge(x, y):
    X, Y = x / S, y / S
    return min((Y - 21.5) / 2.0, (28.5 - Y) / 2.0, (44.0 - abs(X)) / 4.0)


def far_bank(x, y):
    X, Y = x / S, y / S
    return min((YF - 8.0 - Y) / 2.0, (Y - (YF - 17.0)) / 2.0)


wood(land, hillside, kind='broadleaf', size=0.046, density=2.8, cap=420, seed=31, edge=0.25, gaps=0.05, avoid=avoid)
wood(land, ledge, kind='broadleaf', size=0.036, density=2.6, cap=90, seed=37, edge=0.2, gaps=0.3, colours=('#55803a', '#4a7333', '#62893f'), avoid=avoid)
for k, (x, y, r) in enumerate(((-62.0, 30.0, 6.0), (56.0, 34.0, 6.0), (-30.0, 76.0, 5.0), (40.0, 76.0, 5.0))):
    wood(land, (x * S, y * S, r * S), kind='conifer', size=0.04, density=2.4, cap=10, seed=60 + k, edge=0.1, gaps=0.0, avoid=avoid)
wood(None, lambda x, y: min(far_bank(x, y), (38.0 - abs(x / S)) / 2.0), kind='broadleaf', size=0.042, density=1.4, cap=30, seed=41, edge=0.05, gaps=0.0,
     colours=('#4f8a3a', '#5a9442', '#46803a'))


def avoid_town(x, y, r):
    """Keeps a square's tree off the buildings and inside the rim."""
    if math.hypot(x, y) + r > (PLINTH_R - 0.07) or Town.kind(x / S, y / S) != 0:
        return True
    cx, cy = int(math.floor(x / 0.1)), int(math.floor(y / 0.1))
    return any(math.hypot(x - ox, y - oy) < 0.8 * (r + orr) for i in (-1, 0, 1) for j in (-1, 0, 1)
               for ox, oy, orr in land.taken.get((cx + i, cy + j), ()))


for k, (x, y, r) in enumerate(((-87.0, 7.0, 8.0), (60.0, 13.0, 8.0), (84.0, 2.0, 7.0))):    # trees in the squares at the town's ends
    for tx, ty, tr in wood(None, (x * S, y * S, r * S), kind='broadleaf', size=0.04, density=2.0, cap=9, seed=70 + k, edge=0.1, gaps=0.0,
                           colours=('#4f8a3a', '#5a9442', '#46803a'), avoid=avoid_town):
        annulus(f'sbTreePit{k}_{int(tx * 1000)}_{int(ty * 1000)}', ROLES['kerb'], 1.1 * S, 0.8 * S, G - 0.05 * S, G + 0.28 * S, segs=20, center=(tx, ty))
grass_drifts(land, lambda x, y: (YF - 18.0 - y / S) / 2.0, size=0.026, density=1.0, cap=200, seed=47, avoid=avoid)

# ------------------------------------------------------------------ people on the quays, the squares and the bridge
KP = Kit(PL)
SPOTS = [(-60.0, YQ + 2.5), (-40.0, YQ + 4.0), (-12.0, YQ + 3.0), (8.0, YQ + 2.0), (40.0, YQ + 3.5), (58.0, YQ + 2.0),
         (-20.0, YF - 3.0), (0.0, YF - 4.0), (30.0, YF - 3.5), (RX + 8.0, RY + 1.0), (RX - 9.0, RY + 3.0), (RX + 3.0, RY - 7.0),
         (BX - 1.0, YR - 4.0, arc_z(YR - 4.0)), (BX + 1.0, YR + 5.0, arc_z(YR + 5.0)), (25.0, -24.0), (-52.0, -6.0), (8.0, 14.0)]
KP.people([(p[0], p[1], p[2] if len(p) > 2 else gz(p[0], p[1])) for p in SPOTS], PL.people_scale(1.5), seed=1077)
KP.build(ROLES)

R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the river front and the east side to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('salzburg')
