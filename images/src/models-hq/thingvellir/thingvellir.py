# Þingvellir, Iceland, in the high-quality look (hq.py, parts.py), laid out in metres: the rift valley at
# the Alþingi's old meeting place. Across the back the Almannagjá wall, the edge of the North American
# plate: its lava flows in layers, the lowest of dark basalt streaked by its joints, a band of brown
# scoria, then a colonnade of hexagonal basalt columns, a mossy ledge, a top flow of blocky basalt and the
# soil and moss over it; deep joints and clefts in the face, fallen blocks and scree at its foot, the
# mossy plateau behind with its own open fissures, all cut cleanly at the tile's edge in the same layers.
# The Öxará running across the plateau and over the wall as Öxarárfoss, falling in strands down the
# layers onto two ledges and into its pool in spray and foam; the river then winding through the valley
# with rocks, riffles and gravel banks into the shallows of Þingvallavatn at the front, stones along its
# shore. In front of the wall the low block of the
# Lögberg with its flagpole and Iceland's flag, a boardwalk up to its viewing deck, the gravel path along
# the gorge's floor; the wooden footbridge over the Öxará. Þingvallabær, the farmhouse of five white
# gables: clapboard walls, bargeboards and finials, framed windows and doors, chimneys and dark green
# roofs in sheet courses with ridge caps; the little white church of Þingvellir, its tower with louvred
# belfry and spire, its framed windows and door, inside its churchyard's low stone wall under turf with
# gate posts, crosses and headstones. Mossy heath with fields of frost hummocks (þúfur) and outcrops of
# old lava, the farm's grass, dwarf birch in clumps, birches by the farm, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P thingvellir.py -- thingvellir-1024.png 1024 thingvellir.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1152)
PL = Plan(0.042, origin=(0.0, 0.0))
S = PL.S
ROT = math.radians(-10.0)             # the scene is turned at the end so the wall faces the camera


def node_of(mat, kind):
    return [x for x in mat.node_tree.nodes if x.bl_idname == kind][0]


def mottle(mat, colour, scale, lo=0.5, hi=0.68):
    """Flecks of a second colour (moss cushions, tufts, lichen, stones) over a material's own."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 4.0
    l.new(node_of(mat, 'ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = lo
    ramp.color_ramp.elements[1].position = hi
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    base = bsdf.inputs['Base Color']
    if base.links:
        l.new(base.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = base.default_value
    mix.inputs[7].default_value = lin(colour)
    l.new(ramp.outputs['Color'], mix.inputs[0])
    l.new(mix.outputs[2], base)
    return mat


# ------------------------------------------------------------------ materials
M['tvHeath'] = mottle(mottle(mottle(material('tvHeath', '#7b8f55', 0.93, vary='#687b48', vary_scale=60, bump=0.6, bump_scale=800),
                                    '#a9ad70', 170, 0.55, 0.67), '#56604a', 420, 0.65, 0.72), '#8f9d63', 1100, 0.6, 0.7)
M['tvGrass'] = mottle(mottle(mottle(material('tvGrass', '#6c9946', 0.92, vary='#5a873b', vary_scale=60, bump=0.6, bump_scale=800),
                                    '#8db55c', 300, 0.52, 0.66), '#4c7534', 120, 0.6, 0.72), '#a3c06a', 700, 0.62, 0.7)
M['tvMoss'] = mottle(material('tvMoss', '#7f9a52', 0.95, vary='#91a65c', vary_scale=60, bump=0.6, bump_scale=500), '#64793f', 200, 0.55, 0.7)
M['tvBasaltA'] = cavity(thatch('tvBasaltA', '#5c5e5a', '#3d3f3d', scale=55.0, streak=9.0, rough=0.85, bump=0.5), 0.03, 0.4)
M['tvColumn'] = cavity(banded(material('tvColumn', '#53554f', 0.8, vary='#62635c', vary_scale=30, bump=0.3, bump_scale=300), 'Z', 0.314 / (0.55 * S), strength=0.45), 0.02, 0.4)
M['tvColumnTop'] = material('tvColumnTop', '#6f7068', 0.85, vary='#7d8a5a', vary_scale=40, bump=0.3, bump_scale=300)
M['tvBasaltB'] = cavity(thatch('tvBasaltB', '#64655f', '#464844', scale=45.0, streak=6.0, rough=0.85, bump=0.5), 0.03, 0.4)
M['tvBasaltC'] = cavity(masonry('tvBasaltC', '#65615a', '#47443f', scale=10.0, rough=0.88, vary='#716c64'), 0.03, 0.4)
M['tvScoria'] = material('tvScoria', '#6d5a4b', 0.92, vary='#5d4c40', vary_scale=40, bump=0.6, bump_scale=300)
M['tvCleft'] = material('tvCleft', '#2a2b29', 0.9, vary='#353633', vary_scale=40)
M['tvTalus'] = mottle(material('tvTalus', '#6d6c65', 0.95, vary='#5c5b55', vary_scale=120, bump=0.8, bump_scale=500), '#7d8c55', 90, 0.6, 0.72)
M['tvWater'] = material('tvWater', '#3e8d9c', 0.06, vary='#4a9daa', vary_scale=8, bump=0.06, bump_scale=60, coat=0.6)
M['tvPath'] = mottle(material('tvPath', '#a39c8a', 0.95, vary='#958e7c', vary_scale=150, bump=0.5, bump_scale=900), '#87806f', 380, 0.55, 0.7)
M['tvSoil'] = material('tvSoil', '#5a4c3d', 0.95, vary='#4b3f33', vary_scale=60, bump=0.6, bump_scale=300)
M['tvBank'] = mottle(material('tvBank', '#8a8478', 0.95, vary='#77726a', vary_scale=200, bump=0.8, bump_scale=900), '#5e5b55', 500, 0.55, 0.7)
M['tvFall'] = thatch('tvFall', '#f4f8f8', '#a8cad3', scale=380.0, streak=25.0, rough=0.3, bump=0.25)
M['tvFoam'] = material('tvFoam', '#eef4f4', 0.6)
M['tvMist'] = material('tvMist', '#f3f7f8', 0.7)
M['tvMist'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.3
M['tvBlock'] = cavity(material('tvBlock', '#4f514d', 0.85, vary='#5f605a', vary_scale=40, bump=0.5, bump_scale=200), 0.03, 0.45)
M['tvWetRock'] = material('tvWetRock', '#3c3e3c', 0.35, vary='#4a4b47', vary_scale=40, bump=0.3, bump_scale=200)
M['tvBoard'] = cavity(banded(material('tvBoard', '#f1efe7', 0.7, vary='#e6e3d9', vary_scale=40, bump=0.05, bump_scale=200), 'Z', 0.314 / (0.17 * S), strength=0.4), 0.02, 0.5)
M['tvTrim'] = material('tvTrim', '#f8f7f2', 0.6)
M['tvGreen'] = material('tvGreen', '#2f5a48', 0.6, vary='#295140', vary_scale=40)
M['tvRoof'] = cavity(banded(material('tvRoof', '#3c5a4c', 0.55, vary='#456454', vary_scale=30, metallic=0.2), 'Y', 0.314 / (0.14 * S), strength=0.35, profile='SIN'), 0.02, 0.5)
M['tvRoofX'] = cavity(banded(material('tvRoofX', '#3c5a4c', 0.55, vary='#456454', vary_scale=30, metallic=0.2), 'X', 0.314 / (0.14 * S), strength=0.35, profile='SIN'), 0.02, 0.5)
M['tvGlass'] = material('tvGlass', '#3f4f5a', 0.35, vary='#4d5e6a', vary_scale=8)
M['tvDoor'] = material('tvDoor', '#2d4f40', 0.65, vary='#27463a', vary_scale=40, bump=0.15, bump_scale=200)
M['tvStone'] = cavity(masonry('tvStone', '#8f8b82', '#5f5c57', scale=60.0, rough=0.85, vary='#9a968c'), 0.02, 0.5)
M['tvChimney'] = cavity(material('tvChimney', '#e9e6dc', 0.8, vary='#dcd8cd', vary_scale=40, bump=0.1, bump_scale=200), 0.02, 0.5)
M['tvRubble'] = cavity(rubble('tvRubble', '#86817a', '#545049', 0.5, 0.3, S, vary='#6f6a62'), 0.03, 0.45)
M['tvTurf'] = mottle(material('tvTurf', '#6f9445', 0.95, vary='#5f8339', vary_scale=60, bump=0.7, bump_scale=400), '#8aa758', 200, 0.55, 0.7)
M['tvWood'] = cavity(material('tvWood', '#8c7a62', 0.85, vary='#7a6a55', vary_scale=60, bump=0.3, bump_scale=300), 0.02, 0.5)
M['tvPost'] = material('tvPost', '#5e5142', 0.85, vary='#51463a', vary_scale=60)
M['tvGrave'] = material('tvGrave', '#f3f2ec', 0.6)
M['tvHeadstone'] = material('tvHeadstone', '#8d8c86', 0.7, vary='#7d7c76', vary_scale=40, bump=0.2, bump_scale=200)
M['tvIron'] = material('tvIron', '#2f3133', 0.5, metallic=0.6)
M['tvGilt'] = material('tvGilt', '#c9a54a', 0.35, metallic=0.8)
M['tvFlagBlue'] = material('tvFlagBlue', '#1f4c9c', 0.7)
M['tvFlagWhite'] = material('tvFlagWhite', '#f4f4f0', 0.7)
M['tvFlagRed'] = material('tvFlagRed', '#c8322c', 0.7)
M['tvShrub'] = material('tvShrub', '#5b7739', 0.9, vary='#4d682f', vary_scale=40, bump=0.4, bump_scale=400)
M['tvShrubLight'] = material('tvShrubLight', '#7f9447', 0.9, vary='#70853e', vary_scale=40, bump=0.4, bump_scale=400)
M['tvBirch'] = material('tvBirch', '#6e9446', 0.85, vary='#5f853c', vary_scale=40, bump=0.4, bump_scale=400)
M['tvBirchLight'] = material('tvBirchLight', '#8aab55', 0.85, vary='#7b9c4b', vary_scale=40, bump=0.4, bump_scale=400)
M['tvBark'] = material('tvBark', '#d9d4c8', 0.8, vary='#8e8a80', vary_scale=200)


# ------------------------------------------------------------------ the land: the wall's layers, the plateau, the gorge, the Lögberg, the Öxará
def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def face(X):
    """Where the Almannagjá wall's foot runs (its y)."""
    return 16.5 + 0.8 * math.sin(0.15 * X) + 0.5 * math.sin(0.37 * X + 1.0) - 0.0025 * X * X


def lip_y(X):
    """Where the Lögberg block's lip over the gorge runs (its y)."""
    return face(X) - 7.0 + 0.4 * math.sin(0.5 * X)


def shore(X):
    """Where Þingvallavatn's shore runs across the front of the tile (the lake lies below this y)."""
    return -2.0 - (X + 36.0) * 0.81 + 1.4 * math.sin(0.3 * X) + 0.8 * math.sin(0.7 * X + 1.0)


def ztop(X):
    return 11.5 + 0.5 * math.sin(0.13 * X) + 0.25 * math.sin(0.41 * X + 2.0)


def zA(X):
    return 3.95 + 0.45 * math.sin(0.21 * X + 1.0) + 0.2 * math.sin(0.53 * X)


def zB(X):
    return 7.95 + 0.4 * math.sin(0.17 * X + 3.0) + 0.2 * math.sin(0.47 * X + 1.0)


def fA(X):
    return 0.12 * math.sin(2.7 * X) + 0.07 * math.sin(6.3 * X)


def fB(X):
    return 0.65 + 0.1 * math.sin(1.9 * X + 1.0)


def fC(X):
    return 1.3 + 0.15 * math.sin(1.3 * X + 2.0) + 0.08 * math.sin(4.4 * X)


FALL_X = -2.5
CLEFTS = [(-27.5, 0.8, 1.5), (-20.0, 0.6, 1.1), (-10.5, 0.9, 1.7), (FALL_X, 3.8, 0.5), (7.0, 0.7, 1.2), (13.5, 0.9, 1.6), (21.5, 0.6, 1.1),
          (27.5, 0.8, 1.4)]
CRACKS = [(-28.0, -9.0, 5.2), (10.0, 26.0, 5.8)]          # open fissures across the plateau: from x, to x, how far behind the wall's foot


def cleft(X):
    d = 0.0
    for cx, w, dep in CLEFTS:
        t = abs(X - cx) / (w / 2)
        if t < 1.0:
            d = max(d, dep * (1 - t ** 4))
    return d


def crack(X, Y):
    """How deep the plateau's fissures are at a point (0 outside them)."""
    for x0, x1, back in CRACKS:
        if x0 < X < x1:
            yc = face(X) + back + 0.5 * math.sin(0.4 * X)
            w = 0.45 * min(1.0, (X - x0) / 3.0, (x1 - X) / 3.0)
            if abs(Y - yc) < w:
                return 4.0
    return 0.0


def wall(X, d, floor):
    """The wall's height d metres behind its foot: three lava flows, each a near-upright face, the ledges
    between them, the plateau on top."""
    a, b, c = fA(X), fB(X), fC(X)
    za, zb, zt = zA(X), zB(X), ztop(X)
    if d < a:
        return floor
    if d < a + 0.12:
        return lerp(floor, za, (d - a) / 0.12)
    if d < b:
        return za + 0.2 * (d - a - 0.12) / (b - a - 0.12)
    if d < b + 0.1:
        return lerp(za + 0.2, zb, (d - b) / 0.1)
    if d < c:
        return zb + 0.2 * (d - b - 0.1) / (c - b - 0.1)
    if d < c + 0.12:
        return lerp(zb + 0.2, zt, (d - c) / 0.12)
    return zt + 0.12 * math.sin(0.6 * X) * math.sin(0.45 * d)


def segs_of(pts):
    out, s = [], 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        out.append((ax, ay, bx, by, L, s))
        s += L
    return out


def near(segs, X, Y):
    """The distance from a point to a line of segments, and how far along it the nearest point is."""
    best, along = 1e9, 0.0
    for ax, ay, bx, by, L, s in segs:
        t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / (L * L)))
        d = math.hypot(X - ax - (bx - ax) * t, Y - ay - (by - ay) * t)
        if d < best:
            best, along = d, s + L * t
    return best, along


def point_on(segs, s):
    for ax, ay, bx, by, L, s0 in segs:
        if s <= s0 + L:
            t = (s - s0) / L
            return ax + (bx - ax) * t, ay + (by - ay) * t, (bx - ax) / L, (by - ay) / L
    ax, ay, bx, by, L, s0 = segs[-1]
    return bx, by, (bx - ax) / L, (by - ay) / L


POOL = (FALL_X, face(FALL_X) - 2.6, 3.0)
WL0 = -0.25                                                  # the pool's water
WLL = -0.55                                                  # the lake's
WLT = ztop(FALL_X) - 0.8                                     # the river's water on the plateau
TOP = segs_of([(-6.5, 40.0), (-5.6, 31.0), (-3.8, 23.5), (FALL_X, face(FALL_X) + 1.5)])
RIVER = segs_of([(POOL[0], POOL[1]), (-1.5, 9.0), (-3.4, 3.0), (-2.4, -3.0), (0.2, -9.5), (1.6, -15.5), (0.4, -21.5), (0.8, -28.0), (0.2, -42.0)])
PATHS = [(segs_of([(X, face(X) - 3.7) for X in (-38.0, -30.0, -22.0, -15.0, -10.0)] + [(-6.0, 10.3), (-6.6, 5.0), (-6.4, -1.0), (-5.6, -6.0)]), 0.75),
         (segs_of([(2.9, -6.0), (6.5, -12.5), (10.5, -20.8), (16.5, -21.2), (16.5, -19.3)]), 0.65),
         (segs_of([(2.9, -6.0), (3.9, -1.0), (5.0, 2.1), (28.5, 2.1)]), 0.7)]
FIELD = (2.5, -24.0)                                         # the home field: x beyond, y beyond


def wlr(s):
    return WL0 - 0.25 * min(1.0, s / 45.0)


def hwr(s):
    return 1.6 + 0.6 * min(1.0, s / 25.0) + 0.25 * math.sin(0.4 * s)


def floor_z(X, Y, f):
    rough = 0.05 * math.sin(0.31 * X) * math.sin(0.27 * Y) if X < FIELD[0] else 0.0
    return rough + 0.1 * ease((Y - (f - 11.0)) / 3.0)


def lip(X, Y, f, fl):
    """The Lögberg's block: rising gently from the valley to its lip over the gorge, west of the river."""
    fade = ease((-5.0 - X) / 4.0)
    if fade <= 0.0:
        return fl
    ye = lip_y(X)
    if Y < ye - 9.0 or Y > ye + 0.45:
        return fl
    if Y <= ye:
        h = 1.3 * ease((Y - (ye - 9.0)) / 9.0) * (1.0 + 0.12 * math.sin(1.7 * X))
    else:
        h = 1.3 * (1 - (Y - ye) / 0.45)
    return fl + h * fade


def gh(X, Y):
    f = face(X)
    fl = floor_z(X, Y, f)
    amp = 1.3 + 0.6 * math.sin(0.45 * X) + 0.4 * math.sin(1.1 * X + 2.0)
    talus = fl + amp * ease((Y - (f - 3.2)) / 3.2) ** 1.4
    z = max(wall(X, Y - f - cleft(X), fl), talus, lip(X, Y, f, fl))
    if Y > f + 2.0:
        z -= crack(X, Y)
    if Y > f + 0.3:
        d, s = near(TOP, X, Y)
        if d < 2.6:
            z = min(z, WLT if d < 1.4 else WLT + 1.2 * ease((d - 1.4) / 1.2))
    if Y < f + cleft(X) + fA(X) - 0.05:
        dp = math.hypot(X - POOL[0], Y - POOL[1])
        if dp < POOL[2] + 1.6:
            z = min(z, WL0 if dp < POOL[2] else WL0 + 0.12 + 1.4 * ease((dp - POOL[2]) / 1.6))
        d, s = near(RIVER, X, Y)
        hw = hwr(s)
        if d < hw + 1.3:
            w = wlr(s)
            z = min(z, w if d < hw else w + 0.1 + 0.4 * ease((d - hw) / 1.3))
    ds = shore(X) - Y
    if ds > -2.2:
        z = min(z, WLL if ds > 0.0 else WLL + 0.12 + 0.45 * ease(-ds / 2.2))
    return z


def plan_of(x, y):
    xr, yr = x * math.cos(ROT) + y * math.sin(ROT), -x * math.sin(ROT) + y * math.cos(ROT)
    return xr / S + PL.ox, yr / S + PL.oy


HEATH, GRASS, MOSS, BASA, BASB, BASC, SCORIA, CLEFT, TALUS, WATER, PATH, SOIL, BANK = range(13)


def strata(X, zm):
    if zm > ztop(X) - 0.45:
        return SOIL
    if zm > zB(X) + 0.25:
        return BASC
    if zm > zB(X) - 0.35:
        return SCORIA
    if zm > zA(X) + 0.25:
        return BASB
    if zm > zA(X) - 0.4:
        return SCORIA
    return BASA


def is_water(X, Y, zm):
    f = face(X)
    if Y < shore(X) + 0.05 and zm < WLL + 0.04:
        return True
    if Y > f and zm < WLT + 0.04 and near(TOP, X, Y)[0] < 1.45:
        return True
    if Y < f + cleft(X) + fA(X) and zm < WL0 + 0.04:
        if math.hypot(X - POOL[0], Y - POOL[1]) < POOL[2] + 0.05:
            return True
        d, s = near(RIVER, X, Y)
        return d < hwr(s) + 0.05 and zm < wlr(s) + 0.04
    return False


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    zm = z / S
    f = face(X)
    if is_water(X, Y, zm):
        return WATER
    if nz < 0.5:
        if Y > f - 0.4 and zm > 0.6:
            if Y > f + 2.0 and crack(X, Y) > 0.0:
                return CLEFT
            if cleft(X) > 0.25 and abs(X - FALL_X) > 2.0:
                return CLEFT
            return strata(X, zm)
        return TALUS
    if Y > f + 0.3 and zm > ztop(X) - 0.9:
        return MOSS if math.sin(0.35 * X) + math.sin(0.28 * Y + 1.0) > 0.9 else HEATH
    if Y > f - 0.2 and zm > 2.5:
        return MOSS
    d, s = near(RIVER, X, Y)
    if Y < f and (d < hwr(s) + 0.6 or Y < shore(X) + 1.6):
        return BANK
    if Y > f - 3.4 and zm > floor_z(X, Y, f) + 0.12:
        return TALUS
    for segs, hw in PATHS:
        if near(segs, X, Y)[0] < hw:
            return PATH
    if X > FIELD[0] and Y > FIELD[1]:
        return GRASS
    return HEATH


def side(z, x, y):
    X, Y = plan_of(x, y)
    zm = z / S
    if is_water(X, Y, zm + 0.02):
        return WATER
    if Y > face(X) - 0.5:
        return strata(X, zm)
    return GRASS if X > FIELD[0] and Y > FIELD[1] else HEATH


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S,
                   [M['tvHeath'], M['tvGrass'], M['tvMoss'], M['tvBasaltA'], M['tvBasaltB'], M['tvBasaltC'], M['tvScoria'], M['tvCleft'], M['tvTalus'],
                    M['tvWater'], M['tvPath'], M['tvSoil'], M['tvBank']], pick, rings=380, segs=1150, side=side, side_rows=10)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def inside(x, y, margin):
    return PL.r(x, y) < PL.reach - margin


# ------------------------------------------------------------------ the colonnade of basalt columns in the middle flow
def on_heath(X, Y):
    """Whether a point lies on the open heath of the valley (not the field, the river, the lake, a path or the Lögberg's boardwalk)."""
    d, s = near(RIVER, X, Y)
    return Y < face(X) - 3.6 and not (X > FIELD[0] and Y > FIELD[1]) and d > hwr(s) + 1.6 and Y > shore(X) + 2.5 \
        and all(near(segs, X, Y)[0] > hw + 0.6 for segs, hw in PATHS) and not (-19.0 < X < -5.0 and -1.0 < Y < lip_y(X) + 1.0)


COLS = bmesh.new()
x = -35.0
while x < 35.0:
    r = rng.uniform(0.37, 0.46)
    x += r * 1.8
    yc = face(x) + cleft(x) + fB(x) - 0.12 + rng.uniform(-0.1, 0.1)
    if abs(x - FALL_X) < 2.6 or cleft(x) > 0.05 or not inside(x, yc, 1.2) or rng.random() < 0.06:
        continue
    z0 = zA(x) - 0.4
    z1 = zA(x) + rng.uniform(0.6, 1.8) if rng.random() < 0.1 else zB(x) - 0.05 - rng.choice((0.0, 0.0, 0.0, 0.3, 0.6, 1.1))
    turn = rng.uniform(0, math.pi / 3)
    ring = lambda rr, z: [COLS.verts.new(PL.p(x + rr * math.cos(turn + k * math.pi / 3), yc + rr * math.sin(turn + k * math.pi / 3), z)) for k in range(6)]
    low, mid, top = ring(r, z0), ring(r, z1 - 0.1), ring(r - 0.08, z1)
    centre = COLS.verts.new(PL.p(x, yc, z1 + rng.uniform(-0.03, 0.06)))
    for k in range(6):
        n = (k + 1) % 6
        COLS.faces.new((low[k], low[n], mid[n], mid[k])).material_index = 0
        COLS.faces.new((mid[k], mid[n], top[n], top[k])).material_index = 1
        COLS.faces.new((top[k], top[n], centre)).material_index = 1
multi('columns', COLS, [M['tvColumn'], M['tvColumnTop']], smooth=False)


# ------------------------------------------------------------------ fallen blocks, scree, lava on the heath, rocks in the river and the lake
def block(bm, x, y, z, sx, sy, sz, a, tilt, lr):
    """An angular block of basalt (moss on its top faces when built with multi)."""
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1))
    vs = bmesh.ops.create_cube(bm, size=1.0, matrix=m)['verts']
    for v in vs:
        v.co += Vector((lr.uniform(-0.13, 0.13) * sx * S, lr.uniform(-0.13, 0.13) * sy * S, lr.uniform(-0.1, 0.1) * sz * S))


BLOCKS = bmesh.new()
for _ in range(170):
    X = rng.uniform(-35.0, 33.0)
    Y = face(X) - rng.uniform(0.3, 7.0) * rng.random() ** 0.6
    size = rng.uniform(0.4, 1.3) * (2.2 if rng.random() < 0.12 else 1.0)
    if not inside(X, Y, size + 1.0) or math.hypot(X - POOL[0], Y - POOL[1]) < POOL[2] + 1.8 or abs(X - FALL_X) < 3.0:
        continue
    if any(near(segs, X, Y)[0] < hw + size for segs, hw in PATHS) or near(RIVER, X, Y)[0] < 4.0 or (X > 3.0 and Y < face(X) - 3.0):
        continue
    block(BLOCKS, X, Y, gh(X, Y) + size * 0.25, size * rng.uniform(0.9, 1.5), size * rng.uniform(0.8, 1.2), size * rng.uniform(0.6, 1.0),
          rng.uniform(0, math.pi), rng.uniform(-0.25, 0.25), rng)
for _ in range(40):                                                                     # outcrops of old lava on the heath
    X, Y = rng.uniform(-34.0, 8.0), rng.uniform(-34.0, 8.0)
    if not inside(X, Y, 3.0) or not on_heath(X, Y):
        continue
    for k in range(rng.randint(2, 5)):
        x, y, size = X + rng.uniform(-1.6, 1.6), Y + rng.uniform(-1.2, 1.2), rng.uniform(0.35, 0.9)
        block(BLOCKS, x, y, gh(x, y) + size * 0.1, size * 1.4, size, size * 0.6, rng.uniform(0, math.pi), rng.uniform(-0.15, 0.15), rng)
for f in BLOCKS.faces:
    f.normal_update()
    f.material_index = 1 if f.normal.z > 0.65 else 0
multi('fallenBlocks', BLOCKS, [M['tvBlock'], M['tvMoss']], smooth=False)
WET = bmesh.new()
for s in [rng.uniform(3.0, 38.0) for _ in range(24)]:
    x, y, tx, ty = point_on(RIVER, s)
    u = rng.uniform(-0.75, 0.75) * hwr(s)
    x, y = x - ty * u, y + tx * u
    if inside(x, y, 1.5) and y > shore(x) + 0.5:
        r = rng.uniform(0.3, 0.6)
        block(WET, x, y, wlr(s) + r * 0.05, r * 1.3, r, r * 0.8, rng.uniform(0, math.pi), rng.uniform(-0.2, 0.2), rng)
for k in range(24):                                                                     # rocks round the pool
    a = math.pi * 0.15 + math.pi * 0.7 * rng.random() + math.pi
    r = POOL[2] + rng.uniform(-0.3, 0.6)
    x, y = POOL[0] + r * math.cos(a), POOL[1] + r * math.sin(a)
    if y < face(x) - 0.2:
        rr = rng.uniform(0.35, 0.8)
        block(WET, x, y, WL0 + rr * 0.15, rr * 1.2, rr, rr * 0.9, rng.uniform(0, math.pi), rng.uniform(-0.3, 0.3), rng)
for _ in range(40):                                                                     # stones in the lake's shallows
    x = rng.uniform(-34.0, 6.0)
    y = shore(x) - rng.uniform(0.2, 2.5)
    if inside(x, y, 1.5):
        rr = rng.uniform(0.3, 0.75)
        block(WET, x, y, WLL + rr * 0.1, rr * 1.3, rr, rr * 0.8, rng.uniform(0, math.pi), rng.uniform(-0.2, 0.2), rng)
multi('riverRocks', WET, [M['tvWetRock']], smooth=False)

# ------------------------------------------------------------------ Öxarárfoss: strands down the layers, spray and foam, riffles on the river
FALL = bmesh.new()
FOAM, MIST = [], []
for i in range(11):
    xs = FALL_X - 1.6 + 3.2 * (i + 0.5) / 11 + rng.uniform(-0.08, 0.08)
    ws = rng.uniform(0.3, 0.55)
    base = face(xs) + cleft(xs)
    a, b, c = fA(xs), fB(xs), fC(xs)
    za, zb = zA(xs), zB(xs)
    prof = [(c + 0.2, WLT + 0.03), (c + 0.02, WLT - 0.35), (c - 0.18, zb + 1.3), (c - 0.28, zb + 0.32), (b + 0.3, zb + 0.26), (b - 0.02, zb - 0.15),
            (b - 0.18, za + 1.6), (b - 0.25, za + 0.32), (a + 0.3, za + 0.25), (a - 0.03, za - 0.2), (a - 0.3, 2.2), (a - 0.65, 0.8), (a - 1.0, WL0 + 0.02)]
    left, right = [], []
    for j, (d, z) in enumerate(prof):
        wob = 0.06 * math.sin(j * 1.7 + i)
        left.append(FALL.verts.new(PL.p(xs - ws / 2 + wob, base + d, z)))
        right.append(FALL.verts.new(PL.p(xs + ws / 2 + wob, base + d, z)))
    for j in range(len(prof) - 1):
        FALL.faces.new((left[j], right[j], right[j + 1], left[j + 1]))
    for d, z, r in ((c - 0.25, zb + 0.35, 0.22), (b - 0.2, za + 0.35, 0.25)):
        FOAM.append((PL.p(xs, base + d, z), r * S, 0.6))
finish('Öxarárfoss', FALL, M['tvFall'], smooth_all=True)
FB = face(FALL_X) + cleft(FALL_X)
for _ in range(55):
    a, r = rng.uniform(0, 2 * math.pi), 2.2 * math.sqrt(rng.random())
    x, y = FALL_X + r * math.cos(a) * 1.2, FB - 1.4 + r * math.sin(a) * 0.8
    if y < FB - 0.2:
        FOAM.append((PL.p(x, y, WL0 + 0.03), rng.uniform(0.2, 0.45) * S, 0.35))
for k in range(28):                                                                     # a ring of ripples round the pool
    a = 2 * math.pi * k / 28
    x, y = FALL_X + 2.4 * math.cos(a), FB - 1.4 + 1.9 * math.sin(a)
    if y < FB - 0.3 and math.hypot(x - POOL[0], y - POOL[1]) < POOL[2] - 0.3:
        FOAM.append((PL.p(x, y, WL0 + 0.02), 0.16 * S, 0.3))
for _ in range(8):
    MIST.append((PL.p(FALL_X + rng.uniform(-1.5, 1.5), FB - rng.uniform(0.5, 1.6), rng.uniform(0.2, 1.4)), rng.uniform(0.35, 0.7) * S, 0.8))
for s in (5.0, 11.0, 17.5, 24.0, 31.0, 38.0):                                          # riffles across the river
    x, y, tx, ty = point_on(RIVER, s)
    if not inside(x, y, 3.5) or y < shore(x) + 1.0:
        continue
    hw = hwr(s)
    for k in range(10):
        u = -hw * 0.85 + 1.7 * hw * k / 9 + rng.uniform(-0.15, 0.15)
        v = rng.uniform(-0.35, 0.35)
        FOAM.append((PL.p(x - ty * u + tx * v, y + tx * u + ty * v, wlr(s) + 0.02), rng.uniform(0.18, 0.36) * S, 0.3))
blob_cloud('foam', M['tvFoam'], FOAM, subdivisions=1)
blob_cloud('spray', M['tvMist'], MIST, subdivisions=2)

# ------------------------------------------------------------------ moss on the ledges and the plateau's edge, dwarf birch in clumps, birches
MOSSB, SHRUBS, SHRUBS2 = [], [], []
x = -35.0
while x < 35.0:
    x += rng.uniform(0.5, 1.1)
    if abs(x - FALL_X) < 2.4 or cleft(x) > 0.05:
        continue
    base = face(x) + cleft(x)
    for d, z in (((fB(x) + 0.1 + fC(x)) / 2, zB(x) + 0.22), (fC(x) + 0.32, ztop(x) + 0.05)):
        if inside(x, base + d, 1.0) and rng.random() < 0.75:
            MOSSB.append((PL.p(x, base + d, z), rng.uniform(0.28, 0.5) * S, 0.55))
blob_cloud('mossTufts', M['tvMoss'], MOSSB, subdivisions=2)
for _ in range(60):
    X, Y = rng.uniform(-35.0, 35.0), rng.uniform(-35.0, 35.0)
    f = face(X)
    plateau = Y > f + fC(X) + 1.5
    if not inside(X, Y, 3.0) or not (on_heath(X, Y) or plateau):
        continue
    for _ in range(rng.randint(3, 7)):
        x, y = X + rng.uniform(-2.2, 2.2), Y + rng.uniform(-1.6, 1.6)
        if not inside(x, y, 1.5) or crack(x, y) > 0.0 or near(TOP, x, y)[0] < 2.8 or (plateau and y < face(x) + fC(x) + 1.0) or (not plateau and not on_heath(x, y)):
            continue
        z = gh(x, y)
        for k in range(rng.randint(2, 4)):
            (SHRUBS if rng.random() < 0.6 else SHRUBS2).append((PL.p(x + rng.uniform(-0.45, 0.45), y + rng.uniform(-0.45, 0.45), z + 0.12),
                                                                rng.uniform(0.28, 0.55) * S, 0.55))
blob_cloud('dwarfBirch', M['tvShrub'], SHRUBS, subdivisions=2)
blob_cloud('dwarfBirchLight', M['tvShrubLight'], SHRUBS2, subdivisions=2)
HUMMOCKS = []                                                                           # þúfur: fields of low frost hummocks on the heath and the plateau
Y = -35.0
while Y < 35.0:
    X = -35.0 + rng.uniform(0.0, 1.1)
    while X < 35.0:
        x, y = X + rng.uniform(-0.3, 0.3), Y + rng.uniform(-0.3, 0.3)
        plateau = y > face(x) + fC(x) + 1.5 and crack(x, y) <= 0.0 and near(TOP, x, y)[0] > 2.6
        patch = math.sin(0.23 * x + 0.7) * math.sin(0.19 * y + 1.3) + 0.4 * math.sin(0.5 * x - 0.4 * y)
        if patch > 0.05 and inside(x, y, 1.5) and (plateau or on_heath(x, y)):
            HUMMOCKS.append((PL.p(x, y, gh(x, y) - 0.05), rng.uniform(0.38, 0.6) * S, 0.42))
        X += rng.uniform(0.95, 1.25)
    Y += 1.0
blob_cloud('hummocks', M['tvHeath'], HUMMOCKS, subdivisions=1)


def birch(name, x, y, h, r, seed):
    """An Icelandic birch: two or three pale crooked stems and a light crown of leaf clusters."""
    lr = random.Random(seed)
    groups = ([], [])
    for k in range(lr.randint(2, 3)):
        a = lr.uniform(0, 2 * math.pi)
        tx, ty = x + 0.35 * r * math.cos(a), y + 0.35 * r * math.sin(a)
        tube(f'{name}Stem{k}', M['tvBark'], [PL.p(x, y, -0.2), PL.p((x + tx) / 2 + 0.1, (y + ty) / 2, h * 0.35), PL.p(tx, ty, h * 0.7)], h * 0.022 * S, 1)
        for j in range(7):
            b, e = lr.uniform(0, 2 * math.pi), r * lr.uniform(0.1, 0.45)
            groups[j % 2].append((PL.p(tx + e * math.cos(b), ty + e * math.sin(b), h * lr.uniform(0.62, 0.95)), r * lr.uniform(0.25, 0.4) * S, 0.85))
    blob_cloud(name + 'Leaves', M['tvBirch'], groups[0], subdivisions=2)
    blob_cloud(name + 'LeavesLight', M['tvBirchLight'], groups[1], subdivisions=2)


for k, (x, y, h, r) in enumerate(((2.6, 9.5, 4.8, 2.0), (1.2, 13.0, 4.2, 1.8), (30.0, 6.5, 4.0, 1.7), (25.5, -21.5, 3.6, 1.6))):
    if inside(x, y, r + 0.6):
        birch(f'birch{k}', x, y, h, r, 300 + k)


# ------------------------------------------------------------------ Þingvallabær: five white gables
def sheet_gable(xc, y0, y1, hw, h, rise, wall='board', over=0.15, eave=0.3, courses=5, roof='roof'):
    """A gabled roof of dark green sheeting along y over walls hw either side of xc, in courses that
    lap one over the next, its ridge capped; the gable ends filled in the wall's material."""
    if wall:
        K.prism_y(wall, y0, y1, [(xc - hw, h - 0.05), (xc + hw, h - 0.05), (xc, h + rise - 0.3)])
    w = hw + eave
    top = coursed_profile(xc - w, xc + w, h - 0.15, xc, h + rise, courses, lip=0.07)
    K.prism_y(roof, y0 - over, y1 + over, top + [(xc + w, h - 0.32), (xc, h + rise - 0.17), (xc - w, h - 0.32)])
    k = rise / w
    K.prism_y(roof, y0 - over - 0.03, y1 + over + 0.03, [(xc - 0.32, h + rise - 0.32 * k + 0.02), (xc + 0.32, h + rise - 0.32 * k + 0.02), (xc + 0.1, h + rise + 0.12),
                                                          (xc - 0.1, h + rise + 0.12)])


def bargeboards(xc, y, hw, h, rise, eave=0.3, ny=-1.0):
    """White bargeboards up both rakes of a gable at y (facing ny), crossing at the top in a finial."""
    w = hw + eave
    for s in (-1, 1):
        K.relief('trim', xc, y, 0.0, ny, -0.05, 0.1, [(s * w, h - 0.48), (0.0, h + rise - 0.33), (0.0, h + rise + 0.05), (s * w, h - 0.12)])
    K.relief('trim', xc, y, 0.0, ny, -0.05, 0.12, [(-0.07, h + rise - 0.3), (0.07, h + rise - 0.3), (0.07, h + rise + 0.55), (0.0, h + rise + 0.8), (-0.07, h + rise + 0.55)])


FY, BY, HW, HWALL, RISE = 2.8, 10.0, 2.3, 3.0, 3.5
UNITS = [5.6 + 2 * HW * j for j in range(5)]
K.band('stone', [(UNITS[0] - HW, FY), (UNITS[-1] + HW, FY), (UNITS[-1] + HW, BY), (UNITS[0] - HW, BY)], -0.2, 0.45, 0.1)
for j, xc in enumerate(UNITS):
    K.box('board', xc - HW, FY, xc + HW, BY, -0.2, HWALL)
    sheet_gable(xc, FY, BY, HW, HWALL, RISE)
    bargeboards(xc, FY - 0.15, HW, HWALL, RISE)
    for s in (-1, 1):                                                                   # corner boards
        K.relief('trim', xc + s * (HW - 0.09), FY, 0.0, -1.0, -0.05, 0.08, [(-0.09, 0.45), (0.09, 0.45), (0.09, HWALL), (-0.09, HWALL)])
    K.relief('trim', xc, FY, 0.0, -1.0, -0.05, 0.1, [(-HW, HWALL - 0.2), (HW, HWALL - 0.2), (HW, HWALL), (-HW, HWALL)])
    door = j in (1, 3)
    for s in (-1, 1):
        K.window(xc + s * (1.42 if door else 1.0), FY, 0.95, 0.8, 1.05, 0.0, -1.0, shape='rect', frame='green', glass='glass', sill=True, hood='cornice', bars=True, depth=0.2)
    if door:
        K.window(xc, FY, 0.12, 0.95, 2.05, 0.0, -1.0, shape='rect', frame='trim', glass='door', sill=False, bars=False, depth=0.2)
        K.relief('trim', xc, FY, 0.0, -1.0, -0.05, 0.35, [(-0.8, 2.4), (0.8, 2.4), (0.0, 2.85)])
        K.box('stone', xc - 0.75, FY - 0.7, xc + 0.75, FY, -0.2, 0.15)
    K.window(xc, FY, HWALL + 0.45, 0.62, 0.8, 0.0, -1.0, shape='rect', frame='green', glass='glass', sill=True, bars=True, depth=0.2)
    K.opening('green', xc, FY, HWALL + RISE - 1.15, 0.28, 0.28, 0.0, -1.0, 'rect', 0.12)
    if j % 2 == 0:
        K.chimney(xc, BY - 2.6, HWALL + RISE * 0.25, RISE * 0.75 + 0.9, w=0.6, role='chimney', cap='stone')
for y in (FY + 2.0, BY - 2.0):                                                            # windows on the end wall facing the river
    K.window(UNITS[0] - HW, y, 0.95, 0.8, 1.05, -1.0, 0.0, shape='rect', frame='green', glass='glass', sill=True, hood='cornice', bars=True, depth=0.2)
for s in (-1, 1):
    K.relief('trim', UNITS[0] - HW, FY + 0.09 if s < 0 else BY - 0.09, -1.0, 0.0, -0.05, 0.08, [(-0.09, 0.45), (0.09, 0.45), (0.09, HWALL), (-0.09, HWALL)])

# ------------------------------------------------------------------ the church of Þingvellir, its tower, its churchyard
CX, CW, CY0, CY1, CH, CR = 16.5, 3.0, -12.4, -2.0, 4.2, 3.0
K.box('board', CX - CW, CY0, CX + CW, CY1, -0.2, CH)
K.band('stone', [(CX - CW, CY0), (CX + CW, CY0), (CX + CW, CY1), (CX - CW, CY1)], -0.2, 0.5, 0.12)
K.band('trim', [(CX - CW, CY0), (CX + CW, CY0), (CX + CW, CY1), (CX - CW, CY1)], CH - 0.3, CH, 0.08)
for x in (CX - CW, CX + CW):
    for y in (CY0, CY1):
        K.box('trim', x - 0.12, y - 0.12, x + 0.12, y + 0.12, 0.5, CH)
    for y in (CY0 + 2.2, CY0 + 5.2, CY0 + 8.2):
        K.window(x, y, 1.35, 0.95, 1.85, -1.0 if x < CX else 1.0, 0.0, shape='rect', frame='green', glass='glass', sill=True, hood='pediment', bars=True, depth=0.22)
sheet_gable(CX, CY0, CY1, CW, CH, CR, over=0.25, eave=0.35, courses=5)
bargeboards(CX, CY1 + 0.25, CW, CH, CR, eave=0.35, ny=1.0)
bargeboards(CX, CY0 - 0.25, CW, CH, CR, eave=0.35)
TX0, TX1, TY0, TY1 = CX - 1.6, CX + 1.6, CY0 - 3.3, CY0 + 0.1
TO = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('board', TX0, TY0, TX1, TY1, -0.2, 5.4)
K.band('stone', TO, -0.2, 0.5, 0.12)
for x, y in TO:
    K.box('trim', x - 0.12, y - 0.12, x + 0.12, y + 0.12, 0.5, 5.4)
K.string_course('trim', TO, 5.35, out=0.18, h=0.25)
BO = [(TX0 + 0.2, TY0 + 0.2), (TX1 - 0.2, TY0 + 0.2), (TX1 - 0.2, TY1 - 0.2), (TX0 + 0.2, TY1 - 0.2)]
K.box('board', TX0 + 0.2, TY0 + 0.2, TX1 - 0.2, TY1 - 0.2, 5.3, 7.9)
for x, y in BO:
    K.box('trim', x - 0.1, y - 0.1, x + 0.1, y + 0.1, 5.45, 7.9)
for x, y, nx, ny in ((CX, TY0 + 0.2, 0.0, -1.0), (TX0 + 0.2, (TY0 + TY1) / 2, -1.0, 0.0), (TX1 - 0.2, (TY0 + TY1) / 2, 1.0, 0.0), (CX, TY1 - 0.2, 0.0, 1.0)):
    K.opening('trim', x, y, 5.85, 1.35, 1.65, nx, ny, 'round', 0.16)
    K.opening('dark', x, y, 5.95, 1.05, 1.45, nx, ny, 'round', 0.22)
    for k in range(4):
        K.opening('trim', x, y, 6.05 + 0.27 * k, 1.05, 0.08, nx, ny, 'rect', 0.3)
K.cornice('trim', BO, 8.25, out=0.45, h=0.4)
K.polygon_roof('roofX', offset_outline(BO, 0.5), (CX, (TY0 + TY1) / 2, 12.0), 8.2)
lathe('towerBall', M['tvGilt'], [(0.0, 0.0), (0.22 * S, 0.12 * S), (0.22 * S, 0.32 * S), (0.0, 0.44 * S)], PL.p(CX, (TY0 + TY1) / 2, 11.9), segs=12, smooth=True)
bar('towerCross', M['tvGilt'], PL.p(CX, (TY0 + TY1) / 2, 12.3), PL.p(CX, (TY0 + TY1) / 2, 13.5), 0.09 * S)
bar('towerCrossArm', M['tvGilt'], PL.p(CX - 0.35, (TY0 + TY1) / 2, 13.1), PL.p(CX + 0.35, (TY0 + TY1) / 2, 13.1), 0.09 * S)
K.window(CX, TY0, 0.15, 1.1, 2.3, 0.0, -1.0, shape='round', frame='trim', glass='door', sill=False, bars=False, depth=0.24)
K.relief('trim', CX, TY0, 0.0, -1.0, -0.05, 0.45, [(-0.95, 2.75), (0.95, 2.75), (0.0, 3.35)])
K.window(CX, TY0, 3.55, 0.6, 1.0, 0.0, -1.0, shape='round', frame='green', glass='glass', sill=True, bars=False, depth=0.2)
K.box('stone', CX - 1.0, TY0 - 0.9, CX + 1.0, TY0, -0.2, 0.15)
K.box('stone', CX - 0.8, TY0 - 1.25, CX + 0.8, TY0 - 0.9, -0.2, 0.02)
bar('backCross', M['tvTrim'], PL.p(CX, CY1 + 0.25, CH + CR + 0.1), PL.p(CX, CY1 + 0.25, CH + CR + 1.1), 0.1 * S)
bar('backCrossArm', M['tvTrim'], PL.p(CX - 0.3, CY1 + 0.25, CH + CR + 0.8), PL.p(CX + 0.3, CY1 + 0.25, CH + CR + 0.8), 0.1 * S)
# the churchyard: its low stone wall under turf, the gate posts, crosses and headstones
YX0, YX1, YY0, YY1, GATE = 10.0, 23.5, -19.5, 0.6, 0.8
for x0, y0, x1, y1 in ((YX0, YY0, CX - GATE, YY0 + 0.6), (CX + GATE, YY0, YX1, YY0 + 0.6), (YX0, YY0 + 0.6, YX0 + 0.6, YY1 - 0.6),
                       (YX1 - 0.6, YY0 + 0.6, YX1, YY1 - 0.6), (YX0, YY1 - 0.6, YX1, YY1)):
    K.box('rubble', x0, y0, x1, y1, -0.2, 0.75)
    if x1 - x0 > y1 - y0:
        K.prism_x('turf', x0 - 0.04, x1 + 0.04, [(y0 - 0.04, 0.72), (y1 + 0.04, 0.72), (y1 - 0.08, 0.95), (y0 + 0.08, 0.95)])
    else:
        K.prism_y('turf', y0 - 0.04, y1 + 0.04, [(x0 - 0.04, 0.72), (x1 + 0.04, 0.72), (x1 - 0.08, 0.94), (x0 + 0.08, 0.94)])
for s in (-1, 1):
    gx = CX + s * (GATE + 0.22)
    K.box('trim', gx - 0.25, YY0 - 0.05, gx + 0.25, YY0 + 0.65, -0.2, 1.4)
    K.hip('trim', gx - 0.3, YY0 - 0.1, gx + 0.3, YY0 + 0.7, 1.4, 0.35, over=0.0)
for k, (x, y) in enumerate([(11.4 + 1.3 * (i % 2), -17.0 + 2.6 * (i // 2)) for i in range(12)] + [(20.8 + 1.3 * (i % 2), -17.0 + 2.6 * (i // 2)) for i in range(12)]):
    if k % 3 == 0:
        K.box('headstone', x - 0.35, y - 0.1, x + 0.35, y + 0.1, -0.1, 0.8)
        K.blob('headstone', x, y, 0.8, 0.35, 0.4)
    else:
        K.box('grave', x - 0.06, y - 0.06, x + 0.06, y + 0.06, -0.1, 1.05)
        K.box('grave', x - 0.32, y - 0.06, x + 0.32, y + 0.06, 0.7, 0.82)
    K.box('turf', x - 0.45, y + 0.15, x + 0.45, y + 1.7, -0.1, 0.12)

# ------------------------------------------------------------------ the Lögberg: flagpole and flag, viewing deck, boardwalk; the footbridge
FPX = -17.6
FPY = lip_y(FPX) - 0.7
FPZ = gh(FPX, FPY)
K.box('stone', FPX - 0.5, FPY - 0.5, FPX + 0.5, FPY + 0.5, FPZ - 0.3, FPZ + 0.25)
cylinder('flagpole', M['tvTrim'], 0.08 * S, 8.0 * S, PL.p(FPX, FPY, FPZ + 0.25), segs=10, r2=0.05 * S)
lathe('flagpoleKnob', M['tvGilt'], [(0.0, 0.0), (0.16 * S, 0.1 * S), (0.16 * S, 0.24 * S), (0.0, 0.34 * S)], PL.p(FPX, FPY, FPZ + 8.2), segs=10, smooth=True)
FLAG = bmesh.new()
US = sorted({0.0, 7 / 25, 8 / 25, 10 / 25, 11 / 25, 1.0} | {k / 10 for k in range(1, 10)})
VS = sorted({0.0, 7 / 18, 8 / 18, 10 / 18, 11 / 18, 1.0} | {k / 6 for k in range(1, 6)})
FW, FH, FA = 2.0, 1.45, math.radians(-10.0)
grid = [[FLAG.verts.new(PL.p(FPX + 0.1 + u * FW * math.cos(FA) - 0.18 * math.sin(u * 7.0) * u * math.sin(FA),
                              FPY + u * FW * math.sin(FA) + 0.18 * math.sin(u * 7.0) * u * math.cos(FA), FPZ + 7.9 - v * FH - 0.15 * u * u)) for u in US] for v in VS]
for i in range(len(VS) - 1):
    for j in range(len(US) - 1):
        uc, vc = (US[j] + US[j + 1]) / 2, (VS[i] + VS[i + 1]) / 2
        red = 8 / 25 < uc < 10 / 25 or 8 / 18 < vc < 10 / 18
        white = 7 / 25 < uc < 11 / 25 or 7 / 18 < vc < 11 / 18
        FLAG.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])).material_index = 2 if red else (1 if white else 0)
multi('flag', FLAG, [M['tvFlagBlue'], M['tvFlagWhite'], M['tvFlagRed']], smooth=True)
# the viewing deck on the lip and the boardwalk up to it
DX0 = -14.6
DY0 = lip_y(DX0) - 1.6
DZ = max(gh(x, y) for x in (DX0 - 1.6, DX0 + 1.6) for y in (DY0 - 1.2, DY0 + 1.2)) + 0.3
K.box('wood', DX0 - 1.8, DY0 - 1.3, DX0 + 1.8, DY0 + 1.3, DZ - 0.1, DZ)
for x, y in ((DX0 - 1.7, DY0 - 1.2), (DX0 + 1.7, DY0 - 1.2), (DX0 - 1.7, DY0 + 1.2), (DX0 + 1.7, DY0 + 1.2)):
    K.box('post', x - 0.08, y - 0.08, x + 0.08, y + 0.08, gh(x, y) - 0.3, DZ + 1.0)
K.box('post', DX0 - 1.8, DY0 + 1.15, DX0 + 1.8, DY0 + 1.27, DZ + 0.9, DZ + 1.0)
K.box('post', DX0 - 1.8, DY0 - 1.27, DX0 - 1.68, DY0 + 1.3, DZ + 0.9, DZ + 1.0)
K.box('post', DX0 - 1.8, DY0 + 1.15, DX0 + 1.8, DY0 + 1.27, DZ + 0.45, DZ + 0.53)
K.box('wood', DX0 - 0.6, DY0 + 1.0, DX0 + 0.6, DY0 + 1.12, DZ + 0.4, DZ + 1.2)                        # the panel telling the place's story
BOARD = segs_of([(-6.9, 2.6), (-10.2, 5.3), (DX0 + 1.6, DY0 - 0.4)])
total = BOARD[-1][4] + BOARD[-1][5]
s = 0.0
while s < total:
    x, y, tx, ty = point_on(BOARD, s)
    z = max(gh(x - ty * 0.8, y + tx * 0.8), gh(x + ty * 0.8, y - tx * 0.8), gh(x, y)) + 0.3
    K.turned_box('wood', x, y, 0.24, 1.6, z - 0.06, z, math.atan2(ty, tx))
    if int(s / 0.3) % 6 == 0:
        for u in (-0.85, 0.85):
            K.box('post', x - ty * u - 0.06, y + tx * u - 0.06, x - ty * u + 0.06, y + tx * u + 0.06, gh(x - ty * u, y + tx * u) - 0.2, z + 0.9)
    for u in (-0.85, 0.85):
        K.turned_box('post', x - ty * u, y + tx * u, 0.32, 0.07, z + 0.82, z + 0.9, math.atan2(ty, tx))
    s += 0.3
# the footbridge over the Öxará
BX0, BX1, BYC = -5.4, 2.9, -6.0
for x0, x1 in ((BX0 - 0.8, BX0 + 0.3), (BX1 - 0.3, BX1 + 0.8)):
    K.box('stone', x0, BYC - 1.0, x1, BYC + 1.0, -0.6, 0.45)
x = BX0
while x < BX1:
    t = (x - BX0) / (BX1 - BX0)
    z = 0.55 + 0.45 * math.sin(math.pi * t)
    K.box('wood', x, BYC - 0.85, x + 0.24, BYC + 0.85, z - 0.07, z)
    for s in (-1, 1):
        K.box('post', x, BYC + s * 0.9 - 0.1, x + 0.26, BYC + s * 0.9 + 0.1, z - 0.4, z - 0.07)
    if round(x / 0.26) % 6 == 0:
        for s in (-1, 1):
            K.box('post', x, BYC + s * 0.88 - 0.05, x + 0.1, BYC + s * 0.88 + 0.05, z, z + 1.0)
    for s in (-1, 1):
        K.box('post', x - 0.02, BYC + s * 0.88 - 0.05, x + 0.28, BYC + s * 0.88 + 0.05, z + 0.92, z + 1.02)
    x += 0.26

# ------------------------------------------------------------------ people
SPOTS = [(-1.0, BYC, 1.0), (7.5, -13.5), (13.0, -21.0), (16.5, -20.5), (10.0, 2.1), (20.0, 2.0), (-6.3, 8.5, gh(-6.3, 8.5)), (-14.0, 12.6, gh(-14.0, 12.6)),
         (DX0 - 0.6, DY0 - 0.2, DZ), (DX0 + 0.8, DY0 + 0.3, DZ), (-9.0, 4.4, gh(-9.0, 4.4) + 0.3), (-5.2, 1.0, gh(-5.2, 1.0))]
K.people(SPOTS, PL.people_scale(), seed=1152)

K.build({'board': M['tvBoard'], 'trim': M['tvTrim'], 'green': M['tvGreen'], 'glass': M['tvGlass'], 'door': M['tvDoor'], 'roof': M['tvRoof'],
         'roofX': M['tvRoofX'], 'stone': M['tvStone'], 'chimney': M['tvChimney'], 'dark': M['shadow'], 'rubble': M['tvRubble'], 'turf': M['tvTurf'],
         'wood': M['tvWood'], 'post': M['tvPost'], 'grave': M['tvGrave'], 'headstone': M['tvHeadstone']})

Rz = Matrix.Rotation(ROT, 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = Rz @ ob.matrix_world
render('thingvellir')
