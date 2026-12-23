# The Buddhas of Bamiyan in the high-quality look (hq.py, parts.py), laid out in metres: the long straight
# cliff on the valley's north side, its pale conglomerate face fluted by the rain into ribs and gullies and
# leaning a little back, its broken top edge notched by the deepest gullies and falling toward its two ends
# inside the tile, the plateau behind it falling away out of sight. Cut into the face, the two great niches, empty since the statues were blown up in 2001: the
# western one 55 m high under its round arch, the eastern one 38 m high, its sides leaning in under a
# rounder top, the rubble heaped on their floors. Round and between them the honeycomb of the monks'
# caves: doorways and arched cells at every level, rows of arched cells side by side at the foot and at
# the niches' heads, and the flights of steps cut up the face from one to the next. The scree along the
# cliff's foot, the dirt track along it, and the valley's fields in front, green and gold between their
# low banks, with a ditch, rows of poplars and a few willows; visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bamiyan.py -- bamiyan-1024.png 1024 bamiyan.blend [samples]
import os, sys, math, random, bisect
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.0215)
S = PL.S

CA, SA = math.cos(math.radians(32)), math.sin(math.radians(32))   # the camera's turn: u to the right, w away
CT, ST = math.cos(math.radians(10)), math.sin(math.radians(10))   # the site's own frame, turned from the picture's
B0 = 9.0                       # the cliff's foot line, facing the camera (b)
AE = 64.0                      # where the cliff's top has come down to the scree at each end (a), well inside the rim
BACK0, FALLB = B0 + 17.0, 24.0  # the plateau is level this far back, then falls away over this
ZV = 0.4                       # the valley floor at the cliff's foot
HC = 66.0                      # the plateau on top
ZB = ZV - 1.6                  # the face's foot, under the ground everywhere
APRON = 2.4                    # how high the scree climbs at the cliff's foot
LEAN = 0.05                    # how far the face leans back for each metre up
TRACK = (B0 - 15.0, B0 - 11.0)  # the dirt track along the cliff
rng = random.Random(5167)


# ------------------------------------------------------------------ where things are
def plan(u, w):
    return CA * u + SA * w, -SA * u + CA * w


def view(x, y):
    return CA * x - SA * y, SA * x + CA * y


def site(a, b):
    return plan(CT * a - ST * b, ST * a + CT * b)


def to_site(u, w):
    return CT * u + ST * w, -ST * u + CT * w


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ materials
def weather(mat, pale, tops):
    """A broad drift of tone, darker and paler; undersides darker; with `tops` the tops paler."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    src = base_.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    nor = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], nor.inputs['Vector'])

    def mix(kind, fac, a, b):
        m = n.new('ShaderNodeMix')
        m.data_type, m.blend_type = 'RGBA', kind
        if isinstance(fac, float):
            m.inputs['Factor'].default_value = fac
        else:
            l.new(fac, m.inputs['Factor'])
        for idx, v in ((6, a), (7, b)):
            if isinstance(v, tuple):
                m.inputs[idx].default_value = v
            else:
                l.new(v, m.inputs[idx])
        return m.outputs[2]

    def ranged(sock, a, b, lo, hi):
        r = n.new('ShaderNodeMapRange')
        r.clamp = True
        l.new(sock, r.inputs['Value'])
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = a, b
        r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = lo, hi
        return r.outputs['Result']

    drift = n.new('ShaderNodeTexNoise')
    l.new(geo.outputs['Position'], drift.inputs['Vector'])
    drift.inputs['Scale'].default_value = 1.0 / (9.0 * S)
    drift.inputs['Detail'].default_value = 2.0
    tone_ = mix('MIX', ranged(drift.outputs['Fac'], 0.36, 0.64, 0.0, 1.0), mix('MULTIPLY', 1.0, src, (0.82, 0.79, 0.75, 1.0)), mix('MIX', 0.22, src, lin(pale)))
    tone_ = mix('MULTIPLY', ranged(nor.outputs['Z'], -0.1, -0.8, 0.0, 1.0), tone_, (0.66, 0.63, 0.6, 1.0))
    if tops:
        tone_ = mix('MIX', ranged(nor.outputs['Z'], 0.6, 0.95, 0.0, 0.3), tone_, lin(pale))
    l.new(tone_, base_)


def darken(mat, fac, lo, hi, dark, amount):
    """Mixes `dark` into the colour as `fac` runs from lo to hi, at most `amount` of it."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    src = base_.links[0].from_socket
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(fac, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    l.new(src, m.inputs[6])
    m.inputs[7].default_value = lin(dark)
    l.new(m.outputs[2], base_)


def stains(mat, dark, amount, long_):
    """Soft patches where the rain has darkened the rock, `long_` times taller than wide."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (3.0 * S), 1.0 / (3.0 * S), 1.0 / (3.0 * long_ * S))
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nz.inputs['Detail'].default_value = 2.0
    darken(mat, nz.outputs['Fac'], 0.52, 0.68, dark, amount)


def bands(mat, period, dark, amount):
    """Broad level bands of darker rock, one bed over another, in colour only."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    wave = n.new('ShaderNodeTexWave')
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = math.pi / 10.0 / (period * S)
    wave.inputs['Distortion'].default_value = 3.0
    wave.inputs['Detail'].default_value = 2.0
    l.new(geo.outputs['Position'], wave.inputs['Vector'])
    darken(mat, wave.outputs['Fac'], 0.35, 0.8, dark, amount)


def layers(mat, period, strength):
    """The conglomerate's beds: faint level bands pressed into the rock, no lines drawn."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    geo = n.new('ShaderNodeNewGeometry')
    wave = n.new('ShaderNodeTexWave')
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = math.pi / 10.0 / (period * S)
    wave.inputs['Distortion'].default_value = 2.5
    l.new(geo.outputs['Position'], wave.inputs['Vector'])
    bn = n.new('ShaderNodeBump')
    bn.inputs['Strength'].default_value = strength
    bn.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bn.inputs['Height'])
    if bsdf.inputs['Normal'].links:
        l.new(bsdf.inputs['Normal'].links[0].from_socket, bn.inputs['Normal'])
    l.new(bn.outputs['Normal'], bsdf.inputs['Normal'])


M['bmCliff'] = cavity(material('bmCliff', '#b89e78', 0.93, vary='#a88e6c', vary_scale=7, bump=0.6, bump_scale=170), 0.05, 0.45)
layers(M['bmCliff'], 2.8, 0.2)
weather(M['bmCliff'], '#d0ba94', True)
stains(M['bmCliff'], '#7e6849', 0.3, 4.0)
bands(M['bmCliff'], 6.5, '#9c8463', 0.35)
M['bmNiche'] = cavity(material('bmNiche', '#9a8163', 0.94, vary='#8d765a', vary_scale=6, bump=0.7, bump_scale=150), 0.05, 0.45)
weather(M['bmNiche'], '#b39a78', False)
stains(M['bmNiche'], '#7d6850', 0.15, 2.0)
M['bmCave'] = material('bmCave', '#2a221c', 0.95)
M['bmReveal'] = material('bmReveal', '#76644f', 0.93, vary='#685744', vary_scale=20, bump=0.4, bump_scale=300)
M['bmTop'] = material('bmTop', '#b6a17a', 0.95, vary='#a6976c', vary_scale=10, bump=0.5, bump_scale=300)
M['bmSlope'] = material('bmSlope', '#ab916e', 0.95, vary='#9c8464', vary_scale=12, bump=0.6, bump_scale=250)
M['bmScree'] = material('bmScree', '#b09878', 0.95, vary='#9f8869', vary_scale=25, bump=0.7, bump_scale=500)
M['bmFloor'] = material('bmFloor', '#a99273', 0.95, vary='#9a8467', vary_scale=30, bump=0.6, bump_scale=500)
M['bmRubble'] = cavity(material('bmRubble', '#a88f6e', 0.9, vary='#977f60', vary_scale=10, bump=0.5, bump_scale=200), 0.04, 0.5)
M['bmGreen'] = material('bmGreen', '#7a9c45', 0.95, vary='#6f9140', vary_scale=22, bump=0.4, bump_scale=500)
M['bmGreen2'] = material('bmGreen2', '#5f8a3b', 0.95, vary='#567e35', vary_scale=22, bump=0.4, bump_scale=500)
M['bmClover'] = material('bmClover', '#90b255', 0.95, vary='#86a84e', vary_scale=22, bump=0.4, bump_scale=500)
M['bmGold'] = material('bmGold', '#cdae58', 0.95, vary='#c0a04f', vary_scale=22, bump=0.4, bump_scale=600)
M['bmFallow'] = material('bmFallow', '#9a7e5a', 0.95, vary='#8c7251', vary_scale=22, bump=0.6, bump_scale=600)
M['bmBund'] = material('bmBund', '#8d9c52', 0.95, vary='#7f8e4a', vary_scale=30, bump=0.5, bump_scale=500)
M['bmTrack'] = material('bmTrack', '#c6b28f', 0.95, vary='#b8a382', vary_scale=30, bump=0.4, bump_scale=500)
M['bmWater'] = material('bmWater', '#5b8c92', 0.08, vary='#679799', vary_scale=4, bump=0.05, bump_scale=40, coat=0.8)
M['bmSide1'] = material('bmSide1', '#8b7658', 0.95, vary='#7e6a4f', vary_scale=20, bump=0.4, bump_scale=300)
M['bmPoplar'] = material('bmPoplar', '#5f8d36', 0.9, vary='#557f30', vary_scale=8)
M['bmPoplar2'] = material('bmPoplar2', '#7c9f40', 0.9, vary='#70913a', vary_scale=8)
M['bmPoplar3'] = material('bmPoplar3', '#a2ad4b', 0.9, vary='#949f44', vary_scale=8)
M['bmWillow'] = material('bmWillow', '#7d9e4f', 0.9, vary='#729247', vary_scale=8)


# ------------------------------------------------------------------ the openings in the face, s metres along it and z high
class Arch:
    """An opening cut into the face: straight sides, leaning in from w0 wide at the foot zb to w1 at the
    spring zs, under a round top `rise` high (or a flat one); d0 deep at the foot, d1 at the top."""

    def __init__(self, kind, ac, zb, w0, w1, zs, rise, d0, d1):
        self.kind, self.ac, self.zb, self.zs, self.rise, self.d0, self.d1 = kind, ac, zb, zs, rise, d0, d1
        self.h0, self.h1 = 0.5 * w0, 0.5 * w1
        self.a0, self.a1 = ac - max(self.h0, self.h1), ac + max(self.h0, self.h1)
        self.z0, self.z1 = zb, zs + rise
        self.keys = [self.a0, self.a1] if kind == 'niche' else []
        self.dark = d0 > 1.5                                        # a cell deep enough to be dark inside; a shallow one is an alcove

    def hw(self, z):
        """Half the opening's width at height z."""
        if z <= self.zs:
            return self.h0 + (self.h1 - self.h0) * (z - self.zb) / (self.zs - self.zb)
        if z >= self.z1:
            return 0.0
        t = (z - self.zs) / self.rise
        return self.h1 * math.sqrt(1.0 - t * t)

    def inside(self, a, z):
        return self.zb < z < self.z1 and abs(a - self.ac) < self.hw(z)

    def zlo(self, a):
        return self.zb

    def zhi(self, a):
        x = abs(a - self.ac)
        if x > self.h1:                                             # beside the top, under a side leaning in
            return self.zb + (self.zs - self.zb) * (self.h0 - x) / (self.h0 - self.h1)
        if self.rise <= 0:
            return self.zs
        return self.zs + self.rise * math.sqrt(1.0 - (x / self.h1) ** 2)

    def alo(self, z):
        return self.ac - self.hw(z)

    def ahi(self, z):
        return self.ac + self.hw(z)

    def depth(self, a, z):
        d = self.d0 + (self.d1 - self.d0) * smooth((z - self.zb) / (self.z1 - self.zb))
        if self.kind == 'niche':                                    # the back wall left rough where the statue was broken off it
            d += 0.3 * math.sin(a * 0.37 + 1.2) * math.sin(z * 0.19 + 0.4)
        return d


class Stair:
    """A flight of steps cut into the face from (a, z), `run` metres to the right (sense 1) or left (-1),
    rising `rise`: a sloping slot 1.5 m into the rock, `h` high, the steps standing in it (steps())."""
    kind = 'stair'

    def __init__(self, a, z, run, rise, sense, h=2.4):
        self.a_, self.z_, self.run, self.rise, self.sense, self.h = a, z, run, rise, sense, h
        self.n = max(2, round(rise / 0.6))
        self.a0, self.a1 = min(a, a + sense * run), max(a, a + sense * run)
        self.z0, self.z1 = z, z + rise + h
        self.keys = []

    def t(self, a):
        return min(1.0, max(0.0, (a - self.a_) * self.sense / self.run))

    def zlo(self, a):
        return self.z_ + self.rise * self.t(a)

    def steps(self):
        """Each step: its ends along the face, its foot (down in the slot's floor) and its tread."""
        for k in range(self.n):
            e0, e1 = self.a_ + self.sense * self.run * k / self.n, self.a_ + self.sense * self.run * (k + 1) / self.n
            yield min(e0, e1), max(e0, e1), self.z_ + self.rise * k / self.n - 0.3, self.z_ + self.rise * (k + 1) / self.n

    def zhi(self, a):
        return self.z_ + self.h + self.rise * self.t(a)

    def inside(self, a, z):
        return self.a0 < a < self.a1 and self.zlo(a) < z < self.zhi(a)

    def alo(self, z):
        return self.a0

    def ahi(self, z):
        return self.a1

    def depth(self, a, z):
        return 1.5


def cliff_h(a):
    """The cliff's height along it: level over the middle; at each end it steps down to a lower shoulder,
    then tapers down to the scree well inside the rim (no sheer end)."""
    x = abs(a) + (1.5 if a < 0 else -1.0)
    return ZV + (HC - ZV) * (0.62 * smooth((AE - x) / 16.0) + 0.38 * smooth((49.0 - x) / 5.0)) - 1.5 * smooth((x - 49.0) / 4.0) * smooth((AE - x) / 3.0)


GULLIES = [(-52.5, 1.4, ZV), (-45.5, 1.5, ZV + 18.0), (-39.0, 1.3, ZV + 24.0), (-34.2, 1.0, ZV + 30.0), (-2.5, 1.2, ZV + 46.0),
           (6.0, 1.3, ZV + 46.0), (32.4, 1.0, ZV + 30.0), (38.5, 1.3, ZV + 22.0), (45.0, 1.5, ZV + 16.0), (52.0, 1.4, ZV)]   # (s, width, from how high)


def gully(s, z):
    """How far the deep gullies the rain has cut down the face take it back here."""
    return sum(math.exp(-((s - g) / w) ** 2) * smooth((z - z0) / 4.0) for g, w, z0 in GULLIES if abs(s - g) < 3.0 * w)


NICHES = [Arch('niche', -19.5, ZB, 22.0, 22.0, ZV + 44.0, 11.0, 9.0, 5.0),    # the western, the larger
          Arch('niche', 20.5, ZB, 16.0, 13.0, ZV + 31.5, 6.5, 7.0, 4.0)]    # the eastern
FEATS = list(NICHES)


def free(a0, a1, z0, z1):
    """Whether an opening fits here: well under the brow, clear of the gullies and the other openings."""
    if abs(a0) > 55.0 or abs(a1) > 55.0 or z0 < ZV + APRON + 0.4 or z1 > min(cliff_h(a0), cliff_h(a1)) - 8.0:
        return False
    if any(abs(0.5 * (a0 + a1) - g) < 0.5 * (a1 - a0) + 1.3 * w and z1 > z0g - 2.0 for g, w, z0g in GULLIES):
        return False
    for f in FEATS:
        g = 1.8 if f.kind == 'niche' else 0.95
        if a1 + g > f.a0 and a0 - g < f.a1 and z1 + g > f.z0 and z0 - g < f.z1:
            return False
    return True


def add(f):
    if free(f.a0, f.a1, f.z0, f.z1):
        FEATS.append(f)


def cell(a, zb, w, h, rise, depth=2.4):
    add(Arch('cell', a, zb, w, w, zb + h, rise, depth, depth))


def arcade(a, zb, n, w, h, gap=1.0):
    """A row of arched cells side by side, the rock between them left as piers."""
    for k in range(n):
        cell(a + k * (w + gap) + 0.5 * w, zb, w, h, 0.5 * w)


arcade(-6.2, ZV + 2.9, 5, 2.2, 2.4)                                 # at the foot between the niches
add(Stair(-6.5, ZV + 8.0, 8.0, 6.0, 1))
cell(3.5, ZV + 13.6, 2.0, 2.0, 1.0)
add(Stair(10.5, ZV + 18.0, 7.5, 5.5, -1))
cell(1.0, ZV + 23.3, 2.0, 2.0, 1.0)
arcade(3.0, ZV + 27.4, 3, 1.8, 1.9, 0.95)                           # at the eastern niche's head
add(Stair(-6.5, ZV + 30.0, 7.5, 6.0, 1))
arcade(-6.6, ZV + 39.5, 4, 2.0, 2.0)                                # at the western niche's head
arcade(30.9, ZV + 3.0, 2, 1.6, 2.2, 0.95)
tries = 0
while sum(1 for f in FEATS if f.kind == 'cell') < 135 and tries < 12000:
    tries += 1
    a = rng.uniform(-55.0, 55.0)
    near = min(abs(a - n.ac) - n.h0 for n in NICHES)
    if rng.random() > 0.4 + 0.6 * math.exp(-max(0.0, near) / 8.0):
        continue
    zb = ZV + APRON + 0.5 + 46.0 * rng.random() ** 1.5
    roll = rng.random()
    if roll < 0.55:                                                 # a doorway under a low rounded head, cut by hand; some only alcoves
        w = rng.uniform(1.2, 2.2)
        cell(a, zb, w, rng.uniform(1.7, 2.5), w * rng.uniform(0.18, 0.32), 0.9 if rng.random() < 0.3 else 2.4)
    elif roll < 0.8:                                                # an arched cell
        w = rng.uniform(1.6, 2.8)
        cell(a, zb, w, rng.uniform(1.5, 2.2), 0.5 * w * rng.uniform(0.7, 1.0))
    elif roll < 0.92:                                               # a wide low cave, its front fallen away
        w = rng.uniform(3.0, 4.4)
        cell(a, zb, w, rng.uniform(1.5, 2.1), w * rng.uniform(0.15, 0.22), 3.0)
    elif zb < ZV + 14.0:                                            # a larger shrine near the foot
        w = rng.uniform(3.4, 4.8)
        cell(a, zb, w, rng.uniform(3.0, 4.2), 0.5 * w, 3.2)


# ------------------------------------------------------------------ the cliff's height, how far back things are, the face's relief
def deep(s):
    """How far behind the foot line the ground stays low, under the face and inside its openings, before it
    rises into the plateau."""
    k = max(smooth((s - n.a0 + 2.5) / 1.5) * smooth((n.a1 + 2.5 - s) / 1.5) for n in NICHES)
    return 9.6 + 4.4 * k


def b_rim(a):
    return math.sqrt(max(0.0, PL.reach ** 2 - a * a))


def mesa(a, b):
    """The plateau's top: level, with a few low swells, stepping down toward the cliff's ends and falling away behind it,
    down to the valley well inside the rim."""
    w = (cliff_h(a) - ZV) / (HC - ZV) * smooth((BACK0 + FALLB - b) / FALLB) * smooth((b_rim(a) - 8.0 - b) / 16.0)
    swell = 1.2 * math.sin(a / 7.3 + 1.0) * math.cos(b / 6.1) + 0.8 * math.sin(a / 3.1 + b / 4.3 + 2.0) + 0.35 * math.sin(a / 1.7 - b / 2.3)
    return ZV + (HC - ZV + swell) * w


def lean(z):
    return LEAN * max(0.0, z - ZV)


def base(s):
    """How far the face stands out of its straight line, wandering slowly along it."""
    return 1.1 * math.sin(s / 13.0 + 0.6) + 0.5 * math.sin(s / 5.1 + 2.2)


def flutes(s, z):
    """The rain's fluting: sharp ribs between broad rounded gullies running down the face, wandering a little."""
    w = s + 1.6 * math.sin(z / 10.0 + s / 21.0) + 0.6 * math.sin(z / 3.7 + s / 5.0)
    f1 = 1.0 - abs(math.sin(math.pi * w / 6.2))
    f2 = 1.0 - abs(math.sin(math.pi * (w + 0.9) / 2.1))
    return smooth((z - ZV - 2.0) / 10.0) * (1.6 * f1 ** 1.7 + 0.4 * f2 ** 1.4) * (0.7 + 0.3 * math.sin(s / 6.7 + z / 11.0))


def calm(s, z, near):
    """How much of the fluting the face keeps here: none round the niches, whose frames were cut smooth, a
    little less round the caves."""
    k = 1.0
    for f in near:
        dx = max(f.a0 - s, s - f.a1, 0.0)
        dz = max(f.z0 - z, z - f.z1, 0.0)
        lo, reach_ = (0.0, 4.0) if f.kind == 'niche' else (0.6, 1.5)
        k = min(k, lo + (1.0 - lo) * smooth(math.hypot(dx, dz) / reach_))
    return k


# ------------------------------------------------------------------ the valley: fields in rows across it, the track, the scree at the cliff's foot
ROWB = [TRACK[0], TRACK[1]]
while ROWB[0] > -PL.reach - 3.0:
    ROWB.insert(0, ROWB[0] - rng.uniform(9.5, 12.5))
while ROWB[-1] < PL.reach + 3.0:
    ROWB.append(ROWB[-1] + rng.uniform(9.5, 12.5))
IT = ROWB.index(TRACK[1])                                           # the track's row
DITCH = IT - 3                                                      # the boundary the ditch runs along
LEVEL = [ZV + 0.18 * (i - IT) for i in range(len(ROWB) + 1)]        # each row a step lower toward the front
COLB, CROP = [], []
for i in range(len(ROWB) + 1):
    c = [-PL.reach - 25.0 + rng.uniform(0.0, 14.0)]
    while c[-1] < PL.reach + 3.0:
        c.append(c[-1] + rng.uniform(10.0, 18.0))
    COLB.append(c)
    CROP.append([rng.choice((0, 0, 1, 1, 2, 3, 4)) for _ in range(len(c) + 1)])


def scree(a, b):
    return 0.18 * math.sin(a / 2.3 + b / 1.7) * math.sin(b / 3.1 - a / 4.4) + 0.1 * math.sin(a / 0.9 + b / 1.3)


def field(a, b):
    """The valley floor's height and material: the track, or a field, its bank or the ditch."""
    if TRACK[0] <= b <= TRACK[1]:
        return ZV - 0.06 + 0.03 * math.sin(a / 1.7), 6
    bw = b + 0.5 * math.sin(a / 8.3 + 1.7) * smooth((min(abs(b - TRACK[0]), abs(b - TRACK[1])) - 1.0) / 4.0)
    i = bisect.bisect(ROWB, bw)
    lo, hi = ROWB[i - 1], ROWB[i]
    cols = COLB[i]
    aw = a + 0.5 * math.sin(b / 6.9 + i)
    j = bisect.bisect(cols, aw)
    level = LEVEL[i]
    if (i - 1 == DITCH and bw - lo < 0.6) or (i == DITCH and hi - bw < 0.6):
        d = min(bw - lo, hi - bw)
        return level - 0.35 * (1.0 - (d / 0.6) ** 2), 9
    d = min(bw - lo, hi - bw, aw - cols[j - 1], cols[j] - aw)
    if d < 0.45:
        return level + 0.22 * (1.0 - (d / 0.45) ** 2), 5
    return level + 0.03 * math.sin(a * 2.1 + b * 0.7), CROP[i][j]


def valley(a, b, q):
    apron = APRON * smooth((AE + 2.0 - abs(a)) / 10.0)              # the scree dies away past the cliff's ends
    if q > -0.5:                                                    # the niches' floors (and the ground hidden under the face)
        return ZV + apron + scree(a, b), 10
    z, mat = field(a, b)
    if q > -11.0:
        up = ZV + apron * smooth((q + 11.0) / 11.0) ** 1.4 + scree(a, b) * smooth((q + 11.0) / 4.0)
        if up > z:
            return up, 7
    return z, mat


def ground(a, b):
    """The ground's height (metres) and material at (a, b)."""
    q = b - B0
    z, mat = valley(a, b, q)
    qs = deep(a)
    if q <= qs:
        return z, mat
    return z + (mesa(a, b) - z) * smooth((q - qs) / 1.5), 8


def pick(z, nz, x, y):
    mat = ground(*to_site(*view(x / S, y / S)))[1]
    return 12 if mat == 8 and nz < 0.75 else mat


def side(z, x, y):
    """The rounded edge in the top's own paint, the cut below it one even face of soil."""
    return pick(z, 1.0, x, y) if math.hypot(x, y) < PLINTH_R - 1e-4 else 11


ground_tile(lambda x, y: ground(*to_site(*view(x / S, y / S)))[0] * S,
            [M['bmGreen'], M['bmGreen2'], M['bmClover'], M['bmGold'], M['bmFallow'], M['bmBund'], M['bmTrack'], M['bmScree'], M['bmTop'],
             M['bmWater'], M['bmFloor'], M['bmSide1'], M['bmSlope']], pick, rings=320, segs=960, side=side)
K = Kit(PL)


# ------------------------------------------------------------------ the cliff: one face along the line, its openings cut into it, its top running back over the plateau
def brow(s):
    """The cliff's top edge: the plateau's level, notched where the deepest gullies break through it."""
    return mesa(s, B0 + 5.0) - 2.6 * gully(s, HC)


def face_end():
    """How far along the face runs each way: until its top has come down to the scree."""
    s = 0.0
    while brow(s) > ZV + APRON * smooth((AE + 2.0 - s) / 10.0) + 0.3 or brow(-s) > ZV + APRON * smooth((AE + 2.0 - s) / 10.0) + 0.3:
        s += 0.25
    return s


DS = 0.3                                                            # the face's grid, metres
ZMAX = HC + 3.0
ROWZ = [ZB + DS * k for k in range(math.ceil((ZMAX - ZB) / DS) + 1)]
NR = len(ROWZ)
HOLD = max(f.z1 for f in FEATS) + 1.5                               # rows up to here stay level; those above follow the brow
S_END = face_end()
KEYS = sorted(k for f in FEATS for k in f.keys)                     # the niches' sides and the steps' risers, drawn crisp
n = round(2.0 * S_END / DS)
COLS = sorted([k + e for k in KEYS for e in (-0.02, 0.02)] +
              [g for g in (-S_END + 2.0 * S_END * i / n for i in range(n + 1)) if min(abs(g - k) for k in KEYS) > 0.1])
NC = len(COLS)
ZS, CLS, NEAR, TOPS = [], [], [], []
for s in COLS:
    top = brow(s)
    hold = min(HOLD, ZB + 0.6 * (top - ZB))
    zs = [z if z <= hold else hold + (z - hold) * (top - hold) / (ZMAX - hold) for z in ROWZ]
    here = [i for i, f in enumerate(FEATS) if f.a0 < s < f.a1]
    CLS.append([next((i for i in here if FEATS[i].inside(s, z)), -1) for z in zs])
    ZS.append(zs)
    TOPS.append(top)
    NEAR.append([f for f in FEATS if f.a0 - 6.0 < s < f.a1 + 6.0])

STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))
EDGE = 0.01                                                         # how far either side of an opening's edge its points sit
verts = []
for j, s0 in enumerate(COLS):
    top = TOPS[j]
    fade = smooth((S_END - abs(s0)) / 5.0)
    for k, z0 in enumerate(ZS[j]):
        c = CLS[j][k]
        s, z = s0, z0
        vert, horiz = [], []
        for dj, dk in STEPS:                                        # a point next to an opening's edge moves onto it
            jj, kk = j + dj, k + dk
            if not (0 <= jj < NC and 0 <= kk < NR):
                continue
            c2 = CLS[jj][kk]
            if c < 0 <= c2:                                         # outside, the opening beside it
                f, out = FEATS[c2], True
            elif c >= 0 and c2 != c:                                # inside, at the opening's edge
                f, out = FEATS[c], False
            else:
                continue
            low = (dj + dk > 0) == out                              # on the opening's lower or left edge
            e = -EDGE if low == out else EDGE                       # just outside it, or just inside
            if dk:
                v = (f.zlo(s0) if low else f.zhi(s0)) + e
                vert.append((abs(v - z0), v, low))
            else:
                v = (f.alo(z0) if low else f.ahi(z0)) + e
                horiz.append((abs(v - s0), v))
        if vert and horiz and min(vert)[2]:                         # a square corner at an opening's foot: onto both edges
            s, z = min(horiz)[1], min(vert)[1]
        elif vert and (not horiz or min(vert)[0] <= min(horiz)[0]):  # otherwise onto the nearer edge, so a curve stays smooth
            z = min(vert)[1]
        elif horiz:
            s = min(horiz)[1]
        if c >= 0:
            d = lean(z) - base(s) + FEATS[c].depth(s, z)
        else:
            d = lean(z) - (base(s) + flutes(s, z) * calm(s, z, NEAR[j])) * fade + 2.0 * gully(s, z) + 2.2 * smooth((z - top + 3.2) / 3.2) ** 1.5
        verts.append(PL.p(*site(s, B0 + d), z))
    qt = lean(top) + 2.2 - base(s0) * fade                          # the top: back over the plateau, then down under it
    qr = deep(s0) + 2.5
    for i in (1, 2, 3):
        b = B0 + qt + (qr - qt) * i / 3
        verts.append(PL.p(*site(s0, b), mesa(s0, b) - 0.02))
    b = B0 + qr + 0.5
    verts.append(PL.p(*site(s0, b), mesa(s0, b) - 0.6))
    verts.append(PL.p(*site(s0, b), ZB))


def quad_mat(cs):
    """0 the face, 1 a niche, 2 a cell's dark inside, 3 the top, 4 the cut rock of a cell's sides or a stair's back."""
    fs = [c for c in cs if c >= 0]
    if not fs:
        return 0
    if any(FEATS[c].kind == 'niche' for c in fs):
        return 1
    inner = len(fs) == len(cs) and len(set(fs)) == 1
    if FEATS[fs[0]].kind == 'stair':
        return 4 if inner else 0
    return 2 if inner and FEATS[fs[0]].dark else 4


STRIDE = NR + 5
faces, fmat, tops = [], [], []
for j in range(NC - 1):
    for k in range(STRIDE - 1):
        i0 = j * STRIDE + k
        q = (i0, i0 + STRIDE, i0 + STRIDE + 1, i0 + 1)
        if k >= NR - 1:
            tops.append(len(faces))
            faces.append(q)
            fmat.append(3)
            continue
        cs = (CLS[j][k], CLS[j + 1][k], CLS[j + 1][k + 1], CLS[j][k + 1])
        ins = [c >= 0 for c in cs]
        if sum(ins) in (1, 3):                                      # one corner across an opening's edge: split the quad along the edge
            o = ins.index(sum(ins) == 1)
            for t in ((o - 1, o, (o + 1) % 4), ((o + 1) % 4, (o + 2) % 4, o - 1)):
                faces.append(tuple(q[i] for i in t))
                fmat.append(quad_mat(tuple(cs[i] for i in t)))
        else:
            faces.append(q)
            fmat.append(quad_mat(cs))
me = bpy.data.meshes.new('bmCliff')
me.from_pydata(verts, [], faces)
me.polygons.foreach_set('material_index', fmat)
me.polygons.foreach_set('use_smooth', [True] * len(faces))
for i in tops:                                                      # the top's steep parts in rock
    if me.polygons[i].normal.z < 0.6:
        me.polygons[i].material_index = 0
for m in (M['bmCliff'], M['bmNiche'], M['bmCave'], M['bmTop'], M['bmReveal']):
    me.materials.append(m)
me.set_sharp_from_angle(angle=math.radians(35))
bpy.context.scene.collection.objects.link(bpy.data.objects.new('bmCliff', me))

bm = bmesh.new()                                                    # the steps standing in the stairs' slots
for f in FEATS:
    if f.kind == 'stair':
        for e0, e1, zb, zt in f.steps():
            am, zm = 0.5 * (e0 + e1), 0.5 * (zb + zt)
            qf, qb = lean(zm) - base(am) - 0.1, lean(zm) - base(am) + 1.8
            vs = [bm.verts.new(PL.p(*site(a, B0 + q), z)) for z in (zb, zt) for q in (qf, qb) for a in (e0, e1)]
            for quad in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                bm.faces.new([vs[i] for i in quad])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('bmSteps')
bm.to_mesh(me)
bm.free()
me.materials.append(M['bmCliff'])
bpy.context.scene.collection.objects.link(bpy.data.objects.new('bmSteps', me))

# ------------------------------------------------------------------ the statues' rubble on the niches' floors, fallen blocks along the foot
rocks = []
for nc in NICHES:
    zf = ZV + APRON
    for k in range(int(nc.h0 * 4.0)):
        a = nc.ac + rng.uniform(-0.85, 0.85) * nc.h0
        back = lean(zf) - base(a) + nc.depth(a, zf)
        r = rng.uniform(0.45, 1.4)
        q = back - 0.8 * r - 4.0 * rng.random() ** 1.5
        heap = (1.0 - abs(a - nc.ac) / nc.h0) * smooth((q - back + 4.5) / 3.0)
        rocks.append((PL.p(*site(a, B0 + q), zf + 0.3 * r + heap * rng.uniform(0.3, 1.4)), r * S, rng.uniform(0.6, 0.85)))
for k in range(26):
    a = rng.uniform(-50.0, 50.0)
    q = -rng.uniform(1.0, 7.0)
    r = rng.uniform(0.4, 1.1)
    rocks.append((PL.p(*site(a, B0 + q), ground(a, B0 + q)[0] + 0.25 * r), r * S, 0.7))
blob_cloud('bmRubble', M['bmRubble'], rocks, subdivisions=2)

# ------------------------------------------------------------------ poplars along the ditch and the field banks, willows along the track
crowns = {'bmPoplar': [], 'bmPoplar2': [], 'bmPoplar3': []}


def poplar(a, b, h, r):
    """A Lombardy poplar: a short trunk under a tall narrow crown of stacked leafy lobes."""
    if math.hypot(a, b) > PL.reach - r - 1.5:
        return
    p = PL.p(*site(a, b), ground(a, b)[0])
    cylinder(f'bmTrunk{sum(len(v) for v in crowns.values())}', M['trunk'], 0.16 * r * S, 0.3 * h * S, (p.x, p.y, p.z), segs=8, r2=0.1 * r * S)
    lobes = crowns[rng.choice(('bmPoplar', 'bmPoplar', 'bmPoplar2', 'bmPoplar2', 'bmPoplar3'))]
    for f, rr in ((0.24, 0.8), (0.37, 1.0), (0.5, 0.96), (0.63, 0.84), (0.76, 0.64), (0.87, 0.4)):
        lobes.append((Vector((p.x + rng.uniform(-0.12, 0.12) * r * S, p.y + rng.uniform(-0.12, 0.12) * r * S, p.z + f * h * S)), rr * r * S, 1.7))


def row_along(b_of, a0, a1, gaps=0.3):
    """Poplars every few metres along a line b_of(a) from a0 to a1, some missing."""
    a = a0 + rng.uniform(0.0, 2.0)
    while a < a1:
        if rng.random() > gaps:
            poplar(a, b_of(a), rng.uniform(12.0, 15.0), rng.uniform(1.25, 1.6))
        a += rng.uniform(3.4, 4.6)


def along_ditch(a):
    return ROWB[DITCH] - 0.5 * math.sin(a / 8.3 + 1.7) + 1.5


def along_bank(a):
    return ROWB[DITCH - 2] - 0.5 * math.sin(a / 8.3 + 1.7) - 1.2


for a0, a1 in ((-PL.reach, -34.0), (-22.0, -2.0), (14.0, 36.0), (44.0, PL.reach)):
    row_along(along_ditch, a0, a1)
for a0, a1 in ((-58.0, -30.0), (8.0, 30.0)):
    row_along(along_bank, a0, a1, 0.2)
for a0 in (-64.0, 63.0):
    b = TRACK[1] + 2.0 + rng.uniform(0.0, 1.0)
    while b < 20.0:
        poplar(a0 + rng.uniform(-0.4, 0.4), b, rng.uniform(11.5, 14.0), rng.uniform(1.25, 1.5))
        b += rng.uniform(3.6, 4.6)
for name, lobes in crowns.items():
    blob_cloud(name + 'Crowns', M[name], lobes, subdivisions=2)
for k, a in enumerate((-55.0, -38.0, -3.0, 14.0, 37.0, 54.0)):
    b = TRACK[0] - 1.8 - rng.uniform(0.0, 1.0)
    x, y = site(a, b)
    tree(f'bmWillow{k}', *PL.xy(x, y), h=rng.uniform(6.5, 7.5) * S, r=rng.uniform(2.3, 2.8) * S, mat='bmWillow', z=PL.p(x, y, ground(a, b)[0]).z)

# ------------------------------------------------------------------ visitors in the niches and along the track
spots = []
for nc, offs in ((NICHES[0], (-5.0, -1.0, 4.0)), (NICHES[1], (-3.0, 2.5))):
    for o in offs:
        a, b = nc.ac + o, B0 + rng.uniform(0.8, 2.6)
        spots.append((*site(a, b), ground(a, b)[0]))
for a in (-44.0, -14.0, 5.0, 27.0, 48.0):
    b = rng.uniform(TRACK[0] + 0.8, TRACK[1] - 0.8)
    spots.append((*site(a, b), ground(a, b)[0]))
K.people(spots, PL.people_scale(), seed=5167)
render('bamiyan')
