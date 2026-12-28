# The Terracotta Army in the high-quality look (hq.py, parts.py), laid out in metres: a close-up of the east
# end of Pit 1 by the First Emperor's tomb at Xi'an, near enough to see the figures. The pit sunk in the
# loess with its grey brick floor; four corridors between rammed-earth partition walls, the imprints of the
# roof timbers across their tops and of the posts down their sides, the decayed sleepers at their feet;
# the vanguard in three ranks across the front (kneeling archers, standing archers, unarmoured bowmen in
# robes); armoured infantry four abreast in the corridors behind their officers, the general at the head
# of one; in another a chariot team, four harnessed horses with the chariot's decayed remains behind them,
# its charioteer and two warriors; at the back the restoration area, figures broken, headless or lying,
# their pieces on the floor, charred beams fallen across the walls; the visitors' rail round the pit's
# edge and a few visitors on the ground above it.
# The figures are built here from shared parts (armour of plates in relief, robes with their layered hems
# and folds, belts, leg wraps, square-toed shoes, topknots, caps, hands closed round the long-gone
# weapons, each on its base, in the grey-brown clay with faint traces of paint), each kind one mesh
# stood in many places; the general is a CC BY scan (_sources/terracotta-general/).
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P terracotta-army.py -- terracotta-army-1024.png 1024 terracotta-army.blend [samples]
import itertools, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1974)
PL = Plan(0.11)
S = PL.S
K = Kit(PL)
UID = itertools.count()
TURN = math.radians(-2.0)           # the plan's turn on the tile: the corridors run 30 degrees off the camera's line
I4 = Matrix.Identity(4)
CLAY, ROBE = 0, 1                   # a figure's material slots: bare clay (faces, hands, shoes, bases), clothing with paint traces


# ------------------------------------------------------------------ materials
def clay(name, painted):
    """Fired clay in the army's grey-brown, each figure a little warmer or greyer, mottled with the soil;
    the clothing with faint traces of its paint."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.86
    coord = n.new('ShaderNodeTexCoord')
    info = n.new('ShaderNodeObjectInfo')
    tone = n.new('ShaderNodeValToRGB')
    els = tone.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#7a6f62')
    els[1].position, els[1].color = 1.0, lin('#94806b')
    els.new(0.45).color = lin('#857b70')
    l.new(info.outputs['Random'], tone.inputs['Fac'])
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 7.0
    noise.inputs['Detail'].default_value = 6.0
    l.new(coord.outputs['Object'], noise.inputs['Vector'])
    blot = n.new('ShaderNodeValToRGB')
    be = blot.color_ramp.elements
    be[0].position, be[0].color = 0.45, (1.0, 1.0, 1.0, 1.0)
    be[1].position, be[1].color = 0.78, (0.8, 0.78, 0.75, 1.0)
    l.new(noise.outputs['Fac'], blot.inputs['Fac'])
    mul = n.new('ShaderNodeMix')
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(tone.outputs['Color'], mul.inputs[6])
    l.new(blot.outputs['Color'], mul.inputs[7])
    out = mul.outputs[2]
    if painted:
        tn = n.new('ShaderNodeTexNoise')
        tn.inputs['Scale'].default_value = 4.5
        tn.inputs['Detail'].default_value = 4.0
        l.new(coord.outputs['Object'], tn.inputs['Vector'])
        mask = n.new('ShaderNodeValToRGB')
        me_ = mask.color_ramp.elements
        me_[0].position, me_[0].color = 0.57, (0.0, 0.0, 0.0, 1.0)
        me_[1].position, me_[1].color = 0.68, (0.42, 0.42, 0.42, 1.0)
        l.new(tn.outputs['Fac'], mask.inputs['Fac'])
        many = n.new('ShaderNodeMath')
        many.operation = 'MULTIPLY'
        many.inputs[1].default_value = 3.7
        l.new(info.outputs['Random'], many.inputs[0])
        fr = n.new('ShaderNodeMath')
        fr.operation = 'FRACT'
        l.new(many.outputs[0], fr.inputs[0])
        pal = n.new('ShaderNodeValToRGB')
        pal.color_ramp.interpolation = 'CONSTANT'
        pe = pal.color_ramp.elements
        pe[0].position, pe[0].color = 0.0, lin('#7c9078')
        pe[1].position, pe[1].color = 0.75, lin('#8495a8')
        pe.new(0.25).color = lin('#ac9a6c')
        pe.new(0.5).color = lin('#9a8ca4')
        l.new(fr.outputs[0], pal.inputs['Fac'])
        mix = n.new('ShaderNodeMix')
        mix.data_type, mix.blend_type = 'RGBA', 'MIX'
        l.new(mask.outputs['Color'], mix.inputs['Factor'])
        l.new(out, mix.inputs[6])
        l.new(pal.outputs['Color'], mix.inputs[7])
        out = mix.outputs[2]
    l.new(out, bsdf.inputs['Base Color'])
    bt = n.new('ShaderNodeTexNoise')
    bt.inputs['Scale'].default_value = 70.0
    bt.inputs['Detail'].default_value = 8.0
    l.new(coord.outputs['Object'], bt.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.12
    bump.inputs['Distance'].default_value = 0.01
    l.new(bt.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return cavity(mat, 0.012, 0.5)


def brick_floor(name):
    """The pit's floor of grey bricks, dusty."""
    mat = material(name, '#77736c', 0.9, bump=0.12, bump_scale=500)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.inputs['Color1'].default_value = lin('#7d7972')
    br.inputs['Color2'].default_value = lin('#6c6862')
    br.inputs['Mortar'].default_value = lin('#58544e')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.0011
    br.inputs['Brick Width'].default_value = 0.034
    br.inputs['Row Height'].default_value = 0.017
    l.new(coord.outputs['Object'], br.inputs['Vector'])
    dust = n.new('ShaderNodeTexNoise')
    dust.inputs['Scale'].default_value = 30.0
    dust.inputs['Detail'].default_value = 5.0
    l.new(coord.outputs['Object'], dust.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    re_ = ramp.color_ramp.elements
    re_[0].position, re_[0].color = 0.35, (1.0, 1.0, 1.0, 1.0)
    re_[1].position, re_[1].color = 0.75, (1.12, 1.08, 1.02, 1.0)
    l.new(dust.outputs['Fac'], ramp.inputs['Fac'])
    mul = n.new('ShaderNodeMix')
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(br.outputs['Color'], mul.inputs[6])
    l.new(ramp.outputs['Color'], mul.inputs[7])
    l.new(mul.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['clay'] = clay('terracotta', False)
M['clayRobe'] = clay('terracottaPainted', True)
M['loess'] = material('loess', '#cfb68a', 0.93, vary='#c2a87a', vary_scale=7, bump=0.25, bump_scale=180)
M['earth'] = layered('rammedEarth', ['#8e7254', '#9c7e5c', '#86694e', '#977958', '#8b6f52'], scale=75.0, distortion=0.8, rough=0.95, bump=0.35, bump_scale=240)
M['looseEarth'] = material('looseEarth', '#ab8b62', 0.95, vary='#9b7c56', vary_scale=40, bump=0.5, bump_scale=200)
M['bricks'] = brick_floor('pitBricks')
M['kerbCap'] = material('kerbCap', '#bdb4a5', 0.8, vary='#b0a696', vary_scale=20, bump=0.1, bump_scale=200)
M['rail'] = material('pitRail', '#454b50', 0.42, metallic=0.6)
M['chariotWood'] = material('chariotWood', '#62503c', 0.9, vary='#54432f', vary_scale=60, bump=0.2, bump_scale=300)
M['charred'] = material('charredBeam', '#56493b', 0.95, vary='#4a3f33', vary_scale=40, bump=0.3, bump_scale=200)
M['harness'] = material('harness', '#5e554b', 0.7, vary='#544c43', vary_scale=40)
M['bronzeOld'] = material('bronzeOld', '#7d6c4a', 0.45, metallic=0.6)


# ------------------------------------------------------------------ shapes for the figures, in metres about their feet, facing -y
def crs(pts, n):
    """A Catmull-Rom curve through pts (vectors or numbers), n steps a span."""
    if len(pts) < 3 or n <= 1:
        return list(pts)
    ext = [pts[0] * 2 - pts[1]] + list(pts) + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / n
            out.append((p1 * 2 + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * (t * t) + (p1 * 3 - p0 - p2 * 3 + p3) * (t * t * t)) * 0.5)
    out.append(pts[-1])
    return out


def skin(bm, rings, mi, caps=(True, True), smooth=True, loop=False):
    """Faces through rings of points (each the same length, going round), the ends capped by fans."""
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(vs[0])
    fs = []
    pairs = list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if loop else [])
    for a, b in pairs:
        for k in range(n):
            j = (k + 1) % n
            fs.append(bm.faces.new((a[k], a[j], b[j], b[k])))
    if not loop:
        for end, on in ((vs[0], caps[0]), (vs[-1], caps[1])):
            if on:
                c = bm.verts.new(sum((v.co for v in end), Vector()) / n)
                for k in range(n):
                    fs.append(bm.faces.new((c, end[(k + 1) % n], end[k])))
    for f in fs:
        f.material_index = mi
        f.smooth = smooth
    return fs


def sweep(bm, pts, radii, mi, n=10, flat=(1.0, 1.0), caps=(True, True), steps=4, ref=None, smooth=True):
    """A round tube along a smooth path through pts, its radius running through radii."""
    P_ = crs([Vector(p) for p in pts], steps)
    R_ = crs([float(r) for r in radii], steps)
    rings, u = [], None
    for i, p in enumerate(P_):
        t = (P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]).normalized()
        if u is None:
            r0 = Vector(ref) if ref is not None else (Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, -1, 0)))
            u = (r0 - t * r0.dot(t)).normalized()
        else:
            u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        rings.append([p + u * (R_[i] * flat[0] * math.cos(2 * math.pi * k / n)) + v * (R_[i] * flat[1] * math.sin(2 * math.pi * k / n)) for k in range(n)])
    return skin(bm, rings, mi, caps, smooth)


def ball(bm, c, mi, sx, sy, sz, rot=None, seg=12, rings=8, smooth=True):
    m = Matrix.Translation(Vector(c)) @ (rot if rot is not None else I4) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    vs = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0, matrix=m)['verts']
    fs = {f for v in vs for f in v.link_faces}
    for f in fs:
        f.material_index = mi
        f.smooth = smooth
    return fs


def cube(bm, c, size, mi, rot=None):
    m = Matrix.Translation(Vector(c)) @ (rot if rot is not None else I4) @ Matrix.Diagonal((*size, 1.0))
    vs = bmesh.ops.create_cube(bm, size=1.0, matrix=m)['verts']
    fs = {f for v in vs for f in v.link_faces}
    for f in fs:
        f.material_index = mi
        f.smooth = False
    return fs


def roundsec(r, m=6):
    return [(r * math.cos(2 * math.pi * j / m), r * math.sin(2 * math.pi * j / m)) for j in range(m)]


def bandsec(d, h):
    return [(-0.004, -h / 2), (d, -h / 2), (d, h / 2), (-0.004, h / 2)]


def hoop(bm, c, axis, rx, ry, section, mi, n=20, ref=None, span=None, smooth=True):
    """A ring round `axis` through c (a belt, a leg wrap, a strap, a wheel's rim), its cross-section
    given as (out, along the axis) points; with `span` only that arc of it."""
    c, axis = Vector(c), Vector(axis).normalized()
    r0 = Vector(ref) if ref is not None else (Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 1, 0)))
    u = (r0 - axis * r0.dot(axis)).normalized()
    v = axis.cross(u)
    a0, a1 = span if span else (0.0, 2 * math.pi)
    cnt = n if span is None else n + 1
    rings = []
    for k in range(cnt):
        a = a0 + (a1 - a0) * k / n
        p = c + u * (rx * math.cos(a)) + v * (ry * math.sin(a))
        o = (u * (ry * math.cos(a)) + v * (rx * math.sin(a))).normalized()
        rings.append([p + o * d + axis * h for d, h in section])
    return skin(bm, rings, mi, smooth=smooth, loop=span is None)


def frame(d, side):
    """A matrix whose z runs along d and x as near `side` as it can."""
    z_ = Vector(d).normalized()
    x_ = (Vector(side) - z_ * Vector(side).dot(z_)).normalized()
    return Matrix((x_, z_.cross(x_), z_)).transposed().to_4x4()


def plate_grid(bm, surf, s0, s1, rows, a0, a1, per_row, mi, off=0.022, tilt=0.014, thick=0.012, stagger=True):
    """Armour of plates in relief on a surface surf(angle, s, out): `rows` rows from s0 to s1, each plate's
    lower edge standing out by `tilt`, so every row casts its own line, the rows laid like bricks."""
    hs = (s1 - s0) / rows
    da = (a1 - a0) / per_row
    for r in range(rows):
        st, sb = s0 + r * hs - 0.18 * hs, s0 + (r + 1) * hs
        sh = 0.5 * da if (stagger and r % 2) else 0.0
        for c in range(per_row):
            pa = a0 + sh + c * da + 0.05 * da
            angs = (pa, pa + 0.45 * da, pa + 0.9 * da)
            ot = [bm.verts.new(surf(a, st, off)) for a in angs]
            ob = [bm.verts.new(surf(a, sb, off + tilt)) for a in angs]
            it = [bm.verts.new(surf(a, st, off - thick)) for a in angs]
            ib = [bm.verts.new(surf(a, sb, off + tilt - thick)) for a in angs]
            fs = []
            for k in range(2):
                fs.append(bm.faces.new((ob[k], ob[k + 1], ot[k + 1], ot[k])))
                fs.append(bm.faces.new((it[k], it[k + 1], ib[k + 1], ib[k])))
                fs.append(bm.faces.new((ot[k], ot[k + 1], it[k + 1], it[k])))
                fs.append(bm.faces.new((ib[k], ib[k + 1], ob[k + 1], ob[k])))
            fs.append(bm.faces.new((ot[0], it[0], ib[0], ob[0])))
            fs.append(bm.faces.new((ob[2], ib[2], it[2], ot[2])))
            for f in fs:
                f.material_index = mi
                f.smooth = False


def table_shape(rows):
    """A body given as rings (z, cy, rx, ry): its section at height z."""
    def f(z):
        if z <= rows[0][0]:
            return rows[0][1:]
        for (z0, *a), (z1, *b) in zip(rows, rows[1:]):
            if z <= z1:
                t = (z - z0) / (z1 - z0)
                return tuple(p + (q - p) * t for p, q in zip(a, b))
        return rows[-1][1:]
    return f


def torso_surf(shape, twist=None):
    def surf(a, z, o):
        cy, rx, ry = shape(z)
        x, y = (rx + o) * math.cos(a), (ry + o) * math.sin(a)
        t = twist(z) if twist else 0.0
        return Vector((x * math.cos(t) - y * math.sin(t), cy + x * math.sin(t) + y * math.cos(t), z))
    return surf


def body_rings(rows, n=32, twist=None, folds=0.03, fold_top=0.9, jag=None):
    """The rings of a robe and the body above it; pleats in the skirt fading out at the waist, and with
    `jag` the end ring broken raggedly."""
    out = []
    for i, (z, cy, rx, ry) in enumerate(rows):
        pleat = folds * max(0.0, min(1.0, (fold_top - z) / 0.3))
        t = twist(z) if twist else 0.0
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            w = 1.0 + pleat * math.sin(8 * a)
            x, y = rx * w * math.cos(a), ry * w * math.sin(a)
            dz = 0.0
            if jag is not None and i == jag[0]:
                dz = jag[1].uniform(-0.035, 0.035)
            ring.append(Vector((x * math.cos(t) - y * math.sin(t), cy + x * math.sin(t) + y * math.cos(t), z + dz)))
        out.append(ring)
    return out


SKIRT = [(0.555, 0.01, 0.228, 0.178), (0.566, 0.01, 0.240, 0.186), (0.598, 0.01, 0.246, 0.19), (0.604, 0.01, 0.268, 0.21),
         (0.64, 0.01, 0.264, 0.206), (0.75, 0.004, 0.236, 0.182), (0.86, 0.0, 0.206, 0.157), (0.95, 0.0, 0.182, 0.137)]
TORSO = [(1.05, -0.012, 0.192, 0.145), (1.18, -0.004, 0.205, 0.15), (1.30, 0.008, 0.214, 0.146), (1.38, 0.012, 0.206, 0.136),
         (1.44, 0.016, 0.172, 0.116), (1.48, 0.016, 0.112, 0.086), (1.505, 0.012, 0.07, 0.066)]


def body_table(hem=0.555, flare=1.0):
    """The robe and body as rings, the robe's hem at `hem`, its skirt `flare` times as wide."""
    k = (0.95 - hem) / (0.95 - 0.555)
    rows = [(0.95 - (0.95 - z) * k, cy, 0.182 + (rx - 0.182) * flare, 0.137 + (ry - 0.137) * flare) for z, cy, rx, ry in SKIRT[:-1]]
    return rows + [SKIRT[-1]] + TORSO


def head(bm, c, style, turn=0.0, beard=False, tilt=0.0):
    """A warrior's head: skull, brow, nose, ears, moustache, and his hair or cap: 'knot' (the topknot on
    the right of the crown), 'bun' (a flat bun behind), 'cap' (a soft cap tied under the chin), 'board' (an
    officer's flat board cap)."""
    R3 = Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
    R = Matrix.Translation(Vector(c)) @ R3

    def P(x, y, z):
        return R @ Vector((x, y, z))
    ball(bm, P(0, 0, 0), CLAY, 0.088, 0.1, 0.118, rot=R3, seg=16, rings=12)
    ball(bm, P(0, -0.052, -0.074), CLAY, 0.058, 0.05, 0.048, rot=R3)
    ball(bm, P(0, -0.101, -0.014), CLAY, 0.017, 0.022, 0.032, rot=R3 @ Matrix.Rotation(0.3, 4, 'X'))
    ball(bm, P(0, -0.088, 0.028), CLAY, 0.07, 0.02, 0.016, rot=R3)
    for s in (-1, 1):
        ball(bm, P(s * 0.087, 0.006, -0.006), CLAY, 0.013, 0.026, 0.036, rot=R3)
        sweep(bm, [P(s * 0.004, -0.106, -0.042), P(s * 0.028, -0.101, -0.04), P(s * 0.047, -0.088, -0.024)], [0.006, 0.007, 0.004], CLAY, n=6)
    if beard:
        ball(bm, P(0, -0.088, -0.098), CLAY, 0.02, 0.016, 0.024, rot=R3)
    if style == 'knot':
        ball(bm, P(-0.038, 0.012, 0.118), CLAY, 0.042, 0.046, 0.036, rot=R3 @ Matrix.Rotation(-0.35, 4, 'Y'))
        hoop(bm, P(-0.03, 0.012, 0.096), R3 @ Vector((-0.3, 0, 1)), 0.034, 0.036, roundsec(0.008), CLAY, n=12)
        for s in (-1, 1):
            sweep(bm, [P(s * 0.06, 0.07, 0.05), P(s * 0.03, 0.095, 0.02), P(0, 0.1, -0.02)], [0.012, 0.012, 0.01], CLAY, n=6)
    elif style == 'bun':
        ball(bm, P(0, 0.05, 0.096), CLAY, 0.058, 0.05, 0.036, rot=R3 @ Matrix.Rotation(0.5, 4, 'X'))
        hoop(bm, P(0, 0.035, 0.08), R3 @ Vector((0, 0.5, 1)), 0.05, 0.044, roundsec(0.008), CLAY, n=12)
    elif style == 'cap':
        ball(bm, P(0, 0.02, 0.045), ROBE, 0.097, 0.107, 0.1, rot=R3, seg=16, rings=10)
        ball(bm, P(0, 0.078, 0.1), ROBE, 0.04, 0.04, 0.046, rot=R3)
        for s in (-1, 1):
            sweep(bm, [P(s * 0.09, 0.012, 0.01), P(s * 0.074, -0.03, -0.075), P(s * 0.03, -0.06, -0.118), P(0, -0.062, -0.122)], [0.007] * 4, ROBE, n=6)
    elif style == 'board':
        ball(bm, P(0, 0.02, 0.03), CLAY, 0.092, 0.104, 0.1, rot=R3, seg=16, rings=10)
        cube(bm, P(0, 0.045, 0.142), (0.08, 0.2, 0.018), ROBE, rot=R3 @ Matrix.Rotation(0.45, 4, 'X'))
        cube(bm, P(0, -0.035, 0.115), (0.06, 0.05, 0.03), ROBE, rot=R3 @ Matrix.Rotation(0.45, 4, 'X'))
        for s in (-1, 1):
            sweep(bm, [P(s * 0.088, 0.0, 0.03), P(s * 0.074, -0.03, -0.07), P(s * 0.03, -0.06, -0.118), P(0, -0.062, -0.122)], [0.007] * 4, ROBE, n=6)


def arm(bm, pts, hand, side, guards=False, bracers=False, sleeve=0.074):
    """An arm in its sleeve through shoulder, elbow and wrist, with the cuff, the wrist and a hand: a fist
    closed round a weapon's long-gone shaft or an open hand; armour plates over the shoulder and, for a
    charioteer, down the forearm."""
    pts = [Vector(p) for p in pts]
    sweep(bm, pts, [sleeve * 1.06, sleeve, sleeve * 0.93, sleeve * 0.88, sleeve * 0.84], ROBE, n=12)
    w, d = pts[-1], (pts[-1] - pts[-2]).normalized()
    hoop(bm, w - d * 0.012, d, sleeve * 0.86, sleeve * 0.86, roundsec(0.012), ROBE, n=12)
    sweep(bm, [w - d * 0.05, w + d * 0.055], [0.035, 0.037], CLAY, n=10)
    out = Vector((side, 0.0, 0.0))
    if hand == 'fist':
        ball(bm, w + d * 0.098, CLAY, 0.043, 0.047, 0.05, rot=frame(d, out))
        ball(bm, w + d * 0.075 + frame(d, out).to_3x3() @ Vector((0, -0.032, 0)), CLAY, 0.016, 0.016, 0.026, rot=frame(d, out))
    else:
        ball(bm, w + d * 0.11, CLAY, 0.022, 0.046, 0.072, rot=frame(d, out))
        ball(bm, w + d * 0.085 + frame(d, out).to_3x3() @ Vector((0, -0.04, 0)), CLAY, 0.014, 0.014, 0.03, rot=frame(d, out) @ Matrix.Rotation(-0.4, 4, 'X'))
    if guards:
        p0, p1 = pts[0], pts[2]
        ax = (p1 - p0).normalized()
        u = (out - ax * out.dot(ax)).normalized()
        v = ax.cross(u)

        def surf(a, s, o):
            return p0 + (p1 - p0) * s + (u * math.cos(a) + v * math.sin(a)) * (sleeve * (1.06 - 0.12 * s) + o)
        plate_grid(bm, surf, -0.06, 0.5, 3, -1.9, 1.9, 5, ROBE, off=0.014, tilt=0.012, thick=0.01, stagger=False)
    if bracers:
        p0, p1 = pts[2], pts[-1]
        ax = (p1 - p0).normalized()
        u = (out - ax * out.dot(ax)).normalized()
        v = ax.cross(u)

        def surf2(a, s, o):
            return p0 + (p1 - p0) * s + (u * math.cos(a) + v * math.sin(a)) * (sleeve * (0.92 - 0.06 * s) + o)
        plate_grid(bm, surf2, 0.05, 1.0, 4, 0.0, 2 * math.pi, 6, ROBE, off=0.01, tilt=0.01, thick=0.008)


ARMS = {
    'spear': ([(-0.2, 0.0, 1.405), (-0.252, 0.032, 1.26), (-0.262, 0.03, 1.12), (-0.228, -0.1, 1.06), (-0.19, -0.205, 1.04)], 'fist',
              [(0.2, 0.0, 1.405), (0.25, 0.02, 1.26), (0.262, 0.018, 1.12), (0.256, 0.0, 0.99), (0.246, -0.018, 0.885)], 'open'),
    'both': ([(-0.2, 0.0, 1.405), (-0.252, 0.032, 1.26), (-0.262, 0.03, 1.12), (-0.228, -0.1, 1.06), (-0.19, -0.205, 1.04)], 'fist',
             [(0.2, 0.0, 1.405), (0.25, 0.03, 1.26), (0.262, 0.03, 1.12), (0.236, -0.08, 1.0), (0.205, -0.17, 0.955)], 'fist'),
    'crossed': ([(-0.2, 0.0, 1.405), (-0.25, 0.02, 1.26), (-0.256, 0.0, 1.11), (-0.17, -0.12, 1.0), (-0.07, -0.19, 0.97)], 'fist',
                [(0.2, 0.0, 1.405), (0.25, 0.02, 1.26), (0.256, 0.0, 1.11), (0.17, -0.125, 1.01), (0.07, -0.2, 0.985)], 'open'),
    'reins': ([(-0.2, 0.0, 1.405), (-0.25, 0.02, 1.26), (-0.25, -0.03, 1.12), (-0.19, -0.2, 1.13), (-0.14, -0.33, 1.15)], 'fist',
              [(0.2, 0.0, 1.405), (0.25, 0.02, 1.26), (0.25, -0.03, 1.12), (0.19, -0.2, 1.13), (0.14, -0.33, 1.15)], 'fist'),
    'archer': ([(-0.2, 0.0, 1.405), (-0.25, -0.04, 1.27), (-0.22, -0.14, 1.17), (-0.12, -0.2, 1.2), (-0.015, -0.215, 1.24)], 'fist',
               [(0.2, 0.0, 1.405), (0.27, -0.1, 1.27), (0.32, -0.2, 1.15), (0.35, -0.3, 1.07), (0.37, -0.38, 1.0)], 'open'),
}


def legs(bm, stance):
    """Legs in their trousers and wraps down to square-toed shoes."""
    if stance == 'archer':
        spec = [((0.1, -0.02, 0.66), (0.18, -0.15, 0.43), (0.2, -0.2, 0.17), 0.45), ((-0.1, 0.02, 0.66), (-0.14, 0.08, 0.42), (-0.17, 0.14, 0.17), -1.0)]
    else:
        spec = [((s * 0.105, 0.01, 0.66), (s * 0.105, -0.006, 0.5), (s * 0.105, 0.0, 0.17), s * 0.14) for s in (-1, 1)]
    for hip, knee, ankle, toe in spec:
        hip, knee, ankle = Vector(hip), Vector(knee), Vector(ankle)
        calf = (knee + ankle) / 2 + Vector((0, 0.012, 0))
        sweep(bm, [hip, knee, calf, ankle], [0.096, 0.084, 0.085, 0.064], ROBE, n=12)
        ax = (knee - ankle).normalized()
        for t in (0.2, 0.5, 0.8):
            hoop(bm, ankle + (knee - ankle) * t, ax, 0.07 + 0.014 * t, 0.07 + 0.014 * t, bandsec(0.009, 0.045), ROBE, n=14)
        rz = Matrix.Rotation(toe, 4, 'Z')
        f = Vector((ankle.x, ankle.y, 0.0))
        cube(bm, f + rz.to_3x3() @ Vector((0, -0.06, 0.115)), (0.112, 0.27, 0.072), CLAY, rot=rz)
        cube(bm, f + rz.to_3x3() @ Vector((0, -0.186, 0.155)), (0.106, 0.04, 0.03), CLAY, rot=rz @ Matrix.Rotation(-0.5, 4, 'X'))
        hoop(bm, ankle + Vector((0, 0, -0.006)), (0, 0, 1), 0.06, 0.06, roundsec(0.01), CLAY, n=12)


def robe_details(bm, shape, hem, twist=None):
    """An unarmoured robe's belt with its hook, the collar crossing over the chest and the robe's edge."""
    surf = torso_surf(shape, twist)
    skin(bm, [[surf(2 * math.pi * k / 24, z, o) for k in range(24)] for z, o in ((0.938, 0.0), (0.943, 0.015), (0.987, 0.015), (0.992, 0.0))], ROBE, caps=(False, False))
    cube(bm, surf(-math.pi / 2, 0.965, 0.026), (0.05, 0.022, 0.034), CLAY, rot=Matrix.Rotation(twist(0.965) if twist else 0.0, 4, 'Z'))
    lap = [surf(-math.pi / 2 + 0.55 - 0.85 * t, 1.47 - 0.5 * t, 0.006) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    sweep(bm, lap, [0.011] * 5, ROBE, n=6)
    edge = [surf(-math.pi / 2 - 0.3 - 0.25 * t, 0.94 - (0.94 - hem - 0.03) * t, 0.012) for t in (0.0, 0.33, 0.66, 1.0)]
    sweep(bm, edge, [0.009] * 4, ROBE, n=6)


def figure(name, kind='infantry', hair='knot', arms='spear', turn=0.0, beard=False, cut=None, seed=1):
    """One kind of figure as a mesh in metres about its feet, facing -y, on its base. kind: 'infantry'
    (armoured), 'robe' (unarmoured), 'officer', 'charioteer', 'archer' (standing), 'kneel' (kneeling
    archer). cut: None, 'lower' (broken at the waist), 'upper' (from the waist up, broken), 'headless',
    'nobase'."""
    r_ = random.Random(seed)
    bm = bmesh.new()
    if kind == 'kneel':
        kneeling(bm, hair, turn, beard)
        return to_mesh(name, bm)
    hem = {'robe': 0.5, 'officer': 0.5, 'archer': 0.63}.get(kind, 0.555)
    rows = body_table(hem, 1.18 if kind == 'archer' else 1.0)
    shape = table_shape(rows)
    tw = 0.35 if kind == 'archer' else 0.0
    twist = (lambda z: tw * sst(0.85, 1.2, z)) if tw else None
    up = Matrix.Rotation(tw, 4, 'Z')
    whole = cut is None or cut == 'nobase'
    if cut in (None, 'lower', 'headless'):
        bw, bd, by = (0.66, 0.7, -0.06) if kind == 'archer' else (0.56, 0.5, -0.03)
        cube(bm, (0, by, 0.04), (bw, bd, 0.08), CLAY)
    if cut != 'upper':
        legs(bm, 'archer' if kind == 'archer' else 'stand')
    if cut == 'lower':
        keep = [r for r in rows if r[0] <= 0.88]
        skin(bm, body_rings(keep, twist=twist, jag=(len(keep) - 1, r_)), ROBE)
        return to_mesh(name, bm)
    if cut == 'upper':
        keep = [r for r in rows if r[0] >= 0.85]
        skin(bm, body_rings(keep, twist=twist, jag=(0, r_)), ROBE)
    else:
        skin(bm, body_rings(rows, twist=twist), ROBE)
    surf = torso_surf(shape, twist)
    armoured = kind in ('infantry', 'charioteer', 'officer')
    if kind == 'infantry':
        plate_grid(bm, surf, 1.435, 0.86, 7, 0.0, 2 * math.pi, 16, ROBE)
    elif kind == 'charioteer':
        plate_grid(bm, surf, 1.435, 0.66, 10, 0.0, 2 * math.pi, 16, ROBE)
        hoop(bm, (0, 0.012, 1.5), (0, 0, 1), 0.088, 0.084, bandsec(0.022, 0.09), ROBE, n=20)
    elif kind == 'officer':
        plate_grid(bm, surf, 1.16, 0.92, 3, 0.0, 2 * math.pi, 16, ROBE)
        skin(bm, [[surf(2 * math.pi * k / 32, z, 0.02) for k in range(32)] for z in (1.15, 1.24, 1.33, 1.41, 1.445)], ROBE, caps=(False, False))
        for z in (1.15, 1.44):
            skin(bm, [[surf(2 * math.pi * k / 32, z + dz, 0.034) for k in range(32)] for dz in (-0.016, 0.016)], ROBE, caps=(False, False))
        for x, z in ((-0.075, 1.33), (0.075, 1.33), (0.0, 1.06)):
            cy, rx, ry = shape(z)
            for s in (-1, 1):
                ball(bm, (x + s * 0.022, cy - ry - 0.04, z), ROBE, 0.022, 0.012, 0.014, rot=Matrix.Rotation(s * 0.5, 4, 'Y'))
            ball(bm, (x, cy - ry - 0.042, z), ROBE, 0.011, 0.011, 0.011)
    if armoured:
        hoop(bm, (0, 0.014, 1.462), (0, 0, 1), 0.15, 0.106, bandsec(0.02, 0.035), ROBE, n=20)
    else:
        robe_details(bm, shape, hem, twist)
    if cut == 'headless':
        sweep(bm, [(0, 0.014, 1.44), (0, 0.01, 1.53)], [0.062, 0.06], CLAY, n=12)
    else:
        sweep(bm, [up @ Vector((0, 0.014, 1.44)), up @ Vector((0, 0.006, 1.62))], [0.062, 0.056], CLAY, n=12)
        hoop(bm, up @ Vector((0, 0.01, 1.49)), (0, 0, 1), 0.078, 0.074, roundsec(0.022, 8), ROBE, n=16)
        ball(bm, up @ Vector((0, -0.088, 1.47)), ROBE, 0.026, 0.02, 0.03)
        head(bm, up @ Vector((0, 0.0, 1.705)), hair, tw + turn, beard)
    right, rh, left, lh = ARMS[arms]
    sides = ((right, rh, -1.0), (left, lh, 1.0)) if (whole or cut == 'headless') else ((left, lh, 1.0),)
    for pts, hand, side in sides:
        arm(bm, [up @ Vector(p) for p in pts], hand, side, guards=kind in ('infantry', 'charioteer', 'kneel'), bracers=kind == 'charioteer')
    if cut == 'upper':
        sweep(bm, [(-0.2, 0.0, 1.405), (-0.25, 0.02, 1.3)], [0.078, 0.07], ROBE, n=12)
    return to_mesh(name, bm)


def kneeling(bm, hair, turn, beard):
    """The kneeling archer: down on his right knee, sitting on the right heel with the sole turned up, the
    left knee raised, armoured, both hands at his right side as if holding his crossbow upright."""
    cube(bm, (0, 0.08, 0.03), (0.58, 0.8, 0.06), CLAY)
    sweep(bm, [(-0.1, 0.22, 0.47), (-0.11, 0.06, 0.29), (-0.11, -0.08, 0.15)], [0.1, 0.09, 0.078], ROBE, n=12)
    ball(bm, (-0.11, -0.1, 0.13), ROBE, 0.075, 0.075, 0.07)
    sweep(bm, [(-0.11, -0.1, 0.12), (-0.11, 0.1, 0.13), (-0.11, 0.3, 0.16)], [0.07, 0.07, 0.056], ROBE, n=12)
    for t in (0.2, 0.45, 0.7):
        hoop(bm, (-0.11, -0.1 + 0.4 * t, 0.125 + 0.035 * t), (0, 1, 0.08), 0.074, 0.074, roundsec(0.011), ROBE, n=14)
    cube(bm, (-0.11, 0.37, 0.15), (0.11, 0.075, 0.24), CLAY, rot=Matrix.Rotation(-0.25, 4, 'X'))
    for k in range(4):
        cube(bm, (-0.11, 0.41 + 0.012 * k, 0.07 + 0.05 * k), (0.09, 0.012, 0.012), CLAY, rot=Matrix.Rotation(-0.25, 4, 'X'))
    sweep(bm, [(0.13, -0.24, 0.15), (0.13, -0.236, 0.33), (0.13, -0.22, 0.5)], [0.056, 0.074, 0.072], ROBE, n=12)
    for t in (0.25, 0.48, 0.71):
        hoop(bm, (0.13, -0.24 + 0.02 * t, 0.15 + 0.35 * t), (0, 0.06, 1), 0.07 + 0.012 * t, 0.07 + 0.012 * t, roundsec(0.011), ROBE, n=14)
    ball(bm, (0.13, -0.215, 0.52), ROBE, 0.078, 0.078, 0.07)
    sweep(bm, [(0.13, -0.21, 0.53), (0.12, -0.02, 0.52), (0.1, 0.2, 0.48)], [0.082, 0.092, 0.1], ROBE, n=12)
    rz = Matrix.Rotation(0.12, 4, 'Z')
    cube(bm, Vector((0.13, -0.3, 0.1)), (0.112, 0.27, 0.072), CLAY, rot=rz)
    cube(bm, Vector((0.145, -0.43, 0.14)), (0.106, 0.04, 0.03), CLAY, rot=rz @ Matrix.Rotation(-0.5, 4, 'X'))
    rows = [(0.32, 0.12, 0.26, 0.29), (0.36, 0.11, 0.276, 0.3), (0.44, 0.14, 0.25, 0.25), (0.5, 0.18, 0.21, 0.18)] + \
           [(z - 0.4, cy + 0.2, rx, ry) for z, cy, rx, ry in [SKIRT[-1]] + TORSO]
    shape = table_shape(rows)
    skin(bm, body_rings(rows, fold_top=0.5), ROBE)
    plate_grid(bm, torso_surf(shape), 1.035, 0.47, 7, 0.0, 2 * math.pi, 16, ROBE)
    hoop(bm, (0, 0.214, 1.062), (0, 0, 1), 0.15, 0.106, bandsec(0.02, 0.035), ROBE, n=20)
    sweep(bm, [(0, 0.214, 1.04), (0, 0.206, 1.22)], [0.062, 0.056], CLAY, n=12)
    hoop(bm, (0, 0.21, 1.09), (0, 0, 1), 0.078, 0.074, roundsec(0.022, 8), ROBE, n=16)
    head(bm, (0, 0.2, 1.305), hair, turn, beard)
    arm(bm, [(-0.2, 0.2, 1.005), (-0.256, 0.24, 0.87), (-0.272, 0.22, 0.73), (-0.24, 0.1, 0.65), (-0.2, 0.0, 0.62)], 'fist', -1.0, guards=True)
    arm(bm, [(0.2, 0.2, 1.005), (0.245, 0.17, 0.87), (0.175, 0.05, 0.84), (0.02, -0.04, 0.86), (-0.1, -0.075, 0.885)], 'fist', 1.0, guards=True)


def to_mesh(name, bm, mats=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in (mats or (M['clay'], M['clayRobe'])):
        me.materials.append(m)
    return me


def horse_mesh(name, turn=0.0):
    """A chariot horse, stocky, its mane cropped and tail knotted, in its bridle, breast strap and girth."""
    bm = bmesh.new()
    body = [(0.82, 1.12, 0.07, 0.08), (0.78, 1.11, 0.15, 0.18), (0.70, 1.09, 0.215, 0.255), (0.55, 1.07, 0.25, 0.29), (0.30, 1.04, 0.245, 0.295),
            (0.0, 1.03, 0.255, 0.305), (-0.30, 1.06, 0.258, 0.31), (-0.50, 1.09, 0.232, 0.3), (-0.64, 1.10, 0.17, 0.25), (-0.72, 1.10, 0.09, 0.15), (-0.75, 1.10, 0.03, 0.05)]
    skin(bm, [[Vector((rx * math.cos(2 * math.pi * k / 20), y, cz + rz * math.sin(2 * math.pi * k / 20))) for k in range(20)] for y, cz, rx, rz in body], 0)
    hr = Matrix.Translation((0, -0.6, 1.25)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation((0, 0.6, -1.25))

    def H(x, y, z):
        return hr @ Vector((x, y, z))
    neck = [H(0, -0.42, 1.18), H(0, -0.62, 1.38), H(0, -0.78, 1.55), H(0, -0.9, 1.66)]
    nr = [0.21, 0.17, 0.13, 0.11]
    sweep(bm, neck, nr, 0, n=14, flat=(0.72, 1.0), ref=(1, 0, 0))
    crest = []
    for i, p in enumerate(neck):
        t = (neck[min(i + 1, 3)] - neck[max(i - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) - t * t.z
        crest.append(p + up.normalized() * nr[i] * 0.86)
    sweep(bm, crest, [0.045, 0.052, 0.05, 0.036], 0, n=8, flat=(0.45, 1.5), ref=(1, 0, 0))
    sweep(bm, [H(0, -0.9, 1.69), H(0, -1.0, 1.58), H(0, -1.12, 1.44), H(0, -1.21, 1.33), H(0, -1.25, 1.28)], [0.105, 0.1, 0.085, 0.07, 0.058], 0, n=14, flat=(0.75, 1.0), ref=(1, 0, 0))
    ball(bm, H(0, -1.235, 1.285), 0, 0.05, 0.06, 0.06)
    ball(bm, H(0, -0.96, 1.54), 0, 0.075, 0.09, 0.105)
    sweep(bm, [H(0, -1.02, 1.47), H(0, -1.12, 1.36), H(0, -1.19, 1.26)], [0.055, 0.048, 0.036], 0, n=10, flat=(0.7, 1.0), ref=(1, 0, 0))
    for s in (-1, 1):
        sweep(bm, [H(s * 0.05, -0.86, 1.73), H(s * 0.056, -0.85, 1.8), H(s * 0.06, -0.84, 1.87)], [0.028, 0.022, 0.006], 0, n=8, flat=(0.6, 1.0))
        ball(bm, H(s * 0.064, -0.99, 1.6), 0, 0.018, 0.02, 0.016)
    ball(bm, H(0, -0.895, 1.775), 0, 0.03, 0.028, 0.035)
    for s in (-1, 1):
        x = s * 0.135
        sweep(bm, [(x, -0.5, 0.95), (x, -0.52, 0.72), (x, -0.53, 0.5), (x, -0.53, 0.3), (x, -0.545, 0.14), (x, -0.56, 0.085)], [0.11, 0.08, 0.056, 0.042, 0.05, 0.054], 0, n=10)
        sweep(bm, [(x, -0.565, 0.09), (x, -0.578, 0.0)], [0.052, 0.068], 0, n=10)
        ball(bm, (x * 1.05, 0.47, 0.96), 0, 0.11, 0.17, 0.2)
        sweep(bm, [(x, 0.5, 1.0), (x, 0.42, 0.75), (x, 0.55, 0.47), (x, 0.55, 0.3), (x, 0.525, 0.14), (x, 0.505, 0.085)], [0.13, 0.1, 0.056, 0.042, 0.05, 0.054], 0, n=10)
        sweep(bm, [(x, 0.5, 0.09), (x, 0.49, 0.0)], [0.052, 0.068], 0, n=10)
    sweep(bm, [(0, 0.78, 1.24), (0, 0.9, 1.16), (0, 0.95, 1.06)], [0.05, 0.055, 0.05], 0, n=10)
    ball(bm, (0, 0.945, 1.02), 0, 0.065, 0.06, 0.06)
    sweep(bm, [(0, 0.955, 1.0), (0, 0.985, 0.87)], [0.04, 0.02], 0, n=8)
    head_ax = (H(0, -1.21, 1.33) - H(0, -1.0, 1.58)).normalized()
    hoop(bm, H(0, -1.13, 1.42), head_ax, 0.07, 0.085, roundsec(0.013), 1, n=14, ref=hr.to_3x3() @ Vector((1, 0, 0)))
    hoop(bm, H(0, -0.92, 1.67), head_ax, 0.082, 0.108, roundsec(0.013), 1, n=14, ref=hr.to_3x3() @ Vector((1, 0, 0)))
    for s in (-1, 1):
        sweep(bm, [H(s * 0.078, -0.93, 1.65), H(s * 0.072, -1.03, 1.53), H(s * 0.062, -1.12, 1.43)], [0.012] * 3, 1, n=6)
        ball(bm, H(s * 0.066, -1.15, 1.39), 2, 0.012, 0.024, 0.024)
    hoop(bm, (0, -0.6, 1.2), (0, -0.55, 0.83), 0.2, 0.24, roundsec(0.018), 1, n=20)
    hoop(bm, (0, -0.3, 1.04), (0, 1, 0), 0.268, 0.322, bandsec(0.012, 0.055), 1, n=24, ref=(1, 0, 0))
    return to_mesh(name, bm, (M['clay'], M['harness'], M['bronzeOld']))


def chariot_mesh(name):
    """The chariot's decayed remains: two spoked wheels leaning and broken, the axle, the box's frame with
    a few rails, the draught pole curving up to the yoke over the two inner horses."""
    bm = bmesh.new()
    for s in (-1, 1):
        lean = Matrix.Translation((s * 1.12, 0, 0.62)) @ Matrix.Rotation(-s * 0.16, 4, 'Y')

        def W(x, y, z):
            return lean @ Vector((x, y, z))
        hoop(bm, W(0, 0, 0), lean.to_3x3() @ Vector((1, 0, 0)), 0.63, 0.63, bandsec(0.04, 0.05), 0, n=40, ref=(0, 1, 0), span=(0.5 if s < 0 else 0.2, 2 * math.pi - (0.2 if s < 0 else 0.6)))
        sweep(bm, [W(-0.16, 0, 0), W(0.16, 0, 0)], [0.07, 0.07], 0, n=10)
        for k in range(26):
            if k in ((3, 11, 19) if s < 0 else (6, 15)):
                continue
            a = 2 * math.pi * k / 26
            sweep(bm, [W(0, 0.09 * math.cos(a), 0.09 * math.sin(a)), W(0, 0.6 * math.cos(a), 0.6 * math.sin(a))], [0.016, 0.013], 0, n=5, steps=1)
    sweep(bm, [(-1.2, 0, 0.6), (1.2, 0, 0.6)], [0.04, 0.04], 0, n=8)
    for x0, y0, x1, y1 in ((-0.66, -0.5, 0.66, -0.5), (-0.66, 0.5, -0.1, 0.5), (0.22, 0.5, 0.66, 0.5), (-0.66, -0.5, -0.66, 0.5), (0.66, -0.5, 0.66, 0.5)):
        sweep(bm, [(x0, y0, 0.66), (x1, y1, 0.66)], [0.03, 0.03], 0, n=6, steps=1)
    for x0, y0, x1, y1, z in ((-0.66, -0.5, 0.2, -0.5, 0.98), (-0.66, -0.5, -0.66, 0.4, 0.98), (0.66, -0.1, 0.66, 0.5, 0.96)):
        sweep(bm, [(x0, y0, z), (x1, y1, z)], [0.02, 0.02], 0, n=6, steps=1)
    for x, y, h in ((-0.66, -0.5, 0.98), (-0.66, 0.0, 0.98), (-0.66, 0.4, 0.98), (0.66, -0.5, 0.8), (0.66, 0.5, 0.96), (0.0, -0.5, 0.98), (0.2, -0.5, 0.98), (0.66, -0.1, 0.96)):
        sweep(bm, [(x, y, 0.64), (x, y, h)], [0.022, 0.02], 0, n=6, steps=1)
    sweep(bm, [(0, 0.5, 0.6), (0, -0.4, 0.62), (0, -1.5, 0.92), (0, -2.3, 1.28), (0, -2.5, 1.36)], [0.045, 0.045, 0.042, 0.04, 0.036], 0, n=8)
    sweep(bm, [(-0.78, -2.44, 1.46), (-0.6, -2.45, 1.4), (0.6, -2.45, 1.4), (0.78, -2.44, 1.46)], [0.035, 0.038, 0.038, 0.035], 0, n=8)
    for s in (-1, 1):
        for e in (-1, 1):
            sweep(bm, [(s * 0.4, -2.45, 1.4), (s * 0.4 + e * 0.13, -2.43, 1.2)], [0.025, 0.02], 0, n=6, steps=1)
    return to_mesh(name, bm, (M['chariotWood'],))


def place(kind, x, y, turn=0.0, z=0.0, tilt=None, scale=1.0):
    """A figure of `kind` stood at (x, y) on the pit's floor (z above it), facing -y turned by `turn`."""
    ob = bpy.data.objects.new(f'{kind}{next(UID)}', FIGS[kind])
    bpy.context.scene.collection.objects.link(ob)
    m = Matrix.Translation(PL.p(x, y, FLOOR + z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(S * scale, 4)
    ob.matrix_world = m if tilt is None else m @ tilt
    return ob


# ------------------------------------------------------------------ the kinds of figure, each one mesh
FIGS = {
    'infKnot': figure('infKnot', 'infantry', 'knot', 'spear', seed=1),
    'infCap': figure('infCap', 'infantry', 'cap', 'spear', turn=0.08, seed=2),
    'infBun': figure('infBun', 'infantry', 'bun', 'both', beard=True, seed=3),
    'infKnot2': figure('infKnot2', 'infantry', 'knot', 'both', turn=-0.12, beard=True, seed=4),
    'robeKnot': figure('robeKnot', 'robe', 'knot', 'spear', turn=0.1, seed=5),
    'robeBun': figure('robeBun', 'robe', 'bun', 'both', seed=6),
    'robeCap': figure('robeCap', 'robe', 'cap', 'spear', beard=True, seed=7),
    'archer': figure('archer', 'archer', 'knot', 'archer', turn=0.2, seed=8),
    'archer2': figure('archer2', 'archer', 'bun', 'archer', turn=0.1, beard=True, seed=9),
    'kneel': figure('kneel', 'kneel', 'knot', turn=0.25, seed=10),
    'kneel2': figure('kneel2', 'kneel', 'knot', turn=0.05, beard=True, seed=11),
    'officer': figure('officer', 'officer', 'board', 'crossed', beard=True, seed=12),
    'charioteer': figure('charioteer', 'charioteer', 'cap', 'reins', seed=13),
    'lower': figure('lower', 'infantry', cut='lower', seed=14),
    'lowerRobe': figure('lowerRobe', 'robe', cut='lower', seed=15),
    'upper': figure('upper', 'infantry', 'knot', 'spear', cut='upper', seed=16),
    'headless': figure('headless', 'infantry', arms='both', cut='headless', seed=17),
    'fallen': figure('fallen', 'infantry', 'cap', 'spear', cut='nobase', seed=18),
    'horse': horse_mesh('horse'),
    'horseL': horse_mesh('horseL', turn=0.12),
    'horseR': horse_mesh('horseR', turn=-0.1),
    'chariot': chariot_mesh('chariot'),
}
for k, (hair, turn) in enumerate((('knot', 0.3), ('cap', -0.2), ('bun', 0.0))):
    bm_ = bmesh.new()
    sweep(bm_, [(0, 0.0, 0.0), (0, 0.0, 0.1)], [0.06, 0.056], CLAY, n=12)
    head(bm_, (0, 0.0, 0.2), hair, turn, k == 1)
    FIGS[f'head{k}'] = to_mesh(f'head{k}', bm_)
GENERAL = import_model('terracotta-general', 'generalScan')
if GENERAL is not None:                 # the scan's light copy, cut from its plinth and stood on a base of its own
    stand_sourced(GENERAL, cut=0.02, turn=180.0, height=1.82, z=0.08, mat=M['clayRobe'], report=False)
    bm_ = bmesh.new()
    bm_.from_mesh(GENERAL.data)
    for f in bm_.faces:
        f.material_index = ROBE
    cube(bm_, (0, -0.02, 0.04), (0.6, 0.56, 0.08), CLAY)
    FIGS['general'] = to_mesh('general', bm_)
    bpy.data.objects.remove(GENERAL, do_unlink=True)


# ------------------------------------------------------------------ the ground: the loess, the pit sunk in it
PX, PY0, PY1 = 9.35, -9.0, 9.0          # the pit's inner faces, in metres
CH = 1.5                                 # its corners cut back
FLOOR, PLAT = -0.64, 0.5                 # the pit's floor and the ground round it, metres above the tile's G
CW, WW, WALL_H = 3.57, 1.47, 1.15        # a corridor's width, a partition wall's, its height
cT, sT = math.cos(TURN), math.sin(TURN)


def ground_h(wx, wy):
    x, y = (cT * wx + sT * wy) / S, (-sT * wx + cT * wy) / S
    d = max(abs(x) - PX, PY0 - y, y - PY1, (abs(x) + abs(y) - (PX + PY1 - CH)) / math.sqrt(2.0))
    t = min(1.0, max(0.0, (d - 0.15) / 0.4))
    return -0.07 + (PLAT * S + 0.07) * t


ground_tile(ground_h, [M['loess']], lambda z, nz, x, y: 0)
BEFORE = set(bpy.data.objects)

PIT = [(-PX + CH, PY0), (PX - CH, PY0), (PX, PY0 + CH), (PX, PY1 - CH), (PX - CH, PY1), (-PX + CH, PY1), (-PX, PY1 - CH), (-PX, PY0 + CH)]
K.band('earth', PIT, FLOOR - 0.1, PLAT + 0.04, 0.7)
K.band('kerb', offset_outline(PIT, -0.03), PLAT + 0.02, PLAT + 0.1, 0.78)
K.solid('bricks', offset_outline(PIT, 0.1), FLOOR - 0.02, FLOOR)

# ------------------------------------------------------------------ the partition walls: rammed earth, the roof beams' imprints across the top, the posts' down the sides
CORR = [(-PX + k * (CW + WW), -PX + k * (CW + WW) + CW) for k in range(4)]
WALLS = [(b, b + WW) for _, b in CORR[:3]]
WY0, WY1 = -4.2, PY1 + 0.3


def partition(xa, xb, ya, yb, seed):
    bm = K.bm('earth')
    bat = 0.09
    posts = [ya + 0.9 + 1.4 * k for k in range(int((yb - ya - 1.4) / 1.4) + 1)]
    ys = {round(ya + 0.36 + 0.05 * k, 4) for k in range(int((yb - ya - 0.36) / 0.05) + 1)}
    for yp in posts:
        ys.update(round(yp + e, 4) for e in (-0.12, -0.11, 0.11, 0.12))
    ys = sorted(v for v in ys if ya + 0.36 <= v <= yb)

    def groove(y):
        u = (y - ya) / 0.3
        k = math.floor(u)
        d = 0.065 * (0.55 + 0.45 * random.Random(seed * 1000 + k).random())
        return d * math.sqrt(max(0.0, 1.0 - (2.0 * (u - k) - 1.0) ** 2))

    def inset(y):
        return 0.06 if any(abs(y - yp) <= 0.111 for yp in posts) else 0.0

    def section(y, top, i):
        h = top - FLOOR
        return [PL.p(x, y, z) for x, z in ((xa + i, FLOOR - 0.05), (xa + i + bat * 0.55, FLOOR + h * 0.55), (xa + i + bat, top - 0.07), (xa + bat + 0.08, top),
                                           (xb - bat - 0.08, top), (xb - i - bat, top - 0.07), (xb - i - bat * 0.55, FLOOR + h * 0.55), (xb - i, FLOOR - 0.05))]
    rings = [section(ya + dy, FLOOR + WALL_H * share, 0.0) for dy, share in ((0.0, 0.3), (0.08, 0.55), (0.18, 0.8), (0.28, 0.95))]
    rings += [section(y, FLOOR + WALL_H - groove(y), inset(y)) for y in ys]
    fs = skin(bm, rings, 0, smooth=False)
    n = len(rings) - 1
    for j in range(n):
        for k in (2, 3, 4):
            fs[j * 8 + k].smooth = True


for k, (xa, xb) in enumerate(WALLS):
    partition(xa, xb, WY0, WY1, 7 + k)

# the decayed timber sleepers at the foot of each wall and along the pit's sides
for xa, xb in WALLS:
    for x0, x1 in ((xa - 0.2, xa + 0.02), (xb - 0.02, xb + 0.2)):
        K.box('charred', x0, WY0 + 0.3, x1, PY1, FLOOR - 0.01, FLOOR + 0.06)
for x0, x1 in ((-PX - 0.02, -PX + 0.2), (PX - 0.2, PX + 0.02)):
    K.box('charred', x0, WY0 + 0.3, x1, PY1 - CH, FLOOR - 0.01, FLOOR + 0.06)


# ------------------------------------------------------------------ the rail round the pit's edge
def rail_run(xa, ya, xb, yb):
    bm = K.bm('rail')
    n = max(1, round(math.hypot(xb - xa, yb - ya) / 1.6))
    for k in range(n + 1):
        x, y = xa + (xb - xa) * k / n, ya + (yb - ya) * k / n
        K.box('rail', x - 0.035, y - 0.035, x + 0.035, y + 0.035, PLAT + 0.08, PLAT + 1.1)
    for z, r in ((PLAT + 1.1, 0.032), (PLAT + 0.62, 0.02)):
        sweep(bm, [PL.p(xa, ya, z), PL.p(xb, yb, z)], [r * S, r * S], 0, n=8, steps=1)


RAIL = offset_outline(PIT, 0.32)
for k in range(len(RAIL)):
    rail_run(*RAIL[k], *RAIL[(k + 1) % len(RAIL)])


# ------------------------------------------------------------------ the army
def jit(a=0.04):
    return rng.uniform(-a, a)


INF = ['infKnot', 'infCap', 'infBun', 'infKnot2', 'infKnot', 'infCap', 'robeKnot']
# the vanguard across the front: kneeling archers, standing archers, then unarmoured bowmen in robes
for row, (y, kinds) in enumerate(((-6.85, ('kneel', 'kneel2')), (-5.85, ('archer', 'archer2')), (-4.85, ('robeKnot', 'robeBun', 'robeCap')))):
    n = 19 if row else 18
    for k in range(n):
        x = -PX + 0.55 + (2 * PX - 1.1) * k / (n - 1) + jit(0.05)
        place(rng.choice(kinds), x, y + jit(0.05), turn=math.radians(rng.uniform(-5, 5)), scale=rng.uniform(0.97, 1.03))

RANKS = [-3.5 + 1.15 * k for k in range(6)]
COLS = [0.56, 1.37, 2.21, 3.02]
GAPS = {(0, 5, 0), (3, 4, 3)}
for c, (x0, x1) in enumerate(CORR):
    if c == 1:
        continue
    for r, y in enumerate(RANKS):
        for j, u in enumerate(COLS):
            if (c, r, j) in GAPS:
                continue
            x = x0 + u
            kind = rng.choice(INF)
            if r == 0 and c == 2:
                if j == 1 and 'general' in FIGS:
                    place('general', (x0 + x1) / 2, y - 0.1, turn=math.radians(3))
                continue
            if r == 0 and (c, j) in ((0, 1), (3, 2)):
                kind = 'officer'
            place(kind, x + jit(), y + jit(), turn=math.radians(rng.uniform(-5, 5)), scale=rng.uniform(0.97, 1.03))

# the chariot team in the second corridor: four horses abreast, the chariot's remains, its crew, the ranks behind
CX = sum(CORR[1]) / 2
CY = -0.85
for k, (dx, kind) in enumerate(((-1.2, 'horseL'), (-0.4, 'horse'), (0.4, 'horseR'), (1.2, 'horse'))):
    place(kind, CX + dx, CY - 2.0 + (0.06 if k % 2 else -0.04), turn=math.radians((-3, 1, -1, 3)[k]))
place('chariot', CX, CY)
place('charioteer', CX, CY - 0.05)
for dx in (-0.78, 0.78):
    place(rng.choice(('infKnot', 'infCap')), CX + dx, CY + 1.0, turn=math.radians(rng.uniform(-4, 4)))
for y in (1.3, 2.4):
    for u in COLS:
        place(rng.choice(INF), CORR[1][0] + u + jit(), y + jit(), turn=math.radians(rng.uniform(-5, 5)), scale=rng.uniform(0.97, 1.03))

# ------------------------------------------------------------------ the restoration area at the back: figures broken, headless, lying, in pieces
LIE_BACK = Matrix.Translation((0, 0, 0.16)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
LIE_SIDE = Matrix.Translation((0, 0, 0.24)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
UP_SIDE = Matrix.Translation((0, 0, 0.2)) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -1.15))
UP_BACK = Matrix.Translation((0, 0, 0.13)) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Translation((0, 0, -1.15))


def head_down(a, axis):
    return Matrix.Rotation(a, 4, axis) @ Matrix.Translation((0, 0, -0.06))


c0, c1, c2, c3 = (sum(cc) / 2 for cc in CORR)
place('headless', c0 - 0.9, 4.0, turn=math.radians(-5))
place('lower', c0 + 0.8, 4.3, turn=math.radians(9))
place('fallen', c0 - 0.3, 6.1, turn=math.radians(78), tilt=LIE_BACK)
place('upper', c0 + 1.0, 7.7, turn=math.radians(-25), tilt=UP_SIDE)
place('head0', c0 + 1.25, 5.4, tilt=head_down(1.3, 'X'), z=0.09)
place('head1', c0 + 1.5, 5.75, turn=0.6, tilt=head_down(1.4, 'Y'), z=0.09)
place('lower', c0 - 1.1, 8.1, turn=math.radians(12))
place('lowerRobe', c1 + 0.75, 3.9, turn=math.radians(8))
place('headless', c1 - 0.8, 4.1, turn=math.radians(-6))
place('upper', c1 - 0.1, 6.0, turn=math.radians(100), tilt=UP_BACK)
place('fallen', c1 + 0.5, 7.7, turn=math.radians(-80), tilt=LIE_SIDE)
place('head2', c1 + 1.05, 5.2, turn=-0.4, tilt=head_down(-1.4, 'Y'), z=0.09)
for dx in (-0.85, 0.0, 0.85):
    place(rng.choice(('infKnot', 'infBun', 'infCap')), c2 + dx + jit(), 4.0 + jit(), turn=math.radians(rng.uniform(-6, 6)))
place('fallen', c2 + 0.1, 6.4, turn=math.radians(-95), tilt=LIE_SIDE)
place('lower', c2 - 1.0, 7.9, turn=math.radians(-7))
place('upper', c2 + 0.9, 8.0, turn=math.radians(70), tilt=UP_BACK)
place('infKnot2', c3 - 1.35, 4.3, turn=math.radians(-8), tilt=Matrix.Rotation(math.radians(-14), 4, 'Y'))
place('lower', c3 + 0.6, 4.0, turn=math.radians(-15))
place('headless', c3 + 0.5, 6.3, turn=math.radians(10))
place('head0', c3 - 0.6, 6.9, turn=2.2, tilt=head_down(1.35, 'X'), z=0.09)
place('fallen', c3 - 0.3, 7.7, turn=math.radians(95), tilt=LIE_BACK)

# pieces on the floor: shards of armour and robe, an arm, broken bases
SHARDS = []
for cx_, y0_, y1_ in ((c0, 3.6, 8.7), (c1, 3.4, 8.7), (c2, 4.6, 8.7), (c3, 3.6, 8.7)):
    for k in range(16):
        x, y = cx_ + rng.uniform(-1.4, 1.4), rng.uniform(y0_, y1_)
        if abs(x) + abs(y) < PX + PY1 - CH - 0.4:
            SHARDS.append((x, y, rng.uniform(0.05, 0.13)))
bm_ = bmesh.new()
for x, y, r in SHARDS:
    vs = bmesh.ops.create_icosphere(bm_, subdivisions=1, radius=1.0)['verts']
    sx, sy, sz = r * rng.uniform(0.8, 1.6), r * rng.uniform(0.6, 1.2), r * rng.uniform(0.3, 0.55)
    a = rng.uniform(0, math.pi)
    for v in vs:
        p = Vector((v.co.x * sx * rng.uniform(0.75, 1.25), v.co.y * sy * rng.uniform(0.75, 1.25), v.co.z * sz * rng.uniform(0.7, 1.3)))
        v.co = Vector((x + p.x * math.cos(a) - p.y * math.sin(a), y + p.x * math.sin(a) + p.y * math.cos(a), max(p.z + sz * 0.6, 0.0)))
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = ROBE
        f.smooth = False
shards = bpy.data.objects.new('shards', to_mesh('shards', bm_))
bpy.context.scene.collection.objects.link(shards)
shards.matrix_world = Matrix.Translation(PL.p(0, 0, FLOOR)) @ Matrix.Scale(S, 4)

# loose earth from the dig heaped against the back of the pit
HEAPS = []
for cx_ in (c1 - 0.9, c2 + 1.0, c3 + 0.4):
    for k in range(7):
        x, y = cx_ + rng.uniform(-0.9, 0.9), rng.uniform(8.0, 8.85)
        if abs(x) + abs(y) < PX + PY1 - CH - 0.3:
            HEAPS.append((PL.p(x, y, FLOOR + 0.05).to_tuple(), rng.uniform(0.35, 0.6) * S, 0.55))
blob_cloud('earthHeaps', M['looseEarth'], HEAPS)

# charred roof beams: some still bridging the corridors at the back, some fallen into them, stubs in the walls' grooves
bm_ = K.bm('charred')
for xa, xb, y, z0, z1 in ((CORR[1][0] - 0.6, CORR[1][1] + 0.6, 8.55, WALL_H - 0.04, WALL_H - 0.03), (CORR[3][0] - 0.6, CORR[3][1] + 0.3, 7.6, WALL_H - 0.04, WALL_H - 0.05),
                          (CORR[0][0] + 0.3, CORR[0][1] - 0.1, 7.0, 0.14, 0.12), (CORR[2][0] + 0.4, CORR[2][1] + 0.4, 8.6, 0.12, WALL_H - 0.04)):
    sweep(bm_, [PL.p(xa, y, FLOOR + z0), PL.p(xb, y + 0.25, FLOOR + z1)], [0.13 * S, 0.12 * S], 0, n=10, steps=1)
for xa, xb in WALLS:
    for k in range(5):
        y = WY0 + 0.15 + 0.3 * rng.randrange(38, 44)
        sweep(bm_, [PL.p(xa + 0.05, y, FLOOR + WALL_H - 0.03), PL.p(xb - 0.05, y, FLOOR + WALL_H - 0.03)], [0.11 * S, 0.11 * S], 0, n=10, steps=1)

K.build({'earth': M['earth'], 'kerb': M['kerbCap'], 'bricks': M['bricks'], 'rail': M['rail'], 'charred': M['charred']}, 'pit')

# ------------------------------------------------------------------ visitors on the ground above the pit
K.people([(4.4, -10.25, PLAT), (5.6, -10.1, PLAT), (10.45, -2.2, PLAT)], PL.people_scale(1.5), seed=1974)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('terracotta-army')
