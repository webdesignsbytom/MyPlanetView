# Úbeda and Baeza (the Renaissance monumental ensembles) in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: Úbeda's Plaza Vázquez de Molina in golden sandstone. At its east end
# the Sacra Capilla del Salvador facing down the plaza: its carved west front between two turreted
# towers, the deep portal in its orders, columns, niches and the relief field above under a pediment; the
# nave with its buttresses and high windows, the round chapel behind under its tiled dome and lantern,
# the bell tower to the north, the sacristy to the south. On the plaza's north side the Palacio de las
# Cadenas (Vázquez de Molina's palace, now the town hall): its long classical front in three storeys of
# pilasters, pedimented windows on the main floor, oval windows above, the portal with its balcony, the
# two corner towers, and the chains hung between stone posts before it that give it its name; beside it a
# palace with an open gallery under its eaves. The plaza paved, its long garden of box-edged beds and
# orange trees, the fountain at its west end; the Deán Ortega palace by the chapel, whitewashed houses
# and tiled roofs behind; to the south the town's parapet over the olive groves; people.
# Liberties: the plaza drawn shorter and its south side (Santa María, the Mancera palace) left out, so
# the two great buildings show across it; the Deán Ortega palace moved round to the chapel's south.
# Run: blender -b --factory-startup -P ubeda-and-baeza.py -- out-1024.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise
import hq

setup(base=False)
rng = random.Random(1540)
PL = Plan(0.026, origin=(12.0, 6.0))
S = PL.S
WALL_Y = -23.0                                   # the town's parapet over the olive groves

M['ubStone'] = material('ubStone', '#d6b47c', 0.85, vary='#c9a56d', vary_scale=22, bump=0.2, bump_scale=200)
M['ubCarved'] = material('ubCarved', '#c49d64', 0.85, vary='#b8915a', vary_scale=30, bump=0.6, bump_scale=400)
M['ubTile'] = cavity(banded(material('ubTile', '#b5714a', 0.7, vary='#a76443', vary_scale=40), 'X', 0.314 / (0.28 * S), strength=0.3), 0.02, 0.5)
M['ubWhite'] = material('ubWhite', '#efe9dc', 0.85, vary='#e6dfd0', vary_scale=20)
M['ubShade'] = material('ubShade', '#3b3229', 0.9)
M['ubDoor'] = material('ubDoor', '#5b3f29', 0.6, vary='#4f3623', vary_scale=20)
M['ubIron'] = material('ubIron', '#4a4643', 0.5, metallic=0.4)
M['ubGlass'] = material('ubGlass', '#3e4650', 0.2)
M['ubHedge'] = material('ubHedge', '#4d7a36', 0.9, vary='#588540', vary_scale=40, bump=0.5, bump_scale=150)
M['ubWater'] = material('ubWater', '#7fb4c4', 0.1)
M['ubFruit'] = material('ubFruit', '#e08a2c', 0.6)
M['ubRelief'] = material('ubRelief', '#a67c4a', 0.85, vary='#977042', vary_scale=40, bump=0.9, bump_scale=500)
OLIVES = ('#76855f', '#86926f', '#6a7756')


def nz(x, y, s):
    return noise.noise(Vector((x, y, s)))


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: the town paved, the garden's beds, the olive groves' tilled earth
BEDS = [(-24.0 + 9.5 * k, -4.6, -16.0 + 9.5 * k, 4.6) for k in range(4)]
PARADOR = (30.0, -32.0, 48.0, -15.0)


GROVES = (([(-27.0, -62.0), (-6.5, -62.0), (-6.5, -26.0), (-27.0, -26.0)], 56.0),          # three olive groves below the walls, each its own
          ([(-2.5, -62.0), (27.5, -62.0), (27.5, -26.0), (-2.5, -26.0)], 62.0),           # rows, lanes of grass between them
          ([(31.5, -62.0), (72.0, -62.0), (72.0, -26.0), (51.0, -26.0), (51.0, -35.5), (31.5, -35.5)], 52.0))
ROW, STEP = 6.0, 2.8
CLUMPS = ((-33.0, -16.0, 3.5), (-3.0, -18.0, 3.5))                                    # two tree clumps on the promenade by the parapet


def olive_ground(mx, my):
    return my < WALL_Y - 0.6 and not (PARADOR[0] - 1 < mx < PARADOR[2] + 1 and my > PARADOR[1] - 1)


def inside(poly, x, y):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def in_grove(mx, my):
    return any(inside(poly, mx, my) for poly, _ in GROVES)


class Ground(Land):
    def pick(self, z, nzv, x, y):
        mx, my = to_m(x, y)
        if olive_ground(mx, my):
            if math.hypot(x, y) > PLINTH_R - 0.03:
                return 0
            return self.i['soil'] if in_grove(mx, my) else 0
        if any(math.hypot(mx - cx, my - cy) < r + 0.8 for cx, cy, r in CLUMPS):
            return 0
        if any(x0 + 0.5 < mx < x1 - 0.5 and y0 + 0.5 < my < y1 - 0.5 for x0, y0, x1, y1 in BEDS):
            return 0
        return self.i['pave']


land = Ground(base=lambda x, y: 0.0, grass=('#9fa062', '#a8a66a'), earth='#b4955f')
land.i = {'pave': land.mat(material('ubPave', '#cdb487', 0.9, vary='#c2a87b', vary_scale=14, bump=0.2, bump_scale=300)),
          'soil': land.mat(material('ubSoil', '#b4955f', 0.95, vary='#a8895a', vary_scale=30, bump=0.4, bump_scale=200))}
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ the pieces of a front
def face(role, x, y, nx, ny, u0, u1, z0, z1, d):
    """A flat band on a wall about (x, y) facing (nx, ny), from u0 to u1 along it, standing d metres out."""
    K.relief(role, x, y, nx, ny, -0.1, d, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def oculus(x, y, nx, ny, z, rw, rh):
    """An oval window in its carved frame."""
    for role, f, d in (('carved', 1.0, 0.22), ('shade', 0.62, 0.3)):
        K.relief(role, x, y, nx, ny, -0.1, d, [(f * rw * math.cos(2 * math.pi * k / 20), z + f * rh * math.sin(2 * math.pi * k / 20)) for k in range(20)])


def dome(name, x, y, z, r, rise, mat, segs=32):
    lathe(name, mat, [(r * math.cos(t * math.pi / 20) * S, rise * math.sin(t * math.pi / 20) * S) for t in range(10)] + [(0.0, rise * S)],
          PL.p(x, y, z), segs=segs, smooth=True)


def finial(name, x, y, z, h):
    cylinder(name, M['ubIron'], 0.06 * S, h * S, PL.p(x, y, z), segs=6)
    K.box('iron', x - 0.45, y - 0.05, x + 0.45, y + 0.05, z + h * 0.7, z + h * 0.7 + 0.12)


# ------------------------------------------------------------------ the Palacio de las Cadenas
CX0, CY0, CX1, CY1, CH = -32.0, 16.0, 6.0, 34.0, 16.0
K.box('stone', CX0, CY0, CX1, CY1, -0.3, CH)
K.cornice('stone', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], CH, 0.8, 1.0)
K.hip('tile', CX0, CY0, CX1, CY1, CH, 4.5, 0.5)
TOWERS = ((CX0 - 0.3, CX0 + 5.5), (CX1 - 5.5, CX1 + 0.3))                         # set proud of the body's ends, so no face is shared
TH = 21.5
for tx0, tx1 in TOWERS:                                                               # the corner towers
    K.box('stone', tx0, CY0 - 0.6, tx1, CY0 + 5.0, -0.3, TH)
    K.cornice('stone', [(tx0, CY0 - 0.6), (tx1, CY0 - 0.6), (tx1, CY0 + 5.0), (tx0, CY0 + 5.0)], TH, 0.5, 0.7)
    K.hip('tile', tx0, CY0 - 0.6, tx1, CY0 + 5.0, TH, 3.0, 0.4)
    tc = (tx0 + tx1) / 2
    for z0, z1 in ((5.4, 5.8), (10.8, 11.2), (16.0, 16.4)):
        face('stone', tc, CY0 - 0.6, 0.0, -1.0, -2.75, 2.75, z0, z1, 0.22)
    for u in (-2.5, 2.5):
        face('carved', tc, CY0 - 0.6, 0.0, -1.0, u - 0.25, u + 0.25, 0.0, TH - 0.7, 0.16)
    for z, h, hood in ((1.4, 2.2, None), (6.4, 2.8, 'cornice'), (11.8, 2.6, 'cornice'), (17.2, 2.3, 'cornice')):
        K.window(tc, CY0 - 0.6, z, 1.3, h, 0.0, -1.0, 'rect', frame='carved', glass='glass', hood=hood)
for y in (24.5, 29.5):                                                          # the palace's west end, to the lane
    for z, h, hood in ((1.4, 2.2, None), (6.4, 2.8, 'cornice'), (11.8, 2.2, 'cornice')):
        K.window(CX0, y, z, 1.3, h, -1.0, 0.0, 'rect', frame='carved', glass='glass', hood=hood)
for z, h, hood in ((1.4, 2.2, None), (6.4, 2.8, 'cornice'), (11.8, 2.6, 'cornice'), (17.2, 2.3, 'cornice')):   # the west tower's side
    K.window(CX0 - 0.3, CY0 + 2.2, z, 1.3, h, -1.0, 0.0, 'rect', frame='carved', glass='glass', hood=hood)
FX0, FX1 = CX0 + 5.5, CX1 - 5.5
BAY = (FX1 - FX0) / 7
for z0, z1 in ((5.4, 5.8), (10.8, 11.2)):
    face('stone', (FX0 + FX1) / 2, CY0, 0.0, -1.0, -(FX1 - FX0) / 2, (FX1 - FX0) / 2, z0, z1, 0.25)
for k in range(1, 7):                                                                 # the pilasters, storey on storey
    px = FX0 + k * BAY
    for z0, z1 in ((0.4, 5.4), (5.8, 10.8), (11.2, 15.0)):
        face('stone', px, CY0, 0.0, -1.0, -0.28, 0.28, z0, z1, 0.22)
        face('carved', px, CY0, 0.0, -1.0, -0.42, 0.42, z1 - 0.35, z1, 0.32)
for k in range(7):
    cx = FX0 + (k + 0.5) * BAY
    if k == 3:
        K.opening('carved', cx, CY0, -0.1, 3.2, 4.8, 0.0, -1.0, 'round', 0.3)          # the portal, its columns and balcony
        K.opening('door', cx, CY0, 0.0, 2.3, 4.1, 0.0, -1.0, 'round', 0.38)
        for u in (-1.9, 1.9):
            face('stone', cx, CY0, 0.0, -1.0, u - 0.3, u + 0.3, 0.0, 5.0, 0.55)
        face('carved', cx, CY0, 0.0, -1.0, -2.4, 2.4, 4.9, 5.4, 0.6)
        K.balcony(cx, CY0, 6.1, 3.0, 0.0, -1.0, depth=0.9, slab='stone', rail='iron')
        K.window(cx, CY0, 6.3, 1.5, 3.0, 0.0, -1.0, 'round', frame='carved', glass='glass', sill=False)
        face('relief', cx, CY0, 0.0, -1.0, -1.2, 1.2, 11.6, 14.6, 0.3)                 # the arms above
        K.relief('stone', cx, CY0, 0.0, -1.0, -0.1, 0.45, [(-0.8, 14.1), (0.8, 14.1), (0.8, 12.9), (0.0, 12.1), (-0.8, 12.9)])
        continue
    K.window(cx, CY0, 1.4, 1.3, 2.3, 0.0, -1.0, 'rect', frame='carved', glass='glass')
    K.window(cx, CY0, 6.3, 1.4, 2.9, 0.0, -1.0, 'rect', frame='carved', glass='glass', hood='pediment' if k % 2 else 'cornice')
    oculus(cx, CY0, 0.0, -1.0, 13.0, 0.75, 1.05)
POSTS = [CX0 + 2.0 + k * 3.4 for k in range(11)]                                      # the chains before it
for k, px in enumerate(POSTS):
    K.box('stone', px - 0.25, CY0 - 2.85, px + 0.25, CY0 - 2.35, -0.1, 0.95)
    K.box('stone', px - 0.32, CY0 - 2.92, px + 0.32, CY0 - 2.28, 0.95, 1.1)
    if k:
        a = POSTS[k - 1]
        tube(f'chain{k}', M['ubIron'], [PL.p(a + (px - a) * t, CY0 - 2.6, 0.85 - 0.3 * math.sin(math.pi * t)) for t in [j / 8 for j in range(9)]], 0.05 * S)

# ------------------------------------------------------------------ the palace beside it, its gallery under the eaves
PX0, PY0, PX1, PY1, PH = 8.0, 18.0, 27.0, 32.0, 12.0
K.box('stone', PX0, PY0, PX1, PY1, -0.3, PH)
K.cornice('stone', [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)], PH, 0.7, 0.8)
K.hip('tile', PX0, PY0, PX1, PY1, PH, 3.6, 0.5)
face('stone', (PX0 + PX1) / 2, PY0, 0.0, -1.0, -(PX1 - PX0) / 2, (PX1 - PX0) / 2, 4.6, 4.9, 0.2)
face('stone', (PX0 + PX1) / 2, PY0, 0.0, -1.0, -(PX1 - PX0) / 2, (PX1 - PX0) / 2, 8.6, 8.9, 0.2)
K.portal(PX0 + 6.0, PY0, 0.0, 2.2, 3.6, 0.0, -1.0, orders=2, shape='round', frame='carved', inner='stone', door='door')
for x in (PX0 + 2.4, PX0 + 10.0, PX0 + 13.6, PX0 + 17.0):
    K.window(x, PY0, 1.4, 1.2, 2.0, 0.0, -1.0, 'rect', frame='carved', glass='glass')
for x in (PX0 + 2.4, PX0 + 6.0, PX0 + 10.0, PX0 + 13.6, PX0 + 17.0):
    K.window(x, PY0, 5.4, 1.3, 2.5, 0.0, -1.0, 'rect', frame='carved', glass='glass', hood='cornice')
for k in range(10):
    K.opening('shade', PX0 + 1.0 + k * (PX1 - PX0 - 2.0) / 9, PY0, 9.2, 1.1, 1.9, 0.0, -1.0, 'round', 0.3)

# ------------------------------------------------------------------ the Sacra Capilla del Salvador
SX0, SX1, SW, SH = 30.0, 50.0, 8.0, 19.0
K.box('stone', SX0, -SW, SX1, SW, -0.3, SH)
K.prism_x('tile', SX0, SX1 + 0.5, [(-SW - 0.6, SH - 0.05), (0.0, SH + 5.0), (SW + 0.6, SH - 0.05)])
K.prism_x('stone', SX0 - 0.6, SX0 + 0.2, [(-SW - 1.0, SH - 0.4), (0.0, SH + 5.6), (SW + 1.0, SH - 0.4)])   # the pediment over the front
face('stone', SX0, 0.0, -1.0, 0.0, -SW, SW, SH - 1.0, SH - 0.3, 0.8)
for bx in (35.0, 40.5, 46.0):                                                         # the south flank: buttresses, high windows
    K.box('stone', bx - 0.6, -SW - 1.4, bx + 0.6, -SW + 0.1, -0.3, SH - 1.5)
for wx in (37.7, 43.2):
    K.window(wx, -SW, 11.5, 1.6, 4.2, 0.0, -1.0, 'round', frame='carved', glass='glass', sill=True)
for ty in (-1, 1):                                                                    # the two towers framing the front
    ty0, ty1 = (-SW - 3.4, -SW + 0.2) if ty < 0 else (SW - 0.2, SW + 3.4)
    K.box('stone', SX0 - 2.4, ty0, SX0 + 1.4, ty1, -0.3, 25.0)
    K.cornice('stone', [(SX0 - 2.4, ty0), (SX0 + 1.4, ty0), (SX0 + 1.4, ty1), (SX0 - 2.4, ty1)], 25.0, 0.4, 0.6)
    tcx, tcy = SX0 - 0.5, (ty0 + ty1) / 2
    lathe(f'turretDrum{ty}', M['ubStone'], [(1.5 * S, 0.0), (1.5 * S, 1.4 * S)], PL.p(tcx, tcy, 24.9), segs=24)
    dome(f'turretDome{ty}', tcx, tcy, 26.2, 1.6, 1.6, M['ubTile'], 24)
    finial(f'turretCross{ty}', tcx, tcy, 27.7, 1.4)
    for z in (13.5, 19.5):
        K.window(SX0 - 2.4, tcy, z, 0.9, 2.2, -1.0, 0.0, 'round', frame='carved', glass='glass', sill=False)
    K.window(SX0 - 0.5, ty0 if ty < 0 else ty1, 19.5, 0.9, 2.2, 0.0, float(ty), 'round', frame='carved', glass='glass', sill=False)
K.portal(SX0, 0.0, 0.0, 4.4, 7.6, -1.0, 0.0, orders=3, shape='round', frame='carved', inner='stone', door='door')
for u in (-5.0, -3.7, 3.7, 5.0):                                                      # the columns, niches and the relief field
    face('stone', SX0, 0.0, -1.0, 0.0, u - 0.32, u + 0.32, 0.0, 10.4, 0.7)
    face('relief', SX0, 0.0, -1.0, 0.0, u - 0.45, u + 0.45, 9.9, 10.4, 0.85)
for u in (-4.35, 4.35):
    for z in (2.0, 6.0):
        K.opening('shade', SX0, -u, z, 0.75, 2.4, -1.0, 0.0, 'round', 0.5)
face('relief', SX0, 0.0, -1.0, 0.0, -6.0, 6.0, 10.4, 11.3, 0.95)
face('relief', SX0, 0.0, -1.0, 0.0, -3.4, 3.4, 11.3, 17.2, 0.4)
K.opening('shade', SX0, 0.0, 11.9, 2.4, 4.4, -1.0, 0.0, 'round', 0.9)
oculus(SX0 - 0.6, 0.0, -1.0, 0.0, 19.8, 1.0, 1.0)
for u in (-7.0, 7.0):
    K.window(SX0, -u, 12.6, 1.2, 3.0, -1.0, 0.0, 'round', frame='carved', glass='glass', sill=False)
RCX, RR = 56.0, 8.0                                                                   # the round chapel under its dome
lathe('rotunda', M['ubStone'], [(RR * S, 0.0), (RR * S, 20.6 * S)], PL.p(RCX, 0.0, -0.3), segs=48)
lathe('rotundaCornice', M['ubStone'], [((RR + 0.6) * S, 0.0), ((RR + 0.6) * S, 0.9 * S), ((RR - 0.5) * S, 0.9 * S)], PL.p(RCX, 0.0, 19.5), segs=48)
dome('rotundaDome', RCX, 0.0, 20.3, RR, 7.6, M['ubTile'], 48)
for k in range(12):
    a = 2 * math.pi * k / 12
    K.turned_box('stone', RCX + (RR + 0.1) * math.cos(a), (RR + 0.1) * math.sin(a), 0.8, 0.5, 0.0, 19.6, a + math.pi / 2)
for k in range(4):
    a = math.radians(195 + k * 30)
    K.opening('shade', RCX + RR * math.cos(a), RR * math.sin(a), 12.4, 1.6, 3.8, math.cos(a), math.sin(a), 'round', 0.4)
lathe('lantern', M['ubStone'], [(1.7 * S, 0.0), (1.7 * S, 3.0 * S), (2.0 * S, 3.0 * S), (2.0 * S, 3.4 * S), (0.0, 3.4 * S)], PL.p(RCX, 0.0, 27.4), segs=24)
for k in range(6):
    a = 2 * math.pi * k / 6
    K.opening('shade', RCX + 1.7 * math.cos(a), 1.7 * math.sin(a), 28.0, 0.7, 1.8, math.cos(a), math.sin(a), 'round', 0.3)
dome('lanternDome', RCX, 0.0, 30.8, 1.8, 1.4, M['ubTile'], 24)
finial('lanternCross', RCX, 0.0, 32.1, 2.0)
BX0, BY0, BX1, BY1, BH = 43.0, SW, 49.0, SW + 6.0, 26.0                              # the bell tower
K.box('stone', BX0, BY0 - 0.2, BX1, BY1, -0.3, BH)
K.cornice('stone', [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)], BH, 0.5, 0.7)
K.band('stone', [(BX0, BY0 - 0.2), (BX1, BY0 - 0.2), (BX1, BY1), (BX0, BY1)], 20.2, 20.6, 0.2)
for nx, ny, cx, cy in ((-1.0, 0.0, BX0, (BY0 + BY1) / 2), (0.0, -1.0, (BX0 + BX1) / 2, BY0 - 0.2), (0.0, 1.0, (BX0 + BX1) / 2, BY1),
                       (1.0, 0.0, BX1, (BY0 + BY1) / 2)):
    for s in (-1.3, 1.3):
        K.opening('carved', cx - ny * s, cy + nx * s, 21.2, 1.7, 3.9, nx, ny, 'round', 0.3)
        K.opening('shade', cx - ny * s, cy + nx * s, 21.4, 1.2, 3.5, nx, ny, 'round', 0.4)
lathe('belfryDrum', M['ubStone'], [(2.3 * S, 0.0), (2.3 * S, 2.2 * S)], PL.p((BX0 + BX1) / 2, (BY0 + BY1) / 2, BH - 0.1), segs=24)
dome('belfryDome', (BX0 + BX1) / 2, (BY0 + BY1) / 2, BH + 2.0, 2.4, 2.2, M['ubTile'], 24)
finial('belfryCross', (BX0 + BX1) / 2, (BY0 + BY1) / 2, BH + 4.1, 2.0)
K.box('stone', 36.0, -SW - 6.0, 48.0, -SW + 0.2, -0.3, 11.0)                          # the sacristy
K.cornice('stone', [(36.0, -SW - 6.0), (48.0, -SW - 6.0), (48.0, -SW), (36.0, -SW)], 11.0, 0.5, 0.6)
K.hip('tile', 36.0, -SW - 6.0, 48.0, -SW, 11.0, 2.6, 0.4)

# ------------------------------------------------------------------ the Deán Ortega palace by the chapel
DX0, DY0, DX1, DY1 = PARADOR
K.box('stone', DX0, DY0, DX1, DY1, -0.3, 13.0)
K.cornice('stone', [(DX0, DY0), (DX1, DY0), (DX1, DY1), (DX0, DY1)], 13.0, 0.7, 0.8)
K.hip('tile', DX0, DY0, DX1, DY1, 13.0, 4.0, 0.5)
for z0 in (4.3, 8.6):
    face('stone', DX0, (DY0 + DY1) / 2, -1.0, 0.0, -(DY1 - DY0) / 2, (DY1 - DY0) / 2, z0, z0 + 0.3, 0.2)
    face('stone', (DX0 + DX1) / 2, DY0, 0.0, -1.0, -(DX1 - DX0) / 2, (DX1 - DX0) / 2, z0, z0 + 0.3, 0.2)
for z, h, hood in ((1.3, 2.0, None), (5.2, 2.5, 'cornice'), (9.4, 2.1, 'cornice')):
    for y in (DY0 + 2.5, DY0 + 6.5, DY0 + 10.5, DY0 + 14.5):
        K.window(DX0, y, z, 1.2, h, -1.0, 0.0, 'rect', frame='carved', glass='glass', hood=hood)
    for x in (DX0 + 2.5, DX0 + 6.8, DX0 + 11.2, DX0 + 15.5):
        K.window(x, DY0, z, 1.2, h, 0.0, -1.0, 'rect', frame='carved', glass='glass', hood=hood)

# ------------------------------------------------------------------ the town behind: whitewashed houses under tiled roofs
for x0, y0, x1, y1, h, front in ((-22.0, 36.0, -8.0, 46.0, 10.0, (0.0, -1.0)), (-6.0, 36.0, 8.0, 46.0, 9.0, (0.0, -1.0)),
                                 (10.0, 34.0, 26.0, 44.0, 10.0, (0.0, -1.0)), (29.0, 16.0, 41.0, 28.0, 9.5, (0.0, -1.0)),
                                 (50.0, 16.0, 60.0, 28.0, 9.0, (-1.0, 0.0))):
    K.house(x0, y0, x1, y1, h, 'white', roof='tile', trim='stone', front=front, roof_kind='hip', door='door', glass='glass')
K.house(-42.0, -5.0, -36.0, 9.0, 8.5, 'stone', roof='tile', trim='carved', front=(0.0, -1.0), roof_kind='hip', door='door', glass='glass')
for y in (-1.5, 2.5, 6.5):                                                            # a golden-stone house on the plaza's west side
    for z, h in ((1.5, 1.9), (5.2, 2.0)):
        K.window(-42.0, y, z, 1.0, h, -1.0, 0.0, 'rect', frame='carved', glass='glass')

# ------------------------------------------------------------------ the plaza's garden, its fountain; the parapet over the olive groves
for x0, y0, x1, y1 in BEDS:
    K.band('stone', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.1, 0.35, -0.3)
    K.band('hedge', [(x0 + 0.3, y0 + 0.3), (x1 - 0.3, y0 + 0.3), (x1 - 0.3, y1 - 0.3), (x0 + 0.3, y1 - 0.3)], 0.0, 0.75, -0.5)
    for k in range(2):
        for v in (-2.2, 2.2):
            K.orange_tree(x0 + 2.4 + k * 3.7, v, h=4.6, r=1.7, name=f'orange{x0:.0f}{k}{v:.0f}')
lathe('fountain', M['ubStone'], [(2.6 * S, 0.0), (2.6 * S, 0.7 * S), (2.3 * S, 0.7 * S), (2.3 * S, 0.25 * S), (0.6 * S, 0.25 * S), (0.6 * S, 1.6 * S),
                                 (1.0 * S, 1.6 * S), (1.0 * S, 1.8 * S), (0.3 * S, 1.8 * S), (0.3 * S, 2.6 * S), (0.0, 2.6 * S)], PL.p(-31.0, 0.0, -0.1),
      segs=32)
cylinder('fountainWater', M['ubWater'], 2.3 * S, 0.35 * S, PL.p(-31.0, 0.0, 0.15), segs=32)
K.clipped('stone', [(-60.0, WALL_Y - 0.5), (DX0 + 0.2, WALL_Y - 0.5), (DX0 + 0.2, WALL_Y + 0.5), (-60.0, WALL_Y + 0.5)], -0.2, 1.1)
K.clipped('carved', [(-60.0, WALL_Y - 0.65), (DX0 + 0.2, WALL_Y - 0.65), (DX0 + 0.2, WALL_Y + 0.65), (-60.0, WALL_Y + 0.65)], 1.1, 1.3)
K.clipped('stone', [(DX1 - 0.2, WALL_Y - 0.5), (80.0, WALL_Y - 0.5), (80.0, WALL_Y + 0.5), (DX1 - 0.2, WALL_Y + 0.5)], -0.2, 1.1)
K.clipped('carved', [(DX1 - 0.2, WALL_Y - 0.65), (80.0, WALL_Y - 0.65), (80.0, WALL_Y + 0.65), (DX1 - 0.2, WALL_Y + 0.65)], 1.1, 1.3)


def olive_rows(x, y):
    """The olive groves: a tree every STEP metres along rows ROW metres apart, each grove's rows its own way, the
    rows running away from the eye so the tilled earth shows between them."""
    mx, my = to_m(x, y)
    for poly, deg in GROVES:
        if not inside(poly, mx, my):
            continue
        a = math.radians(deg)
        u, v = -mx * math.sin(a) + my * math.cos(a), mx * math.cos(a) + my * math.sin(a)
        cu, cv = (math.floor(u / ROW) + 0.5) * ROW, (math.floor(v / STEP) + 0.5) * STEP
        cx, cy = cv * math.cos(a) - cu * math.sin(a), cv * math.sin(a) + cu * math.cos(a)
        if not all(inside(poly, cx + ex, cy + ey) for ex, ey in ((1.2, 1.2), (-1.2, 1.2), (1.2, -1.2), (-1.2, -1.2))):
            return -1.0
        return 0.9 - math.hypot(u - cu, v - cv)
    return -1.0


wood(land, area=olive_rows, kind='broadleaf', size=0.04, density=1.0, cap=900, seed=9, colours=OLIVES, edge=0.0, gaps=0.0)
for k, (cx, cy, r) in enumerate(CLUMPS):
    wood(land, (*PL.xy(cx, cy), r * S), kind='broadleaf', size=0.034, density=1.5, cap=12, seed=31 + k)
wood(land, (*PL.xy(-36.5, 22.0), 4.0 * S), kind='conifer', size=0.03, density=1.4, cap=10, seed=13)

PEOPLE = [(-28.0, -9.0), (-20.0, 9.0), (-12.0, 11.5), (-6.0, -9.5), (2.0, 9.0), (9.0, -10.0), (16.0, 8.5), (22.0, -6.0), (25.0, 3.0), (-14.0, -14.0),
          (4.0, -16.0), (-30.0, 5.0)]
K.people(PEOPLE, PL.people_scale(1.5), seed=1540)
K.build({'stone': M['ubStone'], 'carved': M['ubCarved'], 'tile': M['ubTile'], 'white': M['ubWhite'], 'shade': M['ubShade'], 'door': M['ubDoor'],
         'iron': M['ubIron'], 'glass': M['ubGlass'], 'hedge': M['ubHedge'], 'fruit': M['ubFruit'],
         'relief': M['ubRelief']}, name='ubeda')
render('ubeda-and-baeza')
