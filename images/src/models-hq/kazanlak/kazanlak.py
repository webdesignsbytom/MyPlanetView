# The Thracian Tomb of Kazanlak in the high-quality look (hq.py, parts.py), laid out in metres in Tyulbeto
# Park: the round grassy burial mound, a quarter of it cut away to show the tomb inside, the cut face
# in its layers of earth; the beehive chamber of brick, its corbelled dome rising to a point, its walls
# painted inside as they are, the sanguine dado, the white and black bands, the frieze of the funeral
# feast and the chariot race above it; the vaulted brick corridor and the wider antechamber leading to
# it, their walls painted too, the flagstone floors; the modern passage on to the protective building at
# the mound's foot, white-plastered on a stone plinth under its hipped tile roof, its doorway with its
# stone frame, canopy and steps; the park round it, its gravel paths, beds of Kazanlak roses, pines and
# limes, benches, lamps and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P kazanlak.py -- kazanlak-1024.png 1024 kazanlak.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1944)
PL = Plan(0.1, origin=(0.0, 0.0))
S = PL.S

M['kzLawn'] = material('kzLawn', '#6f9d48', 0.9, vary='#62903f', vary_scale=12, bump=0.3, bump_scale=200)
M['kzMound'] = material('kzMound', '#679842', 0.9, vary='#5a8a39', vary_scale=9, bump=0.35, bump_scale=180)
M['kzGravel'] = material('kzGravel', '#cdc1a6', 0.95, vary='#bfb398', vary_scale=30, bump=0.4, bump_scale=300)
M['kzSoil'] = material('kzSoil', '#7b6247', 0.95, vary='#6c5540', vary_scale=10, bump=0.4, bump_scale=120)
M['kzBed'] = material('kzBed', '#5e4a36', 0.95, vary='#53412f', vary_scale=14, bump=0.4, bump_scale=160)
M['kzEarth'] = layered('kzEarth', ['#8a6d4d', '#7a5f42', '#9b7d58', '#6f563c', '#8f7352'], scale=3.0, distortion=1.5, bump=0.4, bump_scale=80)
M['kzBrick'] = cavity(ashlar('kzBrick', '#b97a52', '#d6c2a4', '#a96c47', 0.38, 0.1, S, rough=0.85), 0.02, 0.5)
M['kzSanguine'] = material('kzSanguine', '#8a4632', 0.8, vary='#7c3d2b', vary_scale=20)
M['kzWhiteBand'] = material('kzWhiteBand', '#ebe3cf', 0.8)
M['kzBlackBand'] = material('kzBlackBand', '#2f2b27', 0.8)
M['kzFrieze'] = material('kzFrieze', '#d9c59c', 0.8, vary='#7a5640', vary_scale=28)
M['kzChariots'] = material('kzChariots', '#e1d1ad', 0.8, vary='#8b6648', vary_scale=40)
M['kzDomeTop'] = material('kzDomeTop', '#cdb58a', 0.8, vary='#bea57a', vary_scale=14)
M['kzFloor'] = cavity(ashlar('kzFloor', '#a39887', '#7f7566', '#988d7c', 0.8, 0.6, S), 0.02, 0.5)
M['kzConcrete'] = cavity(material('kzConcrete', '#b9b4aa', 0.85, vary='#aca79c', vary_scale=14, bump=0.1, bump_scale=200), 0.02, 0.5)
M['kzPlaster'] = cavity(material('kzPlaster', '#efebe2', 0.75, vary='#e5e0d5', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.55)
M['kzStone'] = cavity(ashlar('kzStone', '#b3aa98', '#8b8372', '#a89f8d', 0.9, 0.45, S), 0.02, 0.5)
M['kzRoof'] = cavity(banded(material('kzRoof', '#b8623d', 0.75, vary='#a7552f', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.28 * S), strength=0.35), 0.02, 0.5)
M['kzDoor'] = material('kzDoor', '#5a3b25', 0.7, vary='#4c311f', vary_scale=30)
M['kzGlass'] = material('kzGlass', '#3e4852', 0.3)
M['kzIron'] = material('kzIron', '#2e3134', 0.5, metallic=0.6)
M['kzLampGlass'] = material('kzLampGlass', '#f4e7c4', 0.3)
M['kzWood'] = cavity(material('kzWood', '#6e5137', 0.8, vary='#5f4530', vary_scale=20), 0.02, 0.5)
M['kzRose'] = material('kzRose', '#d8578a', 0.8, vary='#e77aa4', vary_scale=60, bump=0.3, bump_scale=200)
M['kzRoseLeaf'] = material('kzRoseLeaf', '#3f7a36', 0.85, vary='#4b8840', vary_scale=40, bump=0.3, bump_scale=200)

CX, CY = 0.0, 2.0              # the mound's middle and the chamber's
R, H = 9.5, 6.4                # the mound's radius and height
A0, A1 = -90.0, 180.0          # what's left of it: the quarter between is cut away towards the camera
TS = 1.35                      # the tomb drawn this much larger than it is, so it reads inside its mound
YE = CY - 4.6                  # where the passage meets the protective building (in the tomb's own metres)
YA, YD = CY - 4.3, CY - 2.9    # the antechamber's ends
BX, BY1 = 2.7, CY + TS * (YE - CY)
BY0 = BY1 - 6.2
CUT = 0.02                     # the earth's cut faces stand this far into the cut, clear of the tomb's own


def mound_z(r):
    return H * max(0.0, 1.0 - (r / R) ** 2) ** 0.9


def inner_r(z):
    """The chamber's inside: a short round wall, then the corbelled dome closing to a point."""
    return 1.33 if z <= 1.1 else 1.33 * max(0.0, 1.0 - (z - 1.1) / 2.15) ** 0.6


def outer_r(z):
    return 1.9 if z <= 1.4 else 1.9 * max(0.0, 1.0 - (z - 1.4) / 2.55) ** 0.6


TOP_IN, TOP_OUT = 3.25, 3.95


# ------------------------------------------------------------------ the ground: the park's lawn, the paths, the rose beds, the cut's floor
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


BEDS = [(-6.0, -10.0, -3.5, -12.5), (3.5, -10.0, 6.0, -12.5), (-12.0, 0.0, -9.8, 6.0), (10.2, -5.0, 12.0, 3.0)]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    rm = math.hypot(X - CX, Y - CY)
    if X < CX and Y < CY and rm < R:
        return 1
    if any(min(a, c) < X < max(a, c) and min(b, d) < Y < max(b, d) for a, b, c, d in BEDS):
        return 3
    if abs(rm - R - 1.6) < 0.9 or (abs(X) < 1.4 and Y < BY0):
        return 2
    return 0


land = ground_tile(lambda x, y: 0.0, [M['kzLawn'], M['kzSoil'], M['kzGravel'], M['kzBed']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def revolve(name, mat, section, a0, a1, steps=40, closed=True):
    """A section of (r, z) points turned about the mound's middle from a0 to a1 degrees: closed, a solid
    with its two ends capped; open, a surface."""
    bm = bmesh.new()
    rings = []
    for j in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * j / steps)
        rings.append([bm.verts.new(PL.p(CX + r * math.cos(a), CY + r * math.sin(a), z)) for r, z in section])
    n = len(section)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(n if closed else n - 1):
            k1 = (k + 1) % n
            bm.faces.new((ra[k], ra[k1], rb[k1], rb[k]))
    if closed:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    return finish(name, bm, mat, smooth_sides=True)


# ------------------------------------------------------------------ the mound, its grass and its cut faces in their layers of earth
NR = 24
profile = [(R * i / NR, mound_z(R * i / NR)) for i in range(NR + 1)]
revolve('mound', M['kzMound'], [(0.001, H)] + profile[1:], A0, A1, steps=72, closed=False)


def distinct(pts):
    """An outline without its repeated points."""
    out = []
    for p in pts:
        if not out or math.dist(p, out[-1]) > 1e-4:
            out.append(p)
    return out[:-1] if math.dist(out[0], out[-1]) < 1e-4 else out


def dome_points(fn, z0, z1, n=12):
    return [(fn(z0 + (z1 - z0) * k / n), z0 + (z1 - z0) * k / n) for k in range(n + 1)]


def big(y, z):
    """A point of the tomb's section as drawn, TS times larger about the chamber's foot."""
    return CY + TS * (y - CY), TS * z


west = [(CX, H)] + [(CX - r, z) for r, z in profile[1:]] + [(CX - TS * r, TS * z) for r, z in dome_points(outer_r, 0.0, TOP_OUT)]
bm = bmesh.new()
bm.faces.new([bm.verts.new(PL.p(x, CY - CUT, z)) for x, z in distinct(west)])
finish('cutWest', bm, M['kzEarth'], smooth_sides=False)
south = [(CY, H)] + [(CY - r, z) for r, z in profile[1:]] + [big(y, z) for y, z in ((YE, 0.0), (YE, 2.7), (YA, 2.7), (YA, 2.9), (YD, 2.9), (YD, 2.75))] + \
        [big(CY - r, z) for r, z in dome_points(outer_r, 2.75, TOP_OUT, 8)]
bm = bmesh.new()
bm.faces.new([bm.verts.new(PL.p(CX - CUT, y, z)) for y, z in distinct(south)])
finish('cutSouth', bm, M['kzEarth'], smooth_sides=False)

# ------------------------------------------------------------------ the beehive chamber: its brick shell, painted inside, the doorway from the corridor
TOMB = set(bpy.data.objects)
KT = Kit(PL)
lower = [(1.9, 0.0), (1.9, 1.4), (outer_r(2.1), 2.1), (inner_r(2.1), 2.1), (1.33, 1.1), (1.33, 0.0)]
upper = dome_points(outer_r, 2.1, TOP_OUT, 10) + list(reversed(dome_points(inner_r, 2.1, TOP_IN, 10)))
revolve('chamberLower', M['kzBrick'], lower, -64.0, A1, steps=48)
revolve('chamberUpper', M['kzBrick'], [(max(r, 0.001), z) for r, z in upper], A0, A1, steps=54)
for name, mat, z0, z1 in (('Dado', 'kzSanguine', 0.0, 0.9), ('White', 'kzWhiteBand', 0.9, 1.05), ('Feast', 'kzFrieze', 1.05, 1.95), ('Black', 'kzBlackBand', 1.95, 2.1),
                          ('Chariots', 'kzChariots', 2.1, 2.65), ('Crown', 'kzDomeTop', 2.65, TOP_IN - 0.02)):
    pts = [(max(r - 0.012, 0.001), z) for r, z in dome_points(inner_r, z0, z1, 6)]
    revolve(f'paint{name}', M[mat], pts, -64.0 if z1 <= 2.1 else A0, A1, steps=48, closed=False)
cylinder('chamberFloor', M['kzFloor'], 1.34 * S, 0.06 * S, PL.p(CX, CY, -0.03), segs=40)

# ------------------------------------------------------------------ the corridor, the antechamber and the modern passage, their east halves standing in the cut
KT.prism_y('brick', YD, CY - 1.2, [(0.56, -0.3), (1.05, -0.3), (1.05, 2.75), (0.0, 2.75), (0.0, 2.25), (0.22, 2.18), (0.4, 1.95), (0.52, 1.6), (0.56, 1.3)])
KT.prism_y('brick', YA, YD, [(0.95, -0.3), (1.5, -0.3), (1.5, 2.9), (0.0, 2.9), (0.0, 2.45), (0.35, 2.38), (0.7, 2.15), (0.9, 1.8), (0.95, 1.5)])
KT.prism_y('concrete', YE, YA, [(0.6, -0.3), (1.2, -0.3), (1.2, 2.7), (0.0, 2.7), (0.0, 2.3), (0.6, 2.3)])
for y0, y1, x in ((YD, CY - 1.4, 0.545), (YA, YD, 0.935)):                  # the warriors painted along the walls
    KT.box('sanguine', x, y0, x + 0.02, y1, 0.05, 0.75)
    KT.box('frieze', x, y0, x + 0.02, y1, 0.75, 1.35)
KT.box('floor', 0.0, YE, 1.0, CY - 1.3, -0.1, 0.03)
KT.box('floor', 0.0, YA, 0.98, YD, -0.1, 0.04)
KT.build({'brick': M['kzBrick'], 'concrete': M['kzConcrete'], 'sanguine': M['kzSanguine'], 'frieze': M['kzFrieze'], 'floor': M['kzFloor']}, name='tomb')
foot = PL.p(CX, CY, 0.0)
for ob in set(bpy.data.objects) - TOMB:
    ob.matrix_world = Matrix.Translation(foot) @ Matrix.Scale(TS, 4) @ Matrix.Translation(-foot) @ ob.matrix_world

# ------------------------------------------------------------------ the protective building at the mound's foot
OUT = [(-BX, BY0), (BX, BY0), (BX, BY1), (-BX, BY1)]
K.box('plaster', -BX, BY0, BX, BY1, -0.2, 3.2)
K.plinth('stone', OUT, h=0.7, out=0.18)
K.cornice('stone', OUT, 3.35, out=0.3, h=0.4)
K.hip('roof', -BX, BY0, BX, BY1, 3.3, 1.6, over=0.45)
K.portal(0.0, BY0, 0.35, 1.3, 2.2, 0.0, -1.0, orders=1, shape='rect', frame='stone', inner='stone', door='door', step=0.3)
K.side_prism('roof', 0.0, BY0, 0.0, -1.0, 2.3, [(-0.1, 2.85), (1.1, 2.7), (1.1, 2.58), (-0.1, 2.73)])
for k in range(3):                                                                # the steps up to it
    K.box('stone', -1.2 - 0.1 * k, BY0 - 0.4 * (k + 1), 1.2 + 0.1 * k, BY0 - 0.4 * k + 0.02, -0.2, 0.35 - 0.12 * k)
for nx, x in ((-1.0, -BX), (1.0, BX)):
    for y in (BY0 + 2.0, BY0 + 4.4):
        K.window(x, y, 1.7, 0.9, 0.9, nx, 0.0, frame='stone', glass='glass', sill=True, bars=True)
for x in (-1.85, 1.85):
    K.window(x, BY0, 1.7, 0.7, 0.9, 0.0, -1.0, frame='stone', glass='glass', sill=True, bars=True)

# ------------------------------------------------------------------ the park: rose beds, pines and limes, benches, lamps, people
for a, b, c, d in BEDS:
    K.band('stone', [(min(a, c), min(b, d)), (max(a, c), min(b, d)), (max(a, c), max(b, d)), (min(a, c), max(b, d))], -0.1, 0.2, 0.15)
    x = min(a, c) + 0.5
    while x < max(a, c) - 0.3:
        y = min(b, d) + 0.5
        while y < max(b, d) - 0.3:
            K.blob('roseLeaf', x, y, 0.35, 0.42, 0.8)
            K.blob('rose', x + rng.uniform(-0.15, 0.15), y + rng.uniform(-0.15, 0.15), 0.62, 0.24, 0.8)
            y += 0.75
        x += 0.75
for k, (x, y) in enumerate(((7.2, 8.6), (-5.0, 11.8), (11.5, 2.5), (2.0, 12.5), (-10.0, 6.5), (10.0, -7.5))):
    p = PL.p(x, y, 0.0)
    if k % 2:
        fir(f'pine{k}', p.x, p.y, h=rng.uniform(8.0, 9.5) * S, r=1.8 * S, z=p.z)
    else:
        tree(f'lime{k}', p.x, p.y, h=rng.uniform(6.5, 7.5) * S, r=2.4 * S, z=p.z, mat='leaf')
for x, y in ((-2.0, -13.4), (2.0, -13.4), (-9.0, -5.5), (6.5, 10.8)):
    K.lamp(x, y, 3.4, 'iron')
for x, y, a in ((-3.2, -13.0, 0.0), (3.2, -13.0, 0.0), (-10.5, -3.5, math.pi / 2)):
    K.turned_box('wood', x, y, 1.8, 0.45, 0.4, 0.5, a)
    K.turned_box('wood', x - 0.18 * math.sin(a), y + 0.18 * math.cos(a), 1.8, 0.1, 0.5, 0.95, a)
    for u in (-0.7, 0.7):
        K.turned_box('iron', x + u * math.cos(a), y + u * math.sin(a), 0.1, 0.4, 0.0, 0.4, a)
K.people([(0.6, -11.5), (-0.9, -12.8), (-5.0, -8.5), (5.2, -8.8), (-9.5, -7.0), (10.0, -1.0), (-11.0, 1.0), (7.5, 8.5)], PL.people_scale(), seed=1944)
K.build({'plaster': M['kzPlaster'], 'stone': M['kzStone'], 'roof': M['kzRoof'], 'door': M['kzDoor'], 'glass': M['kzGlass'], 'iron': M['kzIron'],
         'lampGlass': M['kzLampGlass'], 'wood': M['kzWood'], 'rose': M['kzRose'], 'roseLeaf': M['kzRoseLeaf']})

R_ = Matrix.Rotation(math.radians(-77.0), 4, 'Z') @ Matrix.Scale(-1.0, 4, Vector((1.0, 0.0, 0.0)))     # mirrored and turned: the cut faces the camera, the building to its left
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_ @ ob.matrix_world
render('kazanlak')
