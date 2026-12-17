# Horezu Monastery in the high-quality look (hq.py, parts.py), laid out in metres: Constantin
# Brâncoveanu's foundation of 1690 to 1693, the model of the Brâncovenesc style; the church of St
# Constantine and St Helena in the middle of its court, whitewashed, ringed by a cable moulding between
# its two tiers of arched panels, its open porch of carved stone columns at the west, its triconch with
# polygonal apses, its tall tower over the naos with its octagonal drum and spire roof, all under grey
# metal; round the court the two-storey ranges with their arcaded loggias under tiled roofs, the walls,
# and the gate tower at the front; lawns, the path, trees and people.
# Run: blender -b --factory-startup -P horezu.py -- horezu-1024.png 1024 horezu.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(436)
PL = Plan(0.043, origin=(0.0, -1.0))
S = PL.S
M['hzRender'] = cavity(material('hzRender', '#f0ebe1', 0.85, vary='#e7e1d5', vary_scale=10, bump=0.05, bump_scale=220), 0.02, 0.45)
M['hzTrim'] = cavity(material('hzTrim', '#e2d9c7', 0.7, vary='#d8cebb', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.45)
M['hzPanel'] = material('hzPanel', '#cdc6b8', 0.9, vary='#c5bdae', vary_scale=14)
M['hzMetal'] = banded(material('hzMetal', '#545a60', 0.45, vary='#4b5157', vary_scale=10, metallic=0.4), 'X', 1.0 / (0.5 * S), strength=0.3)
M['hzMetalY'] = banded(material('hzMetalY', '#545a60', 0.45, vary='#4b5157', vary_scale=10, metallic=0.4), 'Y', 1.0 / (0.5 * S), strength=0.3)
M['hzTiles'] = banded(material('hzTiles', '#9a4b35', 0.7, vary='#8a4230', vary_scale=14), 'Z', 1.0 / (0.3 * S), strength=0.35)
M['hzStone'] = material('hzStone', '#d9cfbc', 0.6, vary='#cfc4b0', vary_scale=20)
M['hzPath'] = material('hzPath', '#d4cab4', 0.95, vary='#c8bca4', vary_scale=60, bump=0.15, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def range_block(x0, y0, x1, y1, h, ridge, along_x):
    """A whitewashed two-storey range under a tiled gable roof."""
    K.box('render', x0, y0, x1, y1, -0.2, h)
    K.plinth('trim', rect(x0, y0, x1, y1), h=0.6, out=0.2)
    K.cornice('trim', rect(x0, y0, x1, y1), h, out=0.45, h=0.6)
    if along_x:
        cy, hw = (y0 + y1) / 2, (y1 - y0) / 2
        K.prism_x('render', x0, x1, [(y0, h - 0.05), (y1, h - 0.05), (cy, ridge - 0.3)])
        K.prism_x('tiles', x0 - 0.5, x1 + 0.5, [(cy - hw - 0.8, h - 0.25), (cy, ridge), (cy + hw + 0.8, h - 0.25), (cy + hw + 0.8, h - 0.5), (cy, ridge - 0.3), (cy - hw - 0.8, h - 0.5)])
    else:
        cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
        K.prism_y('render', y0, y1, [(x0, h - 0.05), (x1, h - 0.05), (cx, ridge - 0.3)])
        K.prism_y('tiles', y0 - 0.5, y1 + 0.5, [(cx - hw - 0.8, h - 0.25), (cx, ridge), (cx + hw + 0.8, h - 0.25), (cx + hw + 0.8, h - 0.5), (cx, ridge - 0.3), (cx - hw - 0.8, h - 0.5)])


def loggia(x0, y0, x1, y1, n):
    """An arcaded loggia along the upper floor of a range from (x0, y0) to (x1, y1) (its normal to the
    right), stone columns between the arches and doors and windows below."""
    K.row('dark', x0, y0, x1, y1, n, 5.0, (math.hypot(x1 - x0, y1 - y0) / n) * 0.78, 2.9, 'round', 0.4)
    K.pilasters(x0, y0, x1, y1, n, 4.9, 7.9, w=0.45, out=0.25, role='trim', capitals=True)
    length = math.hypot(x1 - x0, y1 - y0)
    K.opening('trim', (x0 + x1) / 2, (y0 + y1) / 2, 4.6, length, 0.35, (y1 - y0) / length, -(x1 - x0) / length, 'rect', 0.45)   # the ledge under it
    K.row('door', x0, y0, x1, y1, n // 2, 0.0, 1.2, 2.4, 'rect', 0.3)
    K.row('glass', x0, y0, x1, y1, n, 1.4, 0.8, 1.2, 'rect', 0.3)


# ------------------------------------------------------------------ the ranges, the walls and the gate tower
range_block(-20.0, 11.0, 26.0, 19.0, 8.0, 11.8, True)                                             # the back range
range_block(18.0, -19.0, 26.0, 11.0, 8.0, 11.8, False)                                            # the princes' house and its range (east)
loggia(-19.0, 11.0, 17.5, 11.0, 11)
loggia(18.0, 10.5, 18.0, -18.5, 9)
for x in (20.5, 23.5):
    for z in (1.6, 5.2):
        K.window(x, -19.0, z, 0.9, 1.5, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
WALL = [(18.0, -19.0), (-26.0, -19.0), (-26.0, 9.0)]                                               # the low wall round the open sides
for (xa, ya), (xb, yb) in zip(WALL, WALL[1:]):
    x0, x1, y0, y1 = min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)
    K.box('render', x0 - 0.4, y0 - 0.4, x1 + 0.4, y1 + 0.4, -0.2, 1.8)
    if ya == yb:
        K.prism_x('tiles', x0 - 0.5, x1 + 0.5, [(ya - 0.7, 1.75), (ya, 2.3), (ya + 0.7, 1.75)])
    else:
        K.prism_y('tiles', y0 - 0.5, y1 + 0.5, [(xa - 0.7, 1.75), (xa, 2.3), (xa + 0.7, 1.75)])
GX0, GX1, GY0, GY1, GH = -26.0, -20.0, 9.0, 16.0, 15.0                                             # the gate tower at the back corner
K.box('render', GX0, GY0, GX1, GY1, -0.2, GH)
K.plinth('trim', rect(GX0, GY0, GX1, GY1), h=0.6, out=0.2)
K.string_course('trim', rect(GX0, GY0, GX1, GY1), 6.0, out=0.2, h=0.3)
K.cornice('trim', rect(GX0, GY0, GX1, GY1), GH, out=0.45, h=0.6)
K.hip('metal', GX0, GY0, GX1, GY1, GH, 6.5, over=0.6)
K.spire((GX0 + GX1) / 2, (GY0 + GY1) / 2, GH + 6.4, 0.05, 1.3, M['gold'], sides=4, finial='cross', finial_mat=M['gold'], name='gateCross')
for x, y, nx, ny in ((GX0, 12.5, -1.0, 0.0), ((GX0 + GX1) / 2, GY0, 0.0, -1.0)):
    K.opening('trim', x, y, 0.0, 3.4, 4.9, nx, ny, 'round', 0.35)
    K.opening('dark', x, y, 0.0, 2.7, 4.5, nx, ny, 'round', 0.45)
    for u in (-1.2, 1.2):
        K.opening('dark', x - ny * u, y + nx * u, 9.5, 0.7, 2.0, nx, ny, 'round', 0.35)

# ------------------------------------------------------------------ the church of St Constantine and St Helena
CY, HW, H = -4.0, 6.0, 10.5
X0, X1 = -17.0, 6.0
K.box('render', X0, CY - HW, X1, CY + HW, -0.2, H)
K.plinth('trim', rect(X0, CY - HW, X1, CY + HW), h=0.8, out=0.25)
K.band('trim', rect(X0, CY - HW, X1, CY + HW), 5.6, 6.15, 0.25)                                    # the cable moulding
K.cornice('trim', rect(X0, CY - HW, X1, CY + HW), H, out=0.55, h=0.7)
K.prism_x('render', X0, X1, [(CY - HW, H - 0.05), (CY + HW, H - 0.05), (CY, 14.2)])
K.prism_x('metal', X0 - 0.6, X1 + 0.3, [(CY - HW - 0.9, H - 0.25), (CY, 14.5), (CY + HW + 0.9, H - 0.25), (CY + HW + 0.9, H - 0.55), (CY, 14.2), (CY - HW - 0.9, H - 0.55)])
K.relief('render', X0, CY, -1.0, 0.0, -0.2, 0.12, [(-HW, H), (HW, H), (0.0, 14.2)])                # the west gable
for sy in (-1.0, 1.0):                                                                            # two tiers of arched panels down the sides
    y = CY + sy * HW
    for k in range(7):
        x = -10.0 + 2.4 * k
        if abs(x - 1.5) < 3.0:
            continue
        K.opening('panel', x, y, 1.0, 1.75, 4.0, 0.0, sy, 'round', 0.14)
        K.relief('trim', x, y, 0.0, sy, -0.1, 0.12, [(u, 1.0 + zz) for u, zz in Kit.arch_band(2.15, 4.2, 1.75, 4.0, 'round')])
        K.opening('panel', x, y, 6.8, 1.75, 2.9, 0.0, sy, 'round', 0.14)
        K.relief('trim', x, y, 0.0, sy, -0.1, 0.12, [(u, 6.8 + zz) for u, zz in Kit.arch_band(2.15, 3.1, 1.75, 2.9, 'round')])
        K.opening('dark', x, y, 7.4, 0.5, 1.5, 0.0, sy, 'round', 0.3)
    K.apse(1.5, y, 3.3, 10.0, 1.9, 90.0 * sy, wall='render', roof='metalY', trim='trim', recess='panel', sides=5, windows=(0.0,), window_w=0.55, window_h=1.9)
K.apse(X1, CY, 4.2, 10.0, 2.3, 0.0, wall='render', roof='metalY', trim='trim', recess='panel', sides=5, windows=(-36.0, 0.0, 36.0), window_w=0.55, window_h=1.9)
PX = X0 + 5.0                                                                                     # the open porch
for x, y, nx, ny, w in ((X0, CY - 3.9, -1.0, 0.0, 2.7), (X0, CY, -1.0, 0.0, 2.7), (X0, CY + 3.9, -1.0, 0.0, 2.7),
                        ((X0 + PX) / 2, CY - HW, 0.0, -1.0, 3.0), ((X0 + PX) / 2, CY + HW, 0.0, 1.0, 3.0)):
    K.opening('dark', x, y, 0.0, w, 5.0, nx, ny, 'round', 0.4)
    K.relief('trim', x, y, nx, ny, -0.1, 0.2, [(u, zz) for u, zz in Kit.arch_band(w + 0.5, 5.25, w, 5.0, 'round')])
K.colonnade(X0 - 0.5, CY - 5.8, X0 - 0.5, CY + 5.8, 4, 0.0, 3.7, 0.36, M['hzStone'], cap_mat=M['hzStone'], name='porchCol')
K.colonnade(X0 + 0.3, CY - HW - 0.45, PX - 0.3, CY - HW - 0.45, 2, 0.0, 3.7, 0.36, M['hzStone'], cap_mat=M['hzStone'], name='porchSide')
TX, TR = 1.5, 3.1                                                                                 # the tower over the naos
K.box('render', TX - 3.3, CY - 3.3, TX + 3.3, CY + 3.3, H, 15.0)
K.cornice('trim', rect(TX - 3.3, CY - 3.3, TX + 3.3, CY + 3.3), 15.0, out=0.4, h=0.55)
DRUM = [(TX + TR * math.cos(math.pi / 8 + k * math.pi / 4), CY + TR * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('render', DRUM, 14.8, 22.6)
K.band('trim', DRUM, 18.2, 18.6, 0.15)
K.band('trim', DRUM, 22.1, 22.6, 0.4)
for k in range(8):
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    K.opening('trim', TX + 2.86 * c, CY + 2.86 * s_, 18.9, 1.15, 2.8, c, s_, 'round', 0.3)
    K.opening('dark', TX + 2.86 * c, CY + 2.86 * s_, 19.05, 0.7, 2.45, c, s_, 'round', 0.4)
    K.opening('panel', TX + 2.86 * c, CY + 2.86 * s_, 15.5, 1.15, 2.1, c, s_, 'round', 0.15)
K.spire(TX, CY, 22.6, 3.9, 8.4, M['hzMetal'], sides=8, finial='cross', finial_mat=M['gold'], name='towerSpire')

# ------------------------------------------------------------------ the court, the path, trees and people
slab('path', M['hzPath'], [PL.xy(x, y) for x, y in ((-23.0, CY - 1.5), (X0 - 0.8, CY - 1.5), (X0 - 0.8, CY + 1.5), (-23.0, CY + 1.5))], G - 0.003, G, margin=0.005)
slab('gatePath', M['hzPath'], [PL.xy(x, y) for x, y in ((-23.0, CY + 1.5), (-20.0, CY + 1.5), (-20.0, GY0), (-23.0, GY0))], G - 0.003, G, margin=0.005)
for x, y in ((-30.0, -12.0), (30.0, -6.0), (30.0, 8.0), (-10.0, 24.0), (12.0, 24.0), (8.0, -24.0)):
    if PL.r(x, y) + 3.0 < PL.reach - 0.4:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(8.0, 10.0) * S, r=3.0 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-23.0, -19.0), rng.uniform(CY - 1.2, CY + 1.2)) for _ in range(4)] + [(rng.uniform(-12.0, 12.0), rng.uniform(-17.0, -12.0)) for _ in range(5)],
         PL.people_scale(), seed=436)

K.build({'render': M['hzRender'], 'trim': M['hzTrim'], 'panel': M['hzPanel'], 'metal': M['hzMetal'], 'metalY': M['hzMetalY'], 'tiles': M['hzTiles'],
         'recess': M['hzPanel'], 'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('horezu')
