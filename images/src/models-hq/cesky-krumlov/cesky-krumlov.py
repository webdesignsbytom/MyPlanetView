# Český Krumlov in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and drawn big, seen from the
# south-west over the Vltava's loop: the old town in the meander in front, the castle on its rock behind. The castle
# tower at the rock's east end: its stone foot, the painted shaft with its pilasters, bands and windows cut into it, the
# bell storey's round-headed openings, the arcaded gallery of nineteen Tuscan columns under its sloping copper roof,
# the drum with its clocks and painted planets and the belt of faces, the helmet cupola, lantern and cap in coursed
# copper with their seams, the lantern's open arches with the bells in them and the gilded banner on top. Round it
# Hrádek, the Lower Castle round the second court and the Upper Castle round the third and fourth: walls in painted
# sgraffito rustication, every window a real recess with its stone frame, sill and hood, string courses and cornices,
# quoins, hipped roofs in tile courses with dormers and chimneys; the bear moat with its arched bridge, statues and its
# bears; the Cloak Bridge over the gorge, its arches stacked in three tiers cut right through it, the covered corridor
# with its windows and the open top with its balustrades and saints; the castle rock in layered ledges down to the river,
# ending inside the rim. The old town: plastered houses in their pastel colours, every window and door cut into the
# wall with the glass or the leaf set back, frames, sills, hoods and shutters, string courses, eaves cornices and quoins;
# tiled roofs in courses with ridges, dormers and chimneys; Renaissance gables to the street; the town hall with its
# arcade and crested attic; the square with the Marian plague column and its saints; St Vitus on its terrace over the
# river: the nave and chancel with their traceried windows and stepped buttresses under the tall tiled roof, the west
# tower with its belfry, clock, the octagon with its gallery and pinnacles and the spire in slate courses. The Vltava
# round the town, level with the turf and matte at the rim: its weir with the canoe chute and the foam, canoes and a
# raft, the footbridge, the Barber's Bridge with St John of Nepomuk and the crucifix; grouped trees on the rock's
# slopes; people in the streets, on the square, the bridges, the castle and the river.
# The statues are the scanned St John of Nepomuk in _sources/nepomuk/ (CC0) and the scanned Madonnina in
# _sources/madonnina/ (UBICA.srl, CC BY 4.0), in stone. The ground is one piece with the base (scenery's Land).
# Run: blender -b --factory-startup -P cesky-krumlov.py -- cesky-krumlov-1024.png 1024 cesky-krumlov.blend [samples]
import bisect, itertools, json, math, os, random, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from hq import *
from hq import window_outline, ARGV
from parts import *
from scenery import *
import scenery
from mathutils import noise as mnoise
from mathutils.kdtree import KDTree
from mathutils.geometry import tessellate_polygon

setup(base=False)
BEFORE = set(bpy.data.objects)
S = 0.0145                                        # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
REACH = PL.reach                                  # the base's radius in metres
UID = itertools.count()
TURN = math.radians(-7.0)                         # the whole plan is turned this much at the end
CAMB = math.atan2(-math.cos(math.radians(32.0)), -math.sin(math.radians(32.0))) - TURN
CAMV = (math.cos(CAMB), math.sin(CAMB))           # towards the camera, in the plan
rng = random.Random(1253)


def nm(prefix):
    return f'{prefix}{next(UID)}'


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def nz(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


# ------------------------------------------------------------------ materials
def shade(c, f):
    return scenery._shade(c, f)


def plaster(name, colour):
    return cavity(material(name, colour, 0.86, vary=shade(colour, 0.95), vary_scale=1.0 / (2.5 * S), bump=0.05, bump_scale=1.0 / (0.12 * S)), 0.012, 0.55)


def stone_mat(name, base, vary, rough=0.84, bump=0.15):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (1.5 * S), bump=bump, bump_scale=1.0 / (0.1 * S)), 0.012, 0.55)


def tiles(name, colour, axis):
    return cavity(banded(material(name, colour, 0.74, vary=shade(colour, 0.88), vary_scale=1.0 / (4.0 * S), bump=0.1, bump_scale=1.0 / (0.2 * S)),
                         axis, 0.314 / (0.34 * S), strength=0.3), 0.012, 0.6)


PLASTERS = ['#efe2c2', '#e9c98c', '#eab79f', '#f3efe6', '#cfdcb7', '#c3d5df', '#e6cfa6', '#deb0a0', '#f1dc9c', '#d9c8dc']
TILE_TONES = ['#b9583a', '#a84d34', '#c2663f', '#9e4a35']
TX = [tiles(f'ckTileX{k}', c, 'X') for k, c in enumerate(TILE_TONES)]
TY = [tiles(f'ckTileY{k}', c, 'Y') for k, c in enumerate(TILE_TONES)]
SG = cavity(ashlar('ckSgraffito', '#efe8d9', '#a49d8e', '#e8e0cf', 1.5, 0.75, S, rough=0.8), 0.012, 0.55)
SGW = cavity(ashlar('ckSgraffitoWarm', '#f0e2c6', '#ab9a7c', '#e9d9ba', 1.5, 0.75, S, rough=0.8), 0.012, 0.55)
SGP = cavity(ashlar('ckSgraffitoPink', '#efd3c6', '#ae978b', '#e7c8b9', 1.5, 0.75, S, rough=0.8), 0.012, 0.55)
ROLES = {
    'sg': SG, 'sgw': SGW, 'sgp': SGP,
    'ctrim': stone_mat('ckCastleTrim', '#cbc1ab', '#bfb49c'),
    'trim': cavity(material('ckTrim', '#f4efe4', 0.62, vary='#ebe5d7', vary_scale=1.0 / (2.0 * S)), 0.012, 0.6),
    'sockel': stone_mat('ckSockel', '#a49c8d', '#958d7e'),
    'stone': cavity(ashlar('ckStone', '#b6ab95', '#857b69', '#a89d86', 1.0, 0.5, S, rough=0.88), 0.012, 0.5),
    'glass': material('ckGlass', '#3c4a56', 0.35, vary='#4a5966', vary_scale=1.0 / (1.5 * S)),
    'sash': cavity(material('ckSash', '#f1ece2', 0.6), 0.01, 0.6),
    'door': material('ckDoor', '#5f3e26', 0.7, vary='#4e321e', vary_scale=1.0 / (0.4 * S)),
    'shutG': cavity(material('ckShutterG', '#4f6e52', 0.66, vary='#46634a', vary_scale=1.0 / (2.0 * S)), 0.006, 0.6),
    'shutB': cavity(material('ckShutterB', '#6b4a30', 0.66, vary='#5c3f29', vary_scale=1.0 / (2.0 * S)), 0.006, 0.6),
    'iron': material('ckIron', '#35302c', 0.45, metallic=0.5),
    'shade': material('ckShade', '#2b2622', 0.95),
    'bronze': material('ckBronze', '#8a6a3a', 0.4, metallic=0.75),
    'gold': material('ckGold', '#e2ae45', 0.28, vary='#d39d38', vary_scale=1.0 / S, metallic=0.9),
    'pink': plaster('ckTowerPink', '#e2a593'),
    'ochre': stone_mat('ckTowerOchre', '#d9b36d', '#cfa862', rough=0.75, bump=0.08),
    'column': cavity(material('ckColumn', '#f2ece0', 0.6, vary='#e8e1d3', vary_scale=1.0 / (1.0 * S)), 0.01, 0.6),
    'copper': cavity(material('ckCopper', '#76a993', 0.5, vary='#68997f', vary_scale=1.0 / (2.0 * S), bump=0.05, bump_scale=1.0 / (0.2 * S),
                              metallic=0.25), 0.008, 0.65),
    'seam': material('ckCopperSeam', '#8dbba6', 0.45, metallic=0.3),
    'dial': material('ckDial', '#f4efe0', 0.5),
    'planet': material('ckPlanet', '#5c7fa6', 0.6),
    'church': plaster('ckVitusWall', '#ede7da'),
    'chtrim': stone_mat('ckVitusTrim', '#d1c6b0', '#c4b9a2'),
    'slate': cavity(material('ckSlate', '#55626a', 0.55, vary='#4b575f', vary_scale=1.0 / (2.0 * S), bump=0.12, bump_scale=1.0 / (0.2 * S)), 0.008, 0.65),
    'leadRoll': material('ckLeadRoll', '#8a959b', 0.45, metallic=0.35),
    'wood': material('ckWood', '#7a5a3d', 0.75, vary='#6b4e34', vary_scale=1.0 / (0.8 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)),
    'log': material('ckLog', '#8a6a48', 0.8, vary='#76593b', vary_scale=1.0 / (0.5 * S)),
    'statue': material('ckStatue', '#e3ddd0', 0.7, vary='#d5cfc1', vary_scale=1.0 / (0.5 * S), bump=0.1, bump_scale=1.0 / (0.05 * S)),
    'foam': material('ckFoam', '#eef3f2', 0.4, vary='#dde6e5', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.1 * S)),
    'bear': material('ckBear', '#5a4230', 0.85),
    'quay': cavity(ashlar('ckQuay', '#aca28e', '#7d7564', '#9f957f', 1.1, 0.55, S, rough=0.86), 0.012, 0.5),
    'ridge': cavity(material('ckRidge', '#94452f', 0.7, vary='#83402c', vary_scale=1.0 / S), 0.012, 0.6),
    'canoeR': material('ckCanoeRed', '#c8402f', 0.4), 'canoeY': material('ckCanoeYellow', '#e8b52f', 0.4),
    'canoeG': material('ckCanoeGreen', '#3f8f4a', 0.4), 'canoeB': material('ckCanoeBlue', '#3c6fae', 0.4),
}
for _k, _c in enumerate(PLASTERS):
    ROLES[f'p{_k}'] = plaster(f'ckPlaster{_k}', _c)
RIDGE = ROLES['ridge']
GM = [material('ckMeadow', '#79a24b', 0.9, vary='#6d9643', vary_scale=1.0 / (6.0 * S), bump=0.2, bump_scale=1.0 / (0.3 * S)),
      cavity(banded(material('ckRock', '#8e8678', 0.9, vary='#766e62', vary_scale=1.0 / (1.6 * S), bump=0.6, bump_scale=1.0 / (0.4 * S)),
                    'Z', 0.314 / (0.9 * S), strength=0.35), 0.02, 0.55),
      cavity(ashlar('ckSetts', '#a8a090', '#6f685d', '#b6ad9c', 0.55, 0.4, S, rough=0.86), 0.01, 0.6),
      material('ckVltava', '#2a5a4b', 0.27, vary='#316552', vary_scale=1.0 / (6.0 * S), bump=0.03, bump_scale=1.0 / (1.5 * S)),
      material('ckBank', '#8f9a62', 0.92, vary='#7f8a56', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S)),
      cavity(ashlar('ckCourt', '#c3baa6', '#8d8676', '#b8ae99', 1.1, 0.8, S, rough=0.84), 0.01, 0.6),
      cavity(ashlar('ckQuayGround', '#aca28e', '#7d7564', '#9f957f', 1.1, 0.55, S, rough=0.86), 0.012, 0.5),
      material('ckPath', '#cdbf9e', 0.9, vary='#bfae8a', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.2 * S)),
      material('ckScrub', '#62893f', 0.92, vary='#577c37', vary_scale=1.0 / (3.0 * S), bump=0.35, bump_scale=1.0 / (0.3 * S))]
GRASS, ROCK, STREET, WATER, BANK, COURT, QUAY, PATH, SCRUB = range(9)


# ------------------------------------------------------------------ the Vltava and the lie of the land
def catmull(pts, per=12):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                     + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t * t * t) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def cumlen(pts):
    c = [0.0]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        c.append(c[-1] + math.hypot(bx - ax, by - ay))
    return c


def at_len(pts, cum, s):
    s = min(max(s, 0.0), cum[-1])
    i = min(max(bisect.bisect_right(cum, s) - 1, 0), len(pts) - 2)
    L = cum[i + 1] - cum[i]
    t = (s - cum[i]) / L if L > 1e-9 else 0.0
    (ax, ay), (bx, by) = pts[i], pts[i + 1]
    return ax + (bx - ax) * t, ay + (by - ay) * t


def resample(pts, ds):
    cum = cumlen(pts)
    n = max(1, int(cum[-1] / ds))
    return [at_len(pts, cum, cum[-1] * k / n) for k in range(n + 1)]


# the river comes in at the front on the right, runs round the town's front and its west side, turns under the castle
# rock and leaves at the back on the right
R_PTS = [(132.0, -58.0), (104.0, -71.0), (76.0, -84.0), (46.0, -92.0), (16.0, -93.0), (-14.0, -88.0), (-41.0, -80.0), (-62.0, -63.0),
         (-76.0, -41.0), (-81.0, -17.0), (-77.0, 5.0), (-66.0, 18.0), (-46.0, 24.0), (-18.0, 22.0), (12.0, 19.0), (40.0, 18.0),
         (66.0, 21.0), (90.0, 27.0), (132.0, 40.0)]
RIVER = resample(catmull(R_PTS, 12), 0.4)
RT = []
for _i in range(len(RIVER)):
    (_ax, _ay), (_bx, _by) = RIVER[max(0, _i - 1)], RIVER[min(len(RIVER) - 1, _i + 1)]
    _l = math.hypot(_bx - _ax, _by - _ay)
    RT.append(((_bx - _ax) / _l, (_by - _ay) / _l))
RKD = KDTree(len(RIVER))
for _i, (_x, _y) in enumerate(RIVER):
    RKD.insert((_x, _y, 0.0), _i)
RKD.balance()
HW = 8.5                                          # the river's half width


def river(x, y):
    """The distance to the river's middle, and whether (x, y) is on the town's side of it."""
    co, i, d = RKD.find((x, y, 0.0))
    tx, ty = RT[i]
    return d, tx * (y - co[1]) - ty * (x - co[0]) < 0.0


def bank_line(pred, off):
    """The river's town-side bank moved `off` metres in, where pred(x, y) holds of the river's middle."""
    out = []
    for (x, y), (tx, ty) in zip(RIVER, RT):
        if pred(x, y):
            out.append((x + ty * off, y - tx * off))
    return out


T0 = 29.0                                         # the castle's courts over the river
CW = 11.0                                         # the cliff's run from its foot to its top
LEDGE = 7.0                                       # the rock's layers: a steep riser, then a ledge
GX0, GY0 = -62.5, 47.0                            # the gorge under the Cloak Bridge
MX = -2.5                                         # the bear moat
VT = (10.0, 70.0, -90.0, -46.0)                   # St Vitus's terrace
VZ = 8.6


def gorge_c(y):
    """The gorge's middle: straight north of the bridge, opening south-west towards the river below it."""
    return GX0 - 0.46 * max(0.0, GY0 - y)


def gorge_floor(y):
    return 1.2 + 0.34 * max(0.0, y - 28.0)


def castle_top(x, y):
    """The rock's top before its river cliff: the plateau cut by the gorge and the bear moat, falling inside the tile's
    edge; and how much of it is a steep wall (for the ledges)."""
    r = math.hypot(x, y)
    top = T0
    g = 1.0 - sst(6.0, 9.5, abs(x - gorge_c(y)))
    if g > 0.0:
        top += (min(gorge_floor(y), T0) - top) * g
    m = (1.0 - sst(2.0, 5.0, abs(x - MX))) * sst(30.0, 34.0, y)
    if m > 0.0:
        top += (min(21.0, top) - top) * m
    fall = sst(94.0, 101.5, r)
    west = sst(-73.0, -99.0, x)                   # west of the gorge the hill slopes away to the left, wooded
    top *= (1.0 - 0.72 * west) * (1.0 - fall)
    return top, max(4.0 * g * (1.0 - g), 4.0 * m * (1.0 - m), 4.0 * fall * (1.0 - fall), 4.0 * west * (1.0 - west))


def latran(x):
    """Where the street runs along the river under the castle, to the Barber's Bridge."""
    return sst(4.0, 11.0, x) * sst(35.0, 28.0, x)


def castle_m(x, y, e):
    top, wall = castle_top(x, y)
    st = latran(x)
    e0 = 1.2 + 4.2 * st
    hs = 0.86 + 2.6 * st
    if e < e0:
        return 0.5 + 0.3 * min(e, 1.2) + 2.6 * st * sst(1.2, 2.3, e)
    t = min(1.0, (e - e0) / (CW - 4.2 * st))
    h = hs + (top - hs) * (0.6 * sst(0.0, 1.0, t) + 0.4 * t)
    w = min(1.0, max(sst(0.0, 0.1, t) * sst(1.0, 0.9, t), wall))
    if w > 0.01 and h > 1.2:                      # the rock in layers: ledges and steep risers, broken up
        q = h + 1.6 * nz(x, y, 0.07, 3.3)
        k = q / LEDGE
        f = math.floor(k)
        led = LEDGE * (f + sst(0.62, 1.0, k - f)) - (q - h)
        h += (led - h) * 0.92 * w + 0.35 * nz(x, y, 0.35, 5.1) * w
    return max(h, 0.4)


def meadow_m(x, y, e):
    r = math.hypot(x, y)
    h = 0.5 + 0.3 * min(e, 1.0) + 0.25 * sst(1.0, 6.0, e) + 0.12 * nz(x, y, 0.05, 2.2)
    return 0.05 + h * (1.0 - sst(97.0, 102.5, r))


def vitus_w(x, y):
    x0, x1, y0, y1 = VT
    return sst(x0 - 3.0, x0, x) * sst(x1 + 3.0, x1, x) * sst(y1 + 3.0, y1, y)


def town_m(x, y, e):
    r = math.hypot(x, y)
    base = 2.5 + 2.4 * sst(4.0, 48.0, e) + 0.25 * nz(x, y, 0.03, 7.7)
    base += (VZ - base) * vitus_w(x, y) * (1.0 - sst(89.0, 98.5, r))
    if e < 1.0:
        h = 0.5 + 0.3 * e
    elif e < 2.3:
        h = 0.8 + (base - 0.8) * sst(0.0, 1.0, (e - 1.0) / 1.3)
    else:
        h = base
    return 0.45 + (h - 0.45) * (1.0 - sst(95.0, 101.5, r))


def ground_m(x, y):
    """Metres over the river's surface (the turf's top)."""
    d, town = river(x, y)
    if d < HW:
        return 0.0
    e = d - HW
    if town:
        return town_m(x, y, e)
    cz = sst(-4.0, 10.0, y)
    if cz <= 0.0:
        return meadow_m(x, y, e)
    if cz >= 1.0:
        return castle_m(x, y, e)
    return meadow_m(x, y, e) * (1.0 - cz) + castle_m(x, y, e) * cz


def pick(z, nzl, x, y):
    X, Y = x / S, y / S
    d, town = river(X, Y)
    if d < HW + 0.15:
        return WATER
    e = d - HW
    if math.hypot(X, Y) > REACH - 2.5:
        return GRASS
    if town:
        if e < 1.0:
            return BANK
        if math.hypot(X, Y) > 92.5:
            return GRASS
        if nzl < 0.8:
            return QUAY
        return STREET
    if sst(-4.0, 10.0, Y) < 0.5:
        return PATH if 2.2 < e < 4.6 else GRASS
    if e < 1.2:
        return BANK
    if e < 1.2 + 4.2 * latran(X) and Y < 40.0:
        return QUAY if nzl < 0.8 else STREET
    if nzl < 0.72:
        return ROCK
    if z / S > T0 - 0.8:
        return COURT if (-58.0 < X < 84.0 and 33.0 < Y < 71.0) else GRASS
    return SCRUB


# ------------------------------------------------------------------ walls with real openings (a face's plate cut right through by its holes)
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def band(wo, ho, wi, hi, shape):
    return Kit.arch_band(wo, ho, wi, hi, shape)


def circ(u, z, r, n=24):
    return [(u + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def plate(bm, F, outer, holes, d0, d1):
    """A slab from depth d0 to d1 in the frame F(u, z, d): its outline cut right through by its holes."""
    loops = [outer] + list(holes)
    tris = tessellate_polygon([[Vector((u, z, 0.0)) for u, z in lp] for lp in loops])
    fv = [bm.verts.new(PL.p(*F(u, z, d1))) for lp in loops for u, z in lp]
    bv = [bm.verts.new(PL.p(*F(u, z, d0))) for lp in loops for u, z in lp]
    for a, b, c in tris:
        if len({a, b, c}) == 3:
            bm.faces.new((fv[a], fv[b], fv[c]))
            bm.faces.new((bv[c], bv[b], bv[a]))
    off = 0
    for lp in loops:
        n = len(lp)
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((fv[off + j], fv[off + k], bv[off + k], bv[off + j]))
        off += n


class Face:
    """A wall's face from (ax, ay) to (bx, by), its outward normal to the right: u metres along it, z up, d out."""

    def __init__(self, ax, ay, bx, by):
        self.ax, self.ay = ax, ay
        self.L = math.hypot(bx - ax, by - ay)
        self.ux, self.uy = (bx - ax) / self.L, (by - ay) / self.L
        self.nx, self.ny = self.uy, -self.ux
        self.holes = []

    def xy(self, u, d=0.0):
        return self.ax + self.ux * u + self.nx * d, self.ay + self.uy * u + self.ny * d

    def F(self, u, z, d):
        x, y = self.xy(u, d)
        return (x, y, z)

    def seen(self, m=0.1):
        return self.nx * CAMV[0] + self.ny * CAMV[1] > m

    def prism(self, role, pts, d0, d1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u, z, d1))) for u, z in pts], [bm.verts.new(PL.p(*self.F(u, z, d0))) for u, z in pts])

    def build(self, role, outline, t):
        plate(K.bm(role), self.F, outline, self.holes, -t, 0.0)
        self.holes = []


def strip(f, role, p, q, t, d0, d1):
    """A straight bar on a face from p to q ((u, z) points), t wide."""
    (u0, z0), (u1, z1) = p, q
    L = math.hypot(u1 - u0, z1 - z0)
    if L < 1e-6:
        return
    pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
    f.prism(role, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)], d0, d1)


def window(f, u, z, w, h, shape='rect', dep=0.28, bars=True, sill=True, fw=0.16, hood=None, frame='trim', shut=None):
    """A window cut into its wall: the glass set back `dep` with its sash bars, a frame standing proud round the hole, a
    sill, a cornice or pediment over it, open shutters beside it."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism('glass', put(offset_outline(out, 0.06), u, z), -dep - 0.08, -dep)
    if bars:
        spring = h - (w / 2 if shape == 'round' else 0.0)
        f.prism('sash', quad(u - 0.04, z, u + 0.04, z + h - 0.02), -dep - 0.02, -dep + 0.05)
        zb = z + spring * 0.6
        f.prism('sash', quad(u - w / 2, zb - 0.04, u + w / 2, zb + 0.04), -dep - 0.02, -dep + 0.05)
        f.prism('sash', put(band(w + 0.04, h + 0.02, w - 0.12, h - 0.06, shape), u, z), -dep - 0.02, -dep + 0.05)
    if fw:
        f.prism(frame, put(band(w + 2 * fw, h + fw, w + 0.02, h + 0.01, shape), u, z), -0.05, 0.1)
    if sill:
        f.prism(frame, quad(u - w / 2 - fw - 0.08, z - 0.16, u + w / 2 + fw + 0.08, z + 0.02), -0.03, 0.17)
    top = z + h + fw
    hw = w / 2 + fw + 0.18
    if hood == 'cornice':
        f.prism(frame, quad(u - hw, top + 0.04, u + hw, top + 0.26), -0.05, 0.24)
        f.prism(frame, quad(u - hw + 0.1, top - 0.02, u + hw - 0.1, top + 0.06), -0.05, 0.16)
    elif hood == 'pediment':
        f.prism(frame, [(u - hw, top + 0.04), (u + hw, top + 0.04), (u + hw, top + 0.2), (u, top + 0.2 + hw * 0.42), (u - hw, top + 0.2)], -0.05, 0.22)
    if shut:
        for s_ in (-1, 1):
            a, b = u + s_ * (w / 2 + fw + 0.02), u + s_ * (w / 2 + fw + 0.02 + w * 0.5)
            u0, u1 = min(a, b), max(a, b)
            f.prism(shut, quad(u0, z - 0.02, u1, z + h + 0.02), 0.0, 0.07)
            for k in range(1, 7):
                zz = z + h * k / 7
                f.prism(shut, quad(u0 + 0.05, zz - 0.025, u1 - 0.05, zz + 0.025), 0.06, 0.1)


def doorway(f, u, z, w, h, shape='round', dep=0.35, frame='trim', leaf='door'):
    """A doorway cut into its wall: the leaf set back with its panels, a surround standing proud, the step."""
    out = window_outline(w, h, shape)
    f.holes.append(put(window_outline(w, h + 0.3, shape), u, z - 0.3))
    f.prism(leaf, put(offset_outline(out, 0.06), u, z), -dep - 0.1, -dep)
    spring = h - (w / 2 if shape == 'round' else 0.0)
    for s_ in (-1, 1):
        a, b = u + s_ * 0.08, u + s_ * (w / 2 - 0.12)
        f.prism(leaf, quad(min(a, b), z + 0.25, max(a, b), z + spring * 0.45), -dep - 0.02, -dep + 0.05)
        f.prism(leaf, quad(min(a, b), z + spring * 0.55, max(a, b), z + spring - 0.15), -dep - 0.02, -dep + 0.05)
    f.prism(frame, put(band(w + 0.5, h + 0.25, w + 0.02, h + 0.01, shape), u, z), -0.05, 0.14)
    f.prism(frame, quad(u - w / 2 - 0.3, z - 0.3, u + w / 2 + 0.3, z + 0.02), -0.05, 0.35)


def tracery(f, u, z, w, h, dep, lights=2, role='chtrim'):
    """Mullions dividing a pointed window into lights under their own arches, a ring of tracery in its head."""
    d0, d1 = -dep - 0.03, -dep + 0.14
    wl = w / lights
    spring = h - 0.62 * w
    hs = spring + 0.62 * wl
    for k in range(1, lights):
        uu = u - w / 2 + wl * k
        f.prism(role, quad(uu - 0.09, z, uu + 0.09, z + hs - 0.05), d0, d1)
    for k in range(lights):
        uu = u - w / 2 + wl * (k + 0.5)
        f.prism(role, put(band(wl + 0.02, hs, wl - 0.26, hs - 0.13, 'pointed'), uu, z), d0, d1)
    rr = min(0.3 * w, (h - hs) * 0.42)
    if rr > 0.22:
        plate(K.bm(role), f.F, circ(u, z + hs + rr * 0.95, rr, 20), [circ(u, z + hs + rr * 0.95, rr - 0.14, 20)], d0, d1)


def gothic(f, u, z, w, h, lights=2, dep=0.5, frame='chtrim', sill=True, back='glass'):
    """A Gothic window cut into its wall: the glass set back, its tracery, a chamfered frame in two orders and a sill."""
    out = window_outline(w, h, 'pointed')
    f.holes.append(put(out, u, z))
    f.prism(back, put(offset_outline(out, 0.06), u, z), -dep - 0.1, -dep)
    f.prism(frame, put(band(w + 0.5, h + 0.3, w + 0.02, h + 0.01, 'pointed'), u, z), -0.06, 0.12)
    f.prism(frame, put(band(w + 0.95, h + 0.58, w + 0.48, h + 0.3, 'pointed'), u, z), -0.06, 0.06)
    if lights > 1:
        tracery(f, u, z, w, h, dep, lights, frame)
    if sill:
        f.prism(frame, quad(u - w / 2 - 0.45, z - 0.28, u + w / 2 + 0.45, z + 0.02), -0.05, 0.28)


def louvred(f, u, z, w, h, shape='pointed', dep=0.5, frame='chtrim'):
    """A belfry opening cut deep into its wall, louvre boards across it, dark behind."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism('shade', put(offset_outline(out, 0.06), u, z), -dep - 0.15, -dep - 0.05)
    spring = h - (0.62 * w if shape == 'pointed' else w / 2)
    n = max(3, int(spring / 0.42))
    for k in range(n):
        zz = z + 0.2 + (spring - 0.3) * k / n
        f.prism('wood', [(u - w / 2 - 0.03, zz), (u + w / 2 + 0.03, zz), (u + w / 2 + 0.03, zz + 0.1), (u - w / 2 - 0.03, zz + 0.1)], -dep + 0.05, -dep + 0.22)
    f.prism(frame, put(band(w + 0.5, h + 0.3, w + 0.02, h + 0.01, shape), u, z), -0.06, 0.12)
    f.prism(frame, quad(u - w / 2 - 0.35, z - 0.22, u + w / 2 + 0.35, z + 0.02), -0.05, 0.22)


# ------------------------------------------------------------------ roofs in tile courses, each its own object (its tiles run down its slopes)
class Local:
    """Geometry in a turned frame (u along the bearing th, v a quarter turn left of it, about (ox, oy) in metres), built as
    one object whose own axes are that frame, so its tiles' rows run down its slopes."""

    def __init__(self, ox, oy, th, mats):
        self.bm = bmesh.new()
        self.ox, self.oy, self.th, self.mats = ox, oy, th, mats

    def vt(self, u, v, z):
        return self.bm.verts.new((u * S, v * S, G + z * S))

    def prism(self, mi, front, back):
        bm = self.bm
        fs = [bm.faces.new(front), bm.faces.new(list(reversed(back)))]
        n = len(front)
        for k in range(n):
            j = (k + 1) % n
            fs.append(bm.faces.new((front[j], front[k], back[k], back[j])))
        for f in fs:
            f.material_index = mi

    def along_u(self, mi, prof, u0, u1):
        self.prism(mi, [self.vt(u0, v, z) for v, z in prof], [self.vt(u1, v, z) for v, z in prof])

    def along_v(self, mi, prof, v0, v1):
        self.prism(mi, [self.vt(u, v0, z) for u, z in prof], [self.vt(u, v1, z) for u, z in prof])

    def box(self, mi, u0, v0, u1, v1, z0, z1):
        self.along_u(mi, [(v0, z0), (v1, z0), (v1, z1), (v0, z1)], u0, u1)

    def build(self, name):
        ob = multi(name, self.bm, self.mats, smooth=False)
        ob.matrix_world = Matrix.Translation((self.ox * S, self.oy * S, 0.0)) @ Matrix.Rotation(self.th, 4, 'Z')
        return ob


def roof_prof(a0, a1, z0, ridge, z1, n, lip=0.09, th=0.22):
    """A gable roof's end as a slab: its top in courses of tiles, its underside th below."""
    return coursed_profile(a0, a1, z0, ridge, z1, n, lip) + [(a1, z0 - th), (ridge, z1 - th), (a0, z0 - th)]


def ridge_prof(c, z):
    return [(c - 0.22, z - 0.12), (c + 0.22, z - 0.12), (c + 0.14, z + 0.14), (c, z + 0.24), (c - 0.14, z + 0.14)]


def hip_courses(loc, mi, u0, v0, u1, v1, z, rise, courses, lip=0.09, ridge_mi=2):
    """A hipped roof in courses, each a frustum stepping in, its lower edge standing proud; its ridge on top."""
    cx, cy = (u0 + u1) / 2, (v0 + v1) / 2
    hx, hy = (u1 - u0) / 2, (v1 - v0) / 2
    m = min(hx, hy)
    for c in range(courses):
        t0, t1 = c / courses, (c + 1) / courses
        a0, a1 = m * t0, m * t1 - 0.002
        lo = [(cx - hx + a0, cy - hy + a0), (cx + hx - a0, cy - hy + a0), (cx + hx - a0, cy + hy - a0), (cx - hx + a0, cy + hy - a0)]
        hi = [(cx - hx + a1, cy - hy + a1), (cx + hx - a1, cy - hy + a1), (cx + hx - a1, cy + hy - a1), (cx - hx + a1, cy + hy - a1)]
        za, zb = z + rise * t0, z + rise * t1
        r_lo = [loc.vt(px, py, za - lip * 0.4) for px, py in lo]
        r_lip = [loc.vt(px, py, za + lip) for px, py in lo]
        r_hi = [loc.vt(px, py, zb) for px, py in hi]
        fs = []
        for k in range(4):
            j = (k + 1) % 4
            fs.append(loc.bm.faces.new((r_lo[k], r_lo[j], r_lip[j], r_lip[k])))
            fs.append(loc.bm.faces.new((r_lip[k], r_lip[j], r_hi[j], r_hi[k])))
        fs.append(loc.bm.faces.new(list(reversed(r_lo))))
        fs.append(loc.bm.faces.new(r_hi))
        for f in fs:
            f.material_index = mi
    zt = z + rise
    if hx > hy + 0.05:
        loc.along_u(ridge_mi, ridge_prof(cy, zt), cx - (hx - m) - 0.15, cx + (hx - m) + 0.15)
    elif hy > hx + 0.05:
        loc.along_v(ridge_mi, ridge_prof(cx, zt), cy - (hy - m) - 0.15, cy + (hy - m) + 0.15)


def dormer(loc, xy, uc, vf, z_roof, sl, wd=1.7, hd=1.9, wall='trim', wall_mi=3, tile_mi=1, ridge_mi=2, frame='trim'):
    """A dormer on a roof's front slope (the slope rising from v = 0 at z_roof(v)): its front a little wall with a window cut
    into it (in the plan, through xy(u, v)), its cheeks and box, its own gabled roof in courses running back into the slope."""
    zf0 = z_roof(vf) - 0.15
    zf1 = zf0 + hd
    pr = 0.95
    (ax, ay), (bx, by) = xy(uc - wd / 2, vf), xy(uc + wd / 2, vf)
    f = Face(ax, ay, bx, by)
    ww, wh = wd * 0.5, hd * 0.62
    window(f, wd / 2, zf0 + 0.42, ww, wh, 'round', dep=0.24, fw=0.1, sill=False, frame=frame)
    f.build(wall, [(0.0, zf0), (wd, zf0), (wd, zf1 - 0.05), (wd / 2, zf1 + wd / 2 * pr - 0.2), (0.0, zf1 - 0.05)], 0.15)
    vb = vf + (zf1 - zf0 + 0.15) / sl
    for s_ in (-1, 1):
        a = uc + s_ * (wd / 2 - 0.02)
        b = uc + s_ * (wd / 2 - 0.16)
        loc.box(wall_mi, min(a, b), vf + 0.05, max(a, b), vf + 0.5, zf0 - 0.4, zf1 - 0.02)
    loc.box(wall_mi, uc - wd / 2 + 0.05, vf + 0.45, uc + wd / 2 - 0.05, vb + 0.3, zf0 - 0.4, zf1 - 0.02)
    loc.along_v(tile_mi, roof_prof(uc - wd / 2 - 0.25, uc + wd / 2 + 0.25, zf1 - 0.25 * pr, uc, zf1 + wd / 2 * pr, 4, 0.06, 0.15), vf - 0.28, vb + 0.6)
    loc.along_v(ridge_mi, ridge_prof(uc, zf1 + wd / 2 * pr), vf - 0.3, vb + 0.5)


def chimney(loc, cu, cv, z0, z1, mi=3, cap_mi=4):
    loc.box(mi, cu - 0.4, cv - 0.4, cu + 0.4, cv + 0.4, z0, z1)
    loc.box(cap_mi, cu - 0.52, cv - 0.52, cu + 0.52, cv + 0.52, z1, z1 + 0.18)
    loc.box(cap_mi, cu - 0.18, cv - 0.18, cu + 0.18, cv + 0.18, z1 + 0.18, z1 + 0.5)


def rev(name, mat, prof, x, y, z, segs=48, smooth_=False, ring=False, rot=0.0):
    """A solid of revolution from (r, z) metres about (x, y, z); smooth_ a flag or one per band of the profile."""
    bm = bmesh.new()
    rows = [[bm.verts.new(PL.p(x + r * math.cos(rot + 2 * math.pi * k / segs), y + r * math.sin(rot + 2 * math.pi * k / segs), z + zz))
             for k in range(segs)] for r, zz in prof]
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if ring else [])
    flags = list(smooth_) if isinstance(smooth_, (list, tuple)) else [smooth_] * len(pairs)
    for (a, b), fl in zip(pairs, flags):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k])).smooth = bool(fl)
    if not ring:
        if prof[0][0] > 1e-4:
            bm.faces.new(list(reversed(rows[0])))
        if prof[-1][0] > 1e-4:
            bm.faces.new(rows[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def coursed_rev(name, mat, prof, x, y, z, courses, lip=0.1, segs=48, rot=0.0, ribs=0, rib_role='seam', smooth=True):
    """A roof of revolution (a cupola, a spire: `prof` its (r, z) curve from the eaves up) in courses, each course's foot
    standing proud of the one below; standing seams up it when `ribs`."""
    cum = cumlen(prof)
    pts = [at_len(prof, cum, cum[-1] * k / courses) for k in range(courses + 1)]
    out = []
    flags = []
    for k in range(courses):
        (r0, z0), (r1, z1) = pts[k], pts[k + 1]
        dr, dz = r1 - r0, z1 - z0
        L = math.hypot(dr, dz) or 1.0
        nr, nzz = dz / L, -dr / L                       # outward
        out += [(r0, z0 - 0.02), (r0 + nr * lip, z0 + nzz * lip)]
        flags += [False, smooth]
    out.append(pts[-1])
    rev(name, mat, out, x, y, z, segs=segs, smooth_=flags, rot=rot)
    for j in range(ribs):
        a = rot + 2 * math.pi * j / ribs
        c, s_ = math.cos(a), math.sin(a)
        seq = [(x + (r + lip * 0.6) * c, y + (r + lip * 0.6) * s_, z + zz) for r, zz in pts[:-1]]
        for p, q in zip(seq, seq[1:]):
            beam(rib_role, p, q, 0.12)


def beam(role, A, B, w):
    """A square bar between two plan points (x, y, z metres)."""
    PA, PB = PL.p(*A), PL.p(*B)
    d = PB - PA
    if d.length < 1e-7:
        return
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=Matrix.Translation((PA + PB) / 2) @ rot @ Matrix.Diagonal((w * S, w * S, d.length, 1.0)))


def ring(role, cx, cy, r0, r1, z0, z1, a0=0.0, a1=2 * math.pi, n=None):
    """An annular solid (a moulding round a tower, a gallery's floor) from bearing a0 to a1."""
    full = a1 - a0 >= 2 * math.pi - 1e-6
    n = n or max(16, int((a1 - a0) * r1 / 0.5))
    m = n if full else n + 1
    bm = K.bm(role)
    rows = [[bm.verts.new(PL.p(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n), z)) for k in range(m)]
            for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
    for i in range(4):
        A, B = rows[i], rows[(i + 1) % 4]
        for k in range(n):
            j = (k + 1) % m
            bm.faces.new((A[k], A[j], B[j], B[k]))
    if not full:
        bm.faces.new([rows[i][0] for i in range(4)])
        bm.faces.new([rows[i][-1] for i in reversed(range(4))])


def drum(name, mats, cx, cy, r, z0, z1, holes, segs=64):
    """A round tower's wall from z0 to z1, its openings cut into it as recesses: holes (a, w, zb, zt, dep, back), a the
    bearing, w the width and zb to zt the height, dep the recess's depth and back the index in mats of what closes it."""
    TW_ = 2 * math.pi
    key = lambda a: round(a % TW_, 5)
    angs = {key(TW_ * k / segs) for k in range(segs)}
    hs = []
    for a, w, zb, zt, dep, back in holes:
        da = w / 2 / r
        a0, a1 = key(a - da), key(a + da)
        angs |= {a0, a1}
        hs.append((a0, a1, round(zb, 4), round(zt, 4), dep, back))
    angs = sorted(angs)
    zs = sorted({round(z0, 4), round(z1, 4)} | {h[2] for h in hs} | {h[3] for h in hs})
    na = len(angs)
    jof = {a: j for j, a in enumerate(angs)}
    iof = {z: i for i, z in enumerate(zs)}
    V, Fc, sm, mi = [], [], [], []

    def pt(a, z, rr):
        return tuple(PL.p(cx + rr * math.cos(a), cy + rr * math.sin(a), z))

    for z in zs:
        for a in angs:
            V.append(pt(a, z, r))

    def within(a, z):
        for a0, a1, zb, zt, _, _ in hs:
            ina = (a0 < a < a1) if a0 < a1 else (a > a0 or a < a1)
            if ina and zb < z < zt:
                return True
        return False

    for i in range(len(zs) - 1):
        zm = (zs[i] + zs[i + 1]) / 2
        for j in range(na):
            a_next = angs[(j + 1) % na] + (TW_ if j == na - 1 else 0.0)
            if within(((angs[j] + a_next) / 2) % TW_, zm):
                continue
            Fc.append((i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j))
            sm.append(True)
            mi.append(0)
    for a0, a1, zb, zt, dep, back in hs:
        j0, j1, i0, i1 = jof[a0], jof[a1], iof[zb], iof[zt]
        js, j = [], j0
        while True:
            js.append(j)
            if j == j1:
                break
            j = (j + 1) % na
        loop = ([(angs[j], zs[i0]) for j in js] + [(angs[j1], zs[i]) for i in range(i0 + 1, i1 + 1)]
                + [(angs[j], zs[i1]) for j in reversed(js[:-1])] + [(angs[j0], zs[i]) for i in range(i1 - 1, i0, -1)])
        n, base = len(loop), len(V)
        V += [pt(a, z, r) for a, z in loop] + [pt(a, z, r - dep) for a, z in loop]
        for k in range(n):
            q = (k + 1) % n
            Fc.append((base + k, base + q, base + n + q, base + n + k))
            sm.append(False)
            mi.append(0)
        Fc.append(tuple(base + n + k for k in range(n)))
        sm.append(False)
        mi.append(back)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], Fc)
    me.polygons.foreach_set('use_smooth', sm)
    me.polygons.foreach_set('material_index', mi)
    for m in mats:
        me.materials.append(m)
    me.update()
    return link(bpy.data.objects.new(name, me))


def tangent_relief(role, cx, cy, r, a, prof, d0, d1):
    """A shape drawn on a round wall at bearing a, as (u along it, z) points, from d0 to d1 out from its face."""
    c, s_ = math.cos(a), math.sin(a)
    K.relief(role, cx + r * c, cy + r * s_, c, s_, d0, d1, prof)


# ------------------------------------------------------------------ footprints (for the trees, the people and the party walls)
FOOT = []


def in_quad(x, y, C, m=0.0):
    """Inside a convex quad (counter-clockwise corners), m metres in from its edges."""
    for k in range(4):
        (ax, ay), (bx, by) = C[k], C[(k + 1) % 4]
        L = math.hypot(bx - ax, by - ay)
        if ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / L < m:
            return False
    return True


def built(x, y, pad=0.0):
    return any(in_quad(x, y, C, -pad) for C in FOOT)


# ------------------------------------------------------------------ the old town's houses
SH0, SH = 3.9, 3.25
HOUSES = []


def mk_house(O, th, W, D, seed, **kw):
    hr = random.Random(seed)
    H = dict(O=O, th=th, W=W, D=D, seed=seed)
    H['fl'] = kw.get('fl') or hr.choice((2, 3, 3, 3, 4))
    H['wall'] = kw.get('wall') or f'p{hr.randrange(len(PLASTERS))}'
    H['tile'] = hr.randrange(len(TILE_TONES))
    H['roof'] = kw.get('roof') or ('gable' if (hr.random() < 0.38 and 7.0 < W < 11.6) else 'eaves')
    H['style'] = hr.choice(('curve', 'curve', 'step', 'tri'))
    H['sl'] = hr.uniform(1.05, 1.28)
    H['quoins'] = hr.random() < 0.4
    H['course'] = hr.random() < 0.6
    H['shut'] = hr.choice((None, None, 'shutG', 'shutB'))
    H['hood'] = hr.choice((None, 'cornice', 'cornice', 'pediment'))
    H['door'] = kw.get('door', True)
    H['sh0'] = hr.uniform(3.7, 4.2)
    ux, uy = math.cos(th), math.sin(th)
    vx, vy = -uy, ux
    ox, oy = O
    H['C'] = [(ox, oy), (ox + ux * W, oy + uy * W), (ox + ux * W + vx * D, oy + uy * W + vy * D), (ox + vx * D, oy + vy * D)]
    H['cx'] = ox + ux * W / 2 + vx * D / 2
    H['cy'] = oy + uy * W / 2 + vy * D / 2
    HOUSES.append(H)
    FOOT.append(H['C'])
    return H


def row(pts, seed, wr=(8.5, 11.5), dr=(10.0, 12.0), gaps=(), start=0.0, **kw):
    """Houses fronting the line pts one after another, standing to its left (their fronts face its right)."""
    pts = resample(pts, 0.25)
    cum = cumlen(pts)
    hr = random.Random(seed)
    s, k = start, 0
    while s < cum[-1] - 6.5:
        W = min(hr.uniform(*wr), cum[-1] - s)
        if W < 6.5:
            break
        g = [b for a, b in gaps if a < s + W and s < b]
        if g:
            s = max(g)
            continue
        p0, p1 = at_len(pts, cum, s), at_len(pts, cum, s + W)
        th = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        back = hr.uniform(-0.2, 0.25)
        O = (p0[0] - math.sin(th) * back, p0[1] + math.cos(th) * back)
        mk_house(O, th, math.hypot(p1[0] - p0[0], p1[1] - p0[1]), hr.uniform(*dr), seed * 100 + k, **kw)
        s += W
        k += 1


# the riverside rows: along the loop's front and its west side, facing the river over the quay
row(list(reversed(bank_line(lambda x, y: y < -45.0 and -56.0 < x < 6.0, HW + 4.6))), 11, dr=(9.5, 11.0))
row(list(reversed(bank_line(lambda x, y: x < -58.0 and -50.0 < y < 1.0, HW + 4.6))), 12, dr=(9.0, 10.5))
row([(-54.0, -50.0), (-26.0, -50.0)], 13)
row([(-54.0, -31.0), (-26.0, -31.0)], 14)
row([(-24.0, -58.0), (12.0, -58.0)], 15, dr=(12.0, 13.0))
row([(14.0, -22.0), (14.0, -42.0)], 16, dr=(10.0, 11.0))
row([(27.0, -38.0), (82.0, -38.0)], 17, dr=(10.0, 11.0))
row([(27.0, -20.0), (90.0, -20.0)], 18, dr=(10.0, 10.5))
row([(-54.0, -6.0), (92.0, -6.0)], 19, dr=(9.5, 10.5), gaps=[(68.0, 81.0)])
TOWNHALL = (-22.0, -22.0, 12.0, -13.0)
FOOT.append([(TOWNHALL[0], TOWNHALL[1]), (TOWNHALL[2], TOWNHALL[1]), (TOWNHALL[2], TOWNHALL[3]), (TOWNHALL[0], TOWNHALL[3])])

# ------------------------------------------------------------------ the castle's plan
TX0, TY0, TR = 44.0, 41.0, 6.0                    # the castle tower
WINGS = [
    # x0, y0, x1, y1, storeys, wall, roof tone, name
    (30.0, 37.0, 37.5, 53.0, 3, 'sgp', 1, 'hradekWest'),
    (30.3, 53.0, 60.0, 62.0, 3, 'sgp', 0, 'hradekNorth'),
    (49.5, 40.0, 60.0, 53.0, 3, 'sgp', 2, 'hradekEast'),
    (62.0, 36.0, 82.0, 44.0, 2, 'sgw', 3, 'mint'),
    (64.0, 50.0, 82.0, 58.0, 2, 'sgp', 2, 'brewery'),
    (3.0, 37.0, 28.0, 42.0, 2, 'sgw', 2, 'lowerSouth'),
    (3.0, 42.0, 9.0, 54.0, 3, 'sgw', 0, 'lowerWest'),
    (3.0, 54.0, 30.0, 63.0, 3, 'sgw', 1, 'lowerNorth'),
    (-52.0, 39.0, -8.0, 48.5, 4, 'sg', 0, 'upperSouth'),
    (-52.0, 60.0, -8.0, 69.0, 4, 'sg', 1, 'upperNorth'),
    (-15.0, 48.5, -8.0, 60.0, 4, 'sg', 2, 'upperEast'),
    (-33.0, 48.5, -28.0, 60.0, 4, 'sg', 0, 'upperMiddle'),
    (-52.0, 48.5, -45.0, 60.0, 4, 'sg', 1, 'upperWest'),
    (-80.0, 41.0, -72.5, 51.0, 3, 'sg', 2, 'landing'),
]
for _w in WINGS:
    FOOT.append([(_w[0], _w[1]), (_w[2], _w[1]), (_w[2], _w[3]), (_w[0], _w[3])])
FOOT.append([(TX0 - TR, TY0 - TR), (TX0 + TR, TY0 - TR), (TX0 + TR, TY0 + TR), (TX0 - TR, TY0 + TR)])
BX0, BX1, BY0, BY1 = -72.5, -52.0, 44.0, 50.0     # the Cloak Bridge
FOOT.append([(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)])
NAVE = (23.0, -70.0, 53.0, -52.0)                 # St Vitus
CHANCEL = (53.0, -66.5, 62.0, -55.5)
VTOWER = (14.5, -65.25, 23.0, -56.75)
for _r in (NAVE, CHANCEL, VTOWER):
    FOOT.append([(_r[0], _r[1]), (_r[2], _r[1]), (_r[2], _r[3]), (_r[0], _r[3])])
MCX, MCY = -5.0, -33.0                            # the Marian plague column

if ARGV and ARGV[0].endswith('.json'):            # the plan only, for a look at the layout
    with open(ARGV[0], 'w') as fh:
        json.dump({'foot': FOOT, 'river': RIVER[::4], 'reach': REACH, 'hw': HW, 'cam': CAMV}, fh)
    print('PLAN WRITTEN', len(HOUSES), 'houses')
    sys.exit(0)

land = Land(base=lambda x, y: ground_m(x / S, y / S) * S)
land.mats = GM
land.pick = pick
land.build(rings=330, segs=960)


# ------------------------------------------------------------------ the houses, built
def party_wall(f, H):
    x, y = f.xy(f.L * 0.5, 0.6)
    for O in HOUSES:
        if O is not H and math.hypot(x - O['cx'], y - O['cy']) < 12.0 and in_quad(x, y, O['C'], 0.05):
            return True
    return False


def neighbour(f, H):
    for t in (0.3, 0.7):
        x, y = f.xy(f.L * t, 0.6)
        for O in HOUSES:
            if O is not H and math.hypot(x - O['cx'], y - O['cy']) < 12.0 and in_quad(x, y, O['C'], 0.05):
                return True
    return False


def quoin_run(f, u_end, at_end, top, z0, role='trim'):
    """Quoins up a corner of face f, long and short in turn."""
    z, k = z0, 0
    while z < top - 0.6:
        q = 0.75 if (k + (0 if at_end else 1)) % 2 == 0 else 0.45
        if at_end:
            f.prism(role, quad(u_end - q, z, u_end + 0.04, z + 0.5), -0.25, 0.07)
        else:
            f.prism(role, quad(u_end - 0.04, z, u_end + q, z + 0.5), -0.25, 0.07)
        z += 0.55
        k += 1


def curve_gable(W, e, sl):
    """A Renaissance gable's outline over the eaves (u from 0 to W): two tiers stepping in with scrolls, a round top."""
    rise = sl * W / 2
    h1, h2 = 0.44 * rise, 0.42 * rise
    a1, a2 = W * 0.17, W * 0.33
    pts = [(0.0, e - 0.08), (0.0, e + 0.35)]
    for k in range(1, 9):
        t = math.pi / 2 * k / 8
        pts.append((a1 * (1 - math.cos(t)) * 0.8, e + 0.35 + (h1 - 0.35) * math.sin(t)))
    pts += [(a1 - 0.25, e + h1), (a1 - 0.25, e + h1 + 0.25), (a1, e + h1 + 0.25)]
    for k in range(1, 9):
        t = math.pi / 2 * k / 8
        pts.append((a1 + (a2 - a1) * (1 - math.cos(t)), e + h1 + 0.25 + (h2 - 0.25) * math.sin(t)))
    pts += [(a2 - 0.2, e + h1 + h2), (a2 - 0.2, e + h1 + h2 + 0.22)]
    rc = W / 2 - a2 + 0.2
    zc = e + h1 + h2 + 0.22
    for k in range(1, 12):
        t = math.pi * k / 12
        pts.append((W / 2 - rc * math.cos(t), zc + rc * math.sin(t)))
    left = pts
    right = [(W - u, z) for u, z in reversed(left)]
    return left + right[1:-1] + [(W, e - 0.08)], zc + rc


def step_gable(W, e, sl, steps=4):
    rise = sl * W / 2 + 0.7
    sw, sh = W / 2 / (steps + 0.6), rise / (steps + 1)
    pts = [(0.0, e - 0.08)]
    for i in range(steps):
        pts += [(i * sw, e + (i + 1) * sh), ((i + 1) * sw, e + (i + 1) * sh)]
    pts += [(W / 2 - sw * 0.6, e + rise), (W / 2 + sw * 0.6, e + rise)]
    for i in reversed(range(steps)):
        pts += [(W - (i + 1) * sw, e + (i + 1) * sh), (W - i * sw, e + (i + 1) * sh)]
    pts.append((W, e - 0.08))
    return pts, e + rise


def house(H):
    hr = random.Random(H['seed'] + 7)
    C, th, W, D, fl = H['C'], H['th'], H['W'], H['D'], H['fl']
    ox, oy = H['O']
    ux, uy = math.cos(th), math.sin(th)
    vx, vy = -uy, ux
    xy = lambda u, v: (ox + ux * u + vx * v, oy + uy * u + vy * v)
    gs = [ground_m(*c) for c in C]
    gm = ground_m(*xy(W / 2, -0.5))
    gf = max(gs[0], gs[1], gm) + 0.15
    zb = min(gs + [gm]) - 0.8
    e = gf + H['sh0'] + SH * (fl - 1) + 0.35
    sl = H['sl']
    ridge_u = H['roof'] == 'eaves'
    apex = e + sl * (D if ridge_u else W) / 2
    wall = H['wall']
    faces = [Face(*C[k], *C[(k + 1) % 4]) for k in range(4)]
    vis = [f.seen(0.12) for f in faces]
    party = [vis[k] and party_wall(faces[k], H) for k in range(4)]
    plated = [vis[k] and not party[k] for k in range(4)]
    fancy = (not ridge_u) and plated[0] and H['style'] in ('curve', 'step')
    for k in range(4):
        if not plated[k]:
            continue
        f = faces[k]
        L = f.L
        u0 = 0.02 if plated[k - 1] else 0.0
        u1 = L + 0.02 if plated[(k + 1) % 4] else L
        gable = (k in (1, 3)) if ridge_u else (k in (0, 2))
        front = k == 0
        n = max(1, round((L - 0.6) / 2.55)) if front else max(1, int((L - 1.6) / 3.1))
        us = [(i + 0.5) * L / n for i in range(n)]
        dk = us[hr.randrange(len(us))] if (front and H['door']) else None
        cut = []
        for u in us:
            gu = ground_m(*f.xy(u, 0.8))
            if u == dk:
                shape = 'round' if hr.random() < 0.55 else 'rect'
                doorway(f, u, gu + 0.05, 1.35, 2.75 if shape == 'round' else 2.4, shape)
                cut.append((u - 1.0, u + 1.0))
            elif front or hr.random() < 0.7:
                zw = max(gf + 1.05, gu + 0.9)
                if zw + 1.5 < gf + H['sh0'] - 0.3:
                    window(f, u, zw, 0.95, 1.45, frame='trim', shut=H['shut'] if front else None)
        a = u0
        for c0, c1 in sorted(cut) + [(u1, u1)]:
            if c0 - a > 0.2:
                f.prism('sockel', quad(a, zb + 0.3, c0, gf + 0.45), -0.1, 0.07)
            a = c1
        if H['course'] and front:
            f.prism('trim', quad(u0, gf + H['sh0'] - 0.14, u1, gf + H['sh0'] + 0.1), -0.08, 0.1)
        for j in range(1, fl):
            zf = gf + H['sh0'] + SH * (j - 1)
            for u in us:
                if front or hr.random() < 0.75:
                    window(f, u, zf + 0.85, 1.05, 1.6, hood=H['hood'] if (j == 1 and front) else None, shut=H['shut'] if front else None)
        if not gable:
            f.prism('trim', quad(u0, e - 0.5, u1, e - 0.08), -0.05, 0.3)
            f.prism('trim', quad(u0, e - 0.75, u1, e - 0.48), -0.05, 0.14)
        if H['quoins']:
            if plated[(k + 1) % 4] or not vis[(k + 1) % 4]:
                quoin_run(f, L, True, e, zb + 0.5)
            if plated[k - 1] or not vis[k - 1]:
                quoin_run(f, 0.0, False, e, zb + 0.5)
        if gable:
            if front and fancy:
                if H['style'] == 'curve':
                    gp, gt = curve_gable(L, e, sl)
                else:
                    gp, gt = step_gable(L, e, sl)
                outline = ([(u0, zb), (u1, zb), (u1, e - 0.08)] + [(min(max(u, u0), u1), z) for u, z in reversed(gp[1:-1])]
                           + [(u0, e - 0.08)])
                for p, q in zip(gp[1:-1], gp[2:-1]):
                    strip(f, 'trim', p, q, 0.2, -0.08, 0.12)
                window(f, L * 0.3, e + 0.45, 0.85, 1.25, fw=0.12)
                window(f, L * 0.7, e + 0.45, 0.85, 1.25, fw=0.12)
                if gt - e > 4.6:
                    window(f, L / 2, e + 0.44 * sl * L / 2 + 0.6, 0.8, 1.2, 'round', fw=0.12)
                f.prism('trim', quad(u0, e - 0.35, u1, e - 0.08), -0.05, 0.18)
                H['gtop'] = gt
            else:
                outline = [(u0, zb), (u1, zb), (u1, e - 0.08), (L / 2, apex - 0.17), (u0, e - 0.08)]
                if apex - e > 2.6:
                    window(f, L / 2, e + 0.35, 0.8, 1.15, fw=0.12)
                if front:
                    f.prism('trim', quad(u0, e - 0.35, u1, e - 0.08), -0.05, 0.18)
        else:
            outline = quad(u0, zb, u1, e - 0.08)
        f.build(wall, outline, 0.45)
    # the core behind the faces
    ins = [0.4 if plated[k] else 0.02 for k in range(4)]
    P = lambda u, v, z: PL.p(ox + ux * u + vx * v, oy + uy * u + vy * v, z)
    bm = K.bm(wall)
    if ridge_u:
        prof = [(ins[0], zb), (D - ins[2], zb), (D - ins[2], e - 0.1), (D / 2, apex - 0.28), (ins[0], e - 0.1)]
        add_prism(bm, [bm.verts.new(P(ins[3], v, z)) for v, z in prof], [bm.verts.new(P(W - ins[1], v, z)) for v, z in prof])
    else:
        prof = [(ins[3], zb), (W - ins[1], zb), (W - ins[1], e - 0.1), (W / 2, apex - 0.28), (ins[3], e - 0.1)]
        add_prism(bm, [bm.verts.new(P(u, ins[0], z)) for u, z in prof], [bm.verts.new(P(u, D - ins[2], z)) for u, z in prof])
    # the roof in tile courses, its ridge, dormers, chimneys
    loc = Local(ox, oy, th, [TX[H['tile']], TY[H['tile']], RIDGE, ROLES[wall], ROLES['trim']])
    nb_l, nb_r = neighbour(faces[3], H), neighbour(faces[1], H)
    ov = 0.45
    if ridge_u:
        a0 = 0.03 if nb_l else -0.3
        a1 = W - 0.03 if nb_r else W + 0.3
        nc = max(6, round((D / 2 + ov) * math.hypot(1.0, sl) / 0.55))
        loc.along_u(0, roof_prof(-ov, D + ov, e - ov * sl, D / 2, apex, nc), a0, a1)
        loc.along_u(2, ridge_prof(D / 2, apex), a0, a1)
        if plated[0] and fl >= 2:
            nd = 1 if W < 9.0 else 2
            for i in range(nd):
                uc = W * (i + 0.5) / nd + hr.uniform(-0.4, 0.4)
                dormer(loc, xy, uc, 1.3, lambda v: e + sl * v, sl, wall='trim', wall_mi=4, tile_mi=1)
    else:
        v0 = 0.22 if fancy else -ov
        nc = max(6, round((W / 2 + ov) * math.hypot(1.0, sl) / 0.55))
        loc.along_v(1, roof_prof(-ov, W + ov, e - ov * sl, W / 2, apex, nc), v0, D + 0.3)
        loc.along_v(2, ridge_prof(W / 2, apex), v0, D + 0.3)
    if hr.random() < 0.75:
        if ridge_u:
            cu, cv = W * hr.uniform(0.2, 0.8), D / 2 + 0.9
            chimney(loc, cu, cv, apex - 1.8, apex + 1.1)
        else:
            cu, cv = W / 2 + 0.9, D * hr.uniform(0.4, 0.8)
            chimney(loc, cu, cv, apex - 1.8, apex + 1.1)
    loc.build(nm('ckRoof'))


for H in HOUSES:
    house(H)
print('HOUSES', len(HOUSES))


# ------------------------------------------------------------------ helpers for the big buildings
def side(f, role, u0, u1, pts):
    """A shape seen side-on on face f, as (d out, z) points, from u0 to u1 along it (a buttress, a weir)."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*f.F(u0, z, d))) for d, z in pts], [bm.verts.new(PL.p(*f.F(u1, z, d))) for d, z in pts])


def zline(f, u0, u1, d_out=0.6, d_in=-0.4, step=1.0):
    """The ground along a face, the lower of just outside and just inside it."""
    n = max(2, int(abs(u1 - u0) / step) + 2)
    out = []
    for k in range(n):
        u = u0 + (u1 - u0) * k / (n - 1)
        out.append((u, min(ground_m(*f.xy(u, d_out)), ground_m(*f.xy(u, d_in)))))
    return out


def zlow(f, u, half=0.9):
    return min(ground_m(*f.xy(u + du, 0.6)) for du in (-half, 0.0, half))


def blind(f, u, z, w, h, role, dep=0.25, frame='trim'):
    """A blind arch: a round-headed recess cut into the wall, its back in the wall's own finish, a frame round it."""
    out = window_outline(w, h, 'round')
    f.holes.append(put(out, u, z))
    f.prism(role, put(offset_outline(out, 0.06), u, z), -dep - 0.1, -dep)
    f.prism(frame, put(band(w + 0.3, h + 0.15, w + 0.02, h + 0.01, 'round'), u, z), -0.05, 0.1)


def tface(cx, cy, r, a, half=1.0):
    """A face tangent to a round wall at bearing a, its middle at u = half."""
    c, s_ = math.cos(a), math.sin(a)
    px, py = cx + r * c, cy + r * s_
    return Face(px + s_ * half, py - c * half, px - s_ * half, py + c * half)


def ball(role_mat, x, y, z, r, segs=16):
    prof = [(r * S * math.sin(math.pi * k / 10), r * S * (1.0 - math.cos(math.pi * k / 10))) for k in range(11)]
    lathe(nm('ckBall'), role_mat, prof, tuple(PL.p(x, y, z)), segs=segs, smooth=True)


def pinnacle(x, y, z, w, h, role='chtrim', mat=None):
    K.box(role, x - w / 2, y - w / 2, x + w / 2, y + w / 2, z, z + h * 0.45)
    coursed_rev(nm('ckPinnacle'), mat or ROLES[role], [(w * 0.78, z + h * 0.45), (0.04, z + h)], x, y, 0.0, 4, lip=0.05, segs=4,
                rot=math.pi / 4, smooth=False)


# ------------------------------------------------------------------ the castle's wings
CSH0, CSH = 4.4, 3.9


def wing(x0, y0, x1, y1, storeys, wall, tone, name):
    """A castle wing on the rock: its walls in painted rustication running down the cliff where the rock falls away,
    every window cut into them with its stone frame, sill and hood, string courses, a three-step eaves cornice,
    quoins, a hipped roof in tile courses with its dormers and chimneys."""
    hr = random.Random(sum(map(ord, name)))
    C = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    e = T0 + CSH0 + CSH * (storeys - 1) + 0.4
    faces = [Face(*C[k], *C[(k + 1) % 4]) for k in range(4)]
    vis = [f.seen(0.12) for f in faces]
    zb = min(g for f in faces for _, g in zline(f, 0.0, f.L)) - 0.8
    for k in range(4):
        if not vis[k]:
            continue
        f = faces[k]
        L = f.L
        u0 = 0.02 if vis[k - 1] else 0.0
        u1 = L + 0.02 if vis[(k + 1) % 4] else L
        bottom = [(u, g - 0.8) for u, g in zline(f, u0, u1)]
        n = max(1, int((L - 1.5) / 3.3))
        us = [(i + 0.5) * L / n for i in range(n)]
        for i, u in enumerate(us):
            g = zlow(f, u)
            for j in range(storeys):
                if j == 0:
                    zw, w, h, hood = T0 + 1.0, 1.1, 1.65, None
                else:
                    zw = T0 + CSH0 + CSH * (j - 1) + 0.85
                    w, h = (1.2, 1.9) if j < storeys - 1 else (1.1, 1.6)
                    hood = ('pediment' if i % 2 == 0 else 'cornice') if j == 1 else ('cornice' if j < storeys - 1 else None)
                if g < zw - 0.35:
                    window(f, u, zw, w, h, hood=hood, frame='ctrim', fw=0.18)
            zr = T0 - 3.4
            while zr > zb + 1.6:
                if g < zr - 0.5:
                    window(f, u, zr, 0.9, 1.3, frame='ctrim', fw=0.14)
                zr -= 3.6
        for j in range(storeys - 1):
            z = T0 + CSH0 + CSH * j - 0.1
            f.prism('ctrim', quad(u0, z - 0.14, u1, z + 0.14), -0.05, 0.14)
        f.prism('ctrim', quad(u0, T0 - 0.35, u1, T0 + 0.1), -0.05, 0.18)
        f.prism('ctrim', quad(u0, e - 0.95, u1, e - 0.62), -0.05, 0.12)
        f.prism('ctrim', quad(u0, e - 0.62, u1, e - 0.32), -0.05, 0.26)
        f.prism('ctrim', quad(u0, e - 0.32, u1, e - 0.06), -0.05, 0.42)
        quoin_run(f, L, True, e - 1.0, bottom[-1][1] + 1.0, role='ctrim')
        quoin_run(f, 0.0, False, e - 1.0, bottom[0][1] + 1.0, role='ctrim')
        f.build(wall, bottom + [(u1, e - 0.08), (u0, e - 0.08)], 0.45)
    ins = [0.4 if vis[k] else 0.02 for k in range(4)]
    K.box(wall, x0 + ins[3], y0 + ins[0], x1 - ins[1], y1 - ins[2], zb, e - 0.1)
    W_, D_ = x1 - x0, y1 - y0
    if W_ >= D_:
        ox, oy, th, LU, LV = x0, y0, 0.0, W_, D_
    else:
        ox, oy, th, LU, LV = x0, y1, -math.pi / 2, D_, W_
    c, s_ = math.cos(th), math.sin(th)
    xy = lambda u, v: (ox + c * u - s_ * v, oy + s_ * u + c * v)
    pitch, ov = 0.95, 0.6
    loc = Local(ox, oy, th, [TX[tone], RIDGE, ROLES[wall], ROLES['ctrim'], TY[tone]])
    m = LV / 2 + ov
    hip_courses(loc, 0, -ov, -ov, LU + ov, LV + ov, e - ov * pitch, pitch * m, max(6, int(m * 1.38 / 0.62)), lip=0.1, ridge_mi=1)
    apex = e + pitch * LV / 2
    nd = int((LU - 6.0) / 5.5)
    for i in range(nd):
        uc = 3.0 + (LU - 6.0) * (i + 0.5) / nd
        dormer(loc, xy, uc, 1.3, lambda v: e + pitch * v, pitch, wd=1.6, hd=1.8, wall=wall, wall_mi=2, tile_mi=4, ridge_mi=1, frame='ctrim')
    for t in (0.28, 0.72):
        chimney(loc, LU * t + hr.uniform(-1.0, 1.0), LV / 2 + 1.0, apex - 2.0, apex + 1.3, mi=2, cap_mi=3)
    loc.build(nm('ckCastleRoof'))


for _w in WINGS:
    wing(*_w)


# ------------------------------------------------------------------ the castle tower
def castle_tower():
    cx, cy, T = TX0, TY0, T0
    g = min(ground_m(cx + 6.5 * math.cos(a), cy + 6.5 * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)])
    rev(nm('ckTowerFoot'), ROLES['stone'], [(6.45, g - 1.2), (6.3, T - 0.5), (6.15, T + 8.6)], cx, cy, 0.0, segs=64)
    ring('ochre', cx, cy, 5.4, 6.45, T + 8.6, T + 9.15)
    ring('ochre', cx, cy, 5.4, 6.3, T + 9.15, T + 9.4)
    seen = lambda a: math.cos(a - CAMB) > -0.05
    holes, frames = [], []
    for k in range(6):
        a = CAMB - 1.25 + 0.5 * k
        holes.append((a, 0.95, T + 12.6, T + 14.3, 0.45, 1))
        frames.append((a, 0.95, T + 12.6, 1.7, 'rect'))
        holes.append((a, 1.0, T + 17.1, T + 19.0, 0.45, 1))
        frames.append((a, 1.0, T + 17.1, 1.9, 'rect'))
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        holes.append((a, 1.3, T + 22.2, T + 25.9, 0.5, 2))
        if seen(a):
            frames.append((a, 1.3, T + 22.2, 3.7, 'round'))
    drum(nm('ckTowerShaft'), [ROLES['pink'], ROLES['glass'], ROLES['shade']], cx, cy, 5.6, T + 9.4, T + 27.0, holes, segs=96)
    for a, w, z, h, shape in frames:
        tangent_relief('ochre', cx, cy, 5.6, a, put(band(w + 0.4, h + 0.2, w + 0.02, h + 0.01, shape), 0.0, z), -0.14, 0.12)
        tangent_relief('ochre', cx, cy, 5.6, a, quad(-w / 2 - 0.22, z - 0.2, w / 2 + 0.22, z + 0.02), -0.14, 0.2)
        if shape == 'rect':
            tangent_relief('ochre', cx, cy, 5.6, a, quad(-w / 2 - 0.3, z + h + 0.22, w / 2 + 0.3, z + h + 0.42), -0.14, 0.22)
    for k in range(5):
        tangent_relief('ochre', cx, cy, 5.6, CAMB - 1.0 + 0.5 * k, quad(-0.32, T + 9.4, 0.32, T + 20.6), -0.12, 0.16)
    for k in range(8):
        a = k * math.pi / 4
        if seen(a):
            tangent_relief('ochre', cx, cy, 5.6, a, quad(-0.3, T + 21.1, 0.3, T + 26.4), -0.12, 0.16)
    ring('ochre', cx, cy, 5.45, 5.85, T + 15.6, T + 16.0)
    ring('ochre', cx, cy, 5.45, 5.9, T + 20.6, T + 21.1)
    ring('ochre', cx, cy, 5.4, 6.2, T + 26.4, T + 27.0)
    ring('ochre', cx, cy, 4.1, 6.75, T + 27.0, T + 27.55)
    # the gallery: its nineteen Tuscan columns, the parapet between them, the arcade over them, its sloping copper roof
    zg = T + 27.55
    doors = [(CAMB + d, 1.0, zg, zg + 2.35, 0.4, 2) for d in (-0.75, 0.0, 0.75)]
    drum(nm('ckTowerCrown'), [ROLES['pink'], ROLES['glass'], ROLES['shade']], cx, cy, 4.25, zg, T + 39.0, doors, segs=64)
    ring('column', cx, cy, 5.95, 6.35, zg, zg + 0.9)
    ring('ochre', cx, cy, 5.9, 6.4, zg + 0.9, zg + 1.02)
    zs = zg + 2.4
    ph = CAMB + math.pi / 19
    for k in range(19):
        a = ph + 2 * math.pi * k / 19
        px, py = cx + 6.2 * math.cos(a), cy + 6.2 * math.sin(a)
        column(nm('ckGalleryCol'), ROLES['column'], *PL.xy(px, py), PL.p(0, 0, zg).z, 2.4 * S, 0.19 * S, cap_mat=ROLES['ochre'], segs=12)
        a2 = ph + 2 * math.pi * (k + 1) / 19
        f = Face(cx + 6.45 * math.cos(a), cy + 6.45 * math.sin(a), cx + 6.45 * math.cos(a2), cy + 6.45 * math.sin(a2))
        L = f.L
        R = (L - 0.44) / 2
        top = zs + R + 0.4
        arch = [(L / 2 - R * math.cos(math.pi * j / 12), zs + R * math.sin(math.pi * j / 12)) for j in range(13)]
        plate(K.bm('column'), f.F, [(0.0, zs)] + arch + [(L, zs), (L, top), (0.0, top)], [], -0.45, 0.0)
        if seen(a):
            f.prism('ochre', quad(L / 2 - 0.12, zs + R - 0.05, L / 2 + 0.12, zs + R + 0.35), -0.05, 0.1)
    ring('ochre', cx, cy, 5.9, 6.8, zs + R + 0.4, zs + R + 0.7)
    zr = zs + R + 0.7
    coursed_rev(nm('ckGalleryRoof'), ROLES['copper'], [(6.95, zr), (4.2, zr + 2.3)], cx, cy, 0.0, 5, lip=0.1, segs=76, ribs=38)
    # the drum above: four clocks and four painted planets, the belt of faces, the cornice and the walkway's railing
    zc = T + 36.4
    for k in range(8):
        a = CAMB + k * math.pi / 4
        if not seen(a):
            continue
        f = tface(cx, cy, 4.25, a, 1.4)
        if k % 2 == 0:
            f.prism('dial', circ(1.4, zc, 1.02, 28), -0.3, 0.1)
            plate(K.bm('gold'), f.F, circ(1.4, zc, 1.26, 28), [circ(1.4, zc, 1.02, 28)], -0.3, 0.2)
            for mk in range(12):
                q = 2 * math.pi * mk / 12
                f.prism('iron', quad(1.4 + 0.84 * math.cos(q) - 0.06, zc + 0.84 * math.sin(q) - 0.06, 1.4 + 0.84 * math.cos(q) + 0.06,
                                     zc + 0.84 * math.sin(q) + 0.06), 0.08, 0.14)
            strip(f, 'iron', (1.4, zc), (1.4, zc + 0.78), 0.09, 0.1, 0.17)
            strip(f, 'iron', (1.4, zc), (1.4 + 0.45, zc - 0.26), 0.12, 0.1, 0.17)
        else:
            f.prism('planet', circ(1.4, zc, 0.86, 24), -0.3, 0.1)
            plate(K.bm('gold'), f.F, circ(1.4, zc, 1.06, 24), [circ(1.4, zc, 0.86, 24)], -0.3, 0.18)
            f.prism('gold', circ(1.4, zc, 0.32, 16), 0.08, 0.16)
        f.prism('ochre', quad(0.1, T + 34.0, 2.7, T + 34.3), -0.3, 0.12)
    for k in range(40):
        a = 2 * math.pi * k / 40
        if seen(a):
            K.blob('ochre', cx + 4.33 * math.cos(a), cy + 4.33 * math.sin(a), T + 38.45, 0.2, 1.0)
    ring('ochre', cx, cy, 3.9, 4.8, T + 39.0, T + 39.45)
    ring('iron', cx, cy, 4.62, 4.7, T + 40.4, T + 40.5)
    for k in range(48):
        a = 2 * math.pi * k / 48
        if seen(a):
            beam('iron', (cx + 4.66 * math.cos(a), cy + 4.66 * math.sin(a), T + 39.45), (cx + 4.66 * math.cos(a), cy + 4.66 * math.sin(a), T + 40.45), 0.06)
    # the helmet, the lantern with its bells, the cap, the ball, the banner
    zh = T + 39.45
    coursed_rev(nm('ckHelmet'), ROLES['copper'], [(4.05, zh), (4.1, zh + 0.5), (3.9, zh + 1.4), (3.35, zh + 2.3), (2.55, zh + 3.15),
                                                  (1.8, zh + 3.85), (1.35, zh + 4.5), (1.25, zh + 5.2)], cx, cy, 0.0, 10, lip=0.1, segs=64, ribs=16)
    zl = zh + 5.15
    rev(nm('ckLanternFloor'), ROLES['ochre'], [(1.75, zl), (1.75, zl + 0.3)], cx, cy, 0.0, segs=8, rot=math.pi / 8)
    V = [(cx + 1.5 * math.cos(math.pi / 8 + k * math.pi / 4), cy + 1.5 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(9)]
    for k in range(8):
        f = Face(*V[k], *V[k + 1])
        plate(K.bm('ochre'), f.F, quad(0.0, zl + 0.3, f.L, zl + 3.6), [put(window_outline(0.66, 2.5, 'round'), f.L / 2, zl + 0.55)], -0.22, 0.0)
    lathe(nm('ckBell'), ROLES['bronze'], [(0.0, 0.0), (0.5 * S, 0.0), (0.46 * S, 0.12 * S), (0.33 * S, 0.45 * S), (0.28 * S, 0.75 * S), (0.0, 0.8 * S)],
          tuple(PL.p(cx, cy, zl + 1.4)), segs=24, smooth=True)
    rev(nm('ckLanternCornice'), ROLES['ochre'], [(1.3, zl + 3.6), (1.78, zl + 3.6), (1.84, zl + 3.85), (1.3, zl + 3.85)], cx, cy, 0.0, segs=8, rot=math.pi / 8)
    zt = zl + 3.85
    coursed_rev(nm('ckLanternCap'), ROLES['copper'], [(1.7, zt), (1.55, zt + 0.45), (1.05, zt + 1.05), (0.55, zt + 1.65), (0.3, zt + 2.25),
                                                      (0.12, zt + 2.75)], cx, cy, 0.0, 6, lip=0.07, segs=32, ribs=8)
    ball(ROLES['gold'], cx, cy, zt + 2.6, 0.4)
    beam('gold', (cx, cy, zt + 2.6), (cx, cy, zt + 6.4), 0.1)
    fb = Face(cx, cy, cx + 1.6, cy)
    fb.prism('gold', quad(0.06, zt + 5.0, 1.45, zt + 5.85), -0.03, 0.03)
    print('TOWER TOP', round(zt + 6.4, 1))


castle_tower()


# ------------------------------------------------------------------ the Cloak Bridge over the gorge
def cloak_bridge():
    f = Face(BX0 - 0.3, BY0, BX1 + 0.3, BY0)
    L = f.L
    samples = zline(f, 0.0, L, d_out=0.5, d_in=-(BY1 - BY0) - 0.5, step=0.7)
    zmin = min(g for _, g in samples)
    top = 33.0

    def floor(u, half):
        return min(min(ground_m(*f.xy(u + du, 0.5)), ground_m(*f.xy(u + du, -(BY1 - BY0) - 0.5))) for du in (-half, 0.0, half))

    def peak(u, half):
        return max(max(ground_m(*f.xy(u + du, 0.5)), ground_m(*f.xy(u + du, -(BY1 - BY0) - 0.5))) for du in (-half, 0.0, half))

    for u in (5.6, 10.55, 15.5):                                 # the tall arches between the piers standing in the gorge
        zb = floor(u, 1.9) - 0.4
        h = 14.6 + 1.9 - zb
        f.holes.append(put(window_outline(3.8, h, 'round'), u, zb))
        f.prism('ctrim', put(band(4.6, h + 0.42, 3.82, h + 0.01, 'round'), u, zb), -0.05, 0.2)
    f.prism('ctrim', quad(0.0, 17.4, L, 18.0), -0.05, 0.22)
    for u in (1.9, 5.6, 10.55, 15.5, 19.2):                      # the second tier
        if peak(u, 1.5) < 18.0:
            f.holes.append(put(window_outline(2.7, 3.35, 'round'), u, 18.4))
            f.prism('ctrim', put(band(3.3, 3.62, 2.72, 3.36, 'round'), u, 18.4), -0.05, 0.16)
    f.prism('ctrim', quad(0.0, 22.2, L, 22.8), -0.05, 0.22)
    for k in range(9):                                           # the third tier's small arches
        u = 1.25 + (L - 2.5) * k / 8
        if peak(u, 0.8) < 22.8:
            f.holes.append(put(window_outline(1.45, 2.2, 'round'), u, 23.2))
            f.prism('ctrim', put(band(1.85, 2.4, 1.47, 2.21, 'round'), u, 23.2), -0.05, 0.12)
    f.prism('ctrim', quad(0.0, 25.9, L, 26.5), -0.05, 0.22)
    for k in range(10):                                          # the two covered corridors, their windows
        u = 1.3 + (L - 2.6) * k / 9
        window(f, u, 27.0, 1.0, 1.5, frame='ctrim', fw=0.14)
        window(f, u, 30.1, 1.0, 1.5, frame='ctrim', fw=0.14, hood='cornice')
    f.prism('ctrim', quad(0.0, 29.25, L, 29.55), -0.05, 0.14)
    f.prism('ctrim', quad(0.0, 32.0, L, 32.35), -0.05, 0.14)
    f.prism('ctrim', quad(0.0, 32.35, L, 32.7), -0.05, 0.28)
    f.prism('ctrim', quad(0.0, 32.7, L, 33.0), -0.05, 0.42)
    f.build('sg', quad(0.0, zmin - 1.2, L, top), BY1 - BY0)
    # the open passage on top: its balustrades and the saints on their pedestals
    K.parapet([(BX0 - 0.3, BY0 + 0.25), (BX1 + 0.3, BY0 + 0.25)], top, h=1.05, spacing=0.55, role='ctrim')
    K.parapet([(BX0 - 0.3, BY1 - 0.25), (BX1 + 0.3, BY1 - 0.25)], top, h=1.05, spacing=0.55, role='ctrim')
    for k, u in enumerate((4.0, 8.4, 12.8, 17.2)):
        x = BX0 - 0.3 + u
        K.box('ctrim', x - 0.42, BY0 + 0.02, x + 0.42, BY0 + 0.86, top, top + 1.25)
        K.box('ctrim', x - 0.5, BY0 - 0.04, x + 0.5, BY0 + 0.94, top + 1.25, top + 1.4)
        statue('nepomuk' if k % 2 == 0 else 'madonnina', x, BY0 + 0.44, top + 1.4, 2.0, -math.pi / 2)
    K.box('ctrim', BX0 - 0.3, BY0, BX1 + 0.3, BY1, top - 0.02, top + 0.12)


def scan_mesh(folder, cut, keep=24000):
    """A scanned figure's mesh, thinned to `keep` vertices (it stands a couple of metres tall on the tile), stood up."""
    src = import_model(folder, folder + 'Figure')
    n = len(src.data.vertices)
    if n > keep:
        mod = src.modifiers.new('thin', 'DECIMATE')
        mod.ratio = keep / n
        thin = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        src.modifiers.remove(mod)
        old = src.data
        src.data = thin
        bpy.data.meshes.remove(old)
    stand_sourced(src, cut=cut, turn=0.0, height=S, z=0.0, mat=ROLES['statue'], report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIGURES = {'nepomuk': scan_mesh('nepomuk', 0.2), 'madonnina': scan_mesh('madonnina', 0.34)}


def statue(figure, x, y, z, height_, facing):
    ob = link(bpy.data.objects.new(nm('ckStatue'), FIGURES[figure]))
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(height_, 4)


cloak_bridge()


# ------------------------------------------------------------------ the bear moat and its bridge
def moat_bridge():
    xa, xb, ya, yb = -8.2, 3.2, 49.0, 54.0
    f = Face(xa, ya, xb, ya)
    L = f.L
    zmin = min(g for _, g in zline(f, 0.0, L, d_out=0.5, d_in=-(yb - ya) - 0.5))
    u = MX - xa
    zb = min(ground_m(MX, ya - 0.5), ground_m(MX, yb + 0.5)) - 0.3
    f.holes.append(put(window_outline(4.2, T0 - 1.8 - zb, 'round'), u, zb))
    f.prism('ctrim', put(band(5.0, T0 - 1.8 - zb + 0.4, 4.22, T0 - 1.8 - zb + 0.01, 'round'), u, zb), -0.05, 0.2)
    f.prism('ctrim', quad(0.0, T0 - 0.5, L, T0 + 0.05), -0.05, 0.25)
    f.build('sgw', quad(0.0, zmin - 1.0, L, T0), yb - ya)
    for yy in (ya + 0.25, yb - 0.25):
        K.box('ctrim', xa + 0.3, yy - 0.25, xb - 0.3, yy + 0.25, T0, T0 + 1.0)
        K.box('ctrim', xa + 0.2, yy - 0.32, xb - 0.2, yy + 0.32, T0 + 1.0, T0 + 1.15)
    for x, fig in ((xa + 1.6, 'nepomuk'), (xb - 1.6, 'madonnina')):
        K.box('ctrim', x - 0.45, ya - 0.05, x + 0.45, ya + 0.85, T0 + 1.15, T0 + 1.9)
        statue(fig, x, ya + 0.4, T0 + 1.9, 2.0, -math.pi / 2)


def bear(x, y, a):
    z = ground_m(x, y)
    c, s_ = math.cos(a), math.sin(a)
    K.blob('bear', x, y, z + 0.75, 0.72, 0.78)
    K.blob('bear', x - c * 0.5, y - s_ * 0.5, z + 0.7, 0.62, 0.8)
    K.blob('bear', x + c * 0.85, y + s_ * 0.85, z + 0.95, 0.4, 0.92)
    for e_ in (-1, 1):
        K.blob('bear', x + c * 0.9 - s_ * 0.22 * e_, y + s_ * 0.9 + c * 0.22 * e_, z + 1.3, 0.12, 1.0)
    for du, dv in ((0.45, 0.3), (0.45, -0.3), (-0.6, 0.3), (-0.6, -0.3)):
        K.blob('bear', x + c * du - s_ * dv, y + s_ * du + c * dv, z + 0.22, 0.2, 1.2)


moat_bridge()
bear(MX + 0.3, 39.5, 0.6)
bear(MX - 0.5, 44.0, 2.4)


# ------------------------------------------------------------------ St Vitus on its terrace
def vitus():
    x0, y0, x1, y1 = NAVE
    zb = min(ground_m(x, y) for x in (x0, x1, CHANCEL[2]) for y in (y0, y1)) - 0.8
    e = VZ + 17.0
    sl = 1.45
    Ln, Dn = x1 - x0, y1 - y0
    apex = e + sl * Dn / 2
    f = Face(x0, y0, x1, y0)
    for i in range(4):
        gothic(f, 3.75 + 7.5 * i, VZ + 5.0, 2.8, 9.0, lights=3, dep=0.55)
    doorway(f, 11.25, VZ + 0.05, 2.2, 4.0, 'pointed', frame='chtrim')
    f.prism('chtrim', quad(0.02, zb, Ln, VZ + 1.0), -0.05, 0.2)
    f.prism('chtrim', quad(0.02, e - 0.65, Ln + 0.3, e - 0.35), -0.05, 0.2)
    f.prism('chtrim', quad(0.02, e - 0.35, Ln + 0.3, e - 0.06), -0.05, 0.4)
    f.build('church', quad(0.02, zb, Ln, e - 0.08), 0.45)
    for u in (7.5, 15.0, 22.5, Ln - 0.7):
        side(f, 'church', u - 0.65, u + 0.65, [(-0.3, zb), (2.0, zb), (2.0, VZ + 7.0), (1.4, VZ + 7.9), (1.4, VZ + 13.5), (0.8, VZ + 14.4),
                                               (0.8, e - 1.5), (-0.3, e - 0.25)])
        for d0, d1, z in ((1.4, 2.06, VZ + 7.0), (0.8, 1.46, VZ + 13.5)):
            side(f, 'chtrim', u - 0.7, u + 0.7, [(d1, z - 0.1), (d1, z + 0.05), (d0, z + 0.95), (d0 - 0.06, z + 0.8)])
        side(f, 'chtrim', u - 0.7, u + 0.7, [(-0.3, zb), (2.15, zb), (2.15, VZ + 0.9), (-0.3, VZ + 0.9)])
    fw = Face(x0, y1, x0, y0)
    for u in (2.6, Dn - 2.6):
        gothic(fw, u, VZ + 6.0, 1.4, 5.5, lights=1, dep=0.45)
    fw.prism('chtrim', quad(0.0, zb, Dn + 0.02, VZ + 1.0), -0.05, 0.2)
    fw.build('church', [(0.0, zb), (Dn + 0.02, zb), (Dn + 0.02, e - 0.08), (Dn / 2, apex - 0.17), (0.0, e - 0.08)], 0.45)
    cy_ = (y0 + y1) / 2
    K.prism_x('church', x0 + 0.4, x1, [(y0 + 0.4, zb), (y1 - 0.02, zb), (y1 - 0.02, e - 0.1), (cy_, apex - 0.28), (y0 + 0.4, e - 0.1)])
    loc = Local(x0, y0, 0.0, [TX[1], RIDGE])
    nc = round((Dn / 2 + 0.5) * math.hypot(1.0, sl) / 0.6)
    loc.along_u(0, roof_prof(-0.5, Dn + 0.5, e - 0.5 * sl, Dn / 2, apex, nc), -0.4, Ln + 0.3)
    loc.along_u(1, ridge_prof(Dn / 2, apex), -0.4, Ln + 0.3)
    loc.build(nm('ckVitusRoof'))
    # the chancel, its hipped end
    cx0, cy0, cx1, cy1 = CHANCEL
    ec = VZ + 15.5
    fc = Face(cx0 - 0.3, cy0, cx1, cy0)
    for u in (3.3, 8.3):
        gothic(fc, u, VZ + 4.5, 2.2, 8.0, lights=2, dep=0.5)
    fc.prism('chtrim', quad(0.0, zb, cx1 - cx0 + 0.3, VZ + 1.0), -0.05, 0.2)
    fc.prism('chtrim', quad(0.0, ec - 0.6, cx1 - cx0 + 0.6, ec - 0.06), -0.05, 0.35)
    fc.build('church', quad(0.0, zb, cx1 - cx0 + 0.3, ec - 0.08), 0.45)
    for u in (5.8, cx1 - cx0 - 0.4):
        side(fc, 'church', u - 0.6, u + 0.6, [(-0.3, zb), (1.7, zb), (1.7, VZ + 6.5), (1.1, VZ + 7.4), (1.1, ec - 1.6), (-0.3, ec - 0.3)])
        side(fc, 'chtrim', u - 0.65, u + 0.65, [(1.1, VZ + 6.4), (1.76, VZ + 6.4), (1.76, VZ + 6.55), (1.1, VZ + 7.45)])
    K.box('church', cx0 - 0.3, cy0 + 0.4, cx1 - 0.02, cy1 - 0.02, zb, ec - 0.1)
    lc = Local(cx0 - 6.0, cy0 - 0.5, 0.0, [TX[1], RIDGE])
    hip_courses(lc, 0, 0.0, 0.0, cx1 - cx0 + 6.5, cy1 - cy0 + 1.0, ec - 0.5 * sl, sl * (cy1 - cy0 + 1.0) / 2, 16, lip=0.1, ridge_mi=1)
    lc.build(nm('ckChancelRoof'))


def vitus_tower():
    x0, y0, x1, y1 = VTOWER
    zb = min(ground_m(x, y) for x in (x0, x1) for y in (y0, y1)) - 0.8
    zt = VZ + 30.0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    W = x1 - x0
    faces = [Face(x0, y0, x1, y0), Face(x0, y1, x0, y0)]
    for k, f in enumerate(faces):
        L = f.L
        u0, u1 = (0.02, L) if k == 0 else (0.0, L + 0.02)
        if k == 0:
            gothic(f, L / 2, VZ + 4.5, 1.1, 2.6, lights=1, dep=0.4)
        else:
            doorway(f, L / 2, VZ + 0.05, 2.0, 3.9, 'pointed', frame='chtrim')
            gothic(f, L / 2, VZ + 6.2, 1.0, 2.2, lights=1, dep=0.4)
        gothic(f, L / 2, VZ + 12.4, 1.3, 5.0, lights=1, dep=0.45)
        zc = VZ + 22.0
        f.prism('dial', circ(L / 2, zc, 1.0, 28), -0.05, 0.12)
        plate(K.bm('gold'), f.F, circ(L / 2, zc, 1.22, 28), [circ(L / 2, zc, 1.0, 28)], -0.05, 0.2)
        strip(f, 'iron', (L / 2, zc), (L / 2, zc + 0.75), 0.09, 0.12, 0.17)
        strip(f, 'iron', (L / 2, zc), (L / 2 + 0.42, zc - 0.25), 0.12, 0.12, 0.17)
        for mk in range(12):
            q = 2 * math.pi * mk / 12
            f.prism('iron', quad(L / 2 + 0.82 * math.cos(q) - 0.06, zc + 0.82 * math.sin(q) - 0.06, L / 2 + 0.82 * math.cos(q) + 0.06,
                                 zc + 0.82 * math.sin(q) + 0.06), 0.1, 0.15)
        for du in (-1.75, 1.75):
            louvred(f, L / 2 + du, VZ + 24.0, 1.35, 4.6, 'pointed', dep=0.55)
        for z in (VZ + 10.0, VZ + 20.0):
            f.prism('chtrim', quad(u0, z - 0.3, u1, z), -0.05, 0.22)
            f.prism('chtrim', quad(u0, z, u1, z + 0.25), -0.05, 0.38)
        f.prism('chtrim', quad(u0, zb, u1, VZ + 1.0), -0.05, 0.22)
        f.prism('chtrim', quad(u0, zt - 0.7, u1, zt - 0.35), -0.05, 0.25)
        f.prism('chtrim', quad(u0, zt - 0.35, u1, zt), -0.05, 0.45)
        quoin_run(f, L, True, zt - 0.8, zb + 1.0, role='chtrim')
        quoin_run(f, 0.0, False, zt - 0.8, zb + 1.0, role='chtrim')
        f.build('church', quad(u0, zb, u1, zt), 0.6)
    K.box('church', x0 + 0.55, y0 + 0.55, x1 - 0.02, y1 - 0.02, zb, zt - 0.05)
    K.box('chtrim', x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, zt, zt + 0.2)
    K.parapet([(x0 - 0.05, y0 - 0.05), (x1 + 0.05, y0 - 0.05), (x1 + 0.05, y1 + 0.05), (x0 - 0.05, y1 + 0.05)], zt + 0.2, closed=True, h=1.1,
              spacing=0.5, role='chtrim')
    for px, py in ((x0 + 0.1, y0 + 0.1), (x1 - 0.1, y0 + 0.1), (x1 - 0.1, y1 - 0.1), (x0 + 0.1, y1 - 0.1)):
        pinnacle(px, py, zt + 0.2, 0.95, 4.6)
    # the octagon with its belfry openings, gablets and cornice; the spire in slate courses, its ball and cross
    zo, ze = zt + 0.2, zt + 10.0
    RO = 3.9
    V = [(cx + RO * math.cos(math.pi / 8 + k * math.pi / 4), cy + RO * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(9)]
    for k in range(8):
        f = Face(*V[k], *V[k + 1])
        L = f.L
        if f.seen(0.05):
            louvred(f, L / 2, zo + 2.6, 1.3, 4.6, 'pointed', dep=0.5)
            f.prism('chtrim', [(L / 2 - 1.1, zo + 7.55), (L / 2 + 1.1, zo + 7.55), (L / 2, zo + 9.0)], -0.05, 0.22)
            f.prism('chtrim', quad(-0.18, zo, 0.18, ze - 0.6), -0.1, 0.16)
            f.prism('chtrim', quad(0.0, zo, L, zo + 0.5), -0.05, 0.18)
        plate(K.bm('church'), f.F, quad(0.0, zo, L, ze - 0.55), f.holes, -0.5, 0.0)
        f.holes = []
    rev(nm('ckOctagonCore'), ROLES['church'], [(3.35, zo), (3.35, ze - 0.5)], cx, cy, 0.0, segs=8, rot=math.pi / 8)
    rev(nm('ckOctagonCornice'), ROLES['chtrim'], [(3.3, ze - 0.6), (4.15, ze - 0.6), (4.32, ze - 0.25), (4.08, ze), (3.3, ze)], cx, cy, 0.0, segs=8,
        rot=math.pi / 8)
    K.parapet([V[k] for k in range(8)], ze, closed=True, h=0.9, spacing=0.45, role='chtrim')
    zs = ze + 0.1
    coursed_rev(nm('ckVitusSpire'), ROLES['slate'], [(3.55, zs), (0.14, zs + 17.0)], cx, cy, 0.0, 26, lip=0.09, segs=8, rot=math.pi / 8,
                ribs=8, rib_role='leadRoll', smooth=False)
    ball(ROLES['gold'], cx, cy, zs + 16.8, 0.38)
    beam('gold', (cx, cy, zs + 16.8), (cx, cy, zs + 19.8), 0.14)
    beam('gold', (cx - 0.75, cy, zs + 19.0), (cx + 0.75, cy, zs + 19.0), 0.12)
    print('VITUS TOP', round(zs + 19.8, 1))


def terrace_rail():
    pts = list(reversed(bank_line(lambda x, y: VT[0] + 2.0 < x < VT[1] - 1.0 and y < -60.0, HW + 2.7)))
    pts = resample(pts, 3.0)
    K.parapet(pts, VZ, h=1.05, spacing=0.55, role='chtrim')


vitus()
vitus_tower()
terrace_rail()


# ------------------------------------------------------------------ the town hall and the square
def town_hall():
    x0, y0, x1, y1 = TOWNHALL
    g = max(ground_m(x, y0 - 0.5) for x in (x0, (x0 + x1) / 2, x1))
    gf = g + 0.1
    zb = min(ground_m(x, y) for x in (x0, x1) for y in (y0, y1)) - 0.8
    e = gf + 4.3 + 3.7 * 2
    ztop = e + 2.8
    W, D = x1 - x0, y1 - y0
    f = Face(x0, y0, x1, y0)
    n = 10
    us = [(i + 0.5) * W / n for i in range(n)]
    for u in us:
        f.holes.append(put(window_outline(2.4, 3.6 + 0.5, 'round'), u, g - 0.5))
        f.prism('trim', put(band(3.0, 3.9, 2.42, 3.61, 'round'), u, gf), -0.05, 0.16)
        for j in (0, 1):
            window(f, u, gf + 4.3 + 3.7 * j + 0.9, 1.2, 1.9, hood='pediment' if j == 0 else 'cornice', frame='trim')
    for k in range(17):
        blind(f, (k + 0.5) * W / 17, e + 0.45, 1.05, 1.75, 'p3')
    for k in range(20):
        u = (k + 0.5) * W / 20
        f.prism('trim', [(u - 0.45, ztop), (u + 0.45, ztop), (u + 0.45, ztop + 0.5), (u, ztop + 1.15), (u - 0.45, ztop + 0.5)], -0.4, 0.0)
    f.prism('trim', quad(0.02, gf + 4.1, W, gf + 4.45), -0.05, 0.22)
    f.prism('trim', quad(0.02, e - 0.3, W, e + 0.05), -0.05, 0.35)
    f.prism('trim', quad(0.02, ztop - 0.25, W, ztop), -0.05, 0.25)
    quoin_run(f, 0.0, False, e - 0.4, g + 0.3)
    quoin_run(f, W, True, e - 0.4, g + 0.3)
    f.build('p3', quad(0.02, zb, W, ztop), 0.6)
    fw = Face(x0, y1, x0, y0)
    fw.holes.append(put(window_outline(2.0, 3.5 + 0.5, 'round'), D - 1.75, g - 0.5))
    fw.prism('trim', put(band(2.6, 3.8, 2.02, 3.51, 'round'), D - 1.75, gf), -0.05, 0.16)
    for u in (2.4, 5.6):
        window(fw, u, gf + 1.0, 1.1, 1.7, frame='trim')
    for u in (2.4, 6.6):
        for j in (0, 1):
            window(fw, u, gf + 4.3 + 3.7 * j + 0.9, 1.2, 1.9, hood='pediment' if j == 0 else 'cornice', frame='trim')
    for k in range(5):
        blind(fw, (k + 0.5) * D / 5, e + 0.45, 1.05, 1.75, 'p3')
    for k in range(6):
        u = (k + 0.5) * D / 6
        fw.prism('trim', [(u - 0.45, ztop), (u + 0.45, ztop), (u + 0.45, ztop + 0.5), (u, ztop + 1.15), (u - 0.45, ztop + 0.5)], -0.4, 0.0)
    fw.prism('trim', quad(0.0, gf + 4.1, D + 0.02, gf + 4.45), -0.05, 0.22)
    fw.prism('trim', quad(0.0, e - 0.3, D + 0.02, e + 0.05), -0.05, 0.35)
    fw.prism('trim', quad(0.0, ztop - 0.25, D + 0.02, ztop), -0.05, 0.25)
    fw.build('p3', quad(0.0, zb, D + 0.02, ztop), 0.6)
    fb = Face(x0 + 0.5, y0 + 3.3, x1 - 0.6, y0 + 3.3)
    Lb = fb.L
    for k, u in enumerate([(i + 0.5) * Lb / n for i in range(n)]):
        if k in (2, 7):
            doorway(fb, u, g + 0.02, 1.4, 2.7, 'round')
        else:
            window(fb, u, g + 1.0, 1.0, 1.5, frame='trim')
    fb.build('p3', quad(0.0, zb, Lb, gf + 4.4), 0.3)
    K.box('p3', x1 - 0.62, y0 + 0.3, x1 - 0.02, y0 + 3.4, zb, gf + 4.4)
    K.box('p3', x0 + 0.3, y0 + 0.3, x1 - 0.3, y0 + 3.4, gf + 4.3, e - 0.1)
    K.box('p3', x0 + 0.5, y0 + 3.5, x1 - 0.02, y1 - 0.02, zb, e - 0.1)
    loc = Local(x0, y0, 0.0, [TX[0], RIDGE])
    loc.along_u(0, roof_prof(0.5, D + 0.4, e - 0.2, (D + 0.9) / 2, e + 3.0, 7), -0.3, W - 0.2)
    loc.along_u(1, ridge_prof((D + 0.9) / 2, e + 3.0), -0.3, W - 0.2)
    loc.build(nm('ckHallRoof'))


def plague_column():
    x, y = MCX, MCY
    g = ground_m(x, y)
    rev(nm('ckBasin'), ROLES['ctrim'], [(5.3, g - 0.5), (6.0, g - 0.5), (6.0, g + 0.75), (5.3, g + 0.75)], x, y, 0.0, segs=8, ring=True,
        rot=math.pi / 8)
    rev(nm('ckBasinLip'), ROLES['ctrim'], [(5.2, g + 0.75), (6.15, g + 0.75), (6.15, g + 0.9), (5.2, g + 0.9)], x, y, 0.0, segs=8, ring=True,
        rot=math.pi / 8)
    rev(nm('ckBasinWater'), GM[WATER], [(5.35, g + 0.5), (0.0, g + 0.5)], x, y, 0.0, segs=32)
    K.box('ctrim', x - 2.6, y - 2.6, x + 2.6, y + 2.6, g - 0.3, g + 1.0)
    K.box('ctrim', x - 2.75, y - 2.75, x + 2.75, y + 2.75, g + 1.0, g + 1.2)
    K.box('ctrim', x - 1.9, y - 1.9, x + 1.9, y + 1.9, g + 1.2, g + 1.6)
    K.box('stone', x - 1.25, y - 1.25, x + 1.25, y + 1.25, g + 1.6, g + 4.6)
    K.box('ctrim', x - 1.5, y - 1.5, x + 1.5, y + 1.5, g + 4.6, g + 4.95)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        K.box('ctrim', x + sx * 2.2 - 0.35, y + sy * 2.2 - 0.35, x + sx * 2.2 + 0.35, y + sy * 2.2 + 0.35, g + 1.2, g + 1.9)
        statue('nepomuk', x + sx * 2.2, y + sy * 2.2, g + 1.9, 1.9, math.atan2(sy, sx))
    lathe(nm('ckPlagueShaft'), ROLES['ctrim'], [(0.55 * S, 0.0), (0.5 * S, 3.0 * S), (0.42 * S, 9.0 * S), (0.0, 9.0 * S)],
          tuple(PL.p(x, y, g + 4.95)), segs=20, smooth=True)
    K.box('ctrim', x - 0.75, y - 0.75, x + 0.75, y + 0.75, g + 13.95, g + 14.45)
    for k in range(7):
        a = 2 * math.pi * k / 7
        K.blob('statue', x + 0.55 * math.cos(a), y + 0.55 * math.sin(a), g + 14.6, 0.42, 0.7)
    statue('madonnina', x, y, g + 14.7, 2.3, -math.pi / 2)
    ring('gold', x, y, 0.4, 0.56, g + 17.05, g + 17.15)


town_hall()
plague_column()


# ------------------------------------------------------------------ the bridges, the weir, the raft and the canoes
def barber_bridge():
    bx0, bx1 = 19.0, 23.0
    ys, ye = 3.0, 30.5
    zd = 3.1
    wet = [yy * 0.25 for yy in range(int(ys * 4), int(ye * 4)) if river(21.0, yy * 0.25)[0] < HW]
    wa, wb = min(wet), max(wet)
    piers = [wa + (wb - wa) / 3, wa + 2 * (wb - wa) / 3]
    for py in piers:
        K.solid('quay', [(16.4, py), (17.8, py - 0.9), (24.2, py - 0.9), (25.6, py), (24.2, py + 0.9), (17.8, py + 0.9)], -1.0, zd - 0.6)
        K.box('quay', 17.6, py - 1.0, 24.4, py + 1.0, zd - 0.75, zd - 0.6)
    K.box('quay', bx0 - 0.4, ys, bx1 + 0.4, wa + 0.6, -0.5, zd - 0.6)
    K.box('quay', bx0 - 0.4, wb - 0.6, bx1 + 0.4, ye, -0.5, zd - 0.6)
    K.box('wood', bx0, ys, bx1, ye, zd - 0.25, zd)
    for xb in (bx0 + 0.45, bx1 - 0.45):
        K.box('wood', xb - 0.2, ys, xb + 0.2, ye, zd - 0.65, zd - 0.25)
    nposts = int((ye - ys) / 1.6)
    for xb in (bx0 + 0.1, bx1 - 0.1):
        for k in range(nposts + 1):
            yy = ys + (ye - ys) * k / nposts
            K.box('wood', xb - 0.09, yy - 0.09, xb + 0.09, yy + 0.09, zd, zd + 1.15)
        K.box('wood', xb - 0.08, ys, xb + 0.08, ye, zd + 1.02, zd + 1.15)
        K.box('wood', xb - 0.05, ys, xb + 0.05, ye, zd + 0.5, zd + 0.58)
    py = piers[0]
    K.box('ctrim', bx0 - 0.9, py - 0.5, bx0 + 0.1, py + 0.5, zd - 0.6, zd + 0.9)
    statue('nepomuk', bx0 - 0.4, py, zd + 0.9, 2.0, math.pi)
    py = piers[1]
    K.box('ctrim', bx1 - 0.1, py - 0.5, bx1 + 0.9, py + 0.5, zd - 0.6, zd + 0.9)
    cxr = bx1 + 0.4
    beam('wood', (cxr, py, zd + 0.9), (cxr, py, zd + 5.2), 0.22)
    beam('wood', (cxr, py - 1.0, zd + 4.2), (cxr, py + 1.0, zd + 4.2), 0.18)
    beam('statue', (cxr - 0.16, py, zd + 2.7), (cxr - 0.16, py, zd + 4.05), 0.3)
    beam('statue', (cxr - 0.16, py - 0.85, zd + 4.12), (cxr - 0.16, py + 0.85, zd + 4.12), 0.12)
    K.blob('statue', cxr - 0.16, py, zd + 4.35, 0.17)
    return zd


def deer_footbridge():
    yb = -26.0
    wet = [xx * 0.25 for xx in range(-400, -240) if river(xx * 0.25, yb)[0] < HW]
    wa, wb = min(wet), max(wet)
    xa, xc = wa - 2.4, wb + 1.8
    zd = 2.65
    K.box('wood', xa, yb - 1.1, xc, yb + 1.1, zd - 0.22, zd)
    K.box('quay', xa - 1.2, yb - 1.4, wa + 0.4, yb + 1.4, -0.3, zd - 0.22)
    for k in range(1, 4):
        xx = wa + (wb - wa) * k / 4
        for yy in (yb - 0.85, yb + 0.85):
            K.box('wood', xx - 0.14, yy - 0.14, xx + 0.14, yy + 0.14, -0.6, zd - 0.22)
        K.box('wood', xx - 0.15, yb - 1.0, xx + 0.15, yb + 1.0, zd - 0.6, zd - 0.22)
    n = int((xc - xa) / 1.5)
    for yy in (yb - 1.02, yb + 1.02):
        for k in range(n + 1):
            xx = xa + (xc - xa) * k / n
            K.box('wood', xx - 0.07, yy - 0.07, xx + 0.07, yy + 0.07, zd, zd + 1.05)
        K.box('wood', xa, yy - 0.07, xc, yy + 0.07, zd + 0.95, zd + 1.07)
        K.box('wood', xa, yy - 0.04, xc, yy + 0.04, zd + 0.5, zd + 0.57)
    return xa, xc, yb, zd


def weir():
    co, i, d = RKD.find((-52.0, -72.0, 0.0))
    cx, cy = co[0], co[1]
    tx, ty = RT[i]
    nx, ny = ty, -tx
    a = (cx + nx * (HW + 0.8) + tx * 4.0, cy + ny * (HW + 0.8) + ty * 4.0)
    b = (cx - nx * (HW + 0.8) - tx * 4.0, cy - ny * (HW + 0.8) - ty * 4.0)
    f = Face(*a, *b)
    L = f.L
    dn = 1.0 if f.nx * tx + f.ny * ty > 0 else -1.0
    crest = [(s * dn, z) for s, z in ((-0.8, -1.0), (-0.8, 0.3), (0.6, 0.36), (3.4, -0.02), (3.4, -1.0))]
    for u0, u1 in ((0.0, 2.3), (4.7, L)):
        side(f, 'quay', u0, u1, crest)
    side(f, 'wood', 2.3, 4.7, [(s * dn, z) for s, z in ((-1.6, -0.6), (-1.6, 0.06), (4.6, -0.08), (4.6, -0.6))])
    for uu in (2.18, 4.82):
        side(f, 'wood', uu - 0.13, uu + 0.13, [(s * dn, z) for s, z in ((-1.7, -0.5), (-1.7, 0.72), (4.7, 0.42), (4.7, -0.5))])
    rr = random.Random(77)
    k = 0.0
    while k < L:
        if not (1.8 < k < 5.2):
            for s in (3.2, 3.9, 4.6):
                x, y = f.xy(k + rr.uniform(-0.3, 0.3), (s + rr.uniform(-0.3, 0.3)) * dn)
                K.blob('foam', x, y, 0.04, rr.uniform(0.4, 0.7), 0.35)
            x, y = f.xy(k, 1.6 * dn)
            K.blob('foam', x, y, 0.25, rr.uniform(0.25, 0.4), 0.3)
        k += 0.75
    for s in (4.8, 5.8):
        x, y = f.xy(3.5 + rr.uniform(-0.4, 0.4), s * dn)
        K.blob('foam', x, y, 0.03, 0.55, 0.3)
    return f, dn, tx, ty


def log(x0, y0, x1, y1, z, r):
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    m = Matrix.Translation(PL.p((x0 + x1) / 2, (y0 + y1) / 2, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    bmesh.ops.create_cone(K.bm('log'), cap_ends=True, segments=10, radius1=r * S, radius2=r * S, depth=L * S, matrix=m)


CANOE_MATS = ['canoeR', 'canoeY', 'canoeG', 'canoeB']
RAFTERS = []


def canoe(x, y, ang, colour, crew=2):
    m = Matrix.Translation(PL.p(x, y, -0.05)) @ Matrix.Rotation(ang, 4, 'Z')
    lathe(nm('ckCanoe'), ROLES[colour], [(0.0, 0.0), (0.3 * S, 0.6 * S), (0.45 * S, 2.3 * S), (0.3 * S, 4.0 * S), (0.0, 4.6 * S)], (0, 0, 0),
          segs=12, matrix=m @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0.0, 0.0, -2.3 * S)), sx=0.6, smooth=True)
    c, s_ = math.cos(ang), math.sin(ang)
    for k in range(crew):
        o = 0.0 if crew == 1 else (1.0 if k == 0 else -1.0)
        px, py = x + c * o, y + s_ * o
        person(nm('ckPaddler'), *PL.xy(px, py), ang, rng.choice(('red', 'yellow', 'blue', 'white')), scale=PS * 0.72, z=PL.p(0, 0, -0.35).z)
        side_ = 1.0 if k % 2 == 0 else -1.0
        beam('wood', (px - s_ * 0.9 * side_ + c * 0.3, py + c * 0.9 * side_ + s_ * 0.3, 0.15), (px + s_ * 0.5 * side_ - c * 0.2, py - c * 0.5 * side_ - s_ * 0.2, 1.3), 0.07)


def raft(x, y, ang):
    c, s_ = math.cos(ang), math.sin(ang)
    for k in range(7):
        o = (k - 3) * 0.52
        log(x - c * 3.8 - s_ * o, y - s_ * 3.8 + c * o, x + c * 3.8 - s_ * o, y + s_ * 3.8 + c * o, 0.12, 0.26)
    for o in (-2.6, 2.6):
        log(x + c * o - s_ * 1.9, y + s_ * o + c * 1.9, x + c * o + s_ * 1.9, y + s_ * o - c * 1.9, 0.42, 0.13)
    for o, v in ((-2.0, 0.6), (0.3, -0.5), (2.2, 0.4)):
        RAFTERS.append((x + c * o - s_ * v, y + s_ * o + c * v, 0.38))
    beam('wood', (x + c * 3.2, y + s_ * 3.2, 0.3), (x + c * 3.9 + s_ * 0.3, y + s_ * 3.9 - c * 0.3, 4.2), 0.1)


PS = PL.people_scale(1.5)
ZB = barber_bridge()
FOOTB = deer_footbridge()
WEIR = weir()
RCUM = cumlen(RIVER)
_co, _i, _d = RKD.find((-25.0, -86.0, 0.0))
raft(_co[0], _co[1], math.atan2(RT[_i][1], RT[_i][0]))
for _k, (_s, _off) in enumerate(((60.0, 2.5), (95.0, -3.0), (150.0, 3.0), (172.0, -2.0), (205.0, 2.0), (262.0, -3.0), (300.0, 2.5),
                                 (345.0, -2.0), (395.0, 2.0), (420.0, -2.5))):
    _x, _y = at_len(RIVER, RCUM, _s)
    _j = min(range(len(RIVER)), key=lambda q: (RIVER[q][0] - _x) ** 2 + (RIVER[q][1] - _y) ** 2)
    _tx, _ty = RT[_j]
    _x, _y = _x + _ty * _off, _y - _tx * _off
    if math.hypot(_x, _y) < REACH - 6.0 and not built(_x, _y, 2.0) and abs(_x - 21.0) > 4.0:
        canoe(_x, _y, math.atan2(_ty, _tx), CANOE_MATS[_k % 4], crew=1 if _k % 3 == 2 else 2)


# ------------------------------------------------------------------ the trees: grouped crowns on the castle rock's slopes
def slope_mask(x, y):
    X, Y = x / S, y / S
    if Y < 8.0:
        return -1.0
    d, town = river(X, Y)
    if town or d < HW + 1.5:
        return -1.0
    h = ground_m(X, Y)
    if -58.0 < X < 64.0 and Y < 48.0:             # under the castle's front only low down, so nothing hides its walls
        return min(h - 2.5, 15.0 - h, 4.0) / 4.0
    return min(h - 2.5, T0 - 1.2 - h, 4.0) / 4.0


TREES = wood(land, area=slope_mask, kind='mixed', size=0.04, density=1.1, cap=460, seed=5, gaps=0.2, edge=0.3,
             avoid=lambda x, y, r: built(x / S, y / S, r / S + 1.5))
print('TREES', len(TREES))


# ------------------------------------------------------------------ people
def scatter(n, fx, seed, pad=0.8, z=None):
    r = random.Random(seed)
    out = []
    for _ in range(n * 8):
        if len(out) >= n:
            break
        x, y = fx(r)
        if built(x, y, pad) or river(x, y)[0] < HW + 0.6:
            continue
        out.append((x, y, ground_m(x, y) if z is None else z))
    return out


SPOTS = []
SPOTS += [p for p in scatter(26, lambda r: (r.uniform(-20.0, 10.0), r.uniform(-42.5, -23.5)), 1) if math.hypot(p[0] - MCX, p[1] - MCY) > 6.6]
SPOTS += scatter(10, lambda r: (r.uniform(28.0, 80.0), r.uniform(-42.5, -39.5)), 2)
SPOTS += scatter(10, lambda r: (r.uniform(28.0, 86.0), r.uniform(-25.0, -22.0)), 3)
SPOTS += scatter(5, lambda r: (r.uniform(-50.0, 12.0), r.uniform(-9.0, -7.0)), 4)
_quay = bank_line(lambda x, y: (y < -40.0 and x < 14.0) or (x < -58.0 and -50.0 < y < 2.0), HW + 2.6)
SPOTS += scatter(14, lambda r: r.choice(_quay), 5)
_far = [(x - ty * (HW + 3.4), y + tx * (HW + 3.4)) for (x, y), (tx, ty) in zip(RIVER, RT)]
SPOTS += [p for p in scatter(10, lambda r: r.choice(_far), 6) if p[1] < 5.0 and math.hypot(p[0], p[1]) < REACH - 4.0]
SPOTS += scatter(7, lambda r: (r.uniform(11.0, 60.0), r.uniform(-80.0, -72.0)), 7)
SPOTS += scatter(7, lambda r: (r.uniform(11.0, 28.0), r.uniform(43.0, 52.5)), 8, z=T0)
SPOTS += scatter(4, lambda r: (r.uniform(-44.0, -34.0), r.uniform(50.0, 58.0)), 9, z=T0)
SPOTS += scatter(4, lambda r: (r.uniform(-26.0, -16.0), r.uniform(50.0, 58.0)), 10, z=T0)
SPOTS += scatter(4, lambda r: (r.uniform(62.0, 82.0), r.uniform(45.0, 49.0)), 11, z=T0)
SPOTS += scatter(5, lambda r: (r.uniform(-44.0, 25.0), r.uniform(28.0, 31.0)), 12)
SPOTS += [(random.Random(13 + k).uniform(BX0 + 1.0, BX1 - 1.0), random.Random(30 + k).uniform(BY0 + 1.2, BY1 - 1.2), 33.12) for k in range(5)]
SPOTS += [(TX0 + 5.1 * math.cos(CAMB + d), TY0 + 5.1 * math.sin(CAMB + d), T0 + 27.55) for d in (-1.1, -0.5, 0.2, 0.9)]
SPOTS += [(random.Random(40 + k).uniform(19.6, 22.4), random.Random(50 + k).uniform(4.0, 29.0), ZB) for k in range(5)]
SPOTS += [(random.Random(60 + k).uniform(FOOTB[0] + 1.0, FOOTB[1] - 1.0), FOOTB[2] + random.Random(70 + k).uniform(-0.6, 0.6), FOOTB[3]) for k in range(3)]
SPOTS += RAFTERS
K.people(SPOTS, PS, seed=11)
print('PEOPLE', len(SPOTS))

K.build(ROLES, name='ck')
R_TURN = Matrix.Rotation(TURN, 4, 'Z')
for ob in list(bpy.data.objects):
    if ob not in BEFORE and ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = R_TURN @ ob.matrix_world
render('cesky-krumlov')
