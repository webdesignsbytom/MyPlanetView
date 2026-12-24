# Bet She'arim (the necropolis of the Sanhedrin's town in Lower Galilee), in the high-quality look (hq.py,
# parts.py, scenery.py), laid out in metres: the hillside of rock-cut catacombs: two courtyards cut into the
# limestone slope and sunk below it, down their stairs: the Cave of the Coffins (catacomb 20, left, higher up)
# and the Cave of Rabbi Judah (catacomb 14, right, its stepped stone benches along one side); at the back of
# each its built facade of three arches on piers against the rock, a cornice over them, and behind the arches
# the stone doors carved like panelled wooden ones; stone sarcophagi with gabled lids about the courtyards and
# the paths; the oak and pine woodland of the hill above in groups; dry grass in drifts; the paths between;
# visitors.
# Laid out with x across the picture and y up the slope away from it, then turned to the camera.
# Run: blender -b --factory-startup -P bet-shearim.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, scenery_rock, RIM_IN
from hq import window_outline
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.05, origin=(2.5, -1.0))
S = PL.S
M['bsRock'] = scenery_rock('bsRock', '#cbbd9d', dark='#b2a485', scale=0.06)
M['bsAshlar'] = cavity(ashlar('bsAshlar', '#e0d6bd', '#a99c81', '#d5caae', 1.1, 0.5, S), 0.02, 0.5)
M['bsTrim'] = cavity(material('bsTrim', '#e6dcc5', 0.75, vary='#dbd0b7', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.45)
M['bsStone'] = cavity(material('bsStone', '#d4c9ad', 0.85, vary='#c9bda1', vary_scale=20, bump=0.2, bump_scale=260), 0.02, 0.5)
M['bsSarc'] = cavity(material('bsSarc', '#dbd1b8', 0.8, vary='#cfc4a9', vary_scale=16, bump=0.15, bump_scale=240), 0.02, 0.5)
M['bsCarve'] = material('bsCarve', '#c4b89c', 0.85, vary='#bbae92', vary_scale=20)
M['bsDoor'] = cavity(material('bsDoor', '#b5ae9f', 0.8, vary='#aba495', vary_scale=18, bump=0.15, bump_scale=260), 0.02, 0.5)
M['bsPanel'] = material('bsPanel', '#a39c8e', 0.85, vary='#9a9385', vary_scale=20)
M['bsPine'] = material('bsPine', '#3f5d36', 0.85, vary='#4a6a3f', vary_scale=6)
M['bsTrunk'] = material('bsTrunk', '#6a5a4b', 0.85, vary='#5e5043', vary_scale=30)
M['bsFloor'] = material('bsFloor', '#c4b089', 0.95, vary='#bba67f', vary_scale=40, bump=0.2, bump_scale=400)
M['bsPath'] = material('bsPath', '#cfc09c', 0.95, vary='#c3b38f', vary_scale=60, bump=0.2, bump_scale=500)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def natural(xm, ym):
    """The hillside before anything is cut: low in front, rising through the courtyards to a wooded crest,
    a little lower at the flanks, and down to the base's edge all round."""
    xr = xm - PL.ox
    hill = (0.6 + 8.5 * sst(-24.0, 8.0, ym)) * (1.0 - sst(18.5, 29.5, xr)) * (1.0 - sst(23.3, 29.6, -xr))   # the right flank long and gentle
    rough = 0.35 * sst(8.0, 14.0, ym) * mnoise.noise(Vector((xm * 0.12, ym * 0.12, 2.1)))
    r0 = 25.0 - 6.0 * sst(4.0, 18.0, ym)              # the crest falls away sooner at the back, out of sight
    return (hill + rough) * (1.0 - sst(r0, 29.2, PL.r(xm, ym)))


# ------------------------------------------------------------------ the two courtyards
D, V = 1.0, 1.6                                   # the facade's depth; the vestibule behind its arches


class Court:
    """A courtyard cut into the slope from x0 to x1 (its rock faces' inner sides), its front wall on yf, its
    facade's back on yb; its floor `sunk` metres below the ground at its front, down a stair; `arches` as
    (width, crown) from the left; the facade's top and the vestibule's ceiling above the floor."""

    def __init__(self, x0, x1, yf, yb, sunk, arches, ftop, ceil):
        self.x0, self.x1, self.yf, self.yb = x0, x1, yf, yb
        self.xc = (x0 + x1) / 2
        self.floor = natural(self.xc, yf) - sunk
        self.arches, self.ftop, self.ceil = arches, ftop, ceil
        self.cut = (x0 - 0.4, yf, x1 + 0.4, yb + 2.4)

    def inside(self, xm, ym):
        X0, Y0, X1, Y1 = self.cut
        return min(xm - X0, X1 - xm, ym - Y0, Y1 - ym)


A = Court(-19.2, -2.8, -12.0, 0.0, 2.4, [(3.6, 5.9), (3.6, 5.9), (3.6, 5.9)], 6.8, 6.3)              # the Cave of the Coffins
B = Court(2.8, 19.2, -16.5, -4.0, 2.3, [(3.3, 5.3), (4.2, 6.1), (3.3, 5.3)], 6.9, 6.4)               # the Cave of Rabbi Judah
COURTS = (A, B)


def ground_m(xm, ym):
    z = natural(xm, ym)
    for c in COURTS:
        k = sst(-0.3, 0.3, c.inside(xm, ym))
        z = z * (1.0 - k) + c.floor * k
    return z


# ------------------------------------------------------------------ the paths between the courtyards
PATHS = [[(0.4, -29.0), (0.0, -22.0), (-0.3, -15.0), (0.0, -6.0), (0.3, 3.0), (-0.8, 10.0), (-2.5, 16.0)],
         [(0.0, -18.0), (-5.5, -14.8), (A.xc, A.yf - 1.1)],
         [(0.0, -20.5), (6.0, -19.2), (B.xc, B.yf - 1.1)]]


def seg_d(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def path_d(xm, ym):
    return min(seg_d(xm, ym, p[k], p[k + 1]) for p in PATHS for k in range(len(p) - 1))


def on_path(xm, ym):
    w = 1.15 * (1.0 - sst(22.0, 27.5, PL.r(xm, ym))) * (1.0 - sst(9.0, 16.0, ym)) * (1.0 + 0.16 * mnoise.noise(Vector((xm * 0.6, ym * 0.6, 4.4))))
    return path_d(xm, ym) < w


class Hill(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) < RIM_IN:
            xm, ym = to_m(x, y)
            if any(c.inside(xm, ym) > 0.0 for c in COURTS):
                return IFLOOR
            if on_path(xm, ym):
                return IPATH
            if nzv < 0.45:
                return IROCK
        return Land.pick(self, z, nzv, x, y)


land = Hill(base=lambda x, y: ground_m(*to_m(x, y)) * S, grass=('#a39f5c', '#aca664'), earth='#9c8862', cut='#8a7556')
IFLOOR = land.mat(M['bsFloor'])
IPATH = land.mat(M['bsPath'])
IROCK = land.mat(M['bsRock'])
land.build()
K = Kit(PL)


def hz(xm, ym):
    return land.z(*PL.xy(xm, ym)) / S


def steps_between(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]


def rock_top(xs, y):
    return max(natural(x, y) for x in xs) + 0.15


# ------------------------------------------------------------------ the rock: side faces, the back over the facade, the front edge
def cut_rock(c):
    f, yb = c.floor, c.yb
    ys = steps_between(yb + 3.2, c.yf - 0.6, 32)
    for xa, xb in ((c.x0 - 0.8, c.x0), (c.x1, c.x1 + 0.8)):
        K.prism_x('rock', xa, xb, [(c.yf - 0.6, f - 0.3), (yb + 3.2, f - 0.3)] + [(y, rock_top((xa, xb), y)) for y in ys])
    xs = steps_between(c.x0, c.x1, 8)
    top = [(y, rock_top(xs, y)) for y in steps_between(yb + 3.2, yb, 6)]
    K.prism_x('rock', c.x0, c.x1, [(yb + V, f - 0.3), (yb + 3.2, f - 0.3)] + top + [(yb, f + c.ceil), (yb + V, f + c.ceil)])
    ys = steps_between(yb + 0.45, yb + 3.4, 8)                                 # the hill's turf over the rock, behind the facade's top
    lift = steps_between(0.1, -0.12, 8)
    K.prism_x('turf', c.x0 - 0.8, c.x1 + 0.8, [(y, rock_top(xs, y) - 0.25) for y in ys] + [(y, rock_top(xs, y) + d) for y, d in reversed(list(zip(ys, lift)))])
    SW = 3.5                                          # the stair's width
    for xa, xb in ((c.x0, c.xc - SW / 2), (c.xc + SW / 2, c.x1)):
        xs = steps_between(xb, xa, 12)
        K.prism_y('rock', c.yf - 0.6, c.yf + 0.6, [(xa, f - 0.3), (xb, f - 0.3)] + [(x, rock_top((x,), c.yf + 0.6)) for x in xs])
    depth = natural(c.xc, c.yf - 0.6) - f              # the stair down from the path to the floor
    n, tread = 12, 0.36
    edges = [c.yf - 0.6] + [c.yf - 0.2 + tread * (k + 1) for k in range(n)]
    for k in range(n):
        K.box('stone', c.xc - SW / 2, edges[k], c.xc + SW / 2, edges[k + 1], f - 0.3, f + depth - depth / n * k)


# ------------------------------------------------------------------ the facade: three arches on piers, archivolts, a cornice, the vestibule's stone doors
def arch_wall(w_out, h_out, w_in, h_in):
    """A bay of wall with a round arch through it, as (u, z) points: square outside, so the spandrels
    between the arches are whole."""
    outer = window_outline(w_out, h_out, 'rect')
    inner = window_outline(w_in, h_in, 'round')
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


def facade(c):
    f, yb, top = c.floor, c.yb, c.ftop
    W = c.x1 - c.x0
    pier = (W - sum(w for w, h in c.arches)) / (len(c.arches) + 1)
    centres, x = [], c.x0 + pier
    for w, h in c.arches:
        centres.append(x + w / 2)
        x += w + pier
    K.box('ashlar', c.x0, yb - D, c.x0 + pier / 2, yb, f - 0.3, f + top)
    K.box('ashlar', c.x1 - pier / 2, yb - D, c.x1, yb, f - 0.3, f + top)
    for cx, (w, h) in zip(centres, c.arches):
        K.relief('ashlar', cx, yb, 0.0, -1.0, 0.0, D, [(u, f + z) for u, z in arch_wall(w + pier, top, w, h)])
        K.relief('trim', cx, yb - D, 0.0, -1.0, 0.0, 0.14, [(u, f + z) for u, z in Kit.arch_band(w + 0.7, h + 0.35, w, h, 'round')])
        dw, dh = 0.55 * w, min(h - 2.4, 3.0)
        z0 = f + 0.35
        K.relief('trim', cx, yb + V, 0.0, -1.0, 0.0, 0.12, [(u, z0 + z) for u, z in Kit.arch_band(dw + 0.5, dh + 0.25, dw, dh, 'rect')])
        K.box('sdoor', cx - dw / 2, yb + V - 0.08, cx + dw / 2, yb + V, z0, z0 + dh)
        ph = (dh - 0.4) / 3
        for i in range(3):
            for j in (-1.0, 1.0):
                K.opening('dpanel', cx + j * dw / 4, yb + V - 0.08, z0 + 0.2 + i * ph + 0.08, dw * 0.38, ph - 0.16, 0.0, -1.0, 'rect', 0.05)
        K.opening('dark', cx, yb + V - 0.08, z0, 0.06, dh, 0.0, -1.0, 'rect', 0.04)
    K.box('trim', c.x0, yb - D - 0.3, c.x1, yb, f + top - 0.35, f + top + 0.05)
    K.box('stone', c.x0, yb - D - 0.5, c.x1, yb + V, f - 0.3, f + 0.35)          # the threshold and the vestibule's floor
    K.box('stone', c.x0, yb - D - 1.0, c.x1, yb - D - 0.5, f - 0.3, f + 0.17)    # a step up to it


for c in COURTS:
    cut_rock(c)
    facade(c)

# the stepped stone benches along the Cave of Rabbi Judah's court, on its left side
for j in range(3):
    K.box('stone', B.x0 + 0.65 * (2 - j), B.yf + 1.0, B.x0 + 0.65 * (3 - j), B.yb - D - 1.4, B.floor - 0.3, B.floor + 0.45 * (j + 1))


# ------------------------------------------------------------------ sarcophagi with gabled lids and corner acroteria; one open, its lid beside it
def sarcophagus(x, y, along_x, lid=True):
    hl, hw = (1.2, 0.5) if along_x else (0.5, 1.2)
    gs = [hz(x + i * hl, y + j * hw) for i in (-1.0, 1.0) for j in (-1.0, 1.0)]
    g0, g1 = min(gs), max(gs)
    if lid:
        K.box('sarc', x - hl, y - hw, x + hl, y + hw, g0 - 0.3, g1 + 0.9)
        e = g1 + 0.9
        if along_x:
            K.prism_x('sarc', x - hl - 0.07, x + hl + 0.07, [(y - hw - 0.07, e), (y + hw + 0.07, e), (y + hw + 0.07, e + 0.12), (y, e + 0.42), (y - hw - 0.07, e + 0.12)])
        else:
            K.prism_y('sarc', y - hw - 0.07, y + hw + 0.07, [(x - hl - 0.07, e), (x + hl + 0.07, e), (x + hl + 0.07, e + 0.12), (x, e + 0.42), (x - hl - 0.07, e + 0.12)])
        for i in (-1.0, 1.0):
            for j in (-1.0, 1.0):
                ax, ay = x + i * (hl - 0.08), y + j * (hw - 0.08)
                K.box('sarc', ax - 0.14, ay - 0.14, ax + 0.14, ay + 0.14, e + 0.05, e + 0.32)
    else:
        e = g1 + 0.9
        K.box('sarc', x - hl, y - hw, x + hl, y + hw, g0 - 0.3, g1 + 0.15)
        K.box('sarc', x - hl, y - hw, x + hl, y - hw + 0.12, g1 + 0.15, e)
        K.box('sarc', x - hl, y + hw - 0.12, x + hl, y + hw, g1 + 0.15, e)
        K.box('sarc', x - hl, y - hw + 0.12, x - hl + 0.12, y + hw - 0.12, g1 + 0.15, e)
        K.box('sarc', x + hl - 0.12, y - hw + 0.12, x + hl, y + hw - 0.12, g1 + 0.15, e)
        gl = hz(x + 0.3, y - hw - 0.9)
        K.turned_box('sarc', x + 0.3, y - hw - 0.9, 2.5, 1.1, gl - 0.15, gl + 0.25, 0.22)
    if along_x:
        K.opening('carve', x, y - hw, g1 + 0.2, 1.6, 0.5, 0.0, -1.0, 'rect', 0.06)
        K.opening('carve2', x, y - hw - 0.03, g1 + 0.24, 0.4, 0.4, 0.0, -1.0, 'round', 0.06)
    else:
        K.opening('carve', x + hl, y, g1 + 0.2, 1.6, 0.5, 1.0, 0.0, 'rect', 0.06)
        K.opening('carve2', x + hl + 0.03, y, g1 + 0.24, 0.4, 0.4, 1.0, 0.0, 'round', 0.06)


SARCS = [(-17.0, -6.0, False, True), (-6.6, -7.2, True, True), (16.4, -10.6, True, True), (8.2, -9.2, False, False),
         (-6.0, -20.2, True, True), (4.2, -23.0, False, True), (7.6, -24.6, True, True)]
for x, y, ax_, lid in SARCS:
    sarcophagus(x, y, ax_, lid)


# ------------------------------------------------------------------ the woodland of the hill above: Aleppo pines and oaks in groups; dry grass
BUILT = [(c.x0 - 0.8, c.yf - 0.6, c.x1 + 0.8, c.yb + 3.2) for c in COURTS] + [(x - 1.6, y - 2.4, x + 1.6, y + 1.6) for x, y, a, l in SARCS]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.8
    if any(p - m < xm < q + m and s_ - m < ym < t_ + m for p, s_, q, t_ in BUILT):
        return True
    return path_d(xm, ym) < 1.6 + r / S


def aleppo(name, x, y, h, lr):
    """An Aleppo pine: a leaning grey-brown trunk and its open umbrella crown in flat tufts."""
    lean = lr.uniform(-1.2, 1.2)
    z = hz(x, y)
    tube(name + 'Trunk', M['bsTrunk'], [tuple(PL.p(x, y, z - 0.1)), tuple(PL.p(x + lean * 0.4, y, z + h * 0.45)),
                                        tuple(PL.p(x + lean, y + 0.2, z + h * 0.66))], 0.26 * S)
    for k in range(9):
        a = 2 * math.pi * k / 9 + lr.uniform(-0.35, 0.35)
        rr = lr.uniform(0.9, 2.5)
        K.blob('pine', x + lean + rr * math.cos(a), y + 0.2 + rr * math.sin(a), z + h * lr.uniform(0.64, 0.86), lr.uniform(1.8, 2.4), 0.5)
    K.blob('pine', x + lean, y + 0.2, z + h * 0.9, 2.2, 0.45)


PINES = []
for (gx, gy, gr), seed, n in (((-3.0, 17.0, 6.5), 31, 6), ((14.5, 15.0, 5.5), 32, 5), ((-19.0, 12.0, 4.5), 33, 4), ((-10.0, 21.5, 4.0), 34, 3)):
    pr = random.Random(seed)
    count = 0
    for _ in range(300):
        if count >= n:
            break
        a, d = pr.uniform(0.0, 2 * math.pi), gr * math.sqrt(pr.random())
        x, y = gx + d * math.cos(a), gy + d * math.sin(a)
        if PL.r(x, y) < PL.reach - 4.5 and not keep_clear(*PL.xy(x, y), 2.4 * S) and all(math.hypot(x - p, y - q) > 3.4 for p, q, h in PINES):
            PINES.append((x, y, pr.uniform(8.5, 10.5)))
            count += 1
prng = random.Random(77)
for k, (x, y, h) in enumerate(PINES):
    aleppo(f'bsPine{k}', x, y, h, prng)


def clear_all(x, y, r):
    xm, ym = to_m(x, y)
    return keep_clear(x, y, r) or any(math.hypot(xm - p, ym - q) < 1.9 + r / S for p, q, h in PINES)


OAK = ('#58693a', '#64753f', '#4c5d33')
for (gx, gy, gr), seed in (((-12.0, 10.5, 6.5), 41), ((9.0, 7.5, 6.0), 42), ((5.0, 20.5, 6.0), 43), ((-13.0, 18.5, 5.0), 44),
                           ((22.5, 6.0, 4.5), 45), ((-23.5, -2.0, 4.0), 46), ((-19.0, -18.0, 3.5), 47), ((23.5, -7.0, 3.5), 48), ((17.0, -21.0, 3.5), 49)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.08, density=2.4, cap=50, seed=seed, gaps=0.05, edge=0.12, colours=OAK,
         avoid=clear_all)


def lower_slope(x, y):
    return 1.0 if to_m(x, y)[1] < -17.0 else -1.0


DRY = ('#b9aa6e', '#a39a5c', '#8f8b4f')
grass_drifts(land, area=lower_slope, size=0.022, density=4.4, cap=420, seed=51, colours=DRY, avoid=clear_all)
grass_drifts(land, area=None, size=0.022, density=3.2, cap=900, seed=52, colours=DRY, avoid=clear_all)

# ------------------------------------------------------------------ visitors
spots = [(0.4, -25.0), (-0.5, -11.0), (0.2, 2.0), (A.xc, A.yf - 1.4), (-14.2, -3.8), (-9.0, -3.4), (-5.8, -9.8), (B.xc + 0.6, B.yf - 1.6),
         (14.5, -11.2), (9.6, -7.0), (17.4, -6.8), (-2.0, -19.5)]
pts = [(x, y, hz(x, y)) for x, y in spots] + [(4.4, -11.0, B.floor + 0.45)]
K.people(pts, PL.people_scale(exaggerate=1.5), seed=830)

K.build({'rock': M['bsRock'], 'ashlar': M['bsAshlar'], 'trim': M['bsTrim'], 'stone': M['bsStone'], 'sarc': M['bsSarc'],
         'carve': M['bsCarve'], 'carve2': M['bsCarve'], 'sdoor': M['bsDoor'], 'dpanel': M['bsPanel'], 'dark': M['shadow'],
         'pine': M['bsPine'], 'turf': land.mats[0]})

R = Matrix.Rotation(math.radians(-44.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bet-shearim')
