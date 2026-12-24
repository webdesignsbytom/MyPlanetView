# Bom Jesus do Monte above Braga in the high-quality look (hq.py), laid out in metres (the hill lower and
# the stairway shorter than they are, the funicular brought in beside it): the baroque stairway climbing
# the wooded hillside, its flights turning in and out between white plastered walls with dark granite
# pilasters, copings and obelisks, a fountain in its niche on every other landing and statues on the
# walls; the terrace at the top with its fountain and statues along its balustrade, and the church's
# granite and white front with its portico door, pediment and two towers under their domes and
# lanterns; the water-balanced funicular running up through the trees beside it, its two cars and its
# stations; the plaza and the granite gateway at the foot; the woods; people.
# Run: blender -b --factory-startup -P bom-jesus-braga.py -- bom-jesus-braga-1024.png 1024 bom-jesus-braga.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1723)
S = 0.016
TURN = math.radians(-10.0)

M['cal'] = material('bragaPlaster', '#f3f0e8', 0.7, vary='#e8e4da', vary_scale=20, bump=0.04, bump_scale=300)
M['granite'] = material('bragaGranite', '#706f6a', 0.8, vary='#605f5a', vary_scale=40, bump=0.15, bump_scale=300)
M['steps'] = material('bragaSteps', '#a6a49c', 0.8, vary='#96948c', vary_scale=40, bump=0.1, bump_scale=300)
M['paving'] = masonry('bragaPaving', '#b4b1a7', '#8f8c83', scale=1 / (1.0 * S), rough=0.8, vary='#aaa79d')
M['tiles'] = banded(material('bragaTiles', '#b45a3a', 0.7, vary='#a34f33', vary_scale=40, bump=0.2, bump_scale=300), 'Y', 1 / (0.3 * S), 0.3)
M['dome'] = material('bragaDome', '#7c7b76', 0.6, vary='#6e6d68', vary_scale=20, bump=0.1, bump_scale=300)
M['recess'] = material('bragaRecess', '#34312d', 0.85)
M['statue'] = material('bragaStatue', '#e6e2d8', 0.6)
M['bell'] = material('bragaBell', '#8a6a3a', 0.35, metallic=0.8)
M['earth'] = material('bragaFloor', '#4f7a36', 0.9, vary='#5a6a3a', vary_scale=20, bump=0.3, bump_scale=200)
M['rail'] = material('rail', '#5d5f62', 0.4, metallic=0.7)
M['carBlue'] = material('elevadorBlue', '#2f5d8e', 0.4, coat=0.5)
M['carCream'] = material('elevadorCream', '#efe6cc', 0.5, coat=0.3)
M['wood'] = material('sleeper', '#5a4430', 0.8)
M['road'] = material('bragaRoad', '#55534f', 0.85, vary='#4c4a46', vary_scale=30, bump=0.05, bump_scale=300)
M['tyre'] = material('tyre', '#1d1d1f', 0.8)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def xy(x, y):
    p = P(x, y, 0)
    return (p.x, p.y)


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def prism_xz(bm, y0, y1, poly):
    """A solid across y0..y1 whose face is poly [(x, z), ...] (a pediment)."""
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in poly], [bm.verts.new(P(x, y1, z)) for x, z in poly])


def prism_yz(bm, x0, x1, quad):
    """A solid across x0..x1 whose side is the quad [(y, z), ...] (a sloping parapet, a flight's wall)."""
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in quad], [bm.verts.new(P(x1, y, z)) for y, z in quad])


BEFORE = set(bpy.data.objects)
WIN, OPEN, DOOR = [], [], []


def win(x, y, z, w, h, normal, shape='rect', kind=None):
    (WIN if kind is None else kind).append((*xy(x, y), G + z * S, w * S, h * S, normal, shape))


# ------------------------------------------------------------------ the levels: landings, flights and walls, from the foot to the terrace
N = 7                                                 # six levels of the Five Senses, one of the Three Virtues
Y0, DY, LD, DZ = -60.0, 11.0, 4.0, 4.5                # the first landing, a level's length, a landing's depth, a level's rise
HW = 10.5                                             # the stairway's half width
ZT = N * DZ                                           # the terrace's height
YT = Y0 + N * DY                                      # where the terrace begins


def level_of(y):
    return max(0, min(N - 1, int((y - Y0) // DY)))


def ramp(y):
    return ZT * min(1.0, max(0.0, (y - Y0) / (YT - Y0)))


def ground(x, y):
    ax = abs(x)
    if -91.0 < y < -81.0:                              # the road at the foot, level out to the edge on both sides
        return 0.0
    if y >= YT - 0.5 and ax < 28.5:                    # the terrace
        return ZT - 0.4
    if y < Y0 and ax < 22.0:                           # the plaza at the foot
        return 0.0
    if Y0 <= y < YT and ax < HW + 0.2:                 # under the stairway
        return level_of(y) * DZ - 0.5
    bump = 2.5 * smooth((ax - HW) / 8.0) * (1 - smooth((y - 4.0) / 12.0))
    side = ramp(y) + bump
    if y >= YT - 0.5:                                  # the woods round the terrace, a little higher
        side = ZT + 1.2 * smooth((ax - 28.5) / 10.0)
    if y < Y0:
        side = 0.6 * smooth((ax - 22.0) / 10.0)
    return side * smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.22)


def H(x, y):
    return ground(x / S, y / S) * S + 0.0006


def pick(z, nz, x, y):
    if z < 0.3 * S and abs(x / S) < 22 and y / S < Y0:
        return 1
    if math.hypot(x, y) > 1.25:                        # the hillside's grass where it comes down to the rim, wrapping over the edge
        return 0
    return 2 if nz < 0.55 else 0


ground_tile(H, [M['grass'], M['paving'], M['earth']], pick)    # the hillside and the base one piece

STEPS, CAPS, PLASTER, GRAN = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
PINNACLES, STATUES = [], []


def pinnacle(x, y, z):
    PINNACLES.append((x, y, z))


for i in range(N):
    yl, yb0, yb1 = Y0 + i * DY, Y0 + i * DY + LD, Y0 + (i + 1) * DY
    z0, z1 = i * DZ, (i + 1) * DZ
    slab(f'landing{i}', M['paving'], [xy(-HW, yl), xy(HW, yl), xy(HW, yb0), xy(-HW, yb0)], G + (z0 - 0.6) * S, G + z0 * S, margin=0.01)
    outer = i % 2 == 0
    flights = ((5.6, 9.2), (-9.2, -5.6)) if outer else ((0.6, 4.2), (-4.2, -0.6))
    walls = ((-5.6, 5.6), (9.2, HW), (-HW, -9.2)) if outer else ((-0.6, 0.6), (4.2, HW), (-HW, -4.2))
    n = 15
    for fx0, fx1 in flights:                            # the steps
        for s in range(n):
            ya = yb0 + (yb1 - yb0) * s / n
            yb = yb0 + (yb1 - yb0) * (s + 1) / n
            cube(STEPS, (fx0 + fx1) / 2, (ya + yb) / 2, (z0 - 0.4 + z0 + (s + 1) * DZ / n) / 2, fx1 - fx0, yb - ya, (s + 1) * DZ / n + 0.4)
    for wx0, wx1 in walls:
        thin = wx1 - wx0 < 2.0                          # the low spine between inner flights, or a flight's outer edge
        if thin:
            prism_yz(PLASTER, wx0, wx1, [(yb0, z0 - 0.4), (yb1, z1 - 0.4), (yb1, z1 + 1.0), (yb0, z0 + 1.0)])
            prism_yz(CAPS, wx0 - 0.12, wx1 + 0.12, [(yb0, z0 + 1.0), (yb1, z1 + 1.0), (yb1, z1 + 1.25), (yb0, z0 + 1.25)])
            pinnacle((wx0 + wx1) / 2, yb0 + 0.3, z0 + 1.25)
            continue
        cube(PLASTER, (wx0 + wx1) / 2, (yb0 + yb1) / 2, (z0 - 0.4 + z1) / 2, wx1 - wx0, yb1 - yb0, z1 - z0 + 0.4)
        cube(CAPS, (wx0 + wx1) / 2, (yb0 + yb1) / 2, z1 + 0.05, wx1 - wx0 + 0.1, yb1 - yb0, 0.1)          # its top, paved
        cube(GRAN, (wx0 + wx1) / 2, yb0 - 0.15, z1 - 0.25, wx1 - wx0 + 0.3, 0.4, 0.5)                    # the cornice
        for x in (wx0 + 0.3, wx1 - 0.3):                                                                    # the pilasters at its corners
            cube(GRAN, x, yb0 - 0.1, (z0 + z1 - 0.5) / 2, 0.6, 0.3, z1 - z0 - 0.5)
        cube(PLASTER, (wx0 + wx1) / 2, yb0 + 0.25, z1 + 0.55, wx1 - wx0, 0.5, 1.1)                       # the parapet on top, its coping
        cube(CAPS, (wx0 + wx1) / 2, yb0 + 0.25, z1 + 1.18, wx1 - wx0 + 0.15, 0.7, 0.16)
        for x in (wx0 + 0.3, wx1 - 0.3):
            pinnacle(x, yb0 + 0.25, z1 + 1.26)
        for x in (wx0, wx1):                                                                                # the parapets along the flights
            if abs(x) >= HW - 0.01:
                continue
            xo = wx0 if x == wx0 else wx1 - 0.5
            cube(PLASTER, xo + 0.25, (yb0 + yb1) / 2, z1 + 0.55, 0.5, yb1 - yb0, 1.1)
            cube(CAPS, xo + 0.25, (yb0 + yb1) / 2, z1 + 1.18, 0.7, yb1 - yb0, 0.16)
        cx = (wx0 + wx1) / 2
        if wx1 - wx0 > 8.0:                             # the fountain in its niche in the middle wall, a figure over its basin
            win(cx, yb0, z0 + 0.9, 2.4, 3.3, (0, -1), 'round', OPEN)
            STATUES.append((cx, yb0 - 0.3, z0 + 1.5, 1.0))
            for s in (-1, 1):
                cube(GRAN, cx + s * 1.75, yb0 - 0.2, z0 + 2.3, 0.5, 0.4, 4.6)
            cube(GRAN, cx, yb0 - 0.25, z0 + 4.85, 4.3, 0.5, 0.5)
            lathe(f'basin{i}', M['granite'], [(2.0 * S, 0.0), (2.1 * S, 0.9 * S), (1.85 * S, 0.9 * S), (1.8 * S, 0.3 * S), (0.0, 0.3 * S)],
                  P(cx, yb0 - 0.6, z0), segs=24, sy=0.55)
            cylinder(f'basinWater{i}', M['water'], 1.8 * S, 0.05 * S, (0, 0, 0), segs=24,
                     matrix=Matrix.Translation(P(cx, yb0 - 0.6, z0 + 0.75)) @ Matrix.Diagonal((1.0, 0.55, 1.0, 1.0)))
        elif wx1 - wx0 > 3.0:                           # a statue on its pedestal before the side walls
            STATUES.append((cx, yb0 - 0.6, z0 + 1.3, 0.9))
            cube(GRAN, cx, yb0 - 0.6, z0 + 0.65, 1.1, 1.1, 1.3)

# ------------------------------------------------------------------ the terrace at the top: its paving, balustrade, statues and fountain
TW = 28.0
slab('terrace', M['paving'], [xy(-TW, YT), xy(TW, YT), xy(TW, 70.0), xy(-TW, 70.0)], G + (ZT - 0.6) * S, G + ZT * S, margin=0.02)
for x0, x1 in ((-TW, -HW), (HW, TW)):                 # the terrace's front wall beside the stairway
    cube(PLASTER, (x0 + x1) / 2, YT + 0.3, ZT - 2.0, x1 - x0, 0.6, 4.0)
    cube(GRAN, (x0 + x1) / 2, YT + 0.1, ZT - 0.25, x1 - x0, 0.4, 0.5)
for x0, x1 in ((-TW, -HW), (-HW, HW), (HW, TW)):      # its balustrade, and statues along it
    cube(GRAN, (x0 + x1) / 2, YT + 0.3, ZT + 0.1, x1 - x0, 0.7, 0.2)
    cube(GRAN, (x0 + x1) / 2, YT + 0.3, ZT + 1.05, x1 - x0, 0.75, 0.18)
    x = x0 + 0.4
    while x < x1 - 0.3:
        cube(GRAN, x, YT + 0.3, ZT + 0.6, 0.18, 0.18, 0.85)
        x += 0.45
for x in (-TW + 0.5, -20.0, -HW - 0.5, -5.0, 5.0, HW + 0.5, 20.0, TW - 0.5):
    cube(GRAN, x, YT + 0.3, ZT + 0.65, 0.8, 0.8, 1.3)
    STATUES.append((x, YT + 0.3, ZT + 1.3, 1.0))
for x in (-TW, TW):                                    # its side walls
    s = 1 if x > 0 else -1
    cube(GRAN, x - s * 0.3, (YT + 70.0) / 2, ZT + 0.5, 0.6, 70.0 - YT, 1.0)
FX, FY = 0.0, YT + 8.0                                # the fountain in the middle of the terrace
cylinder('terraceBasin', M['granite'], 3.4 * S, 0.8 * S, P(FX, FY, ZT), segs=8)
cylinder('terraceWater', M['water'], 3.1 * S, 0.05 * S, P(FX, FY, ZT + 0.72), segs=8)
lathe('terracePillar', M['granite'], [(0.6 * S, 0.0), (0.4 * S, 1.2 * S), (0.9 * S, 1.5 * S), (0.3 * S, 2.0 * S), (0.3 * S, 3.0 * S), (0.0, 3.0 * S)], P(FX, FY, ZT + 0.7), segs=12)
STATUES.append((FX, FY, ZT + 3.7, 1.1))

# ------------------------------------------------------------------ the church: its granite and white front, the towers, the nave
CY = YT + 17.0                                        # the towers' fronts
ZC = ZT + 19.0                                        # the main cornice
block('churchFront', M['cal'], -8.5, 8.5, CY + 0.6, CY + 8.0, ZT, ZC)
block('nave', M['cal'], -8.0, 8.0, CY + 8.0, CY + 34.0, ZT, ZT + 17.0)
gable_roof('naveRoof', M['tiles'], -8.6 * S, 8.6 * S, (CY + 7.8) * S, (CY + 34.5) * S, G + (ZT + 17.0) * S, 5.0 * S, over=0.0, along='y')
block('apse', M['cal'], -5.5, 5.5, CY + 34.0, CY + 40.0, ZT, ZT + 14.0)
hip_roof('apseRoof', M['tiles'], 0.0, (CY + 37.0) * S, G + (ZT + 14.0) * S, 12.0 * S, 7.0 * S, 3.0 * S, over=0.0)
for s in (-1, 1):
    cube(GRAN, s * 8.15, (CY + 8.0 + CY + 34.0) / 2, ZT + 16.6, 0.5, 26.0, 0.8)                         # the nave's cornice
    for y in (CY + 12.0, CY + 18.0, CY + 24.0, CY + 30.0):
        win(s * 8.0, y, ZT + 9.0, 1.8, 4.2, (s, 0), 'round')
cube(GRAN, 0.0, CY + 0.35, ZT + 0.4, 17.4, 0.6, 0.8)                                                    # the front's plinth
for x in (-8.15, -3.4, 3.4, 8.15):                                                                     # its pilasters
    cube(GRAN, x, CY + 0.35, (ZT + ZC) / 2, 0.8 if abs(x) > 5 else 0.7, 0.5, ZC - ZT)
for z0, z1, out in ((ZT + 8.6, ZT + 9.4, 0.6), (ZC - 0.9, ZC, 0.8)):                                     # the entablatures
    cube(GRAN, 0.0, CY + 0.6 - out / 2, (z0 + z1) / 2, 17.6, out, z1 - z0)
win(0.0, CY + 0.6, ZT + 0.8, 3.2, 6.2, (0, -1), 'round', DOOR)                                          # the door between paired columns
for x in (-2.95, -2.25, 2.25, 2.95):
    column(f'doorCol{x}', M['granite'], *xy(x, CY), G + (ZT + 0.8) * S, 6.2 * S, 0.3 * S, segs=12)
cube(GRAN, 0.0, CY - 0.05, ZT + 7.35, 7.0, 0.9, 0.5)
prism_xz(GRAN, CY - 0.5, CY + 0.6, [(-3.5, ZT + 7.6), (3.5, ZT + 7.6), (0.0, ZT + 8.8)])
win(0.0, CY + 0.6, ZT + 10.4, 2.2, 3.6, (0, -1), 'round')                                              # the window over it, its balcony
cube(GRAN, 0.0, CY + 0.1, ZT + 10.2, 3.4, 1.0, 0.3)
for k in range(7):
    cube(GRAN, -1.35 + k * 0.45, CY - 0.25, ZT + 10.8, 0.12, 0.12, 0.9)
cube(GRAN, 0.0, CY - 0.25, ZT + 11.3, 3.2, 0.2, 0.15)
cube(GRAN, 0.0, CY + 0.35, ZT + 14.3, 3.0, 0.5, 0.4)
for s in (-1, 1):                                                                                       # the niches with statues in the side bays
    x = s * 5.8
    win(x, CY + 0.6, ZT + 2.2, 1.7, 3.6, (0, -1), 'round', OPEN)
    STATUES.append((x, CY + 0.2, ZT + 2.3, 1.0))
    cube(GRAN, x, CY + 0.3, ZT + 2.05, 2.2, 0.7, 0.3)
    win(x, CY + 0.6, ZT + 11.0, 1.6, 2.8, (0, -1))
    cube(GRAN, x, CY + 0.35, ZT + 14.1, 2.2, 0.5, 0.35)
prism_xz(PLASTER, CY + 0.6, CY + 8.0, [(-8.5, ZC), (8.5, ZC), (0.0, ZC + 5.6)])                         # the pediment
for s in (-1, 1):
    bar(f'rake{s}', M['granite'], P(s * 8.9, CY + 0.3, ZC + 0.2), P(0.0, CY + 0.3, ZC + 6.3), 0.6 * S)   # the pediment's raking cornices
cylinder('pedimentClock', M['statue'], 1.2 * S, 0.3 * S, (0, 0, 0), segs=24,
         matrix=Matrix.Translation(P(0.0, CY + 0.6, ZC + 2.0)) @ Matrix.Rotation(math.radians(90.0), 4, 'X'))
annulus('pedimentClockRim', M['granite'], 1.5 * S, 1.2 * S, 0.0, 0.45 * S, segs=24,
        matrix=Matrix.Translation(P(0.0, CY + 0.65, ZC + 2.0)) @ Matrix.Rotation(math.radians(90.0), 4, 'X'))
cube(GRAN, 0.0, CY + 0.5, ZC + 6.4, 1.2, 1.0, 0.9)
bar('crossV', M['granite'], P(0.0, CY + 0.5, ZC + 6.8), P(0.0, CY + 0.5, ZC + 9.4), 0.3 * S)
bar('crossH', M['granite'], P(-0.8, CY + 0.5, ZC + 8.6), P(0.8, CY + 0.5, ZC + 8.6), 0.3 * S)
TT = ZT + 30.0                                        # the towers' tops
for s in (-1, 1):
    x0, x1 = sorted((s * 8.5, s * 14.5))
    xc, yc = (x0 + x1) / 2, CY + 3.0
    block(f'tower{s}', M['cal'], x0, x1, CY, CY + 6.0, ZT, TT)
    for x in (x0 + 0.4, x1 - 0.4):
        cube(GRAN, x, CY - 0.1, (ZT + TT) / 2, 0.8, 0.4, TT - ZT)
    xo = x0 if s < 0 else x1                           # the outer side's pilasters
    for y in (CY + 0.4, CY + 5.6):
        cube(GRAN, xo + s * 0.1, y, (ZT + TT) / 2, 0.4, 0.8, TT - ZT)
    for z0, z1 in ((ZT, ZT + 0.8), (ZT + 8.6, ZT + 9.4), (ZC - 0.9, ZC), (TT - 0.9, TT)):
        cube(GRAN, xc, yc, (z0 + z1) / 2, 6.6, 6.6, z1 - z0)
    for n, (x, y) in (((0, -1), (xc, CY)), ((s, 0), (xo, yc))):
        win(x, y, ZT + 3.0, 1.4, 3.0, n)
        win(x, y, ZT + 11.5, 1.6, 3.4, n, 'round')
        win(x, y, ZC + 1.6, 2.6, 6.0, n, 'round', OPEN)
    cylinder(f'bell{s}', M['bell'], 1.0 * S, 1.6 * S, P(xc, yc, ZC + 3.4), segs=16, r2=0.45 * S)
    for dx, dy, sx, sy in ((0.0, -2.95, 6.2, 0.3), (0.0, 2.95, 6.2, 0.3), (-2.95, 0.0, 0.3, 6.2), (2.95, 0.0, 0.3, 6.2)):   # the parapet on top
        cube(GRAN, xc + dx, yc + dy, TT + 0.55, sx, sy, 1.1)
    for cx_, cy_ in ((x0 + 0.3, CY + 0.3), (x1 - 0.3, CY + 0.3), (x0 + 0.3, CY + 5.7), (x1 - 0.3, CY + 5.7)):
        cube(GRAN, cx_, cy_, TT + 0.7, 0.7, 0.7, 1.4)
        pinnacle(cx_, cy_, TT + 1.4)
    lathe(f'drum{s}', M['cal'], [(2.3 * S, 0.0), (2.3 * S, 2.6 * S), (2.55 * S, 2.7 * S), (2.55 * S, 3.0 * S)], P(xc, yc, TT), segs=8)
    lathe(f'dome{s}', M['dome'], [(r * S, z * S) for r, z in ((2.45, 0.0), (2.4, 0.9), (2.0, 2.1), (1.2, 3.0), (0.6, 3.4), (0.55, 3.6))], P(xc, yc, TT + 3.0), segs=8)
    lathe(f'lantern{s}', M['cal'], [(0.55 * S, 0.0), (0.55 * S, 1.5 * S), (0.7 * S, 1.6 * S), (0.0, 2.6 * S)], P(xc, yc, TT + 6.6), segs=8)
    bar(f'towerCross{s}', M['granite'], P(xc, yc, TT + 9.2), P(xc, yc, TT + 11.0), 0.2 * S)
    bar(f'towerCrossH{s}', M['granite'], P(xc - 0.5, yc, TT + 10.4), P(xc + 0.5, yc, TT + 10.4), 0.2 * S)

# ------------------------------------------------------------------ the funicular: two tracks up through the trees, its cars, its stations
TRACKS = (-33.0, -30.0)
TY0, TY1 = -66.0, YT + 1.0                            # the track's foot and top


def track_z(x, y):
    return max(ground(x - 1.3, y), ground(x, y), ground(x + 1.3, y)) + 0.35


def frame(p0, p1):
    """A matrix turning a box's x across the track, y along it, z square to it, centred between p0 and p1."""
    ey = (p1 - p0).normalized()
    ex = Vector((1.0, 0.0, 0.0))
    ez = ex.cross(ey)
    m = Matrix((ex, ey, ez)).transposed().to_4x4()
    m.translation = (p0 + p1) / 2
    return m


BED, SLEEPERS = bmesh.new(), bmesh.new()
for k, x in enumerate(TRACKS):
    ys = [TY0 + (TY1 - TY0) * q / 60 for q in range(61)]
    pts = [P(x, y, track_z(x, y)) for y in ys]
    for q in range(60):
        p0, p1 = pts[q], pts[q + 1]
        L = (p1 - p0).length
        bmesh.ops.create_cube(BED, size=1.0, matrix=frame(p0, p1) @ Matrix.Translation((0, 0, -0.25 * S)) @ Matrix.Diagonal((2.4 * S, L * 1.02, 0.5 * S, 1)))
        for t in (0.25, 0.75):
            c = p0.lerp(p1, t)
            bmesh.ops.create_cube(SLEEPERS, size=1.0, matrix=frame(p0, p1) @ Matrix.Translation(c - (p0 + p1) / 2) @ Matrix.Translation((0, 0, 0.06 * S)) @ Matrix.Diagonal((2.0 * S, 0.25 * S, 0.12 * S, 1)))
    for r in (-0.5, 0.5):
        tube(f'rail{k}{r}', M['rail'], [p + Vector((r * S, 0, 0.2 * S)) for p in pts], 0.06 * S)
finish('trackBed', BED, M['steps'], smooth_sides=False)
finish('sleepers', SLEEPERS, M['wood'], smooth_sides=False)
for k, (x, y) in enumerate(((TRACKS[0], -36.0), (TRACKS[1], -4.0))):   # the two cars, one going up, one coming down
    p0, p1 = P(x, y - 3.5, track_z(x, y - 3.5)), P(x, y + 3.5, track_z(x, y + 3.5))
    m = frame(p0, p1)
    L = (p1 - p0).length / S
    for z0, z1, mat in ((0.3, 1.3, M['carBlue']), (1.3, 2.3, M['window']), (2.3, 2.9, M['carCream']), (2.9, 3.1, M['carBlue'])):
        box_m(f'car{k}{z0}', mat, m @ Matrix.Translation((0, 0, (z0 + z1) / 2 * S)), (2.5 * S, L * S, (z1 - z0) * S))
    for q in range(5):                                  # the window posts
        box_m(f'carPost{k}{q}', M['carCream'], m @ Matrix.Translation((0, (-L / 2 + 0.2 + q * (L - 0.4) / 4) * S, 1.8 * S)), (2.56 * S, 0.18 * S, 1.0 * S))
    for q in (-1, 1):
        box_m(f'carWheel{k}{q}', M['tyre'], m @ Matrix.Translation((0, q * (L / 2 - 1.2) * S, 0.15 * S)), (2.2 * S, 0.9 * S, 0.5 * S))
for k, (y0, y1, z) in enumerate(((TY0 - 7.0, TY0, track_z(-31.5, TY0)), (TY1 - 1.0, TY1 + 6.0, ZT))):   # the stations
    block(f'station{k}', M['cal'], -36.0, -27.0, y0, y1, z - 1.5, z + 5.0)
    for x in (-35.6, -27.4):
        cube(GRAN, x, (y0 + y1) / 2, z + 1.75, 0.5, y1 - y0 + 0.2, 6.5)
    cube(GRAN, -31.5, (y0 + y1) / 2, z + 4.7, 9.4, y1 - y0 + 0.4, 0.6)
    gable_roof(f'stationRoof{k}', M['tiles'], -36.3 * S, -26.7 * S, (y0 - 0.3) * S, (y1 + 0.3) * S, G + (z + 5.0) * S, 2.4 * S, over=0.0, along='y')
    for x in (-33.5, -29.5):
        win(x, y0, z + 0.2, 2.2, 3.2, (0, -1), 'round', DOOR)
    win(-36.0, (y0 + y1) / 2, z + 1.5, 1.4, 2.2, (-1, 0))

# ------------------------------------------------------------------ the plaza at the foot: the road, the granite gateway, its walls
slab('road', M['road'], [xy(-95, -90), xy(95, -90), xy(95, -82), xy(-95, -82)], G + 0.0006, G + 0.06 * S, margin=0.005)    # cut on one line at the edge
arcade_path('gateway', M['granite'], [xy(-5.0, -76.0), xy(5.0, -76.0)], 1.4 * S, G, 7.0 * S, 2.6 * S)
for s in (-1, 1):
    cube(GRAN, s * 4.4, -76.0, 4.0, 1.6, 1.8, 8.0)
    pinnacle(s * 4.4, -76.0, 8.0)
    cube(PLASTER, s * 13.0, -76.0, 1.0, 15.6, 0.6, 2.0)
    cube(CAPS, s * 13.0, -76.0, 2.08, 15.8, 0.8, 0.16)
cube(GRAN, 0.0, -76.0, 7.45, 10.4, 1.8, 0.9)
cube(GRAN, 0.0, -76.0, 8.6, 2.4, 0.8, 1.4)

# ------------------------------------------------------------------ the statues and obelisks
for k, (x, y, z, sc) in enumerate(STATUES):
    lathe(f'statue{k}', M['statue'], [(r * sc * S, h * sc * S) for r, h in ((0.42, 0.0), (0.38, 0.9), (0.28, 1.45), (0.18, 1.55), (0.0, 1.56))], P(x, y, z), segs=10, smooth=True)
    cylinder(f'statueHead{k}', M['statue'], 0.15 * sc * S, 0.3 * sc * S, P(x, y, z + 1.55 * sc), segs=10)
PIN = bmesh.new()
for x, y, z in PINNACLES:
    cube(PIN, x, y, z + 0.25, 0.6, 0.6, 0.5)
    bmesh.ops.create_cone(PIN, cap_ends=True, cap_tris=False, segments=4, radius1=0.32 * S, radius2=0.08 * S, depth=1.7 * S,
                          matrix=Matrix.Translation(P(x, y, z + 0.5 + 0.85)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    bmesh.ops.create_icosphere(PIN, subdivisions=1, radius=0.17 * S, matrix=Matrix.Translation(P(x, y, z + 2.35)))
finish('obelisks', PIN, M['granite'], smooth_sides=False)
finish('steps', STEPS, M['steps'], smooth_sides=False)
finish('plaster', PLASTER, M['cal'], smooth_sides=False)
finish('copings', CAPS, M['granite'], smooth_sides=False)
finish('graniteTrim', GRAN, M['granite'], smooth_sides=False)

# ------------------------------------------------------------------ the woods on the hillside
M['leafLight'] = material('leafLight', '#78a845', 0.8, vary='#6a9a3c', vary_scale=14, bump=0.4, bump_scale=90)


def clear(x, y):
    if Y0 - 3.0 < y < YT + 1.0 and -19.0 < x < HW + 2.0:          # the stairway and the view of it
        return False
    if y > YT - 2.0 and abs(x) < TW + 1.5:                        # the terrace and church
        return False
    if y < Y0 + 1.0 and abs(x) < 23.0:                            # the plaza
        return False
    if -38.0 < x < -25.0 and TY0 - 9.0 < y < TY1 + 8.0:           # the funicular and the view of it
        return False
    return not -91.0 < y < -81.0                                  # the road


WOODS = {'leafDark': [], 'leaf': [], 'leafLight': []}
for _ in range(9000):
    x, y = rng.uniform(-90, 90), rng.uniform(-90, 90)
    if math.hypot(x, y) > 88.0 or not clear(x, y):
        continue
    r = rng.uniform(3.0, 4.6)
    z = ground(x, y) + rng.uniform(4.0, 7.5)
    kind = ('leafDark', 'leafDark', 'leaf', 'leafLight')[rng.randrange(4)]
    WOODS[kind].append((P(x, y, z), r * S, 0.8))
    if sum(len(v) for v in WOODS.values()) > 1100:
        break
for kind, blobs in WOODS.items():
    blob_cloud(f'woods{kind}', M[kind], blobs, subdivisions=2)
M['camellia'] = material('camellia', '#2f6b34', 0.7, vary='#3d7d3a', vary_scale=20, bump=0.4, bump_scale=120)
M['camelliaPink'] = material('camelliaPink', '#d9517a', 0.6, vary='#e87a96', vary_scale=40, sss=0.1)
LOW = {'camellia': [], 'camelliaPink': []}             # low bushes where the view to the stairway is kept clear
for _ in range(3000):
    x, y = rng.uniform(-25.0, -11.5), rng.uniform(Y0 - 2.0, YT - 1.0)
    if not -38.0 < x < -25.0 and all(math.hypot(x - c.x / S, y - c.y / S) > 2.0 for c, _r, _q in LOW['camellia'][-30:]):
        r = rng.uniform(0.9, 1.4)
        LOW['camellia'].append((P(x, y, ground(x, y) + r * 0.5), r * S, 0.75))
        if rng.random() < 0.35:
            LOW['camelliaPink'].append((P(x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), ground(x, y) + r * 0.95), 0.35 * r * S, 0.8))
for kind, blobs in LOW.items():
    blob_cloud(f'low{kind}', M[kind], blobs, subdivisions=2)
for k, (x, y) in enumerate(((21.0, YT + 6.0), (24.5, YT + 14.0), (22.0, YT + 24.0), (-22.0, YT + 26.0), (-24.5, YT + 36.0))):   # plane trees on the terrace
    tree(f'terraceTree{k}', *xy(x, y), h=rng.uniform(10.0, 12.0) * S, r=rng.uniform(3.4, 4.0) * S, mat='leaf', z=G + ZT * S)
for k in range(26):                                    # tall pines among them
    for _ in range(50):
        x, y = rng.uniform(-85, 85), rng.uniform(-85, 85)
        if math.hypot(x, y) < 84.0 and clear(x, y):
            break
    fir(f'pine{k}', *xy(x, y), h=rng.uniform(16.0, 22.0) * S, r=rng.uniform(3.0, 3.8) * S, z=G + ground(x, y) * S)

# ------------------------------------------------------------------ people
SPOTS = [(0.0, -70.0), (3.0, -66.0), (-6.0, -63.0), (8.0, -58.5), (-7.0, -57.5), (2.0, -46.5), (-1.5, -35.5), (7.0, -38.0), (-7.4, -27.0),
         (1.0, -13.0), (-2.5, -2.0), (6.0, 7.0), (-3.0, 10.5), (4.0, YT + 4.0), (-6.0, YT + 6.0), (8.0, YT + 12.0), (-9.0, YT + 13.0), (2.0, CY - 3.0),
         (-14.0, -74.0), (14.0, -71.0), (-31.5, TY0 - 8.0)]
for k, (x, y) in enumerate(SPOTS):
    if Y0 <= y < YT:
        z = level_of(y) * DZ
    elif y >= YT:
        z = ZT
    else:
        z = 0.0
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=G + z * S, scale=0.45)

glazed('windows', WIN, M['granite'], glass=M['window'], depth=0.08 * S)
windows('openings', M['recess'], OPEN, depth=0.12 * S)
glazed('doors', DOOR, M['granite'], glass=M['door'], depth=0.12 * S, bars=False)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('bom-jesus-braga')
