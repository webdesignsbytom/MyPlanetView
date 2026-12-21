# The Castillo de San Pedro de la Roca (El Morro), Santiago de Cuba, in the high-quality look (hq.py,
# parts.py), laid out in metres: Juan Bautista Antonelli's fortress of 1638, finished about 1700, its
# terraces, platforms and bastions stepping down the rocky headland at the mouth of the bay to the sea.
# The headland's grey rock in its layers; the fortress's battered walls of yellow-grey stone, each terrace
# a battery behind its parapet and embrasures, its guns; the round sentry boxes (garitas) on their corbels
# at the corners under little domes; the citadel at the top with its barracks and the chapel's belfry; the
# ramp and stairs between the terraces; the water battery at the sea; the dry moat at the back and its
# bridge; the scrub, palms and people. Its terraces are drawn fewer and the headland lower than they are.
# Run: blender -b --factory-startup -P san-pedro-de-la-roca.py -- san-pedro-de-la-roca-1024.png 1024 san-pedro-de-la-roca.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1638)
PL = Plan(0.058, origin=(1.0, 0.5))
S = PL.S
M['spScrub'] = material('spScrub', '#8b9a52', 0.92, vary='#768a46', vary_scale=6, bump=0.3, bump_scale=380)
bpy.data.objects['turf'].data.materials[0] = M['spScrub']   # hq.py paints the rim as the ground meeting it
M['spSea'] = material('spSea', '#1e78a6', 0.15, vary='#2a8fbe', vary_scale=3, bump=0.05, bump_scale=40, coat=0.7)
M['spRock'] = cavity(layered('spRock', ['#7d7468', '#958b7c', '#6d655a', '#a09481'], scale=7.0, distortion=2.5, rough=0.92, bump=0.8, bump_scale=70), 0.04, 0.4)
M['spWall'] = cavity(ashlar('spWall', '#bcae90', '#aa9c7e', '#b3a486', 0.9, 0.45, S, rough=0.88), 0.025, 0.45)
M['spTrim'] = cavity(material('spTrim', '#ddcca4', 0.8, vary='#d0bd93', vary_scale=12, bump=0.2, bump_scale=200), 0.02, 0.45)
M['spFloor'] = material('spFloor', '#b5a585', 0.9, vary='#a8977a', vary_scale=10, bump=0.3, bump_scale=200)
M['spPlaster'] = cavity(material('spPlaster', '#e9dcc0', 0.85, vary='#ddd0b2', vary_scale=10, bump=0.2, bump_scale=200), 0.02, 0.5)
M['spRoof'] = cavity(banded(material('spRoof', '#a8553a', 0.75, vary='#94492f', vary_scale=8), 'X', 4.0, 0.4), 0.02, 0.5)
M['spIron'] = material('spIron', '#26231f', 0.45, metallic=0.6)
M['spWood'] = material('spWood', '#6b4a30', 0.8)
M['spDark'] = material('spDark', '#231d17', 0.95)
M['spGreen'] = material('spGreen', '#5c7f36', 0.85, vary='#4c6e2c', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
G = 0.018

# ------------------------------------------------------------------ the sea along the front and round the point
SHORE = [(-40.0, -11.0)] + [(-20.0 + 4.0 * k, -11.0 - 1.2 * math.sin(k * 1.3) + (2.0 if k > 7 else 0.0)) for k in range(11)] + [(40.0, -4.0)]
slab('sea', M['spSea'], [PL.xy(x, y) for x, y in SHORE + [(40.0, -40.0), (-40.0, -40.0)]], G - 0.002, G + 0.001, margin=0.006)


def battered(role, outline, z0, z1, batter):
    """A battered wall's mass: the outline at the top, `batter` metres further out at the foot."""
    bm = K.bm(role)
    low = offset_outline(outline, batter)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in low], [bm.verts.new(PL.p(x, y, z1)) for x, y in outline])


def rock(outline, z0, z1, flare=2.2, steps=7):
    """A crag of the headland under a terrace: its outline (cut into short stretches) pushed out from its
    middle as it goes down, every point jittered, so its faces break into rough facets."""
    pts = []
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 2.2))
        pts += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
    mx, my = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    rings = []
    for j in range(steps + 1):
        t = j / steps
        out = flare * (1.0 - t) ** 1.4
        ring = []
        for x, y in pts:
            d = math.hypot(x - mx, y - my) or 1.0
            o = out + (rng.uniform(-0.45, 0.45) if 0 < j < steps else 0.0)
            ring.append(PL.p(x + (x - mx) / d * o, y + (y - my) / d * o, z0 + (z1 - z0) * t + (rng.uniform(-0.35, 0.35) if 0 < j < steps else 0.0)).to_tuple())
        rings.append(ring)
    loft(f'rock{len(bpy.data.objects)}', M['spRock'], rings, cap=True, smooth=False)


def garita(x, y, z, a):
    """A round sentry box on its corbel, its slit windows, its little dome and finial."""
    lathe(f'garCorbel{x:.1f}{y:.1f}', M['spTrim'], [(0.05 * S, 0.0), (0.55 * S, 0.5 * S), (0.85 * S, 1.0 * S), (0.85 * S, 1.15 * S), (0.0, 1.15 * S)],
          PL.p(x, y, z - 1.15), segs=16, smooth=True)
    lathe(f'garita{x:.1f}{y:.1f}', M['spWall'], [(0.75 * S, 0.0), (0.75 * S, 2.0 * S), (0.85 * S, 2.05 * S), (0.85 * S, 2.25 * S), (0.0, 2.25 * S)],
          PL.p(x, y, z), segs=16, smooth=True)
    lathe(f'garDome{x:.1f}{y:.1f}', M['spTrim'], [(0.8 * S, 0.0), (0.7 * S, 0.35 * S), (0.45 * S, 0.65 * S), (0.12 * S, 0.8 * S), (0.1 * S, 1.05 * S),
                                                   (0.0, 1.15 * S)], PL.p(x, y, z + 2.25), segs=16, smooth=True)
    for da in (-0.6, 0.6):
        K.opening('dark', x + 0.75 * math.cos(a + da), y + 0.75 * math.sin(a + da), z + 0.8, 0.14, 0.7, math.cos(a + da), math.sin(a + da), 'rect', 0.2)


def parapet(outline, z, closed=True, gaps=0.0):
    """A parapet along the terrace's edge, its embrasures cut, its coping."""
    K.merlons(outline, z, closed=closed, w=2.1, h=1.1, step=3.0, depth=1.1, role='wall', caps=None)


def gun(x, y, z, a):
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('wood', x, y, 1.4, 1.0, z, z + 0.45, a)
    tube(f'gun{x:.1f}{y:.1f}', M['spIron'], [PL.p(x - c * 0.6, y - s_ * 0.6, z + 0.65), PL.p(x + c * 1.8, y + s_ * 1.8, z + 0.7)], 0.22 * S)


# ------------------------------------------------------------------ the terraces, high at the back left, stepping down to the sea at the front right
TERR = [
    # outline (counter-clockwise), the rock's top, the terrace's floor
    ([(-16.0, 0.0), (-2.0, 0.0), (-2.0, 13.0), (-16.0, 13.0)], 15.0, 19.0),                                   # the citadel
    ([(-12.0, -8.0), (6.0, -8.0), (8.0, -4.0), (6.0, 2.0), (-12.0, 2.0)], 9.0, 13.0),                       # the upper battery
    ([(-2.0, -14.0), (12.5, -14.0), (16.0, -10.0), (14.0, -4.5), (-2.0, -4.5)], 3.5, 7.0),                  # the lower battery
    ([(10.0, -18.0), (16.0, -16.5), (17.5, -12.5), (13.5, -10.5), (9.5, -13.5)], 0.0, 2.6),                # the water battery
]
for k, (out, zr, zf) in enumerate(TERR):
    rock(out, -0.2, zr, flare=0.8 if k == 3 else 2.2)
    battered('wall', out, zr - 0.3, zf - 0.02, 0.9)
    K.solid('floor', offset_outline(out, -0.9), zf - 0.6, zf)
    K.band('trim', out, zf - 0.35, zf - 0.05, 0.12)                                       # the cordon
    parapet(out, zf)
    for j, (x, y) in enumerate(out):                                                       # garitas at the corners turned to the sea
        if y < 1.0 and (j % 2 == 0 or k > 1):
            px, py = out[j - 1]
            nx_, ny_ = out[(j + 1) % len(out)]
            a = math.atan2((y - py) + (y - ny_), (x - px) + (x - nx_))
            garita(x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), zf + 0.1, a)
# the rock rising behind and between the terraces, the dry moat cut across the back
rock([(-16.0, 4.0), (0.0, 4.0), (3.0, 10.0), (1.0, 14.5), (-15.0, 14.5)], -0.2, 12.0)
rock([(4.0, -2.0), (16.0, -2.0), (18.0, 6.0), (6.0, 8.0)], -0.2, 6.5)

# the citadel's barracks and the chapel's belfry
K.box('plaster', -14.5, 6.5, -5.0, 11.5, 18.9, 23.2)
K.prism_x('roof', -14.7, -4.8, [(6.2, 23.1), (11.8, 23.1), (9.0, 25.0)])
K.row('dark', -14.0, 6.48, -5.5, 6.48, 5, 19.0, 0.9, 1.9, 'round', 0.3)
K.box('plaster', -4.6, 8.5, -2.4, 10.7, 18.9, 26.0)
K.box('trim', -4.8, 8.3, -2.2, 10.9, 25.9, 26.3)
K.opening('dark', -3.5, 8.48, 23.8, 0.9, 1.5, 0.0, -1.0, 'arched', 0.3)
lathe('belfryCap', M['spTrim'], [(1.2 * S, 0.0), (0.6 * S, 0.9 * S), (0.1 * S, 1.3 * S), (0.0, 1.5 * S)], PL.p(-3.5, 9.6, 26.3), segs=12, smooth=True)
# the stair down the upper battery's wall, the ramp to the lower battery
for k in range(11):
    x = 7.5 + 0.55 * k
    K.box('trim', x, -4.4, x + 0.6, -2.6, 7.0 + (13.0 - 7.0) * (10 - k) / 11 - 0.25, 7.0 + (13.0 - 7.0) * (11 - k) / 11)
# the dry moat's bridge at the back
K.box('wall', -10.5, 13.0, -7.5, 16.5, 14.0, 18.9)
K.box('trim', -10.7, 13.0, -10.3, 16.5, 18.9, 19.9)
K.box('trim', -7.7, 13.0, -7.3, 16.5, 18.9, 19.9)
K.opening('dark', -9.0, 12.98, 15.0, 2.4, 3.0, 0.0, -1.0, 'arched', 0.3)

# guns on the batteries, pointing out to sea
for k, (x, y, z, a) in enumerate(((-12.0, 1.0, 19.0, -1.7), (-6.5, 1.0, 19.0, -1.6), (-8.0, -6.5, 13.0, -1.7), (-2.0, -6.5, 13.0, -1.55), (4.0, -6.0, 13.0, -1.4),
                                  (2.0, -12.5, 7.0, -1.6), (8.0, -12.5, 7.0, -1.45), (12.5, -15.5, 2.6, -1.3), (15.0, -14.5, 2.6, -1.0))):
    gun(x, y, z, a)

# ------------------------------------------------------------------ scrub, palms and people
SCRUB = []
for _ in range(60):
    x, y = rng.uniform(-24.0, 24.0), rng.uniform(-6.0, 24.0)
    if PL.r(x, y) < PL.reach - 1.4 and not any(min(px for px, _ in o) - 1.5 < x < max(px for px, _ in o) + 1.5 and min(py for _, py in o) - 1.5 < y < max(py for _, py in o) + 1.5
                                               for o, _, _ in TERR) and not (-12.0 < x < -5.0 and 12.0 < y < 20.0):
        SCRUB.append((PL.p(x, y, 0.4).to_tuple(), rng.uniform(0.6, 1.1) * S, 0.65))
blob_cloud('scrub', M['spGreen'], SCRUB, subdivisions=2)
for k, (x, y, h) in enumerate(((20.0, 8.0, 9.0), (18.0, 13.5, 8.0), (-20.0, -4.0, 8.5))):
    if PL.r(x, y) < PL.reach - 2.5:
        K.palm(x, y, h, name=f'palm{k}')
K.people([(rng.uniform(-14.0, -6.0), rng.uniform(1.0, 4.5), 19.0) for _ in range(3)] + [(rng.uniform(-8.0, 3.0), rng.uniform(-6.0, -1.0), 13.0) for _ in range(4)]
         + [(rng.uniform(1.0, 10.0), rng.uniform(-12.0, -7.0), 7.0) for _ in range(3)], PL.people_scale(), seed=1638)

K.build({'wall': M['spWall'], 'trim': M['spTrim'], 'floor': M['spFloor'], 'plaster': M['spPlaster'], 'roof': M['spRoof'], 'wood': M['spWood'], 'dark': M['spDark'],
         'palm': M['spGreen']})

R = Matrix.Rotation(math.radians(-4.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('san-pedro-de-la-roca')
