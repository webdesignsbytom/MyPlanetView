# Spiš Castle in the high-quality look (hq.py), laid out in metres: the great white ruin spread along
# its travertine hill above Spišské Podhradie: on the summit the upper castle, its curtain wall round the
# round keep, the roofless Romanesque palace with its rows of paired arched windows open to the sky,
# the chapel and the hall restored under their roofs; the middle castle a step below; and the huge lower
# bailey running down the hill's long back, its walls broken off here and there between their round
# towers, the gate tower at its far end with the road winding down the grassy slopes, the pale rock
# showing through on the steep sides, and trees at the hill's foot.
# Run: blender -b --factory-startup -P spis-castle.py -- spis-castle-1024.png 1024 spis-castle.blend [samples]
import os, sys, random
from mathutils import noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1209)
M['spStone'] = masonry('spStone', '#e7e1d4', '#c8c0ae', scale=90.0, vary='#dcd5c5')
M['spRock'] = material('spRock', '#d2c9b5', 0.85, vary='#b8ad97', vary_scale=6, bump=0.45, bump_scale=40)
M['spGrass'] = material('spGrass', '#7cad4a', 0.85, vary='#6c9d40', vary_scale=8, bump=0.15, bump_scale=300)
M['spRoof'] = banded(material('spRoof', '#8c4a35', 0.7, vary='#7a3f2d', vary_scale=12, bump=0.1, bump_scale=160), 'Z', 230.0, 0.3)


def slope_rock(mat, colour, lo=0.5, hi=0.7):
    """Shows the pale rock through the grass where the ground is steep, by its slope, with a soft, uneven edge."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    grass = bsdf.inputs['Base Color'].links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 26.0
    tex.inputs['Detail'].default_value = 1.5
    l.new(geo.outputs['Position'], tex.inputs['Vector'])
    wob = n.new('ShaderNodeMath')
    wob.operation = 'MULTIPLY_ADD'
    l.new(tex.outputs['Fac'], wob.inputs[0])
    wob.inputs[1].default_value = 0.22
    l.new(sep.outputs['Z'], wob.inputs[2])
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = lo + 0.17
    mr.inputs['From Max'].default_value = lo + 0.21
    l.new(wob.outputs[0], mr.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(mr.outputs['Result'], mix.inputs['Factor'])
    mix.inputs[6].default_value = lin(colour)
    l.new(grass, mix.inputs[7])
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])


slope_rock(M['spGrass'], '#a89e88', lo=0.28, hi=0.42)
M['spPath'] = material('spPath', '#cdbf9f', 0.9, vary='#bfb08f', vary_scale=40, bump=0.25, bump_scale=400)

S = 0.0175              # metres to the tile's units
Z0 = G
CX0, CY0 = -15.0, 0.0
RC = (PLINTH_R - 0.006) / S


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


# ------------------------------------------------------------------ the hill: three level tops, the summit's steep sides
UPPER = (-60.0, 4.0, 22.0, 17.0)
MIDDLE = (-30.0, 0.0, 14.0, 22.0)
LOWER = (14.0, -2.0, 38.0, 30.0)
TOP_U, TOP_M = 31.0, 25.0                                            # the summit's and the middle castle's level tops


def lower_top(x):
    return 19.0 - 0.06 * (x - 14.0)


def outside(x, y, area):
    cx, cy, rx, ry = area
    return (math.hypot((x - cx) / rx, (y - cy) / ry) - 1.0) * (rx + ry) / 2


def H0(x, y):
    """The ground's height in metres, before the rim."""
    ou, om, ol = outside(x, y, UPPER), outside(x, y, MIDDLE), outside(x, y, LOWER)
    steep = 22.0 + 10.0 * smoothstep(-20.0, 30.0, y - UPPER[1])      # the summit drops steepest to the south
    h = max(TOP_U * smoothstep(steep, 0.0, ou), TOP_M * smoothstep(26.0, 0.0, om), lower_top(x) * smoothstep(30.0, 0.0, ol))
    inside = max(smoothstep(5.0, 0.0, ou), smoothstep(5.0, 0.0, om), smoothstep(5.0, 0.0, ol))
    h += (1.0 - inside) * (2.6 * noise.noise(Vector((x * 0.035, y * 0.035, 0.4))) + 0.8 * noise.noise(Vector((x * 0.12, y * 0.12, 2.0))))
    return max(0.0, h)


def H(x, y):
    """The ground's height in metres, brought down to nothing at the base's edge."""
    return H0(x, y) * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


def Hs(x, y):
    return H(x / S + CX0, y / S + CY0) * S


GRASS, ROCK = 0, 1
land = terrain('hill', Hs, [M['spGrass']], lambda z, nz, x, y: GRASS, rings=150, segs=420)
BEFORE = set(bpy.data.objects)
WALLS, ROOFS, TRUNKS = bmesh.new(), bmesh.new(), bmesh.new()
OPEN, THRU = [], []


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def rbox(bm, x, y, ang, sx, sy, z0, z1):
    c = P(x, y, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, (z1 - z0) * S, 1.0)))


def opening(x, y, z, w, h, nrm, shape='round', through=False):
    q = P(x, y, z)
    (THRU if through else OPEN).append((q.x, q.y, q.z, w * S, h * S, nrm, shape))


def wall(p0, p1, height, thick=2.2, ruin=0.35, crenel=True):
    """A stretch of curtain wall from p0 to p1, standing `height` over the ground, its foot reaching down
    the slope; some stretches broken off lower, the whole ones crenellated."""
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    ang = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0) + 0.4
    nx, ny = -math.sin(ang), math.cos(ang)
    ground = [H(x0, y0), H(x1, y1), H(mx, my)]
    across = [H(mx + nx * d, my + ny * d) for d in (-3.5, 3.5)]
    top = max(ground) + height
    whole = rng.random() > ruin
    if not whole:
        top -= rng.uniform(1.5, 5.0)
    rbox(WALLS, mx, my, ang, L, thick, min(ground + across) - 2.0, top)
    if whole and crenel:
        for f in (-0.3, 0.05, 0.38):
            px, py = mx + math.cos(ang) * f * L, my + math.sin(ang) * f * L
            rbox(WALLS, px, py, ang, 1.2, thick, top, top + 1.2)


def ring_walls(area, a0, a1, n, height, ruin=0.35):
    cx, cy, rx, ry = area
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * k / n), cy + ry * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    for p0, p1 in zip(pts, pts[1:]):
        wall(p0, p1, height, ruin=ruin)
    return pts


def round_tower(x, y, r, height, name, ruin=True):
    g = H(x, y)
    low = min(H(x + r * math.cos(a), y + r * math.sin(a)) for a in (0, 1.6, 3.1, 4.7))
    top = g + height - (rng.uniform(0.0, 3.0) if ruin else 0.0)
    cylinder(name, M['spStone'], r * S, (top - low + 2.0) * S, P(x, y, low - 2.0), segs=40)
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.2
        if ruin and rng.random() < 0.3:
            continue
        rbox(WALLS, x + (r - 0.4) * math.cos(a), y + (r - 0.4) * math.sin(a), a, 0.8, 1.3, top, top + 1.2)
    return top


# ------------------------------------------------------------------ the upper castle on the summit
ring_walls(UPPER, 0.0, 2 * math.pi, 30, 9.0, ruin=0.2)
KX, KY = -68.0, 8.0                                                  # the round keep
ktop = round_tower(KX, KY, 5.2, 22.0, 'keep', ruin=False)
for z, a in ((TOP_U + 6.0, -1.9), (TOP_U + 11.0, -1.2), (TOP_U + 16.0, -2.4), (TOP_U + 9.0, 3.4)):
    opening(KX + 5.2 * math.cos(a), KY + 5.2 * math.sin(a), z, 0.7, 1.8, (math.cos(a), math.sin(a)), 'rect')
# the Romanesque palace, roofless, its paired windows open to the sky
PX0, PX1, PY0, PY1 = -64.0, -48.0, -8.0, 0.0
for x0, y0, x1, y1 in ((PX0, PY0, PX1, PY0 + 1.4), (PX0, PY1 - 1.4, PX1, PY1), (PX0, PY0, PX0 + 1.4, PY1), (PX1 - 1.4, PY0, PX1, PY1)):
    box(WALLS, x0, y0, x1, y1, TOP_U - 2.0, TOP_U + 15.0)
for k in range(9):                                                   # the broken tops
    x = PX0 + 1.0 + (PX1 - PX0 - 2.0) * k / 8
    box(WALLS, x - 0.9, PY0, x + 0.9, PY0 + 1.4, TOP_U + 15.0, TOP_U + 15.0 + rng.uniform(0.3, 2.2))
for z in (TOP_U + 2.5, TOP_U + 7.0, TOP_U + 11.2):
    for k in range(5):
        x = PX0 + 2.4 + (PX1 - PX0 - 4.8) * k / 4
        for dx in (-0.6, 0.6):
            opening(x + dx, PY0 + 0.7, z, 0.9, 2.0, (0, -1), through=True)
            opening(x + dx, PY1 - 0.7, z, 0.9, 2.0, (0, 1), through=True)
for z in (TOP_U + 3.0, TOP_U + 8.0):
    for y in (-6.5, -3.5):
        opening(PX0 + 0.7, y, z, 0.9, 2.0, (-1, 0), through=True)
# the chapel and the hall, restored under their roofs
box(WALLS, -54.0, 6.0, -45.0, 12.0, TOP_U - 2.0, TOP_U + 9.0)
gable_roof('chapelRoof', M['spRoof'], P(-54.0, 6.0, 0).x, P(-45.0, 6.0, 0).x, P(0, 6.0, 0).y, P(0, 12.0, 0).y, Z0 + (TOP_U + 9.0) * S, 4.5 * S, over=0.4 * S, along='x')
for x in (-51.5, -49.5, -47.5):
    opening(x, 6.0, TOP_U + 2.0, 1.0, 3.6, (0, -1), 'pointed')
box(WALLS, -75.0, -6.0, -68.0, 1.0, TOP_U - 2.0, TOP_U + 8.0)
gable_roof('hallRoof', M['spRoof'], P(-75.0, 0, 0).x, P(-68.0, 0, 0).x, P(0, -6.0, 0).y, P(0, 1.0, 0).y, Z0 + (TOP_U + 8.0) * S, 3.8 * S, over=0.4 * S, along='y')
for y in (-4.5, -2.5, -0.5):
    for z in (TOP_U + 1.0, TOP_U + 4.5):
        opening(-75.0, y, z, 0.9, 1.6, (-1, 0), 'rect')
round_tower(-60.0, 13.0, 3.6, 9.0, 'oldTower')
UG = (-38.0, 4.0)                                                    # the upper gate
box(WALLS, UG[0] - 3.0, UG[1] - 4.5, UG[0] + 3.5, UG[1] + 4.5, H(*UG) - 3.0, H(*UG) + 13.0)
opening(UG[0] + 3.5, UG[1], H(*UG), 2.6, 4.2, (1, 0))

# ------------------------------------------------------------------ the middle castle, its cross wall and gate
ring_walls(MIDDLE, math.radians(35.0), math.radians(150.0), 7, 7.5)
ring_walls(MIDDLE, math.radians(210.0), math.radians(325.0), 7, 7.5)
for (y0, y1) in ((-19.0, -6.0), (2.0, 16.0)):
    for k in range(3):
        wall((-17.0, y0 + (y1 - y0) * k / 3), (-17.0, y0 + (y1 - y0) * (k + 1) / 3), 7.0)
MG = (-17.0, -2.0)
box(WALLS, MG[0] - 3.5, MG[1] - 4.5, MG[0] + 3.0, MG[1] + 4.5, H(*MG) - 4.0, TOP_M + 9.0)
opening(MG[0] + 3.0, MG[1], H(MG[0] + 4.0, MG[1]), 2.6, 4.2, (1, 0))
for cx, cy, w, d in ((-32.0, 13.0, 10.0, 6.0), (-29.0, -13.0, 8.0, 6.0)):   # ruined houses
    for x0, y0, x1, y1 in ((cx - w / 2, cy - d / 2, cx + w / 2, cy - d / 2 + 1.0), (cx - w / 2, cy + d / 2 - 1.0, cx + w / 2, cy + d / 2),
                           (cx - w / 2, cy - d / 2, cx - w / 2 + 1.0, cy + d / 2), (cx + w / 2 - 1.0, cy - d / 2, cx + w / 2, cy + d / 2)):
        box(WALLS, x0, y0, x1, y1, TOP_M - 2.0, TOP_M + rng.uniform(2.0, 5.5))

# ------------------------------------------------------------------ the lower bailey: its long walls, round towers, the gate tower
pts = ring_walls(LOWER, math.radians(-150.0), math.radians(150.0), 34, 7.0, ruin=0.4)
for k, a in enumerate((-125.0, -95.0, -62.0, -30.0, 30.0, 62.0, 95.0, 125.0)):
    t = math.radians(a)
    x, y = LOWER[0] + (LOWER[2] + 1.6) * math.cos(t), LOWER[1] + (LOWER[3] + 1.6) * math.sin(t)
    round_tower(x, y, 3.8, 10.0, f'bailyTower{k}')
EG = (LOWER[0] + LOWER[2], LOWER[1])
box(WALLS, EG[0] - 4.0, EG[1] - 5.0, EG[0] + 4.5, EG[1] + 5.0, H(*EG) - 6.0, lower_top(EG[0]) + 12.0)
opening(EG[0] + 4.5, EG[1], lower_top(EG[0]), 3.0, 5.0, (1, 0))
for k in range(4):
    for s in (-1, 1):
        x = EG[0] - 3.5 + 7.5 * k / 3
        rbox(WALLS, x, EG[1] + s * 4.4, 0.0, 1.1, 1.2, lower_top(EG[0]) + 12.0, lower_top(EG[0]) + 13.2)

# ------------------------------------------------------------------ the road: up the slope to the gate, through the baileys to the summit
def ribbon(name, pts, width, mat, lift=0.18):
    bm = bmesh.new()
    rows = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L, (bx - ax) / L
        rows.append([bm.verts.new(P(x + s * nx * width / 2, y + s * ny * width / 2, H(x + s * nx * width / 2, y + s * ny * width / 2) + lift)) for s in (-1, 1)])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
    return finish(name, bm, mat, smooth_sides=False)


def spline(ctrl, n):
    out = []
    for i in range(len(ctrl) - 1):
        (x0, y0), (x1, y1) = ctrl[i], ctrl[i + 1]
        (xp, yp), (xn, yn) = ctrl[max(0, i - 1)], ctrl[min(len(ctrl) - 1, i + 2)]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append((0.5 * ((2 * x0) + (-xp + x1) * t + (2 * xp - 5 * x0 + 4 * x1 - xn) * t2 + (-xp + 3 * x0 - 3 * x1 + xn) * t3),
                        0.5 * ((2 * y0) + (-yp + y1) * t + (2 * yp - 5 * y0 + 4 * y1 - yn) * t2 + (-yp + 3 * y0 - 3 * y1 + yn) * t3)))
    out.append(ctrl[-1])
    return out


ROAD = [p for p in spline([(EG[0] + 4.0, EG[1]), (62.0, -4.0), (68.0, -14.0), (66.0, -30.0), (56.0, -42.0), (42.0, -54.0), (28.0, -70.0)], 10) if rad(*p) < RC - 2.0]
ribbon('road', ROAD, 4.0, M['spPath'])
INNER = spline([(EG[0] - 4.0, EG[1]), (26.0, -4.0), (0.0, -3.0), (MG[0] + 3.5, MG[1]), (MG[0] - 3.5, MG[1]), (-26.0, 0.0), (UG[0] + 3.5, UG[1])], 8)
ribbon('track', INNER, 3.2, M['spPath'], lift=0.15)

# ------------------------------------------------------------------ trees at the hill's foot, visitors
LEAF, LEAF2 = [], []
SPOTS = []
for _ in range(900):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 5.0 or H(x, y) > 9.0:
        continue
    if min(math.hypot(x - a, y - b) for a, b in ROAD) < 6.0 or any(math.hypot(x - a, y - b) < 6.5 for a, b in SPOTS):
        continue
    SPOTS.append((x, y))
    if len(SPOTS) >= 70:
        break
for k, (x, y) in enumerate(SPOTS):
    g = H(x, y)
    h = rng.uniform(5.0, 8.0)
    q0, q1 = P(x, y, g - 0.5), P(x, y, g + h * 0.6)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=6, radius1=0.4 * S, radius2=0.3 * S, depth=(q1.z - q0.z),
                          matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    target = LEAF if k % 3 else LEAF2
    for j in range(4):
        q = P(x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6), g + h * rng.uniform(0.7, 1.0))
        target.append((q.to_tuple(), rng.uniform(1.6, 2.4) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], LEAF2, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
for k in range(14):
    x, y = (ROAD + INNER)[rng.randrange(len(ROAD) + len(INNER))]
    q = P(x + rng.uniform(-1.0, 1.0), y + rng.uniform(-1.0, 1.0), H(x, y) + 0.2)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

finish('walls', WALLS, M['spStone'], smooth_sides=False)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)
windows('openings', M['shadow'], OPEN, depth=0.5 * S)
windows('openingsThrough', M['shadow'], THRU, depth=1.9 * S)

R = Matrix.Rotation(math.radians(-28.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('spis-castle')
