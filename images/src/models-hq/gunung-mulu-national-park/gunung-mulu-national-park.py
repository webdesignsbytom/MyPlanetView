# Gunung Mulu National Park, Sarawak, Malaysia, in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres and kept low: the Pinnacles on the flank of Gunung Api as a museum model. A ragged cluster of razor-edged
# grey limestone spires, the tallest in the middle, rises through the rainforest that clothes the ridge: each spire
# bladed and fluted by the rain, its sides stepped where pieces have broken away, its tip a jagged point off its
# axis, grey with darker weathering and lichen. Trekkers stand at the railed viewing deck on its rock knoll at the
# front left, the end of the climb, with the ladders up to it.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P gunung-mulu-national-park.py -- gunung-mulu-national-park-1024.png 1024 gunung-mulu-national-park.blend [samples]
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
rng = random.Random(6153)
DECK = (-26.0, -24.0)                               # the viewing deck's middle, metres


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def ridge(x, y):
    """The ground, metres: the ridge rising gently to the back under the forest, a rock knoll for the deck at the front
    left, all coming down to the turf at the rim."""
    d = math.hypot(x, y)
    z = 4.5 * smooth((y + 30.0) / 60.0) * smooth((44.0 - d) / 14.0) + 0.6 * math.sin(x / 7.0) * math.sin(y / 9.0) * smooth((40.0 - d) / 10.0)
    z += 2.2 * smooth((7.0 - math.hypot(x - DECK[0], y - DECK[1])) / 4.0)
    return z


land = Land(base=lambda x, y: ridge(x / S, y / S) * S, grass=('#4f7f32', '#588a38'))
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


# ------------------------------------------------------------------ the limestone
def limestone():
    """Grey limestone, weathered darker in patches and greened with lichen low down, dark in its clefts."""
    mat = cavity(material('muLimestone', '#a3a098', 0.85, vary='#97948c', vary_scale=14, bump=0.7, bump_scale=160), 0.05, 0.4)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    for size, lo, hi, colour in ((3.0, 0.52, 0.68, '#7e7b74'), (5.0, 0.56, 0.7, '#7f8a6c')):
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1.0 / (size * S),) * 3
        l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
        nz = n.new('ShaderNodeTexNoise')
        nz.inputs['Detail'].default_value = 2.0
        l.new(mp.outputs['Vector'], nz.inputs['Vector'])
        rg = n.new('ShaderNodeMapRange')
        rg.clamp = True
        rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = lo, hi
        rg.inputs['To Max'].default_value = 0.65
        l.new(nz.outputs['Fac'], rg.inputs['Value'])
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        l.new(rg.outputs['Result'], mx.inputs['Factor'])
        l.new(base_.links[0].from_socket, mx.inputs[6])
        mx.inputs[7].default_value = lin(colour)
        l.new(mx.outputs[2], base_)
    return mat


ROCK = limestone()


# ------------------------------------------------------------------ the pinnacles
def pinnacle(name, cx, cy, h, r0, seed):
    """A limestone spire: its section a core with knife-edged blades standing out (3 to 6 of them, of unequal reach),
    fluted between by the rain; tapering unevenly, stepped back where slabs have fallen, leaning a little, and drawn up
    to a jagged point off its axis."""
    pr = random.Random(seed)
    nb = pr.randint(3, 6)
    blades = [(2 * math.pi * k / nb + pr.uniform(-0.5, 0.5), pr.uniform(0.55, 1.0)) for k in range(nb)]
    steps = [(0.25 + 0.2 * k + pr.uniform(0.0, 0.12), pr.uniform(0.06, 0.14)) for k in range(3)]
    lean = (pr.uniform(-0.06, 0.06), pr.uniform(-0.06, 0.06))
    tip = pr.choice(blades)[0]
    z0 = gz(cx, cy, 0.6 * r0) - 1.5
    rings = []
    for i in range(43):
        t = i / 42.0
        z = z0 + (h - z0) * t
        f = (1.0 - 0.985 * t) ** 0.8 * (1.0 + 0.35 * smooth((0.12 - t) / 0.12))
        for at, cut in steps:
            f *= 1.0 - cut * smooth((t - at) / 0.03)
        off = 0.35 * r0 * smooth((t - 0.55) / 0.45)
        ox, oy = cx + lean[0] * (z - z0) + off * math.cos(tip), cy + lean[1] * (z - z0) + off * math.sin(tip)
        ring = []
        for j in range(56):
            th = 2 * math.pi * j / 56
            blade = max(w * (0.5 + 0.5 * math.cos(th - a)) ** 7 for a, w in blades)
            flute = 0.05 * abs(math.sin(11.0 * th + 0.4 * seed + 0.15 * z))
            r = r0 * f * (0.3 + 0.7 * blade - flute)
            ring.append(PL.p(ox + r * math.cos(th), oy + r * math.sin(th), z))
        rings.append(ring)
    loft(name, ROCK, rings, cap=True, smooth=False)


SPIRES = []
for k, (x, y, h) in enumerate(((4.0, 6.0, 27.0), (-5.0, 10.0, 22.0), (12.0, 13.0, 20.0), (-1.0, -3.0, 17.0), (9.0, -1.0, 15.0),
                               (-12.0, 2.0, 16.0), (18.0, 4.0, 13.0), (-9.0, 18.0, 15.0), (2.0, 19.0, 18.0), (15.0, 22.0, 12.0),
                               (-17.0, 12.0, 11.0), (-4.0, -12.0, 10.0), (21.0, -6.0, 10.0), (-19.0, -4.0, 9.0), (8.0, -12.0, 9.0),
                               (24.0, 15.0, 8.0))):
    x, y = x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1.5, 1.5)
    r0 = 2.2 + 0.16 * h + rng.uniform(-0.4, 0.4)
    pinnacle(f'pinnacle{k}', x, y, gz(x, y) + h, r0, 31 + 7 * k)
    SPIRES.append((x, y, 1.1 * r0))
    land.occupy(x * S, y * S, 0.9 * r0 * S)

# ------------------------------------------------------------------ the viewing deck on its knoll, the ladders up to it
DX, DY = DECK
dz = gz(DX, DY, 4.0) + 1.2
K.box('deck', DX - 3.5, DY - 2.5, DX + 3.5, DY + 2.5, dz - 0.25, dz)
for px, py in ((-3.3, -2.3), (3.3, -2.3), (3.3, 2.3), (-3.3, 2.3), (0.0, -2.3), (0.0, 2.3)):
    tube(f'deckPost{px}_{py}', M['wood'], [PL.p(DX + px, DY + py, gz(DX + px, DY + py) - 0.3), PL.p(DX + px, DY + py, dz + 1.1)], 0.1 * S)
for (ax, ay), (bx, by) in (((-3.3, -2.3), (3.3, -2.3)), ((3.3, -2.3), (3.3, 2.3)), ((3.3, 2.3), (-3.3, 2.3)), ((-3.3, 2.3), (-3.3, -0.4))):
    for z in (dz + 0.55, dz + 1.05):
        tube(f'deckRail{ax}_{ay}_{z}', M['wood'], [PL.p(DX + ax, DY + ay, z), PL.p(DX + bx, DY + by, z)], 0.05 * S)
LADDER = [(DX - 3.3, DY + 0.8), (DX - 7.5, DY + 3.5)]
lz = gz(*LADDER[1])
for v in (-0.35, 0.35):
    tube(f'ladderSide{v}', M['steel'], [PL.p(LADDER[0][0], LADDER[0][1] + v, dz), PL.p(LADDER[1][0], LADDER[1][1] + v, lz - 0.2)], 0.04 * S)
for i in range(1, 9):
    t = i / 9
    x, y, z = LADDER[0][0] + (LADDER[1][0] - LADDER[0][0]) * t, LADDER[0][1] + (LADDER[1][1] - LADDER[0][1]) * t, dz + (lz - 0.2 - dz) * t
    tube(f'ladderRung{i}', M['steel'], [PL.p(x, y - 0.35, z), PL.p(x, y + 0.35, z)], 0.03 * S)
land.occupy(DX * S, DY * S, 6.0 * S)
land.occupy((DX - 5.5) * S, (DY + 2.2) * S, 3.0 * S)

# ------------------------------------------------------------------ the rainforest round the spires, rock blocks fallen at their feet


def clear_of_spires(x, y, r):
    return any(math.hypot(x / S - sx, y / S - sy) < sr + 0.6 * r / S for sx, sy, sr in SPIRES)


wood(land, None, kind='broadleaf', size=0.075, cap=360, seed=41, density=1.25, gaps=0.08, edge=0.2,
     colours=('#2f6a2c', '#3f7d33', '#4f8c3a'), avoid=clear_of_spires)
BLOCKS = []
for sx, sy, sr in SPIRES:
    for k in range(4):
        a = math.pi * k / 2 + rng.uniform(-0.6, 0.6)
        x, y = sx + (sr + rng.uniform(0.2, 1.4)) * math.cos(a), sy + (sr + rng.uniform(0.2, 1.4)) * math.sin(a)
        BLOCKS.append((PL.p(x, y, gz(x, y) + 0.2), rng.uniform(0.6, 1.2) * S, 0.7))
blob_cloud('blocks', ROCK, BLOCKS, subdivisions=1)

SPOTS = [(DX - 1.8, DY - 1.2, dz), (DX - 0.2, DY - 1.4, dz), (DX + 1.6, DY - 1.0, dz), (DX + 2.4, DY + 0.8, dz), (DX - 5.6, DY + 2.3, gz(DX - 5.6, DY + 2.3))]
K.people(SPOTS, PL.people_scale(1.5), seed=6153)
K.build({'deck': M['wood']})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the deck to the camera at the front left
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('gunung-mulu-national-park')
