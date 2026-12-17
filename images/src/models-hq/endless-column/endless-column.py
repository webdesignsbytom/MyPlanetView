# Brâncuși's Endless Column at Târgu Jiu in the high-quality look (hq.py, parts.py), laid out in metres:
# the 29.35-metre column of 1938, its rhomboid modules stacked from a narrow waist at the ground to the
# half-module cut at its widest at the top, in golden brass-coated cast iron, on its low stone footing;
# the paved square round it, the gravel ring, the avenue (the Heroes' Avenue's end) coming in between
# lime trees, the lawns of the park, benches and people.
# Run: blender -b --factory-startup -P endless-column.py -- endless-column-1024.png 1024 endless-column.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(448)
PL = Plan(0.07, origin=(0.0, -2.0))
S = PL.S
M['ecBrass'] = material('ecBrass', '#b98d4b', 0.32, vary='#a97d3f', vary_scale=6, bump=0.05, bump_scale=120)
M['ecStone'] = cavity(ashlar('ecStone', '#c9c2b4', '#ada596', '#bfb8a9', 0.9, 0.45, S), 0.02, 0.45)
M['ecPave'] = cavity(ashlar('ecPave', '#cdc6b8', '#b2ab9d', '#c2bbad', 1.0, 1.0, S), 0.02, 0.45)
M['ecGravel'] = material('ecGravel', '#d6ccb6', 0.95, vary='#cbc0a8', vary_scale=60, bump=0.15, bump_scale=400)
M['ecBench'] = material('ecBench', '#6b4e33', 0.8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the column: rhomboid modules, narrow at the ground, widest at the top
HEIGHT, HALVES, WIDE, NARROW = 29.35, 33, 0.9, 0.45
bm = bmesh.new()
rings = []
for k in range(HALVES + 1):
    w = (NARROW if k % 2 == 0 else WIDE) / 2
    z = 0.6 + (HEIGHT - 0.6) * k / HALVES
    rings.append([bm.verts.new(PL.p(x, y, z)) for x, y in ((-w, -w), (w, -w), (w, w), (-w, w))])
for a, b in zip(rings, rings[1:]):
    for j in range(4):
        bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
bm.faces.new(list(reversed(rings[0])))
bm.faces.new(rings[-1])
finish('column', bm, M['ecBrass'], smooth_sides=False)
K.box('stone', -0.9, -0.9, 0.9, 0.9, -0.2, 0.6)                                                 # its footing

# ------------------------------------------------------------------ the paved square, the gravel ring, the avenue
slab('square', M['ecPave'], [PL.xy(6.0 * math.cos(math.pi / 4 + k * math.pi / 2) * math.sqrt(2), 6.0 * math.sin(math.pi / 4 + k * math.pi / 2) * math.sqrt(2)) for k in range(4)],
     G - 0.003, G + 0.003, margin=0.02)
RING_IN, RING_OUT = 9.0, 11.0
ring = [(RING_OUT * math.cos(2 * math.pi * k / 64), RING_OUT * math.sin(2 * math.pi * k / 64)) for k in range(64)]
hole = [(RING_IN * math.cos(2 * math.pi * k / 64), RING_IN * math.sin(2 * math.pi * k / 64)) for k in range(64)]
bm = bmesh.new()
outer = [bm.verts.new(PL.p(x, y, 0.0) + Vector((0.0, 0.0, 0.0015))) for x, y in ring]
inner = [bm.verts.new(PL.p(x, y, 0.0) + Vector((0.0, 0.0, 0.0015))) for x, y in hole]
for j in range(64):
    bm.faces.new((inner[j], inner[(j + 1) % 64], outer[(j + 1) % 64], outer[j]))
finish('gravelRing', bm, M['ecGravel'], smooth_sides=False)
slab('avenue', M['ecGravel'], [PL.xy(x, y) for x, y in ((-2.5, -40.0), (2.5, -40.0), (2.5, -RING_OUT + 0.3), (-2.5, -RING_OUT + 0.3))], G - 0.003, G + 0.001, margin=0.02)
slab('spokeN', M['ecGravel'], [PL.xy(x, y) for x, y in ((-1.5, 6.0), (1.5, 6.0), (1.5, RING_IN + 0.3), (-1.5, RING_IN + 0.3))], G - 0.003, G + 0.001, margin=0.02)
slab('spokeS', M['ecGravel'], [PL.xy(x, y) for x, y in ((-1.5, -RING_IN - 0.3), (1.5, -RING_IN - 0.3), (1.5, -6.0), (-1.5, -6.0))], G - 0.003, G + 0.001, margin=0.02)
slab('spokeE', M['ecGravel'], [PL.xy(x, y) for x, y in ((6.0, -1.5), (RING_IN + 0.3, -1.5), (RING_IN + 0.3, 1.5), (6.0, 1.5))], G - 0.003, G + 0.001, margin=0.02)
slab('spokeW', M['ecGravel'], [PL.xy(x, y) for x, y in ((-RING_IN - 0.3, -1.5), (-6.0, -1.5), (-6.0, 1.5), (-RING_IN - 0.3, 1.5))], G - 0.003, G + 0.001, margin=0.02)

# ------------------------------------------------------------------ lime trees along the avenue and round the park, benches and people
for x0, x1 in ((-3.4, -2.8), (2.8, 3.4)):                                                       # low clipped hedges along the avenue
    slab(f'hedge{x0:.0f}', M['leafDark'], [PL.xy(x, y) for x, y in ((x0, -40.0), (x1, -40.0), (x1, -12.2), (x0, -12.2))], G - 0.003, PL.p(0, 0, 0.8).z, margin=0.02, ground=False)
for k in range(9):
    a = math.radians(-20.0 + 27.5 * k)
    x, y = 16.5 * math.cos(a), 16.5 * math.sin(a)
    if PL.r(x, y) + 2.2 < PL.reach - 0.3:
        tree(f'park{k}', *PL.xy(x, y), h=rng.uniform(5.5, 6.5) * S, r=2.0 * S, mat='leaf')
for k in range(8):                                                                               # benches facing the column round the ring
    a = math.pi / 8 + k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    r = RING_OUT + 0.6
    K.turned_box('bench', r * c, r * s_, 1.8, 0.5, 0.4, 0.5, a + math.pi / 2)
    K.turned_box('bench', (r + 0.3) * c, (r + 0.3) * s_, 1.8, 0.12, 0.5, 0.95, a + math.pi / 2)
    for d in (-0.7, 0.7):
        K.turned_box('bench', r * c - d * s_, r * s_ + d * c, 0.1, 0.4, 0.0, 0.4, a + math.pi / 2)
K.people([(10.0 * math.cos(a), 10.0 * math.sin(a)) for a in (0.3, 1.9, 3.4, 4.6, 5.6)] + [(rng.uniform(-1.5, 1.5), rng.uniform(-20.0, -12.0)) for _ in range(3)]
         + [(2.2, -1.5), (-1.8, 2.4)], PL.people_scale(), seed=448)

K.build({'stone': M['ecStone'], 'bench': M['ecBench']})
render('endless-column')
