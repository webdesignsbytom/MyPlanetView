# Plečnik's Ljubljana in the high-quality look (hq.py, parts.py), laid out in metres: the Triple Bridge over
# the green Ljubljanica, the old stone bridge of 1842 in the middle and the two footbridges Jože Plečnik
# added beside it in 1932, fanning out from Prešeren Square; their white balustrades of fat balusters, the
# piers and globe lamps, the stairs down to the riverside terraces with their poplars; behind them the
# square, the Franciscan Church of the Annunciation's red front and the Prešeren monument; quays, lamps
# and people.
# Run: blender -b --factory-startup -P triple-bridge.py -- triple-bridge-1024.png 1024 triple-bridge.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(443)
PL = Plan(0.05, origin=(0.0, 4.0))
S = PL.S
M['tbStone'] = cavity(ashlar('tbStone', '#e4ddcf', '#cbc2b1', '#dad3c4', 0.9, 0.45, S), 0.02, 0.45)
M['tbWhite'] = cavity(material('tbWhite', '#efebe2', 0.75, vary='#e6e1d6', vary_scale=12, bump=0.05, bump_scale=220), 0.02, 0.45)
M['tbQuay'] = masonry('tbQuay', '#a1998c', '#7d756a', scale=90.0, vary='#968e81')
M['tbPave'] = material('tbPave', '#bfb8ac', 0.9, vary='#b3ac9f', vary_scale=40, bump=0.1, bump_scale=300)
M['tbWater'] = material('tbWater', '#4c7262', 0.12, vary='#58806e', vary_scale=8, bump=0.05, bump_scale=30)
M['tbRender'] = cavity(material('tbRender', '#c96f5c', 0.8, vary='#bf6655', vary_scale=12, bump=0.04, bump_scale=200), 0.02, 0.45)
M['tbTrim'] = cavity(material('tbTrim', '#f0eadd', 0.8, vary='#e7e0d1', vary_scale=12, bump=0.04, bump_scale=220), 0.02, 0.45)
M['tbRoof'] = banded(material('tbRoof', '#6d544a', 0.65, vary='#604940', vary_scale=14), 'Z', 57.0, strength=0.2)
M['tbPoplar'] = material('tbPoplar', '#4f7c3b', 0.85, vary='#5c8b44', vary_scale=14, bump=0.3, bump_scale=90)
M['tbGlobe'] = material('tbGlobe', '#f6f1e2', 0.3)
bpy.data.objects['turf'].data.materials[0] = M['tbQuay']
BEFORE = set(bpy.data.objects)
K = Kit(PL)

WZ, TZ, QZ = 0.3, 1.1, 2.8     # the water, the riverside terraces and the streets (metres)
DZ = QZ + 0.1                  # the bridges' decks
END = 14.6                     # the bridges' ends, a little into the quays


def zs(z):
    return PL.p(0.0, 0.0, z).z


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the river, the terraces and the quays
FAR = 70.0
slab('river', M['tbWater'], [PL.xy(x, y) for x, y in ((-FAR, -10.0), (FAR, -10.0), (FAR, 10.0), (-FAR, 10.0))], G - 0.003, zs(WZ), margin=0.02)
for j, (y0, y1) in enumerate(((10.0, 14.0), (-14.0, -10.0))):
    poly = [PL.xy(x, y) for x, y in ((-FAR, y0), (FAR, y0), (FAR, y1), (-FAR, y1))]
    slab(f'terraceWall{j}', M['tbQuay'], poly, G - 0.004, zs(TZ - 0.25), margin=0.02)
    slab(f'terrace{j}', M['tbPave'], poly, zs(TZ - 0.25), zs(TZ), margin=0.02)
for j, (y0, y1) in enumerate(((14.0, FAR), (-FAR, -14.0))):
    poly = [PL.xy(x, y) for x, y in ((-FAR, y0), (FAR, y0), (FAR, y1), (-FAR, y1))]
    slab(f'quayWall{j}', M['tbQuay'], poly, G - 0.004, zs(QZ - 0.25), margin=0.02)
    slab(f'quay{j}', M['tbPave'], poly, zs(QZ - 0.25), zs(QZ), margin=0.02)


# ------------------------------------------------------------------ the three bridges
def centre(xs, xn, y):
    return xs + (xn - xs) * (y + END) / (2 * END)


def bridge(name, xs, xn, hw, crown):
    """A bridge from the south quay to the north, its middle at x = xs at the south end and xn at the
    north: its body with one segmental arch over the water (its crown's underside at `crown`), the arch
    ring and cornice on both faces, and its paving."""
    rise = crown - WZ
    radius = (100.0 + rise * rise) / (2.0 * rise)
    arch = [(y, WZ + math.sqrt(radius * radius - y * y) - (radius - rise)) for y in [-10.0 + 20.0 * k / 24 for k in range(25)]]
    outline = [(-END, 0.0), (-10.0, 0.0)] + arch + [(10.0, 0.0), (END, 0.0), (END, DZ), (-END, DZ)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(PL.p(centre(xs, xn, y) - hw, y, z)) for y, z in outline], [bm.verts.new(PL.p(centre(xs, xn, y) + hw, y, z)) for y, z in outline])
    finish(name, bm, M['tbStone'], smooth_sides=False)
    walk = [(-END, DZ - 0.02), (END, DZ - 0.02), (END, DZ + 0.04), (-END, DZ + 0.04)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(PL.p(centre(xs, xn, y) - hw + 0.6, y, z)) for y, z in walk], [bm.verts.new(PL.p(centre(xs, xn, y) + hw - 0.6, y, z)) for y, z in walk])
    finish(name + 'Walk', bm, M['tbPave'], smooth_sides=False)
    for sx in (-1, 1):
        tube(f'{name}Ring{sx}', M['tbWhite'], [PL.p(centre(xs, xn, y) + sx * (hw + 0.08), y, z + 0.35) for y, z in arch], 0.3 * S)
        tube(f'{name}Cornice{sx}', M['tbWhite'], [PL.p(centre(xs, xn, y) + sx * (hw + 0.12), y, DZ - 0.35) for y in (-END, -10.0, 0.0, 10.0, END)], 0.22 * S)


BALUSTERS = []
VASE = [(0.1, 0.25), (0.13, 0.36), (0.19, 0.62), (0.16, 0.8), (0.09, 0.95), (0.12, 1.12)]     # a baluster's profile: (radius, height over the deck)


def baluster_mesh(name, mat, spots, segs=8):
    """Every baluster as one mesh, built in a single pass (adding them one by one to a bmesh slows with
    every one): a ring of `segs` points at each step of VASE, capped top and bottom."""
    verts, faces = [], []
    for x, y in spots:
        base = len(verts)
        for r, z in VASE:
            q = PL.p(x, y, DZ + z)
            verts += [(q.x + r * S * math.cos(2 * math.pi * k / segs), q.y + r * S * math.sin(2 * math.pi * k / segs), q.z) for k in range(segs)]
        for j in range(len(VASE) - 1):
            a, b = base + j * segs, base + (j + 1) * segs
            faces += [[a + k, a + (k + 1) % segs, b + (k + 1) % segs, b + k] for k in range(segs)]
        faces.append([base + k for k in reversed(range(segs))])
        faces.append([base + (len(VASE) - 1) * segs + k for k in range(segs)])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(mat)
    sys.modules['hq'].COL.objects.link(bpy.data.objects.new(name, me))


def balustrade(xs, xn, hw, side, y0, y1, lamps):
    """The balustrade along one edge of a bridge (side -1 west, 1 east) from y0 to y1: its plinth, fat
    balusters and handrail, a pier at each end and in the middle, a globe lamp on the end piers."""
    xa, xb = centre(xs, xn, y0) + side * (hw - 0.3), centre(xs, xn, y1) + side * (hw - 0.3)
    length = math.hypot(xb - xa, y1 - y0)
    a = math.atan2(y1 - y0, xb - xa)
    mx, my = (xa + xb) / 2, (y0 + y1) / 2
    K.turned_box('white', mx, my, length, 0.5, DZ - 0.05, DZ + 0.25, a)
    K.turned_box('white', mx, my, length, 0.6, DZ + 1.12, DZ + 1.35, a)
    n = int(length / 0.55)
    for k in range(1, n):
        t = k / n
        x, y = xa + (xb - xa) * t, y0 + (y1 - y0) * t
        BALUSTERS.append((x, y))
    for t, lamp in ((0.0, lamps), (0.5, False), (1.0, lamps)):
        x, y = xa + (xb - xa) * t, y0 + (y1 - y0) * t
        K.turned_box('white', x, y, 0.9, 0.9, DZ - 0.05, DZ + 1.6, a)
        K.turned_box('white', x, y, 1.1, 1.1, DZ + 1.6, DZ + 1.8, a)
        if lamp:
            K.box('iron', x - 0.09, y - 0.09, x + 0.09, y + 0.09, DZ + 1.8, DZ + 5.2)
            K.blob('lampGlass', x, y, DZ + 5.5, 0.38, 1.0)


MID = (0.0, 0.0, 5.0, 1.6)
EAST = (13.5, 8.5, 2.6, 1.9)
WEST = (-13.5, -8.5, 2.6, 1.9)
bridge('oldBridge', *MID)
bridge('eastBridge', *EAST)
bridge('westBridge', *WEST)
for side in (-1, 1):
    balustrade(MID[0], MID[1], MID[2], side, -13.6, 13.6, True)
balustrade(EAST[0], EAST[1], EAST[2], -1, -13.6, 13.6, True)
balustrade(EAST[0], EAST[1], EAST[2], 1, -13.6, 9.6, True)
balustrade(WEST[0], WEST[1], WEST[2], 1, -13.6, 13.6, True)
balustrade(WEST[0], WEST[1], WEST[2], -1, -13.6, 9.6, True)
baluster_mesh('balusters', M['tbWhite'], BALUSTERS)

# ------------------------------------------------------------------ the stairs down from the footbridges to the terrace
STEPS, TREAD = 9, 0.38
RISE = (DZ - TZ) / (STEPS + 1)
for sx, (xs, xn, hw, crown) in ((1, EAST), (-1, WEST)):
    xe = centre(xs, xn, 12.0) + sx * hw
    for k in range(STEPS):
        xa, xb = xe + sx * k * TREAD, xe + sx * (k + 1) * TREAD
        K.box('white', min(xa, xb), 10.9, max(xa, xb), 13.98, TZ - 0.1, DZ - (k + 1) * RISE)
    xl = xe + sx * (STEPS + 0.6) * TREAD
    wall = [(xe, TZ - 0.1), (xl, TZ - 0.1), (xl, TZ + 1.1), (xe, DZ + 1.1)]
    K.prism_y('white', 10.5, 10.9, wall if sx > 0 else list(reversed(wall)))

# ------------------------------------------------------------------ the poplars on the terraces, lamps and trees on the quays
for x in (19.5, 23.5, -19.5, -23.5):
    for y in (12.0,):
        if PL.r(x, y) + 1.5 < PL.reach - 0.3:
            lathe(f'poplar{x:.0f}{y:.0f}', M['tbPoplar'], [(0.0, 0.0), (0.15 * S, 0.0), (0.15 * S, 1.6 * S), (1.2 * S, 2.6 * S), (1.4 * S, 5.5 * S), (1.0 * S, 9.0 * S), (0.4 * S, 11.0 * S), (0.0, 11.8 * S)],
                  PL.p(x, y, TZ), segs=16, smooth=True)
for x, y in ((-18.0, -16.0), (-8.0, -16.0), (18.0, -16.0), (8.0, -16.0), (16.0, 16.0)):
    K.box('iron', x - 0.09, y - 0.09, x + 0.09, y + 0.09, QZ, QZ + 4.2)
    K.blob('lampGlass', x, y, QZ + 4.5, 0.32, 1.0)

# ------------------------------------------------------------------ the Franciscan Church of the Annunciation
FX0, FX1, FY0, FY1 = -10.0, 10.0, 21.0, 29.0
FRONT = rect(FX0, FY0, FX1, FY1)
K.box('render', FX0, FY0, FX1, FY1, QZ - 0.2, QZ + 13.0)
K.band('trim', FRONT, QZ - 0.2, QZ + 1.0, 0.2)
K.cornice('trim', FRONT, QZ + 13.0, out=0.6, h=0.8)
K.pilasters(FX0, FY0, -4.0, FY0, 1, QZ + 1.0, QZ + 12.2, w=1.1, out=0.3, role='trim')
K.pilasters(4.0, FY0, FX1, FY0, 1, QZ + 1.0, QZ + 12.2, w=1.1, out=0.3, role='trim')
K.pilasters(FX0, FY1, FX0, FY0, 3, QZ + 1.0, QZ + 12.2, w=1.0, out=0.25, role='trim')
K.portal(0.0, FY0, QZ, 3.6, 6.0, 0.0, -1.0, orders=2, shape='round')
K.pediment(-2.8, FY0, 2.8, FY0, QZ + 6.8, 1.3, out=0.5, role='trim')
for x in (-7.0, 7.0):
    K.opening('trim', x, FY0, QZ + 2.4, 1.9, 4.0, 0.0, -1.0, 'round', 0.3)
    K.opening('shade', x, FY0, QZ + 2.6, 1.4, 3.6, 0.0, -1.0, 'round', 0.4)
    K.window(x, FY0, QZ + 8.2, 1.8, 3.2, 0.0, -1.0, shape='round', hood='cornice')
for y in (24.5, 27.5):
    K.window(FX0, y, QZ + 6.5, 1.8, 4.0, -1.0, 0.0, shape='round')
K.box('render', -6.5, FY0, 6.5, FY0 + 2.0, QZ + 13.0, QZ + 21.0)
K.pilasters(-6.5, FY0, -3.2, FY0, 1, QZ + 13.0, QZ + 20.4, w=0.9, out=0.25, role='trim')
K.pilasters(3.2, FY0, 6.5, FY0, 1, QZ + 13.0, QZ + 20.4, w=0.9, out=0.25, role='trim')
K.window(0.0, FY0, QZ + 14.6, 2.4, 4.4, 0.0, -1.0, shape='round', hood='cornice')
K.cornice('trim', rect(-6.5, FY0, 6.5, FY0 + 2.0), QZ + 21.0, out=0.5, h=0.6)
K.pediment(-6.5, FY0, 6.5, FY0, QZ + 21.0, 3.4, out=0.5, role='trim', fill='render')
for side in (-1, 1):                                                                          # the scrolls each side of the upper storey
    scroll = [(side * (6.5 + 3.0 * math.cos(t)), QZ + 13.0 + 4.0 * math.sin(t)) for t in [k * math.pi / 16 for k in range(9)]] + [(side * 6.5, QZ + 13.0)]
    K.relief('trim', 0.0, FY0 + 0.6, 0.0, -1.0, -0.6, 0.0, scroll if side < 0 else list(reversed(scroll)))
K.prism_y('roof', FY0 + 1.8, FY1 + 0.6, [(FX0 - 0.75, QZ + 12.9), (FX1 + 0.75, QZ + 12.9), (0.0, QZ + 19.0)])
lathe('madonna', M['tbTrim'], [(0.0, 0.0), (0.45 * S, 0.0), (0.5 * S, 0.3 * S), (0.4 * S, 1.2 * S), (0.3 * S, 1.8 * S), (0.2 * S, 2.0 * S), (0.24 * S, 2.3 * S), (0.0, 2.6 * S)],
      PL.p(0.0, FY0 + 0.6, QZ + 24.4), segs=16, smooth=True)
K.box('trim', -2.8, FY0 - 2.4, 2.8, FY0, QZ, QZ + 0.35)                                       # its steps
K.box('trim', -2.2, FY0 - 1.4, 2.2, FY0, QZ + 0.35, QZ + 0.7)

# ------------------------------------------------------------------ the Prešeren monument on the square
K.box('stone', -16.0, 15.5, -12.0, 19.5, QZ, QZ + 0.5)
K.box('stone', -15.0, 16.5, -13.0, 18.5, QZ + 0.5, QZ + 3.4)
K.band('stone', rect(-15.0, 16.5, -13.0, 18.5), QZ + 3.1, QZ + 3.4, 0.2)
lathe('presern', M['bronze'], [(0.0, 0.0), (0.45 * S, 0.0), (0.5 * S, 0.6 * S), (0.38 * S, 1.4 * S), (0.3 * S, 1.8 * S), (0.2 * S, 2.0 * S), (0.25 * S, 2.3 * S), (0.0, 2.6 * S)],
      PL.p(-14.0, 17.5, QZ + 3.4), segs=16, smooth=True)

K.people([(rng.uniform(-3.5, 3.5), rng.uniform(-12.0, 12.0), DZ) for _ in range(7)] + [(centre(*EAST[:2], y) + rng.uniform(-1.4, 1.4), y, DZ) for y in (-9.0, 2.0, 8.0)]
         + [(centre(*WEST[:2], y) + rng.uniform(-1.4, 1.4), y, DZ) for y in (-6.0, 5.0)] + [(rng.uniform(-18.0, 18.0), rng.uniform(-20.0, -16.0), QZ) for _ in range(6)]
         + [(rng.uniform(-9.0, 9.0), rng.uniform(15.5, 18.0), QZ) for _ in range(5)] + [(x, rng.uniform(11.0, 13.0), TZ) for x in (21.5, -21.5)], PL.people_scale(), seed=443)

K.build({'stone': M['tbStone'], 'white': M['tbWhite'], 'trim': M['tbTrim'], 'render': M['tbRender'], 'roof': M['tbRoof'], 'dark': M['shadow'],
         'shade': M['shadow'], 'door': M['door'], 'glass': M['window'], 'iron': M['iron'], 'lampGlass': M['tbGlobe']})

R = Matrix.Rotation(math.radians(5.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('triple-bridge')
