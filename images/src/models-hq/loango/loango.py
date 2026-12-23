# Loango National Park in the high-quality look (hq.py, parts.py), laid out in metres, after the toon:
# Gabon's wild Atlantic shore, where the rainforest runs down to the beach. In front the grey-green
# Atlantic rolling in, two lines of breakers in 3D foam; a hippo wading out of the surf and two more
# swimming in it, the park's surfing hippos. On the long golden-white beach a forest elephant cow
# walking along the sand with her calf following, a bull stepping out of the forest behind them, their
# tusks thin and straight down as forest elephants' are; bleached driftwood logs washed up on the upper
# beach. Behind, the forest wall: canopy trees in rounded clumps of every green, a few emergents above
# them, oil palms and thicket along its edge. To the right a tea-dark creek winds out of the lagoon
# across the beach to the sea; beyond it a little savanna of golden grass where two red forest buffalo
# graze, and the lagoon itself at the back, fringed with reeds, running on beyond the tile's edge. The
# animals are drawn about one and a half times life size so they read; the trees at a fraction of their
# height. The sea is cut clean at the tile's edge, its surface level to the rim over a matte section.
# Run: blender -b --factory-startup -P loango.py -- loango-1024.png 1024 loango.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise
import numpy as np

setup(base=False)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(6119)
R_EDGE = 1.495                                                    # the water's section at the tile's edge (units)
BED = -0.95                                                       # the sea's floor at its deepest (m), above the wood


# ------------------------------------------------------------------ materials
def water():
    """The Atlantic: clear at the surface, grey-green with depth; shadows pass through it."""
    mat = material('loWater', '#cfe6dc', 0.08, bump=0.1, bump_scale=0.6 / S, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#3a958c')
    vol.inputs['Density'].default_value = 15.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The sea in section at the tile's edge: matte, darkening with depth; no shadow cast."""
    mat = material('loWaterCut', '#24605e', 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#173f40')
    ramp.color_ramp.elements[1].color = lin('#2a6c68')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#173f40')
    face = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'], face.inputs[0])
    l.new(bsdf.outputs[0], face.inputs[1])
    l.new(beyond.outputs[0], face.inputs[2])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(face.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def seabed():
    """Sand under the water, rippled, greying as it deepens."""
    mat = material('loBed', '#ddd2b2', 0.9)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord, sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#9aa596')
    ramp.color_ramp.elements[1].color = lin('#ddd2b2')
    ramp.color_ramp.elements[1].position = 0.8
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    wave = n.new('ShaderNodeTexWave')
    wave.inputs['Scale'].default_value = 1.0 / (1.1 * S)
    wave.inputs['Distortion'].default_value = 4.0
    wave.inputs['Detail Scale'].default_value = 1.5
    l.new(coord, wave.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def foam():
    """Whitewater: bright where it heaps up, its thin films a little grey-green with the water under them."""
    mat = material('loFoam', '#f4f7f4', 0.6, bump=0.35, bump_scale=1.0 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + 0.04 * S
    span.inputs['From Max'].default_value = G + 0.25 * S
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#c2d8d0')
    ramp.color_ramp.elements[1].color = lin('#f6f9f6')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


def leafy(name, colour, vary):
    """A canopy green, a little light through it so no black hollows show under the crowns."""
    mat = material(name, colour, 0.9, vary=vary, vary_scale=0.8 / S, bump=0.25, bump_scale=1.5 / S)
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = 0.25
    return mat


M['loWater'] = water()
M['loWaterCut'] = water_cut()
M['loBed'] = seabed()
M['loFoam'] = foam()
M['loSand'] = material('loSand', '#efe2c0', 0.9, vary='#e6d6b0', vary_scale=0.5 / S, bump=0.2, bump_scale=2.0 / S)
M['loWet'] = material('loWet', '#cdbb94', 0.55, vary='#c4b08a', vary_scale=0.4 / S, coat=0.2)
M['loFloor'] = material('loFloor', '#4f5a2a', 0.95, vary='#5d5a30', vary_scale=0.6 / S)
M['loGrass'] = material('loGrass', '#a3a64a', 0.95, vary='#b3ad58', vary_scale=0.9 / S, bump=0.3, bump_scale=3.0 / S)
M['loMud'] = material('loMud', '#806c48', 0.9, vary='#8c7850', vary_scale=0.5 / S)
M['loEle'] = material('loEle', '#8c857e', 0.85, vary='#7d7770', vary_scale=0.25 / S, bump=0.5, bump_scale=6.0 / S)
M['loIvory'] = material('loIvory', '#efe6cf', 0.5)
M['loHippo'] = material('loHippo', '#655657', 0.45, vary='#6f5f5d', vary_scale=0.3 / S, coat=0.3)
M['loMuzzle'] = material('loMuzzle', '#a98a80', 0.5)
M['loBuff'] = material('loBuff', '#9c5532', 0.85, vary='#8b4a2b', vary_scale=0.3 / S)
M['loHorn'] = material('loHorn', '#3e3934', 0.6)
M['loTuft'] = material('loTuft', '#e3d6b8', 0.9)
M['loDrift'] = material('loDrift', '#cdc5b6', 0.9, vary='#bcb3a3', vary_scale=0.2 / S, bump=0.5, bump_scale=8.0 / S)
M['loBark'] = material('loBark', '#8c8272', 0.85, vary='#776d5f', vary_scale=0.3 / S, emission=('#8c8272', 0.15))
M['loPalmTrunk'] = material('loPalmTrunk', '#7c6a4e', 0.9, bump=0.5, bump_scale=6.0 / S)
M['loFrond'] = material('loFrond', '#4f7d2c', 0.75, vary='#5b8a33', vary_scale=0.5 / S, emission=('#4f7d2c', 0.2))
M['loShrub'] = leafy('loShrub', '#3f6a2c', '#4a7634')
M['loReed'] = material('loReed', '#86a03e', 0.8, vary='#9aa94a', vary_scale=0.4 / S, emission=('#86a03e', 0.15))
M['loTussock'] = material('loTussock', '#b9ad5a', 0.9, vary='#a9a24e', vary_scale=0.4 / S)
CANOPY = [leafy('loLeafDark', '#2f5b2b', '#366431'), leafy('loLeaf', '#43722f', '#4c7c35'), leafy('loLeafLight', '#5c8834', '#669239'),
          leafy('loLeafBlue', '#335f47', '#3b6a50'), leafy('loLeafBronze', '#6f723a', '#7a7b40')]


# ------------------------------------------------------------------ the plan: the shore, the forest's edge, the creek and the lagoon
def shore(X):
    """Where the water's edge runs, y at x."""
    return -9.6 + 0.0095 * X * X + 0.6 * noise.noise((X / 9.0, 0.5, 1.0))


def edge_e(X):
    """How far back from the water the forest begins."""
    return 9.2 + 1.4 * noise.noise((X / 6.5, 0.5, 2.0))


def catmull(pts, n=24):
    P = [np.array(p) for p in [pts[0]] + pts + [pts[-1]]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in range(n):
            t = s / n
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


CREEK = catmull([(8.6, -16.0), (8.9, -9.5), (11.3, -6.2), (9.5, -2.6), (12.4, 0.8), (10.8, 4.2), (13.4, 7.2), (14.8, 11.0)])
seg = np.hypot(*np.diff(CREEK, axis=0).T)
CUM = np.concatenate(([0.0], np.cumsum(seg))) / seg.sum()
GX0, GY0, GD = 3.0, -18.0, 0.1
GXS, GYS = np.arange(GX0, 20.01, GD), np.arange(GY0, 14.01, GD)
XX, YY = np.meshgrid(GXS, GYS)
best = np.full(XX.shape, 1e9)
tpar = np.zeros(XX.shape)
for (cx, cy), t in zip(CREEK, CUM):
    d2 = (XX - cx) ** 2 + (YY - cy) ** 2
    m = d2 < best
    best[m] = d2[m]
    tpar[m] = t
CD = np.sqrt(best)


def grid(g, X, Y, out):
    fx, fy = (X - GX0) / GD, (Y - GY0) / GD
    if fx < 0 or fy < 0 or fx >= g.shape[1] - 1 or fy >= g.shape[0] - 1:
        return out
    i, j = int(fx), int(fy)
    u, v = fx - i, fy - j
    return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v


def creek(X, Y):
    """How much the creek's channel is here: 1 in its middle, 0 on dry land; its width wanders."""
    d = grid(CD, X, Y, 99.0)
    if d > 5.0:
        return 0.0
    t = grid(tpar, X, Y, 0.0)
    w = (0.75 + 1.15 * (1.0 - t) ** 1.6) * (1.0 + 0.3 * noise.noise((t * 9.0, 0.5, 4.0)))
    return sst(1.3, 0.55, d / w)


LC, LA = (16.8, 14.2), math.radians(35.0)


def lagoon(X, Y):
    """Above 0 in the lagoon, which runs on beyond the tile's edge at the back right."""
    u = (X - LC[0]) * math.cos(LA) + (Y - LC[1]) * math.sin(LA)
    v = -(X - LC[0]) * math.sin(LA) + (Y - LC[1]) * math.cos(LA)
    return 1.0 - math.hypot(u / 9.5, v / 5.6) + 0.16 * noise.noise((X / 4.0, Y / 4.0, 5.0))


def savanna(X, Y):
    """The open grass right of the creek."""
    return X > 11.2 + 1.3 * noise.noise((Y / 5.0, 0.5, 6.0))


def H(X, Y):
    e = Y - shore(X)
    if e < 0.0:
        h = max(BED, 0.18 * e - 0.01 * e * e)
    else:
        fe = edge_e(X)
        h = 0.85 * (1.0 - math.exp(-e / 4.5)) + 0.4 * sst(fe - 1.0, fe + 3.0, e) + 0.22 * noise.noise((X / 4.0, Y / 4.0, 7.0)) * sst(fe - 1.0, fe + 3.0, e)
    c = creek(X, Y)
    if c > 0.0:
        h = min(h, h + (-0.5 - h) * c)
    L = sst(-0.1, 0.3, lagoon(X, Y))
    if L > 0.0:
        h = min(h, h + (-0.45 - h) * L)
    return h


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    Z = z / S
    e = Y - shore(X)
    wet = creek(X, Y) > 0.12 or lagoon(X, Y) > -0.12
    if Z < -0.04:
        return 5 if (wet and e > -0.5) else 0
    if e < 1.4 or (wet and Z < 0.3 and e < edge_e(X) + 1.0):
        return 2
    if e < edge_e(X):
        return 1
    if lagoon(X, Y) > -0.25:
        return 7 if Z < 0.12 else 4
    return 4 if savanna(X, Y) else 3


ground = ground_tile(lambda x, y: H(x / S, y / S) * S,
                     [M['loBed'], M['loSand'], M['loWet'], M['loFloor'], M['loGrass'], M['loMud'], M['loWaterCut'], M['loMud']],
                     pick, rings=260, segs=820, side_as={0: 6, 5: 6})                # under water the edge wears the water's colour
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sea():
    """The water: its surface level right to the tile's edge (the sea, the creek and the lagoon), and
    there its section down to the bottom, a crisp square corner between the two."""
    NS = 720
    Rm = R_EDGE / S
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(rr * math.cos(2 * math.pi * k / NS), rr * math.sin(2 * math.pi * k / NS), 0.0)) for k in range(NS)]
             for rr in (Rm * 0.25, Rm * 0.5, Rm * 0.75, Rm)]
    centre = bm.verts.new(PL.p(0.0, 0.0, 0.0))
    for k in range(NS):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % NS]))
    for a, b in zip(rings, rings[1:]):
        for k in range(NS):
            bm.faces.new((a[k], b[k], b[(k + 1) % NS], a[(k + 1) % NS]))
    foot = [bm.verts.new(PL.p(Rm * math.cos(2 * math.pi * k / NS), Rm * math.sin(2 * math.pi * k / NS), BED - 0.1)) for k in range(NS)]
    for k in range(NS):
        bm.faces.new((rings[-1][k], foot[k], foot[(k + 1) % NS], rings[-1][(k + 1) % NS])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('sea', bm, [M['loWater'], M['loWaterCut']], smooth=False)


sea()


# ------------------------------------------------------------------ shared shapes
def frame(x0, y0, h):
    """Points given in an animal's own frame (forward, left, up) placed at (x0, y0) facing h."""
    c, s_ = math.cos(h), math.sin(h)
    return lambda f, l, z: PL.p(x0 + c * f - s_ * l, y0 + s_ * f + c * l, z)


def limb(name, mat, pts, radii, segs=12):
    """A round limb through pts (world points), its radius running through radii (m)."""
    rings = []
    for k, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(len(pts) - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
        side_ = d.cross(Vector((0.0, 0.0, 1.0)))
        if side_.length < 1e-4:
            side_ = Vector((1.0, 0.0, 0.0))
        side_.normalize()
        up = side_.cross(d).normalized()
        rings.append([p + (side_ * math.cos(2 * math.pi * j / segs) + up * math.sin(2 * math.pi * j / segs)) * r * S for j in range(segs)])
    return loft(name, mat, rings)


def body(name, mat, at, secs, sc, n=20):
    """A body lofted through (forward, half-width, half-height, centre height) sections."""
    return loft(name, mat, [[at(sc * f, sc * w * math.cos(2 * math.pi * j / n), sc * (c + hh * math.sin(2 * math.pi * j / n))) for j in range(n)]
                            for f, w, hh, c in secs])


# ------------------------------------------------------------------ the elephants
def elephant(name, x, y, h, sc, stride, trunk):
    """A forest elephant at (x, y) facing h, sc times life size: its rounded back, domed head, round
    ears, thin tusks pointing down; mid-stride, its trunk hanging or swinging forward."""
    zb = H(x, y) - 0.05
    at = frame(x, y, h)
    up = lambda f, l, z: at(f, l, zb + z)
    body(name + 'Body', M['loEle'], up, ((-1.62, 0.25, 0.32, 1.95), (-1.5, 0.72, 0.8, 1.95), (-1.0, 0.95, 0.98, 1.98), (-0.25, 1.0, 1.04, 2.02),
                                         (0.5, 0.97, 1.02, 2.08), (1.1, 0.84, 0.93, 2.15), (1.48, 0.6, 0.72, 2.25), (1.66, 0.25, 0.36, 2.3)), sc)
    blob_cloud(name + 'Head', M['loEle'], [(up(sc * 1.95, 0.0, sc * 2.45), 0.7 * sc * S, 1.08), (up(sc * 2.15, 0.0, sc * 2.78), 0.5 * sc * S, 0.9),
                                            (up(sc * 2.35, 0.0, sc * 2.1), 0.42 * sc * S, 1.15)], subdivisions=3)
    for s in (-1.0, 1.0):
        ea = h - s * 0.4                                          # the round ears, held a little out from the head
        nx, ny = -math.sin(ea) * s, math.cos(ea) * s
        ex, ey = x + math.cos(h) * sc * 1.72 - math.sin(h) * s * sc * 0.6, y + math.sin(h) * sc * 1.72 + math.cos(h) * s * sc * 0.6
        prof = [(s * sc * (0.3 + 0.58 * math.cos(2 * math.pi * k / 18) - 0.12 * max(0.0, -math.sin(2 * math.pi * k / 18))),
                 zb + sc * (2.42 + 0.62 * math.sin(2 * math.pi * k / 18))) for k in range(18)]
        K.relief('ele', ex, ey, nx, ny, -0.06 * sc, 0.06 * sc, prof)
        limb(f'{name}Tusk{s}', M['loIvory'], [up(sc * 2.38, s * sc * 0.24, sc * 2.0), up(sc * 2.62, s * sc * 0.27, sc * 1.45),
                                              up(sc * 2.82, s * sc * 0.26, sc * 1.02)], [0.075 * sc, 0.06 * sc, 0.025 * sc], segs=8)
        for k, fl in enumerate((1.05, -1.05)):                    # the legs, one pair forward and one back, as in a walk
            swing = stride * (1.0 if (k == 0) == (s > 0) else -1.0)
            limb(f'{name}Leg{s}{k}', M['loEle'], [up(sc * (fl + swing), s * sc * 0.5, -0.1), up(sc * (fl + swing), s * sc * 0.5, sc * 0.12),
                                                   up(sc * (fl + 0.4 * swing), s * sc * 0.5, sc * 0.95), up(sc * fl, s * sc * 0.48, sc * 1.85)],
                 [0.42 * sc, 0.38 * sc, 0.33 * sc, 0.38 * sc])
    if trunk == 'swing':
        tp = ((2.5, 2.2), (2.85, 1.6), (3.1, 1.0), (3.35, 0.62), (3.55, 0.6))
    else:
        tp = ((2.5, 2.2), (2.75, 1.55), (2.85, 0.9), (2.82, 0.42), (2.95, 0.28))
    limb(name + 'Trunk', M['loEle'], [up(sc * f, 0.0, sc * z) for f, z in tp], [sc * r for r in (0.32, 0.24, 0.18, 0.13, 0.1)])
    limb(name + 'Tail', M['loEle'], [up(sc * -1.6, 0.0, sc * 2.3), up(sc * -1.78, 0.0, sc * 1.7), up(sc * -1.8, 0.0, sc * 1.2)],
         [0.06 * sc, 0.05 * sc, 0.06 * sc], segs=8)


ELEPHANTS = ((-4.2, shore(-4.2) + 4.6, 0.05, 1.45, 0.28, 'hang'), (-10.0, shore(-10.0) + 3.4, 0.12, 0.8, -0.25, 'swing'),
             (-12.6, shore(-12.6) + 8.4, -0.55, 1.55, 0.2, 'swing'))
for k, (x, y, h, sc, stride, trunk) in enumerate(ELEPHANTS):
    elephant(f'ele{k}', x, y, h, sc, stride, trunk)


# ------------------------------------------------------------------ the hippos: one wading out of the surf, two swimming in it
def hippo(name, x, y, h, sc, zb):
    """A hippo: its barrel body, its great head with the broad muzzle, the small ears and eyes on top."""
    at = frame(x, y, h)
    up = lambda f, l, z: at(f, l, zb + z)
    body(name + 'Body', M['loHippo'], up, ((-1.65, 0.3, 0.32, 1.0), (-1.45, 0.72, 0.66, 1.02), (-0.9, 0.95, 0.82, 1.06), (-0.1, 1.0, 0.86, 1.08),
                                           (0.7, 0.94, 0.8, 1.12), (1.25, 0.72, 0.66, 1.18), (1.6, 0.52, 0.52, 1.24)), sc)
    body(name + 'Head', M['loHippo'], up, ((1.5, 0.52, 0.5, 1.25), (1.9, 0.5, 0.45, 1.3), (2.2, 0.44, 0.37, 1.2), (2.45, 0.54, 0.4, 1.05),
                                           (2.7, 0.5, 0.33, 1.0), (2.82, 0.3, 0.2, 1.0)), sc)
    bumps = []
    for s in (-1.0, 1.0):
        bumps += [(up(sc * 1.72, s * sc * 0.3, sc * 1.72), 0.1 * sc * S, 1.3), (up(sc * 1.98, s * sc * 0.3, sc * 1.62), 0.12 * sc * S, 0.9),
                  (up(sc * 2.66, s * sc * 0.17, sc * 1.33), 0.09 * sc * S, 0.8)]
    blob_cloud(name + 'Bumps', M['loHippo'], bumps, subdivisions=2)
    blob_cloud(name + 'Muzzle', M['loMuzzle'], [(up(sc * 2.55, 0.0, sc * 0.82), 0.42 * sc * S, 0.45)], subdivisions=2)
    for s in (-1.0, 1.0):
        for fl in (0.9, -0.95):
            limb(f'{name}Leg{s}{fl}', M['loHippo'], [up(sc * fl, s * sc * 0.55, -0.6), up(sc * fl, s * sc * 0.55, sc * 0.9)], [0.3 * sc, 0.34 * sc])


HIPPOS = ((3.2, shore(3.2) - 0.9, 2.45, 1.3, -0.25), (6.8, shore(6.8) - 4.3, 2.95, 1.25, -1.6), (-1.6, shore(-1.6) - 4.9, 0.4, 1.15, -1.65))
for k, (x, y, h, sc, zb) in enumerate(HIPPOS):
    hippo(f'hippo{k}', x, y, h, sc, zb)


# ------------------------------------------------------------------ the forest buffalo on the savanna
def buffalo(name, x, y, h, sc, graze):
    """A forest buffalo, red-brown: its body, its head down to the grass or raised, horns sweeping back,
    the pale tufts on its ears."""
    zb = H(x, y) - 0.05
    at = frame(x, y, h)
    up = lambda f, l, z: at(f, l, zb + z)
    body(name + 'Body', M['loBuff'], up, ((-0.95, 0.12, 0.16, 1.05), (-0.85, 0.3, 0.36, 1.05), (-0.4, 0.4, 0.44, 1.06), (0.2, 0.42, 0.48, 1.1),
                                          (0.6, 0.38, 0.46, 1.16), (0.85, 0.26, 0.33, 1.16)), sc)
    hz = 0.38 if graze else 1.05
    body(name + 'Neck', M['loBuff'], up, ((0.8, 0.26, 0.32, 1.16), (1.02, 0.2, 0.25, 0.5 * (1.16 + hz) + 0.1), (1.2, 0.16, 0.19, hz + 0.08),
                                          (1.36, 0.13, 0.14, hz - 0.04), (1.46, 0.09, 0.09, hz - 0.12)), sc, n=14)
    for s in (-1.0, 1.0):
        limb(f'{name}Horn{s}', M['loHorn'], [up(sc * 1.16, s * sc * 0.08, sc * (hz + 0.2)), up(sc * 1.1, s * sc * 0.24, sc * (hz + 0.28)),
                                             up(sc * 0.98, s * sc * 0.32, sc * (hz + 0.36))], [0.06 * sc, 0.045 * sc, 0.02 * sc], segs=8)
        blob_cloud(f'{name}Ear{s}', M['loTuft'], [(up(sc * 1.08, s * sc * 0.3, sc * (hz + 0.12)), 0.1 * sc * S, 0.8)], subdivisions=2)
        for fl in (0.55, -0.65):
            limb(f'{name}Leg{s}{fl}', M['loBuff'], [up(sc * fl, s * sc * 0.2, -0.1), up(sc * fl, s * sc * 0.21, sc * 1.0)], [0.08 * sc, 0.12 * sc], segs=8)
    limb(name + 'Tail', M['loBuff'], [up(sc * -0.92, 0.0, sc * 1.15), up(sc * -1.0, 0.0, sc * 0.8), up(sc * -1.0, 0.0, sc * 0.5)],
         [0.04 * sc, 0.03 * sc, 0.05 * sc], segs=6)


BUFFALO = ((14.6, 2.6, 2.2, 1.5, True), (16.4, 0.2, 2.9, 1.45, False))
for k, (x, y, h, sc, graze) in enumerate(BUFFALO):
    buffalo(f'buffalo{k}', x, y, h, sc, graze)


# ------------------------------------------------------------------ the surf: two lines of breakers rolling in, the swash at the sand
def sheet(name, mat, line, d0, d1, height, cover):
    """A sheet of foam lying along `line` (y at x), d metres shoreward of it: `cover` above 0 where it
    lies, torn into holes where it isn't; its height thinning to nothing at every edge."""
    xs = [-20.0 + 0.15 * i for i in range(268)]
    ds = [d0 + 0.12 * j for j in range(round((d1 - d0) / 0.12) + 1)]
    cov = {(i, j): cover(X, d) for i, X in enumerate(xs) for j, d in enumerate(ds)}
    bm = bmesh.new()
    verts = {}

    def vert(q):
        if q not in verts:
            X, d = xs[q[0]], ds[q[1]]
            verts[q] = bm.verts.new(PL.p(X, line(X) + d, 0.03 + height(X, d) * sst(0.0, 0.35, cov[q])))
        return verts[q]
    for i in range(len(xs) - 1):
        for j in range(len(ds) - 1):
            quad = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if sum(cov[q] for q in quad) > 0.0:
                bm.faces.new([vert(q) for q in quad])
    finish(name, bm, mat, smooth_all=True)


def clear_of_hippos(X, Y):
    return min(math.hypot(X - hx, Y - hy) for hx, hy, _, _, _ in HIPPOS) - 2.4


def breaker(k, back, lip_h):
    line = lambda X: shore(X) - back + 0.5 * noise.noise((X / 6.0, 0.5, 30.0 + k))
    broken = lambda X: sst(-0.3, 0.2, noise.noise((X / 6.5, 0.5, 40.0 + k)))

    def height(X, d):
        w = 0.5 if d < 0.0 else 0.85                              # the lip's seaward face steeper than its back
        lip = (lip_h + 0.15 * noise.noise((X / 3.0, 0.5, 41.0 + k))) * broken(X) * math.exp(-(d / w) ** 2)
        heap = 0.18 * math.exp(-max(d, 0.0) / 2.0) * (1.0 + 0.5 * noise.noise((X / 1.6, d / 1.6, 42.0 + k))) * sst(-0.3, 0.6, d)
        return lip + heap

    def cover(X, d):
        lace = 0.1 - 0.4 * max(d, 0.0) + 1.1 * noise.noise((X / 3.2, d / 1.0, 43.0 + k)) + 0.45 * noise.noise((X / 1.1, d / 0.5, 44.0 + k)) \
            + 1.2 * broken(X) * math.exp(-(d / 0.7) ** 2)
        front = 3.0 * (d + 0.6 - 0.9 * (1.0 - broken(X)))
        Y = line(X) + d
        rim = (PL.reach - 1.2 - PL.r(X, Y)) / 1.0
        return min(lace, front, rim, clear_of_hippos(X, Y))
    sheet(f'surf{k}', M['loFoam'], line, -1.0, min(back - 0.6, 2.6), height, cover)


breaker(0, 2.4, 0.42)
breaker(1, 6.2, 0.55)


def lap_height(X, d):
    return 0.07 * math.exp(-((d + 0.35) / 0.45) ** 2)


def lap_cover(X, d):
    band = 0.55 - abs(d + 0.4) / 0.55 + 0.35 * noise.noise((X / 4.0, 0.5, 10.0))
    rim = (PL.reach - 1.5 - PL.r(X, shore(X) + d)) / 1.0
    return min(band, rim, abs(X - 9.0) - 2.6, clear_of_hippos(X, shore(X) + d) + 1.0)


sheet('lap', M['loFoam'], shore, -1.6, 0.4, lap_height, lap_cover)
collars = []
for k, (hx, hy, h, sc, zb) in enumerate(HIPPOS):                  # foam swirling round each hippo
    for j in range(16):
        a = 2 * math.pi * j / 16 + rng.uniform(-0.15, 0.15)
        rx, ry = 2.0 * sc, 1.25 * sc
        fx, fy = 0.4 * sc * math.cos(h), 0.4 * sc * math.sin(h)
        u, v = rx * math.cos(a), ry * math.sin(a)
        collars.append((PL.p(hx + fx + u * math.cos(h) - v * math.sin(h), hy + fy + u * math.sin(h) + v * math.cos(h), 0.02),
                        rng.uniform(0.3, 0.5) * S, 0.35))
blob_cloud('collars', M['loFoam'], collars, subdivisions=2)


# ------------------------------------------------------------------ driftwood washed up on the upper beach
for k, (X, e, a, length, r) in enumerate(((3.6, 7.6, 0.28, 6.0, 0.32), (-16.2, 6.8, 0.75, 4.6, 0.26), (7.0, 5.2, -0.5, 3.6, 0.22))):
    Y = shore(X) + e
    ca, sa = math.cos(a), math.sin(a)
    pts, radii = [], []
    for t in (-0.5, -0.25, 0.0, 0.25, 0.5):
        px, py = X + ca * length * t, Y + sa * length * t
        pts.append(PL.p(px, py, H(px, py) + r * 0.6))
        radii.append(r * (1.0 - 0.35 * (t + 0.5)))
    limb(f'drift{k}', M['loDrift'], pts, radii, segs=10)
    rx, ry = X - ca * length * 0.5, Y - sa * length * 0.5         # its root plate, roots splayed
    for j in range(7):
        b = 2 * math.pi * j / 7 + 0.3
        lx, lz = math.cos(b), math.sin(b)
        tip = (rx - ca * 0.4 - sa * lx * 1.3 * r / 0.3, ry - sa * 0.4 + ca * lx * 1.3 * r / 0.3)
        z0 = H(rx, ry) + r * 0.6
        limb(f'drift{k}Root{j}', M['loDrift'], [PL.p(rx, ry, z0), PL.p(*tip, max(H(*tip) + 0.05, z0 + lz * 1.2 * r / 0.3))],
             [0.12 * r / 0.3, 0.04], segs=6)


# ------------------------------------------------------------------ the forest: canopy trees in clumps, emergents above, palms and thicket at its edge
crowns = [[] for _ in CANOPY]
WOOD = bmesh.new()


def bole(x, y, z0, z1, r0, r1, sides=7):
    rings_ = []
    kx, ky = rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)
    for t in (0.0, 0.5, 1.0):
        r = r0 + (r1 - r0) * t
        cx, cy = x + kx * math.sin(math.pi * t), y + ky * math.sin(math.pi * t)
        rings_.append([WOOD.verts.new(PL.p(cx + r * math.cos(2 * math.pi * k / sides), cy + r * math.sin(2 * math.pi * k / sides), z0 - 0.3 + (z1 - z0 + 0.3) * t))
                       for k in range(sides)])
    for a, b in zip(rings_, rings_[1:]):
        for k in range(sides):
            WOOD.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))


def crown(x, y, top, r, m, flat=0.72):
    """A smooth crown: one big rounded mass and three swelling out of it, merging into one billow."""
    crowns[m].append((PL.p(x, y, top - 0.62 * r * flat), 0.9 * r * S, flat))
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for j in range(3):
        a = a0 + 2.0 * math.pi * j / 3 + rng.uniform(-0.4, 0.4)
        rr = r * rng.uniform(0.62, 0.72)
        crowns[m].append((PL.p(x + 0.42 * r * math.cos(a), y + 0.42 * r * math.sin(a), top - rr * flat - rng.uniform(0.15, 0.4) * r), rr * S, flat))


def in_forest(X, Y, margin):
    e = Y - shore(X)
    if e < edge_e(X) + margin or creek(X, Y) > 0.0 or lagoon(X, Y) > -0.35 or savanna(X - 1.5, Y):
        return False
    if math.hypot(X - ELEPHANTS[2][0], Y - ELEPHANTS[2][1]) < 4.5:       # clear of the bull stepping out of the trees
        return False
    return grid(CD, X, Y, 99.0) > 3.2 + margin


TREES = []
EMERGENTS = ((-6.0, 9.5, 13.5, 4.4, 2), (4.5, 12.5, 13.0, 4.2, 3), (-12.0, 8.5, 12.5, 3.8, 4))
for X, Y, h, r, m in EMERGENTS:                                  # a few giants standing out above the canopy, broad flat crowns
    z0 = H(X, Y)
    bole(X, Y, z0, z0 + h - 1.6, 0.6, 0.35)
    crown(X, Y, z0 + h, r, m, flat=0.5)
    TREES.append((X, Y, r))
clumps = []
for _ in range(4000):                                             # the canopy in clumps, each of one or two greens
    X, Y = rng.uniform(-19.0, 12.0), rng.uniform(-6.0, 19.0)
    if len(clumps) < 12 and in_forest(X, Y, 0.6) and all(math.hypot(X - cx, Y - cy) > 5.2 for cx, cy, _ in clumps):
        clumps.append((X, Y, rng.choices(range(len(CANOPY)), weights=(4, 4, 1, 2, 1))[0]))
for cx, cy, m in clumps:
    for _ in range(60):
        X, Y = cx + rng.uniform(-4.5, 4.5), cy + rng.uniform(-4.5, 4.5)
        r = rng.uniform(3.0, 3.9)
        if not in_forest(X, Y, 0.3) or PL.r(X, Y) + 1.15 * r > PL.reach - 0.4 or any(math.hypot(X - tx, Y - ty) < 0.7 * (r + tr) for tx, ty, tr in TREES):
            continue
        TREES.append((X, Y, r))
        depth = Y - shore(X) - edge_e(X)
        h = rng.uniform(6.8, 8.6) + min(2.0, 0.15 * depth)
        z0 = H(X, Y)
        lean = 1.0 if depth < 2.5 else 0.0                       # at the edge they lean out over the light
        bole(X, Y, z0, z0 + h - 0.9 * r, 0.32, 0.2)
        crown(X, Y - lean, z0 + h, r, m if rng.random() < 0.75 else rng.randrange(len(CANOPY)))
for _ in range(6000):                                             # and the gaps between the clumps filled
    X, Y = rng.uniform(-19.0, 12.0), rng.uniform(-6.0, 19.0)
    r = rng.uniform(2.8, 3.6)
    if len(TREES) > 85 or not in_forest(X, Y, 0.3) or PL.r(X, Y) + 1.15 * r > PL.reach - 0.4 \
            or any(math.hypot(X - tx, Y - ty) < 0.75 * (r + tr) for tx, ty, tr in TREES):
        continue
    TREES.append((X, Y, r))
    near = min(clumps, key=lambda c: math.hypot(X - c[0], Y - c[1]))
    h = rng.uniform(6.5, 8.2) + min(2.0, 0.15 * (Y - shore(X) - edge_e(X)))
    z0 = H(X, Y)
    bole(X, Y, z0, z0 + h - 0.9 * r, 0.3, 0.2)
    crown(X, Y, z0 + h, r, near[2])
for X, Y, r in ((15.2, 6.0, 2.2), (13.4, 4.4, 1.8)):   # a few trees on the savanna by the lagoon
    z0 = H(X, Y)
    bole(X, Y, z0, z0 + 6.5 - 0.9 * r, 0.26, 0.17)
    crown(X, Y, z0 + 6.5, r, 2, flat=0.7)
finish('boles', WOOD, M['loBark'], smooth_all=True)
for n, (mat_, blobs) in enumerate(zip(CANOPY, crowns)):
    blob_cloud(f'loCrowns{n}', mat_, blobs, subdivisions=3)

thicket = []
for _ in range(8000):                                             # the thicket along the forest's edge, in mounds
    X = rng.uniform(-19.5, 10.0)
    e = edge_e(X) + rng.uniform(-0.6, 2.2) if rng.random() < 0.6 else edge_e(X) + rng.uniform(2.2, 14.0)   # thick at the edge, and under the crowns
    Y = shore(X) + e
    r = rng.uniform(1.2, 1.9)
    if len(thicket) > 170 or PL.r(X, Y) + r > PL.reach - 0.3 or grid(CD, X, Y, 99.0) < 2.6 or lagoon(X, Y) > -0.3 or savanna(X - 1.0, Y) or noise.noise((X / 4.0, 0.5, 13.0)) < -0.25 \
            or any(math.hypot(X - ex, Y - ey) < 2.4 * sc for ex, ey, _, sc, _, _ in ELEPHANTS[2:]) \
            or any(math.hypot(X - tx, Y - ty) < 0.8 * (r + tr) for tx, ty, tr in thicket):
        continue
    thicket.append((X, Y, r))
blob_cloud('thicket', M['loShrub'], [(PL.p(X, Y, H(X, Y) + 0.45 * r), r * S, 0.75) for X, Y, r in thicket], subdivisions=3)


def frond(bm, base, a, L, lift, droop):
    """An oil palm's frond: its midrib arching out and down, leaflets along both sides in a V."""
    ca, sa = math.cos(a), math.sin(a)
    prev = None
    for i in range(11):
        t = i / 10
        p = base + Vector((ca * L * t, sa * L * t, L * (lift * t - droop * t * t)))
        w = 0.6 * math.sin(math.pi * min(1.0, t * 1.1)) + 0.05
        left, right = p + Vector((-sa * w, ca * w, -0.3 * w)), p + Vector((sa * w, -ca * w, -0.3 * w))
        cur = [bm.verts.new(PL.p(*q)) for q in (left, p, right)]
        if prev:
            bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
        prev = cur


FRONDS = bmesh.new()
for k, X in enumerate((-9.0, -1.0, 4.8, 7.4)):                 # oil palms along the forest's edge
    Y = shore(X) + edge_e(X) + 0.6
    if grid(CD, X, Y, 99.0) < 3.0:
        continue
    pr = random.Random(70 + k)
    z = H(X, Y)
    h = pr.uniform(6.5, 8.0)
    top = Vector((X + pr.uniform(-0.4, 0.4), Y - 0.8, z + h))
    limb(f'palm{k}', M['loPalmTrunk'], [PL.p(X, Y, z - 0.2), PL.p(X + 0.5 * (top.x - X), Y - 0.3, z + 0.5 * h), PL.p(top.x, top.y, top.z)],
         [0.34, 0.3, 0.28], segs=8)
    for j in range(16):
        frond(FRONDS, top, 2 * math.pi * j / 16 + pr.uniform(-0.12, 0.12), pr.uniform(3.0, 3.8), pr.uniform(0.35, 0.8), pr.uniform(0.7, 1.0))
finish('fronds', FRONDS, M['loFrond'], smooth_all=True)


# ------------------------------------------------------------------ reeds round the lagoon and up the creek; tussocks on the savanna
def tuft(bm, X, Y, h, n, lean, seed):
    """A tuft of blades springing from one root, arching outward."""
    tr = random.Random(seed)
    z = H(X, Y) - 0.05
    for _ in range(n):
        a = tr.uniform(0.0, 2.0 * math.pi)
        hh = h * tr.uniform(0.7, 1.1)
        out = lean * tr.uniform(0.6, 1.2)
        w = 0.07 * h
        prev = None
        for i in range(4):
            t = i / 3
            cx, cy = X + math.cos(a) * out * t * t, Y + math.sin(a) * out * t * t
            ww = w * (1.0 - 0.85 * t)
            cur = (bm.verts.new(PL.p(cx - math.sin(a) * ww, cy + math.cos(a) * ww, z + hh * t)),
                   bm.verts.new(PL.p(cx + math.sin(a) * ww, cy - math.cos(a) * ww, z + hh * t)))
            if prev:
                bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            prev = cur


REEDS, TUSSOCK = bmesh.new(), bmesh.new()
placed = 0
for k in range(9000):
    X, Y = rng.uniform(6.0, 19.5), rng.uniform(-4.0, 19.5)
    lg, c = lagoon(X, Y), creek(X, Y)
    bank = (-0.22 < lg < -0.02) or (0.0 < grid(CD, X, Y, 99.0) - 1.6 < 0.9 and Y > shore(X) + edge_e(X) - 2.0)
    if placed > 150 or not bank or PL.r(X, Y) > PL.reach - 1.0 or H(X, Y) < 0.05 or noise.noise((X / 3.0, Y / 3.0, 14.0)) < -0.15:
        continue
    placed += 1
    tuft(REEDS, X, Y, rng.uniform(1.2, 1.9), 9, 0.45, k)
finish('reeds', REEDS, M['loReed'], smooth_all=True)
placed = 0
for k in range(9000):
    X, Y = rng.uniform(9.0, 19.5), rng.uniform(-4.0, 16.0)
    if placed > 110 or not savanna(X, Y) or Y - shore(X) < edge_e(X) - 0.5 or PL.r(X, Y) > PL.reach - 0.8 or creek(X, Y) > 0.0 \
            or lagoon(X, Y) > -0.3 or noise.noise((X / 3.5, Y / 3.5, 15.0)) < 0.05 \
            or any(math.hypot(X - bx, Y - by) < 2.6 for bx, by, _, _, _ in BUFFALO):
        continue
    placed += 1
    tuft(TUSSOCK, X, Y, rng.uniform(0.5, 0.8), 8, 0.35, 5000 + k)
finish('tussocks', TUSSOCK, M['loTussock'], smooth_all=True)

K.build({'ele': M['loEle']})

# turned a little, so the beach and its elephants face the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('loango')
