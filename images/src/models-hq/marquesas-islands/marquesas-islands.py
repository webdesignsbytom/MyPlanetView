# The Marquesas Islands in the high-quality look (hq.py, parts.py, scenery.py): Ua Pou, its basalt spires
# rising sheer over Hakahau and its bay. The spires: dark basalt needles, ribbed and gullied, their feet
# and ledges clothed in forest; the green ridges and headlands round the bay, dense tropical forest on them.
# The bay: deep blue water, a beach of black volcanic sand between rocky headlands, coconut palms along it,
# outrigger canoes drawn up on the sand. The village on its flat behind the beach: small houses with
# painted walls and tin roofs (rust-red, green, blue-grey) along a dirt road, the white church with its
# tower facing the sea; people. The water is cut clean and flat at the tile's edge.
# PARKED (24 Dec 2026): the final (marquesas-islands-parked.png) failed review because the four spires read as smooth
# cones at 160 px, even as slender pillars on green feet. For a later attempt: one long ridge from mountain(), with a
# large radius whose crest gets towers and notches (Ua Pou's spires rise from a ridge), not four separate peaks.
# Run: blender -b --factory-startup -P marquesas-islands.py -- marquesas-islands-1024.png 1024 marquesas-islands.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import hq
from mathutils import noise

setup(base=False)
rng = random.Random(1595)
PL = Plan(0.006, origin=(0.0, 0.0))
S = PL.S
SEA = -0.004                                   # the sea's surface, a hair under the turf's top (tile units)
ZV = 0.02                                      # the village's flat
R_EDGE = 1.495
SEABED = 0.055                                 # the bay's depth in its middle; it shelves up to just under the water at the rim


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def st(x, y):
    """Across the picture (s) and back from the camera (d)."""
    return x * 0.848 - y * 0.53, x * 0.53 + y * 0.848


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


def shore(s):
    """Where the beach meets the bay, d at s: the bay round in the middle, the headlands reaching out at the sides."""
    return -0.5 - 0.55 * min(abs(s) / 1.25, 1.3) ** 2 + 0.03 * nz(s * 3.0, 0.5, 2.0)


def in_village(s, e):
    return abs(s) < 0.92 and 0.065 <= e <= 0.42


def base(x, y):
    """The ground's height (tile units above G): the bay's floor, the beach, the village's flat, the hills."""
    s, d = st(x, y)
    e = d - shore(s)
    if e < 0.0:                                                           # the floor shelving down, then up to just under the water at the rim
        deep = (SEABED - 0.003) * smooth(-e / 0.3) * (1.0 - smooth((math.hypot(x, y) - (PLINTH_R - 0.09)) / 0.08))
        return SEA - 0.003 - max(deep, 0.006 * smooth(-e / 0.3))
    head = 0.10 * smooth((abs(s) - 0.9) / 0.5) * smooth(e / 0.45)          # the low green headlands either side of the bay
    if e < 0.065:                                                         # a flat strip of sand, then a short green bank up to the village
        return SEA + 0.0015 * smooth(e / 0.01) + (ZV - SEA - 0.0015) * smooth((e - 0.035) / 0.03) + head * (1.0 - smooth((math.hypot(x, y) - 1.12) / 0.3))
    if in_village(s, e):
        return ZV + head
    hill = 0.30 * smooth((e - 0.42) / 0.85) + 0.014 * nz(x * 3.0, y * 3.0, 1.1) * smooth((e - 0.42) / 0.2)
    ease = 1.0 - smooth((math.hypot(x, y) - 1.12) / 0.3)                   # the hills come down gently before the rim
    return ZV + (hill + head) * ease


# ------------------------------------------------------------------ materials
def water():
    """The bay: clear over the black sand by the beach, deepening to a strong Pacific blue."""
    mat = material('mqWater', '#d2eef2', 0.06, bump=0.08, bump_scale=60.0, transmission=1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf, out = n['Principled BSDF'], n['Material Output']
    bsdf.inputs['IOR'].default_value = 1.12
    clear = n.new('ShaderNodeBsdfTransparent')
    mix = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], mix.inputs['Fac'])
    l.new(bsdf.outputs['BSDF'], mix.inputs[1])
    l.new(clear.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    vol = n.new('ShaderNodeVolumeAbsorption')
    vol.inputs['Color'].default_value = lin('#2196d6')
    vol.inputs['Density'].default_value = 12.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The bay in section at the tile's edge: one matte blue; from within, the water going on; no shadow."""
    mat = material('mqWaterCut', '#1f5f8a', 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#1c5680')
    face = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'], face.inputs[0])
    l.new(bsdf.outputs[0], face.inputs[1])
    l.new(beyond.outputs[0], face.inputs[2])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(face.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


M['mqWater'] = water()
M['mqWaterCut'] = water_cut()
M['mqBeach'] = material('mqBeach', '#6b6157', 0.9, vary='#5e554c', vary_scale=30, bump=0.3, bump_scale=300)
M['mqBed'] = material('mqBed', '#a99c84', 0.9, vary='#9a8e77', vary_scale=20, bump=0.2, bump_scale=200)      # the bay's floor, lit enough that the water reads blue
M['mqShoreRock'] = material('mqShoreRock', '#3f3d3a', 0.9, vary='#4c4944', vary_scale=40, bump=0.6, bump_scale=120)
M['mqTrack'] = material('mqTrack', '#8d7356', 0.95, vary='#7f664b', vary_scale=40, bump=0.2, bump_scale=200)
M['mqWhite'] = material('mqWhite', '#f3f1ea', 0.8)
M['mqCream'] = material('mqCream', '#efe2c2', 0.8)
M['mqPink'] = material('mqPink', '#ecc3b0', 0.8)
M['mqMint'] = material('mqMint', '#bfe0c8', 0.8)
M['mqSky'] = material('mqSky', '#bcd6ea', 0.8)
M['mqTrim'] = material('mqTrim', '#5d7f96', 0.7)
M['mqGlass'] = material('mqGlass', '#2f3d4f', 0.3)
M['mqDoor'] = material('mqDoor', '#6a4a30', 0.7)
M['mqDark'] = material('mqDark', '#2b2c30', 0.9)
TINS = {'tinR': '#9e4a32', 'tinG': '#4f7a52', 'tinB': '#5d7488', 'tinW': '#b9bdbf'}
for key, col in TINS.items():
    M['mq' + key] = cavity(banded(material('mq' + key, col, 0.5, vary=col, vary_scale=40, metallic=0.3), 'X', 0.314 / (0.25 * S), strength=0.3), 0.02, 0.5)
M['mqRoof'] = cavity(banded(material('mqRoof', '#a8563a', 0.7, vary='#97492f', vary_scale=40), 'Z', 0.314 / (0.3 * S), strength=0.3), 0.02, 0.5)
M['mqPalm'] = material('mqPalm', '#4b7d36', 0.8, vary='#5a8c40', vary_scale=40)
M['mqCanoe'] = material('mqCanoe', '#d8d2c4', 0.6)
M['mqCanoeRed'] = material('mqCanoeRed', '#2f6f9e', 0.6)
M['mqWood'] = material('mqWood', '#7a5a3c', 0.8)
FOREST = ('#2c6a2a', '#3b7b30', '#26582a')

KINDS = ['beach', 'bed', 'rock', 'track']


class Isle(Land):
    """The ground as scenery.py's Land, with the bay's floor, the black beach, the shore's rocks and the
    village's road; the bay's floor wears the water's section down the tile's side."""

    def pick(self, z, nzv, x, y):
        for f in reversed(self.feats):
            i = f.pick(z, nzv, x, y)
            if i is not None:
                return i
        s, d = st(x, y)
        e = d - shore(s)
        if z < SEA - 0.0025:
            return self.i['bed']
        if math.hypot(x, y) > PLINTH_R - 0.03:            # grass at the rim, so the base's side is grass
            return 0
        if e < 0.025 and abs(s) > 0.9 + 0.06 * nz(s * 6.0, d * 6.0, 3.0):
            return self.i['rock']
        if e < 0.04:
            return self.i['beach']
        if abs(s) < 0.98 and abs(e - 0.152) < 0.011:
            return self.i['track']
        return 1 if nzv < 0.6 else 0

    def build(self, rings=360, segs=1100):
        self.ob = ground_tile(self.z, self.mats, self.pick, rings=rings, segs=segs, side_as={self.i['bed']: self.i['cut']})
        for f in self.feats:
            f.dress()
        return self.ob


land = Isle(base=base, grass=('#5f9a3c', '#69a443'), earth='#6d5a3f')
land.i = {k: land.mat(M[m]) for k, m in (('beach', 'mqBeach'), ('bed', 'mqBed'), ('rock', 'mqShoreRock'), ('track', 'mqTrack'), ('cut', 'mqWaterCut'))}
SPIRES = (((-0.30, 0.62), 0.30, 0.18, 0.13, 0.62, 5), ((0.22, 0.78), 0.31, 0.22, 0.13, 0.70, 8),
          ((0.66, 0.50), 0.24, 0.14, 0.11, 0.46, 11), ((-0.80, 0.40), 0.22, 0.12, 0.10, 0.38, 14))
for (cs, cd), rf, hf, rp, hp, sd in SPIRES:                           # each spire: a broad green-clad foot, a sheer basalt pillar on it
    mountain(land, xy(cs, cd), rf, hf, seed=sd + 100, snowline=0.25, ribs=8, rock=('#466a36', '#52763c'), snow='#5c8a3e', scree='#4f6d3a')
for (cs, cd), rf, hf, rp, hp, sd in SPIRES:
    mountain(land, xy(cs, cd), rp, hp, seed=sd, snowline=0.3, ribs=14, rock=('#4b4843', '#6a645a'), snow='#557f3a', scree='#4f6d3a')
land.build()


# ------------------------------------------------------------------ the bay's surface, level to the tile's edge and cut clean there
def sea():
    ns = 720
    bm = bmesh.new()
    out = []
    for k in range(ns):
        t = 2 * math.pi * k / ns
        wet = base((PLINTH_R - 0.012) * math.cos(t), (PLINTH_R - 0.012) * math.sin(t)) < SEA - 0.001
        out.append(R_EDGE if wet else PLINTH_R - 0.04)
    rings = [[bm.verts.new((f * out[k] * math.cos(2 * math.pi * k / ns), f * out[k] * math.sin(2 * math.pi * k / ns), G + SEA)) for k in range(ns)]
             for f in (0.25, 0.5, 0.75, 1.0)]
    centre = bm.verts.new((0.0, 0.0, G + SEA))
    for k in range(ns):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % ns]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(ns):
            bm.faces.new((a[k], b[k], b[(k + 1) % ns], a[(k + 1) % ns]))
    edge = rings[-1]
    foot = [bm.verts.new((out[k] * math.cos(2 * math.pi * k / ns), out[k] * math.sin(2 * math.pi * k / ns), G - hq.TURF)) for k in range(ns)]
    for k in range(ns):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % ns], edge[(k + 1) % ns])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('bay', bm, [M['mqWater'], M['mqWaterCut']], smooth=False)


sea()


# ------------------------------------------------------------------ the village: houses along the road, the church
def to_m(s, e):
    """Metres on the plan for a spot s across, e back from the shore."""
    x, y = xy(s, shore(s) + e)
    return x / S, y / S


CHURCH = (0.0, 0.30)
HOUSES = []
for e in (0.10, 0.20, 0.28, 0.36):
    s = -0.86 + rng.uniform(0.0, 0.05)
    while s < 0.86:
        if not (abs(s - CHURCH[0]) < 0.16 and e > 0.15) and rng.random() < 0.85:
            HOUSES.append((s, e))
        s += rng.uniform(0.1, 0.14)


def village_clear(x, y, r):
    """Keeps the woods off the village, its beach and the church."""
    s, d = st(x, y)
    e = d - shore(s)
    return e < 0.47 and abs(s) < 1.0


wood(land, area=lambda x, y: st(x, y)[1] - shore(st(x, y)[0]) > 0.4 or abs(st(x, y)[0]) > 0.95, kind='broadleaf', size=0.034, density=2.6, cap=1600, seed=21,
     colours=FOREST, edge=0.15, gaps=0.05, avoid=village_clear)                # the forest, dense over the hills and up the spires' feet

BEFORE_V = set(bpy.data.objects)
V = Kit(PL)
WALL_ROLES = ['white', 'white', 'cream', 'pink', 'mint', 'sky']
for k, (s, e) in enumerate(HOUSES):
    hx, hy = to_m(s, e)
    w, d = rng.uniform(7.0, 10.0), rng.uniform(6.0, 8.0)
    V.house(hx - w / 2, hy - d / 2, hx + w / 2, hy + d / 2, rng.choice((3.4, 3.8, 4.2)), rng.choice(WALL_ROLES), roof=rng.choice(list(TINS)),
            trim='trim', front=(0.0, -1.0), roof_kind='hip', door='door', storey=3.2, glass='glass')
cx, cy = to_m(*CHURCH)                                                # the church, its front and tower to the sea
CW, CL, CE = 6.0, 11.0, 7.5
V.box('white', cx - CW, cy - CL, cx + CW, cy + CL, -0.2, CE)
V.band('trim', [(cx - CW, cy - CL), (cx + CW, cy - CL), (cx + CW, cy + CL), (cx - CW, cy + CL)], -0.2, 0.6, 0.1)
V.prism_y('roof', cy - CL - 0.5, cy + CL + 0.5, [(cx - CW - 0.6, CE - 0.2), (cx, CE + 5.0), (cx + CW + 0.6, CE - 0.2), (cx + CW + 0.6, CE - 0.5), (cx, CE + 4.7), (cx - CW - 0.6, CE - 0.5)])
V.prism_y('white', cy - CL, cy + CL, [(cx - CW, CE), (cx + CW, CE), (cx, CE + 4.6)])
for y in (cy - 6.0, cy, cy + 6.0):
    V.window(cx - CW, y, 2.2, 1.1, 2.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.25)
V.box('white', cx - 2.4, cy - CL - 4.4, cx + 2.4, cy - CL + 0.2, -0.2, 15.0)          # the tower
V.band('trim', [(cx - 2.4, cy - CL - 4.4), (cx + 2.4, cy - CL - 4.4), (cx + 2.4, cy - CL + 0.2), (cx - 2.4, cy - CL + 0.2)], 10.2, 10.6, 0.2)
for nx, ny, px, py in ((0.0, -1.0, cx, cy - CL - 4.4), (-1.0, 0.0, cx - 2.4, cy - CL - 2.1)):
    V.opening('dark', px, py, 11.4, 1.2, 2.4, nx, ny, 'round', 0.3)
V.opening('door', cx, cy - CL - 4.4, 0.0, 1.6, 3.0, 0.0, -1.0, 'round', 0.3)
V.hip('roof', cx - 2.4, cy - CL - 4.4, cx + 2.4, cy - CL + 0.2, 14.95, 4.0, over=0.4)
V.box('dark', cx - 0.07, cy - CL - 2.17, cx + 0.07, cy - CL - 2.03, 18.8, 20.6)
V.box('dark', cx - 0.6, cy - CL - 2.17, cx + 0.6, cy - CL - 2.03, 19.8, 20.0)
SPOTS = []
for _ in range(9):
    s = rng.uniform(-0.8, 0.8)
    SPOTS.append(to_m(s, 0.152 + rng.uniform(-0.006, 0.006)))
V.people(SPOTS, PL.people_scale(1.5), seed=1595)
V.build({'white': M['mqWhite'], 'cream': M['mqCream'], 'pink': M['mqPink'], 'mint': M['mqMint'], 'sky': M['mqSky'], 'trim': M['mqTrim'],
         'glass': M['mqGlass'], 'door': M['mqDoor'], 'dark': M['mqDark'], 'roof': M['mqRoof'],
         'tinR': M['mqtinR'], 'tinG': M['mqtinG'], 'tinB': M['mqtinB'], 'tinW': M['mqtinW']}, name='village')
LIFT = Matrix.Translation((0.0, 0.0, ZV))
for ob in set(bpy.data.objects) - BEFORE_V:
    ob.matrix_world = LIFT @ ob.matrix_world

# ------------------------------------------------------------------ coconut palms along the beach and through the village; canoes on the sand
P = Kit(PL)
s = -1.0
k = 0
while s < 1.0:
    e = rng.uniform(0.025, 0.06)
    x, y = xy(s, shore(s) + e)
    if land.clear(x, y, 0.02):
        P.palm(x / S, y / S, rng.uniform(9.0, 13.0), z=land.z(x, y) / S, name=f'palm{k}')
        k += 1
    s += rng.uniform(0.05, 0.09)
for _ in range(12):
    s, e = rng.uniform(-0.85, 0.85), rng.choice((0.13, 0.17, 0.24, 0.32, 0.40))
    x, y = xy(s, shore(s) + e)
    if land.clear(x, y, 0.02) and min(math.hypot(s - hs, e - he) for hs, he in HOUSES) > 0.07 and math.hypot(s - CHURCH[0], e - CHURCH[1]) > 0.12:
        P.palm(x / S, y / S, rng.uniform(9.0, 12.0), z=ZV / S, name=f'palm{k}')
        k += 1
for s in (-0.42, -0.30, 0.35):                                        # outrigger canoes drawn up on the sand
    x, y = xy(s, shore(s) + 0.02)
    mx, my, mz = x / S, y / S, land.z(x, y) / S
    a = math.atan2(*reversed(xy(1.0, 0.0)))
    P.turned_box('canoe', mx, my, 6.5, 0.7, mz, mz + 0.6, a)
    ox, oy = mx - math.sin(a) * 1.9, my + math.cos(a) * 1.9
    P.turned_box('canoeRed', ox, oy, 4.5, 0.3, mz + 0.05, mz + 0.35, a)
    for t in (-1.2, 1.2):
        bx, by = mx + math.cos(a) * t - math.sin(a) * 0.95, my + math.sin(a) * t + math.cos(a) * 0.95
        P.turned_box('wood', bx, by, 0.15, 2.0, mz + 0.5, mz + 0.65, a)
BEACH = []
for _ in range(5):
    s = rng.uniform(-0.6, 0.6)
    x, y = xy(s, shore(s) + 0.035)
    BEACH.append((x / S, y / S, land.z(x, y) / S))
P.people(BEACH, PL.people_scale(1.5), seed=7)
P.build({'palm': M['mqPalm'], 'canoe': M['mqCanoe'], 'canoeRed': M['mqCanoeRed'], 'wood': M['mqWood']}, name='shore')
render('marquesas-islands')
