# The Malwiya of Samarra in the high-quality look (hq.py), laid out in metres: the Great Mosque's
# spiral minaret of mud brick, a tower wrapped in one ramp that winds anticlockwise five times round
# it, each turn's wall leaning in and the next turn stepping back from it, from its square brick base
# with its recessed niches up to the round pavilion on top; the stair up to the base where the ramp
# begins; the mosque's long north wall behind with its half-round towers; the desert plain with its
# rubble and camelthorn, and visitors on the ramp.
# Run: blender -b --factory-startup -P samarra.py -- samarra-1024.png 1024 samarra.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2300)
S = 0.034                       # scene units per metre

M['brick'] = banded(material('malwiyaBrick', '#b88f66', 0.9, vary='#a98059', vary_scale=14, bump=0.4, bump_scale=200), 'Z', 120, strength=0.25)
M['ramp'] = material('malwiyaRamp', '#c9a47b', 0.92, vary='#bb966e', vary_scale=20, bump=0.4, bump_scale=300)
M['baseBrick'] = banded(material('baseBrick', '#ab845d', 0.9, vary='#9c7652', vary_scale=14, bump=0.4, bump_scale=200), 'Z', 120, strength=0.25)
M['niche'] = material('nicheShade', '#8f6f4f', 0.95)
M['dark'] = material('pavilionDark', '#3a2c22', 0.9)
M['wall'] = banded(material('mosqueWall', '#bf9c74', 0.92, vary='#ad8a63', vary_scale=10, bump=0.5, bump_scale=160), 'Z', 120, strength=0.3)
M['desert'] = material('samarraDesert', '#e0cda6', 0.95, vary='#d5c09a', vary_scale=18, bump=0.35, bump_scale=700)
M['rubble'] = material('samarraRubble', '#b6966f', 0.95, vary='#a3845f', vary_scale=40, bump=0.6, bump_scale=300)
M['shrub'] = material('samarraThorn', '#8d9156', 0.9, vary='#7c8049', vary_scale=40)
bpy.data.objects['turf'].data.materials[0] = M['desert']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, -12.0             # the minaret's middle; the mosque's wall behind it
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


# ------------------------------------------------------------------ the spiral
B0, HT = 3.0, 46.5              # the base's top; the top of the ramp
R0, DR, BAT = 14.0, 2.3, 0.3    # the first turn's wall; how far each turn steps in (the ramp's width); each wall's lean
TURNS, N = 5, 180               # turns; points a turn
DZ = (HT - B0) / TURNS
PHI0 = math.radians(-100.0)     # where the ramp begins, on the side facing the camera


def r_(t):
    return R0 - DR * t


def z_(t):
    return B0 + DZ * t


def at(r, t, z):
    a = PHI0 + 2 * math.pi * t
    return P(r * math.cos(a), r * math.sin(a), z)


ts = [TURNS * i / (TURNS * N) for i in range(TURNS * N + 1)]
IN = [at(r_(t) + BAT, t, z_(t)) for t in ts]                                   # each ledge's inner edge, at its wall's foot
OUT = [at(r_(t - 1.0), t, z_(t)) for t in ts]                                  # its outer edge, the top of the wall below
FOOT = [at(r_(t - 1.0) + BAT, t, B0 - 0.1) if i < N else IN[i - N] for i, t in enumerate(ts)]
k0 = (TURNS - 1) * N                                                            # the last turn's wall rises to the flat top
TOP = [at(r_(t) + BAT * (1.0 - (HT - z_(t)) / DZ), t, HT) for t in ts[k0:]]


def mesh_object(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for m in mats:
        me.materials.append(m)
    return o


ramp = bmesh.new()                                                              # the ramp and the flat top, flat-shaded
ri = [ramp.verts.new(q) for q in IN]
ro = [ramp.verts.new(q) for q in OUT]
for i in range(len(ts) - 1):
    ramp.faces.new((ri[i], ro[i], ro[i + 1], ri[i + 1]))
rt = [ro[-1]] + [ramp.verts.new(q) for q in TOP[1:-1]] + [ri[-1]]
centre = ramp.verts.new(P(0.0, 0.0, HT))
for j in range(N):
    ramp.faces.new((centre, rt[j], rt[j + 1]))
mesh_object('malwiyaRamp', ramp, [M['ramp']])
walls = bmesh.new()                                                             # the walls, smooth-shaded on their own
wt = [walls.verts.new(q) for q in OUT]
wb = [walls.verts.new(q) for q in FOOT]
for i in range(len(ts) - 1):
    f = walls.faces.new((wb[i], wb[i + 1], wt[i + 1], wt[i]))
    f.smooth = True
tb = [walls.verts.new(q) for q in IN[k0:]]
tt = [walls.verts.new(q) for q in TOP[:-1]]
for j in range(N):
    f = walls.faces.new((tb[j], tb[j + 1], tt[j + 1], tt[j]) if j < N - 1 else (tb[j], tb[j + 1], tt[j]))
    f.smooth = True
mesh_object('malwiyaWalls', walls, [M['brick']])

# the round pavilion on top, its eight arched niches and its rim
PR = 2.3
cylinder('pavilion', M['brick'], PR * S, 5.0 * S, P(0.0, 0.0, HT - 0.1), segs=64)
annulus('pavilionRim', M['ramp'], (PR + 0.25) * S, (PR - 0.5) * S, Z0 + (HT + 4.9) * S, Z0 + (HT + 5.5) * S, segs=64, center=P(0.0, 0.0, 0.0).to_2d())
cylinder('pavilionRoof', M['ramp'], (PR - 0.45) * S, 5.2 * S, P(0.0, 0.0, HT - 0.1), segs=48)
SPEC = []
for k in range(8):
    a = PHI0 + math.pi * 2 * k / 8
    q = P(PR * math.cos(a), PR * math.sin(a), HT + 0.9)
    SPEC.append((q.x, q.y, q.z, 1.1 * S, 3.0 * S, (math.cos(a), math.sin(a)), 'round'))
windows('pavilionNiches', M['dark'], SPEC, depth=0.004)

# ------------------------------------------------------------------ the square base, its niches, and the stair up to it
HB = 16.5
base = bmesh.new()
mbox(base, -HB, HB, -HB, HB, -0.3, B0 - 0.02)
mbox(base, -HB - 0.3, HB + 0.3, -HB - 0.3, HB + 0.3, -0.3, 0.5)
sa = PHI0 + 0.04                                                                 # the stair climbs to where the ramp begins
sx = (R0 + DR / 2) * math.cos(sa)
prof = [(-HB + 0.2, -0.3), (-HB - 6.0, -0.3)]
for k in range(10):
    prof += [(-HB - 6.0 + k * 0.6, 0.3 * (k + 1)), (-HB - 6.0 + (k + 1) * 0.6 if k < 9 else -HB + 0.2, 0.3 * (k + 1))]
add_prism(base, [base.verts.new(P(sx - 1.6, v, z)) for v, z in prof], [base.verts.new(P(sx + 1.6, v, z)) for v, z in prof])
finish('base', base, M['baseBrick'], smooth_sides=False)
NICHES = []
for side in range(4):
    a = side * math.pi / 2
    nx, ny = math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)              # outward: south, east, north, west
    tx, ty = -ny, nx
    for k in range(9):
        o = -HB + (k + 0.5) * 2 * HB / 9
        if side == 0 and abs(o - sx) < 2.6:
            continue
        q = P(nx * HB + tx * o, ny * HB + ty * o, 0.6)
        NICHES.append((q.x, q.y, q.z, 1.5 * S, 2.0 * S, (nx, ny), 'round'))
windows('baseNiches', M['niche'], NICHES, depth=0.004)

# ------------------------------------------------------------------ the mosque's north wall behind, with its half-round towers
WV, WT, WH = 44.0, 2.7, 10.5
wl = bmesh.new()
WU = math.sqrt((RC - 0.6) ** 2 - (WV + WT + YO) ** 2) - 0.3
mbox(wl, -WU, WU, WV, WV + WT, -0.3, WH)
mbox(wl, -WU + 0.02, WU - 0.02, WV - 0.25, WV + WT + 0.25, -0.3, 0.6)
for k in range(-3, 4):
    u = k * 14.5
    if abs(u) + 2.2 > WU:
        continue
    bmesh.ops.create_cone(wl, cap_ends=True, cap_tris=False, segments=32, radius1=2.1 * S, radius2=1.9 * S, depth=(WH + 0.7) * S,
                          matrix=Matrix.Translation(P(u, WV, (WH + 0.7) / 2 - 0.3)))
finish('mosqueWall', wl, M['wall'], smooth_sides=True)
for k in range(-3, 4):
    u = k * 14.5
    if abs(u) + 2.2 > WU:
        continue
    lathe(f'towerCap{k + 3}', M['wall'], [(1.9 * S, 0.0), (1.6 * S, 0.5 * S), (0.9 * S, 0.9 * S), (0.0, 1.0 * S)], P(u, WV, WH + 0.35), segs=32, smooth=True)

# ------------------------------------------------------------------ the plain: rubble, camelthorn, and visitors
lumps, scrub = [], []
for _ in range(650):
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if math.hypot(u + XO, v + YO) > RC - 1.5:
        continue
    if max(abs(u), abs(v)) < HB + 7.0 or (WV - 3.0 < v < WV + WT + 1.5):
        continue
    if abs(u - sx) < 4.0 and v < -HB:
        continue
    q = P(u, v, 0.0)
    if rng.random() < 0.55:
        rad = rng.uniform(0.4, 1.3)
        lumps.append(((q.x, q.y, q.z), rad * S, rng.uniform(0.35, 0.55)))
    else:
        rad = rng.uniform(0.5, 0.9)
        scrub.append(((q.x, q.y, q.z + rad * 0.3 * S), rad * S, rng.uniform(0.55, 0.75)))
blob_cloud('rubble', M['rubble'], lumps, subdivisions=2)
blob_cloud('camelthorn', M['shrub'], scrub, subdivisions=2)

for i, (t, rot, shirt) in enumerate(((0.12, 0.3, 'red'), (0.35, 1.2, 'white'), (0.82, 2.6, 'blue'), (1.08, 3.0, 'yellow'), (1.9, 3.3, 'green'),
                                     (2.05, 3.5, 'white'), (3.02, 4.0, 'red'), (4.1, 4.4, 'denim'))):
    a = PHI0 + 2 * math.pi * t
    rr = (r_(t) + BAT + r_(t - 1.0)) / 2
    q = P(rr * math.cos(a), rr * math.sin(a), z_(t))
    person(f'climber{i}', q.x, q.y, a + (math.pi / 2 if i % 2 == 0 else -math.pi / 2), shirt, scale=1.75 * S / 0.075, z=q.z)
for i, (u, v, rot, shirt) in enumerate(((sx + 3.5, -HB - 7.5, 1.2, 'white'), (sx - 4.5, -HB - 9.0, 0.4, 'denim'), (12.0, -24.0, 2.2, 'yellow'),
                                        (-20.0, -10.0, 4.0, 'red'), (22.0, 8.0, 3.1, 'blue'), (-8.0, 36.0, 1.0, 'green'))):
    q = P(u, v, 0.0)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=Z0)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('samarra')
