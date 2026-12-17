# Studenica Monastery in the high-quality look (hq.py, parts.py), laid out in metres: Stefan Nemanja's
# Church of the Virgin, begun in 1183, in polished white marble; its single nave with lesenes and the
# arched frieze under its eaves, the porches north and south of the dome bay with their portals, the
# apse at the east with its famous triple window between colonnettes, the dome on its twelve-sided drum
# with arched windows; the exonarthex of King Radoslav at the west; roofs of lead; the King's Church of
# 1314 with its own dome; the monks' lodgings with their wooden gallery; the round wall of the monastery,
# its lawns, paths, trees and people.
# Run: blender -b --factory-startup -P studenica.py -- studenica-1024.png 1024 studenica.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(437)
PL = Plan(0.053, origin=(7.0, 0.0))
S = PL.S
M['stMarble'] = cavity(ashlar('stMarble', '#ece9e2', '#e2ded6', '#e7e3dc', 0.8, 0.4, S), 0.02, 0.45)
M['stTrim'] = cavity(material('stTrim', '#f5f2ec', 0.45, vary='#ece8e0', vary_scale=14, bump=0.03, bump_scale=200), 0.02, 0.45)
M['stRecess'] = material('stRecess', '#d6d1c6', 0.8)
M['stLead'] = banded(material('stLead', '#7b828b', 0.5, vary='#727981', vary_scale=10, metallic=0.3), 'X', 1.0 / (0.55 * S), strength=0.3)
M['stLeadY'] = banded(material('stLeadY', '#7b828b', 0.5, vary='#727981', vary_scale=10, metallic=0.3), 'Y', 1.0 / (0.55 * S), strength=0.3)
M['stStone'] = masonry('stStone', '#c9bfab', '#9e947f', scale=70.0, vary='#bcb29d')
M['stRender'] = cavity(material('stRender', '#efe9dd', 0.85, vary='#e5dfd2', vary_scale=10, bump=0.05, bump_scale=220), 0.02, 0.45)
M['stTiles'] = banded(material('stTiles', '#a24a33', 0.7, vary='#924230', vary_scale=14), 'Z', 1.0 / (0.3 * S), strength=0.35)
M['stWood'] = material('stWood', '#6b4a31', 0.7, vary='#5e412b', vary_scale=20)
M['stPath'] = material('stPath', '#d6ccb6', 0.95, vary='#c9bea6', vary_scale=60, bump=0.15, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def roof_x(x0, x1, y0, y1, h, ridge, wall='marble', roof='lead', over=0.5):
    cy, hw = (y0 + y1) / 2, (y1 - y0) / 2
    K.prism_x(wall, x0, x1, [(y0, h - 0.05), (y1, h - 0.05), (cy, ridge - 0.25)])
    K.prism_x(roof, x0 - over, x1 + over, [(cy - hw - 0.6, h - 0.2), (cy, ridge), (cy + hw + 0.6, h - 0.2), (cy + hw + 0.6, h - 0.45), (cy, ridge - 0.25), (cy - hw - 0.6, h - 0.45)])


def roof_y(y0, y1, x0, x1, h, ridge, wall='marble', roof='leadY', over=0.5):
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.prism_y(wall, y0, y1, [(x0, h - 0.05), (x1, h - 0.05), (cx, ridge - 0.25)])
    K.prism_y(roof, y0 - over, y1 + over, [(cx - hw - 0.6, h - 0.2), (cx, ridge), (cx + hw + 0.6, h - 0.2), (cx + hw + 0.6, h - 0.45), (cx, ridge - 0.25), (cx - hw - 0.6, h - 0.45)])


def drum(cx, cy, r, z0, z1, n, roof_rise, wall, trim, roof_mat, name):
    """A dome's drum of n sides with arched windows between lesenes and an arched frieze, under a low
    cone of lead and its cross."""
    pts = [(cx + r * math.cos(math.pi / n + k * 2 * math.pi / n), cy + r * math.sin(math.pi / n + k * 2 * math.pi / n)) for k in range(n)]
    K.solid(wall, pts, z0, z1)
    K.band(trim, pts, z1 - 0.35, z1, 0.25)
    rin = r * math.cos(math.pi / n)
    for k in range(n):
        a = k * 2 * math.pi / n
        c, s_ = math.cos(a), math.sin(a)
        x, y = cx + rin * c, cy + rin * s_
        K.opening(trim, x, y, z0 + 1.0, 0.95, (z1 - z0) * 0.5 + 0.2, c, s_, 'round', 0.3)
        K.opening('dark', x, y, z0 + 1.1, 0.55, (z1 - z0) * 0.5, c, s_, 'round', 0.4)
        K.arch_frieze(x - s_ * rin * math.tan(math.pi / n), y + c * rin * math.tan(math.pi / n), x + s_ * rin * math.tan(math.pi / n),
                      y - c * rin * math.tan(math.pi / n), z1 - 0.4, 2, 0.5, trim, 'recess')
        bx, by = pts[k]
        d = math.hypot(bx - cx, by - cy)
        K.relief(trim, bx, by, (bx - cx) / d, (by - cy) / d, -0.3, 0.12, [(-0.22, z0), (0.22, z0), (0.22, z1 - 0.4), (-0.22, z1 - 0.4)])
    K.polygon_roof(roof_mat, [(cx + (r + 0.45) * math.cos(math.pi / n + k * 2 * math.pi / n), cy + (r + 0.45) * math.sin(math.pi / n + k * 2 * math.pi / n)) for k in range(n)],
                   (cx, cy, z1 + roof_rise), z1 - 0.05)
    K.spire(cx, cy, z1 + roof_rise - 0.1, 0.05, 1.5, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name=f'{name}Cross')


# ------------------------------------------------------------------ the Church of the Virgin
X0, X1, HW, H = -6.0, 14.0, 5.0, 12.0
K.box('marble', X0, -HW, X1, HW, -0.2, H)
K.plinth('trim', rect(X0, -HW, X1, HW), h=0.8, out=0.25)
K.lombard(rect(X0, -HW, X1, HW), H - 0.05, size=1.0, h=0.55, skip=(), course=True)
roof_x(X0, X1, -HW, HW, H, 15.8)
for sy, xa, xb in ((-1.0, X0 + 0.3, X1 - 0.3), (1.0, X1 - 0.3, X0 + 0.3)):                         # lesenes down the sides
    K.pilasters(xa, sy * HW, xb, sy * HW, 5, 0.8, H - 1.1, w=0.6, out=0.18, role='trim', capitals=False)
for sy in (-1.0, 1.0):
    for x in (-3.0, 9.0, 12.0):
        K.window(x, sy * HW, 6.0, 0.7, 2.4, 0.0, sy, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
    PY0, PY1 = sorted((sy * HW, sy * 8.6))                                                        # the porch of the dome bay
    K.box('marble', -1.5, PY0, 5.5, PY1, -0.2, 9.0)
    K.plinth('trim', rect(-1.5, PY0, 5.5, PY1), h=0.8, out=0.25)
    K.lombard(rect(-1.5, PY0, 5.5, PY1), 8.95, size=1.0, h=0.5, course=True)
    roof_y(PY0, PY1, -1.5, 5.5, 9.0, 12.0)
    K.relief('marble', 2.0, sy * 8.6, 0.0, sy, -0.2, 0.12, [(-3.5, 9.0), (3.5, 9.0), (0.0, 11.8)])
    K.portal(2.0, sy * 8.6, 0.0, 2.2, 4.0, 0.0, sy, orders=3, shape='round', frame='trim', inner='shade', step=0.3)
    K.opening('trim', 2.0, sy * 8.6, 9.4, 1.0, 1.5, 0.0, sy, 'round', 0.3)
    K.opening('dark', 2.0, sy * 8.6, 9.5, 0.6, 1.25, 0.0, sy, 'round', 0.4)
K.relief('marble', X0, 0.0, -1.0, 0.0, -0.2, 0.12, [(-HW, H), (HW, H), (0.0, 15.55)])               # the east gable over the apse
K.apse(X0, 0.0, 4.0, 10.0, 2.4, 180.0, wall='marble', roof='lead', trim='trim', bays=3, frieze=3)
AX = X0 - 4.0                                                                                     # the triple window of the apse
K.opening('trim', AX, 0.0, 3.6, 3.9, 4.2, -1.0, 0.0, 'round', 0.3)
for y in (-1.15, 0.0, 1.15):
    K.opening('dark', AX, y, 3.9, 0.75, 3.1, -1.0, 0.0, 'round', 0.4)
for y in (-0.58, 0.58):
    K.relief('trim', AX, y, -1.0, 0.0, -0.2, 0.25, [(-0.11, 3.9), (0.11, 3.9), (0.11, 5.9), (-0.11, 5.9)])
K.relief('trim', AX, 0.0, -1.0, 0.0, -0.2, 0.3, [(-2.2, 3.4), (2.2, 3.4), (2.2, 3.7), (-2.2, 3.7)])
DX = 2.0                                                                                          # the dome
K.box('marble', DX - 3.8, -3.8, DX + 3.8, 3.8, H - 0.3, H + 2.6)
K.cornice('trim', rect(DX - 3.8, -3.8, DX + 3.8, 3.8), H + 2.6, out=0.35, h=0.5)
drum(DX, 0.0, 3.5, H + 2.4, H + 8.4, 12, 2.4, 'marble', 'trim', 'lead', 'dome')
NX0, NX1 = X1, 23.0                                                                               # Radoslav's exonarthex
K.box('marble', NX0, -6.2, NX1, 6.2, -0.2, 11.0)
K.plinth('trim', rect(NX0, -6.2, NX1, 6.2), h=0.8, out=0.25)
K.lombard(rect(NX0, -6.2, NX1, 6.2), 10.95, size=1.0, h=0.55, course=True)
roof_x(NX0, NX1, -6.2, 6.2, 11.0, 15.0)
for x in (16.5, 20.5):
    K.gothic_window(x, -6.2, 4.0, 1.8, 4.0, 0.0, -1.0, lights=2, frame='trim', glass='glass', depth=0.35)

# ------------------------------------------------------------------ the King's Church and the lodgings
KX0, KX1, KY0, KY1 = -8.5, -1.5, 12.0, 17.0
K.box('stone', KX0, KY0, KX1, KY1, -0.2, 6.5)
roof_x(KX0, KX1, KY0, KY1, 6.5, 8.6, wall='stone', roof='tiles')
K.apse(KX0, 14.5, 1.8, 5.6, 1.3, 180.0, wall='stone', roof='tiles', trim='trim', bays=2, windows=(0.0,), window_w=0.35, window_h=1.2)
K.box('stone', -6.4, 13.1, -3.6, 15.9, 6.4, 8.4)
drum(-5.0, 14.5, 1.5, 8.2, 11.0, 8, 1.3, 'stone', 'trim', 'tiles', 'kings')
K.opening('door', -5.0, KY0, 0.0, 1.2, 2.3, 0.0, -1.0, 'round', 0.3)
LX0, LX1, LY0, LY1, LH = 6.0, 20.0, 13.5, 19.5, 7.0
K.box('render', LX0, LY0, LX1, LY1, -0.2, LH)
K.box('stone', LX0 - 0.1, LY0 - 0.1, LX1 + 0.1, LY1 + 0.1, -0.2, 3.2)
roof_x(LX0, LX1, LY0, LY1, LH, 10.0, wall='render', roof='tiles', over=0.7)
K.box('wood', LX0, LY0 - 1.6, LX1, LY0, 3.3, 3.55)                                                # the wooden gallery
K.parapet([(LX0 + 0.2, LY0 - 1.5), (LX1 - 0.2, LY0 - 1.5)], 3.55, h=1.0, spacing=0.35, role='wood')
for k in range(8):
    x = LX0 + 0.2 + (LX1 - LX0 - 0.4) * k / 7
    K.box('wood', x - 0.12, LY0 - 1.6, x + 0.12, LY0 - 1.36, -0.2, LH - 0.1)
    if k < 7:
        K.window(x + 1.0, LY0, 4.7, 0.9, 1.3, 0.0, -1.0, shape='rect', frame='wood', glass='glass', sill=False, bars=True, depth=0.3)
    if k % 3 == 1:
        K.opening('door', x + 1.0, LY0, 0.0, 0.9, 2.1, 0.0, -1.0, 'rect', 0.3)

# ------------------------------------------------------------------ the round wall, the lawns, trees and people
RW = 25.4
def on_ring(r, k):
    a = math.radians(k * 6)
    return (7.0 + r * math.cos(a), r * math.sin(a))


for k in range(60):
    if k in (49, 50, 51):                                                                         # the gateway's gap
        continue
    K.solid('stone', [on_ring(RW - 0.5, k), on_ring(RW + 0.5, k), on_ring(RW + 0.5, k + 1), on_ring(RW - 0.5, k + 1)], -0.2, 3.4)
    K.solid('tiles', [on_ring(RW - 0.7, k), on_ring(RW + 0.7, k), on_ring(RW + 0.7, k + 1), on_ring(RW - 0.7, k + 1)], 3.4, 3.65)
slab('path', M['stPath'], [PL.xy(x, y) for x, y in ((14.5, -9.6), (17.5, -9.6), (24.0, -24.0), (20.0, -25.0))], G - 0.003, G, margin=0.005)
slab('apron', M['stPath'], [PL.xy(x, y) for x, y in ((X0 - 6.0, -9.6), (NX1 + 1.0, -9.6), (NX1 + 1.0, -7.5), (X0 - 6.0, -7.5))], G - 0.003, G, margin=0.005)
for x, y in ((-12.0, 8.0), (24.0, 10.0), (12.0, -19.0)):
    if PL.r(x, y) + 3.0 < RW - 1.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(7.0, 9.0) * S, r=2.8 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-8.0, 22.0), rng.uniform(-9.4, -7.8)) for _ in range(7)] + [(rng.uniform(16.0, 20.0), rng.uniform(-18.0, -9.0)) for _ in range(3)],
         PL.people_scale(), seed=437)

K.build({'marble': M['stMarble'], 'trim': M['stTrim'], 'recess': M['stRecess'], 'lead': M['stLead'], 'leadY': M['stLeadY'], 'stone': M['stStone'],
         'render': M['stRender'], 'tiles': M['stTiles'], 'wood': M['stWood'], 'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'],
         'door': M['door'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('studenica')
