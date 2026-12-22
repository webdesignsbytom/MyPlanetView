# The Ferapontov Monastery in the Vologda region of Russia in the high-quality look (hq.py, parts.py), laid
# out in metres (the enclosure drawn closer in): the white monastery on its rise above Lake Borodaevskoe,
# whose cathedral holds Dionisy's frescoes of 1502. The Cathedral of the Nativity of the Virgin on its high
# basement: lime-washed walls divided by lesenes into three bays a side, narrow splayed windows, the
# arcature frieze under the eaves, the band of ochre ceramic balusters round its middle, the perspective
# portal up its stair, three apses with their own frieze and windows; keel-arched zakomaras capped in aspen
# shingle round the roof, a second tier of kokoshniks round the drum's pedestal, the tall drum with its
# lesenes, slit windows and arcature, the silvery shingled onion and its gilt cross. The little church of
# St Martinian beside it, the bell tower with its open belfry, shingled tent and onion, the Annunciation
# church with its refectory, the Holy Gates with their two gate churches and onions; the low white wall
# under its shingle coping with blind niches, its round corner towers under tents. Gravel paths, lawns,
# birches and spruces; outside the meadow running down to the lake, its sandy shore and reeds, a jetty
# and a rowing boat; people. The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P ferapontov.py -- ferapontov-1024.png 1024 ferapontov.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material
from parts import *

setup(base=False)
rng = random.Random(1490)
PL = Plan(0.036, origin=(0.0, 0.0))
S = PL.S


def node_of(mat, kind):
    return [x for x in mat.node_tree.nodes if x.bl_idname == kind][0]


def mottle(mat, colour, scale, lo=0.5, hi=0.68):
    """Flecks of a second colour (tufts, flowers, weathering) over a material's own."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 4.0
    l.new(node_of(mat, 'ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = lo
    ramp.color_ramp.elements[1].position = hi
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    bsdf = n['Principled BSDF']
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
M['fpWhite'] = cavity(mottle(material('fpWhite', '#f0ede4', 0.85, vary='#e5e1d5', vary_scale=40, bump=0.12, bump_scale=300), '#dcd5c3', 18, 0.58, 0.75), 0.02, 0.5)
M['fpTrim'] = cavity(material('fpTrim', '#f8f6f1', 0.75, vary='#efece4', vary_scale=40, bump=0.08, bump_scale=300), 0.02, 0.5)
M['fpRecess'] = material('fpRecess', '#d6cfbf', 0.9, vary='#cbc4b3', vary_scale=40, bump=0.1, bump_scale=300)
M['fpStone'] = cavity(ashlar('fpStone', '#b8b2a5', '#8e887b', '#c3bdb0', 0.95, 0.45, S), 0.02, 0.5)
M['fpShingle'] = cavity(banded(material('fpShingle', '#8a8981', 0.8, vary='#9d9b91', vary_scale=30, bump=0.3, bump_scale=300), 'Z', 0.314 / (0.3 * S), strength=0.45), 0.02, 0.45)
M['fpCeramic'] = cavity(material('fpCeramic', '#c99b5e', 0.6, vary='#b98b52', vary_scale=40, bump=0.2, bump_scale=200), 0.02, 0.5)
M['fpGlass'] = material('fpGlass', '#39424a', 0.35, vary='#46505a', vary_scale=8)
M['fpDoor'] = material('fpDoor', '#4e3b2b', 0.7, vary='#42321f', vary_scale=40, bump=0.2, bump_scale=200)
M['fpBronze'] = material('fpBronze', '#7a5a2e', 0.4, metallic=0.7)
M['fpWood'] = cavity(wood_material('fpWood', '#8d7a62', '#6c5c48'), 0.02, 0.5)
M['fpLawn'] = mottle(mottle(material('fpLawn', '#649a43', 0.92, vary='#558a3a', vary_scale=60, bump=0.6, bump_scale=800), '#83b257', 300, 0.52, 0.66), '#4b7633', 120, 0.6, 0.72)
M['fpMeadow'] = mottle(mottle(mottle(mottle(material('fpMeadow', '#6f9b45', 0.93, vary='#5f8a3b', vary_scale=60, bump=0.7, bump_scale=800),
                                            '#93b45c', 220, 0.52, 0.66), '#4f7534', 90, 0.6, 0.72), '#e3cf55', 900, 0.66, 0.7), '#f1f0ea', 1300, 0.68, 0.71)
M['fpGravel'] = mottle(material('fpGravel', '#cfc6b1', 0.95, vary='#beb49d', vary_scale=150, bump=0.5, bump_scale=900), '#aba18a', 420, 0.55, 0.7)
M['fpDirt'] = mottle(material('fpDirt', '#9c8a6c', 0.95, vary='#8b7a5d', vary_scale=150, bump=0.6, bump_scale=900), '#7d6d52', 380, 0.55, 0.7)
M['fpSand'] = mottle(material('fpSand', '#d2c39d', 0.95, vary='#c5b58e', vary_scale=150, bump=0.5, bump_scale=900), '#b9a983', 500, 0.55, 0.7)
M['fpWater'] = material('fpWater', '#4b86a6', 0.06, vary='#5793b2', vary_scale=8, bump=0.06, bump_scale=60, coat=0.6)
M['fpBark'] = mottle(material('fpBark', '#ece8de', 0.8, vary='#dcd7cb', vary_scale=60), '#3c3a36', 140, 0.67, 0.71)
M['fpBirch'] = material('fpBirch', '#7ea64a', 0.85, vary='#6f9741', vary_scale=40, bump=0.4, bump_scale=400)
M['fpBirchLight'] = material('fpBirchLight', '#9ebd5c', 0.85, vary='#8fae52', vary_scale=40, bump=0.4, bump_scale=400)
M['fpSpruce'] = material('fpSpruce', '#24452c', 0.85, vary='#1d3a24', vary_scale=60, bump=0.55, bump_scale=700)
M['fpSpruceLight'] = material('fpSpruceLight', '#335c38', 0.85, vary='#2a4f2f', vary_scale=60, bump=0.55, bump_scale=700)
M['fpReed'] = material('fpReed', '#9fa166', 0.85, vary='#8b8e58', vary_scale=60)
M['trunk'] = material('fpTrunk', '#4f3e30', 0.9, vary='#433427', vary_scale=60, bump=0.4, bump_scale=500)

# ------------------------------------------------------------------ the ground: lawns in the enclosure, the meadow, paths, the shore and the lake
WX0, WX1, WY0, WY1 = -27.0, 26.0, -22.0, 24.0          # the enclosure wall's middle line
GX0, GX1, GY0, GY1 = 4.0, 16.0, -23.6, -19.4            # the Holy Gates' block
WL = -1.4                                               # the lake's water


def shore(X):
    return -29.5 + 1.0 * math.sin(0.15 * X) + 0.4 * math.sin(0.4 * X + 1.0)


def seg_dist(X, Y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - t * dx, Y - ay - t * dy))
    return best


PATHS = [([(8.0, GY1), (6.5, -14.0), (-1.0, -10.0), (-3.5, -7.6)], 1.3),
         ([(6.5, -14.0), (12.0, -8.0), (14.5, -6.0), (16.4, -6.0)], 1.1),
         ([(12.0, -8.0), (14.0, 2.0), (16.6, 7.6)], 1.0),
         ([(-1.0, -10.0), (-14.0, -8.0), (-19.5, 4.6)], 1.0)]
ROAD = ([(8.0, GY0), (9.0, -26.0), (11.6, -28.8)], 1.6)


def height(X, Y):
    s = shore(X)
    if Y < s:
        return WL
    t = min(1.0, (Y - s) / 4.0)
    return WL + 0.25 + (-0.25 - WL) * (3 * t * t - 2 * t ** 3)


LAWN, MEADOW, GRAVEL, DIRT, SAND, WATER = range(6)


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    s = shore(X)
    if Y < s - 0.05:
        return WATER
    if Y < s + 0.9:
        return SAND
    if seg_dist(X, Y, ROAD[0]) < ROAD[1]:
        return DIRT
    if any(seg_dist(X, Y, pts) < hw for pts, hw in PATHS):
        return GRAVEL
    if WX0 < X < WX1 and WY0 < Y < WY1:
        return LAWN
    return MEADOW


land = ground_tile(lambda x, y: height(x / S, y / S) * S, [M['fpLawn'], M['fpMeadow'], M['fpGravel'], M['fpDirt'], M['fpSand'], M['fpWater']],
                   pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def keel(w, h, steps=7):
    """A keel arch's outline as (u, z) points from z 0: straight sides, then quarter circles turning up
    into a pointed tip h high."""
    r = w / 2
    spring = h - r * 1.25
    arc = [(-r * math.cos(a), spring + r * math.sin(a)) for a in [math.radians(75) * k / steps for k in range(steps + 1)]]
    return [(-r, 0.0)] + arc + [(0.0, h)] + [(-u, z) for u, z in reversed(arc)] + [(r, 0.0)]


def keel_band(wo, ho, wi, hi):
    """The band between two keel arches, open at the foot."""
    return keel(wo, ho) + list(reversed(keel(wi, hi)))


def kokoshnik(x, y, nx, ny, z, w, h, depth=2.0, niche=True):
    """A keel-arched gable (a zakomara, a kokoshnik) standing on a wall at z, running `depth` back into the
    roof, its edge capped in shingle; a keel-headed niche in it."""
    K.relief('white', x, y, nx, ny, -depth, 0.05, [(u, z + v) for u, v in keel(w, h)])
    K.relief('shingle', x, y, nx, ny, -depth - 0.2, 0.38, [(u, z + v) for u, v in keel_band(w + 0.4, h + 0.32, w - 0.1, h - 0.08)])
    if niche:
        K.relief('recess', x, y, nx, ny, -0.1, 0.09, [(u, z + 0.45 + v) for u, v in keel(w * 0.34, h * 0.55)])


def valleys(ax, ay, bx, by, z, depth, h=1.3):
    """The roof's shingle between the feet of a row of kokoshniks along the wall from (ax, ay) to (bx, by),
    its outward normal to the right, so no deep dark slot shows between them; the east and west walls'
    a few centimetres higher, so two walls' pieces never share a top where they meet at a corner."""
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    top = z + h + 0.04 * round(abs(nx))
    K.relief('shingle', (ax + bx) / 2, (ay + by) / 2, nx, ny, -depth + 0.2, -0.25, [(-length / 2, z), (length / 2, z), (length / 2, top), (-length / 2, top)])


def onion(name, mat, x, y, z0, r, h):
    """An onion dome on its neck at (x, y, z0), its gilt cross over it."""
    lathe(name, mat, [(rr * S, zz * S) for rr, zz in ((r * 0.8, 0.0), (r * 1.06, h * 0.2), (r * 1.0, h * 0.4), (r * 0.58, h * 0.68),
                                                      (r * 0.2, h * 0.88), (r * 0.06, h))], PL.p(x, y, z0), segs=32, smooth=True)
    lathe(name + 'Neck', M['fpWhite'], [(r * 0.84 * S, 0.0), (r * 0.84 * S, 0.25 * S), (0.0, 0.25 * S)], PL.p(x, y, z0 - 0.2), segs=32)
    c = h * 0.45
    bar(name + 'Cross', M['gold'], PL.p(x, y, z0 + h - 0.2), PL.p(x, y, z0 + h + c * 1.4), 0.07 * c * S)
    bar(name + 'CrossArm', M['gold'], PL.p(x - c * 0.32, y, z0 + h + c * 0.95), PL.p(x + c * 0.32, y, z0 + h + c * 0.95), 0.06 * c * S)
    bar(name + 'CrossTop', M['gold'], PL.p(x - c * 0.14, y, z0 + h + c * 1.22), PL.p(x + c * 0.14, y, z0 + h + c * 1.22), 0.05 * c * S)
    bar(name + 'CrossFoot', M['gold'], PL.p(x - c * 0.2, y, z0 + h + c * 0.38), PL.p(x + c * 0.2, y, z0 + h + c * 0.55), 0.05 * c * S)


def drum(name, x, y, z0, z1, r, windows=8, arcature=True):
    """A drum: lesenes, slit windows between them, an arcature frieze and a cornice."""
    lathe(name, M['fpWhite'], [(r * S, 0.0), (r * S, (z1 - z0) * S), (0.0, (z1 - z0) * S)], PL.p(x, y, z0), segs=32)
    for k in range(windows):
        a = 2 * math.pi * k / windows
        c, s_ = math.cos(a), math.sin(a)
        K.relief('white', x + r * c, y + r * s_, c, s_, -0.15, 0.16, [(-0.18 * r, z0), (0.18 * r, z0), (0.18 * r, z1 - 0.4), (-0.18 * r, z1 - 0.4)])
        a2 = a + math.pi / windows
        c, s_ = math.cos(a2), math.sin(a2)
        K.window(x + r * c, y + r * s_, z0 + (z1 - z0) * 0.3, 0.2 * r, (z1 - z0) * 0.34, c, s_, shape='round', frame='trim', glass='glass', sill=False,
                 bars=False, depth=0.4)
    if arcature:
        n = windows * 2
        w = 2 * math.pi * r / n
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            c, s_ = math.cos(a), math.sin(a)
            K.relief('trim', x + r * c, y + r * s_, c, s_, -0.1, 0.2, [(u, z1 - 1.25 + v) for u, v in Kit.arch_band(w, 0.7, w - 0.22, 0.58, 'round')])
    lathe(name + 'Cornice', M['fpTrim'], [((r + 0.18) * S, 0.0), ((r + 0.18) * S, 0.25 * S), ((r + 0.38) * S, 0.25 * S), ((r + 0.38) * S, 0.5 * S), (0.0, 0.5 * S)],
          PL.p(x, y, z1 - 0.45), segs=32)


def facade(x0, y0, x1, y1, z0, z1, bays, lesene=0.8):
    """A wall's lesenes (bays + 1) and its arcature frieze under the eaves, the line from (x0, y0) to (x1, y1)
    with the wall's outward normal to its right."""
    K.pilasters(x0, y0, x1, y1, bays, z0, z1 - 0.6, w=lesene, out=0.22, role='white', capitals=False)
    K.arch_frieze(x0, y0, x1, y1, z1 - 0.65, max(4, round(math.hypot(x1 - x0, y1 - y0) / 1.1)), 0.6, 'trim', 'recess')


def plain_church(name, cx, cy, hw, h, dome_r, apse=True, gables=1, door=(0.0, -1.0)):
    """A small church: plinth, lesenes, windows, its door, keel gables round a pyramid roof, a drum and its onion."""
    x0, y0, x1, y1 = cx - hw, cy - hw, cx + hw, cy + hw
    out = rect(x0, y0, x1, y1)
    K.box('white', x0, y0, x1, y1, -0.2, h)
    K.plinth('stone', out, h=0.9, out=0.2)
    K.cornice('trim', out, h, out=0.3, h=0.5)
    for (ax, ay), (bx, by) in zip(out, out[1:] + out[:1]):
        facade(ax, ay, bx, by, 1.1, h, gables, lesene=0.55)
        length = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / length, -(bx - ax) / length
        for k in range(gables):
            t = (k + 0.5) / gables
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            kokoshnik(px, py, nx, ny, h - 0.05, length / gables - 0.4, (length / gables) * 0.62, depth=1.2)
            K.window(px, py, h * 0.42, 0.55, 1.4, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.4)
    K.hip('shingle', x0, y0, x1, y1, h - 0.05, hw * 0.9, over=0.25)
    if apse:
        K.apse(x0, cy, hw * 0.55, h * 0.7, 1.2, 180, wall='white', roof='shingle', trim='trim', recess='recess', bays=2, windows=(0,), plinth=0.9)
    dx, dy = door
    K.portal(cx + dx * hw, cy + dy * hw, 0.0, 1.1, 2.2, dx, dy, orders=2, shape='round', frame='trim', inner='recess', door='door', step=0.3)
    zd = h + hw * 0.9 - 0.6
    zt = zd + 2.0 + dome_r * 1.4
    drum(name + 'Drum', cx, cy, zd, zt, dome_r * 0.75, windows=6, arcature=False)
    onion(name + 'Dome', M['fpShingle'], cx, cy, zt + 0.05, dome_r, dome_r * 2.4)


# ------------------------------------------------------------------ the Cathedral of the Nativity of the Virgin
CX0, CX1, CY0, CY1, CH = -11.0, 4.0, -4.0, 11.0, 11.0
CCX, CCY = (CX0 + CX1) / 2, (CY0 + CY1) / 2
BODY = rect(CX0, CY0, CX1, CY1)
K.box('white', CX0, CY0, CX1, CY1, -0.2, CH)
K.band('stone', BODY, -0.2, 1.8, 0.35)
K.band('stone', BODY, 1.79, 2.0, 0.18)
K.string_course('trim', BODY, 7.15, out=0.38, h=0.22)
K.string_course('trim', BODY, 8.2, out=0.38, h=0.22)
for (ax, ay), (bx, by) in zip(BODY, BODY[1:] + BODY[:1]):
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    facade(ax, ay, bx, by, 2.0, CH, 3)
    n = int(length / 0.42)
    for k in range(n):                                                          # the ceramic belt: balusters, and square tiles over them
        t = (k + 0.5) / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        K.relief('ceramic', px, py, nx, ny, -0.1, 0.3, [(-0.1, 7.3), (0.1, 7.3), (0.13, 7.55), (0.08, 7.85), (0.1, 8.05), (-0.1, 8.05), (-0.08, 7.85), (-0.13, 7.55)])
        if k % 2 == 0:
            K.relief('ceramic', px, py, nx, ny, -0.1, 0.24, [(-0.3, 8.42), (0.3, 8.42), (0.3, 9.0), (-0.3, 9.0)])
    for k in range(3):
        t = (k + 0.5) / 3
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        kokoshnik(px, py, nx, ny, CH - 0.1, length / 3 - 0.45, 3.9, depth=2.2)
        if nx > -0.5:                                                           # the apses cover the east wall's windows
            K.window(px, py, 9.3, 0.75, 1.6, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.5)
            if not (ny < -0.5 and k == 1):
                K.window(px, py, 3.7, 0.7, 1.7, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.5)
    valleys(ax, ay, bx, by, CH - 0.1, 2.2)
K.cornice('trim', BODY, CH, out=0.35, h=0.55)
K.hip('shingle', CX0, CY0, CX1, CY1, CH - 0.05, 5.2, over=0.3)
# the north portal up its stair, the stair's cheeks
K.portal(CCX, CY0, 2.0, 1.8, 3.3, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='recess', door='door', step=0.4)
K.relief('trim', CCX, CY0, 0.0, -1.0, -0.2, 1.45, [(u, 2.0 + v) for u, v in keel_band(5.2, 5.9, 4.4, 5.3)])
for k in range(7):
    K.box('stone', CCX - 1.6, CY0 - 0.5 * (7 - k) - 0.3, CCX + 1.6, CY0, -0.2, 0.29 * (k + 1))
for s in (-1, 1):
    K.box('white', CCX + s * 1.6, CY0 - 3.9, CCX + s * 2.1, CY0, -0.2, 2.5)
    K.box('stone', CCX + s * 1.6 - 0.05, CY0 - 3.95, CCX + s * 2.1 + 0.05, CY0 - 0.02, 2.49, 2.65)
# the three apses to the east
for cy, r, h in ((CCY, 2.9, 8.6), (CCY - 4.3, 2.0, 7.4), (CCY + 4.3, 2.0, 7.4)):
    K.apse(CX0, cy, r, h, 1.9, 180, wall='white', roof='shingle', trim='trim', recess='recess', bays=3, windows=(0,), frieze=2, plinth=1.8)
    K.relief('ceramic', CX0 - r, cy, -1.0, 0.0, -0.1, 0.25, [(-0.5, 5.6), (0.5, 5.6), (0.5, 6.1), (-0.5, 6.1)])
# the pedestal with its kokoshniks, the drum, the onion
PW = 4.2
PO = rect(CCX - PW, CCY - PW, CCX + PW, CCY + PW)
K.box('white', CCX - PW, CCY - PW, CCX + PW, CCY + PW, 12.6, 16.6)
K.cornice('trim', PO, 16.6, out=0.3, h=0.45)
for (ax, ay), (bx, by) in zip(PO, PO[1:] + PO[:1]):
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    for t in (0.25, 0.75):
        kokoshnik(ax + (bx - ax) * t, ay + (by - ay) * t, nx, ny, 16.5, 3.7, 2.9, depth=1.6)
    valleys(ax, ay, bx, by, 16.5, 1.6, h=1.0)
K.hip('shingle', CCX - PW, CCY - PW, CCX + PW, CCY + PW, 16.55, 2.2, over=0.15)
drum('mainDrum', CCX, CCY, 17.4, 25.4, 2.5)
onion('mainDome', M['fpShingle'], CCX, CCY, 25.5, 2.9, 6.8)

# ------------------------------------------------------------------ St Martinian's church, the bell tower, the Annunciation church and refectory
plain_church('martinian', -19.5, 8.0, 2.6, 6.4, 1.1)
BX, BY, BW = 17.0, 11.0, 2.8
BO = rect(BX - BW, BY - BW, BX + BW, BY + BW)
K.box('white', BX - BW, BY - BW, BX + BW, BY + BW, -0.2, 9.6)
K.plinth('stone', BO, h=1.0, out=0.25)
K.string_course('trim', BO, 4.8, out=0.3, h=0.3)
K.cornice('trim', BO, 9.6, out=0.4, h=0.6)
for (ax, ay), (bx, by) in zip(BO, BO[1:] + BO[:1]):
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    mx, my = (ax + bx) / 2, (ay + by) / 2
    facade(ax, ay, bx, by, 1.2, 9.6, 2, lesene=0.6)
    K.window(mx, my, 6.3, 0.7, 1.5, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.45)
    fx, fy = BX + nx * (BW - 0.5), BY + ny * (BW - 0.5)
    K.opening('trim', fx, fy, 10.4, 2.7, 3.3, nx, ny, 'round', 0.3)
    K.opening('shadow', fx, fy, 10.6, 2.1, 2.9, nx, ny, 'round', 0.42)
    K.blob('bronze', BX + nx * 1.2, BY + ny * 1.2, 11.6, 0.55, 1.2)
K.box('white', BX - BW + 0.5, BY - BW + 0.5, BX + BW - 0.5, BY + BW - 0.5, 9.5, 14.4)
K.cornice('trim', rect(BX - BW + 0.5, BY - BW + 0.5, BX + BW - 0.5, BY + BW - 0.5), 14.4, out=0.45, h=0.6)
lathe('bellTent', M['fpShingle'], [(3.0 * S, 0.0), (2.75 * S, 0.6 * S), (0.55 * S, 8.2 * S), (0.0, 8.2 * S)], PL.p(BX, BY, 14.35), segs=8)
for k in range(4):                                                              # lucarnes on the tent
    a = math.pi / 8 + k * math.pi / 2
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('white', BX + 1.8 * c, BY + 1.8 * s_, 0.9, 0.7, 16.6, 17.8, a + math.pi / 2)
    K.relief('shingle', BX + 2.05 * c, BY + 2.05 * s_, c, s_, -0.6, 0.15, [(u, 17.7 + v) for u, v in keel_band(1.2, 1.0, 0.8, 0.75)])
    K.opening('shadow', BX + 2.05 * c, BY + 2.05 * s_, 16.85, 0.42, 0.75, c, s_, 'round', 0.2)
lathe('bellNeck', M['fpWhite'], [(0.5 * S, 0.0), (0.5 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(BX, BY, 22.4), segs=16)
onion('bellDome', M['fpShingle'], BX, BY, 23.5, 0.95, 2.4)
# the Annunciation church and its refectory
plain_church('annunciation', 19.5, -6.0, 2.5, 7.6, 1.0, apse=False, door=(-1.0, 0.0))
RO = rect(17.4, -3.5, 23.0, 5.0)
K.box('white', 17.4, -3.5, 23.0, 5.0, -0.2, 5.2)
K.plinth('stone', RO, h=0.9, out=0.2)
K.cornice('trim', RO, 5.2, out=0.3, h=0.5)
K.hip('shingle', 17.4, -3.5, 23.0, 5.0, 5.15, 2.4, over=0.3)
for y in (-1.6, 0.9, 3.3):
    K.window(17.4, y, 2.2, 0.8, 1.4, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.4)
K.arch_frieze(17.4, 5.0, 17.4, -3.5, 4.55, 8, 0.55, 'trim', 'recess')

# ------------------------------------------------------------------ the Holy Gates and their two gate churches
GO = rect(GX0, GY0, GX1, GY1)
K.box('white', GX0, GY0, GX1, GY1, -0.2, 7.6)
K.plinth('stone', GO, h=0.7, out=0.2)
K.string_course('trim', GO, 4.9, out=0.3, h=0.3)
K.cornice('trim', GO, 7.6, out=0.35, h=0.55)
for y, ny in ((GY0, -1.0), (GY1, 1.0)):
    K.opening('shadow', 8.0, y, 0.0, 3.4, 4.3, 0.0, ny, 'round', 0.7)
    K.relief('trim', 8.0, y, 0.0, ny, -0.2, 0.45, [(u, v) for u, v in keel_band(4.6, 5.5, 3.4, 4.3)])
    K.opening('shadow', 13.0, y, 0.0, 1.9, 3.0, 0.0, ny, 'round', 0.7)
    K.relief('trim', 13.0, y, 0.0, ny, -0.2, 0.4, [(u, v) for u, v in keel_band(2.8, 3.9, 1.9, 3.0)])
    for x in (6.0, 10.0, 14.0):
        K.window(x, y, 5.5, 0.7, 1.3, 0.0, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.45)
facade(GX0, GY0, GX1, GY0, 0.8, 7.6, 4, lesene=0.6)
for x in (5.5, 10.0, 14.5):
    kokoshnik(x, GY0, 0.0, -1.0, 7.5, 4.0, 2.9, depth=1.6)
valleys(GX0, GY0, GX1, GY0, 7.5, 1.6, h=1.0)
kokoshnik(GX0, (GY0 + GY1) / 2, -1.0, 0.0, 7.5, 3.6, 2.6, depth=1.4)
K.hip('shingle', GX0, GY0, GX1, GY1, 7.55, 2.6, over=0.3)
for x in (7.0, 13.0):
    drum(f'gateDrum{x:.0f}', x, (GY0 + GY1) / 2, 9.4, 12.2, 0.95, windows=6, arcature=False)
    onion(f'gateDome{x:.0f}', M['fpShingle'], x, (GY0 + GY1) / 2, 12.25, 1.25, 3.0)

# ------------------------------------------------------------------ the enclosure wall, its coping and niches, its corner towers
WALLS = [((WX0, WY0), (GX0, WY0)), ((GX1, WY0), (WX1, WY0)), ((WX1, WY0), (WX1, WY1)), ((WX1, WY1), (WX0, WY1)), ((WX0, WY1), (WX0, WY0))]
for (ax, ay), (bx, by) in WALLS:
    length = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / length, (by - ay) / length
    nx, ny = uy, -ux                                                            # outward
    K.box('white', min(ax, bx) - 0.5 * abs(nx), min(ay, by) - 0.5 * abs(ny), max(ax, bx) + 0.5 * abs(nx), max(ay, by) + 0.5 * abs(ny), -0.2, 3.4)
    if abs(ux) > 0.5:
        K.prism_x('shingle', min(ax, bx), max(ax, bx), [(ay - 0.78, 3.32), (ay + 0.78, 3.32), (ay, 4.15)])
    else:
        K.prism_y('shingle', min(ay, by), max(ay, by), [(ax - 0.78, 3.32), (ax + 0.78, 3.32), (ax, 4.15)])
    n = int(length / 3.2)
    for k in range(n):
        t = (k + 0.5) / n
        px, py = ax + (bx - ax) * t + nx * 0.5, ay + (by - ay) * t + ny * 0.5
        if math.hypot(px - WX0, py - WY0) > 3.5 and math.hypot(px - WX1, py - WY0) > 3.5 and math.hypot(px - WX0, py - WY1) > 3.5 and math.hypot(px - WX1, py - WY1) > 3.5:
            K.opening('recess', px, py, 0.7, 1.7, 1.9, nx, ny, 'round', 0.14)
for k, (x, y) in enumerate(((WX0, WY0), (WX1, WY0), (WX1, WY1), (WX0, WY1))):
    lathe(f'cornerTower{k}', M['fpWhite'], [(2.3 * S, 0.0), (2.3 * S, 6.4 * S), (0.0, 6.4 * S)], PL.p(x, y, -0.2), segs=24)
    lathe(f'cornerPlinth{k}', M['fpStone'], [(2.5 * S, 0.0), (2.5 * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(x, y, -0.2), segs=24)
    lathe(f'cornerCornice{k}', M['fpTrim'], [(2.45 * S, 0.0), (2.45 * S, 0.3 * S), (2.65 * S, 0.3 * S), (2.65 * S, 0.55 * S), (0.0, 0.55 * S)], PL.p(x, y, 5.9), segs=24)
    lathe(f'cornerTent{k}', M['fpShingle'], [(2.95 * S, 0.0), (2.7 * S, 0.4 * S), (0.2 * S, 4.6 * S), (0.0, 4.6 * S)], PL.p(x, y, 6.4), segs=8)
    lathe(f'cornerKnop{k}', M['fpShingle'], [(0.0, 0.0), (0.35 * S, 0.2 * S), (0.3 * S, 0.55 * S), (0.0, 0.8 * S)], PL.p(x, y, 10.9), segs=12, smooth=True)
    for j in range(5):
        a = math.atan2(y, x) + (j - 2) * 0.55
        K.opening('shadow', x + 2.3 * math.cos(a), y + 2.3 * math.sin(a), 3.4, 0.3, 0.9, math.cos(a), math.sin(a), 'round', 0.3)
        K.relief('trim', x + 2.3 * math.cos(a), y + 2.3 * math.sin(a), math.cos(a), math.sin(a), -0.1, 0.12,
                 [(-0.28, 3.25), (0.28, 3.25), (0.28, 4.55), (0.0, 4.75), (-0.28, 4.55)])

# ------------------------------------------------------------------ the jetty and the boat, reeds on the shore
JX, JY0, JY1 = 12.2, -28.6, -35.0
for k in range(int((JY0 - JY1) / 0.45)):
    y = JY0 - k * 0.45
    K.box('wood', JX - 1.0, y - 0.4, JX + 1.0, y, WL + 0.45, WL + 0.6)
for y in (JY0 - 0.5, (JY0 + JY1) / 2, JY1 + 0.3):
    for s in (-1, 1):
        K.box('wood', JX + s * 0.95 - 0.12, y - 0.12, JX + s * 0.95 + 0.12, y + 0.12, WL - 0.6, WL + 1.3)
for s in (-1, 1):
    K.box('wood', JX + s * 0.95 - 0.06, JY1 + 0.2, JX + s * 0.95 + 0.06, JY0 - 0.4, WL + 1.15, WL + 1.28)
K.turned_box('wood', 15.0, -32.8, 3.8, 1.3, WL - 0.15, WL + 0.4, math.radians(80))
K.turned_box('shadow', 15.0, -32.8, 3.2, 0.9, WL + 0.12, WL + 0.42, math.radians(80))
for d in (-0.8, 0.5):
    K.turned_box('wood', 15.0 + d * math.cos(math.radians(80)), -32.8 + d * math.sin(math.radians(80)), 0.25, 1.05, WL + 0.3, WL + 0.45, math.radians(80))
REEDS = []
for _ in range(110):
    X = rng.uniform(-34.0, 30.0)
    if abs(X - JX) < 4.5 or abs(X - 15.0) < 3.0:
        continue
    Y = shore(X) - rng.uniform(0.1, 1.4)
    if PL.r(X, Y) > PL.reach - 1.5:
        continue
    for _ in range(rng.randint(4, 9)):
        x, y = X + rng.uniform(-0.6, 0.6), Y + rng.uniform(-0.35, 0.35)
        hh = rng.uniform(0.9, 1.6)
        REEDS.append((PL.p(x, y, WL + hh * 0.45), 0.09 * S, hh * 5.5))
blob_cloud('reeds', M['fpReed'], REEDS, subdivisions=1)

# ------------------------------------------------------------------ birches and spruces, people


def birch(name, x, y, h, r, seed):
    """A birch: one or two pale trunks with dark marks, a light hanging crown of leaf clusters in two greens."""
    lr = random.Random(seed)
    z0 = height(x, y) - 0.2
    groups = ([], [])
    for k in range(lr.randint(1, 2)):
        a = lr.uniform(0, 2 * math.pi)
        tx, ty = x + 0.25 * r * math.cos(a), y + 0.25 * r * math.sin(a)
        tube(f'{name}Stem{k}', M['fpBark'], [PL.p(x, y, z0), PL.p((x + tx) / 2, (y + ty) / 2, z0 + h * 0.45), PL.p(tx, ty, z0 + h * 0.85)], h * 0.018 * S, 1)
        for j in range(11):
            b, e = lr.uniform(0, 2 * math.pi), r * lr.uniform(0.1, 0.6)
            zz = z0 + h * lr.uniform(0.45, 0.95)
            groups[j % 2].append((PL.p(tx + e * math.cos(b), ty + e * math.sin(b), zz), r * lr.uniform(0.3, 0.42) * S, 1.25))
    blob_cloud(name + 'Leaves', M['fpBirch'], groups[0], subdivisions=2)
    blob_cloud(name + 'LeavesLight', M['fpBirchLight'], groups[1], subdivisions=2)


def spruce(name, x, y, h, r, seed):
    """A spruce: its trunk, then nine tiers of drooping boughs narrowing to the tip, ragged hems, two greens."""
    lr = random.Random(seed)
    z0 = height(x, y)
    cylinder(name + 'Trunk', M['trunk'], r * 0.11 * S, h * 0.5 * S, PL.p(x, y, z0 - 0.2), segs=8, r2=r * 0.04 * S)
    for k in range(9):
        t = k / 9
        zb = z0 + h * (0.12 + 0.8 * t)
        rr = r * (1 - t) ** 0.9 * lr.uniform(0.92, 1.05) + 0.2
        th = h * 0.2 * (1 - 0.45 * t)
        bm = K.bm('spruce' if (k + seed) % 3 else 'spruceLight')
        n = 16
        ph = lr.uniform(0, 2 * math.pi)
        hem = []
        for j in range(n):
            a = ph + 2 * math.pi * j / n + lr.uniform(-0.06, 0.06)
            tip = j % 2 == 0
            rj = rr * (1.0 if tip else 0.74) * lr.uniform(0.9, 1.08)
            zj = zb - (0.16 * th if tip else -0.06 * th)
            hem.append(bm.verts.new(PL.p(x + rj * math.cos(a), y + rj * math.sin(a), zj)))
        apex = bm.verts.new(PL.p(x, y, zb + th))
        under = bm.verts.new(PL.p(x, y, zb + th * 0.25))
        for j in range(n):
            bm.faces.new((apex, hem[j], hem[(j + 1) % n]))
            bm.faces.new((under, hem[(j + 1) % n], hem[j]))


for k, (x, y, h) in enumerate(((-31.5, -14.0, 12.0), (-32.0, -3.0, 13.0), (-31.0, 8.0, 12.0), (-30.0, 18.0, 13.0), (-18.0, 28.5, 12.0), (-6.0, 29.5, 13.0),
                               (6.0, 29.0, 12.0), (17.0, 28.5, 13.0), (30.5, 16.0, 12.0), (31.0, 4.0, 13.0), (30.0, -10.0, 12.0), (-24.0, -26.0, 11.0),
                               (24.0, -26.5, 11.0), (-12.0, 16.5, 10.0), (6.5, 16.0, 10.0), (-20.5, -12.0, 9.0), (-1.0, -17.5, 9.0))):
    if PL.r(x, y) + 3.0 < PL.reach - 0.3:
        birch(f'birch{k}', x, y, h, 2.6, 40 + k)
for k, (x, y, h) in enumerate(((-23.0, 29.5, 14.0), (26.5, 24.0, 13.0), (-33.5, 11.0, 12.0), (28.0, 27.5, 11.0))):
    if PL.r(x, y) + 2.6 < PL.reach - 0.3:
        spruce(f'spruce{k}', x, y, h, 2.3, 90 + k)
K.people([(x, y, height(x, y)) for x, y in ((7.2, -16.5), (5.0, -13.0), (2.0, -11.6), (-2.0, -9.4), (-4.4, -8.6), (11.0, -9.5), (14.6, 0.0), (-9.0, -9.0),
                                            (-15.0, -6.0), (8.6, -25.5), (10.5, -27.6), (-6.0, -27.2), (-14.0, -26.9))] + [(JX + 0.3, -33.0, WL + 0.6)],
         PL.people_scale(), seed=1490)

K.build({'white': M['fpWhite'], 'trim': M['fpTrim'], 'recess': M['fpRecess'], 'stone': M['fpStone'], 'shingle': M['fpShingle'], 'ceramic': M['fpCeramic'],
         'glass': M['fpGlass'], 'door': M['fpDoor'], 'dark': M['shadow'], 'shadow': M['shadow'], 'bronze': M['fpBronze'], 'wood': M['fpWood'],
         'spruce': M['fpSpruce'], 'spruceLight': M['fpSpruceLight']})
render('ferapontov')
