# Botallack, Cornwall, in the high-quality look (hq.py, parts.py), laid out in metres: the Crowns engine
# houses standing for Cornwall's mining landscape. The two roofless granite engine houses on the rocks at
# the sea's edge, the lower with its tall bob wall and great arched opening, each with its round chimney,
# granite below and brick at the top; the dark rock shelf, the heather and gorse of the slope behind with
# the old path down, the Atlantic breaking white on the rocks, people.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P cornwall-mines.py -- cornwall-mines-1024.png 1024 cornwall-mines.blend [samples]
import os, sys, random
from mathutils import noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5503)
PL = Plan(0.07, origin=(0.0, 0.0))
S = PL.S
M['cmGranite'] = masonry('cmGranite', '#8b8577', '#6c675c', scale=30, rough=0.9, vary='#7e786b')
M['cmBrick'] = masonry('cmBrick', '#8e4a34', '#b8a58a', scale=80, rough=0.85, vary='#7f412e')
M['cmRock'] = layered('cmRock', ['#4c4a47', '#5b5853', '#45423f', '#625e58'], scale=3.0, distortion=3.0, rough=0.9, bump=0.5, bump_scale=60)
M['cmHeath'] = material('cmHeath', '#7d8a4c', 0.92, vary='#8a7656', vary_scale=7, bump=0.45, bump_scale=200)
M['cmPath'] = material('cmPath', '#a38f73', 0.93, vary='#968267', vary_scale=18, bump=0.45, bump_scale=320)
M['cmSea'] = material('cmSea', '#1f6c84', 0.08, vary='#2b7b93', vary_scale=5, bump=0.06, bump_scale=30, coat=0.5)
M['cmFoam'] = material('cmFoam', '#f3f6f6', 0.5)
M['cmGorse'] = material('cmGorse', '#5a7032', 0.85, vary='#d8b72e', vary_scale=40, bump=0.3, bump_scale=90)
SEA = 0.0


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def coast(mx):
    """Where the rocks meet the sea, wandering along the front."""
    return -9.0 + 2.2 * math.sin(mx / 5.5 + 0.8) + 1.0 * math.sin(mx / 2.3)


def gh(mx, my):
    """The ground (m): the sea, the rock shelf the engine houses stand on, the slope rising behind."""
    d = my - coast(mx)
    shelf = 4.0 * smooth(d / 3.5) + 0.8 * noise.noise(Vector((mx * 0.2, my * 0.2, 0.5)))
    slope = 7.0 * smooth((my - 6.0) / 14.0)
    return max(SEA, shelf + slope) if d > -2.0 else SEA


def path_d(mx, my):
    return abs(mx - (-6.0 + 0.35 * (my - 2.0) + 1.5 * math.sin(my / 4.0))) if my > 1.0 else 99.0


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S
    if zm < SEA + 0.05:
        return 3
    if nz < 0.8 or zm < 3.6 or my < 4.0:
        return 0
    if path_d(mx, my) < 0.9:
        return 2
    return 1


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['cmRock'], M['cmHeath'], M['cmPath'], M['cmSea']], pick, rings=340, segs=960,
                   side=lambda z, x, y: 3 if z < (SEA + 0.05) * S else 0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def engine_house(name, cx, cy, w, d, h, a, chimney_at, ch):
    """A roofless engine house: its four walls, the thick bob wall to the sea with a great arched opening,
    the gable ends standing, the windows, and its round chimney at one corner."""
    z = gh(cx, cy)
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v):
        return cx + u * ca - v * sa, cy + u * sa + v * ca
    t = 0.9
    for u0, v0, u1, v1, th in ((-w / 2, -d / 2, w / 2, -d / 2, 1.6), (w / 2, -d / 2, w / 2, d / 2, t), (w / 2, d / 2, -w / 2, d / 2, t), (-w / 2, d / 2, -w / 2, -d / 2, t)):
        (x0, y0), (x1, y1) = at(u0, v0), at(u1, v1)
        L = math.hypot(x1 - x0, y1 - y0)
        K.turned_box('granite', (x0 + x1) / 2, (y0 + y1) / 2, L + th, th, z - 2.0, z + h, math.atan2(y1 - y0, x1 - x0))
    for v in (-d / 2, d / 2):                              # the gable peaks over the side walls
        x, y = at(0.0, v)
        for k in range(6):
            ww = w / 2 * (1 - k / 6)
            K.turned_box('granite', x, y, 2 * ww + t, t, z + h + 0.5 * k, z + h + 0.5 * (k + 1), a)
    nx, ny = -sa, ca
    fx, fy = at(0.0, -d / 2)
    K.opening('shade', fx, fy, z + h * 0.45, 2.2, 3.6, -nx, -ny, 'round', 1.8)
    for u in (-w / 2 + 1.5, w / 2 - 1.5):
        for zz in (z + 2.0, z + h * 0.62):
            x, y = at(u, d / 2)
            K.opening('shade', x, y, zz, 1.0, 1.6, nx, ny, 'round', 1.0)
    for v in (-d / 4, d / 4):
        x, y = at(w / 2, v)
        K.opening('shade', x, y, z + h * 0.55, 1.0, 1.7, ca, sa, 'round', 1.0)
    px, py = at(*chimney_at)
    pz = gh(px, py)
    lathe(f'{name}Chimney', M['cmGranite'], [(1.25 * S, 0.0), (1.05 * S, ch * 0.7 * S), (0.0, ch * 0.7 * S)], PL.p(px, py, pz - 1.0), segs=20)
    lathe(f'{name}ChimneyTop', M['cmBrick'], [(1.0 * S, 0.0), (0.85 * S, ch * 0.3 * S), (0.95 * S, ch * 0.3 * S + 0.3 * S), (0.0, ch * 0.3 * S + 0.3 * S)], PL.p(px, py, pz - 1.0 + ch * 0.7), segs=20)


engine_house('lower', -1.0, -3.0, 6.0, 8.0, 9.5, math.radians(8.0), (3.8, 3.0), 17.0)
engine_house('upper', 9.5, 6.5, 5.4, 7.0, 8.0, math.radians(-6.0), (-3.4, 2.0), 15.0)
# the stone wall round the shelf, gorse and heather clumps, the sea breaking on the rocks
for k in range(14):
    x = -14.0 + k * 1.4
    y = 2.5 + 0.4 * math.sin(k)
    K.turned_box('granite', x, y, 1.45, 0.7, gh(x, y) - 0.3, gh(x, y) + 0.9, 0.1)
for k in range(22):
    x, y = rng.uniform(-18.0, 18.0), rng.uniform(5.0, 19.0)
    if math.hypot(x, y) < 19.0 and path_d(x, y) > 1.5 and math.hypot(x - 9.5, y - 6.5) > 6.0:
        K.blob('gorse', x, y, gh(x, y) + 0.2, rng.uniform(0.6, 1.1), 1.8)
foam = []
for k in range(40):
    x = rng.uniform(-19.0, 19.0)
    y = coast(x) - rng.uniform(0.3, 2.5)
    if math.hypot(x, y) < 19.5:
        foam.append((PL.p(x, y, SEA), rng.uniform(0.4, 0.9) * S, 0.25))
blob_cloud('foam', M['cmFoam'], foam, subdivisions=2)
K.people([(-6.5, 6.0, gh(-6.5, 6.0)), (-4.6, 10.5, gh(-4.6, 10.5)), (3.5, 0.0, gh(3.5, 0.0))], PL.people_scale() * 0.7, seed=5503)
K.build({'granite': M['cmGranite'], 'gorse': M['cmGorse'], 'shade': M['shadow'], 'glass': M['shadow'], 'trim': M['cmGranite']})

# turned so the bob walls and their arches look out over the sea to the camera
R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('cornwall-mines')
