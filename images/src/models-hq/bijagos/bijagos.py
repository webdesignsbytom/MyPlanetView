# The Bijagós Archipelago in the high-quality look (hq.py, parts.py), laid out in metres, after the toon:
# Guinea-Bissau's islands in their warm green shallows. Across the back of the tile the shore of a big
# island, Orango, running on past the edge: its sandy beach, and behind it a Bijagó village of round
# mud-walled houses under deep thatched roofs on posts, a silk-cotton tree towering over its yard, oil
# palms and cashew trees round it; to the left the island's edge goes to mangrove standing on its prop
# roots over grey tidal mudflats threaded with meandering runnels. In front a channel of shallow
# green water: Orango's saltwater hippos, two in the shallows and one hauled out on a sandbank; a
# sailing pirogue crossing, two dugouts drawn up on the beach with villagers by them; and at the front
# right a little island ringed with sand, coconut palms on it and mangrove along its back. The hippos
# and the people are drawn larger than life so they read. The water is cut clean at the tile's edge,
# its surface level to the rim over a matte section.
# Run: blender -b --factory-startup -P bijagos.py -- bijagos-1024.png 1024 bijagos.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise

setup(base=False)
PL = Plan(0.07, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(4421)
R_EDGE = 1.495
BED = -1.05                                                       # the channel's floor at its deepest (m), above the wood


# ------------------------------------------------------------------ materials
def water():
    """The channel: clear at the surface, warm green with depth; shadows pass through it."""
    mat = material('bjWater', '#d3ece0', 0.08, bump=0.08, bump_scale=0.6 / S, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#2e9c8c')
    vol.inputs['Density'].default_value = 10.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The water in section at the tile's edge: matte, darkening with depth; no shadow cast."""
    mat = material('bjWaterCut', '#246458', 0.7)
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
    ramp.color_ramp.elements[0].color = lin('#17423b')
    ramp.color_ramp.elements[1].color = lin('#2a7264')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#17423b')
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
    """Sand under the water, rippled, greying green as it deepens."""
    mat = material('bjBed', '#e2d5b2', 0.9)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord, sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#b3bba0')
    ramp.color_ramp.elements[1].color = lin('#e2d5b2')
    ramp.color_ramp.elements[1].position = 0.8
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    wave = n.new('ShaderNodeTexWave')
    wave.inputs['Scale'].default_value = 1.0 / (1.0 * S)
    wave.inputs['Distortion'].default_value = 4.0
    wave.inputs['Detail Scale'].default_value = 1.5
    l.new(coord, wave.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def leafy(name, colour, vary, glow=0.25):
    """A green with a little light through it, so no black hollows show under the crowns."""
    mat = material(name, colour, 0.85, vary=vary, vary_scale=0.8 / S, bump=0.25, bump_scale=1.5 / S)
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value = bsdf.inputs['Base Color'].default_value
    bsdf.inputs['Emission Strength'].default_value = glow
    return mat


M['bjWater'] = water()
M['bjWaterCut'] = water_cut()
M['bjBed'] = seabed()
M['bjFoam'] = material('bjFoam', '#f3f6f2', 0.6, bump=0.3, bump_scale=1.0 / S)
M['bjSand'] = material('bjSand', '#efe0bb', 0.9, vary='#e6d4ac', vary_scale=0.5 / S, bump=0.2, bump_scale=2.0 / S)
M['bjWet'] = material('bjWet', '#cdb98f', 0.55, vary='#c3ad86', vary_scale=0.4 / S, coat=0.2)
M['bjMud'] = material('bjMud', '#8a7c66', 0.35, vary='#7c705c', vary_scale=0.5 / S, coat=0.35, bump=0.3, bump_scale=2.5 / S)
M['bjGrass'] = material('bjGrass', '#8f9f48', 0.95, vary='#a0a752', vary_scale=0.9 / S, bump=0.3, bump_scale=3.0 / S)
M['bjYard'] = material('bjYard', '#c9a06a', 0.95, vary='#bf9560', vary_scale=0.6 / S, bump=0.2, bump_scale=2.0 / S)
M['bjHippo'] = material('bjHippo', '#7b6c6c', 0.45, vary='#887572', vary_scale=0.3 / S, coat=0.3)
M['bjMuzzle'] = material('bjMuzzle', '#a98a80', 0.5)
M['bjWall'] = material('bjWall', '#b9824f', 0.9, vary='#a9744a', vary_scale=0.4 / S, bump=0.3, bump_scale=4.0 / S)
M['bjLime'] = material('bjLime', '#efe6d4', 0.9)
M['bjThatch'] = thatch('bjThatch', '#cfae6a', '#9a7a44')
M['bjPost'] = material('bjPost', '#6e5440', 0.85)
M['bjDoor'] = material('bjDoor', '#3d2c22', 0.8)
M['bjHull'] = material('bjHull', '#6a4a32', 0.7, vary='#5c3f2b', vary_scale=0.3 / S)
M['bjHullBand'] = material('bjHullBand', '#e8c34a', 0.6)
M['bjHullBlue'] = material('bjHullBlue', '#3d78a8', 0.6)
M['bjInside'] = material('bjInside', '#4a3424', 0.9)
M['bjSail'] = material('bjSail', '#e6d6b4', 0.85)
M['bjMast'] = material('bjMast', '#8a6a4c', 0.8)
M['bjPalmTrunk'] = material('bjPalmTrunk', '#8a7458', 0.9, bump=0.5, bump_scale=6.0 / S)
M['bjFrond'] = material('bjFrond', '#558a33', 0.75, vary='#62963a', vary_scale=0.5 / S, emission=('#558a33', 0.2))
M['bjFrondOil'] = material('bjFrondOil', '#3f7230', 0.75, vary='#4a7d36', vary_scale=0.5 / S, emission=('#3f7230', 0.2))
M['bjDry'] = material('bjDry', '#9a8a52', 0.9)
M['bjMangrove'] = leafy('bjMangrove', '#2f5a33', '#376539')
M['bjMangrove2'] = leafy('bjMangrove2', '#3d6c37', '#47783e')
M['bjRoot'] = material('bjRoot', '#6b5a48', 0.9)
M['bjKapok'] = leafy('bjKapok', '#5a8838', '#64923e')
M['bjKapokBark'] = material('bjKapokBark', '#a39b8c', 0.85, vary='#948c7e', vary_scale=0.3 / S, emission=('#a39b8c', 0.12))
M['bjBark'] = material('bjBark', '#7c6a56', 0.85, emission=('#7c6a56', 0.12))


# ------------------------------------------------------------------ the plan: Orango's shore across the back, the islet, the sandbank, the mudflats
def ym(X):
    """Orango's water's edge, y at x."""
    return -6.8 + 0.011 * X * X + 1.4 * noise.noise((X / 7.0, 0.5, 1.0))


def ell(X, Y, cx, cy, a, rx, ry, seed, wob=0.16):
    u = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a)
    v = -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
    return 1.0 - math.hypot(u / rx, v / ry) + wob * noise.noise((X / 3.5, Y / 3.5, seed))


ISLET = (9.6, -13.2, math.radians(-12.0), 7.0, 4.3)
BANK = (-9.8, -13.6, math.radians(14.0), 5.2, 1.8)


def flats(X):
    """How much the shore is tidal mudflat here (the left): 1 there, 0 along the beach."""
    return sst(-6.0, -9.5, X + 1.5 * noise.noise((X / 5.0, 0.5, 9.0)))


def coast(X, Y):
    """Signed distance (m, roughly) inland from the nearest water's edge, and which land: 0 Orango, 1 the islet, 2 the sandbank."""
    dm = Y - ym(X)
    di = ell(X, Y, *ISLET, 3.0) * 5.5
    db = ell(X, Y, *BANK, 4.0, wob=0.1) * 3.0
    return max((dm, 0), (di, 1), (db, 2))


def runnels(X, Y):
    """The meandering runnels draining the mudflats: 1 in a runnel's bed."""
    n1 = abs(noise.noise((X / 6.0, Y / 2.2, 11.0)) + 0.25 * noise.noise((X / 1.6, Y / 1.6, 12.0)))
    w = 0.07 + 0.04 * noise.noise((X / 4.0, Y / 4.0, 13.0))
    return sst(w * 1.6, w * 0.6, n1)


def floor(d):
    """The channel's floor d metres out from the water's edge."""
    return max(BED, 0.3 * d - 0.02 * d * d)


def H0(X, Y):
    d, which = coast(X, Y)
    f = flats(X)
    if which == 0 and f > 0.0 and -4.5 < d < 3.0:                # the mudflats: barely above the water, runnels in them
        usual = floor(d) if d < 0.0 else 0.9 * (1.0 - math.exp(-d / 3.5)) + 0.3 * sst(4.0, 10.0, d)
        flat = 0.07 + 0.05 * noise.noise((X / 3.0, Y / 3.0, 14.0)) - 0.3 * runnels(X, Y)
        edge = sst(-4.5, -3.2, d)                                 # dropping into the channel at the flats' outer edge
        flat = flat * edge + floor(d + 3.2) * (1.0 - edge)
        if d > 0.0:
            flat = max(flat, usual)                               # rising into the island behind
        return flat * f + usual * (1.0 - f)
    if d < 0.0:
        return floor(d)
    if which == 2:
        return 0.24 * (1.0 - math.exp(-d / 0.8))
    if which == 1:
        return 0.75 * (1.0 - math.exp(-d / 2.4)) + 0.12 * noise.noise((X / 3.0, Y / 3.0, 15.0)) * sst(1.5, 3.0, d)
    return 0.9 * (1.0 - math.exp(-d / 3.5)) + 0.3 * sst(4.0, 10.0, d) + 0.2 * noise.noise((X / 4.0, Y / 4.0, 16.0)) * sst(3.0, 7.0, d)



def H(X, Y):
    """The ground; the land comes down to the turf's top at the rim, rising inside it."""
    h = H0(X, Y)
    if h > 0.04:
        h = 0.04 + (h - 0.04) * sst(PL.reach - 0.2, PL.reach - 3.5, PL.r(X, Y))
    return h


VILLAGE = (1.0, 3.8)


def yard(X, Y):
    """The village's swept yard: above 0 on it."""
    return 1.0 - math.hypot((X - VILLAGE[0]) / 10.5, (Y - VILLAGE[1]) / 6.6) + 0.12 * noise.noise((X / 3.0, Y / 3.0, 17.0))


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    Z = z / S
    d, which = coast(X, Y)
    f = flats(X)
    if which == 0 and f > 0.4 and -4.5 < d < 2.0:
        return 2 if Z < -0.02 and d < -3.4 else 3
    if Z < -0.03:
        return 0
    if d < 1.0:
        return 2
    if which == 2 or (which == 1 and d < 1.6) or (which == 0 and d < 4.2):
        return 1
    if which == 0 and yard(X, Y) > 0.0:
        return 5
    return 4


ground = ground_tile(lambda x, y: H(x / S, y / S) * S,
                     [M['bjBed'], M['bjSand'], M['bjWet'], M['bjMud'], M['bjGrass'], M['bjYard'], M['bjWaterCut']],
                     pick, rings=260, segs=820, side_as={0: 6})                # under water the edge wears the water's colour
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sea():
    """The water: its surface level right to the tile's edge, and there its section down to the bottom."""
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
    multi('sea', bm, [M['bjWater'], M['bjWaterCut']], smooth=False)


sea()


# ------------------------------------------------------------------ shared shapes
def frame(x0, y0, h):
    """Points given in a thing's own frame (forward, left, up) placed at (x0, y0) facing h."""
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


# ------------------------------------------------------------------ the village: round houses under deep thatch on posts, the silk-cotton tree
HOUSES = ((-7.0, 2.0, 2.3, 0.4), (0.4, 0.4, 2.6, 0.1), (7.6, 2.2, 2.2, -0.3), (-2.2, 9.4, 2.4, 0.2), (4.4, 9.0, 2.2, -0.2))


def house(k, X, Y, r, face):
    """A Bijagó house: a round wall of red-brown mud with a limewashed band, a doorway in a wooden frame,
    a veranda of posts round it, and its great thatched roof in courses, a knot of straw at the top."""
    z0 = min(H(X + r * math.cos(a), Y + r * math.sin(a)) for a in (0.0, 1.6, 3.1, 4.7)) - 0.25
    wall = 2.1
    lathe(f'house{k}Wall', M['bjWall'], [(r * S, 0.0), (r * S, (wall + 0.25) * S)], PL.p(X, Y, z0), segs=40)
    lathe(f'house{k}Band', M['bjLime'], [((r + 0.03) * S, 0.3 * S), ((r + 0.03) * S, 1.0 * S)], PL.p(X, Y, z0), segs=40)
    lathe(f'house{k}Step', M['bjYard'], [((r + 1.25) * S, 0.0), ((r + 1.25) * S, 0.38 * S), ((r + 1.1) * S, 0.42 * S), (0.0, 0.42 * S)], PL.p(X, Y, z0), segs=40)
    nx, ny = math.cos(face - math.pi / 2), math.sin(face - math.pi / 2)   # the door faces the yard, toward the camera
    dx, dy = X + nx * (r - 0.05), Y + ny * (r - 0.05)
    K.relief('door', dx, dy, nx, ny, -0.2, 0.08, [(-0.45, z0 + 0.45), (0.45, z0 + 0.45), (0.45, z0 + 2.0), (-0.45, z0 + 2.0)])
    for u0, u1, za, zb in ((-0.62, -0.45, 0.44, 2.18), (0.45, 0.62, 0.44, 2.18), (-0.62, 0.62, 2.0, 2.18)):
        K.relief('post', dx, dy, nx, ny, -0.05, 0.14, [(u0, z0 + za), (u1, z0 + za), (u1, z0 + zb), (u0, z0 + zb)])
    for j in range(10):                                           # the veranda's posts
        a = 2 * math.pi * (j + 0.5) / 10 + face
        px, py = X + (r + 0.95) * math.cos(a), Y + (r + 0.95) * math.sin(a)
        if math.hypot(px - dx - nx * 0.95, py - dy - ny * 0.95) < 0.9:
            continue
        limb(f'house{k}Post{j}', M['bjPost'], [PL.p(px, py, z0 + 0.3), PL.p(px, py, z0 + wall + 0.15)], [0.11, 0.1], segs=6)
    eave = r + 1.2
    prof = [(eave, wall + 0.05), (eave + 0.05, wall + 0.3), (eave * 0.78, wall + 1.35), (eave * 0.8, wall + 1.25), (eave * 0.55, wall + 2.45),
            (eave * 0.57, wall + 2.35), (eave * 0.33, wall + 3.4), (eave * 0.35, wall + 3.32), (0.32, wall + 4.15), (0.42, wall + 4.2),
            (0.2, wall + 4.65), (0.0, wall + 4.72)]
    lathe(f'house{k}Roof', M['bjThatch'], [(rr * S, zz * S) for rr, zz in prof], PL.p(X, Y, z0), segs=48, smooth=True)


for k, (X, Y, r, face) in enumerate(HOUSES):
    house(k, X, Y, r, face)

crowns = {}


def crown(x, y, top, r, mat, flat=0.72):
    """A smooth crown: one big rounded mass and three swelling out of it, merging into one billow."""
    c = crowns.setdefault(mat, [])
    c.append((PL.p(x, y, top - 0.62 * r * flat), 0.9 * r * S, flat))
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for j in range(3):
        a = a0 + 2.0 * math.pi * j / 3 + rng.uniform(-0.4, 0.4)
        rr = r * rng.uniform(0.62, 0.72)
        c.append((PL.p(x + 0.42 * r * math.cos(a), y + 0.42 * r * math.sin(a), top - rr * flat - rng.uniform(0.15, 0.4) * r), rr * S, flat))


KX, KY = (-7.6, 9.6)                                              # the silk-cotton tree: grey trunk on plank buttresses, a broad tiered crown
kz = H(KX, KY)
limb('kapokTrunk', M['bjKapokBark'], [PL.p(KX, KY, kz - 0.3), PL.p(KX + 0.2, KY, kz + 4.5), PL.p(KX + 0.3, KY + 0.2, kz + 8.8)], [1.0, 0.75, 0.55], segs=12)
FINS = bmesh.new()
for j in range(6):
    a = 2 * math.pi * j / 6 + 0.3
    ca, sa = math.cos(a), math.sin(a)
    prof = [(0.7, 3.0), (1.3, 1.5), (2.0, 0.55), (2.6, 0.05), (0.7, -0.3)]
    front = [FINS.verts.new(PL.p(KX + d * ca - 0.13 * sa, KY + d * sa + 0.13 * ca, kz + zz)) for d, zz in prof]
    back = [FINS.verts.new(PL.p(KX + d * ca + 0.13 * sa, KY + d * sa - 0.13 * ca, kz + zz)) for d, zz in prof]
    add_prism(FINS, front, back)
finish('kapokFins', FINS, M['bjKapokBark'])
for a, L, zz in ((0.5, 4.0, 7.4), (2.3, 4.2, 8.0), (4.1, 3.8, 7.2), (5.3, 3.6, 8.4)):   # its limbs reaching out level
    limb(f'kapokLimb{a}', M['bjKapokBark'], [PL.p(KX + 0.3, KY + 0.2, kz + zz - 1.5), PL.p(KX + L * math.cos(a), KY + L * math.sin(a), kz + zz + 0.4)], [0.35, 0.18], segs=8)
    crown(KX + L * math.cos(a), KY + L * math.sin(a), kz + zz + 1.8, 3.0, M['bjKapok'], flat=0.5)
crown(KX + 0.3, KY + 0.2, kz + 10.8, 3.6, M['bjKapok'], flat=0.5)

TREES = [(KX, KY, 6.5)]


def on_house(X, Y, margin):
    return any(math.hypot(X - hx, Y - hy) < hr + 1.6 + margin for hx, hy, hr, _ in HOUSES)


def hides_village(X, Y):
    """In front of the village from the camera, where a tree would hide the houses."""
    return yard(X, Y) > -0.9 and Y < VILLAGE[1] + 1.0


class Ground:
    """What scenery's wood() asks of the land, read from this tile's own ground (tile units)."""
    flat = False

    def clear(self, x, y, r):
        return True

    def slope(self, x, y):
        return 0.0

    def ground(self, x, y, r):
        X, Y, R = x / S, y / S, r / S
        return min(H(X, Y), H(X + R, Y), H(X - R, Y), H(X, Y + R), H(X, Y - R)) * S

    def occupy(self, x, y, r):
        pass


def grove_mask(x, y):
    """Above 0 where the cashew groves grow: inland on Orango, round the yard but never before the
    village, off the houses and the silk-cotton tree."""
    X, Y = x / S, y / S
    d, which = coast(X, Y)
    if which != 0:
        return -1.0
    return min((d - 7.0) / 4.0, (-0.15 - yard(X, Y)) * 2.0, (Y - VILLAGE[1] - 1.0) / 3.0 if yard(X, Y) > -0.9 else 1.0,
               (math.hypot(X - KX, Y - KY) - 7.0) / 3.0, min(math.hypot(X - hx, Y - hy) - hr - 2.6 for hx, hy, hr, _ in HOUSES) / 2.0)


for x, y, r in wood(Ground(), grove_mask, kind='broadleaf', size=2.4 * S, density=1.0, cap=40, seed=4431, colours=('#3f6f2e', '#4f7f34', '#628c3a'),
                    edge=0.3, gaps=0.35):
    TREES.append((x / S, y / S, r / S))


# ------------------------------------------------------------------ palms: coconut palms leaning over the beaches, oil palms in groves inland
def frond(bm, base, a, L, lift, droop, width=0.55):
    """A palm frond: its midrib arching out and down, leaflets along both sides hanging in a V."""
    ca, sa = math.cos(a), math.sin(a)
    prev = None
    for i in range(11):
        t = i / 10
        p = base + Vector((ca * L * t, sa * L * t, L * (lift * t - droop * t * t)))
        w = width * math.sin(math.pi * min(1.0, t * 1.1)) + 0.05
        left, right = p + Vector((-sa * w, ca * w, -0.35 * w)), p + Vector((sa * w, -ca * w, -0.35 * w))
        cur = [bm.verts.new(PL.p(*q)) for q in (left, p, right)]
        if prev:
            bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
        prev = cur


FRONDS = {M['bjFrond']: bmesh.new(), M['bjFrondOil']: bmesh.new(), M['bjDry']: bmesh.new()}
NUTS = []


def palm(k, X, Y, h, lean, la, oil):
    pr = random.Random(900 + k)
    z = H(X, Y)
    pts = [Vector((X + math.cos(la) * lean * t * t, Y + math.sin(la) * lean * t * t, z - 0.3 + h * t)) for t in (0.0, 0.33, 0.66, 1.0)]
    limb(f'palm{k}', M['bjPalmTrunk'], [PL.p(*p) for p in pts], [0.3, 0.26, 0.23, 0.22] if not oil else [0.4, 0.36, 0.34, 0.34], segs=8)
    top = pts[-1]
    n = 16 if oil else 13
    for j in range(n):
        a = 2 * math.pi * j / n + pr.uniform(-0.15, 0.15)
        frond(FRONDS[M['bjFrondOil'] if oil else M['bjFrond']], top, a, pr.uniform(2.8, 3.6), pr.uniform(0.3, 0.8), pr.uniform(0.7, 1.0))
    for _ in range(2):
        frond(FRONDS[M['bjDry']], top - Vector((0, 0, 0.3)), pr.uniform(0, 2 * math.pi), 2.4, -0.6, 0.3, 0.45)
    if not oil:
        for j in range(5):
            a = 2 * math.pi * j / 5
            NUTS.append((PL.p(top.x + 0.24 * math.cos(a), top.y + 0.24 * math.sin(a), top.z - 0.35), 0.15 * S, 1.0))


PALMS = []
for _ in range(8000):
    X, Y = rng.uniform(-18.0, 18.0), rng.uniform(-18.0, 20.0)
    d, which = coast(X, Y)
    oil = which == 0 and d > 6.0
    if len(PALMS) > 30 or which == 2 or d < (1.5 if which == 1 else 2.2) or (which == 0 and flats(X) > 0.3) or on_house(X, Y, 0.5) \
            or hides_village(X, Y) or yard(X, Y) > -0.1 or PL.r(X, Y) > PL.reach - 5.0 \
            or (oil and noise.noise((X / 5.0, Y / 5.0, 21.0)) < 0.0) \
            or any(math.hypot(X - tx, Y - ty) < 0.6 * tr + 1.6 for tx, ty, tr in TREES) or any(math.hypot(X - px, Y - py) < 3.2 for px, py in PALMS):
        continue
    PALMS.append((X, Y))
    if oil:
        palm(len(PALMS), X, Y, rng.uniform(6.5, 8.5), rng.uniform(0.2, 0.8), rng.uniform(0, 2 * math.pi), True)
    else:
        palm(len(PALMS), X, Y, rng.uniform(6.0, 8.0), rng.uniform(1.2, 2.2), -math.pi / 2 + rng.uniform(-0.6, 0.6), False)
for mat_, bm_ in FRONDS.items():
    finish(f'{mat_.name}Fronds', bm_, mat_, smooth_all=True)
blob_cloud('nuts', M['bjBark'], NUTS, subdivisions=2)


# ------------------------------------------------------------------ the mangroves: dense dark crowns standing on arching prop roots over the mud and the water
mang = []
for _ in range(20000):
    X, Y = rng.uniform(-21.0, 21.0), rng.uniform(-21.0, 21.0)
    d, which = coast(X, Y)
    if which == 0:
        ok = flats(X) > 0.5 and 0.2 < d < 4.0
    elif which == 1:
        ok = -0.8 < d < 1.2 and Y > ISLET[1] + 1.0 and X < ISLET[0] + 2.0
    else:
        ok = False
    r = rng.uniform(1.3, 1.9)
    if len(mang) > 95 or not ok or PL.r(X, Y) + 1.1 * r > PL.reach - 0.3 or noise.noise((X / 4.0, Y / 4.0, 22.0)) < -0.35 \
            or any(math.hypot(X - mx, Y - my) < 0.62 * (r + mr) for mx, my, mr in mang):
        continue
    mang.append((X, Y, r))
blobs = [[], []]
for k, (X, Y, r) in enumerate(mang):
    zt = max(H(X, Y), 0.0) + rng.uniform(1.9, 2.5)
    tone = 0 if noise.noise((X / 5.0, Y / 5.0, 23.0)) > 0.0 else 1   # the fringe in two greens, in stretches
    blobs[tone].append((PL.p(X, Y, zt), r * S, 0.6))
    blobs[tone].append((PL.p(X + 0.5 * r, Y + 0.3 * r, zt - 0.3), 0.75 * r * S, 0.6))
    for j in range(4):                                            # the prop roots arching down from the trunk into the mud
        a = 2 * math.pi * j / 4 + rng.uniform(-0.3, 0.3)
        reach_ = 0.9 * r * rng.uniform(0.8, 1.1)
        fx, fy = X + reach_ * math.cos(a), Y + reach_ * math.sin(a)
        zf = min(H(fx, fy), 0.0) - 0.2
        limb(f'root{k}_{j}', M['bjRoot'], [PL.p(X, Y, zt - 1.2), PL.p(X + 0.45 * reach_ * math.cos(a), Y + 0.45 * reach_ * math.sin(a), zt - 1.3),
                                           PL.p(X + 0.85 * reach_ * math.cos(a), Y + 0.85 * reach_ * math.sin(a), 0.5 * (zt - 1.3 + zf)), PL.p(fx, fy, zf)],
             [0.09, 0.08, 0.07, 0.06], segs=5)
blob_cloud('mangrove', M['bjMangrove'], blobs[0], subdivisions=3)
blob_cloud('mangrove2', M['bjMangrove2'], blobs[1], subdivisions=3)
for mat_, c in crowns.items():
    blob_cloud(f'{mat_.name}Crowns', mat_, c, subdivisions=3)


# ------------------------------------------------------------------ the hippos: two in the shallows, one hauled out on the sandbank
def hippo(name, x, y, h, sc, zb):
    """A hippo: its barrel body, its great head with the broad muzzle, the small ears and eyes on top."""
    at = frame(x, y, h)
    up = lambda f, l, z: at(f, l, zb + z)
    body(name + 'Body', M['bjHippo'], up, ((-1.65, 0.3, 0.32, 1.0), (-1.45, 0.72, 0.66, 1.02), (-0.9, 0.95, 0.82, 1.06), (-0.1, 1.0, 0.86, 1.08),
                                           (0.7, 0.94, 0.8, 1.12), (1.25, 0.72, 0.66, 1.18), (1.6, 0.52, 0.52, 1.24)), sc)
    body(name + 'Head', M['bjHippo'], up, ((1.5, 0.52, 0.5, 1.25), (1.9, 0.5, 0.45, 1.3), (2.2, 0.44, 0.37, 1.2), (2.45, 0.54, 0.4, 1.05),
                                           (2.7, 0.5, 0.33, 1.0), (2.82, 0.3, 0.2, 1.0)), sc)
    bumps = []
    for s in (-1.0, 1.0):
        bumps += [(up(sc * 1.72, s * sc * 0.3, sc * 1.72), 0.1 * sc * S, 1.3), (up(sc * 1.98, s * sc * 0.3, sc * 1.62), 0.12 * sc * S, 0.9),
                  (up(sc * 2.66, s * sc * 0.17, sc * 1.33), 0.09 * sc * S, 0.8)]
    blob_cloud(name + 'Bumps', M['bjHippo'], bumps, subdivisions=2)
    blob_cloud(name + 'Muzzle', M['bjMuzzle'], [(up(sc * 2.55, 0.0, sc * 0.82), 0.42 * sc * S, 0.45)], subdivisions=2)
    for s in (-1.0, 1.0):
        for fl in (0.9, -0.95):
            limb(f'{name}Leg{s}{fl}', M['bjHippo'], [up(sc * fl, s * sc * 0.55, -0.6), up(sc * fl, s * sc * 0.55, sc * 0.9)], [0.3 * sc, 0.34 * sc])


def nearest(x0, x1, y0, y1, depth):
    """The spot in the box whose floor lies nearest `depth`."""
    return min(((x0 + (x1 - x0) * i / 24, y0 + (y1 - y0) * j / 24) for i in range(25) for j in range(25)), key=lambda p: abs(H(*p) - depth))


bx, by = BANK[0] + 1.2, BANK[1] + 0.2
wx, wy = nearest(-5.5, -1.5, -11.0, -7.5, -0.45)                 # wading in the shallows off the beach
sx, sy = nearest(-3.5, 0.5, -14.0, -11.0, BED)                   # swimming, just its back and head above the water
HIPPOS = ((bx, by, 0.35, 1.25, H(bx, by) - 0.12), (wx, wy, 2.6, 1.2, H(wx, wy) - 0.1), (sx, sy, 3.4, 1.05, 0.38 - 1.94 * 1.05))
for k, (x, y, h, sc, zb) in enumerate(HIPPOS):
    hippo(f'hippo{k}', x, y, h, sc, zb)


# ------------------------------------------------------------------ the boats: two dugouts drawn up on the beach, a sailing pirogue crossing the channel
def pirogue(name, x, y, h, length, z, band):
    """A dugout pirogue: its hull rising to a pointed bow and stern, hollowed inside, a painted band
    under the gunwale."""
    at = frame(x, y, h)
    secs = []
    n = 13
    for i in range(n):
        t = i / (n - 1)
        f = (t - 0.5) * length
        w = 0.55 * math.sin(math.pi * t) ** 0.6 + 0.02
        sheer = 0.55 + 0.25 * (2 * t - 1) ** 4
        secs.append((f, w, sheer))
    outer, inner, band_r = [], [], []
    for f, w, sh in secs:
        outer.append([at(f, w * math.cos(math.pi * j / 10), z + sh - (sh - 0.02) * math.sin(math.pi * j / 10)) for j in range(11)])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in ring] for ring in outer]
    for a, b in zip(vs, vs[1:]):
        for j in range(10):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    finish(name + 'Hull', bm, M['bjHull'], smooth_all=True)
    bm = bmesh.new()                                              # the hollow inside, a hair under the gunwale
    vs = [[bm.verts.new(at(f, 0.85 * w * math.cos(math.pi * j / 10), z + sh - 0.06 - (sh - 0.18) * math.sin(math.pi * j / 10))) for j in range(11)]
          for f, w, sh in secs[1:-1]]
    for a, b in zip(vs, vs[1:]):
        for j in range(10):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    finish(name + 'Inside', bm, M['bjInside'], smooth_all=True)
    bm = bmesh.new()                                              # the gunwale's lip, from the hull's edge over to the hollow
    for s in (1.0, -1.0):
        vs = [(bm.verts.new(at(f, s * w, z + sh)), bm.verts.new(at(f, s * 0.85 * w, z + sh - 0.06))) for f, w, sh in secs]
        for a, b in zip(vs, vs[1:]):
            bm.faces.new((a[0], b[0], b[1], a[1]))
    finish(name + 'Gunwale', bm, M['bjHull'], smooth_all=True)
    bm = bmesh.new()                                              # the painted band, standing a hair proud of the hull
    for s in (1.0, -1.0):
        vs = [[bm.verts.new(at(f, s * (w * math.cos(math.pi * j / 10) + 0.012), z + sh - (sh - 0.02) * math.sin(math.pi * j / 10))) for j in (1, 2)]
              for f, w, sh in secs[1:-1]]
        for a, b in zip(vs, vs[1:]):
            bm.faces.new((a[0], a[1], b[1], b[0]))
    finish(name + 'Band', bm, band, smooth_all=True)
    return at


for k, (X, Y, h, band) in enumerate(((4.6, ym(4.6) + 2.0, 1.25, M['bjHullBand']), (7.4, ym(7.4) + 1.6, 1.45, M['bjHullBlue']))):
    pirogue(f'dugout{k}', X, Y, h, 6.0, H(X, Y) - 0.02, band)
SX, SY, SH = 1.4, -15.2, 0.25                                     # the sailing pirogue
at = pirogue('sailer', SX, SY, SH, 7.5, -0.28, M['bjHullBand'])
limb('mast', M['bjMast'], [at(1.2, 0.0, -0.1), at(1.2, 0.0, 5.4)], [0.07, 0.05], segs=6)
limb('sprit', M['bjMast'], [at(1.2, 0.0, 0.9), at(-1.6, 0.25, 5.5)], [0.05, 0.04], segs=6)   # the spritsail, its sprit slanting up from the mast
sail = bmesh.new()                                                # the sail bellying a little in the wind
corners = ((1.15, 0.06, 0.8), (1.15, 0.06, 5.2), (-1.55, 0.3, 5.4), (-1.4, 0.36, 0.95))
grid_ = []
for i in range(7):
    for j in range(7):
        u, v = i / 6, j / 6
        p = [(1 - u) * ((1 - v) * corners[0][k] + v * corners[1][k]) + u * ((1 - v) * corners[3][k] + v * corners[2][k]) for k in range(3)]
        grid_.append(sail.verts.new(at(p[0], p[1] + 0.45 * math.sin(math.pi * u) * math.sin(math.pi * v), p[2])))
for i in range(6):
    for j in range(6):
        sail.faces.new((grid_[i * 7 + j], grid_[(i + 1) * 7 + j], grid_[(i + 1) * 7 + j + 1], grid_[i * 7 + j + 1]))
finish('sail', sail, M['bjSail'], smooth_all=True)


# ------------------------------------------------------------------ the channel is calm: foam only round the hippo swimming and in the pirogue's wake
foam = []
for hx, hy, h, sc, zb in HIPPOS[2:]:
    for j in range(30):
        a = 2 * math.pi * j / 30 + rng.uniform(-0.1, 0.1)
        u, v = (2.0 + rng.uniform(-0.25, 0.25)) * sc * math.cos(a) + 0.4 * sc, (1.25 + rng.uniform(-0.2, 0.2)) * sc * math.sin(a)
        foam.append((PL.p(hx + u * math.cos(h) - v * math.sin(h), hy + u * math.sin(h) + v * math.cos(h), 0.02), rng.uniform(0.3, 0.45) * S, 0.25))
for f in (-3.4, -3.8, -4.2):                                      # the pirogue's wake
    for side_ in (-1.0, 1.0):
        foam.append((at(f, side_ * (0.4 + 0.15 * (-3.4 - f)), 0.02), 0.32 * S, 0.25))
blob_cloud('foam', M['bjFoam'], foam, subdivisions=2)


# ------------------------------------------------------------------ the people: villagers in the yard and by the dugouts, two in the pirogue
spots = [p for p in ((-3.4, 3.6), (0.8, -3.6), (3.8, 4.6), (-0.6, 5.2), (2.6, 4.2), (-5.6, 6.0), (6.0, ym(6.0) + 3.6), (5.4, ym(5.4) + 0.9), (8.8, ym(8.8) + 1.0))
         if not on_house(*p, -0.2)]
spots = [(x, y, H(x, y)) for x, y in spots]
spots += [(SX + 2.8 * math.cos(SH), SY + 2.8 * math.sin(SH), -0.1), (SX - 3.0 * math.cos(SH), SY - 3.0 * math.sin(SH), -0.1)]
K.people(spots, PL.people_scale(1.5), seed=6631)

K.build({'door': M['bjDoor'], 'post': M['bjPost']})

# turned a little, so Orango's beach and its village face the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bijagos')
