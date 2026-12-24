# The Rock of Gibraltar in the high-quality look (hq.py, parts.py), laid out in metres, after the toon
# but only the Rock's north end, cut as a museum block and kept low (its height drawn at about a third):
# the sheer north face of pale grey limestone, its beds dipping west in ledges, split by the gullies of
# its joints, streaked grey where the rain runs and green with scrub on its ledges, turning at the
# rounded buttress of the north-east corner into the east cliffs over their sand slopes, the
# Mediterranean and Eastern Beach below (the cliffs one sheet of rock standing over a step in the
# ground); on its top and down the western slope the scrub of the Upper Rock, with a troop of Barbary
# macaques at the summit (tiny, at their real size). Below the
# face to the west the Moorish Castle: the Tower of Homage with its battlements and corner turret, its
# walls stepping down the slope; beyond it a few houses of the old town on the slope and blocks of flats
# by Winston Churchill Avenue. In front, the isthmus with Devil's Tower Road at the foot of the face and
# the airport's runway across the whole tile, the avenue crossing it.
# Run: blender -b --factory-startup -P rock-of-gibraltar.py -- rock-of-gibraltar-1024.png 1024 rock-of-gibraltar.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.006, origin=(0.0, 30.0))
S = PL.S
rng = random.Random(361225)


def limestone(name, base, vary, streak):
    """Jurassic limestone: pale grey, mottled, streaked down its faces with darker grey where the rain runs."""
    mat = material(name, base, 0.85, vary=vary, vary_scale=0.08 / S, bump=0.5, bump_scale=0.6 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (9.0 * S), 1.0 / (9.0 * S), 1.0 / (55.0 * S))
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], stretch.inputs[0])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 4.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.55, (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.75, lin(streak)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(col.links[0].from_socket, mix.inputs[6])
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], col)
    return mat


M['grRock'] = limestone('grRock', '#ccc7bb', '#c0b399', '#858077')
M['grBand'] = limestone('grBand', '#b4ad9f', '#a89c84', '#7d786f')
M['grScrub'] = material('grScrub', '#56643a', 0.9, vary='#6d7646', vary_scale=0.15 / S, bump=0.4, bump_scale=0.5 / S)
M['grSoil'] = material('grSoil', '#a08f70', 0.9, vary='#8f8064', vary_scale=0.2 / S)
M['grGrass'] = material('grGrass', '#9ba066', 0.9, vary='#8a9157', vary_scale=0.1 / S)
M['grPave'] = material('grPave', '#9a9893', 0.85, vary='#8d8b86', vary_scale=0.2 / S)
M['grTarmac'] = material('grTarmac', '#3d3f43', 0.7, vary='#46484c', vary_scale=0.15 / S)
M['grSand'] = material('grSand', '#d9c9a2', 0.9, vary='#cbb98f', vary_scale=0.3 / S)
M['grBed'] = material('grBed', '#2a5a6e', 0.9)
M['grWater'] = material('grWater', '#2c6f93', 0.08, vary='#337a9e', vary_scale=0.05 / S, coat=0.7)
M['grMark'] = material('grMark', '#efeee8', 0.6)
M['grStone'] = material('grStone', '#c7b089', 0.85, vary='#b49d77', vary_scale=0.8 / S, bump=0.4, bump_scale=2.0 / S)
M['grStoneDark'] = material('grStoneDark', '#2f2d2b', 0.8)
M['grRoof'] = material('grRoof', '#b0714c', 0.8, vary='#a06446', vary_scale=1.0 / S)
M['grFlat'] = material('grFlat', '#b9b5ac', 0.85)
M['grGlass'] = material('grGlass', '#3a4048', 0.25)
M['grMacaque'] = material('grMacaque', '#9c7c58', 0.9)
for key, colour in (('grCream', '#eadfc4'), ('grOchre', '#d9b077'), ('grWhite', '#efebe2'), ('grYellow', '#e2c77f'), ('grStucco', '#d8cdb6')):
    M[key] = material(key, colour, 0.8, vary=colour, vary_scale=0.6 / S)

# ------------------------------------------------------------------ the Rock, x to the west (right), y to the south (back)
ZC = 135.0                                                        # the summit over the north face, drawn low
SEA = -6.0


def xc(Y):
    """Where the crest runs, x at y."""
    return -100.0 - 0.08 * (Y + 50.0)


def crest(Y):
    return ZC - 26.0 * sst(-40.0, 240.0, Y) + 6.0 * noise.noise((Y / 60.0, 0.3, 0.7))


def yf(X):
    """Where the north face's foot runs, y at x: bays and buttresses."""
    return -52.0 + 7.0 * math.sin(X / 37.0) + 4.0 * math.sin(X / 13.0 + 2.0)


def coast(Y):
    """The Mediterranean's shore on the east, x at y."""
    return -186.0 + 6.0 * math.sin(Y / 35.0 + 1.0)


EDGE = 31.0                                                       # how far east of the crest the east cliff's foot runs


def xe(Y):
    """Where the east cliff's foot runs, x at y."""
    return xc(Y) - EDGE + 5.0 * math.sin(Y / 29.0) + 3.0 * math.sin(Y / 11.0 + 1.0)


RC = 20.0                                                         # the north-east corner's rounding, in plan


def inside(X, Y):
    """How far (X, Y) lies inside the cliffs' feet, their corner rounded (negative outside them)."""
    a, b = Y - yf(X), X - xe(Y)
    if a < RC and b < RC:
        return RC - math.hypot(RC - a, RC - b)
    return min(a, b)


def rock_top(X, Y):
    """The Rock's top, as it would run on without its cliffs: the crest, gently down to the east brink, the long western slope."""
    zc = crest(Y)
    u = X - xc(Y)
    z = zc + 0.45 * u
    if u >= 0.0:
        z = 5.0 + (zc - 5.0) * max(0.0, 1.0 - u / 270.0) ** 1.5      # down to the town's lower streets
    relief = 5.0 * noise.noise((X / 40.0, Y / 40.0, 0.2)) + 1.8 * noise.noise((X / 12.0, Y / 12.0, 1.1))
    return max(2.0, z + relief * sst(4.0, 30.0, z))


def foot_h(X):
    """How high the scree stands at the foot of the north face."""
    return 2.0 + min(20.0, 0.3 * (rock_top(X, yf(X) + 20.0) - 2.0))


def apron(X, Y):
    """The ground outside the cliffs (and under them): the scree at the north face's foot, the east side's sand
    slopes running down to the sea, fading out in front of the north face."""
    dn = Y - yf(X)
    north = 2.0 + (foot_h(X) - 2.0) * sst(-34.0, 0.0, min(0.0, dn))
    east = (0.45 * crest(Y) + 0.6 * (min(X, xe(Y)) - xc(Y))) * sst(-45.0, 0.0, dn) * sst(xe(Y) + 30.0, xe(Y), X)
    return max(2.0, north, east) + 1.5 * noise.noise((X / 9.0, Y / 9.0, 2.2)) * sst(-30.0, 0.0, dn)


def land(X, Y):
    top, ap = rock_top(X, Y), apron(X, Y)
    width = 3.0 + 1.5 * max(0.0, 25.0 - (top - ap))                 # a sheer step where the cliff is high, a slope where low
    return ap + (max(top, ap) - ap) * sst(10.0, 10.0 + width, inside(X, Y))


def H(X, Y):
    shore = X - coast(Y)
    return SEA + (land(X, Y) - SEA) * sst(-16.0, 2.0, shore)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


RUNWAY_Y, RUNWAY_W = -170.0, 45.0                                 # the runway's middle line and width, rim to rim
AVENUE_X = 132.0                                                  # Winston Churchill Avenue, crossing the runway
BUILDINGS = ((185.0, 10.0, 16.0, 12.0, 4, 'grCream', True), (205.0, 30.0, 14.0, 11.0, 5, 'grOchre', False),
             (178.0, 62.0, 18.0, 12.0, 4, 'grWhite', True), (208.0, 74.0, 13.0, 12.0, 3, 'grYellow', True),
             (150.0, 78.0, 15.0, 11.0, 4, 'grStucco', False), (196.0, -18.0, 15.0, 12.0, 4, 'grYellow', False),
             (222.0, 4.0, 10.0, 12.0, 3, 'grWhite', True), (128.0, 52.0, 12.0, 10.0, 3, 'grOchre', True),
             (165.0, -95.0, 36.0, 13.0, 7, 'grCream', False), (200.0, -60.0, 28.0, 13.0, 6, 'grStucco', False))
# x, y, its width and depth, floors, its colour, whether its roof is tiled


def by_building(X, Y, m):
    """Whether (X, Y) lies within m metres of a building."""
    return any(abs(X - b[0]) < b[2] / 2 + m and abs(Y - b[1]) < b[3] / 2 + m for b in BUILDINGS)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    Z = z / S
    if Z < -0.6:
        return 7
    if Z < 1.2 or (X - coast(Y) < 14.0 and Z < 4.0):
        return 6
    if abs(Y - RUNWAY_Y) < RUNWAY_W / 2:
        return 5
    if abs(X - AVENUE_X) < 6.0 and Y < yf(X) - 10.0:
        return 4
    if abs(Y - RUNWAY_Y) < RUNWAY_W / 2 + 9.0:
        return 4
    if abs(Y - (yf(X) - 44.0)) < 4.5 and X > coast(Y) + 16.0 and Z < 4.0:
        return 4
    if by_building(X, Y, 5.0):
        return 4
    if nz < 0.62:
        return 0
    if Y < yf(X) - 5.0 and Z < 4.0:
        return 3
    patch = noise.noise((X / 30.0, Y / 30.0, 9.0)) + 0.4 * noise.noise((X / 9.0, Y / 9.0, 10.0))
    if X > xc(Y) + 12.0 and patch > -0.55:
        return 1
    if patch > 0.25:
        return 1
    if patch < -0.45:
        return 2
    return 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    if H(X, Y) < 0.0:
        return 7
    if H(X, Y) < 6.0:
        return 2
    if math.floor(z / S / 6.5 + 0.25 * X / 6.5) % 3 == 0:          # the cut through the beds
        return 8
    return 0


ground = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                     [M['grRock'], M['grScrub'], M['grSoil'], M['grGrass'], M['grPave'], M['grTarmac'], M['grSand'], M['grBed'], M['grBand']],
                     pick, rings=300, segs=900, side=side, side_rows=30)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.clipped('water', [(PL.reach * math.cos(2 * math.pi * k / 160), PL.reach * math.sin(2 * math.pi * k / 160)) for k in range(160)], SEA - 0.5, 0.0)

# ------------------------------------------------------------------ the cliffs, one sheet of rock round the north and east sides over the ground's step
LEAN = 0.02                                                       # how far they lean back each metre up
QX, QY = -110.0, -32.0
for _ in range(8):                                                # the middle of the corner's rounding
    QY = yf(QX) + RC
    QX = xe(QY) + RC
foot = [(xe(Y), Y) for Y in range(280, round(QY), -1)]
foot.extend([(QX - RC * math.cos(math.pi * k / 60), QY - RC * math.sin(math.pi * k / 60)) for k in range(31)])
foot.extend([(X, yf(X)) for X in range(round(QX) + 1, 101)])


def smoothed(pts):
    """The line's points each moved to the middle of its nine neighbours, its ends kept."""
    out = [pts[0]]
    for i in range(4, len(pts) - 4):
        out.append((sum(pts[j][0] for j in range(i - 4, i + 5)) / 9.0, sum(pts[j][1] for j in range(i - 4, i + 5)) / 9.0))
    out.append(pts[len(pts) - 1])
    return out


for _ in range(2):                                                # the joins softened
    foot = smoothed(foot)
alongs = [0.0]                                                    # how far along the feet each point lies
for i in range(1, len(foot)):
    alongs.append(alongs[i - 1] + math.hypot(foot[i][0] - foot[i - 1][0], foot[i][1] - foot[i - 1][1]))
CORNER = min(range(len(foot)), key=lambda i: math.hypot(foot[i][0] - QX + 0.71 * RC, foot[i][1] - QY + 0.71 * RC))
BEND = [0.0]                                                      # how sharply the feet turn at each point (left turns positive)
for i in range(1, len(foot) - 1):
    a0 = math.atan2(foot[i][1] - foot[i - 1][1], foot[i][0] - foot[i - 1][0])
    a1 = math.atan2(foot[i + 1][1] - foot[i][1], foot[i + 1][0] - foot[i][0])
    BEND.append(math.atan2(math.sin(a1 - a0), math.cos(a1 - a0)) * 2.0 / (alongs[i + 1] - alongs[i - 1]))
BEND.append(0.0)
JOINTS = []
jx = 0.0
while jx < 700.0:
    jx += rng.uniform(14.0, 34.0)
    JOINTS.append((jx, rng.uniform(2.5, 5.0), rng.uniform(2.5, 4.5)))   # how far along, how wide, how deep its gully


def rough(along, X, Z):
    """How far the cliff stands out: its buttresses, the ledges of its beds dipping west, its joints' gullies."""
    b = (Z + 0.25 * X) / 6.5 + 0.5 * noise.noise((along / 40.0, Z / 30.0, 3.0))
    frac = b - math.floor(b)
    ledge = max(0.0, 0.9 + 1.4 * noise.noise((along / 22.0, b * 0.53, 4.0))) * 1.9 * frac * (1.0 - sst(0.82, 1.0, frac))
    buttress = 5.0 * noise.noise((along / 26.0, Z / 50.0, 5.0)) + 1.1 * noise.noise((along / 5.0, Z / 5.0, 6.0))
    gullies = 0.0
    for gx, w, dp in JOINTS:
        gullies += dp * math.exp(-((along - gx) / w) ** 2)
    return ledge + buttress - gullies * sst(6.0, 20.0, abs(along - alongs[CORNER]))   # no gully splitting the corner


NZ, NCAP, BACK = 120, 3, 16.0
bm = bmesh.new()
cols = []
for i in range(len(foot)):
    (ax, ay), (bx, by) = foot[max(0, i - 1)], foot[min(len(foot) - 1, i + 1)]
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L                          # outwards
    px, py = foot[i]
    z0 = H(px + 3.0 * nx, py + 3.0 * ny)
    zcap = max(H(px - (BACK - 2.0) * nx, py - (BACK - 2.0) * ny), H(px - BACK * nx, py - BACK * ny)) + 0.6
    col = []
    for k in range(NZ + 1):
        Z = z0 - 8.0 + (zcap - z0 + 8.0) * k / NZ
        o = rough(alongs[i], px, Z) + 3.0 - LEAN * (Z - z0)
        if BEND[i] > 0.001:                                         # never so far in round a bend that the rock folds over itself
            o = max(o, -0.6 / BEND[i])
        if BEND[i] < -0.001:
            o = min(o, 0.6 / -BEND[i])
        col.append((px + nx * o, py + ny * o, Z))
    tx, ty = col[NZ][0], col[NZ][1]
    for k in range(1, NCAP + 1):
        col.append((tx + (px - BACK * nx - tx) * k / NCAP, ty + (py - BACK * ny - ty) * k / NCAP, zcap))
    cols.append([bm.verts.new(PL.p(*v)) for v in col])
for i in range(len(cols) - 1):
    for k in range(NZ + NCAP):
        quad = (cols[i][k], cols[i + 1][k], cols[i + 1][k + 1], cols[i][k + 1])
        if all(PL.r(*plan_of(v.co.x, v.co.y)) < PL.reach - 1.5 for v in quad):
            f = bm.faces.new(quad)
            f.normal_update()
            Z = ((quad[0].co.z + quad[2].co.z) / 2 - G) / S
            X, Y = plan_of((quad[0].co.x + quad[2].co.x) / 2, (quad[0].co.y + quad[2].co.y) / 2)
            f.material_index = 0
            if f.normal.z > 0.6 and noise.noise((alongs[i] / 14.0, Z / 14.0, 7.0)) > 0.4:
                f.material_index = 1
            if k >= NZ:                                             # the brink behind, as the ground beyond it
                f.material_index = 0
                if X > xc(Y) + 12.0:
                    f.material_index = 1
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
multi('cliffs', bm, [M['grRock'], M['grScrub']], smooth=True)

# ------------------------------------------------------------------ the scrub of the Upper Rock
M['grShrub'] = material('grShrub', '#4a5931', 0.9, vary='#5e6b3b', vary_scale=0.5 / S, bump=0.5, bump_scale=2.0 / S)
CASTLE = (100.0, -12.0)
crowns = []
while len(crowns) < 520:
    X, Y = rng.uniform(-150.0, 245.0), rng.uniform(-60.0, 245.0)
    d = inside(X, Y)
    steep = math.hypot(H(X + 1.0, Y) - H(X - 1.0, Y), H(X, Y + 1.0) - H(X, Y - 1.0)) / 2.0
    clear = PL.r(X, Y) < PL.reach - 5.0 and (d > BACK + 2.0 or d < -4.0) and steep < 1.1 and not by_building(X, Y, 8.0) and math.hypot(X - CASTLE[0], Y - CASTLE[1]) > 22.0
    if clear and H(X, Y) > 4.0 and noise.noise((X / 30.0, Y / 30.0, 9.0)) + 0.4 * noise.noise((X / 9.0, Y / 9.0, 10.0)) > -0.2:
        r = rng.uniform(2.0, 3.8)
        if X < xc(Y) + 10.0:
            r *= 0.7                                                # thinner on the scree of the east side
        crowns.append((PL.p(X, Y, H(X, Y) + 0.5 * r), r * S, rng.uniform(0.65, 0.85)))
for sgn in (-1.0, 1.0):                                            # trees along Devil's Tower Road
    for X in range(-150, 130, 16):
        Y = yf(X) - 44.0 + sgn * 8.0
        if PL.r(X, Y) < PL.reach - 6.0 and abs(X - AVENUE_X) > 12.0:
            crowns.append((PL.p(X, Y, H(X, Y) + 2.6), 3.0 * S, 0.85))
blob_cloud('shrubCrowns', M['grShrub'], crowns, subdivisions=3)

# ------------------------------------------------------------------ the Moorish Castle: the Tower of Homage and its walls
TX, TY = CASTLE
TW, TD, TH = 17.0, 14.0, 24.0
tz0 = min(H(TX + sx * TW / 2, TY + sy * TD / 2) for sx in (-1, 1) for sy in (-1, 1)) - 1.0
tz1 = H(TX, TY) + TH
K.box('stone', TX - TW / 2 - 0.8, TY - TD / 2 - 0.8, TX + TW / 2 + 0.8, TY + TD / 2 + 0.8, tz0, H(TX, TY) + 3.0)   # its battered foot
K.box('stone', TX - TW / 2, TY - TD / 2, TX + TW / 2, TY + TD / 2, tz0, tz1)
K.box('stone', TX - TW / 2 - 0.3, TY - TD / 2 - 0.3, TX + TW / 2 + 0.3, TY + TD / 2 + 0.3, tz1 - 2.6, tz1 - 2.1)  # the string course


SIDES = (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))   # a square's four sides, corner to corner


def merlons(x0, y0, x1, y1, z):
    """Battlements along a wall top from (x0, y0) to (x1, y1)."""
    n = max(2, round(math.hypot(x1 - x0, y1 - y0) / 2.6))
    a = math.atan2(y1 - y0, x1 - x0)
    for q in range(n):
        t = (q + 0.5) / n
        K.turned_box('stone', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 1.3, 0.8, z, z + 1.7, a)


for (ax, ay), (bx, by) in SIDES:
    merlons(TX + ax * (TW / 2 - 0.4), TY + ay * (TD / 2 - 0.4), TX + bx * (TW / 2 - 0.4), TY + by * (TD / 2 - 0.4), tz1)
UX, UY = TX + TW / 2 - 3.0, TY + TD / 2 - 3.0                      # the turret on its top
K.box('stone', UX - 2.8, UY - 2.8, UX + 2.8, UY + 2.8, tz1 - 0.5, tz1 + 5.0)
for (ax, ay), (bx, by) in SIDES:
    merlons(UX + ax * 2.4, UY + ay * 2.4, UX + bx * 2.4, UY + by * 2.4, tz1 + 5.0)
for u, z, w, h in ((-4.5, 8.0, 1.2, 2.6), (3.5, 8.0, 1.2, 2.6), (0.0, 15.0, 1.6, 3.2), (-5.5, 15.5, 0.7, 2.0), (5.5, 15.5, 0.7, 2.0)):
    K.opening('dark', TX + u, TY - TD / 2, H(TX, TY) + z, w, h, 0.0, -1.0, 'pointed', 0.4)
for v, z in ((-3.0, 11.0), (3.0, 11.0), (0.0, 17.0)):
    K.opening('dark', TX - TW / 2, TY + v, H(TX, TY) + z, 0.7, 2.0, -1.0, 0.0, 'pointed', 0.4)

WALLS = (((TX + 6.0, TY + 7.0), (122.0, 12.0), (142.0, 28.0), (160.0, 44.0)), ((TX - 6.0, TY + 7.0), (84.0, 20.0), (70.0, 34.0)))
for line in WALLS:
    for k in range(len(line) - 1):
        (x0, y0), (x1, y1) = line[k], line[k + 1]
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 7.0))
        for q in range(n):                                          # stepped down the slope, a length at a time
            ax, ay = x0 + (x1 - x0) * q / n, y0 + (y1 - y0) * q / n
            bx, by = x0 + (x1 - x0) * (q + 1) / n, y0 + (y1 - y0) * (q + 1) / n
            low = min(H(ax, ay), H(bx, by), H((ax + bx) / 2, (ay + by) / 2))
            top = max(H(ax, ay), H(bx, by)) + 7.0
            a, L = math.atan2(by - ay, bx - ax), math.hypot(bx - ax, by - ay)
            K.turned_box('stone', (ax + bx) / 2, (ay + by) / 2, L + 1.4, 2.6, low - 1.0, top, a)
            merlons(ax, ay, bx, by, top)
GX, GY = WALLS[0][3]                                               # a gate tower at the walls' foot
gz = H(GX, GY)
K.box('stone', GX - 4.5, GY - 4.5, GX + 4.5, GY + 4.5, gz - 1.5, gz + 12.0)
for (ax, ay), (bx, by) in SIDES:
    merlons(GX + ax * 4.1, GY + ay * 4.1, GX + bx * 4.1, GY + by * 4.1, gz + 12.0)
K.opening('dark', GX, GY - 4.5, gz, 3.0, 4.5, 0.0, -1.0, 'pointed', 0.4)

# ------------------------------------------------------------------ the town: the old town's houses on the slope, flats by the avenue
for bx, by, w, dp, floors, colour, tiled in BUILDINGS:
    corners = [(bx + sx * w / 2, by + sy * dp / 2) for sx in (-1, 1) for sy in (-1, 1)]
    z0 = min(H(x, y) for x, y in corners) - 0.5
    z1 = max(H(x, y) for x, y in corners) + 3.2 * floors
    K.box(colour, bx - w / 2, by - dp / 2, bx + w / 2, by + dp / 2, z0, z1)
    if tiled:
        K.relief('roof', bx, by, 1.0, 0.0, -w / 2 - 0.5, w / 2 + 0.5, [(-dp / 2 - 0.6, z1 - 0.2), (dp / 2 + 0.6, z1 - 0.2), (0.0, z1 + 0.25 * dp)])
    else:
        K.box('flat', bx - w / 2 + 0.4, by - dp / 2 + 0.4, bx + w / 2 - 0.4, by + dp / 2 - 0.4, z1, z1 + 0.05)
        for x0, y0, x1, y1 in ((-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1)):     # the parapet round its flat roof
            K.box(colour, bx + x0 * w / 2 - 0.2 * x0, by + y0 * dp / 2 - 0.2 * y0, bx + x1 * w / 2, by + y1 * dp / 2, z1, z1 + 1.0)
    zf = max(H(bx - w / 2, by - dp / 2), H(bx + w / 2, by - dp / 2)) + 0.6
    nw, nd = max(2, round(w / 3.6)), max(1, round(dp / 3.6))
    for f in range(floors):
        for q in range(nw):
            K.opening('glass', bx - w / 2 + w * (q + 0.5) / nw, by - dp / 2, zf + 3.2 * f + 0.9, 1.2, 1.7, 0.0, -1.0, 'rect', 0.2)
        for q in range(nd):
            K.opening('glass', bx - w / 2, by - dp / 2 + dp * (q + 0.5) / nd, zf + 3.2 * f + 0.9, 1.2, 1.7, -1.0, 0.0, 'rect', 0.2)

# ------------------------------------------------------------------ the runway's marks
for sgn in (-1.0, 1.0):
    yl = RUNWAY_Y + sgn * (RUNWAY_W / 2 - 1.2)
    K.clipped('mark', [(-260.0, yl - 0.45), (260.0, yl - 0.45), (260.0, yl + 0.45), (-260.0, yl + 0.45)], 2.0, 2.06)


def mark(x0, y0, x1, y1):
    """A painted mark on the runway, where it lies wholly on the tile."""
    if all(PL.r(x, y) < PL.reach - 3.0 for x in (x0, x1) for y in (y0, y1)):
        K.box('mark', x0, y0, x1, y1, 2.0, 2.06)


x = -240.0
while x < 240.0:
    mark(x, RUNWAY_Y - 0.45, x + 30.0, RUNWAY_Y + 0.45)
    x += 50.0
for sgn in (-1.0, 1.0):                                            # the touchdown zone's bars either side of the middle
    for x in (-60.0, -20.0):
        mark(x, RUNWAY_Y + sgn * 4.0, x + 22.0, RUNWAY_Y + sgn * 7.0)
    mark(AVENUE_X - 5.5, RUNWAY_Y + sgn * (RUNWAY_W / 2 + 10.0), AVENUE_X + 5.5, RUNWAY_Y + sgn * (RUNWAY_W / 2 + 10.6))   # the avenue's stop lines

# ------------------------------------------------------------------ the Barbary macaques: a troop at the summit, a few on the castle
apes = [(xc(yf(-100.0) + 36.0) + rng.uniform(-6.0, 6.0), yf(-100.0) + rng.uniform(32.0, 40.0)) for _ in range(6)]
apes.extend([(TX - TW / 2 - 2.0 - 1.5 * k, TY - TD / 2 - 3.0 + 1.2 * k) for k in range(3)])
for X, Y in apes:
    a, z = rng.uniform(0.0, 2 * math.pi), H(X, Y)
    K.blob('macaque', X, Y, z + 0.3, 0.33, 0.7)
    K.blob('macaque', X + 0.3 * math.cos(a), Y + 0.3 * math.sin(a), z + 0.62, 0.15)
K.people([(TX - 12.0, TY - 6.0, H(TX - 12.0, TY - 6.0)), (TX - 14.0, TY - 3.0, H(TX - 14.0, TY - 3.0)), (TX + 12.0, TY - 9.0, H(TX + 12.0, TY - 9.0)),
          (AVENUE_X + 3.0, -125.0, 2.0), (AVENUE_X - 3.5, -122.0, 2.0)], PL.people_scale(), seed=361225)

K.build({'water': M['grWater'], 'stone': M['grStone'], 'dark': M['grStoneDark'], 'roof': M['grRoof'], 'flat': M['grFlat'], 'glass': M['grGlass'],
         'mark': M['grMark'], 'macaque': M['grMacaque'], 'grCream': M['grCream'], 'grOchre': M['grOchre'],
         'grWhite': M['grWhite'], 'grYellow': M['grYellow'], 'grStucco': M['grStucco']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('rock-of-gibraltar')
