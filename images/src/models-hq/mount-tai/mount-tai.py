# Mount Tai in the high-quality look (hq.py, parts.py, scenery.py): Taishan, the holy mountain of the east
# in Shandong, China. A granite massif (scenery's mountain, no snow), pines on its lower slopes; up its face
# the stone stairway of the Eighteen Bends climbs between parapets, crowded with climbers, from a stone
# archway at its foot to the South Gate to Heaven, a red gate tower over an arched passage with a pavilion
# on top under a glazed roof; a last steep flight runs on to the Jade Emperor Temple on the summit, its red
# walls round a paved court, its halls under yellow glazed roofs whose eaves sweep up at the corners. The
# buildings drawn in metres; the mountain in tile units, its height cut down to fit.
# Run: blender -b --factory-startup -P mount-tai.py -- mount-tai-1024.png 1024 mount-tai.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import Matrix, noise as mnoise
import scenery as SC
import bmesh

setup(base=False)
S = 0.014
PW = Plan(S)                                      # the tile's own metres, for the stairs and the people
KW = Kit(PW)

land = Land(grass=('#6c9642', '#77a049'), earth='#7d6f58', cut='#6a5d4a')
mt = mountain(land, (0.05, 0.1), radius=1.08, height=0.8, seed=3, snowline=3.0, ribs=10,
              rock=('#857e72', '#978e81'), scree='#8c8d6e')       # ribbed granite, the gentler ledges grassed over

# ------------------------------------------------------------------ the summit, and the line of the stairway up the face toward the viewer
best = (-1.0, 0.0, 0.0)
for i in range(41):
    for j in range(41):
        x, y = -0.07 + 0.005 * i, 0.24 + 0.005 * j
        z = mt.field(x, y)[0]
        if z > best[0]:
            best = (z, x, y)
ZTOP, SX, SY = best
DX, DY = 0.1203, 0.9927                           # up the stairway
TH = math.atan2(-DX, DY)                          # the buildings' turn: their fronts face down the stairway
XL = (math.cos(TH), math.sin(TH))                 # their local x, across the stairway


def P(t):
    """A point t down the stairway's line from the summit."""
    return SX - DX * t, SY - DY * t


def loc(x, y, cx, cy):
    """(x, y) in a building's own metres about (cx, cy)."""
    dx, dy = (x - cx) / S, (y - cy) / S
    return dx * XL[0] + dy * XL[1], dx * DX + dy * DY


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy), t


W = 4.4 * S                                       # the stairway's corridor, parapets included, half across
FALL = 0.03
FALL_T = 0.12                                     # the terraces ease into the mountain past their retaining walls


class Site:
    """The temple terraces levelled into the mountain, and the stairway's cut up its face."""
    order = 1

    def __init__(self, land):
        self.stone = land.mat(material('taStairBed', '#9d978b', 0.9, vary='#8f897d', vary_scale=1.0 / (2.0 * S)))
        self.paving = land.mat(material('taPaving', '#b9b2a4', 0.9, vary='#aaa395', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.8 * S)))
        self.flights, self.terraces = [], []

    def rect(self, x, y, t):
        cx, cy, hx, hy, zt = t
        u, v = loc(x, y, cx, cy)
        return max(abs(u) - hx, abs(v) - hy) * S

    def shape(self, x, y, z):
        for t in self.terraces:                   # level inside; outside, a step at the wall, then easing back
            dd = self.rect(x, y, t)
            if dd < FALL_T:
                z += (t[4] - z) * (1.0 if dd <= 0.0 else 0.4 * (1.0 - sst(0.0, FALL_T, dd)))
        for ax, ay, bx, by, za, zb in self.flights:          # the stairway's cut last, so its steps are never buried
            d, s = seg_d(x, y, ax, ay, bx, by)
            if d < W + FALL:
                w = 1.0 - sst(W, W + FALL, d)
                z += (za + (zb - za) * s - z) * w
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        for t in self.terraces:
            if self.rect(x, y, t) < 0.0:
                return self.paving
        for ax, ay, bx, by, za, zb in self.flights:
            if seg_d(x, y, ax, ay, bx, by)[0] < W:
                return self.stone
        return None

    def clear(self, x, y, r):
        if any(self.rect(x, y, t) < 0.03 + r for t in self.terraces):
            return False
        return all(seg_d(x, y, ax, ay, bx, by)[0] > W + FALL + r for ax, ay, bx, by, za, zb in self.flights)

    def dress(self):
        pass


site = land.add(Site(land))


def raw(x, y):
    return land.z_upto(site, x, y)


T_SUM, T_GATE, T_FOOT = -0.02, 0.5, 1.42
C1, C2, F = P(T_SUM), P(T_GATE), P(T_FOOT)
Z2 = sum(raw(*P(T_GATE + dt)) for dt in (-0.06, -0.03, 0.0, 0.03, 0.06)) / 5.0
ZF = raw(*F)
HX1, HY1, HX2, HY2 = 17.0, 14.0, 12.0, 8.5


def level(c, hx, hy):
    """A terrace's height: the middle of the ground under it, so it is cut in as much as built up."""
    zs = sorted(raw(c[0] + (u * XL[0] + v * DX) * S, c[1] + (u * XL[1] + v * DY) * S) for u in (-hx, -hx / 2, 0.0, hx / 2, hx) for v in (-hy, -hy / 2, 0.0, hy / 2, hy))
    return zs[len(zs) // 2]


Z1 = max(level(C1, HX1, HY1), ZTOP - 0.06) - 0.02   # the summit's top cut off; its walls carry the rest
site.terraces = [(*C1, HX1, HY1, Z1), (*C2, HX2, HY2, Z2)]
LOW = (F, P(T_GATE + HY2 * S * 0.9), ZF, Z2)      # the Eighteen Bends: foot to the gate's terrace
HIGH = (P(T_GATE - HY2 * S * 0.9), P(T_SUM + HY1 * S * 0.9), Z2, Z1)   # the last flight: gate to summit
site.flights = [(*a, *b, za, zb) for a, b, za, zb in (LOW, HIGH)]
print('SUMMIT', round(ZTOP, 3), round(SX, 3), round(SY, 3), 'TERRACE Z', round(Z1, 3), 'GATE Z', round(Z2, 3), 'FOOT Z', round(ZF, 3))

land.build(rings=320, segs=1000)

# ------------------------------------------------------------------ materials
RED = cavity(material('taRed', '#a63a2b', 0.85, vary='#963326', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.2 * S)), 0.02, 0.5)
STONE = cavity(material('taStone', '#a7a196', 0.9, vary='#958f84', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)
GLAZE = material('taGlaze', '#d6a237', 0.4, vary='#c08d2c', vary_scale=1.0 / (2.0 * S), bump=0.35, bump_scale=1.0 / (0.25 * S))
GREYTILE = material('taGreyTile', '#6d6f6c', 0.6, vary='#5f615e', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.25 * S))
SHADE = material('taShade', '#2c2724', 0.95)
LATTICE = material('taLattice', '#5b3024', 0.8)
PLAQUE = material('taPlaque', '#2b3f66', 0.5)
GILT = material('taGilt', '#c9a045', 0.35, metallic=0.6)


def cn_roof(pl, name, mat, cx, cy, z0, A, B, h, lift, along='x', n=12, m=9):
    """A hipped roof, A by B metres half-size at the eaves (A along `along`), its slopes concave and its
    eaves sweeping up at the four corners, a ridge beam on top."""
    bm = bmesh.new()
    rings = []
    for j in range(m + 1):
        t = j / m
        a, b = A - 0.9 * B * t, B - 0.9 * B * t
        zt = z0 + h * t ** 1.7
        ring = []
        for side in range(4):
            for i in range(n):
                f = i / n
                if side == 0:
                    px, py, L = -a + 2 * a * f, -b, 2 * a
                elif side == 1:
                    px, py, L = a, -b + 2 * b * f, 2 * b
                elif side == 2:
                    px, py, L = a - 2 * a * f, b, 2 * a
                else:
                    px, py, L = -a, b - 2 * b * f, 2 * b
                g = max(0.0, 1.0 - min(f, 1.0 - f) * L / (0.5 * B))
                up = lift * (1.0 - t) ** 2 * g * g
                if along == 'y':
                    px, py = py, px
                ring.append(bm.verts.new(pl.p(cx + px, cy + py, zt + up)))
        rings.append(ring)
    Pn = 4 * n
    slopes = []
    for j in range(m):
        for i in range(Pn):
            slopes.append(bm.faces.new((rings[j][i], rings[j][(i + 1) % Pn], rings[j + 1][(i + 1) % Pn], rings[j + 1][i])))
    bm.faces.new(rings[m])
    under = [bm.verts.new(v.co - Vector((0.0, 0.0, 0.45 * S))) for v in rings[0]]
    for i in range(Pn):
        bm.faces.new((rings[0][(i + 1) % Pn], rings[0][i], under[i], under[(i + 1) % Pn]))
    bm.faces.new(list(reversed(under)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in slopes:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    bpy.context.collection.objects.link(bpy.data.objects.new(name, me))
    ra = A - 0.9 * B
    zr = z0 + h
    if along == 'y':
        return ('ridge', cx - 0.3, cy - ra - 0.2, cx + 0.3, cy + ra + 0.2, zr - 0.2, zr + 0.55)
    return ('ridge', cx - ra - 0.2, cy - 0.3, cx + ra + 0.2, cy + 0.3, zr - 0.2, zr + 0.55)


def group(build, cx, cy, z):
    """Builds a group in its own metres, then turns it to face down the stairway and sets it at (cx, cy, z)."""
    before = set(bpy.data.objects)
    build(Kit(Plan(S)))
    mw = Matrix.Translation((cx, cy, z)) @ Matrix.Rotation(TH, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


MATS = {'red': RED, 'stone': STONE, 'glaze': GLAZE, 'grey': GREYTILE, 'shade': SHADE, 'dark': SHADE, 'lattice': LATTICE,
        'plaque': PLAQUE, 'gilt': GILT, 'trim': STONE, 'glass': SHADE,
        'retain': ashlar('taAshlar', '#a7a196', '#837e74', '#b4aea2', 1.4, 0.7, S)}


def hall(K, name, x0, y0, x1, y1, z0, h, roof_mat, over, rise, lift, doors=3, base=1.0):
    """A hall on its stone platform: red walls, lattice doors across its front, a sweeping glazed roof."""
    K.box('stone', x0 - 1.2, y0 - 1.2, x1 + 1.2, y1 + 1.2, z0 - 3.0, z0 + base)
    K.box('red', x0, y0, x1, y1, z0 + base - 0.1, z0 + base + h)
    w = (x1 - x0) / doors
    for k in range(doors):
        K.opening('lattice', x0 + w * (k + 0.5), y0, z0 + base, w * 0.62, h * 0.62, 0.0, -1.0, 'rect', 0.3)
    along = 'x' if x1 - x0 >= y1 - y0 else 'y'
    A, B = (max(x1 - x0, y1 - y0) / 2 + over, min(x1 - x0, y1 - y0) / 2 + over)
    r = cn_roof(K.pl, name, roof_mat, (x0 + x1) / 2, (y0 + y1) / 2, z0 + base + h - 0.2, A, B, rise, lift, along=along)
    K.box('gilt' if roof_mat is GLAZE else 'grey', *r[1:])


# ------------------------------------------------------------------ the Jade Emperor Temple on the summit
def temple(K):
    zd = -6.0                                     # the walls run down into the terrace's edge
    for x0, y0, x1, y1 in ((-15.5, -12.5, -4.6, -11.5), (4.6, -12.5, 15.5, -11.5), (-15.5, 11.5, 15.5, 12.5), (-15.5, -12.5, -14.5, 12.5), (14.5, -12.5, 15.5, 12.5)):
        K.box('red', x0, y0, x1, y1, zd, 4.0)
        if x1 - x0 > y1 - y0:
            K.prism_x('glaze', x0 - 0.3, x1 + 0.3, [((y0 + y1) / 2 - 1.0, 3.9), ((y0 + y1) / 2 + 1.0, 3.9), ((y0 + y1) / 2, 4.8)])
        else:
            K.prism_y('glaze', y0 - 0.3, y1 + 0.3, [((x0 + x1) / 2 - 1.0, 3.9), ((x0 + x1) / 2 + 1.0, 3.9), ((x0 + x1) / 2, 4.8)])
    hall(K, 'taGateHall', -4.6, -13.5, 4.6, -10.5, 0.0, 4.6, GLAZE, 1.6, 2.6, 0.7, doors=1, base=0.6)
    K.opening('shade', 0.0, -13.5, 0.6, 2.4, 3.2, 0.0, -1.0, 'round', 0.32)
    hall(K, 'taMainHall', -8.5, 2.5, 8.5, 9.5, 0.0, 6.2, GLAZE, 2.2, 4.2, 1.1, doors=5, base=1.4)
    K.box('stone', -3.0, -0.5, 3.0, 1.3, -0.5, 0.7)                     # steps up to the main hall's platform
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * 9.0, s * 13.5))
        hall(K, f'taSideHall{int(s)}', x0, -8.5, x1, -0.5, 0.0, 4.0, GLAZE, 1.4, 2.6, 0.6, doors=2, base=0.7)
    K.box('dark', -0.8, -4.8, 0.8, -3.2, 0.0, 1.6)                      # the incense burner
    K.build(MATS, 'taTemple')


# ------------------------------------------------------------------ the South Gate to Heaven
def gate(K):
    K.box('red', -9.0, -5.0, 9.0, 5.0, -6.0, 8.0)
    K.plinth('stone', [(-9.0, -5.0), (9.0, -5.0), (9.0, 5.0), (-9.0, 5.0)], h=1.0, out=0.3)
    K.cornice('stone', [(-9.0, -5.0), (9.0, -5.0), (9.0, 5.0), (-9.0, 5.0)], 8.0, out=0.5, h=0.6)
    for ny in (-1.0, 1.0):
        K.opening('shade', 0.0, ny * 5.0, 0.0, 3.8, 5.6, 0.0, ny, 'round', 0.32)
        K.relief('stone', 0.0, ny * 5.0, 0.0, ny, -0.1, 0.18, K.arch_band(4.6, 6.0, 3.8, 5.6, 'round'))
    K.relief('plaque', 0.0, -5.0, 0.0, -1.0, -0.1, 0.25, [(-1.8, 6.2), (1.8, 6.2), (1.8, 7.5), (-1.8, 7.5)])
    for x0, y0, x1, y1 in ((-9.0, -5.0, 9.0, -4.4), (-9.0, 4.4, 9.0, 5.0), (-9.0, -5.0, -8.4, 5.0), (8.4, -5.0, 9.0, 5.0)):
        K.box('stone', x0, y0, x1, y1, 8.5, 9.4)                        # the parapet round the top
    hall(K, 'taGatePavilion', -6.2, -3.4, 6.2, 3.4, 8.5, 4.4, GLAZE, 1.9, 3.8, 1.0, doors=3, base=0.3)
    K.build(MATS, 'taGate')


# ------------------------------------------------------------------ the stone archway at the stairway's foot
def archway(K):
    for x in (-4.6, -1.6, 1.6, 4.6):
        K.box('stone', x - 0.45, -0.45, x + 0.45, 0.45, -3.0, 5.6 if abs(x) > 3 else 6.6)
    K.box('stone', -5.4, -0.5, 5.4, 0.5, 4.6, 5.4)
    for x0, x1, z, A in ((-1.6, 1.6, 6.6, 2.6), (-4.6, -1.6, 5.6, 2.1), (1.6, 4.6, 5.6, 2.1)):
        r = cn_roof(K.pl, f'taArchRoof{x0}', GREYTILE, (x0 + x1) / 2, 0.0, z, A, 1.0, 0.9, 0.35)
        K.box('grey', *r[1:])
    K.build(MATS, 'taArch')


group(temple, C1[0], C1[1], Z1)
group(gate, C2[0], C2[1], Z2)
group(archway, *P(T_FOOT + 0.025), ZF)          # on the level ground just below the first step

# ------------------------------------------------------------------ the stairway's steps and parapets, and its climbers
spots = []
rng = random.Random(216059)
for (ax, ay), (bx, by), za, zb in (LOW, HIGH):
    L = math.hypot(bx - ax, by - ay)
    n = max(6, int(round((zb - za) / 0.011)))
    run = L / n
    for i in range(n):
        s0 = i / n
        cx, cy = ax + (bx - ax) * (s0 + 0.5 / n), ay + (by - ay) * (s0 + 0.5 / n)
        zlo = za + (zb - za) * s0 - 0.012
        ztr = za + (zb - za) * (i + 1) / n
        KW.turned_box('stone', cx / S, cy / S, 6.5, run / S + 0.03, zlo / S, ztr / S, TH)
        for sd in (-1.0, 1.0):
            px, py = cx + XL[0] * sd * 3.55 * S, cy + XL[1] * sd * 3.55 * S
            KW.turned_box('stone', px / S, py / S, 0.6, run / S + 0.03, zlo / S, ztr / S + 1.0, TH)
        if i % 3 == 1 and rng.random() < 0.8:
            off = rng.uniform(-2.4, 2.4)
            spots.append(((cx + XL[0] * off * S) / S, (cy + XL[1] * off * S) / S, ztr / S))
for t, off in ((T_GATE + 0.075, -5.0), (T_GATE + 0.08, 4.5), (T_GATE + 0.07, 8.0), (T_SUM + 0.09, -3.0), (T_SUM + 0.1, 5.0), (T_SUM - 0.02, -6.0), (T_SUM + 0.02, 4.0)):
    x, y = P(t)
    x, y = x + XL[0] * off * S, y + XL[1] * off * S
    spots.append((x / S, y / S, land.z(x, y) / S))
KW.people(spots, PW.people_scale(1.5), seed=216059)

# the terraces' retaining walls of granite blocks, open where the stairway comes through
for (cx, cy, hx, hy, zt), gaps in ((site.terraces[0], (-1.0,)), (site.terraces[1], (-1.0, 1.0))):
    for side in range(4):
        n = int(2 * (hx if side % 2 == 0 else hy) / 2.0)
        for i in range(n):
            f = (i + 0.5) / n
            if side % 2 == 0:
                sv = -1.0 if side == 0 else 1.0
                u, v, wl, wd = -hx + 2 * hx * f, sv * hy, 2 * hx / n + 0.05, 0.9
                if sv in gaps and abs(u) < 4.4:
                    continue
                ou, ov = u, v + sv * 0.9
            else:
                su = 1.0 if side == 1 else -1.0
                u, v, wl, wd = su * hx, -hy + 2 * hy * f, 0.9, 2 * hy / n + 0.05
                ou, ov = u + su * 0.9, v
            x = cx + (u * XL[0] + v * DX) * S
            y = cy + (u * XL[1] + v * DY) * S
            zo = land.z(cx + (ou * XL[0] + ov * DX) * S, cy + (ou * XL[1] + ov * DY) * S)
            KW.turned_box('retain', x / S, y / S, wl, wd, min(zt, zo) / S - 1.0, max(zt, zo) / S + 0.9, TH)

# granite boulders strewn on the upper slopes, scenery's own blocks
BV, BF = [], []
rng = random.Random(3)
stones = 0
for _ in range(900):
    if stones >= 70:
        break
    x, y = rng.uniform(-1.1, 1.2), rng.uniform(-0.9, 1.2)
    r = rng.uniform(0.01, 0.026)
    rel = mt.field(x, y)[0] / 0.8
    if not 0.3 < rel < 0.9 or not site.clear(x, y, r) or math.hypot(x, y) + r > RIM_IN - 0.05:
        continue
    SC._block(BV, BF, x, y, land.ground(x, y, 0.6 * r), r, rng)
    stones += 1
print('BOULDERS', stones)
SC._mesh('taBoulders', BV, BF, [scenery_rock('taBoulderRock', '#8f887c', scale=0.05, bump=0.6, ao=0.012)], smooth=False)
KW.build(MATS, 'taStair')

# ------------------------------------------------------------------ pines on the lower slopes, grass between
PINES = ('#2f5a2c', '#3b6a33', '#284d27')
def pine_mask(x, y):
    """Tai's umbrella pines: a forest round the foot, then big separate clumps up the slopes, bare rock between."""
    clump = (mnoise.noise(Vector((x * 3.2, y * 3.2, 4.4))) - 0.12) * 7.0
    foot = (0.12 - mt.field(x, y)[0] / 0.8) * 10.0
    return max(clump, foot)


wood(land, pine_mask, kind='broadleaf', size=0.055, density=2.2, cap=450, seed=8, colours=PINES, gaps=0.1, edge=0.0)
grass_drifts(land, None, size=0.022, cap=120, seed=12)

render('mount-tai')
