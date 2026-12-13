# The Old Town of Lijiang in the high-quality look (hq.py), laid out in metres from OpenStreetMap
# (osm-plan.json: the houses' outlines, the lanes, the Yuhe's west branch and the Mu Mansion's grounds,
# ODbL) on the real ground (Mapzen's terrain tiles in _sources/dem/), seen from the east-south-east up
# the Mu Mansion's axis to Lion Hill: in front the sea of dark tiled roofs over the Naxi town's two-storey
# houses, white below and timber above with lattice windows, their gables hung with the wooden fish,
# round courtyards paved like the lanes in grey and red flagstones; the canal of clear snow water
# between stone walls under its slab bridges, willows over it; the Mu Mansion: the stone archway, the
# gate, then hall after hall climbing the hill's slope on their stone terraces, red columns and
# lattice doors under hip-and-gable roofs with swept-up corners: the Council Hall (Yishi Ting) with its
# double eaves, the Wanjuan Lou, the Hufa Hall, the Guangbi Lou, the Yuyin Lou and the Sanqing Hall
# highest; Lion Hill dark with its old cypresses and pines, and on its summit Wangu Tower on its
# terrace, five storeys of red timber under its tiers of roofs; people in the lanes, the courtyards
# and on the tower's terrace.
# Run: blender -b --factory-startup -P lijiang.py -- lijiang-1024.png 1024 lijiang.blend [samples]
import os, sys, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from hq import *
import numpy as np

setup()
rng = random.Random(2603)
S = 0.00746             # metres to the tile's units
TURN = -92.0            # seen from the east-south-east, up the Mu Mansion's axis to Lion Hill
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale
PLAN = json.load(open(os.path.join(HERE, 'osm-plan.json'), encoding='utf-8'))
LAT0, LON0 = 26.8752, 100.2337
MID = (-175.0, -215.0)  # the tile's middle, metres east and north of (LAT0, LON0)


def lattice_material(name, paper, bar, cell):
    """Square lattice: panes of `paper` in a grid of `bar`-coloured bars, `cell` metres apart."""
    mat = ashlar(name, paper, bar, paper, cell, cell, S, rough=0.6)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.offset = 0.0
            node.inputs['Mortar Size'].default_value = 0.07 * S
    return mat


M['tileX'] = banded(material('naxiTileX', '#4a4e53', 0.62, vary='#41454a', vary_scale=14, bump=0.1, bump_scale=200), 'X', 0.314 / (0.4 * S), strength=0.5)
M['tileY'] = banded(material('naxiTileY', '#4a4e53', 0.62, vary='#41454a', vary_scale=14, bump=0.1, bump_scale=200), 'Y', 0.314 / (0.4 * S), strength=0.5)
M['ridge'] = material('naxiRidge', '#36393d', 0.6)
M['plaster'] = cavity(material('naxiPlaster', '#efe8d9', 0.75, vary='#e4dccb', vary_scale=24, bump=0.05, bump_scale=200), 0.02, 0.5)
M['timber'] = cavity(material('naxiTimber', '#74402a', 0.6, vary='#683823', vary_scale=30, bump=0.05, bump_scale=200), 0.02, 0.5)
M['plinth'] = cavity(ashlar('naxiPlinth', '#8f8a82', '#6f6b65', '#9a958c', 0.9, 0.45, S, rough=0.85), 0.02, 0.5)
M['lattice'] = lattice_material('naxiLattice', '#d6c49c', '#4a2719', 0.36)
M['fascia'] = material('naxiFascia', '#5a2f1f', 0.6)
M['red'] = material('muRed', '#8f2b21', 0.5, vary='#7f241b', vary_scale=30)
M['muWall'] = cavity(material('muWall', '#b4553f', 0.8, vary='#a84d39', vary_scale=24, bump=0.05, bump_scale=200), 0.02, 0.5)
M['terrace'] = cavity(ashlar('muTerrace', '#c6bfb1', '#a39c8f', '#cfc8bb', 1.1, 0.5, S, rough=0.85), 0.02, 0.5)
M['archStone'] = cavity(ashlar('archStone', '#cdc6b8', '#a9a295', '#d6cfc2', 0.8, 0.45, S, rough=0.8), 0.02, 0.5)
M['lane'] = ashlar('wuhuaStone', '#8e7d74', '#6d625d', '#9a897e', 0.8, 0.55, S, rough=0.85)
M['court'] = ashlar('naxiCourt', '#a69e92', '#878075', '#b0a89c', 0.9, 0.9, S, rough=0.85)
M['muLawn'] = material('muLawn', '#6f9a43', 0.85, vary='#638d3b', vary_scale=12, bump=0.3, bump_scale=120)
M['muCourt'] = ashlar('muCourt', '#aaa397', '#8a8378', '#b4ada1', 1.1, 1.1, S, rough=0.85)
M['canalBed'] = material('canalBed', '#6f6c5f', 0.9, vary='#5f5c50', vary_scale=40)
M['canalWall'] = cavity(ashlar('canalWall', '#8d877c', '#6c675e', '#99938a', 0.7, 0.4, S, rough=0.85), 0.02, 0.5)
M['water'] = material('snowWater', '#3f7c74', 0.05, vary='#4b8a80', vary_scale=4, coat=0.7, bump=0.08, bump_scale=40)
M['forest'] = material('lionHillFloor', '#566f34', 0.9, vary='#4a612c', vary_scale=10, bump=0.3, bump_scale=120)
M['hillPath'] = material('hillPath', '#a89d88', 0.9, vary='#968b77', vary_scale=30, bump=0.2, bump_scale=200)
M['strata'] = banded(material('lijiangStrata', '#8a6f4f', 0.9, vary='#79613f', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.314 / (1.0 * S), strength=0.5)
M['conifer'] = material('cypressNeedles', '#2c4f2e', 0.8, vary='#365c35', vary_scale=10)
M['willow'] = material('canalWillow', '#9cc251', 0.7, vary='#8cb444', vary_scale=12)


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


def cleaned(raw):
    out = []
    for p in raw:
        if not out or math.dist(out[-1], p) > 0.3:
            out.append(tuple(p))
    return out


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


# the real ground: the terrain tiles read on a four-metre grid, drawn out to the one-metre grid and smoothed
elev = elevation('lijiang', 15)
COARSE = np.arange(GX0, GX0 + STEP * NG + 4.0, 4.0)
KLAT, KLON = 1.0 / 111320.0, 1.0 / (111320.0 * math.cos(math.radians(LAT0)))
DEMC = np.array([[elev(LAT0 + (y + MID[1]) * KLAT, LON0 + (x + MID[0]) * KLON) for x in COARSE] for y in COARSE])
fi = (AX - GX0) / 4.0
i0 = np.clip(np.floor(fi).astype(int), 0, len(COARSE) - 2)
ti = fi - i0
ROWS = DEMC[:, i0] * (1 - ti) + DEMC[:, i0 + 1] * ti
DEM = ROWS[i0, :] * (1 - ti)[:, None] + ROWS[i0 + 1, :] * ti[:, None]
DEM = blur(DEM, 4)
in_disc = np.hypot(XX, YY) < RC
ZERO = float(DEM[in_disc].min()) - 1.0          # the turf: a metre under the town's lowest point
HEIGHT = DEM - ZERO

BUILDINGS = PLAN['buildings']
MU = cleaned(next(g['p'] for g in PLAN['green'] if g.get('n') == '木府'))
HILL = inside(cleaned(next(g['p'] for g in PLAN['green'] if g.get('n') == '狮子山公园')))     # Lion Hill's park: no new houses on it
STREAMS = [(cleaned(s['p']), 1.7 if s['k'] == 'stream' else 0.9) for s in PLAN['streams'] if not s.get('t')]
WATERS = [cleaned(w['p']) for w in PLAN['water']]
built = np.zeros(XX.shape, dtype=bool)
for b in BUILDINGS:
    built |= inside(cleaned(b['p']))
in_mu = inside(MU)


def middle(name):
    pts = next(cleaned(b['p']) for b in BUILDINGS if b.get('n') == name)
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


TOP_HALL, COUNCIL = middle('三清殿'), middle('议事厅')
AX_DIR = ((COUNCIL[0] - TOP_HALL[0]) / math.dist(TOP_HALL, COUNCIL), (COUNCIL[1] - TOP_HALL[1]) / math.dist(TOP_HALL, COUNCIL))
GATE_AT = (COUNCIL[0] + AX_DIR[0] * 72.0, COUNCIL[1] + AX_DIR[1] * 72.0)
on_axis = distance([[TOP_HALL, GATE_AT]], closed=False) < 19.0         # the courtyards up the mansion's axis
LANES = [cleaned(r['p']) for r in PLAN['roads'] if r['h'] in ('footway', 'pedestrian', 'path', 'steps', 'living_street', 'residential', 'service')]
TO_LANE = distance(LANES, closed=False)
on_lane = TO_LANE < 1.4
TO_CANAL = np.full(XX.shape, 1e6)
for line, half in STREAMS:
    TO_CANAL = np.minimum(TO_CANAL, distance([line], closed=False) - half)
in_canal = TO_CANAL < 0.0
in_pool = np.zeros(XX.shape, dtype=bool)
for w in WATERS:
    in_pool |= inside(w)

# Where OpenStreetMap draws no houses in the town (off Lion Hill's park and out of the mansion), Naxi
# courtyard houses fill the ground as the old town is filled: three wings and a screen wall round a
# paved courtyard, or a single house where there's no room for one, set square to the town's own houses.
FREE = (np.hypot(XX, YY) < RC - 1.0) & ~HILL & ~in_mu & ~grow(built, 3) & (TO_LANE > 2.6) & (TO_CANAL > 3.0) & ~grow(in_pool, 3)
taken = np.zeros(XX.shape, dtype=bool)
TURNS = [frame_of(cleaned(b['p']))[0] % (math.pi / 2) for b in BUILDINGS]
GRID_A = math.atan2(sum(math.sin(4 * a) for a in TURNS), sum(math.cos(4 * a) for a in TURNS)) / 4


def grid_index(x, y):
    return min(NG - 1, max(0, round((y - GX0) / STEP))), min(NG - 1, max(0, round((x - GX0) / STEP)))


def fits(f, A, B, rise):
    """Whether the rectangle +-A by +-B in frame f, with a metre and a half round it, is free and rises less than `rise` metres."""
    heights = []
    for i in range(9):
        for j in range(9):
            r, c = grid_index(*f.at((A + 1.5) * (i / 4 - 1), (B + 1.5) * (j / 4 - 1)))
            if not FREE[r, c] or taken[r, c]:
                return False
            heights.append(HEIGHT[r, c])
    return max(heights) - min(heights) < rise


def mark(mask, f, u0, u1, v0, v1):
    corners = [f.at(u, v) for u in (u0, u1) for v in (v0, v1)]
    j0, i0 = grid_index(min(p[0] for p in corners), min(p[1] for p in corners))
    j1, i1 = grid_index(max(p[0] for p in corners), max(p[1] for p in corners))
    X, Y = XX[j0:j1 + 1, i0:i1 + 1] - f.cx, YY[j0:j1 + 1, i0:i1 + 1] - f.cy
    U, V = X * f.c + Y * f.s, -X * f.s + Y * f.c
    mask[j0:j1 + 1, i0:i1 + 1] |= (U >= u0) & (U <= u1) & (V >= v0) & (V <= v1)


def place(A, B, rise):
    """Every free spot for an A x B house, taken in turn along a three-metre lattice square to the town."""
    found = []
    c, s_ = math.cos(GRID_A), math.sin(GRID_A)
    for i in range(-70, 71):
        for j in range(-70, 71):
            f = Frame(GRID_A, 3.0 * (i * c - j * s_), 3.0 * (i * s_ + j * c))
            if math.hypot(f.cx, f.cy) < RC and fits(f, A, B, rise):
                mark(taken, f, -A - 1.5, A + 1.5, -B - 1.5, B + 1.5)
                found.append(f)
    return found


CA, SA, SB = 8.0, 5.2, 3.4      # a courtyard house's half-size; a single house's
COURTYARDS = place(CA, CA, 3.0)
SINGLES = place(SA, SB, 4.5)
for f in COURTYARDS:            # the wings round each courtyard (its middle stays open ground)
    for u0, u1, v0, v1 in ((-CA, CA, CA - 5.8, CA), (-CA, CA, -CA, -CA + 5.8), (-CA, -CA + 5.8, -CA, CA), (CA - 5.8, CA, -CA, CA)):
        mark(built, f, u0, u1, v0, v1)
for f in SINGLES:
    mark(built, f, -SA, SA, -SB, SB)
TOWN = grow(built, 8) | in_mu
RAW_L = HEIGHT.tolist()                         # the ground before the canal and the pools are dug
HEIGHT = np.where(in_canal | in_pool, HEIGHT - 1.4, HEIGHT)

# what the ground is: 0 the hill's forest floor, 1 the lanes' flagstones, 2 courtyards, 3 the canal's bed, 4 the mansion's courtyards,
# 5 a hill path, 7 the mansion's gardens (6 is the cut of a steep bank)
LABEL = np.where(TOWN, np.where(on_lane, 1, 2), np.where(on_lane, 5, 0))
LABEL = np.where(in_mu & ~on_lane, np.where(on_axis | grow(built, 3), 4, 7), LABEL)
LABEL = np.where(in_canal | in_pool, 3, LABEL)
H_L, L_L, B_L, T_L, C_L = HEIGHT.tolist(), LABEL.tolist(), built.tolist(), TOWN.tolist(), TO_CANAL.tolist()


def at(grid, x, y):
    fx, fy = (x - GX0) / STEP, (y - GX0) / STEP
    i, j = min(NG - 2, max(0, int(fx))), min(NG - 2, max(0, int(fy)))
    tx, ty = fx - i, fy - j
    r0, r1 = grid[j], grid[j + 1]
    return (r0[i] * (1 - tx) + r0[i + 1] * tx) * (1 - ty) + (r1[i] * (1 - tx) + r1[i + 1] * tx) * ty


def cell(grid, x, y):
    return grid[min(NG - 1, max(0, round((y - GX0) / STEP)))][min(NG - 1, max(0, round((x - GX0) / STEP)))]


def ground(x, y):
    return at(H_L, x, y)


def pick(z, nz, x, y):
    label = cell(L_L, x / S, y / S)
    return 6 if nz < 0.55 and label != 3 else label


land = terrain('ground', lambda x, y: ground(x / S, y / S) * S, [M['forest'], M['lane'], M['court'], M['canalBed'], M['muCourt'], M['hillPath'], M['strata'], M['muLawn']],
               pick, rings=320, segs=1300)
RIM = PLINTH_R * 0.995
bm = bmesh.new()
ring = []
for k in range(1441):
    a = 2 * math.pi * k / 1440
    x, y = RIM * math.cos(a), RIM * math.sin(a)
    ring.append((x, y, max(0.0, ground(x / S, y / S) * S)))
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


def signed_area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def clip_circle(pts, r):
    """A polygon cut to the circle of radius r (Sutherland-Hodgman against a 256-gon)."""
    out = list(pts)
    n = 256
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        ax, ay, bx, by = r * math.cos(a0), r * math.sin(a0), r * math.cos(a1), r * math.sin(a1)

        def side(p):
            return (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)

        res = []
        for i in range(len(out)):
            p, q = out[i - 1], out[i]
            sp, sq = side(p), side(q)
            if sq >= 0:
                if sp < 0:
                    t = sp / (sp - sq)
                    res.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
                res.append(q)
            elif sp >= 0:
                t = sp / (sp - sq)
                res.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        out = res
        if len(out) < 3:
            return []
    return out


def box(mat, f, u0, u1, v0, v1, z0, z1):
    prism(mesh_for(mat), [f.at(u0, v0), f.at(u1, v0), f.at(u1, v1), f.at(u0, v1)], z0, z1)


def lowest(f, A, B):
    return min(ground(*f.at(u, v)) for u in (-A, 0.0, A) for v in (-B, 0.0, B))


def highest(f, A, B):
    return max(ground(*f.at(u, v)) for u in (-A, 0.0, A) for v in (-B, 0.0, B))


# ------------------------------------------------------------------ the roofs: tiles laid down their slopes, in meshes turned to the roofs' own frames
BINS = 12
ROOFS = {}          # bin: bmesh; faces: tiles along x, tiles along y, the gables' plaster, the eaves' boards
TX, TY, TP, TW = 0, 1, 2, 3


def roof_mesh(angle):
    k = round((angle % math.pi) / (math.pi / BINS)) % BINS
    if k not in ROOFS:
        ROOFS[k] = bmesh.new()
    return ROOFS[k], k * math.pi / BINS


def slope(f):
    f.normal_update()
    f.material_index = TY if abs(f.normal.x) > abs(f.normal.y) else TX


def roof_shell(f, ring, edges, z_lift=0.0, gable_t=2.0, fascia=0.3, close_top=True, NT=10, NU=12):
    """A roof's surface: ring(t, e, u) is the local point (u, v, z metres) on ring t (0 the eave, 1 the
    top) along edge e at u (-1 to 1), in the frame f; the eave gets a board `fascia` metres deep; on
    edges 1 and 3 the faces above gable_t are upright plaster gables."""
    bm_, ba = roof_mesh(f.a)
    cb, sb = math.cos(-ba), math.sin(-ba)

    def vert(u, v, z):
        x, y = f.at(u, v)
        return bm_.verts.new(((x * cb - y * sb) * S, (x * sb + y * cb) * S, G + (z + z_lift) * S))
    n = edges * NU
    eave = [ring(0.0, e, -1 + 2 * j / NU) for e in range(edges) for j in range(NU)]
    rings = [[vert(*ring(i / NT, e, -1 + 2 * j / NU)) for e in range(edges) for j in range(NU)] for i in range(NT + 1)]
    lip_top = [vert(u, v, z) for u, v, z in eave]
    lip_low = [vert(u, v, z - fascia) for u, v, z in eave]
    for k in range(n):
        bm_.faces.new((lip_low[k], lip_low[(k + 1) % n], lip_top[(k + 1) % n], lip_top[k])).material_index = TW
    bm_.faces.new(lip_low[::-1]).material_index = TW
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        upright = (i + 0.5) / NT > gable_t
        for k in range(n):
            face = bm_.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
            if upright and k // NU in (1, 3):
                face.material_index = TP
            else:
                slope(face)
    if close_top:
        slope(bm_.faces.new(rings[-1]))


def rect_ring(A, B, ridge, hip, h, curl, flare, z0):
    """A rectangular roof's rings: half-sizes A along the ridge and B across at the eave; the hips rise
    through the share `hip` of the height, above it the ends stand upright (0: a plain gable roof)."""
    def ring(t, e, u):
        lift = (1.0 - t) ** 2 * abs(u) ** 4
        fall = min(1.0, t / hip) if hip > 0.0 else 1.0
        X = A - (A - ridge) * fall + flare * lift
        Y = max(0.05, B * (1.0 - t)) + flare * lift
        z = z0 + h * t ** 1.6 + curl * lift
        return ((u * X, -Y, z), (X, u * Y, z), (-u * X, Y, z), (-X, -u * Y, z))[e]
    return ring


def bar(mat, pts, half):
    """A square bar through 3D points (metres), `half` metres from its middle line each way."""
    bm_ = mesh_for(mat)
    loops = []
    for k, (x, y, z) in enumerate(pts):
        a = pts[max(0, k - 1)]
        b = pts[min(len(pts) - 1, k + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * half, dx / L * half
        loops.append([bm_.verts.new(P(x + nx, y + ny, z - half)), bm_.verts.new(P(x - nx, y - ny, z - half)),
                      bm_.verts.new(P(x - nx, y - ny, z + half)), bm_.verts.new(P(x + nx, y + ny, z + half))])
    for a, b in zip(loops, loops[1:]):
        for i in range(4):
            bm_.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm_.faces.new(loops[0][::-1])
    bm_.faces.new(loops[-1])


def ridge(f, half_len, z, curl, thick=0.2):
    """The ridge along u at height z, its ends swept up."""
    pts = [(-half_len - 0.5, curl), (-half_len - 0.15, curl * 0.35), (-half_len + 0.3, 0.0), (half_len - 0.3, 0.0), (half_len + 0.15, curl * 0.35), (half_len + 0.5, curl)]
    bar(M['ridge'], [(*f.at(u, 0.0), z + dz) for u, dz in pts], thick)


def hips(f, ring, z_lift=0.0):
    """The ridges up a hipped roof's corners, each swept up at the eave."""
    for e in range(4):
        pts = [ring(i / 10, e, -1.0) for i in range(11)]
        bar(M['ridge'], [(*f.at(u, v), z + z_lift + 0.12) for u, v, z in pts], 0.12)


def gable_roof(f, A, B, z0, pitch=0.55, curl=0.25, flare=0.2, gables=True):
    """A Naxi roof: gabled, hung out over its gable walls, the ridge and corners swept up a little; the
    wooden fish hung under the ridge at each gable."""
    h = B * pitch + 0.3
    ring = rect_ring(A, B, A, 0.0, h, curl, flare, z0)
    roof_shell(f, ring, 4, gable_t=-1.0, NT=6, NU=8)
    ridge(f, A, z0 + h + 0.12, 0.45 + curl)
    if gables:
        for side in (-1, 1):
            box(M['fascia'], f, side * (A + 0.02) - 0.03, side * (A + 0.02) + 0.03, -0.18, 0.18, z0 + h - 1.5, z0 + h - 0.1)
            box(M['fascia'], f, side * (A + 0.02) - 0.03, side * (A + 0.02) + 0.03, -0.35, 0.35, z0 + h - 1.75, z0 + h - 1.45)


def hall_roof(f, A, B, z0, h, hip=0.5, curl=1.0, flare=0.45):
    """A hip-and-gable roof (hip < 1) with swept-up corners and a ridge curling at its ends."""
    rdg = A - B * hip
    ring = rect_ring(A, B, rdg, hip, h, curl, flare, z0)
    roof_shell(f, ring, 4, gable_t=hip)
    hips(f, ring)
    ridge(f, rdg, z0 + h + 0.2, curl * 0.6 + 0.4, thick=0.26)


def skirt(f, A, B, a, b, z0, h, curl=0.7, flare=0.35):
    """A skirt of roof round a storey, from eave half-sizes A x B up to a x b, rising h metres."""
    def ring(t, e, u):
        lift = (1.0 - t) ** 2 * abs(u) ** 4
        X = A + (a - A) * t + flare * lift
        Y = B + (b - B) * t + flare * lift
        z = z0 + h * t ** 1.3 + curl * lift
        return ((u * X, -Y, z), (X, u * Y, z), (-u * X, Y, z), (-X, -u * Y, z))[e]
    roof_shell(f, ring, 4, close_top=False, NT=5)
    hips(f, lambda t, e, u: ring(t * 0.8, e, u))


def lattice_rows(f, A, B, z0, z1, gap, width=1.3):
    """Lattice windows or doors along both long walls, B metres either side of the middle, `gap` metres apart."""
    count = int(2 * A / gap)
    for k in range(count):
        u = -A + (k + 0.5) * 2 * A / count
        for side in (-1, 1):
            box(M['lattice'], f, u - width / 2, u + width / 2, side * B - 0.06, side * B + 0.06, z0, z1)


# ------------------------------------------------------------------ the Naxi houses, from their outlines
SPECIAL = {'万古楼', '议事厅', '万卷楼', '护法殿', '光碧楼', '玉音楼', '三清殿', '廊桥'}


def outline_of(b):
    outer = cleaned(b['p'])
    if signed_area(outer) < 0:
        outer = outer[::-1]
    if any(math.hypot(x, y) > RC - 3.0 for x, y in outer):
        whole = signed_area(outer)
        outer = clip_circle(outer, RC - 3.0)
        if len(outer) < 3 or signed_area(outer) < 0.6 * whole or signed_area(outer) < 25.0:
            return []                   # a sliver cut by the tile's edge reads as a bare wall
    return outer


def naxi_house(f, A, B):
    """A two-storey Naxi house (now and then one storey) on its stone plinth: white plaster below, the
    timber storey above with its lattice windows, under a gabled roof of dark tiles."""
    if not all(in_tile(*f.at(su * (A + 1.0), sv * (B + 1.2)), -0.5) for su in (-1, 1) for sv in (-1, 1)):
        return                          # its roof would hang over the tile's edge
    g0, g1 = lowest(f, A, B), highest(f, A, B)
    base = g1 + 0.4
    storeys = 1 if (A < 3.2 or rng.random() < 0.18) else 2
    eave = base + (3.3 if storeys == 1 else 6.1)
    box(M['plinth'], f, -A, A, -B, B, g0 - 1.0, base)
    box(M['plaster'], f, -A, A, -B, B, base, base + 3.1 if storeys == 2 else eave)
    if storeys == 2:
        box(M['timber'], f, -A + 0.1, A - 0.1, -B + 0.1, B - 0.1, base + 3.1, eave)
        lattice_rows(f, A - 0.8, B - 0.1, base + 3.7, eave - 0.6, 2.4)
    lattice_rows(f, A - 1.0, B, base + 0.3, base + 2.5, 3.6, width=1.1)
    gable_roof(f, A + 0.7, B + 0.9, eave)


MU_HALLS = {}
for b in BUILDINGS:
    if b.get('n') in SPECIAL:
        MU_HALLS[b['n']] = cleaned(b['p'])
        continue
    outer = outline_of(b)
    if len(outer) < 3:
        continue
    f, A, B = frame_box(outer)
    if signed_area(outer) < 0.7 * 4 * A * B or A > 16.0:
        for (ax, ay), (bx, by) in zip(outer, outer[1:] + outer[:1]):     # an L or a courtyard: a wing along each long side
            L = math.hypot(bx - ax, by - ay)
            if L < 6.0:
                continue
            a = math.atan2(by - ay, bx - ax)
            fw = Frame(a, (ax + bx) / 2 - math.sin(a) * 3.0, (ay + by) / 2 + math.cos(a) * 3.0)
            if cell(B_L, *fw.at(0.0, 0.0)):
                naxi_house(fw, L / 2 - 0.3, 2.8)
    else:
        naxi_house(f, A, B)


def courtyard_house(f):
    """Three wings round a paved courtyard, the main hall deepest along the back, and opposite it the
    white screen wall under its coping of tiles."""
    naxi_house(Frame(f.a, *f.at(0.0, CA - 2.7)), CA, 2.7)
    for side in (-1, 1):
        naxi_house(Frame(f.a + math.pi / 2, *f.at(side * (CA - 2.55), -3.0)), 4.0, 2.4)
    fs = Frame(f.a, *f.at(0.0, -CA + 0.6))
    g0, g1 = lowest(fs, 3.0, 0.3), highest(fs, 3.0, 0.3)
    box(M['plinth'], fs, -3.0, 3.0, -0.4, 0.4, g0 - 1.0, g1 + 0.4)
    box(M['plaster'], fs, -2.9, 2.9, -0.3, 0.3, g1 + 0.4, g1 + 4.2)
    gable_roof(fs, 3.3, 0.6, g1 + 4.2, pitch=0.7, curl=0.2, flare=0.1, gables=False)


for f in COURTYARDS:
    courtyard_house(Frame(f.a + math.pi / 2 * rng.randrange(4), f.cx, f.cy))
for f in SINGLES:
    naxi_house(f, SA, SB)
print('HOUSES', len(COURTYARDS), 'courtyards and', len(SINGLES), 'single houses where the map has none')


# ------------------------------------------------------------------ the Mu Mansion: its halls climbing the slope, the gate and the stone archway
def terrace(f, A, B, top, low):
    box(M['terrace'], f, -A, A, -B, B, low - 1.0, top)


def columns(f, A, B, z0, z1, gap=3.4):
    bm_ = mesh_for(M['red'])
    nu, nv = max(1, int(2 * A / gap)), max(1, int(2 * B / gap))
    for k in range(nu + 1):
        u = -A + k * 2 * A / nu
        for v in (-B, B):
            x, y = f.at(u, v)
            bmesh.ops.create_cone(bm_, cap_ends=True, segments=10, radius1=0.24 * S, radius2=0.22 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))
    for k in range(1, nv):
        v = -B + k * 2 * B / nv
        for u in (-A, A):
            x, y = f.at(u, v)
            bmesh.ops.create_cone(bm_, cap_ends=True, segments=10, radius1=0.24 * S, radius2=0.22 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))


def mu_hall(f, A, B, storeys, double_eave):
    """A hall of the Mu Mansion on its stone terrace: a ring of red columns round lattice-fronted walls,
    one or two storeys, under a hip-and-gable roof with swept-up corners."""
    g0, g1 = lowest(f, A + 2.0, B + 2.0), highest(f, A + 2.0, B + 2.0)
    top = g1 + 1.2
    terrace(f, A + 2.0, B + 2.0, top, g0)
    h1 = 5.2
    columns(f, A, B, top, top + h1)
    box(M['timber'], f, -A + 1.3, A - 1.3, -B + 1.3, B - 1.3, top, top + h1)
    lattice_rows(f, A - 1.6, B - 1.3, top + 0.2, top + 4.0, 2.2, width=1.8)
    box(M['red'], f, -A - 0.1, A + 0.1, -B - 0.1, B + 0.1, top + h1, top + h1 + 0.5)
    z = top + h1 + 0.5
    if storeys == 2:
        skirt(f, A + 1.6, B + 1.6, A - 1.0, B - 1.0, z - 0.3, 1.6)
        z2 = z + 1.0
        columns(f, A - 1.3, B - 1.3, z2, z2 + 4.2)
        box(M['timber'], f, -A + 1.9, A - 1.9, -B + 1.9, B - 1.9, z2 - 0.2, z2 + 4.2)
        lattice_rows(f, A - 2.2, B - 1.9, z2 + 0.5, z2 + 3.4, 2.0, width=1.5)
        box(M['red'], f, -A + 1.2, A - 1.2, -B + 1.2, B - 1.2, z2 + 4.2, z2 + 4.7)
        hall_roof(f, A + 0.8, B + 0.9, z2 + 4.7, (B + 0.9) * 0.62)
    elif double_eave:
        skirt(f, A + 1.6, B + 1.6, A - 0.6, B - 0.6, z - 0.3, 1.5)
        box(M['timber'], f, -A + 0.7, A - 0.7, -B + 0.7, B - 0.7, z, z + 2.0)
        hall_roof(f, A + 0.6, B + 0.7, z + 2.0, (B + 0.7) * 0.62)
    else:
        hall_roof(f, A + 1.5, B + 1.6, z - 0.2, (B + 1.6) * 0.6)
    return top


HALL_KINDS = {'议事厅': (1, True), '万卷楼': (2, False), '护法殿': (1, False), '光碧楼': (2, False), '玉音楼': (2, False), '三清殿': (1, False)}
for name, (storeys, double) in HALL_KINDS.items():
    f, A, B = frame_box(MU_HALLS[name])
    mu_hall(f, A - 1.0, B - 1.0, storeys, double)

# the covered bridge
f, A, B = frame_box(MU_HALLS['廊桥'])
lb = lowest(f, A, B)
box(M['terrace'], f, -A, A, -B, B, lb - 1.0, lb + 0.6)
columns(f, A - 0.3, B - 0.3, lb + 0.6, lb + 3.4, gap=2.0)
gable_roof(f, A + 0.4, B + 0.6, lb + 3.4, pitch=0.6, curl=0.4, gables=False)

# down the axis from the Council Hall, the gate and the archway
AXIS = math.atan2(AX_DIR[1], AX_DIR[0])
gate = Frame(AXIS + math.pi / 2, COUNCIL[0] + AX_DIR[0] * 50.0, COUNCIL[1] + AX_DIR[1] * 50.0)
gg = lowest(gate, 7.5, 4.0)
terrace(gate, 8.0, 4.5, gg + 0.6, gg)
box(M['muWall'], gate, -7.0, -2.6, -2.0, 2.0, gg + 0.6, gg + 5.0)
box(M['muWall'], gate, 2.6, 7.0, -2.0, 2.0, gg + 0.6, gg + 5.0)
box(M['red'], gate, -2.6, 2.6, -0.4, 0.4, gg + 0.6, gg + 4.4)
columns(gate, 2.6, 2.0, gg + 0.6, gg + 5.0, gap=5.2)
hall_roof(gate, 8.2, 3.6, gg + 5.0, 2.6, curl=0.8)
arch = Frame(AXIS + math.pi / 2, COUNCIL[0] + AX_DIR[0] * 66.0, COUNCIL[1] + AX_DIR[1] * 66.0)
ag = lowest(arch, 7.0, 1.5)
for u, w in ((-6.0, 0.9), (-2.4, 0.9), (2.4, 0.9), (6.0, 0.9)):
    box(M['archStone'], arch, u - w / 2, u + w / 2, -w / 2, w / 2, ag - 0.5, ag + (6.6 if abs(u) < 3 else 4.8))
    box(M['archStone'], arch, u - 0.8, u + 0.8, -0.8, 0.8, ag - 0.5, ag + 0.8)
box(M['archStone'], arch, -6.6, 6.6, -0.5, 0.5, ag + 4.2, ag + 4.8)
box(M['archStone'], arch, -2.9, 2.9, -0.55, 0.55, ag + 5.8, ag + 6.6)
for cu, A_, z in ((0.0, 3.3, ag + 6.6), (-4.2, 2.1, ag + 4.8), (4.2, 2.1, ag + 4.8)):
    hall_roof(Frame(arch.a, *arch.at(cu, 0.0)), A_, 1.1, z, 1.2, hip=0.0, curl=0.5, flare=0.25)
# the mansion's walls: along the grounds' outline, in its red plaster under a coping of tiles
for (ax, ay), (bx, by) in zip(MU, MU[1:] + MU[:1]):
    if not (in_tile(ax, ay, 3.0) and in_tile(bx, by, 3.0)):
        continue
    Lw = math.hypot(bx - ax, by - ay)
    fw = Frame(math.atan2(by - ay, bx - ax), (ax + bx) / 2, (ay + by) / 2)
    pieces = max(1, int(Lw / 3.0))
    for k in range(pieces):
        u0 = -Lw / 2 + k * Lw / pieces
        u1 = u0 + Lw / pieces
        gw = min(ground(*fw.at(u0, 0.0)), ground(*fw.at(u1, 0.0)))
        if cell(B_L, *fw.at((u0 + u1) / 2, 0.0)):
            continue
        box(M['muWall'], fw, u0, u1, -0.3, 0.3, gw - 0.8, gw + 3.4)
        box(M['ridge'], fw, u0 - 0.02, u1 + 0.02, -0.45, 0.45, gw + 3.4, gw + 3.7)


# ------------------------------------------------------------------ Wangu Tower on the summit of Lion Hill
f_w, _, _ = frame_box(MU_HALLS['万古楼'])
gw0, gw1 = lowest(f_w, 11.5, 11.5), highest(f_w, 11.5, 11.5)
WT = gw1 + 1.6
box(M['terrace'], f_w, -11.5, 11.5, -11.5, 11.5, gw0 - 1.0, WT)
for u0, u1, v0, v1 in ((-11.5, 11.5, -11.5, -11.1), (-11.5, 11.5, 11.1, 11.5), (-11.5, -11.1, -11.1, 11.1), (11.1, 11.5, -11.1, 11.1)):
    box(M['archStone'], f_w, u0, u1, v0, v1, WT, WT + 1.0)
STOREYS = [(7.2, 5.6), (6.2, 4.6), (5.2, 4.2), (4.3, 3.8), (3.4, 3.6)]      # each storey's half-size and height
z = WT
for k, (half, h) in enumerate(STOREYS):
    columns(f_w, half, half, z, z + h, gap=2.4)
    box(M['timber'], f_w, -half + 0.9, half - 0.9, -half + 0.9, half - 0.9, z, z + h)
    for fr in (f_w, Frame(f_w.a + math.pi / 2, f_w.cx, f_w.cy)):
        lattice_rows(fr, half - 1.1, half - 0.9, z + 0.6, z + h - 0.8, 1.6, width=1.1)
    box(M['red'], f_w, -half - 0.1, half + 0.1, -half - 0.1, half + 0.1, z + h, z + h + 0.4)
    z += h + 0.4
    if k < len(STOREYS) - 1:
        nxt = STOREYS[k + 1][0]
        skirt(f_w, half + 1.8, half + 1.8, nxt - 0.4, nxt - 0.4, z - 0.3, 1.7, curl=0.9, flare=0.5)
        z += 0.7
hall_roof(f_w, 4.6, 4.4, z - 0.1, 4.2, hip=0.55, curl=1.1, flare=0.5)


# ------------------------------------------------------------------ the canal: stone walls either side, the water, slab bridges where lanes cross
CANAL_BRIDGES = []
for n_canal, (line, half) in enumerate(STREAMS):
    pts = line
    dense = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, math.ceil(math.dist(a, b) / 1.5))
        dense += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    run = [p for p in dense if in_tile(*p, half + 1.5)]
    if len(run) < 3:
        continue
    lefts, rights = [], []
    for k, (x, y) in enumerate(run):
        a, b = run[max(0, k - 1)], run[min(len(run) - 1, k + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        lefts.append((x + nx * half, y + ny * half, nx, ny))
        rights.append((x - nx * half, y - ny * half, nx, ny))
    for edge, out in ((lefts, 1.0), (rights, -1.0)):
        for (x0, y0, nx0, ny0), (x1, y1, nx1, ny1) in zip(edge, edge[1:]):
            gz = min(ground(x0 + nx0 * out * 0.8, y0 + ny0 * out * 0.8), ground(x1 + nx1 * out * 0.8, y1 + ny1 * out * 0.8))
            prism(mesh_for(M['canalWall']), [(x0 - nx0 * out * 0.05, y0 - ny0 * out * 0.05), (x1 - nx1 * out * 0.05, y1 - ny1 * out * 0.05),
                                              (x1 + nx1 * out * 0.45, y1 + ny1 * out * 0.45), (x0 + nx0 * out * 0.45, y0 + ny0 * out * 0.45)], gz - 2.2, gz + 0.25)
    wb = bmesh.new()
    verts = []
    for (lx, ly, nx, ny), (rx, ry, _, _), (cx_, cy_) in zip(lefts, rights, run):
        zw = min(ground(lx + nx * 0.8, ly + ny * 0.8), ground(rx - nx * 0.8, ry - ny * 0.8)) - 0.75
        verts.append((wb.verts.new(P(lx + nx * 0.1, ly + ny * 0.1, zw)), wb.verts.new(P(rx - nx * 0.1, ry - ny * 0.1, zw))))
    for (a0, a1), (b0, b1) in zip(verts, verts[1:]):
        wb.faces.new((a0, a1, b1, b0))
    finish(f'canalWater{n_canal}', wb, M['water'], smooth_sides=False)
    for k in range(6, len(run) - 6, 18):
        x, y = run[k]
        if any(math.dist((x, y), q) < 12.0 for q in CANAL_BRIDGES):
            continue
        a, b = run[k - 1], run[k + 1]
        fb = Frame(math.atan2(b[1] - a[1], b[0] - a[0]), x, y)
        gb = max(ground(*fb.at(0.0, half + 1.0)), ground(*fb.at(0.0, -half - 1.0)))
        box(M['archStone'], fb, -1.1, 1.1, -half - 0.9, half + 0.9, gb, gb + 0.35)
        CANAL_BRIDGES.append((x, y))
# the mansion's pools: stone-edged, the water a little under their rims
for w in WATERS:
    if not all(in_tile(x, y, 1.0) for x, y in w):
        continue
    ring_ = w if signed_area(w) > 0 else w[::-1]
    rim = min(at(RAW_L, x, y) for x, y in ring_)
    prism(mesh_for(M['water']), ring_, rim - 1.6, rim - 0.6)
    for (ax, ay), (bx, by) in zip(ring_, ring_[1:] + ring_[:1]):
        Le = math.hypot(bx - ax, by - ay)
        if Le < 0.2:
            continue
        ox, oy = (by - ay) / Le, -(bx - ax) / Le          # outward, round an anticlockwise ring
        prism(mesh_for(M['canalWall']), [(ax - ox * 0.05, ay - oy * 0.05), (bx - ox * 0.05, by - oy * 0.05), (bx + ox * 0.45, by + oy * 0.45), (ax + ox * 0.45, ay + oy * 0.45)],
              rim - 2.0, rim + 0.2)


# ------------------------------------------------------------------ every wall, roof and window
for name, (bm_, mat) in MESHES.items():
    finish(f'built_{name}', bm_, mat, smooth_sides=False)
for k, bm_ in ROOFS.items():
    ob = multi(f'roofs{k}', bm_, [M['tileX'], M['tileY'], M['plaster'], M['fascia']], smooth=False)
    ob.matrix_world = Matrix.Rotation(k * math.pi / BINS, 4, 'Z')


# ------------------------------------------------------------------ trees: Lion Hill's cypresses and pines, willows by the canal, a few in courtyards
BUILT_NEAR = grow(built, 4).tolist()
NEEDLES, TRUNKS = bmesh.new(), bmesh.new()
TREES = []
NEAR_GRID = {}          # 5-metre squares: the trees in each, to keep them apart quickly


def spaced(x, y, gap):
    i, j = int(x // 5.0), int(y // 5.0)
    return not any(math.dist((x, y), q) < gap for di in (-1, 0, 1) for dj in (-1, 0, 1) for q in NEAR_GRID.get((i + di, j + dj), ()))


LEAVES = bmesh.new()


def broadleaf(x, y, h):
    z0 = ground(x, y) - 0.3
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=6, radius1=0.3 * S, radius2=0.18 * S, depth=h * 0.55 * S, matrix=Matrix.Translation(P(x, y, z0 + h * 0.27)))
    r = h * 0.3
    for k in range(4):
        a = 2 * math.pi * k / 4 + rng.random()
        bmesh.ops.create_icosphere(LEAVES, subdivisions=2, radius=r * rng.uniform(0.6, 0.8) * S,
                                   matrix=Matrix.Translation(P(x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45, z0 + h * rng.uniform(0.62, 0.75))))
    bmesh.ops.create_icosphere(LEAVES, subdivisions=2, radius=r * 0.7 * S, matrix=Matrix.Translation(P(x, y, z0 + h * 0.85)))
    TREES.append((x, y))
    NEAR_GRID.setdefault((int(x // 5.0), int(y // 5.0)), []).append((x, y))


def conifer(x, y, h):
    z0 = ground(x, y) - 0.3
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=6, radius1=0.25 * S, radius2=0.15 * S, depth=h * 0.45 * S, matrix=Matrix.Translation(P(x, y, z0 + h * 0.22)))
    r = h * rng.uniform(0.2, 0.26)
    for k, (f0, f1, rr) in enumerate(((0.22, 0.62, 1.0), (0.45, 0.82, 0.75), (0.65, 1.0, 0.45))):
        bmesh.ops.create_cone(NEEDLES, cap_ends=True, segments=9, radius1=r * rr * S, radius2=0.05 * S, depth=(f1 - f0) * h * S,
                              matrix=Matrix.Translation(P(x + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.2, 0.2), z0 + (f0 + f1) / 2 * h)))
    TREES.append((x, y))
    NEAR_GRID.setdefault((int(x // 5.0), int(y // 5.0)), []).append((x, y))


def tree_free(x, y, gap):
    if not in_tile(x, y, 6.0) or cell(BUILT_NEAR, x, y) or cell(L_L, x, y) in (1, 3, 4, 5):
        return False
    if math.dist((x, y), (f_w.cx, f_w.cy)) < 19.0:
        return False
    return spaced(x, y, gap)


tries = 0
while tries < 40000:
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if cell(T_L, x, y) or not tree_free(x, y, 4.8):
        continue
    if rng.random() < 0.22:
        broadleaf(x, y, rng.uniform(8.0, 12.0))
    else:
        conifer(x, y, rng.uniform(7.0, 17.0))
tries = 0
while tries < 6000:         # the mansion's gardens: a broad tree now and then, clear of its halls and courtyards
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if cell(L_L, x, y) != 7 or not in_tile(x, y, 5.0) or cell(BUILT_NEAR, x, y) or not spaced(x, y, 8.0):
        continue
    broadleaf(x, y, rng.uniform(7.0, 10.0))
print('TREES', len(TREES))
finish('needles', NEEDLES, M['conifer'], smooth_all=True)
finish('broadLeaves', LEAVES, M['leafDark'], smooth_all=True)
finish('coniferTrunks', TRUNKS, M['trunk'], smooth_sides=False)
OTHER = list(CANAL_BRIDGES)       # willows and courtyard trees, kept off the bridges and apart
for line, half in STREAMS:
    for k, (x, y) in enumerate(line):
        if k % 4 or not in_tile(x, y, 6.0):
            continue
        a, b = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        wx, wy = x - (b[1] - a[1]) / L * (half + 1.4), y + (b[0] - a[0]) / L * (half + 1.4)
        if cell(B_L, wx, wy) or any(math.dist((wx, wy), q) < 14.0 for q in OTHER):
            continue
        tree(f'willow{len(OTHER)}', wx * S, wy * S, 7.0 * S, 2.6 * S, mat='willow', z=G + ground(wx, wy) * S)
        OTHER.append((wx, wy))
tries = 0
while len(OTHER) < 30 and tries < 20000:
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not in_tile(x, y, 4.0) or cell(L_L, x, y) != 2 or cell(B_L, x, y) or any(cell(B_L, x + dx, y + dy) for dx, dy in ((2.5, 0), (-2.5, 0), (0, 2.5), (0, -2.5))):
        continue
    if any(math.dist((x, y), q) < 10.0 for q in OTHER):
        continue
    tree(f'courtTree{len(OTHER)}', x * S, y * S, 6.0 * S, 2.2 * S, mat=rng.choice(('leaf', 'leafDark')), z=G + ground(x, y) * S)
    OTHER.append((x, y))


# ------------------------------------------------------------------ people in the lanes, the mansion's courtyards and on the tower's terrace
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
PEOPLE = []


def someone(x, y, z):
    person(f'p{len(PEOPLE)}', x * S, y * S, rng.random() * 6.28, SHIRTS[len(PEOPLE) % 5], scale=PS, z=G + z * S)
    PEOPLE.append((x, y))


tries = 0
while len(PEOPLE) < 110 and tries < 40000:
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not in_tile(x, y, 3.0) or cell(L_L, x, y) not in (1, 2, 4) or cell(B_L, x, y) or cell(C_L, x, y) < 0.6:
        continue
    if cell(L_L, x, y) == 2 and rng.random() < 0.6:
        continue
    someone(x, y, ground(x, y))
for u, v in ((-9.0, -9.5), (8.0, -9.8), (9.6, 6.0), (-9.4, 8.6), (2.0, -10.2)):
    someone(*f_w.at(u, v), WT)
print('PEOPLE', len(PEOPLE))

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, rim_cut] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('lijiang')
