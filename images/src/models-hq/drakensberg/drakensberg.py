# The Amphitheatre of the Drakensberg in the high-quality look (hq.py, parts.py), laid out in metres but the
# wall drawn at about a sixteenth of its height, as a museum model cut from the escarpment: the curve of the
# basalt wall filling the tile, built of lava flows of different thicknesses one over another, their ledges
# coming and going, deep gullies cut back into it at uneven spacing with buttresses of different widths
# between, collapse scars of fresh paler rock with their debris below, the flows in turn split into columns
# or massive and blocky, the rock brown-grey with ochre and pale lichen and streaked dark where the water
# runs; its crest ragged, rising to the Eastern Buttress near the left-hand end and dipping to a col behind
# the Sentinel, a tower of its own near the right-hand end; both ends breaking down inside the base in
# ragged steps of rock, with scree and fallen blocks below and the slopes running on round them to the
# edge; the thin strip of tussock grass and rock on top, cut behind; the Tugela crossing it into its cleft
# and falling in six bright white stages from ledge to ledge, spray drifting off each step and a mist cloud
# at its foot, then leaving through a gorge and meandering down the slopes over riffles between boulders and
# out over the edge; the chain ladders up a cleft, flow by flow, with hikers on them and on the path
# zigzagging up to their foot, and walkers by the falls on top; the short band of grassy slopes below the
# wall, tufted, with outcrops of rock, bush in the gullies, clumps of protea in flower and fallen blocks of
# basalt.
# The ground is one piece with the base (ground_tile): its side cut through beds of basalt under the soil,
# the river running out over the edge.
# Run: blender -b --factory-startup -P drakensberg.py -- drakensberg-1024.png 1024 drakensberg.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise
import numpy as np

setup(base=False)
PL = Plan(0.024)
S = PL.S
rng = random.Random(4411)

TOP = 72.0                                     # the crest over the valley floor (the real wall is 1,200 m)
FOOT = 14.0                                    # where the sheer wall starts over its grassy slopes
BEDS = (14.0, 29.0, 35.0, 47.0, 52.0, 63.0, 72.0)   # the lava flows, bottom to top, each its own thickness
CV, R0 = -95.0, 90.0                           # the middle of the amphitheatre's curve, and how far round it the wall runs
STRIP = 11.0                                   # how deep the strip of plateau on top is, behind the wall's foot line
FALLS_S, LADDER_S, SENTINEL_S, EAST_S = 16.0, 29.0, 46.0, -35.0   # where along the wall (metres from its middle) things are
WALL_L, WALL_R, FADE = -41.0, 40.0, 10.0      # where the escarpment starts to break down at each end, and over how far
FALLS, LADDER = FALLS_S / R0, LADDER_S / R0
GULLIES = ((-26.0, 4.0, 5.0), (-12.0, 2.0, 5.0), (5.0, 4.0, 7.0), (FALLS_S, 3.5, 7.0), (LADDER_S, 3.0, 5.0),
           (39.0, 2.5, 6.0))                           # along the wall, half their width, how deep
BUTTRESSES = ((EAST_S, 6.0, 6.0), (-18.0, 5.0, 4.5), (-3.0, 3.0, 2.5), (11.0, 2.0, 2.0), (22.0, 3.0, 3.0), (34.0, 3.0, 3.0))
SCARS = ((-20.0, 41.0, 3.5, 7.0, 1.2), (8.0, 57.0, 2.8, 5.0, 1.0), (37.0, 30.0, 3.0, 6.0, 1.1))   # along, height, half sizes, depth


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


def basalt(name, base, light, lichen=0.5):
    """Basalt: brown-grey in thin beds, each its own shade, with patches of ochre and of pale lichen,
    streaked dark where the water runs, and dark in its hollows."""
    mat = material(name, base, 0.85, vary=light, vary_scale=10, bump=0.7, bump_scale=400)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    bed = n.new('ShaderNodeMath')
    bed.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], bed.inputs[0])
    bed.inputs[1].default_value = 1.0 / (1.6 * S)
    l.new(ranged(mat, noise(mat, 10.0, 0.3), 0.3, 0.7, 0.8), bed.inputs[2])
    fl = n.new('ShaderNodeMath')
    fl.operation = 'FLOOR'
    l.new(bed.outputs[0], fl.inputs[0])
    wn = n.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '1D'
    l.new(fl.outputs[0], wn.inputs['W'])
    mix_in(mat, ranged(mat, wn.outputs['Value'], 0.3, 1.0, 0.3), '#4e463e')
    mix_in(mat, ranged(mat, noise(mat, 7.0, 1.0), 0.6, 0.7, lichen), '#957445')
    mix_in(mat, ranged(mat, noise(mat, 4.0, 1.0, 4.0), 0.62, 0.7, 0.7 * lichen), '#8e8c7c')
    streak = n.new('ShaderNodeMath')
    streak.operation = 'MULTIPLY'
    l.new(ranged(mat, noise(mat, 3.0, 16.0), 0.57, 0.66, 0.75), streak.inputs[0])
    l.new(ranged(mat, noise(mat, 14.0, 2.0), 0.4, 0.55, 1.0), streak.inputs[1])
    mix_in(mat, streak.outputs[0], '#2f2a25')
    return cavity(mat, 0.05, 0.28)


def grass(name, base, light, dry, lush):
    """Grassland: short grass in tufts, paler and drier in patches, lusher in the hollows."""
    mat = material(name, base, 0.95, vary=light, vary_scale=14, bump=0.9, bump_scale=900)
    mix_in(mat, ranged(mat, noise(mat, 9.0), 0.55, 0.68, 0.5), dry)
    mix_in(mat, ranged(mat, noise(mat, 5.0), 0.58, 0.7, 0.45), lush)
    mix_in(mat, ranged(mat, noise(mat, 0.35, 1.0, 6.0), 0.5, 0.62, 0.45), lush)
    return mat


def falling(name, alpha, glow):
    """Falling water: bright white, streaked pale grey down its length, `alpha` of it opaque."""
    mat = material(name, '#f7f9f8', 0.35, vary='#edf1ef', vary_scale=40, emission=('#ffffff', glow))
    mix_in(mat, ranged(mat, noise(mat, 0.8, 12.0, 1.5), 0.45, 0.6, 0.45), '#c4cdce')
    mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = alpha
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


M['dkBasalt'] = basalt('dkBasalt', '#6a5f53', '#74695c')
M['dkFresh'] = basalt('dkFresh', '#8a7762', '#94816b', 0.15)
M['dkRock'] = basalt('dkRock', '#665c51', '#6f6559')
M['dkGrass'] = grass('dkGrass', '#6a8a3c', '#77964a', '#a39e62', '#52702e')
M['dkLedge'] = grass('dkLedge', '#6f8a3f', '#7b934a', '#9a9a5e', '#55702f')
M['dkPlateau'] = grass('dkPlateau', '#8a8a4c', '#969455', '#b0a56c', '#66743a')
M['dkPath'] = material('dkPath', '#a39276', 0.95, vary='#958568', vary_scale=8, bump=0.5, bump_scale=600)
M['dkDebris'] = cavity(material('dkDebris', '#8a8174', 0.95, vary='#978d7f', vary_scale=4, bump=1.0, bump_scale=900), 0.02, 0.6)
M['dkRiver'] = material('dkRiver', '#4b7a80', 0.06, vary='#406d76', vary_scale=10, bump=0.15, bump_scale=60, coat=0.4)
M['dkWhite'] = material('dkWhite', '#e8eeec', 0.5, vary='#d3dcdb', vary_scale=30, bump=0.4, bump_scale=200)
M['dkCut'] = cavity(material('dkCut', '#5f564d', 0.9, vary='#544c44', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['dkCut2'] = cavity(material('dkCut2', '#4c453e', 0.9, vary='#433d37', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['dkCut3'] = cavity(material('dkCut3', '#6f665a', 0.9, vary='#655c51', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['dkSoil'] = material('dkSoil', '#523e2c', 0.95, vary='#463526', vary_scale=30, bump=0.8, bump_scale=400)
M['dkRiverCut'] = material('dkRiverCut', '#2d4a50', 0.3, coat=0.3)
M['dkFall'] = falling('dkFall', 0.97, 0.35)
M['dkVeil'] = falling('dkVeil', 0.5, 0.2)
M['dkMist'] = spray('dkMist', 0.28)
M['dkDrift'] = spray('dkDrift', 0.12)
M['dkFoam'] = material('dkFoam', '#f2f2ee', 0.5, vary='#e2e2dc', vary_scale=40)
M['dkBoulder'] = cavity(material('dkBoulder', '#615a51', 0.85, vary='#6b6358', vary_scale=30, bump=0.8, bump_scale=300), 0.02, 0.5)
M['dkProtea'] = material('dkProtea', '#6b7d58', 0.8, vary='#7a8b63', vary_scale=40, bump=0.6, bump_scale=300)
M['dkFlower'] = material('dkFlower', '#e3c3ad', 0.7, vary='#efdccb', vary_scale=60)
M['dkBush'] = material('dkBush', '#3e5a2c', 0.85, vary='#486634', vary_scale=40, bump=0.6, bump_scale=300)
M['dkTussock'] = material('dkTussock', '#7d8a45', 0.95, vary='#8a9150', vary_scale=20, bump=0.8, bump_scale=600)
M['dkBark'] = material('dkBark', '#54473a', 0.9)
M['dkSteel'] = material('dkSteel', '#5d636a', 0.45, metallic=0.6)


# ------------------------------------------------------------------ the plan: u across, v away from the camera
def xy(u, v):
    return 0.7071 * (u + v), 0.7071 * (v - u)


def uv(x, y):
    return 0.7071 * (x - y), 0.7071 * (x + y)


def P(u, v, z):
    return PL.p(*xy(u, v), z)


def nz2(u, v, f, seed):
    return mnoise.noise(Vector((u * f, v * f, seed)))


def polar(u, v):
    """A point's angle round the amphitheatre's curve and its distance from the curve's middle."""
    return math.atan2(u, v - CV), math.hypot(u, v - CV)


def at(phi, rho):
    """The point at an angle round the curve and a distance from its middle."""
    return rho * math.sin(phi), CV + rho * math.cos(phi)


def cliff_base(phi):
    """How far from the curve's middle the wall's foot line runs, in broad bays."""
    return R0 + 2.5 * math.sin(5.0 * phi + 0.5) + 1.5 * mnoise.noise(Vector((phi * R0 * 0.05, 0.0, 7.0)))


def cliff_foot(phi):
    """The foot line with the buttresses standing out from it, each its own width."""
    s = phi * R0
    return cliff_base(phi) - sum(o * (1 - sst(0.5 * h, h + 3.0, abs(s - bs))) for bs, h, o in BUTTRESSES)


def cliff_r(phi):
    """The foot line with the gullies and clefts cut back into it."""
    s = phi * R0
    return cliff_foot(phi) + sum(d * (1 - sst(0.3 * h, h, abs(s - gs))) for gs, h, d in GULLIES)


def over_end(s):
    """How far past either end of the escarpment a point `s` metres along it is (0 between them)."""
    return max(WALL_L - s, s - WALL_R, 0.0)


def stands(s):
    """How much of the escarpment's height stands `s` metres along it: all of it between its ends, past
    them breaking down in ragged steps of fallen rock to nothing."""
    over = over_end(s)
    if over == 0.0:
        return 1.0
    k = max(0.0, 1 - over / FADE)
    q = k * (3.0 + 0.35 * mnoise.noise(Vector((s * 0.3, 0.0, 41.0))))
    i = min(int(q), 2)
    lo, hi = LEVELS[i], LEVELS[i + 1]                                     # broken steps, each its own height
    return min(1.0, (lo + (hi - lo) * sst(0.6, 1.0, q - i)) * (1 + 0.06 * mnoise.noise(Vector((s * 1.3, 0.0, 43.0)))))


LEVELS = (0.0, 0.22, 0.5, 1.0)


def crest(phi):
    """The height of the wall's ragged crest: notched over the gullies, rising to the Eastern Buttress,
    dipping to a col behind the Sentinel, breaking down past the ends."""
    s = phi * R0
    return FOOT + (crest0(s) - FOOT) * stands(s)


def crest0(s):
    """The crest's height before the ends break it down."""
    z = TOP + 2.0 * mnoise.noise(Vector((s * 0.06, 0.0, 21.0))) + 2.2 * max(0.0, mnoise.noise(Vector((s * 0.45, 0.0, 22.0))))
    z -= sum(0.9 * d * (1 - sst(0.3 * h, 1.6 * h, abs(s - gs))) for gs, h, d in GULLIES)
    return z + 10.0 * (1 - sst(5.0, 14.0, abs(s - EAST_S))) - 12.0 * (1 - sst(4.0, 11.0, abs(s - SENTINEL_S)))


def bed(b, s):
    """The height of the top of a flow, `s` metres along the wall: never quite level."""
    return b + 1.5 * mnoise.noise(Vector((s * 0.015, b, 11.0)))


def beds_at(phi):
    """The flows' tops and bottoms up the wall at the angle phi."""
    return [BEDS[0]] + [bed(b, phi * R0) for b in BEDS[1:-1]] + [crest(phi)]


def scar_in(s, z, ss, zs, hw, hh):
    """How far inside one collapse scar a point on the face is: a ragged tear, wide at its foot."""
    t = (z - zs) / hh
    w = hw * (1 - 0.35 * t)
    return 1 - ((s - ss) / w) ** 2 - t * t + 0.5 * mnoise.noise(Vector((s * 0.35, z * 0.3, ss)))


def scar(s, z):
    """How deep into a collapse scar a point on the face is, 0 to 1."""
    return max(max(0.0, scar_in(s, z, ss, zs, hw, hh)) for ss, zs, hw, hh, _ in SCARS)


def out(phi, z):
    """How far the wall's face stands out in front of its foot line at the height z: each flow standing
    out over the one above at a ledge that comes and goes, here and there weathered back under its base,
    jutting or set back along its length, the thick flows split into columns and the thin ones massive
    and blocky; scooped out at the collapse scars; the foot buried in the slope."""
    s = phi * R0
    o = 1.5 + max(0.0, FOOT - z)
    for b0 in BEDS[1:-1]:
        b = bed(b0, s)
        o += max(0.0, 0.5 + 2.4 * mnoise.noise(Vector((s * 0.05, b0, 3.0)))) * (1 - sst(b, b + 0.6, z))
        o -= 0.7 * max(0.0, mnoise.noise(Vector((s * 0.07, b0, 4.0)))) * (sst(b + 0.6, b + 0.8, z) - sst(b + 1.4, b + 1.8, z))
    k = sum(1 for b0 in BEDS[1:-1] if z > bed(b0, s) + 0.3)
    o += 0.9 * mnoise.noise(Vector((s * 0.03, k, 13.0)))
    if k in (0, 4):
        c = s / 1.8 + 0.5 * mnoise.noise(Vector((s * 0.15, k, 5.0)))
        o += 0.3 * abs(c % 1.0 - 0.5) * 2
    else:
        o += 0.6 * mnoise.noise(Vector((s * 0.22, z * 0.25, k + 9.0)))
    o -= sum(dp * sst(0.0, 0.7, scar_in(s, z, ss, zs, hw, hh)) for ss, zs, hw, hh, dp in SCARS)
    return max(o, 0.2)


def foot_d(phi, rho):
    """How far out in front of the wall's foot a point is, the spurs below the buttresses fading out down
    the slope."""
    d = cliff_base(phi) - rho
    return d - (cliff_base(phi) - cliff_foot(phi)) * (1 - sst(4.0, 26.0, d))


def seg_d(u, v, pts):
    """How far a point is from a polyline."""
    best = 1e9
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        best = min(best, math.hypot(u - u0 - t * du, v - v0 - t * dv))
    return best


# ------------------------------------------------------------------ the river's course, and a field of how far each point is from it
FALL_FOOT = at(FALLS, cliff_r(FALLS) - out(FALLS, FOOT) - 1.5)
RIVER_END = (-6.0, -70.0)
RIVER = []
for k in range(81):
    t = k / 80
    L = math.hypot(RIVER_END[0] - FALL_FOOT[0], RIVER_END[1] - FALL_FOOT[1])
    nu, nv = -(RIVER_END[1] - FALL_FOOT[1]) / L, (RIVER_END[0] - FALL_FOOT[0]) / L
    off = 8.0 * math.sin(2 * math.pi * 1.4 * t + 0.4) * sst(0.0, 0.35, t) + 2.5 * mnoise.noise(Vector((t * 5.0, 0.0, 31.0)))
    RIVER.append((FALL_FOOT[0] + (RIVER_END[0] - FALL_FOOT[0]) * t + off * nu, FALL_FOOT[1] + (RIVER_END[1] - FALL_FOOT[1]) * t + off * nv))
GRID = np.arange(-64.0, 64.01, 0.4)
GU, GV = np.meshgrid(GRID, GRID, indexing='ij')
RD, RT = np.full(GU.shape, 1e9), np.zeros(GU.shape)
for i, ((u0, v0), (u1, v1)) in enumerate(zip(RIVER, RIVER[1:])):
    du, dv = u1 - u0, v1 - v0
    t = np.clip(((GU - u0) * du + (GV - v0) * dv) / (du * du + dv * dv), 0.0, 1.0)
    d = np.hypot(GU - u0 - t * du, GV - v0 - t * dv)
    closer = d < RD
    RD[closer] = d[closer]
    RT[closer] = (i + t[closer]) / (len(RIVER) - 1)


def river_at(u, v):
    """How far a point is from the river's line, its banks ragged, and how far down its course (0 at the
    falls, 1 at the edge) the nearest point is, read off the field."""
    fu, fv = (u - GRID[0]) / 0.4, (v - GRID[0]) / 0.4
    i, j = min(max(int(fu), 0), len(GRID) - 2), min(max(int(fv), 0), len(GRID) - 2)
    a, b = min(max(fu - i, 0.0), 1.0), min(max(fv - j, 0.0), 1.0)
    d = (RD[i, j] * (1 - a) + RD[i + 1, j] * a) * (1 - b) + (RD[i, j + 1] * (1 - a) + RD[i + 1, j + 1] * a) * b
    return d + 0.5 * nz2(u, v, 0.35, 12.0), RT[i + round(a), j + round(b)]


def river_hw(t):
    """The river's half-width down its course, widening as it goes."""
    return 1.6 + 1.2 * t + 0.4 * mnoise.noise(Vector((t * 9.0, 0.0, 33.0)))


def river_cut(d, t):
    """How deep the river's bed is cut at a distance d from its line: a gorge with steep sides where it
    leaves the foot of the wall, a shallow bed with low banks further down."""
    gorge = 1 - sst(0.1, 0.32, t)
    hw = river_hw(t)
    return (0.9 + 4.0 * gorge) * (1 - sst(hw * (0.5 + 0.4 * gorge), hw + 1.6 - 0.9 * gorge, d))


PRIVER = [at(FALLS + 0.01, cliff_base(FALLS) + STRIP + 3.0), at(FALLS, cliff_r(FALLS) - 1.0)]   # the Tugela across the plateau strip
ZIGZAG = [at(LADDER + lat / (R0 - d), cliff_r(LADDER) - d) for d, lat in ((24.0, 0.0), (19.0, 3.0), (14.0, -3.0), (10.0, 2.5), (6.5, -2.5), (4.0, 0.0))]
PATH = [(44.0, -60.0), (38.0, -46.0), (32.0, -34.0), (28.0, -22.0)] + ZIGZAG   # up the slope to the ladders


def slope(u, v, phi, d):
    """The ground in front of the wall's foot line, `d` metres out: the grassy slopes falling from the
    wall to the valley floor, ribbed by spurs and cut by drainage gullies below the wall's."""
    z = 2.5 + (FOOT + 1.0 - 2.5) * (1 - sst(2.0, 40.0, d)) ** 1.2
    s = phi * R0
    z -= sum(2.0 * (1 - sst(0.5 * h, h + 3.0, abs(s - gs))) for gs, h, _ in GULLIES) * sst(3.0, 8.0, d) * (1 - sst(25.0, 40.0, d))
    return z + 1.2 * nz2(u, v, 0.05, 3.0) + 0.4 * nz2(u, v, 0.2, 5.0)


def height(u, v):
    phi, rho = polar(u, v)
    rr = rho - cliff_r(phi)
    z = slope(u, v, phi, foot_d(phi, rho)) - 5.0 * sst(2.0, 16.0, over_end(phi * R0))   # the land falling away round the ends
    if rr > 0.0 and stands(phi * R0) > 0.0:                             # up the wall's hidden back to the strip on top, cut behind
        back = rho - cliff_base(phi) - STRIP
        z += max(0.0, crest(phi) + 0.3 * nz2(u, v, 0.2, 4.0) - z) * sst(0.0, 1.0, rr) * (1 - sst(0.0, 2.0, back))
        z -= 0.6 * (1 - sst(0.8, 1.6, seg_d(u, v, PRIVER)))
    d, t = river_at(u, v)
    return z - river_cut(d, t)


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    phi, rho = polar(u, v)
    rr = rho - cliff_r(phi)
    d, t = river_at(u, v)
    if d < river_hw(t) - 0.2 or (rr > 0.0 and seg_d(u, v, PRIVER) < 1.0):
        return 5 if nz < 0.85 else 4                                    # the river, white where it tumbles
    if seg_d(u, v, PATH) < 0.8:
        return 3
    s, fd = phi * R0, foot_d(phi, rho)
    top = rr > 0.0 and stands(s) > 0.0 and rho < cliff_base(phi) + STRIP + 1.0   # on the escarpment, not the land round or behind it
    if nz < 0.6:
        return 2 if top or nz < 0.45 else 6                             # bare rock, and scree on the steepest slopes
    if top:
        return 2 if nz2(u, v, 0.15, 5.0) > 0.35 or stands(s) < 1.0 else 1   # the strip on top: tussock grass and rock; its broken ends rock
    if over_end(s) > 0.0 and -2.0 < fd < 14.0 + 4.0 * nz2(u, v, 0.1, 8.0) and nz2(u, v, 0.3, 10.0) > -0.2:
        return 6                                                        # scree spilling from the broken ends
    for ss, _, hw, _, _ in SCARS:                                       # the pale debris fanning out below the scars
        if abs(s - ss) < hw + 0.3 * fd and fd < 16.0 + 4.0 * nz2(u, v, 0.1, 9.0):
            return 6
    return 2 if nz2(u, v, 0.12, 6.0) > 0.55 and over_end(s) == 0.0 else 0


def side(z, x, y):
    """Soil under the turf; below it beds of basalt of three shades; the river's cut where it leaves."""
    u, v = uv(x / S, y / S)
    d, t = river_at(u, v)
    if d < river_hw(t) + 0.5 and z > world_h(x, y) - 1.0 * S:
        return 11
    if z > world_h(x, y) - 1.5 * S:
        return 8
    zm = z / S + 1.5 * nz2(u, v, 0.04, 6.0)
    return (7, 9, 10, 9, 7, 10)[sum(1 for b in BEDS[1:-1] if zm > b)]          # a shade for each flow, as on the wall


land = ground_tile(world_h, [M['dkGrass'], M['dkPlateau'], M['dkRock'], M['dkPath'], M['dkRiver'], M['dkWhite'], M['dkDebris'], M['dkCut'],
                             M['dkSoil'], M['dkCut2'], M['dkCut3'], M['dkRiverCut']], pick, rings=360, segs=1100, side=side, side_rows=80)
K = Kit(PL)


# ------------------------------------------------------------------ the wall
def lip_dip(phi):
    """How far the wall's brink drops where the river goes over it."""
    return 0.6 * (1 - sst(1.0, 2.0, abs(phi - FALLS) * R0))


NR = 250                                                                # rows up each column, from the buried foot to the brink


def wall_column(phi):
    """The wall's face up one column, its brink and the strip back over the top to the plateau."""
    rf = cliff_r(phi)
    z0, z1 = FOOT - 7.0, crest(phi) - lip_dip(phi)
    pts = [(*at(phi, rf - out(phi, z0 + (z1 - z0) * j / (NR - 1))), z0 + (z1 - z0) * j / (NR - 1)) for j in range(NR)]
    u, v = at(phi, rf + 1.5)
    return pts + [(u, v, height(u, v) + 0.02)]


DPHI = 0.45 / R0
cols = []
for direction in (1, -1):
    k = 0 if direction == 1 else 1
    while True:
        if stands(direction * k * DPHI * R0) == 0.0:                     # the escarpment's end, inside the base
            break
        col = wall_column(direction * k * DPHI)
        if max(PL.r(*xy(u, v)) for u, v, _ in col) > PL.reach - 0.4:
            break
        cols.append((direction * k * DPHI, col))
        k += 1
cols.sort()
WALL = bmesh.new()
grid = [[WALL.verts.new(P(*p)) for p in col] for _, col in cols]
for (phi, col), a_, b_ in zip(cols, grid, grid[1:]):
    for j in range(len(a_) - 1):
        f = WALL.faces.new((a_[j], b_[j], b_[j + 1], a_[j + 1]))
        f.normal_update()
        if j == len(a_) - 2:                                            # the strip back over the top: tussock grass, or the river
            f.material_index = 3 if abs(phi - FALLS) * R0 < 1.4 else (2 if f.normal.z > 0.6 else 0)
        elif scar(phi * R0, col[j][2]) > 0.2 + 0.35 * mnoise.noise(f.calc_center_median() * 25.0):   # the fresh rock of the collapse scars
            f.material_index = 4
        elif abs(f.normal.z) > 0.6 and mnoise.noise(f.calc_center_median() * 15.0) > -0.15:   # grass on the ledges, in patches
            f.material_index = 1
for (phi, col), a_ in ((cols[0], grid[0]), (cols[-1], grid[-1])):     # the rock closing each end, back to the ground behind
    bu, bv = col[-1][0], col[-1][1]
    back_ = [WALL.verts.new(P(bu, bv, p[2])) for p in col[:-1]]
    for j in range(len(back_) - 1):
        WALL.faces.new((a_[j], a_[j + 1], back_[j + 1], back_[j]))
    WALL.faces.new((a_[-2], a_[-1], back_[-1]))
multi('dkWall', WALL, [M['dkBasalt'], M['dkLedge'], M['dkPlateau'], M['dkRiver'], M['dkFresh']], smooth=False)


# ------------------------------------------------------------------ the Sentinel
def sentinel(s_mid, hx, hv, z_top, seed):
    """The Sentinel: a tower of basalt standing out at the wall's end, an angular block in plan with sharp
    arêtes, fluted by its columns, stepping back a little at the flows' tops, its crest ragged."""
    sr = random.Random(seed)
    phi = s_mid / R0
    cu, cv = at(phi, cliff_r(phi) - hv + 1.0)
    tu, tv, ru, rv = math.cos(phi), -math.sin(phi), math.sin(phi), math.cos(phi)   # along the wall, and out from its middle
    corners = [(r * math.cos(a), r * math.sin(a)) for a, r in
               ((math.radians(dg + sr.uniform(-6.0, 6.0)), sr.uniform(0.94, 1.06)) for dg in (20, 75, 105, 160, 195, 228, 312, 345))]
    N = 120

    def reach_of(ca, sa):
        """How far the plan reaches along the direction (ca, sa)."""
        best = 9.0
        for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
            ex, ey = x1 - x0, y1 - y0
            den = ca * ey - sa * ex
            if abs(den) > 1e-9 and -1e-6 <= (x0 * sa - y0 * ca) / den <= 1.0 + 1e-6 and (x0 * ey - y0 * ex) / den > 0.0:
                best = min(best, (x0 * ey - y0 * ex) / den)
        return best

    R = [reach_of(math.cos(2 * math.pi * k / N), math.sin(2 * math.pi * k / N)) for k in range(N)]
    z0 = height(cu, cv) - 4.0
    H = z_top - z0
    rings = []
    for j in range(int(0.95 * H / 0.5)):
        z = z0 + 0.5 * j
        t = (z - z0) / H
        sh = 1.0 + 0.06 * (1 - sst(0.0, 0.25, t)) - 0.08 * t
        ring = []
        for k in range(N):
            a = 2 * math.pi * k / N
            ca, sa = math.cos(a), math.sin(a)
            m = 0.35 * abs((a * 40.0 / (2 * math.pi) + 0.4 * mnoise.noise(Vector((ca, sa, seed + 0.05 * z)))) % 1.0 - 0.5) * 2    # its columns
            m += sum(0.9 * max(0.0, mnoise.noise(Vector((ca * 2.5, sa * 2.5, b0)))) * (1 - sst(bed(b0, s_mid), bed(b0, s_mid) + 0.6, z))
                     for b0 in BEDS[1:-1] if bed(b0, s_mid) > z0)                    # ledges partway round
            m += 0.4 * mnoise.noise(Vector((ca * 2.0, sa * 2.0, seed + 0.1 * z)))
            x_, y_ = max(0.3 * hx, hx * sh * R[k] - m) * ca, max(0.3 * hv, hv * sh * R[k] - m) * sa
            zt = z + 2.5 * sst(0.85, 0.95, t) * max(0.0, mnoise.noise(Vector((ca * 5.0, sa * 5.0, seed + 9.0))))
            ring.append(P(cu + x_ * tu + y_ * ru, cv + x_ * tv + y_ * rv, zt))
        rings.append(ring)
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    c = sum((v_.co for v_ in vs[-1]), Vector()) / N
    top = [sum((vs[-1][(k + j) % N].co for j in range(-7, 8)), Vector()) / 15 for k in range(N)]
    for f_, rise in ((0.75, 0.8), (0.45, 1.4), (0.2, 1.7)):             # its broad summit, strewn with crags
        ring = []
        for p_ in top:
            co = c + (p_ - c) * f_
            ring.append(bm.verts.new(co + Vector((0.0, 0.0, S * (rise + 2.0 * max(0.0, mnoise.noise(co / S * 0.2 + Vector((0.0, 0.0, seed)))))))))
        vs.append(ring)
    for a_, b_ in zip(vs, vs[1:]):
        for k in range(N):
            bm.faces.new((a_[k], a_[(k + 1) % N], b_[(k + 1) % N], b_[k]))
    bm.faces.new(list(reversed(vs[0])))
    apex = bm.verts.new(c + Vector((0.0, 0.0, 1.9 * S)))
    for k in range(N):
        bm.faces.new((vs[-1][k], vs[-1][(k + 1) % N], apex))
    finish('dkSentinel', bm, M['dkBasalt'], smooth_sides=False)


sentinel(SENTINEL_S, 7.5, 6.0, TOP + 5.0, 47)


# ------------------------------------------------------------------ the falls, stage by stage down the cleft
def ribbon(bm, phi, z0, z1, w0, w1, throw, seed):
    """One stage of the falls: a sheet from the ledge's lip at z0 down to z1, w0 wide at the top and w1 at
    the bottom, thrown out from the face as it drops, bulging in its middle, its edges ragged."""
    rho0 = cliff_r(phi) - out(phi, z0 - 0.1) - 0.3
    rows, n = 30, 11
    grid_ = []
    for i in range(rows + 1):
        f = i / rows
        w = w0 + (w1 - w0) * f
        row = []
        for j in range(n):
            t = -1.0 + 2.0 * j / (n - 1)
            s = t * w / 2 + sst(0.6, 1.0, abs(t)) * 0.6 * mnoise.noise(Vector((f * 6.0, t, seed)))
            rho = rho0 - throw * f ** 0.7 - 0.4 * (1 - t * t) * f
            row.append(bm.verts.new(P(*at(phi + s / rho, rho), z0 - (z0 - z1) * f)))
        grid_.append(row)
    for a_, b_ in zip(grid_, grid_[1:]):
        for j in range(n - 1):
            bm.faces.new((a_[j], a_[j + 1], b_[j + 1], b_[j]))
    return at(phi, rho0 - throw - 0.4)


FALL, VEIL = bmesh.new(), bmesh.new()
FOAM, MIST, DRIFT = [], [], []
for k, dphi in enumerate((0.0, 0.016, -0.01, 0.018, -0.008, 0.012)):   # zigzagging from ledge to ledge
    zs_ = beds_at(FALLS + dphi)
    z0, z1 = zs_[6 - k], zs_[5 - k]
    if k == 0:
        z0 -= lip_dip(FALLS + dphi)
    fu, fv = ribbon(FALL, FALLS + dphi, z0, z1 + 0.3, 2.6, 3.4, 1.0, 10.0 + k)
    ribbon(VEIL, FALLS + dphi, z0 - 0.5, z1 + 0.3, 3.8, 5.2, 1.6, 20.0 + k)
    for j in range(6):                                                  # the splash where it lands
        FOAM.append((P(fu + rng.uniform(-1.4, 1.4), fv + rng.uniform(-1.0, 1.0), z1 + 0.3), rng.uniform(0.8, 1.4) * S, 0.6))
    for j in range(5):                                                  # the spray drifting off the step, down the wind to the right
        a = rng.uniform(0.0, 1.0)
        DRIFT.append((P(fu + 1.5 + 5.0 * a, fv - 2.5 - 3.0 * a, z1 + 0.8 + 3.0 * a + rng.uniform(-0.6, 0.6)), (0.7 + 1.0 * a) * S, 0.7))
for j in range(26):                                                     # the mist cloud billowing up at its foot
    a = rng.uniform(0.0, 2 * math.pi)
    r = rng.uniform(0.0, 7.0)
    MIST.append((P(FALL_FOOT[0] + r * math.cos(a), FALL_FOOT[1] - 1.5 + 0.6 * r * math.sin(a), FOOT + rng.uniform(0.0, 9.0) * (1 - 0.6 * r / 7.0)),
                 rng.uniform(1.8, 3.6) * S, 0.8))
finish('dkFallSheets', FALL, M['dkFall'], smooth_all=True)
finish('dkFallVeils', VEIL, M['dkVeil'], smooth_all=True)
blob_cloud('dkMist', M['dkMist'], MIST, subdivisions=3)
blob_cloud('dkDrift', M['dkDrift'], DRIFT, subdivisions=3)


# ------------------------------------------------------------------ the river's riffles and boulders
ICO = bmesh.new()
bmesh.ops.create_icosphere(ICO, subdivisions=1, radius=1.0)
ICO.verts.index_update()
ICO_V = [v.co.copy() for v in ICO.verts]
ICO_F = [[v.index for v in f.verts] for f in ICO.faces]
ICO.free()


def boulder(bm, u, v, r, sr, sz):
    """An angular block of basalt about `r` metres across and `sz` of that high, half sunk in the ground."""
    a = sr.uniform(0.0, math.pi)
    ca, sa = math.cos(a), math.sin(a)
    sx, sy = sr.uniform(0.8, 1.2), sr.uniform(0.6, 1.0)
    z = height(u, v)
    vs = []
    for c in ICO_V:
        x_, y_ = (c.x * sx + sr.uniform(-0.2, 0.2)) * r, (c.y * sy + sr.uniform(-0.2, 0.2)) * r
        vs.append(bm.verts.new(P(u + x_ * ca - y_ * sa, v + x_ * sa + y_ * ca, z + (c.z * sz + sr.uniform(-0.15, 0.15) + 0.1) * r)))
    for f in ICO_F:
        bm.faces.new([vs[i] for i in f])


ROCKS = bmesh.new()
for k in range(12, len(RIVER) - 2, 3):                                  # riffles across the river and boulders in and beside it
    (u0, v0), (u1, v1) = RIVER[k], RIVER[k + 1]
    L = math.hypot(u1 - u0, v1 - v0)
    nu, nv = -(v1 - v0) / L, (u1 - u0) / L
    hw = river_hw(k / (len(RIVER) - 1))
    if PL.r(*xy(u0, v0)) > PL.reach - 4.0:
        continue
    if k % 2:
        for j in range(rng.randint(4, 9)):                               # a riffle: broken water across the stream
            o, a = rng.uniform(-hw, hw), rng.uniform(-1.2, 1.2)
            pu, pv = u0 + o * nu + a * nv, v0 + o * nv - a * nu
            FOAM.append((P(pu, pv, height(pu, pv) + 0.5), rng.uniform(0.25, 0.6) * S, 0.4))
    for side_ in (-1, 1):
        if rng.random() < 0.6:
            o = side_ * (hw + rng.uniform(-0.8, 1.5))
            boulder(ROCKS, u0 + o * nu, v0 + o * nv, rng.uniform(0.6, 1.5), rng, rng.uniform(0.45, 0.7))
blob_cloud('dkFoam', M['dkFoam'], FOAM, subdivisions=2)


# ------------------------------------------------------------------ the chain ladders
def ladder(phi, z0, z1):
    """A steel ladder bolted up the face from z0 to z1, standing clear of the rock."""
    rho = cliff_r(phi) - max(out(phi, z0 + (z1 - z0) * j / 16) for j in range(17)) - 0.35
    u, v = at(phi, rho)
    a = -phi - math.pi / 4                                              # the face's run, as a world angle
    tu, tv = math.cos(phi), -math.sin(phi)
    for side_ in (-0.3, 0.3):
        x, y = xy(u + side_ * tu, v + side_ * tv)
        K.turned_box('steel', x, y, 0.14, 0.14, z0, z1, a)
    x, y = xy(u, v)
    z = z0 + 0.3
    while z < z1:
        K.turned_box('steel', x, y, 0.6, 0.07, z, z + 0.07, a)
        z += 0.4
    return u, v


LZ = beds_at(LADDER)
RUNGS = [ladder(LADDER + 0.008 * (-1) ** k, LZ[k] + 0.3, LZ[k + 1] + 0.4) for k in range(6)]   # a ladder up each flow, zigzagging


# ------------------------------------------------------------------ bush in the gullies, protea clumps, tussocks, outcrops and fallen blocks
def clear(u, v, margin):
    """Whether a spot on the slopes is free of the river, the path, the ladders' foot and the base's edge."""
    phi, rho = polar(u, v)
    d, t = river_at(u, v)
    return (PL.r(*xy(u, v)) < PL.reach - margin and (cliff_r(phi) - rho > out(phi, FOOT) + 1.5 or stands(phi * R0) == 0.0) and d > river_hw(t) + 2.0
            and seg_d(u, v, PATH) > 2.0 and abs(phi - LADDER) * R0 > 5.0)


BUSH, LEAVES, FLOWERS, TUSSOCK = [], [], [], []
for gs, h, _ in GULLIES:                                                # scrub crowding the drainage gullies
    for k in range(40):
        fd = rng.uniform(3.0, 30.0)
        phi = (gs + rng.uniform(-h - 1.0, h + 1.0) * (1 - fd / 45.0)) / R0
        u, v = at(phi, cliff_foot(phi) - fd)
        if clear(u, v, 3.5):
            BUSH.append((P(u, v, height(u, v) + 0.3), rng.uniform(0.9, 1.7) * S, 0.7))
blob_cloud('dkBush', M['dkBush'], BUSH, subdivisions=2)
TRUNKS = bmesh.new()
placed = 0
while placed < 28:                                                     # the proteas, in clumps
    u, v = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, 10.0)
    if not clear(u, v, 8.0):
        continue
    for j in range(rng.randint(3, 7)):
        pu, pv = u + rng.uniform(-4.0, 4.0), v + rng.uniform(-3.0, 3.0)
        if not clear(pu, pv, 4.5):
            continue
        size = rng.uniform(1.8, 3.0)
        z = height(pu, pv)
        lu, lv = rng.uniform(-0.3, 0.3) * size, rng.uniform(-0.3, 0.3) * size
        ring0 = [TRUNKS.verts.new(P(pu + 0.15 * size * math.cos(i * math.pi / 3), pv + 0.15 * size * math.sin(i * math.pi / 3), z - 0.3)) for i in range(6)]
        ring1 = [TRUNKS.verts.new(P(pu + lu + 0.08 * size * math.cos(i * math.pi / 3), pv + lv + 0.08 * size * math.sin(i * math.pi / 3), z + 0.55 * size))
                 for i in range(6)]
        for i in range(6):
            TRUNKS.faces.new((ring0[i], ring0[(i + 1) % 6], ring1[(i + 1) % 6], ring1[i]))
        cu, cv = pu + lu, pv + lv
        for i in range(rng.randint(3, 5)):                             # its crown of grey-green leathery leaves
            LEAVES.append((P(cu + rng.uniform(-0.35, 0.35) * size, cv + rng.uniform(-0.35, 0.35) * size, z + rng.uniform(0.55, 0.85) * size),
                           rng.uniform(0.32, 0.45) * size * S, 0.75))
        for i in range(rng.randint(2, 5)):                             # and its flower heads on top
            a = rng.uniform(0.0, 2 * math.pi)
            FLOWERS.append((P(cu + 0.3 * size * math.cos(a), cv + 0.3 * size * math.sin(a), z + rng.uniform(0.95, 1.1) * size), 0.13 * size * S, 0.9))
    placed += 1
finish('dkProteaStems', TRUNKS, M['dkBark'], smooth_sides=True)
blob_cloud('dkProteaLeaves', M['dkProtea'], LEAVES, subdivisions=2)
blob_cloud('dkProteaFlowers', M['dkFlower'], FLOWERS, subdivisions=1)
for k in range(1400):                                                  # tussocks on the slopes and on the strip on top
    u, v = rng.uniform(-62.0, 62.0), rng.uniform(-62.0, 62.0)
    phi, rho = polar(u, v)
    rr = rho - cliff_r(phi)
    if rr > 2.0 and rho < cliff_base(phi) + STRIP - 1.0 and PL.r(*xy(u, v)) < PL.reach - 1.5 and seg_d(u, v, PRIVER) > 2.0:
        TUSSOCK.append((P(u, v, height(u, v) + 0.1), rng.uniform(0.4, 0.7) * S, 0.6))
    elif rr < 0.0 and clear(u, v, 1.5) and len(TUSSOCK) < 900:
        TUSSOCK.append((P(u, v, height(u, v) + 0.1), rng.uniform(0.35, 0.6) * S, 0.6))
blob_cloud('dkTussocks', M['dkTussock'], TUSSOCK, subdivisions=1)
placed = 0
while placed < 18:                                                     # outcrops of rock breaking through the slopes
    u, v = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, 10.0)
    if not clear(u, v, 6.0):
        continue
    for j in range(rng.randint(3, 5)):
        boulder(ROCKS, u + rng.uniform(-2.5, 2.5), v + rng.uniform(-2.0, 2.0), rng.uniform(1.0, 2.2), rng, rng.uniform(0.28, 0.42))
    placed += 1
placed = 0
while placed < 50:                                                     # blocks fallen from the wall, most below the scars
    if placed < 25:
        ss, _, hw, _, _ = SCARS[placed % 3]
        fd = rng.uniform(2.0, 16.0)
        phi = (ss + rng.uniform(-hw, hw) * (1 + fd / 20.0)) / R0
        u, v = at(phi, cliff_foot(phi) - fd)
    else:
        u, v = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, 10.0)
    if clear(u, v, 4.0):
        boulder(ROCKS, u, v, rng.uniform(0.7, 2.2), rng, rng.uniform(0.45, 0.7))
        placed += 1
for k in range(60):                                                     # blocks fallen from the broken ends
    end = (WALL_L, -1.0) if k % 2 else (WALL_R, 1.0)
    phi = (end[0] + end[1] * rng.uniform(-2.0, FADE + 3.0)) / R0
    u, v = at(phi, cliff_foot(phi) - rng.uniform(-1.0, 12.0))
    if PL.r(*xy(u, v)) < PL.reach - 3.0 and (stands(phi * R0) < 0.4 or cliff_r(phi) - polar(u, v)[1] > out(phi, FOOT) + 1.0):
        boulder(ROCKS, u, v, rng.uniform(0.8, 2.6), rng, rng.uniform(0.45, 0.75))
finish('dkBoulders', ROCKS, M['dkBoulder'], smooth_sides=False)


# ------------------------------------------------------------------ the hikers
spots = [(*xy(u, v), height(u, v)) for u, v in PATH[1:-1:2]]           # up the path to the ladders
spots += [(*xy(u, v), height(u, v)) for u, v in (ZIGZAG[-1], at(LADDER + 0.03, cliff_r(LADDER) - 4.0))]
spots += [(*xy(*RUNGS[k]), LZ[k] + 3.5) for k in (0, 2, 3, 5)]         # on the ladders
for dphi, dr in ((-0.05, 4.0), (-0.035, 6.0), (0.04, 5.0), (0.055, 3.5)):   # by the falls on top
    u, v = at(FALLS + dphi, cliff_r(FALLS + dphi) + dr)
    spots.append((*xy(u, v), height(u, v)))
u, v = at(LADDER + 0.03, cliff_r(LADDER + 0.03) + 4.0)                  # at the top of the ladders
spots.append((*xy(u, v), height(u, v)))
K.people(spots, PL.people_scale(), seed=4411)
K.build({'steel': M['dkSteel']})
render('drakensberg')
