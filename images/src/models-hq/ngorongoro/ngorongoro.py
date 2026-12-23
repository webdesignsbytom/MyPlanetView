# Ngorongoro Crater in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: a cut
# piece of the caldera some 50 m across, its floor sitting in a bowl and the crater's wall wrapping round
# the back and both sides in a steep arc, cut at the tile's edge, a rim line along its top. The wall's
# grassy slopes are ribbed and gullied, rock outcrops standing out of them in ledges, small smooth trees
# in the folds and along the rim, a few candelabra euphorbias. On the floor short grass, textured and in
# tufts, drier and greener in zones that blend into each other, greenest round the soda lake, whose clear
# shallows are edged with a white crust of soda, flamingos standing and feeding all round them as pale
# rose shapes; a grove of yellow-barked fever trees by the lake; a small hippo pool among reeds, two
# hippos showing their backs and heads. Zebras grazing in a group, a herd of wildebeest and a file of
# them crossing the track, a black rhino with its two horns, all at their real size as simple sculpted
# shapes; umbrella acacias; and a safari Land Cruiser on its dirt track, its roof hatch open and visitors
# standing up through it to watch.
# Run: blender -b --factory-startup -P ngorongoro.py -- ngorongoro-1024.png 1024 ngorongoro.blend [samples]
import os, sys, itertools
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.06, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(3521)


def water():
    """The lake: clear and shallow, tinted the soda lake's milky blue-grey the deeper it gets; shadows pass."""
    mat = material('ngWater', '#f4fafb', 0.05, bump=0.05, bump_scale=0.5 / S, transmission=1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf, out = n['Principled BSDF'], n['Material Output']
    bsdf.inputs['IOR'].default_value = 1.12
    clear = n.new('ShaderNodeBsdfTransparent')
    path = n.new('ShaderNodeLightPath')
    mix = n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Shadow Ray'], mix.inputs['Fac'])
    l.new(bsdf.outputs['BSDF'], mix.inputs[1])
    l.new(clear.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    vol = n.new('ShaderNodeVolumeAbsorption')
    vol.inputs['Color'].default_value = lin('#5fb5c0')
    vol.inputs['Density'].default_value = 20.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def grass():
    """The grass of the floor and the wall: drier and greener zones blending softly into each other (the
    ground's points carry how green and how far up the wall each lies), finely textured."""
    mat = material('ngGrass', '#b4a965', 0.95, bump=0.45, bump_scale=2.5 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links

    def attr(name):
        a = n.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def paint(col, fac, hexcol, blend='MIX'):
        m = n.new('ShaderNodeMix')
        m.data_type = 'RGBA'
        m.blend_type = blend
        l.new(fac, m.inputs[0])
        l.new(col, m.inputs[6])
        m.inputs[7].default_value = lin(hexcol)
        return m.outputs[2]

    dry = n.new('ShaderNodeRGB')
    dry.outputs[0].default_value = lin('#b4a965')
    col = paint(dry.outputs[0], attr('zone'), '#8c9f4f')
    col = paint(col, attr('slope'), '#6b8440')
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (0.35 * S)
    tex.inputs['Detail'].default_value = 3.0
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    fine = n.new('ShaderNodeMapRange')
    fine.inputs['From Min'].default_value, fine.inputs['From Max'].default_value = 0.35, 0.65
    fine.inputs['To Max'].default_value = 0.6
    l.new(tex.outputs['Fac'], fine.inputs['Value'])
    col = paint(col, fine.outputs['Result'], '#c4c2a8', 'MULTIPLY')
    l.new(col, n['Principled BSDF'].inputs['Base Color'])
    return mat


M['ngWater'] = water()
M['ngGrass'] = grass()
M['ngPool'] = material('ngPool', '#5b5d3f', 0.05, coat=0.5)
M['ngBed'] = material('ngBed', '#b9b39c', 0.9, vary='#aaa38b', vary_scale=0.3 / S)
M['ngSoda'] = material('ngSoda', '#ebe7da', 0.85, vary='#ddd8c6', vary_scale=0.2 / S, bump=0.3, bump_scale=0.5 / S)
M['ngMud'] = material('ngMud', '#5e5442', 0.6, vary='#665b47', vary_scale=0.5 / S, coat=0.2)
M['ngDirt'] = material('ngDirt', '#a48a66', 0.95, vary='#957b59', vary_scale=0.3 / S)
def rock():
    """The wall's rock: grey-brown, rough, darker down in its creases and hollows."""
    mat = material('ngRock', '#7d7566', 0.9, vary='#706858', vary_scale=0.4 / S, bump=0.6, bump_scale=1.2 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = 1.2 * S
    ao.only_local = True
    hollow = n.new('ShaderNodeMapRange')
    hollow.inputs['From Min'].default_value, hollow.inputs['From Max'].default_value = 1.0, 0.4
    l.new(ao.outputs['AO'], hollow.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    l.new(hollow.outputs['Result'], mix.inputs[0])
    l.new(col.links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = lin('#7a7670')
    l.new(mix.outputs[2], col)
    return mat


M['ngRock'] = rock()
M['ngCut'] = material('ngCut', '#6b665c', 0.9, vary='#625d54', vary_scale=0.3 / S, bump=0.4, bump_scale=1.0 / S)
M['ngSoil'] = material('ngSoil', '#7a654c', 0.95)
M['ngTuftDry'] = material('ngTuftDry', '#b2a560', 0.95)
M['ngTuftGreen'] = material('ngTuftGreen', '#879b4b', 0.95)
M['ngReed'] = material('ngReed', '#8d9a52', 0.9)
M['ngReedDry'] = material('ngReedDry', '#aca765', 0.9)
M['ngForest'] = material('ngForest', '#4b6a30', 0.9, vary='#557535', vary_scale=0.3 / S)
M['ngForest2'] = material('ngForest2', '#62843a', 0.9, vary='#6b8c40', vary_scale=0.3 / S)
M['ngEuphorbia'] = material('ngEuphorbia', '#4f6b36', 0.8)
M['ngEuphorbiaTrunk'] = material('ngEuphorbiaTrunk', '#6d6b52', 0.9)
M['ngAcacia'] = material('ngAcacia', '#6b8a3a', 0.9, vary='#7c9843', vary_scale=0.3 / S)
M['ngBark'] = material('ngBark', '#6a5a48', 0.9)
M['ngFever'] = material('ngFever', '#c8c25c', 0.8)
M['ngFeverLeaf'] = material('ngFeverLeaf', '#86a04a', 0.9, vary='#91aa52', vary_scale=0.3 / S)
M['ngZebraW'] = material('ngZebraW', '#efece4', 0.7)
M['ngZebraB'] = material('ngZebraB', '#232220', 0.7)
M['ngGnu'] = material('ngGnu', '#544d46', 0.8)
M['ngGnuDark'] = material('ngGnuDark', '#2a2826', 0.8)
M['ngRhino'] = material('ngRhino', '#77726a', 0.85)
M['ngHorn'] = material('ngHorn', '#b9ad97', 0.7)
M['ngHippo'] = material('ngHippo', '#605659', 0.5, coat=0.4)
M['ngFlamingo'] = material('ngFlamingo', '#efc6c0', 0.7)
M['ngFlamingoWing'] = material('ngFlamingoWing', '#e6aea8', 0.7)
M['ngBeak'] = material('ngBeak', '#2b2a28', 0.6)
M['ngCar'] = material('ngCar', '#b9ac85', 0.5, coat=0.3)
M['ngCarDark'] = material('ngCarDark', '#3c3e3c', 0.6)
M['ngGlass'] = material('ngGlass', '#2c353b', 0.15, coat=0.5)
M['ngTyre'] = material('ngTyre', '#232323', 0.8)


# ------------------------------------------------------------------ the bowl: the floor, the lake, the pool, the crater's wall wrapping round
BX, BY, FOOT = 0.0, -5.0, 17.5                                    # the floor's middle and how far out the wall's foot lies
WALL = 15.0


def lake(X, Y):
    """How far inside the lake's shore (0 on it, up to 1 at its middle)."""
    return 1.0 - ((X - 4.0) / 8.5) ** 2 - ((Y - 3.0) / 4.5) ** 2 + 0.12 * noise.noise((X / 3.5, Y / 3.5, 1.0))


def pool(X, Y):
    """How far inside the hippo pool's edge."""
    return 1.0 - ((X - 13.0) ** 2 + (Y + 6.0) ** 2) / 2.8 ** 2 + 0.15 * noise.noise((X / 1.5, Y / 1.5, 2.5))


def bowl(X, Y):
    """How far round the wall (metres along its foot, from the back), how far beyond its foot, and how much
    wall there is that way (none toward the front, where the tile cuts the floor)."""
    dx, dy = X - BX, Y - BY
    dist = math.hypot(dx, dy)
    th = math.atan2(dx, dy)
    foot = FOOT + 1.2 * noise.noise((2.0 * math.sin(th), 2.0 * math.cos(th), 12.0))
    return th * FOOT, dist - foot, sst(-0.8, -0.3, dy / (dist + 0.01))


def wall(X, Y):
    """The wall's height above the floor and how much of it is a rock outcrop."""
    arc, rise, face = bowl(X, Y)
    ribs = 2.2 * noise.noise((arc / 2.8, rise / 10.0, 4.0)) * sst(0.0, 3.0, rise)      # spurs and gullies down it
    crag = sst(0.36, 0.46, noise.noise((arc / 4.5, rise / 3.5, 11.0))) * sst(1.0, 2.5, rise) * sst(8.0, 6.0, rise)
    lumps = 0.7 + 0.5 * noise.noise((arc / 1.3, rise / 1.3, 14.0))          # the outcrops knobbly, standing out of the slope
    h = WALL * sst(0.0, 6.5, rise) - 2.5 * sst(7.5, 15.0, rise) + ribs + 0.8 * crag * lumps  # up to the rim, then down its outer side
    return face * h, face * crag


def track(X):
    """The dirt track across the front, y at x."""
    return -16.0 + 1.5 * math.sin(X / 8.0 + 0.4)


def H(X, Y):
    floor = 0.2 + 0.08 * noise.noise((X / 8.0, Y / 8.0, 2.0)) + 0.03 * noise.noise((X / 1.5, Y / 1.5, 3.0))
    q = lake(X, Y)
    shore = floor - 0.17 * sst(-0.25, 0.0, q)                       # down to the soda flats at the shore
    if q > 0.0:
        return shore - 0.55 * sst(0.0, 0.3, q)
    p = pool(X, Y)
    if p > 0.0:
        return floor - 0.6 * sst(0.0, 0.4, p)
    h, _ = wall(X, Y)
    return shore + h


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z / S < 0.02:
        if pool(X, Y) > -0.2:
            return 6
        return 0
    if lake(X, Y) > -0.2 + 0.12 * noise.noise((X / 2.0, Y / 2.0, 8.0)):
        return 1
    if pool(X, Y) > -0.4:
        return 6
    _, crag = wall(X, Y)
    if crag > 0.5:
        return 3
    if 0.45 < abs(Y - track(X)) < 1.25:
        return 4
    return 2


def side(z, x, y):
    """The cut: a skin of soil over the crater's grey volcanic rock."""
    if H(*plan_of(x, y)) - z / S > 0.8:
        return 7
    return 5


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['ngBed'], M['ngSoda'], M['ngGrass'], M['ngRock'], M['ngDirt'], M['ngSoil'], M['ngMud'], M['ngCut']],
                     pick, rings=320, segs=1000, side=side, side_rows=16)
BEFORE = set(bpy.data.objects)


def zone(X, Y):
    """How green the grass is: in soft zones, greenest round the lake and the pool."""
    return max(sst(-0.25, 0.25, noise.noise((X / 10.0, Y / 10.0, 9.0))), sst(-0.9, -0.3, lake(X, Y)), sst(-1.5, -0.3, pool(X, Y)))


def paint_points():
    """On each of the ground's points, for the grass's paint: how green it is, and how far up the wall."""
    me = ground.data
    co = [0.0] * (3 * len(me.vertices))
    me.vertices.foreach_get('co', co)
    green, slope = [], []
    for k in range(len(me.vertices)):
        X, Y = plan_of(co[3 * k], co[3 * k + 1])
        _, rise, face = bowl(X, Y)
        green.append(zone(X, Y))
        slope.append(face * sst(-0.5, 2.5, rise))
    for name, vals in (('zone', green), ('slope', slope)):
        me.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', vals)


paint_points()
K = Kit(PL)
K.clipped('lake', [(4.0 + 9.8 * math.cos(2 * math.pi * k / 90), 3.0 + 5.9 * math.sin(2 * math.pi * k / 90)) for k in range(90)], -0.7, 0.0)
K.clipped('pool', [(13.0 + 3.5 * math.cos(2 * math.pi * k / 48), -6.0 + 3.5 * math.sin(2 * math.pi * k / 48)) for k in range(48)], -0.7, 0.0)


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
    for u in (front, back):
        for v in (-spread, spread):
            x, y = local(x0, y0, a, u, v)
            limb(part(mat), (x, y, z0 + top), (x, y, z0), r0, r1, 8)
            ellipsoid(part(hoof), x, y, z0 + 0.04, r1 * 1.2, r1 * 1.2, 0.05, a, 0.0, 0.0, 8)


def zebra(x0, y0, a, graze):
    """A plains zebra, its body and neck banded black and white; graze 1 with its head down to the grass."""
    z0 = H(x0, y0)
    stripes = (M['ngZebraW'], M['ngZebraB'])
    body(stripes, x0, y0, z0, a, dense(((-0.78, 1.2, 0.12, 0.14), (-0.68, 1.16, 0.27, 0.33), (-0.35, 1.12, 0.31, 0.36), (0.05, 1.1, 0.3, 0.35),
                                        (0.4, 1.14, 0.27, 0.35), (0.62, 1.22, 0.2, 0.28), (0.72, 1.3, 0.08, 0.1)), 15), 14)
    legs(M['ngZebraW'], M['ngZebraB'], x0, y0, z0, a, 0.45, -0.5, 0.14, 1.0, 0.08, 0.05)
    hz = 1.6 - 1.15 * graze
    body(stripes, x0, y0, z0, a, dense(((0.5, 1.3, 0.15, 0.2), (0.95, hz + 0.05, 0.1, 0.13)), 7), 12)
    hx, hy = local(x0, y0, a, 1.05, 0.0)
    ellipsoid(part(M['ngZebraW']), hx, hy, z0 + hz, 0.28, 0.1, 0.12, a, 0.9 + 0.5 * graze, 0.0, 12)
    mx, my = local(x0, y0, a, 1.22, 0.0)
    ellipsoid(part(M['ngZebraB']), mx, my, z0 + hz - 0.2 - 0.05 * graze, 0.08, 0.08, 0.08, a, 0.0, 0.0, 8)
    tx, ty = local(x0, y0, a, -0.8, 0.0)
    ex, ey = local(x0, y0, a, -0.88, 0.0)
    limb(part(M['ngZebraB']), (tx, ty, z0 + 1.2), (ex, ey, z0 + 0.6), 0.03, 0.05, 6)


def wildebeest(x0, y0, a, down):
    """A blue wildebeest: high shoulders, a dark face and beard, its horns curving out; down 1 grazing."""
    z0 = H(x0, y0)
    body((M['ngGnu'],), x0, y0, z0, a, ((-0.8, 1.05, 0.12, 0.14), (-0.7, 1.05, 0.26, 0.3), (-0.3, 1.1, 0.32, 0.38), (0.15, 1.2, 0.33, 0.44),
                                        (0.5, 1.3, 0.28, 0.46), (0.66, 1.38, 0.12, 0.16)), 14)
    legs(M['ngGnu'], M['ngGnuDark'], x0, y0, z0, a, 0.45, -0.55, 0.14, 1.0, 0.07, 0.045)
    hx, hy = local(x0, y0, a, 1.0, 0.0)
    hz = 1.15 - 0.6 * down
    nx, ny = local(x0, y0, a, 0.55, 0.0)
    limb(part(M['ngGnu']), (nx, ny, z0 + 1.45), (hx, hy, z0 + hz + 0.1), 0.2, 0.14, 10)
    ellipsoid(part(M['ngGnuDark']), hx, hy, z0 + hz, 0.32, 0.12, 0.14, a, 1.0 + 0.4 * down, 0.0, 12)
    bx, by = local(x0, y0, a, 0.8, 0.0)
    ellipsoid(part(M['ngGnuDark']), bx, by, z0 + 1.05 - 0.2 * down, 0.1, 0.07, 0.22, a, 0.3, 0.0, 8)   # its beard
    cx, cy = local(x0, y0, a, 0.92, 0.0)
    for v in (-1.0, 1.0):                                          # its horns, out and up
        ox, oy = local(x0, y0, a, 0.92, 0.22 * v)
        limb(part(M['ngGnuDark']), (cx, cy, z0 + hz + 0.2), (ox, oy, z0 + hz + 0.35), 0.04, 0.015, 6)
    tx, ty = local(x0, y0, a, -0.82, 0.0)
    ex, ey = local(x0, y0, a, -0.9, 0.0)
    limb(part(M['ngGnuDark']), (tx, ty, z0 + 1.05), (ex, ey, z0 + 0.45), 0.03, 0.06, 6)


def rhino(x0, y0, a):
    """A black rhino: heavy, grey, a long front horn and a shorter one behind it."""
    z0 = H(x0, y0)
    body((M['ngRhino'],), x0, y0, z0, a, ((-1.5, 1.12, 0.12, 0.15), (-1.35, 1.12, 0.42, 0.45), (-0.8, 1.12, 0.6, 0.55), (0.0, 1.12, 0.62, 0.56),
                                          (0.6, 1.18, 0.56, 0.58), (1.0, 1.12, 0.4, 0.46), (1.3, 0.95, 0.3, 0.33), (1.65, 0.76, 0.21, 0.23),
                                          (1.9, 0.64, 0.13, 0.13), (1.97, 0.62, 0.03, 0.03)), 18)
    legs(M['ngRhino'], M['ngRhino'], x0, y0, z0, a, 0.6, -0.9, 0.33, 0.85, 0.19, 0.16)
    fx, fy = local(x0, y0, a, 1.8, 0.0)
    tx, ty = local(x0, y0, a, 2.0, 0.0)
    limb(part(M['ngHorn']), (fx, fy, z0 + 0.74), (tx, ty, z0 + 1.42), 0.13, 0.015, 10)
    sx, sy = local(x0, y0, a, 1.5, 0.0)
    ux, uy = local(x0, y0, a, 1.57, 0.0)
    limb(part(M['ngHorn']), (sx, sy, z0 + 0.95), (ux, uy, z0 + 1.28), 0.1, 0.015, 10)
    for v in (-1.0, 1.0):                                          # its ears
        ex, ey = local(x0, y0, a, 1.15, 0.2 * v)
        ellipsoid(part(M['ngRhino']), ex, ey, z0 + 1.42, 0.05, 0.08, 0.13, a, 0.0, 0.3 * v, 8)


def flamingo(x0, y0, a, feeding, zb):
    """A lesser flamingo standing in the shallows, pale rose; feeding with its head down in the water."""
    ellipsoid(part(M['ngFlamingo']), x0, y0, zb, 0.3, 0.13, 0.15, a, -0.15, 0.0, 10)
    wx, wy = local(x0, y0, a, -0.06, 0.0)
    ellipsoid(part(M['ngFlamingoWing']), wx, wy, zb + 0.06, 0.24, 0.135, 0.1, a, -0.15, 0.0, 10)
    for v in (-0.04, 0.04):                                        # its legs down into the water
        lx, ly = local(x0, y0, a, -0.02, v)
        limb(part(M['ngFlamingo']), (lx, ly, zb - 0.1), (lx, ly, -0.2), 0.015, 0.012, 5)
    ax, ay = local(x0, y0, a, 0.22, 0.0)
    bx, by = local(x0, y0, a, 0.3, 0.0)
    if feeding:
        limb(part(M['ngFlamingo']), (ax, ay, zb + 0.05), (bx, by, 0.05), 0.04, 0.03, 6)
        return
    cx, cy = local(x0, y0, a, 0.2, 0.0)
    limb(part(M['ngFlamingo']), (ax, ay, zb + 0.05), (bx, by, zb + 0.4), 0.04, 0.035, 6)
    limb(part(M['ngFlamingo']), (bx, by, zb + 0.4), (cx, cy, zb + 0.6), 0.035, 0.03, 6)
    hx, hy = local(x0, y0, a, 0.27, 0.0)
    ellipsoid(part(M['ngFlamingo']), hx, hy, zb + 0.62, 0.07, 0.04, 0.04, a, 0.3, 0.0, 8)
    kx, ky = local(x0, y0, a, 0.36, 0.0)
    limb(part(M['ngBeak']), (hx, hy, zb + 0.6), (kx, ky, zb + 0.52), 0.025, 0.01, 6)


# ------------------------------------------------------------------ the wall: outcrops of rock, small trees in its folds and along its rim, candelabra euphorbias
def boulder(bm, x0, y0, z0, rx, ry, rz, seed):
    """A rough block of rock: a ball dented and knobbed by noise, its top flattened a little."""
    m = Matrix.Translation(PL.p(x0, y0, z0)) @ Matrix.Rotation(seed, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    made = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Identity(4))
    for v in made['verts']:
        c = v.co.copy()
        k = 1.0 + 0.25 * noise.noise((c.x * 1.6 + seed, c.y * 1.6, c.z * 1.6)) + 0.1 * noise.noise((c.x * 5.0, c.y * 5.0 + seed, c.z * 5.0))
        v.co = m @ Vector((c.x * k, c.y * k, min(c.z * k, 0.7)))


rocks = []
for _ in range(40000):
    X, Y = rng.uniform(-25.0, 25.0), rng.uniform(-20.0, 25.0)
    _, crag = wall(X, Y)
    r = rng.uniform(0.45, 1.0) + 0.5 * crag
    if len(rocks) < 400 and crag > 0.12 and PL.r(X, Y) < PL.reach - 1.3 * r - 0.3 and all(math.hypot(X - sx, Y - sy) > 0.65 * (r + sr) for sx, sy, sr in rocks):
        rocks.append((X, Y, r))
        boulder(part(M['ngRock']), X, Y, H(X, Y) - 0.2 * r, r * rng.uniform(0.9, 1.3), r * rng.uniform(0.7, 1.0), r * rng.uniform(0.8, 1.2), rng.uniform(0.0, 6.0))
crowns, crowns2, spots = [], [], []
for _ in range(12000):
    X, Y = rng.uniform(-25.0, 25.0), rng.uniform(-20.0, 25.0)
    r = rng.uniform(0.6, 1.0)
    arc, rise, face = bowl(X, Y)
    _, crag = wall(X, Y)
    fold = noise.noise((arc / 2.8, rise / 10.0, 4.0)) < -0.2 and 0.5 < rise < 7.0
    rim = 6.0 < rise < 9.0 and noise.noise((X / 3.0, Y / 3.0, 13.0)) > -0.3
    if (face > 0.5 and (fold or rim) and crag < 0.1 and PL.r(X, Y) < PL.reach - 1.2 * r - 0.3
            and all(math.hypot(X - sx, Y - sy) > 0.75 * (r + sr) for sx, sy, sr in spots)):
        spots.append((X, Y, r))
        crowns.append((PL.p(X, Y, H(X, Y) + 0.7 * r), r * S, 0.8))
        crowns, crowns2 = crowns2, crowns                          # the two greens in turn
blob_cloud('wallTrees', M['ngForest'], crowns, subdivisions=3)
blob_cloud('wallTrees2', M['ngForest2'], crowns2, subdivisions=3)


def euphorbia(x0, y0, h, seed):
    """A candelabra euphorbia: a short grey trunk, its green arms curving out and up like a candelabra's."""
    tr = random.Random(seed)
    z0 = H(x0, y0)
    zt = z0 + 0.4 * h
    limb(part(M['ngEuphorbiaTrunk']), (x0, y0, z0 - 0.3), (x0, y0, zt), 0.28, 0.22, 10)
    limb(part(M['ngEuphorbia']), (x0, y0, zt - 0.1), (x0, y0, z0 + h), 0.2, 0.17, 8)
    ellipsoid(part(M['ngEuphorbia']), x0, y0, z0 + h, 0.17, 0.17, 0.17, 0.0, 0.0, 0.0, 8)
    for k in range(7):
        b = 2 * math.pi * k / 7 + tr.uniform(-0.3, 0.3)
        out = tr.uniform(0.6, 1.0)
        top = z0 + h * tr.uniform(0.75, 0.95)
        zb = zt + tr.uniform(0.0, 0.4)
        ex, ey = x0 + out * math.cos(b), y0 + out * math.sin(b)
        limb(part(M['ngEuphorbia']), (x0, y0, zb), (ex, ey, zb + 0.3), 0.18, 0.17, 8)
        ellipsoid(part(M['ngEuphorbia']), ex, ey, zb + 0.3, 0.17, 0.17, 0.17, 0.0, 0.0, 0.0, 8)
        limb(part(M['ngEuphorbia']), (ex, ey, zb + 0.3), (ex, ey, top), 0.17, 0.15, 8)
        ellipsoid(part(M['ngEuphorbia']), ex, ey, top, 0.15, 0.15, 0.17, 0.0, 0.0, 0.0, 8)


placed = 0
for _ in range(4000):
    X, Y = rng.uniform(-25.0, 25.0), rng.uniform(-20.0, 25.0)
    arc, rise, face = bowl(X, Y)
    if (placed < 5 and face > 0.6 and 1.5 < rise < 5.0 and noise.noise((arc / 2.8, rise / 10.0, 4.0)) > 0.1 and PL.r(X, Y) < PL.reach - 2.5
            and all(math.hypot(X - sx, Y - sy) > 2.5 for sx, sy, _ in spots)):
        euphorbia(X, Y, rng.uniform(5.0, 6.5), 80 + placed)
        spots.append((X, Y, 1.5))
        placed += 1

# ------------------------------------------------------------------ the floor: tufts of grass, reeds and hippos in the pool, a grove of fever trees
made = 0
for _ in range(12000):
    X, Y = rng.uniform(-25.0, 25.0), rng.uniform(-25.0, 20.0)
    _, rise, face = bowl(X, Y)
    if made < 1800 and PL.r(X, Y) < PL.reach - 0.5 and rise * face < 0.5 and lake(X, Y) < -0.3 and pool(X, Y) < -0.5 and abs(Y - track(X)) > 1.6:
        mat = M['ngTuftDry']
        if zone(X, Y) > 0.5:
            mat = M['ngTuftGreen']
        z0, h = H(X, Y), rng.uniform(0.3, 0.5)
        for k in range(5):                                         # a tuft: a few blades leaning out
            b = 2 * math.pi * k / 5 + rng.uniform(-0.4, 0.4)
            lean = rng.uniform(0.12, 0.3) * h
            limb(part(mat), (X, Y, z0 - 0.02), (X + lean * math.cos(b), Y + lean * math.sin(b), z0 + h * rng.uniform(0.7, 1.0)), 0.05, 0.006, 4)
        made += 1

for _ in range(500):                                              # reeds round the back of the pool
    X, Y = rng.uniform(9.0, 17.0), rng.uniform(-10.0, -2.0)
    if -0.6 < pool(X, Y) < 0.15 and Y > -7.0:
        z0 = H(X, Y)
        for k in range(6):
            b, lean = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.05, 0.25)
            mat = M['ngReed']
            if rng.random() < 0.3:
                mat = M['ngReedDry']
            limb(part(mat), (X, Y, z0 - 0.05), (X + lean * math.cos(b), Y + lean * math.sin(b), z0 + rng.uniform(1.0, 1.7)), 0.06, 0.008, 4)


def hippo(x0, y0, a):
    """A hippo low in the water: its broad back, and its head with eyes, ears and nostrils just showing."""
    ellipsoid(part(M['ngHippo']), x0, y0, -0.3, 1.5, 0.75, 0.6, a, 0.0, 0.0, 16)
    hx, hy = local(x0, y0, a, 1.65, 0.0)
    ellipsoid(part(M['ngHippo']), hx, hy, -0.05, 0.6, 0.42, 0.32, a, 0.0, 0.0, 14)
    for v in (-1.0, 1.0):
        ex, ey = local(x0, y0, a, 1.4, 0.22 * v)
        ellipsoid(part(M['ngHippo']), ex, ey, 0.24, 0.09, 0.09, 0.08, a, 0.0, 0.0, 8)
        ox, oy = local(x0, y0, a, 1.25, 0.25 * v)
        ellipsoid(part(M['ngHippo']), ox, oy, 0.33, 0.05, 0.07, 0.09, a, 0.0, 0.0, 8)
        nx, ny = local(x0, y0, a, 2.1, 0.15 * v)
        ellipsoid(part(M['ngHippo']), nx, ny, 0.13, 0.12, 0.11, 0.1, a, 0.0, 0.0, 8)


hippo(12.0, -5.0, -1.9)
hippo(14.3, -5.4, -1.3)


def fever(x0, y0, h, seed):
    """A fever tree: a tall sulphur-yellow trunk forking into a few rising limbs, light airy crowns at their ends."""
    tr = random.Random(seed)
    z0 = H(x0, y0)
    fz = z0 + 0.45 * h
    limb(part(M['ngFever']), (x0, y0, z0 - 0.2), (x0, y0, fz), 0.24, 0.18, 10)
    blobs = []
    for k in range(4):
        b = 2 * math.pi * k / 4 + tr.uniform(-0.4, 0.4)
        out = tr.uniform(0.15, 0.25) * h
        ex, ey, ez = x0 + out * math.cos(b), y0 + out * math.sin(b), z0 + h * tr.uniform(0.82, 0.95)
        limb(part(M['ngFever']), (x0, y0, fz - 0.1), (ex, ey, ez), 0.14, 0.07, 8)
        blobs.append((PL.p(ex, ey, ez + 0.3), tr.uniform(1.0, 1.3) * S, 0.45))
    blob_cloud(f'fever{seed}', M['ngFeverLeaf'], blobs, subdivisions=3)


for k, (x, y, h) in enumerate(((-11.0, 4.5, 7.5), (-8.0, 7.2, 8.0), (-12.0, 7.8, 7.0), (-6.3, 4.2, 6.5), (-4.5, 9.0, 7.2))):
    fever(x, y, h, 40 + k)


# ------------------------------------------------------------------ umbrella acacias on the floor
def acacia(x0, y0, h, r, seed):
    """An umbrella thorn: a slim trunk forking into a few rising limbs under a broad flat crown."""
    tr = random.Random(seed)
    z0 = H(x0, y0)
    fx, fy, fz = x0 + tr.uniform(-0.3, 0.3), y0 + tr.uniform(-0.3, 0.3), z0 + 0.45 * h
    limb(part(M['ngBark']), (x0, y0, z0 - 0.2), (fx, fy, fz), 0.22, 0.16, 10)
    for k in range(4):
        b = 2 * math.pi * k / 4 + tr.uniform(-0.3, 0.3)
        limb(part(M['ngBark']), (fx, fy, fz), (fx + 0.45 * r * math.cos(b), fy + 0.45 * r * math.sin(b), z0 + 0.88 * h), 0.13, 0.07, 8)
    blobs = []
    for _ in range(9):
        b, d = tr.uniform(0.0, 2 * math.pi), r * math.sqrt(tr.uniform(0.0, 0.7))
        blobs.append((PL.p(x0 + d * math.cos(b), y0 + d * math.sin(b), z0 + h + tr.uniform(-0.15, 0.15)), r * tr.uniform(0.38, 0.5) * S, 0.32))
    blob_cloud(f'acacia{seed}', M['ngAcacia'], blobs, subdivisions=3)


for k, (x, y, h, r) in enumerate(((-15.5, -13.0, 5.0, 3.0), (13.0, -16.0, 4.5, 2.6))):
    acacia(x, y, h, r, 60 + k)

# ------------------------------------------------------------------ the animals
for k, (x, y, a) in enumerate(((-8.0, -2.0, -0.3), (-6.0, 0.0, -0.1), (-9.5, 1.0, 0.4), (-5.0, -3.5, 0.2), (-10.5, -4.5, -0.6), (-7.5, -6.0, 0.1))):
    zebra(x, y, a, k % 2)
herd = []
for _ in range(3000):
    x, y = rng.uniform(-4.0, 4.0), -9.0 + rng.uniform(-3.0, 3.0)
    if len(herd) < 9 and all(math.hypot(x - hx, y - hy) > 2.1 for hx, hy in herd):
        herd.append((x, y))
for k, (x, y) in enumerate(herd):
    a = rng.uniform(-0.8, 0.8)
    if k % 4 == 0:                                                 # a few turned the other way
        a += math.pi
    wildebeest(x, y, a, rng.uniform(0.0, 1.0))
for k in range(5):                                                # a file of them crossing the track at the front, toward the lake
    weave = 0.5 * math.sin(k * 2.1)
    wildebeest(-9.0 + 1.85 * k + weave, -20.5 + 1.95 * k - weave, 0.8 + rng.uniform(-0.2, 0.2), rng.uniform(0.0, 0.3))
rhino(7.5, -12.5, 2.93)
flock = 0
while flock < 90:                                                 # flamingos in the shallows all round, thickest along the far shore
    X, Y = rng.uniform(-5.0, 13.0), rng.uniform(-2.0, 8.0)
    q = lake(X, Y)
    if 0.03 < q < 0.3 and (Y > 3.0 or rng.random() < 0.5):
        flamingo(X, Y, rng.uniform(0.0, 2 * math.pi), rng.random() < 0.4, rng.uniform(0.9, 1.0))
        flock += 1

# ------------------------------------------------------------------ the safari Land Cruiser on its track, its roof hatch open, visitors standing up through it
CX = 2.0
CY, CA = track(CX), math.atan(1.5 / 8.0 * math.cos(CX / 8.0 + 0.4))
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
        limb(part(M['ngTyre']), (wx, wy, cz + 0.42), (ox, oy, cz + 0.42), 0.42, 0.42, 16)
sx, sy = local(CX, CY, CA, -2.52, 0.0)
ex, ey = local(CX, CY, CA, -2.75, 0.0)
limb(part(M['ngTyre']), (sx, sy, cz + 1.1), (ex, ey, cz + 1.1), 0.38, 0.38, 16)   # the spare wheel
visitors = []
for u, v in ((-0.9, 0.35), (0.1, -0.35), (-1.6, -0.3)):
    px, py = local(CX, CY, CA, u, v)
    visitors.append((px, py, cz + 0.55))
K.people(visitors, PL.people_scale(), seed=5)

for mat, bm in SHAPES.items():
    finish(f'{mat.name}Shapes', bm, mat, smooth_all=True)
K.build({'lake': M['ngWater'], 'pool': M['ngPool'], 'car': M['ngCar'], 'glass': M['ngGlass'], 'dark': M['ngCarDark']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('ngorongoro')
