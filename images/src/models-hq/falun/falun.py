# Falun, Sweden, in the high-quality look (hq.py, parts.py), laid out in metres: the copper mine's
# headframe standing for the Great Copper Mountain. The tall shaft house over the Creutz shaft in Falu red
# boards with white corners and frames, its tapering tower and pointed roof, the winding shed and the
# inclined gallery beside it; a smaller red cottage; the dark red slag heaps and the bare ground of the
# mine, the rim of the Great Pit falling away behind its fence, birches, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P falun.py -- falun-1024.png 1024 falun.blend [samples]
import os, sys, random
from mathutils import noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5504)
PL = Plan(0.056, origin=(0.0, 0.0))
S = PL.S
M['flRed'] = banded(material('flRed', '#8e2c22', 0.85, vary='#7f271e', vary_scale=10, bump=0.25, bump_scale=140), 'X', 1.0 / (0.3 * S), strength=0.35)
M['flRedY'] = banded(material('flRedY', '#8e2c22', 0.85, vary='#7f271e', vary_scale=10, bump=0.25, bump_scale=140), 'Y', 1.0 / (0.3 * S), strength=0.35)
M['flWhite'] = material('flWhite', '#efece4', 0.7)
M['flRoof'] = material('flRoof', '#3b3a3c', 0.7, vary='#333234', vary_scale=12, bump=0.2, bump_scale=120)
M['flGround'] = material('flGround', '#8f7c6c', 0.93, vary='#816f60', vary_scale=18, bump=0.5, bump_scale=320)
M['flSlag'] = material('flSlag', '#5a3a34', 0.9, vary='#4c302b', vary_scale=12, bump=0.6, bump_scale=220)
M['flRock'] = layered('flRock', ['#6e655c', '#7c7065', '#5f574f', '#8a6c58'], scale=3.0, distortion=3.0, rough=0.9, bump=0.5, bump_scale=60)
M['flGrass'] = material('flGrass', '#7c9a4c', 0.9, vary='#708e45', vary_scale=8, bump=0.3, bump_scale=240)
M['flBirch'] = material('flBirch', '#7aa548', 0.85, vary='#6e973f', vary_scale=10, bump=0.3, bump_scale=90)
Z0 = 0.8
PIT_Y = 12.0                    # where the Great Pit's rim begins


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def pit_edge(mx):
    return PIT_Y + 2.5 * math.sin(mx / 7.0 + 0.4)


def gh(mx, my):
    """The ground (m): the mine's ground, the pit falling away behind its rim, as deep as the base allows."""
    d = my - pit_edge(mx)
    return Z0 - (Z0 + 0.06 / S) * smooth(d / 4.0) + 0.3 * noise.noise(Vector((mx * 0.15, my * 0.15, 0.2)))


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if my > pit_edge(mx) + 0.5:
        return 2
    if my < -15.0 or abs(mx) > 19.0:
        return 3
    return 0


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['flGround'], M['flSlag'], M['flRock'], M['flGrass']], pick, rings=320, segs=900,
                   side=lambda z, x, y: 2 if y / S + PL.oy > pit_edge(x / S + PL.ox) + 0.5 else 0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the shaft house: the boarded hall, the tapering tower, the pointed roof
HX0, HX1, HY0, HY1 = -6.0, 6.0, -4.0, 5.0
ZH = Z0 + 8.0
K.box('red', HX0, HY0, HX1, HY1, Z0 - 0.3, ZH)
K.box('redY', HX0 - 0.02, HY0 + 0.02, HX0 + 0.02, HY1 - 0.02, Z0, ZH)
K.box('redY', HX1 - 0.02, HY0 + 0.02, HX1 + 0.02, HY1 - 0.02, Z0, ZH)
K.hip('roof', HX0 - 0.5, HY0 - 0.5, HX1 + 0.5, HY1 + 0.5, ZH, 2.6, over=0.0)
for x, y in ((HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)):
    K.box('white', x - 0.22, y - 0.22, x + 0.22, y + 0.22, Z0 - 0.3, ZH + 0.05)
for x in (-3.6, 3.6):
    K.window(x, HY0, Z0 + 4.2, 1.2, 1.6, 0.0, -1.0, 'rect', frame='white', sill=True, bars=True)
K.opening('door', 0.0, HY0, Z0, 2.6, 3.6, 0.0, -1.0, 'rect', 0.4)
K.box('white', -1.55, HY0 - 0.1, 1.55, HY0, Z0 + 3.6, Z0 + 3.9)
for y in (-1.0, 2.5):
    K.window(HX0, y, Z0 + 4.2, 1.2, 1.6, -1.0, 0.0, 'rect', frame='white', sill=True, bars=True)
TW = 3.0                                                  # the tower's half width
ZT0, ZT1 = ZH + 0.8, Z0 + 24.0
TC = (0.0, 0.5)
K.box('red', TC[0] - TW, TC[1] - TW, TC[0] + TW, TC[1] + TW, ZH - 0.5, ZT1)
K.box('redY', TC[0] - TW - 0.02, TC[1] - TW + 0.02, TC[0] - TW + 0.02, TC[1] + TW - 0.02, ZH - 0.5, ZT1)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('white', TC[0] + sx * TW - 0.2, TC[1] + sy * TW - 0.2, TC[0] + sx * TW + 0.2, TC[1] + sy * TW + 0.2, ZH - 0.5, ZT1 + 0.05)
K.string_course('white', [(TC[0] - TW, TC[1] - TW), (TC[0] + TW, TC[1] - TW), (TC[0] + TW, TC[1] + TW), (TC[0] - TW, TC[1] + TW)], ZT1 - 0.3, out=0.25, h=0.3)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
    for z in (ZT0 + 4.5, ZT0 + 10.0):
        K.window(TC[0] + nx * TW, TC[1] + ny * TW, z, 1.0, 1.4, nx, ny, 'rect', frame='white', sill=False, bars=True)
K.hip('roof', TC[0] - TW - 0.4, TC[1] - TW - 0.4, TC[0] + TW + 0.4, TC[1] + TW + 0.4, ZT1, 7.0, over=0.0)
cylinder('towerSpike', M['flRoof'], 0.08 * S, 2.2 * S, PL.p(TC[0], TC[1], ZT1 + 6.8), segs=6)

# ------------------------------------------------------------------ the inclined gallery down to the winding shed, the cottage
GX0, GX1, GY = HX1, 16.0, -1.0
bar('gallery', M['flRedY'], PL.p(GX0 + 0.5, GY, ZH - 1.5), PL.p(GX1, GY, Z0 + 3.0), 2.4 * S)
for k in range(1, 4):
    t = k / 4
    x = GX0 + (GX1 - GX0) * t
    z = ZH - 2.6 - (ZH - 1.5 - Z0 - 3.0) * t
    for sy in (-1, 1):
        bar(f'galleryLeg{k}{sy}', M['flRed'], PL.p(x, GY + sy * 1.0, Z0 - 0.2), PL.p(x, GY + sy * 1.0, z), 0.3 * S)
K.box('red', GX1 - 0.5, GY - 3.0, GX1 + 5.0, GY + 3.0, Z0 - 0.3, Z0 + 4.2)
K.prism_y('roof', GY - 3.4, GY + 3.4, [(GX1 - 0.9, Z0 + 4.2), (GX1 + 5.4, Z0 + 4.2), (GX1 + 2.25, Z0 + 6.4)])
K.box('red', -16.5, -9.0, -10.5, -4.5, Z0 - 0.3, Z0 + 3.0)
K.prism_x('roof', -16.9, -10.1, [(-9.4, Z0 + 3.0), (-4.1, Z0 + 3.0), (-6.75, Z0 + 5.4)])
K.window(-13.5, -9.0, Z0 + 1.0, 1.0, 1.2, 0.0, -1.0, 'rect', frame='white', sill=True, bars=True)
K.opening('door', -11.5, -9.0, Z0, 1.0, 2.0, 0.0, -1.0, 'rect', 0.3)

# ------------------------------------------------------------------ the slag heaps, the pit's fence, birches, people
heaps = []
for k, (x, y, r) in enumerate(((-17.0, 4.0, 4.0), (-12.0, 8.0, 3.2), (14.0, 8.0, 3.6), (19.0, -6.0, 3.0))):
    heaps.append((PL.p(x, y, gh(x, y) - r * 0.25), r * S, 0.5))
blob_cloud('slag', M['flSlag'], heaps, subdivisions=3)
for k in range(30):
    x = -21.0 + k * 1.45
    y = pit_edge(x) - 0.6
    if math.hypot(x, y) < 25.5:
        z = gh(x, y)
        cylinder(f'post{k}', M['flWhite'], 0.08 * S, 1.2 * S, PL.p(x, y, z - 0.1), segs=6)
        if k < 29:
            x1 = x + 1.45
            y1 = pit_edge(x1) - 0.6
            if math.hypot(x1, y1) < 25.5:
                bar(f'rail{k}', M['flWhite'], PL.p(x, y, z + 1.0), PL.p(x1, y1, gh(x1, y1) + 1.0), 0.07 * S)
for k, (x, y) in enumerate(((-19.0, -10.0), (-8.0, -16.0), (12.0, -14.5), (21.0, 3.0))):
    p = PL.p(x, y, gh(x, y))
    tree(f'birch{k}', p.x, p.y, h=0.5, r=0.15, z=p.z, mat='flBirch')
K.people([(-1.5, -7.0, Z0), (2.0, -8.5, Z0), (-6.0, 10.0, gh(-6.0, 10.0)), (5.0, 9.5, gh(5.0, 9.5))], PL.people_scale() * 0.8, seed=5504)
K.build({'red': M['flRed'], 'redY': M['flRedY'], 'white': M['flWhite'], 'roof': M['flRoof'], 'door': M['door'], 'shade': M['shadow'],
         'glass': M['shadow'], 'trim': M['flWhite']})

# turned so the shaft house's door and the gallery face the camera, the pit's rim behind
R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('falun')
