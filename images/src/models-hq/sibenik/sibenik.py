# Šibenik Cathedral in the high-quality look (hq.py, parts.py), laid out in metres (the square and the
# harbour drawn nearer): the Cathedral of St James on the Dalmatian coast, built all of white stone, even
# its roofs: the barrel vaults of the nave and the half-barrels of the aisles showing outside, so the
# west front ends in its three-lobed trefoil, with the rose window and its tracery over the Gothic
# portal in its orders under a crocketed gable, and the aisles' framed round windows; the pilaster
# strips, plinth and cornice of its sides with the traceried windows between; the transept's barrel,
# the dome on its octagonal drum with pilasters at its corners and framed windows, ribbed, under its
# lantern; the three apses with their half-domes and corbelled bands; the paved square, the quay with
# its bollards and lamps, the harbour with its boats, a pine and people.
# The frieze of heads round the apses and the lions of the north portal are sculpture and are left out.
# Run: blender -b --factory-startup -P sibenik.py -- sibenik-1024.png 1024 sibenik.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1431)
PL = Plan(0.048, origin=(17.0, -3.0))
S = PL.S
M['ssSquare'] = masonry('ssSquare', '#bab2a4', '#9a9285', scale=170.0, vary='#b0a89a')
bpy.data.objects['turf'].data.materials[0] = M['ssSquare']
M['ssStone'] = cavity(ashlar('ssStone', '#f0ebe0', '#d6cfc1', '#e7e1d4', 1.5, 0.6, S), 0.02, 0.3)
M['ssTrim'] = material('ssTrim', '#e4ddcf', 0.55, vary='#d8d1c2', vary_scale=14, bump=0.1, bump_scale=200)
M['ssVault'] = banded(material('ssVault', '#dcd5c7', 0.6, vary='#d0c8b8', vary_scale=14), 'X', 70.0, strength=0.35)
M['ssDome'] = banded(material('ssDome', '#e2dccf', 0.55, vary='#d6cfc0', vary_scale=14), 'Z', 80.0, strength=0.3)
M['ssHull'] = material('ssHull', '#f4f1ea', 0.4)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def arc(cy, cz, r, a0, a1, n=10):
    return [(cy + r * math.cos(a0 + (a1 - a0) * k / n), cz + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


# ------------------------------------------------------------------ the body: walls with the vaults showing outside
NW, AW, NZ, AZ = 4.5, 9.0, 14.5, 9.5
TREFOIL = ([(-AW, -0.2), (-AW, AZ)] + arc(-NW, AZ, NW, math.pi, math.pi / 2)[1:] + [(-NW, NZ)] + arc(0.0, NZ, NW, math.pi, 0.0)[1:-1] +
           [(NW, NZ)] + arc(NW, AZ, NW, math.pi / 2, 0.0) + [(AW, -0.2)])
BODY_X1 = 34.0
K.prism_x('stone', 0.0, BODY_X1, TREFOIL)
BODY = [(0.0, -AW), (BODY_X1, -AW), (BODY_X1, AW), (0.0, AW)]
K.plinth('trim', BODY, h=1.0, out=0.3)
K.band('trim', BODY, AZ - 0.6, AZ, 0.35)


def shell(x0, x1, cy, cz, r, a0, a1):
    """A vault's roof of stone slabs: a curved band over the vault from angle a0 to a1."""
    K.prism_x('vault', x0, x1, arc(cy, cz, r + 0.4, a0, a1, 12) + arc(cy, cz, r - 0.1, a1, a0, 12))


shell(-0.35, BODY_X1 + 2.25, 0.0, NZ, NW, math.pi, 0.0)
for s in (-1, 1):
    shell(-0.35, BODY_X1, s * NW, AZ, NW, math.pi / 2 - s * math.pi / 2, math.pi / 2)
K.prism_x('stone', BODY_X1 - 0.5, BODY_X1 + 2.0, [(-NW, -0.2), (-NW, NZ)] + arc(0.0, NZ, NW, math.pi, 0.0)[1:-1] + [(NW, NZ), (NW, -0.2)])
for s in (-1, 1):                                                                              # the sides: pilaster strips, traceried windows
    x0, x1 = (0.0, BODY_X1) if s < 0 else (BODY_X1, 0.0)
    K.pilasters(x0, s * AW, x1, s * AW, 6, 1.0, AZ - 0.6, w=0.9, out=0.35, role='trim', capitals=False)
    for k in range(6):
        x = BODY_X1 * (k + 0.5) / 6
        if not 21.0 < x < 31.0:
            K.gothic_window(x, s * AW, 3.0, 1.4, 4.4, 0.0, float(s), lights=2, frame='trim')

# the transept's barrel across the crossing, its arms with their oculi
CX = 26.0
K.prism_y('stone', -11.0, 11.0, [(CX - 4.0, -0.2), (CX - 4.0, NZ)] + [(CX + 4.0 * math.cos(a), NZ + 4.0 * math.sin(a)) for a in [math.pi - math.pi * k / 10 for k in range(1, 10)]] +
          [(CX + 4.0, NZ), (CX + 4.0, -0.2)])
K.prism_y('vaultY', -11.25, 11.25, [(CX + 4.4 * math.cos(a), NZ + 4.4 * math.sin(a)) for a in [math.pi - math.pi * k / 12 for k in range(13)]] +
          [(CX + 3.9 * math.cos(a), NZ + 3.9 * math.sin(a)) for a in [math.pi * k / 12 for k in range(13)]])
K.plinth('trim', [(CX - 4.0, -11.0), (CX + 4.0, -11.0), (CX + 4.0, 11.0), (CX - 4.0, 11.0)], h=1.0, out=0.3)
for s in (-1, 1):
    K.window(CX, s * 11.0, 9.0, 2.2, 2.2, 0.0, float(s), shape='round', frame='trim', bars=False)
    K.gothic_window(CX, s * 11.0, 2.5, 1.6, 5.0, 0.0, float(s), lights=2, frame='trim')

# the apses with their half-domes and corbelled bands
AXC = BODY_X1 + 2.0
lathe('apse', M['ssStone'], [(4.5 * S, 0.0), (4.5 * S, (NZ + 0.2) * S)], PL.p(AXC, 0.0, -0.2), segs=10)
lathe('apseDome', M['ssDome'], [(r * S, z * S) for r, z in ((4.9, 0.0), (4.6, 1.6), (3.6, 3.2), (2.0, 4.3), (0.0, 4.8))], PL.p(AXC, 0.0, NZ - 0.1), segs=24, smooth=True)
for z in (6.0, NZ - 0.6):
    lathe(f'apseBand{z:.0f}', M['ssTrim'], [(4.85 * S, 0.0), (4.85 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(AXC, 0.0, z), segs=10)
for k in range(15):                                                                                  # the corbels in place of the frieze of heads
    a = -math.pi * 0.55 + math.pi * 1.1 * k / 14
    K.turned_box('trim', AXC + 4.75 * math.cos(a), 4.75 * math.sin(a), 0.45, 0.6, 5.4, 6.0, a)
for k in range(3):
    a = -math.pi / 3 + math.pi / 3 * k
    K.gothic_window(AXC + 4.45 * math.cos(a), 4.45 * math.sin(a), 7.2, 1.0, 4.6, math.cos(a), math.sin(a), lights=1, frame='trim')
for s in (-1, 1):
    lathe(f'sideApse{s}', M['ssStone'], [(2.25 * S, 0.0), (2.25 * S, 9.7 * S)], PL.p(BODY_X1, s * 6.75, -0.2), segs=8)
    lathe(f'sideApseDome{s}', M['ssDome'], [(r * S, z * S) for r, z in ((2.55, 0.0), (2.3, 1.0), (1.4, 2.0), (0.0, 2.5))], PL.p(BODY_X1, s * 6.75, 9.4), segs=16, smooth=True)
    lathe(f'sideApseBand{s}', M['ssTrim'], [(2.55 * S, 0.0), (2.55 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(BODY_X1, s * 6.75, 8.9), segs=8)

# the dome on its octagonal drum
lathe('drum', M['ssStone'], [(5.2 * S, 0.0), (5.2 * S, 8.0 * S)], PL.p(CX, 0.0, 17.6), segs=8)
lathe('drumCornice', M['ssTrim'], [(5.75 * S, 0.0), (5.75 * S, 0.8 * S), (0.0, 0.8 * S)], PL.p(CX, 0.0, 25.4), segs=8)
lathe('drumBase', M['ssTrim'], [(5.55 * S, 0.0), (5.55 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(CX, 0.0, 17.6), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    rr = 5.2 * math.cos(math.pi / 8)
    K.window(CX + rr * math.cos(a), rr * math.sin(a), 19.6, 1.2, 3.6, math.cos(a), math.sin(a), shape='round', frame='trim', hood='cornice', bars=False)
    b = 2 * math.pi * k / 8
    K.turned_box('trim', CX + 5.15 * math.cos(b), 5.15 * math.sin(b), 0.8, 0.8, 18.1, 25.4, b)
K.dome(CX, 0.0, 26.1, 5.3, 5.2, M['ssDome'], ribs=8, rib_mat=M['ssTrim'], lantern_mat=M['ssTrim'], finial='cross', finial_mat=M['iron'], name='dome')

# ------------------------------------------------------------------ the west front: rose window, portal, oculi, the trefoil's edges
K.rose(0.0, 0.0, 12.2, 2.0, -1.0, 0.0, M['ssTrim'], M['shadow'], spokes=12)
K.portal(0.0, 0.0, 0.0, 2.6, 5.0, -1.0, 0.0, orders=4, shape='pointed', frame='trim', inner='stone', gable=3.6, crockets='trim', step=0.5)
for s in (-1, 1):
    K.window(0.0, s * 6.75, 6.4, 1.8, 1.8, -1.0, 0.0, shape='round', frame='trim', bars=False)
    K.box('trim', -0.5, s * AW - 0.5, 0.5, s * AW + 0.5, -0.2, AZ + 0.3)
    K.box('trim', -0.4, s * NW - 0.4, 0.4, s * NW + 0.4, -0.2, NZ + 0.2)

# ------------------------------------------------------------------ the quay and the harbour
QY = -16.0
slab('harbour', M['water'], [PL.xy(x, y) for x, y in ((-60.0, -80.0), (80.0, -80.0), (80.0, QY - 0.6), (-60.0, QY - 0.6))], G - 0.003, G, margin=0.005)
K.clipped('trim', [(-60.0, QY - 0.6), (80.0, QY - 0.6), (80.0, QY + 0.6), (-60.0, QY + 0.6)], -0.1, 0.5)
for k in range(12):
    x = -12.0 + 5.0 * k
    if PL.r(x, QY) < PL.reach - 1.5:
        lathe(f'bollard{k}', M['iron'], [(0.25 * S, 0.0), (0.25 * S, 0.7 * S), (0.35 * S, 0.8 * S), (0.0, 0.95 * S)], PL.p(x, QY + 0.2, 0.5), segs=10)
for k, (x, y, a) in enumerate(((4.0, -23.0, 0.2), (20.0, -25.0, -0.3), (34.0, -20.0, 0.1))):
    K.boat(x, y, a, length=7.0, hull='hull', cabin='wood')
for x in (-6.0, 8.0, 22.0, 36.0):
    K.lamp(x, QY + 1.4, 4.0)
for x, y in ((40.0, -12.0), (44.0, 4.0)):
    if PL.r(x, y) < PL.reach - 5.0:
        tree(f'pine{x:.0f}{y:.0f}', *PL.xy(x, y), h=10.0 * S, r=3.6 * S, mat='leafDark')
K.people([(rng.uniform(-9.0, -2.5), rng.uniform(-7.0, 7.0)) for _ in range(8)] + [(rng.uniform(-8.0, 38.0), rng.uniform(-14.8, -12.4)) for _ in range(8)],
         PL.people_scale(), seed=1431)

K.build({'stone': M['ssStone'], 'trim': M['ssTrim'], 'vault': M['ssVault'], 'vaultY': M['ssDome'],
         'glass': M['window'], 'door': M['door'], 'dark': M['shadow'], 'hull': M['ssHull'], 'wood': M['wood'],
         'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(25.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sibenik')
