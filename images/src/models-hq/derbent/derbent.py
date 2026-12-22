# Naryn-Kala, Derbent, Russia (Dagestan), in the high-quality look (hq.py, parts.py), laid out in metres
# (drawn much smaller, to fit): the Sasanian citadel on its hilltop, its massive walls of big yellow
# limestone blocks following the ground, battered, crenellated, with their square towers standing out
# from them; the gate between two towers in the wall facing the town; inside, the khan's bathhouse under
# its little domes, the great domed cistern, the palace's footings, grass and paths; the two long walls
# running down the slope from the citadel's corners towards the Caspian, their towers and crenels
# stepping down with them, and between them the old town's flat-roofed stone houses climbing the hill,
# the lanes between them, a few trees, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P derbent.py -- derbent-1024.png 1024 derbent.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(552)
PL = Plan(0.041, origin=(0.0, 0.0))
S = PL.S

M['dbStone'] = cavity(ashlar('dbStone', '#d6be88', '#c4ab78', '#ccb47f', 2.6, 1.1, S), 0.03, 0.6)
M['dbHouse'] = cavity(rubble('dbHouse', '#c9b48c', '#a3906c', 0.6, 0.35, S, vary='#bca780'), 0.03, 0.45)
M['dbRoof'] = cavity(material('dbRoof', '#9c8f7c', 0.9, vary='#8e8270', vary_scale=14, bump=0.3, bump_scale=180), 0.02, 0.5)
M['dbPlaster'] = cavity(material('dbPlaster', '#e5dcc8', 0.7, vary='#dbd1bb', vary_scale=14, bump=0.06, bump_scale=220), 0.02, 0.5)
M['dbGrass'] = material('dbGrass', '#9ea45e', 0.95, vary='#8f9552', vary_scale=10, bump=0.35, bump_scale=180)
M['dbPath'] = material('dbPath', '#c7b693', 0.95, vary='#bba985', vary_scale=14, bump=0.3, bump_scale=200)
M['dbCobble'] = material('dbCobble', '#b3a383', 0.95, vary='#a69676', vary_scale=40, bump=0.5, bump_scale=420)
M['dbGreen'] = material('dbGreen', '#3f6b4a', 0.6, vary='#375f41', vary_scale=20)
M['dbMetal'] = material('dbMetal', '#8a9196', 0.45, metallic=0.6)
M['dbRock'] = cavity(material('dbRock', '#b09a72', 0.95, vary='#9c8762', vary_scale=6, bump=0.6, bump_scale=60), 0.03, 0.5)
M['dbWood'] = material('dbWood', '#5c3b23', 0.7, vary='#4f321d', vary_scale=30)

CIT = [(-20.0, 4.0), (20.0, 2.0), (24.0, 15.0), (14.0, 26.0), (-12.0, 27.0), (-24.0, 15.0)]
LONG = [((-20.0, 4.0), (-17.0, -29.0)), ((20.0, 2.0), (17.0, -29.5))]
WH, WT = 9.0, 3.4                          # the walls' height over the ground and their thickness
GX = -4.0                                  # the gate, and the main lane up to it
MQ = (4.5, -18.0, 12.5, -12.0)             # the little mosque in the town


# ------------------------------------------------------------------ the ground: the hill, the citadel's top, the town's lanes
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(X, Y, poly):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > Y) != (by > Y) and X < ax + (Y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def edge_dist(X, Y, poly):
    best = 1e9
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - dx * t, Y - ay - dy * t))
    return best


def gh(X, Y):
    g = 14.0 * ease((Y + 30.0) / 36.0) + 0.6 * math.sin(X * 0.21 + Y * 0.13) + 0.4 * math.sin(X * 0.5 - Y * 0.3)
    if inside(X, Y, CIT):
        g += 5.0 * ease((edge_dist(X, Y, CIT) - 0.3) / 1.3)
    return g


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if nz < 0.7:
        return 3
    if inside(X, Y, CIT):
        return 1 if abs(X + 4.0 + (Y - 3.0) * 0.2) < 1.2 or abs(Y - 14.0) < 1.0 else 0
    if abs(X - GX) < 1.8 and Y < 3.0:
        return 2
    if -17.0 < X < 17.0 and Y < 3.0:
        return 1
    return 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['dbGrass'], M['dbPath'], M['dbCobble'], M['dbRock']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def run(points, closed):
    pts = points + points[:1] if closed else points
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        yield ax, ay, bx, by, L, (bx - ax) / L, (by - ay) / L


def wall(points, closed=False):
    """The walls along the points: battered, their foot on the ground, their top WH over it, crenellated, towers every 12 m."""
    bm = K.bm('stone')
    for ax, ay, bx, by, L, ux, uy in run(points, closed):
        n = max(1, round(L))
        rings = []
        for i in range(n + 1):
            px, py = ax + ux * L * i / n, ay + uy * L * i / n
            g = gh(px, py)
            d = 0.35
            rings.append([PL.p(px + uy * off, py - ux * off, z) for off, z in ((-WT / 2, g - 1.0), (WT / 2, g - 1.0), (WT / 2 - d, g + WH), (-WT / 2 + d, g + WH))])
        for r0, r1 in zip(rings, rings[1:]):
            add_prism(bm, [bm.verts.new(v) for v in r0], [bm.verts.new(v) for v in r1])
        a = math.atan2(uy, ux)
        for k in range(int(L / 1.9)):
            t = (k + 0.5) * L / int(L / 1.9)
            px, py = ax + ux * t, ay + uy * t
            g = gh(px, py) + WH
            for off in (-WT / 2 + 0.75, WT / 2 - 0.75):
                K.turned_box('stone', px + uy * off, py - ux * off, 1.05, 0.7, g - 0.1, g + 1.2, a)
        for k in range(1, int(L / 12.0) + 1):
            t = k * L / (int(L / 12.0) + 1)
            px, py = ax + ux * t, ay + uy * t
            tower(px + uy * (WT / 2 + 1.2), py - ux * (WT / 2 + 1.2), a, uy, -ux)


def tower(x, y, a, nx, ny):
    g = min(gh(x + c * 2.6, y + s * 2.6) for c in (-1, 1) for s in (-1, 1)) - 1.0
    top = gh(x, y) + WH + 1.6
    K.turned_box('stone', x, y, 5.2, 4.2, g, top, a)
    K.turned_box('stone', x, y, 5.6, 4.6, top - 0.6, top, a)
    c, s_ = math.cos(a), math.sin(a)
    for u in (-2.0, -0.7, 0.7, 2.0):
        K.turned_box('stone', x + c * u + nx * 1.9, y + s_ * u + ny * 1.9, 0.85, 0.7, top, top + 1.1, a)
    for v in (-0.9, 0.9):
        K.turned_box('stone', x + nx * v - c * 2.4, y + ny * v - s_ * 2.4, 0.7, 0.85, top, top + 1.1, a)
        K.turned_box('stone', x + nx * v + c * 2.4, y + ny * v + s_ * 2.4, 0.7, 0.85, top, top + 1.1, a)
    for u in (-1.2, 1.2):
        K.opening('shade', x + c * u + nx * 2.1, y + s_ * u + ny * 2.1, top - 3.4, 0.25, 1.3, nx, ny, 'rect', 0.3)


# ------------------------------------------------------------------ the citadel's walls and towers, the two long walls down the slope
wall(CIT, closed=True)
for p0, p1 in LONG:
    wall([p0, p1])

# ------------------------------------------------------------------ the gate in the wall facing the town
GY = 4.0 + (2.0 - 4.0) * (GX + 20.0) / 40.0
ga = math.atan2(-2.0, 40.0)
gz = gh(GX, GY)
for u in (-3.6, 3.6):
    x, y = GX + math.cos(ga) * u, GY + math.sin(ga) * u
    K.turned_box('stone', x - 0.05 * 2.6, y - 2.6, 3.4, 5.2, gz - 1.0, gz + WH + 2.4, ga)
    for v in (-1.2, 0.0, 1.2):
        K.turned_box('stone', x + math.cos(ga) * v - 0.05 * 5.0, y + math.sin(ga) * v - 5.0, 0.8, 0.7, gz + WH + 2.4, gz + WH + 3.5, ga)
K.turned_box('stone', GX - 0.05 * 2.0, GY - 2.0, 4.0, 4.0, gz - 1.0, gz + WH + 0.5, ga)
K.portal(GX - 0.05 * 4.0, GY - 4.0, gz, 3.0, 4.6, -0.05, -1.0, orders=2, shape='round', frame='stone', inner='shade', door='wood')

# ------------------------------------------------------------------ inside: the bathhouse, the cistern, the palace's footings
BX, BY = -7.0, 19.0
bz = gh(BX, BY)
K.box('stone', BX - 5.0, BY - 3.0, BX + 5.0, BY + 3.0, bz - 1.0, bz + 3.2)
for dx in (-3.0, 0.0, 3.0):
    for dy in (-1.4, 1.4):
        K.dome(BX + dx, BY + dy, bz + 3.2, 1.2, 1.0, M['dbStone'], drum=0.3, drum_mat=M['dbStone'], name=f'bathDome{dx:+.0f}{dy:+.0f}')
K.portal(BX, BY - 3.0, bz, 1.2, 2.2, 0.0, -1.0, orders=1, shape='round', frame='stone', inner='shade', door='wood')
CXc, CYc = 9.0, 12.0
cz = gh(CXc, CYc)
K.box('stone', CXc - 4.5, CYc - 4.5, CXc + 4.5, CYc + 4.5, cz - 1.0, cz + 1.6)
K.dome(CXc, CYc, cz + 1.6, 3.6, 2.6, M['dbStone'], drum=0.6, drum_mat=M['dbStone'], name='cisternDome')
K.portal(CXc, CYc - 4.5, cz, 1.2, 1.4, 0.0, -1.0, orders=1, shape='round', frame='stone', inner='shade', door='shade')
for x0, y0, x1, y1 in ((2.0, 19.0, 16.0, 19.8), (2.0, 19.0, 2.8, 24.0), (15.2, 19.0, 16.0, 24.0), (8.5, 19.0, 9.3, 23.5), (2.0, 23.2, 9.0, 24.0)):
    z = gh((x0 + x1) / 2, (y0 + y1) / 2)
    K.box('stone', x0, y0, x1, y1, z - 0.6, z + rng.uniform(0.7, 1.4))

# ------------------------------------------------------------------ the old town between the long walls: flat-roofed stone houses on the slope
for row, y in enumerate((-24.0, -17.5, -11.0, -4.5)):
    x = -13.0 + (row % 2) * 2.5
    while x < 12.5:
        w, d = rng.uniform(4.5, 6.5), rng.uniform(4.5, 5.5)
        if x < GX + 2.2 and x + w > GX - 2.2:
            x = GX + 2.2
            continue
        if x < MQ[2] and x + w > MQ[0] and y < MQ[3] and y + d > MQ[1]:
            x = MQ[2] + 1.6
            continue
        y_ = y
        y = y_ + rng.uniform(-0.8, 0.8)
        g0 = min(gh(x, y), gh(x + w, y), gh(x, y + d), gh(x + w, y + d)) - 0.6
        g1 = max(gh(x, y), gh(x + w, y), gh(x, y + d), gh(x + w, y + d)) + rng.uniform(3.8, 5.2)
        role = 'house' if rng.random() < 0.6 else 'plaster'
        K.box(role, x, y, x + w, y + d, g0, g1)
        K.box('roof', x + 0.25, y + 0.25, x + w - 0.25, y + d - 0.25, g1, g1 + 0.12)
        for x0, y0, x1, y1 in ((x, y, x + w, y + 0.25), (x, y + d - 0.25, x + w, y + d), (x, y, x + 0.25, y + d), (x + w - 0.25, y, x + w, y + d)):
            K.box(role, x0, y0, x1, y1, g1, g1 + 0.6)
        for k in range(max(1, int(w / 2.0))):
            wx = x + w * (k + 0.5) / max(1, int(w / 2.0))
            K.window(wx, y, g1 - 2.2, 0.7, 1.1, 0.0, -1.0, shape='rect', frame='plaster', glass='wood', sill=True, bars=False)
        if rng.random() < 0.5:
            K.window(x + w * 0.5, y, gh(x + w * 0.5, y) + 0.05, 1.0, 2.0, 0.0, -1.0, shape='round', frame='plaster', glass='wood', sill=False, bars=False)
        elif w > 5.0:
            # a wooden gallery on the front, as on Derbent's old houses
            gz_ = g1 - 2.6
            K.box('wood', x + 0.6, y - 1.1, x + w - 0.6, y, gz_ - 0.15, gz_)
            for k in range(int((w - 1.2) / 0.9) + 1):
                px = x + 0.6 + k * (w - 1.2) / int((w - 1.2) / 0.9)
                K.box('wood', px - 0.06, y - 1.1, px + 0.06, y - 0.98, gz_, gz_ + 1.0)
            K.box('wood', x + 0.6, y - 1.1, x + w - 0.6, y - 0.96, gz_ + 0.95, gz_ + 1.08)
        y = y_
        x += w + 1.6

# ------------------------------------------------------------------ the little mosque: a stone hall under a dome, a slim minaret
mx0, my0, mx1, my1 = MQ[0] + 0.5, MQ[1] + 0.5, MQ[2] - 0.5, MQ[3] - 0.5
mg0 = min(gh(mx0, my0), gh(mx1, my0), gh(mx0, my1), gh(mx1, my1)) - 0.6
mg1 = max(gh(mx0, my0), gh(mx1, my0), gh(mx0, my1), gh(mx1, my1)) + 4.6
K.box('stone', mx0, my0, mx1, my1, mg0, mg1)
K.box('stone', mx0 - 0.15, my0 - 0.15, mx1 + 0.15, my1 + 0.15, mg1, mg1 + 0.35)
mcx, mcy = (mx0 + mx1) / 2 + 0.6, (my0 + my1) / 2
K.dome(mcx, mcy, mg1 + 0.35, 2.3, 2.2, M['dbGreen'], drum=0.9, drum_mat=M['dbStone'], name='mosqueDome')
for k in range(3):
    K.window(mx0 + 2.3 + k * 1.9, my0, gh(mx0 + 2.3 + k * 1.9, my0) + 1.3, 0.9, 2.0, 0.0, -1.0, shape='pointed', frame='stone', glass='shade', sill=True, bars=False)
K.portal(mx0 + 0.9, my0, gh(mx0 + 0.9, my0), 1.2, 2.4, 0.0, -1.0, orders=1, shape='pointed', frame='stone', inner='shade', door='wood')
mnx, mny = mx0 + 0.9, my0 + 0.9
p0 = PL.p(mnx, mny, mg1)
lathe('minaret', M['dbStone'], [(1.0 * S, 0.0), (1.0 * S, 0.3 * S), (0.75 * S, 0.5 * S), (0.7 * S, 7.2 * S), (1.15 * S, 7.6 * S), (1.15 * S, 8.0 * S),
                                 (0.6 * S, 8.0 * S), (0.6 * S, 10.0 * S), (0.75 * S, 10.3 * S), (0.0, 10.3 * S)], p0, segs=32)
cylinder('minaretRail', M['dbWood'], 1.12 * S, 0.7 * S, PL.p(mnx, mny, mg1 + 8.0), segs=32)
lathe('minaretCap', M['dbMetal'], [(0.85 * S, 0.0), (0.0, 1.9 * S)], PL.p(mnx, mny, mg1 + 10.3), segs=32)

# ------------------------------------------------------------------ trees, people
for k, (x, y) in enumerate(((-2.0, 13.0), (16.0, 8.0), (-17.0, 10.0), (-24.5, -8.0), (23.5, -12.0), (0.5, -28.0))):
    p = PL.p(x, y, gh(x, y))
    tree(f'tree{k}', p.x, p.y, h=rng.uniform(7.0, 8.5) * S, r=rng.uniform(2.2, 2.8) * S, z=p.z, mat='leaf')
spots = [(0.0, -27.0), (-0.6, -20.0), (0.8, -13.5), (-0.5, -7.0), (-4.5, -1.0), (-3.0, 8.0), (4.0, 15.0), (-8.0, 14.5), (10.0, 6.5)]
K.people([(x, y, gh(x, y)) for x, y in spots], PL.people_scale(), seed=552)
K.build({'stone': M['dbStone'], 'house': M['dbHouse'], 'plaster': M['dbPlaster'], 'roof': M['dbRoof'], 'wood': M['dbWood'], 'door': M['dbWood'],
         'shade': M['shadow'], 'trim': M['dbStone'], 'dark': M['shadow'], 'glass': M['dbWood'], 'iron': M['dbMetal']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('derbent')
