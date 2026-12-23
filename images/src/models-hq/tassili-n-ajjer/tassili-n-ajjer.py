# Tassili n'Ajjer in the high-quality look (hq.py, scenery.py): the sandstone plateau of the Algerian Sahara
# whose rock the wind and old rivers have cut into a forest of stone. Towers, pillars and mushroom rocks
# stand in clusters out of orange sand, dark with desert varnish at their tops, rust down their sides and
# paler at their sand-blasted feet, fluted down their faces and broken by uneven ledges; alleys of sand
# wind between them. At the left a great natural arch spans an alley on its two legs; at the back right
# a broad flat-topped butte; dunes drift against the rocks at the front right; a dry oued of pale gravel
# meanders across the sand; two of the ancient Saharan cypresses grow by it. Drawn in tile units.
# Run: blender -b --factory-startup -P tassili-n-ajjer.py -- tassili-n-ajjer-1024.png 1024 tassili-n-ajjer.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(190048)


def nz(x, y, s):
    return mnoise.noise(Vector((x, y, s)))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


# ------------------------------------------------------------------ the plan (tile units)
ARCH = ((-0.98, 0.02), (-0.42, 0.22))             # the arch's two feet
BUTTE = (0.78, 0.7, 0.36, 0.42)                   # the butte: centre, radius, height
OUED = [(-1.55, -0.62), (-1.0, -0.5), (-0.45, -0.72), (0.1, -0.58), (0.55, -0.8), (1.05, -0.62), (1.55, -0.78)]
CLUSTERS = [((-0.25, 0.78), 0.34, 9), ((0.15, 0.05), 0.3, 8), ((-0.95, 0.62), 0.26, 6), ((0.95, -0.15), 0.25, 6), ((-1.1, -0.65), 0.18, 3)]


def oued_d(x, y):
    w = 0.03 * nz(x * 3.0, y * 3.0, 1.7)
    return min(seg_d(x, y, *a, *b) for a, b in zip(OUED, OUED[1:])) + w


def dunes(x, y):
    """Sand drifts: low swells everywhere, two dunes heaped against the rocks at the front right, all down
    to the turf's height at the rim."""
    rim = 1.0 - sst(1.2, 1.42, math.hypot(x, y))
    swell = 0.012 * (1.0 + nz(x * 2.2, y * 2.2, 4.4))
    d1 = math.exp(-(((x - 0.62) * math.cos(0.5) + (y + 0.42) * math.sin(0.5)) / 0.32) ** 2 - ((-(x - 0.62) * math.sin(0.5) + (y + 0.42) * math.cos(0.5)) / 0.12) ** 2)
    d2 = math.exp(-(((x - 1.1) * math.cos(0.7) + (y - 0.25) * math.sin(0.7)) / 0.24) ** 2 - ((-(x - 1.1) * math.sin(0.7) + (y - 0.25) * math.cos(0.7)) / 0.1) ** 2)
    return (swell + 0.075 * d1 + 0.06 * d2) * rim * sst(0.02, 0.1, oued_d(x, y))


class Ground:
    """The sand's dressing: the dry oued's pale gravel, darker sand in the rocks' lee."""
    order = 0

    def __init__(self, land):
        self.i_oued = land.mat(material('taOued', '#cdb8a0', 0.95, vary='#bba58c', vary_scale=60.0, bump=0.5, bump_scale=700.0))
        self.i_lee = land.mat(material('taLee', '#b8703f', 0.95, vary='#c27a46', vary_scale=40.0, bump=0.3, bump_scale=500.0))

    def shape(self, x, y, z):
        return z - 0.006 * (1.0 - sst(0.03, 0.07, oued_d(x, y)))

    def pick(self, z, nzv, x, y):
        if oued_d(x, y) < 0.05:
            return self.i_oued
        if math.hypot(x, y) < 1.44 and nz(x * 3.5, y * 3.5, 8.8) > 0.25:
            return self.i_lee
        return None

    def clear(self, x, y, r):
        return oued_d(x, y) > r + 0.04

    def dress(self):
        pass


land = Land(base=dunes, grass=('#cf8a4e', '#d8965a'), earth='#b77a48')
land.add(Ground(land))
land.build(rings=320, segs=1000)

# ------------------------------------------------------------------ the rocks: one mesh, each vertex knowing how high up its rock it is
ROCK_BM = bmesh.new()
REL = []
SPOTS = []                                        # (x, y, r) of every rock, to keep the trees off them


def ring(cx, cy, z, rad, n, seed, zrel):
    out = []
    for k in range(n):
        th = 2 * math.pi * k / n
        c, s = math.cos(th), math.sin(th)
        R = rad(th, c, s)
        out.append(ROCK_BM.verts.new((cx + R * c, cy + R * s, z)))
        REL.append(zrel)
    return out


def rock(cx, cy, r, h, seed, kind='pillar'):
    """A rock tower: its plan lumpy, fluted down its faces by the joints, broken by ledges that wander
    round it (never even rings), its foot flared into the sand. kind: 'pillar', 'mushroom' (pinched waist
    under a wide cap) or 'butte' (broad and flat-topped)."""
    n = 40 if kind != 'butte' else 72
    rows = 22 if kind != 'butte' else 26
    z0 = G + land.ground(cx, cy, r) - 0.02
    flutes = rng.randint(5, 9) if kind != 'butte' else 15
    ph = rng.uniform(0, 6.28)

    def prof(u):
        if kind == 'mushroom':
            return 1.15 - 0.45 * math.sin(math.pi * min(1.0, u / 0.72)) + 0.5 * sst(0.62, 0.8, u) - 0.15 * sst(0.9, 1.0, u)
        if kind == 'butte':
            return 1.25 - 0.25 * sst(0.0, 0.25, u) - 0.04 * u
        return 1.2 - 0.2 * sst(0.0, 0.2, u) - 0.12 * u + 0.06 * math.sin(u * 7.0 + ph)

    allrows = []
    for i in range(rows + 1):
        u = i / rows
        z = z0 + h * u
        ledge = 0.05 * nz(u * 9.0 + seed, ph, seed * 0.37)

        def rad(th, c, s, u=u, ledge=ledge):
            lump = 1.0 + 0.16 * nz(c * 1.4 + seed, s * 1.4, u * 1.5) + 0.07 * nz(c * 3.0, s * 3.0 + seed, u * 3.0)
            flute = 0.07 * (1.0 - abs(math.sin(flutes * th / 2 + ph + 0.4 * nz(c, s, u * 2.0 + seed))) ** 0.5)
            edge = ledge * (0.5 + 0.5 * nz(c * 2.0, s * 2.0, seed + 5.0))
            return r * prof(u) * (lump - flute + edge)
        allrows.append(ring(cx, cy, z, rad, n, seed, u))
    for a, b in zip(allrows, allrows[1:]):
        for k in range(n):
            ROCK_BM.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    top = allrows[-1]                                  # the top: rounded over, a little uneven
    zt = top[0].co.z
    inner = []
    for f, dz in ((0.75, 0.035), (0.4, 0.05)):
        if kind == 'butte':
            dz *= 0.3
        row = []
        for v in top:
            x = cx + (v.co.x - cx) * f
            y = cy + (v.co.y - cy) * f
            row.append(ROCK_BM.verts.new((x, y, zt + dz * (1.0 + 0.5 * nz(x * 9.0, y * 9.0, seed)) * min(1.0, r / 0.08))))
            REL.append(1.0)
        inner.append(row)
    for a, b in zip([top] + inner, inner):
        for k in range(n):
            ROCK_BM.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    ROCK_BM.faces.new(inner[-1])
    SPOTS.append((cx, cy, r * 1.3))


def arch(a, b, h, thick, seed):
    """The natural arch: a rough band of rock bowed over the alley between its two feet, its section
    lumpy and thinning at the crown."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    px, py = -uy, ux
    n, m = 18, 34
    za, zb = G + land.ground(ax, ay, 0.05) - 0.03, G + land.ground(bx, by, 0.05) - 0.03
    def cz(t):
        return za + (zb - za) * t + h * max(0.0, math.sin(math.pi * t)) ** 0.7

    rows = []
    for i in range(m + 1):
        t = i / m
        cxx, cyy = ax + (bx - ax) * t, ay + (by - ay) * t
        zc = cz(t)
        w = thick * (1.35 - 0.55 * math.sin(math.pi * t)) * (1.0 + 0.12 * nz(t * 6.0, seed, 0.3))
        dep = thick * (1.7 - 0.6 * math.sin(math.pi * t))
        t0, t1 = max(0.0, t - 0.01), min(1.0, t + 0.01)
        dz = (cz(t1) - cz(t0)) / (t1 - t0)
        norm = math.hypot(dz, L)
        nxx, nzz = -dz / norm, L / norm               # the band's normal in its own plane
        row = []
        for k in range(n):
            ph = 2 * math.pi * k / n
            lump = 1.0 + 0.15 * nz(math.cos(ph) * 1.5 + t * 4.0, math.sin(ph) * 1.5, seed + 2.0)
            off_d = dep * 0.5 * math.cos(ph) * lump
            off_w = w * 0.5 * math.sin(ph) * lump
            x = cxx + px * off_d + ux * nxx * off_w
            y = cyy + py * off_d + uy * nxx * off_w
            row.append(ROCK_BM.verts.new((x, y, zc + nzz * off_w)))
            REL.append(0.35 + 0.65 * math.sin(math.pi * t) + 0.25 * max(0.0, math.sin(ph)))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(n):
            ROCK_BM.faces.new((r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]))
    SPOTS.append((ax, ay, 0.12))
    SPOTS.append((bx, by, 0.12))
    SPOTS.append(((ax + bx) / 2, (ay + by) / 2, 0.1))


arch(ARCH[0], ARCH[1], 0.42, 0.11, 3.0)
rock(ARCH[0][0] - 0.03, ARCH[0][1] - 0.02, 0.1, 0.3, 11, 'pillar')     # the arch's legs rise from two stumps
rock(ARCH[1][0] + 0.02, ARCH[1][1] + 0.02, 0.09, 0.26, 12, 'pillar')
rock(BUTTE[0], BUTTE[1], BUTTE[2], BUTTE[3], 13, 'butte')
placed = list(SPOTS)
seed = 20
for (gx, gy), spread, count in CLUSTERS:          # the stone forest: towers in clusters, alleys of sand between
    tries = 0
    made = 0
    while made < count and tries < 400:
        tries += 1
        a = rng.uniform(0, 2 * math.pi)
        d = spread * math.sqrt(rng.random())
        x, y = gx + d * math.cos(a), gy + d * math.sin(a)
        r = rng.uniform(0.045, 0.11) * (1.2 - 0.4 * d / spread)
        h = r * rng.uniform(2.2, 4.2) * (1.15 - 0.3 * d / spread)
        if math.hypot(x, y) + r * 1.6 > 1.36 or oued_d(x, y) < r + 0.07:
            continue
        if any(math.hypot(x - px, y - py) < 0.85 * (r * 1.3 + pr) for px, py, pr in placed):
            continue
        kind = 'mushroom' if rng.random() < 0.3 else 'pillar'
        seed += 1
        rock(x, y, r, h, seed, kind)
        placed.append((x, y, r * 1.3))
        made += 1
print('ROCKS', len(SPOTS))

# the rock's colour by how high up it is: the pale sand-blasted foot, rust sides, desert varnish dark at the top
ROCK = material('taRock', '#6a4330', 0.88, bump=0.6, bump_scale=180.0)
nt = ROCK.node_tree
n_, l_ = nt.nodes, nt.links
att = n_.new('ShaderNodeAttribute')
att.attribute_name = 'rel'
tex = n_.new('ShaderNodeTexNoise')
tex.inputs['Scale'].default_value = 14.0
tex.inputs['Detail'].default_value = 4.0
mix = n_.new('ShaderNodeMath')
mix.operation = 'MULTIPLY_ADD'
l_.new(tex.outputs['Fac'], mix.inputs[0])
mix.inputs[1].default_value = 0.3
l_.new(att.outputs['Fac'], mix.inputs[2])
rp = n_.new('ShaderNodeValToRGB')
els = rp.color_ramp.elements
els[0].position, els[0].color = 0.15, lin('#b07548')
els[1].position, els[1].color = 1.05, lin('#33251d')
els.new(0.42).color = lin('#7d4a2f')
els.new(0.75).color = lin('#553627')
l_.new(mix.outputs['Value'], rp.inputs['Fac'])
l_.new(rp.outputs['Color'], n_['Principled BSDF'].inputs['Base Color'])
ROCK = cavity(ROCK, 0.02, 0.45)
rock_ob = multi('taRocks', ROCK_BM, [ROCK])
rock_ob.data.attributes.new('rel', 'FLOAT', 'POINT')
rock_ob.data.attributes['rel'].data.foreach_set('value', REL)


# ------------------------------------------------------------------ the Saharan cypresses by the oued, and a few acacias
def avoid(x, y, r):
    return any(math.hypot(x - px, y - py) < pr + r + 0.03 for px, py, pr in placed)


TRUNK = material('taTrunk', '#5a4030', 0.85, vary='#4a3426', vary_scale=200.0)
CYP = material('taCypress', '#3f5a33', 0.85, vary='#34502c', vary_scale=150.0, bump=0.5, bump_scale=400.0)
ACA = material('taAcacia', '#6d7a3c', 0.85, vary='#5f6c34', vary_scale=150.0, bump=0.4, bump_scale=400.0)
crowns, acacias = [], []
for x, y, hh in ((-0.62, -0.46, 0.2), (0.34, -0.44, 0.16)):
    z = G + land.ground(x, y, 0.02)
    tube('taCypTrunk', TRUNK, [(x, y, z - 0.01), (x + 0.01, y, z + hh * 0.45), (x - 0.005, y + 0.01, z + hh * 0.8)], 0.012)
    for k in range(9):                            # a broad gnarled crown in lumps, never a cone
        t = k / 8
        a = rng.uniform(0, 6.28)
        rr = 0.045 * (1.0 - 0.55 * t) + rng.uniform(0.0, 0.01)
        crowns.append((Vector((x + 0.035 * (1 - t) * math.cos(a), y + 0.035 * (1 - t) * math.sin(a), z + hh * (0.4 + 0.6 * t))), rr, 0.85))
for x, y in ((-1.25, -0.22), (0.95, -0.95), (-0.15, -0.98), (1.2, 0.35)):
    if avoid(x, y, 0.06) or oued_d(x, y) < 0.06:
        continue
    z = G + land.ground(x, y, 0.02)
    tube('taAcTrunk', TRUNK, [(x, y, z - 0.01), (x + 0.012, y + 0.006, z + 0.06)], 0.007)
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
        acacias.append((Vector((x + 0.035 * math.cos(a), y + 0.035 * math.sin(a), z + 0.075)), 0.035, 0.35))
blob_cloud('taCypressCrowns', CYP, crowns, subdivisions=2)
blob_cloud('taAcaciaCrowns', ACA, acacias, subdivisions=2)

# dark stones fallen from the towers, only at their feet
stones = []
for px, py, pr in placed:
    for _ in range(rng.randint(2, 6)):
        a = rng.uniform(0, 6.28)
        d = pr * rng.uniform(0.9, 1.6)
        x, y = px + d * math.cos(a), py + d * math.sin(a)
        if math.hypot(x, y) > 1.4:
            continue
        r = rng.uniform(0.008, 0.02)
        stones.append((Vector((x, y, G + land.ground(x, y) + 0.3 * r)), r, 0.6))
blob_cloud('taStones', material('taStone', '#4a3226', 0.85, vary='#5a3c2c', vary_scale=200.0), stones, subdivisions=1)

render('tassili-n-ajjer')
