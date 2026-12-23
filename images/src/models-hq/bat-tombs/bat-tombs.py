# Bat, Al-Khutm and Al-Ayn, the Bronze Age tombs and towers of inner Oman, in the high-quality look (hq.py,
# parts.py), laid out in metres: along the edge of a low, flat-topped stony ridge a row of beehive tombs of
# dry-laid stone, each on its lower outer ring wall, its round chamber walls corbelled in rings to a domed top,
# a small doorway under a lintel stone; one in the middle has fallen to a broken ring round its heap of
# stones, and two more lie in ruins on the rise behind, where a flat-topped acacia grows. Bedrock ledges
# break out along the ridge's edge. On the plain below stands the round tower base of Al-Khutm, its great
# battered wall of rough blocks broken on one side, the fill inside walled into rooms round a well. A dry
# wadi of pale gravel and boulders winds across the plain past it, and beside it lies a grove of date palms
# with their clusters of dates, watered by a stone-lined falaj; desert shrubs, visitors.
# Run: blender -b --factory-startup -P bat-tombs.py -- bat-tombs-1024.png 1024 bat-tombs.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(9100)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S


def ringed(name, base, dark, period):
    """A palm trunk: rough bark ringed every `period` metres by the stubs of old fronds."""
    mat = material(name, base, 0.9, vary=dark, vary_scale=40)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = n.new('ShaderNodeTexCoord')
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = 2 * math.pi / (20.0 * period * S)
    wave.inputs['Distortion'].default_value = 2.0
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.7
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


M['btStone'] = rubble('btStone', '#cdc6b3', '#9f9784', 0.55, 0.2, S, vary='#bbb39e')
M['btTower'] = ashlar('btTower', '#bfae92', '#ece6dc', '#b09e82', 2.0, 0.85, S)
for nd in M['btTower'].node_tree.nodes:           # big rough blocks, the joints only just pressed in
    if nd.bl_idname == 'ShaderNodeBump':
        nd.inputs['Strength'].default_value = 0.3
M['btFill'] = material('btFill', '#b39877', 0.95, vary='#a68b6a', vary_scale=24, bump=0.6, bump_scale=160)
M['btDark'] = material('btDark', '#2b231c', 0.9)
M['btDesert'] = material('btDesert', '#cb9f6e', 0.95, vary='#be9263', vary_scale=14, bump=0.4, bump_scale=240)
M['btWadi'] = material('btWadi', '#c9bca0', 0.95, vary='#b9ab8e', vary_scale=30, bump=0.7, bump_scale=300)
M['btOasis'] = material('btOasis', '#7b6246', 0.95, vary='#6c553c', vary_scale=20, bump=0.4, bump_scale=200)
M['btRock'] = material('btRock', '#86715a', 0.9, vary='#6f5c47', vary_scale=6, bump=0.6, bump_scale=120)
M['btBoulder'] = material('btBoulder', '#b0a28a', 0.9, vary='#9d8f78', vary_scale=8, bump=0.5, bump_scale=90)
M['btFrond'] = material('btFrond', '#6d8a45', 0.75, vary='#5b783a', vary_scale=12)
M['btDry'] = material('btDry', '#9a7a4e', 0.85, vary='#87683f', vary_scale=12)
M['btTrunk'] = ringed('btTrunk', '#7b6650', '#6a5643', 0.45)
M['btDates'] = material('btDates', '#b5672a', 0.6, vary='#9c5222', vary_scale=40)
M['btWater'] = material('btWater', '#4f7e88', 0.12)
M['btShrub'] = material('btShrub', '#8a8f55', 0.9, vary='#7a8049', vary_scale=16, bump=0.5, bump_scale=220)
M['btCrop'] = material('btCrop', '#6f9a3e', 0.85, vary='#5f8a35', vary_scale=16, bump=0.5, bump_scale=220)
M['btAcacia'] = material('btAcacia', '#7f8f4e', 0.85, vary='#6f8045', vary_scale=16, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the ridge, the plain, the wadi
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def crest(X):
    return 3.5 + 0.1 * X + 0.8 * math.sin(X / 7.0)


WADI = [(-19.9, -5.0), (-13.5, -4.8), (-7.5, -3.2), (-1.0, -6.0), (1.8, -11.0), (1.6, -19.9)]


def seg_dist(X, Y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - t * dx, Y - ay - t * dy))
    return best


def wadi_dist(X, Y):
    """How far a point lies outside the wadi's edge (below nought: in its bed)."""
    return seg_dist(X, Y, WADI) - (1.5 + 0.35 * math.sin(X / 2.3) * math.cos(Y / 3.1))


def H(X, Y):
    """The ground: a low ridge, flat along its top, steeper in front, falling gently behind to a rise."""
    d = Y - crest(X)
    if d < -2.2:
        h = 5.0 * math.exp(-((d + 2.2) / 3.6) ** 2)
    elif d > 2.2:
        h = 5.0 * (0.6 + 0.4 * math.exp(-((d - 2.2) / 4.0) ** 2))
    else:
        h = 5.0
    w = wadi_dist(X, Y)
    return h + 0.18 * math.sin(X / 3.1 + 0.7) * math.cos(Y / 2.7) - 0.6 * max(0.0, 1.0 - ((w + 1.5) / 2.6) ** 2)


PALMS = [(5.0, -10.0, 5.0), (8.6, -9.0, 5.6), (12.2, -9.6, 4.8), (6.6, -13.4, 4.6), (10.4, -12.8, 5.2), (3.8, -15.6, 4.2)]
TX, TY, TR = -7.0, -11.5, 5.2                    # Al-Khutm's tower


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if wadi_dist(X, Y) < 0:
        return 1
    if any(math.hypot(X - px, Y - py) < 3.3 + 0.4 * math.sin(3 * math.atan2(Y - py, X - px) + px) for px, py, _ in PALMS):
        return 2
    if nz < 0.965 or -6.5 < Y - crest(X) < -2.0 + 0.5 * math.sin(X / 1.7):
        return 3
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['btDesert'], M['btWadi'], M['btOasis'], M['btRock']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ dry stone walling
def ragged_ring(name, mat, x, y, r_in, r_out, h, lr, gap=0, at=0.0, batter=0.0, wobble=0.12, sink=0.8):
    """A ring of dry stone walling from r_in to r_out, its top broken to uneven heights round h metres above
    the ground, with a breach `gap` of its 64 parts wide centred at angle `at`; the outer face leans in by
    `batter` metres at the top."""
    n = 64
    closed = gap == 0
    start = int(round(at / (2 * math.pi) * n)) + gap // 2
    p1, p2 = lr.uniform(0.0, 6.3), lr.uniform(0.0, 6.3)
    bm = bmesh.new()
    cols = []
    for k in range(n if closed else n + 1 - gap):
        a = 2 * math.pi * (start + k) / n
        ca, sa = math.cos(a), math.sin(a)
        top = h * (1.0 + wobble * math.sin(2 * a + p1) + 0.5 * wobble * math.sin(5 * a + p2)) + lr.uniform(-0.06, 0.04)
        zg = H(x + (r_in + r_out) / 2 * ca, y + (r_in + r_out) / 2 * sa)
        pts = ((r_in, H(x + r_in * ca, y + r_in * sa) - sink), (r_out, H(x + r_out * ca, y + r_out * sa) - sink),
               (r_out - batter, zg + top), (r_in, zg + top - lr.uniform(0.0, 0.1)))
        cols.append([bm.verts.new(PL.p(x + rr * ca, y + rr * sa, zz)) for rr, zz in pts])
    for c0, c1 in zip(cols, cols[1:] + cols[:1] if closed else cols[1:]):
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
            bm.faces.new((c0[i], c1[i], c1[j], c0[j]))
    if not closed:
        bm.faces.new(cols[0])
        bm.faces.new(cols[-1])
    finish(name, bm, mat, smooth_sides=False)


# ------------------------------------------------------------------ the beehive tombs along the ridge
def tomb(x, y, R, T, face, name):
    """A beehive tomb: the low outer ring wall, the chamber's wall leaning in a little, then the dome
    corbelled in rings of flat stones to a small cap, and a low doorway under its lintel stone."""
    z = H(x, y)
    P = 0.9                                       # the outer ring's height
    W = P + 1.5                                   # where the dome starts
    prof = [((R + 0.7) * S, 0.0), ((R + 0.7) * S, (P + 1.0) * S), (R * S, (P + 1.0) * S), (0.96 * R * S, (W + 1.0) * S)]
    r0, rp = 0.96 * R, 0.96 * R
    for k in range(1, 8):
        th = k / 7 * math.pi / 2 * 0.86
        rk = r0 * math.cos(th)
        zk = W + 1.0 + (T - W) * math.sin(th) / math.sin(math.pi / 2 * 0.86)
        prof += [(rp * S, zk * S), (rk * S, zk * S)]
        rp = rk
    prof += [(rp * 0.7 * S, (T + 1.15) * S), (0.0, (T + 1.2) * S)]
    lathe(name, M['btStone'], prof, PL.p(x, y, z - 1.0), segs=64)
    dx, dy = math.cos(face), math.sin(face)
    K.opening('dark', x + (R - 0.04) * dx, y + (R - 0.04) * dy, z + P + 0.15, 0.75, 1.0, dx, dy, 'rect', 0.2)
    K.turned_box('stone', x + (R + 0.04) * dx, y + (R + 0.04) * dy, 0.4, 1.3, z + P + 1.15, z + P + 1.38, face)
    K.turned_box('stone', x + (R + 0.45) * dx, y + (R + 0.45) * dy, 0.6, 1.1, z + P - 0.1, z + P + 0.12, face)   # the sill stone


def ruined_tomb(x, y, R, h, seed, name):
    """A tomb fallen in: its outer ring, a broken ring of the chamber wall, the heap inside, stones tumbled out."""
    lr = random.Random(seed)
    z = H(x, y)
    lathe(f'{name}Ring', M['btStone'], [((R + 0.7) * S, 0.0), ((R + 0.7) * S, 1.7 * S), (R * S, 1.7 * S), (R * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(x, y, z - 1.0), segs=64)
    ragged_ring(name, M['btStone'], x, y, R - 0.9, R, h, lr, gap=5, at=lr.uniform(0.0, 6.3), wobble=0.25, sink=0.3)
    K.blob('stone', x, y, z + 0.5, R - 0.8, 0.45)
    for k in range(9):
        a, d = lr.uniform(0.0, 6.3), lr.uniform(R + 0.9, R + 2.0)
        K.blob('stone', x + d * math.cos(a), y + d * math.sin(a), H(x + d * math.cos(a), y + d * math.sin(a)) + 0.1, lr.uniform(0.25, 0.45), 0.6)


TOMBS = [(-14.4, 2.6, 4.6), (-7.2, 2.8, 5.2), (7.2, 2.7, 5.0), (14.4, 2.5, 4.4)]
for k, (x, R, T) in enumerate(TOMBS):
    tomb(x, crest(x), R, T, -math.pi / 2 + (-0.5, 0.3, -0.25, 0.45)[k], f'tomb{k}')
ruined_tomb(0.0, crest(0.0), 2.6, 2.4, 1, 'tombFallen')
ruined_tomb(-8.6, 11.6, 2.1, 1.3, 2, 'tombBehind0')
ruined_tomb(8.8, 12.6, 1.9, 1.0, 3, 'tombBehind1')
ROCKS = []


def rock(name, x, y, L, dep, a, lift):
    """A bed of bedrock breaking out of the slope: an uneven slab, its top tilted with the ground, its edge broken."""
    lr = random.Random(name)
    ca, sa = math.cos(a), math.sin(a)
    bm = bmesh.new()
    low, high = [], []
    for k in range(11):
        t = 2 * math.pi * k / 11
        f = lr.uniform(0.65, 1.15)
        u, v = 0.5 * L * f * math.cos(t), 0.5 * dep * f * math.sin(t)
        px, py = x + u * ca - v * sa, y + u * sa + v * ca
        low.append(bm.verts.new(PL.p(px, py, H(px, py) - 0.4)))
        high.append(bm.verts.new(PL.p(px, py, max(H(px, py), H(px, py + 0.5)) + lift + lr.uniform(-0.08, 0.08))))
    mid = bm.verts.new(PL.p(x, y, max(H(x, y), H(x, y + 0.5)) + lift + 0.06))
    for k in range(11):
        j = (k + 1) % 11
        bm.faces.new((low[k], low[j], high[j], high[k]))
        bm.faces.new((high[k], high[j], mid))
    bm.faces.new(low[::-1])
    finish(name, bm, M['btRock'], smooth_sides=False)
    ROCKS.append(name)


X = -18.5
while X < 18.5:                                   # beds of bedrock breaking out in steps along the ridge's edge
    L = rng.uniform(2.4, 4.0)
    x = X + L / 2
    X += L * rng.uniform(0.6, 0.8)
    a = math.atan(0.1 + 0.8 / 7.0 * math.cos(x / 7.0))
    for tier, dep in ((2.8, 1.6), (4.6, 1.8)):
        y = crest(x) - tier + rng.uniform(-0.25, 0.25)
        near = any(abs(x - tx) < R + 1.3 for tx, R, _ in TOMBS + [(0.0, 2.6, 0.0)])
        if math.hypot(x, y) > PL.reach - 2.0 or (tier < 3.0 and near) or wadi_dist(x, y) < 0.5:
            continue
        rock(f'rock{len(ROCKS)}', x, y, L, dep, a, rng.uniform(0.2, 0.42))

# ------------------------------------------------------------------ Al-Khutm's tower base
ragged_ring('khutmWall', M['btTower'], TX, TY, TR - 1.5, TR, 3.0, random.Random(5), gap=9, at=0.35, batter=0.45, wobble=0.14)
zt = H(TX, TY)
lathe('khutmFill', M['btFill'], [((TR - 1.45) * S, 0.0), ((TR - 1.45) * S, 2.7 * S), ((TR - 2.6) * S, 2.9 * S), (0.0, 3.0 * S)], PL.p(TX, TY, zt - 0.5), segs=48)
for s in (-1, 1):                                 # the rooms walled off inside, round the well
    K.box('tower', TX - 2.9, TY + s * 1.7 - 0.4, TX + 2.9, TY + s * 1.7 + 0.4, zt + 1.9, zt + 3.0 + 0.15 * s)
    K.box('tower', TX + s * 1.8 - 0.4, TY - 1.3, TX + s * 1.8 + 0.4, TY + 1.3, zt + 1.9, zt + 2.8)
lathe('khutmWell', M['btTower'], [(0.85 * S, 0.0), (0.85 * S, 0.75 * S), (0.55 * S, 0.75 * S), (0.55 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(TX, TY, zt + 2.1), segs=24)
lathe('khutmWellDark', M['btDark'], [(0.56 * S, 0.0), (0.56 * S, 0.06 * S), (0.0, 0.06 * S)], PL.p(TX, TY, zt + 2.4), segs=24)
lr = random.Random(6)
for k in range(10):                               # blocks tumbled out of the breach
    a, d = 0.35 + lr.uniform(-0.45, 0.45), lr.uniform(TR + 0.3, TR + 2.2)
    bx, by = TX + d * math.cos(a), TY + d * math.sin(a)
    K.blob('tower', bx, by, H(bx, by) + 0.15, lr.uniform(0.35, 0.6), 0.7)

k = 0
while k < 40:                                     # stones loose on the ridge's face
    X, Y = rng.uniform(-18.0, 18.0), rng.uniform(-10.0, 8.0)
    if -6.0 < Y - crest(X) < -1.8 and math.hypot(X, Y) < PL.reach - 1.0 and wadi_dist(X, Y) > 0.4:
        K.blob('boulder', X, Y, H(X, Y) + 0.05, rng.uniform(0.15, 0.4), 0.7)
        k += 1

# ------------------------------------------------------------------ the wadi's boulders
k = 0
while k < 30:
    X, Y = rng.uniform(-19.0, 19.0), rng.uniform(-19.0, 0.0)
    if wadi_dist(X, Y) < -0.3 and math.hypot(X, Y) < PL.reach - 1.0:
        K.blob('boulder', X, Y, H(X, Y) + 0.05, rng.uniform(0.2, 0.55), 0.7)
        k += 1


# ------------------------------------------------------------------ the date palms and the falaj
def date_palm(x, y, h, seed):
    """A date palm: its ringed trunk, a skirt of dry fronds, a crown of arching feathered fronds, dates."""
    lr = random.Random(seed)
    z = H(x, y)
    lx, ly = lr.uniform(-0.5, 0.5), lr.uniform(-0.5, 0.5)
    tx, ty, tz = x + lx, y + ly, z + h
    tube(f'palmTrunk{seed}', M['btTrunk'], [PL.p(x, y, z - 0.2), PL.p(x + 0.3 * lx, y + 0.3 * ly, z + 0.5 * h), PL.p(tx, ty, tz)], 0.3 * S)
    for mat, fronds in ((M['btFrond'], [(2 * math.pi * j / 18 + lr.uniform(-0.12, 0.12), (1.05, 0.5, -0.05)[j % 3] + lr.uniform(-0.12, 0.12), lr.uniform(2.6, 3.1))
                                        for j in range(18)]),
                        (M['btDry'], [(2 * math.pi * j / 7 + lr.uniform(-0.2, 0.2), -1.25, 1.7) for j in range(7)])):
        bm = bmesh.new()
        for a, e, L in fronds:
            ca, sa, ce, se = math.cos(a), math.sin(a), math.cos(e), math.sin(e)
            prev = None
            for i in range(15):
                t = i / 14
                cx, cy = tx + L * t * ce * ca, ty + L * t * ce * sa
                cz = tz - 0.1 + L * (t * se - 0.42 * t * t)
                w = 0.42 * math.sin(math.pi * min(1.0, 0.15 + 0.9 * t)) * (0.55 + 0.45 * (i % 2))
                row = [bm.verts.new(PL.p(cx - w * sa, cy + w * ca, cz + 0.2 * w)), bm.verts.new(PL.p(cx, cy, cz)),
                       bm.verts.new(PL.p(cx + w * sa, cy - w * ca, cz + 0.2 * w))]
                if prev:
                    bm.faces.new((prev[0], row[0], row[1], prev[1]))
                    bm.faces.new((prev[1], row[1], row[2], prev[2]))
                prev = row
        finish(f'palmFronds{seed}{mat.name}', bm, mat, smooth_sides=False)
    if lr.random() < 0.7:
        for j in range(3):
            a = 2 * math.pi * j / 3 + lr.uniform(0.0, 1.0)
            K.blob('dates', tx + 0.55 * math.cos(a), ty + 0.55 * math.sin(a), tz - 0.7, 0.32, 1.3)


for k, (x, y, h) in enumerate(PALMS):
    date_palm(x, y, h, k)

FALAJ = [(14.2, -6.4), (10.6, -11.0), (6.8, -11.4), (5.2, -14.0), (5.6, -17.6)]
run = []                                          # the falaj in short lengths, each following the ground
for (ax, ay), (bx, by) in zip(FALAJ, FALAJ[1:]):
    m = max(1, int(math.hypot(bx - ax, by - ay) / 1.2))
    run += [(ax + (bx - ax) * i / m, ay + (by - ay) * i / m) for i in range(m)]
run.append(FALAJ[-1])
for k, ((ax, ay), (bx, by)) in enumerate(zip(run, run[1:])):
    a = math.atan2(by - ay, bx - ax)
    L = math.hypot(bx - ax, by - ay) + 0.3
    mx, my = (ax + bx) / 2, (ay + by) / 2
    lo, hi = min(H(ax, ay), H(bx, by)), max(H(ax, ay), H(bx, by))
    nx, ny = -math.sin(a), math.cos(a)
    for s in (-1, 1):
        K.turned_box('falaj', mx + s * 0.36 * nx, my + s * 0.36 * ny, L, 0.22, lo - 0.3, hi + 0.25 + 0.004 * (k % 3), a)
    K.turned_box('water', mx, my, L, 0.48, lo - 0.3, hi + 0.13 - 0.004 * (k % 3), a)

# ------------------------------------------------------------------ crops, shrubs, an acacia, visitors
for k in range(16):                               # green crops under the palms
    px, py, _ = PALMS[k % len(PALMS)]
    a, d = rng.uniform(0.0, 6.3), rng.uniform(1.0, 2.6)
    X, Y = px + d * math.cos(a), py + d * math.sin(a)
    if seg_dist(X, Y, FALAJ) > 0.9:
        K.blob('crop', X, Y, H(X, Y), rng.uniform(0.35, 0.55), 0.6)
k = 0
while k < 16:                                     # desert shrubs
    X, Y = rng.uniform(-18.0, 18.0), rng.uniform(-18.0, 18.0)
    clear = (math.hypot(X, Y) < PL.reach - 1.5 and wadi_dist(X, Y) > 0.6 and math.hypot(X - TX, Y - TY) > TR + 2.5
             and all(math.hypot(X - px, Y - py) > 4.0 for px, py, _ in PALMS) and abs(Y - crest(X)) > 5.0)
    if clear:
        K.blob('shrub', X, Y, H(X, Y) + 0.1, rng.uniform(0.4, 0.75), 0.65)
        k += 1
ax, ay = -2.6, 13.4                               # the acacia on the rise
az = H(ax, ay)
for k, (dx, dy) in enumerate(((-1.4, 0.4), (1.2, -0.3), (0.2, 1.1))):
    tube(f'acacia{k}', M['trunk'], [PL.p(ax, ay, az - 0.2), PL.p(ax + 0.3 * dx, ay + 0.3 * dy, az + 1.6), PL.p(ax + dx, ay + dy, az + 3.0)], 0.14 * S)
for k in range(6):
    a = 2 * math.pi * k / 6
    K.blob('acacia', ax + 1.6 * math.cos(a), ay + 1.6 * math.sin(a), az + 3.2, 1.3, 0.35)
K.blob('acacia', ax, ay, az + 3.4, 1.6, 0.35)

spots = [(-3.6, crest(-3.6) - 1.6), (3.6, crest(3.6) - 1.5), (10.8, crest(10.8) - 1.6), (6.6, -9.8), (-0.6, -15.5), (-12.6, -7.6), (-10.8, crest(-10.8) - 1.4)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.0), seed=9100)

K.build({'stone': M['btStone'], 'dark': M['btDark'], 'tower': M['btTower'], 'boulder': M['btBoulder'], 'dates': M['btDates'],
         'falaj': M['btStone'], 'water': M['btWater'], 'crop': M['btCrop'], 'shrub': M['btShrub'], 'acacia': M['btAcacia']})
R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the ridge turned to run across the view
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bat-tombs')
