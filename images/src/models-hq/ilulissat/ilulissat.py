# The Ilulissat Icefjord in the high-quality look (hq.py, parts.py), laid out in metres, after the toon:
# the mouth of the fjord crowded with ice. Across the back the ice-choked fjord, a jumble of tipped
# serac blocks split by blue crevasses, ending in a sheer calving face; in the deep blue water big
# tabular icebergs, a pinnacle berg and domed ones, their sides of blue-veined ice cut by blue crevices
# and notched at the waterline, pale turquoise where the ice shows under the water, and brash ice and
# bergy bits packed under the face and round the bergs, thinning out in the open fjord. At the front
# left the ice-smoothed knobs of grey gneiss on the shore with tundra and boulders, a few of
# Ilulissat's coloured wooden houses, the boardwalk over the rocks to a viewpoint with its visitors;
# a fishing boat, a whale's tail.
# Run: blender -b --factory-startup -P ilulissat.py -- ilulissat-1024.png 1024 ilulissat.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.0125, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(691549)

M['ilWater'] = material('ilWater', '#235876', 0.08, vary='#2b6483', vary_scale=0.03 / S, coat=0.7)
M['ilBed'] = material('ilBed', '#24506a', 0.9)
M['ilSkirt'] = material('ilSkirt', '#78c3d6', 0.2, vary='#6cb8cd', vary_scale=0.2 / S)


def ice(name, base, vary, streak):
    """Glacier ice: white mottled with pale blue, veined down its faces with streaks of blue ice."""
    mat = material(name, base, 0.35, vary=vary, vary_scale=0.12 / S, bump=0.6, bump_scale=0.5 / S, sss=0.1)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (1.2 * S), 1.0 / (1.2 * S), 1.0 / (9.0 * S))
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], stretch.inputs[0])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 5.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.5, (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.7, lin(streak)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(col.links[0].from_socket, mix.inputs[6])
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], col)
    return mat


M['ilIce'] = ice('ilIce', '#e9f2f7', '#d6e7f0', '#a9d1e6')
M['ilWet'] = material('ilWet', '#b9dcec', 0.2, vary='#a7d2e6', vary_scale=0.2 / S, bump=0.4, bump_scale=1.0 / S)
M['ilBand'] = material('ilBand', '#a9d3e8', 0.3, vary='#bcdeee', vary_scale=0.2 / S)
M['ilSnow'] = material('ilSnow', '#f6f9fb', 0.8, vary='#eaf1f5', vary_scale=0.1 / S, bump=0.3, bump_scale=1.5 / S)
M['ilCrevasse'] = material('ilCrevasse', '#4e9dc9', 0.3, vary='#3f8dbd', vary_scale=0.3 / S)
M['ilRock'] = material('ilRock', '#6f6860', 0.9, vary='#5f5953', vary_scale=0.08 / S, bump=0.6, bump_scale=0.8 / S)
M['ilTundra'] = material('ilTundra', '#8a9461', 0.95, vary='#7e7d55', vary_scale=0.1 / S, bump=0.5, bump_scale=1.5 / S)
M['ilRoof'] = material('ilRoof', '#3a3c41', 0.8)
M['ilWhite'] = material('ilWhite', '#f1efe9', 0.6)
M['ilGlass'] = material('ilGlass', '#2b3036', 0.2)
M['ilBoard'] = material('ilBoard', '#8a6c4e', 0.85, vary='#7b5f44', vary_scale=0.3 / S)
M['ilHull'] = material('ilHull', '#2e4964', 0.5)
M['ilWhale'] = material('ilWhale', '#3a3e45', 0.45)
M['ilFoam'] = material('ilFoam', '#f4f8fa', 0.7)
for key, colour in (('ilRed', '#b5452f'), ('ilYellow', '#e0b23e'), ('ilBlue', '#3d6fa5'), ('ilGreen', '#4e8a57')):
    M[key] = material(key, colour, 0.75, vary=colour, vary_scale=0.2 / S)

# ------------------------------------------------------------------ the plan
SEA = -6.0                                                        # the fjord's floor, as drawn
P1, DIR, NRM = (-115.0, 20.0), (0.727, -0.686), (-0.686, -0.727)   # the shore's line, along it and out over the land


def shore_d(X, Y):
    """How far (X, Y) lies inland of the shore's line (negative out in the water)."""
    return (X - P1[0]) * NRM[0] + (Y - P1[1]) * NRM[1]


def on_shore(t, d):
    """The point t metres along the shore's line and d inland."""
    return P1[0] + DIR[0] * t + NRM[0] * d, P1[1] + DIR[1] * t + NRM[1] * d


def ice_front(X):
    """Where the ice-choked fjord's calving face stands, y at x."""
    return 64.0 + 5.0 * math.sin(X / 23.0) + 3.0 * math.sin(X / 9.0 + 1.0)


SERACS = {}                                                       # the seracs' cells, hashed by 7 m squares
for i in range(-19, 19):
    for j in range(7, 19):
        sx, sy = 7.0 * (i + rng.uniform(0.1, 0.9)), 7.0 * (j + rng.uniform(0.1, 0.9))
        SERACS.setdefault((i, j), []).append((sx, sy, rng.uniform(12.0, 19.0), rng.uniform(-0.55, 0.55), rng.uniform(-0.55, 0.55)))


def serac(X, Y):
    """The nearest serac's height (each a block with its top tipped its own way), how far its middle is,
    and how far the nearest crevasse."""
    ci, cj = math.floor(X / 7.0), math.floor(Y / 7.0)
    best = [(1e9, 0.0), (1e9, 0.0)]
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for sx, sy, sh, gx, gy in SERACS.get((ci + di, cj + dj), ()):
                best.append((math.hypot(X - sx, Y - sy), sh + gx * (X - sx) + gy * (Y - sy)))
    best.sort()
    d1, h1 = best[0]
    return h1, d1, (best[1][0] - d1) / 2.0


def ice_height(X, Y):
    h, d, edge = serac(X, Y)
    top = h - 0.2 * d - 7.0 * max(0.0, 1.0 - edge / 1.0) + 1.2 * noise.noise((X / 4.0, Y / 4.0, 3.0))
    return SEA + (top - SEA) * sst(ice_front(X) - 0.6, ice_front(X) + 0.8, Y)


KNOBS = ((25.0, 10.0, 8.0, 5.0), (45.0, 34.0, 12.0, 10.0), (95.0, 42.0, 13.0, 12.0), (130.0, 36.0, 11.0, 9.0), (150.0, 14.0, 8.0, 6.0),
         (101.0, 3.0, 7.0, 4.0), (118.0, 8.0, 6.0, 4.0), (66.0, 44.0, 10.0, 7.0))
KNOB_XY = [(*on_shore(t, d), r, h) for t, d, r, h in KNOBS]       # the ice-smoothed knobs of gneiss: along, inland, wide, high


def H(X, Y):
    sd = shore_d(X, Y)
    if sd > -12.0:
        knobs = 3.2 * noise.noise((X / 16.0, Y / 16.0, 0.5)) + 1.2 * noise.noise((X / 6.0, Y / 6.0, 1.5))
        for kx, ky, kr, kh in KNOB_XY:
            knobs += kh * math.exp(-(math.hypot(X - kx, Y - ky) / kr) ** 2)
        return SEA + 9.0 * sst(-12.0, 1.0, sd) + 7.0 * sst(1.0, 40.0, sd) + knobs * sst(-2.0, 8.0, sd)
    if Y > ice_front(X) - 1.0:
        return ice_height(X, Y)
    return SEA


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if shore_d(X, Y) > -12.0:
        if z / S < -0.6:
            return 0
        if nz > 0.82 and noise.noise((X / 11.0, Y / 11.0, 2.0)) > -0.15:
            return 2
        return 1
    if Y > ice_front(X) - 1.0 and z / S > -0.5:
        _, _, edge = serac(X, Y)
        if edge < 0.8:
            return 5
        if nz > 0.55:
            return 3
        return 4
    return 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    if shore_d(X, Y) > -12.0:
        return 1
    if Y > ice_front(X) - 1.0:
        return 4
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['ilBed'], M['ilRock'], M['ilTundra'], M['ilSnow'], M['ilIce'], M['ilCrevasse']], pick,
                   rings=300, segs=900, side=side)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.clipped('water', [(PL.reach * math.cos(2 * math.pi * k / 160), PL.reach * math.sin(2 * math.pi * k / 160)) for k in range(160)], SEA - 0.5, 0.0)

# ------------------------------------------------------------------ the icebergs
FOOT = ((-3.0, 1.0), (0.0, 1.0), (0.9, 0.93), (2.0, 1.0))         # under the water, the waterline's notch: (z, the outline's scale)
TABLE = ((0.6, 0.98), (0.88, 0.96), (0.96, 0.92), (1.0, 0.85))     # above: (how far up the rest of the height, the outline's scale)
DOME = ((0.3, 0.93), (0.55, 0.8), (0.75, 0.6), (0.9, 0.36), (1.0, 0.12))
PEAK = ((0.2, 0.9), (0.45, 0.74), (0.6, 0.56), (0.75, 0.44), (0.9, 0.28), (1.0, 0.1))
BERGS = ((20.0, 24.0, 34.0, 20.0, 24.0, TABLE, 5.0, 0.25, (0.0, 0.0), 1.0), (-48.0, 40.0, 17.0, 14.0, 34.0, PEAK, 2.4, 1.1, (5.0, -3.0), 0.45),
         (68.0, -8.0, 21.0, 15.0, 17.0, TABLE, 4.0, -0.3, (0.0, 0.0), 1.0), (-14.0, -22.0, 12.0, 10.0, 11.0, DOME, 2.2, 0.2, (1.5, 1.0), 0.4),
         (42.0, -58.0, 11.0, 8.0, 8.0, TABLE, 4.0, 0.9, (0.0, 0.0), 1.0), (86.0, 36.0, 13.0, 11.0, 15.0, DOME, 2.4, 0.5, (-2.0, 1.0), 0.4),
         (-62.0, 6.0, 7.0, 6.0, 9.0, PEAK, 2.4, 0.3, (1.5, 1.0), 0.45), (10.0, -45.0, 6.0, 5.0, 5.0, DOME, 2.2, 1.4, (0.5, 0.0), 0.4),
         (-30.0, 16.0, 6.5, 5.0, 6.0, TABLE, 4.0, 0.6, (0.0, 0.0), 1.0), (48.0, 52.0, 8.0, 6.0, 9.0, DOME, 2.3, 0.1, (1.0, 0.5), 0.4))
# x, y, half its length and breadth, height, its profile, how square its plan, turned, how far its top leans, how high its crevices run


def berg(name, cx, cy, ax, ay, h, prof, sq, rot, lean, cmax, seed):
    """An iceberg: an outline between an ellipse and a rounded box (sq), lobed and roughened, run up
    through its profile; notched at the waterline, cut by narrow crevices to the top; snow on its top,
    blue in its crevices and the bands of blue ice in its sides, wet blue ice at the waterline; the
    turquoise of its foot showing through the water round it."""
    tr = random.Random(seed)
    na = 240
    notches = [(tr.uniform(0.0, 2 * math.pi), tr.uniform(0.02, 0.045), tr.uniform(0.07, 0.15)) for _ in range(tr.randint(6, 10))]
    lobes = [(tr.uniform(0.02, 0.06), n, tr.uniform(0.0, 6.3)) for n in (3, 5, 9)]
    bands = (tr.uniform(0.3, 0.45) * h, tr.uniform(0.55, 0.7) * h)
    table = ((0.0, 1.0),) + prof
    levels = list(FOOT)
    for q in range(1, round((h - 2.0) / 1.5) + 1):                 # a ring every metre and a half, its scale read off the profile
        u = q / round((h - 2.0) / 1.5)
        for k in range(len(table) - 1):
            (u0, s0), (u1, s1) = table[k], table[k + 1]
            if u0 < u <= u1:
                levels.append((2.0 + (h - 2.0) * u, s0 + (s1 - s0) * (u - u0) / (u1 - u0)))

    def outline(a):
        """The outline's radius at angle a, and how much of it the crevices leave."""
        c, s_ = math.cos(a - rot), math.sin(a - rot)
        r = (abs(c / ax) ** sq + abs(s_ / ay) ** sq) ** (-1.0 / sq)
        r *= 1.0 + sum(am * math.sin(n * a + ph) for am, n, ph in lobes) + 0.04 * noise.noise((math.cos(a) * 3.0, math.sin(a) * 3.0, seed * 0.1))
        cut = 1.0
        for at, w, dp in notches:
            cut *= 1.0 - dp * math.exp(-(math.atan2(math.sin(a - at), math.cos(a - at)) / w) ** 2)
        return r, cut

    base = [outline(2 * math.pi * k / na) for k in range(na)]
    bm = bmesh.new()
    rings, zs = [], []
    for z, s in levels:
        t = max(0.0, z / h)
        ox, oy = lean[0] * t * t, lean[1] * t * t
        fade = 1.0 - sst(cmax * h - 1.0, cmax * h + 2.0, z)       # the crevices close up above their reach
        ring = []
        for k in range(na):
            a = 2 * math.pi * k / na
            q = (math.cos(a) * base[k][0] / 7.0, math.sin(a) * base[k][0] / 7.0, z / 5.0 + seed)
            rough = (0.07 + 0.08 * t) * noise.noise(q) + 0.03 * noise.noise((q[0] * 3.1, q[1] * 3.1, q[2] * 3.1))
            r = base[k][0] * (1.0 - (1.0 - base[k][1]) * fade) * s * (1.0 + rough)
            ring.append(bm.verts.new(PL.p(cx + ox + r * math.cos(a), cy + oy + r * math.sin(a), z)))
        rings.append(ring)
        zs.append(z)
    top = bm.verts.new(PL.p(cx + lean[0], cy + lean[1], h + 0.3))
    for q in range(len(rings) - 1):
        for k in range(na):
            kk = (k + 1) % na
            f = bm.faces.new((rings[q][k], rings[q][kk], rings[q + 1][kk], rings[q + 1][k]))
            a = 2 * math.pi * (k + 0.5) / na
            zm = (zs[q] + zs[q + 1]) / 2
            f.material_index = 0
            if zm < 1.3:
                f.material_index = 3
            if any(abs(zm - b) < 0.35 for b in bands):
                f.material_index = 4
            if any(abs(math.atan2(math.sin(a - n[0]), math.cos(a - n[0]))) < 0.8 * n[1] for n in notches) and 0.0 < zm < cmax * h:
                f.material_index = 2
            if zm > h - 0.8:
                f.material_index = 1
    last = rings[len(rings) - 1]
    for k in range(na):
        f = bm.faces.new((last[k], last[(k + 1) % na], top))
        f.material_index = 1
    multi(name, bm, [M['ilIce'], M['ilSnow'], M['ilCrevasse'], M['ilWet'], M['ilBand']], smooth=False)
    K.solid('skirt', [(cx + (base[k][0] * base[k][1] * 1.05 + 2.5) * math.cos(2 * math.pi * k / na),
                       cy + (base[k][0] * base[k][1] * 1.05 + 2.5) * math.sin(2 * math.pi * k / na))
                      for k in range(0, na, 4)], -0.4, 0.04)


for k, (x, y, ax, ay, h, prof, sq, rot, lean, cmax) in enumerate(BERGS):
    berg(f'berg{k}', x, y, ax, ay, h, prof, sq, rot, lean, cmax, 31 + 17 * k)


# ------------------------------------------------------------------ broken ice everywhere between
def open_water(X, Y, m):
    clear = H(X, Y) < SEA + 0.5 and Y < ice_front(X) - 2.0 - m and PL.r(X, Y) < PL.reach - 2.0 - m
    return clear and all(math.hypot((X - b[0]) / (b[2] + 3.0 + m), (Y - b[1]) / (b[3] + 3.0 + m)) > 1.0 for b in BERGS)


def drift(X, Y):
    """How likely broken ice lies at (X, Y): packed under the calving face and round each berg, thin out in the open fjord."""
    p = 0.04 + 0.95 * math.exp(-(ice_front(X) - Y) / 12.0)
    for b in BERGS:
        p += 0.6 * math.exp(-3.0 * (math.hypot((X - b[0]) / b[2], (Y - b[1]) / b[3]) - 1.0))
    return p


floes = 0
while floes < 700:                                                 # brash ice, most bits small, a few bigger
    X, Y = rng.uniform(-118.0, 118.0), rng.uniform(-118.0, 70.0)
    r = 0.35 + 2.3 * rng.random() ** 2.5
    if open_water(X, Y, r) and rng.random() < drift(X, Y):
        K.blob('floe', X, Y, 0.12, r, rng.uniform(0.3, 0.55))
        floes += 1
bits = 0
while bits < 18:                                                   # bergy bits, chunks a few metres high
    X, Y, r = rng.uniform(-118.0, 118.0), rng.uniform(-118.0, 70.0), rng.uniform(1.8, 3.5)
    if open_water(X, Y, r) and rng.random() < drift(X, Y):
        K.blob('floe', X, Y, 0.2, r, rng.uniform(0.6, 0.85))
        bits += 1
for k in range(14):                                                # boulders dropped by the ice on the rock
    X, Y = on_shore(rng.uniform(10.0, 160.0), rng.uniform(4.0, 40.0))
    if PL.r(X, Y) < PL.reach - 4.0:
        K.blob('boulder', X, Y, H(X, Y) - 0.3, rng.uniform(0.8, 1.8), rng.uniform(0.55, 0.8))

# ------------------------------------------------------------------ the houses on the shore, the boardwalk to the viewpoint
SHORE_A = math.atan2(DIR[1], DIR[0])
HOUSES = ((50.0, 20.0, 'ilRed'), (68.0, 27.0, 'ilYellow'), (81.0, 18.0, 'ilBlue'), (106.0, 26.0, 'ilGreen'), (123.0, 19.0, 'ilYellow'))
for t, d, colour in HOUSES:
    cx, cy = on_shore(t, d)
    w, dp = rng.uniform(7.5, 9.5), rng.uniform(6.0, 7.0)
    z0 = min(H(*on_shore(t + u, d + v)) for u in (-w / 2, w / 2) for v in (-dp / 2, dp / 2)) - 0.4
    z1 = H(cx, cy) + 5.0
    K.turned_box(colour, cx, cy, w, dp, z0, z1, SHORE_A)
    K.relief('roof', cx, cy, DIR[0], DIR[1], -w / 2 - 0.4, w / 2 + 0.4, [(-dp / 2 - 0.5, z1 - 0.2), (dp / 2 + 0.5, z1 - 0.2), (0.0, z1 + 2.6)])
    for u in (-w * 0.28, 0.0, w * 0.28):                       # windows on the side to the fjord
        wx, wy = cx - NRM[0] * dp / 2 + DIR[0] * u, cy - NRM[1] * dp / 2 + DIR[1] * u
        K.opening('white', wx, wy, z1 - 3.0, 1.3, 1.5, -NRM[0], -NRM[1], 'rect', 0.12)
        K.opening('glass', wx, wy, z1 - 2.88, 1.0, 1.26, -NRM[0], -NRM[1], 'rect', 0.16)

WALK = (on_shore(58.0, 12.0), on_shore(66.0, 10.0), on_shore(75.0, 11.5), on_shore(84.0, 9.5), on_shore(92.0, 6.5), on_shore(98.0, 4.8))
for k in range(len(WALK) - 1):
    (x0, y0), (x1, y1) = WALK[k], WALK[k + 1]
    a, L = math.atan2(y1 - y0, x1 - x0), math.hypot(x1 - x0, y1 - y0)
    z = max(H(x0, y0), H(x1, y1), H((x0 + x1) / 2, (y0 + y1) / 2)) + 0.6
    K.turned_box('board', (x0 + x1) / 2, (y0 + y1) / 2, L + 0.3, 1.6, z - 0.15, z, a)
    for side in (-0.75, 0.75):
        px, py = -math.sin(a) * side, math.cos(a) * side
        K.turned_box('board', (x0 + x1) / 2 + px, (y0 + y1) / 2 + py, L + 0.2, 0.08, z + 0.85, z + 0.95, a)
        for q in range(round(L / 2.0) + 1):
            x, y = x0 + (x1 - x0) * q / round(L / 2.0) + px, y0 + (y1 - y0) * q / round(L / 2.0) + py
            K.box('board', x - 0.06, y - 0.06, x + 0.06, y + 0.06, H(x, y) - 0.3, z + 0.95)
VX, VY = on_shore(100.5, 3.2)                                     # the viewpoint's platform
ZV = H(VX, VY) + 0.7
K.turned_box('board', VX, VY, 5.5, 4.0, ZV - 0.2, ZV, SHORE_A)
for u, v, length, quarter in ((0.0, -2.0, 5.5, 0.0), (0.0, 2.0, 5.5, 0.0), (2.75, 0.0, 4.0, math.pi / 2)):
    x, y = VX + DIR[0] * u - NRM[0] * v, VY + DIR[1] * u - NRM[1] * v
    turn = SHORE_A + quarter
    K.turned_box('board', x, y, length, 0.08, ZV + 0.85, ZV + 0.95, turn)
    for q in (-0.5, 0.0, 0.5):
        px, py = x + math.cos(turn) * length * q, y + math.sin(turn) * length * q
        K.box('board', px - 0.06, py - 0.06, px + 0.06, py + 0.06, H(px, py) - 0.3, ZV + 0.95)

# ------------------------------------------------------------------ a fishing boat, a humpback's tail
BX, BY, BA = -5.0, -56.0, 0.6
K.relief('hull', BX, BY, math.sin(BA), -math.cos(BA), -1.6, 1.6, [(-5.3, -0.5), (4.2, -0.5), (5.7, 1.4), (-5.5, 1.1)])
K.turned_box('white', BX - 1.6 * math.cos(BA), BY - 1.6 * math.sin(BA), 3.4, 2.4, 1.0, 3.2, BA)
K.turned_box('roof', BX - 1.6 * math.cos(BA), BY - 1.6 * math.sin(BA), 3.8, 2.8, 3.2, 3.45, BA)
bar('boatMast', M['ilWhite'], PL.p(BX + 1.2 * math.cos(BA), BY + 1.2 * math.sin(BA), 1.0), PL.p(BX + 1.2 * math.cos(BA), BY + 1.2 * math.sin(BA), 6.5), 0.1 * S)

WX, WY = 45.0, -82.0
lathe('whaleStock', M['ilWhale'], [(0.7 * S, 0.0), (0.45 * S, 1.6 * S), (0.25 * S, 3.0 * S), (0.0, 3.15 * S)], PL.p(WX, WY, -0.3), segs=20, smooth=True, sy=0.6)
bm = bmesh.new()
for s in (-1, 1):
    m = Matrix.Translation(PL.p(WX + 1.3 * s, WY, 3.3)) @ Matrix.Rotation(-0.35 * s, 4, 'Y') @ Matrix.Diagonal((1.45 * S, 0.5 * S, 0.17 * S, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0, matrix=m)
finish('whaleFlukes', bm, M['ilWhale'], smooth_all=True)
for k in range(10):
    a = 2 * math.pi * k / 10
    K.blob('foam', WX + 1.6 * math.cos(a), WY + 1.1 * math.sin(a), 0.1, rng.uniform(0.4, 0.7), 0.5)

K.people([(VX + 1.2, VY - 0.5, ZV), (VX - 0.8, VY + 0.6, ZV), (VX + 0.2, VY - 1.2, ZV), (*WALK[1], H(*WALK[1]) + 0.6), (*on_shore(74.0, 21.0), H(*on_shore(74.0, 21.0)))],
         PL.people_scale(), seed=691549)
K.build({'water': M['ilWater'], 'skirt': M['ilSkirt'], 'floe': M['ilIce'], 'ilRed': M['ilRed'], 'ilYellow': M['ilYellow'], 'ilBlue': M['ilBlue'],
         'ilGreen': M['ilGreen'], 'roof': M['ilRoof'], 'white': M['ilWhite'], 'glass': M['ilGlass'], 'board': M['ilBoard'], 'hull': M['ilHull'],
         'foam': M['ilFoam'], 'boulder': M['ilRock']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('ilulissat')
