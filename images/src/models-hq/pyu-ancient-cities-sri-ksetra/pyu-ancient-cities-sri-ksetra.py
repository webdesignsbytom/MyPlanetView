# Pyu Ancient Cities in the high-quality look (hq.py, parts.py, scenery.py): Sri Ksetra, the Pyu city of the
# first millennium in Myanmar. The Bawbawgyi stupa stands in the middle, 46 m of weathered brick: five round
# terraces stepping in, the tall cylinder of its body, a moulded collar and its spire climbing in rings to the
# finial. Round it in groups, small square brick temples of the Pyu kind (the Bebe, the Lemyethna, the East
# Zegu), each a cella under receding tiers and a little stupa top, doors in arched frames; a gravel apron and
# paths, visitors, and the trees of the old city in grouped clumps. Drawn in metres; the temples gathered
# closer to the stupa than they stand.
# Run: blender -b --factory-startup -P pyu-ancient-cities-sri-ksetra.py -- pyu-ancient-cities-sri-ksetra-1024.png 1024 pyu-ancient-cities-sri-ksetra.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise, Matrix

setup(base=False)
S = 0.03
PW = Plan(S)
KW = Kit(PW)

STUPA = (0.12, 0.22)                              # the Bawbawgyi's middle, in tile units
# the temples: (x, y in tile units, turn in degrees, kind)
TEMPLES = [(-0.78, -0.32, 15.0, 'bebe'), (-0.98, 0.28, 8.0, 'zegu'), (0.86, -0.42, -20.0, 'lemyethna'), (0.95, 0.3, -12.0, 'bebe')]
PATHS = [[(STUPA[0], STUPA[1] - 0.6), (-0.15, -0.66), (-0.6, -0.98)], [(STUPA[0] - 0.55, STUPA[1] - 0.27), (-0.78, -0.2)],
         [(STUPA[0] - 0.6, STUPA[1] + 0.03), (-0.86, 0.26)], [(STUPA[0] + 0.55, STUPA[1] - 0.29), (0.78, -0.33)],
         [(STUPA[0] + 0.6, STUPA[1] + 0.08), (0.82, 0.28)]]


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def path_d(x, y):
    return min(seg_d(x, y, *a, *b) for p in PATHS for a, b in zip(p, p[1:]))


class Site:
    """The gravel apron round the stupa, the temples' platforms and the paths between them."""
    order = 1

    def __init__(self, land):
        self.gravel = land.mat(material('pyGravel', '#c9b893', 0.95, vary='#b8a681', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))
        self.earth = land.mat(material('pyEarth', '#b08a62', 0.95, vary='#9f7b55', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        if math.hypot(x - STUPA[0], y - STUPA[1]) < 0.62 + 0.01 * math.sin(9.0 * math.atan2(y - STUPA[1], x - STUPA[0])):
            return self.gravel
        if any(math.hypot(x - tx, y - ty) < 0.24 for tx, ty, _, _ in TEMPLES):
            return self.earth
        if path_d(x, y) < 0.028 + 0.004 * math.sin(11.0 * x + 7.0 * y):
            return self.earth
        return None

    def clear(self, x, y, r):
        if math.hypot(x - STUPA[0], y - STUPA[1]) < 0.7 + r:
            return False
        if any(math.hypot(x - tx, y - ty) < 0.3 + r for tx, ty, _, _ in TEMPLES):
            return False
        return path_d(x, y) > 0.06 + r

    def dress(self):
        pass


land = Land(grass=('#7d9a45', '#88a44d'), earth='#8a7350', cut='#77623f')
site = land.add(Site(land))
land.build(rings=300, segs=1000)

# ------------------------------------------------------------------ materials: big Pyu bricks, weathered, lime crusts on the old ones
BRICK = cavity(ashlar('pyBrick', '#a8634a', '#7f6b5c', '#93553f', 0.9, 0.34, S), 0.03, 0.6)
OLDBRICK = cavity(ashlar('pyOldBrick', '#9b6a55', '#7a6a5e', '#8a7a6c', 0.8, 0.3, S), 0.03, 0.6)
STUCCO = cavity(material('pyStucco', '#cfc2a8', 0.85, vary='#b9aa8f', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5)
SHADE = material('pyShade', '#2d2621', 0.95)
GILT = material('pyGilt', '#c3994a', 0.35, metallic=0.6)


def group(build, cx, cy, turn):
    """Builds in its own metres about the origin, then turns and sets it on the ground at (cx, cy)."""
    before = set(bpy.data.objects)
    build(Kit(Plan(S)))
    z = min(land.z(cx + dx, cy + dy) for dx, dy in ((0, 0), (0.12, 0), (-0.12, 0), (0, 0.12), (0, -0.12)))
    mw = Matrix.Translation((cx, cy, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


def ringed(r0, z0, rings, rise, taper=1.5):
    """A spire climbing in rings: each ring a short upright band then a ledge stepping in, the rings shrinking
    fast at first and the top drawn out to a slender point (taper above 1), never a dome."""
    prof, r, z = [], r0, z0
    for k in range(rings):
        prof += [(r, z), (r, z + rise * 0.6)]
        z += rise * 0.6
        r = max(0.25, r0 * (1.0 - (k + 1) / (rings + 1)) ** taper)
        prof.append((r + 0.12, z))
        z += rise * 0.4
    return prof, r, z


# ------------------------------------------------------------------ the Bawbawgyi stupa
def stupa(K):
    prof = [(16.0, -1.5), (16.0, 0.8)]
    r, z = 16.0, 0.8
    for rr, hh in ((14.6, 0.8), (13.2, 0.8), (11.8, 0.75), (10.4, 0.75), (9.0, 0.7)):    # the five round terraces, a broad stepped plinth
        prof += [(rr, z), (rr, z + hh)]
        z += hh
    prof += [(8.2, z), (8.2, z + 0.6), (8.0, z + 0.6), (6.2, 33.0), (6.8, 33.0), (6.8, 34.2), (6.4, 34.2), (6.4, 35.0)]   # the body tapering, its collar
    top, r, z = ringed(6.4, 35.0, 14, 0.9, taper=1.5)
    prof += top[1:] + [(0.55, z), (0.55, z + 0.8), (0.32, z + 0.8), (0.3, z + 2.6), (0.0, z + 2.9)]
    lathe('pyBawbawgyi', BRICK, [(r * S, z * S) for r, z in prof], PW.p(0.0, 0.0, 0.0), segs=72)
    for k in range(8):                            # the terraces' little stairs, a flight up each quarter
        a = math.radians(45.0 * k + 22.5)
        if k % 2:
            continue
        for i in range(6):
            rr = 16.2 - 1.4 * i
            K.turned_box('stucco', rr * math.cos(a), rr * math.sin(a), 1.4, 2.8, -0.5, 0.8 + 0.77 * i, a)
    lathe('pyFinial', GILT, [(0.42 * S, 0.0), (0.42 * S, 0.5 * S), (0.0, 0.9 * S)], PW.p(0.0, 0.0, z + 2.6), segs=16)
    K.build({'stucco': STUCCO, 'dark': SHADE}, 'pyStupa')


# ------------------------------------------------------------------ the small brick temples
def temple(kind):
    def build(K):
        w = {'bebe': 4.4, 'zegu': 4.0, 'lemyethna': 5.6}[kind]
        h = {'bebe': 6.4, 'zegu': 5.6, 'lemyethna': 5.2}[kind]
        K.box('brick', -w - 0.6, -w - 0.6, w + 0.6, w + 0.6, -1.0, 0.7)          # its plinth
        K.box('brick', -w, -w, w, w, 0.6, h)
        K.cornice('brick', [(-w, -w), (w, -w), (w, w), (-w, w)], h, out=0.35, h=0.5)
        fronts = ((0.0, -1.0),) if kind != 'lemyethna' else ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))
        for nx, ny in fronts:
            if kind == 'lemyethna':                # a porch on every side
                cx, cy = nx * (w + 1.2), ny * (w + 1.2)
                K.box('brick', cx - (1.2 if nx else 2.2), cy - (2.2 if nx else 1.2), cx + (1.2 if nx else 2.2), cy + (2.2 if nx else 1.2), 0.6, 4.2)
                K.opening('shade', nx * (w + 2.4), ny * (w + 2.4), 0.7, 1.5, 2.4, nx, ny, 'round', 0.3)
            else:
                K.opening('shade', nx * w, ny * w, 0.7, 1.5, 2.6, nx, ny, 'round', 0.3)
                K.relief('stucco', nx * w, ny * w, nx, ny, -0.1, 0.18, K.arch_band(2.4, 3.6, 1.5, 2.6, 'round'))
        z, ww = h + 0.5, w - 0.5
        for k in range(3):                         # the receding tiers
            K.box('brick', -ww, -ww, ww, ww, z - 0.1, z + 1.1)
            K.cornice('brick', [(-ww, -ww), (ww, -ww), (ww, ww), (-ww, ww)], z + 1.1, out=0.25, h=0.3)
            z, ww = z + 1.3, ww - 0.9
        prof = [(ww + 0.2, -0.05), (ww + 0.2, 0.5), (ww - 0.2, 0.5), (ww - 0.2, 2.0), (ww + 0.05, 2.0), (ww + 0.05, 2.5)]
        top, r, zt = ringed(ww - 0.1, 2.5, 5, 0.6, taper=1.4)
        prof += top[1:] + [(0.2, zt), (0.0, zt + 0.6)]
        lathe(f'pyTempleTop{kind}{len(bpy.data.objects)}', OLDBRICK, [(r * S, zz * S) for r, zz in prof], K.pl.p(0.0, 0.0, z), segs=40)
        K.build({'brick': OLDBRICK, 'stucco': STUCCO, 'shade': SHADE, 'dark': SHADE}, f'pyTemple{kind}')
    return build


group(stupa, STUPA[0], STUPA[1], 0.0)
for tx, ty, turn, kind in TEMPLES:
    group(temple(kind), tx, ty, turn + math.degrees(math.atan2(STUPA[1] - ty, STUPA[0] - tx)) + 90.0)

# ------------------------------------------------------------------ visitors, the trees in grouped clumps, grass
spots = []
for x, y in ((0.12, -0.45), (-0.2, -0.66), (-0.5, 0.12), (0.68, -0.05), (0.66, -0.3), (-0.62, -0.18), (0.1, 0.86)):
    spots.append((x / S, y / S, land.z(x, y) / S))
KW.people(spots, PW.people_scale(1.5), seed=1535245)
KW.build({'dark': SHADE}, 'pyPeople')


def clumps(x, y):
    return (mnoise.noise(Vector((x * 1.8, y * 1.8, 3.3))) + 0.05) * 7.0          # fewer, bigger clumps


wood(land, clumps, kind='broadleaf', size=0.085, density=2.0, cap=150, seed=9, colours=('#3f6b2c', '#4b7832', '#355d27'), gaps=0.1, edge=0.0)
grass_drifts(land, None, size=0.024, cap=160, seed=21, colours=('#94954c', '#a5a35a', '#7f8c44'))

render('pyu-ancient-cities-sri-ksetra')
