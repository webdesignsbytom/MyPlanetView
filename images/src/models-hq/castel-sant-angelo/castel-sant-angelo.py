# Castel Sant'Angelo in the high-quality look (hq.py), laid out in metres from OpenStreetMap
# (osm-plan.json: the buildings, streets, gardens, the bastions' walls and the Tiber's banks, ODbL) with
# north up, seen from the south-east over the Tiber: Hadrian's mausoleum on its square base, the round
# bastions at its corners and the gate on the river side; the great drum, its ancient stone below and the
# brick above under a band of corbels and its battlements; on its top the papal apartments round the
# Courtyard of the Angel and the Courtyard of the Well, the white loggias of Julius II towards the bridge
# and of Paul III towards Prati, the keep rising to the Terrace of the Angel with its bell and the bronze
# Archangel Michael; round it the gardens inside Pius IV's pentagonal bastions, their brick walls over
# the dry moat, and the Passetto di Borgo's battlemented wall running off to the Vatican; before it the
# Lungotevere Castello under its plane trees, then the Tiber deep between its travertine embankments and
# grassy quays, crossed by the Ponte Sant'Angelo's five arches with the ten angels on its parapets and St
# Peter and St Paul at its far end; on the far bank the Lungotevere and the palazzi of the Ponte district
# in Roman ochres; people on the bridge and the riverside.
# The statues are scans, stand-ins: the St Michael in _sources/st-michael/ (CUNO jiannibang, CC BY 4.0),
# cut from his dragon, in bronze for the archangel and in white marble for the angels; the St Cyril in
# _sources/st-cyril/ (matousekfoto, CC BY 4.0) in marble for St Peter and St Paul. The ground's levels:
# the Tiber at the turf, its quays 3 metres over the water, the streets 13, the moat's floor 6.5; the
# castle's base 16 metres tall, the drum's top 36 over the gardens, the Terrace of the Angel 48.
# Run: blender -b --factory-startup -P castel-sant-angelo.py -- castel-sant-angelo-1024.png 1024 castel-sant-angelo.blend [samples]
import os, sys, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from hq import *
import numpy as np

setup()
rng = random.Random(139)
S = 0.0099              # metres to the tile's units
TURN = -77.0            # seen from the south-east, over the Tiber and the bridge to the castle
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale
OX, OY = 0.0, 20.0      # the tile's middle in the plan's frame: between the bridge's foot and the castle


def shifted(data):
    """The plan's points moved to the tile's middle: every [x, y] pair in nested lists and dicts."""
    if isinstance(data, dict):
        return {k: shifted(v) for k, v in data.items()}
    if isinstance(data, list):
        if len(data) == 2 and all(isinstance(v, (int, float)) for v in data):
            return [data[0] - OX, data[1] - OY]
        return [shifted(v) for v in data]
    return data


PLAN = shifted(json.load(open(os.path.join(HERE, 'osm-plan.json'), encoding='utf-8')))
WATER = 0.6             # the Tiber's surface over the turf, metres
QUAY = 3.6              # the quays along the water
STREET = 13.0           # the Lungotevere, the gardens and the streets
MOAT = 6.5              # the dry moat's floor
DECK = 13.6             # the bridge's walk

M['trav'] = cavity(ashlar('romeTravertine', '#e3d9c4', '#c5b9a0', '#ebe3d1', 1.5, 0.6, S, rough=0.8), 0.02, 0.5)
M['brick'] = cavity(material('castleBrick', '#b97553', 0.85, vary='#a9684b', vary_scale=20, bump=0.15, bump_scale=260), 0.02, 0.5)
M['bastion'] = cavity(material('bastionBrick', '#ab6a4d', 0.85, vary='#9c5f45', vary_scale=16, bump=0.15, bump_scale=260), 0.02, 0.5)
M['peperino'] = cavity(ashlar('drumStone', '#bfa98a', '#8a7a64', '#c9b597', 2.2, 1.1, S, rough=0.9), 0.02, 0.5)
M['drumBrick'] = cavity(material('drumBrick', '#a9664b', 0.85, vary='#995b43', vary_scale=18, bump=0.15, bump_scale=260), 0.02, 0.5)
M['terrace'] = material('terraceBrick', '#c28d6c', 0.85, vary='#b88262', vary_scale=30, bump=0.1, bump_scale=300)
M['walk'] = ashlar('baseWalk', '#d2b08f', '#a9876a', '#dbbb9c', 1.2, 0.6, S, rough=0.85)
M['ochre'] = cavity(material('papalOchre', '#e0ae68', 0.75, vary='#d6a35f', vary_scale=24, bump=0.04, bump_scale=300), 0.02, 0.5)
M['cream'] = cavity(material('papalCream', '#ecdbb8', 0.75, vary='#e3d1ad', vary_scale=24), 0.02, 0.5)
M['roof'] = banded(material('romanTile', '#b8653f', 0.7, vary='#a85a38', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.4)
M['bronze'] = material('angelBronze', '#5f6c52', 0.4, vary='#4e5b44', vary_scale=20, metallic=0.75)
M['bell'] = material('bellBronze', '#8a6a3a', 0.35, metallic=0.85)
M['iron'] = material('wellIron', '#2e2f30', 0.5, metallic=0.6)
M['setts'] = ashlar('sampietrini', '#78736b', '#5c5852', '#837d74', 0.5, 0.5, S, rough=0.9)
M['asphalt'] = material('lungotevere', '#5f5f61', 0.85, vary='#575759', vary_scale=40)
M['grass'] = material('romeLawn', '#7aa64e', 0.85, vary='#6d9a45', vary_scale=12, bump=0.3, bump_scale=120)
M['moatGrass'] = material('moatLawn', '#6a9842', 0.85, vary='#5f8c3b', vary_scale=12, bump=0.3, bump_scale=120)
M['gravel'] = material('gardenGravel', '#cdb58c', 0.9, vary='#c2aa82', vary_scale=20, bump=0.2, bump_scale=300)
M['bed'] = material('tiberBed', '#5d5a49', 0.9)
M['tiber'] = material('tiber', '#5f7a5a', 0.06, vary='#6a8563', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['strata'] = banded(material('romeStrata', '#8b7558', 0.9, vary='#7a6449', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.314 / (1.2 * S), strength=0.5)
M['dark'] = material('santangeloOpening', '#2a2724', 0.85)
M['frame'] = material('romanFrame', '#f3ede0', 0.5)
M['shutter'] = material('romanShutter', '#55704d', 0.6)
HOUSE_COLOURS = ['#d9a35f', '#e2b97a', '#c97b4c', '#e8cb9e', '#d68d5c', '#ecdab6', '#cf9a63', '#bb6d48', '#e4b98a', '#dcb468']
HOUSES = [cavity(material(f'romeHouse{k}', c, 0.75, vary=c, vary_scale=30, bump=0.05, bump_scale=300), 0.02, 0.5) for k, c in enumerate(HOUSE_COLOURS)]


# ------------------------------------------------------------------ the ground, worked out on a one-metre grid
STEP = 1.0
GX0 = -RC - 6.0
NG = int(2 * (RC + 6.0) / STEP) + 1
XX, YY = np.meshgrid(GX0 + STEP * np.arange(NG), GX0 + STEP * np.arange(NG))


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


def smooth_np(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def cleaned(raw):
    """A line's points, without the repeated ones OpenStreetMap often has."""
    out = []
    for p in raw:
        if not out or math.dist(out[-1], p) > 0.3:
            out.append(tuple(p))
    return out


LINES = {k: cleaned(v) for k, v in PLAN['lines'].items()}
RIVER = cleaned(PLAN['river'])
NORTH_BANK = [LINES['northBankWest'], LINES['northBankEast']]        # the embankments' tops, the bridge's foot between them
SOUTH_BANK = [LINES['southBankEast'], LINES['southBankWest'][1:]]
CHANNEL = LINES['northBankWest'] + LINES['northBankEast'] + LINES['southBankEast'] + LINES['southBankWest'][1:]
SCARP = LINES['scarp']                                                 # the bastions' walls, from the south-east round to the south-west
COUNTER = LINES['counterscarp'] + LINES['counterscarpSouthEast']       # the moat's outer wall, from the south-west round to the south-east
MOAT_END = [SCARP[-1], COUNTER[0]]                                     # the wall closing the moat's south-western end

wet = inside(RIVER)
in_channel = inside(CHANNEL) | wet
in_moat = inside(COUNTER + SCARP[1:]) & ~in_channel
SHORE = np.where(wet, -1.0, 1.0) * distance([RIVER])
HEIGHT = np.where(in_moat, MOAT, STREET)
HEIGHT = np.where(in_channel, QUAY, HEIGHT)
HEIGHT = np.where(wet, QUAY - (QUAY + 1.2) * smooth_np(-SHORE / 3.0), HEIGHT)

# what the ground is: 0 lawn, 1 asphalt, 2 setts, 3 gravel, 4 travertine, 5 the river's bed, 6 the moat's lawn
GREEN_KINDS = {'park', 'grass', 'garden', 'forest', 'dog_park', 'meadow', 'grassland', 'scrub', 'wetland', 'recreation_ground', 'village_green'}
LABEL = np.full(XX.shape, 2)
for g in PLAN['green']:
    if g['k'] in GREEN_KINDS:
        LABEL = np.where(inside(cleaned(g['p'])), 0, LABEL)
for a in PLAN['areas']:
    LABEL = np.where(inside(cleaned(a['p'])), 2, LABEL)
ROAD_W = {'primary': 14.0, 'primary_link': 8.0, 'secondary': 12.0, 'tertiary': 10.0, 'tertiary_link': 7.0, 'residential': 8.0, 'unclassified': 7.0, 'service': 5.0, 'living_street': 6.0}
PATH_W = {'pedestrian': 6.0, 'footway': 3.0, 'path': 2.5, 'cycleway': 2.5, 'steps': 3.0}
paths = {}
roads = {}
for r in PLAN['roads']:
    if r.get('t') or r.get('l', '0').startswith('-') or r.get('b'):
        continue
    line = cleaned(r['p'])
    if len(line) < 2:
        continue
    if r['h'] in ROAD_W:
        roads.setdefault(ROAD_W[r['h']], []).append(line)
    elif r['h'] in PATH_W:
        paths.setdefault(PATH_W[r['h']], []).append(line)
on_path = np.zeros(XX.shape, dtype=bool)
for width, lines in paths.items():
    on_path |= distance(lines, closed=False) < width / 2
LABEL = np.where(on_path, np.where(LABEL == 0, 3, 2), LABEL)
for width, lines in roads.items():
    LABEL = np.where(distance(lines, closed=False) < width / 2, 1, LABEL)
LABEL = np.where(in_channel & (LABEL != 0), 4, LABEL)
LABEL = np.where(in_moat, np.where(LABEL == 3, 3, 6), LABEL)
LABEL = np.where(wet, 5, LABEL)
BUILDINGS = PLAN['buildings']
built = np.zeros(XX.shape, dtype=bool)
for b in BUILDINGS:
    built |= inside(cleaned(b['p']))
H_L, D_L, L_L, B_L = HEIGHT.tolist(), SHORE.tolist(), LABEL.tolist(), built.tolist()


def at(grid, x, y):
    """The grid's value at (x, y) metres, read bilinearly."""
    fx, fy = (x - GX0) / STEP, (y - GX0) / STEP
    i, j = min(NG - 2, max(0, int(fx))), min(NG - 2, max(0, int(fy)))
    tx, ty = fx - i, fy - j
    r0, r1 = grid[j], grid[j + 1]
    return (r0[i] * (1 - tx) + r0[i + 1] * tx) * (1 - ty) + (r1[i] * (1 - tx) + r1[i + 1] * tx) * ty


def cell(grid, x, y):
    return grid[min(NG - 1, max(0, round((y - GX0) / STEP)))][min(NG - 1, max(0, round((x - GX0) / STEP)))]


def height(x, y):
    return at(H_L, x, y)


def pick(z, nz, x, y):
    label = cell(L_L, x / S, y / S)
    if label == 5:
        return 5
    return 4 if nz < 0.6 else label


land_ob = terrain('ground', lambda x, y: height(x / S, y / S) * S + 0.0006,
                  [M['grass'], M['asphalt'], M['setts'], M['gravel'], M['trav'], M['bed'], M['moatGrass']], pick, rings=320, segs=1300)
tiber = slab('tiber', M['tiber'], [(-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)], G - 0.002, G + WATER * S, margin=0.0085)
# the cut down the base's rim where the ground stands above it
RIM = PLINTH_R * 0.995
bm = bmesh.new()
ring = []
for k in range(1441):
    a = 2 * math.pi * k / 1440
    x, y = RIM * math.cos(a), RIM * math.sin(a)
    ring.append((x, y, max(0.0, height(x / S, y / S) * S + 0.0006)))
for (x0, y0, h0), (x1, y1, h1) in zip(ring, ring[1:]):
    if h0 > 0.0005 or h1 > 0.0005:
        bm.faces.new((bm.verts.new((x0, y0, G)), bm.verts.new((x1, y1, G)), bm.verts.new((x1, y1, G + h1)), bm.verts.new((x0, y0, G + h0))))
rim_cut = finish('rimCut', bm, M['strata'], smooth_sides=False)

BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def in_tile(x, y, pad=0.0):
    return math.hypot(x, y) < RC - pad


def prism(bm_, pts, z0, z1):
    add_prism(bm_, [bm_.verts.new(P(x, y, z0)) for x, y in pts], [bm_.verts.new(P(x, y, z1)) for x, y in pts])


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


def signed_area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def clip_segment(a, b, r):
    """The part of the segment a-b inside the circle of radius r, or None."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    qa = dx * dx + dy * dy
    qb = 2 * (a[0] * dx + a[1] * dy)
    qc = a[0] ** 2 + a[1] ** 2 - r * r
    disc = qb * qb - 4 * qa * qc
    if qa < 1e-9 or disc <= 0:
        return None
    root = math.sqrt(disc)
    t0, t1 = max(0.0, (-qb - root) / (2 * qa)), min(1.0, (-qb + root) / (2 * qa))
    if t1 <= t0:
        return None
    return (a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1)


def clip_line(line, r):
    """The runs of a polyline inside the circle of radius r."""
    runs, cur = [], []
    for a, b in zip(line, line[1:]):
        part = clip_segment(a, b, r)
        if part is None:
            if cur:
                runs.append(cur)
            cur = []
            continue
        p, q = part
        if not cur or math.dist(cur[-1], p) > 1e-6:
            if cur:
                runs.append(cur)
            cur = [p]
        cur.append(q)
        if math.dist(q, b) > 1e-6:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return [run for run in runs if len(run) > 1]


def offset_line(line, d):
    """The polyline moved d metres to its left, mitred at its joints."""
    out = []
    n = len(line)
    for i in range(n):
        normals = []
        for j in (i - 1, i):
            if 0 <= j < n - 1:
                (ax, ay), (bx, by) = line[j], line[j + 1]
                L = math.hypot(bx - ax, by - ay)
                normals.append((-(by - ay) / L, (bx - ax) / L))
        nx, ny = sum(v[0] for v in normals), sum(v[1] for v in normals)
        L = math.hypot(nx, ny)
        if L < 1e-6:
            nx, ny = normals[0]
        else:
            nx, ny = nx / L, ny / L
        cos = max(0.5, nx * normals[0][0] + ny * normals[0][1])
        out.append((line[i][0] + nx * d / cos, line[i][1] + ny * d / cos))
    return out


def battlement(edge, length, gap, z0, z1):
    """Merlons along a polyline, each `length` long and 0.6 metres thick, about `gap` apart."""
    for (ax, ay), (bx, by) in zip(edge, edge[1:]):
        L = math.hypot(bx - ax, by - ay)
        count = int(L / (length + gap))
        if count < 1:
            continue
        tx, ty = (bx - ax) / L, (by - ay) / L
        for k in range(count):
            u = (k + 0.5) * L / count
            cx, cy = ax + tx * u, ay + ty * u
            prism(mesh_for(BATTLEMENT_MAT), [(cx - tx * length / 2 - ty * 0.3, cy - ty * length / 2 + tx * 0.3), (cx + tx * length / 2 - ty * 0.3, cy + ty * length / 2 + tx * 0.3),
                                             (cx + tx * length / 2 + ty * 0.3, cy + ty * length / 2 - tx * 0.3), (cx - tx * length / 2 + ty * 0.3, cy - ty * length / 2 - tx * 0.3)], z0, z1)


WALL_BM = {}        # material name: bmesh, for everything walled or roofed
WINDOWS, ARCHED, SLITS, SHUTTERS = [], [], [], []
STATUES, TREE_SPOTS, PEOPLE = [], [], []
BATTLEMENT_MAT = M['bastion']


def mesh_for(mat):
    if mat.name not in WALL_BM:
        WALL_BM[mat.name] = (bmesh.new(), mat)
    return WALL_BM[mat.name][0]


def wall_line(mat, line, z0, z1, thick):
    """A wall along a polyline, cut to the tile, `thick` metres wide from z0 to z1."""
    for run in clip_line(line, RC - thick / 2 - 0.4):
        left, right = offset_line(run, thick / 2), offset_line(run, -thick / 2)
        for i in range(len(run) - 1):
            prism(mesh_for(mat), [left[i], right[i], right[i + 1], left[i + 1]], z0, z1)


# ------------------------------------------------------------------ the Tiber's embankments, the bastions over the moat, the Passetto
for line in NORTH_BANK + SOUTH_BANK:
    wall_line(M['trav'], line, QUAY - 0.5, STREET + 1.1, 2.2)
wall_line(M['bastion'], SCARP, MOAT - 0.5, STREET + 1.6, 2.6)
wall_line(M['trav'], SCARP, STREET - 0.4, STREET + 0.2, 3.2)                 # the bastions' cordon
wall_line(M['bastion'], COUNTER, MOAT - 0.5, STREET + 0.9, 2.0)
wall_line(M['bastion'], MOAT_END, MOAT - 0.5, STREET + 0.9, 2.0)
for b in BUILDINGS:
    if b.get('n') != 'Passetto di Borgo':
        continue
    outline = clip_circle(cleaned(b['p']), RC - 0.8)
    if len(outline) < 3:
        continue
    if signed_area(outline) < 0:
        outline = outline[::-1]
    prism(mesh_for(M['bastion']), outline, MOAT - 1.0, STREET + 8.5)
    edge = [p for p in offset_line(outline + outline[:1], 0.35) if math.hypot(*p) < RC - 2.0]
    battlement(edge, 1.2, 1.2, STREET + 8.5, STREET + 9.8)


# ------------------------------------------------------------------ the castle, in its own frame: u along its south face, v towards Prati
CX, CY = -0.5 - OX, 65.0 - OY
ROT = math.radians(2.8)


def cq(u, v):
    c, s_ = math.cos(ROT), math.sin(ROT)
    return (CX + c * u - s_ * v, CY + s_ * u + c * v)


def turned(nu, nv):
    c, s_ = math.cos(ROT), math.sin(ROT)
    return (c * nu - s_ * nv, s_ * nu + c * nv)


def block(mat, u0, u1, v0, v1, z0, z1):
    prism(mesh_for(mat), [cq(u0, v0), cq(u1, v0), cq(u1, v1), cq(u0, v1)], z0, z1)


def frustum(mat, half0, half1, z0, z1):
    """A square block whose sides lean in from half0 at z0 to half1 at z1."""
    bm_ = mesh_for(mat)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    add_prism(bm_, [bm_.verts.new(P(*cq(a * half0, b * half0), z0)) for a, b in corners], [bm_.verts.new(P(*cq(a * half1, b * half1), z1)) for a, b in corners])


def hip(mat, u0, u1, v0, v1, z0, rise, over=0.6):
    """A low hipped Roman roof over a block in the castle's frame."""
    u0, u1, v0, v1 = u0 - over, u1 + over, v0 - over, v1 + over
    rb = mesh_for(mat)
    half = min(u1 - u0, v1 - v0) / 2
    c = [rb.verts.new(P(*cq(u, v), z0)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    if u1 - u0 >= v1 - v0:
        vm = (v0 + v1) / 2
        a, b = rb.verts.new(P(*cq(u0 + half, vm), z0 + rise)), rb.verts.new(P(*cq(u1 - half + 0.01, vm), z0 + rise))
        faces = ((c[0], c[1], b, a), (c[1], c[2], b), (c[2], c[3], a, b), (c[3], c[0], a))
    else:
        um = (u0 + u1) / 2
        a, b = rb.verts.new(P(*cq(um, v0 + half), z0 + rise)), rb.verts.new(P(*cq(um, v1 - half + 0.01), z0 + rise))
        faces = ((c[0], c[1], a), (c[1], c[2], b, a), (c[2], c[3], b), (c[3], c[0], a, b))
    for face in faces:
        rb.faces.new(face)


def facade(p0, p1, normal, zs, gap=3.2, w=1.1, h=1.8):
    """Windows along a wall from p0 to p1 (castle frame), facing `normal`, a row at each height in zs."""
    L = math.dist(p0, p1)
    count = int(L / gap)
    nrm = turned(*normal)
    for k in range(count):
        s_ = (k + 0.5) / count
        x, y = cq(p0[0] + (p1[0] - p0[0]) * s_ + normal[0] * 0.05, p0[1] + (p1[1] - p0[1]) * s_ + normal[1] * 0.05)
        for z in zs:
            WINDOWS.append(spec(x, y, z, w, h, nrm))


# the square base: its battered foot, the travertine cordon, the wall above, its cornice, walkway and parapet
PH = 44.0                       # the base's half side
PT = STREET + 16.0              # its top
frustum(M['brick'], PH + 1.4, PH + 0.3, STREET - 1.0, STREET + 10.0)
frustum(M['trav'], PH + 0.8, PH + 0.8, STREET + 10.0, STREET + 10.8)
frustum(M['brick'], PH + 0.3, PH + 0.3, STREET + 10.8, PT - 0.2)
frustum(M['trav'], PH + 0.6, PH + 0.6, PT - 0.6, PT)
frustum(M['walk'], PH - 0.2, PH - 0.2, PT - 0.3, PT + 0.05)
for u0, u1, v0, v1 in ((-PH + 0.2, PH - 0.2, -PH + 0.2, -PH + 1.0), (-PH + 0.2, PH - 0.2, PH - 1.0, PH - 0.2), (-PH + 0.2, -PH + 1.0, -PH + 1.0, PH - 1.0), (PH - 1.0, PH - 0.2, -PH + 1.0, PH - 1.0)):
    block(M['brick'], u0, u1, v0, v1, PT, PT + 1.2)
for p0, p1, normal in (((-PH - 0.3, -PH - 0.3), (PH + 0.3, -PH - 0.3), (0, -1)), ((PH + 0.3, -PH - 0.3), (PH + 0.3, PH + 0.3), (1, 0)), ((PH + 0.3, PH + 0.3), (-PH - 0.3, PH + 0.3), (0, 1)), ((-PH - 0.3, PH + 0.3), (-PH - 0.3, -PH - 0.3), (-1, 0))):
    facade(p0, p1, normal, (STREET + 12.4,), gap=9.0, w=1.0, h=1.4)
# the gate on the river side, its travertine frame and the papal arms over it
block(M['trav'], -5.5, 5.5, -PH - 1.4, -PH + 0.2, STREET - 0.5, STREET + 9.6)
block(M['trav'], -6.2, 6.2, -PH - 1.7, -PH + 0.2, STREET + 9.6, STREET + 10.4)
block(M['whiteMarble'], -2.6, 2.6, -PH - 1.6, -PH + 0.2, STREET + 11.2, STREET + 14.8)
gx, gy = cq(0.0, -PH - 1.45)
ARCHED.append(spec(gx, gy, STREET, 3.6, 6.4, turned(0, -1), 'round'))
block(M['setts'], -3.0, 3.0, -PH - 9.0, -PH - 1.0, STREET - 0.3, STREET + 0.15)

# the round bastions at the corners: a battered foot, the cordon, the wall, a cornice and the parapet
TOWERS = [((-43.0 - OX, 19.0 - OY), 13.0), ((-48.5 - OX, 109.0 - OY), 16.0), ((43.0 - OX, 115.0 - OY), 16.5), ((45.0 - OX, 22.5 - OY), 11.0)]
for k, ((tx, ty), r) in enumerate(TOWERS):
    base = P(tx, ty, STREET - 1.0)
    lathe(f'bastion{k}', M['brick'], [(rr * S, z * S) for rr, z in ((r + 1.4, 0.0), (r + 0.3, 11.0), (r + 0.3, 18.2), (r + 0.25, 20.6), (r - 0.7, 20.6), (r - 0.7, 19.4), (0.0, 19.4))], base, segs=96)
    cylinder(f'bastionWalk{k}', M['walk'], (r - 0.7) * S, 0.15 * S, P(tx, ty, STREET + 18.35), segs=96)
    lathe(f'bastionCordon{k}', M['trav'], [(rr * S, z * S) for rr, z in ((r + 0.3, 10.8), (r + 0.85, 11.1), (r + 0.85, 11.9), (r + 0.3, 12.2))], base, segs=96)
    lathe(f'bastionCornice{k}', M['trav'], [(rr * S, z * S) for rr, z in ((r + 0.3, 18.0), (r + 0.75, 18.3), (r + 0.75, 19.0), (r + 0.28, 19.2))], base, segs=96)
    for j in range(16):
        a = 2 * math.pi * j / 16
        ca, sa = math.cos(a), math.sin(a)
        if math.hypot(tx + r * ca - CX, ty + r * sa - CY) > math.hypot(tx - CX, ty - CY) - 2.0:
            SLITS.append(spec(tx + (r + 0.87) * ca, ty + (r + 0.87) * sa, STREET + 4.5, 0.6, 1.2, (ca, sa)))
            SLITS.append(spec(tx + (r + 0.29) * ca, ty + (r + 0.29) * sa, STREET + 18.4, 0.9, 0.8, (ca, sa)))

# Hadrian's drum: the ancient stone, a travertine band, the brick above, a band of corbels and the battlements
DR = 33.0
D1, D2 = PT + 12.0, STREET + 36.0          # where the brick begins, the drum's top
lathe('drumStone', M['peperino'], [(DR * S, 0.0), (DR * S, (D1 - PT + 0.4) * S), (0.0, (D1 - PT + 0.4) * S)], P(CX, CY, PT - 0.4), segs=160)
lathe('drumBand', M['trav'], [(rr * S, z * S) for rr, z in ((DR, D1 - 0.3), (DR + 0.4, D1), (DR + 0.4, D1 + 0.8), (DR - 0.2, D1 + 1.0))], P(CX, CY, 0.0), segs=160)
lathe('drumBrick', M['drumBrick'], [(rr * S, z * S) for rr, z in ((DR - 0.2, D1 + 0.9), (DR - 0.4, D2 - 1.6), (0.0, D2 - 1.6))], P(CX, CY, 0.0), segs=160)
lathe('drumCorbels', M['trav'], [(rr * S, z * S) for rr, z in ((DR - 0.4, D2 - 1.8), (DR + 0.5, D2 - 1.0), (DR + 0.5, D2), (DR - 0.6, D2), (DR - 0.6, D2 - 0.2), (0.0, D2 - 0.2))], P(CX, CY, 0.0), segs=160)
for j in range(72):
    a = 2 * math.pi * j / 72
    ca, sa = math.cos(a), math.sin(a)
    x, y = CX + (DR + 0.45) * ca, CY + (DR + 0.45) * sa
    prism(mesh_for(M['trav']), [(x + 0.35 * sa, y - 0.35 * ca), (x - 0.35 * sa, y + 0.35 * ca), (x - 0.35 * sa - 0.9 * ca, y + 0.35 * ca - 0.9 * sa), (x + 0.35 * sa - 0.9 * ca, y - 0.35 * ca - 0.9 * sa)], D2 - 2.6, D2 - 1.6)
lathe('drumParapet', M['drumBrick'], [(rr * S, z * S) for rr, z in ((DR + 0.3, D2), (DR + 0.3, D2 + 1.2), (DR - 0.7, D2 + 1.2), (DR - 0.7, D2))], P(CX, CY, 0.0), segs=160)
for j in range(60):
    a = 2 * math.pi * j / 60
    ca, sa = math.cos(a), math.sin(a)
    x, y = CX + (DR - 0.2) * ca, CY + (DR - 0.2) * sa
    prism(mesh_for(M['drumBrick']), [(x - 0.5 * ca + 1.0 * sa, y - 0.5 * sa - 1.0 * ca), (x + 0.5 * ca + 1.0 * sa, y + 0.5 * sa - 1.0 * ca),
                                     (x + 0.5 * ca - 1.0 * sa, y + 0.5 * sa + 1.0 * ca), (x - 0.5 * ca - 1.0 * sa, y - 0.5 * sa + 1.0 * ca)], D2 + 1.2, D2 + 2.6)
for j in range(36):
    a = 2 * math.pi * (j + 0.5) / 36
    ca, sa = math.cos(a), math.sin(a)
    WINDOWS.append(spec(CX + (DR - 0.25) * ca, CY + (DR - 0.25) * sa, D1 + 3.2, 1.3, 2.0, (ca, sa)))
    if j % 2:
        SLITS.append(spec(CX + (DR + 0.02) * ca, CY + (DR + 0.02) * sa, PT + 4.0, 0.6, 1.6, (ca, sa)))
cylinder('drumWalk', M['trav'], (DR - 0.65) * S, 0.25 * S, P(CX, CY, D2 - 0.2), segs=160)

# on the drum's top: the keep and its terrace, the apartments, the two loggias and the two courtyards
TZ = D2 + 0.05
TERR = TZ + 14.0                 # the Terrace of the Angel
block(M['ochre'], -11.0, 11.0, -9.0, 11.0, TZ, TERR - 0.3)
block(M['trav'], -11.5, 11.5, -9.5, 11.5, TERR - 0.8, TERR)
block(M['terrace'], -11.0, 11.0, -9.0, 11.0, TERR - 0.1, TERR + 0.1)
for u0, u1, v0, v1 in ((-11.3, 11.3, -9.3, -8.8), (-11.3, 11.3, 10.8, 11.3), (-11.3, -10.8, -8.8, 10.8), (10.8, 11.3, -8.8, 10.8)):
    block(M['ochre'], u0, u1, v0, v1, TERR, TERR + 1.1)
for p0, p1, normal in (((-11.0, -9.0), (11.0, -9.0), (0, -1)), ((11.0, -9.0), (11.0, 11.0), (1, 0)), ((11.0, 11.0), (-11.0, 11.0), (0, 1)), ((-11.0, 11.0), (-11.0, -9.0), (-1, 0))):
    facade(p0, p1, normal, (TZ + 8.4, TZ + 11.6), gap=3.4, w=1.1, h=1.9)
block(M['trav'], -1.6, 1.6, 2.4, 5.6, TERR, TERR + 3.0)                       # the archangel's pedestal
for u in (-8.6, -6.4):                                                          # the bell's frame
    block(M['trav'], u - 0.3, u + 0.3, -7.2, -6.6, TERR, TERR + 3.4)
block(M['trav'], -8.9, -6.1, -7.2, -6.6, TERR + 3.4, TERR + 3.9)
bx_, by_ = cq(-7.5, -6.9)
lathe('bell', M['bell'], [(rr * S, z * S) for rr, z in ((0.75, 0.0), (0.7, 0.2), (0.5, 0.7), (0.45, 1.2), (0.0, 1.3))], P(bx_, by_, TERR + 1.9), segs=24, smooth=True)
# the apartments to the south and the Loggia of Julius II towards the bridge
block(M['ochre'], -17.0, 17.0, -24.0, -9.0, TZ, TZ + 8.0)
hip(M['roof'], -17.0, 17.0, -24.0, -9.0, TZ + 8.0, 3.2)
facade((-17.0, -24.0), (17.0, -24.0), (0, -1), (TZ + 4.9,), gap=3.4)
facade((17.0, -24.0), (17.0, -9.0), (1, 0), (TZ + 1.2, TZ + 4.9), gap=3.4)
facade((-17.0, -9.0), (-17.0, -24.0), (-1, 0), (TZ + 1.2, TZ + 4.9), gap=3.4)
arcade_path('loggiaJulius', M['trav'], [(x * S, y * S) for x, y in (cq(u, -27.6) for u in (-9.0, -3.0, 3.0, 9.0))], 1.0 * S, G + TZ * S, 5.6 * S, 2.1 * S)
block(M['trav'], -9.4, 9.4, -27.8, -24.0, TZ + 5.6, TZ + 6.2)
block(M['trav'], -9.2, 9.2, -27.4, -24.0, TZ - 0.05, TZ + 0.25)
hip(M['roof'], -9.4, 9.4, -27.8, -24.0, TZ + 6.2, 1.2, over=0.3)
# the apartments to the north, the Loggia of Paul III towards Prati
block(M['cream'], -20.0, 20.0, 11.0, 23.0, TZ, TZ + 8.5)
hip(M['roof'], -20.0, 20.0, 11.0, 23.0, TZ + 8.5, 2.8)
facade((20.0, 11.0), (20.0, 23.0), (1, 0), (TZ + 1.2, TZ + 5.2), gap=3.4)
facade((-20.0, 23.0), (-20.0, 11.0), (-1, 0), (TZ + 1.2, TZ + 5.2), gap=3.4)
arcade_path('loggiaPaul', M['trav'], [(x * S, y * S) for x, y in (cq(u, 26.6) for u in (11.0, 6.6, 2.2, -2.2, -6.6, -11.0))], 1.0 * S, G + (TZ + 2.4) * S, 5.0 * S, 1.7 * S)
block(M['trav'], -11.4, 11.4, 23.0, 26.8, TZ, TZ + 2.4)
block(M['trav'], -11.4, 11.4, 23.0, 26.8, TZ + 7.4, TZ + 8.0)
hip(M['roof'], -11.4, 11.4, 23.0, 26.8, TZ + 8.0, 1.1, over=0.3)
# the Courtyard of the Angel to the west with its marble angel, the Courtyard of the Well to the east
block(M['ochre'], -26.0, -21.0, -7.0, 9.0, TZ, TZ + 5.5)
hip(M['roof'], -26.0, -21.0, -7.0, 9.0, TZ + 5.5, 1.6)
facade((-21.0, 9.0), (-21.0, -7.0), (1, 0), (TZ + 1.2,), gap=3.2)
block(M['cream'], 21.0, 26.0, -7.0, 9.0, TZ, TZ + 5.5)
hip(M['roof'], 21.0, 26.0, -7.0, 9.0, TZ + 5.5, 1.6)
facade((21.0, -7.0), (21.0, 9.0), (-1, 0), (TZ + 1.2,), gap=3.2)
block(M['trav'], -17.2, -14.8, -0.2, 2.2, TZ, TZ + 2.0)                       # the marble angel's pedestal
wx, wy = cq(16.0, 1.0)
lathe('well', M['trav'], [(rr * S, z * S) for rr, z in ((1.2, 0.0), (1.2, 1.0), (0.9, 1.0), (0.9, 0.2), (0.0, 0.2))], P(wx, wy, TZ), segs=24)
for u in (14.6, 17.4):
    block(M['iron'], u - 0.1, u + 0.1, 0.9, 1.1, TZ + 1.0, TZ + 3.0)
block(M['iron'], 14.5, 17.5, 0.9, 1.1, TZ + 3.0, TZ + 3.2)


# ------------------------------------------------------------------ the statues (the scans)
def scan_mesh(folder, cut, turn, mat):
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=turn, height=S, z=0.0, mat=mat, report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIGURES = {'angel': scan_mesh('st-michael', 0.33, 0.0, M['whiteMarble']), 'saint': scan_mesh('st-cyril', 0.2, 180.0, M['whiteMarble'])}
FIGURES['archangel'] = FIGURES['angel'].copy()
FIGURES['archangel'].materials[0] = M['bronze']


def statue(figure, x, y, z, height_, facing):
    """A statue `height_` metres tall standing at (x, y, z), facing `facing` radians (0 east)."""
    ob = bpy.data.objects.new(f'statue{len(STATUES)}', FIGURES[figure])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(height_, 4)
    STATUES.append(ob)


SOUTH = ROT - math.pi / 2
statue('archangel', *cq(0.0, 4.0), TERR + 3.0, 8.0, SOUTH)
statue('angel', *cq(-16.0, 1.0), TZ + 2.0, 3.6, SOUTH)


# ------------------------------------------------------------------ the Ponte Sant'Angelo: five arches, its cutwaters, the angels and the two apostles
BA, BB = (5.0 - OX, 0.0 - OY), (12.5 - OX, -125.0 - OY)
BL = math.dist(BA, BB)
bt = ((BB[0] - BA[0]) / BL, (BB[1] - BA[1]) / BL)
bn = (-bt[1], bt[0])            # across it, upstream (east)
BH = 4.8                        # its half width


def along(u, v):
    return (BA[0] + bt[0] * u + bn[0] * v, BA[1] + bt[1] * u + bn[1] * v)


ARCHES = [(9.0, 21.5, QUAY), (28.5, 46.5, 1.4), (53.5, 72.5, 1.4), (79.5, 97.5, 1.4), (104.5, 117.0, QUAY)]
profile = [(-3.0, DECK), (129.0, DECK), (129.0, -1.5)]
for u0, u1, spring in reversed(ARCHES):
    r_ = (u1 - u0) / 2
    profile += [(u1, -1.5), (u1, spring)]
    profile += [((u0 + u1) / 2 + r_ * math.cos(math.pi * k / 16), spring + r_ * math.sin(math.pi * k / 16)) for k in range(1, 16)]
    profile += [(u0, spring), (u0, -1.5)]
profile.append((-3.0, -1.5))
bm_ = mesh_for(M['trav'])
add_prism(bm_, [bm_.verts.new(P(*along(u, -BH), z)) for u, z in profile], [bm_.verts.new(P(*along(u, BH), z)) for u, z in profile])
for u0, u1 in ((21.5, 28.5), (46.5, 53.5), (72.5, 79.5), (97.5, 104.5)):
    um = (u0 + u1) / 2
    for side, tip in ((1, 11.0), (-1, 8.0)):
        bm_ = mesh_for(M['trav'])
        add_prism(bm_, [bm_.verts.new(P(*along(u, side * v), -1.5)) for u, v in ((u0, BH), (u1, BH), (um, tip))],
                  [bm_.verts.new(P(*along(u, side * v), z)) for u, v, z in ((u0, BH, 8.6), (u1, BH, 8.6), (um, tip, 6.6))])
prism(mesh_for(M['setts']), [along(-3.0, -BH + 0.45), along(129.0, -BH + 0.45), along(129.0, BH - 0.45), along(-3.0, BH - 0.45)], DECK - 0.1, DECK + 0.08)
for v0, v1 in ((-BH, -BH + 0.45), (BH - 0.45, BH)):
    prism(mesh_for(M['trav']), [along(-3.0, v0), along(129.0, v0), along(129.0, v1), along(-3.0, v1)], DECK, DECK + 1.15)
    prism(mesh_for(M['trav']), [along(-3.0, v0 - 0.15), along(129.0, v0 - 0.15), along(129.0, v1 + 0.15), along(-3.0, v1 + 0.15)], DECK + 1.15, DECK + 1.35)
for u in (14.0, 36.3, 58.6, 80.9, 103.2):
    for side in (-1, 1):
        prism(mesh_for(M['trav']), [along(u - 0.8, side * (BH - 1.0)), along(u + 0.8, side * (BH - 1.0)), along(u + 0.8, side * (BH + 0.5)), along(u - 0.8, side * (BH + 0.5))], DECK, DECK + 2.6)
        statue('angel', *along(u, side * (BH - 0.25)), DECK + 2.6, 3.4, math.atan2(-side * bn[1], -side * bn[0]))
for side in (-1, 1):
    prism(mesh_for(M['trav']), [along(122.6, side * (BH + 0.4)), along(125.4, side * (BH + 0.4)), along(125.4, side * (BH + 2.8)), along(122.6, side * (BH + 2.8))], STREET - 0.5, DECK + 4.2)
    statue('saint', *along(124.0, side * (BH + 1.6)), DECK + 4.2, 4.6, math.atan2(-bt[1], -bt[0]))


# ------------------------------------------------------------------ the palazzi on the far bank and round the edges, roofed from their outlines
OV = 0.5            # the roofs' overhang, metres
GRID = 0.6          # the roofs' grid, metres
STOREY = 3.8        # a Roman floor
SKIP = {'Castel Sant’Angelo', 'Passetto di Borgo'}


def frame_of(pts):
    """The building's long axis: (t, n) unit vectors and its extent (u0, u1, v0, v1) along them."""
    best = None
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.8:
            continue
        t = ((bx - ax) / L, (by - ay) / L)
        us = [x * t[0] + y * t[1] for x, y in pts]
        vs = [-x * t[1] + y * t[0] for x, y in pts]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]:
            best = (area, t, min(us), max(us), min(vs), max(vs))
    _, t, u0, u1, v0, v1 = best
    if u1 - u0 < v1 - v0:
        t, u0, u1, v0, v1 = (-t[1], t[0]), v0, v1, -u1, -u0
    return t, (-t[1], t[0]), (u0, u1, v0, v1)


def local_sd(rings, X, Y):
    """Signed distance (inside positive) from points to the outline's rings."""
    within = np.zeros(X.shape, dtype=bool)
    d = np.full(X.shape, 1e6)
    for ring_ in rings:
        for (ax, ay), (bx, by) in zip(ring_, ring_[1:] + ring_[:1]):
            if ay != by:
                within ^= ((ay > Y) != (by > Y)) & (X < ax + (bx - ax) * (Y - ay) / (by - ay))
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            if L2 > 1e-9:
                tt = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0.0, 1.0)
                d = np.minimum(d, np.hypot(X - ax - tt * dx, Y - ay - tt * dy))
    return np.where(within, d, -d)


def house(rings, levels, wall_mat, roof_mat, pitch=0.5, cap=3.2):
    """A palazzo from its outline: walls to the eaves, a low hipped roof over the whole outline (its
    courtyards open), windows with shutters on the walls that face the street."""
    outer = rings[0]
    t, n, ext = frame_of(outer)
    g_low = min(at(H_L, x, y) for x, y in outer)
    eave = max(at(H_L, x, y) for x, y in outer) + levels * STOREY + 0.6
    u0, u1, v0, v1 = ext
    us = np.arange(u0 - OV - GRID, u1 + OV + 2 * GRID, GRID)
    vs = np.arange(v0 - OV - GRID, v1 + OV + 2 * GRID, GRID)
    U, V = np.meshgrid(us, vs)
    X, Y = U * t[0] + V * n[0], U * t[1] + V * n[1]
    sd = local_sd(rings, X, Y)
    covered = sd > -OV
    if covered.sum() < 4:
        return
    near = covered.copy()
    near[1:, :] |= covered[:-1, :]
    near[:-1, :] |= covered[1:, :]
    near[:, 1:] |= covered[:, :-1]
    near[:, :-1] |= covered[:, 1:]
    gv, gu = np.gradient(sd, GRID)
    g2 = np.maximum(gu * gu + gv * gv, 1e-6)
    step_ = np.where(covered, 0.0, (-OV - sd) / g2)
    U2, V2 = U + step_ * gu, V + step_ * gv
    Z = eave + pitch * np.clip(np.where(covered, sd, -OV), -OV, cap / pitch)
    X2, Y2 = U2 * t[0] + V2 * n[0], U2 * t[1] + V2 * n[1]
    rb = mesh_for(roof_mat)
    verts = {}
    rows, cols = U.shape
    for j in range(rows):
        for i in range(cols):
            if near[j, i]:
                verts[j, i] = rb.verts.new(P(float(X2[j, i]), float(Y2[j, i]), float(Z[j, i])))
    for j in range(rows - 1):
        for i in range(cols - 1):
            quad = [verts.get(k) for k in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))]
            if all(quad) and (covered[j, i] or covered[j, i + 1] or covered[j + 1, i] or covered[j + 1, i + 1]):
                rb.faces.new(quad)
    wb = mesh_for(wall_mat)
    for ring_ in rings:
        pts = ring_ + ring_[:1]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            wb.faces.new((wb.verts.new(P(ax, ay, g_low - 1.0)), wb.verts.new(P(bx, by, g_low - 1.0)), wb.verts.new(P(bx, by, eave)), wb.verts.new(P(ax, ay, eave))))
    turn_ = 1.0 if signed_area(outer) > 0 else -1.0
    for (ax, ay), (bx, by) in zip(outer, outer[1:] + outer[:1]):
        L = math.hypot(bx - ax, by - ay)
        count = int((L - 1.0) / 3.4)
        if count < 1:
            continue
        tx, ty = (bx - ax) / L, (by - ay) / L
        nx, ny = turn_ * ty, -turn_ * tx
        mx, my = (ax + bx) / 2, (ay + by) / 2
        if cell(B_L, mx + nx * 1.6, my + ny * 1.6) or not in_tile(mx, my, 1.0):
            continue
        z = g_low + 1.2
        while z + 2.0 < eave - 0.8:
            for k in range(count):
                s_ = (k + 0.5) / count
                x, y = ax + (bx - ax) * s_ + nx * 0.05, ay + (by - ay) * s_ + ny * 0.05
                WINDOWS.append(spec(x, y, z, 1.2, 2.0, (nx, ny)))
                if z > g_low + 3.0:
                    for side in (-1, 1):
                        SHUTTERS.append(spec(x + side * tx * 0.95, y + side * ty * 0.95, z, 0.6, 2.0, (nx, ny)))
            z += STOREY


def outline_of(b):
    outer = cleaned(b['p'])
    if signed_area(outer) < 0:
        outer = outer[::-1]
    if any(math.hypot(x, y) > RC - 0.6 for x, y in outer):
        whole = signed_area(outer)
        outer = clip_circle(outer, RC - 0.6)
        if len(outer) < 3 or signed_area(outer) < 0.45 * whole or signed_area(outer) < 120.0:
            return []                   # a sliver cut by the tile's edge reads as a bare wall
    inner = [cleaned(r) for r in b.get('i') or [] if all(math.hypot(x, y) < RC - 0.6 for x, y in r)]
    return [outer] + inner


for b in BUILDINGS:
    if b.get('n') in SKIP:
        continue
    rings = outline_of(b)
    if not rings:
        continue
    try:
        levels = int(float(b.get('l') or 0))
    except ValueError:
        levels = 0
    if not levels:
        levels = rng.choice((4, 5, 5, 6))
    if b.get('k') == 'church':
        house(rings, levels, M['cream'], M['roof'], pitch=0.6, cap=4.0)
    else:
        house(rings, levels, rng.choice(HOUSES), M['roof'])


# ------------------------------------------------------------------ the windows, then every wall and roof
glazed('windows', WINDOWS, M['frame'], bars=True)
windows('shutters', M['shutter'], SHUTTERS, depth=0.004)
glazed('arched', ARCHED, M['trav'], glass=M['dark'], bars=False)
windows('slits', M['dark'], SLITS, depth=0.004)
for name, (bm_, mat) in WALL_BM.items():
    finish(f'built_{name}', bm_, mat, smooth_sides=False)


# ------------------------------------------------------------------ trees: the plane trees along the Lungotevere, the gardens, the moat
def near_castle(x, y, pad):
    u = (x - CX) * math.cos(ROT) + (y - CY) * math.sin(ROT)
    v = -(x - CX) * math.sin(ROT) + (y - CY) * math.cos(ROT)
    if abs(u) < PH + pad and abs(v) < PH + pad:
        return True
    return any(math.hypot(x - tx_, y - ty_) < r + pad for (tx_, ty_), r in TOWERS)


def near_bridge(x, y, pad):
    u = (x - BA[0]) * bt[0] + (y - BA[1]) * bt[1]
    v = (x - BA[0]) * bn[0] + (y - BA[1]) * bn[1]
    return -pad < u < BL + pad and abs(v) < BH + pad


def free_for_tree(x, y):
    if not in_tile(x, y, 5.0) or near_castle(x, y, 8.0) or near_bridge(x, y, 12.0):
        return False
    if cell(L_L, x, y) in (4, 5) or cell(D_L, x, y) < 3.0:
        return False
    if any(math.hypot(x - qx, y - qy) < 6.0 for qx, qy in TREE_SPOTS):
        return False
    return not any(cell(B_L, x + dx, y + dy) for dx, dy in ((0, 0), (4, 0), (-4, 0), (0, 4), (0, -4)))


def plane_tree(x, y, h):
    tree(f'tree{len(TREE_SPOTS)}', x * S, y * S, h * S, h * 0.36 * S, mat=rng.choice(('leaf', 'leaf', 'leafDark')), z=G + height(x, y) * S)
    TREE_SPOTS.append((x, y))


for row in PLAN['rows']:
    line = cleaned(row['p'])
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        L = math.hypot(bx - ax, by - ay)
        for k in range(int(L / 10.0) + 1):
            x, y = ax + (bx - ax) * k * 10.0 / L, ay + (by - ay) * k * 10.0 / L
            if free_for_tree(x, y):
                plane_tree(x, y, rng.uniform(13.0, 16.0))
for x, y in PLAN['trees']:
    if free_for_tree(x, y):
        plane_tree(x, y, rng.uniform(9.0, 13.0))
for g in PLAN['green']:
    if g['k'] != 'forest':
        continue
    poly = cleaned(g['p'])
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    mask = inside(poly).tolist()
    for _ in range(int(abs(signed_area(poly)) * 0.004) + 1):
        x, y = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
        if cell(mask, x, y) and free_for_tree(x, y):
            plane_tree(x, y, rng.uniform(9.0, 12.0))
print('TREES', len(TREE_SPOTS))


# ------------------------------------------------------------------ people on the bridge, the riverside, the castle's terraces
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')


def someone(x, y, z):
    person(f'p{len(PEOPLE)}', x * S, y * S, rng.random() * 6.28, SHIRTS[len(PEOPLE) % 5], scale=PS, z=G + z * S)
    PEOPLE.append((x, y))


for _ in range(26):
    someone(*along(rng.uniform(0.0, 126.0), rng.uniform(-BH + 1.0, BH - 1.0)), DECK + 0.08)
for _ in range(1500):
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not in_tile(x, y, 3.0) or cell(L_L, x, y) not in (2, 3) or cell(B_L, x, y) or near_castle(x, y, 1.0) or near_bridge(x, y, 1.0):
        continue
    if rng.random() < 0.3:
        someone(x, y, height(x, y))
    if len(PEOPLE) >= 90:
        break
for u, v, z in ((-6.0, -4.0, TERR + 0.1), (5.0, -6.0, TERR + 0.1), (3.0, 8.0, TERR + 0.1), (-29.5, -6.0, TZ + 0.2), (24.0, -22.0, TZ + 0.2), (29.5, 6.0, TZ + 0.2), (-15.0, -5.0, TZ + 0.2),
                (-40.0, -30.0, PT + 0.05), (38.0, -38.0, PT + 0.05), (-20.0, -41.0, PT + 0.05)):
    someone(*cq(u, v), z)
print('PEOPLE', len(PEOPLE))

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land_ob, tiber, rim_cut] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('castel-sant-angelo')
