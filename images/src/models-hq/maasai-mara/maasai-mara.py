# The Maasai Mara in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: a
# crossing of the Mara River on a tile of golden savanna. The river, muddy and brown, curves across
# the tile between steep earth banks; on the far side the wildebeest of the Great Migration mass at
# the top of the bank and pour down a trampled ramp of mud into the water, a line of them swimming
# across, heads up, toward the near bank, where the first climb out up another ramp and trot away. A
# crocodile cruises toward them, only its back, eyes and snout above the water, and another basks on a
# mud bar. On the grass, golden with greener patches and tufted, zebra and topi graze, a topi standing
# lookout on a termite mound; behind, umbrella acacias, a kopje of rounded granite boulders with a
# Masai giraffe beside it, an elephant, and more wildebeest grazing. A safari Land Cruiser stands on its
# track at the front, visitors up through its roof hatch, and a hot-air balloon drifts low over the
# plain at the back, drawn a little smaller than life. The river is cut clean at the tile's edge, its
# surface level to the rim over a matte section.
# Run: blender -b --factory-startup -P maasai-mara.py -- maasai-mara-1024.png 1024 maasai-mara.blend [samples]
import os, sys, itertools
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(4417)
R_EDGE = 1.495                                                    # the river's section at the tile's edge (units)
W = -0.5                                                          # the river's surface
BED = -1.5                                                        # its bed
UP = 1.4                                                          # the plain's height over the tile's level, so the banks stand high over the water
RX = -4.0                                                         # where the herd's ramp meets the water on the far side
EX = 6.2                                                          # where they climb out on the near side


def river():
    """The Mara: muddy, brown and opaque, a sheen on it, the current drawing paler streaks along it."""
    mat = material('mrRiver', '#7a6849', 0.12, coat=0.3, bump=0.06, bump_scale=0.6 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    stretch = n.new('ShaderNodeMapping')
    stretch.inputs['Scale'].default_value = (1.0 / (7.0 * S), 1.0 / (0.9 * S), 1.0)
    l.new(coord, stretch.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 3.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.48, 0.66
    l.new(tex.outputs['Fac'], span.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(span.outputs['Result'], mix.inputs[0])
    mix.inputs[6].default_value = lin('#7a6849')
    mix.inputs[7].default_value = lin('#8e7c5a')
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


def river_cut():
    """The river in section at the tile's edge: matte, muddy brown darkening with depth; no shadow cast."""
    mat = material('mrRiverCut', '#5c4d36', 0.75)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + (BED - 0.1) * S
    span.inputs['From Max'].default_value = G + W * S
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#3e3426')
    ramp.color_ramp.elements[1].color = lin('#62533a')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(bsdf.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def savanna():
    """The grass: golden, in soft patches greener and drier, finely textured."""
    mat = material('mrGrass', '#bba460', 0.95, bump=0.45, bump_scale=2.5 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    out = n.new('ShaderNodeRGB')
    out.outputs[0].default_value = lin('#bba460')
    col = out.outputs[0]
    for f, seed, a, b, hexcol, blend in ((14.0, 0.0, 0.5, 0.62, '#97a052', 'MIX'), (9.0, 5.0, 0.52, 0.64, '#c9b77a', 'MIX'), (0.35, 9.0, 0.35, 0.65, '#c8c4aa', 'MULTIPLY')):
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
        mix.blend_type = blend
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


def giraffe_coat():
    """A Masai giraffe's coat: jagged brown patches parted by a net of cream."""
    mat = material('mrGiraffe', '#8a5a2f', 0.8)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 1.0 / (0.3 * S)
    vor.inputs['Randomness'].default_value = 1.0
    warp = n.new('ShaderNodeTexNoise')
    warp.inputs['Scale'].default_value = 1.0 / (0.25 * S)
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    l.new(coord, warp.inputs['Vector'])
    jag = n.new('ShaderNodeMix')
    jag.data_type = 'VECTOR'
    jag.inputs[0].default_value = 0.04
    l.new(coord, jag.inputs[4])
    l.new(warp.outputs['Color'], jag.inputs[5])
    l.new(jag.outputs[1], vor.inputs['Vector'])
    net = n.new('ShaderNodeMapRange')
    net.inputs['From Min'].default_value, net.inputs['From Max'].default_value = 0.05, 0.09
    l.new(vor.outputs['Distance'], net.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(net.outputs['Result'], mix.inputs[0])
    mix.inputs[6].default_value = lin('#eadcbc')
    mix.inputs[7].default_value = lin('#86552b')
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['mrRiver'] = river()
M['mrRiverCut'] = river_cut()
M['mrGrass'] = savanna()
M['mrBank'] = creased(material('mrBank', '#8b6d4c', 0.95, vary='#7d6244', vary_scale=0.4 / S, bump=0.5, bump_scale=2.0 / S), 1.0)
M['mrMud'] = creased(material('mrMud', '#5f4b36', 0.55, vary='#6a543c', vary_scale=0.3 / S, coat=0.2, bump=0.4, bump_scale=2.0 / S), 0.8)
M['mrDirt'] = material('mrDirt', '#a88c66', 0.95, vary='#9a7f5c', vary_scale=0.3 / S)
M['mrSoil'] = material('mrSoil', '#7a644b', 0.95)
M['mrTuftDry'] = material('mrTuftDry', '#c2ad66', 0.95)
M['mrTuftGreen'] = material('mrTuftGreen', '#8f9c4c', 0.95)
M['mrAcacia'] = material('mrAcacia', '#6b8a3a', 0.9, vary='#7c9843', vary_scale=0.3 / S)
M['mrBark'] = material('mrBark', '#5e5143', 0.9)
M['mrGranite'] = creased(material('mrGranite', '#9a948b', 0.85, vary='#8b857c', vary_scale=0.8 / S, bump=0.3, bump_scale=3.0 / S), 1.5)
M['mrMound'] = creased(material('mrMound', '#a3784f', 0.95, vary='#956c46', vary_scale=0.5 / S, bump=0.5, bump_scale=4.0 / S), 0.6)
M['mrGnu'] = material('mrGnu', '#544d46', 0.8)
M['mrGnuDark'] = material('mrGnuDark', '#2a2826', 0.8)
M['mrZebraW'] = material('mrZebraW', '#efece4', 0.7)
M['mrZebraB'] = material('mrZebraB', '#232220', 0.7)
M['mrTopi'] = material('mrTopi', '#8a5c38', 0.8)
M['mrTopiDark'] = material('mrTopiDark', '#3a2f28', 0.8)
M['mrTopiLeg'] = material('mrTopiLeg', '#b58f5e', 0.8)
M['mrHorn'] = material('mrHorn', '#3a352f', 0.6)
M['mrGiraffe'] = giraffe_coat()
M['mrGiraffeLeg'] = material('mrGiraffeLeg', '#e4d5b4', 0.8)
M['mrElephant'] = creased(material('mrElephant', '#7f7a73', 0.9, vary='#75706a', vary_scale=0.6 / S, bump=0.4, bump_scale=6.0 / S), 0.4)
M['mrIvory'] = material('mrIvory', '#ece4cf', 0.5)
M['mrCroc'] = material('mrCroc', '#4c4d35', 0.6, vary='#56573c', vary_scale=0.4 / S, coat=0.2, bump=0.4, bump_scale=8.0 / S)
M['mrWake'] = material('mrWake', '#a8977a', 0.5)
M['mrCar'] = material('mrCar', '#b9ac85', 0.5, coat=0.3)
M['mrCarDark'] = material('mrCarDark', '#3c3e3c', 0.6)
M['mrGlass'] = material('mrGlass', '#2c353b', 0.15, coat=0.5)
M['mrTyre'] = material('mrTyre', '#232323', 0.8)
M['mrGoreYellow'] = material('mrGoreYellow', '#f1c232', 0.6)
M['mrGoreBlue'] = material('mrGoreBlue', '#2f63b0', 0.6)
M['mrWicker'] = material('mrWicker', '#8a6a3e', 0.9)
M['mrRope'] = material('mrRope', '#5c5348', 0.8)


# ------------------------------------------------------------------ the plain, the river curving across it between steep banks, ramps worn down them
def middle(X):
    """Where the river's middle runs, y at x."""
    return -3.0 + 3.0 * math.sin(X / 11.0 + 0.4)


def half(X):
    return 5.0 + 0.6 * noise.noise((X / 7.0, 0.5, 1.0))


def ramp(X, d):
    """How much the bank is worn down into a ramp at x: on the far bank where the herd comes down, on the
    near bank where it climbs out."""
    if d > 0.0:
        return sst(-9.5, -6.5, X) * sst(0.5, -2.5, X)
    return sst(2.5, 4.5, X) * sst(10.0, 7.5, X)


def bar(X, d):
    """A mud bar on the inside of the bend under the near bank."""
    return math.exp(-((X + 14.0) / 3.5) ** 2 - ((d + half(X) - 1.4) / 1.5) ** 2)


def track(X):
    return -19.0 + 1.2 * math.sin(X / 9.0)


def plain(X, Y):
    return UP + 0.25 * noise.noise((X / 12.0, Y / 12.0, 2.0)) + 0.6 * sst(0.0, 28.0, Y) + 0.08 * noise.noise((X / 2.5, Y / 2.5, 3.0))


def H(X, Y):
    d = Y - middle(X)
    hw = half(X)
    wide = 1.3 + 5.5 * ramp(X, d) + 0.4 * noise.noise((X / 3.0, d, 4.0)) + 9.0 * sst(PL.reach - 14.0, PL.reach - 2.0, PL.r(X, Y))   # the banks easing into slopes at the rim
    rise = sst(hw, hw + wide, abs(d))
    bed = BED + 0.1 * noise.noise((X / 4.0, Y / 4.0, 5.0)) + (W + 0.35 - BED) * bar(X, d)
    return bed + (plain(X, Y) - bed) * rise


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def trail(X, Y):
    """How far (X, Y) lies from the paths the herd has worn to the ramps' heads, back across the plain."""
    d = Y - middle(X)
    far = abs(X - RX + 0.25 * (d - 8.0) + 1.2 * math.sin(Y / 4.0)) + 50.0 * sst(7.5, 5.5, d)
    near = abs(X - EX - 0.3 * (d + 8.0) + 1.0 * math.sin(Y / 3.5)) + 50.0 * sst(-7.5, -5.5, d)
    return min(far, near)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    d = Y - middle(X)
    if Z < W + 0.5:
        return 2
    if ramp(X, d) > 0.4 and abs(d) < half(X) + 6.5:
        return 2
    if nz < 0.8:
        return 1
    if abs(abs(Y - track(X)) - 0.7) < 0.35:                      # the track's two wheel ruts
        return 3
    if trail(X, Y) < 0.9 + 0.4 * noise.noise((X / 2.0, Y / 2.0, 6.0)):
        return 3
    return 0


def side(z, x, y):
    return 4


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['mrGrass'], M['mrBank'], M['mrMud'], M['mrDirt'], M['mrSoil']],
                     pick, rings=330, segs=1050, side=side, side_rows=8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def water():
    """The river: its surface level right to the tile's edge (the banks rise over it everywhere else), and
    there its section down to below its bed, a crisp square corner between the two."""
    NS = 720
    Rm = R_EDGE / S
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(rr * math.cos(2 * math.pi * k / NS), rr * math.sin(2 * math.pi * k / NS), W)) for k in range(NS)]
             for rr in (Rm * 0.25, Rm * 0.5, Rm * 0.75, Rm)]
    centre = bm.verts.new(PL.p(0.0, 0.0, W))
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    edge = rings[-1]
    foot = [bm.verts.new(PL.p(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS), BED - 0.1)) for k in range(NS)]
    for k in range(NS):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % NS], edge[(k + 1) % NS])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('river', bm, [M['mrRiver'], M['mrRiverCut']], smooth=False)


water()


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


def wildebeest(x0, y0, z0, a, down):
    """A blue wildebeest: high shoulders, a dark face and beard, its horns curving out; down 1 grazing, below
    naught its head held up (swimming)."""
    body((M['mrGnu'],), x0, y0, z0, a, ((-0.8, 1.05, 0.12, 0.14), (-0.7, 1.05, 0.26, 0.3), (-0.3, 1.1, 0.32, 0.38), (0.15, 1.2, 0.33, 0.44),
                                        (0.5, 1.3, 0.28, 0.46), (0.66, 1.38, 0.12, 0.16)), 14)
    legs(M['mrGnu'], M['mrGnuDark'], x0, y0, z0, a, 0.45, -0.55, 0.14, 1.0, 0.07, 0.045)
    hx, hy = local(x0, y0, a, 1.0, 0.0)
    hz = 1.15 - 0.6 * down
    nx, ny = local(x0, y0, a, 0.55, 0.0)
    limb(part(M['mrGnu']), (nx, ny, z0 + 1.45), (hx, hy, z0 + hz + 0.1), 0.2, 0.14, 10)
    ellipsoid(part(M['mrGnuDark']), hx, hy, z0 + hz, 0.32, 0.12, 0.14, a, 1.0 + 0.4 * down, 0.0, 12)
    bx, by = local(x0, y0, a, 0.8, 0.0)
    ellipsoid(part(M['mrGnuDark']), bx, by, z0 + hz - 0.1, 0.1, 0.07, 0.22, a, 0.3, 0.0, 8)   # its beard
    cx, cy = local(x0, y0, a, 0.92, 0.0)
    for v in (-1.0, 1.0):                                          # its horns, out and up
        ox, oy = local(x0, y0, a, 0.92, 0.22 * v)
        limb(part(M['mrGnuDark']), (cx, cy, z0 + hz + 0.2), (ox, oy, z0 + hz + 0.35), 0.04, 0.015, 6)
    tx, ty = local(x0, y0, a, -0.82, 0.0)
    ex, ey = local(x0, y0, a, -0.9, 0.0)
    limb(part(M['mrGnuDark']), (tx, ty, z0 + 1.05), (ex, ey, z0 + 0.45), 0.03, 0.06, 6)


def zebra(x0, y0, a, graze):
    """A plains zebra, its body and neck banded black and white; graze 1 with its head down to the grass."""
    z0 = H(x0, y0)
    stripes = (M['mrZebraW'], M['mrZebraB'])
    body(stripes, x0, y0, z0, a, dense(((-0.78, 1.2, 0.12, 0.14), (-0.68, 1.16, 0.27, 0.33), (-0.35, 1.12, 0.31, 0.36), (0.05, 1.1, 0.3, 0.35),
                                        (0.4, 1.14, 0.27, 0.35), (0.62, 1.22, 0.2, 0.28), (0.72, 1.3, 0.08, 0.1)), 15), 14)
    legs(M['mrZebraW'], M['mrZebraB'], x0, y0, z0, a, 0.45, -0.5, 0.14, 1.0, 0.08, 0.05)
    hz = 1.6 - 1.15 * graze
    body(stripes, x0, y0, z0, a, dense(((0.5, 1.3, 0.15, 0.2), (0.95, hz + 0.05, 0.1, 0.13)), 7), 12)
    hx, hy = local(x0, y0, a, 1.05, 0.0)
    ellipsoid(part(M['mrZebraW']), hx, hy, z0 + hz, 0.28, 0.1, 0.12, a, 0.9 + 0.5 * graze, 0.0, 12)
    mx, my = local(x0, y0, a, 1.22, 0.0)
    ellipsoid(part(M['mrZebraB']), mx, my, z0 + hz - 0.2 - 0.05 * graze, 0.08, 0.08, 0.08, a, 0.0, 0.0, 8)
    tx, ty = local(x0, y0, a, -0.8, 0.0)
    ex, ey = local(x0, y0, a, -0.88, 0.0)
    limb(part(M['mrZebraB']), (tx, ty, z0 + 1.2), (ex, ey, z0 + 0.6), 0.03, 0.05, 6)


def topi(x0, y0, z0, a, graze):
    """A topi: a sleek rufous antelope, high at the shoulder, dark patches on its face and upper legs, its
    lower legs tan, its ringed horns curving back."""
    body((M['mrTopi'],), x0, y0, z0, a, ((-0.75, 1.0, 0.1, 0.12), (-0.65, 1.0, 0.22, 0.27), (-0.25, 1.05, 0.26, 0.31), (0.2, 1.15, 0.26, 0.36),
                                         (0.5, 1.25, 0.2, 0.34), (0.64, 1.32, 0.09, 0.12)), 14)
    for u in (0.42, -0.52):
        for v in (-0.12, 0.12):
            x, y = local(x0, y0, a, u, v)
            limb(part(M['mrTopiDark']), (x, y, z0 + 0.98), (x, y, z0 + 0.5), 0.075, 0.05, 8)
            limb(part(M['mrTopiLeg']), (x, y, z0 + 0.52), (x, y, z0), 0.05, 0.035, 8)
    hz = 1.75 - 1.15 * graze
    nx, ny = local(x0, y0, a, 0.52, 0.0)
    hx, hy = local(x0, y0, a, 0.88, 0.0)
    limb(part(M['mrTopi']), (nx, ny, z0 + 1.35), (hx, hy, z0 + hz + 0.08), 0.15, 0.1, 10)
    ellipsoid(part(M['mrTopiDark']), hx + 0.12 * math.cos(a), hy + 0.12 * math.sin(a), z0 + hz - 0.05, 0.3, 0.09, 0.11, a, 1.0 + 0.4 * graze, 0.0, 12)
    for v in (-1.0, 1.0):                                          # its horns, up and back
        bx, by = local(x0, y0, a, 0.86, 0.05 * v)
        ox, oy = local(x0, y0, a, 0.7, 0.12 * v)
        limb(part(M['mrHorn']), (bx, by, z0 + hz + 0.12), (ox, oy, z0 + hz + 0.48 - 0.3 * graze), 0.035, 0.012, 6)


def giraffe(x0, y0, a, browse):
    """A Masai giraffe: long legs, sloping back, its long neck reaching up, the small head with its
    ossicones; its coat in jagged patches."""
    z0 = H(x0, y0)
    body((M['mrGiraffe'],), x0, y0, z0, a, ((-0.95, 2.0, 0.1, 0.12), (-0.82, 2.02, 0.32, 0.4), (-0.3, 2.12, 0.38, 0.48), (0.3, 2.3, 0.4, 0.55),
                                            (0.72, 2.45, 0.3, 0.44), (0.88, 2.55, 0.12, 0.16)), 16)
    for u, top in ((0.5, 2.2), (-0.65, 2.0)):
        for v in (-0.2, 0.2):
            x, y = local(x0, y0, a, u, v)
            g = H(x, y)
            limb(part(M['mrGiraffe']), (x, y, z0 + top), (x, y, g + 1.0), 0.11, 0.07, 8)
            limb(part(M['mrGiraffeLeg']), (x, y, g + 1.02), (x, y, g), 0.07, 0.055, 8)
    nx, ny = local(x0, y0, a, 0.62, 0.0)
    hx, hy = local(x0, y0, a, 1.25 + 0.3 * browse, 0.0)
    hz = 4.6 - 0.3 * browse
    limb(part(M['mrGiraffe']), (nx, ny, z0 + 2.55), (hx, hy, z0 + hz - 0.1), 0.26, 0.12, 12)
    fx, fy = local(x0, y0, a, 1.42 + 0.3 * browse, 0.0)
    ellipsoid(part(M['mrGiraffe']), fx, fy, z0 + hz, 0.32, 0.12, 0.14, a, 0.45, 0.0, 12)
    for v in (-1.0, 1.0):
        ox, oy = local(x0, y0, a, 1.28 + 0.3 * browse, 0.07 * v)
        limb(part(M['mrGiraffeLeg']), (ox, oy, z0 + hz + 0.1), (ox, oy, z0 + hz + 0.32), 0.03, 0.025, 6)   # ossicones
        ex, ey = local(x0, y0, a, 1.22 + 0.3 * browse, 0.17 * v)
        ellipsoid(part(M['mrGiraffe']), ex, ey, z0 + hz + 0.08, 0.05, 0.12, 0.04, a, 0.0, 0.0, 8)
    tx, ty = local(x0, y0, a, -0.97, 0.0)
    ex, ey = local(x0, y0, a, -1.05, 0.0)
    limb(part(M['mrGiraffe']), (tx, ty, z0 + 2.0), (ex, ey, z0 + 1.1), 0.03, 0.02, 6)
    ellipsoid(part(M['mrGnuDark']), ex, ey, z0 + 1.0, 0.05, 0.05, 0.14, a, 0.0, 0.0, 8)


def elephant(x0, y0, a):
    """An African elephant: its great body on pillar legs, the high domed head, wide ears spread, the trunk
    hanging and curling, tusks curving forward."""
    z0 = H(x0, y0)
    body((M['mrElephant'],), x0, y0, z0, a, dense(((-1.7, 2.0, 0.3, 0.35), (-1.5, 2.0, 0.85, 0.95), (-0.7, 2.15, 1.0, 1.08), (0.3, 2.3, 0.98, 1.08),
                                                    (0.95, 2.4, 0.78, 0.92), (1.25, 2.45, 0.3, 0.4)), 12), 20)
    for u in (0.75, -1.05):
        for v in (-0.5, 0.5):
            x, y = local(x0, y0, a, u, v)
            limb(part(M['mrElephant']), (x, y, z0 + 2.0), (x, y, H(x, y)), 0.34, 0.3, 14)
    hx, hy = local(x0, y0, a, 1.55, 0.0)
    ellipsoid(part(M['mrElephant']), hx, hy, z0 + 2.65, 0.62, 0.56, 0.68, a, 0.0, 0.0, 18)
    for v in (-1.0, 1.0):                                          # the ears, spread
        ex, ey = local(x0, y0, a, 1.3, 0.72 * v)
        ellipsoid(part(M['mrElephant']), ex, ey, z0 + 2.55, 0.1, 0.62, 0.78, a + 0.35 * v, 0.0, -0.1 * v, 14)
        bx, by = local(x0, y0, a, 1.85, 0.24 * v)
        ox, oy = local(x0, y0, a, 2.35, 0.3 * v)
        limb(part(M['mrIvory']), (bx, by, z0 + 2.1), (ox, oy, z0 + 1.75), 0.075, 0.025, 8)
    pts = []
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):                          # the trunk, hanging and curling forward at its tip
        u = 2.0 + 0.15 * t + 0.35 * t ** 4
        pts.append((*local(x0, y0, a, u, 0.0), z0 + 2.35 - 1.95 * t + 0.4 * t ** 4))
    for i in range(4):
        limb(part(M['mrElephant']), pts[i], pts[i + 1], 0.24 - 0.04 * i, 0.2 - 0.04 * i, 12)
    tx, ty = local(x0, y0, a, -1.72, 0.0)
    ex, ey = local(x0, y0, a, -1.85, 0.0)
    limb(part(M['mrElephant']), (tx, ty, z0 + 2.1), (ex, ey, z0 + 1.1), 0.05, 0.03, 6)


def croc(x0, y0, z0, a):
    """A Nile crocodile, long and low: the broad body, the heavy tail tapering, the long snout, eyes and
    nostrils raised, its legs splayed."""
    body((M['mrCroc'],), x0, y0, z0, a, dense(((-2.4, 0.18, 0.03, 0.03), (-1.7, 0.2, 0.13, 0.11), (-0.9, 0.24, 0.27, 0.17), (-0.3, 0.27, 0.44, 0.21),
                                               (0.35, 0.27, 0.43, 0.21), (0.85, 0.26, 0.3, 0.17), (1.15, 0.25, 0.21, 0.14), (1.55, 0.21, 0.15, 0.09),
                                               (2.15, 0.18, 0.08, 0.06), (2.25, 0.18, 0.03, 0.03)), 18), 14)
    for v in (-1.0, 1.0):
        ex, ey = local(x0, y0, a, 1.2, 0.11 * v)
        ellipsoid(part(M['mrCroc']), ex, ey, z0 + 0.37, 0.07, 0.05, 0.05, a, 0.0, 0.0, 8)
        for u, back in ((0.55, 0.15), (-0.55, -0.2)):
            sx, sy = local(x0, y0, a, u, 0.3 * v)
            fx, fy = local(x0, y0, a, u + back, 0.75 * v)
            limb(part(M['mrCroc']), (sx, sy, z0 + 0.22), (fx, fy, z0 + 0.04), 0.08, 0.05, 6)
    nx, ny = local(x0, y0, a, 2.15, 0.0)
    ellipsoid(part(M['mrCroc']), nx, ny, z0 + 0.26, 0.06, 0.07, 0.04, a, 0.0, 0.0, 8)


def boulder(bm, x0, y0, z0, rx, ry, rz, seed):
    """A rounded granite boulder: a ball softly dented by noise."""
    m = Matrix.Translation(PL.p(x0, y0, z0)) @ Matrix.Rotation(seed, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    made = bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0, matrix=Matrix.Identity(4))
    for v in made['verts']:
        c = v.co.copy()
        k = 1.0 + 0.12 * noise.noise((c.x * 1.3 + seed, c.y * 1.3, c.z * 1.3)) + 0.03 * noise.noise((c.x * 4.0, c.y * 4.0 + seed, c.z * 4.0))
        v.co = m @ Vector((c.x * k, c.y * k, c.z * k))


def acacia(x0, y0, h, r, seed):
    """An umbrella thorn: a slim trunk forking into a few rising limbs under a broad flat crown."""
    tr = random.Random(seed)
    z0 = H(x0, y0)
    fx, fy, fz = x0 + tr.uniform(-0.3, 0.3), y0 + tr.uniform(-0.3, 0.3), z0 + 0.45 * h
    limb(part(M['mrBark']), (x0, y0, z0 - 0.2), (fx, fy, fz), 0.24, 0.17, 10)
    for k in range(4):
        b = 2 * math.pi * k / 4 + tr.uniform(-0.3, 0.3)
        limb(part(M['mrBark']), (fx, fy, fz), (fx + 0.45 * r * math.cos(b), fy + 0.45 * r * math.sin(b), z0 + 0.88 * h), 0.14, 0.07, 8)
    blobs = []
    for _ in range(11):
        b, dd = tr.uniform(0.0, 2 * math.pi), r * math.sqrt(tr.uniform(0.0, 0.7))
        blobs.append((PL.p(x0 + dd * math.cos(b), y0 + dd * math.sin(b), z0 + h + tr.uniform(-0.15, 0.15)), r * tr.uniform(0.38, 0.5) * S, 0.32))
    blob_cloud(f'acacia{seed}', M['mrAcacia'], blobs, subdivisions=3)


# ------------------------------------------------------------------ the grass in tufts
made = 0
for _ in range(14000):
    X, Y = rng.uniform(-30.0, 30.0), rng.uniform(-30.0, 30.0)
    d = Y - middle(X)
    if made < 1600 and PL.r(X, Y) < PL.reach - 0.5 and abs(d) > half(X) + 7.0 and abs(Y - track(X)) > 1.6 and trail(X, Y) > 1.6:
        mat = M['mrTuftDry']
        if noise.noise((X / 14.0, Y / 14.0, 7.0)) > 0.1:
            mat = M['mrTuftGreen']
        z0, h = H(X, Y), rng.uniform(0.35, 0.6)
        for k in range(5):                                         # a tuft: a few blades leaning out
            b = 2 * math.pi * k / 5 + rng.uniform(-0.4, 0.4)
            lean = rng.uniform(0.12, 0.3) * h
            limb(part(mat), (X, Y, z0 - 0.02), (X + lean * math.cos(b), Y + lean * math.sin(b), z0 + h * rng.uniform(0.7, 1.0)), 0.05, 0.006, 4)
        made += 1

# ------------------------------------------------------------------ acacias, the kopje, the termite mound
for k, (x, y, h, r) in enumerate(((15.0, 16.5, 6.5, 4.2), (21.0, 13.0, 5.5, 3.6), (-21.0, 9.0, 5.0, 3.4), (-2.0, 22.0, 6.0, 4.0))):
    acacia(x, y, h, r, 60 + k)
for x, y, rx, ry, rz, seed in ((6.0, 20.0, 2.8, 2.4, 2.2, 1.0), (9.2, 21.5, 2.2, 2.0, 1.9, 2.0), (7.6, 18.2, 1.6, 1.4, 1.2, 3.0),
                               (4.0, 21.8, 1.9, 1.7, 1.5, 4.0), (10.6, 19.2, 1.3, 1.2, 1.0, 5.0), (7.2, 22.6, 1.5, 1.4, 1.6, 6.0)):
    boulder(part(M['mrGranite']), x, y, H(x, y) - 0.3 * rz, rx, ry, rz, seed)
MX, MY = 15.0, -14.0
mound = bmesh.new()
made_cone = bmesh.ops.create_cone(mound, cap_ends=True, segments=24, radius1=1.3, radius2=0.6, depth=1.4, matrix=Matrix.Translation((0.0, 0.0, 0.7)))
for v in made_cone['verts']:
    c = v.co
    k = 1.0 + 0.18 * noise.noise((c.x * 2.0, c.y * 2.0, c.z * 2.0 + 3.0))
    v.co = PL.p(MX + c.x * k, MY + c.y * k, H(MX, MY) - 0.1 + c.z)
finish('termiteMound', mound, M['mrMound'], smooth_all=True)

# ------------------------------------------------------------------ the crossing: the herd massing on the far bank, pouring down the ramp, swimming, climbing out
herd = []
for _ in range(6000):                                             # thickest at the top of the bank about the ramp's head
    X = RX + rng.gauss(0.0, 5.0)
    Y = middle(X) + half(X) + 2.0 + 6.0 * ramp(X, 1.0) + 13.0 * rng.random() ** 2
    if len(herd) < 34 and -18.0 < X < 2.0 and PL.r(X, Y) < PL.reach - 2.0 and math.hypot(X + 23.0, Y - 2.5) > 5.0 \
            and all(math.hypot(X - hx, Y - hy) > 1.75 for hx, hy in herd):
        herd.append((X, Y))
for X, Y in herd:                                                 # pressing toward the ramp's head
    a = math.atan2(middle(RX) + half(RX) + 4.0 - Y, RX - X) + rng.uniform(-0.35, 0.35)
    wildebeest(X, Y, H(X, Y), a, rng.uniform(0.0, 0.15))
for k in range(6):                                                # going down the ramp in a stream
    X = RX + 1.3 * math.sin(k * 1.9) + rng.uniform(-0.3, 0.3)
    Y = middle(X) + half(X) + 5.2 - 0.95 * k
    wildebeest(X, Y, H(X, Y), -math.pi / 2 + rng.uniform(-0.3, 0.3), 0.15)
wakes = bmesh.new()
for k in range(8):                                                # swimming across, heads up
    t = (k + 0.5) / 8
    X = RX + (EX - RX) * t + rng.uniform(-0.8, 0.8)
    Y = middle(X) + (half(X) - 1.2) * (1.0 - 2.0 * t) + rng.uniform(-0.6, 0.6)
    a = math.atan2(middle(EX) - half(EX) - Y, EX - X) + rng.uniform(-0.25, 0.25)
    wildebeest(X, Y, W - 1.5, a, -1.2)
    for v in (-1.0, 1.0):                                         # the ripple spreading back from it in a V
        wx, wy = local(X, Y, a, -1.0, 0.35 * v)
        ellipsoid(wakes, wx, wy, W, 1.2, 0.1, 0.03, a + 0.35 * v, 0.0, 0.0, 12)
for k in range(3):                                                # climbing out up the near ramp
    X = EX + rng.uniform(-1.2, 1.2)
    Y = middle(X) - half(X) - 0.8 - 1.5 * k
    wildebeest(X, Y, H(X, Y), -math.pi / 2 + rng.uniform(-0.4, 0.4), 0.0)
for X, Y in ((5.0, -13.0), (8.0, -14.5), (6.5, -16.5), (10.0, -12.5)):   # and trotting away across the near plain
    wildebeest(X, Y, H(X, Y), -1.2 + rng.uniform(-0.3, 0.3), 0.0)
grazers = []
for _ in range(3000):                                             # more of the migration grazing across the plain behind
    X, Y = rng.uniform(-20.0, 26.0), rng.uniform(14.0, 28.0)
    if len(grazers) < 12 and PL.r(X, Y) < PL.reach - 2.0 and math.hypot(X - 7.5, Y - 20.5) > 5.5 and math.hypot(X + 23.0, Y - 2.5) > 5.5 \
            and math.hypot(X - 3.5, Y - 15.5) > 3.0 and math.hypot(X - 13.5, Y - 11.5) > 5.0 \
            and all(math.hypot(X - gx, Y - gy) > 2.6 for gx, gy in grazers):
        grazers.append((X, Y))
for X, Y in grazers:
    wildebeest(X, Y, H(X, Y), rng.uniform(0.0, 2 * math.pi), rng.uniform(0.5, 1.0))

CRX, CRY = 13.0, middle(13.0) + 0.5                               # a crocodile cruising up toward the swimmers
CRA = math.atan2(middle(2.0) - CRY, 2.0 - CRX) + 0.1
croc(CRX, CRY, W - 0.25, CRA)
for v in (-1.0, 1.0):
    wx, wy = local(CRX, CRY, CRA, -0.6, 0.5 * v)
    ellipsoid(wakes, wx, wy, W, 2.4, 0.1, 0.03, CRA + 0.2 * v, 0.0, 0.0, 12)
BX = -14.0                                                        # another basking on the mud bar
croc(BX, middle(BX) - half(BX) + 1.5, H(BX, middle(BX) - half(BX) + 1.5) - 0.05, 0.4)
splash = []
for k in range(6):                                                # the water churned where they plunge in
    b = 2 * math.pi * k / 6
    splash.append((PL.p(RX + 1.1 * math.cos(b), middle(RX) + half(RX) - 0.6 + 0.6 * math.sin(b), W + 0.1), 0.75 * S, 0.35))
blob_cloud('splash', M['mrWake'], splash, subdivisions=2)
finish('wakes', wakes, M['mrWake'], smooth_all=True)

# ------------------------------------------------------------------ zebra and topi, the giraffe by the kopje, the elephant
for k, (x, y, a) in enumerate(((12.0, 9.5, 2.6), (14.5, 11.0, 3.0), (10.5, 12.5, 2.2), (15.5, 13.5, 2.8), (17.5, 10.0, 3.4))):
    zebra(x, y, a, k % 2)
topi(MX, MY, H(MX, MY) + 1.3, 2.4, 0.0)                           # standing lookout on the termite mound
for k, (x, y, a) in enumerate(((18.5, -11.0, 2.9), (17.0, -17.5, 1.9), (12.0, -18.0, 2.2))):
    topi(x, y, H(x, y), a, k % 2)
giraffe(3.5, 15.5, -0.5, 0.0)
elephant(-23.0, 2.5, 0.25)

# ------------------------------------------------------------------ the safari Land Cruiser on its track, its roof hatch open, visitors standing up through it
CX = -10.0
CY, CA = track(CX), math.atan(1.2 / 9.0 * math.cos(CX / 9.0)) + 0.35
cz = H(CX, CY)
K.turned_box('car', CX, CY, 4.9, 1.9, cz + 0.55, cz + 1.35, CA)
bx, by = local(CX, CY, CA, -0.35, 0.0)
K.turned_box('car', bx, by, 3.9, 1.86, cz + 1.35, cz + 1.95, CA)
K.turned_box('glass', bx, by, 3.7, 1.9, cz + 1.45, cz + 1.85, CA)
fx, fy = local(CX, CY, CA, 2.05, 0.0)
K.turned_box('car', fx, fy, 0.8, 1.88, cz + 1.35, cz + 1.5, CA)
for u in (-1.9, 1.0):                                              # the roof rails either side of the open hatch
    rx, ry = local(CX, CY, CA, u, 0.0)
    K.turned_box('dark', rx, ry, 0.08, 1.7, cz + 1.95, cz + 2.05, CA)
for v in (-0.85, 0.85):
    rx, ry = local(CX, CY, CA, -0.45, v)
    K.turned_box('dark', rx, ry, 2.9, 0.08, cz + 1.95, cz + 2.05, CA)
gx, gy = local(CX, CY, CA, 2.5, 0.0)
K.turned_box('dark', gx, gy, 0.12, 1.9, cz + 0.5, cz + 1.2, CA)  # the bull bar
for u in (1.5, -1.5):
    for v in (-0.88, 0.88):
        wx, wy = local(CX, CY, CA, u, v)
        ox, oy = local(CX, CY, CA, u, v + math.copysign(0.25, v))
        limb(part(M['mrTyre']), (wx, wy, cz + 0.42), (ox, oy, cz + 0.42), 0.42, 0.42, 16)
sx, sy = local(CX, CY, CA, -2.52, 0.0)
ex, ey = local(CX, CY, CA, -2.75, 0.0)
limb(part(M['mrTyre']), (sx, sy, cz + 1.1), (ex, ey, cz + 1.1), 0.38, 0.38, 16)   # the spare wheel
visitors = []
for u, v in ((-0.9, 0.35), (0.1, -0.35), (-1.6, -0.3)):
    px, py = local(CX, CY, CA, u, v)
    visitors.append((px, py, cz + 0.55))

# ------------------------------------------------------------------ the balloon drifting low over the plain at the back
BLX, BLY = -10.0, 18.0
BZ = H(BLX, BLY) + 9.0                                            # the basket's floor
PROFILE = ((1.0, 2.6), (1.5, 3.4), (2.4, 4.5), (3.3, 5.8), (3.95, 7.2), (4.3, 8.6), (4.3, 9.7), (3.95, 10.9), (3.0, 12.0), (1.7, 12.7))
CROWN = 13.0                                                      # the envelope's crown
NG = 24
env = bmesh.new()
rings = []
for r, z in PROFILE:
    rings.append([env.verts.new(PL.p(BLX + r * math.cos(2 * math.pi * k / NG), BLY + r * math.sin(2 * math.pi * k / NG), BZ + z)) for k in range(NG)])
for i in range(len(rings) - 1):
    for k in range(NG):
        f = env.faces.new((rings[i][k], rings[i][(k + 1) % NG], rings[i + 1][(k + 1) % NG], rings[i + 1][k]))
        f.material_index = (k // 2) % 2                           # gores two panels wide, yellow and blue in turn
crown_v = env.verts.new(PL.p(BLX, BLY, BZ + CROWN))
for k in range(NG):
    env.faces.new((rings[-1][k], rings[-1][(k + 1) % NG], crown_v)).material_index = (k // 2) % 2
multi('balloon', env, [M['mrGoreYellow'], M['mrGoreBlue']], smooth=True)
K.box('basket', BLX - 0.65, BLY - 0.65, BLX + 0.65, BLY + 0.65, BZ, BZ + 1.1)
for k in range(4):                                                # the ropes up to the envelope's mouth
    a = math.pi / 4 + math.pi / 2 * k
    limb(part(M['mrRope']), (BLX + 0.9 * math.cos(a), BLY + 0.9 * math.sin(a), BZ + 1.1), (BLX + math.cos(a), BLY + math.sin(a), BZ + 2.6), 0.03, 0.03, 4)
limb(part(M['mrCarDark']), (BLX, BLY, BZ + 1.9), (BLX, BLY, BZ + 2.3), 0.22, 0.18, 10)   # the burner
for u, v in ((-0.3, 0.25), (0.3, -0.25)):
    visitors.append((BLX + u, BLY + v, BZ + 0.05))
K.people(visitors, PL.people_scale(), seed=5)

for mat, bm in SHAPES.items():
    finish(f'{mat.name}Shapes', bm, mat, smooth_all=True)
K.build({'car': M['mrCar'], 'glass': M['mrGlass'], 'dark': M['mrCarDark'], 'basket': M['mrWicker']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('maasai-mara')
