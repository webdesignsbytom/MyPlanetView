# Muskau Park in the high-quality look (hq.py, parts.py), laid out in metres: Prince Pückler's New
# Castle on its island in the moat, its three wings of cream plaster about a courtyard open at the back,
# a sandstone plinth, string courses and a deep cornice, rows of framed windows with little cornices,
# high slate roofs with wall dormers under crow-stepped gables and stepped gables at the wing ends; round
# towers with pointed slate helms at the four corners, and in the middle of the front the tall square
# tower with its clock, its arched belfry stage, its corner pinnacles and its slate spire, the arched
# gateway at its foot reached by a stone bridge over the moat. Beyond the moat the park's lawns with
# winding gravel paths and clumps of trees kept back to the edge, and along the right edge a narrow
# reach of the Neisse crossed by the white arched English Bridge to the Polish bank. People about.
# The ground is one piece with the base, the water and the land cut straight at its edge.
# Run: blender -b --factory-startup -P muskau.py -- muskau-1024.png 1024 muskau.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.030, origin=(2.0, 6.0))
S = PL.S

M['muWall'] = material('muWall', '#efe3c6', 0.85, vary='#e7d9b8', vary_scale=25, bump=0.1, bump_scale=300)
M['muTrim'] = material('muTrim', '#d6c196', 0.85, vary='#cbb489', vary_scale=20, bump=0.25, bump_scale=200)
M['muSlate'] = material('muSlate', '#545e69', 0.55, vary='#606b77', vary_scale=14, bump=0.2, bump_scale=200)
M['muGlass'] = material('muGlass', '#35414b', 0.1, vary='#424f5a', vary_scale=4, coat=0.5)
M['muDoor'] = material('muDoor', '#4b3a2c', 0.6)
M['muDark'] = material('muDark', '#2c2f33', 0.6)
M['muClock'] = material('muClock', '#f6f2e8', 0.3)
M['muGilt'] = material('muGilt', '#c99a3a', 0.3, metallic=0.7)
M['muWater'] = material('muWater', '#4f8597', 0.05, vary='#5b92a3', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['muGravel'] = material('muGravel', '#d8ccb0', 0.9, vary='#ccbf9f', vary_scale=200, bump=0.3, bump_scale=600)
M['muLawn'] = material('muLawn', '#74a34a', 0.95, vary='#84b056', vary_scale=12, bump=0.3, bump_scale=200)
M['muTree'] = material('muTree', '#497a33', 0.85, vary='#578a3c', vary_scale=12, bump=0.5, bump_scale=120)
M['muBeech'] = material('muBeech', '#6b8a35', 0.85, vary='#7a9940', vary_scale=12, bump=0.5, bump_scale=120)
M['muBridge'] = material('muBridge', '#f3f1ea', 0.6)
M['muDeck'] = material('muDeck', '#9a7b58', 0.8, vary='#8a6c4b', vary_scale=60)

WATER = -0.8
ICX, ICY = 0.0, 7.0                                       # the island's middle
RIVER_P, RIVER_D = (41.0, 6.0), (0.1, -0.995)             # a point on the Neisse's middle and its direction
PATHS = ([(0.0, -20.5), (-6.0, -27.0), (-18.0, -31.0), (-30.0, -30.0)], [(0.0, -20.5), (8.0, -26.0), (22.0, -24.0), (34.0, -12.0), (34.0, 5.3)],
         [(34.0, -12.0), (34.0, 5.3), (32.5, 26.0)])


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def rounded(X, Y, hx, hy, r):
    """Signed distance from a rounded rectangle about the island's middle (negative inside)."""
    qx, qy = abs(X - ICX) - hx + r, abs(Y - ICY) - hy + r
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def to_segment(x, y, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


def wetness(X, Y):
    """1 in the moat and the river, 0 on land, easing down the banks."""
    island = rounded(X, Y, 26.0, 20.0, 6.0)
    outer = rounded(X, Y, 31.5, 25.5, 9.0)
    moat = min(sst(0.0, 1.4, island), sst(0.0, 1.4, -outer))
    across = abs((X - RIVER_P[0]) * RIVER_D[1] - (Y - RIVER_P[1]) * RIVER_D[0])
    return max(moat, 1.0 - sst(4.0, 5.4, across))


def ground(X, Y):
    land = 0.2 * (1.0 - sst(-1.0, 0.0, rounded(X, Y, 26.0, 20.0, 6.0)))
    return land - (land - WATER) * wetness(X, Y)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if ground(X, Y) < -0.35:
        return 0
    if rounded(X, Y, 26.0, 20.0, 6.0) < 0.0 and abs(X) < 23.0 and -12.0 < Y < 25.0:
        return 1
    if any(to_segment(X, Y, a, b) < 1.8 for pts in PATHS for a, b in zip(pts, pts[1:])):
        return 1
    return 2


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['muWater'], M['muGravel'], M['muLawn']], pick, rings=340, segs=1000)
K = Kit(PL)

# ------------------------------------------------------------------ the castle's three wings
U = [(-20.0, -6.0), (20.0, -6.0), (20.0, 22.0), (11.0, 22.0), (11.0, 6.0), (-11.0, 6.0), (-11.0, 22.0), (-20.0, 22.0)]
EAVE = 15.0
K.solid('wall', U, -0.5, EAVE)
K.band('trim', U, -0.5, 1.3, 0.3)
K.band('trim', U, 5.0, 5.35, 0.16)
K.band('trim', U, 9.7, 10.05, 0.16)
K.cornice('trim', U, EAVE, out=0.7, h=1.0)
K.prism_x('roof', -20.0, 20.0, [(-6.6, EAVE - 0.05), (6.6, EAVE - 0.05), (0.0, 24.5)])
for sx in (-1.0, 1.0):
    xa, xb = sorted((sx * 11.0, sx * 20.0))
    K.prism_y('roof', 4.0, 22.0, [(xa - 0.6, EAVE - 0.05), (xb + 0.6, EAVE - 0.05), ((xa + xb) / 2, 22.0)])
    K.stepped_gable('wall', sx * 20.0, sx * -6.0, sx * 20.0, sx * 6.0, EAVE, 10.5, steps=5, d0=-0.4, d1=0.4, coping='trim')   # the main wing's ends
    K.stepped_gable('wall', xb, 22.0, xa, 22.0, EAVE, 7.6, steps=4, d0=-0.4, d1=0.4, coping='trim')                     # the side wings' ends

# the wall dormers on the front under their stepped gables
for x in (-9.8, 9.8):
    K.box('wall', x - 3.0, -6.0, x + 3.0, -2.0, EAVE - 0.6, 19.5)
    K.stepped_gable('wall', x - 3.0, -6.0, x + 3.0, -6.0, 19.5, 4.5, steps=3, d0=-0.3, d1=0.3, coping='trim')
    K.prism_y('roof', -5.7, 0.0, [(x - 3.3, 19.4), (x + 3.3, 19.4), (x, 23.6)])
    K.window(x, -6.0, 16.0, 1.3, 2.2, 0.0, -1.0, frame='trim', hood='cornice')
    K.window(x, -6.0, 20.4, 0.9, 1.4, 0.0, -1.0, shape='round', frame='trim', bars=False)

# the windows: (a point on the wall, its normal, where along it)
FRONT = (-13.2, -9.8, -6.4, 6.4, 9.8, 13.2)
FACES = (((0.0, -6.0), (0.0, -1.0), FRONT), ((-20.0, 0.0), (-1.0, 0.0), (-1.0, -4.5, -8.5, -12.0, -15.5)),
         ((20.0, 0.0), (1.0, 0.0), (1.0, 4.5, 8.5, 12.0, 15.5)), ((0.0, 22.0), (0.0, 1.0), (-13.7, 13.7)))
for (px, py), (nx, ny), spots in FACES:
    for u in spots:
        x, y = px - ny * u, py + nx * u
        K.window(x, y, 2.0, 1.4, 2.4, nx, ny, frame='trim')
        K.window(x, y, 6.1, 1.4, 2.8, nx, ny, frame='trim', hood='cornice')
        K.window(x, y, 10.8, 1.4, 2.6, nx, ny, frame='trim')

# ------------------------------------------------------------------ the corner towers
TOWERS = ((-20.0, -6.0, 4.2, 21.0, 11.5, (180, 225, 270)), (20.0, -6.0, 4.2, 21.0, 11.5, (270, 315, 0)), (-20.0, 22.0, 3.6, 17.5, 8.0, (90, 135, 180)),
          (20.0, 22.0, 3.6, 17.5, 8.0, (0, 45, 90)))
for j, (x, y, r, h, helm, outward) in enumerate(TOWERS):
    cylinder(f'tower{j}', M['muWall'], r * S, (h + 0.5) * S, PL.p(x, y, -0.5), segs=40)
    lathe(f'towerPlinth{j}', M['muTrim'], [((r + 0.3) * S, 0.0), ((r + 0.3) * S, 1.8 * S), (r * S, 2.0 * S)], PL.p(x, y, -0.5), segs=40)
    for z in (5.0, 9.7):
        lathe(f'towerCourse{j}{z}', M['muTrim'], [((r + 0.16) * S, 0.0), ((r + 0.16) * S, 0.35 * S)], PL.p(x, y, z), segs=40)
    lathe(f'towerCornice{j}', M['muTrim'], [((r + 0.25) * S, 0.0), ((r + 0.7) * S, 0.7 * S), ((r + 0.7) * S, 1.0 * S)], PL.p(x, y, h - 1.0), segs=40)
    lathe(f'towerHelm{j}', M['muSlate'], [((r + 0.8) * S, 0.0), ((r + 0.2) * S, 1.0 * S), (r * 0.45 * S, helm * 0.6 * S), (0.12 * S, helm * S)], PL.p(x, y, h - 0.05),
          segs=32, smooth=True)
    lathe(f'towerFinial{j}', M['muGilt'], [(0.0, 0.0), (0.35 * S, 0.2 * S), (0.35 * S, 0.55 * S), (0.0, 0.75 * S)], PL.p(x, y, h + helm - 0.1), segs=12, smooth=True)
    bar(f'towerSpike{j}', M['muDark'], PL.p(x, y, h + helm + 0.5), PL.p(x, y, h + helm + 2.2), 0.07 * S)
    rows = [(2.2, 2.0), (6.2, 2.4), (10.8, 2.4)]
    if h > 20.0:                                                                           # the taller front towers have a fourth storey
        rows.append((14.8, 2.2))
    for a in outward:                                                                      # windows on its outer side
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        for z, hh in rows:
            K.window(x + r * c, y + r * s_, z, 1.0, hh, c, s_, frame='trim', bars=False)

# ------------------------------------------------------------------ the middle tower: clock, belfry, pinnacles, spire
TX0, TY0, TX1, TY1, TZ = -3.6, -9.6, 3.6, -2.0, 31.0
K.box('wall', TX0, TY0, TX1, TY1, -0.5, TZ)
TOUT = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.band('trim', TOUT, -0.5, 1.33, 0.32)
K.band('trim', TOUT, 5.02, 5.37, 0.18)
K.band('trim', TOUT, 9.72, 10.07, 0.18)
K.band('trim', TOUT, 15.02, 15.4, 0.22)
K.band('trim', TOUT, 23.0, 23.4, 0.22)
K.cornice('trim', TOUT, TZ, out=0.6, h=0.9)
K.portal(0.0, TY0, 0.75, 2.8, 4.4, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='trim', door='door')
K.window(0.0, TY0, 6.4, 1.6, 2.8, 0.0, -1.0, frame='trim', hood='pediment')
K.window(0.0, TY0, 11.0, 1.4, 2.6, 0.0, -1.0, frame='trim', hood='cornice')
K.window(0.0, TY0, 16.6, 1.2, 2.4, 0.0, -1.0, shape='round', frame='trim', bars=False)
for px, py, nx, ny in ((0.0, TY0, 0.0, -1.0), (TX0, (TY0 + TY1) / 2, -1.0, 0.0), (TX1, (TY0 + TY1) / 2, 1.0, 0.0)):
    K.relief('trim', px, py, nx, ny, -0.05, 0.1, [(1.6 * math.cos(2 * math.pi * k / 32), 20.6 + 1.6 * math.sin(2 * math.pi * k / 32)) for k in range(32)])
    K.relief('clock', px, py, nx, ny, -0.05, 0.16, [(1.3 * math.cos(2 * math.pi * k / 32), 20.6 + 1.3 * math.sin(2 * math.pi * k / 32)) for k in range(32)])
    K.relief('dark', px, py, nx, ny, -0.05, 0.2, [(-0.07, 20.6), (0.07, 20.6), (0.07, 21.65), (-0.07, 21.65)])
    K.relief('dark', px, py, nx, ny, -0.05, 0.22, [(0.0, 20.53), (0.75, 20.3), (0.77, 20.4), (0.0, 20.67)])
for px, py, nx, ny in ((0.0, TY0, 0.0, -1.0), (TX0, (TY0 + TY1) / 2, -1.0, 0.0), (TX1, (TY0 + TY1) / 2, 1.0, 0.0), (0.0, TY1, 0.0, 1.0)):
    for u in (-1.6, 1.6):                                                                 # the belfry's paired arches
        K.opening('dark', px - ny * u, py + nx * u, 24.6, 1.2, 4.2, nx, ny, 'round', 0.4)
        K.opening('trim', px - ny * u, py + nx * u, 24.3, 1.8, 4.9, nx, ny, 'round', 0.25)
for x, y in TOUT:
    K.pinnacle(x, y, TZ, 4.2, 1.0, shaft='trim', top='roof')
K.spire(0.0, (TY0 + TY1) / 2, TZ - 0.1, 4.3, 14.5, M['muSlate'], sides=8, finial='ball', finial_mat=M['muGilt'], name='spire')
bar('spireSpike', M['muDark'], PL.p(0.0, (TY0 + TY1) / 2, TZ + 15.0), PL.p(0.0, (TY0 + TY1) / 2, TZ + 17.0), 0.08 * S)

# ------------------------------------------------------------------ the stone bridge over the moat
DECK = [(-21.0, -1.0), (-21.0, 0.75), (-9.6, 0.75), (-9.6, -1.0), (-12.4, -1.0)]
for k in range(1, 9):
    t = k / 8
    DECK.append((-12.4 - 6.4 * t, -1.0 + 1.25 * math.sin(math.pi * t)))
DECK.append((-21.0 + 0.2, -1.0))
K.prism_x('trim', -3.0, 3.0, DECK)
for x in (-3.3, 2.7):
    K.box('trim', x, -21.0, x + 0.6, -9.6, 0.7, 1.7)
    K.box('trim', x - 0.1, -21.0, x + 0.7, -20.4, 0.7, 2.1)
    K.box('trim', x - 0.1, -13.2, x + 0.7, -12.6, 0.7, 2.1)

K.build({'wall': M['muWall'], 'trim': M['muTrim'], 'roof': M['muSlate'], 'glass': M['muGlass'], 'door': M['muDoor'], 'dark': M['muDark'],
         'clock': M['muClock']}, name='castle')

# ------------------------------------------------------------------ the English Bridge over the Neisse
K2 = Kit(PL)
nxr, nyr = -RIVER_D[1], RIVER_D[0]                         # across the river
bx, by = RIVER_P
SPAN = 6.0
for side in (-1.0, 1.0):                                    # the stone abutments on each bank
    ax, ay = bx + nxr * side * (SPAN + 1.0), by + nyr * side * (SPAN + 1.0)
    K2.turned_box('trim', ax, ay, 3.2, 5.6, WATER, 0.9, math.atan2(nyr, nxr))
ARCH = [(-SPAN - 0.6 + (2 * SPAN + 1.2) * k / 16, 0.9 + 1.7 * math.sin(math.pi * k / 16)) for k in range(17)]


def on_bridge(u, z, w):
    """A point of the bridge: u across the river from its middle, w along the river, at height z."""
    return PL.p(bx + nxr * u + RIVER_D[0] * w, by + nyr * u + RIVER_D[1] * w, z)


bm = K2.bm('deck')                                          # the deck: its arched side profile run the deck's width
add_prism(bm, [bm.verts.new(on_bridge(u, z, -1.5)) for u, z in ARCH + [(u, z - 0.4) for u, z in reversed(ARCH)]],
          [bm.verts.new(on_bridge(u, z, 1.5)) for u, z in ARCH + [(u, z - 0.4) for u, z in reversed(ARCH)]])
for side in (-1.0, 1.0):                                    # the white fascia, the railing and its posts either side
    tube(f'bridgeFascia{side}', M['muBridge'], [on_bridge(u, z - 0.2, 1.6 * side) for u, z in ARCH], 0.2 * S)
    tube(f'bridgeRail{side}', M['muBridge'], [on_bridge(u, z + 1.1, 1.5 * side) for u, z in ARCH], 0.08 * S)
    for k, (u, z) in enumerate(ARCH):
        bar(f'bridgePost{side}{k}', M['muBridge'], on_bridge(u, z - 0.1, 1.5 * side), on_bridge(u, z + 1.1, 1.5 * side), 0.07 * S)
        if k % 2 == 0 and 0 < k < 16:
            bar(f'bridgeBrace{side}{k}', M['muBridge'], on_bridge(u, z + 0.1, 1.5 * side), on_bridge(ARCH[k + 2][0], ARCH[k + 2][1] + 1.0, 1.5 * side), 0.05 * S)

# ------------------------------------------------------------------ the park: clumps of trees kept back, people


def tree(j, x, y, h, role):
    bar(f'treeTrunk{j}', M['trunk'], PL.p(x, y, -0.2), PL.p(x, y, h - 3.0), 0.4 * S)
    K2.blob(role, x, y, h - 2.2, 2.8, 0.78)
    for a in range(6):
        ang = 2 * math.pi * a / 6 + j
        K2.blob(role, x + 2.1 * math.cos(ang), y + 2.1 * math.sin(ang), h - 3.0 + 0.4 * (a % 2), 2.0, 0.72)


CLUMPS = ((-38.0, 26.0, 11.0, 'tree'), (-33.0, 33.0, 12.0, 'beech'), (-24.0, 38.0, 11.5, 'tree'), (-40.0, 14.0, 10.0, 'beech'), (-41.0, 4.0, 10.5, 'tree'),
          (-12.0, 41.0, 11.0, 'beech'), (0.0, 42.5, 11.5, 'tree'), (14.0, 41.0, 11.0, 'tree'), (24.0, 37.0, 10.5, 'beech'))
for j, (x, y, h, role) in enumerate(CLUMPS):
    if PL.r(x, y) + 4.2 < PL.reach - 0.6:
        tree(j, x, y, h, role)
SPOTS = [(-2.0, -17.0, 0.75), (1.5, -14.0, 0.75), (-6.0, -12.0, 0.2), (7.0, -11.0, 0.2), (-15.0, -10.5, 0.2), (16.0, -11.5, 0.2), (-4.0, -24.0), (-14.0, -30.0),
          (10.0, -25.5), (24.0, -23.0), (33.5, -6.0), (34.0, 14.0), (bx, by, 2.6), (bx + 1.5, by - 0.8, 2.5), (-24.0, -30.5)]
K2.people(SPOTS, PL.people_scale(), seed=1785)
K2.build({'trim': M['muTrim'], 'deck': M['muDeck'], 'tree': M['muTree'], 'beech': M['muBeech']}, name='park')

render('muskau')
