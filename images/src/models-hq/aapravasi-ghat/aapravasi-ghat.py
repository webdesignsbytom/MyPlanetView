# Aapravasi Ghat in Port Louis, Mauritius, the immigration depot where half a million indentured labourers
# landed, in the high-quality look (hq.py, parts.py), laid out in metres: on the harbour's edge the quay wall
# of dressed basalt with its iron bollards, and the flight of stone steps running down from the gateway's
# piers into the water, a fishing boat tied up beside them. Inside the low boundary walls of basalt rubble,
# the restored depot buildings of dark basalt laid in pale lime mortar, with dressed quoins and arched doors
# and windows, under shed roofs of corrugated iron: the long range with its gabled roof, the lean-to block
# behind and the little kitchen with its chimney; beside them the hospital's ruins, their low broken walls
# marking out the rooms. In the yard, lawn beds laid out square to the walls and buildings, edged with low stone
# kerbs, gravel walks between them; coconut palms, visitors; the paved quay outside the walls, the harbour in front.
# Run: blender -b --factory-startup -P aapravasi-ghat.py -- aapravasi-ghat-1024.png 1024 aapravasi-ghat.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1849)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S


def ringed(name, base, dark, period):
    """A palm trunk: smooth grey bark ringed every `period` metres by old leaf scars."""
    mat = material(name, base, 0.85, vary=dark, vary_scale=40)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = 2 * math.pi / (20.0 * period * S)
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.5
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], wave.inputs['Vector'])
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def iron(name, axis):
    """Corrugated iron, weathered grey, its ridges running down the slope (spaced along `axis`)."""
    mat = material(name, '#9ea3a5', 0.45, vary='#8d9294', vary_scale=8, metallic=0.4)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = axis
    wave.inputs['Scale'].default_value = 2 * math.pi / (20.0 * 0.15 * S)
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], wave.inputs['Vector'])
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


M['agBasalt'] = rubble('agBasalt', '#5f5a55', '#8a847a', 0.38, 0.26, S, vary='#4b4642', joint=0.07)
M['agDress'] = ashlar('agDress', '#8a857e', '#d2cdc5', '#837e77', 1.3, 0.55, S)
M['agQuay'] = ashlar('agQuay', '#6a655f', '#cbc6bd', '#646059', 1.8, 0.75, S)
for key in ('agDress', 'agQuay'):                 # big dressed blocks, the joints only just pressed in
    for nd in M[key].node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeBump':
            nd.inputs['Strength'].default_value = 0.2
M['agIronX'] = iron('agIronX', 'X')
M['agIronY'] = iron('agIronY', 'Y')
M['agDark'] = material('agDark', '#231f1c', 0.9)
M['agDoor'] = material('agDoor', '#5b4a3a', 0.75, vary='#4e3f31', vary_scale=30)
M['agGravel'] = material('agGravel', '#b8ad97', 0.95, vary='#aa9f89', vary_scale=40, bump=0.4, bump_scale=300)
M['agGrass'] = material('agGrass', '#79a046', 0.88, vary='#88ad52', vary_scale=12, bump=0.35, bump_scale=200)
M['agSetts'] = ashlar('agSetts', '#7b766f', '#67625c', '#736e67', 0.5, 0.5, S)
M['agBed'] = material('agBed', '#35575c', 0.9)
M['agPave'] = material('agPave', '#9b958b', 0.9, vary='#8e887e', vary_scale=20, bump=0.2, bump_scale=150)
M['agWater'] = material('agWater', '#2c6e7c', 0.06, vary='#357e8c', vary_scale=3, bump=0.05, bump_scale=40, coat=0.8)
M['agIronDark'] = material('agIronDark', '#2e3133', 0.5, metallic=0.5)
M['agTrunk'] = ringed('agTrunk', '#8d8273', '#7a6f61', 0.35)
M['agFrond'] = material('agFrond', '#5f8a3a', 0.75, vary='#6f9845', vary_scale=12)
M['agDry'] = material('agDry', '#9c8455', 0.85)
M['agNut'] = material('agNut', '#6f7a37', 0.6, vary='#7d6a3a', vary_scale=30)
M['agHull'] = material('agHull', '#e9e6dc', 0.6)
M['agStripe'] = material('agStripe', '#2f7f86', 0.6)
M['agWood'] = material('agWood', '#7a6046', 0.8)


# ------------------------------------------------------------------ the ground: the yard, the quay, the harbour
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


QY = -9.0                                         # the quay's edge
Z = 0.8                                           # the yard's level


def H(X, Y):
    if Y < QY:
        return -0.6
    return Z


def inside(poly, X, Y):
    """Whether (X, Y) lies inside the polygon (its last corner joins back to its first)."""
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > Y) != (by > Y) and X < ax + (Y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


WALL = [(-3.95, QY + 1.75), (-15.5, QY + 1.75), (-17.5, 2.0), (-14.0, 12.0), (-6.0, 15.5), (6.0, 15.5), (14.0, 12.0), (17.5, 2.0), (15.5, QY + 1.75), (3.95, QY + 1.75)]
BEDS = [[(-7.2, 4.4), (-1.0, 4.4), (-1.0, 13.8), (-7.2, 13.8)],                     # behind the depot, beside the kitchen
        [(1.0, 4.4), (3.3, 4.4), (3.3, 11.8), (8.0, 11.8), (8.0, 13.8), (1.0, 13.8)]]  # round the back of the lean-to


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < QY:
        return 3
    if Y > QY + 1.75 and not inside(WALL, X, Y):
        return 4
    if Y < QY + 2.4 or (abs(X) < 3.0 and Y < QY + 5.0):
        return 2
    if any(inside(b, X, Y) for b in BEDS):
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['agGravel'], M['agGrass'], M['agSetts'], M['agBed'], M['agPave']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.clipped('water', [(-30.0, QY - 0.3), (30.0, QY - 0.3), (30.0, -40.0), (-30.0, -40.0)], -0.55, -0.4)

# the quay wall with the landing steps cut through it, the steps running down into the water
XR = math.sqrt((PL.reach - 0.6) ** 2 - (QY - 0.6) ** 2)
for a, b in ((-XR, -3.1), (3.1, XR)):
    K.box('quay', a, QY - 0.6, b, QY + 0.4, -0.8, Z + 0.05)
    K.box('dress', a, QY - 0.7, b, QY + 0.4, Z + 0.05, Z + 0.3)
K.box('dress', -2.5, QY - 0.15, 2.5, QY + 0.6, Z - 0.6, Z + 0.03)          # the threshold at the steps' head
for j in range(9):
    y = QY - 0.15 - 0.55 * (j + 1)
    K.box('dress', -2.5, y, 2.5, y + 0.55, -0.9, Z + 0.03 - 0.27 * (j + 1))
for s in (-1, 1):                                 # the steps' side walls, stepping down with them
    x0, x1 = min(s * 2.5, s * 3.1), max(s * 2.5, s * 3.1)
    K.prism_x('quay', x0, x1, [(QY - 5.2, -0.8), (QY + 0.4, -0.8), (QY + 0.4, Z + 0.3), (QY - 5.2, -1.0 + 0.35)])
for x in (-15.0, -9.0, 7.0, 12.0, 16.5):          # iron bollards
    lathe(f'bollard{x:.0f}', M['agIronDark'], [(0.22 * S, 0.0), (0.18 * S, 0.5 * S), (0.26 * S, 0.62 * S), (0.2 * S, 0.72 * S), (0.0, 0.74 * S)],
          PL.p(x, QY + 1.0, Z + 0.3), segs=16, smooth=True)

# ------------------------------------------------------------------ the gateway and the boundary walls
for s in (-1, 1):
    K.box('dress', s * 3.4 - 0.55, QY + 1.2, s * 3.4 + 0.55, QY + 2.3, Z - 0.2, Z + 2.6)
    K.box('dress', s * 3.4 - 0.7, QY + 1.05, s * 3.4 + 0.7, QY + 2.45, Z + 2.6, Z + 2.85)
    lathe(f'gateBall{s + 1}', M['agDress'], [(0.25 * S, 0.0), (0.35 * S, 0.3 * S), (0.2 * S, 0.62 * S), (0.0, 0.66 * S)], PL.p(s * 3.4, QY + 1.75, Z + 2.85), segs=16, smooth=True)
for k, ((ax, ay), (bx, by)) in enumerate(zip(WALL, WALL[1:])):
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    K.turned_box('basalt', (ax + bx) / 2, (ay + by) / 2, L + 0.6, 0.6, Z - 0.3, Z + 1.3 + 0.004 * k, a)
    K.turned_box('dress', (ax + bx) / 2, (ay + by) / 2, L + 0.7, 0.75, Z + 1.3 + 0.004 * k, Z + 1.45 + 0.004 * k, a)
for b in BEDS:                                    # the lawn beds' low stone kerbs
    for k, ((ax, ay), (bx, by)) in enumerate(zip(b, b[1:] + b[:1])):
        K.turned_box('dress', (ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay) + 0.3, 0.3, Z - 0.1, Z + 0.14 + 0.004 * k, math.atan2(by - ay, bx - ax))


# ------------------------------------------------------------------ the restored buildings
def slab(name, mat, corners, thick=0.15):
    """A thin roof sheet through four corners (x, y, z), `thick` metres deep."""
    bm = bmesh.new()
    top = [bm.verts.new(PL.p(*c)) for c in corners]
    bot = [bm.verts.new(PL.p(x, y, z - thick)) for x, y, z in corners]
    bm.faces.new(top)
    bm.faces.new(bot[::-1])
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((bot[k], bot[j], top[j], top[k]))
    finish(name, bm, mat, smooth_sides=False)


def opening(x, y, z, w, h, nx, ny, door):
    """An arched opening in a wall's face: dressed stone round it, a door or the dark inside."""
    K.opening('dress', x, y, z, w + 0.4, h + 0.2, nx, ny, 'arch', 0.1)
    K.opening('door' if door else 'dark', x, y, z, w, h, nx, ny, 'arch', 0.16)


def building(name, x0, x1, y0, y1, h, roof, doors, windows):
    """A basalt building with quoins at its front corners, arched doors and windows along its front (-y),
    and its roof: ('gable', rise) along x, ('gable_y', rise) along y, or ('shed', rise) falling to the front."""
    K.box('basalt', x0, y0, x1, y1, Z - 0.3, Z + h)
    K.box('dress', x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, Z - 0.3, Z + 0.35)
    for qx, sx in ((x0, 1), (x1, -1)):            # dressed quoins, long and short in turn on each face
        for k in range(int((h - 0.35) / 0.45)):
            a = 0.75 if k % 2 else 0.4
            xa, xb = sorted((qx - 0.04 * sx, qx + a * sx))
            K.box('dress', xa, y0 - 0.04, xb, y0 + 1.15 - a, Z + 0.35 + 0.45 * k, Z + 0.35 + 0.45 * k + 0.43)
    for x in doors:
        opening(x, y0, Z + 0.35, 1.2, 2.3, 0.0, -1.0, True)
    for x in windows:
        opening(x, y0, Z + 1.2, 0.9, 1.3, 0.0, -1.0, False)
    kind, rise = roof
    o = 0.45
    zt = Z + h
    if kind == 'gable':
        ym = (y0 + y1) / 2
        k = rise / (ym - y0)
        slab(f'{name}RoofF', M['agIronX'], [(x0 - o, y0 - o, zt - o * k), (x1 + o, y0 - o, zt - o * k), (x1 + o, ym, zt + rise), (x0 - o, ym, zt + rise)])
        slab(f'{name}RoofB', M['agIronX'], [(x1 + o, y1 + o, zt - o * k), (x0 - o, y1 + o, zt - o * k), (x0 - o, ym, zt + rise), (x1 + o, ym, zt + rise)])
        tube(f'{name}Ridge', M['agIronX'], [PL.p(x0 - o, ym, zt + rise + 0.02), PL.p(x1 + o, ym, zt + rise + 0.02)], 0.1 * S)
        for gx in (x0, x1 - 0.6):
            K.prism_x('basalt', gx, gx + 0.6, [(y0, zt - 0.02), (y1, zt - 0.02), (ym, zt + rise - 0.2)])
    elif kind == 'gable_y':
        xm = (x0 + x1) / 2
        k = rise / (xm - x0)
        slab(f'{name}RoofL', M['agIronY'], [(x0 - o, y1 + o, zt - o * k), (x0 - o, y0 - o, zt - o * k), (xm, y0 - o, zt + rise), (xm, y1 + o, zt + rise)])
        slab(f'{name}RoofR', M['agIronY'], [(x1 + o, y0 - o, zt - o * k), (x1 + o, y1 + o, zt - o * k), (xm, y1 + o, zt + rise), (xm, y0 - o, zt + rise)])
        tube(f'{name}Ridge', M['agIronY'], [PL.p(xm, y0 - o, zt + rise + 0.02), PL.p(xm, y1 + o, zt + rise + 0.02)], 0.1 * S)
        for gy in (y0, y1 - 0.6):
            K.prism_y('basalt', gy, gy + 0.6, [(x0, zt - 0.02), (x1, zt - 0.02), (xm, zt + rise - 0.2)])
    else:
        k = rise / (y1 - y0)
        slab(f'{name}Roof', M['agIronX'], [(x0 - o, y0 - o, zt - o * k), (x1 + o, y0 - o, zt - o * k), (x1 + o, y1 + o, zt + rise + o * k), (x0 - o, y1 + o, zt + rise + o * k)])
        K.prism_x('basalt', x0, x0 + 0.6, [(y0, zt - 0.02), (y1, zt - 0.02), (y1, zt + rise - 0.2)])
        K.prism_x('basalt', x1 - 0.6, x1, [(y0, zt - 0.02), (y1, zt - 0.02), (y1, zt + rise - 0.2)])
        K.box('basalt', x0, y1 - 0.6, x1, y1, zt - 0.02, zt + rise - 0.2)


building('depot', -15.5, -4.0, -3.6, 3.4, 3.9, ('gable', 2.0), (-12.6, -6.9), (-14.0, -11.2, -9.75, -8.3, -5.6))
building('lean', 4.0, 15.0, 4.3, 11.0, 3.6, ('shed', 1.2), (7.0, 12.4), (5.7, 8.4, 9.7, 11.1, 13.7))
building('kitchen', -13.5, -8.0, 6.5, 11.5, 2.8, ('gable_y', 1.8), (-10.75,), ())
K.box('basalt', -9.4, 9.6, -8.2, 10.8, Z + 2.8, Z + 6.2)                       # the kitchen's chimney
K.box('dress', -9.55, 9.45, -8.05, 10.95, Z + 6.2, Z + 6.45)


# ------------------------------------------------------------------ the hospital's ruins: low broken walls round the rooms
def ruin_wall(x0, y0, x1, y1, h, gaps, lr):
    """A broken basalt wall from (x0, y0) to (x1, y1), its top ragged round h, with gaps (fractions along it)."""
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    n = max(2, int(L / 0.9))
    for k in range(n):
        t = (k + 0.5) / n
        if any(abs(t - g) < 0.9 / L for g in gaps):
            continue
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        top = h * (0.75 + 0.25 * math.sin(7 * t + h)) + lr.uniform(-0.15, 0.15)
        K.turned_box('basalt', cx, cy, L / n + 0.02, 0.6, Z - 0.3, Z + max(0.3, top) + 0.003 * k, a)


lr = random.Random(5)
RX0, RX1, RY0, RY1 = 2.0, 14.5, -5.5, 2.5
for x0, y0, x1, y1, h, gaps in ((RX0, RY0, RX1, RY0, 1.0, (0.3, 0.72)), (RX1, RY0, RX1, RY1, 1.6, (0.5,)), (RX1, RY1, RX0, RY1, 1.9, ()), (RX0, RY1, RX0, RY0, 1.4, (0.4,)),
                                (6.5, RY0, 6.5, RY1, 1.2, (0.35,)), (10.5, RY0, 10.5, RY1, 1.3, (0.6,)), (RX0, -1.5, 6.5, -1.5, 0.8, (0.5,))):
    ruin_wall(x0, y0, x1, y1, h, gaps, lr)
for k in range(14):                               # stones fallen from them
    X, Y = rng.uniform(RX0 - 1.0, RX1 + 1.0), rng.uniform(RY0 - 1.2, RY1 + 1.0)
    K.blob('fallen', X, Y, Z + 0.1, rng.uniform(0.2, 0.35), 0.6)


# ------------------------------------------------------------------ coconut palms, the boat, visitors
def coconut(x, y, h, lean, seed):
    """A coconut palm: its slender ringed trunk curving up, a crown of long drooping fronds, coconuts."""
    lr = random.Random(seed)
    z = H(x, y)
    dx, dy = math.cos(lean), math.sin(lean)
    pts = [(x + dx * 1.8 * t * t, y + dy * 1.8 * t * t, z - 0.2 + h * t) for t in (0.0, 0.3, 0.6, 0.85, 1.0)]
    tube(f'palmTrunk{seed}', M['agTrunk'], [PL.p(*p) for p in pts], 0.24 * S)
    tx, ty, tz = pts[-1]
    for mat, fronds in ((M['agFrond'], [(2 * math.pi * j / 16 + lr.uniform(-0.15, 0.15), (0.75, 0.25, -0.25)[j % 3] + lr.uniform(-0.1, 0.1), lr.uniform(3.6, 4.4))
                                        for j in range(16)]),
                        (M['agDry'], [(2 * math.pi * j / 4 + lr.uniform(-0.3, 0.3), -1.1, 2.4) for j in range(4)])):
        bm = bmesh.new()
        for a, e, L in fronds:
            ca, sa, ce, se = math.cos(a), math.sin(a), math.cos(e), math.sin(e)
            prev = None
            for i in range(15):
                t = i / 14
                cx, cy = tx + L * t * ce * ca, ty + L * t * ce * sa
                cz = tz + L * (t * se - 0.5 * t * t)
                w = 0.55 * math.sin(math.pi * min(1.0, 0.12 + 0.92 * t)) * (0.55 + 0.45 * (i % 2))
                row = [bm.verts.new(PL.p(cx - w * sa, cy + w * ca, cz - 0.25 * w)), bm.verts.new(PL.p(cx, cy, cz)),
                       bm.verts.new(PL.p(cx + w * sa, cy - w * ca, cz - 0.25 * w))]
                if prev:
                    bm.faces.new((prev[0], row[0], row[1], prev[1]))
                    bm.faces.new((prev[1], row[1], row[2], prev[2]))
                prev = row
        finish(f'palmFronds{seed}{mat.name}', bm, mat, smooth_sides=False)
    for j in range(5):
        a = 2 * math.pi * j / 5 + lr.uniform(0.0, 0.8)
        K.blob('nut', tx + 0.35 * math.cos(a), ty + 0.35 * math.sin(a), tz - 0.45, 0.22, 1.0)


PALMS = [(-16.0, -5.0, 8.0, 0.6), (16.0, -1.5, 7.5, 2.6), (-3.5, 9.5, 8.5, 0.3), (2.0, 12.5, 7.5, 2.0)]
for k, (x, y, h, lean) in enumerate(PALMS):
    coconut(x, y, h, lean, k)

# a fishing boat tied up beside the steps
BX, BY, BL = 7.0, -12.6, 6.0
bm = bmesh.new()
rows = []
for i in range(13):
    t = i / 12
    half = 0.95 * math.sin(math.pi * t) ** 0.6 + 0.05
    xx = BX - BL / 2 + BL * t
    rise = 0.35 * (2 * t - 1) ** 2
    rows.append([bm.verts.new(PL.p(xx, BY + half * math.cos(u), -0.55 + rise + 0.75 * (1 - math.sin(u)) * (0.4 + 0.6 * math.sin(math.pi * t) ** 0.5)))
                 for u in [math.pi * k / 8 for k in range(9)]])
for r0, r1 in zip(rows, rows[1:]):
    for k in range(8):
        bm.faces.new((r0[k], r1[k], r1[k + 1], r0[k + 1]))
finish('boatHull', bm, M['agHull'], smooth_all=True)
tube('boatStripe', M['agStripe'], [PL.p(BX - BL / 2 + BL * t, BY - (0.95 * math.sin(math.pi * t) ** 0.6 + 0.08), -0.05 + 0.35 * (2 * t - 1) ** 2) for t in [i / 12 for i in range(1, 12)]], 0.06 * S)
for k in range(3):
    K.box('wood', BX - 1.6 + 1.5 * k, BY - 0.7, BX - 1.35 + 1.5 * k, BY + 0.7, 0.05, 0.12)
tube('boatRope', M['agWood'], [PL.p(BX - BL / 2 + 0.3, BY, 0.25), PL.p(3.4, QY - 0.8, -0.2), PL.p(2.9, QY - 0.2, 0.0)], 0.03 * S)

spots = [(0.6, QY + 3.2, Z), (-1.2, QY + 1.4, Z), (-7.5, -4.6, Z), (9.0, -6.8, Z), (12.0, 3.6, Z), (-11.0, 4.8, Z), (0.4, QY - 1.0, Z + 0.03 - 0.27 * 2)]
K.people(spots, PL.people_scale(1.0), seed=1849)

K.build({'basalt': M['agBasalt'], 'dress': M['agDress'], 'quay': M['agQuay'], 'dark': M['agDark'], 'door': M['agDoor'], 'water': M['agWater'],
         'fallen': M['agBasalt'], 'nut': M['agNut'], 'wood': M['agWood']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the harbour front turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('aapravasi-ghat')
