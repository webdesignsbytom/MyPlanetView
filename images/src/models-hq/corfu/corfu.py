# The Old Fortress of Corfu in the high-quality look (hq.py, parts.py), laid out in metres (the headland
# drawn much smaller, to fit): the Venetian fortress on its double-peaked rock in the Ionian Sea, cut off
# from the town by the Contrafossa, the sea moat, its boats moored along it. The front of battered
# ashlar walls rising from the water with their two pointed bastions and the rounded cordon below the
# parapet, the gate in the middle reached by the bridge; the sea walls round the headland; inside, the
# parade ground, St George's church with its Doric portico of six columns under the pediment, the
# British barracks with their arcade, the clock tower; the two peaks of bare rock and maquis, each
# ringed by its castle's wall, the lighthouse on the higher one; on the town side, the Spianada's lawns,
# trees, promenade and quay. The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P corfu.py -- corfu-1024.png 1024 corfu.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1546)
PL = Plan(0.026, origin=(0.0, 4.0))
S = PL.S

M['cfStone'] = cavity(ashlar('cfStone', '#c9b48e', '#a8946f', '#bfa983', 1.4, 0.6, S), 0.03, 0.45)
M['cfRock'] = cavity(material('cfRock', '#9c9282', 0.95, vary='#8a8172', vary_scale=6, bump=0.6, bump_scale=60), 0.03, 0.5)
M['cfGrass'] = material('cfGrass', '#7da452', 0.9, vary='#6f9548', vary_scale=12, bump=0.25, bump_scale=200)
M['cfScrub'] = material('cfScrub', '#4f6f37', 0.95, vary='#5d7d40', vary_scale=9, bump=0.5, bump_scale=120)
M['cfGravel'] = material('cfGravel', '#cfc2a2', 0.95, vary='#c3b593', vary_scale=14, bump=0.2, bump_scale=220)
M['cfPave'] = ashlar('cfPave', '#d6ccb6', '#b3a891', '#ccc1a9', 1.0, 0.7, S)
M['cfSea'] = material('cfSea', '#2f7fa0', 0.06, vary='#3a8fae', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['cfPlaster'] = cavity(material('cfPlaster', '#e6d2a8', 0.75, vary='#dcc79c', vary_scale=14, bump=0.06, bump_scale=220), 0.02, 0.5)
M['cfStucco'] = cavity(material('cfStucco', '#ece4d2', 0.6, vary='#e2d9c5', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['cfWhite'] = cavity(material('cfWhite', '#f3f1ec', 0.55, vary='#e9e6df', vary_scale=12, bump=0.05, bump_scale=200), 0.02, 0.55)
M['cfTile'] = cavity(banded(material('cfTile', '#b65a36', 0.75, vary='#a54c2c', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['cfIron'] = material('cfIron', '#2e3134', 0.5, metallic=0.6)
M['cfLantern'] = material('cfLantern', '#cfe0e3', 0.15, vary='#bfd2d6', vary_scale=4, coat=0.8)
M['cfShutter'] = material('cfShutter', '#3f6b50', 0.7, vary='#365f46', vary_scale=30)
M['cfDoor'] = material('cfDoor', '#5c3b23', 0.7, vary='#4f321d', vary_scale=30)
M['cfHull'] = material('cfHull', '#f2f0ea', 0.5, vary='#e6e3dc', vary_scale=20)
M['cfBoat'] = material('cfBoat', '#3d7fb0', 0.6, vary='#3574a3', vary_scale=20)
M['cfWood'] = cavity(material('cfWood', '#76583b', 0.8, vary='#674c33', vary_scale=20), 0.02, 0.5)
M['cfClock'] = material('cfClock', '#fbf8ef', 0.4)

LV = 10.0                                   # the parade ground's level
LAND, MOAT = 1.2, -27.0                     # the Spianada's height and its quay's line
OUTLINE = [(-22.0, -17.0), (-21.0, -22.0), (-13.0, -23.0), (-9.0, -17.0), (9.0, -17.0), (13.0, -23.0), (21.0, -22.0), (22.0, -17.0),
           (24.0, 0.0), (22.0, 18.0), (18.0, 32.0), (12.0, 42.0), (0.0, 46.0), (-10.0, 44.0), (-18.0, 38.0), (-22.0, 24.0), (-24.0, 6.0)]
PEAKS = [(8.0, 26.0, 13.0, 22.0), (-9.0, 34.0, 9.0, 14.0)]     # x, y, radius, rise


# ------------------------------------------------------------------ the ground: the sea, the headland, its peaks, the Spianada
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def inside(X, Y):
    c = False
    for (ax, ay), (bx, by) in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
        if (ay > Y) != (by > Y) and X < ax + (Y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def bump(X, Y, px, py, r):
    t = math.hypot(X - px, Y - py) / r
    return (1.0 - t * t) ** 2 if t < 1.0 else 0.0


def gh(X, Y):
    if Y < MOAT:
        return LAND
    if not inside(X, Y):
        return -2.0
    h = LV
    for px, py, r, rise in PEAKS:
        b = bump(X, Y, px, py, r)
        h += rise * b + 1.2 * b * (math.sin(X * 0.9 + Y * 0.4) + 0.6 * math.sin(X * 2.1 - Y * 1.7))
    return h


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < MOAT:
        return 5 if Y > MOAT - 5.0 or abs(X) < 2.5 else 2
    if not inside(X, Y):
        return 0
    b = max(bump(X, Y, px, py, r) for px, py, r, rise in PEAKS)
    if b > 0.12:
        if nz < 0.8:
            return 1
        return 4 if math.sin(X * 0.7) + math.sin(Y * 0.9 + 1.0) > -0.3 else 1
    return 3 if abs(X) < 3.0 or Y < 8.0 else 2


land = ground_tile(lambda x, y: max(gh(*plan_of(x, y)), 0.0) * S, [M['cfSea'], M['cfRock'], M['cfGrass'], M['cfGravel'], M['cfScrub'], M['cfPave']],
                   pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def wall(points, t, top, closed=True, base=None, batter=0.08, role='stone'):
    """A wall along the points, its foot on the ground or the sea bed, its top at `top`, battered on both faces."""
    bm = K.bm(role)
    pts = points + points[:1] if closed else points
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        n = max(1, round(L))
        rings = []
        for i in range(n + 1):
            px, py = ax + ux * L * i / n, ay + uy * L * i / n
            z0 = (base if base is not None else max(gh(px, py), 0.0)) - 0.8
            d = batter * (top - z0) / 2
            rings.append([bm.verts.new(PL.p(px + uy * off, py - ux * off, z)) for off, z in ((-t / 2, z0), (t / 2, z0), (t / 2 - d, top), (-t / 2 + d, top))])
        for r0, r1 in zip(rings, rings[1:]):
            add_prism(bm, r0, r1)


def ring(x, y, r, n=16):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ------------------------------------------------------------------ the walls: the front with its bastions, the sea walls, the cordon, the parapet
FRONT = OUTLINE[:8]
wall(FRONT, 3.0, LV + 3.0, closed=False, base=-1.0)
wall(OUTLINE[7:] + OUTLINE[:1], 2.4, LV + 1.4, closed=False, base=-1.0)
wall(FRONT, 3.6, LV + 1.0, closed=False, base=LV + 0.4, batter=0.0)
for k, (x, y) in enumerate(FRONT):
    if 0 < k < 7:
        K.box('stone', x - 0.9, y - 0.9, x + 0.9, y + 0.9, -1.0, LV + 3.3)
GX = 0.0
K.portal(GX, -18.5, 0.0, 3.4, 5.0, 0.0, -1.0, orders=1, shape='round', frame='stone', inner='shade', door='shade')
K.relief('stone', GX, -18.5, 0.0, -1.0, 0.0, 0.25, [(-1.6, 7.0), (1.6, 7.0), (1.6, 9.0), (-1.6, 9.0)])
K.relief('marble', GX, -18.75, 0.0, -1.0, 0.0, 0.2, [(-1.1, 7.3), (-0.2, 8.7), (0.6, 8.2), (1.2, 8.8), (1.1, 7.3)])
for x in (-5.0, -3.0, 3.0, 5.0, -16.0, 16.0):
    y = -17.0 if abs(x) < 9.0 else -22.7
    K.opening('shade', x, y - 1.2, LV + 0.4, 0.7, 1.2, 0.0, -1.0, 'rect', 0.5)

# ------------------------------------------------------------------ the bridge over the Contrafossa, the quay, the boats
QW = math.sqrt(((PLINTH_R - 0.006) / S - 0.4) ** 2 - (MOAT - PL.oy) ** 2)
box('quayWall', M['cfStone'], P(0.0, (MOAT + 0.6 - PL.oy) * S, (LAND - 2.0) / 2 * S), (2 * QW * S, 1.2 * S, (LAND + 2.0) * S))
K.box('stone', -2.2, MOAT - 1.0, 2.2, -18.4, 2.4, 3.0)
for y in (-24.5, -21.5):
    K.box('stone', -2.0, y - 0.7, 2.0, y + 0.7, -1.0, 2.4)
for sx in (-1, 1):
    K.parapet([(sx * 2.1, MOAT - 1.0), (sx * 2.1, -18.4)], 3.0, h=1.0, spacing=0.4, role='iron')
for k, x in enumerate((-30.0, -24.0, -18.0, 17.0, 24.0, 31.0)):
    K.boat(x, -25.0 + (k % 2) * 0.6, 0.0, length=5.5, hull='hull', cabin='boat')

# ------------------------------------------------------------------ St George's church: the Doric portico of six columns, the pediment
CX0, CX1, CY0, CY1 = -18.0, -7.0, -8.0, 9.0
K.box('stone', CX0 - 0.6, CY0 - 0.6, CX1 + 0.6, CY1 + 0.4, LV - 0.3, LV + 0.4)
K.box('stone', CX0 - 0.3, CY0 - 0.3, CX1 + 0.3, CY1 + 0.2, LV + 0.4, LV + 0.8)
K.box('stucco', CX0 + 0.5, CY0 + 2.6, CX1 - 0.5, CY1, LV + 0.8, LV + 8.4)
K.colonnade(CX0 + 0.6, CY0 + 0.5, CX1 - 0.6, CY0 + 0.5, 6, LV + 0.8, 7.2, 0.5, M['cfStucco'], cap_mat=M['cfStucco'], name='stGeorgeCol')
K.box('stucco', CX0, CY0, CX1, CY1, LV + 8.0, LV + 9.4)
K.cornice('stucco', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], LV + 9.4, out=0.3, h=0.4)
K.pediment(CX0, CY0, CX1, CY0, LV + 9.8, 2.4, out=0.4, role='stucco')
K.prism_y('tile', CY0 + 0.3, CY1 + 0.4, coursed_profile(CX0 - 0.4, CX1 + 0.4, LV + 9.7, (CX0 + CX1) / 2, LV + 12.2, 9, lip=0.08))
K.portal((CX0 + CX1) / 2, CY0 + 2.6, LV + 0.8, 1.8, 3.6, 0.0, -1.0, orders=1, shape='rect', frame='stucco', inner='shade', door='door')
for y in (0.0, 4.5):
    K.window(CX0 + 0.5, y, LV + 4.0, 1.0, 2.2, -1.0, 0.0, shape='round', frame='stucco', glass='shutter', bars=False)
    K.window(CX1 - 0.5, y, LV + 4.0, 1.0, 2.2, 1.0, 0.0, shape='round', frame='stucco', glass='shutter', bars=False)

# ------------------------------------------------------------------ the British barracks with their arcade, the clock tower
BX0, BX1, BY0, BY1 = 5.0, 20.0, -3.0, 4.0
bout = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
K.box('plaster', BX0, BY0, BX1, BY1, LV - 0.3, LV + 8.0)
K.band('stone', bout, LV - 0.3, LV + 0.5, 0.06)
K.string_course('stucco', bout, LV + 4.0, out=0.15, h=0.3)
K.cornice('stucco', bout, LV + 8.0, out=0.35, h=0.45)
K.hip('tile', BX0, BY0, BX1, BY1, LV + 8.3, 2.2, over=0.4)
for k in range(7):
    x = BX0 + (BX1 - BX0) * (k + 0.5) / 7
    K.opening('shade', x, BY0, LV, 1.5, 3.2, 0.0, -1.0, 'round', 0.6)
    K.window(x, BY0, LV + 5.0, 0.9, 1.8, 0.0, -1.0, shape='rect', frame='stucco', glass='shutter', bars=False)
TX, TY = 6.5, -10.0
tout = [(TX - 2.0, TY - 2.0), (TX + 2.0, TY - 2.0), (TX + 2.0, TY + 2.0), (TX - 2.0, TY + 2.0)]
K.box('plaster', TX - 2.0, TY - 2.0, TX + 2.0, TY + 2.0, LV - 0.3, LV + 13.0)
K.band('stone', tout, LV - 0.3, LV + 1.0, 0.08)
K.string_course('stucco', tout, LV + 6.5, out=0.15, h=0.3)
K.cornice('stucco', tout, LV + 13.0, out=0.3, h=0.4)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    u = [(0.9 * math.cos(2 * math.pi * k / 16), LV + 11.0 + 0.9 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    K.relief('clock', TX + nx * 2.0, TY + ny * 2.0, nx, ny, 0.0, 0.08, u)
    K.relief('iron', TX + nx * 2.08, TY + ny * 2.08, nx, ny, 0.0, 0.04, [(-0.05, LV + 11.0), (0.05, LV + 11.0), (0.05, LV + 11.7), (-0.05, LV + 11.7)])
    K.window(TX + nx * 2.0, TY + ny * 2.0, LV + 7.5, 0.8, 1.8, nx, ny, shape='round', frame='stucco', glass='shutter', bars=False)
K.box('plaster', TX - 1.2, TY - 1.2, TX + 1.2, TY + 1.2, LV + 13.4, LV + 15.6)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    K.opening('shade', TX + nx * 1.2, TY + ny * 1.2, LV + 13.8, 0.9, 1.5, nx, ny, 'round', 0.3)
K.hip('tile', TX - 1.5, TY - 1.5, TX + 1.5, TY + 1.5, LV + 15.6, 1.6, over=0.0)

# ------------------------------------------------------------------ the two castles on the peaks, the lighthouse
for (px, py, r, rise), rr, top in ((PEAKS[0], 6.5, LV + rise - 1.0 if False else LV + 30.0 - LV), (PEAKS[1], 4.8, LV + 13.5)):
    wall(ring(px, py, rr, 18), 1.6, top, closed=True)
    wall(ring(px, py, rr, 18), 2.1, top + 0.4, closed=True, base=top - 0.5, batter=0.0)
LX, LY = PEAKS[0][0], PEAKS[0][1]
LZ = gh(LX, LY)
lathe('lighthouse', M['cfWhite'], [(1.6 * S, 0.0), (1.3 * S, 8.0 * S), (0.0, 8.0 * S)], PL.p(LX, LY, LZ - 0.5), segs=32)
lathe('lighthouseGallery', M['cfWhite'], [(1.3 * S, 0.0), (1.8 * S, 0.5 * S), (1.8 * S, 0.8 * S), (0.0, 0.8 * S)], PL.p(LX, LY, LZ + 7.5), segs=32)
K.parapet(ring(LX, LY, 1.7, 14), LZ + 8.3, closed=True, h=0.9, spacing=0.3, role='iron')
cylinder('lighthouseLantern', M['cfLantern'], 0.9 * S, 1.6 * S, PL.p(LX, LY, LZ + 8.3), segs=20)
lathe('lighthouseCap', M['cfIron'], [(1.05 * S, 0.0), (0.6 * S, 0.7 * S), (0.0, 0.95 * S)], PL.p(LX, LY, LZ + 9.9), segs=20)

# ------------------------------------------------------------------ cypresses and pines on the rock, the Spianada's trees, people
for k, (x, y) in enumerate(((-3.0, 20.0), (-1.5, 22.0), (15.0, 14.0), (-15.0, 26.0), (2.0, 34.0), (-17.0, 14.0))):
    z = gh(x, y)
    cypress(f'cypress{k}', *PL.p(x, y, z)[:2], h=rng.uniform(8.0, 11.0) * S, r=1.1 * S, z=PL.p(x, y, z).z)
for k, (x, y) in enumerate(((-26.0, -36.0), (-16.0, -40.0), (-6.0, -44.0), (10.0, -40.0), (22.0, -37.0), (30.0, -42.0))):
    p = PL.p(x, y, LAND)
    tree(f'spianada{k}', p.x, p.y, h=8.0 * S, r=2.8 * S, z=p.z, mat='leaf')
K.people([(1.0, -33.0, LAND), (-1.0, -29.5, LAND), (6.0, -30.0, LAND), (-12.0, -30.5, LAND), (0.5, -23.0, 3.0), (-0.6, -20.5, 3.0),
          (-12.0, -11.0, LV), (-10.0, -12.5, LV), (2.0, -6.0, LV), (12.0, -6.0, LV), (14.0, 8.0, LV), (-2.0, 4.0, LV)], PL.people_scale(), seed=1546)
K.build({'stone': M['cfStone'], 'marble': M['cfStucco'], 'stucco': M['cfStucco'], 'plaster': M['cfPlaster'], 'tile': M['cfTile'], 'iron': M['cfIron'],
         'shade': M['shadow'], 'door': M['cfDoor'], 'shutter': M['cfShutter'], 'glass': M['cfLantern'], 'hull': M['cfHull'], 'boat': M['cfBoat'],
         'clock': M['cfClock'], 'trim': M['cfStucco'], 'dark': M['shadow']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('corfu')
