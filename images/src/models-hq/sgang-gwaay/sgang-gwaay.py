# SGang Gwaay in the high-quality look (hq.py, parts.py), laid out in metres: the old Haida village of
# Ninstints on its island off Haida Gwaii. A row of weathered silver-grey cedar poles stands along the
# top of the beach, leaning this way and that, each carved as a stack of simple creatures - bear, raven,
# eagle, frog, beaver - with winged brows, oval eyes, beaks and snouts, arms folded down to their hands,
# moss and ferns on their heads; among them mortuary poles with the burial box on top behind a broad
# carved frontal board, one of them lost; a tall frontal pole before each house. Behind
# them the three longhouses: their pits dug in steps and lined with planks, the first frame still whole
# (corner posts, wall plates, the two great beams on their posts), the second with a beam come down, the
# third only stumps and fallen beams with saplings in the pit; one carved pole lies in the grass. The
# spruce and cedar forest closes in behind, ferns along its edge; the grassy bank drops to a pebbly beach
# with driftwood and rocks, the sea at the front. Visitors at real size. The row is shortened and the
# houses drawn closer together than the village's twenty.
# Run: blender -b --factory-startup -P sgang-gwaay.py -- sgang-gwaay-1024.png 1024 sgang-gwaay.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(240832)
PL = Plan(0.066, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan
YR = -8.0                                        # the row of poles
HX, HF, HB, HW = (-11.0, 0.0, 11.0), -4.5, 5.5, 4.4   # the houses: their middles, fronts, backs, half widths
PIT, STEP = (3.4, -3.4, 4.4), (2.1, -2.2, 3.0)      # the pits' half width and ends: the upper floor, the lower
WL = -0.75                                        # the sea's level


def weathered(name, shades, grain, lichen):
    """Silver-grey weathered cedar: streaks along the grain (squashed `grain` across it) and lichen patches."""
    mat = material(name, shades[0], 0.9)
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

    streaks = noise(1.0 / (0.35 * S), grain, 8.0)
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.3, lin(shades[1])
    els[1].position, els[1].color = 0.7, lin(shades[2])
    els.new(0.5).color = lin(shades[0])
    l.new(streaks, ramp.inputs['Fac'])
    spots = n.new('ShaderNodeMapRange')
    spots.inputs['From Min'].default_value, spots.inputs['From Max'].default_value = 0.6, 0.7
    l.new(noise(1.0 / (0.9 * S), 1.0, 4.0), spots.inputs['Value'])
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    l.new(spots.outputs['Result'], mx.inputs['Factor'])
    l.new(ramp.outputs['Color'], mx.inputs[6])
    mx.inputs[7].default_value = lin(lichen)
    l.new(mx.outputs[2], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    bump.inputs['Distance'].default_value = 0.002
    l.new(streaks, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


MATS = {
    'cedar': weathered('sgCedar', ['#8d877b', '#78726a', '#a29c90', '#6d685f'], 0.08, '#9ba387'),
    'log': weathered('sgLog', ['#837d71', '#716c63', '#958f83', '#69645b'], 1.0, '#8d9a74'),
    'lid': material('sgLid', '#a29c8f', 0.85, vary='#999386', vary_scale=60),
    'dark': material('sgDark', '#615c54', 0.95),
    'plank': material('sgPlank', '#6c665c', 0.9, vary='#625d54', vary_scale=60, bump=0.4, bump_scale=300),
    'moss': material('sgMoss', '#5c8a36', 0.95, vary='#6b9940', vary_scale=40, bump=0.5, bump_scale=300),
    'mossDark': material('sgMossDark', '#4d7333', 0.95, vary='#587d3a', vary_scale=40, bump=0.5, bump_scale=300),
    'fern': material('sgFern', '#4d8a3a', 0.9, vary='#5b9744', vary_scale=20),
    'spruce': material('sgSpruce', '#36623d', 0.9, vary='#3f6b45', vary_scale=20),
    'cedarTree': material('sgCedarTree', '#43744a', 0.9, vary='#4c7d50', vary_scale=20),
    'rock': material('sgRock', '#6f6e68', 0.9, vary='#7d7b74', vary_scale=40, bump=0.6, bump_scale=300),
    'drift': material('sgDrift', '#c4beb0', 0.85, vary='#b5afa1', vary_scale=40, bump=0.4, bump_scale=300),
    'water': material('sgWater', '#3f7c86', 0.06, vary='#4a8790', vary_scale=5, coat=0.7),
}
M['sgGrass'] = material('sgGrass', '#62904a', 0.95, vary='#6c9a4f', vary_scale=40, bump=0.4, bump_scale=300)
M['sgPath'] = material('sgPath', '#8e8263', 0.95, vary='#83785b', vary_scale=60, bump=0.4, bump_scale=400)
M['sgSand'] = material('sgSand', '#cfc5ab', 0.95, vary='#c3b99f', vary_scale=60, bump=0.3, bump_scale=500)
M['sgPebble'] = material('sgPebble', '#9b9588', 0.95, vary='#8a8478', vary_scale=120, bump=0.8, bump_scale=900)
M['sgFloor'] = material('sgFloor', '#6f8249', 0.95, vary='#7a8c50', vary_scale=40)
M['sgPit'] = material('sgPit', '#617b3b', 0.95, vary='#6d8743', vary_scale=40, bump=0.4, bump_scale=300)
M['sgSeabed'] = material('sgSeabed', '#5d6a5e', 0.95)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def shore(X):
    return -16.0 + 0.8 * math.sin(X / 5.0) + 0.4 * math.sin(X / 2.3 + 1.0)


def bank(X):
    """Where the meadow drops to the beach."""
    return -9.9 + 0.6 * math.sin(X / 4.0) + 0.3 * math.sin(X / 1.9 + 0.5)


def edge(X):
    """Where the forest begins."""
    return 7.8 + 1.0 * math.sin(X / 3.1) + 0.5 * math.sin(X / 1.7 + 2.0)


def in_rect(X, Y, hx, rect):
    return abs(X - hx) < rect[0] and rect[1] < Y < rect[2]


def H(X, Y):
    for hx in HX:
        if in_rect(X, Y, hx, STEP):
            return -1.0
        if in_rect(X, Y, hx, PIT):
            return -0.5
    z = 0.15 * math.sin(X / 4.3) * math.cos(Y / 3.7)
    t = min(1.0, max(0.0, (bank(X) - Y) / 1.5))
    z -= 0.5 * t * t * (3.0 - 2.0 * t)
    z -= 0.05 * max(0.0, -11.3 - Y)
    return max(-1.4, z - 0.3 * max(0.0, shore(X) + 0.5 - Y))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    for hx in HX:
        if in_rect(X, Y, hx, (PIT[0] + 0.3, PIT[1] - 0.3, PIT[2] + 0.3)):
            return 5
    if Y > edge(X) or (abs(X) > 17.5 and Y > -6.0):
        return 4
    if abs(Y + 6.4) < 0.6 or (abs(X - 7.0) < 0.7 and bank(X) - 0.8 < Y < -6.4):
        return 1
    if Y > bank(X) - 0.5:
        return 0
    if Y > shore(X) + 1.2:
        return 2
    if Y > shore(X) - 0.6:
        return 3
    return 6


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['sgGrass'], M['sgPath'], M['sgSand'], M['sgPebble'], M['sgFloor'], M['sgPit'], M['sgSeabed']],
                   pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def cone(name, role, x, y, z, r, h, tilt, lean):
    """A cone from (x, y, z), r wide at its foot and h long, tipped tilt about y and lean about x."""
    lathe(name, MATS[role], [(r * S, 0.0), (0.0, h * S)], (0.0, 0.0, 0.0), segs=10,
          matrix=Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Rotation(lean, 4, 'X'))


def stood(x, y, z, turn):
    """Moves what was built about the origin to (x, y, z), turned by `turn` (a matrix about the foot)."""
    return Matrix.Translation(Vector((*PL.xy(x, y), G + z * S))) @ turn @ Matrix.Translation(Vector((0.0, 0.0, -G)))


def build_at(m, make):
    """Builds make(kit) about the origin, facing -y, then moves it all by m."""
    before = set(bpy.data.objects)
    kit = Kit(PL)
    make(kit)
    kit.build(MATS)
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = m @ ob.matrix_world


# ------------------------------------------------------------------ the carved poles
BROW = [(-0.45, -0.05), (-0.25, 0.12), (0.0, 0.05), (0.25, 0.12), (0.45, -0.05), (0.45, -0.17), (0.25, -0.02), (0.0, -0.1), (-0.25, -0.02), (-0.45, -0.17)]


def creature(k, tag, kind, z0, fh, r):
    """One carved creature on a pole of radius r, from z0, fh metres tall, facing -y."""
    lathe(f'{tag}Body', MATS['cedar'], [(r * S, (z0 + 0.04) * S), ((r + 0.07) * S, (z0 + 0.16) * S), ((r + 0.09) * S, (z0 + fh - 0.22) * S), ((r + 0.02) * S, (z0 + fh - 0.04) * S)],
          PL.p(0.0, 0.0, 0.0), segs=24, smooth=True)
    front = r + 0.09
    zb, ze, zm = z0 + 0.8 * fh, z0 + 0.66 * fh, z0 + 0.42 * fh
    k.relief('cedar', 0.0, 0.0, 0.0, -1.0, front - 0.3, front + 0.1, [(u, zb + v) for u, v in BROW])
    big = 1.35 if kind == 'frog' else 1.0
    for s in (-1, 1):
        k.blob('lid', s * 0.21, -front, ze, 0.16 * big, 0.6)
        k.blob('dark', s * 0.21, -front - 0.04 * big, ze, 0.1 * big, 0.75)
        tube(f'{tag}Arm{s}', MATS['cedar'], [PL.p(s * front, -0.05, zm + 0.35), PL.p(s * (front + 0.06), -0.3, zm), PL.p(s * 0.22, -front - 0.04, z0 + 0.28)], 0.11 * S)
        k.blob('cedar', s * 0.2, -front - 0.06, z0 + 0.26, 0.16, 0.75)
        if kind in ('bear', 'frog', 'beaver'):
            k.blob('cedar', s * (r - 0.02), -0.12, z0 + fh - 0.14, 0.15, 1.1)
    if kind == 'raven':
        cone(f'{tag}Beak', 'cedar', 0.0, -front + 0.05, zm + 0.1, 0.16, 1.05, 0.0, math.radians(108.0))
    elif kind == 'eagle':
        cone(f'{tag}Beak', 'cedar', 0.0, -front + 0.05, zm + 0.2, 0.17, 0.5, 0.0, math.radians(100.0))
        cone(f'{tag}Hook', 'cedar', 0.0, -front - 0.4, zm + 0.12, 0.09, 0.4, 0.0, math.radians(165.0))
    elif kind == 'bear':
        k.blob('cedar', 0.0, -front - 0.1, zm + 0.12, 0.27, 0.75)
        for s in (-1, 1):
            k.blob('dark', s * 0.09, -front - 0.33, zm + 0.16, 0.05, 1.0)
        k.relief('dark', 0.0, 0.0, 0.0, -1.0, front - 0.2, front + 0.05, [(-0.3, zm - 0.12), (0.3, zm - 0.12), (0.22, zm - 0.24), (-0.22, zm - 0.24)])
    elif kind == 'frog':
        k.relief('dark', 0.0, 0.0, 0.0, -1.0, front - 0.2, front + 0.06, [(-0.42, zm + 0.05), (0.42, zm + 0.05), (0.36, zm - 0.06), (-0.36, zm - 0.06)])
        k.relief('cedar', 0.0, 0.0, 0.0, -1.0, front - 0.2, front + 0.12, [(-0.44, zm - 0.06), (0.44, zm - 0.06), (0.34, zm - 0.18), (-0.34, zm - 0.18)])
    else:
        k.relief('lid', 0.0, 0.0, 0.0, -1.0, front - 0.2, front + 0.12, [(-0.13, zm + 0.05), (0.13, zm + 0.05), (0.13, zm - 0.35), (-0.13, zm - 0.35)])
        k.relief('dark', 0.0, 0.0, 0.0, -1.0, front - 0.2, front + 0.13, [(-0.01, zm + 0.04), (0.01, zm + 0.04), (0.01, zm - 0.34), (-0.01, zm - 0.34)])


KINDS = ('bear', 'raven', 'frog', 'eagle', 'beaver')


def carved_pole(tag, h, r, first, hat):
    """A pole h metres tall: creatures stacked up it, moss on its head, perhaps a hat of potlatch rings."""
    def make(k):
        lathe(f'{tag}Shaft', MATS['cedar'], [(0.0, -1.0 * S), (r * S, -1.0 * S), (r * S, (h - 0.2) * S), ((r - 0.06) * S, h * S), (0.0, h * S)], PL.p(0.0, 0.0, 0.0),
              segs=24, smooth=True)
        top = h - (1.3 if hat else 0.4)
        n = max(2, int(top / 2.0))
        fh = top / n
        for j in range(n):
            creature(k, f'{tag}C{j}', KINDS[(first + j) % len(KINDS)], j * fh, fh, r)
        if hat:
            lathe(f'{tag}Hat', MATS['cedar'], [(q * S, z * S) for q, z in ((0.0, 0.0), (0.52, 0.0), (0.5, 0.2), (0.4, 0.24), (0.4, 0.44), (0.33, 0.48), (0.33, 0.68),
                                                                           (0.26, 0.72), (0.26, 0.9), (0.18, 0.95), (0.0, 0.97))],
                  PL.p(0.0, 0.0, h - 1.0), segs=20, smooth=True)
            k.blob('moss', 0.0, 0.0, h, 0.24, 0.5)
        else:
            k.blob('moss', 0.0, 0.0, h + 0.02, r + 0.06, 0.45)
            for s in (-1, 1):
                k.blob('fern', s * 0.2, rng.uniform(-0.2, 0.2), h + 0.25, rng.uniform(0.22, 0.32), 1.2)
    return make


def mortuary_pole(tag, h, r, board):
    """A thick pole carrying the burial box on top, behind a broad carved frontal board."""
    def make(k):
        lathe(f'{tag}Shaft', MATS['cedar'], [(0.0, -1.0 * S), (r * S, -1.0 * S), (r * S, h * S), (0.0, h * S)], PL.p(0.0, 0.0, 0.0), segs=24, smooth=True)
        creature(k, f'{tag}C', 'bear', 0.2, 2.0, r)
        k.box('cedar', -0.95, -0.75, 0.95, 0.95, h, h + 1.3)
        k.blob('moss', 0.0, 0.1, h + 1.32, 0.95, 0.35)
        for s in (-1, 1):
            k.blob('fern', s * 0.45, 0.3, h + 1.5, 0.3, 1.1)
        if board:
            k.box('cedar', -1.35, -1.0, 1.35, -0.75, h - 0.45, h + 1.75)
            zb, ze = h + 1.05, h + 0.75
            k.relief('cedar', 0.0, -1.0, 0.0, -1.0, -0.05, 0.1, [(2.2 * u, zb + v) for u, v in BROW])
            for s in (-1, 1):
                k.blob('lid', s * 0.55, -1.0, ze, 0.3, 0.6)
                k.blob('dark', s * 0.55, -1.1, ze, 0.19, 0.75)
            k.relief('dark', 0.0, -1.0, 0.0, -1.0, -0.05, 0.08, [(-0.5, h + 0.15), (0.5, h + 0.15), (0.38, h - 0.05), (-0.38, h - 0.05)])
            k.blob('cedar', 0.0, -1.05, h + 0.42, 0.24, 1.0)
    return make


POLES = [(-16.2, YR - 0.2, 'carved', 7.0, 0.05, -0.04), (-13.4, YR + 0.2, 'mortuary', 5.4, -0.03, 0.02), (-8.6, YR - 0.3, 'carved', 8.5, 0.10, 0.03),
         (-5.4, YR + 0.1, 'carved', 6.6, -0.06, -0.07), (-2.6, YR - 0.1, 'mortuary', 5.8, 0.02, 0.05), (2.4, YR, 'carved', 9.5, 0.06, -0.02),
         (5.4, YR - 0.3, 'bare', 6.0, -0.04, 0.0), (8.4, YR + 0.1, 'carved', 7.6, 0.13, 0.06), (13.0, YR - 0.2, 'carved', 6.8, -0.05, 0.04),
         (16.2, YR + 0.2, 'mortuary', 5.2, 0.03, -0.05)]
for i, (x, y, kind, h, lean, tip) in enumerate(POLES):
    turn = Matrix.Rotation(lean, 4, 'X') @ Matrix.Rotation(tip, 4, 'Y')
    if kind == 'carved':
        build_at(stood(x, y, 0.0, turn), carved_pole(f'sgPole{i}', h, 0.48, i, i % 4 == 3))
    else:
        build_at(stood(x, y, 0.0, turn), mortuary_pole(f'sgPole{i}', h, 0.58, kind == 'mortuary'))
for i, hx in enumerate(HX):                       # the frontal poles before the houses
    build_at(stood(hx, HF - 0.6, 0.0, Matrix.Rotation(0.03 * (i - 1), 4, 'X')), carved_pole(f'sgFront{i}', (10.0, 11.5, 8.5)[i], 0.55, 2 * i + 1, i != 2))
build_at(stood(-1.6, YR - 1.3, 0.35, Matrix.Rotation(math.radians(-95.0), 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'X')),
         carved_pole('sgFallen', 5.0, 0.45, 2, False))                 # a pole fallen in the grass

# ------------------------------------------------------------------ the longhouses: pits, planks, frames, fallen beams


def post(name, x, y, h, r):
    lathe(name, MATS['log'], [(0.0, -1.2 * S), (r * S, -1.2 * S), (r * S, (h - 0.1) * S), ((r - 0.08) * S, h * S), (0.0, h * S)], PL.p(x, y, 0.0), segs=16, smooth=True)
    K.blob('moss', x, y, h + 0.02, r * 0.85, 0.4)


def beam(name, a, b, r, mossy=0.6):
    """A round log from a to b, its ends closed, moss in patches along its top."""
    tube(name, MATS['log'], [PL.p(*a), PL.p(*b)], r * S, resolution=3).data.use_fill_caps = True
    n = int(math.dist(a[:2], b[:2]) / 1.6)
    for _ in range(n):
        if rng.random() < mossy:
            t = rng.uniform(0.1, 0.9)
            for d in (0.0, rng.uniform(0.4, 0.8)):
                q = min(0.95, t + d / max(1.0, math.dist(a[:2], b[:2])))
                K.blob('mossDark', a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q + r * 0.72, r * rng.uniform(0.7, 1.0), 0.4)


for i, hx in enumerate(HX):
    for (w, y0, y1), z0, z1 in ((PIT, -0.6, 0.12), (STEP, -1.1, -0.42)):   # the plank walls of the pit's steps
        for x0, x1, ya, yb in ((hx - w - 0.15, hx + w + 0.15, y0 - 0.15, y0 + 0.1), (hx - w - 0.15, hx + w + 0.15, y1 - 0.1, y1 + 0.15),
                               (hx - w - 0.15, hx - w + 0.1, y0, y1), (hx + w - 0.1, hx + w + 0.15, y0, y1)):
            K.box('plank', x0, ya, x1, yb, z0, z1)
    yf, yb = HF + 0.4, HB - 0.4
    if i == 0:                                    # the first house's frame still whole
        for s in (-1, 1):
            for y in (yf, yb):
                post(f'sgCorner{i}{s}{y:.0f}', hx + s * HW, y, 3.0, 0.34)
                post(f'sgGable{i}{s}{y:.0f}', hx + s * 2.2, y, 4.5, 0.42)
            beam(f'sgPlate{i}{s}', (hx + s * HW, yf - 0.4, 3.15), (hx + s * HW, yb + 0.4, 3.15), 0.24)
            beam(f'sgBeam{i}{s}', (hx + s * 2.2, yf - 0.6, 4.75), (hx + s * 2.2, yb + 0.6, 4.75), 0.4)
    elif i == 1:                                  # the second: one great beam come down at the back
        for s in (-1, 1):
            post(f'sgCorner{i}{s}', hx + s * HW, yf, 2.6, 0.34)
            post(f'sgCornerB{i}{s}', hx + s * HW, yb, 1.6 + 0.6 * s, 0.34)
            post(f'sgGable{i}{s}', hx + s * 2.2, yf, 4.5, 0.42)
        post(f'sgGableB{i}', hx - 2.2, yb, 4.5, 0.42)
        beam(f'sgBeam{i}', (hx - 2.2, yf - 0.6, 4.75), (hx - 2.2, yb + 0.6, 4.75), 0.4)
        beam(f'sgFallenBeam{i}', (hx + 2.2, yf - 0.4, 4.75), (hx + 2.6, yb + 0.3, -0.6), 0.4, 0.8)
        beam(f'sgFallenPost{i}', (hx + 1.4, yb - 0.3, -0.7), (hx + 3.6, yb - 4.4, -0.75), 0.42, 0.8)
        beam(f'sgPlate{i}', (hx - HW, yf - 0.4, 2.75), (hx - HW, yb + 0.6, 0.3), 0.24)
    else:                                         # the third: stumps, fallen beams and saplings in the pit
        for s, y, h in ((-1, yf, 1.8), (1, yf, 1.2), (-1, yb, 0.9), (1, yb, 2.2)):
            post(f'sgStump{i}{s}{y:.0f}', hx + s * HW, y, h, 0.36)
        beam(f'sgFallenA{i}', (hx - 2.4, yf + 0.4, -0.55), (hx - 1.0, yb - 0.4, -0.65), 0.4, 0.9)
        beam(f'sgFallenB{i}', (hx + 0.8, yf + 1.2, -0.6), (hx + 3.0, yb - 1.0, -0.55), 0.38, 0.9)
        beam(f'sgFallenC{i}', (hx - 3.6, yb - 1.6, 0.25), (hx + 2.0, yb - 0.4, -0.05), 0.3, 0.9)
for x, y, z, h in ((HX[2] + 1.3, -1.6, -1.0, 2.6), (HX[2] - 1.4, 0.8, -1.0, 2.0), (HX[2] + 1.8, 2.2, -1.0, 3.0)):   # saplings in the third pit
    lathe(f'sgSapling{x:.0f}{y:.0f}', MATS['spruce'], [(0.0, 0.0), (0.7 * S, 0.3 * S), (0.4 * S, 0.5 * h * S), (0.5 * S, 0.55 * h * S), (0.0, h * S)], PL.p(x, y, z),
          segs=10, smooth=True)


# ------------------------------------------------------------------ the forest behind, ferns at its edge


def conifer(name, x, y, h, rr, mat):
    """A spruce or a cedar at the forest's edge: tiers of branches sweeping down to the ground, narrowing to
    the top."""
    tiers, z0 = 6, -0.1
    prof = [(0.0, z0 * S)]
    for j in range(tiers):
        z = z0 + (h - z0) * j / tiers
        q = rr * (1.0 - j / tiers) ** 0.9
        prof += [(q * S, z * S), (q * 0.55 * S, (z + 0.55 * (h - z0) / tiers) * S)]
    prof.append((0.0, h * S))
    lathe(f'{name}Crown', MATS[mat], prof, PL.p(x, y, H(x, y)), segs=14, smooth=True, sx=rng.uniform(0.9, 1.1), sy=rng.uniform(0.9, 1.1))


trees = []
for k in range(30):
    x = -21.0 + 42.0 * (k + rng.uniform(0.2, 0.8)) / 30
    y = edge(x) + 2.4 + rng.uniform(0.0, 5.0)
    trees.append((x, y, rng.uniform(7.0, 9.5), rng.uniform(1.8, 2.4)))
for x, y in ((-18.5, -3.5), (-18.8, 1.0), (18.5, -3.0), (18.8, 1.4)):
    trees.append((x, y, rng.uniform(6.0, 8.0), rng.uniform(1.8, 2.1)))
for k, (x, y, h, rr) in enumerate(trees):
    if math.hypot(x, y) + rr < PL.reach - 1.2:
        conifer(f'sgTree{k}', x, y, h, rr, 'cedarTree' if k % 3 == 0 else 'spruce')
for _ in range(70):                               # ferns and salal along the forest's edge
    x = rng.uniform(-20.0, 20.0)
    y = edge(x) + rng.uniform(-0.6, 1.4)
    if math.hypot(x, y) < PL.reach - 1.5:
        K.blob('fern', x, y, H(x, y) + 0.2, rng.uniform(0.5, 0.9), 0.6)
for _ in range(60):                               # ferns in the meadow, kept clear of the poles and houses
    x, y = rng.uniform(-18.0, 18.0), rng.uniform(-10.2, edge(0.0))
    if abs(y - YR) > 1.4 and abs(y + 9.8) > 0.9 and all(abs(x - hx) > HW + 0.8 or y < HF - 1.4 for hx in HX) and math.hypot(x, y) < PL.reach - 1.5:
        K.blob('fern', x, y, H(x, y) + 0.1, rng.uniform(0.3, 0.5), 0.7)

# ------------------------------------------------------------------ the beach: driftwood, rocks; the sea
for x0, y0, x1, y1, r in ((-12.0, -12.6, -7.5, -12.0, 0.3), (-4.5, -13.4, -0.8, -12.6, 0.25), (6.5, -12.4, 11.0, -13.2, 0.32), (12.5, -12.2, 15.0, -13.6, 0.22),
                          (1.0, -14.2, 3.4, -13.9, 0.2)):
    beam(f'sgDrift{x0:.0f}', (x0, y0, H(x0, y0) + r * 0.7), (x1, y1, H(x1, y1) + r * 0.7), r, 0.0)
for _ in range(26):
    x = rng.uniform(-18.0, 18.0)
    y = shore(x) + rng.uniform(-1.2, 1.6)
    if math.hypot(x, y) < PL.reach - 1.5:
        K.blob('rock', x, y, max(H(x, y), WL - 0.3), rng.uniform(0.4, 1.0), 0.55)
K.clipped('water', [(-40.0, -60.0), (40.0, -60.0), (40.0, -13.0), (-40.0, -13.0)], WL - 0.8, WL)

# ------------------------------------------------------------------ visitors
spots = [(-6.8, -6.4, 0.0), (4.0, -6.6, 0.0), (14.2, -6.3, 0.0), (-3.2, -12.2, H(-3.2, -12.2)), (9.0, -12.8, H(9.0, -12.8)), (-9.6, -1.0, -1.0)]
K.people(spots, PL.people_scale(1.0), seed=240832)

K.build(MATS)
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the village turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sgang-gwaay')
