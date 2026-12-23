# The Fouta Djallon highlands in the high-quality look (hq.py, scenery.py, parts.py): the edge of Guinea's
# sandstone plateau running across the tile, sheer red cliffs of beds that thicken, thin and pinch out,
# buttresses and gullies, talus and fallen blocks at the foot, the green grassland running out to the
# brink, and at each end the escarpment losing height into slopes inside the tile. Into a bay of it a
# brook winds across the plateau and leaps from a notch in the brink as a waterfall (like the Ditinn or
# Kambadaga falls), thin streaks and veils with the dark rock between, into a plunge pool, spray and foam
# at the foot; from the pool a stream meanders away down the green valley with its bars, cut banks and
# sedges. Below the cliff the gallery woods either side of the pool and wooded savanna in clumps and
# glades down the valley; on the plateau gallery trees along the brook and a few groves. In front a Fula
# village: round mud huts under thick bell-shaped thatch with bound topknots, a woven fence round the
# swept yard, mango trees spreading dark crowns behind, and a smaller compound nearer the stream; zebu,
# white and brown, grazing by the stream and out in front with their herders; tussock grass in drifts;
# the plateau rounding down in grass to the rim behind and at the ends. One tile unit is
# 33 m; the cliff is drawn some 17 m high, far below the real drop; the zebu a third larger than life.
# Run: blender -b --factory-startup -P fouta-djallon.py -- fouta-djallon-1024.png 1024 fouta-djallon.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *
from parts import *
from mathutils import Quaternion
from mathutils.kdtree import KDTree

setup(base=False)
rng = random.Random(850245)
S = 0.03                                          # tile units a metre
PL = Plan(S, origin=(0.0, 0.0))
K = Kit(PL)
LEVEL = -0.025                                    # the pool's and the stream's water, tile units above G
WATER = '#4c8579'


def water_mat(name):
    return material(name, WATER, 0.1, vary='#57968a', vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)


def polyline(pts, ds=0.01):
    """Points every ds along a polyline."""
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / ds))
        out += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
    return out + [pts[-1]]


class Brook:
    """The brook across the plateau to the brink: a shallow winding groove, laid before the cliff so the
    brink is notched where it comes over; its water a ribbon along it."""
    order = -1

    def __init__(self, land, pts):
        self.land, self.P = land, polyline(pts, 0.006)
        self.kd = KDTree(len(self.P))
        for n, (x, y) in enumerate(self.P):
            self.kd.insert((x, y, 0.0), n)
        self.kd.balance()
        self.i_bed = land.mat(material('fjBrookBed', '#5f5640', 0.9, vary='#51493a', vary_scale=30.0))

    def dist(self, x, y):
        return self.kd.find((x, y, 0.0))[2]

    def shape(self, x, y, z):
        return z - 0.032 * (1.0 - sst(0.014, 0.055, self.dist(x, y))) * (1.0 - sst(1.12, 1.26, math.hypot(x, y)))

    def pick(self, z, nzv, x, y):
        if self.dist(x, y) < 0.03 and math.hypot(x, y) < 1.2:
            return self.i_bed
        return None

    def clear(self, x, y, r):
        return self.dist(x, y) > 0.06 + r

    def dress(self):
        """The water: a ribbon a little above the groove's floor, its edges under the banks, from where it
        rises at the back to the lip."""
        V, F = [], []
        pts = [p for p in self.P[: LIP_N + 1] if math.hypot(*p) < 1.17]
        for n, (x, y) in enumerate(pts):
            (ax, ay), (bx, by) = pts[max(0, n - 1)], pts[min(len(pts) - 1, n + 1)]
            ln = math.hypot(bx - ax, by - ay)
            nx, ny = -(by - ay) / ln, (bx - ax) / ln
            z = G + self.land.z(x, y) + 0.011
            V += [(x - nx * 0.034, y - ny * 0.034, z), (x + nx * 0.034, y + ny * 0.034, z)]
            if n:
                F.append((2 * n - 2, 2 * n - 1, 2 * n + 1, 2 * n))
        me = bpy.data.meshes.new('fjBrook')
        me.from_pydata(V, [], F)
        me.materials.append(water_mat('fjBrookWater'))
        bpy.context.collection.objects.link(bpy.data.objects.new('fjBrook', me))


class Pool:
    """The plunge pool under the falls: a basin dug below the water's level, its shore wobbling, the
    water a sheet over it."""
    order = 2

    def __init__(self, land, c, rx, ry):
        self.c, self.rx, self.ry = c, rx, ry
        self.i_bed = land.mat(material('fjPoolBed', '#57503f', 0.9, vary='#4a4436', vary_scale=30.0))

    def q(self, x, y):
        a = math.atan2(y - self.c[1], x - self.c[0])
        return math.hypot((x - self.c[0]) / self.rx, (y - self.c[1]) / self.ry) * (1.0 + 0.08 * math.sin(3.0 * a + 1.0) + 0.05 * math.sin(5.0 * a))

    def shape(self, x, y, z):
        q = self.q(x, y)
        if q > 1.7:
            return z
        if q < 1.0:
            dug = min(z, LEVEL - 0.032 * (1.0 - q * q))
        else:
            dug = min(z, LEVEL + (z - LEVEL) * sst(1.0, 1.7, q))
        return z + (dug - z) * (1.0 - sst(0.05, 0.13, z))      # the cliff's foot and its talus stay whole

    def pick(self, z, nzv, x, y):
        if self.q(x, y) < 1.05 and z < LEVEL + 0.001:
            return self.i_bed
        return None

    def clear(self, x, y, r):
        return self.q(x, y) > 1.35 + r / self.ry

    def dress(self):
        V = [(self.c[0], self.c[1], G + LEVEL)]
        for i in range(1, 25):
            for j in range(64):
                a = 2.0 * math.pi * j / 64
                V.append((self.c[0] + 1.2 * self.rx * i / 24 * math.cos(a), self.c[1] + 1.2 * self.ry * i / 24 * math.sin(a), G + LEVEL))
        F = [(0, 1 + j, 1 + (j + 1) % 64) for j in range(64)]
        for i in range(23):
            F += [(1 + 64 * i + j, 1 + 64 * (i + 1) + j, 1 + 64 * (i + 1) + (j + 1) % 64, 1 + 64 * i + (j + 1) % 64) for j in range(64)]
        me = bpy.data.meshes.new('fjPool')
        me.from_pydata(V, [], F)
        me.materials.append(water_mat('fjPoolWater'))
        bpy.context.collection.objects.link(bpy.data.objects.new('fjPool', me))


class Shoulder:
    """The plateau rounding down to the rim over a wider band than the cliff gives it, so its fall to the
    edge stays a grass slope, never a bare earth face; the stream's bed below 0 is left alone."""
    order = 0.5

    def shape(self, x, y, z):
        return z - max(0.0, z) * sst(0.7, PLINTH_R - 0.04, math.hypot(x, y))

    def pick(self, z, nzv, x, y):
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        return None


class Yard:
    """The Fula compound's swept earth inside its fence, its edge wandering."""
    order = 3

    def __init__(self, land, c, r):
        self.c, self.r = c, r
        self.i_yard = land.mat(material('fjYard', '#a5835b', 0.95, vary='#987656', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def q(self, x, y):
        a = math.atan2(y - self.c[1], x - self.c[0])
        return math.hypot(x - self.c[0], y - self.c[1]) / (self.r * (1.0 + 0.06 * math.sin(4.0 * a + 0.5) + 0.04 * math.sin(7.0 * a)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if self.q(x, y) < 0.86:
            return self.i_yard
        return None

    def clear(self, x, y, r):
        return self.q(x, y) > 1.1 + r / self.r

    def dress(self):
        return None


# ------------------------------------------------------------------ the ground: the brook, the escarpment, the stream, the pool, the yard
land = Land(grass=('#7b9844', '#86a14b'), earth='#875c3d', cut='#6a4a33')
brook = land.add(Brook(land, [(0.44, 1.3), (0.3, 1.02), (0.1, 0.8), (0.16, 0.55), (0.06, 0.34), (0.05, 0.1)]))
cl = cliff(land, [(-1.32, -0.14), (-0.78, -0.2), (-0.36, -0.03), (0.05, 0.12), (0.42, -0.02), (0.86, -0.17), (1.32, -0.08)], height=0.5, seed=11,
           colours=('#a0573a', '#b26b47', '#8c4b32', '#a96241'), talus='#8b5d43', fade=0.28, back=None)
LIP_N = 0
for n, (x, y) in enumerate(brook.P):
    k, d, _ = cl.frame(x, y)
    if d >= cl.bk[k] + 0.006:
        LIP_N = n
LIP = (brook.P[LIP_N][0], brook.P[LIP_N][1], land.z(*brook.P[LIP_N]) + 0.011)
KL, _, _ = cl.frame(LIP[0], LIP[1])
OUTX, OUTY = -cl.F[KL][2], -cl.F[KL][3]           # out from the face, towards the valley
V0 = 4.4                                          # metres a second over the lip
T_LAND = math.sqrt(2.0 * (LIP[2] - LEVEL) / S / 9.8)
THROW = V0 * T_LAND * S
IMPACT = (LIP[0] + OUTX * THROW, LIP[1] + OUTY * THROW)
POOL_C = (IMPACT[0] + OUTX * 0.035, IMPACT[1] + OUTY * 0.035)
river = meander_river(land, [POOL_C, (0.3, -0.42), (0.5, -0.85), (0.62, -1.2), (0.75, -1.7)], width=0.075, seed=6, bar='pebble', reeds=110, colour=WATER)
land.add(Shoulder())
land.add(Pool(land, POOL_C, 0.15, 0.1))
VC = (-0.6, -0.72)                                # the village, in tile units
VC2 = (-0.06, -1.06)                              # the smaller compound by the stream
land.add(Yard(land, VC, 9.6 * S))
land.add(Yard(land, VC2, 7.4 * S))
land.build()


def gz(xm, ym):
    """The ground's height in metres at a point in metres."""
    return land.z(xm * S, ym * S) / S


# ------------------------------------------------------------------ the waterfall: streaks and veils leaping clear, broken, the rock between; spray and foam
fall = bmesh.new()
tx, ty = -OUTY, OUTX                              # across the fall
ZTOP, ZBOT = LIP[2] / S, LEVEL / S - 0.1
for dx in (-3.1, -2.3, -1.5, -0.7, 0.1, 0.9, 1.7, 2.5, 3.2):
    w0, ph = rng.uniform(0.32, 0.55), rng.uniform(0.0, 6.283)
    cuts = sorted(rng.uniform(ZBOT + 2.0, ZTOP - 2.0) for _ in range(rng.choice((0, 1, 1, 2))))
    spans, z = [], ZTOP - rng.uniform(0.0, 0.3)  # each streak falls whole but for a break or two
    for c in cuts:
        spans.append((z, c + 0.5))
        z = c - rng.uniform(0.4, 0.9)
    spans.append((z, ZBOT))
    for z, zb in spans:
        nq = int((z - zb) / 0.4) + 1
        row = []
        for q in range(nq + 1):
            zz = z - (z - zb) * q / nq
            out = V0 * math.sqrt(2.0 * max(0.0, ZTOP - zz) / 9.8)
            spread = 1.0 + 0.4 * (ZTOP - zz) / (ZTOP - ZBOT)
            u = dx * spread + 0.2 * math.sin(zz * 0.5 + ph)
            w = w0 * spread * (0.75 + 0.25 * math.sin(zz * 0.9 + ph))
            cx, cy = LIP[0] / S + OUTX * out + tx * u, LIP[1] / S + OUTY * out + ty * u
            row.append((fall.verts.new(PL.p(cx - tx * w, cy - ty * w, zz)), fall.verts.new(PL.p(cx + tx * w, cy + ty * w, zz))))
        for (a0, a1), (b0, b1) in zip(row, row[1:]):
            fall.faces.new((a0, a1, b1, b0))
finish('fjFall', fall, material('fjFallWater', '#f2f6f5', 0.3, emission=('#eef3f2', 0.3)), smooth_sides=False)
SPRAY = []
for _ in range(22):                                 # spray along the foot of the falls
    u, v = rng.uniform(-0.13, 0.13), rng.uniform(-0.03, 0.03)
    SPRAY.append(((IMPACT[0] + tx * u + OUTX * v, IMPACT[1] + ty * u + OUTY * v, G + LEVEL + rng.uniform(0.006, 0.04)), rng.uniform(0.014, 0.028), 0.8))
for _ in range(36):                                 # foam spreading on the pool
    u, v = rng.uniform(-0.16, 0.16), rng.uniform(-0.02, 0.09)
    SPRAY.append(((IMPACT[0] + tx * u + OUTX * v, IMPACT[1] + ty * u + OUTY * v, G + LEVEL), rng.uniform(0.01, 0.02), 0.25))
blob_cloud('fjSpray', material('fjFoam', '#f1f4f2', 0.6, emission=('#f1f4f2', 0.2)), SPRAY, subdivisions=3)

# ------------------------------------------------------------------ the Fula village: round mud huts under thick bell-shaped thatch, the woven fence
MATS_K = {'mud': material('fjMud', '#b27a4a', 0.95, vary='#a06c42', vary_scale=60, bump=0.5, bump_scale=600),
          'door': material('fjDoor', '#3a2c22', 0.9), 'fence': material('fjFence', '#8f7048', 0.95, vary='#7d6240', vary_scale=200, bump=0.6, bump_scale=900),
          'post': material('fjPost', '#5e4632', 0.9), 'pot': material('fjPot', '#8a4f32', 0.8), 'cloth': material('fjCloth', '#d4a23a', 0.8)}
roofs = bmesh.new()


def hut(cx, cy, r, wall_h, roof_h, door_a):
    """A round hut: mud walls, a dark doorway, and over them a thick thatch roof swelling out like a bell
    from a ragged, heavy eave low over the wall to a blunt top with a bound topknot."""
    z0 = gz(cx, cy) - 0.15
    K.solid('mud', [(cx + r * math.cos(2.0 * math.pi * k / 28), cy + r * math.sin(2.0 * math.pi * k / 28)) for k in range(28)], z0, z0 + wall_h + 0.6)
    K.opening('door', cx + r * math.cos(door_a), cy + r * math.sin(door_a), z0 + 0.15, 0.8, 1.6, math.cos(door_a), math.sin(door_a), 'round', 0.15)
    R0, ze = r + 0.6, z0 + wall_h + 0.3
    prof = [(0.6 * R0, ze + 0.4), (R0, ze), (1.01 * R0, ze + 0.22), (0.88 * R0, ze + 0.3 * roof_h), (0.66 * R0, ze + 0.58 * roof_h),
            (0.4 * R0, ze + 0.82 * roof_h), (0.16 * R0, ze + 0.96 * roof_h), (0.07 * R0, ze + roof_h), (0.09 * R0, ze + roof_h + 0.08), (0.03 * R0, ze + roof_h + 0.55)]
    nt = 40
    rings = []
    for m, (pr, pz) in enumerate(prof):
        eave = m in (1, 2)
        ring_ = []
        for k in range(nt):
            a = 2.0 * math.pi * k / nt
            rr = pr * (1.0 + 0.04 * math.sin(a * 7.0 + cx) + 0.025 * math.sin(a * 13.0 + cy)) if eave else pr
            zz = pz - 0.1 * math.sin(a * 5.0 + cx) if eave else pz
            ring_.append(roofs.verts.new(PL.p(cx + rr * math.cos(a), cy + rr * math.sin(a), zz)))
        rings.append(ring_)
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(nt):
            roofs.faces.new((a_[k], a_[(k + 1) % nt], b_[(k + 1) % nt], b_[k]))
    roofs.faces.new(list(reversed(rings[0])))
    roofs.faces.new(rings[-1])
    land.occupy(cx * S, cy * S, (r + 0.6) * S)


def compound(c, huts, fence_r, pots):
    """A Fula compound in metres round c: its huts on a ring facing the middle, the woven fence with a
    gate towards the pool, pots in the yard."""
    cx, cy = c[0] / S, c[1] / S
    for a, d, r, wall_h, roof_h in huts:
        hx, hy = cx + d * math.cos(math.radians(a)), cy + d * math.sin(math.radians(a))
        hut(hx, hy, r, wall_h, roof_h, math.atan2(cy - hy, cx - hx))
    gate = math.atan2(POOL_C[1] / S - cy, POOL_C[0] / S - cx)
    nf = int(2.0 * math.pi * fence_r / 0.8)
    for k in range(nf):
        a = 2.0 * math.pi * k / nf
        if abs((a - gate + math.pi) % (2.0 * math.pi) - math.pi) < 1.1 / fence_r:
            continue
        fx, fy = cx + fence_r * math.cos(a) * (1.0 + 0.04 * math.sin(3.0 * a)), cy + fence_r * math.sin(a) * (1.0 + 0.04 * math.sin(3.0 * a))
        zf = gz(fx, fy)
        K.turned_box('fence', fx, fy, 0.85, 0.12, zf - 0.15, zf + 1.0 + 0.1 * math.sin(k * 1.7), a + 0.5 * math.pi)
        if k % 3 == 0:
            K.box('post', fx - 0.08, fy - 0.08, fx + 0.08, fy + 0.08, zf - 0.15, zf + 1.25)
    for _ in range(pots):                           # pots in the yard
        a, d = rng.uniform(0.0, 6.283), rng.uniform(0.5, 2.4)
        px, py = cx + d * math.cos(a), cy + d * math.sin(a)
        K.blob('pot', px, py, gz(px, py) + 0.25, 0.3, 0.9)


compound(VC, ((70.0, 5.6, 2.6, 2.1, 4.2), (125.0, 5.4, 2.2, 1.9, 3.7), (175.0, 5.8, 2.4, 2.0, 4.0), (222.0, 5.5, 2.0, 1.8, 3.4),
              (268.0, 5.7, 2.3, 1.9, 3.8), (318.0, 5.2, 1.7, 1.6, 3.0), (20.0, 5.0, 1.5, 1.4, 2.7)), 9.2, 7)
compound(VC2, ((40.0, 3.9, 2.2, 1.9, 3.7), (150.0, 4.1, 2.4, 2.0, 3.9), (260.0, 3.8, 1.9, 1.7, 3.3), (330.0, 4.0, 1.6, 1.5, 2.9)), 7.0, 4)
finish('fjRoofs', roofs, thatch('fjThatch', '#b49a5e', '#7c6338'), smooth_all=True)
VX, VY = VC[0] / S, VC[1] / S                     # the village's middle in metres
ZY = gz(VX, VY)
K.box('post', VX - 2.0, VY - 1.0, VX - 1.88, VY - 0.88, ZY - 0.15, ZY + 1.5)
K.box('post', VX + 0.9, VY - 1.0, VX + 1.02, VY - 0.88, ZY - 0.15, ZY + 1.5)
K.box('cloth', VX - 1.5, VY - 0.97, VX + 0.5, VY - 0.91, ZY + 0.65, ZY + 1.4)

# ------------------------------------------------------------------ the trees: mangoes behind the village, gallery woods along the foot and the brook, savanna down the valley; the grass


def foot_band(x, y):
    """Above 0 in a band along the cliff's foot, either side of the falls, not in front of them."""
    k, d, beyond = cl.frame(x, y)
    if beyond or cl.T[k] < 0.05 or abs(x - LIP[0]) < 0.26:
        return -1.0
    e = (cl.bk[k] - cl.wf[k] - cl.tw[k]) - d
    return 1.0 - abs(e - 0.1) / 0.13


def behind_village(x, y):
    """A crescent behind and beside the compound."""
    if y < VC[1] - 0.05:
        return -1.0
    return 1.0 - abs(math.hypot(x - VC[0], y - VC[1]) - 0.4) / 0.09


def valley(x, y):
    """The valley floor in front of the foot's woods, for the savanna's clumps and glades."""
    k, d, beyond = cl.frame(x, y)
    if not beyond and d > cl.bk[k] - cl.wf[k] - cl.tw[k] - 0.3:
        return -1.0
    return 0.7 if math.hypot(x, y) < 1.3 else -1.0


def by_brook(x, y):
    """Strips either side of the brook on the plateau, back from the brink."""
    k, d, beyond = cl.frame(x, y)
    if beyond or d < cl.bk[k] + 0.08 or math.hypot(x, y) > 1.2:
        return -1.0
    return 1.0 - abs(brook.dist(x, y) - 0.085) / 0.045


def keep_clear(x, y, r):
    """The falls' front, the pool and the compounds stay open, and nothing stands in front of a compound."""
    for (cx, cy), rr in ((VC, 11.5 * S), (VC2, 9.0 * S)):
        if math.hypot(x - cx, y - cy) < rr + r or (abs(x - cx) < rr + r and cy - 0.5 < y < cy):
            return True
    return math.hypot(x - LIP[0], y - (LIP[1] + POOL_C[1]) / 2) < 0.22 + r


wood(land, behind_village, kind='broadleaf', size=0.11, cap=8, seed=13, colours=('#2c5428', '#335f2d', '#284c24'), gaps=0.0, avoid=keep_clear)
wood(land, foot_band, kind='broadleaf', size=0.045, cap=160, seed=12, colours=('#3d6a2e', '#4a7634', '#33602a'), avoid=keep_clear)
wood(land, by_brook, kind='broadleaf', size=0.042, cap=60, seed=21, colours=('#3a6630', '#46733a', '#335c2a'), gaps=0.2, avoid=keep_clear)
wood(land, (-0.72, 0.72, 0.24), kind='broadleaf', size=0.042, cap=30, seed=23, colours=('#4f7a36', '#5c8640', '#466f30'), gaps=0.3, avoid=keep_clear)
wood(land, (0.92, 0.55, 0.2), kind='broadleaf', size=0.04, cap=22, seed=27, colours=('#4f7a36', '#5c8640', '#466f30'), gaps=0.3, avoid=keep_clear)

# ------------------------------------------------------------------ zebu grazing by the stream, white and brown, humped, their herder; villagers


def zebu(parts_, x, y, a, grazing, s=1.3):
    """A zebu as metaballs (metres): the long body, the hump over the shoulders, the dewlap, the head
    (down to the grass when grazing), legs and tail."""
    ca, sa = math.cos(a), math.sin(a)
    z0 = gz(x, y)

    def P(u, v, z):
        return PL.p(x + ca * u - sa * v, y + sa * u + ca * v, z0 + z)

    q = Quaternion((0.0, 0.0, 1.0), a)
    parts_.append(('ELLIPSOID', P(0.0, 0.0, 1.0 * s), 0.5 * s, (1.8, 0.95, 1.0), q))
    parts_.append(('BALL', P(0.55 * s, 0.0, 1.42 * s), 0.27 * s, (1.0, 1.0, 1.0), q))
    parts_.append(('BALL', P(0.85 * s, 0.0, 0.72 * s), 0.17 * s, (1.0, 1.0, 1.0), q))
    hz, hu = (0.45, 1.25) if grazing else (1.15, 1.2)
    parts_.append(('ELLIPSOID', P(0.95 * s, 0.0, 0.5 * (hz + 1.15) * s), 0.18 * s, (1.6, 0.9, 1.0), q))
    parts_.append(('ELLIPSOID', P(hu * s, 0.0, hz * s), 0.17 * s, (1.5, 0.85, 1.0), q))
    leg = q @ Quaternion((0.0, 1.0, 0.0), 0.5 * math.pi)
    for u in (-0.6, 0.55):
        for v in (-0.2, 0.2):
            parts_.append(('CAPSULE', P(u * s, v * s, 0.42 * s), 0.09 * s, (0.32 * s * S, 1.0, 1.0), leg))
    parts_.append(('CAPSULE', P(-0.95 * s, 0.0, 0.75 * s), 0.05 * s, (0.3 * s * S, 1.0, 1.0), q @ Quaternion((0.0, 1.0, 0.0), 1.2)))


HERD = {'fjZebuWhite': ('#d8d2c4', []), 'fjZebuBrown': ('#9c7350', []), 'fjZebuDark': ('#584536', [])}
COWS = []
for _ in range(3000):
    x, y = rng.uniform(0.05, 1.15), rng.uniform(-1.3, -0.35)
    k, d, _ = river.local(x, y)
    if not (river.reach[k] + 0.03 < d < river.reach[k] + 0.22) or not land.clear(x, y, 0.05) or any(math.hypot(x - cx, y - cy) < 0.09 for cx, cy in COWS):
        continue
    COWS.append((x, y))
    land.occupy(x, y, 0.04)
    name = ('fjZebuWhite', 'fjZebuBrown', 'fjZebuWhite', 'fjZebuDark', 'fjZebuWhite')[len(COWS) - 1]
    zebu(HERD[name][1], x / S, y / S, rng.uniform(0.0, 6.283), rng.random() < 0.6)
    if len(COWS) >= 5:
        break
FRONT = []                                          # more of the herd out on the open ground in front
for _ in range(3000):
    x, y = rng.uniform(-0.3, 0.75), rng.uniform(-1.42, -1.12)
    if math.hypot(x, y) > 1.36 or not land.clear(x, y, 0.05) or any(math.hypot(x - cx, y - cy) < 0.08 for cx, cy in COWS + FRONT):
        continue
    FRONT.append((x, y))
    land.occupy(x, y, 0.04)
    name = ('fjZebuBrown', 'fjZebuWhite', 'fjZebuDark', 'fjZebuWhite')[len(FRONT) - 1]
    zebu(HERD[name][1], x / S, y / S, rng.uniform(0.0, 6.283), rng.random() < 0.7)
    if len(FRONT) >= 4:
        break
COWS += FRONT
for name, (colour, parts_) in HERD.items():
    mb = bpy.data.metaballs.new(name)
    mb.resolution = mb.render_resolution = 0.0009
    for kind, co, r, size, q in parts_:
        el = mb.elements.new(type=kind)
        el.co, el.radius, el.rotation = co, 1.6 * r * S, q
        if kind == 'CAPSULE':
            el.size_x = size[0]
        else:
            el.size_x, el.size_y, el.size_z = size
    mb.materials.append(material(name, colour, 0.8))
    bpy.context.collection.objects.link(bpy.data.objects.new(name, mb))


def pasture(x, y, r):
    """The open grazing round the herd, as well as the falls and the compounds."""
    return keep_clear(x, y, r) or any(math.hypot(x - cx, y - cy) < 0.1 + r for cx, cy in COWS)


wood(land, valley, kind='broadleaf', size=0.05, cap=160, seed=17, colours=('#3f6c30', '#4c7937', '#5a843e'), gaps=0.3, avoid=pasture)
for c in ((-1.05, -0.5, 0.22), (-0.62, -1.22, 0.16), (0.3, -1.28, 0.14), (1.08, -0.82, 0.2), (-1.2, 0.1, 0.18)):   # clumps out on the open ground
    wood(land, c, kind='broadleaf', size=0.045, cap=14, seed=int(40 + 10 * c[0] - 7 * c[1]), colours=('#3f6c30', '#4c7937', '#5a843e'), gaps=0.0, avoid=pasture)
grass_drifts(land, seed=29, colours=('#9a9a4e', '#8c9446', '#7f8e40'), avoid=keep_clear)


def front_band(x, y):
    """The open ground between the compounds and the rim."""
    return 1.0 - abs(y + 1.2) / 0.25


grass_drifts(land, front_band, cap=220, seed=31, colours=('#9a9a4e', '#8c9446', '#a3a055'), avoid=pasture)
K.build(MATS_K, 'fj')
spots = [(COWS[0][0] / S + 2.5, COWS[0][1] / S - 1.5), (FRONT[0][0] / S - 2.0, FRONT[0][1] / S + 1.5)]
for _ in range(80):
    a, d = rng.uniform(0.0, 6.283), rng.uniform(0.8, 3.4)
    x, y = VX + d * math.cos(a), VY + d * math.sin(a)
    if all(math.hypot(x - sx, y - sy) > 1.0 for sx, sy in spots):
        spots.append((x, y))
    if len(spots) >= 9:
        break
spots += [(POOL_C[0] / S - 8.0, POOL_C[1] / S - 4.0), (POOL_C[0] / S - 6.8, POOL_C[1] / S - 5.2)]
K.people([(x, y, gz(x, y)) for x, y in spots], PL.people_scale(1.0), seed=850245)
render('fouta-djallon')
