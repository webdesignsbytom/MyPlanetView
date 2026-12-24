# The Madara Rider in the high-quality look (hq.py, parts.py), laid out in metres: a short, low stretch of
# the sheer limestone cliff at Madara, cut square at both ends like a museum model, its middle bowed out
# towards the viewer, pale and weathered in faint beds, the rock either side standing out in ledges and an
# overhanging cap, scrub and oaks on its top. Dressed flat in the middle of the face, in a shallow frame of
# rock, the relief, carved shallow: the horseman riding to the right, his cloak flying, thrusting his spear
# down into the lion lying under his horse's raised foreleg, his dog leaping behind, worn inscription
# tablets about them. At the cliff's foot a stone terrace with an iron railing, reached by steps up the
# scree; caves in the foot of the cliff, fallen boulders, groves of oak and hornbeam either side of the
# path. Visitors at real size. The relief is drawn more than three times its 2.6 m so it reads, and set
# lower than its 23 m up the face.
# Run: blender -b --factory-startup -P madara-rider.py -- madara-rider-1024.png 1024 madara-rider.blend [samples]
import os, sys, random
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(319296)
PL = Plan(0.066, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan
XE, YB, ZC = 18.5, 4.0, 17.0                       # the cliff's ends, its back, its height
YP, XP = -5.0, 10.0                               # the face's flat middle, and how far either side it runs
ZT = 2.0                                          # the terrace at the cliff's foot
TD = 3.6                                          # the terrace's depth


def limestone(name, shades, bed=1.6):
    """Pale weathered limestone: faint wavering beds, darker streaks run down by the rain, lichen spots."""
    mat = material(name, shades[0], 0.92)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    obj = n.new('ShaderNodeTexCoord').outputs['Object']

    def noise(scale, squash, detail):
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1.0, 1.0, squash)
        l.new(obj, mp.inputs['Vector'])
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Detail'].default_value = detail
        l.new(mp.outputs['Vector'], tex.inputs['Vector'])
        return tex.outputs['Fac']

    def span(value, a, b):
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
        l.new(value, mr.inputs['Value'])
        return mr.outputs['Result']

    def mix(fac, a, b):
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        l.new(fac, mx.inputs['Factor'])
        l.new(a, mx.inputs[6])
        mx.inputs[7].default_value = lin(b)
        return mx.outputs[2]

    wave = n.new('ShaderNodeTexWave')
    wave.wave_type, wave.bands_direction = 'BANDS', 'Z'
    wave.inputs['Scale'].default_value = 2 * math.pi / (20 * bed * S)
    wave.inputs['Distortion'].default_value = 1.2
    wave.inputs['Detail'].default_value = 2.0
    wave.inputs['Detail Scale'].default_value = 0.6
    l.new(obj, wave.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.2, lin(shades[1])
    els[1].position, els[1].color = 0.8, lin(shades[2])
    els.new(0.5).color = lin(shades[0])
    l.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    col = mix(span(noise(1.0 / (2.5 * S), 1.0, 4.0), 0.5, 0.75), ramp.outputs['Color'], shades[3])
    col = mix(span(noise(1.0 / (1.6 * S), 0.15, 3.0), 0.56, 0.72), col, shades[4])    # the rain streaks
    col = mix(span(noise(1.0 / (0.5 * S), 1.0, 2.0), 0.7, 0.76), col, '#9aa08a')     # lichen
    l.new(col, bsdf.inputs['Base Color'])
    height = n.new('ShaderNodeMath')
    height.operation = 'ADD'
    l.new(wave.outputs['Fac'], height.inputs[0])
    l.new(noise(500.0, 1.0, 10.0), height.inputs[1])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.4
    bump.inputs['Distance'].default_value = 0.002
    l.new(height.outputs[0], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


MATS = {
    'cliff': limestone('mdCliff', ['#cdc1a4', '#c4b799', '#d5caae', '#b8ab8e', '#a49880']),
    'panel': limestone('mdPanel', ['#aa9c82', '#a3957b', '#b0a288', '#9b8e75', '#90846d']),
    'relief': material('mdRelief', '#dcd2b9', 0.88, vary='#d0c6ad', vary_scale=60, bump=0.4, bump_scale=400),
    'tablet': material('mdTablet', '#bcb095', 0.9, vary='#b2a68b', vary_scale=60, bump=0.4, bump_scale=400),
    'cut': material('mdCut', '#857a67', 0.95),
    'cave': material('mdCave', '#5a5145', 0.95),
    'soil': material('mdSoil', '#7c8f4c', 0.95, vary='#86974f', vary_scale=40, bump=0.5, bump_scale=300),
    'stone': material('mdStone', '#bdb4a2', 0.9, vary='#b2a997', vary_scale=60, bump=0.4, bump_scale=400),
    'boulder': material('mdBoulder', '#bcb199', 0.9, vary='#ab9f88', vary_scale=40, bump=0.6, bump_scale=300),
    'iron': material('mdIron', '#3f4447', 0.5, metallic=0.6),
}
OAK = material('mdOak', '#4f8a3e', 0.9, vary='#5d9747', vary_scale=14)
SCRUBS = (material('mdScrub', '#5b8640', 0.9, vary='#679048', vary_scale=14), material('mdScrubDark', '#4d7a3a', 0.9, vary='#577f3f', vary_scale=14))
TRUNK = material('mdTrunk', '#6a5a49', 0.9)
M['mdGrass'] = material('mdGrass', '#6f9a4a', 0.95, vary='#7aa351', vary_scale=40, bump=0.4, bump_scale=300)
M['mdScree'] = material('mdScree', '#a59a83', 0.95, vary='#958a74', vary_scale=120, bump=0.8, bump_scale=900)
M['mdPath'] = material('mdPath', '#bfb39a', 0.95, vary='#b3a78e', vary_scale=60, bump=0.4, bump_scale=500)


def face_y(x):
    """The cliff face's line: flat in the middle, turning back towards both ends."""
    return YP + 0.011 * max(0.0, x * x - XP * XP)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def H(X, Y):
    d = face_y(X) - Y                              # how far in front of the face
    return ZT * min(1.0, max(0.0, 1.0 - d / 10.0)) ** 1.6 + 0.12 * math.sin(X / 3.7) * math.cos(Y / 2.9)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = face_y(X) - Y
    if abs(X) < 1.4 and d > TD + 3.4:
        return 2
    if 0.0 < d < 2.4 or (abs(X) < 10.5 and 0.0 < d < TD + 1.0):
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['mdGrass'], M['mdScree'], M['mdPath']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
CROWNS = []                                       # every oak's crown, built as one
SCRUB = ([], [])                                  # the bushes, in two greens


def bush(x, y, z, r, squat):
    SCRUB[rng.randrange(2)].append((PL.p(x, y, z), r * S, squat))


def oak(x, y, z, h, r):
    """A broad oak or hornbeam: a short trunk and a crown of lumps."""
    lathe(f'mdTrunk{len(CROWNS)}', TRUNK, [(0.0, 0.0), (0.3 * S, 0.0), (0.18 * S, 0.62 * h * S), (0.0, 0.62 * h * S)], PL.p(x, y, z - 0.2), segs=8)
    CROWNS.append((PL.p(x, y, z + h - 0.62 * r), 0.72 * r * S, 0.85))
    for _ in range(7):
        a, q = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.3, 0.6) * r
        CROWNS.append((PL.p(x + q * math.cos(a), y + q * math.sin(a), z + h - r * rng.uniform(0.55, 0.95)), rng.uniform(0.42, 0.58) * r * S, 0.8))


# ------------------------------------------------------------------ the cliff: a core, and either side beds standing out in ledges
FACE = [(x, face_y(x)) for x in [XE - 2.0 * XE * k / 48 for k in range(49)]]
CLIFF = [(-XE, YB), (XE, YB)] + FACE
K.solid('cliff', CLIFF, -0.5, ZC)
BEDS = [-0.5, 1.7, 3.5, 5.4, 7.2, 9.5, 11.3, 13.4, 15.5, ZC + 0.08]
for k in range(len(BEDS) - 1):
    a, ph = rng.uniform(0.15, 0.55) + (0.45 if k == len(BEDS) - 2 else 0.0), rng.uniform(0.0, 6.3)
    for side in (-1, 1):
        xs = [side * (9.6 + (XE - 9.6) * j / 22) for j in range(23)]
        out = [a * min(1.0, 0.25 + 0.75 * (abs(x) - 9.6) / 2.5) * (1.0 + 0.4 * math.sin(x / 1.7 + ph) + 0.25 * math.sin(x / 0.7 + 2 * ph)) for x in xs]
        bed = [(x, face_y(x) + 0.4) for x in xs] + [(x, face_y(x) - o) for x, o in reversed(list(zip(xs, out)))]
        K.solid('cliff', bed, BEDS[k] - (0.03 if k else 0.0), BEDS[k + 1])
K.solid('soil', offset_outline(CLIFF, -0.3), ZC - 0.1, ZC + 0.4)
for _ in range(190):                              # scrub thick on the top
    x = rng.uniform(-XE + 1.3, XE - 1.3)
    y = rng.uniform(face_y(x) + 1.0, YB - 1.2)
    bush(x, y, ZC + 0.4, rng.uniform(0.9, 1.5), 0.55)
for k in range(40):                               # tufts hanging over the top edge
    x = -XE + 0.8 + (2.0 * XE - 1.6) * (k + rng.uniform(0.2, 0.8)) / 40
    bush(x, face_y(x) + 0.5, ZC + 0.35, rng.uniform(0.45, 0.75), 0.7)
for x, y, h, r in ((-12.5, 2.0, 4.4, 2.3), (-3.0, 2.6, 4.0, 2.1), (6.0, 2.2, 4.6, 2.4), (14.0, 1.2, 4.2, 2.2)):
    oak(x, y, ZC + 0.4, h, r)
for x, z in ((-15.5, 9.5), (-11.6, 5.4), (12.4, 11.3), (16.0, 7.2), (-17.0, 13.4), (11.0, 3.5)):   # bushes on the ledges
    for _ in range(2):
        bush(x + rng.uniform(-0.5, 0.5), face_y(x) - 0.4, z + 0.2, rng.uniform(0.4, 0.55), 0.6)

# ------------------------------------------------------------------ the relief in its frame of rock
HS, UO, Z0 = 3.3, -0.25, 4.9                      # drawn HS times life size, shifted UO along the face, standing on Z0
U0, U1, V0, V1 = -8.8, 8.8, 4.1, 14.4            # the dressed panel
PRESS, BLEND, STEP = 0.5, 0.22, 0.04              # how much of each shape's roundness stands out; how softly shapes run together; the carving's grid
GU, GZ = np.meshgrid(np.linspace(U0, U1, round((U1 - U0) / STEP) + 1), np.linspace(V0, V1, round((V1 - V0) / STEP) + 1))
RISE = np.full(GU.shape, -1e3)                    # how far the carving stands out of the panel


def swell(t, d):
    """A rounded shape's rise at t (0 at its middle, 1 at its edge), steep at its outline, falling below beyond."""
    q = 1.0 - t * t
    return d * np.sign(q) * np.sqrt(np.abs(q))


def merge(rise):
    """Runs a shape into the carving: the higher wins, softly where they meet."""
    global RISE
    k = np.clip(BLEND - np.abs(RISE - rise), 0.0, None) / BLEND
    RISE = np.maximum(RISE, rise) + k * k * BLEND / 4


def egg(u, z, ru, rz, d, tilt=0.0):
    """A rounded shape of the figures in life-size metres: ru along its length, rz across, d deep, its
    length turned `tilt` radians up from the horizontal."""
    du, dz = GU - (UO + HS * u), GZ - (Z0 + HS * z)
    c, s = math.cos(tilt), math.sin(tilt)
    merge(swell(np.hypot((du * c + dz * s) / (HS * ru), (dz * c - du * s) / (HS * rz)), HS * d * PRESS))


def chain(pts, w0, w1, d):
    """A limb, tail or spear through pts (u, z), narrowing from w0 to w1 wide, round at its ends."""
    for i in range(len(pts) - 1):
        (u0, z0), (u1, z1) = [(UO + HS * u, Z0 + HS * z) for u, z in pts[i:i + 2]]
        r0, r1 = [HS * (w0 + (w1 - w0) * j / (len(pts) - 1)) / 2 for j in (i, i + 1)]
        au, az = u1 - u0, z1 - z0
        f = np.clip(((GU - u0) * au + (GZ - z0) * az) / (au * au + az * az), 0.0, 1.0)
        merge(swell(np.hypot(GU - u0 - f * au, GZ - z0 - f * az) / (r0 + (r1 - r0) * f), HS * d * PRESS))


def build_carving(name, panel, figures):
    """The panel's face with the figures standing out of it, as one mesh: the panel's stone where it is
    flat, the figures' paler stone where they rise."""
    rise = np.maximum(RISE, 0.0)
    nz, nu = rise.shape
    verts = [PL.p(GU[j, i], YP - 0.08 - rise[j, i], GZ[j, i]) for j in range(nz) for i in range(nu)]
    faces = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nz - 1) for i in range(nu - 1)]
    up = ((rise[:-1, :-1] + rise[1:, :-1] + rise[:-1, 1:] + rise[1:, 1:]) > 0.12).ravel()
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(panel)
    me.materials.append(figures)
    me.polygons.foreach_set('material_index', up.astype(np.int32))
    me.polygons.foreach_set('use_smooth', up.tolist())
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))


for u0, u1, z0, z1 in ((U0 - 0.9, U0, V0 - 0.9, V1 + 0.9), (U1, U1 + 0.9, V0 - 0.9, V1 + 0.9), (U0, U1, V0 - 0.9, V0), (U0, U1, V1, V1 + 0.9)):
    K.relief('cliff', 0.0, YP, 0.0, -1.0, -0.3, 0.6, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
K.relief('relief', 0.0, YP, 0.0, -1.0, -0.3, 0.2, [(U0, V0), (U1, V0), (U1, Z0 + 0.15), (U0, Z0 + 0.15)])   # the ground they ride on
# the horse, riding right: barrel, haunch, chest; neck, mane, head, ear; its legs, one raised over the lion; its tail
for spec in ((-0.05, 1.21, 0.62, 0.27, 0.3), (-0.68, 1.22, 0.36, 0.33, 0.32), (0.55, 1.22, 0.3, 0.34, 0.32, 0.3)):
    egg(*spec)
for pts, w0, w1, d in ((((0.62, 1.32), (1.18, 2.08)), 0.44, 0.2, 0.28), (((0.72, 1.66), (1.13, 2.14)), 0.08, 0.06, 0.32),
                       (((1.2, 2.1), (1.68, 1.6)), 0.21, 0.13, 0.24), (((1.18, 2.14), (1.15, 2.32)), 0.07, 0.03, 0.18),
                       (((-0.78, 1.0), (-0.98, 0.5), (-0.88, 0.12), (-0.83, 0.03)), 0.2, 0.09, 0.2),   # the far hind leg
                       (((-0.55, 0.98), (-0.75, 0.48), (-0.6, 0.1), (-0.55, 0.03)), 0.22, 0.1, 0.22),  # the near hind leg
                       (((0.55, 0.95), (0.6, 0.45), (0.58, 0.1), (0.62, 0.03)), 0.2, 0.1, 0.22),       # the planted foreleg
                       (((0.7, 0.98), (1.08, 0.74), (1.03, 0.44), (1.14, 0.37)), 0.2, 0.1, 0.24),      # the foreleg raised over the lion
                       (((-1.02, 1.38), (-1.26, 1.02), (-1.22, 0.62)), 0.13, 0.08, 0.2)):              # the tail
    chain(list(pts), w0, w1, d)
# the rider: thigh, shin and foot, body, head, cloak flying behind, his arm; the spear thrust down into the lion
for pts, w0, w1, d in ((((0.14, 1.58), (0.42, 1.32), (0.34, 0.92)), 0.2, 0.13, 0.42), (((0.33, 0.9), (0.47, 0.86)), 0.08, 0.06, 0.38),
                       (((0.18, 1.6), (0.24, 2.22)), 0.32, 0.29, 0.38), (((0.14, 2.16), (-0.3, 2.0)), 0.3, 0.2, 0.3), (((0.1, 2.06), (-0.4, 1.8)), 0.22, 0.12, 0.28),
                       
                       (((0.3, 2.16), (0.5, 2.0), (0.66, 1.93)), 0.11, 0.09, 0.46), (((0.44, 2.3), (1.36, 0.3)), 0.055, 0.05, 0.5)):
    chain(list(pts), w0, w1, d)
egg(0.27, 2.43, 0.11, 0.13, 0.34)
# the lion lying struck under the raised hoof: body, maned head and muzzle, legs, its tail curling up
egg(1.45, 0.25, 0.52, 0.2, 0.26)
egg(2.0, 0.4, 0.22, 0.24, 0.3)
egg(2.2, 0.36, 0.09, 0.08, 0.26)
for pts in (((2.0, 0.22), (2.3, 0.05)), ((1.85, 0.18), (2.12, 0.03)), ((1.05, 0.18), (0.92, 0.03)), ((0.95, 0.3), (0.75, 0.45), (0.82, 0.62))):
    chain(list(pts), 0.09, 0.06, 0.2)
# the dog leaping behind, at the horse's hocks: body, head, ear, legs, tail
for pts, w0, w1 in ((((-1.95, 0.5), (-1.45, 0.7)), 0.2, 0.22), (((-1.42, 0.74), (-1.2, 0.78)), 0.13, 0.07), (((-1.38, 0.8), (-1.42, 0.92)), 0.05, 0.03),
                    (((-1.45, 0.62), (-1.25, 0.48)), 0.06, 0.045), (((-1.5, 0.6), (-1.32, 0.42)), 0.06, 0.045),
                    (((-1.9, 0.48), (-2.1, 0.32)), 0.06, 0.045), (((-1.85, 0.46), (-2.0, 0.28)), 0.06, 0.045),
                    (((-1.98, 0.54), (-2.15, 0.66), (-2.2, 0.8)), 0.05, 0.03)):
    chain(list(pts), w0, w1, 0.2)
build_carving('mdCarving', MATS['panel'], MATS['relief'])
# the worn inscriptions about them
for u0, u1, z0, z1 in ((-8.3, -4.4, 10.4, 13.9), (6.3, 8.3, 8.6, 13.9)):
    K.relief('tablet', 0.0, YP, 0.0, -1.0, -0.3, 0.14, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
    rows = int((z1 - z0) / 0.42)
    for r in range(rows):
        z = z0 + (z1 - z0) * (r + 0.5) / rows
        u = u0 + 0.2
        while u < u1 - 0.4:
            w = rng.uniform(0.12, 0.3)
            K.relief('cut', 0.0, YP, 0.0, -1.0, -0.3, 0.15, [(u, z - 0.07), (u + w, z - 0.07), (u + w, z + 0.07), (u, z + 0.07)])
            u += w + rng.uniform(0.1, 0.3)

# ------------------------------------------------------------------ the terrace, its railing and steps; caves; boulders
K.solid('stone', [(-10.0, YP - TD), (10.0, YP - TD), (10.0, YP + 0.3), (-10.0, YP + 0.3)], -0.4, ZT + 0.15)
for x in [-9.8 + 1.96 * k for k in range(11)]:
    if abs(x) > 1.5:
        K.box('iron', x - 0.05, YP - TD + 0.05, x + 0.05, YP - TD + 0.15, ZT + 0.15, ZT + 1.15)
for z in (ZT + 0.6, ZT + 1.1):
    for x0, x1 in ((-9.8, -1.8), (1.8, 9.8)):
        tube(f'mdRail{x0:.0f}{z:.1f}', MATS['iron'], [PL.p(x0, YP - TD + 0.1, z), PL.p(x1, YP - TD + 0.1, z)], 0.04 * S)
for i in range(7):                                # the steps down the scree from the terrace
    y0 = YP - TD - 0.6 * (i + 1)
    top = ZT + 0.15 - 0.27 * (i + 1)
    K.box('stone', -1.6, y0, 1.6, y0 + 0.62, min(H(0.0, y0) - 0.4, top - 0.3), top)
for x, w, h in ((-13.2, 2.8, 2.6), (-16.4, 1.6, 1.7), (13.6, 2.0, 2.0)):   # caves in the cliff's foot
    yf = face_y(x) - 1.0
    K.relief('cave', x, yf, 0.0, -1.0, -0.6, 0.05, [(-w / 2, -0.3), (w / 2, -0.3), (w * 0.45, h * 0.7), (w * 0.2, h), (-w * 0.25, h * 0.95), (-w * 0.45, h * 0.7)])
for _ in range(60):                               # boulders fallen at the foot
    x = rng.uniform(-XE + 1.0, XE - 1.0)
    if abs(x) < 10.6:
        continue
    y = face_y(x) - rng.uniform(1.2, 5.0)
    K.blob('boulder', x, y, H(x, y), rng.uniform(0.35, 0.9), 0.6)

# ------------------------------------------------------------------ the groves either side of the path, and scrub
for x, y in ((-6.2, -16.5), (-9.0, -14.0), (-11.0, -15.5), (-14.0, -12.5), (-16.5, -9.5), (-13.0, -10.5),
             (6.0, -16.0), (8.8, -13.5), (11.0, -15.3), (14.5, -12.5), (16.8, -9.0), (7.5, -17.8), (13.2, -10.0)):
    h = rng.uniform(5.5, 7.0)
    oak(x, y, H(x, y), h, rng.uniform(2.0, 2.5))
for _ in range(40):
    x, y = rng.uniform(-19.0, 19.0), rng.uniform(-21.0, -9.0)
    if abs(x) > 2.2 and math.hypot(x, y) < PL.reach - 1.5:
        bush(x, y, H(x, y) + 0.2, rng.uniform(0.5, 0.9), 0.65)
blob_cloud('mdCrowns', OAK, CROWNS, subdivisions=2)
for k, mat in enumerate(SCRUBS):
    blob_cloud(f'mdScrub{k}', mat, SCRUB[k], subdivisions=2)

# ------------------------------------------------------------------ visitors
spots = [(-4.0, YP - 1.6, ZT + 0.15), (3.2, YP - 2.4, ZT + 0.15), (-1.0, YP - 0.8, ZT + 0.15), (0.6, YP - TD - 2.2, ZT + 0.15 - 0.27 * 3),
         (-0.7, -15.5, H(-0.7, -15.5)), (0.5, -19.0, H(0.5, -19.0))]
K.people(spots, PL.people_scale(1.0), seed=319296)

K.build(MATS)
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the cliff turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('madara-rider')
