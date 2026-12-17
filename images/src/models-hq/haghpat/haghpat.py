# Haghpat Monastery in the high-quality look (hq.py, parts.py), laid out in metres: the Church of the
# Holy Sign of 976 to 991 in grey-brown basalt; its cross of gabled arms over lower corners, the two deep
# triangular niches either side of the east window and the relief of its founders, the kings Smbat and
# Gurgen, high on the east gable, the south portal, and the twelve-sided drum with its blind arcade and
# windows under its cone; the great gavit of 1185 at the west under its stepped roof and the lantern of
# its light-hole; the three-tiered bell tower of 1245 with its open belfry; the refectory; St Gregory's
# chapel; cross-stones; roofs of stone slabs; the lawns, path, trees and people of the hillside.
# Run: blender -b --factory-startup -P haghpat.py -- haghpat-1024.png 1024 haghpat.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(441)
PL = Plan(0.0515, origin=(2.0, 1.0))
S = PL.S
M['hpBasalt'] = cavity(ashlar('hpBasalt', '#8a8074', '#9c9283', '#83796d', 0.65, 0.32, S), 0.02, 0.45)
M['hpTrim'] = cavity(material('hpTrim', '#988e82', 0.8, vary='#8e8478', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.45)
M['hpRecess'] = material('hpRecess', '#655d54', 0.9)
M['hpRoof'] = banded(material('hpRoof', '#6e675f', 0.8, vary='#645d56', vary_scale=12), 'Z', 1.0 / (0.35 * S), strength=0.35)
M['hpPath'] = material('hpPath', '#bdb4a2', 0.95, vary='#b0a793', vary_scale=60, bump=0.15, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def gable_x(x0, x1, y0, y1, h, ridge, over=0.4):
    cy, hw = (y0 + y1) / 2, (y1 - y0) / 2
    K.prism_x('stone', x0, x1, [(y0, h - 0.05), (y1, h - 0.05), (cy, ridge - 0.25)])
    K.prism_x('roof', x0 - over, x1 + over, [(cy - hw - 0.5, h - 0.2), (cy, ridge), (cy + hw + 0.5, h - 0.2), (cy + hw + 0.5, h - 0.45), (cy, ridge - 0.25), (cy - hw - 0.5, h - 0.45)])


def gable_y(y0, y1, x0, x1, h, ridge, over=0.4):
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.prism_y('stone', y0, y1, [(x0, h - 0.05), (x1, h - 0.05), (cx, ridge - 0.25)])
    K.prism_y('roof', y0 - over, y1 + over, [(cx - hw - 0.5, h - 0.2), (cx, ridge), (cx + hw + 0.5, h - 0.2), (cx + hw + 0.5, h - 0.45), (cx, ridge - 0.25), (cx - hw - 0.5, h - 0.45)])


def window(x, y, z, nx, ny, w=0.6, h=2.0):
    """A narrow arched window under a carved hood."""
    K.opening('dark', x, y, z, w, h, nx, ny, 'round', 0.4)
    K.relief('trim', x, y, nx, ny, -0.1, 0.2, [(u, z - 0.2 + zz) for u, zz in Kit.arch_band(w + 0.9, h + 0.5, w + 0.3, h + 0.25, 'round')])


def niche(x, y, z0, z1, w, nx, ny):
    """A deep triangular-headed niche, as Armenian churches have in their walls."""
    K.relief('dark', x, y, nx, ny, -0.1, 0.06, [(-w / 2, z0), (w / 2, z0), (w / 2, z1 - w * 0.8), (0.0, z1), (-w / 2, z1 - w * 0.8)])
    K.relief('trim', x, y, nx, ny, -0.1, 0.14, [(-w / 2 - 0.3, z1 - w * 0.8), (0.0, z1 + 0.3), (w / 2 + 0.3, z1 - w * 0.8), (w / 2, z1 - w * 0.8), (0.0, z1), (-w / 2, z1 - w * 0.8)])


def drum(cx, cy, r, z0, z1, n, rise):
    """A drum of n sides with a blind arcade on colonnettes and windows in every other arch, under its cone."""
    pts = [(cx + r * math.cos(math.pi / n + k * 2 * math.pi / n), cy + r * math.sin(math.pi / n + k * 2 * math.pi / n)) for k in range(n)]
    K.solid('stone', pts, z0, z1)
    K.band('trim', pts, z1 - 0.4, z1, 0.3)
    K.band('trim', pts, z0, z0 + 0.4, 0.2)
    rin, side = r * math.cos(math.pi / n), 2 * r * math.sin(math.pi / n)
    wh = z1 - z0 - 1.6
    for k in range(n):
        a = k * 2 * math.pi / n
        c, s_ = math.cos(a), math.sin(a)
        x, y = cx + rin * c, cy + rin * s_
        K.opening('recess', x, y, z0 + 0.7, side - 0.45, wh, c, s_, 'round', 0.08)
        K.relief('trim', x, y, c, s_, -0.1, 0.14, [(u, z0 + 0.7 + zz) for u, zz in Kit.arch_band(side - 0.12, wh + 0.15, side - 0.45, wh, 'round')])
        if k % 2 == 1:
            K.opening('dark', x, y, z0 + 1.6, 0.45, wh * 0.5, c, s_, 'round', 0.3)
    K.polygon_roof('roof', [(cx + (r + 0.4) * math.cos(math.pi / n + k * 2 * math.pi / n), cy + (r + 0.4) * math.sin(math.pi / n + k * 2 * math.pi / n)) for k in range(n)],
                   (cx, cy, z1 + rise), z1 - 0.05)


# ------------------------------------------------------------------ the Church of the Holy Sign
X0, X1, HW, ARM, LOW, HIGH = -8.0, 8.0, 6.6, 3.7, 9.0, 12.0
K.box('stone', X0, -HW, X1, HW, -0.2, LOW)
K.plinth('trim', rect(X0, -HW, X1, HW), h=0.9, out=0.3)
K.cornice('trim', rect(X0, -HW, X1, HW), LOW, out=0.35, h=0.45)
K.box('stone', X0, -ARM, X1, ARM, LOW - 0.5, HIGH)
K.box('stone', -ARM, -HW, ARM, HW, LOW - 0.5, HIGH)
K.cornice('trim', rect(X0, -ARM, X1, ARM), HIGH, out=0.35, h=0.45)
K.cornice('trim', rect(-ARM, -HW, ARM, HW), HIGH, out=0.35, h=0.45)
gable_x(X0, X1, -ARM, ARM, HIGH, HIGH + 3.4)
gable_y(-HW, HW, -ARM, ARM, HIGH, HIGH + 3.4)
for xa, xb in ((X0, -ARM), (ARM, X1)):                                                            # the corners' lean-to roofs
    for sy in (-1.0, 1.0):
        K.prism_x('roof', xa - 0.35, xb + 0.35, [(sy * (HW + 0.5), LOW - 0.2), (sy * ARM, LOW + 1.7), (sy * ARM, LOW + 1.95), (sy * (HW + 0.5), LOW + 0.05)])
for y in (-2.2, 2.2):                                                                             # the east wall: two niches, the window, the founders
    niche(X0, y, 0.9, 8.4, 1.3, -1.0, 0.0)
window(X0, 0.0, 4.6, -1.0, 0.0, 0.7, 2.6)
K.opening('recess', X0, 0.0, HIGH + 0.25, 2.4, 1.7, -1.0, 0.0, 'rect', 0.1)
for y in (-0.55, 0.55):
    K.relief('trim', X0, y, -1.0, 0.0, -0.05, 0.16, [(-0.3, HIGH + 0.35), (0.3, HIGH + 0.35), (0.2, HIGH + 1.4), (0.0, HIGH + 1.75), (-0.2, HIGH + 1.4)])
K.relief('trim', X0, 0.0, -1.0, 0.0, -0.05, 0.2, [(-0.3, HIGH + 1.0), (0.3, HIGH + 1.0), (0.3, HIGH + 1.6), (0.0, HIGH + 1.9), (-0.3, HIGH + 1.6)])
for x, y, nx, ny in ((0.0, -HW, 0.0, -1.0), (0.0, HW, 0.0, 1.0)):
    window(x, y, 7.0, nx, ny, 0.6, 2.2)
    K.opening('dark', x, y, HIGH + 0.6, 0.35, 1.2, nx, ny, 'round', 0.3)
for x in (-6.0, 6.0):
    window(x, -HW, 3.6, 0.0, -1.0, 0.5, 1.8)
K.portal(0.0, -HW, 0.0, 1.8, 3.2, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', step=0.35)
K.box('stone', -3.7, -3.7, 3.7, 3.7, HIGH, HIGH + 2.5)
K.cornice('trim', rect(-3.7, -3.7, 3.7, 3.7), HIGH + 2.5, out=0.3, h=0.45)
drum(0.0, 0.0, 3.5, HIGH + 2.3, HIGH + 8.6, 12, 4.4)
K.spire(0.0, 0.0, HIGH + 12.9, 0.05, 1.5, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='domeCross')

# ------------------------------------------------------------------ the gavit and its light-hole's lantern
GX0, GX1, GW, GH = X1, 20.0, 8.0, 9.5
K.box('stone', GX0, -GW, GX1, GW, -0.2, GH)
K.plinth('trim', rect(GX0, -GW, GX1, GW), h=0.9, out=0.3)
K.cornice('trim', rect(GX0, -GW, GX1, GW), GH, out=0.35, h=0.45)
K.hip('roof', GX0, -GW, GX1, GW, GH, 1.6, over=0.4)
K.box('stone', GX0 + 2.0, -GW + 2.0, GX1 - 2.0, GW - 2.0, GH + 0.8, GH + 2.0)                    # the roof's step
K.hip('roof', GX0 + 2.0, -GW + 2.0, GX1 - 2.0, GW - 2.0, GH + 2.0, 1.2, over=0.3)
LX = (GX0 + GX1) / 2
LANTERN = [(LX + 1.5 * math.cos(k * math.pi / 3), 1.5 * math.sin(k * math.pi / 3)) for k in range(6)]
K.solid('stone', LANTERN, GH + 2.6, GH + 4.6)
for k in range(6):
    a = math.pi / 6 + k * math.pi / 3
    K.opening('dark', LX + 1.3 * math.cos(a), 1.3 * math.sin(a), GH + 2.9, 0.7, 1.3, math.cos(a), math.sin(a), 'round', 0.35)
K.polygon_roof('roof', [(LX + 1.9 * math.cos(k * math.pi / 3), 1.9 * math.sin(k * math.pi / 3)) for k in range(6)], (LX, 0.0, GH + 6.4), GH + 4.55)
for x in (11.0, 17.0):
    window(x, -GW, 4.0, 0.0, -1.0, 0.5, 1.6)
K.portal(LX, -GW, 0.0, 2.0, 3.4, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='shade', step=0.3)

# ------------------------------------------------------------------ the bell tower, the refectory, St Gregory's chapel and the cross-stones
BX, BY = -15.0, 10.0
K.box('stone', BX - 3.2, BY - 3.2, BX + 3.2, BY + 3.2, -0.2, 7.5)
K.cornice('trim', rect(BX - 3.2, BY - 3.2, BX + 3.2, BY + 3.2), 7.5, out=0.3, h=0.4)
K.hip('roof', BX - 3.2, BY - 3.2, BX + 3.2, BY + 3.2, 7.5, 1.2, over=0.35)
K.box('stone', BX - 2.3, BY - 2.3, BX + 2.3, BY + 2.3, 7.4, 12.0)
K.cornice('trim', rect(BX - 2.3, BY - 2.3, BX + 2.3, BY + 2.3), 12.0, out=0.3, h=0.4)
for x, y, nx, ny in ((BX, BY - 3.2, 0.0, -1.0), (BX - 3.2, BY, -1.0, 0.0)):
    window(x, y, 3.0, nx, ny, 0.5, 1.6)
for x, y, nx, ny in ((BX, BY - 2.3, 0.0, -1.0), (BX - 2.3, BY, -1.0, 0.0), (BX + 2.3, BY, 1.0, 0.0), (BX, BY + 2.3, 0.0, 1.0)):
    window(x, y, 9.0, nx, ny, 0.45, 1.5)
for k in range(6):                                                                                # the open belfry on its colonnettes
    a = k * math.pi / 3
    column(f'belfryCol{k}', M['hpTrim'], *PL.xy(BX + 1.45 * math.cos(a), BY + 1.45 * math.sin(a)), PL.p(0, 0, 12.0).z, 2.6 * S, 0.2 * S, cap_mat=M['hpTrim'], segs=10)
lathe('belfryFloor', M['hpTrim'], [(1.9 * S, 0.0), (1.9 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(BX, BY, 11.95), segs=24)
lathe('belfryRing', M['hpTrim'], [(1.9 * S, 0.0), (1.9 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(BX, BY, 14.6), segs=24)
K.polygon_roof('roof', [(BX + 2.2 * math.cos(math.pi / 6 + k * math.pi / 3), BY + 2.2 * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)], (BX, BY, 17.4), 14.95)
K.spire(BX, BY, 17.3, 0.05, 1.2, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='belfryCross')
RX0, RX1, RY0, RY1 = -3.0, 15.0, 12.0, 18.0                                                        # the refectory
K.box('stone', RX0, RY0, RX1, RY1, -0.2, 6.0)
K.cornice('trim', rect(RX0, RY0, RX1, RY1), 6.0, out=0.3, h=0.4)
gable_x(RX0, RX1, RY0, RY1, 6.0, 8.6)
CX0, CX1, CY0, CY1 = 13.5, 18.5, -18.0, -13.5                                                       # St Gregory's chapel
K.box('stone', CX0, CY0, CX1, CY1, -0.2, 5.2)
K.cornice('trim', rect(CX0, CY0, CX1, CY1), 5.2, out=0.3, h=0.35)
gable_x(CX0, CX1, CY0, CY1, 5.2, 7.2)
K.opening('door', CX1, (CY0 + CY1) / 2, 0.0, 1.0, 2.0, 1.0, 0.0, 'round', 0.3)
window(CX0, (CY0 + CY1) / 2, 2.2, -1.0, 0.0, 0.4, 1.2)
window((CX0 + CX1) / 2, CY0, 2.2, 0.0, -1.0, 0.4, 1.2)
for x in (-9.0, -6.6, -4.2, 4.4, 6.8):                                                              # the cross-stones
    y = -8.7
    K.box('trim', x - 0.75, y - 0.4, x + 0.75, y + 0.4, -0.2, 0.45)
    K.box('stone', x - 0.55, y - 0.14, x + 0.55, y + 0.14, 0.45, 2.4)
    K.relief('trim', x, y - 0.14, 0.0, -1.0, -0.05, 0.08, [(-0.08, 0.8), (0.08, 0.8), (0.08, 1.6), (0.32, 1.6), (0.32, 1.76), (0.08, 1.76), (0.08, 2.1),
                                                           (-0.08, 2.1), (-0.08, 1.76), (-0.32, 1.76), (-0.32, 1.6), (-0.08, 1.6)])

# ------------------------------------------------------------------ the path, trees and people
slab('path', M['hpPath'], [PL.xy(x, y) for x, y in ((-1.4, -40.0), (1.4, -40.0), (1.4, -HW - 0.3), (-1.4, -HW - 0.3))], G - 0.003, G, margin=0.005)
slab('gavitPath', M['hpPath'], [PL.xy(x, y) for x, y in ((1.4, -12.6), (LX + 1.4, -12.6), (LX + 1.4, -GW - 0.3), (LX - 1.4, -GW - 0.3), (LX - 1.4, -10.0), (1.4, -10.0))],
     G - 0.003, G, margin=0.005)
for x, y in ((-8.0, 20.0), (22.0, 6.0), (24.0, -6.0), (20.0, 15.0)):
    if PL.r(x, y) + 3.0 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(8.0, 10.0) * S, r=3.0 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-1.0, 1.0), rng.uniform(-22.0, -9.0)) for _ in range(5)] + [(rng.uniform(3.0, 13.0), rng.uniform(-12.2, -10.4)) for _ in range(4)],
         PL.people_scale(), seed=441)

K.build({'stone': M['hpBasalt'], 'trim': M['hpTrim'], 'recess': M['hpRecess'], 'roof': M['hpRoof'], 'glass': M['window'], 'dark': M['shadow'],
         'shade': M['shadow'], 'door': M['door'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('haghpat')
