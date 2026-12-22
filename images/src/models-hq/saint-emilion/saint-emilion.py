# Saint-Émilion in the high-quality look (hq.py, parts.py), laid out in metres: the monolithic church
# standing for the wine town. The honey limestone cliff over the Place de l'Église Monolithe, the
# church's front carved in it: three tall pointed windows with their mullions and tracery between flat
# rock pilasters, the Gothic portal in its orders of arches, cellar doors in the rock; the stair climbing
# the rock's face to the Place du Clocher, its sloping parapet, the arches under it and its landing. On
# the rock over the church the bell tower: its plinth, the Romanesque lower stage with its blind arcade
# and door, the twin round-arched windows of the middle stage, the Gothic belfry with its tall louvred
# openings, stepped corner buttresses, gargoyles, the corbelled gallery with its balustrade and
# crocketed corner pinnacles; the octagonal stone spire with its crockets, gabled lucarnes and iron
# cross. The iron railing along the cliff's top; the café umbrellas, plane trees and people on the
# square below, plane trees on the plateau and the vineyard's rows behind the tower.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P saint-emilion.py -- saint-emilion-1024.png 1024 saint-emilion.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1110)
PL = Plan(0.044, origin=(0.0, 0.0))
S = PL.S
CF = -6.0                 # the cliff's face
CH = 12.0                 # the plateau's height over the square
TX, TY, A = 3.0, 4.5, 4.2  # the tower's middle and half its width

M['seRock'] = cavity(banded(material('seRock', '#d8bf8c', 0.9, vary='#c9ae7a', vary_scale=6, bump=0.55, bump_scale=50), 'Z', 0.314 / (0.9 * S), strength=0.3), 0.04, 0.4)
M['seStone'] = cavity(ashlar('seStone', '#e4d2a6', '#c2ad83', '#dac595', 0.9, 0.45, S), 0.02, 0.5)
M['seTrim'] = cavity(material('seTrim', '#eadbb4', 0.7, vary='#dfcda2', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.5)
M['seAged'] = cavity(material('seAged', '#b9a47e', 0.85, vary='#a8936d', vary_scale=10, bump=0.2, bump_scale=160), 0.02, 0.5)
M['seShade'] = material('seShade', '#3a3127', 0.85)
M['seGlass'] = material('seGlass', '#43505a', 0.3, vary='#4f5d68', vary_scale=4)
M['seDoor'] = material('seDoor', '#5b3c22', 0.7, vary='#4c321c', vary_scale=30)
M['seIron'] = material('seIron', '#2e3134', 0.5, metallic=0.6)
M['seSquare'] = ashlar('seSquare', '#cdbf9f', '#a99b7e', '#c3b494', 0.6, 0.4, S)
M['sePlace'] = ashlar('sePlace', '#d8cbab', '#b2a487', '#cdbf9e', 1.0, 0.7, S)
M['seVerge'] = material('seVerge', '#7ea552', 0.9, vary='#6f9646', vary_scale=12, bump=0.3, bump_scale=200)
M['seSoil'] = material('seSoil', '#a5825c', 0.95, vary='#957350', vary_scale=40, bump=0.4, bump_scale=200)
M['seVine'] = material('seVine', '#5d8f35', 0.8, vary='#6fa040', vary_scale=40, bump=0.5, bump_scale=200)
M['seCanvas'] = material('seCanvas', '#8a2d2f', 0.75, vary='#7b2628', vary_scale=20)
M['seCanvasLight'] = material('seCanvasLight', '#efe6d2', 0.75)


# ------------------------------------------------------------------ the ground: the square below, the plateau with its paving and the vineyard
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def gh(x, y):
    return CH if y > CF else 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < CF + 0.5:
        return 0
    if Y < 13.0:
        return 1
    return 2 if Y < 14.5 else 3


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['seSquare'], M['sePlace'], M['seVerge'], M['seSoil']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def chord(y, inset):
    """Half the base's width at y, `inset` metres in from its edge."""
    return math.sqrt(max(0.0, (PL.reach - inset) ** 2 - (y - PL.oy) ** 2))


def railing(points, z, h=1.1, step=1.6):
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        length = math.hypot(bx - ax, by - ay)
        a = math.atan2(by - ay, bx - ax)
        K.turned_box('iron', (ax + bx) / 2, (ay + by) / 2, length, 0.08, z + h - 0.08, z + h, a)
        K.turned_box('iron', (ax + bx) / 2, (ay + by) / 2, length, 0.05, z + 0.25, z + 0.3, a)
        n = max(1, int(length / step))
        for k in range(n + 1):
            t = k / n
            K.turned_box('iron', ax + (bx - ax) * t, ay + (by - ay) * t, 0.07, 0.07, z, z + h, a)


# ------------------------------------------------------------------ the cliff and the church's front carved in it
QH = chord(CF, 0.3)
GAP0, GAP1 = -13.0, -9.0                                                 # where the stair's landing comes onto the plateau
K.box('rock', -QH, CF - 1.0, GAP0, CF + 1.0, -0.5, CH + 0.3)
K.box('rock', GAP1, CF - 1.0, QH, CF + 1.0, -0.5, CH + 0.3)
K.box('trim', GAP0, CF - 1.0, GAP1, CF + 1.0, -0.5, CH + 0.12)
for k in range(30):                                                       # tufts along the cliff's top
    x = rng.uniform(-QH + 2.0, QH - 2.0)
    if not GAP0 - 1.0 < x < GAP1 + 1.0:
        K.blob('vine', x, CF - 0.9, CH + 0.2, rng.uniform(0.35, 0.7), 0.6)
FACE = CF - 1.0
for x in (-4.5, 1.0, 6.5):
    K.gothic_window(x, FACE, 1.6, 3.2, 8.2, 0.0, -1.0, lights=3, frame='trim', glass='glass')
    K.opening('shade', x, FACE, 0.0, 1.4, 1.5, 0.0, -1.0, 'rect', 0.3)
for x in (-7.3, -1.75, 3.75, 9.3):                                        # the flat rock pilasters between the bays
    K.relief('trim', x, FACE, 0.0, -1.0, -0.1, 0.35, [(-0.6, -0.2), (0.6, -0.2), (0.6, 11.0), (-0.6, 11.0)])
K.relief('trim', 1.0, FACE, 0.0, -1.0, -0.1, 0.4, [(-8.0, 10.9), (8.0, 10.9), (8.0, 11.4), (-8.0, 11.4)])
K.portal(14.0, FACE, 0.0, 2.6, 4.6, 0.0, -1.0, orders=4, shape='pointed', frame='trim', inner='aged', door='door', gable=3.0, crockets='trim', step=0.45)
K.relief('aged', 14.0, FACE, 0.0, -1.0, -0.1, 0.25, [(-1.3, 3.0), (1.3, 3.0), (1.3, 3.25), (-1.3, 3.25)])          # the tympanum's lintel

# ------------------------------------------------------------------ the stair up the rock's face, its parapet and landing
SX0, RUN, N = -25.0, 0.46, 26
prof = [(SX0, -0.3)]
for k in range(N):
    z = CH * (k + 1) / N + 0.12 * (k + 1) / N
    prof += [(SX0 + RUN * k, z), (SX0 + RUN * (k + 1), z)]
prof += [(GAP1, CH + 0.12), (GAP1, -0.3)]
K.prism_y('trim', CF - 4.4, CF - 1.0, prof)
K.prism_y('stone', CF - 4.8, CF - 4.4, [(SX0 - 0.4, -0.3), (SX0 - 0.4, 1.1), (SX0 + RUN * N, CH + 1.2), (GAP1 + 0.4, CH + 1.2), (GAP1 + 0.4, -0.3)])
K.prism_y('trim', CF - 4.9, CF - 4.3, [(SX0 - 0.5, 1.1), (SX0 + RUN * N, CH + 1.2), (GAP1 + 0.5, CH + 1.2), (GAP1 + 0.5, CH + 1.4), (SX0 + RUN * N, CH + 1.4),
                                       (SX0 - 0.5, 1.3)])
K.box('stone', GAP1, CF - 4.8, GAP1 + 0.4, CF + 1.0, CH + 0.1, CH + 1.2)
for x in (-18.5, -14.0):                                                  # the arches under the stair's upper flight
    K.relief('trim', x, CF - 4.8, 0.0, -1.0, -0.1, 0.3, [(u, v) for u, v in Kit.arch_band(3.4, 5.4, 2.8, 5.0, 'round')])
    K.opening('shade', x, CF - 4.8, 0.0, 2.8, 5.0, 0.0, -1.0, 'round', 0.3)
for x in (19.0, 24.5):                                                    # cellar doors in the rock
    K.relief('trim', x, FACE, 0.0, -1.0, -0.1, 0.3, [(u, v) for u, v in Kit.arch_band(2.8, 3.6, 2.2, 3.2, 'round')])
    K.opening('door', x, FACE, 0.0, 2.2, 3.2, 0.0, -1.0, 'round', 0.3)
railing([(-QH + 0.6, CF - 0.6), (GAP0, CF - 0.6)], CH + 0.3)
railing([(GAP1 + 0.4, CF - 0.6), (QH - 0.6, CF - 0.6)], CH + 0.3)

# ------------------------------------------------------------------ the bell tower
T = [(TX - A, TY - A), (TX + A, TY - A), (TX + A, TY + A), (TX - A, TY + A)]
FACES = []
for k in range(4):
    (ax, ay), (bx, by) = T[k], T[(k + 1) % 4]
    length = math.hypot(bx - ax, by - ay)
    FACES.append(((ax + bx) / 2, (ay + by) / 2, (by - ay) / length, -(bx - ax) / length, (ax, ay), (bx, by)))
TOP = CH + 33.0
K.box('stone', TX - A, TY - A, TX + A, TY + A, CH - 0.3, TOP)
K.band('trim', T, CH - 0.3, CH + 1.0, 0.35)
K.band('trim', T, CH + 0.99, CH + 1.25, 0.18)
for z in (CH + 12.0, CH + 22.0):
    K.string_course('trim', T, z, out=0.3, h=0.45)
for cx, cy, nx, ny, a, b in FACES:
    tx, ty = -ny, nx
    for u in (-2.0, 0.0, 2.0):                                            # the lower stage's blind arcade
        K.opening('aged', cx + tx * u, cy + ty * u, CH + 3.0, 1.5, 7.2, nx, ny, 'round', 0.3)
        K.relief('trim', cx + tx * u, cy + ty * u, nx, ny, -0.1, 0.25, [(p, CH + 3.0 + q) for p, q in Kit.arch_band(1.9, 7.4, 1.5, 7.2, 'round')])
    for u in (-1.0, 1.0):                                                 # the middle stage's twin windows
        K.window(cx + tx * u, cy + ty * u, CH + 15.0, 1.0, 3.4, nx, ny, shape='round', frame='trim', glass='dark', sill=True, bars=False)
    K.relief('trim', cx, cy, nx, ny, -0.1, 0.3, [(-0.15, CH + 15.0), (0.15, CH + 15.0), (0.15, CH + 17.8), (-0.15, CH + 17.8)])
    K.relief('trim', cx, cy, nx, ny, -0.1, 0.32, [(p, CH + 14.8 + q) for p, q in Kit.arch_band(3.6, 4.4, 3.1, 4.1, 'round')])
    for u in (-1.15, 1.15):                                               # the belfry's tall louvred openings
        K.gothic_window(cx + tx * u, cy + ty * u, CH + 23.2, 1.4, 7.2, nx, ny, lights=1, frame='trim', glass='dark')
        for j in range(9):
            K.opening('aged', cx + tx * u, cy + ty * u, CH + 23.6 + j * 0.62, 1.3, 0.14, nx, ny, 'rect', 0.36)
    for s in (-1, 1):                                                     # the corner buttresses
        u = s * (A - 0.7)
        K.buttress(cx + tx * u, cy + ty * u, nx, ny, 1.3, 1.5, TOP - 0.6, steps=3, role='stone', z0=CH - 0.3)
        gx, gy = cx + tx * s * (A + 0.2), cy + ty * s * (A + 0.2)
        K.side_prism('aged', gx, gy, nx, ny, 0.4, [(-0.2, TOP - 1.5), (2.0, TOP - 1.2), (2.0, TOP - 0.85), (-0.2, TOP - 0.7)])   # the gargoyles
K.portal(TX, TY - A, CH, 1.6, 3.0, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='aged', door='door', step=0.3)
K.band('trim', T, TOP - 1.0, TOP - 0.4, 0.4)
K.band('trim', T, TOP - 0.4, TOP, 0.75)
K.parapet(offset_outline(T, 0.45), TOP, closed=True, h=1.2, spacing=0.45, role='trim')
for x, y in T:
    K.pinnacle(x + (0.3 if x > TX else -0.3), y + (0.3 if y > TY else -0.3), TOP, 6.5, 1.2, shaft='stone', top='trim', crockets='trim')

# ------------------------------------------------------------------ the spire: octagonal, crocketed, gabled lucarnes, the iron cross
SR, SH = 3.5, 21.0
turn = Matrix.Rotation(math.pi / 8, 4, 'Z')
lathe('spire', M['seStone'], [(SR / math.cos(math.pi / 8) * S, 0.0), (SR / math.cos(math.pi / 8) * S, 0.6 * S), (0.0, SH * S)], (0, 0, 0), segs=8,
      matrix=Matrix.Translation(PL.p(TX, TY, TOP)) @ turn)
lathe('spireBand', M['seTrim'], [((SR + 0.3) / math.cos(math.pi / 8) * S, 0.0), ((SR + 0.3) / math.cos(math.pi / 8) * S, 0.5 * S), (0.0, 0.5 * S)], (0, 0, 0), segs=8,
      matrix=Matrix.Translation(PL.p(TX, TY, TOP)) @ turn)
for k in range(8):                                                        # crockets up its edges
    a = math.pi / 8 + 2 * math.pi * k / 8
    for t in (0.2, 0.32, 0.44, 0.56, 0.68, 0.8):
        rr = SR / math.cos(math.pi / 8) * (1 - t)
        K.blob('trim', TX + rr * math.cos(a), TY + rr * math.sin(a), TOP + SH * t, 0.28)
for k in range(4):                                                        # the gabled lucarnes on its cardinal faces
    a = math.pi / 2 * k
    nx, ny = math.cos(a), math.sin(a)
    z0 = TOP + 3.0
    d = SR * (1 - 3.0 / SH)
    K.side_prism('stone', TX + nx * d, TY + ny * d, nx, ny, 1.5, [(-1.4, z0), (0.4, z0), (0.4, z0 + 2.2), (-1.4, z0 + 2.2)])
    K.relief('trim', TX + nx * (d + 0.4), TY + ny * (d + 0.4), nx, ny, -1.9, 0.12, [(-0.95, z0 + 2.15), (0.95, z0 + 2.15), (0.0, z0 + 3.4)])
    K.opening('dark', TX + nx * (d + 0.4), TY + ny * (d + 0.4), z0 + 0.3, 0.7, 1.6, nx, ny, 'pointed', 0.2)
lathe('spireBall', M['seIron'], [(0.0, 0.0), (0.4 * S, 0.2 * S), (0.4 * S, 0.6 * S), (0.0, 0.85 * S)], PL.p(TX, TY, TOP + SH - 0.3), segs=12, smooth=True)
cylinder('spireCross', M['seIron'], 0.1 * S, 3.0 * S, PL.p(TX, TY, TOP + SH + 0.4), segs=6)
bar('spireCrossBar', M['seIron'], PL.p(TX - 0.8, TY, TOP + SH + 2.5), PL.p(TX + 0.8, TY, TOP + SH + 2.5), 0.16 * S)

# ------------------------------------------------------------------ the vineyard's rows behind the tower
for k, y in enumerate([16.0 + 2.1 * j for j in range(9)]):
    half = chord(y + 0.35, 1.6)
    if half < 3.0:
        continue
    K.box('vine', -half, y, half, y + 0.7, CH - 0.1, CH + 1.1)
    for x in [-half + 0.2 + 4.0 * j for j in range(int((2 * half - 0.4) / 4.0) + 1)]:
        K.box('aged', x - 0.06, y + 0.29, x + 0.06, y + 0.41, CH, CH + 1.4)
K.band('trim', [(-chord(13.0, 1.6), 13.0), (chord(13.0, 1.6), 13.0), (chord(13.0, 1.6), 13.4), (-chord(13.0, 1.6), 13.4)], CH - 0.1, CH + 0.6, 0.01)

# ------------------------------------------------------------------ the square: café umbrellas, plane trees, people; people on the plateau
for k, (x, y) in enumerate(((-4.0, -16.0), (3.0, -19.0), (10.0, -15.0), (-11.0, -20.0))):
    cylinder(f'umbrellaPole{k}', M['seIron'], 0.06 * S, 2.6 * S, PL.p(x, y, 0.0), segs=6)
    lathe(f'umbrella{k}', M['seCanvas'] if k % 2 else M['seCanvasLight'], [(1.6 * S, 0.0), (0.0, 0.7 * S)], PL.p(x, y, 2.3), segs=8)
    K.box('aged', x - 0.5, y - 0.5, x + 0.5, y + 0.5, 0.7, 0.75)
    K.box('iron', x - 0.05, y - 0.05, x + 0.05, y + 0.05, 0.0, 0.7)
for k, (x, y) in enumerate(((22.0, -14.0), (-17.0, -20.0), (16.0, -23.0), (-24.0, 6.0), (26.0, 4.0))):
    c = PL.p(x, y, CH if y > CF else 0.0)
    tree(f'plane{k}', c.x, c.y, h=8.0 * S, r=3.0 * S, mat='leaf', z=c.z)
spots = [(rng.uniform(-18.0, 18.0), rng.uniform(-28.0, -10.0)) for _ in range(14)]
spots += [(x, y, CH) for x, y in ((-6.0, -3.0), (-2.0, -2.0), (11.0, -3.5), (15.0, 2.0), (-8.0, 6.0))]
K.people(spots, PL.people_scale(), seed=1110)
K.build({'rock': M['seRock'], 'stone': M['seStone'], 'trim': M['seTrim'], 'aged': M['seAged'], 'shade': M['seShade'], 'dark': M['seShade'],
         'glass': M['seGlass'], 'door': M['seDoor'], 'iron': M['seIron'], 'vine': M['seVine']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('saint-emilion')
