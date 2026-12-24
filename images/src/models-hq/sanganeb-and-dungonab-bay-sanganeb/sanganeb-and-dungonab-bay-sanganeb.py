# Sanganeb, the coral atoll off Port Sudan in the Red Sea, in the high-quality look (hq.py, parts.py), laid
# out in metres: the atoll's southern point. The lighthouse (station of 1906, the 50-metre concrete tower of
# 1955): its tapering white square tower, the stair's little windows, the gallery and its railing, the
# glazed lantern and its dome; the two-storey crew quarters joined to it with their veranda, the water
# tanks, all on a concrete platform standing on the reef flat. The wooden jetty on its piles across the reef
# flat to the drop-off, a dive boat moored at its head. The reef: the flat of coral and rubble under a hand's
# depth of clear water, live coral in drifts, its crest where the swell breaks white, the spurs and grooves
# of its front running down the drop-off into deep blue water; behind it the lagoon's pale sand floor with
# coral heads. People on the platform, the jetty and the boat.
# The water is cut clean and flat at the tile's edge (the seabed's side wears the water's section).
# Run: blender -b --factory-startup -P sanganeb-and-dungonab-bay-sanganeb.py -- sanganeb-and-dungonab-bay-sanganeb-1024.png 1024 sanganeb-and-dungonab-bay-sanganeb.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import hq
from mathutils import noise

setup(base=False)
rng = random.Random(1955)
PL = Plan(0.026, origin=(0.0, -12.0))
S = PL.S
R_EDGE = 1.495                                  # the water's section at the tile's edge (units)
C = (-4.0, 62.0)                                # the atoll's lagoon middle, off the back of the tile
OUT = (64.0, 98.0)                              # the reef's outer edge (semi-axes): its front at y -36
LAG = (24.0, 58.0)                              # the lagoon's edge: its front at y 4
REEF, LAGOON, DEEP = -0.35, -2.4, -3.0          # the reef flat, the lagoon floor, the deep water at the edge (metres; never below the wood's top)
TOP = 1.8                                       # the platform's top above the water
BOMMIES = [(rng.uniform(-17.0, 9.0), rng.uniform(12.0, 40.0), rng.uniform(2.0, 4.5)) for _ in range(7)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ell(X, Y, ax, ay, wob, seed):
    """Metres outside (+) or inside (-) an ellipse round C, its edge wavering."""
    dx, dy = X - C[0], Y - C[1]
    dist = max(math.hypot(dx, dy), 1e-6)
    a = math.atan2(dy, dx)
    q = math.hypot(dx / ax, dy / ay) * (1.0 + wob * nz(math.cos(a) * 2.6, math.sin(a) * 2.6, seed))
    return dist * (1.0 - 1.0 / max(q, 1e-6))


def seabed(X, Y):
    """The seabed's depth in metres (the water's surface at 0)."""
    do = ell(X, Y, *OUT, 0.05, 1.3)
    di = -ell(X, Y, *LAG, 0.08, 4.1)
    a = math.atan2(Y - C[1], X - C[0])
    spurs = 0.45 * math.sin(a * 130.0 + 2.0 * nz(X * 0.05, Y * 0.05, 3.3)) * (1.0 - smooth(abs(do - 1.0) / 6.0))
    if do > 0.0:                                                   # the front: down the drop-off into the deep
        return REEF + (DEEP - REEF) * smooth(do / 11.0) + spurs * (1.0 - smooth(do / 9.0))
    rise = 0.14 * (1.0 - smooth(-do / 6.0))                        # the crest, a little higher where the swell breaks
    rough = 0.09 * nz(X * 0.22, Y * 0.22, 2.0) + 0.05 * nz(X * 0.8, Y * 0.8, 5.0)
    z = REEF + rise + 0.6 * rough + spurs
    if di > 0.0:                                                   # the lagoon, its coral heads
        z = REEF + (LAGOON - REEF) * smooth(di / 9.0) + rough
        for bx, by, br in BOMMIES:
            t = 1.0 - smooth(math.hypot(X - bx, Y - by) / br)
            z += (-0.8 + 0.25 * nz(X * 0.4, Y * 0.4, 7.0) - z) * t
    return min(z, -0.12)


KINDS = ['flat', 'coralO', 'coralR', 'coralG', 'rubble', 'sand', 'deep']


def tone(X, Y):
    """A coral head's colour: ochre, rose-brown or olive, in drifts."""
    t = nz(X * 0.09, Y * 0.09, 12.0) + 0.25 * nz(X * 0.5, Y * 0.5, 13.0)
    return KINDS.index('coralR') if t < -0.12 else KINDS.index('coralG') if t > 0.18 else KINDS.index('coralO')


def pick(z, nzv, x, y):
    X, Y = plan_of(x, y)
    zm = z / S
    do = ell(X, Y, *OUT, 0.05, 1.3)
    di = -ell(X, Y, *LAG, 0.08, 4.1)
    if do > 2.5 and zm < -1.6:
        return KINDS.index('deep')
    if di > 1.5:
        return tone(X, Y) if zm > -1.7 else KINDS.index('sand')
    if di > -3.0 - 1.5 * nz(X * 0.1, Y * 0.1, 8.0):
        return KINDS.index('rubble')
    if do > -4.0:
        return tone(X, Y)
    return KINDS.index('flat')


# ------------------------------------------------------------------ materials
def water():
    """The sea: crystal clear, pale turquoise over the reef, deepening to a strong blue."""
    mat = material('sgWater', '#d4f4f0', 0.06, bump=0.08, bump_scale=0.6 / S, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#43c6e6')
    vol.inputs['Density'].default_value = 0.3 / S
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The sea in section at the tile's edge: matte blue, darkening with depth; from within, the water going
    on beyond the edge; no shadow cast."""
    mat = material('sgWaterCut', '#1d6a95', 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + DEEP * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#22649f')
    ramp.color_ramp.elements[1].color = lin('#2a74b3')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#22649f')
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


M['sgWater'] = water()
M['sgWaterCut'] = water_cut()
M['sgFlat'] = material('sgFlat', '#ebdfc0', 0.9, vary='#ddd0ac', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.5 * S))       # the sand between the heads
M['sgCoralO'] = material('sgCoralO', '#c4964f', 0.9, vary='#b08343', vary_scale=1.0 / (0.8 * S), bump=0.9, bump_scale=1.0 / (0.3 * S))
M['sgCoralR'] = material('sgCoralR', '#a86b5a', 0.9, vary='#935d4e', vary_scale=1.0 / (0.8 * S), bump=0.9, bump_scale=1.0 / (0.3 * S))
M['sgCoralG'] = material('sgCoralG', '#8e8b52', 0.9, vary='#7b7947', vary_scale=1.0 / (0.8 * S), bump=0.9, bump_scale=1.0 / (0.3 * S))
M['sgRubble'] = material('sgRubble', '#efe5ca', 0.9, vary='#e2d5b5', vary_scale=1.0 / (3.0 * S), bump=0.4, bump_scale=1.0 / (0.4 * S))
M['sgSand'] = material('sgSand', '#f4ecd6', 0.9, vary='#ebe1c6', vary_scale=1.0 / (6.0 * S), bump=0.2, bump_scale=1.0 / (0.8 * S))
M['sgDeep'] = material('sgDeep', '#2f82cf', 0.9, vary='#2a76bd', vary_scale=1.0 / (4.0 * S), bump=0.3, bump_scale=1.0 / (0.6 * S))      # under the deep water: a bright Red Sea blue
M['sgConcrete'] = material('sgConcrete', '#d9d5cb', 0.85, vary='#cdc8bc', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.3 * S))
M['sgStain'] = material('sgStain', '#8f8a72', 0.9, vary='#7c7862', vary_scale=1.0 / (1.0 * S))
M['sgWhite'] = material('sgWhite', '#f4f3ee', 0.75, vary='#e9e7df', vary_scale=1.0 / (3.0 * S), bump=0.08, bump_scale=1.0 / (0.4 * S))
M['sgTrim'] = material('sgTrim', '#4f86b0', 0.6)
M['sgGlass'] = material('sgGlass', '#2f3d4f', 0.3)
M['sgLantern'] = material('sgLantern', '#cfe3ea', 0.1, metallic=0.3, coat=0.5)
M['sgDome'] = material('sgDome', '#3d5a52', 0.45, metallic=0.5)
M['sgIron'] = material('sgIron', '#2a2a2d', 0.5, metallic=0.5)
M['sgDoor'] = material('sgDoor', '#4e3a2a', 0.6)
M['sgDark'] = material('sgDark', '#2b2c30', 0.9)
M['sgDeck'] = cavity(banded(material('sgDeck', '#a07c58', 0.8, vary='#8c6a48', vary_scale=1.0 / (2.0 * S)), 'Y', 0.314 / (0.25 * S), strength=0.35), 0.02, 0.5)
M['sgPile'] = material('sgPile', '#6b5640', 0.85)
M['sgFoam'] = material('sgFoam', '#f5f8f7', 0.65, vary='#e2ecec', vary_scale=1.0 / (2.0 * S))
M['sgFoam'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.8
M['sgHull'] = material('sgHull', '#f2f1ec', 0.45, coat=0.3)
M['sgHullBlue'] = material('sgHullBlue', '#1f5aa0', 0.45, coat=0.3)
M['sgTank'] = material('sgTank', '#c9cdd0', 0.5, metallic=0.4)
MATS = [M['sgFlat'], M['sgCoralO'], M['sgCoralR'], M['sgCoralG'], M['sgRubble'], M['sgSand'], M['sgDeep'], M['sgWaterCut']]

land = ground_tile(lambda x, y: seabed(*plan_of(x, y)) * S, MATS, pick, rings=380, segs=1200, side_as={k: len(KINDS) for k in range(len(KINDS))})


# ------------------------------------------------------------------ the sea's surface, level to the tile's edge and cut clean there
def sea():
    ns = 720
    rm = R_EDGE / S
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(PL.ox + f * rm * math.cos(2 * math.pi * k / ns), PL.oy + f * rm * math.sin(2 * math.pi * k / ns), 0.0)) for k in range(ns)]
             for f in (0.25, 0.5, 0.75, 1.0)]
    centre = bm.verts.new(PL.p(PL.ox, PL.oy, 0.0))         # the tile's middle
    for k in range(ns):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % ns]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(ns):
            bm.faces.new((a[k], b[k], b[(k + 1) % ns], a[(k + 1) % ns]))
    edge = rings[-1]
    foot = [bm.verts.new(PL.p(PL.ox + rm * math.cos(2 * math.pi * k / ns), PL.oy + rm * math.sin(2 * math.pi * k / ns), -hq.TURF / S)) for k in range(ns)]   # down to the wood
    for k in range(ns):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % ns], edge[(k + 1) % ns])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('sea', bm, [M['sgWater'], M['sgWaterCut']], smooth=False)


sea()


def crest(a):
    """How far from C the reef's crest lies along bearing a (2.2 m inside its edge), found by halving."""
    lo, hi = 0.0, 200.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if ell(C[0] + mid * math.cos(a), C[1] + mid * math.sin(a), *OUT, 0.05, 1.3) < -2.2:
            lo = mid
        else:
            hi = mid
    return lo


def surf():
    """The swell breaking white on the reef's crest round its front and right: soft, broken patches of foam,
    each a tapering lens along the crest, gaps of clear water between."""
    bm = bmesh.new()
    a = math.pi * 1.56
    while a < math.pi * 1.96:
        r0 = crest(a)
        length, width = rng.uniform(3.0, 8.5), rng.uniform(1.0, 2.3)
        span = length / r0
        if rng.random() < 0.75:
            rows = []
            for k in range(11):
                t = k / 10
                b = a + span * t
                rc = crest(b) + 0.6 + 0.35 * nz(b * 40.0, 0.5, 9.0)
                hw = max(0.04, width / 2 * math.sin(math.pi * t) ** 0.7)
                pts = [(C[0] + (rc - hw) * math.cos(b), C[1] + (rc - hw) * math.sin(b)), (C[0] + (rc + hw) * math.cos(b), C[1] + (rc + hw) * math.sin(b))]
                rows.append(pts if all(PL.r(px, py) < PL.reach - 1.5 for px, py in pts) else ())
            prev = ()
            for pts in rows:
                cur = [bm.verts.new(PL.p(px, py, 0.03)) for px, py in pts] if pts else ()
                if prev and cur:
                    bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
                prev = cur
        a += span + rng.uniform(2.0, 7.0) / r0
    finish('surf', bm, M['sgFoam'], smooth_all=True)


surf()
K = Kit(PL)


# ------------------------------------------------------------------ the platform on the reef flat
PX0, PX1, PY0, PY1 = -14.0, 14.0, -23.0, -4.0


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


K.box('concrete', PX0, PY0, PX1, PY1, -0.8, TOP)
K.band('stain', rect(PX0, PX1, PY0, PY1), -0.8, 0.45, 0.06)       # the tide's stain round its foot
for x0, x1, y0, y1 in ((PX0, -4.4, PY0, PY0 + 0.3), (-1.6, PX1, PY0, PY0 + 0.3), (PX0, PX1, PY1 - 0.3, PY1),
                       (PX0, PX0 + 0.3, PY0 + 0.3, PY1 - 0.3), (PX1 - 0.3, PX1, PY0 + 0.3, PY1 - 0.3)):
    K.box('concrete', x0, y0, x1, y1, TOP, TOP + 0.9)                                # its parapet, open where the steps go down
for k in range(3):                                                                    # steps down to the jetty
    K.box('concrete', -4.4, PY0 - 0.5 * (k + 1), -1.6, PY0 - 0.5 * k, -0.8, TOP - 0.13 * (k + 1))

# ------------------------------------------------------------------ the lighthouse: the tapering square tower, gallery, lantern, dome
TX, TY, B0, B1, ZT = 5.0, -13.0, 3.2, 2.4, 47.0                    # its middle, half-widths at foot and top, its top


def half(z):
    return B0 + (B1 - B0) * (z - TOP) / (ZT - TOP)


bm = K.bm('white')
add_prism(bm, [bm.verts.new(PL.p(TX + u * B0, TY + v * B0, TOP - 0.2)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
          [bm.verts.new(PL.p(TX + u * B1, TY + v * B1, ZT)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
for z in (12.0, 20.0, 28.0, 36.0):                                  # the stair's little windows
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
        h = half(z)
        K.opening('dark', TX + nx * h, TY + ny * h, z, 0.7, 1.3, nx, ny, 'round', 0.3)
K.opening('door', TX, TY - B0, TOP, 1.4, 2.5, 0.0, -1.0, 'round', 0.3)
K.box('white', TX - B1 - 0.35, TY - B1 - 0.35, TX + B1 + 0.35, TY + B1 + 0.35, ZT, ZT + 0.6)                       # the cornice
K.box('concrete', TX - B1 - 1.3, TY - B1 - 1.3, TX + B1 + 1.3, TY + B1 + 1.3, ZT + 0.6, ZT + 0.85)                 # the gallery
GR = B1 + 1.2
GRAIL = rect(TX - GR, TX + GR, TY - GR, TY + GR)
for (ax, ay), (bx, by) in zip(GRAIL, GRAIL[1:] + GRAIL[:1]):
    for k in range(6):                                              # its railing's posts
        t = k / 6
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        K.box('iron', px - 0.05, py - 0.05, px + 0.05, py + 0.05, ZT + 0.85, ZT + 1.9)
K.band('iron', GRAIL, ZT + 1.8, ZT + 1.95, 0.1)
lathe('lanternBase', M['sgWhite'], [(1.9 * S, 0.0), (1.9 * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(TX, TY, ZT + 0.85), segs=16)
lathe('lantern', M['sgLantern'], [(1.6 * S, 0.0), (1.6 * S, 2.6 * S), (0.0, 2.6 * S)], PL.p(TX, TY, ZT + 1.85), segs=16)
for k in range(8):                                                  # its glazing bars
    a = 2 * math.pi * k / 8
    K.box('iron', TX + 1.62 * math.cos(a) - 0.06, TY + 1.62 * math.sin(a) - 0.06, TX + 1.62 * math.cos(a) + 0.06, TY + 1.62 * math.sin(a) + 0.06,
          ZT + 1.85, ZT + 4.45)
lathe('lanternDome', M['sgDome'], [(1.95 * S, 0.0), (1.85 * S, 0.5 * S), (1.4 * S, 1.2 * S), (0.7 * S, 1.65 * S), (0.0, 1.8 * S)], PL.p(TX, TY, ZT + 4.45), segs=24, smooth=True)
K.blob('iron', TX, TY, ZT + 6.5, 0.3)
K.box('iron', TX - 0.04, TY - 0.04, TX + 0.04, TY + 0.04, ZT + 6.2, ZT + 8.0)

# ------------------------------------------------------------------ the crew quarters, joined to the tower, their veranda; the water tanks
QX0, QX1, QY0, QY1, QH = -12.0, 2.4, -20.0, -7.0, 7.4
K.box('white', QX0, QY0, QX1, QY1, TOP - 0.2, TOP + QH)
K.band('white', rect(QX0, QX1, QY0, QY1), TOP + QH, TOP + QH + 0.8, -0.25)
K.band('trim', rect(QX0, QX1, QY0, QY1), TOP + QH - 0.5, TOP + QH, 0.15)
for x in (-9.6, -5.6, -1.6):
    K.window(x, QY0, TOP + 4.6, 1.3, 1.6, 0.0, -1.0, frame='trim', glass='glass', depth=0.25)
    K.window(x, QY0, TOP + 0.9, 1.3, 1.6, 0.0, -1.0, frame='trim', glass='glass', depth=0.25)
for y in (-17.0, -13.5, -10.0):
    K.window(QX0, y, TOP + 4.6, 1.3, 1.6, -1.0, 0.0, frame='trim', glass='glass', depth=0.25)
    K.window(QX0, y, TOP + 0.9, 1.3, 1.6, -1.0, 0.0, frame='trim', glass='glass', depth=0.25)
K.box('white', QX0 - 0.3, QY0 - 2.6, QX1 - 1.0, QY0, TOP + 3.3, TOP + 3.6)                      # the veranda's roof on its posts
for x in (-11.6, -7.8, -4.0, -0.4):
    K.box('white', x - 0.2, QY0 - 2.4, x + 0.2, QY0 - 2.0, TOP, TOP + 3.3)
for tx, ty, tr, th in ((10.0, -18.5, 1.7, 3.2), (10.5, -8.5, 1.4, 2.8)):
    cylinder(f'tank{tx:.0f}', M['sgTank'], tr * S, th * S, PL.p(tx, ty, TOP), segs=24)

# ------------------------------------------------------------------ the jetty across the reef flat to the drop-off, a dive boat at its head
JX, JW, JY0, JY1, JZ = -3.0, 1.3, PY0 - 1.5, -41.0, 1.2
K.box('deck', JX - JW, JY1, JX + JW, JY0, JZ, JZ + 0.22)
K.box('deck', JX - 6.0, JY1 - 3.0, JX + 4.0, JY1, JZ, JZ + 0.22)      # its head
for y in range(int(JY1), int(JY0), 3):
    for x in (JX - JW + 0.2, JX + JW - 0.2):
        K.box('pile', x - 0.15, y - 0.15, x + 0.15, y + 0.15, -4.2, JZ)
for x in (JX - 5.6, JX - 1.0, JX + 3.6):
    for y in (JY1 - 2.7, JY1 - 0.3):
        K.box('pile', x - 0.15, y - 0.15, x + 0.15, y + 0.15, -4.2, JZ + 0.6)
for y in (JY0 - 4.0, JY0 - 8.0, JY0 - 12.0, JY1 + 1.0):                # a rail along one side
    K.box('iron', JX + JW - 0.12, y - 0.04, JX + JW - 0.04, y + 0.04, JZ + 0.22, JZ + 1.2)
K.box('iron', JX + JW - 0.12, JY1 + 0.5, JX + JW - 0.04, JY0 - 3.5, JZ + 1.15, JZ + 1.25)

B = Kit(PL)
bx, by, length, beam = JX - 13.5, JY1 - 4.6, 15.0, 4.2               # the dive boat alongside the jetty's head
hull = [(bx - length / 2, by - beam / 2), (bx + length * 0.25, by - beam / 2), (bx + length / 2, by), (bx + length * 0.25, by + beam / 2), (bx - length / 2, by + beam / 2)]
B.solid('hull', hull, -0.4, 1.0)
B.band('blue', hull, 0.2, 0.55, 0.03)
B.box('hull', bx - length * 0.42, by - beam * 0.38, bx + length * 0.12, by + beam * 0.38, 1.0, 3.2)        # its cabin, the upper deck
B.box('dark', bx - length * 0.4, by - beam * 0.38 - 0.05, bx + length * 0.1, by - beam * 0.38, 1.9, 2.6)
B.box('hull', bx - length * 0.42, by - beam * 0.42, bx - length * 0.05, by + beam * 0.42, 3.2, 3.35)
B.box('hull', bx - length * 0.2, by - beam * 0.25, bx + length * 0.02, by + beam * 0.25, 3.35, 5.0)
B.box('dark', bx - length * 0.19, by - beam * 0.25 - 0.05, bx + length * 0.01, by - beam * 0.25, 4.0, 4.6)

# ------------------------------------------------------------------ people
SPOTS = [(-8.0, -22.0, TOP), (8.0, -21.0, TOP), (-2.0, -9.0, TOP + QH), (JX + 0.3, -31.0, JZ + 0.22), (JX - 3.5, JY1 - 1.5, JZ + 0.22),
         (bx - 3.0, by + 0.5, 1.0), (bx + 2.0, by - 0.6, 1.0)]
K.people(SPOTS, PL.people_scale(1.5), seed=1955)


def on_flat(X, Y):
    """Open reef flat: behind the crest, short of the lagoon's rubble, clear of the platform and the jetty."""
    if PL.r(X, Y) > PL.reach - 3.0 or ell(X, Y, *OUT, 0.05, 1.3) > -5.0 or -ell(X, Y, *LAG, 0.08, 4.1) > -4.0:
        return False
    if PX0 - 3.0 < X < PX1 + 3.0 and PY0 - 4.0 < Y < PY1 + 3.0:
        return False
    return not (JX - 8.0 < X < JX + 6.0 and Y < PY0)


TONES = ['coralO', 'coralR', 'coralG']
placed = 0
while placed < 75:                                                   # coral heads on the flat: clusters of mounds in mixed tones, sand between
    cx, cy = rng.uniform(-PL.reach, PL.reach), PL.oy + rng.uniform(-PL.reach, PL.reach)
    if not on_flat(cx, cy):
        continue
    placed += 1
    main = rng.choice(TONES)
    for _ in range(rng.randint(5, 13)):
        hx, hy = cx + rng.gauss(0.0, 2.2), cy + rng.gauss(0.0, 2.2)
        if on_flat(hx, hy):
            r = rng.uniform(0.5, 1.5)
            K.blob(main if rng.random() < 0.7 else rng.choice(TONES), hx, hy, seabed(hx, hy) + r * 0.15, r, squat=0.55)

K.build({'coralO': M['sgCoralO'], 'coralR': M['sgCoralR'], 'coralG': M['sgCoralG'], 'concrete': M['sgConcrete'], 'stain': M['sgStain'], 'white': M['sgWhite'], 'trim': M['sgTrim'], 'glass': M['sgGlass'], 'iron': M['sgIron'],
         'door': M['sgDoor'], 'dark': M['sgDark'], 'deck': M['sgDeck'], 'pile': M['sgPile']})
B.build({'hull': M['sgHull'], 'blue': M['sgHullBlue'], 'dark': M['sgDark']}, name='boat')
render('sanganeb-and-dungonab-bay-sanganeb')
