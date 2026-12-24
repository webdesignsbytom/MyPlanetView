# Socotra in the high-quality look (hq.py, parts.py), laid out in metres: a grove of dragon's blood
# trees on the edge of the Dixam plateau, each a dense dark-green umbrella of fine leaves (flat beneath,
# gently domed above) held up by a pale candelabra of forking branches on a thick silver-grey trunk;
# swollen silvery bottle trees (the Socotran desert rose) with short stubby branches and sparse tufts, on the plateau's front and on the lower ground below
# its layered limestone edge; pale limestone boulders, grey-green croton shrubs, and two visitors.
# Run: blender -b --factory-startup -P socotra.py -- socotra-1024.png 1024 socotra.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1897)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S



def softened(mat, joint, strength, gaps):
    """Masonry's joints narrowed, pressed in only lightly and faded out along much of their length (by
    noise gaps metres across), so the pavement reads as one weathered surface with soft cracks."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    for node in list(n):
        if node.bl_idname == 'ShaderNodeBump':
            node.inputs['Strength'].default_value = strength
        if node.bl_idname == 'ShaderNodeValToRGB' and node.inputs['Fac'].links and node.inputs['Fac'].links[0].from_node.bl_idname == 'ShaderNodeTexVoronoi':
            node.color_ramp.elements[1].position = joint
            fade = n.new('ShaderNodeTexNoise')
            fade.inputs['Scale'].default_value = 1.0 / (gaps * S)
            l.new(coord.outputs['Object'], fade.inputs['Vector'])
            mask = n.new('ShaderNodeValToRGB')
            mask.color_ramp.elements[0].position = 0.45
            mask.color_ramp.elements[1].position = 0.6
            l.new(fade.outputs['Fac'], mask.inputs['Fac'])
            mix = n.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            mix.inputs['B'].default_value = (1.0, 1.0, 1.0, 1.0)
            l.new(mask.outputs['Color'], mix.inputs['Factor'])
            out = node.outputs['Color'].links[0].to_socket
            l.new(node.outputs['Color'], mix.inputs['A'])
            l.new(mix.outputs['Result'], out)
    return mat


def leafy(name, base, light, cell):
    """Dense fine leaves: small rosettes (Voronoi cells, cell metres wide) domed and lit at their
    centres and darker between, over a finer leafy roughness."""
    mat = material(name, base, 0.8, vary=light, vary_scale=0.4 / S, bump=0.6, bump_scale=1.0 / (0.05 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    fine = [x for x in n if x.bl_idname == 'ShaderNodeBump'][0]
    bsdf = n['Principled BSDF']
    vor = n.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 1.0 / (cell * S)
    l.new(coord.outputs['Object'], vor.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].color = (0.55, 0.6, 0.55, 1.0)
    l.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs['A'])
    l.new(ramp.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.9
    bump.inputs['Distance'].default_value = 0.003
    l.new(vor.outputs['Distance'], bump.inputs['Height'])
    l.new(fine.outputs['Normal'], bump.inputs['Normal'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['soPave'] = cavity(softened(masonry('soPave', '#d0c4a4', '#ebe5d8', scale=1.0 / (3.5 * S), rough=0.9, vary='#c4b795'), 0.035, 0.3, 4.0), 0.05, 0.8)
M['soSoil'] = material('soSoil', '#c8b893', 0.95, vary='#bba985', vary_scale=0.5 / S, bump=0.5, bump_scale=300)
M['soLower'] = material('soLower', '#bfae88', 0.95, vary='#b2a07b', vary_scale=0.5 / S, bump=0.5, bump_scale=300)
M['soFace'] = cavity(layered('soFace', ['#d8ccad', '#bcae8c', '#e0d5b9', '#b1a382', '#cfc2a2'], scale=0.314 / (0.7 * S), distortion=1.5, rough=0.9,
                             bump=0.5, bump_scale=200), 0.05, 0.8)
M['soStone'] = cavity(material('soStone', '#d6cdb9', 0.85, vary='#c4baa4', vary_scale=0.8 / S, bump=0.5, bump_scale=260), 0.05, 0.8)
M['soBark'] = material('soBark', '#aaa59b', 0.7, vary='#8f8a80', vary_scale=0.6 / S, bump=0.3, bump_scale=200)
M['soCrown'] = leafy('soCrown', '#3a6a2c', '#4b7d36', 0.22)
M['soBottle'] = material('soBottle', '#a8a59c', 0.55, vary='#9e9b93', vary_scale=0.6 / S, bump=0.3, bump_scale=1.0 / (0.1 * S))
M['soTuft'] = material('soTuft', '#5f8f3c', 0.85, vary='#79a54d', vary_scale=8, bump=0.3, bump_scale=120)
M['soCroton'] = material('soCroton', '#7f8f62', 0.9, vary='#8c9a6c', vary_scale=8, bump=0.3, bump_scale=120)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the plateau, its layered edge, the lower ground
# Measured from the edge: s inland (the edge faces the camera), t along it (to the left on the tile).
NX, NY = math.cos(math.radians(32.0)), math.sin(math.radians(32.0))
TX, TY = -NY, NX
TOP = 2.6


def frame(x, y):
    return x * TX + y * TY, x * NX + y * NY


def at(t, s):
    return t * TX + s * NX, t * TY + s * NY


def edge(t):
    return -8.5 + 1.5 * math.sin(0.25 * t + 1.0) + 0.6 * math.sin(0.7 * t) + 0.2 * math.sin(2.1 * t)


def g(x, y):
    t, s = frame(x, y)
    u = s - edge(t)
    if u >= 0.0:
        return TOP + 0.12 * noise.noise(Vector((x * 0.3, y * 0.3, 1.0)))
    if u > -0.6:                                                       # the upper tier of the edge
        return TOP - 1.3 * (-u / 0.6)
    if u > -1.0:                                                       # a ledge
        return TOP - 1.3 - 0.15 * (-u - 0.6) / 0.4
    if u > -1.6:                                                       # the lower tier
        return TOP - 1.45 - (TOP - 1.45) * (-u - 1.0) / 0.6
    return -0.15 * smooth((-u - 1.6) / 8.0) + 0.1 * noise.noise(Vector((x * 0.3, y * 0.3, 2.0)))


PAVE, SOIL, FACE, LOWER = range(4)


def pick(z, nz, x, y):
    if nz < 0.55:
        return FACE
    if z / S < TOP - 0.5:
        return LOWER
    return PAVE if noise.noise(Vector((x / S * 0.12, y / S * 0.12, 6.0))) > -0.1 else SOIL


ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M['soPave'], M['soSoil'], M['soFace'], M['soLower']], pick, rings=320, segs=940,
            side=lambda z, x, y: FACE if z / S > 0.15 else LOWER, side_rows=12)
K = Kit(PL)

# ------------------------------------------------------------------ the dragon's blood trees
WOOD, CROWN, BOT = bmesh.new(), bmesh.new(), bmesh.new()
ROUND = {}
TRUNKS = []


def round_blob(role, x, y, z, r, squat=1.0):
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


def limb(bm, a, b, r0, r1):
    """A tapering limb from a to b (points in metres), r0 thick at a and r1 at b."""
    a, b = Vector(PL.p(*a)), Vector(PL.p(*b))
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r0 * S, radius2=r1 * S, depth=d.length + r1 * S,
                          matrix=Matrix.Translation((a + b) / 2) @ rot)


def umbrella(x, y, zb, R, dome):
    """A dense umbrella crown R wide: a flat underside at zb, a thin rounded rim, and a gently domed top
    with soft lumps of leaf clusters; its outline a little irregular."""
    rim = 0.2
    core = R - rim
    prof = [(core * k / 6, 0.0) for k in range(6)]
    prof += [(core + rim * math.cos(math.radians(d)), rim + rim * math.sin(math.radians(d))) for d in range(-90, 91, 30)]
    prof += [(core * (1 - k / 12), 2 * rim + dome * (1 - (1 - k / 12) ** 2)) for k in range(1, 13)]
    ph = rng.uniform(0, 6.3), rng.uniform(0, 6.3)
    segs = 72

    def vert(px, py, z):
        lump = (0.18 * noise.noise(Vector((px * 0.8, py * 0.8, 3.0))) + 0.06 * noise.noise(Vector((px * 2.5, py * 2.5, 5.0)))) * min(1.0, z / (2 * rim))
        return CROWN.verts.new(PL.p(px, py, zb + z + lump))

    rows = []
    for r, z in prof:
        if r < 1e-6:
            rows.append([vert(x, y, z)])
            continue
        row = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            f = 1 + 0.06 * math.sin(3 * a + ph[0]) + 0.04 * math.sin(5 * a + ph[1])
            row.append(vert(x + r * f * math.cos(a), y + r * f * math.sin(a), z))
        rows.append(row)
    for lo, hi in zip(rows, rows[1:]):
        for j in range(segs):
            if len(lo) == 1:
                CROWN.faces.new((lo[0], hi[j], hi[(j + 1) % segs]))
            elif len(hi) == 1:
                CROWN.faces.new((lo[j], lo[(j + 1) % segs], hi[0]))
            else:
                CROWN.faces.new((lo[j], lo[(j + 1) % segs], hi[(j + 1) % segs], hi[j]))


def dragon(t, s, H, R):
    """A dragon's blood tree H tall: a thick trunk forking into a pale candelabra of limbs (four, then
    two at each fork twice more) whose tips hold up a dense umbrella crown R wide."""
    x, y = at(t, s)
    z0 = g(x, y)
    w = H / 8.0
    dome = 0.26 * R
    zb = z0 + H - 0.4 - dome
    zf = z0 + 0.42 * H
    limb(WOOD, (x, y, z0 - 0.3), (x, y, zf), 0.5 * w, 0.4 * w)
    TRUNKS.append((x, y, 0.5 * w))
    a0 = rng.uniform(0, math.pi / 2)
    level = [((x, y, zf), a0 + math.pi / 2 * k, 0.4 * w) for k in range(4)]
    for rad, dz, spreads, thick in ((0.22, 0.3, (0.0,), 0.27), (0.48, 0.64, (-0.38, 0.38), 0.18), (0.74, 1.0, (-0.2, 0.2), 0.11)):
        nxt = []
        for p, a, r0 in level:
            for da in spreads:
                b = a + da + rng.uniform(-0.08, 0.08)
                q = (x + rad * R * math.cos(b), y + rad * R * math.sin(b), zf + (zb + 0.15 - zf) * dz)
                limb(WOOD, p, q, r0, thick * w)
                nxt.append((q, b, thick * w))
        level = nxt
    umbrella(x, y, zb, R, dome)


TREES = [(-11.0, 8.0, 8.0, 3.9), (-1.0, 12.0, 8.4, 4.2), (9.0, 9.5, 7.6, 3.8), (-6.0, 0.0, 7.2, 3.7), (4.0, 2.0, 7.6, 3.9), (14.0, 0.5, 6.4, 3.2),
         (-14.5, -1.0, 6.0, 3.0), (9.0, -5.5, 6.0, 3.0), (-4.0, -14.0, 5.6, 2.8)]
for t, s, H, R in TREES:
    dragon(t, s, H, R)
finish('dragonWood', WOOD, M['soBark'], smooth_all=True)
finish('dragonCrowns', CROWN, M['soCrown'], smooth_all=True)

# ------------------------------------------------------------------ the bottle trees
BOTTLE = [(-0.25, 0.66), (0.0, 0.74), (0.2, 0.82), (0.5, 0.8), (0.85, 0.66), (1.15, 0.52), (1.4, 0.44), (1.6, 0.4)]


def bottle(t, s, h):
    """A Socotran desert rose h tall: a silvery swollen trunk with an irregular bulge, leaning a little,
    splitting at its top into three to six short, thick, stubby branches, with sparse leaf tufts at
    their tips."""
    x, y = at(t, s)
    z0 = g(x, y)
    k = h / 2.6
    la, lean = rng.uniform(0, 2 * math.pi), rng.uniform(0.04, 0.2)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))

    def centre(zz):
        d = lean * k * max(zz, 0.0) ** 2 / 2.05
        return x + d * math.cos(la), y + d * math.sin(la)

    segs = 20
    rows = []
    for zz, rr in BOTTLE:
        cx, cy = centre(zz)
        row = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            rv = rr * k * (1 + 0.2 * noise.noise(Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, zz * 0.7)) + off))
            row.append(BOT.verts.new(PL.p(cx + rv * math.cos(a), cy + rv * math.sin(a), z0 + zz * k)))
        rows.append(row)
    cx, cy = centre(1.6)
    top = BOT.verts.new(PL.p(cx, cy, z0 + 1.68 * k))
    for lo, hi in zip(rows, rows[1:]):
        for j in range(segs):
            BOT.faces.new((lo[j], lo[(j + 1) % segs], hi[(j + 1) % segs], hi[j]))
    BOT.faces.new(rows[0])
    for j in range(segs):
        BOT.faces.new((rows[-1][j], rows[-1][(j + 1) % segs], top))
    TRUNKS.append((x, y, 0.8 * k))
    n = rng.randint(3, 6)
    b0 = rng.uniform(0, 2 * math.pi)
    for j in range(n):
        b = b0 + 2 * math.pi * j / n + rng.uniform(-0.3, 0.3)
        e = math.radians(rng.uniform(40, 70))
        L = rng.uniform(0.6, 1.1) * k
        base = (cx + 0.14 * k * math.cos(b), cy + 0.14 * k * math.sin(b), z0 + 1.45 * k)
        tip = (base[0] + L * math.cos(e) * math.cos(b), base[1] + L * math.cos(e) * math.sin(b), base[2] + L * math.sin(e))
        limb(BOT, base, tip, 0.24 * k, 0.13 * k)
        tips = [tip]
        if rng.random() < 0.4:
            b2, e2 = b + rng.choice((-0.5, 0.5)), e + math.radians(12)
            stub = (tip[0] + 0.35 * k * math.cos(e2) * math.cos(b2), tip[1] + 0.35 * k * math.cos(e2) * math.sin(b2), tip[2] + 0.35 * k * math.sin(e2))
            limb(BOT, tip, stub, 0.13 * k, 0.09 * k)
            tips.append(stub)
        for tx, ty, tz in tips:
            for _ in range(rng.choice((3, 4))):
                round_blob('tuft', tx + rng.uniform(-0.14, 0.14), ty + rng.uniform(-0.14, 0.14), tz + rng.uniform(0.02, 0.16), rng.uniform(0.08, 0.12), 0.8)


for t, s, h in ((-2.0, -5.5, 3.6), (13.5, -6.5, 2.6), (-10.5, -6.5, 4.2), (2.5, -13.0, 4.6), (-9.0, -14.0, 3.2), (10.0, -11.5, 3.8), (-12.0, -13.0, 2.5),
                (3.5, -5.2, 2.8)):
    bottle(t, s, h)
finish('bottleTrees', BOT, M['soBottle'], smooth_all=True)

# ------------------------------------------------------------------ limestone boulders, croton shrubs, visitors
STONES = bmesh.new()


def boulder(t, s, r):
    x, y = at(t, s)
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=1.0)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    cut = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.2, 0.8))).normalized()
    for v in tmp.verts:
        n = v.co.normalized()
        p = n * (1.0 + 0.22 * noise.noise(n * 1.2 + off) + 0.06 * noise.noise(n * 3.5 + off))
        if p.dot(cut) > 0.7:                                           # a flat split face
            p -= cut * (p.dot(cut) - 0.7)
        p.z = max(p.z, -0.5)
        v.co = p
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, g(x, y) + 0.35 * r)) @ Matrix.Rotation(rng.uniform(0, math.pi), 4, 'Z')
                        @ Matrix.Diagonal((r * S, r * 0.8 * S, r * 0.75 * S, 1.0)), verts=tmp.verts)
    me = bpy.data.meshes.new('stoneTmp')
    tmp.to_mesh(me)
    tmp.free()
    STONES.from_mesh(me)
    bpy.data.meshes.remove(me)


for t, s, r in ((6.5, -6.6, 1.3), (0.5, -15.5, 1.6), (15.0, -5.0, 1.1), (0.5, 5.5, 1.0), (-6.8, -11.8, 1.2), (-8.0, -3.8, 0.9), (12.0, -12.5, 0.8),
                (1.0, -10.5, 0.8)):
    boulder(t, s, r)
finish('boulders', STONES, M['soStone'], smooth_all=True)
placed = 0
for _ in range(3000):
    if placed >= 45:
        break
    x, y = rng.uniform(-19.0, 19.0), rng.uniform(-19.0, 19.0)
    t, s = frame(x, y)
    u = s - edge(t)
    if PL.r(x, y) > PL.reach - 1.5 or -1.8 < u < 0.4 or any(math.hypot(x - tx, y - ty) < tr + 0.9 for tx, ty, tr in TRUNKS):
        continue
    placed += 1
    r = rng.uniform(0.3, 0.6)
    round_blob('croton', x, y, g(x, y) + r * 0.35, r, 0.75)

K.people([(*at(t, s), g(*at(t, s))) for t, s in ((1.5, -2.4), (0.4, -3.0))], PL.people_scale(1.0), seed=1897)
ROUND_MATS = {'crown': M['soCrown'], 'tuft': M['soTuft'], 'croton': M['soCroton']}
for role, blobs in ROUND.items():
    blob_cloud(f'so{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('socotra')
