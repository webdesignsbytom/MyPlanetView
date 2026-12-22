# Hattusa's Lion Gate in the high-quality look (hq.py, parts.py), laid out in metres on the Upper City's
# south-west wall as it stands: the two great monolithic jambs of the outer gate, their inner edges
# curving in as the parabolic arch's springing, the arch's corbelled top long fallen; the lions' heads,
# manes, chests and forelegs carved out of the jambs' outer faces; the chariot grooves either side of
# the passage, its flagstones, the inner gate's jambs; the two towers' socles of huge polygonal
# cyclopean blocks flanking the gate chamber, ragged where the mud brick above them is gone; the
# casemate wall running off either way, its outer and inner walls and the cross walls between,
# earth-filled; the rampart falling away outside, the approach path climbing along the wall, the
# city's ground higher inside, dry Anatolian grass, boulders, a few shrubs and visitors.
# Sourced stand-in (the real lions have no open scan): each lion is the head, mane and forelegs of the
# scanned Lion of St Mark (_sources/lion-of-st-mark/, 3mc, CC BY 4.0), cut off behind the shoulders
# before its wings, in the jambs' stone.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P hattusa.py -- hattusa-1024.png 1024 hattusa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1350)
PL = Plan(0.09, origin=(0.0, 2.5))
S = PL.S

M['hlStone'] = cavity(rubble('hlStone', '#bbae95', '#857a66', 1.7, 1.05, S, vary='#ad9f86', joint=0.06), 0.03, 0.42)
M['hlJamb'] = cavity(material('hlJamb', '#c2b8a5', 0.85, vary='#aea492', vary_scale=7, bump=0.45, bump_scale=55), 0.03, 0.42)
M['hlLion'] = cavity(material('hlLion', '#a69c88', 0.85, vary='#968c7a', vary_scale=20, bump=0.3, bump_scale=120), 0.02, 0.45)
M['hlPave'] = cavity(ashlar('hlPave', '#ada08a', '#857a67', '#a19580', 1.3, 0.9, S), 0.02, 0.5)
M['hlGrass'] = material('hlGrass', '#bba965', 0.95, vary='#a89956', vary_scale=10, bump=0.35, bump_scale=220)
M['hlGreen'] = material('hlGreen', '#97a35a', 0.95, vary='#86934c', vary_scale=12, bump=0.35, bump_scale=220)
M['hlPath'] = material('hlPath', '#cdb995', 0.95, vary='#bfab86', vary_scale=20, bump=0.3, bump_scale=260)
M['hlFill'] = material('hlFill', '#9f8c69', 0.95, vary='#8f7c5b', vary_scale=14, bump=0.4, bump_scale=200)
M['hlRock'] = cavity(material('hlRock', '#a79c89', 0.9, vary='#968b78', vary_scale=8, bump=0.5, bump_scale=60), 0.03, 0.45)
M['hlShrub'] = material('hlShrub', '#6f7f3a', 0.9, vary='#7c8c43', vary_scale=30, bump=0.4, bump_scale=160)

GW = 3.2                       # the gate chamber's half-width (the towers' inner faces)
TW = 13.2                      # the towers' outer sides
YF, YB = -5.0, 10.0            # the towers' front and back
WF, WB = 0.0, 8.0              # the casemate wall's outer and inner faces
XE = 15.5                      # where the wall runs off the base
INSIDE = 1.6                   # the city's ground behind the wall


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def gh(X, Y):
    """The rampart: falling away outside, the city's ground higher inside, the passage ramping up through the gate."""
    if abs(X) < GW and YF - 1.0 < Y < YB:
        return INSIDE * sst(YF - 1.0, YB, Y)
    return INSIDE * sst(WB - 1.0, WB + 3.0, Y) - 0.75 * sst(YF + 1.0, -13.0, Y)


def path_x(Y):
    """The approach path's middle, climbing along the wall from the front left to the gate."""
    return -1.1 * (YF - 2.0 - Y) if Y < YF - 2.0 else 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X) < GW and YF - 0.6 < Y < YB:
        return 2
    if Y < YF + 0.5 and abs(X - path_x(Y)) < 2.2:
        return 3
    if WF < Y < WB and abs(X) > TW:
        return 4
    if Y > WB + 2.0 and (math.sin(0.35 * X) + math.cos(0.27 * Y)) > 0.9:
        return 1
    return 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['hlGrass'], M['hlGreen'], M['hlPave'], M['hlPath'], M['hlFill']], pick, rings=320, segs=960,
                   side=lambda z, x, y: 4 if z > 0.0 else 0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ruin(ax, ay, bx, by, t, hfun, role='stone', z0=-1.2):
    """A wall from a to b, t metres thick, its top ragged: hfun(s) metres high s metres along."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    bm = K.bm(role)
    n = max(1, round(L * 1.6))
    for i in range(n):
        rings = []
        for s in (L * i / n, L * (i + 1) / n):
            h = hfun(s)
            px, py = ax + ux * s, ay + uy * s
            rings.append([bm.verts.new(PL.p(px + uy * off, py - ux * off, z)) for off, z in ((-t / 2, z0), (t / 2, z0), (t / 2, h), (-t / 2, h))])
        add_prism(bm, rings[0], rings[1])


def ragged(lo, hi, seed):
    """A ragged top between lo and hi metres: big blocks lost here and there."""
    r = random.Random(seed)
    a, b, c = r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)
    return lambda s: lo + (hi - lo) * (0.55 + 0.3 * math.sin(0.45 * s + a) + 0.15 * math.sin(1.3 * s + b) + 0.12 * (1 if math.sin(2.9 * s + c) > 0.3 else -1))


def blocks(ax, ay, bx, by, t, top, seed):
    """The great polygonal blocks along a socle's top: each stone a little turned, some missing."""
    r = random.Random(seed)
    L = math.hypot(bx - ax, by - ay)
    s = 0.6
    while s < L - 0.6:
        w = r.uniform(1.3, 2.3)
        if r.random() < 0.8 and s + w < L - 0.3:
            u = (s + w / 2) / L
            cx, cy = ax + (bx - ax) * u, ay + (by - ay) * u
            h = r.uniform(0.7, 1.2)
            K.turned_box('stone', cx, cy, w - 0.12, t * r.uniform(0.75, 0.95), top - 0.3, top + h, math.atan2(by - ay, bx - ax) + r.uniform(-0.06, 0.06))
        s += w


# ------------------------------------------------------------------ the towers' socles either side of the gate chamber
for sx in (-1, 1):
    xa, xb = sorted((sx * GW, sx * TW))
    K.box('stone', xa, YF, xb, YB, -1.2, 2.9)
    outline = [(xa, YF), (xb, YF), (xb, YB), (xa, YB)]
    for k, ((ax, ay), (bx, by)) in enumerate(zip(outline, outline[1:] + outline[:1])):
        ruin(ax, ay, bx, by, 1.9, ragged(2.5, 3.9, 10 * k + sx), z0=2.0)
        blocks(ax, ay, bx, by, 1.6, 3.1, 20 * k + sx)
    K.box('turf', xa + 1.0, YF + 1.0, xb - 1.0, YB - 1.0, 2.85, 3.25)
    for _ in range(14):                                                           # tumbled stones on the socle's grassy top
        K.blob('rock', rng.uniform(xa + 1.6, xb - 1.6), rng.uniform(YF + 1.6, YB - 1.6), 3.25, rng.uniform(0.35, 0.7), 0.6)
    K.band('stone', outline, -1.2, 0.5, 0.5)                                      # the socle's foot, stepping out

# ------------------------------------------------------------------ the gate chamber: the outer jambs with their lions, the inner jambs, the passage
def jamb(sx, y0, y1, top, apex, half=1.5, role='jamb'):
    """A monolithic jamb: its outer side square, its inner edge curving in as the parabolic arch's springing."""
    prof = [(sx * GW, -1.0), (sx * half, -1.0)]
    for k in range(13):
        z = top * k / 12
        prof.append((sx * half * math.sqrt(max(0.0, 1.0 - z / apex)), z))
    prof.append((sx * GW, top + 0.15))
    K.prism_y(role, y0, y1, prof)


for sx in (-1, 1):
    jamb(sx, YF - 0.2, YF + 1.5, 5.0, 6.8)
    K.box('jamb', sx * GW - 0.5, YF - 0.25, sx * GW + 0.5, YF + 1.6, -1.0, 5.12)        # where the jamb meets the tower
    jamb(sx, 2.0, 3.6, 3.6, 5.6, role='stone')
    xa, xb = sorted((sx * 1.62, sx * 1.42))                                        # the chariot grooves, following the passage up
    for k in range(10):
        ya, yb = YF - 0.8 + 0.92 * k, YF - 0.8 + 0.92 * (k + 1)
        K.box('shade', xa, ya, xb, yb + 0.02, gh(0.0, ya) - 0.06, gh(0.0, (ya + yb) / 2) + 0.03)
for k in range(5):                                                                  # the fallen corbel blocks of the arch
    x, y = rng.uniform(-9.0, -4.5) if k % 2 else rng.uniform(4.5, 9.0), rng.uniform(-9.5, -6.8)
    K.turned_box('jamb', x, y, rng.uniform(1.4, 2.0), rng.uniform(0.9, 1.3), gh(x, y) - 0.3, gh(x, y) + rng.uniform(0.6, 0.9), rng.uniform(0, math.pi))

LIONS = []


def lion_mesh():
    """The scanned lion's head, mane, chest and forelegs, cut off behind the shoulders, its face to -y and
    the cut at y = 0, 1 metre tall."""
    src = import_model('lion-of-st-mark', 'lionScan')
    stand_sourced(src, cut=0.872, turn=90.0, height=S, z=0.0, mat=M['hlLion'], report=False)
    me = src.data
    ys = [v.co.y for v in me.vertices]
    c = min(ys) + 0.3 * (max(ys) - min(ys))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0.0, c, 0.0), plane_no=(0.0, 1.0, 0.0), clear_outer=True)
    bm.to_mesh(me)
    bm.free()
    me.transform(Matrix.Translation((0.0, -c, 0.0)))
    bpy.data.objects.remove(src, do_unlink=True)
    return me


LION = lion_mesh()
for sx in (-1, 1):
    ob = bpy.data.objects.new(f'lion{sx:+d}', LION)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(sx * 2.4, YF + 0.05, gh(0.0, YF) - 0.1)) @ Matrix.Scale(3.4, 4)
    LIONS.append(ob)
    K.box('jamb', sx * 2.4 - 0.75, YF - 1.25, sx * 2.4 + 0.75, YF - 0.15, -1.0, gh(0.0, YF) + 0.05)    # the paws' block

# ------------------------------------------------------------------ the casemate wall running off either way: outer and inner walls, cross walls, earth fill
for sx in (-1, 1):
    xa, xb = sx * TW, sx * XE
    ruin(xa, WF + 0.9, xb, WF + 0.9, 1.8, ragged(1.6, 3.2, 31 + sx))
    ruin(xa, WB - 0.75, xb, WB - 0.75, 1.5, ragged(1.1, 2.4, 41 + sx), z0=-0.5)
    blocks(xa, WF + 0.9, xb, WF + 0.9, 1.5, 2.2, 51 + sx)
    ruin(sx * 14.6, WF + 1.8, sx * 14.6, WB - 1.5, 1.0, ragged(0.9, 1.8, 61 + sx), z0=-0.5)       # a cross wall
    K.box('stone', min(xa, xb), WF - 0.5, max(xa, xb), WF + 0.4, -1.2, 0.3)        # the outer wall's foot

# ------------------------------------------------------------------ the foundations of the city's buildings inside the wall
for x0, y0, x1, y1, seed in ((-9.0, 11.5, -2.5, 15.5, 71), (2.5, 11.5, 8.5, 15.0, 81)):
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k, ((ax, ay), (bx, by)) in enumerate(zip(outline, outline[1:] + outline[:1])):
        ruin(ax, ay, bx, by, 0.9, ragged(INSIDE + 0.3, INSIDE + 1.1, seed + k), z0=INSIDE - 0.6)
    xm = (x0 + x1) / 2
    ruin(xm, y0, xm, y1, 0.8, ragged(INSIDE + 0.2, INSIDE + 0.8, seed + 9), z0=INSIDE - 0.6)

# ------------------------------------------------------------------ boulders, shrubs, visitors
for _ in range(16):
    x, y = rng.uniform(-15.0, 15.0), rng.uniform(-12.0, 17.0)
    if (WF - 6.0 < y < YB + 1.5 and abs(x) < 21.0) or abs(x - path_x(y)) < 3.0 or PL.r(x, y) > PL.reach - 1.5:
        continue
    K.blob('rock', x, y, gh(x, y), rng.uniform(0.4, 0.9), 0.6)
for x, y in ((-9.0, -8.0), (9.0, -8.5), (11.0, 12.0), (-9.0, 13.5), (3.0, 15.5)):
    for _ in range(5):
        K.blob('shrub', x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), gh(x, y) + rng.uniform(0.3, 0.8), rng.uniform(0.5, 0.8), 0.8)
spots = [(-5.0, -10.0), (-6.4, -8.4), (6.5, -9.5), (-0.6, -1.0, gh(0.0, -1.0)), (0.8, 1.2, gh(0.0, 1.2)), (-3.0, -12.0), (0.5, 13.0, INSIDE), (-1.5, 15.5, INSIDE)]
K.people([(s[0], s[1], s[2] if len(s) > 2 else gh(s[0], s[1])) for s in spots], PL.people_scale(), seed=1350)
K.build({'stone': M['hlStone'], 'jamb': M['hlJamb'], 'turf': M['hlGreen'], 'shade': M['shadow'], 'rock': M['hlRock'], 'shrub': M['hlShrub']})

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hattusa')
