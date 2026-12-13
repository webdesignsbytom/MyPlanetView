# Mount Athos, the Holy Mountain, in the high-quality look (hq.py): the peninsula's southern end on the
# real ground (Mapzen's terrain tiles in _sources/dem/) with its coast, forest, sketes and monasteries
# from OpenStreetMap (osm-plan.json, ODbL), seen from the south-west over the Aegean: the marble pyramid
# of the summit, bare and grey above the trees, its chapel of the Transfiguration and its iron cross on
# top; the forest of chestnut, oak and fir over the mountain's northern and eastern shoulders; the
# south-west face falling to the sea through rock and maquis, the "desert" of Athos, its sketes clinging
# to it: the New Skete and Agia Anna above their landings, Kerasia high under the peak, Katounakia and
# Karoulia's hermitages on their cliffs over the sea, Kafsokalyvia on the south coast, each a scatter of
# whitewashed and stone cells under red tiles among their gardens and cypresses; the monastery of Agiou
# Pavlou at the head of its gorge, its ranges, wooden galleries and tower round the red catholicon, its
# landing on the shore below; mule paths winding up the slopes, a few boats off the landings.
# Run: blender -b --factory-startup -P mount-athos.py -- mount-athos-1024.png 1024 mount-athos.blend [samples]
import os, sys, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from hq import *
import hq
import numpy as np

setup()
rng = random.Random(2033)
RM = 3600.0             # the tile's radius in metres
S = PLINTH_R * 0.995 / RM
TURN = 13.0             # seen from the south-west, over the sea to the summit
EXAG = 1.1              # heights drawn this many times their real height
SEA = 0.002             # the sea's surface over the turf
PLAN = json.load(open(os.path.join(HERE, 'osm-plan.json'), encoding='utf-8'))
LAT0, LON0 = 40.15833, 24.32722     # the summit
MID = (-1000.0, -1300.0)            # the tile's middle, metres east and north of the summit


M['sea'] = material('aegean', '#1f5f8c', 0.06, vary='#27709e', vary_scale=6, bump=0.04, bump_scale=60, coat=0.8)
M['shallows'] = material('aegeanShallows', '#2f8ca6', 0.06, vary='#3a9bb2', vary_scale=10, bump=0.04, bump_scale=60, coat=0.8)
M['surf'] = material('surf', '#cfe3e6', 0.3, vary='#b9d6dc', vary_scale=40)
M['shore'] = cavity(material('shoreRock', '#ad9f86', 0.9, vary='#968970', vary_scale=40, bump=0.5, bump_scale=200), 0.004, 0.55)
M['maquis'] = material('maquis', '#6d7742', 0.9, vary='#5a6535', vary_scale=60, bump=0.4, bump_scale=300)
M['garrigue'] = material('garrigue', '#8b8455', 0.9, vary='#78714a', vary_scale=60, bump=0.4, bump_scale=300)
M['forestFloor'] = material('athosForest', '#3a5a2b', 0.9, vary='#314f24', vary_scale=40, bump=0.3, bump_scale=200)
M['crag'] = cavity(material('athosCrag', '#9b958a', 0.9, vary='#827c71', vary_scale=40, bump=0.6, bump_scale=160), 0.006, 0.45)
M['marble'] = cavity(material('athosMarble', '#b1aca2', 0.85, vary='#9a958b', vary_scale=50, bump=0.6, bump_scale=160), 0.006, 0.45)
M['alpine'] = material('alpineTurf', '#868a60', 0.9, vary='#767a54', vary_scale=40, bump=0.4, bump_scale=200)
M['garden'] = material('sketeGarden', '#88a04e', 0.85, vary='#789143', vary_scale=60, bump=0.3, bump_scale=300)
M['strata'] = banded(material('athosStrata', '#8a7a64', 0.9, vary='#766752', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.628 / (25.0 * EXAG * S), strength=0.5)
M['whitewash'] = material('athosWhitewash', '#efe9dc', 0.7, vary='#e3dccd', vary_scale=40)
M['stone'] = material('athosStone', '#b7a88e', 0.85, vary='#a2937a', vary_scale=40)
M['ochre'] = material('athosOchre', '#d8b47a', 0.75, vary='#c9a46b', vary_scale=40)
M['catholicon'] = material('catholiconRed', '#93392b', 0.7, vary='#833226', vary_scale=40)
M['tiles'] = material('athosTiles', '#a5513a', 0.7, vary='#93452f', vary_scale=30)
M['gallery'] = material('woodGallery', '#6a4a32', 0.75, vary='#5b3e29', vary_scale=40)
M['path'] = material('mulePath', '#cbbd9e', 0.9, vary='#b8aa8b', vary_scale=40)
M['chestnut'] = material('chestnutCrowns', '#4f7a34', 0.8, vary='#436c2c', vary_scale=14, bump=0.4, bump_scale=90)
M['fir'] = material('firCrowns', '#2b4a2c', 0.8, vary='#243f25', vary_scale=14, bump=0.4, bump_scale=90)
M['scrub'] = material('scrubCrowns', '#56622f', 0.85, vary='#4a5528', vary_scale=14, bump=0.4, bump_scale=90)
M['cypress'] = material('cypressCrowns', '#2e4a2a', 0.8, vary='#273f24', vary_scale=14, bump=0.4, bump_scale=90)
M['hull'] = material('caiqueHull', '#f1ede4', 0.5)
M['deck'] = material('caiqueDeck', '#2f6f9a', 0.5)


# ------------------------------------------------------------------ the ground, worked out on a four-metre grid
STEP = 4.0
GX0 = -RM - 12.0
NG = int(2 * (RM + 12.0) / STEP) + 1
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


def unit_noise(seed, radius):
    """A smooth random field, about `radius` cells across its blobs, scaled to one standard deviation."""
    a = blur(np.random.default_rng(seed).standard_normal(XX.shape), radius)
    return a / a.std()


def texel(grid, u, v):
    """The array read bilinearly at (u, v) in its own cells (u across, v down)."""
    i = np.clip(np.floor(u).astype(int), 0, NG - 2)
    j = np.clip(np.floor(v).astype(int), 0, NG - 2)
    tu, tv = u - i, v - j
    return (grid[j, i] * (1 - tu) + grid[j, i + 1] * tu) * (1 - tv) + (grid[j + 1, i] * (1 - tu) + grid[j + 1, i + 1] * tu) * tv


# the real ground: the terrain tiles read on a sixteen-metre grid, drawn out to the four-metre grid and smoothed
elev = elevation('athos', 13)
COARSE = np.arange(GX0, GX0 + STEP * NG + 16.0, 16.0)
KLAT, KLON = 1.0 / 111320.0, 1.0 / (111320.0 * math.cos(math.radians(LAT0)))
DEMC = np.array([[elev(LAT0 + (y + MID[1]) * KLAT, LON0 + (x + MID[0]) * KLON) for x in COARSE] for y in COARSE])
fi = (AX - GX0) / 16.0
i0 = np.clip(np.floor(fi).astype(int), 0, len(COARSE) - 2)
ti = fi - i0
ROWS = DEMC[:, i0] * (1 - ti) + DEMC[:, i0 + 1] * ti
DEM = blur(ROWS[i0, :] * (1 - ti)[:, None] + ROWS[i0 + 1, :] * ti[:, None], 2)
in_disc = np.hypot(XX, YY) < RM

# the land: inside OpenStreetMap's coastline (the long shore closed far to the north, and the rocks offshore)
LAND = filled(PLAN['coast'])
WOBBLE = unit_noise(31, 12)
DY0, DX0 = np.gradient(DEM, STEP)
STEEP = np.hypot(DX0, DY0)
# the crags: ridged rock over the bare heights and the steepest ground, so the marble breaks into ribs and gullies
ROCKY = np.clip((DEM - 1250.0 - 60.0 * WOBBLE) / 300.0, 0.0, 1.0) + np.clip((STEEP - 0.9) / 0.6, 0.0, 1.0) * 0.4
RIDGES = np.clip(1.0 - np.abs(unit_noise(5, 12)), 0.0, 1.0) ** 2 * 30.0 + np.clip(1.0 - np.abs(unit_noise(6, 5)), 0.0, 1.0) ** 2 * 7.0
CRAGS = np.clip(ROCKY, 0.0, 1.0) * (RIDGES - float(RIDGES[in_disc].mean()))
# the marble's ribs and gullies, running down the fall line from the summit: a noise stretched along each
# bearing from the peak (L cells round, 50 m a cell outward), blended to meet itself all the way round
top_j, top_i = np.unravel_index(np.argmax(np.where(in_disc, DEM, -1e9)), DEM.shape)
PEAK = (float(AX[top_i]), float(AX[top_j]))
L = 360.0
around = (np.arctan2(YY - PEAK[1], XX - PEAK[0]) + np.pi) / (2 * np.pi) * L
out = np.hypot(XX - PEAK[0], YY - PEAK[1])
GRAIN = unit_noise(12, 2)
fluted = (1.0 - around / L) * texel(GRAIN, around + L, out / 50.0) + around / L * texel(GRAIN, around, out / 50.0)
RIBS = np.clip(1.0 - np.abs(fluted), 0.0, 1.0) ** 2 * 44.0
CRAGS += np.clip((DEM - 1250.0) / 250.0, 0.0, 1.0) * np.clip(out / 60.0, 0.0, 1.0) * (RIBS - float(RIBS[in_disc].mean()))
EDGE = np.clip((np.hypot(XX, YY) - (RM - 150.0)) / 100.0, 0.0, 1.0)
# metres above the sea (under it at sea); the land stands at least 16 m high at the edge, so the base's
# side shows it cut through, never the top of a low shore
HEIGHT = np.where(LAND, np.maximum(DEM + CRAGS, 3.0 + 13.0 * EDGE), -4.0)
# the last stretch before the edge, settled along each bearing: sea all the way in where the edge is sea,
# and where it is a low shore, raised to the stretch's highest ground; so the base's side shows the sea or
# the land cut through, never the side of a shore rising just inside it (a coast running along the edge).
# A point or a cove narrower than three degrees at the edge goes with the shore either side of it.
BAND = 140.0
NB = 1440
SPAN = 6
bearings = 2 * np.pi * np.arange(NB) / NB
EDGE_H = at(HEIGHT, np.cos(bearings) * (RM - 1.0), np.sin(bearings) * (RM - 1.0))
EDGE_LAND = np.stack([np.roll(EDGE_H > 0.0, d) for d in range(-SPAN, SPAN + 1)]).sum(axis=0) > SPAN
radial = np.hypot(XX, YY)
band = radial > RM - BAND
which = np.round(np.arctan2(YY[band], XX[band]) / (2 * np.pi) * NB).astype(int) % NB
ux, uy = XX[band] / radial[band], YY[band] / radial[band]
steps = np.arange(RM - BAND, RM + 1.0, 8.0)
inward = np.where(steps[:, None] <= radial[band][None, :], np.stack([at(HEIGHT, ux * t, uy * t) for t in steps]), -1e9).max(axis=0)
shore = np.maximum(np.maximum(HEIGHT[band], inward), 3.0 + 13.0 * EDGE[band])
HEIGHT[band] = np.where(~EDGE_LAND[which], -4.0, np.where(EDGE_H[which] < 80.0, shore, HEIGHT[band]))
LAND = HEIGHT > 0.0
DY, DX = np.gradient(HEIGHT, STEP)
SLOPE = np.hypot(DX, DY)
SURF = blur(LAND.astype(float), 1)
SHALLOW = blur(LAND.astype(float), 10)
NEAR_SEA = blur((~LAND).astype(float), 4) > 0.03

BUILDINGS = [b for b in PLAN['buildings'] if b['closed']]
built = np.zeros(XX.shape, dtype=bool)
for b in BUILDINGS:
    built |= filled([b['pts']])
WOOD = blur(filled([g['pts'] for g in PLAN['green'] if g['tags'].get('natural') == 'wood']).astype(float), 6) + 0.18 * unit_noise(8, 4) > 0.5
FARMED = filled([g['pts'] for g in PLAN['green'] if g['tags'].get('landuse') in ('farmland', 'orchard', 'residential')])
GARDEN = (FARMED | grow(built, 4)) & LAND
FOREST = WOOD & LAND & (DEM < 1300.0 + 80.0 * WOBBLE) & ~grow(built, 5) & (SLOPE < 1.5)
FOREST = blur(FOREST.astype(float), 2) > 0.5
ROCK_LINE = 1560.0 + 70.0 * WOBBLE
GRASS_LINE = 1250.0 + 60.0 * WOBBLE
DRY = unit_noise(9, 20) + 0.6 * unit_noise(10, 5)       # where the maquis thins to dry garrigue
L_FOREST, L_LAND, L_GARDEN, B_NEAR = FOREST.tolist(), LAND.tolist(), GARDEN.tolist(), grow(built, 3).tolist()


def ground(x, y):
    """The drawn ground at x, y: metres over the sea (none at sea), numbers or arrays."""
    return np.maximum(at(HEIGHT, x, y), 0.0) * EXAG


def materials_of(nz, x, y):
    """Each face's material from where it is (metres) and how level it is."""
    h = at(HEIGHT, x, y)
    ix, iy = np.clip(np.round((x - GX0) / STEP).astype(int), 0, NG - 1), np.clip(np.round((y - GX0) / STEP).astype(int), 0, NG - 1)
    forest, garden, near_sea = FOREST[iy, ix], GARDEN[iy, ix], NEAR_SEA[iy, ix]
    rock = ROCK_LINE[iy, ix]
    land = np.select([nz < 0.5, h > rock, (h < 8.0) | (near_sea & (nz < 0.8)), (h > rock - 120.0) & (nz < 0.8), h > GRASS_LINE[iy, ix],
                      forest, garden, nz < 0.66, DRY[iy, ix] > 0.7], [6, 7, 3, 6, 8, 5, 9, 6, 10], default=4)
    # the sea: surf along the shore, pale over the shallows, but deep blue all along the last stretch to the edge,
    # so the base's side is the one blue
    near_edge = np.hypot(x, y) > RM * 0.955
    sea = np.select([near_edge, at(SURF, x, y) > 0.12, at(SHALLOW, x, y) > 0.04], [0, 2, 1], default=0)
    return np.where((h > 0.5) | (nz < 0.85), land, sea)       # a cliff's face is rock down to the water


def polar_ground(name, mats, rings, segs):
    """hq's terrain() worked out over whole arrays at once: the middle, then `rings` rings of `segs`
    points out to the base's edge, each face's material from materials_of()."""
    radius = PLINTH_R * 0.995 * np.arange(1, rings + 1) / rings
    ang = 2 * np.pi * np.arange(segs) / segs
    x = np.concatenate(([0.0], (radius[:, None] * np.cos(ang)).ravel()))
    y = np.concatenate(([0.0], (radius[:, None] * np.sin(ang)).ravel()))
    verts = np.stack([x, y, G + SEA + ground(x / S, y / S) * S], axis=-1)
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


SEGS = 2600
land = polar_ground('ground', [M['sea'], M['shallows'], M['surf'], M['shore'], M['maquis'], M['forestFloor'], M['crag'], M['marble'], M['alpine'], M['garden'], M['garrigue']],
                    560, SEGS)
RIM = PLINTH_R * 0.995
rim_a = 2 * np.pi * np.arange(SEGS + 1) / SEGS
rim_x, rim_y = RIM * np.cos(rim_a), RIM * np.sin(rim_a)
ring = list(zip(rim_x, rim_y, SEA + ground(rim_x / S, rim_y / S) * S))
bm = bmesh.new()
for (x0, y0, h0), (x1, y1, h1) in zip(ring, ring[1:]):
    if h0 > SEA + 0.0005 or h1 > SEA + 0.0005:
        bm.faces.new((bm.verts.new((x0, y0, G)), bm.verts.new((x1, y1, G)), bm.verts.new((x1, y1, G + h1)), bm.verts.new((x0, y0, G + h0))))
rim_cut = finish('rimCut', bm, M['strata'], smooth_sides=False)

BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, y * S, G + SEA + z * S))


def in_tile(x, y, pad=0.0):
    return math.hypot(x, y) < RM - pad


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


def post(mat, x, y, z0, z1, r, segs=8):
    bmesh.ops.create_cone(mesh_for(mat), cap_ends=True, segments=segs, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))


def dome(mat, x, y, z, r):
    """A dome of radius r on a drum top at z (its lower half sunk in the drum)."""
    bmesh.ops.create_uvsphere(mesh_for(mat), u_segments=16, v_segments=8, radius=r * S, matrix=Matrix.Translation(P(x, y, z)))


def lowest(f, A, B):
    return float(min(ground(*f.at(u, v)) for u in (-A, 0.0, A) for v in (-B, 0.0, B)))


def highest(f, A, B):
    return float(max(ground(*f.at(u, v)) for u in (-A, 0.0, A) for v in (-B, 0.0, B)))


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
    return all(in_tile(*f.at(su * A, sv * B), 1.0) for su in (-1, 1) for sv in (-1, 1))


def shifted(f, u, v):
    """The frame f moved to its own point (u, v)."""
    return Frame(f.a, *f.at(u, v))


# ------------------------------------------------------------------ the sketes' cells, the churches, Agiou Pavlou
def cell_house(f, A, B, storeys, walls):
    """A skete's cell or a monastery's house: a stone terrace under it on the slope, whitewashed, stone
    or ochre walls, a wooden gallery along its sunny side, a low hipped roof of red tiles."""
    g0, g1 = lowest(f, A, B), highest(f, A, B)
    base = g1 + 0.4
    top = base + 3.0 * storeys
    box(M['stone'], f, -A - 0.6, A + 0.6, -B - 0.6, B + 0.6, g0 - 1.0, base)
    box(walls, f, -A, A, -B, B, base, top)
    if A > 3.0:
        box(M['gallery'], f, -A + 0.8, A - 0.8, -B - 1.4, -B, top - 2.6, top - 0.4)
    hip_roof(M['tiles'], f, A + 0.6, B + 0.6, max(0.0, A - B), top, (B + 0.6) * 0.5, 0.3)


def church(f, A, B, walls):
    """A church: its walls (the Athonite red for a catholicon or a skete's kyriakon), a tiled roof over
    the nave, a lead dome on its drum over the crossing and two small ones over the narthex."""
    g0, g1 = lowest(f, A, B), highest(f, A, B)
    base = g1 + 0.4
    top = base + min(10.0, 3.5 + B * 0.6)
    box(M['stone'], f, -A - 0.8, A + 0.8, -B - 0.8, B + 0.8, g0 - 1.0, base)
    box(walls, f, -A, A, -B, B, base, top)
    hip_roof(M['tiles'], f, A + 0.4, B + 0.4, max(0.0, A - B), top, (B + 0.4) * 0.45, 0.3)
    r = min(A, B) * 0.42
    x, y = f.at(A * 0.15, 0.0)
    post(walls, x, y, top, top + (B + 0.4) * 0.45 + r * 0.9, r, 16)
    dome(M['lead'], x, y, top + (B + 0.4) * 0.45 + r * 0.9, r)
    if A > 6.0:
        for side in (-1, 1):
            x, y = f.at(-A * 0.7, side * B * 0.45)
            post(walls, x, y, top, top + (B + 0.4) * 0.45 + 0.8, r * 0.5, 12)
            dome(M['lead'], x, y, top + (B + 0.4) * 0.45 + 0.8, r * 0.5)


def monastery(f, A, B):
    """Agiou Pavlou: four ranges of cells round the court, wooden galleries hung out under their eaves,
    their red-tiled roofs, the great tower at the corner over the gorge."""
    g0, g1 = lowest(f, A, B), highest(f, A, B)
    base = g1 + 0.5
    top = base + 15.0
    W = min(A, B) * 0.38           # a range's half-depth
    box(M['stone'], f, -A - 1.0, A + 1.0, -B - 1.0, B + 1.0, g0 - 1.5, base)
    for side in (-1, 1):
        box(M['stone'], f, -A, A, side * B - W, side * B + W, base, top)
        hip_roof(M['tiles'], shifted(f, 0.0, side * B), A + 0.6, W + 0.6, A - W, top, (W + 0.6) * 0.5, 0.3)
        box(M['gallery'], f, -A + 2.0, A - 2.0, side * (B + 1.3) - 1.3, side * (B + 1.3) + 1.3, top - 4.0, top - 0.6)
        box(M['whitewash'], f, side * A - W, side * A + W, -B + W, B - W, base, top - 0.3)
        hip_roof(M['tiles'], Frame(f.a + math.pi / 2, *f.at(side * A, 0.0)), B - W + 0.6, W + 0.6, B - W - W, top - 0.3, (W + 0.6) * 0.5, 0.3)
    T = 5.0
    box(M['stone'], f, A - 2 * T, A, B - 2 * T, B, base, top + 12.0)
    hip_roof(M['tiles'], shifted(f, A - T, B - T), T + 0.5, T + 0.5, 0.0, top + 12.0, T * 0.6, 0.3)


def holds(pts, x, y):
    """Whether the outline holds the point (even-odd)."""
    res = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
            res = not res
    return res


def middle(pts):
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


# a house standing inside a bigger building's outline (a tower among a landing's sheds) rises over it
TALLER = {k for k, b in enumerate(BUILDINGS) if b['tags'].get('building') not in ('church', 'monastery')
          and any(o is not b and holds(o['pts'], *middle(b['pts'])) for o in BUILDINGS)}
HOUSES = 0
CHURCHES = 0
for k, b in enumerate(BUILDINGS):
    f, A, B = frame_box(b['pts'])
    if not fits_tile(f, A + 2.0, B + 2.0):
        continue
    kind = b['tags'].get('building')
    if kind == 'monastery':
        monastery(f, A, B)
    elif kind == 'church' or b['tags'].get('amenity') == 'place_of_worship':
        church(f, A, B, M['catholicon'] if A * B > 60.0 else M['stone'])
        CHURCHES += 1
    else:
        storeys = 4 if k in TALLER else 3 if A * B > 300.0 else 2 if A * B > 40.0 else 1
        cell_house(f, A, B, storeys, rng.choice((M['whitewash'], M['whitewash'], M['stone'], M['ochre'])))
        HOUSES += 1
print('HOUSES', HOUSES, 'and', CHURCHES, 'churches')

# the summit's iron cross, on the highest point
cross_j, cross_i = np.unravel_index(np.argmax(np.where(in_disc, HEIGHT, -1e9)), HEIGHT.shape)
cx, cy = float(AX[cross_i]), float(AX[cross_j])
cz = float(ground(cx, cy))
post(M['steel'], cx, cy, cz - 1.0, cz + 7.0, 0.25)
box(M['steel'], Frame(0.6, cx, cy), -2.0, 2.0, -0.25, 0.25, cz + 4.6, cz + 5.2)


# ------------------------------------------------------------------ the mule paths
def densified(pts, step):
    out = [pts[0]]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / step))
        out += [(ax + (bx - ax) * t / n, ay + (by - ay) * t / n) for t in range(1, n + 1)]
    return out


def ribbon(bm_, pts, half):
    """A path's strip, `half` metres each side of its line, lifted a little over the ground; broken
    where it leaves the land or the tile."""
    prev = None
    for k, (x, y) in enumerate(pts):
        nx, ny = pts[min(k + 1, len(pts) - 1)]
        px_, py_ = pts[max(k - 1, 0)]
        dx, dy = nx - px_, ny - py_
        L = math.hypot(dx, dy) or 1.0
        ox, oy = -dy / L * half, dx / L * half
        if not in_tile(x, y, 6.0) or not cell(L_LAND, x, y):
            prev = None
            continue
        z = float(ground(x, y)) + 2.0
        pair = (bm_.verts.new(P(x + ox, y + oy, z)), bm_.verts.new(P(x - ox, y - oy, z)))
        if prev:
            bm_.faces.new((prev[0], prev[1], pair[1], pair[0]))
        prev = pair


PATHS = 0
for r in PLAN['roads']:
    ribbon(mesh_for(M['path']), densified(r['pts'], 6.0), 2.2 if r['tags'].get('highway') == 'track' else 1.3)
    PATHS += 1
print('PATHS', PATHS)

# ------------------------------------------------------------------ boats off the landings
SEA_CELLS = np.argwhere((~LAND) & (SHALLOW > 0.02) & (SHALLOW < 0.12) & in_disc)
for name, (ax, ay) in (('Agiou Pavlou', (-2699.0, 1224.0)), ('Agia Anna', (-1790.0, -700.0)), ('Kafsokalyvia', (2250.0, -2050.0))):
    j, i = SEA_CELLS[np.argmin((AX[SEA_CELLS[:, 1]] - ax) ** 2 + (AX[SEA_CELLS[:, 0]] - ay) ** 2)]
    bx, by = float(AX[i]), float(AX[j])
    a = math.atan2(float(DY[j, i]), float(DX[j, i])) + math.pi / 2          # along the shore
    f = Frame(a, bx, by)
    box(M['hull'], f, -6.0, 6.0, -1.8, 1.8, -0.3, 1.4)
    box(M['deck'], f, -3.0, 2.0, -1.2, 1.2, 1.4, 3.2)
    print('BOAT off', name)

for name, (bm_, mat) in MESHES.items():
    finish(f'built_{name}', bm_, mat, smooth_sides=False)


# ------------------------------------------------------------------ the forest, the maquis's shrubs, the sketes' cypresses
CROWNS = {'chestnut': [], 'fir': [], 'scrub': [], 'cypress': []}
jitter = np.random.default_rng(7)


def sow(spacing, keep):
    """Points on a jittered grid `spacing` metres apart where keep(x, y) holds."""
    g = np.arange(-RM, RM, spacing)
    gx, gy = np.meshgrid(g, g)
    gx = gx + jitter.uniform(-0.45, 0.45, gx.shape) * spacing
    gy = gy + jitter.uniform(-0.45, 0.45, gy.shape) * spacing
    ok = np.hypot(gx, gy) < RM - 14.0
    return [(x, y) for x, y in zip(gx[ok], gy[ok]) if keep(x, y)]


for x, y in sow(17.0, lambda x, y: cell(L_FOREST, x, y)):
    z = float(ground(x, y))
    if z / EXAG > 760.0 + 90.0 * cell(WOBBLE, x, y):
        r = rng.uniform(4.2, 5.6)
        CROWNS['fir'].append((P(x, y, z + r * 1.6), r * S, 2.1))
    else:
        r = rng.uniform(7.0, 9.5)
        CROWNS['chestnut'].append((P(x, y, z + r * 0.55), r * S, 0.8))
for x, y in sow(26.0, lambda x, y: cell(L_LAND, x, y) and not cell(L_FOREST, x, y) and not cell(B_NEAR, x, y)):
    z = float(ground(x, y))
    if 6.0 < z / EXAG < 1250.0 and cell(SLOPE, x, y) < 1.3 and rng.random() < (0.35 if cell(DRY, x, y) > 0.7 else 0.6):
        r = rng.uniform(3.2, 5.0)
        CROWNS['scrub'].append((P(x, y, z + r * 0.4), r * S, 0.7))
for x, y in sow(9.0, lambda x, y: cell(L_GARDEN, x, y) and not cell(B_NEAR, x, y)):
    if rng.random() < 0.3:
        z = float(ground(x, y))
        CROWNS['cypress'].append((P(x, y, z + 5.0), 1.6 * S, 3.4))
print('TREES', {k: len(v) for k, v in CROWNS.items()}, 'the forest on', round(float(FOREST[in_disc & LAND].mean()) * 100), '% of the land')
for name, blobs in CROWNS.items():
    blob_cloud(f'{name}Crowns', M[name], blobs, subdivisions=1)


R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, rim_cut] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mount-athos')
