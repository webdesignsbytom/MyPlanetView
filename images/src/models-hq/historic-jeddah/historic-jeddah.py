# Historic Jeddah, Saudi Arabia, in the high-quality look (hq.py, parts.py), laid out in metres: Bayt
# Nasif standing for al-Balad. The tall house of coral stone, whitewashed, its walls tied with timber
# courses; the wooden rawasheen, the latticed bay windows standing out from its front two storeys high;
# the great carved door, the pierced parapet round its roof; the neighbouring house beside it, the square
# in front with the old neem tree, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P historic-jeddah.py -- historic-jeddah-1024.png 1024 historic-jeddah.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5508)
PL = Plan(0.058, origin=(1.0, 0.0))
S = PL.S
M['jdWhite'] = material('jdWhite', '#ece5d6', 0.88, vary='#e1d9c8', vary_scale=9, bump=0.3, bump_scale=160)
M['jdCoral'] = masonry('jdCoral', '#d8ccb4', '#b9ab92', scale=40, rough=0.9, vary='#cdbfa6')
M['jdWood'] = material('jdWood', '#7b5636', 0.8, vary='#6d4b2f', vary_scale=12, bump=0.2, bump_scale=120)
M['jdWoodDark'] = material('jdWoodDark', '#5a3d26', 0.8, vary='#4e3521', vary_scale=12)
M['jdGreen'] = material('jdGreen', '#4f7a6a', 0.75, vary='#466d5f', vary_scale=12)
M['jdPave'] = masonry('jdPave', '#cfc3ab', '#ab9f88', scale=55, rough=0.85, vary='#c4b8a0')
M['jdLeaf'] = material('jdLeaf', '#5d8a3a', 0.85, vary='#527c33', vary_scale=10, bump=0.3, bump_scale=90)
Z0 = 0.05
FL = 4.6                        # a storey


land = ground_tile(lambda x, y: Z0 * S, [M['jdPave']], lambda z, nz, x, y: 0, rings=200, segs=800)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def roshan(x, y, z, w, h, nx, ny, role='wood'):
    """A roshan on the face at (x, y): the wooden bay standing out from the wall, its lattice of slats, its
    crown and its corbelled foot."""
    tx, ty = -ny, nx
    out = 0.9
    cx, cy = x + nx * out / 2, y + ny * out / 2
    K.turned_box(role, cx, cy, w, out, z, z + h, math.atan2(ty, tx))
    K.turned_box('woodDark', cx + nx * 0.1, cy + ny * 0.1, w + 0.5, out + 0.3, z + h, z + h + 0.35, math.atan2(ty, tx))
    K.turned_box('woodDark', cx, cy, w + 0.2, out + 0.1, z - 0.35, z, math.atan2(ty, tx))
    for j in range(int(w / 0.22)):
        u = -w / 2 + 0.11 + j * 0.22
        p0 = PL.p(x + tx * u + nx * (out + 0.03), y + ty * u + ny * (out + 0.03), z + 0.3)
        p1 = PL.p(x + tx * u + nx * (out + 0.03), y + ty * u + ny * (out + 0.03), z + h - 0.3)
        bar(f'slat{x:.1f}{y:.1f}{z:.1f}_{j}', M['jdWoodDark'], p0, p1, 0.05 * S)
    for k in range(1, int(h / 0.9)):
        zz = z + k * 0.9
        p0 = PL.p(x - tx * w / 2 + nx * (out + 0.05), y - ty * w / 2 + ny * (out + 0.05), zz)
        p1 = PL.p(x + tx * w / 2 + nx * (out + 0.05), y + ty * w / 2 + ny * (out + 0.05), zz)
        bar(f'rail{x:.1f}{y:.1f}{z:.1f}_{k}', M['jdWoodDark'], p0, p1, 0.06 * S)


# ------------------------------------------------------------------ Bayt Nasif: the tall block, its timber courses, the rawasheen, the door, the parapet
HX0, HX1, HY0, HY1 = -8.0, 8.0, -6.0, 8.0
ZR = Z0 + 4 * FL
OUT = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
K.box('white', HX0, HY0, HX1, HY1, Z0 - 0.3, ZR)
for k in range(1, 4 * 3):
    if k % 3:
        K.band('wood', OUT, Z0 + k * FL / 3 - 0.06, Z0 + k * FL / 3 + 0.06, 0.04)
for k in range(1, 5):
    K.string_course('white', OUT, Z0 + k * FL - 0.15, out=0.18, h=0.3)
for k, x in enumerate((-5.0, 0.0, 5.0)):                  # the rawasheen on the front, storeys two and three, and four
    roshan(x, HY0, Z0 + FL + 0.6, 2.6, 2 * FL - 1.0, 0.0, -1.0, role='green' if k == 1 else 'wood')
    roshan(x, HY0, Z0 + 3 * FL + 0.6, 2.2, FL - 1.2, 0.0, -1.0)
for y in (-2.0, 3.5):                                      # and on the side to the camera
    roshan(HX0, y, Z0 + FL + 0.6, 2.4, 2 * FL - 1.0, -1.0, 0.0)
    roshan(HX0, y, Z0 + 3 * FL + 0.6, 2.0, FL - 1.2, -1.0, 0.0)
K.opening('door', 0.0, HY0, Z0, 2.2, 3.4, 0.0, -1.0, 'rect', 0.4)
K.box('woodDark', -1.6, HY0 - 0.2, 1.6, HY0, Z0, Z0 + 3.9)
K.opening('door', 0.0, HY0 - 0.2, Z0, 2.2, 3.4, 0.0, -1.0, 'rect', 0.2)
for x in (-5.0, 5.0):
    K.window(x, HY0, Z0 + 1.4, 1.0, 1.4, 0.0, -1.0, 'rect', frame='woodDark', sill=False, bars=True)
K.merlons(OUT, ZR, closed=True, w=0.9, h=1.1, step=1.5, depth=0.35, role='white')
K.box('white', HX0 + 9.0, HY0 + 7.0, HX1 - 0.5, HY1 - 0.5, ZR, ZR + 3.0)               # the stair tower's head on the roof
# the neighbouring house: lower, its own rawasheen
NX0, NX1 = HX1, HX1 + 9.0
K.box('coral', NX0, HY0 + 1.0, NX1, HY1, Z0 - 0.3, Z0 + 3 * FL)
for k in range(1, 3):
    K.string_course('white', [(NX0, HY0 + 1.0), (NX1, HY0 + 1.0), (NX1, HY1), (NX0, HY1)], Z0 + k * FL - 0.15, out=0.15, h=0.3)
roshan(NX0 + 4.5, HY0 + 1.0, Z0 + FL + 0.6, 3.2, FL * 1.6, 0.0, -1.0, role='green')
K.opening('door', NX0 + 2.0, HY0 + 1.0, Z0, 1.4, 2.6, 0.0, -1.0, 'rect', 0.3)
K.merlons([(NX0, HY0 + 1.0), (NX1, HY0 + 1.0), (NX1, HY1), (NX0, HY1)], Z0 + 3 * FL, closed=False, w=0.8, h=0.9, step=1.4, depth=0.3, role='white')

# ------------------------------------------------------------------ the old neem tree in the square, people
TX, TY = -10.5, -13.0
bar('neemTrunk', M['jdWood'], PL.p(TX, TY, Z0 - 0.2), PL.p(TX + 0.6, TY, Z0 + 3.6), 0.7 * S)
p = PL.p(TX + 0.6, TY, Z0 + 3.2)
crown = [(p + Vector((dx * S, dy * S, dz * S)), r * S, 0.7) for dx, dy, dz, r in ((0.0, 0.0, 2.2, 3.0), (2.4, 0.6, 1.6, 2.2), (-2.2, -0.4, 1.4, 2.2), (0.4, 2.2, 1.8, 2.0), (0.2, -2.2, 1.6, 2.0))]
blob_cloud('neemCrown', M['jdLeaf'], crown, subdivisions=2)
K.box('white', TX - 2.0, TY - 2.0, TX + 2.6, TY + 2.0, Z0 - 0.2, Z0 + 0.5)
K.people([(-2.0, -9.5, Z0), (1.5, -11.0, Z0), (4.0, -8.5, Z0), (-6.5, -10.0, Z0), (8.5, -12.0, Z0)], PL.people_scale() * 0.85, seed=5508)
K.build({'white': M['jdWhite'], 'coral': M['jdCoral'], 'wood': M['jdWood'], 'woodDark': M['jdWoodDark'], 'green': M['jdGreen'], 'door': M['door'],
         'shade': M['shadow'], 'glass': M['shadow'], 'trim': M['jdWoodDark']})

# turned so the front and its rawasheen face the camera, the side ones showing too
R = Matrix.Rotation(math.radians(-28.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('historic-jeddah')
