# Milford Sound in the high-quality look (hq.py, parts.py), laid out in metres, after the toon: a cut
# stretch of the fiord some 250 m across, its walls drawn far lower than they are. The sound's dark,
# glassy water winds in from the front cut between rocky shores, and the walls rise sheer out of it into
# rounded, ice-smoothed ridges climbing toward the back, the far wall the higher: rainforest thick on
# their lower and middle slopes in smooth crowns of varied greens, bare ice-smoothed rock above in broad
# grey slabs, long dark rain streaks down its steep faces, seeps staining the gullies, paler polished
# patches and short lines of moss along the ledges. Mitre Peak rises straight from the water at the
# back, a steep pointed pyramid and the tallest thing on the tile, forested at its foot, its bare faces
# a cooler, darker grey than the wall behind and its ridges caught by the light. From a hanging valley's
# notch in the far wall a waterfall leaps clear of the rock, widening and fraying into strands as it
# drops, spray boiling up in a cloud and a ring of foam where it strikes the sound. A cruise boat heads
# up the sound, white over a dark hull, its wake spreading behind it; a group of kayaks paddles along the
# near shore.
# Run: blender -b --factory-startup -P milford-sound.py -- milford-sound-1024.png 1024 milford-sound.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.012, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(16729)


def streaked(name, base, vary, streak, along_z=25.0):
    """Rock or falling water: mottled, and streaked down its faces."""
    mat = material(name, base, 0.8, vary=vary, vary_scale=0.08 / S, bump=0.5, bump_scale=0.6 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (2.5 * S), 1.0 / (2.5 * S), 1.0 / (along_z * S))
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], stretch.inputs[0])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 4.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.5, (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.72, lin(streak)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(col.links[0].from_socket, mix.inputs[6])
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], col)
    return mat


def ice_rock():
    """The bare rock: ice-smoothed slabs, broad and grey, long rain streaks down the steep faces, dark seeps
    down the gullies, paler polished patches and short lines of moss on the ledges; Mitre Peak's own faces
    a cooler, darker grey, their ridges caught by the light (the seeps, the peak and its ridges are painted
    on the ground's points below)."""
    mat = material('msRock', '#6a6e68', 0.7, bump=0.15, bump_scale=0.08 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord').outputs['Object']

    def tex(across, down, detail):
        """Smooth noise, its features some `across` metres wide and `down` metres tall."""
        sc = n.new('ShaderNodeVectorMath')
        sc.operation = 'MULTIPLY'
        sc.inputs[1].default_value = (1.0 / (across * S), 1.0 / (across * S), 1.0 / (down * S))
        l.new(coord, sc.inputs[0])
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = 1.0
        t.inputs['Detail'].default_value = detail
        l.new(sc.outputs['Vector'], t.inputs['Vector'])
        return t.outputs['Fac']

    def step(fac, a, b, top=1.0):
        m = n.new('ShaderNodeMapRange')
        m.inputs['From Min'].default_value, m.inputs['From Max'].default_value = a, b
        m.inputs['To Max'].default_value = top
        l.new(fac, m.inputs['Value'])
        return m.outputs['Result']

    def times(a, b):
        m = n.new('ShaderNodeMath')
        m.operation = 'MULTIPLY'
        l.new(a, m.inputs[0])
        l.new(b, m.inputs[1])
        return m.outputs['Value']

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

    def ease(val, fac, b):
        m = n.new('ShaderNodeMix')
        m.data_type = 'FLOAT'
        l.new(fac, m.inputs[0])
        l.new(val, m.inputs[2])
        m.inputs[3].default_value = b
        return m.outputs[0]

    def falling(across, down, detail):
        """Noise drawn out down the fall lines (the ground's points carry how far across them each lies), its
        features some `across` metres wide and `down` metres tall."""
        a = n.new('ShaderNodeMath')
        a.operation = 'MULTIPLY'
        l.new(attr('across'), a.inputs[0])
        a.inputs[1].default_value = 1.0 / across
        h = n.new('ShaderNodeMath')
        h.operation = 'MULTIPLY'
        l.new(height.outputs['Z'], h.inputs[0])
        h.inputs[1].default_value = 1.0 / (down * S)
        v = n.new('ShaderNodeCombineXYZ')
        l.new(a.outputs[0], v.inputs['X'])
        l.new(h.outputs[0], v.inputs['Y'])
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = 1.0
        t.inputs['Detail'].default_value = detail
        l.new(v.outputs['Vector'], t.inputs['Vector'])
        return t.outputs['Fac']

    height = n.new('ShaderNodeSeparateXYZ')
    l.new(coord, height.inputs[0])
    normal = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], normal.inputs[0])
    steep = step(normal.outputs['Z'], 0.85, 0.5)
    slope = step(normal.outputs['Z'], 0.93, 0.6)
    stone = n.new('ShaderNodeRGB')
    stone.outputs[0].default_value = lin('#61655f')
    col = paint(stone.outputs[0], step(tex(35.0, 35.0, 1.0), 0.38, 0.62), '#757972')        # broad slabs of tone
    polish = step(tex(16.0, 16.0, 1.5), 0.55, 0.72, 0.8)
    col = paint(col, polish, '#858982')                                                         # paler polished patches
    streaks = times(times(step(falling(3.5, 70.0, 2.0), 0.56, 0.66, 0.8), step(tex(30.0, 30.0, 1.0), 0.4, 0.6)), slope)
    col = paint(col, streaks, '#464a45')                                                        # rain streaks down the faces
    wave = n.new('ShaderNodeTexWave')
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = 0.314 / (9.0 * S)
    wave.inputs['Distortion'].default_value = 6.0
    wave.inputs['Detail Scale'].default_value = 0.5
    l.new(coord, wave.inputs['Vector'])
    moss = times(times(step(wave.outputs['Fac'], 0.9, 0.97, 0.8), step(tex(6.0, 6.0, 1.0), 0.56, 0.62)), times(steep, step(attr('peak'), 1.0, 0.0)))
    col = paint(col, moss, '#5c6b44')                                                           # moss along the ledges, off the peak
    seep = times(attr('seep'), step(falling(1.6, 30.0, 2.0), 0.42, 0.58, 0.8))
    col = paint(col, seep, '#3a3e39')                                                           # seeps down the gullies
    col = paint(col, attr('peak'), '#c4ccd4', 'MULTIPLY')                                       # Mitre Peak cooler and darker
    col = paint(col, step(attr('ridge'), 0.0, 1.0, 0.65), '#b4b9b6')                           # the light along its ridges
    l.new(col, bsdf.inputs['Base Color'])
    rough = n.new('ShaderNodeValue')
    rough.outputs[0].default_value = 0.7
    l.new(ease(ease(rough.outputs[0], polish, 0.45), seep, 0.35), bsdf.inputs['Roughness'])
    return mat


M['msRock'] = ice_rock()
M['msCut'] = streaked('msCut', '#636862', '#585d57', '#7c807a')
M['msShore'] = material('msShore', '#4b4e4a', 0.5, vary='#555852', vary_scale=0.3 / S, bump=0.5, bump_scale=2.0 / S, coat=0.3)
M['msFloor'] = material('msFloor', '#2c4426', 0.9, vary='#36502c', vary_scale=0.1 / S)
M['msBed'] = material('msBed', '#1b2726', 0.9)
M['msWater'] = material('msWater', '#142628', 0.06, vary='#183033', vary_scale=0.02 / S, coat=0.5)
M['msForestA'] = material('msForestA', '#2c4a27', 0.9, vary='#35562d', vary_scale=0.1 / S, bump=0.4, bump_scale=1.0 / S)
M['msForestB'] = material('msForestB', '#3d5f2c', 0.9, vary='#486b33', vary_scale=0.1 / S, bump=0.4, bump_scale=1.0 / S)
M['msForestC'] = material('msForestC', '#4f6e36', 0.9, vary='#5c7a3c', vary_scale=0.1 / S, bump=0.4, bump_scale=1.0 / S)
M['msFall'] = streaked('msFall', '#f3f7f8', '#e6eef1', '#c9d7dd', 6.0)
M['msSpray'] = material('msSpray', '#eef3f4', 0.7)
M['msFoam'] = material('msFoam', '#e8eeee', 0.7)
M['msHullWhite'] = material('msHullWhite', '#f1f1ec', 0.5)
M['msHullDark'] = material('msHullDark', '#23324a', 0.5)
M['msWindow'] = material('msWindow', '#2a333c', 0.2, coat=0.4)
M['msFunnel'] = material('msFunnel', '#2b3038', 0.6)
M['msDeck'] = material('msDeck', '#c9c3b4', 0.8)
M['msKayakA'] = material('msKayakA', '#e8c21f', 0.5)
M['msKayakB'] = material('msKayakB', '#e07a1e', 0.5)
M['msKayakC'] = material('msKayakC', '#5fb04a', 0.5)

# ------------------------------------------------------------------ the fiord: a channel winding in from the front, walls rising either side
DX, DY = -0.62, 0.78                                              # the way the sound runs, from the front-right to the back-left
PX, PY = 0.78, 0.62                                               # across it, toward the far wall
BED = -6.0
FALL_S = -18.0                                                    # where along the far wall the waterfall's hanging valley comes out


def middle(s):
    """How far across the sound's middle line lies, s along it."""
    return -6.0 + 14.0 * math.sin(s / 45.0)


def frame(X, Y):
    """How far along the sound (X, Y) lies, and how far across from its middle toward the far wall."""
    s = X * DX + Y * DY
    return s, X * PX + Y * PY - middle(s)


def at(s, e):
    """The plan point s along the sound and e across from its middle."""
    return s * DX + (e + middle(s)) * PX, s * DY + (e + middle(s)) * PY


def half(s):
    """Half the sound's width, its shores ragged."""
    return 26.0 + 5.0 * math.sin(s / 30.0 + 1.0) + 3.0 * noise.noise((s / 9.0, 0.5, 1.0)) + 1.2 * noise.noise((s / 3.0, 0.5, 2.0))


MX, MY = at(58.0, half(58.0) + 20.0)                              # Mitre Peak's summit
CT, ST = math.cos(-0.1), math.sin(-0.1)                           # the way its faces are turned


def mitre_uv(X, Y):
    """(X, Y) from Mitre Peak's summit, across its two pairs of faces."""
    return CT * (X - MX) + ST * (Y - MY), CT * (Y - MY) - ST * (X - MX)


def mitre(X, Y):
    """Mitre Peak: a steep four-sided pyramid, sharp-ridged at its corners, rising straight from the far shore at the back."""
    u, v = mitre_uv(X, Y)
    d = 1.1 * (u ** 4 + v ** 4) ** 0.25
    return 74.0 * max(0.0, 1.0 - d / 40.0) ** 1.05


def walls(s, e, d):
    """The fiord's walls, d out from the shore."""
    far = 0.5 + 0.5 * math.tanh(e / 6.0)                           # 1 on the far side, 0 on the near
    crest = 14.0 + 16.0 * far + (8.0 + 18.0 * far) * sst(-120.0, 120.0, s) + 4.0 * noise.noise((s / 40.0, e / 40.0, 3.0))   # the near side low, the far rising toward the back
    lam = 15.0 - 10.0 * math.exp(-((s - FALL_S) / 14.0) ** 2) * far   # sheer under the hanging valley the fall leaps from
    wall = crest * (1.0 - math.exp(-d / lam)) * (1.0 - 0.22 * sst(45.0, 110.0, d))   # steep from the water, rounding over into a ridge
    gullies = 3.5 * noise.noise((s / 11.0, d / 40.0, 4.0)) * sst(2.0, 12.0, d)
    notch = 6.0 * math.exp(-((s - FALL_S) / 6.0) ** 2) * sst(14.0, 24.0, d) * far
    return wall + gullies - notch


def H(X, Y):
    s, e = frame(X, Y)
    d = abs(e) - half(s)                                           # how far from the shore (negative out on the water)
    if d < 0.0:
        return max(BED, 2.5 * d)
    return max(walls(s, e, d), mitre(X, Y))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def treeline(X, Y):
    return 33.0 + 6.0 * noise.noise((X / 25.0, Y / 25.0, 5.0))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    if Z < -0.5:
        return 2
    if Z < 2.5:
        return 3
    if mitre(X, Y) > 18.0 or Z > treeline(X, Y) or nz < 0.32:
        return 0
    return 1


def side(z, x, y):
    X, Y = plan_of(x, y)
    if H(X, Y) < 0.0:
        return 2
    return 4


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['msRock'], M['msFloor'], M['msBed'], M['msShore'], M['msCut']], pick,
                     rings=330, segs=1050, side=side, side_rows=12)
BEFORE = set(bpy.data.objects)


def paint_points():
    """On each of the ground's points: how deep a seep stains it (the gullies' troughs), how much it is Mitre
    Peak's own face, how near it lies to one of the peak's ridges, and how far across the fall lines it lies
    (for the streaks), for the rock's paint."""
    me = ground.data
    co = [0.0] * (3 * len(me.vertices))
    me.vertices.foreach_get('co', co)
    seep, peak, ridge, across = [], [], [], []
    for k in range(len(me.vertices)):
        X, Y = plan_of(co[3 * k], co[3 * k + 1])
        s, e = frame(X, Y)
        d = abs(e) - half(s)
        g = noise.noise((s / 11.0, d / 40.0, 4.0))
        seep.append(sst(-0.3, -0.45, g) * sst(3.0, 12.0, d))
        m = mitre(X, Y)
        own = sst(-1.0, 2.0, m - walls(s, e, d)) * sst(0.0, 2.0, d)
        u, v = mitre_uv(X, Y)
        peak.append(own)
        ridge.append(own * sst(1.1, 0.3, 0.7071 * abs(abs(u) - abs(v))) * sst(20.0, 40.0, m))
        across.append(s + own * (30.0 * math.atan2(X - MX, MY - Y) - s))     # down the walls s stays the same; down the peak, its bearing
    for name, vals in (('seep', seep), ('peak', peak), ('ridge', ridge), ('across', across)):
        me.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', vals)


paint_points()
K = Kit(PL)
K.clipped('water', [(PL.reach * math.cos(2 * math.pi * k / 160), PL.reach * math.sin(2 * math.pi * k / 160)) for k in range(160)], BED - 0.5, 0.0)


def limb(bm, p0, p1, r0, r1, segs=8):
    """A tapered round limb from p0 to p1, in metres."""
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


# ------------------------------------------------------------------ the rainforest on the walls' lower and middle slopes, following the ground
woods = ([], [], [])
tries = 0
while tries < 20000:
    tries += 1
    X, Y = rng.uniform(-125.0, 125.0), rng.uniform(-125.0, 125.0)
    r = rng.uniform(2.2, 4.2)
    z = H(X, Y)
    sa, ea = frame(X, Y)
    if PL.r(X, Y) < PL.reach - 1.2 * r - 0.3 and 2.5 < z < treeline(X, Y) - 1.0 and mitre(X, Y) < 14.0 and (abs(sa - FALL_S) > 10.0 + r or ea < 0.0):   # none hiding the fall
        gx, gy = H(X + 1.0, Y) - H(X - 1.0, Y), H(X, Y + 1.0) - H(X, Y - 1.0)
        if math.hypot(gx, gy) < 11.0 and noise.noise((X / 9.0, Y / 9.0, 6.0)) > -0.45:   # not on the sheerest rock
            woods[rng.randrange(3)].append((PL.p(X, Y, z + 0.45 * r), r * S, rng.uniform(0.7, 0.9)))
for name, mat, crowns in (('forestA', M['msForestA'], woods[0]), ('forestB', M['msForestB'], woods[1]), ('forestC', M['msForestC'], woods[2])):
    blob_cloud(name, mat, crowns, subdivisions=3)

# ------------------------------------------------------------------ the waterfall: leaping from the hanging valley's notch, fraying as it falls
LIP_E = half(FALL_S) + 12.0
LZ = H(*at(FALL_S, LIP_E)) + 1.0
fall = bmesh.new()


def strand(off, w0, w1, start, end, wob, seed):
    """One strand of the fall: a ribbon leaping out from the lip and dropping, off metres along the wall
    from its middle, w0 to w1 wide, from the fraction start to end of the drop, its edges ragged."""
    tr = random.Random(seed)
    prev = None
    rows = 30
    for k in range(rows + 1):
        t = start + (end - start) * k / rows
        drop = LZ * t
        out = 1.5 + 0.55 * drop
        w = (w0 + (w1 - w0) * t) * (1.0 + 0.25 * noise.noise((t * 6.0, seed, 0.3)))
        sway = off + wob * noise.noise((t * 3.0, seed, 0.7)) * t
        cx, cy = at(FALL_S + sway, LIP_E - out)
        z = LZ - drop
        cur = [fall.verts.new(PL.p(cx + DX * w * q, cy + DY * w * q, z + tr.uniform(-0.2, 0.2))) for q in (-0.5, 0.0, 0.5)]
        if prev:
            fall.faces.new((prev[0], prev[1], cur[1], cur[0]))
            fall.faces.new((prev[1], prev[2], cur[2], cur[1]))
        prev = cur


strand(0.0, 3.0, 8.0, 0.0, 1.0, 1.0, 1)                          # the main sheet
for k in range(9):                                                # strands fraying off it
    lean = rng.uniform(-1.0, 1.0)
    strand(lean * rng.uniform(2.0, 5.0), rng.uniform(0.4, 1.0), rng.uniform(0.6, 1.6), rng.uniform(0.1, 0.4), rng.uniform(0.75, 1.0), 2.0 * lean, 10 + k)
finish('waterfall', fall, M['msFall'], smooth_all=True)
SX, SY = at(FALL_S, LIP_E - 1.5 - 0.55 * LZ)                     # where it strikes the sound
spray, foam = [], []
for _ in range(40):
    a, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.0, 7.0)
    r = rng.uniform(2.0, 3.6) * (1.0 - 0.35 * d / 7.0)
    spray.append((PL.p(SX + d * math.cos(a), SY + d * math.sin(a), 0.4 * r + rng.uniform(0.0, 4.0) * (1.0 - d / 7.0)), r * S, 0.85))
for k in range(36):                                               # the ring of foam spreading round it
    a = 2 * math.pi * k / 36
    for d in (7.5, 10.0):
        x, y = SX + (d + rng.uniform(-1.0, 1.0)) * math.cos(a), SY + (d + rng.uniform(-1.0, 1.0)) * math.sin(a)
        if H(x, y) < -0.3:
            foam.append((PL.p(x, y, 0.03), rng.uniform(1.0, 1.8) * S, 0.15))
blob_cloud('spray', M['msSpray'], spray, subdivisions=3)
blob_cloud('foamRing', M['msFoam'], foam, subdivisions=2)

# ------------------------------------------------------------------ the cruise boat heading up the sound, its wake behind it
BX, BY = at(-30.0, -3.0)
BA = math.atan2(DY, DX) + 0.08
BC, BS = math.cos(BA), math.sin(BA)
BK = 0.65                                                         # a 30 m day boat


def turned(pts):
    return [(BX + BK * (u * BC - v * BS), BY + BK * (u * BS + v * BC)) for u, v in pts]


HULL = [(-22.0, -5.0), (12.0, -5.0), (19.0, -3.0), (23.0, 0.0), (19.0, 3.0), (12.0, 5.0), (-22.0, 5.0)]
K.solid('hullDark', turned(HULL), -1.0, BK * 1.2)
K.solid('hullWhite', turned([(u * 0.99, v * 1.01) for u, v in HULL]), BK * 1.2, BK * 3.6)
K.solid('deck', turned([(-21.0, -4.6), (11.0, -4.6), (17.0, -2.6), (20.0, 0.0), (17.0, 2.6), (11.0, 4.6), (-21.0, 4.6)]), BK * 3.6, BK * 3.75)
K.solid('hullWhite', turned([(-17.0, -4.0), (8.0, -4.0), (11.0, -2.0), (11.0, 2.0), (8.0, 4.0), (-17.0, 4.0)]), BK * 3.75, BK * 6.3)
K.solid('window', turned([(-16.8, -4.08), (8.1, -4.08), (11.08, -2.0), (11.08, 2.0), (8.1, 4.08), (-16.8, 4.08)]), BK * 4.6, BK * 5.6)
K.solid('hullWhite', turned([(-12.0, -3.4), (4.0, -3.4), (6.5, -1.5), (6.5, 1.5), (4.0, 3.4), (-12.0, 3.4)]), BK * 6.3, BK * 8.6)
K.solid('window', turned([(-11.8, -3.48), (4.1, -3.48), (6.58, -1.5), (6.58, 1.5), (4.1, 3.48), (-11.8, 3.48)]), BK * 7.0, BK * 7.9)
K.solid('hullWhite', turned([(-1.0, -2.2), (4.5, -2.2), (5.5, 0.0), (4.5, 2.2), (-1.0, 2.2)]), BK * 8.6, BK * 10.4)          # the wheelhouse
K.solid('window', turned([(4.6, -2.0), (5.6, 0.0), (4.6, 2.0), (4.3, 2.0), (5.2, 0.0), (4.3, -2.0)]), BK * 9.2, BK * 10.1)
K.solid('funnel', turned([(-8.0, -1.4), (-5.0, -1.4), (-4.5, 0.0), (-5.0, 1.4), (-8.0, 1.4)]), BK * 8.6, BK * 12.0)
wake = []
for k in range(80):                                               # the churned water astern, fading, and the wake's two arms spreading
    t = k / 80
    u = -22.0 - 90.0 * t
    for v, r, keep in ((rng.uniform(-1.5, 1.5) * (1.0 + 2.0 * t), 4.2 - 3.0 * t, 1.0 - 0.7 * t), (-4.5 + 0.354 * (u + 22.0), 2.4 - 1.4 * t, 1.0 - 0.6 * t),
                       (4.5 - 0.354 * (u + 22.0), 2.4 - 1.4 * t, 1.0 - 0.6 * t)):
        x, y = BX + BK * (u * BC - v * BS) + rng.uniform(-0.8, 0.8), BY + BK * (u * BS + v * BC) + rng.uniform(-0.8, 0.8)
        if rng.random() < keep and PL.r(x, y) < PL.reach - 3.0 and H(x, y) < -1.0:
            wake.append((PL.p(x, y, 0.04), BK * r * S, 0.15))
for k in range(16):                                               # the bow wave
    t = k / 16
    for v in (-1.0, 1.0):
        u, w = 22.0 - 14.0 * t, v * (2.5 + 6.0 * t)
        wake.append((PL.p(BX + BK * (u * BC - w * BS), BY + BK * (u * BS + w * BC), 0.04), BK * (2.0 - 0.8 * t) * S, 0.2))
blob_cloud('wake', M['msFoam'], wake, subdivisions=2)

# ------------------------------------------------------------------ kayaks along the near shore
KAYAK = [(-2.8, 0.0), (-1.7, -0.36), (0.0, -0.42), (1.7, -0.36), (2.8, 0.0), (1.7, 0.36), (0.0, 0.42), (-1.7, 0.36)]
for s0, e0, role in ((-5.0, -20.0, 'kayakA'), (-0.5, -21.5, 'kayakB'), (3.5, -19.0, 'kayakC'), (8.0, -21.0, 'kayakA'), (-9.0, -18.5, 'kayakB')):
    x, y = at(s0, e0)
    a = math.atan2(DY, DX) + rng.uniform(-0.25, 0.25)
    K.solid(role, [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in KAYAK], -0.1, 0.4)

K.build({'water': M['msWater'], 'hullDark': M['msHullDark'], 'hullWhite': M['msHullWhite'], 'deck': M['msDeck'], 'window': M['msWindow'],
         'funnel': M['msFunnel'], 'kayakA': M['msKayakA'], 'kayakB': M['msKayakB'], 'kayakC': M['msKayakC']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('milford-sound')
