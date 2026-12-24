# Seongsan Ilchulbong (Sunrise Peak) on Jeju in the high-quality look (hq.py, parts.py), laid out in
# metres: the tuff cone, kept low, its round crater a deep grassy bowl inside a rim of weathered tuff
# ridges and knobs, a pinnacle here and there; on the sea sides its green shoulders end in sheer cliffs of layered tuff dropping into the
# sea, on the village side a long grassy flank with the stairway climbing it to the rim; and at its
# foot a few houses of Seongsan village, two of them thatched Jeju choga, behind low basalt walls.
# Run: blender -b --factory-startup -P seongsan.py -- seongsan-1024.png 1024 seongsan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1300)
PL = Plan(0.036, origin=(0.0, 0.0))
S = PL.S

M['ssGrass'] = material('ssGrass', '#6a9643', 0.92, vary='#8aad58', vary_scale=0.12 / S, bump=0.35, bump_scale=420)
M['ssCrater'] = material('ssCrater', '#88ac56', 0.92, vary='#97b562', vary_scale=0.25 / S, bump=0.25, bump_scale=420)
M['ssWall'] = material('ssWall', '#5a873b', 0.92, vary='#679444', vary_scale=0.25 / S, bump=0.3, bump_scale=420)
M['ssField'] = material('ssField', '#86a752', 0.92, vary='#9aae5e', vary_scale=0.3 / S, bump=0.25, bump_scale=420)
M['ssTuff'] = cavity(layered('ssTuff', ['#b39a72', '#8c785a', '#c0a985', '#7f6c52', '#a58d68'], scale=0.314 / (1.2 * S), distortion=1.0, rough=0.9,
                             bump=0.45, bump_scale=200), 0.06, 0.8)
M['ssBeach'] = material('ssBeach', '#7b766d', 0.9, vary='#6f6a62', vary_scale=0.5 / S, bump=0.4, bump_scale=300)
M['ssFoam'] = material('ssFoam', '#eef5f4', 0.5)
for name, base, vary in (('ssShallow', '#5fbfc0', '#69c5c5'), ('ssMid', '#3c9fb5', '#45a6ba'), ('ssDeep', '#2b80a6', '#3288ac'), ('ssDeeper', '#246c97', '#2a739d')):
    M[name] = material(name, base, 0.08, vary=vary, vary_scale=5, bump=0.05, bump_scale=40, coat=0.6)
M['ssStep'] = material('ssStep', '#b8a07a', 0.75, vary='#a99070', vary_scale=12)
M['ssRail'] = material('ssRail', '#8d9297', 0.4, metallic=0.6)
M['ssBasalt'] = cavity(masonry('ssBasalt', '#6d6a66', '#5a5753', scale=1.0 / (0.5 * S), rough=0.9, vary='#77736e'), 0.04, 0.8)
M['ssRender'] = material('ssRender', '#ece6d8', 0.8, vary='#e2dccd', vary_scale=10)
M['ssRoofBlue'] = material('ssRoofBlue', '#3f6f9a', 0.5)
M['ssThatch'] = thatch('ssThatch', '#c2a974', '#9c8454', scale=1.0 / (0.25 * S), streak=10.0)
M['ssRope'] = material('ssRope', '#8a7650', 0.9)
M['ssDoor'] = material('ssDoor', '#5d4a36', 0.7)
M['ssGlass'] = material('ssGlass', '#3c4d57', 0.2)
M['ssShrub'] = material('ssShrub', '#4b7a33', 0.85, vary='#56843a', vary_scale=8, bump=0.3, bump_scale=120)
M['ssShrubB'] = material('ssShrubB', '#5f8a3a', 0.85, vary='#6a9443', vary_scale=8, bump=0.3, bump_scale=120)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def angdiff(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


# ------------------------------------------------------------------ the ground: the cone, the village's land and the sea
SEA = -0.4
C = (4.2, 1.5)                                                         # the crater's middle
RR, HC, FLOOR = 24.0, 15.0, 7.0                                        # rim radius, crest height, crater floor
TV = math.radians(200.0)                                               # the village side
LAND = 0.9


def rim(th):
    """The rim's radius and the crest's height at bearing th."""
    return (RR * (1.0 + 0.035 * math.sin(3 * th + 1.0) + 0.025 * math.sin(5 * th + 2.0)),
            HC + 0.9 * math.sin(2 * th + 0.5) + 0.5 * math.sin(7 * th))


def cone(x, y):
    """The cone's height, running on below the sea as a gentle shelf (its depth colours the water)."""
    dx, dy = x - C[0], y - C[1]
    r, th = math.hypot(dx, dy), math.atan2(dy, dx)
    rr, hc = rim(th)
    if r < rr:                                                         # the bowl: a flat grassy floor, its walls steepening to the rim
        return FLOOR + (hc - FLOOR) * max(0.0, (r / rr - 0.35) / 0.65) ** 2.2
    e = r - rr
    hc += smooth(e / 3.0) * (0.45 * noise.noise(Vector((x * 0.18, y * 0.18, 5.0))) + 0.15 * noise.noise(Vector((x * 0.6, y * 0.6, 9.0)))
                             + 0.12 * math.sin(48 * th + 2.0 * noise.noise(Vector((x * 0.1, y * 0.1, 3.0)))))  # hummocks and gullies down the flanks
    w = smooth(1.0 - angdiff(th, TV) / 0.8)                            # 1 on the village side: a long grassy flank, the cliff gone
    top = (7.5 + 1.2 * math.sin(6 * th + 0.3) + 0.6 * math.sin(11 * th) + 0.5 * noise.noise(Vector((math.cos(th) * 4, math.sin(th) * 4, 2.0)))) * (1.0 - w) + 0.5 * w
    slope = 1.1 + 0.2 * w
    ec = (hc - top) / slope
    if e < ec:                                                         # the green shoulder
        return hc - slope * e
    h = top - 4.5 * (e - ec)                                           # the tuff cliff
    return h if h >= SEA else SEA - 0.22 * (e - ec - (top - SEA) / 4.5)


RAD, TAN = (math.cos(math.radians(197.0)), math.sin(math.radians(197.0))), (math.cos(math.radians(107.0)), math.sin(math.radians(107.0)))
VC, VA, VRX, VRY = (C[0] + 39.0 * RAD[0], C[1] + 39.0 * RAD[1]), math.radians(107.0), 13.0, 6.0   # the village's land


def village(x, y):
    dx, dy = x - VC[0], y - VC[1]
    u, v = dx * math.cos(VA) + dy * math.sin(VA), -dx * math.sin(VA) + dy * math.cos(VA)
    out = (math.hypot(u / VRX, v / VRY) - 1.0) * VRY
    if out < 0.0:
        return SEA + (LAND - SEA) * smooth(-out / 2.0)
    return SEA - 0.22 * out


def land(x, y):
    return max(cone(x, y), village(x, y))


def g(x, y):
    return max(SEA, land(x, y))


GRASS, CRATER, WALL, FIELD, TUFF, BEACH, FOAM, SHALLOW, MID, DEEP, DEEPER = range(11)
NAMES = ['ssGrass', 'ssCrater', 'ssWall', 'ssField', 'ssTuff', 'ssBeach', 'ssFoam', 'ssShallow', 'ssMid', 'ssDeep', 'ssDeeper']


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S
    if zm <= SEA + 0.02:
        depth = SEA - land(mx, my)
        return FOAM if depth < 0.25 else SHALLOW if depth < 1.0 else MID if depth < 2.2 else DEEP if depth < 3.6 else DEEPER
    if zm < SEA + 0.4:
        return BEACH
    if nz < 0.45:
        return TUFF
    r = math.hypot(mx - C[0], my - C[1])
    rr = rim(math.atan2(my - C[1], mx - C[0]))[0]
    if abs(r - rr - 0.2) < 1.0:                                        # the bare tuff of the crest, ringing the bowl
        return TUFF
    if r < rr:                                                         # the bowl's darker walls round its pale floor
        return CRATER if r < rr * (0.44 + 0.05 * noise.noise(Vector((mx * 0.15, my * 0.15, 4.0)))) else WALL
    return GRASS if cone(mx, my) >= village(mx, my) else FIELD


ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=320, segs=940)
K = Kit(PL)

# ------------------------------------------------------------------ the weathered tuff ridges and knobs round the rim
KNOBS = bmesh.new()
STAIR_TOP = math.radians(210.0)


def knob(x, y, z, L, W, H, th):
    """A weathered knob of tuff, rounded by the wind: a lump L long along the rim, W across it, rising
    H over its foot."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=1.0)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    for v in tmp.verts:
        n = v.co.normalized()
        p = n * (1.0 + 0.22 * noise.noise(n * 1.5 + off) + 0.07 * noise.noise(n * 4.0 + off))
        p.z = max(p.z, -0.5)
        v.co = p
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(th + math.pi / 2, 4, 'Z') @ Matrix.Diagonal((L / 2 * S, W / 2 * S, H * 0.8 * S, 1.0))
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    me = bpy.data.meshes.new('knobTmp')
    tmp.to_mesh(me)
    tmp.free()
    KNOBS.from_mesh(me)
    bpy.data.meshes.remove(me)


th = 0.0
while th < 2 * math.pi - 0.05:                                         # uneven runs of knobs along the crest, a tall pinnacle here and there
    for j in range(rng.randint(2, 6)):
        if angdiff(th, STAIR_TOP) > 0.12:
            rr = rim(th)[0]
            d = rng.uniform(-0.4, 0.9)
            x, y = C[0] + (rr + d) * math.cos(th), C[1] + (rr + d) * math.sin(th)
            if rng.random() < 0.1:
                L, W, H = rng.uniform(2.2, 2.8), rng.uniform(1.8, 2.4), rng.uniform(4.5, 6.5)
            else:
                L, W, H = rng.uniform(3.0, 5.0), rng.uniform(2.2, 3.2), rng.uniform(1.5, 3.5)
            knob(x, y, cone(x, y) - 0.1 * H, L, W, H, th)
        th += rng.uniform(2.2, 3.2) / RR
    th += rng.uniform(3.0, 8.0) / RR
for _ in range(10):                                                    # a few outcrops on the sea-side shoulders
    th = rng.uniform(0, 2 * math.pi)
    if angdiff(th, TV) < 0.9:
        continue
    rr = rim(th)[0] + rng.uniform(2.5, 4.5)
    x, y = C[0] + rr * math.cos(th), C[1] + rr * math.sin(th)
    H = rng.uniform(0.8, 1.6)
    knob(x, y, cone(x, y) - 0.15 * H, rng.uniform(1.6, 2.6), rng.uniform(1.2, 1.8), H, th)
finish('knobs', KNOBS, M['ssTuff'], smooth_all=True)

# ------------------------------------------------------------------ the stairway up the village flank to the rim
WAY = [(C[0] + (RR + 9.5) * math.cos(math.radians(205.0)), C[1] + (RR + 9.5) * math.sin(math.radians(205.0))),
       (C[0] + (RR + 4.5) * math.cos(math.radians(219.0)), C[1] + (RR + 4.5) * math.sin(math.radians(219.0))),
       (C[0] + (RR - 0.8) * math.cos(STAIR_TOP), C[1] + (RR - 0.8) * math.sin(STAIR_TOP))]
RAILS = ([], [])
for (ax, ay), (bx, by) in zip(WAY, WAY[1:]):
    L, a = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    ux, uy = (bx - ax) / L, (by - ay) / L
    n = int(L / 0.8)
    for k in range(n):
        cx, cy = ax + ux * (k + 0.5) * L / n, ay + uy * (k + 0.5) * L / n
        z = cone(cx, cy) + 0.15
        K.turned_box('step', cx, cy, L / n - 0.1, 2.0, z - 0.5, z, a)
        if k % 4 == 0:
            for side, rail in zip((-1, 1), RAILS):
                px, py = cx - uy * 1.1 * side, cy + ux * 1.1 * side
                cylinder(f'railPost{len(rail)}{side:+d}', M['ssRail'], 0.04 * S, 1.0 * S, PL.p(px, py, cone(px, py)), segs=6)
                rail.append(PL.p(px, py, cone(px, py) + 0.95))
for side, rail in zip((-1, 1), RAILS):
    tube(f'rail{side:+d}', M['ssRail'], rail, 0.035 * S).data.use_fill_caps = True

# ------------------------------------------------------------------ the village: houses, two thatched choga, basalt walls
def house(cx, cy, w, d, h, a, roof):
    """A low village house: walls (basalt for a choga, white render for the others), door and windows
    on its long front, a hipped roof; a choga's thatch roped down in a grid."""
    wall = 'basalt' if roof == 'thatch' else 'render'
    z = g(cx, cy)
    ca, sa = math.cos(a), math.sin(a)
    K.turned_box(wall, cx, cy, w, d, z - 0.4, z + h, a)
    fx, fy = cx + sa * d / 2, cy - ca * d / 2                          # the long front, facing -y before the turn
    K.turned_box('door', fx + sa * 0.02, fy - ca * 0.02, 1.0, 0.1, z, z + 2.0, a)
    for t in (-0.3, 0.3):
        K.turned_box('glass', fx + ca * t * w + sa * 0.02, fy + sa * t * w - ca * 0.02, 1.2, 0.1, z + 1.0, z + 2.0, a)
    rise = 1.6 if roof == 'thatch' else 1.8
    over = 0.5
    ROOF = bmesh.new()
    corners = [(-w / 2 - over, -d / 2 - over), (w / 2 + over, -d / 2 - over), (w / 2 + over, d / 2 + over), (-w / 2 - over, d / 2 + over)]
    ridge = [(-(w - d) / 2, -0.02), ((w - d) / 2, -0.02), ((w - d) / 2, 0.02), (-(w - d) / 2, 0.02)]

    def at(u, v, zz):
        return PL.p(cx + ca * u - sa * v, cy + sa * u + ca * v, zz)

    add_prism(ROOF, [ROOF.verts.new(at(u, v, z + h)) for u, v in corners], [ROOF.verts.new(at(u, v, z + h + rise)) for u, v in ridge])
    finish(f'roof{cx:+.0f}{cy:+.0f}', ROOF, M['ssThatch' if roof == 'thatch' else roof], bevel=0.04 * S, smooth_all=roof == 'thatch')
    if roof == 'thatch':                                               # the rope grid holding the thatch down
        for t in (-0.36, -0.18, 0.0, 0.18, 0.36):
            u = t * w
            tube(f'rope{cx:+.0f}{cy:+.0f}{t:+.2f}', M['ssRope'], [at(u, -d / 2 - over - 0.02, z + h - 0.02), at(u * 0.8, 0.0, z + h + rise + 0.05),
                                                                   at(u, d / 2 + over + 0.02, z + h - 0.02)], 0.05 * S).data.use_fill_caps = True


for t, roof in ((-6.5, 'thatch'), (0.0, 'ssRoofBlue'), (6.5, 'thatch')):  # along the shore, their fronts to the sea
    house(VC[0] + t * TAN[0], VC[1] + t * TAN[1], 6.0, 4.0, 2.4, math.radians(-73.0), roof)
for (t0, r0), (t1, r1) in (((-9.0, 3.2), (9.0, 3.2)), ((-10.5, -1.5), (-10.5, 3.2)), ((10.5, -1.5), (10.5, 3.2))):
    ax, ay = VC[0] + t0 * TAN[0] + r0 * RAD[0], VC[1] + t0 * TAN[1] + r0 * RAD[1]
    bx, by = VC[0] + t1 * TAN[0] + r1 * RAD[0], VC[1] + t1 * TAN[1] + r1 * RAD[1]
    L, a = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    for k in range(int(L / 1.5)):                                      # the low basalt walls round the yards, stepping with the ground
        t = (k + 0.5) / int(L / 1.5)
        cx, cy = ax + (bx - ax) * t, ay + (by - ay) * t
        K.turned_box('basalt', cx, cy, L / int(L / 1.5) + 0.02, 0.5, g(cx, cy) - 0.3, g(cx, cy) + 0.9, a)

# ------------------------------------------------------------------ shrubs on the flanks and in the crater, people
ROUND = {}


def round_blob(role, x, y, z, r, squat=1.0):
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


placed = 0
for _ in range(6000):
    if placed >= 90:
        break
    x, y = rng.uniform(-45.0, 45.0), rng.uniform(-45.0, 45.0)
    if PL.r(x, y) > PL.reach - 2.0 or g(x, y) < 1.5:
        continue
    th = math.atan2(y - C[1], x - C[0])
    rr = rim(th)[0]
    rc = math.hypot(x - C[0], y - C[1])
    if abs(rc - rr) < 3.0 or rc < rr * 0.6 or (angdiff(th, math.radians(208.0)) < 0.3 and rc > rr) or village(x, y) > cone(x, y):
        continue                                                       # clear of the pinnacles and the stairway
    placed += 1
    r = rng.uniform(0.6, 1.3)
    role = 'shrub' if rng.random() < 0.6 else 'shrubB'
    for k in range(2):
        a = rng.uniform(0, 2 * math.pi)
        px, py = x + 0.45 * r * math.cos(a), y + 0.45 * r * math.sin(a)
        round_blob(role, px, py, g(px, py) + r * 0.35, r * 0.8, 0.7)

STAIR_PEOPLE = []
for (ax, ay), (bx, by), ts in zip(WAY, WAY[1:], ((0.3, 0.7), (0.25, 0.6, 0.9))):
    for t in ts:
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        STAIR_PEOPLE.append((x, y, cone(x, y) + 0.15))
rx, ry = C[0] + (RR - 3.0) * math.cos(STAIR_TOP), C[1] + (RR - 3.0) * math.sin(STAIR_TOP)
K.people(STAIR_PEOPLE + [(rx, ry, cone(rx, ry)), (rx + 1.2, ry - 0.8, cone(rx + 1.2, ry - 0.8)), (VC[0] - 3.25 * TAN[0] + 2.4 * RAD[0], VC[1] - 3.25 * TAN[1] + 2.4 * RAD[1], LAND), (VC[0] + 3.25 * TAN[0] + 2.4 * RAD[0], VC[1] + 3.25 * TAN[1] + 2.4 * RAD[1], LAND)],
         PL.people_scale(1.0), seed=1300)
K.build({'step': M['ssStep'], 'basalt': M['ssBasalt'], 'render': M['ssRender'], 'door': M['ssDoor'], 'glass': M['ssGlass']})
ROUND_MATS = {'shrub': M['ssShrub'], 'shrubB': M['ssShrubB']}
for role, blobs in ROUND.items():
    blob_cloud(f'ss{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('seongsan')
