# Guanajuato in the high-quality look (hq.py), laid out in metres from OpenStreetMap (osm-plan.json:
# the houses' outlines, the streets, callejones and plazas, the funicular, ODbL) on the real ground
# (Mapzen's terrain tiles in _sources/dem/), seen from the east-south-east across the old silver town in
# its narrow valley: the houses in every colour, flat-roofed behind their parapets, framed windows and
# iron balconies, water tanks on the roofs, crowding the valley floor and climbing its sides; the yellow
# Basilica of Our Lady of Guanajuato with its two towers and red dome over the Plaza de la Paz and its
# monument; the white University, its great stairway climbing between its wings to the portico; the
# Templo de la Compañía's great dome behind it; Teatro Juárez's portico of columns with the bronze
# muses on its parapet; San Diego's pink stone; the Jardín de la Unión's clipped laurels round the
# bandstand; the funicular climbing the hill to El Pípila, the miner with his torch raised on his
# pedestal over the town; dry scrub and red rock on the hills; people in the plazas and the streets.
# The statues are the scans in _sources/: St Cyril (matousekfoto, CC BY 4.0) standing in for El Pípila,
# the Madonnina (UBICA.srl, CC BY 4.0) for the muses and the figure of Peace.
# Run: blender -b --factory-startup -P guanajuato.py -- guanajuato-1024.png 1024 guanajuato.blend [samples]
import os, sys, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from hq import *
import hq
import numpy as np

setup()
rng = random.Random(1741)
RC = 270.0              # the tile's radius in metres
S = PLINTH_R * 0.995 / RC
TURN = -115.0           # seen from the east-south-east, across the town to the hill of El Pípila, who faces this way
PS = 1.7 * S / 0.077    # a person's scale
PLAN = json.load(open(os.path.join(HERE, 'osm-plan.json'), encoding='utf-8'))
LAT0, LON0 = 21.0165016, -101.2534489       # the Basilica
MID = (0.0, -40.0)                          # the tile's middle, metres east and north of the Basilica


M['cobbles'] = material('gtoCobbles', '#8a7f72', 0.9, vary='#7a7064', vary_scale=40, bump=0.5, bump_scale=400)
M['flags'] = material('canteraFlags', '#b9a493', 0.85, vary='#a99482', vary_scale=40, bump=0.2, bump_scale=300)
M['yard'] = material('gtoYard', '#b19c80', 0.9, vary='#a28d71', vary_scale=30, bump=0.3, bump_scale=200)
M['scrub'] = material('gtoScrub', '#8d8a55', 0.9, vary='#7c7949', vary_scale=40, bump=0.4, bump_scale=200)
M['park'] = material('gtoPark', '#6f9343', 0.85, vary='#628638', vary_scale=30, bump=0.3, bump_scale=200)
M['rock'] = cavity(material('gtoRock', '#a3755d', 0.9, vary='#8e624c', vary_scale=30, bump=0.6, bump_scale=160), 0.02, 0.5)
M['strata'] = banded(material('gtoStrata', '#8f6a52', 0.9, vary='#7d5c46', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.628 / (1.6 * S), strength=0.5)
HOUSE_PAINTS = [material(name, colour, 0.8, vary=vary, vary_scale=24, bump=0.05, bump_scale=200) for name, colour, vary in (
    ('gtoOchre', '#dca23b', '#d0962f'), ('gtoTerracotta', '#c25a35', '#b4502d'), ('gtoPink', '#da7a8d', '#cd6e80'),
    ('gtoMagenta', '#b24a72', '#a54068'), ('gtoBlue', '#5f9ac4', '#548db7'), ('gtoTeal', '#3e8c86', '#357f79'),
    ('gtoGreen', '#82ad58', '#75a04c'), ('gtoOrange', '#e2843d', '#d57832'), ('gtoCream', '#ebdcb5', '#dfcfa7'),
    ('gtoPurple', '#8a6aa6', '#7e5e9a'), ('gtoRed', '#b23a30', '#a33329'), ('gtoYellow', '#e8c450', '#dcb744'))]
M['azotea'] = material('azoteaRed', '#a4604f', 0.85, vary='#955444', vary_scale=30)
M['concrete'] = material('roofConcrete', '#b8b1a6', 0.85, vary='#aaa398', vary_scale=30)
M['roofGrey'] = material('roofGrey', '#948d84', 0.85, vary='#878077', vary_scale=30)
M['roofOchre'] = material('roofOchre', '#b99b72', 0.85, vary='#ab8d65', vary_scale=30)
M['pane'] = material('gtoWindow', '#3a3430', 0.5)
M['ironwork'] = material('ironwork', '#2b2a29', 0.5, metallic=0.5)
M['tank'] = material('waterTank', '#262626', 0.5)
M['basilica'] = cavity(material('basilicaYellow', '#e2a92e', 0.75, vary='#d79d25', vary_scale=24), 0.02, 0.55)
M['basilicaTrim'] = material('basilicaRed', '#a8352b', 0.7, vary='#9a2f26', vary_scale=24)
M['domeRed'] = banded(material('domeTiles', '#c3502e', 0.6, vary='#b44628', vary_scale=14), 'Z', 0.314 / (0.5 * S), strength=0.3)
M['university'] = cavity(material('universityWhite', '#f1eee6', 0.7, vary='#e7e3d9', vary_scale=24), 0.02, 0.55)
M['cantera'] = cavity(material('canteraPink', '#c99c88', 0.8, vary='#bc8f7b', vary_scale=24, bump=0.1, bump_scale=200), 0.02, 0.5)
M['canteraGreen'] = cavity(material('canteraGreen', '#7f8f74', 0.8, vary='#738369', vary_scale=24, bump=0.1, bump_scale=200), 0.02, 0.5)
M['theatre'] = cavity(material('teatroStone', '#a8705e', 0.8, vary='#9a6453', vary_scale=24, bump=0.1, bump_scale=200), 0.02, 0.5)
M['domeStone'] = cavity(material('companiaDome', '#b7aea3', 0.8, vary='#a9a095', vary_scale=24, bump=0.1, bump_scale=200), 0.02, 0.5)
M['statue'] = material('pipilaStone', '#c09180', 0.8, vary='#b28373', vary_scale=20, bump=0.1, bump_scale=300)
M['laurel'] = material('laurelCanopy', '#3c6a2e', 0.8, vary='#335d27', vary_scale=14, bump=0.4, bump_scale=90)
M['kiosk'] = material('kioskGreen', '#3f5d47', 0.5, metallic=0.3)
M['cabin'] = material('funicularCabin', '#c83a2c', 0.5)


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


def clip_half(pts, nx, ny, d):
    """The polygon cut to the half-plane nx*x + ny*y >= d."""
    out = []
    for i in range(len(pts)):
        p, q = pts[i - 1], pts[i]
        sp, sq = nx * p[0] + ny * p[1] - d, nx * q[0] + ny * q[1] - d
        if sq >= 0:
            if sp < 0:
                t = sp / (sp - sq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            out.append(q)
        elif sp >= 0:
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def clip_circle(pts, r):
    """A polygon cut to the circle of radius r (against a 256-gon)."""
    out = list(pts)
    for k in range(256):
        a = 2 * math.pi * (k + 0.5) / 256
        out = clip_half(out, -math.cos(a), -math.sin(a), -r * math.cos(math.pi / 256))
        if len(out) < 3:
            return []
    return out


# the real ground: the terrain tiles read on a four-metre grid, drawn out to the one-metre grid and smoothed
elev = elevation('gto', 15)
COARSE = np.arange(GX0, GX0 + STEP * NG + 4.0, 4.0)
KLAT, KLON = 1.0 / 111320.0, 1.0 / (111320.0 * math.cos(math.radians(LAT0)))
DEMC = np.array([[elev(LAT0 + (y + MID[1]) * KLAT, LON0 + (x + MID[0]) * KLON) for x in COARSE] for y in COARSE])
fi = (AX - GX0) / 4.0
i0 = np.clip(np.floor(fi).astype(int), 0, len(COARSE) - 2)
ti = fi - i0
ROWS = DEMC[:, i0] * (1 - ti) + DEMC[:, i0 + 1] * ti
DEM = blur(ROWS[i0, :] * (1 - ti)[:, None] + ROWS[i0 + 1, :] * ti[:, None], 5)
in_disc = np.hypot(XX, YY) < RC
ZERO = float(DEM[in_disc].min()) - 4.0         # the turf: well under the valley's floor, so the base's edge is cut earth all round
HEIGHT = DEM - ZERO
DY, DX = np.gradient(HEIGHT, STEP)
SLOPE = np.hypot(DX, DY)

NAMED = {'Basilica Colegiata Nuestra Señora de Guanajuato': 'basilica', 'Edificio Central Universidad de Guanajuato': 'university',
         'Templo de la Compañía de Jesus': 'compania', 'Teatro Juárez': 'teatro'}
BUILDINGS = []
for b in PLAN['buildings']:
    pts = cleaned(b['pts'])
    if b['closed'] and len(pts) > 2 and b['tags'].get('building') not in ('roof',):
        BUILDINGS.append({'pts': pts, 'tags': b['tags'], 'kind': NAMED.get(b['tags'].get('name'), 'church' if b['tags'].get('building') in ('church', 'cathedral', 'chapel') else 'house')})
built = filled([b['pts'] for b in BUILDINGS])
ROADS = [r for r in PLAN['roads'] if r['tags'].get('tunnel') not in ('yes', 'building_passage') and r['tags'].get('layer', '0') != '-1']
STREETS = [cleaned(r['pts']) for r in ROADS if r['tags'].get('highway') in ('residential', 'tertiary', 'unclassified', 'service', 'living_street')]
ALLEYS = [cleaned(r['pts']) for r in ROADS if r['tags'].get('highway') in ('pedestrian', 'footway', 'steps', 'path')]
TO_STREET, TO_ALLEY = distance(STREETS), distance(ALLEYS)
on_street, on_alley = (TO_STREET < 3.2) & ~built, (TO_ALLEY < 1.3) & ~built


def greens(test):
    return [cleaned(g['pts']) for g in PLAN['green'] if len(g['pts']) > 2 and test(g['tags'])]


PAVED = filled(greens(lambda t: t.get('highway') == 'pedestrian' or t.get('place') == 'square' or t.get('amenity') == 'parking'
                      or t.get('name') in ('Jardin de la Unión', 'Plaza mirador del Pipila')))
PARK = filled(greens(lambda t: t.get('leisure') == 'park' and t.get('name') not in ('Jardin de la Unión', 'Plaza mirador del Pipila')))
WILD = filled(greens(lambda t: t.get('natural') == 'scrub' or t.get('landuse') == 'forest'))
JARDIN = next(cleaned(g['pts']) for g in PLAN['green'] if g['tags'].get('name') == 'Jardin de la Unión')
PIPILA = next(cleaned(g['pts']) for g in PLAN['green'] if g['tags'].get('name') == 'Plaza mirador del Pipila')

# Where OpenStreetMap draws no houses on the valley's sides (off the plazas, the parks and the hills' scrub),
# small houses in the town's colours fill the slopes as they do, each set along the slope's contour.
FREE = (np.hypot(XX, YY) < RC - 2.0) & ~grow(built, 2) & (TO_STREET > 4.5) & (TO_ALLEY > 2.4) & ~grow(PAVED | PARK | WILD, 2)
taken = np.zeros(XX.shape, dtype=bool)


class Frame:
    """A building's own frame: u along its long side, v across, about its middle."""

    def __init__(self, angle, cx, cy):
        self.a, self.cx, self.cy = angle, cx, cy
        self.c, self.s = math.cos(angle), math.sin(angle)

    def at(self, u, v):
        return (self.cx + u * self.c - v * self.s, self.cy + u * self.s + v * self.c)


def frame_of(pts):
    """The outline's long axis: its angle and its extent (u0, u1, v0, v1) along it and across it."""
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
    return a, (u0, u1, v0, v1)


def frame_box(pts):
    a, (u0, u1, v0, v1) = frame_of(pts)
    c, s_ = math.cos(a), math.sin(a)
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    return Frame(a, um * c - vm * s_, um * s_ + vm * c), (u1 - u0) / 2, (v1 - v0) / 2


def grid_index(x, y):
    return min(NG - 1, max(0, round((y - GX0) / STEP))), min(NG - 1, max(0, round((x - GX0) / STEP)))


def fits(f, A, B, rise):
    """Whether the rectangle +-A by +-B in frame f, with a metre round it, is free and rises less than `rise` metres."""
    heights = []
    for i in range(7):
        for j in range(7):
            r, c = grid_index(*f.at((A + 1.0) * (i / 3 - 1), (B + 1.0) * (j / 3 - 1)))
            if not FREE[r, c] or taken[r, c]:
                return False
            heights.append(HEIGHT[r, c])
    return max(heights) - min(heights) < rise


def mark(mask, f, u0, u1, v0, v1):
    corners = [f.at(u, v) for u in (u0, u1) for v in (v0, v1)]
    j0, i0_ = grid_index(min(p[0] for p in corners), min(p[1] for p in corners))
    j1, i1_ = grid_index(max(p[0] for p in corners), max(p[1] for p in corners))
    X, Y = XX[j0:j1 + 1, i0_:i1_ + 1] - f.cx, YY[j0:j1 + 1, i0_:i1_ + 1] - f.cy
    U, V = X * f.c + Y * f.s, -X * f.s + Y * f.c
    mask[j0:j1 + 1, i0_:i1_ + 1] |= (U >= u0) & (U <= u1) & (V >= v0) & (V <= v1)


FILLERS = []
for i in range(-90, 91):
    for j in range(-90, 91):
        x, y = 3.0 * i, 3.0 * j
        if math.hypot(x, y) > RC - 6.0 or not cell(FREE, x, y):
            continue
        a = math.atan2(float(cell(DY, x, y)), float(cell(DX, x, y))) + math.pi / 2       # along the contour
        A, B = rng.choice(((5.0, 4.0), (4.0, 3.5), (6.0, 4.0)))
        f = Frame(a, x, y)
        if fits(f, A, B, 3.5):
            mark(taken, f, -A - 1.0, A + 1.0, -B - 1.0, B + 1.0)
            mark(built, f, -A, A, -B, B)
            FILLERS.append((f, A, B))

# what the ground is: 0 the hills' scrub, 1 street cobbles, 2 flagstones (callejones and plazas), 3 the yards
# between the houses, 4 the parks' grass (5 is the red rock of a steep bank)
TOWN = grow(built, 6)
LABEL = np.where(TOWN, 3, 0)
LABEL = np.where(PARK, 4, LABEL)
LABEL = np.where(on_alley | PAVED, 2, LABEL)
LABEL = np.where(on_street, 1, LABEL)
L_L, B_L, T_L = LABEL.tolist(), built.tolist(), TOWN.tolist()


def ground(x, y):
    return at(HEIGHT, x, y)


def materials_of(nz, x, y):
    label = LABEL[np.clip(np.round((y - GX0) / STEP).astype(int), 0, NG - 1), np.clip(np.round((x - GX0) / STEP).astype(int), 0, NG - 1)]
    return np.where((nz < 0.6) & (label != 1), 5, label)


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
land = polar_ground('ground', [M['scrub'], M['cobbles'], M['flags'], M['yard'], M['park'], M['rock']], 330, SEGS)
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


def parapet(mat, pts, z, h, t=0.25):
    for (ax, ay), (bx, by), L, (nx, ny) in edges_of(pts):
        prism(mat, [(ax, ay), (bx, by), (bx - nx * t, by - ny * t), (ax - nx * t, ay - ny * t)], z, z + h)


def openings(pts, base, storeys, storey_h, frame_mat):
    """The windows down every side: tall doors and shop fronts on the ground floor, framed windows above
    with an iron balcony under each."""
    for (ax, ay), (bx, by), L, (nx, ny) in edges_of(pts):
        n = int(L / 3.4)
        if n < 1:
            continue
        dx, dy = (bx - ax) / L, (by - ay) / L
        for k in range(n):
            t = (k + 0.5) * L / n
            cx, cy = ax + dx * t, ay + dy * t
            if not in_tile(cx, cy, 1.5):        # nothing hangs over the base's edge
                continue
            f = Frame(math.atan2(-nx, ny), cx, cy)      # u along the wall, v out of it (the outward normal)
            for s in range(storeys):
                z0 = base + s * storey_h
                if s == 0:
                    box(M['pane'], f, -0.65, 0.65, -0.1, 0.06, z0 + 0.3, z0 + 2.6)
                    continue
                box(frame_mat, f, -0.75, 0.75, -0.1, 0.08, z0 + 0.7, z0 + 3.0)
                box(M['pane'], f, -0.55, 0.55, -0.1, 0.13, z0 + 0.85, z0 + 2.8)
                box(M['ironwork'], f, -0.8, 0.8, -0.1, 0.55, z0 + 0.6, z0 + 0.75)
                box(M['ironwork'], f, -0.8, 0.8, 0.5, 0.55, z0 + 0.75, z0 + 1.6)


def building(pts, base, top, paint, frame_mat, storey_h, roof):
    """Walls from below the ground's lowest point to `top`, a flat roof behind a parapet, and each
    storey's openings from `base` up."""
    pts = ccw(pts)
    prism(paint, pts, lowest(pts) - 1.0, top)
    roof_slab(roof, pts, top + 0.02)
    parapet(paint, pts, top, 0.9)
    openings(pts, base, int((top - base) / storey_h + 0.01), storey_h, frame_mat)


ROOFS = (M['azotea'], M['azotea'], M['concrete'], M['roofGrey'], M['roofOchre'])


def house(pts, storeys, paint, frame_mat):
    """A town house, often with a black water tank on its roof. A small one stands over the highest
    ground it's on, stepping down the slope below it; a big one on a slope is cut into the hill
    half way up, so its downhill wall isn't a cliff."""
    lo, hi = lowest(pts), highest(pts)
    base = (hi if abs(signed_area(pts)) < 150.0 or hi - lo < 4.0 else (lo + hi) / 2) + 0.2
    top = base + storeys * 3.6
    building(pts, base, top, paint, frame_mat, 3.6, rng.choice(ROOFS))
    mx, my = middle(pts)
    if abs(signed_area(pts)) > 40.0 and rng.random() < 0.45:
        post(M['tank'], mx + rng.uniform(-1.0, 1.0), my + rng.uniform(-1.0, 1.0), top, top + 1.6, 0.75)


def octagon(x, y, r):
    return [(x + r * math.cos(k * math.pi / 4), y + r * math.sin(k * math.pi / 4)) for k in range(8)]


def cross(x, y, z, h=2.4):
    post(M['ironwork'], x, y, z, z + h, 0.09, segs=6)
    box(M['ironwork'], Frame(0.0, x, y), -0.6, 0.6, -0.08, 0.08, z + h * 0.62, z + h * 0.72)


def cupola(x, y, z, r, drum_h, drum_mat, dome_mat, trim, squash=1.2):
    """An octagonal drum r in radius on a roof at z, a dark window in each face, a cornice, the dome, its
    lantern and cross."""
    prism(drum_mat, octagon(x, y, r), z - 0.5, z + drum_h)
    ri = r * math.cos(math.pi / 8)
    for k in range(8):
        f = Frame((k + 0.5) * math.pi / 4 - math.pi / 2, x, y)        # u along the face, v out of it
        box(M['pane'], f, -r * 0.16, r * 0.16, ri - 0.2, ri + 0.12, z + drum_h * 0.25, z + drum_h * 0.8)
    prism(trim, octagon(x, y, r * 1.07), z + drum_h, z + drum_h + 0.5)
    dome(dome_mat, x, y, z + drum_h + 0.5, r * 0.92, squash)
    crown = z + drum_h + 0.5 + r * 0.92 * squash
    prism(drum_mat, octagon(x, y, r * 0.2), crown - 0.4, crown + r * 0.4)
    dome(dome_mat, x, y, crown + r * 0.4, r * 0.21, 1.3)
    cross(x, y, crown + r * 0.4 + r * 0.21 * 1.3 - 0.1)


def tower(mat, trim, dome_mat, f, u, v, w, z0, z1):
    """A square bell tower w wide at (u, v) in frame f, from z0 to z1; then its belfry, a dark arch on each
    side; a cornice, and a little dome with a cross."""
    box(mat, f, u - w / 2, u + w / 2, v - w / 2, v + w / 2, z0, z1)
    box(trim, f, u - w / 2 - 0.3, u + w / 2 + 0.3, v - w / 2 - 0.3, v + w / 2 + 0.3, z1, z1 + 0.5)
    q, b0 = w * 0.42, z1 + 0.5
    b1 = b0 + w * 0.85
    box(mat, f, u - q, u + q, v - q, v + q, b0, b1)
    for s in (-1, 1):
        box(M['pane'], f, u + s * q - 0.12, u + s * q + 0.12, v - q * 0.5, v + q * 0.5, b0 + w * 0.12, b1 - w * 0.1)
        box(M['pane'], f, u - q * 0.5, u + q * 0.5, v + s * q - 0.12, v + s * q + 0.12, b0 + w * 0.12, b1 - w * 0.1)
    box(trim, f, u - q - 0.25, u + q + 0.25, v - q - 0.25, v + q + 0.25, b1, b1 + 0.45)
    cx, cy = f.at(u, v)
    dome(dome_mat, cx, cy, b1 + 0.45, q * 0.85, 1.25)
    cross(cx, cy, b1 + 0.45 + q * 0.85 * 1.25 - 0.1)


def pediment(mat, f, u0, u1, v0, v1, z, rise):
    """A triangular gable across u0..u1 in frame f, rise tall, v0..v1 deep."""
    bm_ = mesh_for(mat)
    add_prism(bm_, [bm_.verts.new(P(*f.at(u, v0), z + h)) for u, h in ((u0, 0.0), (u1, 0.0), ((u0 + u1) / 2, rise))],
              [bm_.verts.new(P(*f.at(u, v1), z + h)) for u, h in ((u0, 0.0), (u1, 0.0), ((u0 + u1) / 2, rise))])


def stairs(mat, f, u0, u1, v0, v1, z0, z1, n):
    """A flight of n steps in frame f climbing along v from v0 (at z0) to v1 (at z1), u0..u1 wide."""
    d, h = (v1 - v0) / n, (z1 - z0) / n
    profile = [(v0, z0 - 1.5)]
    for k in range(n):
        profile += [(v0 + k * d, z0 + (k + 1) * h), (v0 + (k + 1) * d, z0 + (k + 1) * h)]
    profile.append((v1, z0 - 1.5))
    bm_ = mesh_for(mat)
    add_prism(bm_, [bm_.verts.new(P(*f.at(u0, v), z)) for v, z in profile], [bm_.verts.new(P(*f.at(u1, v), z)) for v, z in profile])


def incline(mat, f, u0, u1, v0, v1, z_at, h):
    """A box in frame f h tall whose floor follows the slope z_at(u)."""
    bm_ = mesh_for(mat)
    corners = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    add_prism(bm_, [bm_.verts.new(P(*f.at(u, v), z_at(u))) for u, v in corners], [bm_.verts.new(P(*f.at(u, v), z_at(u) + h)) for u, v in corners])


def slits(pts, z0, z1):
    """A church's tall windows, dark, every six metres down each side."""
    for (ax, ay), (bx, by), L, (nx, ny) in edges_of(pts):
        n = int(L / 6.0)
        for k in range(n):
            t = (k + 0.5) * L / n
            f = Frame(math.atan2(-nx, ny), ax + (bx - ax) * t / L, ay + (by - ay) * t / L)
            box(M['pane'], f, -0.55, 0.55, -0.1, 0.1, z0, z1)


def oriented(pts, front):
    """The outline's frame turned so that +u runs toward `front`, a point off the end its facade is at."""
    f, A, B = frame_box(pts)
    if (front[0] - f.cx) * f.c + (front[1] - f.cy) * f.s < 0:
        f = Frame(f.a + math.pi, f.cx, f.cy)
    return f, A, B


def facade(f, A, fv, fw, base, top, wall, retablo, gable):
    """A church's front at u = A in frame f, fw either side of v = fv: the carved stone retablo round the
    portal and the choir window, and the gable over the roof's parapet with its cross."""
    box(retablo, f, A - 0.05, A + 0.3, fv - min(5.0, fw * 0.55), fv + min(5.0, fw * 0.55), base, top + gable - 1.0)
    box(M['pane'], f, A + 0.25, A + 0.42, fv - 1.4, fv + 1.4, base, base + 5.2)
    box(M['pane'], f, A + 0.25, A + 0.42, fv - 0.9, fv + 0.9, base + 8.5, base + 11.0)
    box(wall, f, A - 1.2, A + 0.05, fv - fw, fv + fw, top, top + gable)
    box(wall, f, A - 1.2, A + 0.05, fv - fw * 0.4, fv + fw * 0.4, top + gable, top + gable + 2.2)
    cross(*f.at(A - 0.6, fv), top + gable + 2.2)


def church(pts, front, height, wall, trim, retablo, dome_mat, dome_u, dome_r, fw, fv=0.0, towers=()):
    """A church: its walls and flat vaulted roof behind a parapet, tall windows, the facade toward
    `front`, bell towers at its corners (sides +1, -1 of the facade), a dome over the crossing at dome_u."""
    pts = ccw(pts)
    f, A, B = oriented(pts, front)
    base = highest(pts) + 0.2
    top = base + height
    prism(wall, pts, lowest(pts) - 1.0, top)
    roof_slab(M['azotea'], pts, top + 0.02)
    parapet(trim, pts, top, 0.9)
    slits(pts, base + height * 0.45, base + height * 0.8)
    facade(f, A, fv, fw, base, top, wall, retablo, 3.5)
    tw = min(6.0, fw * 0.55)
    for side in towers:
        tower(wall, trim, dome_mat, f, A - tw / 2 + 0.4, fv + side * (fw - tw / 2 + 0.4), tw, base, top + 7.0)
    cupola(*f.at(dome_u, 0.0), top, dome_r, dome_r * 0.75, wall, dome_mat, trim)


def building_named(kind):
    return next(b['pts'] for b in BUILDINGS if b['kind'] == kind)


# ------------------------------------------------------------------ the Basilica over the Plaza de la Paz
bpts = ccw(building_named('basilica'))
fb, _, _ = oriented(bpts, (-40.0, 30.0))
b_base = highest(bpts) + 0.2
b_top = b_base + 17.0
prism(M['basilica'], bpts, lowest(bpts) - 1.0, b_top)
roof_slab(M['azotea'], bpts, b_top + 0.02)
parapet(M['basilicaTrim'], bpts, b_top, 1.0)
slits(bpts, b_base + 8.0, b_base + 14.0)
facade(fb, 30.0, -0.5, 5.4, b_base, b_top, M['basilica'], M['cantera'], 4.5)
for u, v in ((22.3, 9.8), (21.9, -9.4)):
    tower(M['basilica'], M['basilicaTrim'], M['domeRed'], fb, u, v, 8.2, b_base, b_base + 31.0)
cupola(*fb.at(-4.0, 1.5), b_top, 7.0, 6.0, M['basilica'], M['domeRed'], M['basilicaTrim'])
for u, v in ((-22.0, 12.0), (-8.0, -13.0)):
    cupola(*fb.at(u, v), b_top, 2.6, 2.4, M['basilica'], M['domeRed'], M['basilicaTrim'])
plaza_z = float(ground(*fb.at(35.0, -0.5)))
if b_base - plaza_z > 0.4:
    fs = Frame(fb.a + math.pi / 2, *fb.at(32.5, -0.5))          # climbing from the plaza to the portal
    stairs(M['flags'], fs, -8.0, 8.0, -2.5, 2.5, plaza_z, b_base, 6)

# the Monument to Peace in the Plaza de la Paz: a bronze figure on a tall stone pedestal
PEACE = (-38.0, 62.0)
pz = float(ground(*PEACE))
fp = Frame(0.0, *PEACE)
box(M['cantera'], fp, -2.2, 2.2, -2.2, 2.2, pz - 0.5, pz + 1.2)
box(M['cantera'], fp, -1.5, 1.5, -1.5, 1.5, pz + 1.2, pz + 6.5)
box(M['cantera'], fp, -1.8, 1.8, -1.8, 1.8, pz + 6.5, pz + 7.1)


# ------------------------------------------------------------------ the University: the stairway between its wings up to the portico
upts = ccw(building_named('university'))
fu = Frame(0.0, 29.0, 132.0)                    # u east, v north, from the top of the stairway
u_street = float(ground(29.0, 107.0))
u_land = u_street + 12.0
main = clip_half(upts, 0.0, 1.0, 132.0)
building(main, u_land, u_land + 15.0, M['university'], M['cantera'], 5.0, M['roofGrey'])
box(M['university'], fu, -12.0, 12.0, 0.4, 14.0, u_land + 15.0, u_land + 19.0)       # the attic over the entrance
box(M['cantera'], fu, -12.3, 12.3, 0.1, 14.3, u_land + 19.0, u_land + 19.6)
for nx in (-1.0, 1.0):
    wing = clip_half(clip_half(upts, 0.0, -1.0, -132.0), nx, 0.0, nx * (29.0 + nx * 10.0))
    building(wing, u_street + 0.2, u_street + 12.6, M['university'], M['cantera'], 4.1, M['concrete'])
stairs(M['flags'], fu, -9.95, 9.95, -22.0, -4.5, u_street, u_land, 20)
box(M['flags'], fu, -9.95, 9.95, -4.5, 0.3, u_street - 1.5, u_land)
for k in range(6):
    post(M['university'], *fu.at(-8.0 + 3.2 * k, -3.0), u_land, u_land + 12.0, 0.55, segs=12)
box(M['university'], fu, -9.6, 9.6, -4.0, 0.3, u_land + 12.0, u_land + 13.6)
pediment(M['university'], fu, -9.6, 9.6, -4.0, 0.3, u_land + 13.6, 4.2)


# ------------------------------------------------------------------ the churches
church(building_named('compania'), (85.0, 90.0), 18.0, M['cantera'], M['theatre'], M['theatre'], M['domeStone'], -15.0, 11.0, 14.0)
CHURCH_FRONTS = {'Templo San Diego de Alcalá': ((50.0, -40.0), dict(fw=7.0, towers=(-1,), dome_u=4.0, dome_r=4.2, dome_mat=M['domeRed'])),
                 'Templo de San Francisco': ((150.0, -200.0), dict(fw=9.0, fv=-1.5, towers=(1,), dome_u=-4.0, dome_r=4.5, dome_mat=HOUSE_PAINTS[11])),
                 'Santa Casa de Loreto': ((160.0, -235.0), dict(fw=6.0, fv=-3.2, towers=(), dome_u=-6.0, dome_r=4.0, dome_mat=M['domeStone']))}
for b in BUILDINGS:
    if b['kind'] == 'church' and all(in_tile(x, y, 3.0) for x, y in b['pts']):
        front, extra = CHURCH_FRONTS[b['tags']['name']]
        church(b['pts'], front, 15.0, M['cantera'], M['theatre'], M['theatre'], **extra)


# ------------------------------------------------------------------ Teatro Juárez: its stairs, the portico's columns and the bronze muses
tpts = ccw(building_named('teatro'))
ft, _, _ = oriented(tpts, (80.0, -50.0))
t_base = float(ground(*ft.at(42.5, 0.0))) + 0.2
t_body = clip_half(tpts, -ft.c, -ft.s, -(ft.cx * ft.c + ft.cy * ft.s + 32.5))
building(t_body, t_base, t_base + 17.0, M['theatre'], M['canteraGreen'], 5.6, M['concrete'])
box(M['theatre'], ft, -30.0, 0.0, -10.0, 10.0, t_base + 17.0, t_base + 23.0)
roof_slab(M['concrete'], [ft.at(-30.0, -10.0), ft.at(0.0, -10.0), ft.at(0.0, 10.0), ft.at(-30.0, 10.0)], t_base + 23.02)
stairs(M['canteraGreen'], Frame(ft.a + math.pi / 2, *ft.at(39.6, 0.0)), -11.2, 11.2, -2.1, 2.1, t_base - 0.2, t_base + 4.0, 8)
box(M['canteraGreen'], ft, 32.3, 37.5, -11.2, 11.2, t_base - 1.0, t_base + 4.0)
for k in range(10):
    post(M['canteraGreen'], *ft.at(36.4, -10.0 + 20.0 * k / 9), t_base + 4.0, t_base + 14.0, 0.55, segs=12)
box(M['canteraGreen'], ft, 32.3, 37.4, -11.4, 11.4, t_base + 14.0, t_base + 16.0)
box(M['canteraGreen'], ft, 36.7, 37.3, -11.4, 11.4, t_base + 16.0, t_base + 16.9)
MUSES = [(ft.at(37.0, -9.5 + 19.0 * k / 7), t_base + 16.9) for k in range(8)]


# ------------------------------------------------------------------ the town: every other house OpenStreetMap draws, then the slopes' small houses
FRAMES = (M['white'], M['white'], M['white'], M['cantera'], M['university'])
for b in BUILDINGS:
    whole_church = b['kind'] == 'church' and all(in_tile(x, y, 3.0) for x, y in b['pts'])
    if b['kind'] not in ('house', 'church') or whole_church:
        continue
    pts = clip_circle(b['pts'], RC - 0.3)
    if len(pts) < 3 or abs(signed_area(pts)) < 6.0:
        continue
    levels = b['tags'].get('building:levels', '')
    storeys = int(levels) if levels.isdigit() else rng.choice((1, 2, 2, 2, 3, 3))
    house(pts, max(1, min(storeys, 5)), rng.choice(HOUSE_PAINTS), rng.choice(FRAMES))
for f, A, B in FILLERS:
    house([f.at(-A, -B), f.at(A, -B), f.at(A, B), f.at(-A, B)], rng.choice((1, 2, 2, 3)), rng.choice(HOUSE_PAINTS), rng.choice(FRAMES))
print('HOUSES', sum(1 for b in BUILDINGS if b['kind'] == 'house'), 'from the map and', len(FILLERS), 'on the slopes')


# ------------------------------------------------------------------ the Jardín de la Unión's bandstand
jx, jy = middle(JARDIN)
jz = float(ground(jx, jy))
prism(M['flags'], octagon(jx, jy, 4.6), jz - 0.5, jz + 1.2)
for k in range(8):
    post(M['kiosk'], *octagon(jx, jy, 4.2)[k], jz + 1.2, jz + 4.6, 0.12, segs=6)
prism(M['kiosk'], octagon(jx, jy, 4.9), jz + 4.6, jz + 5.0)
lathe('kioskRoof', M['kiosk'], [(0.0, 0.0), (4.9 * S, 0.0), (0.7 * S, 1.9 * S), (0.0, 2.3 * S)], (jx * S, jy * S, G + (jz + 5.0) * S), segs=16)
post(M['kiosk'], jx, jy, jz + 7.1, jz + 7.9, 0.18, segs=8)


# ------------------------------------------------------------------ El Pípila's pedestal over the town
PIP = (-106.09, -193.16)
PIP_FACING = math.atan2(40.0 - PIP[1], 10.0 - PIP[0])          # toward the Basilica
pip_z = float(ground(*PIP))
fpi = Frame(PIP_FACING, *PIP)
box(M['flags'], fpi, -7.5, 7.5, -7.5, 7.5, pip_z - 1.0, pip_z + 1.2)
box(M['statue'], fpi, -5.4, 5.4, -5.4, 5.4, pip_z + 1.2, pip_z + 3.4)
box(M['statue'], fpi, -3.6, 3.6, -3.6, 3.6, pip_z + 3.4, pip_z + 10.4)
box(M['statue'], fpi, -4.1, 4.1, -4.1, 4.1, pip_z + 10.4, pip_z + 11.0)


# ------------------------------------------------------------------ the funicular up the hill
FB, FT = (23.01, -138.22), (-38.71, -195.98)
F_LEN = math.dist(FB, FT)
ff = Frame(math.atan2(FT[1] - FB[1], FT[0] - FB[0]), *FB)
zb, zt = float(ground(*FB)) + 0.3, float(ground(*FT)) + 0.3


def rail_z(u):
    return zb + (zt - zb) * u / F_LEN


incline(M['concrete'], ff, 0.0, F_LEN, -1.8, 1.8, lambda u: rail_z(u) - 0.8, 0.8)
for s in (-1, 1):
    incline(M['ironwork'], ff, 0.0, F_LEN, s * 0.75 - 0.06, s * 0.75 + 0.06, rail_z, 0.16)
for k in range(1, int(F_LEN / 5.0)):
    u = 5.0 * k
    gz = float(ground(*ff.at(u, 0.0)))
    if rail_z(u) - 0.8 - gz > 0.6:
        box(M['concrete'], ff, u - 0.4, u + 0.4, -1.2, 1.2, gz - 0.5, rail_z(u) - 0.8)
c0 = 0.42 * F_LEN
incline(M['cabin'], ff, c0, c0 + 7.0, -1.3, 1.3, lambda u: rail_z(u) + 0.25, 3.2)
incline(M['pane'], ff, c0 + 0.5, c0 + 6.5, -1.36, 1.36, lambda u: rail_z(u) + 1.55, 1.2)
box(M['ironwork'], ff, c0 + 0.6, c0 + 6.4, -1.0, 1.0, rail_z(c0 + 7.0) + 3.2, rail_z(c0 + 7.0) + 3.45)
for u0, u1, top in ((-7.0, 0.5, zb + 5.0), (F_LEN - 1.0, F_LEN + 7.0, zt + 4.5)):
    station = [ff.at(u0, -4.0), ff.at(u1, -4.0), ff.at(u1, 4.0), ff.at(u0, 4.0)]
    building(station, top - 4.5, top, HOUSE_PAINTS[8], M['white'], 4.5, M['azotea'])

for name, (bm_, mat) in MESHES.items():
    finish(f'built_{name}', bm_, mat, smooth_sides=False)


# ------------------------------------------------------------------ the statues (the scans)
STATUES = []


def scan_mesh(folder, cut, turn, mat):
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=turn, height=S, z=0.0, mat=mat, report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIGURES = {'pipila': scan_mesh('st-cyril', 0.2, 180.0, M['statue']), 'muse': scan_mesh('madonnina', 0.34, 0.0, M['bronze'])}


def statue(figure, x, y, z, height_, facing):
    """A statue `height_` metres tall standing at (x, y, z), facing `facing` radians (0 east)."""
    ob = bpy.data.objects.new(f'statue{len(STATUES)}', FIGURES[figure])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(height_, 4)
    STATUES.append(ob)


statue('pipila', *PIP, pip_z + 11.0, 17.0, PIP_FACING)
for (mx, my), mz in MUSES:
    statue('muse', mx, my, mz, 2.6, ft.a)
statue('muse', *PEACE, pz + 7.1, 3.4, math.atan2(40.0 - PEACE[1], 10.0 - PEACE[0]))


# ------------------------------------------------------------------ the Jardín's clipped laurels, the parks' trees, the hills' scrub
M['mesquite'] = material('mesquite', '#6e7a3c', 0.85, vary='#5f6b33', vary_scale=14, bump=0.4, bump_scale=90)
M['eucalyptus'] = material('eucalyptus', '#5d7b50', 0.8, vary='#506c45', vary_scale=14, bump=0.4, bump_scale=90)
CROWNS = {'laurel': [], 'leaf': [], 'mesquite': [], 'eucalyptus': []}
TRUNKS = []
jitter = np.random.default_rng(11)
JARDIN_IN = filled([JARDIN])
FOREST = filled(greens(lambda t: t.get('landuse') == 'forest'))
B_NEAR = grow(built, 3) | (distance([[(23.01, -138.22), (-38.71, -195.98)]]) < 4.5)
L_JARDIN, L_FOREST, L_NEAR, L_PARK = JARDIN_IN.tolist(), FOREST.tolist(), B_NEAR.tolist(), PARK.tolist()


def sow(spacing, keep):
    """Points on a jittered grid `spacing` metres apart where keep(x, y) holds."""
    g = np.arange(-RC, RC, spacing)
    gx, gy = np.meshgrid(g, g)
    gx = gx + jitter.uniform(-0.4, 0.4, gx.shape) * spacing
    gy = gy + jitter.uniform(-0.4, 0.4, gy.shape) * spacing
    ok = np.hypot(gx, gy) < RC - 4.0
    return [(float(x), float(y)) for x, y in zip(gx[ok], gy[ok]) if keep(x, y)]


for x, y in sow(3.4, lambda x, y: cell(L_JARDIN, x, y) and math.hypot(x - jx, y - jy) > 8.5):
    z = float(ground(x, y))
    CROWNS['laurel'].append((P(x, y, z + 5.6), rng.uniform(2.6, 3.2) * S, 0.55))
    TRUNKS.append((x, y, z, z + 4.2))
for x, y in sow(6.5, lambda x, y: cell(L_PARK, x, y) and not cell(L_NEAR, x, y)):
    if rng.random() < 0.7:
        z, r = float(ground(x, y)), rng.uniform(2.6, 3.6)
        CROWNS['leaf'].append((P(x, y, z + r * 1.4), r * S, 0.85))
        TRUNKS.append((x, y, z, z + r))
for x, y in sow(5.5, lambda x, y: cell(L_FOREST, x, y) and not cell(L_NEAR, x, y) and not cell(PAVED, x, y)):
    if rng.random() < 0.75:
        z, r = float(ground(x, y)), rng.uniform(2.4, 3.4)
        CROWNS['eucalyptus'].append((P(x, y, z + r * 1.8), r * S, 1.25))
        TRUNKS.append((x, y, z, z + r * 1.2))
for x, y in sow(7.5, lambda x, y: cell(L_L, x, y) == 0 and not cell(L_NEAR, x, y) and not cell(L_FOREST, x, y)):
    if rng.random() < 0.45:
        z, r = float(ground(x, y)), rng.uniform(1.6, 2.8)
        CROWNS['mesquite'].append((P(x, y, z + r * 0.55), r * S, 0.7))
for x, y in sow(8.0, lambda x, y: cell(L_L, x, y) == 3 and not cell(B_L, x, y) and not cell(L_NEAR, x, y)):
    if rng.random() < 0.15:
        z, r = float(ground(x, y)), rng.uniform(2.0, 3.0)
        CROWNS['leaf'].append((P(x, y, z + r * 1.3), r * S, 0.85))
        TRUNKS.append((x, y, z, z + r))
print('TREES', {k: len(v) for k, v in CROWNS.items()})
for name, blobs in CROWNS.items():
    blob_cloud(f'{name}Crowns', M[name], blobs, subdivisions=1)
for x, y, z0, z1 in TRUNKS:
    post(M['trunk'], x, y, z0 - 0.3, z1, 0.22, segs=6)
finish('trunks', MESHES.pop(M['trunk'].name)[0], M['trunk'], smooth_sides=False)


# ------------------------------------------------------------------ people in the plazas, the streets, on the stairway and at the mirador
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
PEOPLE = []


def someone(x, y, z):
    person(f'p{len(PEOPLE)}', x * S, y * S, rng.random() * 6.28, SHIRTS[len(PEOPLE) % 5], scale=PS, z=G + z * S)
    PEOPLE.append((x, y))


tries = 0
while len(PEOPLE) < 100 and tries < 40000:
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not in_tile(x, y, 3.0) or cell(L_L, x, y) not in (1, 2) or cell(B_L, x, y) or cell(L_JARDIN, x, y):
        continue
    if cell(L_L, x, y) == 1 and rng.random() < 0.55:
        continue
    someone(x, y, float(ground(x, y)))
for k in (3, 7, 8, 12, 16):
    someone(*fu.at(rng.uniform(-8.0, 8.0), -22.0 + (k + 0.5) * 17.5 / 20), u_street + 0.6 * (k + 1))
for a in (0.3, 1.4, 2.6, 3.9, 5.1):
    someone(PIP[0] + 9.5 * math.cos(a), PIP[1] + 9.5 * math.sin(a), float(ground(PIP[0] + 9.5 * math.cos(a), PIP[1] + 9.5 * math.sin(a))))
print('PEOPLE', len(PEOPLE))

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, rim_cut] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('guanajuato')
