# Finlandia Hall in Helsinki, Alvar Aalto's concert and congress hall, in the high-quality look (hq.py,
# parts.py), laid out in metres from the Töölö Bay side: the tall white auditorium block of Carrara marble,
# its roof sloping up away from the bay, and beside it the lower block of the chamber music hall sloping the
# same way; in front, the foyer with its long dark window bands over a stone terrace and its steps; to the
# south the low wing and to the north the long congress wing, its front stepped back in three, all banded
# with dark ribbon windows between white marble, on a black granite base, under flat roofs with dark
# copings. Before them the lawn runs down to the bay's shore, with the shore path, birches and limes,
# granite boulders and reeds at the water's edge; trees rise behind the building too; visitors.
# Run: blender -b --factory-startup -P finlandia-hall.py -- finlandia-hall-1024.png 1024 finlandia-hall.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1971)
PL = Plan(0.03, origin=(0.0, 4.0))
S = PL.S

M['fhMarble'] = ashlar('fhMarble', '#f1efe9', '#dedad1', '#ebe8e1', 0.9, 2.4, S)
for nd in M['fhMarble'].node_tree.nodes:          # the slabs' joints only just showing
    if nd.bl_idname == 'ShaderNodeBump':
        nd.inputs['Strength'].default_value = 0.25
M['fhGlass'] = material('fhGlass', '#2b3238', 0.15, vary='#3a444c', vary_scale=4, coat=0.5)
M['fhGranite'] = material('fhGranite', '#2f2f31', 0.45, vary='#3a3a3d', vary_scale=40)
M['fhCap'] = material('fhCap', '#4a4f52', 0.5)
M['fhRoof'] = material('fhRoof', '#808486', 0.8, vary='#777b7e', vary_scale=10)
M['fhSeam'] = material('fhSeam', '#85898b', 0.6, vary='#7c8083', vary_scale=10)
nt = M['fhSeam'].node_tree                        # the sloping roofs' standing seams, running down the slope
wave = nt.nodes.new('ShaderNodeTexWave')
wave.wave_type = 'BANDS'
wave.bands_direction = 'X'
wave.wave_profile = 'SAW'
wave.inputs['Scale'].default_value = 2 * math.pi / (20.0 * 0.6 * S)
bump = nt.nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = 0.5
nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Object'], wave.inputs['Vector'])
nt.links.new(wave.outputs['Fac'], bump.inputs['Height'])
nt.links.new(bump.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
M['fhPave'] = ashlar('fhPave', '#bdb8ae', '#a9a499', '#b3aea4', 1.2, 1.2, S)
M['fhLawn'] = material('fhLawn', '#6f9a49', 0.88, vary='#7fa956', vary_scale=12, bump=0.35, bump_scale=200)
M['fhGravel'] = material('fhGravel', '#cfc6b3', 0.95, vary='#c2b9a5', vary_scale=40, bump=0.3, bump_scale=300)
M['fhBed'] = material('fhBed', '#4d5a52', 0.9)
M['fhWater'] = material('fhWater', '#3c6d86', 0.06, vary='#467a93', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['fhBirch'] = material('fhBirch', '#e9e6df', 0.7, vary='#3a3836', vary_scale=60)
M['fhBirchLeaf'] = material('fhBirchLeaf', '#8bb257', 0.8, vary='#7aa24a', vary_scale=16, bump=0.5, bump_scale=200)
M['fhLime'] = material('fhLime', '#4f7f3a', 0.8, vary='#5f8f45', vary_scale=16, bump=0.5, bump_scale=200)
M['fhBoulder'] = material('fhBoulder', '#8c8780', 0.85, vary='#7b766f', vary_scale=8, bump=0.4, bump_scale=90)
M['fhReed'] = material('fhReed', '#7e8f4a', 0.85, vary='#6d7e40', vary_scale=20)


# ------------------------------------------------------------------ the ground: the building's level, the lawn, the bay
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shore(X):
    return -24.0 + 2.0 * math.sin(X / 12.0 + 0.5) + 0.004 * X * X


def H(X, Y):
    s = shore(X)
    if Y < s:
        return -0.55 * smooth((s - Y) / 1.5)
    return 0.6 * smooth((Y - s) / (-15.0 - s)) + 0.15 * math.sin(X / 7.0) * (1.0 - smooth((Y - s) / 6.0)) * smooth((Y - s) / 1.5)


PATH = [(X, shore(X) + 3.0) for X in range(-60, 61, 4)]


def seg_dist(X, Y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - t * dx, Y - ay - t * dy))
    return best


FOOT = [(-42.0, -24.0, -2.0, 14.0), (-26.0, 4.0, -15.6, 26.0), (2.0, 42.0, -6.0, 14.0)]   # the paving round the building


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < shore(X) - 0.6:
        return 3
    if seg_dist(X, Y, PATH) < 1.1:
        return 2
    if any(a - 3.0 < X < b + 3.0 and c - 3.0 < Y < d + 3.0 for a, b, c, d in FOOT):
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['fhLawn'], M['fhPave'], M['fhGravel'], M['fhBed']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
Z = 0.6                                           # the building's ground
K.clipped('water', [(X, shore(X) - 0.3) for X in range(-60, 61, 2)] + [(60.0, -80.0), (-60.0, -80.0)], -0.6, -0.4)


# ------------------------------------------------------------------ the low blocks: white marble banded with dark windows
def banded(x0, x1, yf, yb, bands, top, ends=True):
    """A block x0..x1 by yf (its front) .. yb, its marble cut by recessed dark ribbon windows (bands: (z0, z1)
    above its ground) on a black granite base, a flat roof with a dark coping; white mullions in the bands."""
    K.box('granite', x0, yf, x1, yb, Z - 0.3, Z + 0.7)
    z = 0.7
    inset = 0.45
    for z0, z1 in bands:
        K.box('marble', x0, yf, x1, yb, Z + z, Z + z0)
        K.box('glass', x0 + (inset if ends else 0.0), yf + inset, x1 - (inset if ends else 0.0), yb, Z + z0, Z + z1)
        n = max(1, int((x1 - x0) / 1.6))
        for k in range(1, n):
            xm = x0 + (x1 - x0) * k / n
            K.box('marble', xm - 0.09, yf + 0.1, xm + 0.09, yf + inset, Z + z0, Z + z1)
        z = z1
    K.box('marble', x0, yf, x1, yb, Z + z, Z + top)
    K.box('cap', x0 - 0.1, yf - 0.1, x1 + 0.1, yf + 0.5, Z + top, Z + top + 0.35)
    K.box('cap', x0 - 0.1, yf + 0.5, x0 + 0.4, yb, Z + top, Z + top + 0.35)
    K.box('roof', x0 + 0.4, yf + 0.5, x1, yb, Z + top, Z + top + 0.12)


BANDS = ((1.6, 3.2), (5.6, 6.6))
banded(-42.0, -24.0, -2.0, 14.0, BANDS, 8.8)                       # the south wing
banded(2.0, 16.0, -6.0, 14.0, BANDS, 9.2, ends=False)              # the congress wing, stepped back in three
banded(16.0, 30.0, -3.0, 14.0, BANDS, 9.2, ends=False)
banded(30.0, 42.0, 0.0, 14.0, BANDS, 9.2)
banded(-24.0, 2.0, -9.0, -4.0, ((1.2, 4.0), (6.2, 7.2)), 9.8, ends=False)   # the foyer on the bay side


# ------------------------------------------------------------------ the auditorium and the chamber music hall
def sloped(name, pts, y0, y1, z0, z1):
    """A white block on plan pts, its roof sloping from z0 at y0 up to z1 at y1, with a dark coping round its top."""
    def zt(y):
        return Z + z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    bm = bmesh.new()
    lo = [bm.verts.new(PL.p(x, y, Z - 0.3)) for x, y in pts]
    hi = [bm.verts.new(PL.p(x, y, zt(y))) for x, y in pts]
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    for k in range(len(pts)):
        j = (k + 1) % len(pts)
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    finish(name, bm, M['fhMarble'], smooth_sides=False)
    bm = bmesh.new()
    a = [bm.verts.new(PL.p(x, y, zt(y))) for x, y in pts]
    b = [bm.verts.new(PL.p(x, y, zt(y) + 0.45)) for x, y in pts]
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for k in range(len(pts)):
        j = (k + 1) % len(pts)
        bm.faces.new((a[k], a[j], b[j], b[k]))
    finish(f'{name}Roof', bm, M['fhSeam'], smooth_sides=False)
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):            # the coping
        tube(f'{name}Coping{xa:.0f}{ya:.0f}', M['fhCap'], [PL.p(xa, ya, zt(ya) + 0.45), PL.p(xb, yb, zt(yb) + 0.45)], 0.22 * S)


sloped('auditorium', [(-23.0, -4.0), (0.5, -4.0), (3.0, 26.0), (-25.0, 26.0)], -4.0, 26.0, 19.0, 31.0)
sloped('chamberHall', [(3.5, 1.0), (14.0, 3.0), (14.0, 15.0), (3.5, 15.0)], 1.0, 15.0, 12.5, 17.0)
for z in (12.5, 15.5):                                                # dark slits across the auditorium's bay front
    K.box('glass', -21.0, -4.25, -2.0, -3.9, Z + z, Z + z + 0.7)
for k in range(5):                                                    # and tall narrow windows on its south side
    y = 0.0 + 4.5 * k
    K.box('glass', -23.25 - 0.25 * y / 30.0, y, -22.85 - 0.25 * y / 30.0, y + 1.2, Z + 10.5, Z + 16.0)

for x0, x1, y0, y1, top in ((-40.0, -26.0, 1.0, 12.0, 8.8), (5.0, 15.0, -3.0, 0.0, 9.2), (17.0, 29.0, 1.0, 12.0, 9.2), (31.0, 41.0, 3.0, 12.0, 9.2)):
    for k in range(3):                            # skylights and plant housings on the flat roofs
        cx = x0 + (x1 - x0) * (k + 0.5) / 3
        K.box('cap', cx - 1.2, y0 + 1.0, cx + 1.2, y0 + 2.6, Z + top + 0.12, Z + top + 0.9)
        K.box('glass', cx - 1.0, y1 - 3.0, cx + 1.0, y1 - 1.2, Z + top + 0.12, Z + top + 0.5)

# ------------------------------------------------------------------ the terrace, its steps
K.box('pave', -26.0, -13.0, 4.0, -9.0, Z - 0.6, Z + 0.9)
for a, b in ((-26.1, -6.2), (2.2, 4.1)):                             # its granite kerb, open at the steps
    K.box('granite', a, -13.1, b, -12.6, Z + 0.9, Z + 1.05)
for j in range(4):
    y = -15.4 + 0.6 * j
    K.box('pave', -6.0, y, 2.0, y + 0.6, H(0.0, y) - 0.4, Z + 0.9 * (j + 1) / 4 - 0.02)


# ------------------------------------------------------------------ trees, boulders, reeds, visitors
def birch(x, y, h, seed):
    """A birch: a slender white trunk, a narrow crown of light leaves."""
    lr = random.Random(seed)
    z = H(x, y)
    tube(f'birch{seed}', M['fhBirch'], [PL.p(x, y, z - 0.3), PL.p(x + lr.uniform(-0.3, 0.3), y + lr.uniform(-0.3, 0.3), z + h * 0.85)], 0.22 * S)
    for j in range(5):
        a = 2 * math.pi * j / 5 + lr.uniform(-0.3, 0.3)
        K.blob('birchLeaf', x + 1.1 * math.cos(a), y + 1.1 * math.sin(a), z + h * lr.uniform(0.5, 0.78), lr.uniform(1.2, 1.6), 1.25)
    K.blob('birchLeaf', x, y, z + h * 0.88, 1.4, 1.3)


def lime(x, y, h, seed):
    """A lime tree: a dark trunk, a broad rounded crown."""
    lr = random.Random(seed)
    z = H(x, y)
    tube(f'limeTrunk{seed}', M['trunk'], [PL.p(x, y, z - 0.3), PL.p(x, y, z + h * 0.5)], 0.35 * S)
    for j in range(6):
        a = 2 * math.pi * j / 6 + lr.uniform(-0.3, 0.3)
        K.blob('lime', x + 2.0 * math.cos(a), y + 2.0 * math.sin(a), z + h * lr.uniform(0.55, 0.75), lr.uniform(2.0, 2.6), 0.85)
    K.blob('lime', x, y, z + h * 0.82, 2.6, 0.85)


TREES = [(-40.0, -12.0, 10.0, lime), (-38.0, -19.0, 9.0, birch), (-33.0, -12.5, 11.0, lime), (-28.0, -20.0, 8.0, birch),
         (-12.0, -22.0, 6.5, birch), (13.0, -21.0, 6.0, birch), (30.0, -16.0, 10.0, lime), (36.0, -19.5, 8.5, birch), (39.0, -9.0, 11.0, lime),
         (-34.0, 22.0, 12.0, lime), (-26.0, 30.0, 11.0, lime), (22.0, 22.0, 12.0, lime), (32.0, 24.0, 11.0, birch), (12.0, 28.0, 12.0, lime)]
for k, (x, y, h, kind) in enumerate(TREES):
    kind(x, y, h, k)
for k in range(22):                                                   # granite boulders and reeds at the water's edge
    X = rng.uniform(-46.0, 46.0)
    Y = shore(X) - rng.uniform(0.6, 1.8)
    if math.hypot(X - PL.ox, Y - PL.oy) < PL.reach - 2.0:
        if k % 3:
            K.blob('reed', X, Y, -0.3, rng.uniform(0.5, 0.8), 1.6)
        else:
            K.blob('boulder', X, Y, -0.4, rng.uniform(0.6, 1.0), 0.6)

spots = [(x, shore(x) + 3.0, H(x, shore(x) + 3.0)) for x in (-20.0, -6.0, 8.0, 22.0)]        # on the shore path
spots += [(-14.0, -11.0, Z + 0.9), (-3.0, -11.5, Z + 0.9), (10.0, -9.0, Z), (24.0, -6.0, Z)]   # on the terrace, by the wings
K.people(spots, PL.people_scale(1.0), seed=1971)

K.build({'marble': M['fhMarble'], 'glass': M['fhGlass'], 'granite': M['fhGranite'], 'cap': M['fhCap'], 'roof': M['fhRoof'], 'pave': M['fhPave'],
         'water': M['fhWater'], 'birchLeaf': M['fhBirchLeaf'], 'lime': M['fhLime'], 'boulder': M['fhBoulder'], 'reed': M['fhReed']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the bay front turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('finlandia-hall')
