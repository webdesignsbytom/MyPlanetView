# Mystras in the high-quality look (hq.py), laid out in metres from OpenStreetMap (osm-plan.json: the
# churches', the palace's and the castle's outlines, the walls and the paths, ODbL) on the real ground
# (Mapzen's terrain tiles in _sources/dem/), seen from the north-east up the hill of the Byzantine
# city: the Frankish castle on the summit, its walls and towers stepping with the rock round the round
# keep; the Palace of the Despots, its long throne-room wing in rows of arched windows under a tiled
# roof; the upper town's wall; the churches in their stone and brick, cross-roofed in red tiles, their
# domes on tall drums: the Pantanassa with its five domes and its bell tower, Agia Sophia, Agios
# Nikolaos and the Peribleptos on the slope, the Metropolis, the Hodegetria with its five domes, Agioi
# Theodoroi's great dome and the Evangelistria below; the roofless shells of the houses climbing
# between them; cypresses by the churches, olives on the lower slopes and the plain, maquis and rock
# above; visitors on the paths.
# Run: blender -b --factory-startup -P mystras.py -- mystras-1024.png 1024 mystras.blend [samples]
import os, sys, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from hq import *
import hq
import numpy as np

setup()
rng = random.Random(1249)
RC = 350.0              # the tile's radius in metres
S = PLINTH_R * 0.995 / RC
TURN = -182.0           # seen from the north-east, up the town's slope to the castle on the summit
PS = 1.7 * S / 0.077    # a person's scale
EXAG = 1.35             # the hill's heights stretched, so the castle stands up over the town as it does seen from below
PLAN = json.load(open(os.path.join(HERE, 'osm-plan.json'), encoding='utf-8'))
LAT0, LON0 = 37.0755, 22.3670
MID = (110.0, -190.0)                       # the tile's middle, metres east and north of LAT0, LON0


M['dryGrass'] = material('mysGrass', '#a09c68', 0.9, vary='#8f8b5b', vary_scale=40, bump=0.4, bump_scale=200)
M['maquisGround'] = material('maquisGround', '#807e49', 0.9, vary='#716f40', vary_scale=40, bump=0.4, bump_scale=200)
M['path'] = material('mysPath', '#bfac8d', 0.9, vary='#b09d7f', vary_scale=40, bump=0.3, bump_scale=300)
M['flags'] = material('mysFlags', '#b9ae9b', 0.85, vary='#aa9f8c', vary_scale=40, bump=0.2, bump_scale=300)
M['soil'] = material('oliveSoil', '#b59d72', 0.9, vary='#a68e64', vary_scale=30, bump=0.3, bump_scale=200)
M['rock'] = cavity(material('mysRock', '#8c8172', 0.9, vary='#7a7063', vary_scale=24, bump=0.8, bump_scale=120), 0.02, 0.45)
M['asphalt'] = material('mysRoad', '#6f6c68', 0.8, vary='#65625e', vary_scale=40)
M['strata'] = banded(material('mysStrata', '#9a8b76', 0.9, vary='#857763', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.628 / (4.0 * EXAG * S), strength=0.6)
M['byzStone'] = cavity(material('byzantineStone', '#c4a582', 0.85, vary='#ae7c5a', vary_scale=60, bump=0.2, bump_scale=300), 0.02, 0.5)
M['tiles'] = banded(material('byzTiles', '#b65a3c', 0.7, vary='#a34e33', vary_scale=20), 'Z', 0.628 / (0.5 * S), strength=0.3)
M['palace'] = cavity(material('palaceStone', '#cbb594', 0.85, vary='#b9a281', vary_scale=40, bump=0.2, bump_scale=300), 0.02, 0.5)
M['castle'] = cavity(material('castleStone', '#a59c8b', 0.9, vary='#938a79', vary_scale=40, bump=0.5, bump_scale=200), 0.02, 0.45)
M['ruin'] = cavity(material('ruinStone', '#b3a58d', 0.9, vary='#a2947c', vary_scale=40, bump=0.4, bump_scale=200), 0.02, 0.5)
M['dark'] = material('mysOpening', '#2f2a25', 0.6)
M['olive'] = material('mysOlive', '#7d8a63', 0.85, vary='#6f7c57', vary_scale=14, bump=0.4, bump_scale=90)
M['cypress'] = material('mysCypress', '#365430', 0.85, vary='#2f4a2a', vary_scale=14, bump=0.4, bump_scale=90)
M['pine'] = material('mysPine', '#4a6a37', 0.85, vary='#405d30', vary_scale=14, bump=0.4, bump_scale=90)
M['maquis'] = material('maquisShrub', '#5e6c3a', 0.85, vary='#536033', vary_scale=14, bump=0.4, bump_scale=90)


# ------------------------------------------------------------------ the ground, worked out on a one-metre grid
STEP = 1.0
GX0 = -RC - 6.0
NG = int(2 * (RC + 6.0) / STEP) + 1
AX = GX0 + STEP * np.arange(NG)
XX, YY = np.meshgrid(AX, AX)


def filled(polys):
    """The grid's cells inside the outlines (each closed back to its start; even-odd), a row at a time."""
    ends = np.array([(ax, ay, bx, by) for poly in polys for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1])])
    ax, ay, bx, by = ends.T
    res = np.zeros(XX.shape, dtype=bool)
    for j, y in enumerate(AX):
        cut = (ay > y) != (by > y)
        xs = np.sort(ax[cut] + (bx[cut] - ax[cut]) * (y - ay[cut]) / (by[cut] - ay[cut]))
        res[j] = np.searchsorted(xs, AX) % 2 == 1
    return res


def distance(lines):
    d = np.full(XX.shape, 1e6)
    for line in lines:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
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


def unit_noise(seed, radius):
    """Smooth noise over the grid, blobs about `radius` cells across, scaled to a spread of one."""
    n = blur(np.random.default_rng(seed).standard_normal(XX.shape), radius)
    return n / n.std()


def at(grid, x, y):
    """The array `grid` read bilinearly at x, y: numbers, or whole arrays of them."""
    fx, fy = (np.asarray(x) - GX0) / STEP, (np.asarray(y) - GX0) / STEP
    i = np.clip(np.floor(fx).astype(int), 0, NG - 2)
    j = np.clip(np.floor(fy).astype(int), 0, NG - 2)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def cell(grid, x, y):
    return grid[min(NG - 1, max(0, round((y - GX0) / STEP)))][min(NG - 1, max(0, round((x - GX0) / STEP)))]


def cleaned(raw):
    out = []
    for p in raw:
        if not out or math.dist(out[-1], p) > 0.3:
            out.append(tuple(p))
    if len(out) > 2 and math.dist(out[0], out[-1]) < 0.3:
        out.pop()
    return out


def middle(pts):
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def signed_area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def path_length(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


# the real ground: the terrain tiles read on a four-metre grid, drawn out to the one-metre grid and smoothed
elev = elevation('mys', 15)
COARSE = np.arange(GX0, GX0 + STEP * NG + 4.0, 4.0)
KLAT, KLON = 1.0 / 111320.0, 1.0 / (111320.0 * math.cos(math.radians(LAT0)))
DEMC = np.array([[elev(LAT0 + (y + MID[1]) * KLAT, LON0 + (x + MID[0]) * KLON) for x in COARSE] for y in COARSE])
fi = (AX - GX0) / 4.0
i0 = np.clip(np.floor(fi).astype(int), 0, len(COARSE) - 2)
ti = fi - i0
ROWS = DEMC[:, i0] * (1 - ti) + DEMC[:, i0 + 1] * ti
DEM = blur(ROWS[i0, :] * (1 - ti)[:, None] + ROWS[i0 + 1, :] * ti[:, None], 3)
in_disc = np.hypot(XX, YY) < RC
ZERO = float(DEM[in_disc].min()) - 4.0         # under the plain's lowest point, so the base's edge is cut earth all round
HEIGHT = (DEM - ZERO) * EXAG
DY, DX = np.gradient(HEIGHT, STEP)
SLOPE = np.hypot(DX, DY) / EXAG              # the real ground's slope
# the steep faces broken into crags a few metres high, which the terrain tiles are too coarse to hold
STEEP = np.clip((SLOPE - 0.55) / 0.45, 0.0, 1.0)
CRAGS = np.clip(1.0 - np.abs(unit_noise(21, 3)), 0.0, 1.0) ** 2 * 3.5
HEIGHT = HEIGHT + STEEP * (CRAGS - float(CRAGS.mean())) * EXAG
OUTCROP = unit_noise(9, 4) > -0.1             # where a steep face is bare rock; elsewhere maquis holds it

BUILDINGS = [{'pts': cleaned(b['pts']), 'tags': b['tags']} for b in PLAN['buildings'] if len(b['pts']) > 3]
built = filled([b['pts'] for b in BUILDINGS])
WALLS = [cleaned(w['pts']) for w in PLAN['walls'] if len(w['pts']) > 1]
ROAD = [cleaned(r['pts']) for r in PLAN['roads'] if r['tags'].get('highway') in ('secondary', 'tertiary', 'unclassified', 'residential')]
TRACK = [cleaned(r['pts']) for r in PLAN['roads'] if r['tags'].get('highway') == 'service']
PATHS = [cleaned(r['pts']) for r in PLAN['roads'] if r['tags'].get('highway') in ('footway', 'path', 'steps', 'pedestrian', 'track')]
TO_ROAD, TO_TRACK, TO_PATH, TO_WALL = distance(ROAD), distance(TRACK), distance(PATHS), distance(WALLS)
TO_CLIFF = distance([cleaned(c['pts']) for c in PLAN['cliffs']])
COURT = filled([cleaned(g['pts']) for g in PLAN['green'] if g['tags'].get('amenity') == 'place_of_worship'])
PARKING = filled([cleaned(g['pts']) for g in PLAN['green'] if g['tags'].get('amenity') == 'parking'])
CASTLE = cleaned(next(b['pts'] for b in BUILDINGS if b['tags'].get('historic') == 'castle'))
IN_CASTLE = filled([CASTLE])

# what the ground is: 0 dry grass, 1 an earth path, 2 a churchyard's flagstones, 3 the maquis's darker
# ground, 4 the olive groves' soil on the plain, 5 rock (steep or broken ground), 6 the road and car parks
PLAIN = DEM < 352.0
MAQUIS = (unit_noise(3, 14) > 0.25) & (DEM > 425.0) & ~IN_CASTLE
ROCKY = ((SLOPE > 1.0) & OUTCROP) | (TO_CLIFF < 8.0) | ((DEM > 520.0) & (unit_noise(5, 4) > 1.1))
LABEL = np.where(PLAIN, 4, 0)
LABEL = np.where(MAQUIS, 3, LABEL)
LABEL = np.where(ROCKY, 5, LABEL)
LABEL = np.where(COURT, 2, LABEL)
LABEL = np.where((TO_PATH < 1.1) | (TO_TRACK < 2.0), 1, LABEL)
LABEL = np.where((TO_ROAD < 3.2) | PARKING, 6, LABEL)
L_L, B_L = LABEL.tolist(), built.tolist()


def ground(x, y):
    return at(HEIGHT, x, y)


def materials_of(nz, x, y):
    j, i = np.clip(np.round((y - GX0) / STEP).astype(int), 0, NG - 1), np.clip(np.round((x - GX0) / STEP).astype(int), 0, NG - 1)
    label = LABEL[j, i]
    steep = (nz < 0.6) & (label != 6) & (label != 1)
    return np.where(steep, np.where(OUTCROP[j, i], 5, 3), label)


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


SEGS = 1800
land = polar_ground('ground', [M['dryGrass'], M['path'], M['flags'], M['maquisGround'], M['soil'], M['rock'], M['asphalt']], 340, SEGS)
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


# ------------------------------------------------------------------ building helpers
class Frame:
    """A building's own frame: u along its long side, v across, about its middle."""

    def __init__(self, angle, cx, cy):
        self.a, self.cx, self.cy = angle, cx, cy
        self.c, self.s = math.cos(angle), math.sin(angle)

    def at(self, u, v):
        return (self.cx + u * self.c - v * self.s, self.cy + u * self.s + v * self.c)


def turned(f):
    """The same frame a quarter turn on: its u is f's v, its v is f's -u."""
    return Frame(f.a + math.pi / 2, f.cx, f.cy)


def frame_box(pts):
    """The outline's smallest box: its frame (u along the long side) and half its length and width."""
    best = None
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if math.hypot(bx - ax, by - ay) < 0.8:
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
    c, s_ = math.cos(a), math.sin(a)
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    return Frame(a, um * c - vm * s_, um * s_ + vm * c), (u1 - u0) / 2, (v1 - v0) / 2


def east_frame(pts):
    """The outline's box turned so that +u runs as near east as it can: where a church's apse is."""
    f, A, B = frame_box(pts)
    k = max(range(4), key=lambda q: math.cos(f.a + q * math.pi / 2))
    half = (A, B) if k % 2 == 0 else (B, A)
    return Frame(f.a + k * math.pi / 2, f.cx, f.cy), half[0], half[1]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def in_tile(x, y, pad=0.0):
    return math.hypot(x, y) < RC - pad


MESHES = {}         # material name: (bmesh, material), for everything built of one stuff


def mesh_for(mat):
    if mat.name not in MESHES:
        MESHES[mat.name] = (bmesh.new(), mat)
    return MESHES[mat.name][0]


def prism(mat, pts, z0, z1):
    bm_ = mesh_for(mat)
    add_prism(bm_, [bm_.verts.new(P(x, y, z0)) for x, y in pts], [bm_.verts.new(P(x, y, z1)) for x, y in pts])


def box(mat, f, u0, u1, v0, v1, z0, z1):
    prism(mat, [f.at(u0, v0), f.at(u1, v0), f.at(u1, v1), f.at(u0, v1)], z0, z1)


def post(mat, x, y, z0, z1, r, segs=10):
    bmesh.ops.create_cone(mesh_for(mat), cap_ends=True, segments=segs, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))


def dome(mat, x, y, z, r, squash=1.0):
    """A dome of radius r on a drum top at z (its lower half sunk in the drum)."""
    bmesh.ops.create_uvsphere(mesh_for(mat), u_segments=24, v_segments=12, radius=r * S,
                              matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Scale(squash, 4, (0, 0, 1)))


def lowest(pts):
    return float(min(ground(x, y) for x, y in pts + [middle(pts)]))


def highest(pts):
    return float(max(ground(x, y) for x, y in pts + [middle(pts)]))


def ccw(pts):
    return pts if signed_area(pts) > 0 else pts[::-1]


def edges_of(pts):
    """Each side of a counter-clockwise outline: its ends, length, and the outward normal."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(bx - ax, by - ay)
        if L > 0.5:
            yield (ax, ay), (bx, by), L, ((by - ay) / L, -(bx - ax) / L)


def roof_slab(mat, pts, z):
    """A flat roof: the outline as one face at z, a hair over the walls' top."""
    bm_ = mesh_for(mat)
    bm_.faces.new([bm_.verts.new(P(x, y, z)) for x, y in pts])


def octagon(x, y, r):
    return [(x + r * math.cos(k * math.pi / 4), y + r * math.sin(k * math.pi / 4)) for k in range(8)]


def cross(x, y, z, h=1.6):
    post(M['iron'], x, y, z, z + h, 0.07, segs=6)
    box(M['iron'], Frame(0.0, x, y), -0.4, 0.4, -0.06, 0.06, z + h * 0.62, z + h * 0.72)


def pitched(wall, roof, f, u0, u1, v0, v1, z, rise, over=0.35):
    """A pitched roof with its ridge along u: the gables' triangles in `wall`, the two slopes in
    `roof`, running over the eaves and the gables by `over`."""
    vm = (v0 + v1) / 2
    bm_ = mesh_for(wall)
    tri = ((v0, 0.0), (v1, 0.0), (vm, rise))
    add_prism(bm_, [bm_.verts.new(P(*f.at(u0, v), z + h)) for v, h in tri], [bm_.verts.new(P(*f.at(u1, v), z + h)) for v, h in tri])
    k = rise / (vm - v0)
    bm_ = mesh_for(roof)
    for eave in (v0 - over, v1 + over):
        ze = z - over * k
        quad = [(u0 - over, eave, ze), (u1 + over, eave, ze), (u1 + over, vm, z + rise), (u0 - over, vm, z + rise)]
        add_prism(bm_, [bm_.verts.new(P(*f.at(u, v), h + 0.02)) for u, v, h in quad], [bm_.verts.new(P(*f.at(u, v), h + 0.25)) for u, v, h in quad])


def windows_on(pts, rows):
    """Dark openings along every side of an outline: rows of (bottom, top, width, spacing)."""
    for (ax, ay), (bx, by), L, (nx, ny) in edges_of(pts):
        for z0, z1, w, spacing in rows:
            n = int(L / spacing)
            for k in range(n):
                t = (k + 0.5) * L / n
                f = Frame(math.atan2(-nx, ny), ax + (bx - ax) * t / L, ay + (by - ay) * t / L)       # v out of the wall
                box(M['dark'], f, -w / 2, w / 2, -0.15, 0.06, z0, z1)


# ------------------------------------------------------------------ the churches: stone and brick, cross-roofed in tiles, domed
def drum(x, y, z, r, h):
    """A Byzantine drum, octagonal, an arched window dark in each face, its tiled dome low over it and
    a cross on top."""
    prism(M['byzStone'], octagon(x, y, r), z, z + h)
    ri = r * math.cos(math.pi / 8)
    for k in range(8):
        fw = Frame((k + 0.5) * math.pi / 4 - math.pi / 2, x, y)        # u along the face, v out of it
        box(M['dark'], fw, -r * 0.17, r * 0.17, ri - 0.2, ri + 0.08, z + h * 0.3, z + h * 0.85)
    prism(M['tiles'], octagon(x, y, r * 1.06), z + h, z + h + 0.3)
    dome(M['tiles'], x, y, z + h + 0.3, r * 0.9, 0.62)
    cross(x, y, z + h + 0.3 + r * 0.9 * 0.62 - 0.1)


def apse(f, A, B, base, top):
    """The semicircular apse on the church's east end, under a half-cone of tiles."""
    ra = B * 0.45
    arc = np.linspace(-math.pi / 2, math.pi / 2, 9)
    pts = [f.at(A - 0.3 + ra * math.cos(t), ra * math.sin(t)) for t in arc]
    prism(M['byzStone'], pts, lowest(pts) - 1.0, top - 1.0)
    box(M['dark'], f, A - 0.3 + ra - 0.2, A - 0.3 + ra + 0.08, -0.35, 0.35, base + 2.0, base + 4.6)
    bm_ = mesh_for(M['tiles'])
    apex = bm_.verts.new(P(*f.at(A - 0.3, 0.0), top + 0.5))
    rim = [bm_.verts.new(P(*f.at(A - 0.3 + (ra + 0.35) * math.cos(t), (ra + 0.35) * math.sin(t)), top - 1.2)) for t in arc]
    for a_, b_ in zip(rim, rim[1:]):
        bm_.faces.new((apex, a_, b_))


def church(pts, height, domes, dome_scale=0.32):
    """A cross-in-square church: its walls with their tall windows, the roofs crossing over it in tiles,
    the apse to the east, a dome on a tall drum over the crossing (and four smaller ones round it if
    `domes` is 5)."""
    pts = ccw(pts)
    f, A, B = east_frame(pts)
    base = highest(pts) + 0.2
    top = base + height
    prism(M['byzStone'], pts, lowest(pts) - 1.0, top)
    roof_slab(M['tiles'], pts, top + 0.02)
    windows_on(pts, [(base + height * 0.35, base + height * 0.78, 0.6, 4.5)])
    rise = min(A, B) * 0.42
    pitched(M['byzStone'], M['tiles'], f, -A, A, -B * 0.42, B * 0.42, top, rise)
    pitched(M['byzStone'], M['tiles'], turned(f), -B, B, -A * 0.3, A * 0.3, top, rise)
    apse(f, A, B, base, top)
    r = min(A, B) * dome_scale
    if domes == 5:
        for su in (-1, 1):
            for sv in (-1, 1):
                drum(*f.at(su * A * 0.45, sv * B * 0.55), top, r * 0.6, r * 1.0 + rise * 0.35)
    if domes:
        box(M['byzStone'], f, -r * 1.08, r * 1.08, -r * 1.08, r * 1.08, top, top + rise)     # the drum's square base, over the roofs
        drum(*f.at(0.0, 0.0), top + rise, r, r * 1.5)
    return f, A, B, base


def bell_tower(f, u, v, w, base, h):
    """A square bell tower w wide, two storeys of arches dark at its top, its tiled pyramid roof."""
    box(M['byzStone'], f, u - w / 2, u + w / 2, v - w / 2, v + w / 2, base - 1.0, base + h)
    for z0 in (base + h - 7.4, base + h - 3.6):
        for s in (-1, 1):
            box(M['dark'], f, u - w * 0.22, u + w * 0.22, v + s * w / 2 - 0.15, v + s * w / 2 + 0.06, z0, z0 + 2.6)
            box(M['dark'], f, u + s * w / 2 - 0.15, u + s * w / 2 + 0.06, v - w * 0.22, v + w * 0.22, z0, z0 + 2.6)
    x, y = f.at(u, v)
    pyramid('belfryRoof', M['tiles'], x * S, y * S, G + (base + h) * S, (w + 0.7) * S, 2.6 * S, rot=f.a)
    cross(x, y, base + h + 2.5)


CHURCHES = {'Μονή Παντάνασσας': (9.5, 5), 'Οδηγήτρια-Αφεντικό': (9.5, 5), 'Αγία Σοφία': (8.5, 1), 'Άγιος Νικόλαος': (8.0, 1),
            'Μονή Περιβλέπτου': (8.5, 1), 'Ευαγγελίστρια': (7.0, 1), 'Αγίου Χριστοφόρου': (5.5, 0)}
SHOWN = set()
for b in BUILDINGS:
    name = b['tags'].get('name')
    if name in CHURCHES:
        height, domes = CHURCHES[name]
        f, A, B, base = church(b['pts'], height, domes)
        if name == 'Μονή Παντάνασσας':
            bell_tower(f, -A - 2.6, B - 2.6, 5.0, base, 21.0)       # at the church's north-west corner
        SHOWN.add(id(b))
    elif name == 'Άγιοι Θεόδωροι':
        church(b['pts'], 9.0, 1, dome_scale=0.42)                    # its one great dome, the town's widest
        SHOWN.add(id(b))
    elif b['tags'].get('building') == 'church':                     # the Metropolis, Agios Demetrios
        church(b['pts'], 10.0, 5, dome_scale=0.28)
        SHOWN.add(id(b))


# ------------------------------------------------------------------ the Palace of the Despots: the throne-room wing and the older one, tiled roofs
PALACE = [[(-140.7, 114.2), (-159.2, 80.3), (-173.0, 88.1), (-152.9, 123.6), (-148.6, 120.7)],
          [(-140.7, 114.2), (-148.6, 120.7), (-138.4, 133.2), (-122.4, 120.2), (-132.6, 107.7)]]
for wing, height, rows in ((PALACE[0], 15.0, ((1.6, 2.8, 1.0, 4.0), (6.0, 10.4, 1.5, 3.6), (12.0, 13.2, 1.1, 3.6))),
                           (PALACE[1], 12.0, ((1.6, 2.8, 1.0, 4.0), (6.0, 8.8, 1.2, 3.8)))):
    wing = ccw(wing)
    f, A, B = frame_box(wing)
    base = highest(wing) + 0.2
    prism(M['palace'], wing, lowest(wing) - 1.0, base + height)
    roof_slab(M['tiles'], wing, base + height + 0.02)
    windows_on(wing, [(base + z0, base + z1, w, spacing) for z0, z1, w, spacing in rows])
    pitched(M['palace'], M['tiles'], f, -A, A, -B, B, base + height, B * 0.5)
for b in BUILDINGS:
    if id(b) not in SHOWN and b['tags'].get('name') == 'Παλάτι του Μυστρά':
        SHOWN.add(id(b))


# ------------------------------------------------------------------ the castle on the summit: its walls and towers stepping with the rock, the round keep
def wall_line(mat, pts, closed, thick, height, merlons):
    """A wall along the points, stepping with the ground in three-metre lengths from below it to
    `height` over it; merlons on its outer side (the right of the way it runs)."""
    for k, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:] + (pts[:1] if closed else []))):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.3:
            continue
        f = Frame(math.atan2(by - ay, bx - ax), ax, ay)             # u along the wall from a, v to its left
        n = max(1, round(L / 3.0))
        for i in range(n):
            u0 = L * i / n - (thick / 2 if i == 0 else 0.0)
            u1 = L * (i + 1) / n + (thick / 2 if i == n - 1 else 0.0)
            if not in_tile(*f.at((u0 + u1) / 2, 0.0), 1.5):
                continue
            g0, g1, gm = (float(ground(*f.at(u, 0.0))) for u in (u0, u1, (u0 + u1) / 2))
            top = gm + height + k * 0.002          # a hair apart, so two sides' tops never lie in one plane
            box(mat, f, u0, u1, -thick / 2, thick / 2, min(g0, g1) - 1.5, top)
            if merlons:
                for j in range(int((u1 - u0) / 1.6)):
                    m0 = u0 + 0.4 + j * 1.6
                    box(mat, f, m0, m0 + 0.8, -thick / 2, -thick / 2 + 0.6, top, top + 0.9)


def square_tower(mat, x, y, a, w, z0, z1):
    """A square tower w wide, merlons round its top."""
    f = Frame(a, x, y)
    box(mat, f, -w / 2, w / 2, -w / 2, w / 2, z0, z1)
    for k in range(4):
        fk = Frame(a + k * math.pi / 2, x, y)
        for j in range(int(w / 1.6)):
            m0 = -w / 2 + 0.4 + j * 1.6
            box(mat, fk, m0, m0 + 0.8, -w / 2, -w / 2 + 0.6, z1, z1 + 0.9)


CASTLE = ccw(CASTLE)
wall_line(M['castle'], CASTLE, True, 3.0, 9.0, True)
for i, (x, y) in enumerate(CASTLE):
    (px, py), (nx_, ny_) = CASTLE[i - 1], CASTLE[(i + 1) % len(CASTLE)]
    a_in, a_out = math.atan2(y - py, x - px), math.atan2(ny_ - y, nx_ - x)
    turn = abs((a_out - a_in + math.pi) % (2 * math.pi) - math.pi)
    if turn > math.radians(35.0) and math.dist((px, py), (x, y)) > 4.0 and math.dist((x, y), (nx_, ny_)) > 4.0:
        g = float(ground(x, y))
        square_tower(M['castle'], x, y, a_in, 6.4, g - 1.5, g + 13.0)
summit = np.unravel_index(np.argmax(np.where(IN_CASTLE, HEIGHT, -1.0)), HEIGHT.shape)
KEEP = (float(AX[summit[1]]), float(AX[summit[0]]))
kz = float(HEIGHT[summit])
post(M['castle'], *KEEP, kz - 2.0, kz + 13.0, 5.2, segs=24)
for k in range(14):
    a = 2 * math.pi * k / 14
    box(M['castle'], Frame(a, KEEP[0] + 4.7 * math.cos(a), KEEP[1] + 4.7 * math.sin(a)), -0.4, 0.4, -0.35, 0.35, kz + 13.0, kz + 14.0)
TOWARD_CAMERA = math.radians(-122.0 - TURN)          # the way the camera looks back from, in the plan
box(M['dark'], Frame(TOWARD_CAMERA - math.pi / 2, *KEEP), -0.5, 0.5, 5.0, 5.3, kz + 7.0, kz + 9.0)
for b in BUILDINGS:
    if b['tags'].get('historic') == 'castle':
        SHOWN.add(id(b))


# ------------------------------------------------------------------ the walls: the upper town's, the monasteries' and the broken walls of the houses
for w in WALLS:
    length = path_length(w)
    if length > 250.0:
        wall_line(M['castle'], w, False, 2.0, 6.0, True)
    elif length > 80.0:
        wall_line(M['ruin'], w, False, 1.2, 3.5, False)
    else:
        wall_line(M['ruin'], w, False, 0.8, 2.2, False)


# ------------------------------------------------------------------ the other buildings: the monastery cells, the Metropolis's courts, the restored houses
for b in BUILDINGS:
    if id(b) in SHOWN or b['tags'].get('historic') == 'city_gate' or b['tags'].get('building') is None:
        continue
    pts = ccw(b['pts'])
    if not all(in_tile(x, y, 2.0) for x, y in pts):
        continue
    f, A, B = frame_box(pts)
    base = highest(pts) + 0.2
    height = 7.0 if A * B > 40.0 else 4.5
    prism(M['palace'], pts, lowest(pts) - 1.0, base + height)
    roof_slab(M['tiles'], pts, base + height + 0.02)
    windows_on(pts, [(base + 1.4, base + 2.6, 0.9, 3.6)] + ([(base + 4.4, base + 5.8, 0.9, 3.6)] if height > 6.0 else []))
    pitched(M['palace'], M['tiles'], f, -A, A, -B, B, base + height, min(B * 0.5, 2.6))


# ------------------------------------------------------------------ the ruined houses climbing the slope between the churches
TOWN = grow(built | (TO_WALL < 2.0), 48)
FREE = (in_disc & (np.hypot(XX, YY) < RC - 8.0) & TOWN & ~grow(built, 4) & (TO_PATH > 2.5) & (TO_TRACK > 4.0)
        & (TO_ROAD > 8.0) & (TO_WALL > 1.5) & ~COURT & ~PARKING & ~IN_CASTLE & (DEM > 355.0) & (DEM < 505.0) & (SLOPE < 0.85))
taken = np.zeros(XX.shape, dtype=bool)


def grid_index(x, y):
    return min(NG - 1, max(0, round((y - GX0) / STEP))), min(NG - 1, max(0, round((x - GX0) / STEP)))


def fits(f, A, B):
    """Whether the rectangle +-A by +-B in frame f, with a metre round it, is free ground."""
    for i in range(7):
        for j in range(7):
            r, c = grid_index(*f.at((A + 1.0) * (i / 3 - 1), (B + 1.0) * (j / 3 - 1)))
            if not FREE[r, c] or taken[r, c]:
                return False
    return True


def mark(mask, f, u0, u1, v0, v1):
    corners = [f.at(u, v) for u in (u0, u1) for v in (v0, v1)]
    j0, i0_ = grid_index(min(p[0] for p in corners), min(p[1] for p in corners))
    j1, i1_ = grid_index(max(p[0] for p in corners), max(p[1] for p in corners))
    X, Y = XX[j0:j1 + 1, i0_:i1_ + 1] - f.cx, YY[j0:j1 + 1, i0_:i1_ + 1] - f.cy
    U, V = X * f.c + Y * f.s, -X * f.s + Y * f.c
    mask[j0:j1 + 1, i0_:i1_ + 1] |= (U >= u0) & (U <= u1) & (V >= v0) & (V <= v1)


def hole(f, u, v, nu, nv, z0, z1):
    """A dark window hole 0.8 wide in the wall face at (u, v) of frame f, the face looking along (nu, nv)."""
    fh = Frame(f.a + math.atan2(nv, nu) - math.pi / 2, *f.at(u, v))      # its v out of the face
    box(M['dark'], fh, -0.4, 0.4, -0.15, 0.06, z0, z1)


def shell(f, A, B):
    """A ruined house: four stone walls, roofless, each broken off at its own heights, their window
    holes dark; one in nine still roofed in tiles."""
    t = 0.6
    g_hi = max(float(ground(*f.at(u, v))) for u in (-A, A) for v in (-B, B))
    roofed = rng.random() < 0.11
    for (u0, u1), (v0, v1), (nu, nv) in (((-A, A), (-B, -B + t), (0, -1)), ((-A, A), (B - t, B), (0, 1)),
                                         ((-A, -A + t), (-B + t, B - t), (-1, 0)), ((A - t, A), (-B + t, B - t), (1, 0))):
        n = 1 if roofed else rng.choice((1, 2, 2, 3))
        for i in range(n):
            if nv:          # a wall along u, broken into lengths along u
                pu0, pu1, pv0, pv1 = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n, v0, v1
            else:
                pu0, pu1, pv0, pv1 = u0, u1, v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n
            um, vm = (pu0 + pu1) / 2, (pv0 + pv1) / 2
            gm = float(ground(*f.at(um, vm)))
            top = g_hi + 5.6 if roofed else gm + rng.uniform(1.8, 6.4)
            low = min(float(ground(*f.at(pu0, pv0))), float(ground(*f.at(pu1, pv1))))
            box(M['ruin'], f, pu0, pu1, pv0, pv1, low - 1.0, top)
            if top - gm > 4.0 and max(pu1 - pu0, pv1 - pv0) > 2.2:
                face = (um, v1 if nv > 0 else v0) if nv else (u1 if nu > 0 else u0, vm)
                hole(f, *face, nu, nv, top - 2.6, top - 1.2)
    if roofed:
        pitched(M['ruin'], M['tiles'], f, -A, A, -B, B, g_hi + 5.6, min(B * 0.55, 2.2))


RUINS = 0
for i in range(-int(RC / 4), int(RC / 4) + 1):
    for j in range(-int(RC / 4), int(RC / 4) + 1):
        x, y = 4.0 * i + rng.uniform(-1.2, 1.2), 4.0 * j + rng.uniform(-1.2, 1.2)
        if not in_tile(x, y, 10.0) or not cell(FREE, x, y) or rng.random() < 0.45:
            continue
        a = math.atan2(float(cell(DY, x, y)), float(cell(DX, x, y))) + math.pi / 2       # along the contour
        A, B = rng.choice(((3.5, 3.0), (4.5, 3.2), (5.5, 4.0), (4.0, 4.0)))
        f = Frame(a, x, y)
        if fits(f, A, B):
            mark(taken, f, -A - 1.5, A + 1.5, -B - 1.5, B + 1.5)
            mark(built, f, -A, A, -B, B)
            shell(f, A, B)
            RUINS += 1
print('HOUSES', RUINS, 'ruined houses on the slope')

for name, (bm_, mat) in MESHES.items():
    finish(f'built_{name}', bm_, mat, smooth_sides=False)
MESHES.clear()


# ------------------------------------------------------------------ cypresses by the churches, olives on the plain and the lower slopes, pines and maquis above
CROWNS = {'cypress': [], 'olive': [], 'pine': [], 'maquis': []}
jitter = np.random.default_rng(13)
B_NEAR = grow(built, 2) | (TO_PATH < 2.0) | (TO_ROAD < 5.0) | (TO_TRACK < 3.5) | (TO_WALL < 2.0) | grow(IN_CASTLE, 3) | COURT | PARKING
CHURCHYARD = grow(filled([b['pts'] for b in BUILDINGS if b['tags'].get('amenity') == 'place_of_worship' or b['tags'].get('building') == 'church']), 22)
L_NEAR, L_YARD, L_TOWN = B_NEAR.tolist(), CHURCHYARD.tolist(), TOWN.tolist()
D_L = DEM.tolist()


def sow(spacing, keep, wobble=0.4):
    """Points on a jittered grid `spacing` metres apart where keep(x, y) holds."""
    g = np.arange(-RC, RC, spacing)
    gx, gy = np.meshgrid(g, g)
    gx = gx + jitter.uniform(-wobble, wobble, gx.shape) * spacing
    gy = gy + jitter.uniform(-wobble, wobble, gy.shape) * spacing
    ok = np.hypot(gx, gy) < RC - 5.0
    return [(float(x), float(y)) for x, y in zip(gx[ok], gy[ok]) if keep(x, y)]


for x, y in sow(5.0, lambda x, y: cell(L_YARD, x, y) and not cell(L_NEAR, x, y)):
    if rng.random() < 0.3:
        z = float(ground(x, y))
        CROWNS['cypress'].append((P(x, y, z + 6.0), 1.5 * S, 4.0))
for x, y in sow(7.0, lambda x, y: cell(D_L, x, y) < 352.0 and not cell(L_NEAR, x, y), wobble=0.08):
    if rng.random() < 0.85:
        z, r = float(ground(x, y)), rng.uniform(2.3, 2.9)
        CROWNS['olive'].append((P(x, y, z + r * 0.95), r * S, 0.8))
for x, y in sow(9.0, lambda x, y: 352.0 <= cell(D_L, x, y) < 430.0 and not cell(L_NEAR, x, y)):
    if rng.random() < 0.35:
        z, r = float(ground(x, y)), rng.uniform(2.2, 2.8)
        CROWNS['olive'].append((P(x, y, z + r * 0.95), r * S, 0.8))
    elif cell(L_TOWN, x, y) and rng.random() < 0.08:
        z = float(ground(x, y))
        CROWNS['cypress'].append((P(x, y, z + 5.5), 1.4 * S, 4.0))
for x, y in sow(10.0, lambda x, y: cell(D_L, x, y) >= 430.0 and not cell(L_NEAR, x, y) and cell(L_L, x, y) != 5):
    if rng.random() < 0.3:
        z, r = float(ground(x, y)), rng.uniform(2.6, 3.6)
        CROWNS['pine'].append((P(x, y, z + r * 1.3), r * S, 0.9))
for x, y in sow(6.0, lambda x, y: cell(L_L, x, y) in (0, 3, 5) and cell(D_L, x, y) >= 400.0 and not cell(L_NEAR, x, y)):
    if rng.random() < {0: 0.18, 3: 0.55, 5: 0.3}[cell(L_L, x, y)]:
        z, r = float(ground(x, y)), rng.uniform(1.1, 1.9)
        CROWNS['maquis'].append((P(x, y, z + r * 0.45), r * S, 0.7))
print('TREES', {k: len(v) for k, v in CROWNS.items()})
for name, blobs in CROWNS.items():
    blob_cloud(f'{name}Crowns', M[name], blobs, subdivisions=1)


# ------------------------------------------------------------------ visitors on the paths
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
PEOPLE = []
tries = 0
while len(PEOPLE) < 60 and tries < 40000:
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not in_tile(x, y, 4.0) or cell(L_L, x, y) not in (1, 2) or cell(B_L, x, y):
        continue
    person(f'p{len(PEOPLE)}', x * S, y * S, rng.random() * 6.28, SHIRTS[len(PEOPLE) % 5], scale=PS, z=G + float(ground(x, y)) * S)
    PEOPLE.append((x, y))
print('PEOPLE', len(PEOPLE))

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, rim_cut] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mystras')
