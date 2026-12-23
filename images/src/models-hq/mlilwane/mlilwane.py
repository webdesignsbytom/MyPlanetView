# Mlilwane Wildlife Sanctuary in the high-quality look (hq.py, parts.py), laid out in metres, after the
# toon: Eswatini's Ezulwini Valley under Nyonyane. At the back the bare granite dome swells up out of a
# skirt of woodland, smooth grey rock patched with lichen, its foot sloping down into the trees all
# round. Below it the valley's grassland, green and tufted, with a few round-crowned trees; on the right
# the hippo pool, a hippo wallowing in it and another with its back out, a muddy beach on its near side.
# Zebra graze in the middle, a warthog and her piglets trot by with their tails up, blesbok with white
# blazes stand on the open grass at the front right, and a nyala pair, the shaggy dark male with his
# lyre horns and the rufous female, come out of the trees. At the front left is the rest camp: Swazi
# beehive huts, their domes of thick grass thatch with low doorways, round a ring of fire stones, visitors
# between them. A dirt trail winds up the valley from the front to the woods, mountain bikers riding it.
# Run: blender -b --factory-startup -P mlilwane.py -- mlilwane-1024.png 1024 mlilwane.blend [samples]
import os, sys, itertools
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(7307)
DX, DY, DRX, DRY, DH = -3.0, 15.0, 15.0, 10.5, 9.0                # Nyonyane: where, how long and wide, how high
QX, QY = 13.0, 1.0                                                # the hippo pool


def pool_water():
    """The pool's water: a muddy green, a sheen on it, soft paler swirls."""
    mat = material('mlWater', '#5b7f6a', 0.1, coat=0.3, bump=0.05, bump_scale=0.6 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (3.0 * S)
    tex.inputs['Detail'].default_value = 2.0
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.5, 0.66
    l.new(tex.outputs['Fac'], span.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(span.outputs['Result'], mix.inputs[0])
    mix.inputs[6].default_value = lin('#5b7f6a')
    mix.inputs[7].default_value = lin('#6d917a')
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


def grassland():
    """The valley's grass: fresh green, in soft patches greener and paler."""
    mat = material('mlGrass', '#86a94c', 0.95, bump=0.3, bump_scale=2.5 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    out = n.new('ShaderNodeRGB')
    out.outputs[0].default_value = lin('#86a94c')
    col = out.outputs[0]
    for f, seed, a, b, hexcol in ((14.0, 0.0, 0.5, 0.62, '#77a046'), (9.0, 5.0, 0.52, 0.64, '#a3b45e')):
        tex = n.new('ShaderNodeTexNoise')
        tex.noise_dimensions = '4D'
        tex.inputs['Scale'].default_value = 1.0 / (f * S)
        tex.inputs['Detail'].default_value = 3.0
        tex.inputs['W'].default_value = seed
        l.new(coord, tex.inputs['Vector'])
        span = n.new('ShaderNodeMapRange')
        span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = a, b
        span.inputs['To Max'].default_value = 0.8
        l.new(tex.outputs['Fac'], span.inputs['Value'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        l.new(span.outputs['Result'], mix.inputs[0])
        l.new(col, mix.inputs[6])
        mix.inputs[7].default_value = lin(hexcol)
        col = mix.outputs[2]
    l.new(col, n['Principled BSDF'].inputs['Base Color'])
    return mat


def creased(mat, depth):
    """Darken a material down in its creases and hollows (ambient occlusion within `depth` metres)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = depth * S
    ao.only_local = True
    hollow = n.new('ShaderNodeMapRange')
    hollow.inputs['From Min'].default_value, hollow.inputs['From Max'].default_value = 1.0, 0.4
    l.new(ao.outputs['AO'], hollow.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    l.new(hollow.outputs['Result'], mix.inputs[0])
    l.new(col.links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = lin('#6f6a66')
    l.new(mix.outputs[2], col)
    return mat


M['mlWater'] = pool_water()
M['mlGrass'] = grassland()
M['mlGranite'] = creased(material('mlGranite', '#9b968d', 0.85, vary='#8a867e', vary_scale=0.12 / S, bump=0.25, bump_scale=1.0 / S), 2.0)
M['mlLichen'] = material('mlLichen', '#a7a28f', 0.9)
M['mlFloor'] = material('mlFloor', '#4d6a2f', 0.95, vary='#587536', vary_scale=0.4 / S)
M['mlMud'] = creased(material('mlMud', '#6e5a43', 0.55, vary='#7a6449', vary_scale=0.3 / S, coat=0.2), 0.8)
M['mlBed'] = material('mlBed', '#4d4636', 0.9)
M['mlPath'] = material('mlPath', '#a48a66', 0.95, vary='#97805e', vary_scale=0.3 / S)
M['mlSoil'] = material('mlSoil', '#6f5a43', 0.95)
M['mlTuft'] = material('mlTuft', '#7f9c45', 0.95)
M['mlTuftDry'] = material('mlTuftDry', '#a9a458', 0.95)
M['mlCrownA'] = material('mlCrownA', '#3f6a2c', 0.85)
M['mlCrownB'] = material('mlCrownB', '#4d7832', 0.85)
M['mlCrownC'] = material('mlCrownC', '#5a8338', 0.85)
M['mlCrownDark'] = material('mlCrownDark', '#335a29', 0.85)
M['mlBark'] = material('mlBark', '#5e5143', 0.9)
M['mlThatch'] = material('mlThatch', '#b59a5a', 0.95, vary='#a68b50', vary_scale=0.4 / S, bump=0.5, bump_scale=4.0 / S)
M['mlDoor'] = material('mlDoor', '#2f2822', 0.9)
M['mlStone'] = material('mlStone', '#8c877d', 0.85)
M['mlLog'] = material('mlLog', '#5a4836', 0.9)
M['mlZebraW'] = material('mlZebraW', '#efece4', 0.7)
M['mlZebraB'] = material('mlZebraB', '#232220', 0.7)
M['mlHoof'] = material('mlHoof', '#2a2826', 0.8)
M['mlWarthog'] = material('mlWarthog', '#6f6258', 0.85)
M['mlMane'] = material('mlMane', '#3b322c', 0.9)
M['mlIvory'] = material('mlIvory', '#ece4cf', 0.5)
M['mlBlesbok'] = material('mlBlesbok', '#7a4a2e', 0.8)
M['mlSaddle'] = material('mlSaddle', '#4e3426', 0.8)
M['mlWhite'] = material('mlWhite', '#eee9de', 0.8)
M['mlHorn'] = material('mlHorn', '#3a352f', 0.6)
M['mlNyala'] = material('mlNyala', '#4d4540', 0.85)
M['mlNyalaLeg'] = material('mlNyalaLeg', '#c08446', 0.8)
M['mlNyalaF'] = material('mlNyalaF', '#a65d2e', 0.8)
M['mlHippo'] = material('mlHippo', '#6c6262', 0.45, coat=0.3)
M['mlTyre'] = material('mlTyre', '#2b2b2b', 0.7)
M['mlBikeA'] = material('mlBikeA', '#2f6db0', 0.4, coat=0.3)
M['mlBikeB'] = material('mlBikeB', '#e0a326', 0.4, coat=0.3)
M['mlBikeC'] = material('mlBikeC', '#3e9a5a', 0.4, coat=0.3)


# ------------------------------------------------------------------ the valley, Nyonyane's dome at the back, the hippo pool
def wobble(a, seed, big, small):
    return 1.0 + big * noise.noise((math.cos(a) * 1.3, math.sin(a) * 1.3, seed)) + small * noise.noise((math.cos(a) * 4.0, math.sin(a) * 4.0, seed + 1.0))


def dome_rho(X, Y):
    """How far out from Nyonyane's crown, 1 at the foot of its bare rock."""
    return math.hypot((X - DX) / DRX, (Y - DY) / DRY) / wobble(math.atan2(Y - DY, X - DX), 3.0, 0.08, 0.03)


def pool_rho(X, Y):
    return math.hypot((X - QX) / 6.5, (Y - QY) / 4.2) / wobble(math.atan2(Y - QY, X - QX), 6.0, 0.12, 0.04)


def valley(X, Y):
    return 0.6 + 0.03 * (Y + 33.0) + 0.25 * noise.noise((X / 11.0, Y / 11.0, 2.0)) + 0.06 * noise.noise((X / 2.5, Y / 2.5, 3.0))


W = valley(QX, QY) - 0.4                                          # the pool's surface


def H(X, Y):
    rho = dome_rho(X, Y)
    rock = DH * sst(1.0, 0.12, rho) + 0.35 * noise.noise((X / 4.0, Y / 4.0, 9.0)) * sst(1.0, 0.7, rho)   # the bare dome, swelling smoothly
    skirt = 2.2 * sst(1.45, 0.9, rho)                             # the wooded slopes round its foot
    dig = 1.6 * sst(1.15, 0.55, pool_rho(X, Y))
    return valley(X, Y) + rock + skirt - dig


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def seg_d(X, Y, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = min(1.0, max(0.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - ax - t * dx, Y - ay - t * dy)


def smooth_path(pts, n):
    """A Catmull-Rom curve through pts, n points a span."""
    out = []
    for k in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[k - 1], pts[k], pts[k + 1], pts[k + 2]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


TRAIL = smooth_path([(14.0, -40.0), (9.0, -30.0), (6.5, -21.0), (0.5, -15.0), (1.5, -6.5), (-2.5, 0.0), (-6.5, 4.5), (-9.0, 6.5), (-12.0, 9.0)], 12)


def trail_d(X, Y):
    return min(seg_d(X, Y, TRAIL[k], TRAIL[k + 1]) for k in range(len(TRAIL) - 1))


CAMP = (-15.0, -9.0)                                              # the rest camp's fire ring


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    rho = dome_rho(X, Y)
    if rho < 0.9 + 0.05 * noise.noise((X / 3.0, Y / 3.0, 4.0)):
        if noise.noise((X / 2.0, Y / 2.0, 5.0)) > 0.35:
            return 1
        return 0
    q = pool_rho(X, Y)
    if Z < W + 0.02:
        return 4
    if q < 1.2 and Y < QY - 2.0:                                  # the hippos' muddy beach on the near side
        return 3
    if trail_d(X, Y) < 0.75 or math.hypot(X - CAMP[0], Y - CAMP[1]) < 3.2:
        return 5
    if rho < 1.4 + 0.08 * noise.noise((X / 4.0, Y / 4.0, 6.0)):
        return 2
    return 6


def side(z, x, y):
    return 7


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['mlGranite'], M['mlLichen'], M['mlFloor'], M['mlMud'], M['mlBed'], M['mlPath'], M['mlGrass'], M['mlSoil']],
                     pick, rings=330, segs=1050, side=side, side_rows=8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

pond = bmesh.new()                                                # the pool's water, level, its shores rising over it
NS = 120
edge = [pond.verts.new(PL.p(QX + 10.0 * math.cos(2 * math.pi * k / NS), QY + 7.0 * math.sin(2 * math.pi * k / NS), W)) for k in range(NS)]
pond.faces.new(edge)
finish('pool', pond, M['mlWater'], smooth_all=True)


# ------------------------------------------------------------------ sculpted shapes, placed in metres
def ellipsoid(bm, cx, cy, cz, rx, ry, rz, heading, pitch, roll, segs):
    m = (Matrix.Translation(PL.p(cx, cy, cz)) @ Matrix.Rotation(heading, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Rotation(roll, 4, 'X')
         @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0)))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs // 2), radius=1.0, matrix=m)


def local(x0, y0, a, u, v):
    """The point u ahead and v to the left of (x0, y0), facing a."""
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def limb(bm, p0, p1, r0, r1, segs):
    """A tapered round limb from p0 to p1, in metres."""
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


SHAPES = {}


def part(mat):
    return SHAPES.setdefault(mat, bmesh.new())


def dense(line, n):
    """The stations (u ahead, w up, half width, half height) filled in to n, evenly along u."""
    (u0, *_), (u1, *_) = line[0], line[-1]
    out = []
    j = 0
    for k in range(n):
        u = u0 + (u1 - u0) * k / (n - 1)
        while j < len(line) - 2 and line[j + 1][0] < u:
            j += 1
        (pu, pw, pr, ph), (qu, qw, qr, qh) = line[j], line[j + 1]
        t = (u - pu) / (qu - pu)
        out.append((u, pw + (qw - pw) * t, pr + (qr - pr) * t, ph + (qh - ph) * t))
    return out


def body(mats, x0, y0, z0, a, line, segs):
    """A smooth body along its stations (u ahead, w up, half width, half height), turned to face a at (x0, y0,
    z0); its bands between stations taking the materials in turn (a zebra's stripes), its ends closed."""
    n = len(line)

    def ring(bm, i):
        u, w, rw, rh = line[i]
        pu, pw, *_ = line[max(0, i - 1)]
        qu, qw, *_ = line[min(n - 1, i + 1)]
        L = math.hypot(qu - pu, qw - pw)
        tu, tw = (qu - pu) / L, (qw - pw) / L
        pts = []
        for k in range(segs):
            f = 2 * math.pi * k / segs
            x, y = local(x0, y0, a, u - rh * math.sin(f) * tw, rw * math.cos(f))
            pts.append(bm.verts.new(PL.p(x, y, z0 + w + rh * math.sin(f) * tu)))
        return pts

    bands = itertools.cycle(mats)
    for i in range(n - 1):
        bm = part(next(bands))
        r0, r1 = ring(bm, i), ring(bm, i + 1)
        for k in range(segs):
            bm.faces.new((r0[k], r0[(k + 1) % segs], r1[(k + 1) % segs], r1[k]))
    for i, d in ((0, -1.0), (n - 1, 1.0)):
        bm = part(mats[0])
        rr = ring(bm, i)
        u, w, rw, rh = line[i]
        tx, ty = local(x0, y0, a, u + d * 0.6 * min(rw, rh), 0.0)
        tip = bm.verts.new(PL.p(tx, ty, z0 + w))
        for k in range(segs):
            bm.faces.new((rr[k], rr[(k + 1) % segs], tip))


def legs(mat, hoof, x0, y0, z0, a, front, back, spread, top, r0, r1):
    """Four legs, each reaching down to the ground under it, so a beast stands true on a slope."""
    for u in (front, back):
        for v in (-spread, spread):
            x, y = local(x0, y0, a, u, v)
            g = H(x, y)
            limb(part(mat), (x, y, z0 + top), (x, y, g), r0, r1, 8)
            ellipsoid(part(hoof), x, y, g + 0.04, r1 * 1.2, r1 * 1.2, 0.05, a, 0.0, 0.0, 8)


def zebra(x0, y0, a, graze):
    """A plains zebra, its body and neck banded black and white; graze 1 with its head down to the grass."""
    z0 = H(x0, y0)
    stripes = (M['mlZebraW'], M['mlZebraB'])
    body(stripes, x0, y0, z0, a, dense(((-0.78, 1.2, 0.12, 0.14), (-0.68, 1.16, 0.27, 0.33), (-0.35, 1.12, 0.31, 0.36), (0.05, 1.1, 0.3, 0.35),
                                        (0.4, 1.14, 0.27, 0.35), (0.62, 1.22, 0.2, 0.28), (0.72, 1.3, 0.08, 0.1)), 15), 14)
    legs(M['mlZebraW'], M['mlZebraB'], x0, y0, z0, a, 0.45, -0.5, 0.14, 1.0, 0.08, 0.05)
    hz = 1.6 - 1.15 * graze
    body(stripes, x0, y0, z0, a, dense(((0.5, 1.3, 0.15, 0.2), (0.95, hz + 0.05, 0.1, 0.13)), 7), 12)
    hx, hy = local(x0, y0, a, 1.05, 0.0)
    ellipsoid(part(M['mlZebraW']), hx, hy, z0 + hz, 0.28, 0.1, 0.12, a, 0.9 + 0.5 * graze, 0.0, 12)
    mx, my = local(x0, y0, a, 1.22, 0.0)
    ellipsoid(part(M['mlZebraB']), mx, my, z0 + hz - 0.2 - 0.05 * graze, 0.08, 0.08, 0.08, a, 0.0, 0.0, 8)
    tx, ty = local(x0, y0, a, -0.8, 0.0)
    ex, ey = local(x0, y0, a, -0.88, 0.0)
    limb(part(M['mlZebraB']), (tx, ty, z0 + 1.2), (ex, ey, z0 + 0.6), 0.03, 0.05, 6)


def warthog(x0, y0, a, s):
    """A warthog drawn s of her size, trotting: a grey barrel on short legs, a dark mane along her back,
    the broad flat head low with its warts and curving tusks, her thin tail held straight up."""
    z0 = H(x0, y0)
    body((M['mlWarthog'],), x0, y0, z0, a, tuple((u * s, w * s, rw * s, rh * s) for u, w, rw, rh in
                                                 ((-0.6, 0.5, 0.1, 0.1), (-0.52, 0.5, 0.24, 0.26), (-0.1, 0.52, 0.28, 0.3), (0.3, 0.56, 0.28, 0.32), (0.5, 0.56, 0.2, 0.26))), 12)
    legs(M['mlWarthog'], M['mlHoof'], x0, y0, z0, a, 0.3 * s, -0.42 * s, 0.13 * s, 0.45 * s, 0.06 * s, 0.045 * s)
    mx, my = local(x0, y0, a, 0.05 * s, 0.0)
    ellipsoid(part(M['mlMane']), mx, my, z0 + 0.82 * s, 0.55 * s, 0.06 * s, 0.09 * s, a, 0.05, 0.0, 8)
    hx, hy = local(x0, y0, a, 0.72 * s, 0.0)
    ellipsoid(part(M['mlWarthog']), hx, hy, z0 + 0.42 * s, 0.32 * s, 0.21 * s, 0.2 * s, a, 0.45, 0.0, 12)
    for v in (-1.0, 1.0):
        wx, wy = local(x0, y0, a, 0.78 * s, 0.2 * v * s)
        ellipsoid(part(M['mlWarthog']), wx, wy, z0 + 0.45 * s, 0.07 * s, 0.06 * s, 0.05 * s, a, 0.0, 0.0, 6)   # its warts
        bx, by = local(x0, y0, a, 0.92 * s, 0.1 * v * s)
        ox, oy = local(x0, y0, a, 1.0 * s, 0.2 * v * s)
        limb(part(M['mlIvory']), (bx, by, z0 + 0.3 * s), (ox, oy, z0 + 0.5 * s), 0.035 * s, 0.012 * s, 6)
    tx, ty = local(x0, y0, a, -0.6 * s, 0.0)
    ex, ey = local(x0, y0, a, -0.66 * s, 0.0)
    limb(part(M['mlWarthog']), (tx, ty, z0 + 0.6 * s), (ex, ey, z0 + 1.1 * s), 0.02 * s, 0.015 * s, 6)
    ellipsoid(part(M['mlMane']), ex, ey, z0 + 1.13 * s, 0.03 * s, 0.03 * s, 0.07 * s, a, 0.0, 0.0, 6)


def antelope(x0, y0, z0, a, coat, upper, lower, k, graze, horns):
    """A slender antelope k metres at the shoulder: its coat, its upper legs, its lower legs; graze 1 with
    its head down; horns (curving back and out in a lyre) as long as asked."""
    body((coat,), x0, y0, z0, a, tuple((u * k, w * k, rw * k, rh * k) for u, w, rw, rh in
                                       ((-0.75, 0.95, 0.1, 0.12), (-0.65, 0.95, 0.22, 0.27), (-0.25, 1.0, 0.26, 0.31), (0.2, 1.08, 0.26, 0.34),
                                        (0.5, 1.15, 0.2, 0.32), (0.64, 1.2, 0.09, 0.12))), 14)
    for u in (0.42, -0.52):
        for v in (-0.12, 0.12):
            x, y = local(x0, y0, a, u * k, v * k)
            limb(part(upper), (x, y, z0 + 0.95 * k), (x, y, z0 + 0.5 * k), 0.075 * k, 0.05 * k, 8)
            limb(part(lower), (x, y, z0 + 0.52 * k), (x, y, H(x, y)), 0.05 * k, 0.035 * k, 8)
    hz = (1.65 - 1.1 * graze) * k
    nx, ny = local(x0, y0, a, 0.52 * k, 0.0)
    hx, hy = local(x0, y0, a, 0.86 * k, 0.0)
    limb(part(coat), (nx, ny, z0 + 1.25 * k), (hx, hy, z0 + hz + 0.06 * k), 0.14 * k, 0.09 * k, 10)
    fx, fy = local(x0, y0, a, 0.98 * k, 0.0)
    ellipsoid(part(coat), fx, fy, z0 + hz - 0.04 * k, 0.28 * k, 0.09 * k, 0.1 * k, a, 1.0 + 0.4 * graze, 0.0, 12)
    for v in (-1.0, 1.0):
        bx, by = local(x0, y0, a, 0.84 * k, 0.05 * v * k)
        mx, my = local(x0, y0, a, 0.7 * k, 0.16 * v * k)
        ox, oy = local(x0, y0, a, 0.66 * k, 0.12 * v * k)
        limb(part(M['mlHorn']), (bx, by, z0 + hz + 0.1 * k), (mx, my, z0 + hz + 0.1 * k + 0.5 * horns), 0.035 * k, 0.025 * k, 6)
        limb(part(M['mlHorn']), (mx, my, z0 + hz + 0.1 * k + 0.5 * horns), (ox, oy, z0 + hz + 0.1 * k + horns), 0.025 * k, 0.01 * k, 6)
    tx, ty = local(x0, y0, a, -0.76 * k, 0.0)
    ex, ey = local(x0, y0, a, -0.82 * k, 0.0)
    limb(part(coat), (tx, ty, z0 + 0.95 * k), (ex, ey, z0 + 0.6 * k), 0.03 * k, 0.03 * k, 6)
    return fx, fy, z0 + hz - 0.04 * k


def blesbok(x0, y0, a, graze):
    """A blesbok: rich brown with a darker saddle, its white blaze down its face, white below and on its rump
    and lower legs, its ringed horns."""
    z0 = H(x0, y0)
    fx, fy, fz = antelope(x0, y0, z0, a, M['mlBlesbok'], M['mlBlesbok'], M['mlWhite'], 0.95, graze, 0.35)
    ellipsoid(part(M['mlWhite']), fx, fy, fz + 0.03, 0.27, 0.05, 0.06, a, 1.0 + 0.4 * graze, 0.0, 10)   # the blaze
    sx, sy = local(x0, y0, a, -0.05, 0.0)
    ellipsoid(part(M['mlSaddle']), sx, sy, z0 + 1.26, 0.55, 0.2, 0.09, a, 0.0, 0.0, 12)
    rx, ry = local(x0, y0, a, -0.68, 0.0)
    ellipsoid(part(M['mlWhite']), rx, ry, z0 + 0.92, 0.08, 0.19, 0.22, a, 0.0, 0.0, 10)


def nyala_bull(x0, y0, a):
    """A nyala bull: shaggy and dark charcoal, a fringe of long hair under him, his legs orange-tan, his
    lyre horns."""
    z0 = H(x0, y0)
    antelope(x0, y0, z0, a, M['mlNyala'], M['mlNyala'], M['mlNyalaLeg'], 1.1, 0.0, 0.7)
    ellipsoid(part(M['mlNyala']), x0, y0, z0 + 0.72, 0.65, 0.18, 0.16, a, 0.0, 0.0, 12)   # the fringe under his belly


def nyala_ewe(x0, y0, a):
    """A nyala ewe: smaller, rufous, her lower legs paler; her horns mere buds."""
    z0 = H(x0, y0)
    antelope(x0, y0, z0, a, M['mlNyalaF'], M['mlNyalaF'], M['mlNyalaLeg'], 0.95, 0.0, 0.05)


def hippo(x0, y0, z, a):
    """A hippopotamus wallowing, z its waterline: only its broad back, the top of its head, its eyes, ears
    and nostrils out of the water."""
    ellipsoid(part(M['mlHippo']), x0, y0, z - 0.35, 1.6, 0.8, 0.6, a, 0.0, 0.0, 18)
    hx, hy = local(x0, y0, a, 1.65, 0.0)
    ellipsoid(part(M['mlHippo']), hx, hy, z - 0.12, 0.7, 0.5, 0.36, a, 0.0, 0.0, 14)
    mx, my = local(x0, y0, a, 2.2, 0.0)
    ellipsoid(part(M['mlHippo']), mx, my, z - 0.05, 0.4, 0.46, 0.26, a, 0.0, 0.0, 12)
    for v in (-1.0, 1.0):
        ex, ey = local(x0, y0, a, 1.4, 0.3 * v)
        ellipsoid(part(M['mlHippo']), ex, ey, z + 0.3, 0.06, 0.07, 0.1, a, 0.0, 0.0, 8)
        ox, oy = local(x0, y0, a, 1.75, 0.24 * v)
        ellipsoid(part(M['mlHippo']), ox, oy, z + 0.2, 0.09, 0.08, 0.08, a, 0.0, 0.0, 8)
        nx, ny = local(x0, y0, a, 2.42, 0.15 * v)
        ellipsoid(part(M['mlHippo']), nx, ny, z + 0.17, 0.07, 0.07, 0.06, a, 0.0, 0.0, 8)


def boulder(bm, x0, y0, z0, rx, ry, rz, seed):
    """A rounded boulder: a ball softly dented by noise."""
    m = Matrix.Translation(PL.p(x0, y0, z0)) @ Matrix.Rotation(seed, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    made = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Identity(4))
    for v in made['verts']:
        c = v.co.copy()
        k = 1.0 + 0.12 * noise.noise((c.x * 1.3 + seed, c.y * 1.3, c.z * 1.3))
        v.co = m @ Vector((c.x * k, c.y * k, c.z * k))


CROWNS = {}


def tree(X, Y, h, r, mat, seed):
    """A round-crowned tree: a short trunk under a crown of soft overlapping masses."""
    tr = random.Random(seed)
    z0 = H(X, Y)
    limb(part(M['mlBark']), (X, Y, z0 - 0.2), (X, Y, z0 + 0.6 * h), 0.09 * r + 0.08, 0.14, 8)
    blobs = CROWNS.setdefault(mat, [])
    blobs.append((PL.p(X, Y, z0 + h), 0.8 * r * S, 0.8))
    for k in range(4):
        b = 2 * math.pi * k / 4 + tr.uniform(-0.4, 0.4)
        dd = r * tr.uniform(0.35, 0.5)
        blobs.append((PL.p(X + dd * math.cos(b), Y + dd * math.sin(b), z0 + h - 0.15 * r + tr.uniform(-0.2, 0.2)), r * tr.uniform(0.55, 0.65) * S, 0.8))


# ------------------------------------------------------------------ the woods round Nyonyane's foot, a few trees out on the grass
spots = []
for _ in range(40000):
    X, Y = rng.uniform(-30.0, 30.0), rng.uniform(-6.0, 33.0)
    rho = dome_rho(X, Y)
    r = rng.uniform(1.5, 2.4)
    if len(spots) < 150 and 0.86 < rho < 1.42 and PL.r(X, Y) < PL.reach - 1.2 * r - 0.3 and trail_d(X, Y) > 1.4 + r \
            and all(math.hypot(X - sx, Y - sy) > 0.8 * (r + sr) for sx, sy, sr in spots):
        spots.append((X, Y, r))
for k, (X, Y, r) in enumerate(spots):
    mat = rng.choice((M['mlCrownA'], M['mlCrownB'], M['mlCrownA'], M['mlCrownDark']))
    tree(X, Y, 1.4 * r + rng.uniform(1.0, 2.5), r, mat, 200 + k)
LONE = ((-24.0, -2.0, 2.8), (4.5, -25.0, 2.6), (22.0, -6.0, 2.7), (-6.0, -12.5, 2.3), (20.0, 12.0, 2.6), (-20.5, -18.0, 3.0))
for k, (X, Y, r) in enumerate(LONE):
    tree(X, Y, 1.6 * r + 2.5, r, M['mlCrownC'], 90 + k)
for mat, blobs in CROWNS.items():
    blob_cloud(f'crowns{mat.name}', mat, blobs, subdivisions=3)
for k in range(7):                                                # granite boulders shed from the dome at its foot
    b = rng.uniform(-2.6, -0.5)
    X, Y = DX + DRX * math.cos(b), DY + DRY * math.sin(b)
    r = rng.uniform(0.8, 1.5)
    boulder(part(M['mlGranite']), X, Y, H(X, Y) - 0.2 * r, 1.3 * r, r, 0.8 * r, 30.0 + k)

# ------------------------------------------------------------------ the rest camp: beehive huts of thick grass thatch round the fire ring
HUT = ((2.2, -0.2), (2.25, 0.5), (2.15, 1.25), (1.9, 2.0), (1.5, 2.65), (1.0, 3.15), (0.5, 3.45), (0.15, 3.6))   # (radius, height)
NH = 32
for u, v in ((-4.6, 3.0), (0.2, 5.4), (4.8, 2.6), (-3.2, -4.2)):
    hx, hy = CAMP[0] + u, CAMP[1] + v
    a = math.atan2(-v, -u)                                        # its doorway facing the fire
    hz = H(hx, hy)
    hut = part(M['mlThatch'])
    rings = []
    for r, z in HUT:
        rings.append([hut.verts.new(PL.p(hx + r * math.cos(2 * math.pi * j / NH), hy + r * math.sin(2 * math.pi * j / NH), hz + z)) for j in range(NH)])
    for i in range(len(rings) - 1):
        for j in range(NH):
            hut.faces.new((rings[i][j], rings[i][(j + 1) % NH], rings[i + 1][(j + 1) % NH], rings[i + 1][j]))
    hut.faces.new(rings[-1])
    limb(hut, (hx, hy, hz + 3.5), (hx, hy, hz + 4.0), 0.35, 0.06, 10)   # the thatch's knot at its crown
    dx, dy = local(hx, hy, a, 2.12, 0.0)
    ellipsoid(part(M['mlDoor']), dx, dy, hz + 0.2, 0.25, 0.48, 0.85, a, 0.0, 0.0, 14)
for k in range(9):                                                # the fire ring's stones, a log across it
    b = 2 * math.pi * k / 9
    boulder(part(M['mlStone']), CAMP[0] + 0.85 * math.cos(b), CAMP[1] + 0.85 * math.sin(b), H(*CAMP) + 0.02, 0.24, 0.2, 0.16, 50.0 + k)
limb(part(M['mlLog']), (CAMP[0] - 0.6, CAMP[1] - 0.2, H(*CAMP) + 0.12), (CAMP[0] + 0.6, CAMP[1] + 0.25, H(*CAMP) + 0.12), 0.12, 0.11, 10)

# ------------------------------------------------------------------ the grass in tussocks
made = 0
for _ in range(14000):
    X, Y = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
    if made < 420 and noise.noise((X / 6.0, Y / 6.0, 8.0)) > -0.05 and PL.r(X, Y) < PL.reach - 0.8 and dome_rho(X, Y) > 1.5 \
            and pool_rho(X, Y) > 1.3 and trail_d(X, Y) > 1.5 and math.hypot(X - CAMP[0], Y - CAMP[1]) > 9.0:
        mat = M['mlTuft']
        if noise.noise((X / 12.0, Y / 12.0, 7.0)) > 0.25:
            mat = M['mlTuftDry']
        z0, h = H(X, Y), rng.uniform(0.7, 1.0)
        for k in range(7):                                         # a tussock: its blades leaning out
            b = 2 * math.pi * k / 7 + rng.uniform(-0.4, 0.4)
            lean = rng.uniform(0.15, 0.35) * h
            limb(part(mat), (X, Y, z0 - 0.02), (X + lean * math.cos(b), Y + lean * math.sin(b), z0 + h * rng.uniform(0.7, 1.0)), 0.07, 0.008, 4)
        made += 1


# ------------------------------------------------------------------ the mountain bikers on the trail
def bike(X, Y, a, frame):
    """A mountain bike drawn at the people's size, its rider standing on the pedals: fat-tyred wheels, the
    frame between them, the handlebar across."""
    z = H(X, Y)
    for u in (-0.8, 0.8):
        lx, ly = local(X, Y, a, u, -0.06)
        rx, ry = local(X, Y, a, u, 0.06)
        limb(part(M['mlTyre']), (lx, ly, z + 0.52), (rx, ry, z + 0.52), 0.52, 0.52, 20)
    p = {name: (*local(X, Y, a, u, 0.0), z + w) for name, u, w in (('rear', -0.8, 0.55), ('seat', -0.25, 1.2), ('head', 0.55, 1.15), ('front', 0.8, 0.55), ('crank', 0.0, 0.45))}
    for a0, b0 in (('rear', 'seat'), ('seat', 'head'), ('head', 'front'), ('seat', 'crank'), ('crank', 'rear'), ('crank', 'head')):
        limb(part(frame), p[a0], p[b0], 0.06, 0.06, 6)
    hx, hy = local(X, Y, a, 0.6, -0.4)
    gx, gy = local(X, Y, a, 0.6, 0.4)
    limb(part(M['mlTyre']), (hx, hy, z + 1.35), (gx, gy, z + 1.35), 0.04, 0.04, 6)
    return X, Y, z


riders = []
for k, mat in ((40, M['mlBikeA']), (44, M['mlBikeB']), (62, M['mlBikeC'])):   # strung out up the trail
    (x0, y0), (x1, y1) = TRAIL[k], TRAIL[k + 1]
    riders.append(bike(x0, y0, math.atan2(y1 - y0, x1 - x0), mat))

# ------------------------------------------------------------------ the animals
for x, y, a, g in ((-1.0, -8.0, 2.8, 1.0), (2.5, -10.0, 2.4, 0.0), (5.0, -7.5, 3.1, 1.0), (1.0, -12.5, 2.0, 1.0), (6.5, -11.5, 2.7, 0.0)):
    zebra(x, y, a, g)
for (x, y), s in (((7.5, -3.0), 1.0), ((5.6, -2.2), 0.5), ((6.0, -4.0), 0.48)):   # a warthog sow and her piglets trotting to the pool
    warthog(x, y, 0.3, s)
for x, y, a, g in ((15.0, -13.0, 2.5, 1.0), (18.0, -15.0, 2.9, 0.0), (16.5, -17.5, 2.2, 1.0), (19.5, -11.5, 3.3, 1.0)):
    blesbok(x, y, a, g)
nyala_bull(19.5, 5.5, -2.2)
nyala_ewe(21.5, 7.0, -2.5)
hippo(QX + 1.0, QY + 1.0, W, 2.8)
hippo(QX - 2.5, QY - 0.5, W, 0.4)
visitors = [(CAMP[0] - 1.6, CAMP[1] - 1.6, H(CAMP[0] - 1.6, CAMP[1] - 1.6)), (CAMP[0] + 1.7, CAMP[1] - 1.2, H(CAMP[0] + 1.7, CAMP[1] - 1.2)),
            (CAMP[0] + 0.3, CAMP[1] + 1.8, H(CAMP[0] + 0.3, CAMP[1] + 1.8))]
K.people(visitors + riders, PL.people_scale(exaggerate=1.5), seed=9)

for mat, bm in SHAPES.items():
    finish(f'{mat.name}Shapes', bm, mat, smooth_all=True)

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('mlilwane')
