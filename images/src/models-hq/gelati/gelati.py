# Gelati Monastery in the high-quality look (hq.py, parts.py), laid out in metres: David the Builder's
# Cathedral of the Virgin, founded in 1106, in golden dressed sandstone; its cross of gabled arms over
# the lower corners, the tall blind arcades on slender colonnettes down every face, the five-sided apse at
# the east, the porches south and west, and the high twelve-sided drum with its windows and arcades
# under a cone; the smaller domed church of St George; St Nicholas's church raised on its open arcade; the
# bell tower; roofs of red tiles; the stone wall, the wooded slope, lawns, paths and people.
# Run: blender -b --factory-startup -P gelati.py -- gelati-1024.png 1024 gelati.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(439)
PL = Plan(0.05, origin=(3.0, 0.0))
S = PL.S
M['glStone'] = cavity(ashlar('glStone', '#d6c290', '#c4af7d', '#cfba88', 0.5, 0.25, S), 0.02, 0.45)
M['glTrim'] = cavity(material('glTrim', '#e3d3a6', 0.7, vary='#dacb9c', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
M['glRecess'] = material('glRecess', '#c3ad7b', 0.85)
M['glTiles'] = banded(material('glTiles', '#a8553a', 0.7, vary='#984c34', vary_scale=14), 'Z', 1.0 / (0.3 * S), strength=0.35)
M['glWall'] = masonry('glWall', '#bfb193', '#968a6f', scale=70.0, vary='#b3a587')
M['glPath'] = material('glPath', '#d3c8ae', 0.95, vary='#c6ba9f', vary_scale=60, bump=0.15, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def gable_x(x0, x1, y0, y1, h, ridge, over=0.5):
    """Walls' gables and a tiled roof along x over the walls from y0 to y1, its gables at both ends."""
    cy, hw = (y0 + y1) / 2, (y1 - y0) / 2
    K.prism_x('stone', x0, x1, [(y0, h - 0.05), (y1, h - 0.05), (cy, ridge - 0.25)])
    K.prism_x('tiles', x0 - over, x1 + over, [(cy - hw - 0.6, h - 0.2), (cy, ridge), (cy + hw + 0.6, h - 0.2), (cy + hw + 0.6, h - 0.45), (cy, ridge - 0.25), (cy - hw - 0.6, h - 0.45)])


def gable_y(y0, y1, x0, x1, h, ridge, over=0.5):
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.prism_y('stone', y0, y1, [(x0, h - 0.05), (x1, h - 0.05), (cx, ridge - 0.25)])
    K.prism_y('tiles', y0 - over, y1 + over, [(cx - hw - 0.6, h - 0.2), (cx, ridge), (cx + hw + 0.6, h - 0.2), (cx + hw + 0.6, h - 0.45), (cx, ridge - 0.25), (cx - hw - 0.6, h - 0.45)])


def arcade(x0, y0, x1, y1, n, z, h):
    """A blind arcade along a wall from (x0, y0) to (x1, y1) (its normal to the right): n tall shallow
    arches on slender colonnettes."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    w = length / n
    for k in range(n):
        x, y = x0 + ux * w * (k + 0.5), y0 + uy * w * (k + 0.5)
        K.opening('recess', x, y, z, w - 0.4, h, nx, ny, 'round', 0.08)
        K.relief('trim', x, y, nx, ny, -0.1, 0.14, [(u, z + zz) for u, zz in Kit.arch_band(w - 0.1, h + 0.15, w - 0.4, h, 'round')])
    for k in range(n + 1):
        x, y = x0 + ux * w * k, y0 + uy * w * k
        K.relief('trim', x, y, nx, ny, -0.1, 0.16, [(-0.13, z), (0.13, z), (0.13, z + h - w / 2 + 0.2), (-0.13, z + h - w / 2 + 0.2)])


def drum(cx, cy, r, z0, z1, n, rise, name):
    """A drum of n sides with a tall window under an arch on every other face and blind arches on the
    rest, its cornice, and a cone of tiles with its cross."""
    pts = [(cx + r * math.cos(math.pi / n + k * 2 * math.pi / n), cy + r * math.sin(math.pi / n + k * 2 * math.pi / n)) for k in range(n)]
    K.solid('stone', pts, z0, z1)
    K.band('trim', pts, z1 - 0.45, z1, 0.3)
    K.band('trim', pts, z0, z0 + 0.5, 0.2)
    rin = r * math.cos(math.pi / n)
    side = 2 * r * math.sin(math.pi / n)
    for k in range(n):
        a = k * 2 * math.pi / n
        c, s_ = math.cos(a), math.sin(a)
        x, y = cx + rin * c, cy + rin * s_
        wh = (z1 - z0) - 2.0
        K.opening('recess', x, y, z0 + 0.9, side - 0.45, wh, c, s_, 'round', 0.08)
        K.relief('trim', x, y, c, s_, -0.1, 0.14, [(u, z0 + 0.9 + zz) for u, zz in Kit.arch_band(side - 0.15, wh + 0.15, side - 0.45, wh, 'round')])
        if k % 2 == 0:
            K.opening('dark', x, y, z0 + 1.8, side * 0.32, wh * 0.55, c, s_, 'round', 0.3)
    K.polygon_roof('tiles', [(cx + (r + 0.45) * math.cos(math.pi / n + k * 2 * math.pi / n), cy + (r + 0.45) * math.sin(math.pi / n + k * 2 * math.pi / n)) for k in range(n)],
                   (cx, cy, z1 + rise), z1 - 0.05)
    K.spire(cx, cy, z1 + rise - 0.1, 0.05, 1.6, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name=f'{name}Cross')


# ------------------------------------------------------------------ the Cathedral of the Virgin
X0, X1, HW, LOW, ARM, HIGH = -8.0, 10.0, 6.5, 10.0, 3.6, 13.5
CX = 0.0                                                                                          # the crossing
K.box('stone', X0, -HW, X1, HW, -0.2, LOW)
K.plinth('trim', rect(X0, -HW, X1, HW), h=0.8, out=0.25)
K.cornice('trim', rect(X0, -HW, X1, HW), LOW, out=0.4, h=0.5)
K.box('stone', X0, -ARM, X1, ARM, LOW - 0.5, HIGH)                                               # the arms rise over the corners
K.box('stone', CX - ARM, -HW, CX + ARM, HW, LOW - 0.5, HIGH)
K.cornice('trim', rect(X0, -ARM, X1, ARM), HIGH, out=0.4, h=0.5)
K.cornice('trim', rect(CX - ARM, -HW, CX + ARM, HW), HIGH, out=0.4, h=0.5)
gable_x(X0, X1, -ARM, ARM, HIGH, HIGH + 3.4)
gable_y(-HW, HW, CX - ARM, CX + ARM, HIGH, HIGH + 3.4)
for xa, xb in ((X0, CX - ARM), (CX + ARM, X1)):                                                    # the corners' lean-to roofs
    for sy in (-1.0, 1.0):
        K.prism_x('tiles', xa - 0.4, xb + 0.4, [(sy * (HW + 0.6), LOW - 0.2), (sy * ARM, LOW + 1.6), (sy * ARM, LOW + 1.85), (sy * (HW + 0.6), LOW + 0.05)])
for xa, xb in ((X0 + 0.2, CX - ARM - 0.2), (CX + ARM + 0.2, X1 - 0.2)):                              # blind arcades down the south side
    arcade(xa, -HW, xb, -HW, 3, 1.0, 7.6)
arcade(CX - ARM + 0.2, -HW, CX + ARM - 0.2, -HW, 3, 1.0, 10.8)
for ya, yb in ((-HW + 0.2, -ARM - 0.2), (ARM + 0.2, HW - 0.2)):                                    # and on the east corners beside the apse
    arcade(X0, yb, X0, ya, 2, 1.0, 7.6)
for x, y, nx, ny in ((CX, -HW, 0.0, -1.0), (X0, 0.0, -1.0, 0.0)):                                   # the gables' windows and crosses
    K.opening('trim', x, y, HIGH + 0.3, 1.1, 1.9, nx, ny, 'round', 0.3)
    K.opening('dark', x, y, HIGH + 0.45, 0.6, 1.5, nx, ny, 'round', 0.4)
K.apse(X0, 0.0, 3.4, 11.6, 2.2, 180.0, wall='stone', roof='tiles', trim='trim', recess='recess', sides=5, frieze=0, windows=(0.0,), window_w=0.6, window_h=2.6)
for k in range(5):                                                                                # blind arches on the apse's faces
    a = math.radians(180.0 - 72.0 + 36.0 * k)
    c, s_ = math.cos(a), math.sin(a)
    if k == 2:
        continue
    K.relief('trim', X0 + 3.4 * c, 3.4 * s_, c, s_, -0.1, 0.14, [(u, 1.2 + zz) for u, zz in Kit.arch_band(1.85, 8.8, 1.45, 8.6, 'round')])
    K.opening('recess', X0 + 3.4 * c, 3.4 * s_, 1.2, 1.45, 8.6, c, s_, 'round', 0.08)
K.box('stone', CX - 3.6, -3.6, CX + 3.6, 3.6, HIGH, HIGH + 3.6)                                    # the drum's square base
K.cornice('trim', rect(CX - 3.6, -3.6, CX + 3.6, 3.6), HIGH + 3.6, out=0.35, h=0.5)
drum(CX, 0.0, 3.35, HIGH + 3.5, HIGH + 11.5, 12, 3.6, 'dome')
PX0, PX1 = CX - 3.2, CX + 3.2                                                                      # the south porch
K.box('stone', PX0, -HW - 3.5, PX1, -HW, -0.2, 7.0)
K.cornice('trim', rect(PX0, -HW - 3.5, PX1, -HW), 7.0, out=0.35, h=0.45)
gable_y(-HW - 3.5, -HW, PX0, PX1, 7.0, 9.3)
K.opening('trim', CX, -HW - 3.5, 0.0, 3.4, 5.0, 0.0, -1.0, 'round', 0.35)
K.opening('dark', CX, -HW - 3.5, 0.0, 2.6, 4.6, 0.0, -1.0, 'round', 0.45)
K.relief('stone', CX, -HW - 3.5, 0.0, -1.0, -0.2, 0.12, [(-3.2, 7.0), (3.2, 7.0), (0.0, 9.05)])
NX1 = X1 + 4.0                                                                                    # the west narthex
K.box('stone', X1, -HW, NX1, HW, -0.2, 8.0)
K.cornice('trim', rect(X1, -HW, NX1, HW), 8.0, out=0.35, h=0.45)
K.prism_y('tiles', -HW - 0.5, HW + 0.5, [(X1 - 0.3, 9.6), (NX1 + 0.6, 7.8), (NX1 + 0.6, 7.55), (X1 - 0.3, 9.35)])
arcade(X1 + 0.2, -HW, NX1 - 0.2, -HW, 2, 1.0, 5.6)

# ------------------------------------------------------------------ St George's church, St Nicholas's church and the bell tower
GX0, GX1, GY0, GY1 = 17.0, 25.0, 4.0, 10.0
K.box('stone', GX0, GY0, GX1, GY1, -0.2, 7.0)
K.cornice('trim', rect(GX0, GY0, GX1, GY1), 7.0, out=0.35, h=0.45)
gable_x(GX0, GX1, GY0, GY1, 7.0, 9.4)
arcade(GX0 + 0.2, GY0, GX1 - 0.2, GY0, 4, 0.9, 4.8)
K.apse(GX0, (GY0 + GY1) / 2, 2.2, 6.6, 1.5, 180.0, wall='stone', roof='tiles', trim='trim', recess='recess', sides=5, windows=(0.0,), window_w=0.4, window_h=1.6)
K.box('stone', 19.4, 5.4, 22.6, 8.6, 8.2, 9.8)
drum(21.0, 7.0, 1.6, 9.6, 13.4, 8, 1.9, 'george')
NX, NY = -16.0, 11.0                                                                              # St Nicholas raised on its open arcade
BASE = rect(NX - 3.0, NY - 3.0, NX + 3.0, NY + 3.0)
K.box('stone', NX - 3.0, NY - 3.0, NX + 3.0, NY + 3.0, -0.2, 4.2)
for k in range(4):
    (x0, y0), (x1, y1) = BASE[k], BASE[(k + 1) % 4]
    K.row('dark', x0, y0, x1, y1, 2, 0.0, 2.0, 3.2, 'round', 0.4)
K.cornice('trim', rect(NX - 3.0, NY - 3.0, NX + 3.0, NY + 3.0), 4.2, out=0.3, h=0.4)
K.box('stone', NX - 2.0, NY - 2.0, NX + 2.0, NY + 2.0, 4.1, 8.0)
gable_x(NX - 2.0, NX + 2.0, NY - 2.0, NY + 2.0, 8.0, 9.6)
gable_y(NY - 2.0, NY + 2.0, NX - 2.0, NX + 2.0, 8.0, 9.6)
K.opening('dark', NX, NY - 2.0, 5.6, 0.5, 1.4, 0.0, -1.0, 'round', 0.3)
K.spire(NX, NY, 9.5, 0.05, 1.3, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='nicholasCross')
BX, BY = 14.0, -14.0                                                                              # the bell tower
K.box('stone', BX - 2.2, BY - 2.2, BX + 2.2, BY + 2.2, -0.2, 9.0)
K.cornice('trim', rect(BX - 2.2, BY - 2.2, BX + 2.2, BY + 2.2), 9.0, out=0.3, h=0.4)
for x, y, nx, ny in ((BX, BY - 2.2, 0.0, -1.0), (BX - 2.2, BY, -1.0, 0.0), (BX + 2.2, BY, 1.0, 0.0), (BX, BY + 2.2, 0.0, 1.0)):
    K.opening('dark', x, y, 0.0, 1.6, 2.8, nx, ny, 'round', 0.4)
    K.opening('trim', x, y, 5.6, 2.0, 2.9, nx, ny, 'round', 0.3)
    K.opening('dark', x, y, 5.75, 1.5, 2.6, nx, ny, 'round', 0.4)
K.hip('tiles', BX - 2.2, BY - 2.2, BX + 2.2, BY + 2.2, 9.0, 3.0, over=0.4)
K.spire(BX, BY, 11.9, 0.05, 1.2, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='bellCross')

# ------------------------------------------------------------------ the wall, the wooded slope, paths and people
for x0, y0, x1, y1 in ((-12.0, -20.0, 8.0, -19.2), (20.0, -20.0, 23.0, -19.2)):
    K.box('wall', x0, y0, x1, y1, -0.2, 2.4)
    K.box('trim', x0 - 0.05, y0 - 0.1, x1 + 0.05, y1 + 0.1, 2.4, 2.6)
slab('path', M['glPath'], [PL.xy(x, y) for x, y in ((8.0, -40.0), (20.0, -40.0), (20.0, -19.2), (8.0, -19.2))], G - 0.003, G, margin=0.005)
slab('yard', M['glPath'], [PL.xy(x, y) for x, y in ((-3.0, -19.2), (17.0, -19.2), (17.0, -HW - 3.6), (-3.0, -HW - 3.6))], G - 0.003, G, margin=0.005)
for x, y, h in ((-4.0, 20.0, 12.0), (8.0, 21.0, 11.0), (28.0, -4.0, 9.0), (-24.0, -2.0, 9.0), (30.0, 14.0, 10.0),
                (16.0, 19.0, 10.0), (-26.0, -12.0, 8.0)):
    if PL.r(x, y) + 3.0 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=h * S, r=3.2 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(9.0, 19.0), rng.uniform(-30.0, -12.0)) for _ in range(7)] + [(rng.uniform(-2.0, 6.0), rng.uniform(-17.0, -11.0)) for _ in range(3)],
         PL.people_scale(), seed=439)

K.build({'stone': M['glStone'], 'trim': M['glTrim'], 'recess': M['glRecess'], 'tiles': M['glTiles'], 'wall': M['glWall'], 'glass': M['window'],
         'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('gelati')
