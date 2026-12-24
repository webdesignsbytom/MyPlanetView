# Tak'alik Ab'aj in Guatemala in the high-quality look (hq.py, parts.py, scenery.py): the Maya and Olmec
# ceremonial centre on the Pacific slope, its plaza on a great terrace faced with river cobbles, a stair up its
# front; behind it the large stepped Structure 5, its two lower tiers faced in cobbles and its upper tiers
# grassed over, a stair up its front; on the right the long low Structure 7. In front of them the carved
# stelae with their round altars, two Olmec-style heads in their helmets, the toad and frog altar boulders,
# and one stela under its thatched shelter; visitors on the lawn and the path. Groups of lowland forest at
# the sides and behind, the coffee rows on the rising slope at the back. The ground is one piece with the base.
# Run: blender -b --factory-startup -P takalik-abaj.py -- takalik-abaj-1024.png 1024 takalik-abaj.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.048
PK = Plan(S)
TH = math.radians(-22.0)                      # the plaza's front turned to the camera
CT, ST = math.cos(TH), math.sin(TH)
L0 = 2.2                                      # the plaza terrace's level over the plain
TER = (-22.0, 22.0, -14.0, 16.0)
C5 = (-5.5, 7.0)


def around(c, hu, hv):
    return (c[0] - hu, c[0] + hu, c[1] - hv, c[1] + hv)


T5 = [around(C5, 11.5, 8.4), around(C5, 9.6, 7.0), around(C5, 6.8, 4.3), around(C5, 4.4, 2.2)]   # Structure 5's tiers
LV5 = [L0 + 2.5, L0 + 5.0, L0 + 7.5, L0 + 10.0]
T7 = [(10.5, 17.5, -9.0, 13.0), (12.0, 16.0, -7.5, 11.5)]                                     # Structure 7's
LV7 = [L0 + 1.6, L0 + 2.8]
STAIR_T = (-7.5, -3.5, -16.8, -14.0)          # the terrace's stair
STAIR_5 = (-7.5, -3.5, -5.5, 0.0)             # Structure 5's lower flight; the upper flights climb its grassed tiers
MS = 1.6                                       # the monuments drawn larger than life, so they read at map size
STELAE = [(-5.5, -8.4, 1.69, 0.69, 5.76), (-11.5, -5.5, 1.56, 0.63, 5.12), (3.0, -6.0, 1.56, 0.63, 4.8),
          (8.25, -4.0, 1.43, 0.63, 4.8), (8.25, 1.5, 1.43, 0.63, 4.48), (8.25, 7.0, 1.43, 0.63, 5.12)]
ALTARS = [(-5.5, -10.7), (-11.5, -7.8), (8.25, -6.0), (8.25, -0.5), (8.25, 5.0)]
AR = 1.23                                      # an altar's radius
HEADS = [(-17.5, -6.0, 1.15 * MS), (-19.6, -0.5, 1.0 * MS)]
TOADS = [(7.6, -9.6, 1.0 * MS, False), (-15.5, -9.6, 1.1 * MS, True)]
SHELTER = 2                                    # the stela under the thatched shelter
PATHS = [[(-17.5, -12.8), (10.0, -12.8)]]
APPROACH = ((-5.5, -16.8), (-7.0, -26.5))
FOREST = [(-26.5, 2.0, 4.5), (-21.0, 19.0, 5.5), (19.0, 18.5, 5.5), (25.5, 0.0, 4.5)]   # tall lowland forest
FRONT_WOOD = [(18.0, -18.0, 4.0)]              # a low group at the front corner
CEIBAS = [(19.5, -11.0, 12.0, 5.2), (-19.6, 12.5, 13.0, 4.5)]   # the great shade trees at the plaza's corners: u, v, height, crown
COFFEE = (-18.5, 14.5, 18.5, 27.5)


def to_tile(u, v):
    return ((u * CT - v * ST) * S, (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = x / S, y / S
    return (u * CT + v * ST, -u * ST + v * CT)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


def sd_rect(u, v, r):
    """Signed distance to a rectangle's edge, positive inside."""
    dx, dy = max(r[0] - u, u - r[1]), max(r[2] - v, v - r[3])
    if dx <= 0.0 and dy <= 0.0:
        return -max(dx, dy)
    return -math.hypot(max(dx, 0.0), max(dy, 0.0))


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy), t


def path_d(u, v):
    return min(seg_d(u, v, a, b)[0] for p in PATHS for a, b in zip(p, p[1:]))


def hill(x, y):
    """The Pacific slope: the plain in front rising to the terrace's level and on behind, coming down inside the rim."""
    u, v = to_local(x, y)
    z = L0 * sst(-14.0, 16.0, v) + 6.0 * sst(16.0, 36.0, v) + 0.35 * mnoise.noise(Vector((x * 2.6, y * 2.6, 1.3)))
    return S * z * (1.0 - sst(1.1, 1.42, math.hypot(x, y))) + 0.005 * mnoise.noise(Vector((x * 1.6, y * 1.6, 3.7)))


class Site:
    """The terrace levelled, Structure 5's and 7's tiers (each step hidden inside its cobble wall, the upper
    tiers of 5 grassed slopes), the gravel paths."""
    order = 0

    def __init__(self, land):
        self.gravel = land.mat(material('tkGravel', '#bfa47c', 0.95, vary='#b0966f', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.06 * S)))

    def shape(self, x, y, z):
        u, v = to_local(x, y)
        zm = z / S
        zm += (L0 - zm) * sst(-0.45, 0.45, sd_rect(u, v, TER))
        for r, lv in zip(T5[:2], LV5[:2]):
            zm += (lv - zm) * sst(-0.45, 0.45, sd_rect(u, v, r))
        for r, lv in zip(T5[2:], LV5[2:]):
            zm += (lv - zm) * sst(-2.0, 0.0, sd_rect(u, v, r))
        for r, lv in zip(T7, LV7):
            zm += (lv - zm) * sst(-0.45, 0.45, sd_rect(u, v, r))
        return zm * S

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if path_d(u, v) < 0.7:
            return self.gravel
        d, t = seg_d(u, v, *APPROACH)
        if d < 1.3 * (1.0 - t):
            return self.gravel
        return 0                                                         # grass even where steep: never a brown cut face

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 0.3
        if in_rect(u, v, COFFEE, m) or seg_d(u, v, *APPROACH)[0] < 1.6 + m or path_d(u, v) < 0.9 + m:
            return False
        if any(abs(sd_rect(u, v, rect)) < 0.9 + m for rect in [TER] + T5[:2] + T7):
            return False                                             # the walls
        if any(in_rect(u, v, st, m + 0.3) for st in STAIRS):
            return False
        return all(math.hypot(u - ku, v - kv) > kr + m for ku, kv, kr in KEEP)

    def dress(self):
        pass


STAIRS = [STAIR_T, STAIR_5, (-7.0, -4.0, T5[2][2] - 2.0, T5[2][2]), (-7.0, -4.0, T5[3][2] - 2.0, T5[3][2])]
KEEP = ([(x, y, w / 2 + 0.9) for x, y, w, d, h in STELAE] + [(x, y, AR + 0.4) for x, y in ALTARS] + [(x, y, 1.1 * s) for x, y, s in HEADS]
        + [(x, y, 1.7 * s) for x, y, s, f in TOADS] + [(STELAE[SHELTER][0], STELAE[SHELTER][1], 3.2)] + [(x, y, 1.6) for x, y, h, c in CEIBAS])
land = Land(base=hill, grass=('#6a8c46', '#7a9752'), earth='#7a5f42')
site = land.add(Site(land))
land.build(rings=340, segs=1080)


def zg(u, v):
    """The finished ground's height in metres."""
    return land.z(*to_tile(u, v)) / S


# ------------------------------------------------------------------ materials
COB1 = scenery_rock('tkCobble1', '#8f897e', '#77716a', scale=0.05, bump=0.5)
COB2 = scenery_rock('tkCobble2', '#9d9585', '#857e70', scale=0.05, bump=0.5)
STEP = scenery_rock('tkStep', '#938c80', '#7d776c', scale=0.06, bump=0.4)
CLAY = cavity(material('tkClay', '#6f5c46', 0.95, vary='#665440', vary_scale=1.0 / (0.5 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)), 0.03, 0.6)


def stone(name, hexa, hexb, bump=0.45):
    return cavity(material(name, hexa, 0.9, vary=hexb, vary_scale=1.0 / (0.4 * S), bump=bump, bump_scale=1.0 / (0.05 * S)), 0.03, 0.5)


STELA = stone('tkStela', '#77736b', '#6d6961')
CARVE = stone('tkCarve', '#86827a', '#7c7870')
BASALT = stone('tkBasalt', '#6b6860', '#626058', bump=0.55)
FOOT = stone('tkFoot', '#9a9488', '#8f897d')
THATCH = banded(thatch('tkThatch', '#c4a86c', '#8f7547', scale=1.0 / (0.06 * S), streak=10.0), 'Z', 0.314 / (0.32 * S), strength=0.8, profile='SAW')
KNOT = thatch('tkKnot', '#a88d58', '#7d6640', scale=1.0 / (0.05 * S), streak=6.0)
WOOD = material('tkWood', '#5e4a37', 0.85, vary='#55422f', vary_scale=1.0 / (0.3 * S))
COFFEE1 = material('tkCoffee1', '#2f5a2a', 0.7, vary='#295024', vary_scale=1.0 / (0.3 * S), bump=0.6, bump_scale=1.0 / (0.06 * S))
COFFEE2 = material('tkCoffee2', '#376632', 0.7, vary='#30592b', vary_scale=1.0 / (0.3 * S), bump=0.6, bump_scale=1.0 / (0.06 * S))
TRUNK = material('tkTrunk', '#a39c8d', 0.85, vary='#968f80', vary_scale=1.0 / (0.3 * S), bump=0.5, bump_scale=1.0 / (0.05 * S))
CEIBA1 = material('tkCeiba1', '#4a7a3a', 0.85, vary='#426f34', vary_scale=1.0 / (0.4 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))
CEIBA2 = material('tkCeiba2', '#3f6c32', 0.85, vary='#38622d', vary_scale=1.0 / (0.4 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))
SHRUB = material('tkShrub', '#557a38', 0.85, vary='#4c6f32', vary_scale=1.0 / (0.3 * S), bump=0.6, bump_scale=1.0 / (0.06 * S))
MATS = {'ceiba1': CEIBA1, 'ceiba2': CEIBA2, 'shrub': SHRUB, 'turf': land.mats[0], 'cob1': COB1, 'cob2': COB2, 'step': STEP, 'clay': CLAY, 'stela': STELA, 'carve': CARVE, 'basalt': BASALT, 'foot': FOOT,
        'thatch': THATCH, 'wood': WOOD, 'coffee1': COFFEE1, 'coffee2': COFFEE2}


def lathe_m(name, mat, prof, cx, cy, z0, segs=16, rot=0.0, smooth=False, sx=1.0, sy=1.0):
    base = PK.p(cx, cy, z0)
    m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-base)
    lathe(name, mat, [(r * S, z * S) for r, z in prof], base, segs=segs, matrix=m, smooth=smooth, sx=sx, sy=sy)


def place(build):
    """Builds a piece in the site's own frame and turns it into the scene's."""
    before = set(bpy.data.objects)
    build()
    mw = Matrix.Rotation(TH, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ the cobble-faced terrace walls
def cobble_walls(K, rect, level, faced, seed):
    """A rectangle's retaining walls: a clay core 1.2 m thick on its edge (the ground's step hidden inside it),
    grassed over at the upper level; on the faces the camera sees, rows of rounded river cobbles set in it, each
    column down to the ground in front, staggered and a little irregular."""
    rng = random.Random(seed)
    u0, u1, v0, v1 = rect
    sides = [((u0 - 0.6, v0), (u1 + 0.6, v0), (0.0, -1.0), 'front'), ((u0, v0 + 0.6), (u0, v1 - 0.6), (-1.0, 0.0), 'left'),
             ((u1, v0 + 0.6), (u1, v1 - 0.6), (1.0, 0.0), 'right'), ((u0 - 0.6, v1), (u1 + 0.6, v1), (0.0, 1.0), 'back')]
    for a, b, (nx, ny), name in sides:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        ang = math.atan2(dy, dx)
        s = 0.0
        while s < L - 0.01:
            w = min(2.0, L - s)
            px, py = a[0] + dx * (s + w / 2), a[1] + dy * (s + w / 2)
            low = min(zg(a[0] + dx * t + nx * 0.9, a[1] + dy * t + ny * 0.9) for t in (s, s + w / 2, s + w))
            if level - low > 0.2:
                K.turned_box('clay', px, py, w, 1.2, low - 0.5, level - 0.1, ang)
                K.turned_box('turf', px, py, w, 1.2, level - 0.1, level + 0.04, ang)      # the grass grown over its top
            s += w
        if name not in faced:
            continue
        row = 0
        while True:
            zr = row * 0.36 - 0.1
            s = 0.23 + (0.23 if row % 2 else 0.0)
            any_row = False
            while s < L - 0.2:
                px, py = a[0] + dx * s, a[1] + dy * s
                low = zg(px + nx * 0.9, py + ny * 0.9)
                z = low + zr + rng.uniform(-0.05, 0.05)
                if z < level - 0.05:
                    any_row = True
                    if z > low - 0.25:
                        r = rng.uniform(0.26, 0.32)
                        off = 0.6 - 0.05 + rng.uniform(-0.03, 0.03)
                        K.blob(rng.choice(('cob1', 'cob1', 'cob2')), px + nx * off + dx * rng.uniform(-0.06, 0.06),
                               py + ny * off + dy * rng.uniform(-0.06, 0.06), z, r, rng.uniform(0.68, 0.85))
                s += 0.46 + rng.uniform(-0.04, 0.04)
            if not any_row:
                break
            row += 1


def stair(K, rect, z0, z1, n, ground=True):
    """A stair of cut steps, each tread its own block (no face lies on another), from z0 up to z1 along +v."""
    u0, u1, v0, v1 = rect
    run, rise = (v1 - v0) / n, (z1 - z0) / n
    for k in range(n):
        vb = v0 + k * run
        zb = min(zg(u0, vb), zg(u1, vb), zg(u0, vb + run), zg(u1, vb + run)) - 0.4 if ground else z0 - 0.4
        K.box('step', u0, vb, u1, vb + run, zb, z0 + (k + 1) * rise)


def platforms():
    K = Kit(PK)
    cobble_walls(K, TER, L0, ('front', 'left'), 1)
    for k, (r, lv) in enumerate(zip(T5[:2], LV5[:2])):
        cobble_walls(K, r, lv, ('front', 'left'), 10 + k)
    for k, (r, lv) in enumerate(zip(T7, LV7)):
        cobble_walls(K, r, lv, ('front', 'left'), 20 + k)
    stair(K, STAIR_T, 0.0, L0, 7)
    stair(K, STAIR_5, L0, LV5[1], 15)
    v3 = T5[2][2]                                                    # the flights up the grassed tiers
    stair(K, (-7.0, -4.0, v3 - 2.0, v3), LV5[1], LV5[2], 7)
    v4 = T5[3][2]
    stair(K, (-7.0, -4.0, v4 - 2.0, v4), LV5[2], LV5[3], 7)
    K.build(MATS, 'tkPlatforms')


# ------------------------------------------------------------------ the monuments
def stela(K, x, y, w, d, h):
    """A slab with a rounded head on its footing, a raised border round its front and in it a standing figure in
    low relief under a band of glyph blocks."""
    z = zg(x, y)
    K.box('foot', x - w / 2 - 0.35, y - d / 2 - 0.35, x + w / 2 + 0.35, y + d / 2 + 0.35, z - 0.3, z + 0.18)
    K.prism_y('stela', y - d / 2, y + d / 2, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h - 0.25 * w), (x + 0.33 * w, z + h - 0.06 * w),
                                             (x, z + h), (x - 0.33 * w, z + h - 0.06 * w), (x - w / 2, z + h - 0.25 * w)])
    yf, hw = y - d / 2, w / 2
    for strip in ([(-hw + 0.05, 0.35), (-hw + 0.15, 0.35), (-hw + 0.15, h - 0.4 * w), (-hw + 0.05, h - 0.4 * w)],
                  [(hw - 0.15, 0.35), (hw - 0.05, 0.35), (hw - 0.05, h - 0.4 * w), (hw - 0.15, h - 0.4 * w)],
                  [(-hw + 0.05, 0.25), (hw - 0.05, 0.25), (hw - 0.05, 0.35), (-hw + 0.05, 0.35)]):
        K.relief('carve', x, yf, 0.0, -1.0, -0.02, 0.06, [(u, z + zz) for u, zz in strip])
    f = h - 0.55 * w - 0.5                                           # the figure's height, under the glyph band
    parts = [[(-0.16, 0.0), (-0.04, 0.0), (-0.05, 0.36), (-0.15, 0.36)], [(0.04, 0.0), (0.16, 0.0), (0.15, 0.36), (0.05, 0.36)],
             [(-0.2, 0.36), (0.2, 0.36), (0.16, 0.7), (-0.16, 0.7)], [(0.16, 0.66), (0.3, 0.5), (0.34, 0.54), (0.2, 0.7)],
             [(-0.09, 0.7), (0.09, 0.7), (0.1, 0.8), (0.06, 0.84), (-0.06, 0.84), (-0.1, 0.8)],
             [(-0.18, 0.84), (0.18, 0.84), (0.26, 0.98), (-0.24, 0.98)]]
    for part in parts:
        K.relief('carve', x, yf, 0.0, -1.0, -0.02, 0.07, [(u * w * 1.15, z + 0.4 + zz * f) for u, zz in part])
    for i in (-1, 0, 1):
        K.relief('carve', x, yf, 0.0, -1.0, -0.02, 0.06, [(i * 0.3 * w - 0.12 * w, z + h - 0.5 * w), (i * 0.3 * w + 0.12 * w, z + h - 0.5 * w),
                                                        (i * 0.3 * w + 0.12 * w, z + h - 0.3 * w), (i * 0.3 * w - 0.12 * w, z + h - 0.3 * w)])


def palapa(K, x, y, eave, half, rise, rng):
    """A thick palm-thatch roof over a square: its underside, the ragged straw edge, its bulging slopes up to the tied knot."""
    bm, n = K.bm('thatch'), 14

    def ring(h, z, ragged, wobble):
        pts = []
        for side in range(4):
            for i in range(n):
                t = -1.0 + 2.0 * i / n
                a, b = ((t, -1.0), (1.0, t), (-t, 1.0), (-1.0, -t))[side]
                hh = h + rng.uniform(-wobble, wobble)
                pts.append(bm.verts.new(PK.p(x + a * hh, y + b * hh, z - rng.uniform(0.0, ragged))))
        return pts

    profile = [(0.3, eave + 1.0, 0.0, 0.0), (half - 0.25, eave + 0.18, 0.0, 0.0), (half, eave, 0.12, 0.05), (half + 0.06, eave + 0.3, 0.0, 0.05),
               (half - 0.04, eave + 0.55, 0.0, 0.0)]
    for t, lift in ((0.8, 0.28), (0.6, 0.52), (0.4, 0.72), (0.2, 0.88), (0.06, 0.97)):
        profile.append((half * t, eave + 0.55 + rise * lift, 0.0, 0.0))
    rings = [ring(*p) for p in profile]
    for a, b in zip(rings, rings[1:]):
        for k in range(4 * n):
            bm.faces.new((a[k], a[(k + 1) % (4 * n)], b[(k + 1) % (4 * n)], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    lathe_m('tkKnot', KNOT, [(0.32, -0.1), (0.42, 0.12), (0.36, 0.32), (0.2, 0.42), (0.26, 0.5), (0.14, 0.72), (0.0, 0.78)], x, y,
            eave + 0.55 + rise * 0.97, segs=12)


def shelter(K, x, y, top, rng):
    """Four posts, their tie beams and the thatch, over the stela."""
    z = zg(x, y)
    eave = z + top + 0.75
    p = 1.9
    for sx in (-p, p):
        for sy in (-p, p):
            K.box('wood', x + sx - 0.13, y + sy - 0.13, x + sx + 0.13, y + sy + 0.13, zg(x + sx, y + sy) - 0.2, eave + 0.3)
    for sy in (-p, p):
        K.box('wood', x - p - 0.1, y + sy - 0.11, x + p + 0.1, y + sy + 0.11, eave - 0.2, eave + 0.05)
    for sx in (-p, p):
        K.box('wood', x + sx - 0.11, y - p - 0.1, x + sx + 0.11, y + p + 0.1, eave - 0.47, eave - 0.21)
    palapa(K, x, y, eave, 2.55, 2.0, rng)


def olmec(K, u, v, s, k):
    """An Olmec-style colossal head in basalt: the broad face, the helmet with its band and ear flaps, the heavy
    nose and lips and the lidded eyes carved out of the front."""
    z = zg(u, v) - 0.12
    lathe_m(f'tkHead{k}', BASALT, [(0.0, 0.0), (0.8 * s, 0.0), (0.9 * s, 0.35 * s), (0.92 * s, 0.9 * s), (0.86 * s, 1.3 * s), (0.0, 1.3 * s)],
            u, v, z, segs=20, smooth=True, sy=0.82)
    lathe_m(f'tkHelmet{k}', BASALT, [(0.0, 1.12 * s), (0.95 * s, 1.12 * s), (0.99 * s, 1.3 * s), (0.93 * s, 1.58 * s), (0.7 * s, 1.85 * s),
                                     (0.36 * s, 1.99 * s), (0.0, 2.03 * s)], u, v, z, segs=20, smooth=True, sy=0.86)
    yf = v - 0.72 * s
    feats = [([(-0.24, 0.52), (0.24, 0.52), (0.15, 0.96), (-0.15, 0.96)], 0.17),           # the nose
             ([(-0.36, 0.41), (0.36, 0.41), (0.3, 0.52), (-0.3, 0.52)], 0.13),               # the lips
             ([(-0.31, 0.27), (0.31, 0.27), (0.36, 0.39), (-0.36, 0.39)], 0.12),
             ([(-0.46, 0.99), (-0.12, 0.99), (-0.16, 1.08), (-0.42, 1.08)], 0.07),           # the eyelids
             ([(0.12, 0.99), (0.46, 0.99), (0.42, 1.08), (0.16, 1.08)], 0.07),
             ([(-0.8, 1.14), (0.8, 1.14), (0.8, 1.3), (-0.8, 1.3)], 0.2)]                    # the helmet's band
    for prof, d in feats:
        K.relief('basalt', u, yf, 0.0, -1.0, -0.15 * s, d * s, [(a * s, z + b * s) for a, b in prof])
    for sx in (-1.0, 1.0):                                                                 # the ear flaps
        K.box('basalt', u + sx * 0.84 * s - 0.11 * s, v - 0.3 * s, u + sx * 0.84 * s + 0.11 * s, v + 0.25 * s, z + 0.5 * s, z + 1.15 * s)


def toad(K, u, v, s, flat):
    """A boulder carved as a squatting toad (or a broad flat frog, an altar on its back), facing the camera."""
    z = zg(u, v)
    sq = 0.48 if flat else 0.6
    K.blob('basalt', u, v, z + 0.3 * s, 1.0 * s, sq)
    K.blob('basalt', u, v - 0.82 * s, z + 0.36 * s, 0.62 * s, sq)
    for sx in (-1.0, 1.0):
        K.blob('basalt', u + sx * 0.3 * s, v - 0.95 * s, z + (0.6 if not flat else 0.5) * s, 0.17 * s, 1.0)
        K.blob('basalt', u + sx * 0.62 * s, v - 0.72 * s, z + 0.12 * s, 0.28 * s, 0.8)
        K.blob('basalt', u + sx * (0.9 if flat else 0.75) * s, v + 0.35 * s, z + 0.22 * s, 0.5 * s, 0.6)
    if flat:
        lathe_m('tkFrogTop', BASALT, [(0.75 * s, -0.2), (0.75 * s, 0.12), (0.0, 0.12)], u, v + 0.1 * s, z + 0.66 * s, segs=16)


def monuments():
    K = Kit(PK)
    rng = random.Random(1663)
    for k, (x, y, w, d, h) in enumerate(STELAE):
        stela(K, x, y, w, d, h)
        if k == SHELTER:
            shelter(K, x, y, h + 0.2, rng)
    for x, y in ALTARS:
        lathe_m('tkAltar', CARVE, [(AR, -0.3), (AR, 0.68), (AR + 0.1, 0.76), (AR + 0.1, 0.92), (0.0, 0.92)], x, y, zg(x, y), segs=16)
    for k, (x, y, s) in enumerate(HEADS):
        olmec(K, x, y, s, k)
    for x, y, s, flat in TOADS:
        toad(K, x, y, s, flat)
    K.build(MATS, 'tkMonuments')


def coffee():
    """The coffee on the slope behind: rows of dark glossy bushes close enough to run together along the contour."""
    K = Kit(PK)
    rng = random.Random(77)
    v = COFFEE[2] + 0.4
    while v < COFFEE[3]:
        u = COFFEE[0] + rng.uniform(0.0, 0.5)
        while u < COFFEE[1]:
            x, y = to_tile(u, v)
            edge = 1.28 + 0.06 * mnoise.noise(Vector((x * 4.0, y * 4.0, 2.2)))
            if math.hypot(x, y) < edge and all(math.hypot(u - fu, v - fv) > fr + 0.8 for fu, fv, fr in FOREST):
                r = rng.uniform(0.5, 0.66)
                K.blob(rng.choice(('coffee1', 'coffee2')), u + rng.uniform(-0.1, 0.1), v + rng.uniform(-0.15, 0.15), zg(u, v) + 0.35, r, rng.uniform(1.0, 1.2))
            u += 0.8 + rng.uniform(-0.08, 0.08)
        v += 2.1
    K.build(MATS, 'tkCoffee')


def off_walls(u, v, r):
    """Whether a thing of radius r at (u, v) keeps off every wall and stair."""
    return (all(abs(sd_rect(u, v, rect)) > 0.9 + r for rect in [TER] + T5[:2] + T7)
            and not any(in_rect(u, v, st, r + 0.3) for st in STAIRS))


def ceibas():
    """The great ceiba-like shade trees: a pale buttressed trunk rising clear, a broad flat crown of many tufts
    high over it, a ring of low shrubs at its foot so it stands in its own little group."""
    K = Kit(PK)
    rng = random.Random(4)
    for k, (u, v, h, cr) in enumerate(CEIBAS):
        z = zg(u, v) - 0.3
        lathe_m(f'tkCeiba{k}', TRUNK, [(1.25, 0.0), (0.72, 0.5), (0.5, 1.4), (0.42, 3.0), (0.34, h * 0.85), (0.0, h * 0.92)], u, v, z, segs=8, rot=22.5 * k)
        for j in range(30):
            a, q = rng.uniform(0.0, 2 * math.pi), cr * math.sqrt(rng.random())
            r = rng.uniform(1.3, 2.0) * (1.0 - 0.3 * q / cr)
            K.blob(rng.choice(('ceiba1', 'ceiba1', 'ceiba2')), u + q * math.cos(a), v + q * math.sin(a),
                   z + h * 0.86 + rng.uniform(-0.4, 0.5) - 0.8 * (q / cr) ** 2, r, rng.uniform(0.5, 0.62))
        for j in range(7):
            a, q = 2 * math.pi * j / 7 + rng.uniform(-0.3, 0.3), rng.uniform(1.3, 2.4)
            r = rng.uniform(0.6, 1.0)
            su, sv = u + q * math.cos(a), v + q * math.sin(a)
            if off_walls(su, sv, r):
                K.blob(rng.choice(('ceiba2', 'shrub')), su, sv, zg(su, sv) + 0.15 * r, r, 0.75)
    K.build(MATS, 'tkCeibas')


place(platforms)
place(monuments)
place(coffee)
place(ceibas)


# ------------------------------------------------------------------ the lowland forest in groups, the grass, the visitors
def forest(x, y):
    u, v = to_local(x, y)
    return max(1.0 - math.hypot(u - cu, v - cv) / r for cu, cv, r in FOREST) + 0.25 * mnoise.noise(Vector((x * 2.4, y * 2.4, 6.6)))


def front_wood(x, y):
    u, v = to_local(x, y)
    return max(1.0 - math.hypot(u - cu, v - cv) / r for cu, cv, r in FRONT_WOOD) + 0.25 * mnoise.noise(Vector((x * 2.4, y * 2.4, 7.7)))


wood(land, forest, kind='broadleaf', size=0.11, density=2.4, cap=150, seed=91, colours=('#3b6e34', '#477d3c', '#33622f'), gaps=0.05, edge=0.0)
wood(land, front_wood, kind='broadleaf', size=0.06, density=2.6, cap=60, seed=93, colours=('#4d7a3a', '#588543', '#446f35'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.016, density=2.4, cap=1100, seed=29, colours=('#62833d', '#71904a', '#5a7a38'))
grass_drifts(land, None, size=0.013, density=2.2, cap=900, seed=31, colours=('#7d9452', '#86995a', '#748b4b'))

KP = Kit(PK)
spots = []
for u, v in ((-5.0, -18.0), (-6.4, -21.0), (-1.5, -12.8), (-9.0, -11.2), (4.5, -11.0), (8.25, -2.5), (-14.0, -6.5), (-5.2, 7.2)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=1509537)

render('takalik-abaj')
