# The Rice Terraces of the Philippine Cordilleras at Batad (the Banaue Rice Terraces' landmark) in the
# high-quality look (hq.py), on the real ground (Mapzen's terrain tiles in _sources/dem/) with the
# village, its paths and its irrigation channels from OpenStreetMap (osm-plan.json, ODbL), seen from the
# east across the floor of the amphitheatre: the terraces cut along the bowl's own contours, step on
# step up its west and south walls behind their dry-stone walls, each paddy bright with rice, some
# young and pale, a few ripening gold, others flooded and shining with the sky, a grassy bund along
# every lip; the channels carrying water from terrace to terrace; the forest on the steepest and
# highest ground; the village on the terraces of the bowl's north side and its two hamlets to the
# south and west: Ifugao houses on four posts with their rat guards under tall thatched roofs among
# newer houses roofed in painted iron, the chapel by the basketball court; farmers in the paddies and
# people on the paths.
# Run: blender -b --factory-startup -P banaue.py -- banaue-1024.png 1024 banaue.blend [samples]
import os, sys, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from hq import *
import hq
import numpy as np

setup()
rng = random.Random(3916)
S = 0.00622             # metres to the tile's units
TURN = -132.0           # seen from the east, across the bowl's floor to the terraces climbing its west and south walls
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale
PLAN = json.load(open(os.path.join(HERE, 'osm-plan.json'), encoding='utf-8'))
LAT0, LON0 = 16.93472, 121.13472
MID = (170.0, -140.0)   # the tile's middle, metres east and north of (LAT0, LON0)
RISE = 2.4              # one terrace's height
WALL = 0.8              # how far a terrace wall leans back over its height


M['paddy'] = material('ricePaddy', '#6fa834', 0.8, vary='#5f982b', vary_scale=40, bump=0.25, bump_scale=300)
M['young'] = material('youngRice', '#a3cb52', 0.8, vary='#93bf47', vary_scale=40, bump=0.2, bump_scale=300)
M['ripe'] = material('ripeRice', '#c8ae48', 0.8, vary='#b89d3b', vary_scale=40, bump=0.25, bump_scale=300)
M['flooded'] = material('floodedPaddy', '#86a3ad', 0.06, vary='#7895a0', vary_scale=20, coat=0.6, bump=0.02, bump_scale=60)
M['terraceWall'] = cavity(material('terraceWall', '#8b8473', 0.9, vary='#6d6a5b', vary_scale=4, bump=0.5, bump_scale=40), 0.02, 0.5)
M['bund'] = material('paddyBund', '#4f8030', 0.85, vary='#457229', vary_scale=10, bump=0.3, bump_scale=200)
M['forestFloor'] = material('batadForest', '#3c6329', 0.9, vary='#325523', vary_scale=10, bump=0.3, bump_scale=120)
M['yard'] = material('villageYard', '#a6977d', 0.9, vary='#94876f', vary_scale=20, bump=0.2, bump_scale=200)
M['path'] = material('stonePath', '#b8b09d', 0.85, vary='#a19987', vary_scale=30, bump=0.3, bump_scale=200)
M['channel'] = material('channelWater', '#4f8fa8', 0.05, vary='#5c9cb4', vary_scale=4, coat=0.7, bump=0.05, bump_scale=40)
M['strata'] = banded(material('batadStrata', '#7b5d41', 0.9, vary='#6a4f36', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.314 / (1.2 * S), strength=0.5)
M['thatch'] = material('cogonThatch', '#a68a52', 0.95, vary='#8f7444', vary_scale=40, bump=0.5, bump_scale=300)
M['plank'] = material('ifugaoPlank', '#4d3424', 0.7, vary='#41291c', vary_scale=30, bump=0.1, bump_scale=200)
M['ratGuard'] = material('ratGuard', '#6b4c33', 0.6)
M['block'] = cavity(material('hollowBlock', '#d9d3c5', 0.85, vary='#cbc4b4', vary_scale=20, bump=0.08, bump_scale=200), 0.02, 0.5)
M['paint'] = material('housePaint', '#e8d9a8', 0.75, vary='#dccc98', vary_scale=20)
M['chapel'] = material('chapelWhite', '#f1eee6', 0.6, vary='#e6e2d8', vary_scale=20)
M['court'] = material('courtSlab', '#b9b4aa', 0.8, vary='#aca79c', vary_scale=30)
ROOF_PAINTS = [material(name, colour, 0.4, vary=vary, vary_scale=20, metallic=0.4) for name, colour, vary in
               (('giGrey', '#a3a8aa', '#959a9c'), ('giRust', '#8c4d30', '#7c4229'), ('giBlue', '#3f6f98', '#37638a'),
                ('giRed', '#a6412f', '#963a29'), ('giGreen', '#4d7c54', '#43704a'))]


# ------------------------------------------------------------------ the ground, worked out on a one-metre grid
STEP = 1.0
GX0 = -RC - 6.0
NG = int(2 * (RC + 6.0) / STEP) + 1
AX = GX0 + STEP * np.arange(NG)
XX, YY = np.meshgrid(AX, AX)


def inside(poly):
    res = np.zeros(XX.shape, dtype=bool)
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if ay != by:
            res ^= ((ay > YY) != (by > YY)) & (XX < ax + (bx - ax) * (YY - ay) / (by - ay))
    return res


def distance(lines, closed=True):
    d = np.full(XX.shape, 1e6)
    for line in lines:
        ends = line[1:] + line[:1] if closed else line[1:]
        for (ax, ay), (bx, by) in zip(line, ends):
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            if L2 > 1e-9:
                t = np.clip(((XX - ax) * dx + (YY - ay) * dy) / L2, 0.0, 1.0)
                d = np.minimum(d, np.hypot(XX - ax - t * dx, YY - ay - t * dy))
    return d


def blur(a, radius, passes=3):
    """A box blur `radius` cells wide each way, run `passes` times (near enough a Gaussian)."""
    for _ in range(passes):
        for axis in (0, 1):
            padded = np.pad(a, [(radius, radius) if k == axis else (0, 0) for k in range(2)], mode='edge')
            c = np.cumsum(padded, axis=axis)
            c = np.insert(c, 0, 0.0, axis=axis)
            n = a.shape[axis]
            a = (np.take(c, range(2 * radius + 1, n + 2 * radius + 1), axis=axis) - np.take(c, range(0, n), axis=axis)) / (2 * radius + 1)
    return a


def grow(mask, cells):
    out = mask.copy()
    for _ in range(cells):
        nxt = out.copy()
        nxt[1:, :] |= out[:-1, :]
        nxt[:-1, :] |= out[1:, :]
        nxt[:, 1:] |= out[:, :-1]
        nxt[:, :-1] |= out[:, 1:]
        out = nxt
    return out


def at(grid, x, y):
    """The array `grid` read bilinearly at x, y: numbers, or whole arrays of them."""
    fx, fy = (np.asarray(x) - GX0) / STEP, (np.asarray(y) - GX0) / STEP
    i = np.clip(np.floor(fx).astype(int), 0, NG - 2)
    j = np.clip(np.floor(fy).astype(int), 0, NG - 2)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def cell(grid, x, y):
    return grid[min(NG - 1, max(0, round((y - GX0) / STEP)))][min(NG - 1, max(0, round((x - GX0) / STEP)))]


# the real ground: the terrain tiles read on a four-metre grid, drawn out to the one-metre grid and smoothed
elev = elevation('banaue', 15)
COARSE = np.arange(GX0, GX0 + STEP * NG + 4.0, 4.0)
KLAT, KLON = 1.0 / 111320.0, 1.0 / (111320.0 * math.cos(math.radians(LAT0)))
DEMC = np.array([[elev(LAT0 + (y + MID[1]) * KLAT, LON0 + (x + MID[0]) * KLON) for x in COARSE] for y in COARSE])
fi = (AX - GX0) / 4.0
i0 = np.clip(np.floor(fi).astype(int), 0, len(COARSE) - 2)
ti = fi - i0
ROWS = DEMC[:, i0] * (1 - ti) + DEMC[:, i0 + 1] * ti
DEM = blur(ROWS[i0, :] * (1 - ti)[:, None] + ROWS[i0 + 1, :] * ti[:, None], 6)
in_disc = np.hypot(XX, YY) < RC
ZERO = float(DEM[in_disc].min()) - 3 * RISE - 1.0   # the turf: well under the lowest terrace, so the base's edge is cut earth all round
HEIGHT = DEM - ZERO
DY, DX = np.gradient(HEIGHT, STEP)
SLOPE = np.hypot(DX, DY)

BUILDINGS = [b for b in PLAN['buildings'] if b['closed']]
built = np.zeros(XX.shape, dtype=bool)
for b in BUILDINGS:
    built |= inside(b['pts'])
PATHS = [r['pts'] for r in PLAN['roads']]
CHANNELS = [w['pts'] for w in PLAN['waterways']]
COURT = next(g['pts'] for g in PLAN['green'] if g['tags'].get('leisure') == 'pitch')
on_path = distance(PATHS, closed=False) < 0.7
in_channel = distance(CHANNELS, closed=False) < 0.45

# the forest: on the steepest ground and over the highest, its edge wandering; none round the houses
WOBBLE = blur(np.random.default_rng(31).standard_normal(XX.shape), 10)
WOBBLE /= WOBBLE[in_disc].std()
FOREST = ((SLOPE > 0.95 + 0.15 * WOBBLE) | (DEM > 874.0 + 9.0 * WOBBLE)) & ~grow(built, 12)
FOREST = blur(FOREST.astype(float), 3) > 0.5
TERRACED = 1.0 - blur(FOREST.astype(float), 2)     # how far the ground is cut into terraces (none under the forest)

# what the ground is: 0 the paddies, 1 the forest, 2 the village's yards, 3 the paths, 4 the channels, 5 the basketball court
LABEL = np.where(FOREST, 1, np.where(grow(built, 3), 2, 0))
LABEL = np.where(on_path, 3, LABEL)
LABEL = np.where(in_channel & ~FOREST, 4, LABEL)
LABEL = np.where(inside(COURT), 5, LABEL)
L_L, B_L = LABEL.tolist(), built.tolist()


def stepped(h, g):
    """The terraces over ground h metres up with slope g: level at each step, the wall rising at its back."""
    n = np.floor(h / RISE)
    tw = np.clip(WALL * g / RISE, 0.04, 0.45)      # the wall's share of one step's run
    u = np.clip((h / RISE - n - 1.0 + tw) / tw, 0.0, 1.0)
    return (n + u * u * (3.0 - 2.0 * u)) * RISE


def ground(x, y):
    h = at(HEIGHT, x, y)
    return h + at(TERRACED, x, y) * (stepped(h, at(SLOPE, x, y)) - h)


# the paddies: each terrace split into fields where the jittered fifteen-metre cells part, each field its own crop
CELL = 15.0
JITTER = np.random.default_rng(17).uniform(0.15, 0.85, (2, 40, 40))
SITE_X = (np.arange(-20, 20)[:, None] + JITTER[0]) * CELL       # [i + 20, j + 20]: the site of cell (i, j)
SITE_Y = (np.arange(-20, 20)[None, :] + JITTER[1]) * CELL
KIND_SHARES = ((3, 0.2), (1, 0.32), (2, 0.36), (0, 1.0))     # flooded, young, ripening, growing


def field_kind(n, x, y):
    """Each point's crop: the kind its terrace n and its nearest site give it."""
    i0_, j0_ = np.floor(x / CELL).astype(int), np.floor(y / CELL).astype(int)
    best, bi, bj = np.full(x.shape, 1e18), np.zeros(x.shape, dtype=np.int64), np.zeros(x.shape, dtype=np.int64)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = np.clip(i0_ + di, -20, 19), np.clip(j0_ + dj, -20, 19)
            d = (x - SITE_X[i + 20, j + 20]) ** 2 + (y - SITE_Y[i + 20, j + 20]) ** 2
            closer = d < best
            best, bi, bj = np.where(closer, d, best), np.where(closer, i, bi), np.where(closer, j, bj)
    v = ((n.astype(np.int64) * 73856093) ^ (bi * 19349663) ^ (bj * 83492791)) % 1000 / 1000.0
    return np.select([v < top for _, top in KIND_SHARES], [k for k, _ in KIND_SHARES])


def materials_of(nz, x, y):
    """Each face's material from where it is (metres) and how level it is."""
    label = LABEL[np.clip(np.round((y - GX0) / STEP).astype(int), 0, NG - 1), np.clip(np.round((x - GX0) / STEP).astype(int), 0, NG - 1)]
    h = at(HEIGHT, x, y)
    n = np.floor(h / RISE)
    lip = h / RISE - n < 0.7 * at(SLOPE, x, y) / RISE       # the bund along a terrace's lip
    return np.select([label == 1, nz < 0.75, label == 4, label == 3, label == 2, label == 5, lip], [6, 4, 9, 8, 7, 10, 5], default=field_kind(n, x, y))


def polar_ground(name, mats, rings, segs):
    """hq's terrain() worked out over whole arrays at once: the middle, then `rings` rings of `segs`
    points out to the base's edge, each face's material from materials_of()."""
    radius = PLINTH_R * 0.995 * np.arange(1, rings + 1) / rings
    ang = 2 * np.pi * np.arange(segs) / segs
    x = np.concatenate(([0.0], (radius[:, None] * np.cos(ang)).ravel()))
    y = np.concatenate(([0.0], (radius[:, None] * np.sin(ang)).ravel()))
    verts = np.stack([x, y, G + ground(x / S, y / S) * S], axis=-1)
    idx = 1 + np.arange(rings * segs).reshape(rings, segs)
    nxt = np.roll(idx, -1, axis=1)
    fans = np.stack([np.zeros(segs, dtype=int), idx[0], nxt[0]], axis=-1)
    quads = np.stack([idx[:-1], idx[1:], nxt[1:], nxt[:-1]], axis=-1).reshape(-1, 4)
    centres = np.concatenate([verts[fans].mean(axis=1), verts[quads].mean(axis=1)])
    normals = np.concatenate([np.cross(verts[fans[:, 1]] - verts[fans[:, 0]], verts[fans[:, 2]] - verts[fans[:, 0]]),
                              np.cross(verts[quads[:, 2]] - verts[quads[:, 0]], verts[quads[:, 3]] - verts[quads[:, 1]])])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], fans.tolist() + quads.tolist())
    me.polygons.foreach_set('material_index', materials_of(np.abs(normals[:, 2]) / np.linalg.norm(normals, axis=1), centres[:, 0] / S, centres[:, 1] / S).astype(np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    hq.COL.objects.link(ob)
    hq.GROUND.append(ob.name)
    hq.TERRAINS.append(ob.name)
    return ob


SEGS = 2000
land = polar_ground('ground', [M['paddy'], M['young'], M['ripe'], M['flooded'], M['terraceWall'], M['bund'], M['forestFloor'], M['yard'], M['path'], M['channel'], M['court']],
                    420, SEGS)
RIM = PLINTH_R * 0.995
rim_a = 2 * np.pi * np.arange(SEGS + 1) / SEGS
rim_x, rim_y = RIM * np.cos(rim_a), RIM * np.sin(rim_a)
ring = list(zip(rim_x, rim_y, np.maximum(0.0, ground(rim_x / S, rim_y / S) * S)))
bm = bmesh.new()
for (x0, y0, h0), (x1, y1, h1) in zip(ring, ring[1:]):
    if h0 > 0.0005 or h1 > 0.0005:
        bm.faces.new((bm.verts.new((x0, y0, G)), bm.verts.new((x1, y1, G)), bm.verts.new((x1, y1, G + h1)), bm.verts.new((x0, y0, G + h0))))
rim_cut = finish('rimCut', bm, M['strata'], smooth_sides=False)

BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def in_tile(x, y, pad=0.0):
    return math.hypot(x, y) < RC - pad


MESHES = {}         # material name: (bmesh, material), for everything built of one stuff


def mesh_for(mat):
    if mat.name not in MESHES:
        MESHES[mat.name] = (bmesh.new(), mat)
    return MESHES[mat.name][0]


def prism(bm_, pts, z0, z1):
    add_prism(bm_, [bm_.verts.new(P(x, y, z0)) for x, y in pts], [bm_.verts.new(P(x, y, z1)) for x, y in pts])


def frame_of(pts):
    """The outline's long axis: its angle and its extent (u0, u1, v0, v1) along it and across it."""
    best = None
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.8:
            continue
        a = math.atan2(by - ay, bx - ax)
        c, s_ = math.cos(a), math.sin(a)
        us = [x * c + y * s_ for x, y in pts]
        vs = [-x * s_ + y * c for x, y in pts]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]:
            best = (area, a, min(us), max(us), min(vs), max(vs))
    _, a, u0, u1, v0, v1 = best
    if u1 - u0 < v1 - v0:
        a, u0, u1, v0, v1 = a + math.pi / 2, v0, v1, -u1, -u0
    return a, (u0, u1, v0, v1)


class Frame:
    """A building's own frame: u along its ridge, v across, about its middle."""

    def __init__(self, angle, cx, cy):
        self.a, self.cx, self.cy = angle, cx, cy
        self.c, self.s = math.cos(angle), math.sin(angle)

    def at(self, u, v):
        return (self.cx + u * self.c - v * self.s, self.cy + u * self.s + v * self.c)


def frame_box(pts):
    a, (u0, u1, v0, v1) = frame_of(pts)
    c, s_ = math.cos(a), math.sin(a)
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    return Frame(a, um * c - vm * s_, um * s_ + vm * c), (u1 - u0) / 2, (v1 - v0) / 2


def box(mat, f, u0, u1, v0, v1, z0, z1):
    prism(mesh_for(mat), [f.at(u0, v0), f.at(u1, v0), f.at(u1, v1), f.at(u0, v1)], z0, z1)


def post(mat, x, y, z0, z1, r):
    bmesh.ops.create_cone(mesh_for(mat), cap_ends=True, segments=8, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))


def lowest(f, A, B):
    return min(ground(*f.at(u, v)) for u in (-A, 0.0, A) for v in (-B, 0.0, B))


def highest(f, A, B):
    return max(ground(*f.at(u, v)) for u in (-A, 0.0, A) for v in (-B, 0.0, B))


def hip_roof(mat, f, A, B, ridge, z0, h, thick):
    """A solid roof: its eaves +-A by +-B at z0, `thick` metres deep, rising h to a ridge +-ridge long
    (0 a pyramid; A a gable roof)."""
    bm_ = mesh_for(mat)
    top = [bm_.verts.new(P(*f.at(u, v), z0)) for u, v in ((-A, -B), (A, -B), (A, B), (-A, B))]
    low = [bm_.verts.new(P(*f.at(u, v), z0 - thick)) for u, v in ((-A, -B), (A, -B), (A, B), (-A, B))]
    r0, r1 = bm_.verts.new(P(*f.at(-ridge, 0.0), z0 + h)), bm_.verts.new(P(*f.at(ridge, 0.0), z0 + h))
    bm_.faces.new((top[0], top[1], r1, r0))
    bm_.faces.new((top[2], top[3], r0, r1))
    bm_.faces.new((top[1], top[2], r1))
    bm_.faces.new((top[3], top[0], r0))
    for k in range(4):
        bm_.faces.new((low[k], low[(k + 1) % 4], top[(k + 1) % 4], top[k]))
    bm_.faces.new(low[::-1])


def fits_tile(f, A, B):
    return all(in_tile(*f.at(su * A, sv * B), -0.5) for su in (-1, 1) for sv in (-1, 1))


# ------------------------------------------------------------------ the village: Ifugao houses, newer houses roofed in painted iron, the chapel
def ifugao_house(f, a, b):
    """An Ifugao house: a one-room box on four posts, each with its round rat guard, under a tall
    pyramid of thatch hanging low over the walls."""
    g0, g1 = lowest(f, a, b), highest(f, a, b)
    floor = g1 + 1.8
    for su in (-1, 1):
        for sv in (-1, 1):
            x, y = f.at(su * (a - 0.35), sv * (b - 0.35))
            post(M['plank'], x, y, g0 - 0.3, floor, 0.16)
            post(M['ratGuard'], x, y, g1 + 1.15, g1 + 1.25, 0.42)
    box(M['plank'], f, -a, a, -b, b, floor - 0.3, floor)
    box(M['plank'], f, -a + 0.15, a - 0.15, -b + 0.15, b - 0.15, floor, floor + 1.4)
    hip_roof(M['thatch'], f, a + 0.9, b + 0.9, max(0.1, a - b) * 0.5, floor + 1.1, 3.6, 0.35)


def iron_house(f, A, B):
    """A newer house of hollow block or planks, one or two storeys, its windows on the long sides, under
    a low hipped roof of painted iron."""
    g0, g1 = lowest(f, A, B), highest(f, A, B)
    base = g1 + 0.3
    storeys = 2 if A * B > 30.0 and rng.random() < 0.5 else 1
    top = base + 2.8 * storeys
    box(M['terraceWall'], f, -A, A, -B, B, g0 - 0.5, base)
    box(rng.choice((M['block'], M['block'], M['paint'], M['plank'])), f, -A, A, -B, B, base, top)
    for k in range(storeys):
        for u in np.arange(-A + 1.4, A - 0.9, 2.6):
            for side in (-1, 1):
                box(M['window'], f, u - 0.5, u + 0.5, side * B - 0.05, side * B + 0.05, base + 0.9 + 2.8 * k, base + 2.0 + 2.8 * k)
    hip_roof(rng.choice(ROOF_PAINTS), f, A + 0.5, B + 0.5, max(0.1, A - B), top, (B + 0.5) * 0.45, 0.15)


def chapel(f, A, B):
    """The chapel: white walls under a red iron gable roof, a cross on its front."""
    g0, g1 = lowest(f, A, B), highest(f, A, B)
    base = g1 + 0.3
    box(M['terraceWall'], f, -A, A, -B, B, g0 - 0.5, base)
    box(M['chapel'], f, -A, A, -B, B, base, base + 4.0)
    for u in np.arange(-A + 1.5, A - 1.0, 2.5):
        for side in (-1, 1):
            box(M['window'], f, u - 0.35, u + 0.35, side * B - 0.05, side * B + 0.05, base + 1.4, base + 3.2)
    hip_roof(ROOF_PAINTS[3], f, A + 0.4, B + 0.6, A + 0.4, base + 4.0, B * 0.7, 0.15)
    x, y = f.at(A + 0.45, 0.0)
    box(M['white'], Frame(f.a, x, y), -0.08, 0.08, -0.08, 0.08, base + 4.0 + B * 0.7 - 0.6, base + 4.0 + B * 0.7 + 1.3)
    box(M['white'], Frame(f.a, x, y), -0.08, 0.08, -0.55, 0.55, base + 4.0 + B * 0.7 + 0.6, base + 4.0 + B * 0.7 + 0.8)


HOUSES = 0
for b in BUILDINGS:
    f, A, B = frame_box(b['pts'])
    if not fits_tile(f, A + 1.4, B + 1.4):
        continue
    if b['tags'].get('building') == 'chapel':
        chapel(f, A, B)
    elif A * B < 9.0 or (A * B < 14.0 and rng.random() < 0.55):
        ifugao_house(f, min(A, 2.4), min(B, 2.2))
    else:
        iron_house(f, A, B)
    HOUSES += 1
fc, ac, bc = frame_box(COURT)
for side in (-1, 1):                    # the basketball court's two hoops
    x, y = fc.at(side * (ac - 0.4), 0.0)
    gz = ground(x, y)
    post(M['steel'], x, y, gz, gz + 3.6, 0.07)
    box(M['white'], fc, side * (ac - 0.6) - 0.05, side * (ac - 0.6) + 0.05, -0.9, 0.9, gz + 2.9, gz + 3.95)
print('HOUSES', HOUSES)

for name, (bm_, mat) in MESHES.items():
    finish(f'built_{name}', bm_, mat, smooth_sides=False)


# ------------------------------------------------------------------ the forest, and a few trees by the houses
BUILT_NEAR = grow(built, 4).tolist()
TREES = []
NEAR_GRID = {}          # 5-metre squares: the trees in each, to keep them apart quickly
CROWNS, LIGHT_CROWNS, TRUNKS = [], [], bmesh.new()


def spaced(x, y, gap):
    i, j = int(x // 5.0), int(y // 5.0)
    return not any(math.dist((x, y), q) < gap for di in (-1, 0, 1) for dj in (-1, 0, 1) for q in NEAR_GRID.get((i + di, j + dj), ()))


def broadleaf(x, y, h, crowns):
    z0 = ground(x, y) - 0.3
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=6, radius1=0.3 * S, radius2=0.18 * S, depth=h * 0.6 * S, matrix=Matrix.Translation(P(x, y, z0 + h * 0.3)))
    r = h * rng.uniform(0.24, 0.32)
    for k in range(4):
        a = 2 * math.pi * k / 4 + rng.random()
        crowns.append((P(x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45, z0 + h * rng.uniform(0.6, 0.74)), r * rng.uniform(0.6, 0.8) * S, 0.85))
    crowns.append((P(x, y, z0 + h * 0.85), r * 0.7 * S, 0.85))
    TREES.append((x, y))
    NEAR_GRID.setdefault((int(x // 5.0), int(y // 5.0)), []).append((x, y))


tries = 0
while tries < 60000:
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not in_tile(x, y, 6.0) or cell(L_L, x, y) != 1 or not spaced(x, y, 5.0):
        continue
    broadleaf(x, y, rng.uniform(9.0, 15.0), CROWNS if rng.random() < 0.7 else LIGHT_CROWNS)
FOREST_TREES = len(TREES)
tries = 0
while len(TREES) < FOREST_TREES + 14 and tries < 20000:     # a few fruit trees in the village's yards, clear of the houses
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not in_tile(x, y, 6.0) or cell(L_L, x, y) != 2 or cell(BUILT_NEAR, x, y) or not spaced(x, y, 14.0):
        continue
    broadleaf(x, y, rng.uniform(5.0, 7.0), LIGHT_CROWNS)
print('TREES', len(TREES), 'with the forest on', round(float(FOREST[in_disc].mean()) * 100), '% of the ground; the ground rises', round(float(HEIGHT[in_disc].max())), 'm')
blob_cloud('crowns', M['leafDark'], CROWNS)
blob_cloud('lightCrowns', M['leaf'], LIGHT_CROWNS)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)


# ------------------------------------------------------------------ farmers in the paddies, people on the paths and in the village
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
PEOPLE = []


def someone(x, y, z):
    person(f'p{len(PEOPLE)}', x * S, y * S, rng.random() * 6.28, SHIRTS[len(PEOPLE) % 5], scale=PS, z=G + z * S)
    PEOPLE.append((x, y))


tries = 0
while len(PEOPLE) < 60 and tries < 40000:
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not in_tile(x, y, 4.0) or cell(L_L, x, y) not in (0, 2, 3) or cell(B_L, x, y) or any(math.dist((x, y), q) < 8.0 for q in PEOPLE):
        continue
    h = at(HEIGHT, x, y)
    if cell(L_L, x, y) == 0 and (h / RISE - math.floor(h / RISE) > 0.6 or rng.random() < 0.5):
        continue                        # farmers stand well out on their terraces, not at the walls' feet
    someone(x, y, ground(x, y))
print('PEOPLE', len(PEOPLE))

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, rim_cut] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('banaue')
