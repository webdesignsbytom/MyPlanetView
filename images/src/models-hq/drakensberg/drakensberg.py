# The Amphitheatre of the Drakensberg in the high-quality look (hq.py, parts.py), laid out in metres but the
# cliff drawn at about a twentieth of its height, as a museum model cut from the escarpment: the curve of the
# basalt wall round the head of the Tugela valley, built of lava flows one over another, each standing out
# over the one above at a grassy ledge and weathered back under an overhang at its base, the flows in turn
# massive and jointed in blocks or split into columns, buttresses standing out between gullies, the rock
# brown-grey with ochre and pale lichen and streaked dark where the water runs; the Tugela coming across the
# grassy plateau and dropping into its cleft in the wall, falling in five stages from ledge to ledge, white
# and streaked, splashing and misting where it lands, then cascading down the slopes into the little river
# winding out across the valley floor; the chain ladders up a cleft in the wall, flow by flow, hikers climbing
# them and the path zigzagging up the slope to their foot, and walkers by the falls on top; the green slopes under the wall, ribbed
# by spurs, with protea bushes in flower and fallen blocks of basalt.
# The ground is one piece with the base (ground_tile): its side cut through beds of basalt under the soil,
# the river running out over the edge.
# Run: blender -b --factory-startup -P drakensberg.py -- drakensberg-1024.png 1024 drakensberg.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.016)
S = PL.S
rng = random.Random(4411)

TOP = 62.0                                     # the plateau's edge over the valley floor (the real wall is 1,200 m)
FOOT = 24.0                                    # where the sheer wall starts over its grassy slopes
BEDS = (24.0, 31.0, 37.5, 44.5, 52.0, 62.0)    # the lava flows, bottom to top
CV, R0 = -110.0, 165.0                         # the middle of the amphitheatre's curve, and how far round it the wall runs
FALLS = 0.06                                   # where round the curve the Tugela drops (radians off the middle)
LADDER = -0.33                                 # and where the chain ladders climb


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


def basalt(name, base, light):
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
    mix_in(mat, ranged(mat, noise(mat, 6.0, 1.0), 0.6, 0.7, 0.5), '#957445')
    mix_in(mat, ranged(mat, noise(mat, 4.0, 1.0, 4.0), 0.62, 0.7, 0.35), '#8e8c7c')
    streak = n.new('ShaderNodeMath')
    streak.operation = 'MULTIPLY'
    l.new(ranged(mat, noise(mat, 2.5, 14.0), 0.57, 0.66, 0.7), streak.inputs[0])
    l.new(ranged(mat, noise(mat, 12.0, 2.0), 0.4, 0.55, 1.0), streak.inputs[1])
    mix_in(mat, streak.outputs[0], '#2f2a25')
    return cavity(mat, 0.04, 0.3)


def grass(name, base, light, dry, lush):
    """Grassland: short grass in tufts, paler and drier in patches, lusher in the hollows."""
    mat = material(name, base, 0.95, vary=light, vary_scale=14, bump=0.9, bump_scale=900)
    mix_in(mat, ranged(mat, noise(mat, 9.0), 0.55, 0.68, 0.5), dry)
    mix_in(mat, ranged(mat, noise(mat, 5.0), 0.58, 0.7, 0.45), lush)
    mix_in(mat, ranged(mat, noise(mat, 0.35, 1.0, 6.0), 0.5, 0.62, 0.45), lush)
    return mat


def falling(name, alpha):
    """Falling water: white, streaked grey down its length, `alpha` of it opaque."""
    mat = material(name, '#f5f7f6', 0.35, vary='#e9eeec', vary_scale=40)
    mix_in(mat, ranged(mat, noise(mat, 0.8, 12.0, 1.5), 0.45, 0.6, 0.6), '#b6c0c1')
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
M['dkRock'] = basalt('dkRock', '#665c51', '#6f6559')
M['dkGrass'] = grass('dkGrass', '#6a8a3c', '#77964a', '#a39e62', '#52702e')
M['dkLedge'] = grass('dkLedge', '#6f8a3f', '#7b934a', '#9a9a5e', '#55702f')
M['dkPlateau'] = grass('dkPlateau', '#7d8a46', '#8a9450', '#aaa168', '#5f7436')
M['dkPath'] = material('dkPath', '#a39276', 0.95, vary='#958568', vary_scale=8, bump=0.5, bump_scale=600)
M['dkDebris'] = cavity(material('dkDebris', '#776d61', 0.95, vary='#857a6c', vary_scale=4, bump=1.0, bump_scale=900), 0.02, 0.6)
M['dkRiver'] = material('dkRiver', '#4b7a80', 0.06, vary='#406d76', vary_scale=10, bump=0.15, bump_scale=60, coat=0.4)
M['dkWhite'] = material('dkWhite', '#e8eeec', 0.5, vary='#d3dcdb', vary_scale=30, bump=0.4, bump_scale=200)
M['dkCut'] = cavity(material('dkCut', '#5f564d', 0.9, vary='#544c44', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['dkCut2'] = cavity(material('dkCut2', '#4c453e', 0.9, vary='#433d37', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['dkCut3'] = cavity(material('dkCut3', '#6f665a', 0.9, vary='#655c51', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['dkSoil'] = material('dkSoil', '#523e2c', 0.95, vary='#463526', vary_scale=30, bump=0.8, bump_scale=400)
M['dkRiverCut'] = material('dkRiverCut', '#2d4a50', 0.3, coat=0.3)
M['dkFall'] = falling('dkFall', 0.92)
M['dkVeil'] = falling('dkVeil', 0.45)
M['dkMist'] = spray('dkMist', 0.2)
M['dkFoam'] = material('dkFoam', '#f2f2ee', 0.5, vary='#e2e2dc', vary_scale=40)
M['dkBoulder'] = cavity(material('dkBoulder', '#615a51', 0.85, vary='#6b6358', vary_scale=30, bump=0.8, bump_scale=300), 0.02, 0.5)
M['dkProtea'] = material('dkProtea', '#6b7d58', 0.8, vary='#7a8b63', vary_scale=40, bump=0.6, bump_scale=300)
M['dkFlower'] = material('dkFlower', '#e3c3ad', 0.7, vary='#efdccb', vary_scale=60)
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


def notch(phi, mid, half, depth):
    """A cleft cut `depth` metres back into the wall, `half` metres either side of the angle `mid`."""
    return depth * (1 - sst(0.3 * half, half, abs(phi - mid) * R0))


def cliff_base(phi):
    """How far from the curve's middle the wall's foot line runs, in broad bays."""
    return R0 + 4.0 * math.sin(7.0 * phi + 0.5) + 2.0 * mnoise.noise(Vector((phi * R0 * 0.05, 0.0, 7.0)))


def cliff_foot(phi):
    """The foot line with the buttresses standing out from it, the slopes running down from them in spurs."""
    return cliff_base(phi) - sum(7.0 * (1 - sst(3.0, 11.0, abs(phi - mid) * R0)) for mid in (-0.48, -0.22, -0.05, 0.2, 0.4))


def foot_d(phi, rho):
    """How far out in front of the wall's foot a point is, the spurs below the buttresses fading out down
    the slope."""
    d = cliff_base(phi) - rho
    return d - (cliff_base(phi) - cliff_foot(phi)) * (1 - sst(4.0, 30.0, d))


def cliff_r(phi):
    """The foot line with the gullies and the clefts of the falls and the ladders cut back into it."""
    r = cliff_foot(phi)
    for mid in (-0.4, -0.12, 0.13, 0.3, 0.5):                         # the gullies
        r += notch(phi, mid, 2.2, 4.0)
    return r + notch(phi, FALLS, 4.5, 7.0) + notch(phi, LADDER, 4.0, 4.0)


def bed(b, s):
    """The height of the top of a flow, `s` metres along the wall: never quite level."""
    return b + 1.2 * mnoise.noise(Vector((s * 0.015, b, 11.0)))


def beds_at(phi):
    """The flows' tops and bottoms up the wall at the angle phi."""
    return [BEDS[0]] + [bed(b, phi * R0) for b in BEDS[1:-1]] + [BEDS[-1]]


def out(phi, z):
    """How far the wall's face stands out in front of its foot line at the height z: each flow standing
    out over the one above at a ledge and weathered back under an overhang at its base, the flows in
    turn split into columns or massive and blocky, the brink rounded off, the foot buried in the slope."""
    s = phi * R0
    o = 1.0 + max(0.0, FOOT - z) - 0.8 * sst(TOP - 1.5, TOP, z)
    for b0 in BEDS[1:-1]:
        b = bed(b0, s)
        o += max(0.15, 0.9 + 0.9 * mnoise.noise(Vector((s * 0.04, b0, 3.0)))) * (1 - sst(b, b + 0.6, z))
        o -= 0.6 * (sst(b + 0.6, b + 0.8, z) - sst(b + 1.4, b + 1.8, z))
    k = sum(1 for b0 in BEDS[1:-1] if z > bed(b0, s) + 0.3)
    if k % 2:
        c = s / 1.8 + 0.5 * mnoise.noise(Vector((s * 0.15, k, 5.0)))
        o += 0.45 * abs(c % 1.0 - 0.5) * 2
    else:
        o += 0.5 * mnoise.noise(Vector((s * 0.22, z * 0.25, k + 9.0)))
    return max(o, 0.2)


def seg_d(u, v, pts):
    """How far a point is from a polyline."""
    best = 1e9
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        du, dv = u1 - u0, v1 - v0
        t = max(0.0, min(1.0, ((u - u0) * du + (v - v0) * dv) / (du * du + dv * dv)))
        best = min(best, math.hypot(u - u0 - t * du, v - v0 - t * dv))
    return best


FALL_FOOT = at(FALLS, cliff_r(FALLS) - out(FALLS, FOOT) - 1.0)
RIVER = [FALL_FOOT, (9.0, 36.0), (7.0, 24.0), (3.0, 12.0), (-3.0, 0.0), (-6.0, -14.0), (-1.0, -28.0), (6.0, -42.0), (8.0, -58.0), (2.0, -74.0), (-2.0, -88.0),
         (-4.0, -100.0)]
PRIVER = [(16.0, 98.0), (13.0, 82.0), (11.0, 68.0), at(FALLS, cliff_r(FALLS) - 1.0)]   # the Tugela on the plateau
ZIGZAG = [at(LADDER + lat / (R0 - d), cliff_r(LADDER) - d) for d, lat in ((24.0, 0.0), (19.0, 3.0), (14.0, -3.0), (10.0, 2.5), (6.5, -2.5), (4.5, 0.0))]
PATH = [(-72.0, -64.0), (-62.0, -44.0), (-54.0, -24.0), (-50.0, -4.0), (-48.0, 12.0)] + ZIGZAG   # up the valley and the slope to the ladders


def slope(u, v, phi, d):
    """The ground in front of the wall's foot line, `d` metres out: the grassy slopes falling from the
    wall to the valley floor, ribbed by spurs."""
    z = 5.0 + (FOOT + 1.0 - 5.0) * (1 - sst(3.0, 38.0, d)) ** 1.3
    z += 1.5 * mnoise.noise(Vector((phi * R0 * 0.06, d * 0.04, 2.0))) * sst(4.0, 12.0, d) * (1 - sst(22.0, 34.0, d))
    return z + 0.8 * nz2(u, v, 0.05, 3.0)


def height(u, v):
    phi, rho = polar(u, v)
    rr = rho - cliff_r(phi)
    if rr < 0.0:
        z = slope(u, v, phi, foot_d(phi, rho))
    else:                                                               # up the wall's hidden back to the plateau
        z0 = slope(u, v, phi, foot_d(phi, rho))
        z = z0 + (TOP + 0.4 * nz2(u, v, 0.06, 4.0) + 1.5 * sst(0.0, 40.0, rr) - z0) * sst(0.0, 1.0, rr)
        z -= 0.6 * (1 - sst(0.8, 1.6, seg_d(u, v, PRIVER)))
    return z - 0.9 * (1 - sst(1.2, 2.6, seg_d(u, v, RIVER)))


def world_h(x, y):
    return height(*uv(x / S, y / S)) * S


def pick(z, nz, x, y):
    u, v = uv(x / S, y / S)
    phi, rho = polar(u, v)
    rr = rho - cliff_r(phi)
    if seg_d(u, v, RIVER) < 1.4 or (rr > 0.0 and seg_d(u, v, PRIVER) < 1.0):
        return 5 if nz < 0.8 else 4                                     # the river, white where it cascades
    if seg_d(u, v, PATH) < 0.8:
        return 3
    if nz < 0.6:
        return 2 if rr > 0.0 else (6 if nz < 0.45 else 0)                 # bare rock up the wall's back, scree only on the steepest slopes
    if rr > 0.0:
        return 2 if nz2(u, v, 0.1, 5.0) > 0.58 else 1
    return 2 if nz2(u, v, 0.12, 6.0) > 0.6 else 0


def side(z, x, y):
    """Soil under the turf; below it beds of basalt of three shades; the river's cut where it leaves."""
    u, v = uv(x / S, y / S)
    if seg_d(u, v, RIVER) < 1.4 and z > world_h(x, y) - 1.0 * S:
        return 11
    if z > world_h(x, y) - 1.5 * S:
        return 8
    return (7, 9, 10, 9, 7, 10)[int((z / S + 0.03 * u) / 1.8 + 1.5 * nz2(u, v, 0.04, 6.0) + 20.0) % 6]


land = ground_tile(world_h, [M['dkGrass'], M['dkPlateau'], M['dkRock'], M['dkPath'], M['dkRiver'], M['dkWhite'], M['dkDebris'], M['dkCut'],
                             M['dkSoil'], M['dkCut2'], M['dkCut3'], M['dkRiverCut']], pick, rings=360, segs=1100, side=side, side_rows=60)
K = Kit(PL)


# ------------------------------------------------------------------ the wall
ZS = [FOOT - 6.0 + 0.3 * k for k in range(int((TOP - FOOT + 6.0) / 0.3))] + [TOP]


def lip_dip(phi):
    """How far the wall's brink drops where the river goes over it."""
    return 0.6 * (1 - sst(0.8, 1.6, abs(phi - FALLS) * R0))


def wall_column(phi):
    """The wall's face up one column, its brink and the strip back over the top to the plateau."""
    rf = cliff_r(phi)
    pts = [(*at(phi, rf - out(phi, z)), min(z, TOP - lip_dip(phi))) for z in ZS]
    u, v = at(phi, rf + 1.5)
    return pts + [(u, v, height(u, v) + 0.02)]


DPHI = 0.45 / R0
cols = []
for direction in (1, -1):
    k = 0 if direction == 1 else 1
    while True:
        col = wall_column(direction * k * DPHI)
        if max(PL.r(*xy(u, v)) for u, v, _ in col) > PL.reach - 0.4:
            break
        cols.append((direction * k * DPHI, col))
        k += 1
cols.sort()
WALL = bmesh.new()
grid = [[WALL.verts.new(P(*p)) for p in col] for _, col in cols]
for (phi, _), a_, b_ in zip(cols, grid, grid[1:]):
    for j in range(len(a_) - 1):
        f = WALL.faces.new((a_[j], b_[j], b_[j + 1], a_[j + 1]))
        f.normal_update()
        if j == len(a_) - 2:                                            # the strip back over the top: grass, or the river
            f.material_index = 3 if abs(phi - FALLS) * R0 < 1.2 else 2
        elif abs(f.normal.z) > 0.6 and mnoise.noise(f.calc_center_median() * 15.0) > 0.05:   # grass on the ledges, in patches
            f.material_index = 1
multi('dkWall', WALL, [M['dkBasalt'], M['dkLedge'], M['dkPlateau'], M['dkRiver']], smooth=False)


# ------------------------------------------------------------------ the falls, stage by stage down the cleft
def ribbon(bm, phi, z0, z1, w0, w1, throw, seed):
    """One stage of the falls: a sheet from the ledge's lip at z0 down to z1, w0 wide at the top and w1 at
    the bottom, thrown out from the face as it drops, bulging in its middle, its edges ragged."""
    rho0 = cliff_r(phi) - out(phi, z0 - 0.1) - 0.25
    rows, n = 24, 9
    grid_ = []
    for i in range(rows + 1):
        f = i / rows
        w = w0 + (w1 - w0) * f
        row = []
        for j in range(n):
            t = -1.0 + 2.0 * j / (n - 1)
            s = t * w / 2 + sst(0.6, 1.0, abs(t)) * 0.5 * mnoise.noise(Vector((f * 6.0, t, seed)))
            rho = rho0 - throw * f ** 0.7 - 0.3 * (1 - t * t) * f
            row.append(bm.verts.new(P(*at(phi + s / rho, rho), z0 - (z0 - z1) * f)))
        grid_.append(row)
    for a_, b_ in zip(grid_, grid_[1:]):
        for j in range(n - 1):
            bm.faces.new((a_[j], a_[j + 1], b_[j + 1], b_[j]))
    return at(phi, rho0 - throw - 0.3)


FALL, VEIL = bmesh.new(), bmesh.new()
FOAM, MIST = [], []
for k, dphi in enumerate((0.0, 0.012, -0.008, 0.013, -0.006)):     # zigzagging from ledge to ledge
    zs_ = beds_at(FALLS + dphi)
    z0, z1 = zs_[5 - k], zs_[4 - k]
    top = z0 - lip_dip(FALLS + dphi) if k == 0 else z0
    fu, fv = ribbon(FALL, FALLS + dphi, top, z1 + 0.3, 1.4, 1.8, 0.9, 10.0 + k)
    ribbon(VEIL, FALLS + dphi, top - 0.5, z1 + 0.3, 2.2, 3.4, 1.4, 20.0 + k)
    for j in range(5):                                                  # the splash where it lands
        FOAM.append((P(fu + rng.uniform(-1.0, 1.0), fv + rng.uniform(-0.8, 0.8), z1 + 0.3), rng.uniform(0.6, 1.1) * S, 0.6))
    for j in range(4 if k < 4 else 10):                                 # and its mist
        MIST.append((P(fu + rng.uniform(-2.0, 2.0), fv - rng.uniform(0.5, 2.5), z1 + rng.uniform(0.5, 3.0)), rng.uniform(0.9, 1.8) * S, 0.8))
finish('dkFallSheets', FALL, M['dkFall'], smooth_all=True)
finish('dkFallVeils', VEIL, M['dkVeil'], smooth_all=True)
for k in range(1, len(RIVER) - 1):                                      # the white water down the cascades
    (u0, v0), (u1, v1) = RIVER[k - 1], RIVER[k]
    for j in range(8):
        t = j / 8
        u, v = u0 + (u1 - u0) * t, v0 + (v1 - v0) * t
        if height(u, v) > 8.0 and PL.r(*xy(u, v)) < PL.reach - 3.0:
            FOAM.append((P(u + rng.uniform(-0.6, 0.6), v + rng.uniform(-0.6, 0.6), height(u, v) + 0.6), rng.uniform(0.5, 0.8) * S, 0.5))
blob_cloud('dkFoam', M['dkFoam'], FOAM, subdivisions=2)
blob_cloud('dkMist', M['dkMist'], MIST, subdivisions=3)


# ------------------------------------------------------------------ the chain ladders
def ladder(phi, z0, z1):
    """A steel ladder bolted up the face from z0 to z1, standing clear of the rock."""
    rho = cliff_r(phi) - max(out(phi, z0 + (z1 - z0) * j / 12) for j in range(13)) - 0.35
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
RUNGS = [ladder(LADDER + 0.008 * (-1) ** k, LZ[k] + 0.3, LZ[k + 1] + 0.4) for k in range(5)]   # a ladder up each flow, zigzagging


# ------------------------------------------------------------------ protea bushes and fallen blocks on the slopes
ICO = bmesh.new()
bmesh.ops.create_icosphere(ICO, subdivisions=1, radius=1.0)
ICO.verts.index_update()
ICO_V = [v.co.copy() for v in ICO.verts]
ICO_F = [[v.index for v in f.verts] for f in ICO.faces]
ICO.free()


def boulder(bm, u, v, r, sr):
    """An angular block of basalt about `r` metres across, half sunk in the ground."""
    a = sr.uniform(0.0, math.pi)
    ca, sa = math.cos(a), math.sin(a)
    sx, sy, sz = sr.uniform(0.8, 1.2), sr.uniform(0.6, 1.0), sr.uniform(0.45, 0.7)
    z = height(u, v)
    vs = []
    for c in ICO_V:
        x_, y_ = (c.x * sx + sr.uniform(-0.2, 0.2)) * r, (c.y * sy + sr.uniform(-0.2, 0.2)) * r
        vs.append(bm.verts.new(P(u + x_ * ca - y_ * sa, v + x_ * sa + y_ * ca, z + (c.z * sz + sr.uniform(-0.15, 0.15) + 0.1) * r)))
    for f in ICO_F:
        bm.faces.new([vs[i] for i in f])


def clear(u, v, margin):
    """Whether a spot on the slopes is free of the river, the path, the ladders' foot and the base's edge."""
    phi, rho = polar(u, v)
    d = cliff_r(phi) - rho
    return (PL.r(*xy(u, v)) < PL.reach - margin and d > out(phi, FOOT) + 1.5 and seg_d(u, v, RIVER) > 3.0 and seg_d(u, v, PATH) > 2.0
            and abs(phi - LADDER) * R0 > 6.0)


TRUNKS, ROCKS = bmesh.new(), bmesh.new()
LEAVES, FLOWERS = [], []
placed = 0
while placed < 170:                                                    # the proteas, thickest on the upper slopes
    u, v = rng.uniform(-90.0, 90.0), rng.uniform(-90.0, 60.0)
    phi, rho = polar(u, v)
    d = cliff_r(phi) - rho
    if not clear(u, v, 5.0) or d > 110.0 or rng.random() > 1.15 - d / 110.0:
        continue
    size = rng.uniform(1.8, 3.2)
    z = height(u, v)
    lean = rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)
    ring0 = [TRUNKS.verts.new(P(u + 0.15 * size * math.cos(j * math.pi / 3), v + 0.15 * size * math.sin(j * math.pi / 3), z - 0.3)) for j in range(6)]
    ring1 = [TRUNKS.verts.new(P(u + lean[0] * size + 0.08 * size * math.cos(j * math.pi / 3), v + lean[1] * size + 0.08 * size * math.sin(j * math.pi / 3),
                                z + 0.55 * size)) for j in range(6)]
    for j in range(6):
        TRUNKS.faces.new((ring0[j], ring0[(j + 1) % 6], ring1[(j + 1) % 6], ring1[j]))
    cu, cv = u + lean[0] * size, v + lean[1] * size
    for j in range(rng.randint(3, 5)):                                 # its crown of grey-green leathery leaves
        LEAVES.append((P(cu + rng.uniform(-0.35, 0.35) * size, cv + rng.uniform(-0.35, 0.35) * size, z + rng.uniform(0.55, 0.85) * size),
                       rng.uniform(0.32, 0.45) * size * S, 0.75))
    for j in range(rng.randint(2, 5)):                                 # and its flower heads on top
        a = rng.uniform(0.0, 2 * math.pi)
        FLOWERS.append((P(cu + 0.3 * size * math.cos(a), cv + 0.3 * size * math.sin(a), z + rng.uniform(0.95, 1.1) * size), 0.13 * size * S, 0.9))
    placed += 1
finish('dkProteaStems', TRUNKS, M['dkBark'], smooth_sides=True)
blob_cloud('dkProteaLeaves', M['dkProtea'], LEAVES, subdivisions=2)
blob_cloud('dkProteaFlowers', M['dkFlower'], FLOWERS, subdivisions=1)
placed = 0
while placed < 80:                                                     # blocks fallen from the wall, and a few on the plateau
    u, v = rng.uniform(-90.0, 90.0), rng.uniform(-90.0, 90.0)
    phi, rho = polar(u, v)
    rr = rho - cliff_r(phi)
    if rr > 0.0:
        if rr < 4.0 or PL.r(*xy(u, v)) > PL.reach - 4.0 or seg_d(u, v, PRIVER) < 3.0 or rng.random() > 0.3:
            continue
    elif not clear(u, v, 4.0) or -rr > 45.0:
        continue
    boulder(ROCKS, u, v, rng.uniform(0.8, 2.4) if rr < 0.0 else rng.uniform(0.6, 1.4), rng)
    placed += 1
finish('dkBoulders', ROCKS, M['dkBoulder'], smooth_sides=False)


# ------------------------------------------------------------------ the hikers
spots = [(*xy(u, v), height(u, v)) for u, v in PATH[1:-1:2]]           # up the path to the ladders
spots += [(*xy(u, v), height(u, v)) for u, v in (ZIGZAG[-1], at(LADDER + 0.025, cliff_r(LADDER) - 4.5))]
spots += [(*xy(*RUNGS[k]), LZ[k] + 3.5) for k in (0, 2, 3)]            # on the ladders
for dphi, dr in ((-0.05, 4.0), (-0.035, 6.0), (0.05, 5.0), (0.065, 4.0)):   # by the falls on top
    u, v = at(FALLS + dphi, cliff_r(FALLS + dphi) + dr)
    spots.append((*xy(u, v), height(u, v)))
u, v = at(LADDER + 0.03, cliff_r(LADDER + 0.03) + 4.0)                  # at the top of the ladders
spots.append((*xy(u, v), height(u, v)))
K.people(spots, PL.people_scale(), seed=4411)
K.build({'steel': M['dkSteel']})
render('drakensberg')
