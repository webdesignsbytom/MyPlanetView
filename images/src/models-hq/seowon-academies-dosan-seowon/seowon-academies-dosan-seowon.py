# Dosan Seowon (Seowon, Korean Neo-Confucian Academies), in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: the academy climbing its wooded slope in stone-walled terraces above the
# river terrace: in front the lower court with the old study hall (Dosan Seodang) and the students' house,
# Korean red pines; up the steps the main gate (Jindomun) in its tile-capped wall; the court with the two
# dormitories (Dongjae, Seojae) facing each other; the lecture hall (Jeongyodang) high on its granite base,
# its wooden posts, white walls, paper doors and open hall under a curved grey tiled hip-and-gable roof; up
# again the shrine's gate (Naesammun) and the shrine (Sangdeoksa) inside its own walls; pine and broadleaf
# groups on the slopes; people.
# Laid out with x across the picture and y up the slope away from it, then turned to the camera.
# Run: blender -b --factory-startup -P seowon-academies-dosan-seowon.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1574)
PL = Plan(0.042, origin=(0.0, 0.0))
S = PL.S
M['sdGranite'] = cavity(material('sdGranite', '#b7b1a5', 0.85, vary='#aca69a', vary_scale=20, bump=0.3, bump_scale=200), 0.03, 0.5)
M['sdEarth'] = cavity(rubble('sdEarth', '#a39885', '#c6aa7f', 0.55, 0.38, S, vary='#988d7a', joint=0.17), 0.02, 0.55)
M['sdStone'] = cavity(rubble('sdStone', '#b6a68c', '#5f574a', 1.1, 0.6, S, vary='#a39279', joint=0.14), 0.03, 0.5)
M['sdTile'] = material('sdTile', '#474b50', 0.6, vary='#3f4348', vary_scale=40, bump=0.1, bump_scale=200)
M['sdPlaster'] = cavity(material('sdPlaster', '#e8e3d7', 0.75, vary='#ded9cd', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.55)
M['sdTimber'] = material('sdTimber', '#6e5b4a', 0.75, vary='#635141', vary_scale=40)
M['sdBoard'] = material('sdBoard', '#5a4b3e', 0.78, vary='#514336', vary_scale=60)
M['sdGable'] = material('sdGable', '#5d5147', 0.78, vary='#544940', vary_scale=60)
M['sdPaper'] = material('sdPaper', '#ece3cd', 0.85, vary='#e3d9c1', vary_scale=20)
M['sdShade'] = material('sdShade', '#2f2924', 0.9)
M['sdPine'] = material('sdPine', '#33603a', 0.85, vary='#3f6d43', vary_scale=14, bump=0.3, bump_scale=90)
M['sdPineTrunk'] = material('sdPineTrunk', '#7a4a34', 0.8, vary='#6b4030', vary_scale=30)
M['sdCourt'] = material('sdCourt', '#d3c4a3', 0.95, vary='#c9b998', vary_scale=30, bump=0.3, bump_scale=300)
M['sdPath'] = material('sdPath', '#c2b496', 0.95, vary='#b8aa8c', vary_scale=30, bump=0.3, bump_scale=300)

# ------------------------------------------------------------------ the terraces: river terrace, lower court, main court, shrine
L0, L1, L2, L3 = 0.0, 1.0, 2.6, 6.6
Y1, Y2, Y3, Y4 = -24.0, -13.0, 10.5, 25.0             # the risers: lower court, main court, shrine terrace, the hill behind
REACH_M = PL.reach


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def rim_blend(xm, ym):
    return sst(26.0, 34.0, math.hypot(xm - PL.ox, ym - PL.oy))


def terrace_w(ym):
    return 18.0 - 2.5 * sst(Y2 - 2.0, Y2 + 2.0, ym) - 6.0 * sst(Y3 + 0.5, Y3 + 3.5, ym)


def ground_m(xm, ym):
    ter = (L0 + (L1 - L0) * sst(Y1 - 0.25, Y1 + 0.25, ym) + (L2 - L1) * sst(Y2 - 0.25, Y2 + 0.25, ym)
           + (L3 - L2) * sst(Y3 - 0.35, Y3 + 0.35, ym))
    nat = 7.5 * sst(-26.0, 30.0, ym)
    b = sst(terrace_w(ym), terrace_w(ym) + 5.0, abs(xm))
    hill = 3.5 * sst(Y4, Y4 + 6.0, ym)
    rough = 0.12 * b * mnoise.noise(Vector((xm * 0.1, ym * 0.1, 0.7)))
    return (ter * (1.0 - b) + nat * b + hill) * (1.0 - rim_blend(xm, ym)) + rough


class Slope(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            inside = abs(xm) < terrace_w(ym) - 0.4
            if inside and nzv < 0.6 and Y1 - 1.0 < ym < Y3 + 1.0:
                return ISTONE                         # the terrace walls of fieldstone
            if inside and (Y2 + 0.4 < ym < Y3 - 0.5 and abs(xm) < 15.0 or Y3 + 0.5 < ym < Y4 - 0.5 and abs(xm) < 8.5):
                return ICOURT
            if abs(xm) < 1.4 and Y1 - 6.0 < ym < Y2 and nzv > 0.6:
                return IPATH
        return Land.pick(self, z, nzv, x, y)


land = Slope(base=lambda x, y: ground_m(*to_m(x, y)) * S, grass=('#76a046', '#81aa4d'), earth='#748f45', cut='#6d5a44')
ISTONE = land.mat(M['sdStone'])
ICOURT = land.mat(M['sdCourt'])
IPATH = land.mat(M['sdPath'])
land.build()
K = Kit(PL)


def hz(xm, ym):
    return land.z(*PL.xy(xm, ym)) / S


# ------------------------------------------------------------------ helpers: a building's frame, its boxes, its roof turned with it
def frame(cx, cy, deg):
    """A building's own frame: u along its ridge, v from its front (-v) to its back, turned by deg."""
    a = math.radians(deg)
    c, s_ = math.cos(a), math.sin(a)
    return lambda u, v: (cx + c * u - s_ * v, cy + s_ * u + c * v)


def quad(f, u0, v0, u1, v1):
    return [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)]


def tbox(f, zg, role, u0, v0, u1, v1, z0, z1):
    K.solid(role, quad(f, u0, v0, u1, v1), zg + z0, zg + z1)


def turned(cx, cy, deg, draw):
    before = set(bpy.data.objects)
    draw()
    c = PL.p(cx, cy, 0.0)
    turn = Matrix.Translation((c.x, c.y, 0.0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation((-c.x, -c.y, 0.0))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = turn @ ob.matrix_world


def door(f, zg, uc, vf, z0, w, h, role):
    tbox(f, zg, role, uc - w / 2, vf - 0.04, uc + w / 2, vf + 0.1, z0, z0 + h)
    for su in (-1, 1):
        tbox(f, zg, 'timber', uc + su * w / 2 - 0.07, vf - 0.07, uc + su * w / 2 + 0.07, vf + 0.1, z0 - 0.07, z0 + h + 0.07)
    for zz in (z0, z0 + h):
        tbox(f, zg, 'timber', uc - w / 2, vf - 0.065, uc + w / 2, vf + 0.1, zz - 0.07, zz + 0.07)
    tbox(f, zg, 'timber', uc - 0.035, vf - 0.06, uc + 0.035, vf + 0.1, z0, z0 + h)
    tbox(f, zg, 'timber', uc - w / 2, vf - 0.055, uc + w / 2, vf + 0.1, z0 + h * 0.55 - 0.035, z0 + h * 0.55 + 0.035)


def hall(name, cx, cy, w, d, deg, zg, base_h, wall_h, roof_h, bays, open_bays, paljak):
    """A tiled hall: a granite base and its steps, white walls between wooden posts, paper doors and an
    open wooden hall, a veranda board, under a hip-and-gable (paljak) or a gabled roof."""
    f = frame(cx, cy, deg)
    tbox(f, zg, 'granite', -w / 2 - 0.8, -d / 2 - 0.9, w / 2 + 0.8, d / 2 + 0.8, -0.8, base_h)
    steps = max(2, round(base_h / 0.33))
    for k in range(1, steps):
        tbox(f, zg, 'granite', -1.5 - 0.05 * k, -d / 2 - 0.9 - 0.42 * k, 1.5 + 0.05 * k, -d / 2 - 0.7, -0.8, base_h * (steps - k) / steps)
    tbox(f, zg, 'plaster', -w / 2, -d / 2, w / 2, d / 2, base_h - 0.05, base_h + wall_h)
    bw = w / bays
    for k in range(bays + 1):
        u = -w / 2 + bw * k
        tbox(f, zg, 'timber', u - 0.18, -d / 2 - 0.1, u + 0.18, -d / 2 + 0.15, base_h - 0.05, base_h + wall_h - 0.02)
        tbox(f, zg, 'timber', u - 0.18, d / 2 - 0.15, u + 0.18, d / 2 + 0.1, base_h - 0.05, base_h + wall_h - 0.02)
    for v in (-d / 2 + 0.6, d / 2 - 0.6):
        for u in (-w / 2, w / 2):
            tbox(f, zg, 'timber', u - 0.2, v - 0.18, u + 0.2, v + 0.18, base_h - 0.05, base_h + wall_h - 0.02)
    for v0, v1 in ((-d / 2 - 0.12, -d / 2 + 0.12), (d / 2 - 0.12, d / 2 + 0.12)):
        tbox(f, zg, 'timber', -w / 2 - 0.2, v0, w / 2 + 0.2, v1, base_h + wall_h - 0.45, base_h + wall_h - 0.06)
    for u0, u1 in ((-w / 2 - 0.12, -w / 2 + 0.12), (w / 2 - 0.12, w / 2 + 0.12)):
        tbox(f, zg, 'timber', u0, -d / 2 - 0.12, u1, d / 2 + 0.12, base_h + wall_h - 0.45, base_h + wall_h - 0.06)
    tbox(f, zg, 'timber', -w / 2 - 0.14, -d / 2 - 0.11, w / 2 + 0.14, -d / 2 + 0.1, base_h + 0.32, base_h + 0.5)
    lw = min(0.85, (bw - 0.7) / 2)
    for k in range(bays):
        uc = -w / 2 + bw * (k + 0.5)
        if k in open_bays:
            tbox(f, zg, 'shade', uc - bw / 2 + 0.18, -d / 2 - 0.03, uc + bw / 2 - 0.18, -d / 2 + 0.1, base_h + 0.5, base_h + wall_h - 0.45)
        else:
            for su in (-1, 1):
                door(f, zg, uc + su * (lw / 2 + 0.08), -d / 2, base_h + 0.65, lw, wall_h - 1.3, 'paper')
    tbox(f, zg, 'board', -w / 2 + 0.2, -d / 2 - 1.1, w / 2 - 0.2, -d / 2 - 0.02, base_h - 0.05, base_h + 0.3)
    z0 = zg + base_h + wall_h + 0.45
    if paljak:
        turned(cx, cy, deg, lambda: K.east_roof(name + 'Roof', M['sdTile'], cx, cy, z0, w + 3.2, d + 3.4, w * 0.55, roof_h, 0.55, curve=1.4,
                                                ridge_h=0.8, roll_r=0.13, roll_step=0.55, gable=0.5, gable_mat=M['sdGable']))
    else:
        turned(cx, cy, deg, lambda: K.east_roof(name + 'Roof', M['sdTile'], cx, cy, z0, w + 2.2, d + 3.2, w + 2.2, roof_h, 0.3, curve=1.4,
                                                ridge_h=0.7, roll_r=0.13, roll_step=0.55, hips=False, gable=0.02, gable_mat=M['sdGable']))


def wall_x(x0, x1, y, zg):
    """A wall of stones in earth under a coping of grey tiles, along x."""
    K.box('earth', x0, y - 0.35, x1, y + 0.35, zg - 0.6, zg + 1.75)
    K.prism_x('tile', x0 - 0.25, x1 + 0.25, [(y - 0.62, zg + 1.7), (y + 0.62, zg + 1.7), (y + 0.62, zg + 1.84), (y, zg + 2.25), (y - 0.62, zg + 1.84)])


def wall_y(y0, y1, x, zg):
    K.box('earth', x - 0.35, y0, x + 0.35, y1, zg - 0.6, zg + 1.78)
    K.prism_y('tile', y0, y1, [(x - 0.62, zg + 1.73), (x + 0.62, zg + 1.73), (x + 0.62, zg + 1.87), (x, zg + 2.28), (x - 0.62, zg + 1.87)])


def gate(name, cx, y, zg, bays, bay_w, h):
    """A gate of `bays` doorways between wooden posts, its doors of boards, under a gabled tiled roof."""
    w = bays * bay_w
    K.box('granite', cx - w / 2 - 0.5, y - 1.0, cx + w / 2 + 0.5, y + 1.0, zg - 0.6, zg + 0.25)
    for k in range(bays + 1):
        x = cx - w / 2 + k * bay_w
        for yy in (y - 0.7, y + 0.7):
            K.box('timber', x - 0.2, yy - 0.2, x + 0.2, yy + 0.2, zg + 0.25, zg + h)
    for k in range(bays):
        x = cx - w / 2 + (k + 0.5) * bay_w
        K.box('board', x - bay_w / 2 + 0.2, y - 0.06, x + bay_w / 2 - 0.2, y + 0.06, zg + 0.3, zg + h - 0.5)
        K.box('timber', x - 0.04, y - 0.09, x + 0.04, y + 0.09, zg + 0.3, zg + h - 0.5)
    for yy in (y - 0.7, y + 0.7):
        K.box('timber', cx - w / 2 - 0.35, yy - 0.22, cx + w / 2 + 0.35, yy + 0.22, zg + h - 0.5, zg + h - 0.1)
    K.east_roof(name + 'Roof', M['sdTile'], cx, y, zg + h + 0.2, w + 2.2, 3.8, w + 2.2, 1.7, 0.25, curve=1.4, ridge_h=0.5,
                roll_r=0.11, roll_step=0.5, hips=False, gable=0.02, gable_mat=M['sdGable'])


def stair(cx, y_top, z_low, z_high, w):
    """Granite steps up a terrace wall, from z_low below it to z_high at y_top."""
    n = max(2, round((z_high - z_low) / 0.32))
    for k in range(n):
        K.box('granite', cx - w / 2, y_top - 0.36 * (n - k), cx + w / 2, y_top + 0.4, z_low - 0.4, z_low + (z_high - z_low) * (k + 1) / n)
    for sx in (-1, 1):
        K.box('granite', cx + sx * (w / 2 + 0.2) - 0.2, y_top - 0.36 * n, cx + sx * (w / 2 + 0.2) + 0.2, y_top + 0.4, z_low - 0.4, z_high + 0.3)


# ------------------------------------------------------------------ the lower court: the old study hall, the students' house, the steps
stair(0.0, Y1 + 0.35, L0, L1, 3.2)
FW = 17.5                                             # the lower court's stone walls, 1.6 m over the river terrace, tile-capped
for x0, x1 in ((-FW, -2.1), (2.1, FW)):
    K.box('stone', x0, Y1 - 0.35, x1, Y1 + 0.35, L0 - 0.5, L1 + 0.6)
    K.prism_x('tile', x0 - 0.2, x1 + 0.2, [(Y1 - 0.6, L1 + 0.55), (Y1 + 0.6, L1 + 0.55), (Y1 + 0.6, L1 + 0.69), (Y1, L1 + 1.08),
                                           (Y1 - 0.6, L1 + 0.69)])
for sx in (-1, 1):
    zl = min(hz(sx * FW, y) for y in (Y1, Y1 + 5.0, Y2 - 0.8)) - 0.5
    K.box('stone', sx * FW - 0.35, Y1 + 0.35, sx * FW + 0.35, Y2 - 0.8, zl, L1 + 0.6)
    K.prism_y('tile', Y1 + 0.35, Y2 - 0.6, [(sx * FW - 0.6, L1 + 0.55), (sx * FW + 0.6, L1 + 0.55), (sx * FW + 0.6, L1 + 0.69),
                                            (sx * FW, L1 + 1.08), (sx * FW - 0.6, L1 + 0.69)])
hall('seodang', -11.5, -19.0, 7.2, 4.2, 0.0, L1, 0.6, 2.6, 2.6, 3, (2,), False)
hall('nongun', 11.5, -19.0, 8.4, 4.6, 0.0, L1, 0.6, 2.6, 2.7, 3, (0,), False)

# ------------------------------------------------------------------ the main gate in its wall, the court, the two dormitories, the lecture hall
stair(0.0, Y2 + 0.35, L1, L2, 3.6)
GY = Y2 + 1.4
gate('jindomun', 0.0, GY, L2, 3, 2.4, 3.4)
wall_x(-15.0, -3.95, GY, L2)
wall_x(3.95, 15.0, GY, L2)
for sx in (-1, 1):
    wall_y(GY + 0.35, Y3 - 0.7, sx * 15.0, L2)
hall('seojae', -10.0, -6.2, 7.5, 4.6, 90.0, L2, 0.7, 2.9, 2.8, 3, (1,), False)
hall('dongjae', 10.0, -6.2, 7.5, 4.6, -90.0, L2, 0.7, 2.9, 2.8, 3, (1,), False)
hall('jeongyodang', 0.0, 4.9, 16.5, 7.0, 0.0, L2, 1.4, 3.6, 3.8, 5, (1, 2, 3), True)

# ------------------------------------------------------------------ the shrine: its gate, its walls, Sangdeoksa
stair(10.6, Y3 + 0.4, L2, L3, 2.2)                   # beside the lecture hall
SY = Y3 + 1.6
gate('naesammun', 0.0, SY, L3, 3, 1.8, 2.9)
wall_x(-8.5, -3.05, SY, L3)
wall_x(3.05, 8.5, SY, L3)
wall_x(-8.5, 8.5, Y4 - 0.9, L3)
for sx in (-1, 1):
    wall_y(SY + 0.35, Y4 - 1.25, sx * 8.5, L3)
hall('sangdeoksa', 0.0, 18.6, 8.4, 5.4, 0.0, L3, 1.0, 3.0, 3.0, 3, (), False)


# ------------------------------------------------------------------ Korean red pines in front, pine and broadleaf groups on the slopes
def pine(name, x, y, h):
    """A Korean red pine: a leaning reddish trunk and its crown in flat layered tufts."""
    lr = random.Random(hash(name) & 0xffff)
    lean = lr.uniform(-0.9, 0.9)
    z = hz(x, y)
    tube(name + 'Trunk', M['sdPineTrunk'], [tuple(PL.p(x, y, z - 0.1)), tuple(PL.p(x + lean * 0.5, y, z + h * 0.5)),
                                            tuple(PL.p(x + lean, y + 0.3, z + h * 0.82))], 0.28 * S)
    for k in range(6):
        a = 2 * math.pi * k / 6 + lr.uniform(-0.4, 0.4)
        rr = lr.uniform(0.7, 1.5)
        K.blob('pine', x + lean + rr * math.cos(a), y + 0.3 + rr * math.sin(a), z + h * lr.uniform(0.66, 0.9), lr.uniform(1.3, 1.8), 0.42)
    K.blob('pine', x + lean, y + 0.3, z + h, 1.4, 0.45)


RED = [(-18.5, -27.0, 9.5), (-5.0, -29.0, 8.5), (6.5, -29.5, 9.0), (17.5, -27.0, 9.5)]

BUILT = [(-16.0, GY - 2.0, 16.0, Y3 + 0.5), (-9.5, SY - 1.5, 9.5, Y4 + 0.5), (-16.5, -22.5, -6.5, -15.5), (6.5, -22.5, 16.5, -15.5),
         (-2.5, Y1 - 2.0, 2.5, Y2 + 1.0), (8.9, 6.0, 12.3, Y3 + 1.0), (-FW - 0.8, Y1 - 0.8, FW + 0.8, Y1 + 0.8),
         (-FW - 0.8, Y1, -FW + 0.8, Y2), (FW - 0.8, Y1, FW + 0.8, Y2)]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.8
    if any(p - m < xm < q + m and s_ - m < ym < t_ + m for p, s_, q, t_ in BUILT):
        return True
    return abs(xm) < 2.0 + m and Y1 - 6.0 < ym < Y1


PINES = ('#2f5a35', '#3a6a3e', '#28502f')
BROAD = ('#4f7d36', '#5e8c3e', '#456f30')
PINE_GROUPS = [((-25.0, 2.0, 8.0), 31, 8), ((25.0, 0.0, 8.0), 32, 8), ((-13.0, 28.0, 7.0), 33, 6)]
for (gx, gy, gr), seed, n in PINE_GROUPS:                # each group: red pines first, then pine-green crowns among them
    pr = random.Random(seed)
    for _ in range(300):
        if sum(1 for x, y, h in RED if math.hypot(x - gx, y - gy) < gr) >= n:
            break
        a, d = pr.uniform(0.0, 2 * math.pi), gr * math.sqrt(pr.random())
        x, y = gx + d * math.cos(a), gy + d * math.sin(a)
        if PL.r(x, y) < REACH_M - 4.5 and not keep_clear(*PL.xy(x, y), 2.2 * S) and all(math.hypot(x - p, y - q) > 3.0 for p, q, h in RED):
            RED.append((x, y, pr.uniform(8.0, 11.0)))
for k, (x, y, h) in enumerate(RED):
    pine(f'sdRedPine{k}', x, y, h)


def clear_of_pines(x, y, r):
    xm, ym = to_m(x, y)
    return keep_clear(x, y, r) or any(math.hypot(xm - p, ym - q) < 2.4 + r / S for p, q, h in RED)


for (gx, gy, gr), seed, n in PINE_GROUPS:
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.075, density=1.6, cap=30, seed=seed + 50, gaps=0.05, edge=0.12, colours=PINES,
         avoid=clear_of_pines)
for (gx, gy, gr), seed in (((14.0, 27.0, 7.0), 34), ((-23.0, -12.0, 6.0), 35), ((23.0, -12.5, 6.0), 36), ((0.0, 30.0, 5.5), 37)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.09, density=2.2, cap=45, seed=seed, gaps=0.05, edge=0.12, colours=BROAD,
         avoid=clear_of_pines)


def lawn(x, y):
    return 1.0 if to_m(x, y)[1] < Y1 - 0.6 else -1.0


grass_drifts(land, area=lawn, size=0.022, density=4.6, cap=420, seed=39, colours=('#6a9440', '#7da64a', '#5e8536'), avoid=clear_of_pines)
grass_drifts(land, area=None, size=0.022, density=2.8, cap=700, seed=38, colours=('#6a9440', '#7da64a', '#5e8536'), avoid=clear_of_pines)

spots = [(0.6, -27.0), (-1.2, -26.0), (-8.0, -27.5), (12.0, -28.0), (-4.5, -18.0), (5.0, -16.5), (-8.0, -22.8), (-3.0, -6.0), (3.5, -8.5),
         (1.5, -1.0), (-2.0, 13.5), (5.5, 21.0)]
K.people([(x, y, hz(x, y)) for x, y in spots], PL.people_scale(exaggerate=1.5), seed=1574)

K.build({'granite': M['sdGranite'], 'earth': M['sdEarth'], 'stone': M['sdStone'], 'tile': M['sdTile'], 'plaster': M['sdPlaster'], 'timber': M['sdTimber'],
         'board': M['sdBoard'], 'paper': M['sdPaper'], 'shade': M['sdShade'], 'pine': M['sdPine']})

R = Matrix.Rotation(math.radians(-44.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('seowon-academies-dosan-seowon')
