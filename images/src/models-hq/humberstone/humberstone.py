# Humberstone and Santa Laura, Chile, in the high-quality look (hq.py, parts.py), laid out in metres: the
# saltpeter works standing for the pair. The Santa Laura leaching plant, its tall timber frame clad in
# rusted corrugated iron under a gabled roof, the inclined gallery that carried the caliche up into it;
# the long sheds beside it, the leaching vats raised on their steel trestles, the tall iron chimney held by
# its guy wires; the light railway with an ore wagon, the grey heaps of spent caliche, the bare Atacama all
# round, people. Humberstone's town, its theatre and church, is left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P humberstone.py -- humberstone-1024.png 1024 humberstone.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5405)
PL = Plan(0.04, origin=(-2.0, 2.0))
S = PL.S
M['hbRust'] = banded(material('hbRust', '#80462a', 0.8, vary='#7b4026', vary_scale=9, bump=0.25, bump_scale=160, metallic=0.2), 'X', 1.0 / (0.35 * S), strength=0.3)
M['hbRustY'] = banded(material('hbRustY', '#8d4c2c', 0.8, vary='#7b4026', vary_scale=9, bump=0.25, bump_scale=160, metallic=0.2), 'Y', 1.0 / (0.35 * S), strength=0.3)
M['hbDark'] = material('hbDark', '#4a3226', 0.7, vary='#3f2b20', vary_scale=10, metallic=0.4)
M['hbTimber'] = material('hbTimber', '#8a7154', 0.85, vary='#7c6449', vary_scale=14)
M['hbRoof'] = material('hbRoof', '#7b5a44', 0.75, vary='#6d4f3b', vary_scale=12, metallic=0.25)
M['hbDesert'] = material('hbDesert', '#cdb28a', 0.94, vary='#c0a47c', vary_scale=18, bump=0.45, bump_scale=300)
M['hbYard'] = material('hbYard', '#b9a184', 0.94, vary='#ab9477', vary_scale=22, bump=0.5, bump_scale=380)
M['hbTailings'] = material('hbTailings', '#9e9a92', 0.94, vary='#8f8b83', vary_scale=10, bump=0.6, bump_scale=200)
Z0 = 0.06


def yard(mx, my):
    return -30.0 < mx < 26.0 and -16.0 < my < 16.0


land = ground_tile(lambda x, y: Z0 * S, [M['hbDesert'], M['hbYard']], lambda z, nz, x, y: 1 if yard(x / S + PL.ox, y / S + PL.oy) else 0,
                   rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the leaching plant: the tall clad frame, its gabled roof, its windows
PX0, PX1, PY0, PY1 = -6.0, 8.0, -4.0, 6.0
ZP = Z0 + 19.0
K.box('rust', PX0, PY0, PX1, PY1, Z0 - 0.3, ZP)
K.box('rustY', PX0 - 0.02, PY0 + 0.02, PX0 + 0.02, PY1 - 0.02, Z0, ZP)
K.box('rustY', PX1 - 0.02, PY0 + 0.02, PX1 + 0.02, PY1 - 0.02, Z0, ZP)
K.prism_y('rustY', PY0 - 0.3, PY1 + 0.3, [(PX0 - 0.4, ZP), (PX1 + 0.4, ZP), ((PX0 + PX1) / 2, ZP + 4.5)])
K.prism_y('roof', PY0 - 0.5, PY1 + 0.5, [(PX0 - 0.7, ZP - 0.1), (PX0 - 0.4, ZP - 0.1), ((PX0 + PX1) / 2, ZP + 4.5), (PX1 + 0.4, ZP - 0.1), (PX1 + 0.7, ZP - 0.1), ((PX0 + PX1) / 2, ZP + 4.9)])
for row, z in enumerate((Z0 + 3.0, Z0 + 8.0, Z0 + 13.0)):
    for x in [PX0 + 1.6 + k * 2.2 for k in range(6)]:
        K.opening('shade', x, PY0, z, 1.0, 1.6, 0.0, -1.0, 'rect', 0.3)
    for y in (PY0 + 2.5, PY1 - 2.5):
        K.opening('shade', PX0, y, z, 1.0, 1.6, -1.0, 0.0, 'rect', 0.3)
K.opening('shade', PX0 + 3.0, PY0, Z0, 3.0, 4.0, 0.0, -1.0, 'rect', 0.4)
# the inclined gallery that carried the caliche up into the plant, on its timber trestles
G0x, G1x, GY = -28.0, PX0, 1.0
bar('gallery', M['hbRust'], PL.p(G0x, GY, Z0 + 2.1), PL.p(G1x + 0.5, GY, ZP - 4.0 + 1.1), 2.3 * S)
for k in range(9):
    t = k / 8
    x = G0x + (G1x - G0x) * t
    z = Z0 + 1.0 + (ZP - 4.0 - Z0 - 1.0) * t
    if 0 < k < 8:
        for sy in (-1, 1):
            bar(f'trestle{k}{sy}', M['hbTimber'], PL.p(x, GY + sy * 1.4, Z0), PL.p(x, GY + sy * 1.1, z), 0.35 * S)
        bar(f'brace{k}', M['hbTimber'], PL.p(x, GY - 1.3, Z0 + 0.5), PL.p(x, GY + 1.3, z - 0.3), 0.22 * S)

# ------------------------------------------------------------------ the long sheds, the vats on their trestles, the chimney and its guys
for k, (x0, x1, y0, y1, h) in enumerate(((PX1, 24.0, -3.0, 5.0, 7.0), (-4.0, 20.0, 8.0, 14.0, 5.5))):
    K.box('rust', x0, y0, x1, y1, Z0 - 0.3, Z0 + h)
    K.prism_x('roof', x0 - 0.3, x1 + 0.3, [(y0 - 0.6, Z0 + h), (y1 + 0.6, Z0 + h), ((y0 + y1) / 2, Z0 + h + 2.0)])
    for x in [x0 + 2.0 + j * 3.0 for j in range(int((x1 - x0 - 2.0) / 3.0))]:
        K.opening('shade', x, y0, Z0 + 2.0, 1.2, 1.6, 0.0, -1.0, 'rect', 0.3)
for k in range(4):
    vx = -4.0 + k * 6.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('dark', vx + sx * 2.4 - 0.2, -11.0 + sy * 1.6 - 0.2, vx + sx * 2.4 + 0.2, -11.0 + sy * 1.6 + 0.2, Z0, Z0 + 4.0)
    K.box('rust', vx - 2.8, -13.0, vx + 2.8, -9.0, Z0 + 4.0, Z0 + 6.6)
    K.box('dark', vx - 2.9, -13.1, vx + 2.9, -8.9, Z0 + 6.6, Z0 + 6.9)
CHX, CHY = 18.0, -9.0
cylinder('chimney', M['hbDark'], 0.9 * S, 34.0 * S, PL.p(CHX, CHY, Z0 - 0.2), segs=24)
cylinder('chimneyFoot', M['hbRust'], 1.6 * S, 3.0 * S, PL.p(CHX, CHY, Z0 - 0.2), segs=24)
for z in (12.0, 22.0, 33.0):
    cylinder(f'chimneyBand{z}', M['hbRust'], 1.05 * S, 0.5 * S, PL.p(CHX, CHY, Z0 + z), segs=24)
for a in (40, 160, 280):
    gx, gy = CHX + 11.0 * math.cos(math.radians(a)), CHY + 11.0 * math.sin(math.radians(a))
    bar(f'guy{a}', M['hbDark'], PL.p(CHX, CHY, Z0 + 26.0), PL.p(gx, gy, Z0), 0.08 * S)

# ------------------------------------------------------------------ the light railway and its wagon, the heaps of spent caliche, people
RY = -19.0
for k in range(int(44.0 / 0.9)):
    x = -26.0 + k * 0.9
    K.box('timber', x - 0.15, RY - 0.9, x + 0.15, RY + 0.9, Z0, Z0 + 0.15)
for sy in (-1, 1):
    K.box('dark', -26.0, RY + sy * 0.6 - 0.06, 18.0, RY + sy * 0.6 + 0.06, Z0 + 0.15, Z0 + 0.3)
K.box('rust', -9.0, RY - 1.1, -5.6, RY + 1.1, Z0 + 0.8, Z0 + 2.4)
K.box('dark', -8.8, RY - 0.9, -5.8, RY + 0.9, Z0 + 0.3, Z0 + 0.8)
blobs = []
for k, (x, y, r) in enumerate(((-26.0, 18.0, 6.0), (-19.0, 21.0, 4.5), (24.0, 14.0, 5.5), (-30.0, 6.0, 4.0))):
    blobs.append((PL.p(x, y, Z0 - r * 0.12), r * S, 0.55))
blob_cloud('tailings', M['hbTailings'], blobs, subdivisions=3)
K.people([(rng.uniform(-14.0, 4.0), rng.uniform(-8.0, -6.0), Z0) for _ in range(4)] + [(rng.uniform(-24.0, -12.0), rng.uniform(-16.0, -12.0), Z0) for _ in range(2)],
         PL.people_scale() * 0.85, seed=5405)
K.build({'rust': M['hbRust'], 'rustY': M['hbRustY'], 'roof': M['hbRoof'], 'dark': M['hbDark'], 'timber': M['hbTimber'], 'shade': M['shadow'],
         'trim': M['hbRust'], 'glass': M['shadow']})

# turned so the plant's front and its gallery face the camera
R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('humberstone')
