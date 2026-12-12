# Pamukkale in the high-quality look (hq.py), laid out in metres: the white travertine terraces as a
# broad fan spilling down the hillside from the plateau's edge, row on row of scalloped basins at
# their own heights, each with its raised white lip holding a pool of turquoise water (some pale,
# some deep, some dry), the calcite hanging in fluted curtains and drips down each step; the dry,
# scrubby hillside either side of the fan, and the land cut at the base's edge in its own layers, so
# the white rock stands out on its own ground and never on grass. On the plateau above, the white
# travertine apron with its hot-spring channel, then the ruins of Hierapolis: a colonnade on its
# stylobate with its architraves, fallen drums and sarcophagi, the umbrella pines behind it, never in
# front; people wading in the pools.
# Run: blender -b --factory-startup -P pamukkale.py -- pamukkale-1024.png 1024 pamukkale.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1988)


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def cavity(mat, distance, low):
    """Darkens a material in its hollows by ambient occlusion, so a pale stone keeps its detail."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.samples = 8
    ao.inputs['Distance'].default_value = distance
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (low, low, low, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    l.new(ao.outputs['AO'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    base = bsdf.inputs['Base Color']
    if base.links:
        l.new(base.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = base.default_value
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], base)
    return mat


# the travertine: the steps' faces in vertical streaks of cream and grey, the treads and lips whiter
M['face'] = cavity(layered('travertineFace', ['#f1eee6', '#d9d0bd', '#f4f2ec', '#cdbfa3', '#ece7dc'], scale=9.0, distortion=6.0, rough=0.6, bump=0.35, bump_scale=140, axis='X', detail=4.0), 0.05, 0.42)
M['top'] = cavity(material('travertineTop', '#f7f6f1', 0.45, vary='#e9e5da', vary_scale=60, bump=0.15, bump_scale=220), 0.03, 0.55)
M['lip'] = cavity(material('travertineLip', '#fcfbf7', 0.4, bump=0.2, bump_scale=300), 0.02, 0.6)
M['dry'] = cavity(material('dryBasin', '#dcd1bb', 0.8, vary='#c9bca2', vary_scale=30, bump=0.25, bump_scale=150), 0.03, 0.6)
M['section'] = layered('travertineSection', ['#d8c9a8', '#bfa985', '#e3d7bd', '#b09879', '#cfbd9a'], scale=12.0, distortion=2.5, rough=0.85, bump=0.3, bump_scale=90, axis='Z')
# the water: three blues, so the pools read as pools and not as a wash
M['poolDeep'] = material('poolDeep', '#0b97b2', 0.3, vary='#13a4bc', vary_scale=8)
M['poolMid'] = material('poolMid', '#1fb0c4', 0.3, vary='#2fbccc', vary_scale=8)
M['poolLight'] = material('poolLight', '#5ac8d4', 0.3, vary='#70d2db', vary_scale=8)
# the hillside: dry scrub, bare earth and rock, and the cut at the base's edge in layers of earth
M['scrub'] = material('dryScrub', '#9c9257', 0.9, vary='#877e48', vary_scale=14, bump=0.3, bump_scale=160)
M['earthP'] = material('hillEarth', '#a08a62', 0.9, vary='#8e7754', vary_scale=18, bump=0.3, bump_scale=150)
M['rockP'] = material('hillRock', '#958877', 0.85, vary='#827565', vary_scale=20, bump=0.4, bump_scale=120)
M['cut'] = layered('hillCut', ['#a3845e', '#8a6c4d', '#b0946f', '#7a5f44', '#9d7f5b'], scale=10.0, distortion=2.0, rough=0.9, bump=0.3, bump_scale=100, axis='Z')
M['ruin'] = cavity(material('hierapolisMarble', '#ebe4d4', 0.6, vary='#d9cfb9', vary_scale=14, bump=0.15, bump_scale=160), 0.02, 0.5)
M['stylobate'] = cavity(masonry('hierapolisStylobate', '#c7b99b', '#9d8f74', scale=60.0, vary='#b8a98a'), 0.02, 0.6)
M['pineP'] = material('pamukkalePine', '#2c5530', 0.85, vary='#386338', vary_scale=14, bump=0.3, bump_scale=90)
M['shrub'] = material('pamukkaleShrub', '#5a6837', 0.85, vary='#677541', vary_scale=14, bump=0.3, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['earthP']       # the base's rim in the hillside's earth, never grass

S = 0.0165              # metres to the tile's units
Z0 = G + 0.004
RAD = 1.48 / S          # the base's edge, in metres
ZT = 40.0               # the plateau's height above the foot
N = 12                  # the rows of basins
Y_FRONT, Y_TOP = -80.0, 22.0         # the first row's front, the last row's front
DY = (Y_TOP - Y_FRONT) / (N - 1)
YA = Y_TOP + DY * 0.5                # the apron's front, on the plateau's edge
Y_APRON = Y_TOP + 16.0               # the apron's back
COL_Y = Y_TOP + 28.0                 # Hierapolis's colonnade
TIER_Z = [(ZT - 2.0) * (k + 1) / N for k in range(N)]


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def W(y):
    """The fan's half width: wide at the foot, narrowing to the plateau's edge."""
    return 34.0 + 0.46 * (Y_TOP - y)


def fan(extra):
    return [(-W(-200.0) - extra, -200.0), (W(-200.0) + extra, -200.0), (W(60.0) + extra, 60.0), (-W(60.0) - extra, 60.0)]


def clip(poly, window):
    """A polygon cut to a convex window (both anticlockwise), by Sutherland-Hodgman."""
    out = list(poly)
    for k in range(len(window)):
        a, b = window[k], window[(k + 1) % len(window)]
        inside = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

        def cut(p, q):
            ax_, ay_ = q[0] - p[0], q[1] - p[1]
            bx_, by_ = b[0] - a[0], b[1] - a[1]
            t = ((a[0] - p[0]) * by_ - (a[1] - p[1]) * bx_) / (ax_ * by_ - ay_ * bx_)
            return (p[0] + t * ax_, p[1] + t * ay_)
        src, out = out, []
        if not src:
            break
        prev = src[-1]
        for cur in src:
            if inside(cur):
                if not inside(prev):
                    out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cut(prev, cur))
            prev = cur
    return out


def hill(y):
    return ZT * min(1.0, max(0.0, (y - (Y_FRONT - 8.0)) / (YA - (Y_FRONT - 8.0))))


def ground_m(x, y):
    """The hillside in metres above the foot: under the fan low (hidden), either side the slope a
    little below the white rock, rising to the plateau; flat round the colonnade."""
    e = abs(x) - W(min(y, Y_TOP))
    hl = hill(y)
    flank = hl * (0.55 + 0.35 * sst(0.0, 30.0, e))
    flank += (ZT - 0.3 - flank) * sst(Y_TOP - 30.0, Y_TOP + 10.0, y)
    flank *= 1.0 - 0.5 * sst(48.0, 90.0, abs(x))      # the hill falling away towards the sides
    inside = 0.3 * hl + (ZT - 0.3 - 0.3 * hl) * sst(Y_TOP + 4.0, Y_TOP + 12.0, y)
    v = inside + (flank - inside) * sst(-4.0, 0.0, e)
    calm = sst(8.0, 22.0, math.hypot(x / 1.6, y - COL_Y))
    v += 0.9 * math.sin(x * 0.11 + y * 0.07) * math.sin(x * 0.05 - y * 0.13) * sst(0.0, 10.0, e) * calm
    return v


def ground(x, y):
    """In the tile's units, faded to the foot at the base's edge (the cut)."""
    d = math.hypot(x, y)
    return ground_m(x / S, y / S) * S * (1.0 - sst(1.405, 1.475, d))


def pick(z, nz, x, y):
    if math.hypot(x, y) > 1.38 and nz < 0.55:
        return 3
    if nz < 0.7:
        return 2
    n = math.sin(x * 13.0 + y * 7.0) + 0.6 * math.sin(x * 29.0 - y * 19.0) + 0.8 * math.sin(x * 5.0 - y * 11.0)
    n += 0.5 * math.sin(x * 47.0 + y * 31.0)
    return 1 if n > 1.25 else 0


BEFORE = set(bpy.data.objects)
terrain('hillside', ground, [M['scrub'], M['earthP'], M['rockP'], M['cut']], pick, rings=260, segs=720)


def arc(x0, x1, yk, k, dep, phase):
    """A basin's front: a lobe bulging towards the viewer, its face fluted into curtains. Each point
    (x, y, outward normal x, y, flute)."""
    n = max(10, int((x1 - x0) / 0.45))
    pts = []
    for j in range(n + 1):
        t = j / n
        x = x0 + (x1 - x0) * t
        pts.append((x, yk + 3.5 * math.sin(x / 19.0 + k * 1.7) - dep * math.sin(math.pi * t)))
    out, s = [], 0.0
    for j, (x, y) in enumerate(pts):
        a, b = pts[max(0, j - 1)], pts[min(n, j + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty)
        nx, ny = ty / L, -tx / L
        if j:
            s += math.hypot(x - pts[j - 1][0], y - pts[j - 1][1])
        amp = 0.32 * max(0.0, math.sin(math.pi * j / n)) ** 0.4
        out.append((x, y, nx, ny, amp * math.sin(2 * math.pi * s / 1.5 + phase), amp))
    return out


def inside_fan(x, y, k, margin=0.0):
    return abs(x) < W(y) + 0.25 * (N - k) - margin and math.hypot(x, y) < 1.45 / S


def colour_faces(ob):
    """Treads white, the faces streaked, and the rock cut at the base's edge in its layers."""
    if ob is None:
        return
    ob.data.materials.append(M['top'])
    ob.data.materials.append(M['section'])
    for f in ob.data.polygons:
        c = f.center
        r = math.hypot(c.x, c.y)
        if f.normal.z > 0.9:
            f.material_index = 1
        elif r > 1.455 and abs(f.normal.z) < 0.1 and (f.normal.x * c.x + f.normal.y * c.y) / r > 0.7:
            f.material_index = 2


DRIPS = []              # (top centre, radius, length)
BASINS = []


def drips_along(a, zb, drop, k):
    for j in range(1, len(a) - 1):
        x, y, nx, ny, f, amp = a[j]
        if amp < 0.15 or not (f > a[j - 1][4] and f >= a[j + 1][4] and f > 0.6 * amp):
            continue
        cx, cy = x + nx * (f + 0.12), y + ny * (f + 0.12)
        if not inside_fan(cx, cy, k, 0.6):
            continue
        DRIPS.append(((cx, cy, zb + 0.05), rng.uniform(0.32, 0.5), rng.uniform(0.3, 0.75) * drop))


# ------------------------------------------------------------------ the rows of basins, each at its own height
for k in range(N):
    yk = Y_FRONT + DY * k
    half = W(yk) + 14.0
    x = -half - rng.uniform(0.0, 8.0)
    j = 0
    while x < half:
        w = rng.uniform(8.0, 15.0)
        x0, x1 = x - 0.15, x + w + 0.15
        zb = TIER_Z[k] + rng.uniform(-0.6, 0.6)
        a = arc(x0, x1, yk, k, rng.uniform(2.0, 4.5), rng.uniform(0.0, 6.0))
        yb = yk + DY + 6.0
        poly = clip([(p[0] + p[2] * p[4], p[1] + p[3] * p[4]) for p in a] + [(x1, yb), (x0, yb)], fan(0.25 * (N - k)))
        x += w
        j += 1
        if len(poly) < 3:
            continue
        ob = slab(f'basin{k}_{j}', M['face'], [(px * S, py * S) for px, py in poly], Z0 - 0.003, Z0 + zb * S, margin=0.02)
        if ob is None:
            continue
        colour_faces(ob)
        # the water (or a dry floor) behind the lip
        kind = rng.choices(['poolDeep', 'poolMid', 'poolLight', 'dry'], weights=[0.3, 0.32, 0.18, 0.2])[0]
        front = [(p[0] - p[2] * 0.9, p[1] - p[3] * 0.9) for p in a if x0 + 0.8 < p[0] < x1 - 0.8]
        if len(front) > 2:
            pool = clip(front + [(x1 - 0.8, yb - 1.0), (x0 + 0.8, yb - 1.0)], fan(0.25 * (N - k) - 2.5))
            if len(pool) > 2:
                top = zb + (0.12 if kind == 'dry' else 0.28)
                p_ob = slab(f'pool{k}_{j}', M[kind], [(px * S, py * S) for px, py in pool], Z0 + (zb - 0.1) * S, Z0 + top * S, margin=0.045)
                if p_ob is not None and kind != 'dry':
                    BASINS.append((k, (x0 + x1) / 2, zb + 0.28, sum(q[1] for q in front) / len(front) + 2.5))
        # the raised lip along the front
        seg = []
        for p in a:
            lx, ly = p[0] - p[2] * 0.2, p[1] - p[3] * 0.2
            if inside_fan(lx, ly, k, 0.4):
                seg.append(P(lx, ly, zb + 0.12))
            else:
                if len(seg) > 1:
                    tube(f'lip{k}_{j}_{len(seg)}', M['lip'], seg, 0.42 * S)
                seg = []
        if len(seg) > 1:
            tube(f'lip{k}_{j}', M['lip'], seg, 0.42 * S)
        drips_along(a, zb, zb - (TIER_Z[k - 1] if k else 0.0), k)

# the foot: an old, dry travertine floor in front of the first row, out to the base's edge
foot = clip([(-200.0, -200.0), (200.0, -200.0), (200.0, Y_FRONT + 3.0), (-200.0, Y_FRONT + 3.0)], fan(0.25 * N + 6.0))
slab('foot', M['dry'], [(px * S, py * S) for px, py in foot], Z0 - 0.003, Z0 + 0.6 * S, margin=0.02)

# ------------------------------------------------------------------ the apron on the plateau's edge, and its hot-spring channel
WA = W(Y_TOP)
apron_front = []
x = -WA - 2.0
while x < WA + 2.0:
    w = min(rng.uniform(10.0, 14.0), WA + 2.0 - x)
    a = arc(x, x + w, YA, N, rng.uniform(2.0, 4.0), rng.uniform(0.0, 6.0))
    apron_front += a if not apron_front else a[1:]
    x += w
apron = clip([(p[0] + p[2] * p[4], p[1] + p[3] * p[4]) for p in apron_front] + [(WA + 2.0, Y_APRON), (-WA - 2.0, Y_APRON)],
             [(-WA, -200.0), (WA, -200.0), (WA, 200.0), (-WA, 200.0)])
ob = slab('apron', M['face'], [(px * S, py * S) for px, py in apron], Z0 - 0.003, Z0 + ZT * S, margin=0.02)
colour_faces(ob)
seg = [P(p[0] - p[2] * 0.2, p[1] - p[3] * 0.2, ZT + 0.12) for p in apron_front if abs(p[0]) < WA - 0.4]
tube('apronLip', M['lip'], seg, 0.42 * S)
drips_along(apron_front, ZT, ZT - TIER_Z[N - 1], N - 1)
CH = Y_TOP + 10.0
slab('channel', M['poolMid'], [(-(WA - 4.0) * S, (CH - 1.3) * S), ((WA - 4.0) * S, (CH - 1.3) * S), ((WA - 4.0) * S, (CH + 1.3) * S), (-(WA - 4.0) * S, (CH + 1.3) * S)],
     Z0 + (ZT - 0.1) * S, Z0 + (ZT + 0.12) * S, margin=0.05)
for x0 in (-16.0, 3.0, 19.0):       # little runnels from the channel to the edge
    slab(f'runnel{x0}', M['poolMid'], [((x0 - 0.7) * S, (YA + 0.6) * S), ((x0 + 0.7) * S, (YA + 0.6) * S), ((x0 + 0.7) * S, (CH - 1.0) * S), ((x0 - 0.7) * S, (CH - 1.0) * S)],
         Z0 + (ZT - 0.1) * S, Z0 + (ZT + 0.1) * S, margin=0.05)

# the drips hanging from every lip: one mesh of little cones
verts, faces = [], []
for (cx, cy, cz), r, L in DRIPS:
    base = len(verts)
    for s in range(7):
        a = 2 * math.pi * s / 7
        verts.append(((cx + r * math.cos(a)) * S, (cy + r * math.sin(a)) * S, Z0 + cz * S))
    verts.append((cx * S, cy * S, Z0 + (cz - L) * S))
    for s in range(7):
        faces.append([base + s, base + 7, base + (s + 1) % 7])
    faces.append([base + s for s in range(7)])
me = bpy.data.meshes.new('drips')
me.from_pydata(verts, [], faces)
me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
me.materials.append(M['lip'])
bpy.context.scene.collection.objects.link(bpy.data.objects.new('drips', me))

# ------------------------------------------------------------------ Hierapolis: the colonnade on its stylobate, drums, sarcophagi
ZC = ZT - 0.3
slab('stylobate', M['stylobate'], [(-34.0 * S, (COL_Y - 3.5) * S), (34.0 * S, (COL_Y - 3.5) * S), (34.0 * S, (COL_Y + 3.5) * S), (-34.0 * S, (COL_Y + 3.5) * S)],
     Z0 + (ZC - 1.0) * S, Z0 + (ZC + 0.7) * S, margin=0.05)
ZS = ZC + 0.7
HEIGHTS = [11.0, 11.0, 11.0, 11.0, 6.5, 11.0, 11.0, 4.0, 11.0, 11.0]
for j, h in enumerate(HEIGHTS):
    x = -27.0 + 6.0 * j
    box(f'columnBase{j}', M['ruin'], P(x, COL_Y, ZS + 0.4), (2.4 * S, 2.4 * S, 0.8 * S), bevel=0.001)
    cylinder(f'column{j}', M['ruin'], 0.95 * S, h * S, P(x, COL_Y, ZS + 0.8), segs=20, r2=0.8 * S)
    if h > 8.0:
        lathe(f'echinus{j}', M['ruin'], [(0.8 * S, 0.0), (1.25 * S, 0.5 * S), (0.0, 0.5 * S)], P(x, COL_Y, ZS + 0.8 + h), segs=20)
        box(f'capital{j}', M['ruin'], P(x, COL_Y, ZS + 1.65 + h), (2.5 * S, 2.5 * S, 0.7 * S), bevel=0.001)
TOPZ = ZS + 0.8 + 11.0 + 1.0
for name, a, b in (('architraveW', 0, 3), ('architraveM', 5, 6), ('architraveE', 8, 9)):
    xa, xb = -27.0 + 6.0 * a - 1.25, -27.0 + 6.0 * b + 1.25
    box(name, M['ruin'], P((xa + xb) / 2, COL_Y, TOPZ + 0.75), ((xb - xa) * S, 1.9 * S, 1.5 * S), bevel=0.001)
    box(name + 'Frieze', M['ruin'], P((xa + xb) / 2, COL_Y, TOPZ + 2.0), ((xb - xa - 0.4) * S, 1.6 * S, 1.0 * S), bevel=0.001)
    box(name + 'Cornice', M['ruin'], P((xa + xb) / 2, COL_Y, TOPZ + 2.75), ((xb - xa + 0.6) * S, 2.5 * S, 0.5 * S), bevel=0.001)
for k, (x, y, a, L) in enumerate(((-21.0, COL_Y - 7.0, 0.3, 2.2), (-6.0, COL_Y - 8.5, 1.4, 1.6), (9.5, COL_Y - 6.5, 2.4, 2.6),
                                  (16.0, COL_Y - 9.0, 0.8, 1.4), (24.0, COL_Y + 7.0, 2.0, 2.0), (-14.0, COL_Y + 8.0, 1.1, 1.8))):
    cylinder(f'drum{k}', M['ruin'], 0.85 * S, L * S, (0, 0, 0), segs=16,
             matrix=Matrix.Translation(P(x, y, ZC + 0.85)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -L * S / 2)))
for k, (x, y, a) in enumerate(((-50.0, COL_Y - 12.0, 0.2), (-56.0, COL_Y - 4.0, 0.5), (-48.0, COL_Y + 4.0, -0.3), (-58.0, COL_Y + 12.0, 0.1), (44.0, COL_Y + 10.0, 0.4))):
    zg = ground_m(x, y)
    box(f'sarcophagus{k}', M['ruin'], P(x, y, zg + 0.6), (2.6 * S, 1.3 * S, 1.6 * S), rot_z=a, bevel=0.001)
    m = Matrix.Translation(P(x, y, zg + 1.4)) @ Matrix.Rotation(a, 4, 'Z')
    bm = bmesh.new()
    lid = [(-1.45, -0.75), (1.45, -0.75), (1.45, 0.75), (-1.45, 0.75)]
    add_prism(bm, [bm.verts.new(m @ Vector((px * S, py * S, 0.0))) for px, py in lid], [bm.verts.new(m @ Vector((px * S, py * 0.25 * S, 0.7 * S))) for px, py in lid])
    finish(f'sarcophagusLid{k}', bm, M['ruin'])

# ------------------------------------------------------------------ umbrella pines behind the ruins and up the sides, scrub on the hillside
PINES = []
for k in range(160):
    x, y = rng.uniform(-RAD, RAD), rng.uniform(Y_TOP - 20.0, RAD)
    if math.hypot(x, y) > 1.36 / S:
        continue
    e = abs(x) - W(min(y, Y_TOP))
    if y < Y_APRON + 4.0 and e < 8.0:
        continue                        # never on the white rock
    if y < COL_Y + 13.0 and abs(x) < 40.0:
        continue                        # never in front of or among the columns
    if len(PINES) > 46:
        break
    zg = ground_m(x, y)
    h = rng.uniform(6.0, 8.5)
    cylinder(f'pine{k}Trunk', M['trunk'], 0.35 * S, h * S, P(x, y, zg - 0.3), segs=6)
    PINES.append((P(x, y, zg + h + 0.6).to_tuple(), rng.uniform(2.8, 3.8) * S, 0.5))
blob_cloud('pines', M['pineP'], PINES)
SHRUBS = []
for k in range(900):
    x, y = rng.uniform(-RAD, RAD), rng.uniform(-RAD, Y_TOP + 4.0)
    if math.hypot(x, y) > 1.39 / S or abs(x) - W(y) < 3.5:
        continue
    r = rng.uniform(0.9, 1.8)
    SHRUBS.append((P(x, y, ground_m(x, y) + r * 0.35).to_tuple(), r * S, 0.7))
    if len(SHRUBS) > 170:
        break
blob_cloud('shrubs', M['shrub'], SHRUBS)

# ------------------------------------------------------------------ people wading in the pools, and on the plateau
SHIRTS = ['red', 'blue', 'yellow', 'green', 'red', 'blue', 'yellow']
picked = [b for b in BASINS if 2 <= b[0] <= 9 and abs(b[1]) < 26.0]
rng.shuffle(picked)
for k, (row, x, z, y) in enumerate(picked[:7]):
    c = P(x + rng.uniform(-2.0, 2.0), y, z - 0.25)
    person(f'p{k}', c.x, c.y, rng.random() * 6, SHIRTS[k], z=c.z, scale=0.7)
for k, (x, y) in enumerate(((-8.0, COL_Y - 6.0), (12.0, COL_Y - 5.0), (-30.0, Y_APRON + 3.0))):
    c = P(x, y, ZC + 0.05)
    person(f'v{k}', c.x, c.y, rng.random() * 6, SHIRTS[k + 2], z=c.z, scale=0.7)

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('pamukkale')
