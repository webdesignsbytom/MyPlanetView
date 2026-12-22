# Hagia Sophia in the high-quality look (hq.py, parts.py), laid out in metres: the rose-ochre walls in
# their massing round the great central dome. The dome wide and shallow, lead-grey with its forty ribs,
# on its drum ringed with forty arched windows between little buttresses; the half-domes east and west
# with their own rings of windows, stepping down to the smaller exedrae and the apse; the north and
# south tympanum walls under their great arches, filled with rows of windows; the massive buttress
# towers sloping against the north and south sides; the aisles and galleries with their arched windows
# in two storeys under low lead roofs; the narthex and exonarthex across the west front. The four
# Ottoman minarets, three of white stone and one of red brick, with their corbelled balconies and
# pointed lead caps; the domed mausoleums, the ablution fountain under its wide eaves, the paved court,
# lawns with cypresses and plane trees, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P hagia-sophia.py -- hagia-sophia-1024.png 1024 hagia-sophia.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(537)
PL = Plan(0.0205, origin=(-4.0, -1.0))
S = PL.S

M['hsRose'] = cavity(banded(material('hsRose', '#d9a27c', 0.78, vary='#c99170', vary_scale=16, bump=0.2, bump_scale=200), 'Z', 0.314 / (1.0 * S), strength=0.12), 0.03, 0.45)
M['hsRoseDark'] = cavity(material('hsRoseDark', '#c48a66', 0.8, vary='#b47b58', vary_scale=16, bump=0.2, bump_scale=200), 0.03, 0.45)
M['hsLead'] = cavity(material('hsLead', '#8e979d', 0.45, vary='#81898f', vary_scale=12, bump=0.06, bump_scale=200, metallic=0.4), 0.02, 0.5)
M['hsLeadRib'] = material('hsLeadRib', '#a3abb0', 0.4, metallic=0.45)
M['hsStone'] = cavity(material('hsStone', '#ece2cf', 0.6, vary='#dfd3bd', vary_scale=18, bump=0.1, bump_scale=200), 0.02, 0.5)
M['hsBrick'] = cavity(banded(material('hsBrick', '#b0573c', 0.8, vary='#9f4c34', vary_scale=18, bump=0.15, bump_scale=240), 'Z', 0.314 / (0.5 * S), strength=0.25), 0.02, 0.5)
M['hsDark'] = material('hsDark', '#3b302a', 0.9)
M['hsGlass'] = material('hsGlass', '#3f5260', 0.3, vary='#4b6070', vary_scale=4)
M['hsPave'] = ashlar('hsPave', '#ddd3c1', '#bdb2a0', '#d3c8b5', 1.2, 0.8, S)
M['hsLawn'] = material('hsLawn', '#7ba24f', 0.9, vary='#6d9446', vary_scale=12, bump=0.25, bump_scale=220)
M['hsPath'] = material('hsPath', '#cbbf9f', 0.9, vary='#bdb190', vary_scale=40, bump=0.2, bump_scale=300)
M['hsWater'] = material('hsWater', '#5e8f9c', 0.06, coat=0.7)


# ------------------------------------------------------------------ the ground: the paved court round the church, lawns and paths beyond
def ground_pick(z, nz, x, y):
    X, Y = x / S + PL.ox, y / S + PL.oy
    if -62.0 < X < 54.0 and -50.0 < Y < 50.0:
        return 0
    if abs(Y + 1.0) < 2.5 or abs(X + 4.0) < 2.5:
        return 2
    return 1


land = ground_tile(lambda x, y: 0.0, [M['hsPave'], M['hsLawn'], M['hsPath']], ground_pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def shell(name, cx, cy, r, z0, h, ang, mat, windows=0):
    """A half-dome: a quarter of a sphere's shell opening towards angle `ang`'s far side, facing out along
    ang; a ring of little windows round its foot."""
    bm = bmesh.new()
    rings = []
    for i in range(11):
        el = (math.pi / 2) * i / 10
        ring = []
        for k in range(25):
            az = ang - math.pi / 2 + math.pi * k / 24
            ring.append(bm.verts.new(PL.p(cx + r * math.cos(el) * math.cos(az), cy + r * math.cos(el) * math.sin(az), z0 + h * math.sin(el))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(24):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    ob = finish(name, bm, mat, smooth_all=True)
    ob.modifiers.new('solid', 'SOLIDIFY').thickness = 0.5 * S
    lathe(f'{name}Foot', M['hsRose'], [(r * S, 0.0), (r * S, 1.6 * S), ((r + 0.3) * S, 1.6 * S), ((r + 0.3) * S, 1.9 * S)], PL.p(cx, cy, z0 - 1.9), segs=48)
    for k in range(windows):
        az = ang - math.pi / 2 + math.pi * (k + 0.5) / windows
        K.opening('dark', cx + r * math.cos(az), cy + r * math.sin(az), z0 - 1.6, 1.0, 1.4, math.cos(az), math.sin(az), 'round', 0.8)


def arched_row(x0, y0, x1, y1, n, z, w, h, nx, ny, frame='stone'):
    for k in range(n):
        t = (k + 0.5) / n
        K.window(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, w, h, nx, ny, shape='round', frame=frame, glass='glass', sill=False, bars=False, depth=0.4)


# ------------------------------------------------------------------ the aisles and galleries round the core, under low lead roofs
AX0, AX1, AY = -38.0, 34.0, 36.0
K.box('rose', AX0, -AY, AX1, AY, -0.3, 24.0)
K.band('roseDark', [(AX0, -AY), (AX1, -AY), (AX1, AY), (AX0, AY)], -0.3, 1.2, 0.3)
K.string_course('stone', [(AX0, -AY), (AX1, -AY), (AX1, AY), (AX0, AY)], 11.5, out=0.3, h=0.5)
K.cornice('stone', [(AX0, -AY), (AX1, -AY), (AX1, AY), (AX0, AY)], 24.0, out=0.6, h=0.8)
for xa, xb in ((-30.5, -24.8), (-17.0, 15.0), (22.8, 27.0)):
    n = max(1, round((xb - xa) / 4.2))
    arched_row(xa, -AY, xb, -AY, n, 3.2, 1.8, 5.0, 0.0, -1.0)
    arched_row(xa, -AY, xb, -AY, n, 14.0, 1.8, 5.2, 0.0, -1.0)
K.hip('lead', AX0, -AY, AX1, AY, 24.0, 2.5, over=0.5)

# ------------------------------------------------------------------ the core: the great arches, the tympanum walls, the blocks under the half-domes
C = 15.5
K.box('rose', -C, -C, C, C, 20.0, 41.0)
for sy in (-1.0, 1.0):
    K.relief('stone', 0.0, sy * C, 0.0, sy, -0.2, 0.8, [(u, 24.6 + v) for u, v in K.arch_band(2 * C + 1.6, C + 0.8, 2 * C - 0.4, C - 0.2, 'round')])
    K.relief('roseDark', 0.0, sy * C, 0.0, sy, -0.2, 0.25, [(-C + 0.2, 24.2), (C - 0.2, 24.2), (C - 0.2, 25.0), (-C + 0.2, 25.0)])
    arched_row(-12.6, sy * C, 12.6, sy * C, 7, 27.0, 2.0, 4.8, 0.0, sy)
    arched_row(-8.5, sy * C, 8.5, sy * C, 5, 33.2, 1.7, 4.0, 0.0, sy)
for sx in (-1.0, 1.0):
    K.box('rose', sx * C, -C, sx * 30.0, C, 20.0, 30.0)
    K.box('lead', sx * C, -C - 0.4, sx * 30.4, C + 0.4, 30.0, 30.4)
    shell(f'halfDome{sx:.0f}', sx * C, 0.0, C, 30.0, 12.6, 0.0 if sx > 0 else math.pi, M['hsLead'], windows=5)
    for sy in (-1.0, 1.0):
        a = math.atan2(sy, sx)
        cx, cy = sx * (C + 9.0), sy * 8.5
        K.box('rose', min(cx, cx + sx * 8.0), min(cy, cy + sy * 8.0), max(cx, cx + sx * 8.0), max(cy, cy + sy * 8.0), 20.0, 24.6)
        shell(f'exedra{sx:.0f}{sy:.0f}', cx, cy, 7.5, 24.6, 6.4, a, M['hsLead'], windows=5)
K.box('rose', AX1 - 1.0, -9.0, AX1 + 7.0, 9.0, -0.3, 22.0)                                 # the apse to the east
arched_row(AX1 + 7.0, 8.0, AX1 + 7.0, -8.0, 3, 6.0, 2.0, 6.0, 1.0, 0.0)
shell('apseDome', AX1 + 2.0, 0.0, 8.5, 22.0, 6.4, 0.0, M['hsLead'], windows=3)

# ------------------------------------------------------------------ the buttress towers against the north and south sides
for sy in (-1.0, 1.0):
    for bx in (-21.0, 19.0):
        K.side_prism('roseDark', bx, sy * C, 0.0, sy, 7.0, [(-0.5, -0.3), (AY - C + 4.5, -0.3), (AY - C + 4.5, 26.0), (AY - C - 3.0, 36.0), (-0.5, 38.5)])
        K.side_prism('stone', bx, sy * C, 0.0, sy, 7.4, [(AY - C + 4.4, 26.0), (AY - C + 4.8, 26.0), (AY - C - 2.9, 36.3), (AY - C - 3.2, 36.0)])
        for zz in (6.0, 16.0):
            K.window(bx, sy * (AY + 4.5), zz, 1.2, 3.2, 0.0, sy, shape='round', frame='stone', glass='dark', sill=False, bars=False)
    for bx in (-33.0, 29.0):
        K.side_prism('roseDark', bx, sy * AY, 0.0, sy, 4.0, [(-0.5, -0.3), (5.5, -0.3), (5.5, 9.0), (0.4, 21.0), (-0.5, 21.0)])

# ------------------------------------------------------------------ the great dome on its drum of forty windows
DZ = 41.0
lathe('drum', M['hsRose'], [((C + 0.6) * S, 0.0), ((C + 0.6) * S, 4.4 * S), ((C + 1.1) * S, 4.4 * S), ((C + 1.1) * S, 5.0 * S)], PL.p(0.0, 0.0, DZ), segs=80)
for k in range(40):
    a = 2 * math.pi * k / 40
    c, s_ = math.cos(a), math.sin(a)
    K.opening('dark', (C + 0.6) * c, (C + 0.6) * s_, DZ + 0.6, 1.2, 3.0, c, s_, 'round', 0.6)
    ab = a + math.pi / 40
    K.turned_box('rose', (C + 1.1) * math.cos(ab), (C + 1.1) * math.sin(ab), 1.2, 0.9, DZ - 0.5, DZ + 4.6, ab)
DOME = [(C + 0.9, 0.0), (C + 0.5, 2.4), (C - 1.0, 5.6), (C - 3.8, 8.8), (C - 7.6, 11.4), (C - 11.6, 13.0), (0.6, 13.6), (0.0, 13.65)]
lathe('dome', M['hsLead'], [(r * S, z * S) for r, z in DOME], PL.p(0.0, 0.0, DZ + 5.0), segs=96, smooth=True)
for k in range(40):
    a = 2 * math.pi * k / 40
    tube(f'domeRib{k}', M['hsLeadRib'], [PL.p((r + 0.15) * math.cos(a), (r + 0.15) * math.sin(a), DZ + 5.0 + z) for r, z in DOME[:-2]], 0.22 * S)
lathe('domeFinial', M['gold'], [(0.0, 0.0), (0.5 * S, 0.4 * S), (0.35 * S, 1.2 * S), (0.6 * S, 1.8 * S), (0.0, 3.4 * S)], PL.p(0.0, 0.0, DZ + 18.5), segs=12, smooth=True)

# ------------------------------------------------------------------ the narthex and exonarthex across the west front
K.box('rose', -48.0, -30.0, AX0, 30.0, -0.3, 18.0)
K.cornice('stone', [(-48.0, -30.0), (AX0, -30.0), (AX0, 30.0), (-48.0, 30.0)], 18.0, out=0.5, h=0.7)
K.prism_y('lead', -30.4, 30.4, [(-48.6, 17.9), (AX0 + 0.2, 21.0), (AX0 + 0.2, 21.4), (-48.6, 18.3)])
arched_row(-48.0, 28.0, -48.0, -28.0, 9, 13.0, 1.8, 3.8, -1.0, 0.0)
K.box('rose', -54.0, -30.0, -48.0, 30.0, -0.3, 10.0)
K.prism_y('lead', -30.4, 30.4, [(-54.6, 9.9), (-48.0, 12.4), (-48.0, 12.8), (-54.6, 10.3)])
for k in range(9):
    if k == 4:
        continue                                                     # the portal's bay
    y = -28.0 + 56.0 * (k + 0.5) / 9
    K.relief('stone', -54.0, y, -1.0, 0.0, -0.2, 0.35, K.arch_band(4.6, 7.4, 3.4, 6.6, 'round'))
    K.opening('dark', -54.0, y, 0.0, 3.4, 6.6, -1.0, 0.0, 'round', 0.6)
K.portal(-54.0, 0.0, 0.0, 3.6, 7.0, -1.0, 0.0, orders=2, shape='round', frame='stone', inner='roseDark', door='door', step=0.45)


# ------------------------------------------------------------------ the four minarets
def minaret(name, x, y, h, r, mat, balconies):
    K.box('stone', x - r * 1.9, y - r * 1.9, x + r * 1.9, y + r * 1.9, -0.3, 6.0)
    K.box('stone', x - r * 2.05, y - r * 2.05, x + r * 2.05, y + r * 2.05, 5.6, 6.2)
    lathe(f'{name}Foot', mat, [(r * 1.85 * S, 0.0), (r * 1.85 * S, 3.0 * S), (r * 1.2 * S, 7.0 * S)], PL.p(x, y, 6.2), segs=12)
    lathe(name, mat, [(r * 1.2 * S, 0.0), (r * S, h * S)], PL.p(x, y, 13.2), segs=16)
    for f in balconies:
        z = 13.2 + h * f
        lathe(f'{name}Corbel{f}', M['hsStone'], [(r * S, -2.2 * S), (r * 1.35 * S, -1.4 * S), (r * 1.7 * S, -0.7 * S), (r * 2.0 * S, -0.2 * S), (r * 2.0 * S, 0.2 * S), (0.0, 0.2 * S)],
              PL.p(x, y, z), segs=24)
        lathe(f'{name}Rail{f}', M['hsStone'], [(r * 2.0 * S, 0.0), (r * 2.0 * S, 1.1 * S), (r * 1.88 * S, 1.1 * S), (r * 1.88 * S, 0.0)], PL.p(x, y, z + 0.2), segs=24)
        for k in range(12):
            a = 2 * math.pi * (k + 0.5) / 12
            K.opening('dark', x + r * 2.0 * math.cos(a), y + r * 2.0 * math.sin(a), z + 0.45, 0.5, 0.6, math.cos(a), math.sin(a), 'rect', 0.3)
    top = 13.2 + h
    lathe(f'{name}Cap', M['hsLead'], [(r * 1.25 * S, 0.0), (r * 1.1 * S, 0.8 * S), (r * 0.45 * S, h * 0.14 * S), (0.0, h * 0.2 * S)], PL.p(x, y, top), segs=16, smooth=True)
    lathe(f'{name}Alem', M['gold'], [(0.0, 0.0), (0.3 * S, 0.5 * S), (0.18 * S, 1.2 * S), (0.35 * S, 1.6 * S), (0.0, 2.8 * S)], PL.p(x, y, top + h * 0.2 - 0.2), segs=10, smooth=True)


minaret('minaretSW', -57.0, -37.0, 44.0, 1.6, M['hsStone'], (0.6, 0.85))
minaret('minaretNW', -57.0, 37.0, 44.0, 1.6, M['hsStone'], (0.6, 0.85))
minaret('minaretSE', 44.0, -42.0, 38.0, 1.7, M['hsBrick'], (0.78,))
minaret('minaretNE', 44.0, 42.0, 40.0, 1.5, M['hsStone'], (0.82,))

# ------------------------------------------------------------------ the mausoleums, the ablution fountain, trees, people
for k, (x, y, r) in enumerate(((18.0, -50.0, 5.0), (31.0, -50.0, 4.2), (6.0, -51.0, 3.8))):
    lathe(f'tomb{k}', M['hsStone'], [(r * S, 0.0), (r * S, 7.0 * S)], (0, 0, 0), segs=8,
          matrix=Matrix.Translation(PL.p(x, y, -0.3)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
    lathe(f'tombCornice{k}', M['hsStone'], [((r + 0.4) * S, 0.0), ((r + 0.4) * S, 0.5 * S), (0.0, 0.5 * S)], (0, 0, 0), segs=8,
          matrix=Matrix.Translation(PL.p(x, y, 6.7)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
    lathe(f'tombDome{k}', M['hsLead'], [(r * 0.95 * S, 0.0), (r * 0.85 * S, r * 0.4 * S), (r * 0.5 * S, r * 0.8 * S), (0.0, r * 0.92 * S)], PL.p(x, y, 7.2), segs=32, smooth=True)
    lathe(f'tombAlem{k}', M['gold'], [(0.0, 0.0), (0.2 * S, 0.4 * S), (0.0, 1.4 * S)], PL.p(x, y, 7.1 + r * 0.92), segs=8, smooth=True)
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8 + math.pi / 8
        fa = r * math.cos(math.pi / 8)
        K.window(x + fa * math.cos(a), y + fa * math.sin(a), 1.4, 0.9, 1.8, math.cos(a), math.sin(a), frame='stone', glass='glass', sill=False, bars=True, depth=0.25)
        K.window(x + fa * math.cos(a), y + fa * math.sin(a), 4.4, 0.7, 1.3, math.cos(a), math.sin(a), shape='round', frame='stone', glass='glass', sill=False, bars=False, depth=0.25)
FX, FY = -24.0, -46.0                                                    # the ablution fountain under its wide eaves
lathe('fountainBasin', M['hsStone'], [(3.2 * S, 0.0), (3.2 * S, 1.1 * S), (0.0, 1.1 * S)], PL.p(FX, FY, -0.2), segs=8)
lathe('fountainWater', M['hsWater'], [(2.8 * S, 0.0), (0.0, 0.0)], PL.p(FX, FY, 1.0), segs=8)
for j in range(8):
    a = 2 * math.pi * j / 8
    cylinder(f'fountainCol{j}', M['hsStone'], 0.22 * S, 4.2 * S, PL.p(FX + 3.9 * math.cos(a), FY + 3.9 * math.sin(a), -0.2), segs=8)
lathe('fountainEaves', M['hsLead'], [(6.4 * S, 0.0), (6.4 * S, 0.3 * S), (2.4 * S, 2.0 * S), (2.4 * S, 2.5 * S)], PL.p(FX, FY, 4.0), segs=8)
lathe('fountainDome', M['hsLead'], [(2.4 * S, 0.0), (2.0 * S, 1.2 * S), (0.0, 2.2 * S)], PL.p(FX, FY, 6.5), segs=24, smooth=True)
for k, (x, y) in enumerate(((-66.0, -12.0), (-66.0, 12.0), (-40.0, -56.0), (-10.0, -60.0), (40.0, -58.0), (56.0, -20.0), (56.0, 18.0), (-30.0, 56.0), (10.0, 58.0),
                            (-52.0, -55.0), (50.0, -50.0), (-66.0, 30.0))):
    if PL.r(x, y) < PL.reach - 6.0:
        c = PL.p(x, y, 0.0)
        if k % 3 == 2:
            tree(f'plane{k}', c.x, c.y, h=12.0 * S, r=4.5 * S, mat='leaf', z=c.z)
        else:
            cypress(f'cypress{k}', c.x, c.y, h=13.0 * S, r=1.6 * S)
K.people([(rng.uniform(-60.0, 50.0), rng.uniform(-48.0, -40.0)) for _ in range(14)] + [(rng.uniform(-62.0, -56.0), rng.uniform(-24.0, 24.0)) for _ in range(6)],
         PL.people_scale(), seed=537)
K.build({'rose': M['hsRose'], 'roseDark': M['hsRoseDark'], 'stone': M['hsStone'], 'lead': M['hsLead'], 'glass': M['hsGlass'], 'dark': M['hsDark'],
         'door': M['door']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hagia-sophia')
