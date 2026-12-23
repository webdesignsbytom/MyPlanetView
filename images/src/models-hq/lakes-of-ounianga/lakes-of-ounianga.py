# The Lakes of Ounianga (Chad) in the high-quality look (hq.py, parts.py, scenery.py): lakes in the
# Sahara, fed by fossil water under the sand, each its own colour. In front the great deep-blue
# lake, salt-crusted along its shore; behind it, between long sharp-crested dune ridges of the
# orange-pink sand, the narrow lakes half-covered by floating mats of reeds, green and teal, and a
# small dark one; date palm groves along the shores; at the back the dark sandstone escarpment, its
# beds jointed, talus heaped at its foot, dying away into the sand before the edge.
# Run: blender -b --factory-startup -P lakes-of-ounianga.py -- lakes-of-ounianga-1024.png 1024 lakes-of-ounianga.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise

setup(base=False)
rng = random.Random(1907)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def st(x, y):
    """Across the picture (s) and back from the camera (d), in tile units."""
    return x * 0.848 - y * 0.53, x * 0.53 + y * 0.848


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


# ------------------------------------------------------------------ the lakes: (middle s, d; half-length, half-width; angle from s; depth; level; deep and shallow colours; reeds)
LAKES = [(0.12, -0.38, 0.78, 0.36, 8.0, 0.05, 0.005, '#163f7a', '#3f8fb0', False),    # the great deep-blue lake, salt round its shore
         (-0.78, 0.30, 0.36, 0.18, 62.0, 0.03, 0.008, '#1f6b55', '#5aa07a', True),    # the narrow lakes between the dunes, half-covered in reeds
         (0.70, 0.36, 0.28, 0.16, 50.0, 0.03, 0.007, '#1f7f86', '#5cc0b5', True),
         (-0.12, 0.62, 0.17, 0.11, 40.0, 0.025, 0.009, '#1d4f63', '#4f8f95', False)]  # and a small dark one


def lake_q(k, s, d):
    """How far out from lake k: below 1 in it, 1 on its shore, its outline wandering."""
    cs, cd, hl, hw, ang, *_ = LAKES[k]
    a = math.radians(ang)
    u = (s - cs) * math.cos(a) + (d - cd) * math.sin(a)
    v = -(s - cs) * math.sin(a) + (d - cd) * math.cos(a)
    q = math.hypot(u / hl, v / hw)
    if q > 1.7:
        return q                                                     # far off: the wandering outline cannot reach here
    return q + 0.1 * nz(s * 3.0, d * 3.0, 1.7 + k) + 0.035 * nz(s * 9.0, d * 9.0, 2.3 + k)


def reed_mat(k, s, d, q):
    """1 where a floating mat of reeds lies on lake k, 0 on open water: mats along its shores and in drifts."""
    return smooth((nz(s * 7.0, d * 7.0, 4.1 + k) + 0.25 - 0.55 * (1.0 - q)) / 0.12)


def dunes(s, d):
    """The desert between the lakes: long sharp-crested ridges along the wind, NE to SW, wandering and
    rising and falling along their length."""
    a = math.radians(56.0)
    c = -s * math.sin(a) + d * math.cos(a) + 0.08 * nz(s * 1.2, d * 1.2, 3.3)
    along = s * math.cos(a) + d * math.sin(a)
    ridge = (1.0 - abs(math.sin(math.pi * c / 0.3))) ** 1.8
    return (0.028 + 0.012 * nz(s * 1.6, d * 1.6, 2.0) + (0.05 + 0.025 * nz(along * 2.0, c, 3.8)) * ridge
            + 0.004 * nz(s * 14.0, d * 14.0, 5.1))


def ground_sd(s, d):
    z = dunes(s, d)
    for k, (cs, cd, hl, hw, ang, depth, wl, deep, shallow, reeds) in enumerate(LAKES):
        q = lake_q(k, s, d)
        if q < 1.0:
            p = wl - depth * smooth((1.0 - q) / 0.35)
            if reeds:
                p = max(p, wl + 0.003 - 0.03 * (1.0 - reed_mat(k, s, d, q)))    # the reed mats, just afloat
        else:
            p = wl + 0.2 * (q - 1.0)
        z = min(z, p)
    return z


KINDS = ['sand', 'sand2', 'bed', 'salt', 'damp', 'reed', 'rock']
MATS = [material('ouSand', '#d99a5e', 0.95, vary='#cd8c52', vary_scale=4.0, bump=0.25, bump_scale=110.0),
        material('ouSand2', '#e0a86d', 0.95, vary='#d69a5e', vary_scale=4.0, bump=0.25, bump_scale=110.0),
        material('ouBed', '#3d4a44', 0.9),
        material('ouSalt', '#efe9dc', 0.8, vary='#e2dccd', vary_scale=30.0, bump=0.2, bump_scale=300.0),
        material('ouDamp', '#b98a5f', 0.85, vary='#ad7f56', vary_scale=20.0),
        material('ouReed', '#5b7a30', 0.9, vary='#4e6b29', vary_scale=40.0, bump=0.5, bump_scale=400.0),
        scenery_rock('ouRock', '#6b4632', '#5a3a29', scale=0.1, bump=0.6)]


def pick_sd(z, s, d):
    for k, L in enumerate(LAKES):
        q = lake_q(k, s, d)
        wl = L[6]
        if q < 1.0 and z < wl - 0.0005:
            return KINDS.index('bed')
        if q < 1.0 and L[9]:
            return KINDS.index('reed')
        if k == 0 and q < 1.09 + 0.03 * nz(s * 12.0, d * 12.0, 6.6) and z < wl + 0.016:
            return KINDS.index('salt')
        if q < 1.05 and z < wl + 0.01:
            return KINDS.index('damp')
    if z > 0.125 + 0.01 * nz(s * 8.0, d * 8.0, 7.7):
        return KINDS.index('rock')                                   # the plateau behind the escarpment
    return KINDS.index('sand2') if nz(s * 2.2, d * 2.2, 8.8) > 0.12 else KINDS.index('sand')


class Desert(Land):
    """scenery.py's Land in the desert's own colours: the escarpment's pick first, then the sand's."""

    def pick(self, z, nzv, x, y):
        for f in reversed(self.feats):
            i = f.pick(z, nzv, x, y)
            if i is not None:
                return i
        return pick_sd(z, *st(x, y))


land = Desert(base=lambda x, y: ground_sd(*st(x, y)))
land.mats = list(MATS)
# the dark sandstone escarpment at the back, its face to the lakes, dying away before the edge
cliff(land, [xy(s, d) for s, d in ((-1.15, 0.8), (-0.6, 0.93), (0.0, 0.99), (0.55, 0.9), (1.05, 0.72))], height=0.17, seed=19,
      colours=('#6e4934', '#7d5539', '#5f3f2d', '#8a6043'), talus='#87603f', fade=0.3, back=0.5)
land.build()


# ------------------------------------------------------------------ the lakes' water, deep in the middle and paling to the shallows
def lake_water(k):
    cs, cd, hl, hw, ang, depth, wl, deep, shallow, reeds = LAKES[k]
    ns, fr = 180, (0.3, 0.55, 0.75, 0.86, 0.93, 1.0)
    edge = []
    for j in range(ns):
        t = 2 * math.pi * j / ns
        r = 0.0
        while r < 2.0 * hl and lake_q(k, cs + r * math.cos(t), cd + r * math.sin(t)) < 1.1:
            r += 0.004
        edge.append(r)
    bm = bmesh.new()
    col = bm.loops.layers.color.new('col')
    cd_, cs_ = hexrgb(deep), hexrgb(shallow)

    def tone(f):
        m = smooth((f - 0.5) / 0.42)
        return tuple(a + (b - a) * m for a, b in zip(cd_, cs_)) + (1.0,)

    centre = bm.verts.new((*xy(cs, cd), G + wl))
    rings = [[bm.verts.new((*xy(cs + f * edge[j] * math.cos(2 * math.pi * j / ns), cd + f * edge[j] * math.sin(2 * math.pi * j / ns)), G + wl))
              for j in range(ns)] for f in fr]
    faces = []
    for j in range(ns):
        faces.append((bm.faces.new((centre, rings[0][j], rings[0][(j + 1) % ns])), (0.0, fr[0], fr[0])))
    for i in range(len(fr) - 1):
        for j in range(ns):
            faces.append((bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % ns], rings[i][(j + 1) % ns])), (fr[i], fr[i + 1], fr[i + 1], fr[i])))
    for f, fs in faces:
        for loop, fv in zip(f.loops, fs):
            loop[col] = tone(fv)
    mat = material(f'ouLake{k}', deep, 0.07, bump=0.03, bump_scale=60.0, coat=0.6)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    at = n.new('ShaderNodeAttribute')
    at.attribute_name = 'col'
    l.new(at.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    finish(f'ouLake{k}', bm, mat, smooth_sides=False)


for k in range(len(LAKES)):
    lake_water(k)

# ------------------------------------------------------------------ the reeds on their mats, and sedges along the shores
reed_lakes = [k for k, L in enumerate(LAKES) if L[9]]


def on_mat(x, y):
    s, d = st(x, y)
    best = -1.0
    for k in reed_lakes:
        q = lake_q(k, s, d)
        if q < 0.98:
            best = max(best, reed_mat(k, s, d, q) - 0.7)
    return best


def on_shore(x, y):
    s, d = st(x, y)
    best = -1.0
    for k, L in enumerate(LAKES):
        q = lake_q(k, s, d)
        if 1.03 < q < 1.3 and land.z(x, y) < L[6] + 0.04:
            best = max(best, 0.15 - abs(q - 1.15))
    return best


grass_drifts(land, area=on_mat, size=0.022, density=1.6, cap=420, seed=12, colours=('#5d7f2e', '#6f8a36', '#4e6f28'))
grass_drifts(land, area=on_shore, size=0.02, density=1.2, cap=200, seed=13, colours=('#8a8f45', '#9c9550', '#6f7d38'))


# ------------------------------------------------------------------ date palm groves along the shores
def palm_spots():
    spots, groves = [], []
    for k, n in ((0, 6), (2, 2), (1, 1)):
        made = 0
        for _ in range(400):
            if made >= n:
                break
            cs, cd, hl, hw, *_ = LAKES[k]
            t = rng.uniform(0.0, 2 * math.pi)
            r = rng.uniform(0.8, 1.6) * max(hl, hw)
            s, d = cs + r * math.cos(t), cd + r * math.sin(t)
            if not 1.12 < lake_q(k, s, d) < 1.35 or (k == 0 and d < cd + 0.05):
                continue                                             # on the shore, and for the great lake its far side
            if any(math.hypot(s - gs, d - gd) < 0.25 for gs, gd in groves):
                continue
            groves.append((s, d))
            made += 1
    for gs, gd in groves:
        for _ in range(rng.randint(5, 8)):
            for _ in range(30):
                s, d = gs + rng.gauss(0.0, 0.055), gd + rng.gauss(0.0, 0.04)
                x, y = xy(s, d)
                if (all(lake_q(k, s, d) > 1.08 for k in range(len(LAKES))) and math.hypot(x, y) < PLINTH_R - 0.09
                        and all(math.hypot(x - ox, y - oy) > 0.022 for ox, oy, _ in spots)):
                    spots.append((x, y, rng.uniform(0.045, 0.07)))
                    break
    return spots


PALMS = palm_spots()
bm_tr, bm_fr, bm_dry = bmesh.new(), bmesh.new(), bmesh.new()
for k, (x, y, h) in enumerate(PALMS):
    z = land.ground(x, y, 0.006)
    lx, ly = rng.uniform(-0.008, 0.008), rng.uniform(-0.008, 0.008)
    tx, ty, tz = x + lx, y + ly, G + z + h
    ring = [(math.cos(2 * math.pi * j / 6), math.sin(2 * math.pi * j / 6)) for j in range(6)]
    add_prism(bm_tr, [bm_tr.verts.new((x + 0.0045 * a, y + 0.0045 * b, G + z - 0.004)) for a, b in ring],
              [bm_tr.verts.new((tx + 0.0032 * a, ty + 0.0032 * b, tz)) for a, b in ring])
    for bm, fronds in ((bm_fr, [(2 * math.pi * j / 14 + rng.uniform(-0.15, 0.15), (0.95, 0.45, -0.1)[j % 3] + rng.uniform(-0.12, 0.12), rng.uniform(0.022, 0.027))
                                for j in range(14)]),
                       (bm_dry, [(2 * math.pi * j / 6 + rng.uniform(-0.2, 0.2), -1.2, 0.014) for j in range(6)])):
        for a, e, L in fronds:
            ca, sa, ce, se = math.cos(a), math.sin(a), math.cos(e), math.sin(e)
            prev = None
            for i in range(9):
                t = i / 8
                cx, cy = tx + L * t * ce * ca, ty + L * t * ce * sa
                cz = tz - 0.001 + L * (t * se - 0.45 * t * t)
                w = 0.0042 * math.sin(math.pi * min(1.0, 0.15 + 0.9 * t))
                row = [bm.verts.new((cx - w * sa, cy + w * ca, cz + 0.2 * w)), bm.verts.new((cx, cy, cz)), bm.verts.new((cx + w * sa, cy - w * ca, cz + 0.2 * w))]
                if prev:
                    bm.faces.new((prev[0], row[0], row[1], prev[1]))
                    bm.faces.new((prev[1], row[1], row[2], prev[2]))
                prev = row
finish('ouPalmTrunks', bm_tr, material('ouTrunk', '#7a6248', 0.9, bump=0.6, bump_scale=900.0))
finish('ouPalmFronds', bm_fr, material('ouFrond', '#4f7a35', 0.8, vary='#5f8a3e', vary_scale=60.0), smooth_sides=False)
finish('ouPalmDry', bm_dry, material('ouDry', '#a08a5c', 0.9), smooth_sides=False)
print('PALMS', len(PALMS))
render('lakes-of-ounianga')
