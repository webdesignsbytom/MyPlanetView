# The Cité of Carcassonne in the high-quality look (hq.py, parts.py), laid out in metres with north up
# the plan, turned so the Porte Narbonnaise faces the viewer: the whole Cité on its hill, the double ring
# of walls with the grassy lices between them. The inner wall is high, its round towers of every girth
# and height under steep slate cones flaring at the eaves, coursed, each with its iron finial, a few
# under low cones of red tiles, a few open and crenellated; the outer wall is lower, its towers mostly
# open and crenellated. Both are of coursed stone, the older outer ring rougher and darker, mended in
# patches, arrow slits in the towers, battlements all along. At the east the Porte Narbonnaise: two
# great towers under tall cones either side of the gate, its pointed arch in three orders, the Virgin's
# niche and the machicolation over it, the gate's own slate roof between the towers; and in front, its
# barbican, a crescent of crenellated wall with its own gate on the road. On the west side the Château
# Comtal behind its dry moat and counterscarp: curtain walls and nine towers, some with timber hoardings
# under their cones and along the east front, the tall square Tour Pinte, the halls round the courtyard
# under red tiles, the bridge to the gate and the round barbican on the Place du Château. In the south
# the Basilica of Saint-Nazaire: its Romanesque nave and aisles behind the crenellated west tower, its
# tall Gothic transept and choir with buttresses and pinnacles, the rose windows in the transept's ends,
# under slate. The town between: houses of two to four storeys, cream, ochre and stone, packed along
# narrow lanes that wind between the gates and the squares, under low-pitched roofs of red canal tiles,
# windows, shutters and chimneys. Outside, the hill falls away all round under vineyards in rows that
# follow its contours, parcel by parcel with grass between, some lying fallow; groups of oaks and
# cypresses; the road climbing to the barbican's gate with visitors on it, and people in the lices, the
# streets and the squares. The Cité is drawn a little shorter north to south than it is, so it fills
# the tile; the hill much lower than it is; the people half as large again as life.
# Run: blender -b --factory-startup -P carcassonne.py -- carcassonne-1024.png 1024 carcassonne.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(389269)
PL = Plan(0.0078)
S = PL.S
REACH = PL.reach
TOWN, LICES, OUTFOOT, RIMH = 21.0, 18.0, 15.0, 1.5     # the town's ground, the lices', the hill's at the outer wall's foot and at the rim
IA, IB = 96.0, 146.0                                  # the inner wall's oval: half-widths east-west and north-south
OA, OB = 118.0, 168.0                                 # the outer wall's
HX, HY = OA + 2.0, OB + 2.0                           # the hill's ovals start at the outer wall
BBX, BBY, BBR = 118.0, 15.0, 14.0                     # the Porte Narbonnaise's barbican
K = Kit(PL)

# ------------------------------------------------------------------ materials
STONE = cavity(ashlar('ccStone', '#c3af8f', '#8f826c', '#ae997a', 1.5, 0.55, S), 0.008, 0.55)
OLD = cavity(rubble('ccOldStone', '#ad9b7e', '#7d7160', 0.9, 0.4, S, vary='#9d8b70'), 0.008, 0.55)
SLATE = cavity(banded(material('ccSlate', '#4e545d', 0.42, vary='#5a6069', vary_scale=60, metallic=0.1), 'Z', 0.314 / (0.9 * S), strength=0.35), 0.006, 0.6)
TILE = cavity(banded(material('ccConeTile', '#b0603f', 0.75, vary='#9f5538', vary_scale=60), 'Z', 0.314 / (0.6 * S), strength=0.3), 0.006, 0.6)
MATS_K = {
    'stone': STONE, 'old': OLD, 'slate': SLATE, 'tile': TILE,
    'trim': cavity(material('ccTrim', '#d8cbb0', 0.8, vary='#cbbda0', vary_scale=12, bump=0.15, bump_scale=150), 0.006, 0.6),
    'patch': material('ccPatch', '#a69479', 0.9, vary='#988769', vary_scale=40, bump=0.3, bump_scale=300),
    'wood': material('ccHoarding', '#6b4b31', 0.85, vary='#5d412b', vary_scale=60, bump=0.3, bump_scale=600),
    'slit': material('ccSlit', '#2a2521', 0.9), 'shade': material('ccShade', '#3a322b', 0.9),
    'glass': material('ccGlass', '#363c46', 0.35, vary='#424a56', vary_scale=20), 'door': material('ccDoor', '#4d3727', 0.7),
    'shutA': material('ccShutterA', '#62808c', 0.7), 'shutB': material('ccShutterB', '#7a8a62', 0.7),
    'iron': material('ccIron', '#30343a', 0.5, metallic=0.6), 'trunk': material('ccTrunk', '#584a3c', 0.9),
    'ridge': material('ccRidge', '#9a4f35', 0.8, vary='#8a4630', vary_scale=40),
    'chimney': material('ccChimney', '#c9b89c', 0.85, vary='#b9a68a', vary_scale=40),
}
HOUSE_WALLS = ['hw0', 'hw1', 'hw2', 'hw3', 'hw4']
for k, (c, v) in enumerate((('#c6af8e', '#b9a281'), ('#bea17a', '#b19570'), ('#cbb795', '#bdaa89'), ('#d3c09f', '#c6b292'), ('#b89c78', '#aa8f6c'))):
    MATS_K[f'hw{k}'] = cavity(material(f'ccHouse{k}', c, 0.85, vary=v, vary_scale=40, bump=0.1, bump_scale=300), 0.006, 0.6)
HOUSE_ROOFS = ['hr0', 'hr1', 'hr2']
for k, (c, v) in enumerate((('#b06446', '#a35c41'), ('#b96f4f', '#aa6447'), ('#a65c42', '#b46a4c'))):
    MATS_K[f'hr{k}'] = cavity(material(f'ccRoof{k}', c, 0.75, vary=v, vary_scale=90, bump=0.25, bump_scale=900), 0.006, 0.6)
VINE_ROLES = ['vine0', 'vine1', 'vine2']
for k, (c, v) in enumerate((('#55752f', '#63843a'), ('#668838', '#58792f'), ('#7b8c3c', '#6c8236'))):
    MATS_K[f'vine{k}'] = material(f'ccVine{k}', c, 0.85, vary=v, vary_scale=400, bump=0.6, bump_scale=2500, emission=(c, 0.12))


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def oval_ring(ax, ay, n, seed, jitter=0.22, wobble=0.02):
    """n points round an oval, a little irregular, as the walls' angles are."""
    r_ = random.Random(seed)
    pts = []
    for k in range(n):
        th = 2 * math.pi * (k + r_.uniform(-jitter, jitter)) / n
        s_ = 1.0 + r_.uniform(-wobble, wobble)
        pts.append((ax * s_ * math.cos(th), ay * s_ * math.sin(th)))
    return pts


def by_angle(pts, ax, ay):
    return sorted(pts, key=lambda p: math.atan2(p[1] / ay, p[0] / ax))


CH_W = [(-95.0, -34.0), (-95.0, 0.0), (-95.0, 34.0)]          # the château's west towers, in the inner wall
NARB = [(96.0, 3.0), (96.0, 27.0)]                            # the Porte Narbonnaise's towers
INNER = by_angle([p for p in oval_ring(IA, IB, 28, 11) if not (p[0] < -55 and abs(p[1]) < 52) and not (p[0] > 55 and -14 < p[1] < 44)] + CH_W + NARB, IA, IB)
OUTER = by_angle([p for p in oval_ring(OA, OB, 20, 12) if not (p[0] > 80 and -20 < p[1] < 50)] + [(118.0, -1.0), (116.4, 31.0)], OA, OB)


def poly_sd(px, py, poly):
    """Signed distance (metres) from points to a polygon, negative inside."""
    d = np.full(np.shape(px), 1e9)
    inside = np.zeros(np.shape(px), bool)
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.minimum(d, np.hypot(px - ax - t * dx, py - ay - t * dy))
        if dy:
            inside ^= ((ay > py) != (by > py)) & (px < ax + (py - ay) * dx / dy)
    return np.where(inside, -d, d)


def densify(pts, step=1.0):
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / step))
        out += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
    return out + [pts[-1]]


def line_dist(px, py, pts):
    d = np.full(np.shape(px), 1e9)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.minimum(d, np.hypot(px - ax - t * dx, py - ay - t * dy))
    return d


# ------------------------------------------------------------------ the ground: town, lices, the château's moat, the hill falling to the rim
STEP = 0.5
AXIS = np.arange(-REACH - 1.0, REACH + 1.0 + STEP / 2, STEP)
GX, GY = np.meshgrid(AXIS, AXIS)
DIN = poly_sd(GX, GY, INNER)
DOUT = np.minimum(poly_sd(GX, GY, OUTER), np.hypot(GX - BBX, GY - BBY) - BBR)
RHO = np.hypot(GX / HX, GY / HY)
RHO_RIM = REACH * RHO / np.maximum(np.hypot(GX, GY), 1e-6)
T = np.clip((RHO - 1.0) / np.maximum(RHO_RIM - 1.0, 1e-3), 0.0, 1.0)      # 0 at the outer wall's foot, 1 at the rim
THG = np.arctan2(GY / HY, GX / HX) % (2 * math.pi)
HILL = RIMH + (OUTFOOT - RIMH) * (0.6 * (1.0 - sstep(0.0, 1.0, T)) + 0.4 * (1.0 - T)) + 2.4 * np.sin(GX / 23.0 + 1.0) * np.sin(GY / 31.0) * T * (1.0 - T)
TOWNH = TOWN + 1.0 * np.clip(1.0 - (GX / IA) ** 2 - (GY / IB) ** 2, 0.0, 1.0)
LICESH = LICES + 0.25 * np.sin(GX / 9.0) * np.sin(GY / 13.0)
H = LICESH + (np.minimum(HILL, OUTFOOT) - LICESH) * sstep(-1.2, 1.2, DOUT)
H = TOWNH + (H - TOWNH) * sstep(-1.3, 1.3, DIN)
CX0, CX1, CY0, CY1 = -95.0, -56.0, -34.0, 34.0               # the château's curtain
MOAT = (((GX > CX1) & (GX < CX1 + 9.0) & (np.abs(GY) < CY1 + 9.0)) | ((np.abs(GY) > CY1) & (np.abs(GY) < CY1 + 9.0) & (GX > CX0) & (GX < CX1 + 9.0))) & (DIN < -1.0)
H = np.where(MOAT, TOWN - 5.0, H)
ROAD = [(133.0, 15.0), (146.0, 20.0), (157.0, 36.0), (163.0, 62.0), (162.5, 92.0), (157.0, 122.0), (148.0, 158.0), (140.0, 200.0)]
ROAD_D = densify(ROAD, 2.0)
ROADD = line_dist(GX, GY, ROAD_D)
near = ROADD < 9.0                                            # the road cut level across the slope
hc = np.zeros(GX.shape)
best = np.full(GX.shape, 1e9)
for rx, ry in ROAD_D:
    j, i = int(round((ry - AXIS[0]) / STEP)), int(round((rx - AXIS[0]) / STEP))
    j, i = min(max(j, 0), len(AXIS) - 1), min(max(i, 0), len(AXIS) - 1)
    dd = np.hypot(GX - rx, GY - ry)
    closer = near & (dd < best)
    hc = np.where(closer, H[j, i], hc)
    best = np.where(closer, dd, best)
H = np.where(near & (DOUT > 2.0), H + (hc - H) * (1.0 - sstep(3.5, 9.0, ROADD)), H)

# what covers the ground: 0 the town's paving, 1 the lices' grass, 2 vineyard soil, 3 the hill's grass, 4 the road, 5 the moat's grass, 6 gravel
ZONE = np.zeros(GX.shape, np.int8)
ZONE[(DIN > 0.0) & (DOUT < 0.0)] = 1
ZONE[(DIN > 0.0) & (DOUT < 0.0) & (np.abs(DIN + DOUT) < 2.6)] = 6          # the path along the lices
ZONE[DOUT >= 0.0] = 3
ZONE[MOAT] = 5


def metres_per_t(th):
    return REACH - math.hypot(HX * math.cos(th), HY * math.sin(th))


def oval_pt(th, t):
    rho = 1.0 + t * (REACH / math.hypot(HX * math.cos(th), HY * math.sin(th)) - 1.0)
    return HX * rho * math.cos(th), HY * rho * math.sin(th)


def metres_per_th(th, t):
    rho = 1.0 + t * (REACH / math.hypot(HX * math.cos(th), HY * math.sin(th)) - 1.0)
    return rho * math.hypot(HX * math.sin(th), HY * math.cos(th))


PARCELS = []                                                  # (from angle, to angle, from t, to t, kind, shade, row spacing)
th = 0.3
while th < 0.3 + 2 * math.pi - 0.08:
    dth = min(rng.uniform(28.0, 70.0) / metres_per_th(th, 0.5), 0.3 + 2 * math.pi - th)
    cuts = sorted([0.07, 0.95] + [rng.uniform(0.3, 0.72) for _ in range(rng.choice((0, 1, 1, 2)))])
    for t0, t1 in zip(cuts, cuts[1:]):
        u = rng.random()
        PARCELS.append((th, th + dth, t0, t1, 'vine' if u < 0.72 else 'fallow' if u < 0.88 else 'grove', rng.randrange(3), rng.uniform(2.3, 2.7)))
    th += dth
for th0, th1, t0, t1, kind, shade, sp in PARCELS:
    if kind == 'vine':
        thm = (th0 + th1) / 2
        pad_th, pad_t = 1.6 / metres_per_th(thm, (t0 + t1) / 2), 1.2 / metres_per_t(thm)
        ZONE[(((THG - th0 - pad_th) % (2 * math.pi)) < th1 - th0 - 2 * pad_th) & (T > t0 + pad_t) & (T < t1 - pad_t) & (DOUT > 3.0)] = 2
ZONE[(ROADD < 3.6) & (DOUT > 0.0)] = 6
ZONE[(ROADD < 3.0) & (DOUT > 0.0)] = 4


def at(X, Y):
    return (min(len(AXIS) - 1, max(0, int(round((Y - AXIS[0]) / STEP)))), min(len(AXIS) - 1, max(0, int(round((X - AXIS[0]) / STEP)))))


def ground(X, Y):
    """The ground's height (metres) at a plan point, bilinear."""
    fx = min(max((X - AXIS[0]) / STEP, 0.0), len(AXIS) - 1.001)
    fy = min(max((Y - AXIS[0]) / STEP, 0.0), len(AXIS) - 1.001)
    i, j = int(fx), int(fy)
    a, b = fx - i, fy - j
    return float(H[j, i] * (1 - a) * (1 - b) + H[j, i + 1] * a * (1 - b) + H[j + 1, i] * (1 - a) * b + H[j + 1, i + 1] * a * b)


GROUND_MATS = [ashlar('ccPaving', '#c4b69c', '#9c8e77', '#b8a98e', 0.8, 0.5, S),
               material('ccLices', '#8ea45a', 0.9, vary='#80984f', vary_scale=40, bump=0.25, bump_scale=600),
               material('ccVineSoil', '#ab9169', 0.95, vary='#9c9a62', vary_scale=180, bump=0.5, bump_scale=1200),
               material('ccHill', '#a2aa62', 0.92, vary='#93a057', vary_scale=60, bump=0.3, bump_scale=600),
               material('ccRoad', '#8d867a', 0.8, vary='#838075', vary_scale=60),
               material('ccMoat', '#7e9b50', 0.9, vary='#72904a', vary_scale=40, bump=0.25, bump_scale=600),
               material('ccGravel', '#c6b591', 0.95, vary='#b9a785', vary_scale=120, bump=0.3, bump_scale=900)]


def pick(z, nz, x, y):
    return int(ZONE[at(x / S, y / S)])


land = ground_tile(lambda x, y: ground(x / S, y / S) * S, GROUND_MATS, pick, rings=520, segs=1600)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ helpers: drums and cones in one mesh each, walls and towers
DRUMS, CONES = {}, {}


def drum(role, x, y, r, z0, z1, segs=40):
    bm = DRUMS.setdefault(role, bmesh.new())
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S,
                          matrix=Matrix.Translation(PL.p(x, y, (z0 + z1) / 2)))


def revolve(bm, x, y, z, prof, segs):
    """A profile of (radius, height) points turned about (x, y), a point where the radius is 0."""
    rings = []
    for r, zz in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(PL.p(x, y, z + zz))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + zz)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(segs):
                bm.faces.new((a[0], b[(k + 1) % segs], b[k]))
        elif len(b) == 1:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[0]))
        else:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))


def cone_roof(role, x, y, z, R, h, flare=1.3, course=1.3, lip=0.22):
    """A conical roof flaring at its eaves, laid in courses, each course's foot standing proud; its iron finial."""
    n = max(5, round(h / course))
    prof = [(0.0, -0.2), (R * 0.9, -0.2)]
    for c in range(n):
        t0, t1 = c / n, (c + 1) / n
        prof += [(R * (1 - t0) ** flare, h * t0), (R * (1 - t0) ** flare, h * t0 + lip)]
        if c == n - 1:
            prof.append((0.0, h))
        else:
            prof.append((R * (1 - t1) ** flare, h * t1))
    revolve(CONES.setdefault(role, bmesh.new()), x, y, z, prof, 40)
    K.box('iron', x - 0.12, y - 0.12, x + 0.12, y + 0.12, z + h - 0.5, z + h + 2.6)
    K.blob('iron', x, y, z + h + 0.9, 0.32, 1.3)


def ring_pts(x, y, r, n=18):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def slits(x, y, r, z0, z1, ox, oy, role='slit', n=3, levels=2):
    """Arrow slits round a tower, on the side turned out (ox, oy)."""
    a0 = math.atan2(oy, ox)
    for lv in range(levels):
        z = z0 + (z1 - z0) * (lv + 1) / (levels + 1)
        for k in range(n):
            a = a0 + (k - (n - 1) / 2) * 0.9 + 0.3 * (lv % 2)
            K.opening(role, x + r * math.cos(a), y + r * math.sin(a), z, 0.55, 2.3, math.cos(a), math.sin(a), 'rect', 0.3)


def tower(x, y, r, z0, ztop, roof, ox, oy, role='stone', hoard=False, cone_h=None):
    """A round tower: its drum, a corbelled band under the top, then a slate or tile cone (on timber
    hoardings when `hoard`), or battlements round an open top."""
    drum(role, x, y, r, z0, ztop)
    drum('trim', x, y, r + 0.35, ztop - 1.7, ztop - 1.1)
    slits(x, y, r, max(z0 + 2.0, ztop - 16.0), ztop - 2.0, ox, oy)
    if roof == 'flat':
        K.merlons(ring_pts(x, y, r - 0.4, max(10, int(r * 2.4))), ztop, closed=True, w=1.25, h=1.7, step=2.6, depth=0.8, role=role)
        return
    zr, R = ztop, r + 0.75
    if hoard:
        drum('wood', x, y, r + 1.0, ztop - 0.4, ztop + 2.9)
        for k in range(int(r * 1.6)):
            a = 2 * math.pi * k / int(r * 1.6)
            K.opening('shade', x + (r + 1.0) * math.cos(a), y + (r + 1.0) * math.sin(a), ztop + 0.8, 0.7, 0.9, math.cos(a), math.sin(a), 'rect', 0.25)
        zr, R = ztop + 2.9, r + 1.7
    if roof == 'slate':
        cone_roof('slate', x, y, zr, R, cone_h or R * rng.uniform(2.1, 2.6))
    else:
        cone_roof('tile', x, y, zr, R, R * 0.5, flare=1.0, course=1.0, lip=0.1)


def curtain(a, b, z0, z1, thick, role='stone', merl=True, patches=2):
    """A straight stretch of wall between two towers' centres, battlements on its outer edge (the
    polygons run anticlockwise, so out is to the right), its battered foot, patches of mending."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    K.turned_box(role, cx, cy, L, thick, z0, z1, ang)
    K.turned_box(role, cx + nx * 0.5, cy + ny * 0.5, L, thick + 1.0, z0, z0 + 3.5, ang)
    if merl:
        o = thick / 2 - 0.4
        K.merlons([(ax + nx * o, ay + ny * o), (bx + nx * o, by + ny * o)], z1, closed=False, w=1.3, h=1.7, step=2.8, depth=0.8, role=role)
    for _ in range(patches):
        t, z = rng.uniform(0.2, 0.8), rng.uniform(z0 + 4.0, z1 - 2.0)
        rx, rz = rng.uniform(1.5, 3.5), rng.uniform(1.0, 2.2)
        pts = [(rx * rng.uniform(0.75, 1.1) * math.cos(2 * math.pi * k / 9), z + rz * rng.uniform(0.75, 1.1) * math.sin(2 * math.pi * k / 9)) for k in range(9)]
        K.relief('patch', ax + (bx - ax) * t + nx * thick / 2, ay + (by - ay) * t + ny * thick / 2, nx, ny, -0.1, 0.06, pts)
    return nx, ny


def vertex_normals(poly):
    out = []
    n = len(poly)
    for k in range(n):
        (px, py), (cx, cy), (qx, qy) = poly[k - 1], poly[k], poly[(k + 1) % n]
        n1 = ((cy - py), -(cx - px))
        n2 = ((qy - cy), -(qx - cx))
        l1, l2 = math.hypot(*n1), math.hypot(*n2)
        vx, vy = n1[0] / l1 + n2[0] / l2, n1[1] / l1 + n2[1] / l2
        lv = math.hypot(vx, vy)
        out.append((vx / lv, vy / lv))
    return out


def low_ground(x, y, nx, ny, d=4.0):
    return min(ground(x + nx * d, y + ny * d), ground(x, y))


# ------------------------------------------------------------------ the inner wall and its towers
IN_N = vertex_normals(INNER)
for k in range(len(INNER)):
    a, b = INNER[k], INNER[(k + 1) % len(INNER)]
    if a in NARB and b in NARB:
        continue
    chateau = a in CH_W and b in CH_W
    curtain(a, b, LICES - 1.5, TOWN + (12.0 if chateau else rng.uniform(6.8, 8.2)), 3.0)
for (x, y), (ox, oy) in zip(INNER, IN_N):
    if (x, y) in NARB:
        continue
    if (x, y) in CH_W:
        r = 6.0 if y else 5.0
        tower(x + ox * 1.5, y + oy * 1.5, r, LICES - 1.5, TOWN + 19.0 + (1.5 if y else 0.0), 'slate', ox, oy, hoard=y > 0)
        continue
    r = rng.uniform(4.3, 6.4)
    u = rng.random()
    roof = 'slate' if u < 0.66 else 'tile' if u < 0.8 else 'flat'
    tower(x + ox * r * 0.45, y + oy * r * 0.45, r, LICES - 1.5, TOWN + rng.uniform(10.5, 15.5), roof, ox, oy, hoard=roof == 'slate' and x < -40 and rng.random() < 0.5)

# ------------------------------------------------------------------ the outer wall, rougher and lower, mostly open towers
OUT_N = vertex_normals(OUTER)
for k in range(len(OUTER)):
    (ax, ay), (bx, by) = OUTER[k], OUTER[(k + 1) % len(OUTER)]
    nx, ny = (by - ay), -(bx - ax)
    ln = math.hypot(nx, ny)
    z0 = min(low_ground(ax, ay, nx / ln, ny / ln), low_ground(bx, by, nx / ln, ny / ln), low_ground((ax + bx) / 2, (ay + by) / 2, nx / ln, ny / ln)) - 1.5
    curtain((ax, ay), (bx, by), z0, LICES + rng.uniform(3.8, 4.8), 2.4, role='old', patches=3)
for (x, y), (ox, oy) in zip(OUTER, OUT_N):
    r = rng.uniform(3.4, 4.8)
    u = rng.random()
    tx, ty = x + ox * r * 0.5, y + oy * r * 0.5
    tower(tx, ty, r, low_ground(tx, ty, ox, oy, r + 2.0) - 1.5, LICES + rng.uniform(6.0, 8.5), 'flat' if u < 0.55 else 'slate' if u < 0.9 else 'tile', ox, oy, role='old')

# ------------------------------------------------------------------ the Porte Narbonnaise: two great towers, the gate between, its barbican on the road
NZ = TOWN + 21.0
for (x, y), side in zip(NARB, (-1, 1)):
    tower(x + 1.5, y, 8.5, LICES - 1.5, NZ, 'slate', 1.0, 0.35 * side, cone_h=20.0)
    for z in (TOWN + 9.0, TOWN + 14.5):
        for a in (-0.5, 0.15 * side, 0.85 * side):
            K.window(x + 1.5 + 8.5 * math.cos(a), y + 8.5 * math.sin(a), z, 0.9, 1.5, math.cos(a), math.sin(a), frame='trim', glass='shade', sill=True, bars=False, depth=0.3)
K.box('stone', 86.0, 9.0, 101.0, 21.0, LICES - 1.5, TOWN + 16.0)
K.merlons([(100.6, 9.5), (100.6, 20.5)], TOWN + 16.0, closed=False, w=1.2, h=1.6, step=2.4, depth=0.7, role='stone')
K.portal(101.0, 15.0, LICES, 4.2, 7.6, 1.0, 0.0, orders=2, shape='pointed', frame='trim', inner='stone', door='shade')
K.opening('shade', 101.0, 15.0, TOWN + 4.6, 1.8, 3.2, 1.0, 0.0, 'pointed', 0.5)                       # the Virgin's niche
K.blob('trim', 101.2, 15.0, TOWN + 5.6, 0.55, 2.2)
K.box('stone', 101.0, 11.5, 103.0, 18.5, TOWN + 10.5, TOWN + 14.0)                                      # the machicolation over the gate
for k in range(5):
    K.box('trim', 101.0, 12.2 + k * 1.4, 102.8, 12.7 + k * 1.4, TOWN + 9.6, TOWN + 10.6)
K.merlons([(102.6, 11.8), (102.6, 18.2)], TOWN + 14.0, closed=False, w=1.0, h=1.3, step=1.6, depth=0.6, role='stone')
K.prism_x('slate', 85.5, 99.0, [(8.6, TOWN + 15.6), (21.4, TOWN + 15.6), (15.0, TOWN + 21.5)])
for k in range(13):                                                                                       # the barbican's crescent
    a0, a1 = -math.pi / 2 + math.pi * k / 13, -math.pi / 2 + math.pi * (k + 1) / 13
    if k == 6:
        continue
    pts = [(BBX + BBR * math.cos(a), BBY + BBR * math.sin(a)) for a in (a0, a1)] + [(BBX + (BBR - 2.0) * math.cos(a), BBY + (BBR - 2.0) * math.sin(a)) for a in (a1, a0)]
    mx, my = BBX + BBR * math.cos((a0 + a1) / 2), BBY + BBR * math.sin((a0 + a1) / 2)
    K.solid('old', pts, ground(mx + 2.0 * math.cos((a0 + a1) / 2), my + 2.0 * math.sin((a0 + a1) / 2)) - 1.5, LICES + 5.0)
    K.merlons([(BBX + (BBR - 0.4) * math.cos(a), BBY + (BBR - 0.4) * math.sin(a)) for a in (a0, a1)], LICES + 5.0, closed=False, w=1.2, h=1.6, step=2.6, depth=0.7, role='old')
GZ = ground(BBX + BBR + 1.5, BBY)
K.box('old', BBX + BBR - 2.2, BBY - 3.4, BBX + BBR + 0.4, BBY + 3.4, GZ - 1.5, LICES + 7.0)                  # its gatehouse
K.merlons([(BBX + BBR, BBY - 3.0), (BBX + BBR, BBY + 3.0)], LICES + 7.0, closed=False, w=1.2, h=1.5, step=2.2, depth=0.7, role='old')
K.portal(BBX + BBR + 0.4, BBY, GZ, 3.4, 5.2, 1.0, 0.0, orders=2, shape='pointed', frame='trim', inner='old', door='shade')

# ------------------------------------------------------------------ the Château Comtal: curtain, towers, hoardings, the Tour Pinte, its halls, moat, bridge and barbican
CZ = ground(-75.0, 0.0)
MZ = TOWN - 5.0
for x0, y0, x1, y1, merl in ((CX1 - 2.6, CY0, CX1, CY1, False), (CX0, CY1 - 2.6, CX1, CY1, True), (CX0, CY0, CX1, CY0 + 2.6, True)):
    K.box('stone', x0, y0, x1, y1, MZ - 0.5, CZ + 12.0)
    if merl:
        yo = y1 - 0.4 if y1 > 0 else y0 + 0.4
        K.merlons([(x0, yo), (x1, yo)], CZ + 12.0, closed=False, w=1.3, h=1.7, step=2.8, depth=0.8, role='stone')
for ya, yb in ((-34.0, -8.0), (8.0, 34.0)):                                                              # hoardings along the east front, under their roofs
    K.box('wood', CX1 - 0.6, ya, CX1 + 1.2, yb, CZ + 11.6, CZ + 14.2)
    for k in range(int((yb - ya) / 2.2)):
        K.opening('shade', CX1 + 1.2, ya + 1.1 + k * 2.2, CZ + 12.4, 0.7, 0.9, 1.0, 0.0, 'rect', 0.25)
    K.prism_y('slate', ya, yb, [(CX1 - 3.2, CZ + 14.0), (CX1 + 1.8, CZ + 14.0), (CX1 + 1.8, CZ + 14.2), (CX1 - 1.2, CZ + 16.4)])
for x, y, r, roof, hoard in ((CX1, CY0, 6.0, 'slate', True), (CX1, CY1, 6.0, 'slate', True), (CX1, -8.0, 5.0, 'slate', False), (CX1, 8.0, 5.0, 'slate', False),
                             (-75.0, CY0, 4.6, 'slate', True), (-75.0, CY1, 4.6, 'flat', False)):
    ox, oy = (1.0, 0.0) if x == CX1 and abs(y) < 20 else (0.0, -1.0 if y < 0 else 1.0)
    tower(x, y, r, MZ - 0.5, CZ + 18.5 + (1.0 if abs(y) > 20 else 0.0), roof, ox, oy, hoard=hoard)
K.portal(CX1, 0.0, CZ, 3.4, 5.6, 1.0, 0.0, orders=2, shape='pointed', frame='trim', inner='stone', door='door')
K.box('stone', -91.0, 16.5, -84.0, 23.5, CZ - 0.5, CZ + 31.0)                                          # the Tour Pinte
K.box('trim', -91.4, 16.1, -83.6, 23.9, CZ + 29.0, CZ + 29.6)
K.merlons([(-91.2, 16.3), (-83.8, 16.3), (-83.8, 23.7), (-91.2, 23.7)], CZ + 31.0, closed=True, w=1.1, h=1.5, step=2.0, depth=0.6, role='stone')
for z in (CZ + 16.0, CZ + 21.0, CZ + 26.0):
    K.opening('slit', -84.0, 20.0, z, 0.5, 2.2, 1.0, 0.0, 'rect', 0.3)
    K.opening('slit', -87.5, 16.5, z + 1.5, 0.5, 2.2, 0.0, -1.0, 'rect', 0.3)
K.box('stone', -93.0, -32.0, -81.0, 32.0, CZ - 0.5, CZ + 13.0)                                         # the halls round the courtyard
K.prism_y('hr1', -32.5, 32.5, [(-93.6, CZ + 12.8), (-80.4, CZ + 12.8), (-87.0, CZ + 16.6)])
K.box('stone', -81.0, -32.0, -59.0, -23.0, CZ - 0.5, CZ + 11.0)
K.prism_x('hr0', -81.0, -58.4, [(-32.5, CZ + 10.8), (-22.4, CZ + 10.8), (-27.5, CZ + 13.8)])
for y in range(-26, 27, 6):
    K.window(-81.0, y, CZ + 3.0, 1.1, 1.8, 1.0, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
    K.window(-81.0, y, CZ + 7.5, 1.1, 1.8, 1.0, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
for x in range(-77, -60, 5):
    K.window(x, -23.0, CZ + 3.0, 1.1, 1.8, 0.0, 1.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
    K.window(x, -23.0, CZ + 7.0, 1.1, 1.8, 0.0, 1.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
for x0, y0, x1, y1 in ((CX1 + 9.0, -CY1 - 9.0, CX1 + 10.2, CY1 + 9.0), (CX0, CY1 + 9.0, CX1 + 10.2, CY1 + 10.2), (CX0, -CY1 - 10.2, CX1 + 10.2, -CY1 - 9.0)):
    K.box('stone', x0, y0, x1, y1, MZ - 0.5, TOWN + 0.9)                                                 # the counterscarp
K.box('stone', CX1, -2.4, CX1 + 11.0, 2.4, MZ - 0.5, CZ)                                                # the bridge over the moat
for s_ in (-1, 1):
    K.box('stone', CX1, s_ * 2.0, CX1 + 11.0, s_ * 2.4, CZ - 0.1, CZ + 1.0)
    K.opening('shade', CX1 + 5.5, s_ * 2.4, MZ - 0.5, 4.0, 3.6, 0.0, s_, 'round', 0.3)
CB = (-36.0, 0.0, 9.0)                                                                                   # the château's round barbican on the square
for k in range(20):
    a0, a1 = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20
    if k in (4, 5, 9, 10):
        continue
    pts = [(CB[0] + CB[2] * math.cos(a), CB[1] + CB[2] * math.sin(a)) for a in (a0, a1)] + [(CB[0] + (CB[2] - 1.8) * math.cos(a), CB[1] + (CB[2] - 1.8) * math.sin(a)) for a in (a1, a0)]
    K.solid('stone', pts, TOWN - 0.5, TOWN + 6.0)
    K.merlons([(CB[0] + (CB[2] - 0.4) * math.cos(a), CB[1] + (CB[2] - 0.4) * math.sin(a)) for a in (a0, a1)], TOWN + 6.0, closed=False, w=1.1, h=1.5, step=2.4, depth=0.6, role='stone')

# ------------------------------------------------------------------ the Basilica of Saint-Nazaire
BZ = ground(-5.0, -103.0)
K.box('stone', -36.0, -109.0, 0.5, -97.0, BZ - 0.5, BZ + 15.0)                                          # the nave
K.prism_x('slate', -36.0, 0.5, [(-109.6, BZ + 14.8), (-96.4, BZ + 14.8), (-103.0, BZ + 19.5)])
for y0, y1, ya in ((-114.0, -109.0, -114.0), (-97.0, -92.0, -92.0)):                                 # the aisles and their lean-to roofs
    K.box('stone', -36.0, y0, 0.0, y1, BZ - 0.5, BZ + 8.0)
    K.prism_x('slate', -36.0, 0.0, [(ya - 0.5 * (1 if ya < -103 else -1), BZ + 7.8), (y1 if ya < -103 else y0, BZ + 11.5), (y1 if ya < -103 else y0, BZ + 7.8)])
    for x in range(-32, -2, 5):
        K.opening('glass', x, ya, BZ + 3.0, 1.0, 2.6, 0.0, -1.0 if ya < -103 else 1.0, 'round', 0.3)
        K.buttress(x + 2.5, ya, 0.0, -1.0 if ya < -103 else 1.0, 1.0, 1.0, BZ + 7.0, steps=1, role='stone', z0=BZ - 0.5)
for x in range(-33, -2, 5):
    K.opening('glass', x, -109.0, BZ + 11.9, 0.9, 2.0, 0.0, -1.0, 'round', 0.3)
K.box('stone', -46.0, -113.0, -36.0, -93.0, BZ - 0.5, BZ + 20.0)                                       # the fortified west front
K.merlons([(-45.6, -112.6), (-36.4, -112.6), (-36.4, -93.4), (-45.6, -93.4)], BZ + 20.0, closed=True, w=1.2, h=1.6, step=2.4, depth=0.7, role='stone')
K.portal(-41.0, -113.0, BZ, 2.6, 4.2, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='stone', door='door')
TZ = BZ + 20.0
for x0, y0, x1, y1, ridge_y in ((0.0, -123.0, 13.0, -83.0, True), (13.0, -111.0, 27.0, -95.0, False)):    # the Gothic transept and choir
    K.box('trim', x0, y0, x1, y1, BZ - 0.5, TZ)
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], TZ - 0.8, TZ, 0.35)
    if ridge_y:
        K.prism_y('slate', y0 + 0.4, y1 - 0.4, [(x0 - 0.6, TZ - 0.2), (x1 + 0.6, TZ - 0.2), ((x0 + x1) / 2, TZ + 6.5)])
    else:
        K.prism_x('slate', x0, x1 - 0.4, [(y0 - 0.6, TZ - 0.2), (y1 + 0.6, TZ - 0.2), ((y0 + y1) / 2, TZ + 6.5)])
for y, ny in ((-123.0, -1.0), (-83.0, 1.0)):                                                              # the transept's ends: the gables, the roses
    K.prism_y('trim', y - 0.05 if ny < 0 else y - 0.6, y + 0.6 if ny < 0 else y + 0.05, [(-0.3, TZ - 0.2), (13.3, TZ - 0.2), (6.5, TZ + 6.6)])
    K.rose(6.5, y, BZ + 12.5, 3.6, 0.0, ny, MATS_K['trim'], MATS_K['glass'], spokes=12, name=f'rose{int(-y)}')
    K.gothic_window(6.5, y, BZ + 1.5, 2.4, 4.8, 0.0, ny, lights=2, frame='trim', glass='glass')
    for x in (0.0, 13.0):
        K.buttress(x, y, 0.0, ny, 1.4, 1.6, TZ - 1.0, steps=2, role='trim', z0=BZ - 0.5)
        K.pinnacle(x, y + ny * 0.8, TZ - 1.0, 5.0, 1.1, shaft='trim', top='trim')
for y in (-117.0, -89.0):
    K.gothic_window(13.0, y, BZ + 6.0, 1.9, 8.5, 1.0, 0.0, lights=2, frame='trim', glass='glass')
for y, ny in ((-111.0, -1.0), (-95.0, 1.0)):
    for x in (16.5, 23.5):
        K.gothic_window(x, y, BZ + 4.0, 2.6, 11.0, 0.0, ny, lights=2, frame='trim', glass='glass')
    for x in (20.0, 26.4):
        K.buttress(x, y, 0.0, ny, 1.2, 1.8, TZ - 1.0, steps=2, role='trim', z0=BZ - 0.5)
        K.pinnacle(x, y + ny * 0.9, TZ - 1.0, 4.5, 1.0, shaft='trim', top='trim')
K.gothic_window(27.0, -103.0, BZ + 4.0, 4.2, 12.5, 1.0, 0.0, lights=3, frame='trim', glass='glass')
K.prism_x('trim', 26.95, 27.5, [(-111.0, TZ - 0.2), (-95.0, TZ - 0.2), (-103.0, TZ + 6.0)])
for y in (-111.0, -95.0):
    K.buttress(27.0, y, 1.0, 0.0, 1.4, 1.8, TZ - 1.0, steps=2, role='trim', z0=BZ - 0.5)
    K.pinnacle(27.9, y, TZ - 1.0, 5.0, 1.1, shaft='trim', top='trim')

# ------------------------------------------------------------------ the town: lanes winding between the gates and squares, houses packed along them
STREETS = [([(90.0, 13.1), (70.0, 14.8), (48.0, 12.2), (28.0, 7.8), (8.0, 3.5), (-14.0, 0.0)], 3.2),
           ([(8.0, 3.5), (18.0, -10.4), (22.0, -31.3), (12.0, -53.9), (0.0, -76.6)], 2.8),
           ([(28.0, 7.8), (32.0, 34.8), (22.0, 65.2), (12.0, 95.7), (2.0, 130.5)], 2.8),
           ([(48.0, 12.2), (58.0, -17.4), (52.0, -52.2), (40.0, -82.7)], 2.4),
           ([(-14.0, 0.0), (-20.0, 34.8), (-30.0, 60.9), (-22.0, 95.7), (-10.0, 121.8)], 2.4),
           ([(-14.0, 0.0), (-22.0, -34.8), (-30.0, -60.9), (-32.0, -78.3)], 2.4),
           ([(32.0, 34.8), (5.0, 39.1), (-20.0, 34.8)], 2.2), ([(22.0, 65.2), (55.0, 69.6), (75.0, 60.9)], 2.2),
           ([(12.0, -53.9), (-30.0, -60.9)], 2.2), ([(58.0, -17.4), (80.0, -30.4)], 2.0),
           ([(12.0, 95.7), (45.0, 102.7), (60.0, 91.3)], 2.0), ([(-22.0, 95.7), (12.0, 95.7)], 2.0),
           ([(-30.0, 60.9), (-60.0, 69.6)], 2.0), ([(52.0, -52.2), (75.0, -65.2)], 2.0), ([(-20.0, 34.8), (-55.0, 52.2)], 2.0)]
SQUARES = [(30.0, -24.0, 13.0), (-2.0, -74.0, 9.0)]          # Place Marcou; the square before the basilica
OX0, OY0 = -100.0, -172.0
OCC_W, OCC_H = 201, 345
oy_, ox_ = np.mgrid[0:OCC_H, 0:OCC_W]
PX, PY = ox_ + OX0 + 0.5, oy_ + OY0 + 0.5
OCC = poly_sd(PX, PY, INNER) > -4.0
OCC |= (PX < CX1 + 11.0) & (np.abs(PY) < CY1 + 11.0)
OCC |= (PX < -22.0) & (PX > CX1) & (np.abs(PY) < 17.0)                                                   # the Place du Château
OCC |= (PX > -50.0) & (PX < 32.0) & (PY > -127.0) & (PY < -87.0)                                       # the basilica
OCC |= (PX > 80.0) & (np.abs(PY - 15.0) < 13.0)
for sx, sy, sr in SQUARES:
    OCC |= np.hypot(PX - sx, PY - sy) < sr
STREET_D = [(densify(pts, 1.0), hw) for pts, hw in STREETS]
for pts, hw in STREET_D:
    OCC |= line_dist(PX, PY, pts) < hw + 0.3


def cells_free(cx, cy, ang, w, d, mark=False):
    c, s_ = math.cos(ang), math.sin(ang)
    nu, nv = max(2, int(w / 0.6) + 1), max(2, int(d / 0.6) + 1)
    pts = []
    for iu in range(nu):
        for iv in range(nv):
            u, v = -w / 2 + w * iu / (nu - 1), -d / 2 + d * iv / (nv - 1)
            i, j = int(cx + c * u - s_ * v - OX0), int(cy + s_ * u + c * v - OY0)
            if not (0 <= i < OCC_W and 0 <= j < OCC_H) or (OCC[j, i] and not mark):
                return False
            pts.append((j, i))
    if mark:
        for j, i in pts:
            OCC[j, i] = True
    return True


HOUSES = []                                                    # (cx, cy, angle, frontage, depth, which side faces the lane)
for pts, hw in STREET_D:
    n = len(pts)
    for side in (-1, 1):
        s = rng.uniform(0.0, 3.0)
        while s < n - 4:
            w, d = rng.uniform(5.5, 9.5), rng.uniform(8.0, 13.0)
            i0 = min(n - 2, int(s + w / 2))
            (ax, ay), (bx, by) = pts[i0], pts[i0 + 1]
            tl = math.hypot(bx - ax, by - ay) or 1.0
            tx, ty = (bx - ax) / tl, (by - ay) / tl
            vx, vy = -ty * side, tx * side
            cx, cy = ax + vx * (hw + 0.45 + d / 2), ay + vy * (hw + 0.45 + d / 2)
            ang = math.atan2(ty, tx)
            if cells_free(cx, cy, ang, w, d):
                cells_free(cx, cy, ang, w + 0.2, d + 0.2, mark=True)
                HOUSES.append((cx, cy, ang, w, d, -side))
                s += w + rng.choice((0.0, 0.0, 0.0, 0.0, 1.6, 2.6))
            else:
                s += 1.5
for _ in range(6000):
    cx, cy = rng.uniform(-95.0, 95.0), rng.uniform(-146.0, 146.0)
    i, j = int(cx - OX0), int(cy - OY0)
    if not (0 <= i < OCC_W and 0 <= j < OCC_H) or OCC[j, i]:
        continue
    best_d, best_a = 1e9, 0.0
    for pts, hw in STREET_D:
        for (ax, ay), (bx, by) in zip(pts[::4], pts[4::4]):
            dd = math.hypot(cx - ax, cy - ay)
            if dd < best_d:
                best_d, best_a = dd, math.atan2(by - ay, bx - ax)
    ang = best_a + (math.pi / 2 if rng.random() < 0.3 else 0.0)
    w, d = rng.uniform(5.0, 9.0), rng.uniform(7.0, 12.0)
    if cells_free(cx, cy, ang, w, d):
        cells_free(cx, cy, ang, w + 0.2, d + 0.2, mark=True)
        HOUSES.append((cx, cy, ang, w, d, rng.choice((-1, 1))))


def roof_gable(role, cx, cy, ang, w, d, z, rise, over=0.45):
    """A gable roof over a w x d house turned by ang, its ridge along w, its eaves and shell."""
    c, s_ = math.cos(ang), math.sin(ang)
    k = rise / (d / 2)
    hv, ze = d / 2 + over, z - over * k
    prof = [(-hv, ze), (0.0, z + rise), (hv, ze), (hv - 0.05, ze - 0.22), (0.0, z + rise - 0.3), (-hv + 0.05, ze - 0.22)]
    bm = K.bm(role)
    a = [bm.verts.new(PL.p(cx + c * (-w / 2 - over) - s_ * v, cy + s_ * (-w / 2 - over) + c * v, zz)) for v, zz in prof]
    b = [bm.verts.new(PL.p(cx + c * (w / 2 + over) - s_ * v, cy + s_ * (w / 2 + over) + c * v, zz)) for v, zz in prof]
    add_prism(bm, a, b)


def roof_hip(role, cx, cy, ang, w, d, z, rise, over=0.45):
    """A hipped roof, its ridge along the longer side."""
    if w < d:
        ang, w, d = ang + math.pi / 2, d, w
    c, s_ = math.cos(ang), math.sin(ang)
    k = rise / (d / 2)
    hw_, hd, ze = w / 2 + over, d / 2 + over, z - over * k
    rl = max(0.3, hw_ - hd)
    bm = K.bm(role)

    def v_(u, v, zz):
        return bm.verts.new(PL.p(cx + c * u - s_ * v, cy + s_ * u + c * v, zz))
    b0, b1, b2, b3 = v_(-hw_, -hd, ze), v_(hw_, -hd, ze), v_(hw_, hd, ze), v_(-hw_, hd, ze)
    r0, r1 = v_(-rl, 0.0, z + rise), v_(rl, 0.0, z + rise)
    for f in ((b0, b1, r1, r0), (b1, b2, r1), (b2, b3, r0, r1), (b3, b0, r0), (b3, b2, b1, b0)):
        bm.faces.new(f)


for cx, cy, ang, w, d, front in HOUSES:
    zg = ground(cx, cy)
    storeys = rng.choice((2, 3, 3, 3, 4))
    h = 0.7 + 3.0 * storeys + rng.uniform(-0.3, 0.3)
    wall, roof = rng.choice(HOUSE_WALLS + ['stone']), rng.choice(HOUSE_ROOFS)
    K.turned_box(wall, cx, cy, w, d, zg - 1.0, zg + h, ang)
    hip = rng.random() < 0.2
    rise = rng.uniform(0.26, 0.34) * (min(w, d) if hip else d) / 2
    if hip:
        roof_hip(roof, cx, cy, ang, w, d, zg + h, rise)
    else:
        roof_gable(roof, cx, cy, ang, w, d, zg + h, rise)
        K.turned_box('ridge', cx, cy, w + 0.9, 0.4, zg + h + rise - 0.12, zg + h + rise + 0.12, ang)
    c, s_ = math.cos(ang), math.sin(ang)
    shut = rng.choice((None, None, 'shutA', 'shutB'))
    for face in (front, -front):
        nx, ny = -s_ * face, c * face
        fx, fy = cx + nx * d / 2, cy + ny * d / 2
        nw = max(1, int(w / 2.7))
        door_k = rng.randrange(nw)
        for f in range(storeys):
            for k in range(nw):
                u = -w / 2 + w * (k + 0.5) / nw + rng.uniform(-0.25, 0.25)
                px, py = fx + c * u, fy + s_ * u
                if f == 0 and k == door_k and face == front:
                    K.opening('door', px, py, zg, 1.1, 2.3, nx, ny, 'round' if rng.random() < 0.3 else 'rect', 0.25)
                    continue
                if rng.random() < 0.12:
                    continue
                K.opening('glass', px, py, zg + 1.0 + 3.0 * f, 0.9, 1.4, nx, ny, 'rect', 0.25)
                if shut and f > 0:
                    for sd in (-1, 1):
                        K.opening(shut, px + c * sd * 0.72, py + s_ * sd * 0.72, zg + 0.95 + 3.0 * f, 0.45, 1.5, nx, ny, 'rect', 0.22)
    if rng.random() < 0.35:
        u, v = rng.uniform(-w / 3, w / 3), rng.uniform(-d / 5, d / 5)
        K.chimney(cx + c * u - s_ * v, cy + s_ * u + c * v, zg + h, rise + 0.9, w=0.8, role='chimney', cap='chimney')

# ------------------------------------------------------------------ the vineyards: rows along the contours, parcel by parcel
ROWS = {r: bmesh.new() for r in VINE_ROLES}


def hedge(bm, pts):
    """A row of vines: a lumpy hedge along points (x, y, z, height)."""
    rings = []
    for i, (x, y, z, h) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)][:2], pts[min(i + 1, len(pts) - 1)][:2]
        L = math.hypot(bx - ax, by - ay) or 1.0
        nx, ny = -(by - ay) / L, (bx - ax) / L
        hw = 0.55 + 0.15 * (h - 1.1)
        rings.append([bm.verts.new(PL.p(x + nx * u, y + ny * u, z + v)) for u, v in ((-hw, -0.2), (-hw * 0.8, h * 0.68), (0.0, h), (hw * 0.8, h * 0.68), (hw, -0.2))])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((r0[k], r1[k], r1[k + 1], r0[k + 1]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])


OAKS, CYPRESSES = [], []
for th0, th1, t0, t1, kind, shade, sp in PARCELS:
    thm = (th0 + th1) / 2
    L = metres_per_t(thm)
    if kind == 'grove':
        for _ in range(rng.randint(3, 6)):
            t, a = rng.uniform(t0 + 0.1, t1 - 0.1), rng.uniform(th0, th1)
            OAKS.append(oval_pt(a, t))
        continue
    if kind == 'fallow':
        if rng.random() < 0.4:
            OAKS.append(oval_pt(rng.uniform(th0, th1), rng.uniform(t0 + 0.1, t1 - 0.1)))
        continue
    if (t1 - t0) * L < 6.0:
        continue
    n_rows = int(((t1 - t0) * L - 2.4) / sp)
    for k in range(n_rows):
        t = t0 + (1.2 + (k + 0.5) * sp) / L
        mth = metres_per_th(thm, t)
        a, run = th0 + rng.uniform(1.8, 3.2) / mth, []
        end = th1 - rng.uniform(1.8, 3.2) / mth
        while a < end:
            x, y = oval_pt(a, t)
            j, i = at(x, y)
            if math.hypot(x, y) < REACH - 2.3 and ROADD[j, i] > 6.5 and math.hypot(x - BBX, y - BBY) > BBR + 12.0 and rng.random() > 0.008:
                run.append((x, y, ground(x, y), rng.uniform(0.95, 1.4)))
            else:
                if len(run) > 1:
                    hedge(ROWS[VINE_ROLES[shade]], run)
                run = []
            a += 1.6 / mth
        if len(run) > 1:
            hedge(ROWS[VINE_ROLES[shade]], run)
for role, bm in ROWS.items():
    finish(f'cc{role}', bm, MATS_K[role], smooth_sides=False)

# ------------------------------------------------------------------ trees: oaks in groups, cypresses by the road and the barbican, planes in the squares
for x, y in ((150.0, 12.0), (152.0, 9.0), (154.5, 7.0), (168.0, 48.0), (169.5, 52.0), (171.0, 56.0), (156.0, 78.0), (155.0, 82.0),
             (170.0, 100.0), (171.0, 104.0), (150.0, 112.0), (164.0, 132.0), (165.0, 136.0), (138.0, -8.0), (141.0, -10.0), (136.0, -12.5)):
    CYPRESSES.append((x, y))
TREE_BLOBS = {'oak': [], 'cypress': [], 'plane': []}


def crown(kind, x, y, h, r, n, seed):
    z = ground(x, y)
    rr = random.Random(seed)
    K.box('trunk', x - 0.35, y - 0.35, x + 0.35, y + 0.35, z - 0.3, z + h * 0.55)
    for _ in range(n):
        a, e = rr.uniform(0, 2 * math.pi), rr.uniform(0.0, 0.8)
        TREE_BLOBS[kind].append((x + r * e * math.cos(a), y + r * e * math.sin(a), z + h * 0.66 + rr.uniform(-0.3, 0.3) * r, r * rr.uniform(0.42, 0.62), 0.78))


for k, (x, y) in enumerate(OAKS):
    if math.hypot(x, y) < REACH - 6.0 and ROADD[at(x, y)] > 6.0:
        crown('oak', x, y, rng.uniform(7.0, 10.0), rng.uniform(3.2, 4.6), rng.randint(9, 14), k)
for x, y in CYPRESSES:
    if math.hypot(x, y) < REACH - 3.0:
        z, h = ground(x, y), rng.uniform(10.0, 14.0)
        for f, rf in ((0.22, 0.95), (0.44, 0.85), (0.65, 0.66), (0.84, 0.42)):
            TREE_BLOBS['cypress'].append((x, y, z + h * f, 1.35 * rf, 2.2))
for k, (x, y) in enumerate(((24.0, -18.0), (36.0, -28.0), (27.0, -32.0), (-8.0, -73.0), (6.0, -76.0))):
    crown('plane', x, y, 9.0, 3.6, 12, 100 + k)
for kind, colour, vary in (('oak', '#4f6c2f', '#5d7c35'), ('cypress', '#2f4a2b', '#38552f'), ('plane', '#6a8c3c', '#7a9a45')):
    mb = bpy.data.metaballs.new(f'cc{kind}')
    mb.resolution = mb.render_resolution = 0.002
    for x, y, z, r, squat in TREE_BLOBS[kind]:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = PL.p(x, y, z)
        el.radius = 1.6 * r * S
        el.size_z = squat
    mb.materials.append(material(f'cc{kind}Leaf', colour, 0.85, vary=vary, vary_scale=300, bump=0.6, bump_scale=2000, emission=(colour, 0.15)))
    bpy.context.collection.objects.link(bpy.data.objects.new(f'cc{kind}', mb))

# ------------------------------------------------------------------ build, people
for role, bm in DRUMS.items():
    finish(f'ccDrum{role}', bm, MATS_K[role], smooth_sides=True)
for role, bm in CONES.items():
    finish(f'ccCone{role}', bm, MATS_K[role], smooth_sides=True)
K.build(MATS_K, 'cc')
spots = []
for _ in range(36):                                                                                      # visitors on the road
    s = rng.uniform(0.0, len(ROAD_D) - 2.0)
    (ax, ay), (bx, by) = ROAD_D[int(s)], ROAD_D[int(s) + 1]
    x, y = ax + (bx - ax) * (s % 1) + rng.uniform(-2.2, 2.2), ay + (by - ay) * (s % 1) + rng.uniform(-2.2, 2.2)
    spots.append((x, y, ground(x, y)))
PATH = np.argwhere((ZONE == 6) & (DOUT < 0.0))
for _ in range(16):                                                                                      # walking in the lices
    j, i = PATH[rng.randrange(len(PATH))]
    spots.append((AXIS[i], AXIS[j], H[j, i]))
for pts, hw in STREET_D[:6]:
    for _ in range(7):
        x, y = pts[rng.randrange(len(pts))]
        spots.append((x + rng.uniform(-hw * 0.6, hw * 0.6), y + rng.uniform(-hw * 0.6, hw * 0.6), ground(x, y)))
for cx, cy, n, sr in ((-30.0, 0.0, 14, 12.0), (30.0, -24.0, 9, 10.0), (-2.0, -74.0, 8, 7.0), (BBX + 2.0, BBY, 4, 7.0)):
    for _ in range(n):
        a, e = rng.uniform(0, 2 * math.pi), rng.uniform(0.3, 1.0)
        x, y = cx + sr * e * math.cos(a), cy + sr * e * math.sin(a)
        if math.hypot(x - CB[0], y - CB[1]) > CB[2] + 1.0:
            spots.append((x, y, ground(x, y)))
K.people(spots, PL.people_scale(1.5), seed=389)

R = Matrix.Rotation(math.radians(-75.0), 4, 'Z')    # north up the plan turned so the Porte Narbonnaise faces the viewer, and a little more
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('carcassonne')
