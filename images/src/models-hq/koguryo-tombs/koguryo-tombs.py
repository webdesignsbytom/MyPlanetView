# The Koguryo Tombs, North Korea, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and kept
# low, as a museum model of the Tomb of King Tongmyong near Pyongyang, founder of Koguryo. The great square tomb on
# its stepped base of dressed granite, two courses high with the stair up its front, the grassed mound over it rising
# in a rounded square; the paved forecourt with its offering table; the stone avenue up to it between pairs of
# guardian beasts, generals and officials in granite, through the gate hall with its grey tiled hip-and-gable roof
# and painted beams, the avenue fading away into the lawn before the rim; the stele pavilion to the right; to the left
# Jongrung Temple's main hall on its platform, its gate, and the octagonal seven-storey stone pagoda between them;
# clumps of pines round about and the pine wood behind the tomb.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P koguryo-tombs.py -- koguryo-tombs-1024.png 1024 koguryo-tombs.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
TCX, TCY = 0.0, 8.0                                 # the tomb's middle
T1, T2 = 12.0, 11.2                                 # its base's two courses: half their sides
Z1, Z2 = 1.3, 2.4                                   # their tops
FY = TCY - T1                                       # the tomb's front
GY = -30.0                                          # the gate hall's middle (y)
WAYS = [((0.0, -46.0), (0.0, GY - 2.0), 3.2, True, 0),                              # the avenue's paving, fading towards the rim
        ((-3.2, -38.0), (-30.0, -38.0), 1.4, False, 1), ((-30.0, -38.0), (-30.0, -28.0), 1.4, False, 1)]
# the avenue between the gate and the forecourt, the forecourt (0), the temple's court (1), the stele pavilion's pad (0)
RECTS = [(-4.2, GY + 2.0, 4.2, FY - 4.0, 0), (-13.0, FY - 6.0, 13.0, FY, 0), (-38.0, -26.0, -22.0, -7.0, 1), (20.5, -17.5, 27.5, -10.5, 0)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def seg(x, y, a, b):
    """How far along the segment a to b (metres) the point nearest (x, y) lies, and how far (x, y) is from it."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (L * L)))
    return t * L, math.hypot(x - ax - t * dx, y - ay - t * dy)


class Ways:
    """The stone avenue (fading into the lawn towards the rim), the forecourt and the pavilion's pad in granite paving,
    the paths and the temple's court in gravel: colours laid on the lawn."""
    order = 0

    def __init__(self, land_):
        self.mats = [land_.mat(material('kgPaving', '#b9b3a6', 0.85, vary='#ada79a', vary_scale=150.0, bump=0.3, bump_scale=900.0)),
                     land_.mat(material('kgGravel', '#cdc3aa', 0.95, vary='#c1b79e', vary_scale=80.0, bump=0.3, bump_scale=500.0))]

    @staticmethod
    def kind(x, y, r=0.0):
        """Which surface lies within r metres of (x, y) metres: an index into mats, or None for the lawn."""
        for a, b, half, fade, k in WAYS:
            along, d = seg(x, y, a, b)
            if d < half * (smooth(along / 12.0) if fade else 1.0) + r:
                return k
        for x0, y0, x1, y1, k in RECTS:
            if x0 - r < x < x1 + r and y0 - r < y < y1 + r:
                return k
        return None

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        k = self.kind(x / S, y / S)
        if k is None:
            return None
        return self.mats[k]

    def clear(self, x, y, r):
        return self.kind(x / S, y / S, r / S) is None

    def dress(self):
        """Nothing to lay: each surface is its colour."""


land = Land(grass=('#76a046', '#80a84d'))
land.add(Ways(land))
land.build()
K = Kit(PL)


def keep(x, y, r):
    land.occupy(x * S, y * S, r * S)


def keep_rect(x0, y0, x1, y1):
    """Keeps trees and grass off a rectangle, metres."""
    nx, ny = max(1, int((x1 - x0) / 3.0)), max(1, int((y1 - y0) / 3.0))
    for i in range(nx + 1):
        for j in range(ny + 1):
            keep(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 2.2)


# ------------------------------------------------------------------ materials
GRANITE = cavity(material('kgGranite', '#c4bfb3', 0.8, vary='#b8b3a7', vary_scale=40, bump=0.2, bump_scale=300), 0.02, 0.5)
TURF = material('kgTurf', '#5f8d3e', 0.9, vary='#56833a', vary_scale=8, bump=0.4, bump_scale=300)
PLASTER = material('kgPlaster', '#ece7da', 0.85)
LATTICE = material('kgLattice', '#a8835a', 0.7, vary='#9b774f', vary_scale=60)
BROWN = cavity(material('kgBrown', '#7d4b35', 0.6, vary='#70432f', vary_scale=40), 0.02, 0.5)
GREEN = cavity(material('kgGreen', '#3f7f68', 0.6, vary='#367260', vary_scale=20), 0.02, 0.5)
BLUE = material('kgBlue', '#2f5b8c', 0.6)
OCHRE = material('kgOchre', '#d6a648', 0.6)
TILE = cavity(material('kgTile', '#5d5f60', 0.6, vary='#4f5152', vary_scale=10, bump=0.15, bump_scale=200), 0.03, 0.5)
SHADE = material('kgShade', '#2a2622', 0.8)
PINES = ('#3f6b3a', '#4a7a42', '#365f33')
ROLES = {'granite': GRANITE, 'plaster': PLASTER, 'lattice': LATTICE, 'brown': BROWN, 'green': GREEN, 'blue': BLUE, 'ochre': OCHRE,
         'shade': SHADE}

# ------------------------------------------------------------------ the tomb: its stepped granite base, the stair, the grassed mound
K.box('granite', TCX - T1, TCY - T1, TCX + T1, TCY + T1, -0.2, Z1)
K.box('granite', TCX - T2, TCY - T2, TCX + T2, TCY + T2, Z1, Z2)
for k in range(6):                                  # the stair up the front
    K.box('granite', TCX - 3.0, FY - 2.4 + 0.4 * k, TCX + 3.0, FY, -0.2, Z2 * (k + 1) / 6)
for s in (-1.0, 1.0):
    K.box('granite', TCX + s * 3.0 - 0.35, FY - 2.6, TCX + s * 3.0 + 0.35, FY, -0.2, Z2 + 0.3)


def mound(cx, cy, z0, profile, segs=72, p=5.0):
    """A rounded square mound: rings of a superellipse (exponent p) of the half-sides and heights given, capped."""
    bm = bmesh.new()
    rings = []
    for half, h in profile:
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            c, s_ = math.cos(a), math.sin(a)
            ring.append(bm.verts.new(PL.p(cx + half * math.copysign(abs(c) ** (2.0 / p), c), cy + half * math.copysign(abs(s_) ** (2.0 / p), s_), z0 + h)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((ra[k], ra[(k + 1) % segs], rb[(k + 1) % segs], rb[k]))
    bm.faces.new(rings[-1])
    finish('tombMound', bm, TURF, smooth_all=True)


mound(TCX, TCY, Z2 - 0.05, [(10.9, 0.0), (10.7, 0.6), (10.1, 1.9), (8.9, 3.5), (7.1, 5.1), (4.9, 6.4), (2.6, 7.2), (0.8, 7.55)])
K.box('granite', TCX - 1.5, FY - 5.0, TCX + 1.5, FY - 3.6, -0.2, 0.9)          # the offering table on the forecourt
K.box('granite', TCX - 1.7, FY - 5.2, TCX + 1.7, FY - 3.4, 0.9, 1.1)
keep_rect(TCX - T1 - 1.0, TCY - T1 - 3.0, TCX + T1 + 1.0, TCY + T1 + 1.0)

# ------------------------------------------------------------------ the guardian figures along the avenue
for y, kind in ((-24.5, 'beast'), (-19.0, 'beast'), (-13.5, 'man'), (-8.0, 'man')):
    for s in (-1.0, 1.0):
        x = s * 6.2
        K.box('granite', x - 0.8, y - 1.0, x + 0.8, y + 1.0, -0.2, 0.5)
        if kind == 'beast':                         # a tiger or a horse, crouching towards the avenue
            K.box('granite', x - 0.45, y - 0.9, x + 0.45, y + 0.9, 0.5, 1.5)
            K.blob('granite', x - s * 0.15, y - 0.95, 1.65, 0.48, 1.0)
        else:                                       # a general or an official, standing in his robe
            lathe(f'figure{x:+.0f}{y:+.0f}', GRANITE, [(0.55 * S, 0.0), (0.5 * S, 1.6 * S), (0.42 * S, 2.3 * S), (0.2 * S, 2.45 * S)], PL.p(x, y, 0.5),
                  segs=12, smooth=True)
            K.blob('granite', x, y, 3.2, 0.36, 1.1)
        keep(x, y, 1.6)


# ------------------------------------------------------------------ Korean halls: built facing -y about the origin, turned and set in place
def hall(cx, cy, w, d, ch, turn, roof_h, bays_w, bays_d, tag, walls=True, gate=False, plat=0.9):
    """A hall on its granite platform with the steps up its front: brown round columns, white plastered walls and a
    front of lattice doors between them (a gate hall's middle bay left open through it), the green and blue painted
    beams and bracket band under the eaves, and the grey tiled hip-and-gable roof, its corners turned up."""
    before = set(bpy.data.objects)
    KH = Kit(PL)
    KH.box('granite', -w / 2 - 1.3, -d / 2 - 1.3, w / 2 + 1.3, d / 2 + 1.3, -0.2, plat)
    KH.box('granite', -2.2, -d / 2 - 2.5, 2.2, -d / 2 - 1.3, -0.2, plat * 0.5)
    cols = bmesh.new()
    spots = [(-w / 2 + w * i / bays_w, sy * d / 2) for i in range(bays_w + 1) for sy in (-1.0, 1.0)]
    spots += [(sx * w / 2, -d / 2 + d * j / bays_d) for j in range(1, bays_d) for sx in (-1.0, 1.0)]
    for x, y in spots:
        bmesh.ops.create_cone(cols, cap_ends=True, cap_tris=False, segments=10, radius1=0.3 * S, radius2=0.26 * S, depth=ch * S,
                              matrix=Matrix.Translation(PL.p(x, y, plat + ch / 2)))
    finish(f'{tag}Columns', cols, BROWN)
    top = plat + ch
    if walls:
        KH.box('plaster', -w / 2, d / 2 - 0.18, w / 2, d / 2 + 0.18, plat, top - 0.7)
        for sx in (-1.0, 1.0):
            KH.box('plaster', sx * w / 2 - 0.18, -d / 2, sx * w / 2 + 0.18, d / 2, plat, top - 0.7)
        KH.box('lattice', -w / 2, -d / 2 - 0.15, w / 2, -d / 2 + 0.15, plat, top - 0.7)
        for i in range(bays_w):
            x = -w / 2 + w * (i + 0.5) / bays_w
            through = gate and i == bays_w // 2
            KH.opening('shade' if through else 'brown', x, -d / 2 - 0.15, plat + 0.1, w / bays_w - 0.9, ch - 1.0, 0.0, -1.0, 'rect', 0.5 if through else 0.12)
        if gate:
            KH.opening('shade', 0.0, d / 2 + 0.18, plat + 0.1, w / bays_w - 0.9, ch - 1.0, 0.0, 1.0, 'rect', 0.5)
    ring = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    KH.band('green', offset_outline(ring, -0.2), top - 0.7, top - 0.25, 0.42)
    KH.band('ochre', offset_outline(ring, -0.2), top - 0.25, top - 0.15, 0.48)
    KH.band('blue', offset_outline(ring, -0.2), top - 0.15, top + 0.2, 0.62)
    KH.band('green', offset_outline(ring, -0.2), top + 0.2, top + 0.5, 0.85)
    KH.east_roof(f'{tag}Roof', TILE, 0.0, 0.0, top + 0.5, w + 4.2, d + 4.0, max(1.0, w - d + 1.0), roof_h, 0.9, ridge_h=0.8, roll_r=0.12,
                 roll_step=0.75, gable=0.5, gable_mat=BROWN)
    KH.build(ROLES, name=tag)
    M = Matrix.Translation(Vector((cx * S, cy * S, 0.0))) @ Matrix.Rotation(turn, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = M @ ob.matrix_world
    ca, sa = abs(math.cos(turn)), abs(math.sin(turn))
    hx, hy = (w / 2 + 2.2) * ca + (d / 2 + 2.6) * sa, (w / 2 + 2.2) * sa + (d / 2 + 2.6) * ca
    keep_rect(cx - hx, cy - hy, cx + hx, cy + hy)


hall(0.0, GY, 10.0, 4.0, 3.6, 0.0, 2.8, 3, 1, 'gateHall', gate=True)
hall(24.0, -14.0, 4.2, 4.2, 3.2, 0.0, 2.4, 1, 1, 'stelePavilion', walls=False, plat=0.6)
K.box('granite', 23.0, -14.9, 25.0, -13.1, 0.6, 1.3)                            # the stele on its turtle
K.blob('granite', 24.0, -14.0, 1.2, 1.0, 0.6)
K.box('granite', 23.2, -14.25, 24.8, -13.75, 1.3, 3.6)
hall(-30.0, -2.0, 12.0, 7.5, 4.4, 0.0, 3.8, 5, 3, 'mainHall', plat=1.1)
hall(-30.0, -27.5, 7.0, 3.4, 3.2, 0.0, 2.4, 3, 1, 'templeGate', gate=True)

# ------------------------------------------------------------------ the octagonal seven-storey stone pagoda in the temple's court
PX, PY = -30.0, -15.5
TURN8 = Matrix.Rotation(math.radians(22.5), 4, 'Z')


def octagon(name, profile, z):
    lathe(name, GRANITE, [(r * S, h * S) for r, h in profile], (0.0, 0.0, 0.0), segs=8, matrix=Matrix.Translation(PL.p(PX, PY, z)) @ TURN8)


octagon('pagodaBase', [(3.0, 0.0), (3.0, 0.6), (2.5, 0.6), (2.5, 1.2)], -0.2)
z = 1.0
for i in range(7):
    rb = 1.5 * (1.0 - 0.085 * i)
    hb = 0.95 * (1.0 - 0.06 * i)
    octagon(f'pagodaBody{i}', [(rb, 0.0), (rb, hb)], z)
    octagon(f'pagodaRoof{i}', [(rb * 0.95, 0.0), (rb + 0.75, 0.12), (rb + 0.75, 0.3), (rb * 0.85, 0.55)], z + hb)
    z += hb + 0.5
lathe('pagodaFinial', GRANITE, [(r * S, h * S) for r, h in ((0.3, 0.0), (0.3, 0.3), (0.45, 0.45), (0.2, 0.7), (0.2, 1.4), (0.35, 1.55), (0.1, 1.9),
                                                            (0.1, 2.3), (0.0, 2.4))], PL.p(PX, PY, z), segs=12, smooth=True)
keep(PX, PY, 3.4)


# ------------------------------------------------------------------ pines in clumps round about, the pine wood behind the tomb, grass
def avoid(x, y, r):
    return not land.clear(x, y, r)


def behind(x, y):
    return (y / S - (TCY + T1 + 5.0)) / 5.0


wood(land, behind, kind='broadleaf', size=0.08, cap=40, seed=61, edge=0.1, gaps=0.05, colours=PINES, avoid=avoid)
for k, (x, y, r) in enumerate(((-40.0, 12.0, 6.0), (36.0, 8.0, 7.0), (38.0, -20.0, 5.0), (-16.0, -44.0, 3.5), (17.0, -40.0, 4.0),
                               (-42.0, -16.0, 4.0))):
    wood(land, (x * S, y * S, r * S), kind='broadleaf', size=0.075, cap=7, seed=62 + k, edge=0.05, gaps=0.0, colours=PINES, avoid=avoid)
grass_drifts(land, None, size=0.026, density=0.8, cap=220, seed=70, colours=('#6a9440', '#78a048', '#5d8a3a'), avoid=avoid)

# ------------------------------------------------------------------ people: on the avenue, the forecourt and in the temple's court
SPOTS = [(-1.2, -40.0), (1.0, -36.0), (-0.8, -22.0), (1.4, -16.0), (-1.6, -10.5), (2.4, FY - 7.0), (-2.5, FY - 6.5), (-28.0, -20.0),
         (-33.5, -12.0), (-24.5, -9.5), (21.5, -17.8), (-14.0, -38.4)]
K.people([(x, y, 0.0) for x, y in SPOTS], PL.people_scale(1.5), seed=427)
K.build(ROLES)

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the avenue and the tomb's front to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('koguryo-tombs')
