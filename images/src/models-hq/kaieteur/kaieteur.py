# Kaieteur Falls in the high-quality look (hq.py, parts.py), laid out in metres but the cliff drawn at a
# fifth of its height: the Potaro River, glossy and tea-dark with tannin, darkest in its middle, running
# between ragged rocky banks and sandstone shelves past boulders, its riffles building to rapids at the
# curved, ragged lip; the fall thrown out from the lip in an arc, tea-amber and see-through at the top,
# white and streaked lower down, narrowing as it drops, a billowing veil round it and strands peeling off
# its edges, the spray drifting up the face beside it and the mist cloud rising from the plunge pool; the
# horseshoe of cliff round the gorge, its beds of sandstone and conglomerate each their own shade, buttresses
# standing out between deep vertical joints, the harder beds overhanging as mossy ledges, streaked dark
# where the water runs; the whole cut like a museum model, the plateau's cut face showing its beds round the
# edge; the river leaving the gorge between boulders through the rainforest, ferns and shrubs of the gorge
# floor; on the plateau the bare rock slabs by the lip, the giant tank bromeliads in their clumps, low
# scrub, and the rainforest's edge behind; and the viewpoint on the slabs at the rim, its visitors.
# The ground is one piece with the base (ground_tile): the river runs out over the edge.
# Run: blender -b --factory-startup -P kaieteur.py -- kaieteur-1024.png 1024 kaieteur.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.024)
S = PL.S
rng = random.Random(5178)

TOP = 46.0                        # the plateau over the gorge floor (the real drop is 226 m)
LIP = TOP - 0.7                   # the river's surface at the lip
RIVER_HW = 15.0                   # half the river's width at the lip


def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex colour or a colour socket) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    if isinstance(colour, str):
        m.inputs[7].default_value = lin(colour)
    else:
        l.new(colour, m.inputs[7])
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    """The socket `src` mapped from lo..hi onto 0..amount."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def noise(mat, size, stretch=1.0, detail=3.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def cliff(name):
    """The cliff's rock: beds of sandstone and conglomerate a few metres thick, each its own shade
    (the bed's number hashed), streaked dark where water runs down, mossy in the wet places."""
    mat = cavity(material(name, '#6f6659', 0.9, vary='#655c50', vary_scale=40, bump=0.9, bump_scale=400), 0.03, 0.4)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    bed = n.new('ShaderNodeMath')
    bed.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], bed.inputs[0])
    bed.inputs[1].default_value = 1.0 / (3.2 * S)
    l.new(ranged(mat, noise(mat, 8.0, 0.3), 0.3, 0.7, 0.6), bed.inputs[2])
    fl = n.new('ShaderNodeMath')
    fl.operation = 'FLOOR'
    l.new(bed.outputs[0], fl.inputs[0])
    wn = n.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '1D'
    l.new(fl.outputs[0], wn.inputs['W'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#4d4842')
    els[1].position, els[1].color = 1.0, lin('#9a8c74')
    els.new(0.3).color = lin('#655e54')
    els.new(0.55).color = lin('#857864')
    els.new(0.8).color = lin('#5c5750')
    l.new(wn.outputs['Value'], ramp.inputs['Fac'])
    full = n.new('ShaderNodeValue')
    full.outputs[0].default_value = 0.92
    mix_in(mat, full.outputs[0], ramp.outputs['Color'])
    mix_in(mat, ranged(mat, noise(mat, 5.0, 6.0, 2.0), 0.6, 0.7, 0.6), '#34302b')
    mix_in(mat, ranged(mat, noise(mat, 2.0, 1.0, 5.0), 0.62, 0.72, 0.55), '#4c5838')
    return mat


def falling(name, alpha, dark):
    """Falling water: tea-amber and see-through where it pours over the lip, white and streaked down
    its length lower down, `alpha` of it opaque there."""
    mat = material(name, '#f6f8f6', 0.4, vary='#eef1ee', vary_scale=40)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mix_in(mat, ranged(mat, noise(mat, 1.1, 18.0, 1.5), 0.4, 0.62, 1.0), dark)
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    g = PL.p(0, 0, 0).z
    top = ranged(mat, sep.outputs['Z'], (LIP - 9.0) * S + g, (LIP - 1.0) * S + g, 1.0)
    mix_in(mat, top, '#b3864a')
    see = n.new('ShaderNodeMapRange')
    see.clamp = True
    l.new(top, see.inputs['Value'])
    see.inputs['To Min'].default_value, see.inputs['To Max'].default_value = alpha, alpha * 0.6
    l.new(see.outputs['Result'], n['Principled BSDF'].inputs['Alpha'])
    return mat


def water(name, stops, rough=0.05):
    """Glossy still or running water, its colour following the mesh's 'depth' attribute: its red the
    depth (0 at the bank, 1 out in the middle), tea-amber in the shallows and darkest in the middle; its
    green the white water."""
    mat = material(name, stops[0][1], rough, bump=0.12, bump_scale=60, coat=0.15)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.3
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    sep = n.new('ShaderNodeSeparateColor')
    l.new(att.outputs['Color'], sep.inputs['Color'])
    l.new(sep.outputs['Red'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    mix_in(mat, sep.outputs['Green'], '#eeebe2')
    return mat


def spray(name, alpha):
    """Spray and mist: white, `alpha` of it opaque face on, fading to nothing at its edges, so the
    puffs melt into each other."""
    mat = material(name, '#fafbfa', 0.6, emission=('#f4f6f5', 0.3))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    lw = n.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.5
    fade = n.new('ShaderNodeMapRange')
    fade.clamp = True
    l.new(lw.outputs['Facing'], fade.inputs['Value'])
    fade.inputs['From Max'].default_value = 0.8
    fade.inputs['To Min'].default_value, fade.inputs['To Max'].default_value = alpha, 0.0
    l.new(fade.outputs['Result'], n['Principled BSDF'].inputs['Alpha'])
    return mat


M['kfCliff'] = cliff('kfCliff')
M['kfSlab'] = cavity(material('kfSlab', '#8c8474', 0.9, vary='#6f6a5e', vary_scale=14, bump=0.8, bump_scale=300), 0.02, 0.5)
M['kfScrubGround'] = material('kfScrubGround', '#76774c', 0.95, vary='#6a6a44', vary_scale=16, bump=0.6, bump_scale=400)
M['kfForestFloor'] = material('kfForestFloor', '#68704a', 0.95, vary='#707550', vary_scale=16, bump=0.6, bump_scale=400)
M['kfRiver'] = water('kfRiver', ((0.0, '#6e4c2a'), (0.25, '#5e3c1c'), (0.6, '#4a2d14'), (1.0, '#3a2210')))
M['kfPool'] = water('kfPool', ((0.0, '#6f5530'), (0.4, '#45331c'), (1.0, '#2a1f12')), 0.1)
M['kfRiverCut'] = material('kfRiverCut', '#3e2a17', 0.3, coat=0.3)
M['kfFall'] = falling('kfFall', 0.95, '#a99d84')
M['kfVeil'] = falling('kfVeil', 0.3, '#d6d0c2')
M['kfWisp'] = falling('kfWisp', 0.6, '#c9c2b2')
M['kfMist'] = spray('kfMist', 0.3)
M['kfSpray'] = spray('kfSpray', 0.16)
M['kfFoam'] = material('kfFoam', '#f2f0ea', 0.5, vary='#e2ded4', vary_scale=40)
M['kfBoulder'] = cavity(material('kfBoulder', '#57524a', 0.8, vary='#48443e', vary_scale=40, bump=0.9, bump_scale=300), 0.02, 0.5)
M['kfBromeliad'] = material('kfBromeliad', '#93a54a', 0.7, vary='#a3b052', vary_scale=20)
M['kfBark'] = material('kfBark', '#7d6e5a', 0.9, vary='#6f614f', vary_scale=40, bump=0.5, bump_scale=200)
M['kfShrub'] = material('kfShrub', '#4f6a36', 0.85, vary='#5a753c', vary_scale=40, bump=0.6, bump_scale=300)
M['kfMoss'] = material('kfMoss', '#4d6a34', 0.9, vary='#5b7a3a', vary_scale=40, bump=0.6, bump_scale=300)
M['kfFern'] = material('kfFern', '#4f8a3a', 0.75, vary='#5c9842', vary_scale=20)
LEAVES = [material(f'kfLeaf{k}', c, 0.9, vary=v, vary_scale=8, bump=0.8, bump_scale=150)
          for k, (c, v) in enumerate((('#2f5a2a', '#28502a'), ('#3d6a2e', '#335f29'), ('#4a7432', '#3f692d'), ('#5a7c34', '#4d6f2e')))]


# ------------------------------------------------------------------ the plan: u across, v away from the camera
def xy(u, v):
    return 0.7071 * (u + v), 0.7071 * (v - u)


def uv(x, y):
    return 0.7071 * (x - y), 0.7071 * (x + y)


def P(u, v, z):
    return PL.p(*xy(u, v), z)


def nz2(u, v, f, seed):
    return mnoise.noise(Vector((u * f, v * f, seed)))


def edge_v(u):
    """The cliff's edge: the lip across the river, gently curved and ragged, then the horseshoe
    sweeping forward."""
    a = abs(u)
    return (8.0 - 0.012 * min(a, 15.0) ** 2 + 0.45 * math.sin(u / 2.3 + 0.7) + 0.25 * math.sin(u / 0.9) - 0.035 * max(0.0, a - 14.0) ** 2
            + 1.0 * math.sin(u / 3.0) * sst(15.0, 22.0, a))


def relief(u, v):
    """The gorge wall's buttresses standing out and the deep joints cut back between them."""
    phi = math.atan2(u, v + 6.0)
    butt = 2.2 * (0.5 + 0.5 * math.cos(phi * 14.0 + 0.8 * nz2(u, v, 0.05, 6.0))) ** 2
    notch = 1.8 * sst(0.8, 0.97, math.cos(phi * 23.0 + 1.3))
    return sst(13.0, 18.0, abs(u)) * (butt - notch)


def plateau_d(u, v):
    """How far onto the plateau a point is (negative below the cliff, in the gorge)."""
    return v - edge_v(u) + relief(u, v) - 0.5 * nz2(u, v, 0.15, 1.0) * sst(14.0, 18.0, abs(u))


def wall_v(u):
    """Where the wall stands at u (plateau_d is 0), found by halving."""
    lo, hi = -70.0, 40.0
    for _ in range(26):
        mid = (lo + hi) / 2
        if plateau_d(u, mid) > 0.0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def wall_at(phi):
    """Where the wall stands on the ray out from the gorge's middle at the angle phi, and which way it
    faces (into the gorge), found by halving."""
    su, cv = math.sin(phi), math.cos(phi)
    lo, hi = 0.0, 90.0
    for _ in range(24):
        mid = (lo + hi) / 2
        if plateau_d(mid * su, mid * cv - 6.0) > 0.0:
            hi = mid
        else:
            lo = mid
    u, v = lo * su, lo * cv - 6.0
    gu = plateau_d(u + 0.8, v) - plateau_d(u - 0.8, v)
    gv = plateau_d(u, v + 0.8) - plateau_d(u, v - 0.8)
    g = math.hypot(gu, gv)
    return u, v, -gu / g, -gv / g


def up_u(v):
    """The middle of the river on the plateau."""
    return 3.0 * math.sin((v - 8.0) / 14.0)


def up_d(u, v):
    """How far a point is from the river on the plateau (negative in it); its banks ragged."""
    return abs(u - up_u(v)) - RIVER_HW - 2.0 * sst(8.0, 40.0, v) + 1.6 * nz2(u, v, 0.11, 8.0) * sst(9.0, 16.0, v)


POOL = (0.0, 0.5, 11.0)


def down_d(u, v):
    """How far a point is from the plunge pool and the river leaving the gorge (negative in them)."""
    pool = math.hypot(u - POOL[0], v - POOL[1]) - POOL[2]
    river = abs(u - 4.0 * math.sin(v / 9.0)) - 7.0 + 1.2 * nz2(u, v, 0.15, 9.0) if v < POOL[1] else 99.0
    return min(pool, river)


def shelf(u, v, d):
    """The sandstone shelves standing just out of the water along the river's banks."""
    return sst(0.22, 0.32, nz2(u, v, 0.16, 7.0)) * sst(-5.0, -1.0, d) * sst(14.0, 20.0, v)


RIVER_ROCKS = []
while len(RIVER_ROCKS) < 11:
    v_ = rng.uniform(edge_v(0.0) + 3.0, 55.0)
    u_ = up_u(v_) + rng.uniform(-RIVER_HW + 3.0, RIVER_HW - 3.0)
    if PL.r(*xy(u_, v_)) < PL.reach - 4.0 and all(math.hypot(u_ - a, v_ - b) > 6.0 for a, b, _ in RIVER_ROCKS):
        RIVER_ROCKS.append((u_, v_, rng.uniform(1.2, 2.2)))


def white_water(u, v):
    """How white the water is: riffles here and there, round the rocks and along the shallows, building
    to rapids towards the lip; and churned white round the fall's foot in the pool."""
    if plateau_d(u, v) > 0.0:
        x = v - edge_v(u)
        rocks = max(1.0 - sst(r * 0.8, r + 0.9, math.hypot(u - a, (v - b) * (0.5 if v < b else 1.6))) for a, b, r in RIVER_ROCKS)
        n = mnoise.noise(Vector((u * 0.8, x * 0.05, 21.0)))
        return sst(0.1, 0.5, n + 0.6 * (1.0 - sst(0.5, 12.0, x)) + 0.12 * sst(-3.5, -0.3, up_d(u, v)) + 0.45 * rocks - 0.15)
    ri = math.hypot(u - POOL[0], (v - edge_v(0.0) + 6.0) * 1.4)
    return sst(0.1, 0.4, 0.9 * (1.0 - sst(3.0, 11.0, ri)) + mnoise.noise(Vector((u * 0.3, v * 0.3, 22.0))) - 0.2)


def top_z(u, v):
    d = up_d(u, v)
    if d < 0.0:
        return LIP + 0.3 * shelf(u, v, d)
    w = 1.5 * nz2(u, v, 0.2, 2.0)
    return LIP + 0.45 * sst(0.0, 0.6, d) + 0.35 * sst(3.0, 3.6, d + w) + 0.3 * sst(8.0, 8.8, d + w) + 0.15 * nz2(u, v, 0.4, 3.0) * sst(1.0, 4.0, d)


def floor_z(u, v):
    d = down_d(u, v)
    if d < 0.0:
        return 0.0
    pd = plateau_d(u, v)
    return 1.0 * sst(0.0, 4.0, d) + 7.0 * sst(-16.0, -1.0, pd) * sst(1.0, 5.0, d) + 0.6 * nz2(u, v, 0.15, 3.0) * sst(2.0, 6.0, d)


def height(u, v):
    t = sst(-0.7, 0.7, plateau_d(u, v))
    return floor_z(u, v) * (1 - t) + top_z(u, v) * t


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    if nz < 0.5:
        return 0
    if plateau_d(u, v) > 0.0:
        d = up_d(u, v)
        if d < 0.0:
            return 3 if z / S > LIP + 0.08 else 1
        if d < 5.0 + 2.0 * nz2(u, v, 0.3, 4.0) or (plateau_d(u, v) < 6.0 + 2.0 * nz2(u, v, 0.25, 5.0)):
            return 3
        return 4
    if down_d(u, v) < 0.0:
        return 2
    if down_d(u, v) < 1.2:
        return 3
    return 5


def side(z, x, y):
    u, v = uv(x / S, y / S)
    if plateau_d(u, v) < 0.0 and down_d(u, v) < 0.0 and z > -1.1 * S:
        return 6
    if plateau_d(u, v) > 0.0 and up_d(u, v) < 0.0 and z > (LIP - 1.1) * S:
        return 6
    return 0


land = ground_tile(world_h, [M['kfCliff'], M['kfRiver'], M['kfPool'], M['kfSlab'], M['kfScrubGround'], M['kfForestFloor'], M['kfRiverCut']],
                   pick, rings=360, segs=1100, side=side, side_rows=40)
depth = land.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for vert, c in zip(land.data.vertices, depth.data):
    u, v = uv(vert.co.x / S, vert.co.y / S)
    k = -up_d(u, v) / 7.0 if plateau_d(u, v) > 0.0 else -down_d(u, v) / 6.0
    if k > 0.0:                                                        # the rest stay 0: dry ground
        k = min(1.0, k)
        c.color = (k, white_water(u, v), 0.0, 1.0)
K = Kit(PL)


# ------------------------------------------------------------------ the ledges of the harder beds, overhanging the softer ones
ledges, MOSS = bmesh.new(), []
WALL = [wall_at(side_ * (0.85 + 0.012 * i)) for side_ in (-1, 1) for i in range(160)]
for zl in (13.0, 23.5, 33.5):
    prev = None
    for i, (u, v, nu, nv) in enumerate(WALL):
        if i % 160 == 0:
            prev = None
        if abs(u) < 16.0 or PL.r(*xy(u, v)) > PL.reach - 1.5 or floor_z(u - 3.0 * nu, v - 3.0 * nv) > zl - 2.0:
            prev = None
            continue
        out = 1.0 + 0.4 * nz2(u, zl, 0.3, 11.0)
        dz = 0.3 * nz2(u, v + zl, 0.2, 12.0)
        quad = [ledges.verts.new(P(u - 0.6 * nu, v - 0.6 * nv, zl + dz)), ledges.verts.new(P(u + out * nu, v + out * nv, zl + dz)),
                ledges.verts.new(P(u + out * nu, v + out * nv, zl + dz - 1.1)), ledges.verts.new(P(u - 0.6 * nu, v - 0.6 * nv, zl + dz - 1.1))]
        if prev:
            for k in range(3):
                ledges.faces.new((prev[k], quad[k], quad[k + 1], prev[k + 1]))
        prev = quad
        if nz2(u, v + zl, 0.25, 13.0) > 0.12:                         # moss in patches where the water seeps out
            MOSS.append((P(u + rng.uniform(0.0, 0.7) * out * nu, v + rng.uniform(0.0, 0.7) * out * nv, zl + dz), rng.uniform(0.5, 1.0) * S, 0.45))
finish('kfLedges', ledges, M['kfCliff'], smooth_sides=False)
blob_cloud('kfMoss', M['kfMoss'], MOSS, subdivisions=2)


# ------------------------------------------------------------------ the fall
def ribbon(name, mat, w0, w1, z_end, throw, u0=0.0, rows=56, thick=0.0, ridges=0.0, billow=0.0, drift=0.0):
    """A falling sheet from the river over the lip down to z_end, w0 wide at the top and w1 at the
    bottom, thrown out from the cliff in an arc as it falls, `thick` metres deep, its face ridged with
    columns of water, billowing out at the bottom and drifting `drift` metres sideways."""
    bm = bmesh.new()
    cols = 41 if ridges else 13
    front, back = [], []
    for i in range(rows + 1):
        s = -0.08 + 1.08 * i / rows
        f = max(s, 0.0)
        z = LIP + 0.05 - (LIP + 0.05 - z_end) * f
        w = w0 + (w1 - w0) * f
        rf, rb = [], []
        for j in range(cols):
            t = -1.0 + 2.0 * j / (cols - 1)
            rag = sst(0.75, 1.0, abs(t)) * mnoise.noise(Vector((f * 7.0, t * 2.0, u0)))
            u = u0 + t * w + 0.6 * math.sin(5.0 * f + 2.0 * t + u0) * f + drift * f * f + math.copysign(2.5, t) * rag * f
            v = edge_v(u0 + t * w0) - 0.3 - throw * math.sqrt(f) - 1.5 * (1 - t * t) * f - billow * f ** 4 + 25.0 * max(-s, 0.0) + 1.5 * t ** 6 * f
            v -= ridges * (0.5 + 0.5 * math.sin(t * 25.0 + 1.3)) * math.sqrt(f)
            rf.append(bm.verts.new(P(u, v, z)))
            if thick:
                k = min(1.0, f * 8.0)
                rb.append(bm.verts.new(P(u, v + thick * k, z - 0.5 * thick * (1.0 - k))))
        front.append(rf)
        back.append(rb)
    for a, b in zip(front, front[1:]):
        for k in range(cols - 1):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    if thick:
        for a, b in zip(back, back[1:]):
            for k in range(cols - 1):
                bm.faces.new((a[k + 1], a[k], b[k], b[k + 1]))
        for e in (0, cols - 1):
            for (fa, ba), (fb, bb) in zip(zip(front, back), list(zip(front, back))[1:]):
                bm.faces.new((fa[e], fb[e], bb[e], ba[e]))
    finish(name, bm, mat, smooth_all=True)


ribbon('kfFallSheet', M['kfFall'], RIVER_HW - 0.5, RIVER_HW - 2.0, 0.5, 5.0, thick=1.4, ridges=2.0)
ribbon('kfFallVeil', M['kfVeil'], RIVER_HW + 0.5, RIVER_HW + 6.0, 0.0, 6.5, billow=3.0)
for k, (u0, w0, throw, z_end, drift) in enumerate(((-RIVER_HW + 1.2, 1.6, 6.5, 12.0, -2.5), (RIVER_HW - 1.4, 1.5, 6.8, 15.0, 2.8), (-RIVER_HW + 0.6, 1.0, 5.5, 24.0, -1.8),
                                                   (RIVER_HW - 0.7, 1.1, 5.6, 22.0, 2.0), (-6.0, 1.2, 6.2, 8.0, -0.8), (5.0, 1.2, 6.3, 10.0, 0.8))):
    ribbon(f'kfFallWisp{k}', M['kfWisp'], w0, 0.4, z_end, throw, u0, 30, drift=drift)     # wisps peeling off the edges and the face
WAVES = []
for x in (1.2, 2.9, 5.0):                                              # the standing waves of the rapids, just above the lip
    for i in range(60):
        u = -RIVER_HW + 1.0 + i * (2 * RIVER_HW - 2.0) / 59
        if mnoise.noise(Vector((u * 0.25, x, 23.0))) < -0.15:
            continue
        v = edge_v(u) + x + 0.5 * mnoise.noise(Vector((u * 0.4, x, 24.0)))
        WAVES.append((P(u, v, LIP), rng.uniform(0.5, 0.8) * S, 0.4))
blob_cloud('kfWaves', M['kfFoam'], WAVES, subdivisions=2)
MIST = []
for k in range(55):                                                    # the spray cloud at the foot, billowing up
    a = rng.uniform(0.0, 2 * math.pi)
    d = rng.uniform(0.0, 14.0)
    z = rng.uniform(0.0, 24.0) * (1.0 - 0.5 * d / 14.0)
    MIST.append((P(d * math.cos(a), edge_v(0.0) - 8.0 + 0.6 * d * math.sin(a), z), rng.uniform(3.5, 7.5) * S, 0.8))
blob_cloud('kfMist', M['kfMist'], MIST, subdivisions=3)
SPRAY = []
for k in range(40):                                                    # and the spray drifting up along the face beside it
    side_ = rng.choice((-1, 1))
    u = side_ * rng.uniform(RIVER_HW - 1.0, RIVER_HW + 7.0)
    z = rng.uniform(4.0, 36.0)
    SPRAY.append((P(u, wall_v(u) - rng.uniform(2.0, 5.0) - 0.1 * z, z), rng.uniform(3.0, 5.0) * S, 1.3))
blob_cloud('kfSpray', M['kfSpray'], SPRAY, subdivisions=3)
ROCKS = []
for k in range(30):                                                    # boulders round the pool, along the river below and in the river above
    a = rng.uniform(math.pi, 2 * math.pi)
    u, v = POOL[0] + (POOL[2] + rng.uniform(-1.0, 2.0)) * math.cos(a), POOL[1] + (POOL[2] + rng.uniform(-1.0, 2.0)) * math.sin(a)
    if plateau_d(u, v) > -1.0:
        continue
    r = rng.uniform(0.8, 1.8)
    ROCKS.append((P(u, v, max(height(u, v), 0.0) + r * 0.2), r * S, 0.7))
for k in range(40):
    v = rng.uniform(-60.0, POOL[1] - POOL[2])
    u = 4.0 * math.sin(v / 9.0) + rng.choice((-1, 1)) * rng.uniform(3.0, 10.0)
    if PL.r(*xy(u, v)) > PL.reach - 2.0:
        continue
    r = rng.uniform(0.6, 1.6)
    ROCKS.append((P(u, v, max(height(u, v), 0.0) + r * 0.2), r * S, 0.7))
blob_cloud('kfBoulders', M['kfBoulder'], ROCKS, subdivisions=2)
blob_cloud('kfRiverRocks', M['kfBoulder'], [(P(a + du * r, b + dv * r, LIP - 0.15 * r), k * r * S, 0.6) for a, b, r in RIVER_ROCKS
                                             for du, dv, k in ((0.0, 0.0, 1.0), (0.6, 0.3, 0.7), (-0.5, -0.4, 0.6))], subdivisions=3)


# ------------------------------------------------------------------ the rainforest, the ferns, the scrub, the tank bromeliads
CROWNS = ([], [], [], [])
TRUNK_SPECS = []
for gu in range(-12, 13):
    for gv in range(-12, 13):
        u, v = gu * 5.0 + rng.uniform(-1.8, 1.8), gv * 5.0 + rng.uniform(-1.8, 1.8)
        r = rng.uniform(3.0, 4.6)
        if PL.r(*xy(u, v)) > PL.reach - r - 1.0:
            continue
        pd = plateau_d(u, v)
        if pd > 0.0:                                                    # on the plateau: only the forest's edge, back from the river
            if pd < 18.0 or up_d(u, v) < 10.0:
                continue
            z0 = top_z(u, v)
            z = z0 + rng.uniform(6.0, 9.0)
        else:                                                           # on the gorge floor and its talus, clear of the cliff, the pool and the river
            if pd > -1.5 - 0.5 * r or down_d(u, v) < 1.0 + 0.6 * r or (abs(u) < 15.0 and v > -12.0):
                continue
            z0 = floor_z(u, v)
            z = z0 + rng.uniform(5.0, 8.0)
        CROWNS[rng.randrange(4)].append((P(u, v, z), r * S, 0.72))
        TRUNK_SPECS.append((u, v, z0 - 0.5, z - r * 0.5))
        for j in range(3):
            a = 2.1 * j + rng.uniform(0.0, 1.0)
            CROWNS[rng.randrange(4)].append((P(u + 0.55 * r * math.cos(a), v + 0.55 * r * math.sin(a), z - r * 0.55), r * 0.72 * S, 0.7))
for k, blobs in enumerate(CROWNS):
    blob_cloud(f'kfCrowns{k}', LEAVES[k], blobs, subdivisions=2)
TRUNKS = bmesh.new()
for u, v, z0, z1 in TRUNK_SPECS:
    ring0 = [TRUNKS.verts.new(P(u + 0.35 * math.cos(2 * math.pi * k / 6), v + 0.35 * math.sin(2 * math.pi * k / 6), z0)) for k in range(6)]
    ring1 = [TRUNKS.verts.new(P(u + 0.25 * math.cos(2 * math.pi * k / 6), v + 0.25 * math.sin(2 * math.pi * k / 6), z1)) for k in range(6)]
    for k in range(6):
        TRUNKS.faces.new((ring0[k], ring0[(k + 1) % 6], ring1[(k + 1) % 6], ring1[k]))
finish('kfTrunks', TRUNKS, M['kfBark'], smooth_sides=True)


def fern(bm, u, v, z, size, tr):
    """A fern: a rosette of fronds arching out from the ground."""
    for k in range(7):
        a = 2 * math.pi * k / 7 + tr.uniform(-0.25, 0.25)
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for i in range(7):
            t = i / 6
            c = Vector((u + ca * size * t, v + sa * size * t, z + size * (0.9 * t - 0.75 * t * t)))
            w = 0.3 * size * math.sin(math.pi * min(1.0, t * 1.1))
            pair = [bm.verts.new(P(c.x - sa * w, c.y + ca * w, c.z)), bm.verts.new(P(c.x + sa * w, c.y - ca * w, c.z))]
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair


ferns = bmesh.new()
placed = 0
tries = 0
while placed < 260 and tries < 30000:                                  # ferns filling the gorge floor between the forest and the water
    tries += 1
    u, v = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, 20.0)
    if plateau_d(u, v) > -1.2 or down_d(u, v) < 0.6 or PL.r(*xy(u, v)) > PL.reach - 1.5:
        continue
    fern(ferns, u, v, floor_z(u, v) - 0.1, rng.uniform(1.3, 2.2), rng)
    placed += 1
finish('kfFerns', ferns, M['kfFern'], smooth_sides=False)

SHRUBS = []
placed = 0
while placed < 70:
    u, v = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, 60.0)
    pd = plateau_d(u, v)
    if pd < 3.0 or up_d(u, v) < 4.0 or PL.r(*xy(u, v)) > PL.reach - 2.0 or (pd > 18.0 and up_d(u, v) > 10.0):
        continue
    r = rng.uniform(0.7, 1.4)
    SHRUBS.append((P(u, v, top_z(u, v) + r * 0.4), r * S, 0.7))
    placed += 1
for k in range(180):                                                   # and low shrubs among the ferns below
    u, v = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, 15.0)
    if plateau_d(u, v) > -1.5 or down_d(u, v) < 1.0 or PL.r(*xy(u, v)) > PL.reach - 1.8:
        continue
    r = rng.uniform(0.8, 1.5)
    SHRUBS.append((P(u, v, floor_z(u, v) + r * 0.4), r * S, 0.7))
blob_cloud('kfScrub', M['kfShrub'], SHRUBS, subdivisions=2)

VIEW = (27.0, wall_v(27.0) + 3.5)                                      # the viewpoint on the right-hand rim


def bromeliad(bm, u, v, h, tr):
    """A giant tank bromeliad: a tall rosette of stiff strap leaves, rising and curving out."""
    z = top_z(u, v) - 0.1
    for k in range(14):
        a = 2 * math.pi * k / 14 + tr.uniform(-0.15, 0.15)
        ca, sa = math.cos(a), math.sin(a)
        L = h * tr.uniform(0.75, 1.0)
        lean = tr.uniform(0.35, 0.7)
        prev = None
        for i in range(7):
            t = i / 6
            c = Vector((u + ca * (0.15 + lean * L * t * t), v + sa * (0.15 + lean * L * t * t), z + L * (t - 0.15 * t * t)))
            w = 0.16 * (1 - 0.8 * t)
            pair = [bm.verts.new(P(c.x - sa * w, c.y + ca * w, c.z)), bm.verts.new(P(c.x + sa * w, c.y - ca * w, c.z))]
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair


brom = bmesh.new()
placed = 0
while placed < 18:                                                     # clumps of them on the slabs, round the viewpoint most of all
    if placed < 6:
        u, v = VIEW[0] + rng.uniform(-6.0, 6.0), VIEW[1] + rng.uniform(1.5, 8.0)
    else:
        u, v = rng.uniform(-40.0, 40.0), rng.uniform(-10.0, 30.0)
    pd = plateau_d(u, v)
    if pd < 2.0 or up_d(u, v) < 3.0 or PL.r(*xy(u, v)) > PL.reach - 4.0 or math.hypot(u - VIEW[0], v - VIEW[1]) < 2.5:
        continue
    for j in range(rng.randint(3, 5)):
        bromeliad(brom, u + rng.uniform(-1.5, 1.5), v + rng.uniform(-1.5, 1.5), rng.uniform(1.8, 2.8), rng)
    placed += 1
finish('kfBromeliads', brom, M['kfBromeliad'], smooth_sides=False)

# ------------------------------------------------------------------ the visitors at the viewpoint
spots = [(VIEW[0] + du, VIEW[1] + dv) for du, dv in ((-1.5, -1.6), (0.0, -1.9), (1.4, -1.4), (0.6, 0.4), (-1.0, 1.0))]
K.people([(*xy(u, v), top_z(u, v)) for u, v in spots], PL.people_scale(), seed=5178)
render('kaieteur')
