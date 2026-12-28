# Masada (Israel) in the high-quality look (hq.py, parts.py), laid out in metres, the plateau drawn a little shorter
# and its ruins a little taller than life, seen from the north-north-east: Herod's fortress on its flat-topped rock.
# The rock is pale dolomite in beds: each bed a sheer, blocky face cut by vertical joints, standing out from the bed
# above or set back from it, so ledges with dark undercuts run round the cliffs; gullies cut down them, buttresses
# stand out between, and the scree runs out below in ribbed aprons, with cones under the gullies. On the northern prow
# the Northern Palace steps down on its three terraces: the upper one with its rooms and its curved porch of columns,
# the round pavilion on the middle one and the colonnaded hall on the lower one, each held up by tall buttressed
# retaining walls on spurs of the rock. On top the casemate wall runs round the rim, two walls with rooms between,
# its towers and its gates; inside it the storehouses' long rooms, the bathhouse with its colonnaded court and the
# caldarium's pillars, the synagogue with its benches and columns, the Byzantine church and its apse, the Western
# Palace round its courtyard, the small palaces and the dwellings: roofless ruins of coursed rubble with doorways and
# windows through their walls, dressed jambs, lintels and sills. The Roman siege ramp rises against the western cliff
# on its spur, a path up its crest; the Snake Path climbs the eastern scree in switchbacks cut into the slope and edged
# with stone, then a stair to its gate; the cable car runs from its station at the foot over a steel pylon to the
# station on the cliff, two cabins on their ropes; the visitor centre stands at the foot with its shaded plaza. Two
# Roman camps lie on the plain with the siege wall between them, low walls of stone in relief; acacias in the dry
# wadi; the Dead Sea at the side, its shallows crusted with salt. The ground is one piece with its base (ground_tile).
# Run: blender -b --factory-startup -P masada.py -- masada-1024.png 1024 masada.blend [samples]
import os, sys, bisect
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import Kit
from mathutils import noise as mnoise
import numpy as np

setup(base=False)
BEFORE = set(bpy.data.objects)
S = 0.0046
PL = Plan(S)
K = Kit(PL)
REACH = PL.reach
rng = random.Random(7301)
TURN = math.radians(193.0)            # the plan (x east, y north) turned so the camera looks from the north-north-east
RC = (-30.0, -8.0)                    # the plateau's middle
TOP = 195.0                           # the summit
MID, LOW = TOP - 18.0, TOP - 37.0     # the Northern Palace's middle and lower terraces
BEDS = (20.0, 38.0, 52.0, 66.0, 76.0, 88.0, 97.0, 109.0, 116.0, 127.0, 135.0, 146.0, 152.0, 164.0, 171.0, 180.0, 187.0)
ZW = TOP - 0.6                        # the foot of the walls on the summit


def Q(e, n):
    return (RC[0] + e, RC[1] + n)


def nz(a, b=0.0, c=0.0):
    return mnoise.noise(Vector((a, b, c)))


def unit(x, y):
    l = math.hypot(x, y)
    return x / l, y / l


# ------------------------------------------------------------------ materials
def mix_in(mat, fac, colour):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    if base.links:
        l.new(base.links[0].from_socket, m.inputs[6])
    else:
        m.inputs[6].default_value = base.default_value
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base)


def ranged(mat, src, lo, hi, amount):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def tex(mat, size, stretch=1.0, detail=3.0, shift=0.0):
    """Noise over the object, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    mp.inputs['Location'].default_value = (shift, 2.0 * shift, 0.5 * shift)
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector'])
    t = n.new('ShaderNodeTexNoise')
    t.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], t.inputs['Vector'])
    return t.outputs['Fac']


def product(mat, a, b):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    m = n.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    l.new(a, m.inputs[0])
    l.new(b, m.inputs[1])
    return m.outputs[0]


def dolomite(name, base, light):
    """Masada's dolomite: buff and tan, paler in broad weathered patches, greyer in others, streaked dark down the
    faces where the water runs, speckled, dark in its hollows."""
    mat = material(name, base, 0.9, vary=light, vary_scale=1.0 / (16.0 * S), bump=0.5, bump_scale=1.0 / (1.2 * S))
    mix_in(mat, ranged(mat, tex(mat, 26.0, 1.4, 2.0, 1.0), 0.52, 0.66, 0.4), '#e2cfab')
    mix_in(mat, ranged(mat, tex(mat, 9.0, 1.0, 3.0, 2.0), 0.36, 0.46, 0.3), '#9e8b72')
    mix_in(mat, product(mat, ranged(mat, tex(mat, 2.2, 12.0, 2.0, 3.0), 0.55, 0.66, 0.75),
                        ranged(mat, tex(mat, 14.0, 2.0, 2.0, 4.0), 0.44, 0.58, 1.0)), '#7c644b')
    mix_in(mat, ranged(mat, tex(mat, 0.5, 1.0, 4.0, 5.0), 0.6, 0.72, 0.35), '#a48d6e')
    return cavity(mat, 0.012, 0.3)


M['cliffA'] = dolomite('masadaCliffA', '#b48c5e', '#c19b6c')
M['cliffB'] = dolomite('masadaCliffB', '#c6a274', '#d1b084')
M['cliffC'] = dolomite('masadaCliffC', '#9f7a52', '#ad8860')
M['ledge'] = cavity(material('masadaLedge', '#d6c09a', 0.95, vary='#c8af88', vary_scale=1.0 / (5.0 * S), bump=0.6, bump_scale=1.0 / (0.7 * S)), 0.01, 0.4)
M['summit'] = material('masadaSummit', '#dacdac', 0.92, vary='#cdbd99', vary_scale=1.0 / (14.0 * S), bump=0.3, bump_scale=1.0 / (0.8 * S))
M['desert'] = material('judaeanDesert', '#ddd3bc', 0.92, vary='#d1c5aa', vary_scale=1.0 / (30.0 * S), bump=0.3, bump_scale=1.0 / (1.0 * S))
M['gravel'] = material('desertGravel', '#cdbf9f', 0.92, vary='#c0b090', vary_scale=1.0 / (8.0 * S), bump=0.4, bump_scale=1.0 / (0.8 * S))
M['scree'] = cavity(material('masadaScree', '#c4a57c', 0.95, vary='#b5966e', vary_scale=1.0 / (6.0 * S), bump=0.7, bump_scale=1.0 / (0.9 * S)), 0.008, 0.5)
M['outcrop'] = dolomite('masadaOutcrop', '#a88660', '#b69470')
M['wadi'] = material('wadiGravel', '#e8dfcd', 0.9, vary='#dacfb8', vary_scale=1.0 / (4.0 * S), bump=0.35, bump_scale=1.0 / (0.6 * S))
M['trail'] = material('snakePath', '#d5bf97', 0.9, vary='#cab38b', vary_scale=1.0 / (3.0 * S))
M['rampEarth'] = material('siegeRamp', '#cdb48a', 0.92, vary='#bfa57c', vary_scale=1.0 / (7.0 * S), bump=0.35, bump_scale=1.0 / (1.0 * S))
M['asphalt'] = material('masadaRoad', '#6c6a66', 0.85, vary='#63615e', vary_scale=1.0 / (3.0 * S))
M['saltShore'] = material('saltShore', '#ede7d7', 0.85, vary='#e1d9c5', vary_scale=1.0 / (5.0 * S), bump=0.2, bump_scale=1.0 / (0.8 * S))
M['salt'] = material('deadSeaSalt', '#f8f6f0', 0.7, vary='#ece8de', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.5 * S))
M['seaShallow'] = material('deadSeaShallow', '#8fd1c9', 0.1, vary='#a0d8cf', vary_scale=1.0 / (12.0 * S), coat=0.6)
M['seaDeep'] = material('deadSeaDeep', '#4fa4bb', 0.1, vary='#5db0c4', vary_scale=1.0 / (20.0 * S), coat=0.6)
M['plaza'] = material('masadaPlaza', '#e7dfcf', 0.75, vary='#dbd1bf', vary_scale=1.0 / (6.0 * S))
M['wall'] = cavity(rubble('masadaWall', '#c9ab80', '#836c50', 2.2, 0.9, S, vary='#bfa57f', joint=0.09), 0.006, 0.45)
M['wallLight'] = cavity(rubble('masadaWallLight', '#ddc8a2', '#958164', 2.4, 1.0, S, vary='#cdb68f', joint=0.09), 0.006, 0.45)
M['dressed'] = material('masadaDressed', '#e4d4b2', 0.75, vary='#d7c4a0', vary_scale=1.0 / (3.0 * S), bump=0.1, bump_scale=1.0 / (0.4 * S))
M['plaster'] = material('masadaPlaster', '#e3d6bc', 0.7, vary='#d8cab0', vary_scale=1.0 / (4.0 * S))
M['floor'] = material('masadaFloor', '#d3c3a2', 0.85, vary='#c5b393', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.6 * S))
M['concrete'] = material('vcConcrete', '#dcd2bf', 0.7, vary='#d1c6b2', vary_scale=1.0 / (8.0 * S))
M['clad'] = material('vcStone', '#dac7a3', 0.8, vary='#ccb791', vary_scale=1.0 / (3.0 * S))
M['pylon'] = material('pylonSteel', '#a7aeb3', 0.4, metallic=0.7)
M['cable'] = material('cableSteel', '#303336', 0.45, metallic=0.6)
M['cabin'] = material('cableCabin', '#d8452e', 0.45, coat=0.3)
M['cabinWhite'] = material('cabinWhite', '#f3f3ef', 0.4, coat=0.3)
M['acacia'] = material('acacia', '#82994d', 0.85, vary='#6f8a41', vary_scale=1.0 / (2.0 * S), bump=0.35, bump_scale=1.0 / (0.5 * S))
M['slats'] = material('shadeSlats', '#b88d5f', 0.7, vary='#a77d52', vary_scale=1.0 / (2.0 * S))
MATS = {'wall': M['wall'], 'wallLight': M['wallLight'], 'dressed': M['dressed'], 'plaster': M['plaster'], 'floor': M['floor'],
        'concrete': M['concrete'], 'clad': M['clad'], 'window': M['window'], 'pylon': M['pylon'], 'cabin': M['cabin'],
        'cabinWhite': M['cabinWhite'], 'slats': M['slats'], 'trunk': M['trunk'], 'acacia': M['acacia'], 'steel': M['steel'],
        'dark': M['shadow'], 'trail': M['trail']}


# ------------------------------------------------------------------ outlines
def chaikin(pts, k):
    for _ in range(k):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return pts


def resample(pts, ds):
    closed = list(pts) + [pts[0]]
    lens = [math.dist(a, b) for a, b in zip(closed, closed[1:])]
    total = sum(lens)
    n = max(8, int(round(total / ds)))
    step = total / n
    out, seg, acc = [], 0, 0.0
    for k in range(n):
        target = k * step
        while acc + lens[seg] < target:
            acc += lens[seg]
            seg += 1
        t = (target - acc) / lens[seg]
        a, b = closed[seg], closed[seg + 1]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def area(pts):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])) / 2


def outward(pts):
    out = []
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i - 1], pts[(i + 1) % n]
        tx, ty = unit(bx - ax, by - ay)
        out.append((ty, -tx))
    return out


def superellipse(cx, cy, ux, uy, a, b, p=4.0, n=96):
    vx, vy = -uy, ux
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        c, s_ = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(c) ** (2 / p), c)
        y = b * math.copysign(abs(s_) ** (2 / p), s_)
        out.append((cx + ux * x + vx * y, cy + uy * x + vy * y))
    return out


def arclen(pts):
    s = [0.0]
    for a, b in zip(pts, pts[1:]):
        s.append(s[-1] + math.dist(a, b))
    return s, s[-1] + math.dist(pts[-1], pts[0])


CTRL = [(0, 186), (-12, 180), (-26, 160), (-42, 128), (-60, 88), (-76, 40), (-86, -10), (-90, -60), (-86, -110), (-74, -150), (-52, -182),
        (-24, -198), (4, -202), (30, -192), (56, -168), (76, -132), (88, -88), (93, -40), (91, 10), (82, 58), (66, 100), (46, 138), (26, 166), (12, 181)]
OUT = resample(chaikin([Q(e, n) for e, n in CTRL], 3), 0.8)
if area(OUT) < 0:
    OUT.reverse()
NRM = outward(OUT)
NO = len(OUT)
SO, LO = arclen(OUT)
TIP = max(range(NO), key=lambda i: OUT[i][1])
TX, TY = OUT[TIP]
NT = NRM[TIP]
VT = (NT[1], -NT[0])                   # across the prow, to the east


def near(x, y, pts=OUT):
    return min(range(len(pts)), key=lambda i: (pts[i][0] - x) ** 2 + (pts[i][1] - y) ** 2)


def at_s(s, inset=0.0):
    """The point on the summit's edge at arc length s, moved `inset` metres in."""
    s %= LO
    i = bisect.bisect_right(SO, s) - 1
    j = (i + 1) % NO
    seg = (SO[j] if j else LO) - SO[i]
    t = (s - SO[i]) / seg if seg > 1e-9 else 0.0
    x = OUT[i][0] + (OUT[j][0] - OUT[i][0]) * t
    y = OUT[i][1] + (OUT[j][1] - OUT[i][1]) * t
    nx, ny = unit(NRM[i][0] + (NRM[j][0] - NRM[i][0]) * t, NRM[i][1] + (NRM[j][1] - NRM[i][1]) * t)
    return x - nx * inset, y - ny * inset


def sdist(a, b):
    d = abs(a - b) % LO
    return min(d, LO - d)


def TP(u, v):
    """A point on the prow: u out from its tip (north), v across it (east)."""
    return TX + NT[0] * u + VT[0] * v, TY + NT[1] * u + VT[1] * v


S_SG = SO[near(*Q(92, -8))]          # the Snake Path gate
S_CS = SO[near(*Q(92, -50))]           # the cable car's top station
S_W = SO[near(*Q(-88, -2))]           # the West Gate, where the ramp comes up
S_NW = SO[near(*Q(-58, 92))]          # the Water Gate
S_S = SO[near(*Q(56, -168))]          # the south gate
S_TIP = SO[TIP]


# ------------------------------------------------------------------ the rock: beds of dolomite
def rock_mass(name, pts, z_top, z_bot, seed, gullies=(), buttresses=(), amp=1.0, cap=4):
    """A mass of bedded rock standing on the outline `pts` (counter-clockwise): each bed a sheer face set out or back
    from the next by its own amount and in blocks between vertical joints, a recessed joint at its foot, the whole
    leaning back a little as it rises; gullies (arc length, half width, depth, head) cut down it and buttresses
    (arc length, half width, amount, top) stand out from it; flat on top."""
    rr = random.Random(seed)
    n = len(pts)
    nrm = outward(pts)
    s, L = arclen(pts)
    bounds = [z_bot] + [z for z in BEDS if z_bot + 3.0 < z < z_top - 3.0] + [z_top]
    nb = len(bounds) - 1
    A = [amp * (rr.gauss(0.0, 0.7) + (2.0 if rr.random() < 0.3 else 0.0)) for _ in range(nb)]
    A[-1] = abs(A[-1]) * 0.5 + 0.4
    J = [rr.uniform(0.6, 1.3) for _ in range(nb)]
    shade = [rr.choice((0, 0, 1, 2)) for _ in range(nb)]
    joints = []
    p = rr.uniform(1.0, 6.0)
    while p < L - 4.0:
        k0 = rr.randrange(nb)
        joints.append((p, rr.uniform(0.7, 1.1), amp * rr.uniform(0.5, 1.4), k0, min(nb, k0 + rr.randint(2, 7))))
        p += rr.uniform(4.0, 11.0)
    jpos = [j[0] for j in joints]
    blk = [bisect.bisect_right(jpos, si) for si in s]
    jit = [[amp * rr.gauss(0.0, 0.45) for _ in range(len(joints) + 1)] for _ in range(nb)]

    def around(i, c):
        d = abs(s[i] - c) % L
        return min(d, L - d)
    groove = [[] for _ in range(n)]
    cut = [[] for _ in range(n)]
    push = [[] for _ in range(n)]
    for i in range(n):
        for c, w, dep, k0, k1 in joints:
            d = around(i, c)
            if d < w:
                groove[i].append((dep * (1.0 - d / w), k0, k1))
        for c, w, D, head in gullies:
            d = around(i, c)
            if d < w:
                cut[i].append((D * (1.0 - sst(0.35, 1.0, d / w)), head))
        for c, w, B, topz in buttresses:
            d = around(i, c)
            if d < w:
                push[i].append((B * (1.0 - sst(0.55, 1.0, d / w)), topz))
    fs = float(seed)

    def off(i, z, k, foot):
        o = (0.45 + 0.045 * (z_top - z) + A[k] + jit[k][blk[i]]
             + amp * (1.1 * nz(s[i] / 38.0, k * 3.1, fs) + 0.45 * nz(s[i] / 9.0, k * 1.7 + 0.5, fs) + 0.22 * nz(s[i] / 4.0, z / 4.0, fs + 0.3)))
        if foot:
            o -= J[k]
        for dep, k0, k1 in groove[i]:
            if k0 <= k < k1:
                o -= dep
        for D, head in cut[i]:
            o -= D * sst(head, head - 9.0, z)
        for B, topz in push[i]:
            o += B * sst(topz, topz - 7.0, z)
        return o

    zl = []
    for k in range(nb):
        zb, zt = bounds[k], bounds[k + 1]
        if k == 0:
            zl.append((zb, 0, False))
            lo = zb
        else:
            zl.append((zb + 0.06, k, True))
            zl.append((zb + 0.7, k, False))
            lo = zb + 0.7
        hi = zt - 0.06 if k < nb - 1 else zt - 0.8
        m = int((hi - lo) / 4.0)
        for j in range(1, m + 1):
            zl.append((lo + (hi - lo) * j / (m + 1), k, False))
        zl.append((hi, k, False))
    bm = bmesh.new()
    rings = []
    for z, k, foot in zl:
        ring = []
        for i in range(n):
            o = off(i, z, k, foot)
            ring.append(bm.verts.new(PL.p(pts[i][0] + nrm[i][0] * o, pts[i][1] + nrm[i][1] * o, z)))
        rings.append(ring)
    rings.append([bm.verts.new(PL.p(pts[i][0], pts[i][1], z_top)) for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    cx, cy = sum(p_[0] for p_ in pts) / n, sum(p_[1] for p_ in pts) / n
    apex = bm.verts.new(PL.p(cx, cy, z_top))
    caps = set(bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], apex)) for i in range(n))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f in caps:
            f.material_index = cap
        elif f.normal.z > 0.5:
            f.material_index = 3
        else:
            zc = (f.calc_center_median().z - G) / S
            f.material_index = shade[min(nb - 1, max(0, bisect.bisect_right(bounds, zc) - 1))]
    ob = multi(name, bm, [M['cliffA'], M['cliffB'], M['cliffC'], M['ledge'], M['summit']], smooth=True)
    mod = ob.modifiers.new('split', 'EDGE_SPLIT')
    mod.split_angle = math.radians(38.0)
    return ob


def feature(rel, a, b, c):
    return (SO[near(*Q(*rel))], a, b, TOP - c)


GULLIES = [feature(p, max(w, 1.6 * d), d * 0.8, h) for p, w, d, h in (
    ((46, 138), 6, 9, 10), ((76, 80), 8, 12, 8), ((88, 40), 5, 7, 14), ((91, -76), 7, 11, 9), ((84, -112), 5, 8, 16), ((70, -142), 8, 12, 7),
    ((40, -182), 6, 9, 12), ((-36, -194), 7, 10, 9), ((-70, -156), 6, 9, 11), ((-88, -80), 7, 12, 8), ((-86, -30), 5, 8, 15), ((-72, 52), 7, 11, 9),
    ((-52, 108), 6, 9, 12))]
BUTTRESSES = [feature(p, w, a, t) for p, w, a, t in (
    ((60, 120), 9, 6, 6), ((84, 62), 10, 7, 12), ((91, 14), 9, 6, 12), ((92, -50), 13, 13, 17), ((88, -96), 9, 7, 10), ((56, -166), 10, 7, 8),
    ((10, -200), 12, 8, 10), ((-56, -176), 9, 7, 12), ((-82, -120), 11, 8, 9), ((-90, -55), 9, 6, 14), ((-80, 20), 10, 7, 10), ((-64, 80), 9, 7, 12),
    ((-36, 140), 8, 6, 14))]
rock_mass('masadaRock', OUT, TOP, -12.0, 11, GULLIES, BUTTRESSES)
SP1 = resample(superellipse(*TP(10.0, 0.0), NT[0], NT[1], 20.0, 15.0), 0.8)
SP2 = resample(superellipse(*TP(38.0, 0.0), NT[0], NT[1], 22.0, 18.0), 0.8)
rock_mass('prowMiddle', SP1, MID - 6.0, 50.0, 23, amp=0.6, cap=3)
rock_mass('prowLower', SP2, LOW - 12.0, 30.0, 37, amp=0.7, cap=3)


# ------------------------------------------------------------------ the ground, on a grid of heights
GR, GS = 377.0, 0.8
GN = int(round(2 * GR / GS)) + 1
gx = np.linspace(-GR, GR, GN)
GSTEP = float(gx[1] - gx[0])
X, Y = np.meshgrid(gx, gx)


def nsst(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def smax(a, b, k):
    m = np.maximum(a, b)
    return m + k * np.log(np.exp((a - m) / k) + np.exp((b - m) / k))


def wav(f, seed):
    r = np.random.RandomState(seed)
    out = np.zeros_like(X)
    for k in range(4):
        a = r.uniform(0.0, math.pi)
        g = (1.0 + 0.37 * k) / f
        out += np.sin(g * math.cos(a) * X + g * math.sin(a) * Y + r.uniform(0.0, 6.3)) / (1.0 + 0.5 * k)
    return out / 2.2


def signed_dist(pts, every=2):
    P = np.array(pts[::every])
    Nn = np.array(outward(pts)[::every])
    fx, fy = X.ravel(), Y.ravel()
    D = np.empty(fx.size)
    I = np.empty(fx.size, dtype=np.int64)
    for c in range(0, fx.size, 6000):
        dx = fx[c:c + 6000, None] - P[None, :, 0]
        dy = fy[c:c + 6000, None] - P[None, :, 1]
        d2 = dx * dx + dy * dy
        ii = np.argmin(d2, axis=1)
        D[c:c + 6000] = np.sqrt(d2[np.arange(ii.size), ii])
        I[c:c + 6000] = ii
    sg = np.where((fx - P[I, 0]) * Nn[I, 0] + (fy - P[I, 1]) * Nn[I, 1] < 0.0, -1.0, 1.0)
    return (D * sg).reshape(X.shape), (I * every).reshape(X.shape)


def seg_field(pts):
    """Distance to a polyline, the point along it (0 to 1 per segment, as segment index + t) for every cell."""
    best = np.full(X.shape, 1e9)
    along = np.zeros(X.shape)
    for k, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
        dx, dy = bx - ax, by - ay
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.hypot(X - ax - t * dx, Y - ay - t * dy)
        m = d < best
        best = np.where(m, d, best)
        along = np.where(m, k + t, along)
    return best, along


D_MAIN, I_MAIN = signed_dist(OUT)
D_S1, _ = signed_dist(SP1, 1)
D_S2, _ = signed_dist(SP2, 1)
DIST = np.minimum(D_MAIN, np.minimum(D_S1, D_S2))
CF_PT = np.array([62.0 + 64.0 * max(0.0, -nx) ** 1.5 - 6.0 * max(0.0, ny) + 4.0 * nz(s / 45.0, 0.0, 5.0) for (nx, ny), s in zip(NRM, SO)])
LT_PT = np.array([78.0 + 35.0 * max(0.0, nx) - 15.0 * max(0.0, ny) - 10.0 * max(0.0, -ny) for nx, ny in NRM])
RIB_PT = np.array([5.0 * nz(s / 17.0, 0.0, 3.0) + 2.0 * nz(s / 6.0, 0.0, 4.0) for s in SO])
CF, LT, RIB = CF_PT[I_MAIN], LT_PT[I_MAIN], RIB_PT[I_MAIN]
T_AP = np.clip((DIST - 3.0) / LT, 0.0, None)
TC = np.minimum(T_AP, 1.0)
PH_PT = np.array([s / 17.0 + 0.5 * nz(s / 37.0, 2.0, 7.0) for s in SO])
TRI = 1.0 - np.abs(2.0 * (PH_PT[I_MAIN] % 1.0) - 1.0)                # 0 in a ravine, 1 on a rib
Z_TALUS = CF * np.where(T_AP < 1.0, (1.0 - TC) ** 2.1, 0.0) + (RIB * 0.5 + 7.0 * (TRI - 0.45)) * np.sin(math.pi * TC ** 0.8) * CF / 70.0
for c, w, Dg, head in GULLIES:
    i = near(*at_s(c))
    ax, ay = OUT[i][0] - NRM[i][0] * Dg * 0.5, OUT[i][1] - NRM[i][1] * Dg * 0.5
    Z_TALUS = smax(Z_TALUS, CF_PT[i] + 20.0 - 0.85 * np.hypot(X - ax, Y - ay), 3.0)

SHORE = 280.0 + 9.0 * np.sin(Y / 43.0 + 1.2) + 5.0 * np.sin(Y / 16.0 + 0.4)
Z_PLAIN = 3.0 + 2.2 * wav(70.0, 1) + 0.9 * wav(22.0, 2) + 0.35 * wav(7.0, 3)
TOWARD = nsst(SHORE - 75.0, SHORE - 3.0, X)
Z_PLAIN = Z_PLAIN * (1.0 - TOWARD) + 0.45 * TOWARD
Z = smax(Z_PLAIN, Z_TALUS, 4.0)
TALUS = (T_AP < 1.0) & (Z_TALUS > Z_PLAIN + 0.5)

# the white spur in the west and the Roman ramp on it
WI = near(*at_s(S_W))
W0 = OUT[WI]
WD = unit(-0.97, 0.22)
DA = (X - W0[0]) * WD[0] + (Y - W0[1]) * WD[1]
PWD = np.abs(-(X - W0[0]) * WD[1] + (Y - W0[1]) * WD[0])
CREST = np.where(DA < 120.0, 138.0 - 33.0 / 120.0 * DA, 105.0 * np.clip(1.0 - (DA - 120.0) / 115.0, 0.0, 1.0))
SP_RIB = 1.0 - np.abs(2.0 * ((DA / 12.0 + 0.9 * wav(17.0, 41)) % 1.0) - 1.0)
Z_SPUR = CREST - 1.1 * np.maximum(0.0, PWD - 16.0) + 2.6 * (SP_RIB - 0.45) * (0.6 + 0.8 * np.clip(wav(9.0, 42), 0.0, 1.0)) * nsst(18.0, 30.0, PWD) * np.clip(CREST / 60.0, 0.0, 1.0)
Z_SPUR = np.where(DA > -20.0, Z_SPUR, -50.0)
Z = smax(Z, Z_SPUR, 5.0)
RAMP_TOP, RAMP_LEN = TOP - 6.0, 118.0
RAMP_FOOT = 105.0 + 33.0 * (1.0 - RAMP_LEN / 120.0) + 1.0
RHW = 11.0 + 6.0 * np.clip(DA / RAMP_LEN, 0.0, 1.0)
Z_RAMP = RAMP_TOP - (RAMP_TOP - RAMP_FOOT) * DA / RAMP_LEN
RILL = 1.0 - np.abs(2.0 * ((DA / 9.0 + 0.9 * wav(14.0, 43)) % 1.0) - 1.0)
Z_RAMP = Z_RAMP - 0.012 * PWD * PWD - 1.15 * np.maximum(0.0, PWD - RHW) - 1.5 * (1.0 - RILL) * (0.5 + np.clip(wav(8.0, 44), 0.0, 1.0)) * nsst(RHW, RHW + 5.0, PWD)
Z_RAMP = np.where((DA > -3.0) & (DA < RAMP_LEN + 25.0), Z_RAMP, -50.0)
RAMP = Z_RAMP > Z - 0.3
Z = np.maximum(Z, Z_RAMP)

# the Snake Path's slope in the east, up to a landing under the gate
GI_ = near(*at_s(S_SG))
G0 = OUT[GI_]
ED = unit(0.9, 0.43)
EP = (-ED[1], ED[0])
DE = (X - G0[0]) * ED[0] + (Y - G0[1]) * ED[1]
PE = -(X - G0[0]) * ED[1] + (Y - G0[1]) * ED[0]


def snake_crest(d):
    return np.where(d < 8.0, TOP - 9.0, (TOP - 9.0) * np.clip(1.0 - (d - 8.0) / 182.0, 0.0, 1.0) ** 1.6)


APE = np.abs(PE)
CREST_SN = snake_crest(DE)
SN_RIB = 1.0 - np.abs(2.0 * ((DE / 13.0 + 0.9 * wav(19.0, 31)) % 1.0) - 1.0)
Z_SN = CREST_SN - np.where(APE < 32.0, APE * APE / 70.0, 14.6 + 0.92 * (APE - 32.0))
Z_SN = Z_SN + 2.6 * (SN_RIB - 0.45) * (0.6 + 0.8 * np.clip(wav(9.0, 33), 0.0, 1.0)) * np.clip(APE / 16.0, 0.0, 1.0) * np.clip(CREST_SN / 120.0, 0.0, 1.0)
Z_SN = np.where(DE > -10.0, Z_SN, -50.0)
Z = smax(Z, Z_SN, 6.0)
SNAKE_SLOPE = (Z_SN > Z - 3.0) & (DE > 4.0)

# the wadi in the south
WADI = [(-230.0, -212.0), (-138.0, -268.0), (-36.0, -296.0), (74.0, -282.0), (166.0, -236.0), (240.0, -190.0), (312.0, -156.0)]
WD_D, _ = seg_field(WADI)
WADI_W = 13.0 + 4.0 * wav(30.0, 9)
Z = Z - 2.6 * (1.0 - nsst(0.0, WADI_W, WD_D)) * nsst(0.9, 1.0, T_AP)
IN_WADI = (WD_D < WADI_W - 3.0) & (T_AP > 0.95)


# flat pads: the visitor centre, its parking, the camps
def pad(cx, cy, hw, hd, ang, margin=8.0, level=None):
    global Z
    c, s_ = math.cos(ang), math.sin(ang)
    u = np.abs((X - cx) * c + (Y - cy) * s_)
    v = np.abs(-(X - cx) * s_ + (Y - cy) * c)
    inside = (u < hw) & (v < hd)
    lv = float(np.mean(Z[inside])) if level is None else level
    m = (1.0 - nsst(hw, hw + margin, u)) * (1.0 - nsst(hd, hd + margin, v))
    Z = Z * (1.0 - m) + lv * m
    return lv, inside


VC_Z, _ = pad(180.0, -148.0, 32.0, 25.0, 0.0, 10.0)
LS = (160.0, -140.0)                                                 # the cable car's lower station
pad(LS[0], LS[1], 13.0, 12.0, 0.0, 6.0, level=VC_Z)
CAMP_NE = (185.0, 170.0, 30.0, 25.0, 0.18)
CAMP_NW = (-205.0, 140.0, 28.0, 24.0, -0.22)
pad(CAMP_NE[0], CAMP_NE[1], CAMP_NE[2] + 2.0, CAMP_NE[3] + 2.0, CAMP_NE[4], 10.0)
pad(CAMP_NW[0], CAMP_NW[1], CAMP_NW[2] + 2.0, CAMP_NW[3] + 2.0, CAMP_NW[4], 10.0)
PLAZA = (X > 148.0) & (X < 196.0) & (Y > -168.0) & (Y < -122.0)

# the road from the parking to the edge


# the Snake Path: switchbacks up its slope, each cut level across it
def sample(Zg, x, y):
    fx_, fy_ = (x + GR) / GSTEP, (y + GR) / GSTEP
    i, j = int(math.floor(fx_)), int(math.floor(fy_))
    i, j = max(0, min(GN - 2, i)), max(0, min(GN - 2, j))
    tx, ty = fx_ - i, fy_ - j
    return float((Zg[j, i] * (1 - tx) + Zg[j, i + 1] * tx) * (1 - ty) + (Zg[j + 1, i] * (1 - tx) + Zg[j + 1, i + 1] * tx) * ty)


def crest_at(d):
    return float(snake_crest(np.array(d)))


ZIGS = [(6.0, 0.0)]
d, side = 9.0, 1
while True:
    w = 10.0 + 14.0 * min(1.0, d / 120.0)
    slope = max(0.15, (crest_at(d) - crest_at(d + 2.0)) / 2.0)
    d += max(0.62 * w / slope, 4.6)
    if d > 186.0:
        break
    ZIGS.append((d, side * w))
    side = -side
SNAKE = []
for d, p in ZIGS:
    x, y = G0[0] + ED[0] * d + EP[0] * p, G0[1] + ED[1] * d + EP[1] * p
    SNAKE.append((x, y, sample(Z, x, y) if d > 7.0 else TOP - 9.0))
for x, y in ((236.0, 40.0), (238.0, 10.0), (235.0, -20.0), (228.0, -50.0), (218.0, -78.0), (206.0, -102.0), (194.0, -120.0)):
    SNAKE.append((x, y, sample(Z, x, y)))
SNAKE.append((186.0, -130.0, VC_Z))
SN_D, SN_A = seg_field([(x, y) for x, y, _ in SNAKE])
SZ = np.array([z for _, _, z in SNAKE])
k_ = np.clip(np.floor(SN_A).astype(np.int64), 0, len(SNAKE) - 2)
ZP = SZ[k_] + (SZ[k_ + 1] - SZ[k_]) * (SN_A - k_)
HW = 2.4
Z = np.where(SN_D < HW + 2.4, ZP + (Z - ZP) * nsst(HW, HW + 2.4, SN_D), Z)
ON_TRAIL = SN_D < HW - 0.2

# the plateau's inside stays under the summit, and every rise comes down to the turf before the rim
Z = np.where(DIST < -4.0, np.minimum(Z, TOP - 6.0), Z)
RR = np.hypot(X, Y)
Z = Z * (1.0 - nsst(REACH - 40.0, REACH - 2.0, RR))

# the Dead Sea: level water, salt crusted in its shallows; the salt-white shore
SEA = X > SHORE
SALT = SEA & (X < SHORE + 30.0) & (wav(9.0, 21) + 0.5 * wav(3.5, 22) > 0.35 + 0.03 * (X - SHORE))
Z = np.where(SEA, np.where(SALT, 0.32, 0.0), Z)
CLS = np.zeros(X.shape, dtype=np.int64)                            # 0 desert
CLS[wav(18.0, 11) + 0.4 * wav(6.0, 12) > 0.42] = 1                 # gravel
CLS[TALUS | SNAKE_SLOPE] = 2                                       # scree
CLS[(Z_SPUR > Z_PLAIN + 1.5) & (Z_SPUR > Z - 4.0)] = 2             # the white spur's flanks
CLS[TALUS & (T_AP > 0.04) & (T_AP < 0.6) & (TRI > 0.78)] = 3       # rock ribs
CLS[RAMP] = 6
CLS[(DA > 0.0) & (DA < RAMP_LEN) & (PWD < 2.2)] = 5                 # the path up the ramp
CLS[IN_WADI] = 4
CLS[PLAZA] = 12
CLS[ON_TRAIL] = 5
CLS[(~SEA) & (X > SHORE - 10.0 - 4.0 * wav(8.0, 23))] = 8
CLS[SEA] = 11
CLS[SEA & (X < SHORE + 46.0 + 8.0 * wav(14.0, 24))] = 10
CLS[SALT] = 9
GMATS = [M['desert'], M['gravel'], M['scree'], M['outcrop'], M['wadi'], M['trail'], M['rampEarth'], M['asphalt'], M['saltShore'], M['salt'],
         M['seaShallow'], M['seaDeep'], M['plaza']]
ZL = Z.tolist()
CL = CLS.tolist()


def gz(x, y):
    fx_, fy_ = (x + GR) / GSTEP, (y + GR) / GSTEP
    i, j = int(fx_), int(fy_)
    i, j = max(0, min(GN - 2, i)), max(0, min(GN - 2, j))
    tx, ty = fx_ - i, fy_ - j
    r0, r1 = ZL[j], ZL[j + 1]
    return (r0[i] * (1 - tx) + r0[i + 1] * tx) * (1 - ty) + (r1[i] * (1 - tx) + r1[i + 1] * tx) * ty


def height(x, y):
    return gz(x / S, y / S) * S


def pick(z, nzv, x, y):
    i = max(0, min(GN - 1, int(round((x / S + GR) / GSTEP))))
    j = max(0, min(GN - 1, int(round((y / S + GR) / GSTEP))))
    c = CL[j][i]
    if c in (0, 1, 2) and nzv < 0.72:
        return 3
    if c == 5 and nzv < 0.6:
        return 2
    return c


ground_tile(height, GMATS, pick, rings=420, segs=1300)


# ------------------------------------------------------------------ building pieces
def obox(role, x, y, z0, z1, length, thick, ang):
    K.turned_box(role, x, y, length, thick, z0, z1, ang)


def beam(role, a, b, t):
    pa, pb = PL.p(*a), PL.p(*b)
    d = pb - pa
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=Matrix.Translation((pa + pb) / 2) @ rot @ Matrix.Diagonal((t * S, t * S, d.length, 1.0)))


def wall(a, b, z0, h, t=1.4, doors=(), wins=(), rough=0.24, role='wall', rr=rng, lintels=True, ext=None):
    """A ruined wall of coursed rubble from a to b (its ends run on by half its thickness, to close the corners), its
    top broken into stretches of their own height; doors (along, width, height) and windows (along, width, sill, head)
    go right through it, framed in dressed stone: jambs standing proud of both faces, a threshold, sills and lintels."""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    if L < 0.5:
        return
    ux, uy = (bx - ax) / L, (by - ay) / L
    ang = math.atan2(uy, ux)

    def pt(u):
        return ax + ux * u, ay + uy * u

    def piece(u0, u1, zb, zt, rl=role, th=t):
        if u1 - u0 > 0.05 and zt - zb > 0.05:
            x, y = pt((u0 + u1) / 2)
            obox(rl, x, y, zb, zt, u1 - u0, th, ang)

    def stretch(u0, u1):
        u = u0
        while u < u1 - 0.05:
            v = min(u1, u + rr.uniform(2.5, 6.0))
            if u1 - v < 1.2:
                v = u1
            hh = h * (1.0 - rough * rr.random() ** 2)
            if rr.random() < 0.05:
                hh = h * rr.uniform(0.35, 0.55)
            piece(u - 0.02, v + 0.02, z0, z0 + hh)
            u = v
    ops = sorted([(c, w, 0.0, hd, 'door') for c, w, hd in doors] + [(c, w, sl, hd, 'win') for c, w, sl, hd in wins])
    ext = t / 2 - 0.03 if ext is None else ext
    u = -ext
    for c, w, lo, hi, kind in ops:
        stretch(u, c - w / 2)
        top = h * (1.0 - rough * 0.5 * rr.random())
        x, y = pt(c)
        if kind == 'door':
            if lintels and top > hi + 1.4:
                piece(c - w / 2, c + w / 2, z0 + hi + 0.9, z0 + top)
                obox('dressed', x, y, z0 + hi, z0 + hi + 0.9, w + 1.0, t + 0.24, ang)
            obox('dressed', x, y, z0 - 0.2, z0 + 0.85, w + 0.3, t + 0.3, ang)
            for sgn in (-1, 1):
                jx, jy = pt(c + sgn * (w / 2 + 0.28))
                obox('dressed', jx, jy, z0, z0 + min(hi + 0.02, top), 0.56, t + 0.24, ang)
        else:
            piece(c - w / 2, c + w / 2, z0, z0 + lo)
            piece(c - w / 2, c + w / 2, z0 + hi + 0.7, z0 + top)
            obox('dressed', x, y, z0 + lo - 0.3, z0 + lo + 0.12, w + 0.7, t + 0.5, ang)
            obox('dressed', x, y, z0 + hi, z0 + hi + 0.7, w + 0.9, t + 0.2, ang)
            for sgn in (-1, 1):
                jx, jy = pt(c + sgn * (w / 2 + 0.2))
                obox('dressed', jx, jy, z0 + lo, z0 + hi, 0.4, t + 0.16, ang)
        u = c + w / 2
    stretch(u, L + ext)


def frame(cx, cy, ang):
    c, s_ = math.cos(ang), math.sin(ang)
    return lambda u, v: (cx + c * u - s_ * v, cy + s_ * u + c * v)


def block(cx, cy, w, d, ang, h, t=1.5, doors=None, wins=None, inner=(), role='wall', z0=ZW, rr=rng):
    """A ruined building: its four walls (0 south, 1 east, 2 north, 3 west, in its own frame), doors and windows by
    side as (fraction along, width, height) and (fraction along, width, sill, head), inner walls as
    ((u0, v0), (u1, v1), doors)."""
    f = frame(cx, cy, ang)
    c = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    doors, wins = doors or {}, wins or {}
    for k in range(4):
        (u0, v0), (u1, v1) = c[k], c[(k + 1) % 4]
        L = math.hypot(u1 - u0, v1 - v0)
        wall(f(u0, v0), f(u1, v1), z0, h, t, [(fr * L, wd, ht) for fr, wd, ht in doors.get(k, ())],
             [(fr * L, wd, sl, hd) for fr, wd, sl, hd in wins.get(k, ())], role=role, rr=rr)
    for (u0, v0), (u1, v1), dd in inner:
        L = math.hypot(u1 - u0, v1 - v0)
        wall(f(u0, v0), f(u1, v1), z0, h * 0.92, t * 0.85, [(fr * L, wd, ht) for fr, wd, ht in dd], role=role, rr=rr)
    return f


def column_at(x, y, z0, h, r, role='plaster', cap='dressed'):
    bm = K.bm(role)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r * S, radius2=r * 0.86 * S, depth=h * 0.86 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + h * 0.08 - 0.1 + h * 0.43)))
    bmesh.ops.create_cone(K.bm(cap), cap_ends=True, segments=12, radius1=r * 0.9 * S, radius2=r * 1.35 * S, depth=h * 0.07 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + h * 0.885)))
    K.box(cap, x - r * 1.45, y - r * 1.45, x + r * 1.45, y + r * 1.45, z0 + h * 0.915, z0 + h)
    K.box(cap, x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35, z0 - 0.4, z0 + h * 0.05)
    bmesh.ops.create_cone(K.bm(cap), cap_ends=True, segments=12, radius1=r * 1.3 * S, radius2=r * 1.02 * S, depth=h * 0.04 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + h * 0.065)))


def ring_wall(cx, cy, r, z0, h, t, a0=0.0, a1=2 * math.pi, n=24, gaps=(), role='wall', rr=rng, rough=0.2):
    """A curved wall in straight stretches, gaps (angle, half width in radians) left open as doorways."""
    for k in range(n):
        a, b = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
        m = (a + b) / 2
        if any(abs((m - g + math.pi) % (2 * math.pi) - math.pi) < hw for g, hw in gaps):
            continue
        p0, p1 = (cx + r * math.cos(a), cy + r * math.sin(a)), (cx + r * math.cos(b), cy + r * math.sin(b))
        L = math.dist(p0, p1) + t * 0.35
        obox(role, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z0, z0 + h * (1.0 - rough * rr.random() ** 2), L, t, math.atan2(p1[1] - p0[1], p1[0] - p0[0]))


def stairs(a, b, z0, z1, width, n, role='dressed', base=None):
    """n steps from a (at z0) up to b (at z1), each a block down to `base`."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    L = math.dist(a, b)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        x, y = a[0] + (b[0] - a[0]) * (t0 + t1) / 2, a[1] + (b[1] - a[1]) * (t0 + t1) / 2
        top = z0 + (z1 - z0) * (k + 1) / n
        obox(role, x, y, (z0 - 2.0) if base is None else base, top, L / n + 0.05, width, ang)


# ------------------------------------------------------------------ the casemate wall round the rim, its towers and gates
GATES = sorted(g % LO for g in (S_SG, S_W, S_NW, S_S))
START, END = S_TIP + 62.0, S_TIP + LO - 62.0
marks, x, gi, count = [], START, 0, 0
gl = sorted(g if g >= START else g + LO for g in GATES)
while x < END - 6.0:
    if gi < len(gl) and gl[gi] - 5.5 < x + 20.0:
        g = gl[gi]
        if g - 5.5 > x + 6.0:
            marks.append((x, g - 5.5, 'room'))
        marks.append((g - 5.5, g + 5.5, 'gate'))
        x, gi = g + 5.5, gi + 1
        continue
    x1 = min(x + rng.uniform(12.0, 16.0), END)
    count += 1
    marks.append((x, x1, 'tower' if count % 4 == 2 else 'room'))
    x = x1
IO, II, IT = 3.2, 8.6, 14.0                                       # the outer and inner walls' lines, a tower's inner face
for s0, s1, kind in marks:
    o0, o1, i0, i1 = at_s(s0, IO), at_s(s1, IO), at_s(s0, II), at_s(s1, II)
    if kind == 'room':
        wall(o0, o1, ZW, 8.4, 1.6, ext=0.0)
        wall(i0, i1, ZW, 7.4, 1.3, doors=[(math.dist(i0, i1) / 2, 1.9, 4.6)], ext=0.0)
    elif kind == 'tower':
        t0, t1 = at_s(s0, IT), at_s(s1, IT)
        wall(o0, o1, ZW, 11.0, 1.7, wins=[(math.dist(o0, o1) / 2, 1.0, 6.5, 8.6)], rough=0.15, ext=0.0)
        wall(t0, t1, ZW, 10.5, 1.5, doors=[(math.dist(t0, t1) / 2, 2.0, 5.0)], rough=0.15)
        wall(o0, t0, ZW, 10.5, 1.4, rough=0.15)
        wall(o1, t1, ZW, 10.5, 1.4, rough=0.15)
    else:
        wall(o0, o1, ZW, 10.0, 1.8, doors=[(math.dist(o0, o1) / 2, 3.4, 6.2)], rough=0.12, ext=0.0)
        wall(i0, i1, ZW, 9.0, 1.5, doors=[(math.dist(i0, i1) / 2, 3.4, 6.0)], rough=0.12, ext=0.0)
        for e0, e1 in ((o0, i0), (o1, i1)):
            wall(e0, e1, ZW, 9.5, 1.5, rough=0.12)
        for s_ in (s0 + 1.6, s1 - 1.6):
            p0, p1 = at_s(s_, IO + 1.6), at_s(s_, II - 1.4)
            obox('dressed', (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, ZW, ZW + 1.2, math.dist(p0, p1), 1.0, math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    if kind == 'room':
        wall(o0, i0, ZW, 7.6, 1.1)
wall(at_s(END, IO), at_s(END, II), ZW, 7.6, 1.1)
# the Northern Palace's own wall across the plateau, with its gate
pa, pb = at_s(START, II), at_s(END, II)
wall(pa, pb, ZW, 7.8, 1.5, doors=[(math.dist(pa, pb) / 2, 3.0, 5.5)])

# ------------------------------------------------------------------ the Northern Palace
# the upper terrace: the rooms of the residential wing, and the curved porch of columns over the prow
block(*TP(-33.0, 0.0), 16.0, 22.0, math.atan2(NT[1], NT[0]), 9.0, 1.5,
      doors={1: [(0.25, 2.0, 4.4), (0.5, 2.0, 4.4), (0.75, 2.0, 4.4)], 3: [(0.5, 2.4, 4.8)]}, wins={0: [(0.5, 1.2, 4.0, 6.2)], 2: [(0.5, 1.2, 4.0, 6.2)]},
      inner=[((-8.0, -3.0), (8.0, -3.0), [(0.5, 1.8, 4.2)]), ((-8.0, 4.5), (8.0, 4.5), [(0.5, 1.8, 4.2)])])
PC = TP(-17.0, 0.0)
PA = math.atan2(NT[1], NT[0])
ring_wall(*PC, 11.0, ZW, 1.3, 2.4, PA - math.pi / 2, PA + math.pi / 2, n=14, role='dressed', rough=0.0)
ring_wall(*PC, 11.8, ZW, 2.6, 0.9, PA - math.pi / 2, PA + math.pi / 2, n=14, role='wall', rough=0.1)
for k in range(9):
    a = PA - math.pi / 2 + math.pi * (k + 0.5) / 9
    column_at(PC[0] + 11.0 * math.cos(a), PC[1] + 11.0 * math.sin(a), ZW + 1.3, 7.2, 0.75)
for k in range(5):
    a = PA - math.pi / 2 + math.pi * (k + 0.5) / 5
    column_at(PC[0] + 6.0 * math.cos(a), PC[1] + 6.0 * math.sin(a), ZW, 7.6, 0.8)
wall(TP(-17.5, -11.5), TP(-24.5, -11.5), ZW, 6.5, 1.3)
wall(TP(-17.5, 11.5), TP(-24.5, 11.5), ZW, 6.5, 1.3)
for sg in (1, -1):                                                 # the palace's walls along the rim, either side of the prow
    for k in range(9):
        wall(at_s(S_TIP + sg * (14.0 + 5.4 * k), IO), at_s(S_TIP + sg * (14.0 + 5.4 * (k + 1)), IO), ZW, 4.2, 1.3, rough=0.3, ext=0.0)

# the middle terrace: a round drum of masonry on its spur, the round pavilion on it
MC = TP(16.0, 0.0)
cylinder('middleDrum', M['wallLight'], 12.0 * S, (MID - 0.25 - (MID - 8.0)) * S, PL.p(MC[0], MC[1], MID - 8.0), segs=48)
annulus('middleCornice', M['dressed'], 12.6 * S, 11.9 * S, PL.p(0, 0, MID - 1.35).z, PL.p(0, 0, MID - 0.25).z, segs=48, center=PL.xy(*MC))
cylinder('middleFloor', M['floor'], 11.8 * S, 0.5 * S, PL.p(MC[0], MC[1], MID - 0.45), segs=48)
for k in range(10):
    a = 2 * math.pi * (k + 0.5) / 10
    bx_, by_ = MC[0] + 12.4 * math.cos(a), MC[1] + 12.4 * math.sin(a)
    K.turned_box('wall', bx_, by_, 1.2, 1.8, MID - 7.5, MID - 1.4, a)
ring_wall(*MC, 9.5, MID, 1.0, 2.0, n=20, role='dressed', rough=0.0)
for k in range(14):
    a = 2 * math.pi * k / 14
    column_at(MC[0] + 9.5 * math.cos(a), MC[1] + 9.5 * math.sin(a), MID + 1.0, 6.8, 0.68)
ring_wall(*MC, 5.0, MID, 6.8, 1.4, n=16, gaps=((PA, 0.32),), rough=0.15)
ring_wall(*MC, 12.0, MID, 1.3, 0.8, n=32, gaps=((PA + math.pi, 0.5),), role='wall', rough=0.1)

# the lower terrace: a square platform on tall buttressed walls, the colonnaded hall on it
LC = TP(40.0, 0.0)
LF = frame(*LC, PA)
corners = [LF(-15.0, -15.0), LF(15.0, -15.0), LF(15.0, 15.0), LF(-15.0, 15.0)]
K.solid('wallLight', corners, LOW - 13.0, LOW - 0.25)
K.band('dressed', corners, LOW - 1.4, LOW - 0.25, 0.6)
K.band('dressed', corners, LOW - 2.4, LOW - 1.4, 0.3)
K.solid('floor', [LF(-14.6, -14.6), LF(14.6, -14.6), LF(14.6, 14.6), LF(-14.6, 14.6)], LOW - 0.6, LOW + 0.05)
LSQ = [(-15.0, -15.0), (15.0, -15.0), (15.0, 15.0), (-15.0, 15.0)]
for k in range(4):                                                  # buttress piers up the retaining walls
    (u0, v0), (u1, v1) = LSQ[k], LSQ[(k + 1) % 4]
    a_, b_ = LF(u0, v0), LF(u1, v1)
    ang_ = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
    nu, nv = (v1 - v0) / 30.0, -(u1 - u0) / 30.0
    for j in range(1, 6):
        t_ = j / 6
        px, py = LF(u0 + (u1 - u0) * t_ + nu * 0.5, v0 + (v1 - v0) * t_ + nv * 0.5)
        K.turned_box('wall', px, py, 1.6, 1.4, LOW - 12.5, LOW - 2.45, ang_)
for k in range(16):                                                 # the hall's peristyle
    side_, j = divmod(k, 4)
    u, v = [(-9.0 + 4.5 * j, -9.0), (9.0, -9.0 + 4.5 * j), (9.0 - 4.5 * j, 9.0), (-9.0, 9.0 - 4.5 * j)][side_]
    column_at(*LF(u, v), LOW, 9.0, 0.8)
for (u0, v0), (u1, v1) in (((-9.0, -9.0), (9.0, -9.0)), ((-9.0, -9.0), (-9.0, 9.0))):
    a_, b_ = LF(u0, v0), LF(u1, v1)
    obox('dressed', (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2, LOW + 8.95, LOW + 10.1, math.dist(a_, b_) + 2.4, 1.8, math.atan2(b_[1] - a_[1], b_[0] - a_[0]))
for k in range(4):                                                  # its parapet, open to the west where the stair comes down
    a_, b_ = LF(*[(-14.3, -14.3), (14.3, -14.3), (14.3, 14.3), (-14.3, 14.3)][k]), LF(*[(14.3, -14.3), (14.3, 14.3), (-14.3, 14.3), (-14.3, -14.3)][k])
    wall(a_, b_, LOW - 0.3, 1.5, 0.9, doors=[(math.dist(a_, b_) / 2, 2.6, 3.0)] if k == 3 else (), rough=0.1)
wall(LF(-9.0, -13.0), LF(-9.0, -10.6), LOW - 0.3, 3.0, 0.8)


# ------------------------------------------------------------------ the ruins on the summit
def W(e0, n0, e1, n1, h, t=1.3, doors=(), wins=(), role='wall', rough=0.24):
    wall(Q(e0, n0), Q(e1, n1), ZW, h, t, doors, wins, rough=rough, role=role)


# the storehouses: two blocks of long rooms either side of a street, a doorway into each
for k in range(9):
    n_ = 86.0 + 5.0 * k
    W(-30.0, n_, -3.0, n_, 7.6)
    W(5.0, n_, 32.0, n_, 7.6)
W(-30.0, 86.0, -30.0, 126.0, 7.8)
W(32.0, 86.0, 32.0, 126.0, 7.8)
for k in range(8):
    n0_, n1_ = 86.0 + 5.0 * k, 91.0 + 5.0 * k
    W(-3.0, n0_, -3.0, n1_, 7.4, doors=[(2.5, 1.9, 4.4)])
    W(5.0, n0_, 5.0, n1_, 7.4, doors=[(2.5, 1.9, 4.4)])

# the bathhouse: a colonnaded court, the rooms behind it and the caldarium's pillars
BF = block(*Q(-21.0, 68.0), 30.0, 24.0, 0.0, 9.0, 1.5, doors={0: [(0.3, 2.6, 4.8)], 3: [(0.7, 2.2, 4.4)]},
           wins={1: [(0.3, 1.1, 4.5, 6.6), (0.7, 1.1, 4.5, 6.6)], 2: [(0.25, 1.1, 4.8, 6.8), (0.6, 1.1, 4.8, 6.8)]},
           inner=[((-15.0, 0.0), (15.0, 0.0), [(0.2, 2.2, 4.4), (0.55, 2.0, 4.4)]), ((0.0, 0.0), (0.0, 12.0), [(0.5, 1.9, 4.2)]),
                  ((7.5, 0.0), (7.5, 12.0), [(0.5, 1.9, 4.2)])])
K.solid('floor', [BF(-14.2, -11.2), BF(14.2, -11.2), BF(14.2, -0.8), BF(-14.2, -0.8)], ZW, TOP + 0.08)
for u in (-11.0, -6.6, -2.2, 2.2, 6.6, 11.0):
    column_at(*BF(u, -8.6), TOP, 6.4, 0.6)
for u in (-11.0, 11.0):
    for v in (-5.6, -3.0):
        column_at(*BF(u, v), TOP, 6.4, 0.6)
for i in range(4):
    for j in range(6):
        x_, y_ = BF(9.2 + 1.65 * i, 1.4 + 1.75 * j)
        K.box('wallLight', x_ - 0.45, y_ - 0.45, x_ + 0.45, y_ + 0.45, ZW, TOP + 1.9)
K.solid('floor', [BF(8.4, 7.6), BF(14.2, 7.6), BF(14.2, 11.2), BF(8.4, 11.2)], TOP + 1.9, TOP + 2.35)

# the synagogue: its benches stepping up round three walls, its columns
block(*Q(-59.0, 36.0), 14.0, 16.0, 0.0, 7.8, 1.4, doors={1: [(0.5, 2.2, 4.4)]}, wins={2: [(0.5, 1.0, 4.2, 6.0)]})
for k, (d0, hh) in enumerate(((2.6, 0.55), (1.8, 1.1), (1.0, 1.65))):
    e0, e1, n0, n1 = -66.0 + 0.7, -52.0 - 0.7, 28.0 + 0.7, 44.0 - 0.7
    K.box('dressed', *Q(e0, n1 - d0), *Q(e1 - 2.6, n1), ZW, TOP + hh)
    K.box('dressed', *Q(e0, n0), *Q(e1 - 2.6, n0 + d0), ZW, TOP + hh)
    K.box('dressed', *Q(e0, n0 + d0 + 0.01), *Q(e0 + d0, n1 - d0 - 0.01), ZW, TOP + hh)
for e, n in ((-58.5, 32.5), (-58.5, 39.5), (-55.0, 32.5), (-55.0, 36.0), (-55.0, 39.5)):
    column_at(*Q(e, n), TOP, 6.0, 0.55)

# the Byzantine church: its nave, the apse, the narthex
block(*Q(-22.0, 16.0), 24.0, 12.0, 0.0, 10.0, 1.4, doors={3: [(0.5, 2.4, 5.0)], 0: [(0.3, 2.0, 4.4)], 1: [(0.5, 5.6, 7.4)]},
      wins={0: [(0.55, 1.1, 6.0, 8.2), (0.8, 1.1, 6.0, 8.2)], 2: [(0.25, 1.1, 6.0, 8.2), (0.5, 1.1, 6.0, 8.2), (0.75, 1.1, 6.0, 8.2)]})
ring_wall(*Q(-10.0, 16.0), 5.0, ZW, 9.0, 1.4, -math.pi / 2, math.pi / 2, n=10, rough=0.12)
W(-34.6, 10.0, -42.0, 10.0, 7.0)
W(-42.0, 10.0, -42.0, 22.0, 7.0, doors=[(6.0, 2.2, 4.4)])
W(-42.0, 22.0, -34.6, 22.0, 7.0)

# the Western Palace round its courtyard
WF = block(*Q(-56.0, -37.0), 40.0, 42.0, 0.0, 9.5, 1.6, doors={2: [(0.3, 2.6, 5.0)], 1: [(0.5, 2.4, 4.8)]},
           wins={0: [(0.2, 1.2, 4.8, 7.0), (0.5, 1.2, 4.8, 7.0), (0.8, 1.2, 4.8, 7.0)], 1: [(0.2, 1.2, 4.8, 7.0), (0.8, 1.2, 4.8, 7.0)],
                 2: [(0.6, 1.2, 4.8, 7.0), (0.85, 1.2, 4.8, 7.0)], 3: [(0.3, 1.2, 4.8, 7.0), (0.7, 1.2, 4.8, 7.0)]},
           inner=[((-6.0, -6.0), (8.0, -6.0), [(0.5, 2.4, 4.6)]), ((8.0, -6.0), (8.0, 6.0), [(0.5, 2.2, 4.4)]), ((8.0, 6.0), (-6.0, 6.0), [(0.5, 2.4, 4.6)]),
                  ((-6.0, 6.0), (-6.0, -6.0), [(0.5, 2.2, 4.4)]), ((1.0, -6.0), (1.0, -21.0), [(0.5, 1.9, 4.2)]), ((-20.0, 0.0), (-6.0, 0.0), [(0.5, 1.9, 4.2)]),
                  ((8.0, 0.0), (20.0, 0.0), [(0.5, 1.9, 4.2)]), ((1.0, 6.0), (1.0, 21.0), [(0.5, 1.9, 4.2)]), ((-20.0, -12.0), (-9.0, -12.0), [(0.4, 1.9, 4.2)]),
                  ((8.0, 12.0), (20.0, 12.0), [(0.5, 1.9, 4.2)]), ((-14.0, 6.0), (-14.0, 21.0), [(0.5, 1.9, 4.2)])])
for u, v in ((-3.0, -3.0), (5.0, -3.0), (-3.0, 3.0), (5.0, 3.0)):
    column_at(*WF(u, v), TOP, 6.2, 0.55)

# the small palaces, the dwellings, the southern citadel and the columbarium
HOUSES = (((24.0, 41.0), 24.0, 22.0, 0.0, 8.0), ((46.0, -2.0), 24.0, 24.0, 0.05, 8.0), ((26.0, -45.0), 24.0, 22.0, -0.04, 7.6),
          ((-33.0, -122.0), 22.0, 20.0, 0.03, 7.0), ((36.0, -108.0), 24.0, 20.0, -0.05, 7.2), ((0.0, -80.0), 20.0, 16.0, 0.02, 6.8),
          ((52.0, -70.0), 18.0, 18.0, -0.03, 6.8), ((22.0, 70.0), 18.0, 14.0, 0.0, 7.0))
for k, ((e, n), w, d, ang, h) in enumerate(HOUSES):
    hr = random.Random(900 + k)
    block(*Q(e, n), w, d, ang, h, 1.4, rr=hr,
          doors={hr.randrange(4): [(hr.uniform(0.3, 0.7), 2.2, 4.4)], 3: [(0.5, 2.0, 4.2)]},
          wins={1: [(0.3, 1.1, 4.0, 6.0), (0.7, 1.1, 4.0, 6.0)], 2: [(hr.uniform(0.3, 0.7), 1.1, 4.0, 6.0)]},
          inner=[((-w / 2, -d / 2 + d * 0.45), (w * 0.1, -d / 2 + d * 0.45), [(0.5, 1.9, 4.2)]),
                 ((w * 0.1, -d / 2), (w * 0.1, d / 2), [(0.3, 1.9, 4.2), (0.75, 1.9, 4.2)])])
block(*Q(-3.0, -172.0), 18.0, 16.0, 0.0, 10.5, 1.7, doors={2: [(0.5, 2.4, 5.0)]}, wins={0: [(0.3, 1.0, 6.0, 8.2), (0.7, 1.0, 6.0, 8.2)], 1: [(0.5, 1.0, 6.0, 8.2)],
                                                       3: [(0.5, 1.0, 6.0, 8.2)]}, inner=[((-9.0, 0.0), (9.0, 0.0), [(0.5, 2.0, 4.4)])])
ring_wall(*Q(-30.0, -84.0), 7.0, ZW, 8.0, 1.5, n=22, gaps=((0.0, 0.25),))
ring_wall(*Q(-30.0, -84.0), 3.2, ZW, 5.0, 1.2, n=12, gaps=((0.0, 0.5),))

# the stair from the ramp's head up to the West Gate
RT = (W0[0] + WD[0] * 9.0, W0[1] + WD[1] * 9.0)
stairs(RT, (W0[0] - WD[0] * 1.6, W0[1] - WD[1] * 1.6), gz(*RT) - 0.2, TOP + 0.2, 5.0, 10, base=gz(*RT) - 5.0)


# ------------------------------------------------------------------ the Snake Path: stone edging down its outer side, the stair to its gate
def strip(role, pts, half):
    """A low wall along a line: (x, y, foot, top) at each point, half its width at the foot, battered."""
    bm = K.bm(role)
    rows = []
    for k, (x, y, z0, z1) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(0, k - 1)][:2], pts[min(len(pts) - 1, k + 1)][:2]
        tx, ty = unit(bx - ax, by - ay)
        nx, ny = ty, -tx
        rows.append([bm.verts.new(PL.p(x + nx * dx, y + ny * dx, z)) for dx, z in ((half, z0), (half * 0.62, z1), (-half * 0.62, z1), (-half, z0))])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])


for (x0, y0, z0), (x1, y1, z1) in zip(SNAKE[:len(ZIGS)], SNAKE[1:len(ZIGS)]):
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 3.0:
        continue
    tx, ty = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = ty, -tx
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    sd = 1.0 if gz(mx + nx * (HW + 3.0), my + ny * (HW + 3.0)) < gz(mx - nx * (HW + 3.0), my - ny * (HW + 3.0)) else -1.0
    n_ = max(2, int(L / 2.0))
    pts = []
    for k in range(n_ + 1):
        t = 0.06 + 0.88 * k / n_
        zp = z0 + (z1 - z0) * t
        pts.append((x0 + tx * L * t + nx * sd * (HW + 0.25), y0 + ty * L * t + ny * sd * (HW + 0.25), zp - 1.0, zp + 0.75))
    strip('wall', pts, 0.5)
stairs((G0[0] + ED[0] * 7.5, G0[1] + ED[1] * 7.5), (G0[0] - ED[0] * 1.6, G0[1] - ED[1] * 1.6), TOP - 9.2, TOP + 0.2, 3.8, 11, base=TOP - 13.0)


# ------------------------------------------------------------------ the cable car
CI = near(*at_s(S_CS))
C0, CN = OUT[CI], NRM[CI]
CT = (-CN[1], CN[0])
CF_ = frame(C0[0], C0[1], math.atan2(CN[1], CN[0]))                 # u out from the cliff, v along it
K.solid('concrete', [CF_(1.0, -8.0), CF_(13.5, -8.0), CF_(13.5, 8.0), CF_(1.0, 8.0)], 170.0, 178.2)
for u0, u1, v0, v1, z0, z1 in ((1.0, 2.2, -8.0, 8.0, 178.2, 189.0), (12.5, 13.5, -7.0, -4.5, 178.2, 189.0), (12.5, 13.5, 4.5, 7.0, 178.2, 189.0),
                               (12.5, 13.5, -4.5, 4.5, 184.6, 189.0)):
    K.solid('concrete', [CF_(u0, v0), CF_(u1, v0), CF_(u1, v1), CF_(u0, v1)], z0, z1)
for sv in (-1.0, 1.0):                                              # the side walls: a band of glass set back between piers
    va, vb = sorted((sv * 7.0, sv * 8.0))
    for u0, u1, z0, z1 in ((1.0, 13.5, 178.2, 181.6), (1.0, 13.5, 186.0, 189.0), (1.0, 2.2, 181.6, 186.0), (5.6, 6.4, 181.6, 186.0),
                           (9.4, 10.2, 181.6, 186.0), (12.5, 13.5, 181.6, 186.0)):
        K.solid('concrete', [CF_(u0, va), CF_(u1, va), CF_(u1, vb), CF_(u0, vb)], z0, z1)
    gv = sorted((sv * 7.25, sv * 7.45))
    K.solid('window', [CF_(2.2, gv[0]), CF_(12.5, gv[0]), CF_(12.5, gv[1]), CF_(2.2, gv[1])], 181.6, 186.0)
    sl = sorted((sv * 7.4, sv * 8.35))
    K.solid('concrete', [CF_(1.0, sl[0]), CF_(13.5, sl[0]), CF_(13.5, sl[1]), CF_(1.0, sl[1])], 181.3, 181.75)
    for u in (3.9, 7.9, 11.4):
        K.solid('steel', [CF_(u - 0.12, gv[0] - 0.1), CF_(u + 0.12, gv[0] - 0.1), CF_(u + 0.12, gv[1] + 0.1), CF_(u - 0.12, gv[1] + 0.1)], 181.6, 186.0)
K.solid('concrete', [CF_(0.5, -9.2), CF_(15.0, -9.2), CF_(15.0, 9.2), CF_(0.5, 9.2)], 189.0, 190.4)
K.band('steel', [CF_(0.5, -9.2), CF_(15.0, -9.2), CF_(15.0, 9.2), CF_(0.5, 9.2)], 189.1, 189.6, 0.15)
K.solid('steel', [CF_(10.6, -3.8), CF_(12.4, -3.8), CF_(12.4, 3.8), CF_(10.6, 3.8)], 178.2, 183.0)
stairs(CF_(4.0, -9.4), CF_(-1.8, -17.5), 190.2, TOP + 0.2, 3.0, 6, base=176.0)
P_TOP = CF_(13.5, 0.0)
Z_TOPC = 183.6
ANGC = math.atan2(P_TOP[1] - LS[1], P_TOP[0] - LS[0])
FS = frame(LS[0], LS[1], ANGC)
P_LOW = FS(10.0, 0.0)
Z_LOWC = VC_Z + 8.6
DX, DY = P_LOW[0] - P_TOP[0], P_LOW[1] - P_TOP[1]
SPAN = math.hypot(DX, DY)
UX, UY = DX / SPAN, DY / SPAN
VX, VY = -UY, UX
best_t, best_c = 0.6, -1e9
for k in range(1, 100):
    t = k / 100
    clear = gz(P_TOP[0] + DX * t, P_TOP[1] + DY * t) - (Z_TOPC + (Z_LOWC - Z_TOPC) * t)
    if 0.3 < t < 0.8 and clear > best_c:
        best_t, best_c = t, clear
TP_ = best_t
PYL = (P_TOP[0] + DX * TP_, P_TOP[1] + DY * TP_)
PYL_G = gz(*PYL)
Z_PYL = max(Z_TOPC + (Z_LOWC - Z_TOPC) * TP_ + 2.0, PYL_G + 26.0)
print('cable: span', round(SPAN, 1), 'pylon at', round(TP_, 2), 'ground', round(PYL_G, 1), 'top', round(Z_PYL, 1))


def cable_z(t):
    if t <= TP_:
        u = t / TP_
        return Z_TOPC + (Z_PYL - Z_TOPC) * u - 0.03 * SPAN * TP_ * 4.0 * u * (1.0 - u)
    u = (t - TP_) / (1.0 - TP_)
    return Z_PYL + (Z_LOWC - Z_PYL) * u - 0.03 * SPAN * (1.0 - TP_) * 4.0 * u * (1.0 - u)


low = min(gz(P_TOP[0] + DX * k / 200, P_TOP[1] + DY * k / 200) + 12.0 - cable_z(k / 200) for k in range(5, 196))
print('cable: least clearance for the cabins', round(-low, 1))
for lat in (-3.4, 3.4):
    for sub in (-0.6, 0.6):
        tube(f'trackRope{lat}{sub}', M['cable'], [PL.p(P_TOP[0] + DX * k / 60 + VX * (lat + sub), P_TOP[1] + DY * k / 60 + VY * (lat + sub), cable_z(k / 60)) for k in range(61)], 0.3 * S)
    tube(f'haulRope{lat}', M['cable'], [PL.p(P_TOP[0] + DX * k / 60 + VX * lat, P_TOP[1] + DY * k / 60 + VY * lat, cable_z(k / 60) - 1.1) for k in range(61)], 0.2 * S)
# the steel pylon: four legs leaning in, braced in panels, its head carrying the saddles
PA_ = math.atan2(UY, UX)
PF = frame(PYL[0], PYL[1], PA_)
h_ = Z_PYL - 1.6 - (PYL_G - 1.0)
for i in range(4):
    a_, b_ = [(-1, -1), (1, -1), (1, 1), (-1, 1)][i], [(-1, -1), (1, -1), (1, 1), (-1, 1)][(i + 1) % 4]
    beam('pylon', (*PF(a_[0] * 4.2, a_[1] * 3.4), PYL_G - 1.0), (*PF(a_[0] * 1.3, a_[1] * 1.3), Z_PYL - 1.6), 1.0)
    nlev = max(3, int(h_ / 5.5))
    for j in range(nlev + 1):
        f0, f1 = j / nlev, (j + 1) / nlev
        z0, z1 = PYL_G - 1.0 + h_ * f0, PYL_G - 1.0 + h_ * f1

        def at(c, f):
            return (*PF(c[0] * (4.2 + (1.3 - 4.2) * f), c[1] * (3.4 + (1.3 - 3.4) * f)), PYL_G - 1.0 + h_ * f)
        if j > 0:
            beam('pylon', at(a_, f0), at(b_, f0), 0.45)
        if j < nlev:
            beam('pylon', at(a_, f0), at(b_, f1), 0.32)
            beam('pylon', at(b_, f0), at(a_, f1), 0.32)
K.solid('pylon', [PF(-1.8, -5.6), PF(1.8, -5.6), PF(1.8, 5.6), PF(-1.8, 5.6)], Z_PYL - 1.7, Z_PYL - 0.4)
for lat in (-3.4, 3.4):
    K.solid('steel', [PF(-2.6, lat - 1.1), PF(2.6, lat - 1.1), PF(2.6, lat + 1.1), PF(-2.6, lat + 1.1)], Z_PYL - 0.45, Z_PYL - 0.05)
K.box('concrete', PYL[0] - 6.0, PYL[1] - 6.0, PYL[0] + 6.0, PYL[1] + 6.0, PYL_G - 2.0, PYL_G + 0.8)


def cabin(t, lat):
    """A cabin on its track: the carriage running on the ropes, the hanger, the body with its band of glass set
    back behind the corner posts, red below and white above."""
    x, y = P_TOP[0] + DX * t + VX * lat, P_TOP[1] + DY * t + VY * lat
    zc = cable_z(t)
    f = frame(x, y, PA_)
    zb = zc - 9.6
    K.solid('cabin', [f(-4.6, -2.3), f(4.6, -2.3), f(4.6, 2.3), f(-4.6, 2.3)], zb, zb + 1.5)
    K.solid('window', [f(-4.3, -2.0), f(4.3, -2.0), f(4.3, 2.0), f(-4.3, 2.0)], zb + 1.4, zb + 3.9)
    for u, v in ((-4.35, -2.05), (4.35, -2.05), (4.35, 2.05), (-4.35, 2.05), (-1.45, -2.05), (1.45, -2.05), (-1.45, 2.05), (1.45, 2.05), (0.0, -2.05), (0.0, 2.05)):
        px, py = f(u, v)
        K.box('cabinWhite', px - 0.25, py - 0.25, px + 0.25, py + 0.25, zb + 1.45, zb + 3.95)
    K.solid('cabinWhite', [f(-4.75, -2.45), f(4.75, -2.45), f(4.75, 2.45), f(-4.75, 2.45)], zb + 3.9, zb + 4.6)
    K.solid('cabin', [f(-4.0, -1.8), f(4.0, -1.8), f(4.0, 1.8), f(-4.0, 1.8)], zb + 4.55, zb + 5.0)
    beam('pylon', (*f(0.0, 0.0), zb + 4.9), (*f(0.0, 0.0), zc - 0.6), 0.7)
    beam('pylon', (*f(-2.8, 0.0), zb + 4.9), (*f(-1.0, 0.0), zc - 1.4), 0.4)
    beam('pylon', (*f(2.8, 0.0), zb + 4.9), (*f(1.0, 0.0), zc - 1.4), 0.4)
    K.solid('steel', [f(-3.2, -1.0), f(3.2, -1.0), f(3.2, 1.0), f(-3.2, 1.0)], zc - 1.2, zc - 0.35)
    for u in (-2.4, 2.4):
        for v in (-0.6, 0.6):
            K.blob('steel', *f(u, v), zc - 0.15, 0.45)


cabin(0.3, 3.4)
cabin(0.7, -3.4)

# the lower station: a concrete hall, its portal to the rock, a band of windows set into its sides
K.solid('concrete', [FS(-10.0, -8.4), FS(10.0, -8.4), FS(10.0, 8.4), FS(-10.0, 8.4)], VC_Z - 1.0, VC_Z + 0.4)
for u0, u1, v0, v1, z0, z1 in ((-9.6, -8.7, -7.6, 7.6, 0.4, 15.0), (-9.6, 9.6, -7.6, -6.8, 0.4, 10.0), (-9.6, 9.6, 6.8, 7.6, 0.4, 10.0),
                               (-9.6, 9.6, -7.6, -6.8, 12.6, 15.0), (-9.6, 9.6, 6.8, 7.6, 12.6, 15.0), (8.7, 9.6, -7.6, -5.0, 0.4, 15.0),
                               (8.7, 9.6, 5.0, 7.6, 0.4, 15.0), (8.7, 9.6, -5.0, 5.0, 9.6, 15.0)):
    K.solid('concrete', [FS(u0, v0), FS(u1, v0), FS(u1, v1), FS(u0, v1)], VC_Z + z0, VC_Z + z1)
for u in (-6.0, -2.0, 2.0, 6.0):
    for v0, v1 in ((-7.6, -6.8), (6.8, 7.6)):
        K.solid('concrete', [FS(u - 0.35, v0), FS(u + 0.35, v0), FS(u + 0.35, v1), FS(u - 0.35, v1)], VC_Z + 9.9, VC_Z + 12.7)
for v0, v1 in ((-7.35, -7.15), (7.15, 7.35)):
    K.solid('window', [FS(-9.6, v0), FS(9.6, v0), FS(9.6, v1), FS(-9.6, v1)], VC_Z + 9.95, VC_Z + 12.65)
K.solid('concrete', [FS(-10.4, -8.4), FS(11.4, -8.4), FS(11.4, 8.4), FS(-10.4, 8.4)], VC_Z + 15.0, VC_Z + 16.2)
cylinder('bullwheel', M['steel'], 3.2 * S, 0.6 * S, PL.p(*FS(4.0, 0.0), VC_Z + 7.6), segs=32)

# ------------------------------------------------------------------ the visitor centre: the hall, glazed behind its piers, the shaded plaza
VZ = VC_Z
E0, E1, N0, N1 = 192.0, 214.0, -170.0, -134.0                       # the hall: stone walls, tall windows set back in them
K.box('concrete', E0 - 0.5, N0 - 0.5, E1 + 0.5, N1 + 0.5, VZ - 1.0, VZ + 0.5)


def hall_wall(fixed, out, a0, a1, centres, along_e, door=None):
    """One wall of the hall, its outer face at `fixed`, `out` the way out (+1 or -1): solid below and above
    the windows, piers between them, the glass 0.8 back from the face, a sill standing out under each."""
    def bx(role, u0, u1, d0, d1, z0, z1):
        f0, f1 = sorted((fixed - out * d0, fixed - out * d1))
        if along_e:
            K.box(role, u0, f0, u1, f1, VZ + z0, VZ + z1)
        else:
            K.box(role, f0, u0, f1, u1, VZ + z0, VZ + z1)
    if door is None:
        bx('clad', a0, a1, 0.0, 1.2, 0.5, 1.2)
    else:
        bx('clad', a0, door - 1.1, 0.0, 1.2, 0.5, 1.2)
        bx('clad', door + 1.1, a1, 0.0, 1.2, 0.5, 1.2)
        bx('window', door - 1.1, door + 1.1, 0.8, 1.0, 0.5, 1.2)
    bx('clad', a0, a1, 0.0, 1.2, 8.6, 10.7)
    edges = [a0] + [e for c in centres for e in (c - 1.1, c + 1.1)] + [a1]
    for k in range(0, len(edges), 2):
        bx('clad', edges[k], edges[k + 1], 0.0, 1.2, 1.2, 8.6)
    for c in centres:
        bx('window', c - 1.1, c + 1.1, 0.8, 1.0, 1.2, 8.6)
        bx('steel', c - 1.1, c + 1.1, 0.72, 1.06, 5.5, 5.7)
        if c != door:
            bx('concrete', c - 1.35, c + 1.35, -0.32, 0.9, 1.0, 1.25)
        bx('concrete', c - 1.25, c + 1.25, -0.12, 0.6, 8.6, 8.85)


hall_wall(N1, 1.0, E0, E1, (195.5, 200.5, 205.5, 210.5), True)
hall_wall(N0, -1.0, E0, E1, (195.5, 200.5, 205.5, 210.5), True)
hall_wall(E1, 1.0, N0 + 1.2, N1 - 1.2, (-164.0, -157.5, -151.0, -144.5, -138.0), False)
hall_wall(E0, -1.0, N0 + 1.2, N1 - 1.2, (-164.0, -157.5, -151.0, -144.5, -138.0), False, door=-151.0)
K.box('concrete', E0 - 4.0, -155.0, E0 - 0.02, -147.0, VZ + 5.8, VZ + 6.4)    # the canopy over the door
for n_ in (-154.5, -147.5):
    K.box('steel', E0 - 3.7, n_ - 0.15, E0 - 3.4, n_ + 0.15, VZ + 0.5, VZ + 5.6)
ROOF = [(E0 - 0.4, N0 - 0.4), (E1 + 0.4, N0 - 0.4), (E1 + 0.4, N1 + 0.4), (E0 - 0.4, N1 + 0.4)]
K.solid('concrete', ROOF, VZ + 10.7, VZ + 11.6)
K.band('clad', ROOF, VZ + 10.5, VZ + 12.4, 0.35)
for e0, n0 in ((198.0, -162.0), (205.0, -146.0)):
    K.box('concrete', e0, n0, e0 + 4.0, n0 + 5.0, VZ + 11.5, VZ + 13.4)


# ------------------------------------------------------------------ the Roman camps and the siege wall: low walls of stone in relief
def ground_wall(line, h, w, seed, step=2.0):
    rr = random.Random(seed)
    pts = []
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        n_ = max(1, int(math.hypot(bx - ax, by - ay) / step))
        for k in range(n_):
            t = k / n_
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    pts.append(line[-1])
    ph = rr.uniform(0.0, 50.0)
    out = []
    for x, y in pts:
        g = gz(x, y)
        out.append((x, y, g - 0.9, g + h * (0.78 + 0.22 * nz(x / 9.0 + ph, y / 9.0, 0.5))))
    strip('wall', out, w / 2)


def camp(spec, seed):
    cx, cy, hw, hd, ang = spec
    f = frame(cx, cy, ang)
    loc = resample(superellipse(0.0, 0.0, 1.0, 0.0, hw, hd, 7.0, 240), 1.5)
    runs, cur = [], []
    for u, v in loc:                                                # the rampart, broken only by a gate in each side
        if (abs(u) > hw - 3.0 and abs(v) < 5.0) or (abs(v) > hd - 3.0 and abs(u) < 5.0):
            if cur:
                runs.append(cur)
            cur = []
        else:
            cur.append(f(u, v))
    if cur:
        runs.append(cur)
    for g, run in enumerate(runs):
        ground_wall(run, 2.6, 2.8, seed + g)
    for gx_, gy_, along in ((hw + 7.0, 0.0, 'v'), (-hw - 7.0, 0.0, 'v'), (0.0, hd + 7.0, 'u'), (0.0, -hd - 7.0, 'u')):
        a_ = f(gx_, gy_ - 5.0) if along == 'v' else f(gx_ - 5.0, gy_)
        b_ = f(gx_, gy_ + 5.0) if along == 'v' else f(gx_ + 5.0, gy_)
        ground_wall([a_, b_], 2.0, 2.2, seed + 7)
    rr = random.Random(seed)
    for su in (-1, 1):                                              # the barrack rooms in rows either side of the streets
        for sv in (-1, 1):
            for i in range(3):
                for j in range(3):
                    if rr.random() < 0.12:
                        continue
                    u0 = su * (4.0 + i * (hw - 6.0) / 3.0)
                    v0 = sv * (4.0 + j * (hd - 6.0) / 3.0)
                    u1 = u0 + su * ((hw - 6.0) / 3.0 - 1.8)
                    v1 = v0 + sv * ((hd - 6.0) / 3.0 - 1.6)
                    ground_wall([f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1), f(u0, v0 + 0.4 * (v1 - v0))], 1.1, 1.0, seed + 31 + i * 7 + j)
    ground_wall([f(-5.0, -4.0), f(5.0, -4.0), f(5.0, 4.0), f(-5.0, 4.0), f(-5.0, -1.2)], 1.8, 1.4, seed + 99)


camp(CAMP_NE, 410)
camp(CAMP_NW, 430)
CIRC = [(-178.0, 166.0), (-150.0, 209.0), (-88.0, 255.0), (-26.0, 280.0), (35.0, 276.0), (97.0, 238.0), (150.0, 180.0)]
ground_wall(CIRC, 2.3, 2.6, 450)
for (ax, ay), (bx, by) in zip(CIRC, CIRC[1:]):
    L = math.hypot(bx - ax, by - ay)
    k = 1
    while 55.0 * k < L:
        t = 55.0 * k / L
        x_, y_ = ax + (bx - ax) * t, ay + (by - ay) * t
        g = gz(x_, y_)
        K.turned_box('wall', x_, y_, 5.0, 5.0, g - 1.0, g + 3.4, math.atan2(by - ay, bx - ax))
        k += 1

# ------------------------------------------------------------------ fallen blocks under the cliffs, acacias, people
brng = random.Random(77)
placed = 0
for k in range(4000):
    if placed >= 220:
        break
    i = brng.randrange(NO)
    d_ = brng.uniform(6.0, 60.0)
    x_, y_ = OUT[i][0] + NRM[i][0] * d_, OUT[i][1] + NRM[i][1] * d_
    j_, i_ = int(round((y_ + GR) / GSTEP)), int(round((x_ + GR) / GSTEP))
    if CL[j_][i_] not in (2, 3) or SN_D[j_, i_] < 9.0 or RAMP[j_, i_] or math.hypot(x_, y_) > REACH - 30.0:
        continue
    r_ = brng.uniform(1.2, 3.6)
    K.blob('boulder', x_, y_, gz(x_, y_) + r_ * 0.25, r_, brng.uniform(0.5, 0.8))
    placed += 1


def acacia(x, y, h, r, seed):
    rr = random.Random(seed)
    g = gz(x, y)
    lean = rr.uniform(0.0, 2 * math.pi)
    tx, ty = x + 0.6 * math.cos(lean), y + 0.6 * math.sin(lean)
    beam('trunk', (x, y, g - 0.5), (tx, ty, g + h * 0.55), 0.6)
    for a in (lean + 2.2, lean - 2.0, lean + 0.2):
        beam('trunk', (tx, ty, g + h * 0.5), (tx + r * 0.55 * math.cos(a), ty + r * 0.55 * math.sin(a), g + h * 0.86), 0.38)
    for k in range(6):
        a = rr.uniform(0.0, 2 * math.pi)
        d_ = rr.uniform(0.0, r * 0.62)
        K.blob('acacia', tx + d_ * math.cos(a), ty + d_ * math.sin(a), g + h * rr.uniform(0.86, 1.0), r * rr.uniform(0.42, 0.6), 0.36)


for k, (x_, y_) in enumerate(((-132.0, -255.0), (-107.0, -264.0), (25.0, -282.0), (55.0, -273.0), (132.0, -234.0), (222.0, -150.0),
                               (246.0, -90.0), (255.0, -35.0), (210.0, -24.0), (55.0, 257.0), (-148.0, 183.0), (132.0, 132.0), (-255.0, 79.0),
                               (243.0, 86.0), (196.0, 96.0))):
    acacia(x_, y_, rng.uniform(5.0, 6.5), rng.uniform(3.6, 4.6), 600 + k)

SPOTS = [(*TP(-21.0, 3.0), TOP), (*TP(-24.0, -4.0), TOP), (*TP(-9.0, 1.5), TOP), (*Q(1.0, 100.0), TOP), (*Q(1.0, 114.0), TOP), (*Q(-22.0, 4.0), TOP),
         (*Q(-55.0, -36.0), TOP), (*Q(-58.0, -38.0), TOP), (*Q(10.0, -20.0), TOP), (*Q(-12.0, 46.0), TOP), (*Q(60.0, -40.0), TOP), (*Q(-20.0, -150.0), TOP),
         (*LF(0.0, -12.0), LOW + 0.05), (*LF(3.0, 12.0), LOW + 0.05), (*LF(-12.0, 2.0), LOW + 0.05), (*TP(16.0, 7.5), MID + 0.05),
         (*TP(16.0, -8.0), MID + 0.05)]
for k in (3, 7, 11, 15, 19, 23):
    if k < len(SNAKE) - 1:
        x0, y0, z0 = SNAKE[k]
        x1, y1, z1 = SNAKE[k + 1]
        SPOTS.append(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
for d_ in (30.0, 62.0, 95.0):
    x_, y_ = W0[0] + WD[0] * d_, W0[1] + WD[1] * d_
    SPOTS.append((x_, y_, gz(x_, y_)))
for x_, y_ in ((176.0, -146.0), (181.0, -155.0), (186.0, -138.0), (172.0, -160.0), (190.0, -150.0), (184.0, -130.0)):
    SPOTS.append((x_, y_, VC_Z))
K.people(SPOTS, PL.people_scale(1.5))

MATS['boulder'] = M['cliffA']
K.build(MATS)

ROT = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = ROT @ ob.matrix_world
render('masada')
