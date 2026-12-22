# Gammelstad, Sweden, in the high-quality look (hq.py, parts.py), laid out in metres: the church town of
# Luleå. Nederluleå church, the great whitewashed stone church of the fifteenth century under its steep
# shingled roof, its stepped gables with their blind niches, the south porch; the wooden bell tower apart
# from it, tarred black under its pointed cap; rows of the little red church cottages where the parish
# stayed over for Sunday, the churchyard wall, birches, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P gammelstad.py -- gammelstad-1024.png 1024 gammelstad.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5505)
PL = Plan(0.058, origin=(-2.0, 1.0))
S = PL.S
M['gsWhite'] = material('gsWhite', '#f0ede6', 0.85, vary='#e6e2da', vary_scale=9, bump=0.2, bump_scale=160)
M['gsShingle'] = banded(material('gsShingle', '#4a4644', 0.85, vary='#423e3c', vary_scale=10, bump=0.4, bump_scale=160), 'Z', 1.0 / (0.3 * S), strength=0.3)
M['gsTar'] = banded(material('gsTar', '#2f2a27', 0.8, vary='#28241f', vary_scale=10, bump=0.3, bump_scale=140), 'Z', 1.0 / (0.3 * S), strength=0.3)
M['gsRed'] = banded(material('gsRed', '#8e2c22', 0.85, vary='#7f271e', vary_scale=10, bump=0.25, bump_scale=140), 'X', 1.0 / (0.25 * S), strength=0.3)
M['gsTrim'] = material('gsTrim', '#efece4', 0.7)
M['gsRoof'] = material('gsRoof', '#55504c', 0.8, vary='#4b4743', vary_scale=12, bump=0.2, bump_scale=120)
M['gsGrass'] = material('gsGrass', '#7aa24a', 0.9, vary='#6e9543', vary_scale=8, bump=0.3, bump_scale=240)
M['gsGravel'] = material('gsGravel', '#c4b9a6', 0.93, vary='#b8ad99', vary_scale=24, bump=0.5, bump_scale=420)
M['gsBirch'] = material('gsBirch', '#78a446', 0.85, vary='#6c963e', vary_scale=10, bump=0.3, bump_scale=90)
Z0 = 0.05


def on_lane(mx, my):
    return abs(my + 12.0) < 1.6 or (abs(mx + 2.0) < 1.2 and -12.0 < my < -7.0) or (abs(mx - 15.0) < 1.4 and my < -12.0)


land = ground_tile(lambda x, y: Z0 * S, [M['gsGrass'], M['gsGravel']], lambda z, nz, x, y: 1 if on_lane(x / S + PL.ox, y / S + PL.oy) else 0,
                   rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def stepped_gable(x, y0, y1, z, rise, steps, out, niches=True):
    """A stepped gable across the church's end at x, from y0 to y1 at the eaves z, `out` its face's side."""
    half = (y1 - y0) / 2
    cy = (y0 + y1) / 2
    for k in range(steps):
        w = half * (1 - k / steps)
        K.box('white', x - 0.45, cy - w, x + 0.45, cy + w, z + rise * k / steps - 0.05, z + rise * (k + 1) / steps)
        K.box('roof', x - 0.55, cy - w - 0.05, x + 0.55, cy - w + 0.7, z + rise * (k + 1) / steps, z + rise * (k + 1) / steps + 0.15)
        K.box('roof', x - 0.55, cy + w - 0.7, x + 0.55, cy + w + 0.05, z + rise * (k + 1) / steps, z + rise * (k + 1) / steps + 0.15)
    if niches:
        for j, dy in enumerate((-2.6, -1.3, 0.0, 1.3, 2.6)):
            h = 3.4 - 0.8 * abs(j - 2)
            K.opening('shade', x + out * 0.45, cy + dy, z + 1.2, 0.7, h, out, 0.0, 'pointed', 0.25)


# ------------------------------------------------------------------ Nederluleå church: the nave and its roof, the gables, the porch, the sacristy
CX0, CX1, CY0, CY1 = -13.0, 13.0, -6.5, 6.5
ZE = Z0 + 7.5
K.box('white', CX0, CY0, CX1, CY1, Z0 - 0.3, ZE)
K.prism_x('shingle', CX0 + 0.3, CX1 - 0.3, [(CY0 - 0.6, ZE - 0.3), (CY1 + 0.6, ZE - 0.3), (0.0, ZE + 9.5)])
stepped_gable(CX0, CY0, CY1, ZE - 0.3, 9.8, 7, -1.0)
stepped_gable(CX1, CY0, CY1, ZE - 0.3, 9.8, 7, 1.0)
for x in (-8.0, -2.0, 4.0, 9.5):
    K.opening('shade', x, CY0, Z0 + 3.2, 1.3, 2.8, 0.0, -1.0, 'pointed', 0.5)
    K.opening('shade', x, CY1, Z0 + 3.2, 1.3, 2.8, 0.0, 1.0, 'pointed', 0.5)
for x0 in (CX0, CX1):
    for y in (CY0, CY1):
        K.box('white', x0 - 0.7, y - 0.7, x0 + 0.7, y + 0.7, Z0 - 0.3, Z0 + 5.0)          # the corner buttresses
PX0, PX1 = -6.5, -1.5                                     # the south porch with its own stepped gable
K.box('white', PX0, CY0 - 4.5, PX1, CY0, Z0 - 0.3, Z0 + 4.2)
K.prism_y('shingle', CY0 - 4.6, CY0 + 0.2, [(PX0 - 0.4, Z0 + 4.0), (PX1 + 0.4, Z0 + 4.0), ((PX0 + PX1) / 2, Z0 + 7.2)])
for k in range(5):
    w = (PX1 - PX0) / 2 * (1 - k / 5)
    cx = (PX0 + PX1) / 2
    K.box('white', cx - w, CY0 - 4.95, cx + w, CY0 - 4.45, Z0 + 4.2 + 0.65 * k - 0.05, Z0 + 4.2 + 0.65 * (k + 1))
    K.box('roof', cx - w - 0.05, CY0 - 5.0, cx - w + 0.5, CY0 - 4.4, Z0 + 4.2 + 0.65 * (k + 1), Z0 + 4.35 + 0.65 * (k + 1))
    K.box('roof', cx + w - 0.5, CY0 - 5.0, cx + w + 0.05, CY0 - 4.4, Z0 + 4.2 + 0.65 * (k + 1), Z0 + 4.35 + 0.65 * (k + 1))
K.opening('door', (PX0 + PX1) / 2, CY0 - 4.95, Z0, 1.6, 2.6, 0.0, -1.0, 'pointed', 0.4)
K.box('white', 4.0, CY1, 9.0, CY1 + 4.0, Z0 - 0.3, Z0 + 4.0)            # the sacristy to the north
K.prism_x('shingle', 3.8, 9.2, [(CY1 - 0.3, Z0 + 3.8), (CY1 + 4.4, Z0 + 3.8), (CY1 + 2.0, Z0 + 6.4)])

# ------------------------------------------------------------------ the bell tower: a tarred timber stage on its cross-braced foot, the pointed cap
TX, TY, TW = 17.0, -2.0, 2.6
K.box('tar', TX - TW, TY - TW, TX + TW, TY + TW, Z0 - 0.3, Z0 + 3.0)
K.hip('tar', TX - TW - 0.5, TY - TW - 0.5, TX + TW + 0.5, TY + TW + 0.5, Z0 + 3.0, 1.6, over=0.0)
K.box('tar', TX - TW * 0.62, TY - TW * 0.62, TX + TW * 0.62, TY + TW * 0.62, Z0 + 3.6, Z0 + 11.5)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
    K.opening('shade', TX + nx * TW * 0.62, TY + ny * TW * 0.62, Z0 + 9.0, 1.0, 1.6, nx, ny, 'round', 0.3)
K.hip('tar', TX - TW * 0.75, TY - TW * 0.75, TX + TW * 0.75, TY + TW * 0.75, Z0 + 11.5, 5.5, over=0.0)
cylinder('belfrySpike', M['bronze'], 0.08 * S, 1.6 * S, PL.p(TX, TY, Z0 + 16.9), segs=6)

# ------------------------------------------------------------------ the church cottages in their rows, the churchyard wall, birches, people
for row, y in enumerate((-17.0, -21.0)):
    for k in range(6):
        x = -14.0 + k * 4.6 + (1.2 if row else 0.0)
        if math.hypot(x - PL.ox, y - PL.oy) > 22.5:
            continue
        K.box('red', x - 1.8, y - 1.4, x + 1.8, y + 1.4, Z0 - 0.3, Z0 + 2.3)
        K.prism_x('roofG', x - 2.0, x + 2.0, [(y - 1.7, Z0 + 2.2), (y + 1.7, Z0 + 2.2), (y, Z0 + 3.6)])
        K.window(x - 0.7, y + 1.4 if row == 0 else y - 1.4, Z0 + 1.0, 0.7, 0.8, 0.0, 1.0 if row == 0 else -1.0, 'rect', frame='trim', sill=False, bars=True)
        K.opening('door', x + 0.9, y + 1.4 if row == 0 else y - 1.4, Z0, 0.8, 1.8, 0.0, 1.0 if row == 0 else -1.0, 'rect', 0.2)
        for sx in (-1, 1):
            K.box('trim', x + sx * 1.8 - 0.12, y - 1.5, x + sx * 1.8 + 0.12, y + 1.5, Z0 - 0.3, Z0 + 2.35)
WALL = [(-17.0, -10.0), (21.5, -10.0), (21.5, 11.5), (-17.0, 11.5)]
for (x0, y0), (x1, y1) in zip(WALL, WALL[1:] + WALL[:1]):
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / 2.0))
    a = math.atan2(y1 - y0, x1 - x0)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if math.hypot(x - PL.ox, y - PL.oy) > 23.0 or (abs(y + 10.0) < 0.1 and abs(x + 2.0) < 1.4):
            continue
        K.turned_box('white', x, y, L / n + 0.02, 0.6, Z0 - 0.3, Z0 + 1.1, a)
        K.turned_box('roof', x, y, L / n + 0.02, 0.8, Z0 + 1.1, Z0 + 1.3, a)
for k, (x, y) in enumerate(((-15.5, 0.5), (11.0, 9.0), (-10.0, 9.5), (14.5, -13.0))):
    p = PL.p(x, y, Z0)
    tree(f'birch{k}', p.x, p.y, h=0.5, r=0.15, z=p.z, mat='gsBirch')
K.people([(-3.0, -13.0, Z0), (0.5, -11.6, Z0), (-2.0, -8.5, Z0), (8.0, -12.5, Z0), (14.5, -15.0, Z0)], PL.people_scale() * 0.8, seed=5505)
K.build({'white': M['gsWhite'], 'shingle': M['gsShingle'], 'tar': M['gsTar'], 'red': M['gsRed'], 'trim': M['gsTrim'], 'roof': M['gsRoof'], 'roofG': M['gsRoof'],
         'door': M['door'], 'shade': M['shadow'], 'glass': M['shadow']})

# turned so the south side, its porch and the cottages face the camera
R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('gammelstad')
