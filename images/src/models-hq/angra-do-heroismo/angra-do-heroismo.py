# Angra do Heroísmo, Terceira (Azores), in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres: the old town where it meets its bay. The Sé, the archipelago's biggest church: its white front
# framed in black basalt between the two bell towers with their two orders of bell openings, clocks,
# corner pinnacles and tiled caps; the three-arched portico, the windows over it, the gable with the clock
# turret of 1782; the nave and its lower aisles under red tiles, round-headed windows in basalt frames, the
# chancel; its raised forecourt with steps down to the Rua da Sé. On the waterfront the Misericórdia church,
# white and basalt with its bell gable, on its steps facing the bay. The town hall on the Praça Velha with
# its arcade, pediment and turret. The houses of the town in rows along the streets: painted walls (white,
# yellow, salmon, blue, green, ochre), basalt or white corner pilasters, window frames and cornices, hipped
# red-tiled roofs. The basalt quay along the bay, the promenade, fishing boats moored, trees, people.
# The ground is one piece with the base (ground_tile): the bay at the turf's top, the town above it.
# Run: blender -b --factory-startup -P angra-do-heroismo.py -- angra-do-heroismo-1024.png 1024 angra-do-heroismo.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup(base=False)
rng = random.Random(1534)
PL = Plan(0.02, origin=(6.0, 12.0))
S = PL.S

M['agWhite'] = material('agWhite', '#f4f2ec', 0.8, vary='#e9e6dd', vary_scale=1.0 / (3.0 * S), bump=0.08, bump_scale=1.0 / (0.4 * S))
M['agBasalt'] = material('agBasalt', '#45474c', 0.85, vary='#3b3d42', vary_scale=1.0 / (1.5 * S), bump=0.2, bump_scale=1.0 / (0.3 * S))
M['agRoof'] = cavity(banded(material('agRoof', '#b6623b', 0.75, vary='#a45532', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S)), 'Z',
                            0.314 / (0.3 * S), strength=0.35), 0.02, 0.55)
M['agCap'] = cavity(banded(material('agCap', '#56616e', 0.45, vary='#4b5561', vary_scale=1.0 / (1.0 * S), coat=0.4), 'Z', 0.314 / (0.3 * S), strength=0.3), 0.02, 0.5)
M['agGlass'] = material('agGlass', '#2f3d4f', 0.3)
M['agDoor'] = material('agDoor', '#5a3a24', 0.6)
M['agDark'] = material('agDark', '#2b2c30', 0.9)
M['agClock'] = material('agClock', '#f1ede2', 0.5)
M['agIron'] = material('agIron', '#2a2a2d', 0.5, metallic=0.5)
M['agWater'] = material('agWater', '#2c5f86', 0.05, vary='#36709a', vary_scale=3, coat=0.7, bump=0.1, bump_scale=40)
M['agCobble'] = masonry('agCobble', '#8a8680', '#57544f', scale=1 / (0.7 * S), rough=0.9, vary='#9a958e')
M['agPave'] = masonry('agPave', '#d8d3c8', '#a39d92', scale=1 / (1.2 * S), rough=0.85, vary='#cdc7bb')
M['agRock'] = material('agRock', '#4a4b4f', 0.9, vary='#3d3e42', vary_scale=60, bump=0.5, bump_scale=160)
M['agHull'] = material('agHull', '#f2f1ec', 0.45, coat=0.3)
M['agHullBlue'] = material('agHullBlue', '#2a62b8', 0.45, coat=0.3)
M['agDeck'] = material('agDeck', '#9a7550', 0.7)
WALLS = {'white': '#f4f2ec', 'yellow': '#efcf6a', 'salmon': '#e8a487', 'blue': '#8db3dc', 'green': '#9cc79a', 'ochre': '#dba254'}
for key, col in WALLS.items():
    M['ag' + key] = material('ag' + key, col, 0.8, vary=col, vary_scale=1.0 / (3.0 * S), bump=0.08, bump_scale=1.0 / (0.4 * S))
WALL_PICK = ['white', 'white', 'white', 'yellow', 'yellow', 'salmon', 'blue', 'green', 'ochre']

TOWN = 1.6                                  # the town's ground above the bay
SHORE = -36.0                               # the quay's face
PROM = -28.0                                # the promenade's back, where the town begins
SQUARE = (-46.0, -14.0, 8.0, 26.0)          # the Praça Velha
ADRO = (-6.0, 34.0, -16.0, -8.0)            # the Sé's raised forecourt


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def inside(X, Y, box, m=0.0):
    return box[0] - m < X < box[1] + m and box[2] - m < Y < box[3] + m


def ground(X, Y):
    """The bay at the turf's top, the town TOWN metres above it, the quay's slope between."""
    return TOWN * smooth((Y - SHORE) / 2.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < SHORE + 0.15:
        return 0
    if Y < SHORE + 2.0:
        return 2
    if Y < PROM or inside(X, Y, SQUARE) or inside(X, Y, (ADRO[0], ADRO[1], PROM, ADRO[2])):
        return 3
    return 1


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['agWater'], M['agCobble'], M['agRock'], M['agPave']], pick, rings=360, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
# The town is drawn with its ground at 0 and lifted by TOWN at the end; the boats are drawn after, on the water at 0.


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def roof_y(y0, y1, xa, xb, eave, rise, over=0.5):
    """A gabled roof with its ridge along y: tiles over the eaves, the gable ends walled in white."""
    mid, top = (xa + xb) / 2, eave + rise
    K.prism_y('roof', y0 - over, y1 + over, [(xa - 0.6, eave - 0.2), (mid, top), (xb + 0.6, eave - 0.2), (xb + 0.6, eave - 0.5), (mid, top - 0.3), (xa - 0.6, eave - 0.5)])
    K.prism_y('white', y0, y1, [(xa, eave), (xb, eave), (mid, top - 0.4)])


def lean_to(x_out, x_in, y0, y1, z_out, z_in):
    """An aisle's roof leaning on the nave's wall, from its eave at x_out up to x_in."""
    s = 1.0 if x_in > x_out else -1.0
    K.prism_y('roof', y0 - 0.4, y1 + 0.4, [(x_out - s * 0.6, z_out - 0.2), (x_in, z_in), (x_in, z_in - 0.3), (x_out - s * 0.6, z_out - 0.5)])


def disc(name, mat, x, y, z, r, d):
    """A round disc standing d metres out of a wall facing -y, its middle at (x, y, z)."""
    cylinder(name, mat, r * S, d * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.radians(90), 4, 'X'))


def clock(name, x, y, z, r):
    """A clock on a wall facing -y: its basalt ring, white face and hands."""
    disc(name + 'Ring', M['agBasalt'], x, y, z, r + 0.3, 0.2)
    disc(name + 'Face', M['agClock'], x, y, z, r, 0.3)
    K.box('dark', x - 0.06, y - 0.36, x + 0.06, y - 0.3, z - 0.05, z + r * 0.75)
    K.box('dark', x - 0.06, y - 0.36, x + r * 0.55, y - 0.3, z - 0.06, z + 0.06)


def oculus(name, x, y, z, r):
    disc(name + 'Ring', M['agBasalt'], x, y, z, r + 0.35, 0.25)
    disc(name + 'Glass', M['agGlass'], x, y, z, r, 0.32)


def corners(role, x0, y0, x1, y1, z0, z1, w=0.9, out=0.15):
    """Pilasters at a block's four corners, standing out `out` metres from both faces."""
    for cx, sx in ((x0, 1.0), (x1, -1.0)):
        for cy, sy in ((y0, 1.0), (y1, -1.0)):
            K.box(role, cx - sx * out, cy - sy * out, cx + sx * (w - out), cy + sy * (w - out), z0, z1)


# ------------------------------------------------------------------ the Sé: towers, front, nave and aisles, chancel, forecourt
FY, BY = -8.0, 50.0                          # the front, the nave's end
NX0, NX1 = 4.0, 24.0                         # the nave
TX = ((-4.0, 4.0), (24.0, 32.0))             # the towers (and the aisles behind them)
NAVE_EAVE, AISLE_EAVE, TOWER_TOP, AD = 19.0, 12.0, 31.0, 1.0      # AD: the forecourt's height
K.box('basalt', ADRO[0], ADRO[2], ADRO[1], ADRO[3], -0.2, AD - 0.1)
K.box('pave', ADRO[0], ADRO[2], ADRO[1], ADRO[3], AD - 0.1, AD)
for x0, x1 in ((ADRO[0], 9.0), (19.0, ADRO[1])):                    # its balustrade, the steps' gap in the middle
    K.box('basalt', x0, ADRO[2], x1, ADRO[2] + 0.4, AD, AD + 0.9)
for k in range(4):                                                  # the steps down to the Rua da Sé
    K.box('basalt', 9.0, ADRO[2] - 0.6 * (k + 1), 19.0, ADRO[2] - 0.6 * k, -0.2, AD - 0.2 * (k + 1))

K.box('white', NX0, FY, NX1, BY, -0.2, NAVE_EAVE)                  # the nave
for x0, x1 in TX:
    K.box('white', x0, 0.0, x1, BY - 2.0, -0.2, AISLE_EAVE)        # the aisles
    K.box('white', x0, FY, x1, 0.0, -0.2, TOWER_TOP)               # the towers
roof_y(FY + 0.3, BY, NX0, NX1, NAVE_EAVE, 6.5, over=0.6)
lean_to(TX[0][0], NX0, 0.0, BY - 2.0, AISLE_EAVE + 0.3, AISLE_EAVE + 2.7)
lean_to(TX[1][1], NX1, 0.0, BY - 2.0, AISLE_EAVE + 0.3, AISLE_EAVE + 2.7)
K.box('white', 8.0, BY, 20.0, BY + 8.0, -0.2, 16.0)                # the chancel
K.hip('roof', 8.0, BY, 20.0, BY + 8.0, 15.95, 3.6, over=0.5)
for o in (rect(NX0, NX1, FY, BY), rect(8.0, 20.0, BY, BY + 8.0)):
    K.band('basalt', o, -0.2, AD + 0.6, 0.12)
K.band('basalt', rect(NX0, NX1, FY, BY), NAVE_EAVE - 0.7, NAVE_EAVE, 0.35)
K.band('basalt', rect(8.0, 20.0, BY, BY + 8.0), 15.3, 16.0, 0.35)
for x0, x1 in TX:
    K.band('basalt', rect(x0, x1, 0.0, BY - 2.0), AISLE_EAVE - 0.6, AISLE_EAVE, 0.3)
    K.band('basalt', rect(x0, x1, 0.0, BY - 2.0), -0.2, AD + 0.6, 0.12)
    T = rect(x0, x1, FY, 0.0)
    corners('basalt', x0, FY, x1, 0.0, AD, TOWER_TOP)
    K.band('basalt', T, -0.2, AD + 0.6, 0.3)
    for z in (12.4, 18.6, 24.8):
        K.band('basalt', T, z, z + 0.6, 0.3)
    K.band('basalt', T, TOWER_TOP - 0.8, TOWER_TOP, 0.45)
    cx = (x0 + x1) / 2
    faces = ((cx, FY, 0.0, -1.0), (x0, FY / 2, -1.0, 0.0), (x1, FY / 2, 1.0, 0.0), (cx, 0.0, 0.0, 1.0))
    for fx, fy, nx, ny in faces:
        for z in (19.6, 25.6):                                      # the two orders of bell openings
            K.opening('dark', fx, fy, z, 2.4, 4.0, nx, ny, 'round', 0.3)
            K.relief('basalt', fx, fy, nx, ny, -0.1, 0.25, [(-1.6, z - 0.3), (1.6, z - 0.3), (1.6, z), (-1.6, z)])
    clock(f'seClock{x0:.0f}', cx, FY, 15.6, 1.1)
    K.window(cx, FY, 6.5, 1.3, 2.4, 0.0, -1.0, shape='round', frame='basalt', glass='glass', sill=True, bars=False, depth=0.3)
    for px, py in rect(x0 + 0.6, x1 - 0.6, FY + 0.6, -0.6):        # corner pinnacles, the tiled cap
        K.box('basalt', px - 0.35, py - 0.35, px + 0.35, py + 0.35, TOWER_TOP, TOWER_TOP + 1.6)
        K.blob('basalt', px, py, TOWER_TOP + 1.9, 0.38)
    lathe(f'seCapBase{x0:.0f}', M['agBasalt'], [(3.3 * S, 0.0), (3.3 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(cx, FY / 2, TOWER_TOP), segs=8)
    lathe(f'seCap{x0:.0f}', M['agCap'], [(3.1 * S, 0.0), (2.9 * S, 1.4 * S), (2.2 * S, 3.0 * S), (1.3 * S, 4.4 * S), (0.5 * S, 5.6 * S), (0.0, 6.2 * S)],
          PL.p(cx, FY / 2, TOWER_TOP + 1.2), segs=8)
    K.blob('basalt', cx, FY / 2, TOWER_TOP + 7.6, 0.4)
    K.box('iron', cx - 0.08, FY / 2 - 0.08, cx + 0.08, FY / 2 + 0.08, TOWER_TOP + 7.8, TOWER_TOP + 9.6)
    K.box('iron', cx - 0.6, FY / 2 - 0.08, cx + 0.6, FY / 2 + 0.08, TOWER_TOP + 8.8, TOWER_TOP + 9.0)
# the front between the towers: the portico's three arches, windows, the gable and the clock turret
for x in (8.5, 14.0, 19.5):
    K.opening('dark', x, FY, AD, 3.2, 6.2, 0.0, -1.0, 'round', 0.3)
    K.relief('basalt', x, FY, 0.0, -1.0, -0.1, 0.22, [(-2.1, AD), (-1.6, AD), (-1.6, AD + 6.2), (1.6, AD + 6.2), (1.6, AD), (2.1, AD), (2.1, AD + 6.9), (-2.1, AD + 6.9)])
    K.window(x, FY, 10.0, 1.6, 3.2, 0.0, -1.0, shape='rect', frame='basalt', glass='glass', sill=True, hood='pediment', depth=0.3)
K.band('basalt', rect(NX0, NX1, FY, FY + 1.0), 8.2, 8.7, 0.3)
oculus('seOculus', 14.0, FY, 15.6, 1.1)
K.pediment(NX0, FY, NX1, FY, NAVE_EAVE, 5.6, out=0.5, role='basalt', fill='white')
K.box('white', 12.6, FY + 0.1, 15.4, FY + 1.3, NAVE_EAVE + 4.8, NAVE_EAVE + 8.6)     # the clock turret
K.opening('dark', 14.0, FY + 0.1, NAVE_EAVE + 6.4, 1.3, 1.9, 0.0, -1.0, 'round', 0.3)
clock('seTurretClock', 14.0, FY + 0.1, NAVE_EAVE + 5.6, 0.55)
K.pediment(12.6, FY + 0.1, 15.4, FY + 0.1, NAVE_EAVE + 8.6, 1.2, out=0.3, role='basalt', fill='white')
K.box('iron', 13.93, FY + 0.6, 14.07, FY + 0.8, NAVE_EAVE + 10.3, NAVE_EAVE + 11.8)
K.box('iron', 13.5, FY + 0.6, 14.5, FY + 0.8, NAVE_EAVE + 11.1, NAVE_EAVE + 11.3)
for y in (6.0, 18.0, 30.0, 42.0):                                  # the aisles' and the nave's windows, the pilasters between
    K.window(TX[0][0], y, 4.5, 1.4, 3.0, -1.0, 0.0, shape='round', frame='basalt', glass='glass', sill=True, bars=False, depth=0.3)
    K.window(NX0, y, 15.3, 1.2, 2.2, -1.0, 0.0, shape='round', frame='basalt', glass='glass', sill=False, bars=False, depth=0.3)
K.pilasters(TX[0][0], BY - 2.0, TX[0][0], 0.0, 4, AD, AISLE_EAVE - 0.6, w=0.8, out=0.25, role='basalt', capitals=False)
K.pilasters(TX[1][1], 0.0, TX[1][1], BY - 2.0, 4, AD, AISLE_EAVE - 0.6, w=0.8, out=0.25, role='basalt', capitals=False)

# ------------------------------------------------------------------ the Misericórdia on the waterfront, its steps, its bell gable
MX0, MX1, MY0, MY1, ME = -40.0, -22.0, -24.0, 6.0, 13.0
K.box('basalt', MX0 - 1.0, MY0 - 3.0, MX1 + 1.0, MY0, -0.2, AD - 0.1)
K.box('pave', MX0 - 1.0, MY0 - 3.0, MX1 + 1.0, MY0, AD - 0.1, AD)
for k in range(4):
    K.box('basalt', MX0 + 4.0, MY0 - 3.0 - 0.6 * (k + 1), MX1 - 4.0, MY0 - 3.0 - 0.6 * k, -0.2, AD - 0.2 * (k + 1))
K.box('white', MX0, MY0, MX1, MY1, -0.2, ME)
roof_y(MY0 + 0.3, MY1, MX0, MX1, ME, 5.4, over=0.6)
corners('basalt', MX0, MY0, MX1, MY1, AD, ME - 0.6)
K.band('basalt', rect(MX0, MX1, MY0, MY1), -0.2, AD + 0.6, 0.12)
K.band('basalt', rect(MX0, MX1, MY0, MY1), ME - 0.7, ME, 0.35)
K.pediment(MX0, MY0, MX1, MY0, ME, 5.4, out=0.5, role='basalt', fill='white')
MC = (MX0 + MX1) / 2
K.opening('door', MC, MY0, AD, 2.4, 4.4, 0.0, -1.0, 'round', 0.3)
K.relief('basalt', MC, MY0, 0.0, -1.0, -0.1, 0.25, [(-1.8, AD), (-1.2, AD), (-1.2, AD + 4.4), (1.2, AD + 4.4), (1.2, AD), (1.8, AD), (1.8, AD + 5.1), (-1.8, AD + 5.1)])
K.relief('basalt', MC, MY0, 0.0, -1.0, -0.1, 0.4, [(-2.3, AD + 5.1), (2.3, AD + 5.1), (0.0, AD + 6.6)])
for x in (MC - 5.0, MC + 5.0):
    K.window(x, MY0, AD + 1.6, 1.3, 2.6, 0.0, -1.0, shape='rect', frame='basalt', glass='glass', sill=True, hood='cornice', depth=0.3)
    K.window(x, MY0, AD + 6.6, 1.3, 2.6, 0.0, -1.0, shape='rect', frame='basalt', glass='glass', sill=True, depth=0.3)
oculus('miOculus', MC, MY0, AD + 8.8, 0.9)
K.prism_x('white', MC - 2.2, MC + 2.2, [(MY0 + 0.1, ME + 4.0), (MY0 + 1.0, ME + 4.0), (MY0 + 1.0, ME + 9.2), (MY0 + 0.1, ME + 9.2)])   # the bell gable
for x in (MC - 1.0, MC + 1.0):
    K.opening('dark', x, MY0 + 0.1, ME + 5.6, 1.1, 2.2, 0.0, -1.0, 'round', 0.3)
K.pediment(MC - 2.2, MY0 + 0.1, MC + 2.2, MY0 + 0.1, ME + 9.2, 1.4, out=0.3, role='basalt', fill='white')
K.box('iron', MC - 0.07, MY0 + 0.45, MC + 0.07, MY0 + 0.65, ME + 11.1, ME + 12.5)
K.box('iron', MC - 0.5, MY0 + 0.45, MC + 0.5, MY0 + 0.65, ME + 11.8, ME + 12.0)
for y in (-14.0, -4.0):
    K.window(MX0, y, AD + 5.0, 1.3, 2.8, -1.0, 0.0, shape='round', frame='basalt', glass='glass', sill=True, bars=False, depth=0.3)

# ------------------------------------------------------------------ the town hall on the Praça Velha
HX0, HX1, HY0, HY1, HE = -42.0, -18.0, 26.0, 38.0, 13.5
K.box('white', HX0, HY0, HX1, HY1, -0.2, HE)
K.hip('roof', HX0, HY0, HX1, HY1, HE - 0.05, 3.6, over=0.5)
corners('basalt', HX0, HY0, HX1, HY1, -0.2, HE - 0.6)
K.band('basalt', rect(HX0, HX1, HY0, HY1), -0.2, 0.6, 0.12)
K.band('basalt', rect(HX0, HX1, HY0, HY1), 4.6, 5.0, 0.25)
K.band('basalt', rect(HX0, HX1, HY0, HY1), HE - 0.7, HE, 0.35)
for k in range(5):                                                 # the arcade, the balconied windows over it
    x = HX0 + 3.0 + (HX1 - HX0 - 6.0) * k / 4
    K.opening('dark', x, HY0, 0.0, 2.6, 4.0, 0.0, -1.0, 'round', 0.3)
    K.relief('basalt', x, HY0, 0.0, -1.0, -0.1, 0.22, [(-1.7, 0.0), (-1.3, 0.0), (-1.3, 4.0), (1.3, 4.0), (1.3, 0.0), (1.7, 0.0), (1.7, 4.4), (-1.7, 4.4)])
    K.window(x, HY0, 5.8, 1.3, 2.8, 0.0, -1.0, shape='rect', frame='basalt', glass='glass', sill=False, hood='pediment' if k == 2 else 'cornice', depth=0.3)
    K.balcony(x, HY0, 5.6, 2.4, 0.0, -1.0, depth=0.8, slab='basalt', rail='iron')
    K.window(x, HY0, 9.6, 1.2, 2.2, 0.0, -1.0, shape='rect', frame='basalt', glass='glass', sill=True, depth=0.3)
K.pediment(HX0 + 8.0, HY0, HX1 - 8.0, HY0, HE, 2.6, out=0.5, role='basalt', fill='white')
HC = (HX0 + HX1) / 2
K.box('white', HC - 1.6, HY0 + 3.0, HC + 1.6, HY0 + 6.2, HE + 1.5, HE + 6.0)     # its turret
clock('hallClock', HC, HY0 + 3.0, HE + 4.0, 0.8)
K.hip('cap', HC - 1.6, HY0 + 3.0, HC + 1.6, HY0 + 6.2, HE + 5.95, 2.4, over=0.3)

# ------------------------------------------------------------------ the town: rows of houses along the streets
XS = [(-52.0, -46.0), (-14.0, -8.0), (34.0, 39.0)]               # the streets running inland (the Rua Direita in the middle)
YS = [(-20.0, -16.0), (42.0, 47.0)]                               # and across (the Rua da Sé)
RESERVED = [(ADRO[0], ADRO[1], ADRO[2], BY + 9.0), (-2.0, 30.0, PROM, -16.0), (MX0 - 1.0, MX1 + 1.0, PROM, MY1 + 1.0), (SQUARE[0], SQUARE[1], SQUARE[2], HY1 + 1.0)]
EDGE = PL.reach - 3.5


def cuts(lanes, lo, hi):
    out, a = [], lo
    for l0, l1 in lanes:
        out.append((a, l0))
        a = l1
    out.append((a, hi))
    return out


def fits(x0, x1, y0, y1):
    return all(PL.r(x, y) < EDGE for x, y in rect(x0, x1, y0, y1))


def shrink(x0, x1, y0, y1):
    """Pulls a lot's outer sides in until it lies inside the tile; () if too little is left."""
    while not fits(x0, x1, y0, y1):
        far = max(((x0 - PL.ox) ** 2, 0), ((x1 - PL.ox) ** 2, 1), ((y0 - PL.oy) ** 2, 2), ((y1 - PL.oy) ** 2, 3))[1]
        if far == 0:
            x0 += 0.5
        elif far == 1:
            x1 -= 0.5
        elif far == 2:
            y0 += 0.5
        else:
            y1 -= 0.5
        if x1 - x0 < 4.5 or y1 - y0 < 5.5:
            return ()
    return x0, x1, y0, y1


def free(x0, x1, y0, y1):
    return all(x1 <= r[0] - 0.8 or x0 >= r[1] + 0.8 or y1 <= r[2] - 0.8 or y0 >= r[3] + 0.8 for r in RESERVED)


LOTS = []
for bx0, bx1 in cuts(XS, -70.0, 82.0):
    for by0, by1 in cuts(YS, PROM, 88.0):
        n = max(1, int(round((by1 - by0) / 11.0)))
        for k in range(n):
            ry0, ry1 = by0 + (by1 - by0) * k / n + 0.25, by0 + (by1 - by0) * (k + 1) / n - 0.25
            x, prev = bx0 + 0.25, 0.0
            while x < bx1 - 4.0:
                w = min(rng.uniform(6.5, 10.0), bx1 - 0.25 - x)
                if bx1 - 0.25 - (x + w) < 5.5:
                    w = bx1 - 0.25 - x
                lot = shrink(x, x + w - 0.5, ry0, ry1)
                x += w
                if not lot or not free(*lot):
                    continue
                low = by0 == PROM
                h = prev
                while abs(h - prev) < 0.6:                          # never level with its neighbour, so no two eaves share a plane
                    h = rng.choice((6.8, 7.6, 8.4)) if low else rng.choice((7.6, 8.4, 9.2, 10.0, 10.8, 11.6))
                prev = h
                wall = rng.choice(WALL_PICK)
                trim = 'basalt' if wall == 'white' or rng.random() < 0.3 else 'white'
                K.house(lot[0], lot[2], lot[1], lot[3], h, wall, roof='roof', trim=trim, front=(0.0, -1.0), roof_kind='hip', door='door',
                        storey=3.4, glass='glass')
                LOTS.append(lot)
print('HOUSES', len(LOTS))

# ------------------------------------------------------------------ the quay, trees, people
QX = math.sqrt((PL.reach - 2.6) ** 2 - (SHORE - PL.oy) ** 2)
K.box('basalt', PL.ox - QX, SHORE - 0.4, PL.ox + QX, SHORE + 2.3, -TOWN - 0.3, 0.25)
for x in range(int(PL.ox - QX) + 4, int(PL.ox + QX) - 3, 9):     # bollards along the quay
    K.box('iron', x - 0.25, SHORE + 0.3, x + 0.25, SHORE + 0.8, 0.25, 0.9)


def keep_clear(x, y, r):
    X, Y = plan_of(x, y)
    return not (inside(X, Y, SQUARE, -2.0) and (X < SQUARE[0] + 7.0 or X > SQUARE[1] - 7.0)) and not (PROM - 6.5 < Y < PROM - 1.5)


for cx, cy, rr, seed in ((SQUARE[0] + 3.5, 13.0, 4.5, 3), (SQUARE[1] - 3.5, 13.0, 4.5, 4), (-44.0, -31.5, 5.0, 5), (52.0, -31.5, 6.0, 6)):
    wood(area=(*PL.xy(cx, cy), rr * S), size=2.0 * S, cap=7, seed=seed, avoid=keep_clear, edge=0.2, gaps=0.0)


def garden_clear(x, y, r):
    """Keeps the streets, the promenade, the squares and the buildings clear: trees only in the
    gardens and yards left between the houses and towards the rim."""
    X, Y = plan_of(x, y)
    m = r / S + 1.0
    if Y < PROM + 3.0 or PL.r(X, Y) > PL.reach - 4.5 - m or any(l0 - 0.5 < X < l1 + 0.5 for l0, l1 in XS) or any(l0 - 0.5 < Y < l1 + 0.5 for l0, l1 in YS):
        return True
    return any(inside(X, Y, b, m) for b in LOTS + RESERVED)


wood(area=None, size=2.3 * S, cap=70, seed=11, avoid=garden_clear, edge=0.25, gaps=0.1)   # the town's gardens and yards
SPOTS = [(rng.uniform(-40.0, -20.0), rng.uniform(12.0, 24.0)) for _ in range(8)]
SPOTS += [(rng.uniform(-60.0, 70.0), rng.uniform(SHORE + 3.0, PROM - 1.0)) for _ in range(14)]
SPOTS += [(rng.uniform(0.0, 28.0), rng.uniform(-27.0, -17.0)) for _ in range(5)]
SPOTS += [(rng.uniform(-4.0, 32.0), rng.uniform(-15.5, -9.0), AD) for _ in range(5)]
SPOTS += [(rng.uniform(-13.0, -9.0), rng.uniform(-26.0, 70.0)) for _ in range(6)]
K.people(SPOTS, PL.people_scale(1.5), seed=1534)

ROLES = {'white': M['agWhite'], 'basalt': M['agBasalt'], 'roof': M['agRoof'], 'cap': M['agCap'], 'glass': M['agGlass'], 'door': M['agDoor'],
         'dark': M['agDark'], 'clock': M['agClock'], 'iron': M['agIron'], 'pave': M['agPave']}
for key in WALLS:
    ROLES[key] = M['ag' + key]
K.build(ROLES)
LIFT = Matrix.Translation((0.0, 0.0, TOWN * S))
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = LIFT @ ob.matrix_world

# ------------------------------------------------------------------ the fishing boats, moored off the quay on the water
B = Kit(PL)
for bx, by, a, length in ((-30.0, SHORE - 4.5, 0.05, 8.0), (-12.0, SHORE - 3.8, -0.04, 6.5), (34.0, SHORE - 4.2, 0.03, 9.0), (42.0, SHORE - 8.5, 0.6, 6.0)):
    c, s_ = math.cos(a), math.sin(a)
    hull = [(-0.5, -0.17), (0.22, -0.17), (0.5, 0.0), (0.22, 0.17), (-0.5, 0.17)]
    pts = [(bx + c * u * length - s_ * v * length, by + s_ * u * length + c * v * length) for u, v in hull]
    B.solid('hull', pts, -0.3, 0.55)
    B.band('blue', pts, 0.55, 0.85, 0.02)
    B.turned_box('deck', bx - c * length * 0.12, by - s_ * length * 0.12, length * 0.3, length * 0.22, 0.55, 2.0, a)
B.build({'hull': M['agHull'], 'blue': M['agHullBlue'], 'deck': M['agDeck']}, name='boat')
render('angra-do-heroismo')
