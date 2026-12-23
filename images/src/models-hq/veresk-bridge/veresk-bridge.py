# The Veresk Bridge on the Trans-Iranian Railway in the high-quality look (hq.py, parts.py), laid out in
# metres, drawn much smaller than it is. Its great stone arch, nearly as tall as it is wide, leaping
# across the gorge from the cliffs' feet, the ring of dressed voussoirs with its keystone, open arches in
# each spandrel standing on the arch's back and taller ones standing on the rock ledges beyond, the
# cornice, the parapets with their end posts, and the single line on its ballast running across the
# plateaus into a stone tunnel portal at each end, set in a low flat-topped rock step. A little steam
# train crossing: a tank engine with its boiler, brass dome and bands, chimney, side tanks, cab and
# coupled wheels, and two green and cream carriages. The gorge between two flat-topped plateaus, their
# cliffs falling in tiers of banded rock with ledges to the green floor where the stream winds; scrub,
# junipers and boulders on the tops and ledges; a few walkers.
# The ground is one piece with the base (ground_tile); the plateaus run out to the rim, cut straight
# with their rock bands down the side.
# Run: blender -b --factory-startup -P veresk-bridge.py -- veresk-bridge-1024.png 1024 veresk-bridge.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(0.0, 0.0))
S = PL.S
M['vrStone'] = cavity(ashlar('vrStone', '#cfc3aa', '#e9e2d3', '#c2b597', 1.8, 0.8, S), 0.03, 0.5)
M['vrRing'] = cavity(material('vrRing', '#ddd2bb', 0.8, vary='#d2c6ab', vary_scale=14, bump=0.2, bump_scale=200), 0.03, 0.45)
M['vrDry'] = material('vrDry', '#c8b68e', 0.95, vary='#b8a57c', vary_scale=30, bump=0.5, bump_scale=400)
M['vrScrub'] = material('vrScrub', '#a5a36c', 0.95, vary='#959460', vary_scale=30, bump=0.5, bump_scale=400)
M['vrBank'] = material('vrBank', '#86a057', 0.9, vary='#76914c', vary_scale=20, bump=0.4, bump_scale=300)
M['vrWater'] = material('vrWater', '#5c9db3', 0.1, vary='#67a7bb', vary_scale=6, bump=0.15, bump_scale=40)
M['vrBallast'] = material('vrBallast', '#8d8781', 0.95, vary='#7d7771', vary_scale=60, bump=0.6, bump_scale=900)
M['vrSleeper'] = material('vrSleeper', '#5a514a', 0.85)
M['vrSteel'] = material('vrSteel', '#9a9ea3', 0.35, metallic=0.8)
M['vrLoco'] = material('vrLoco', '#2c3035', 0.45, vary='#353a40', vary_scale=8)
M['vrSmoke'] = material('vrSmoke', '#1c1e21', 0.5)
M['vrWheel'] = material('vrWheel', '#3a3d41', 0.5, metallic=0.4)
M['vrBrass'] = material('vrBrass', '#c2a056', 0.3, metallic=0.9)
M['vrGreen'] = material('vrGreen', '#3e6c50', 0.5, vary='#457556', vary_scale=8)
M['vrCream'] = material('vrCream', '#e6dcc2', 0.55)
M['vrRoof'] = material('vrRoof', '#6d7073', 0.6)
M['vrGlass'] = material('vrGlass', '#26313a', 0.15)
M['vrDark'] = material('vrDark', '#1d1b1a', 0.95)
M['vrJuniper'] = material('vrJuniper', '#56704a', 0.85, vary='#61804f', vary_scale=12, bump=0.4, bump_scale=150)
M['vrShrub'] = material('vrShrub', '#7f8f4e', 0.85, vary='#8c9a58', vary_scale=12, bump=0.3, bump_scale=150)
M['vrBoulder'] = material('vrBoulder', '#9c9080', 0.9, vary='#877c6d', vary_scale=10, bump=0.7, bump_scale=80)
H = 17.55                                          # the plateaus' height above the stream
DT = H + 0.25                                      # the bridge's top, under the ballast
D = 2.6                                            # its half width
ZS, AA, AB = 0.3, 8.0, 14.0                        # the great arch's springing, half span and rise
AE, BE = AA + 1.3, AB + 1.3                        # its back (the ring 1.3 m deep)
BL = 15.6                                          # the bridge's ends, on the plateaus
OPENS = ((4.8, 0.75), (6.9, 0.75), (10.75, 0.75), (13.0, 0.55))   # the small arches' middles and half widths, each side
OPEN_Z = DT - 3.0                                  # their springing
TIERS = ((9.0, 0.6, 8.0), (11.9, 0.6, 5.0), (13.6, 0.6, H - 13.0))  # the cliffs: where each tier's face starts, its width and rise
PX = 18.6                                          # the rock steps' faces
STEP = 5.8                                         # their height
PF = PX - 0.3                                      # the tunnel portals' faces
PR, PZ = 2.0, H + 3.05                             # the tunnels' radius and springing
CAR = 6.0                                          # a carriage's length
RZ = DT + 0.62                                     # the rails' top


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def stream_x(my):
    return 0.4 + 0.8 * math.sin(0.11 * my + 0.5)


def ground(mx, my):
    """The gorge's green floor with the stream winding along it, and the cliffs either side rising in
    tiers to the two flat plateaus at the bridge's top (the gorge opening out towards the front, the cliff
    lines a little ragged); at the far end of each plateau the low rock step holding the tunnel; a gentle
    swell on the tops away from the line. Nothing falls towards the rim: the base's edge cuts it all."""
    u = abs(mx) - 4.0 * smooth((-my - 3.2) / 7.0) + 0.18 * math.sin(0.8 * my + mx) + 0.1 * math.sin(2.3 * my)
    cliffs = sum(rise * smooth((u - u0) / w) for u0, w, rise in TIERS)
    step = STEP * smooth((abs(mx) - PX + 0.3 * math.sin(0.5 * my)) / 0.6)
    swell = 0.4 * math.sin(0.31 * mx + 1.0) * math.sin(0.23 * my) * smooth((u - 15.0) / 2.0) * smooth((abs(my) - 4.0) / 3.0)
    return 0.05 + cliffs + step + swell - 0.9 * smooth((1.8 - abs(mx - stream_x(my))) / 1.2)


STRATA = []
strata_rnd = random.Random(55)
top = 0.0
while top < 29.0:
    colour = strata_rnd.choice([c for c in ('#b9a789', '#a09282', '#cdbfa2', '#857868') if not STRATA or c != STRATA[-1][1]])
    STRATA.append((top, colour))
    top += strata_rnd.uniform(0.7, 1.9)


def strata(name):
    """The rock of the cliffs and the base's cut edge: beds of buff, grey, pale and dark stone by height
    (each bed's foot in STRATA, metres), a little wavy, coloured per point so they run level across
    every face."""
    mat = material(name, '#b9a789', 0.9, bump=0.9, bump_scale=90)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    wave = n.new('ShaderNodeTexNoise')
    wave.inputs['Scale'].default_value = 2.0
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    height = n.new('ShaderNodeMath')
    height.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], height.inputs[0])
    height.inputs[1].default_value = 1.0 / (30.0 * S)
    height.inputs[2].default_value = -G / (30.0 * S) - 0.025
    wavy = n.new('ShaderNodeMath')
    wavy.operation = 'MULTIPLY_ADD'
    l.new(wave.outputs['Fac'], wavy.inputs[0])
    wavy.inputs[1].default_value = 0.05
    l.new(height.outputs['Value'], wavy.inputs[2])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = lin(STRATA[0][1])
    ramp.color_ramp.elements[1].position = STRATA[1][0] / 30.0
    ramp.color_ramp.elements[1].color = lin(STRATA[1][1])
    for foot, colour in STRATA[2:]:
        ramp.color_ramp.elements.new(foot / 30.0).color = lin(colour)
    l.new(wavy.outputs['Value'], ramp.inputs['Fac'])
    grain = n.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 40.0
    l.new(coord.outputs['Object'], grain.inputs['Vector'])
    shade = n.new('ShaderNodeValToRGB')
    shade.color_ramp.elements[0].color = (0.86, 0.86, 0.86, 1.0)
    l.new(grain.outputs['Fac'], shade.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(ramp.outputs['Color'], mix.inputs[6])
    l.new(shade.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['vrStrata'] = strata('vrStrata')
NAMES = ['vrDry', 'vrScrub', 'vrBank', 'vrWater', 'vrStrata']


PATCHES = {}
patch_rnd = random.Random(301)
for k in range(220):
    px, py = patch_rnd.uniform(-25.0, 25.0), patch_rnd.uniform(-25.0, 25.0)
    PATCHES.setdefault((int(px // 4), int(py // 4)), []).append((px, py, ground(px, py), patch_rnd.uniform(0.8, 2.0), 2.4 * k))


def in_patch(mx, my, mz):
    """Whether a point of the ground lies in one of the scrub patches: ragged blobs measured over the
    ground's surface (its height counted too), so they keep their shape on the slopes."""
    cx, cy = int(mx // 4), int(my // 4)
    for i in (cx - 1, cx, cx + 1):
        for j in (cy - 1, cy, cy + 1):
            for px, py, pz, r, ph in PATCHES.get((i, j), ()):
                dx, dy = mx - px, my - py
                if dx * dx + dy * dy + (mz - pz) ** 2 < (r * (1.0 + 0.28 * math.sin(3.0 * math.atan2(dy, dx) + ph))) ** 2:
                    return True
    return False


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    d = abs(mx - stream_x(my))
    if d < 0.95 and z < 0.0:
        return 3
    if d < 2.0 and z / S < 0.3:
        return 2
    if nz < 0.55:
        return 4
    if z / S < 1.2:
        return 2
    return 1 if in_patch(mx, my, z / S) else 0


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick,
                   rings=380, segs=1200, side=4)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
TURN = {'x': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'y': Matrix.Rotation(-math.pi / 2, 4, 'X'), 'z': Matrix.Identity(4)}


def roller(role, r, p, length, axis, r2):
    """A round part (a boiler, a wheel, a chimney) of radius r to r2 metres, from the point p (metres)
    `length` metres along the axis x, y or z."""
    m = Matrix.Translation(PL.p(*p)) @ TURN[axis] @ Matrix.Translation((0.0, 0.0, length * S / 2))
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, cap_tris=False, segments=24, radius1=r * S, radius2=r2 * S, depth=length * S, matrix=m)


def arc(a, b, t0, t1, n):
    """Points along an ellipse round the great arch's springing middle, from angle t0 to t1."""
    return [(a * math.cos(t0 + (t1 - t0) * k / n), ZS + b * math.sin(t0 + (t1 - t0) * k / n)) for k in range(n + 1)]


def back(x):
    """The great arch's back (its extrados) at x."""
    return ZS + BE * math.sqrt(max(0.0, 1.0 - (x / AE) ** 2))


def under(x0, x1):
    """The foot of a piece of the bridge's wall from x0 to x1 (0 <= x0 < x1): along the great arch's back,
    then down into the rock beyond it."""
    pts = []
    if x0 < AE:
        xe = min(x1, AE)
        pts = [(x0 + (xe - x0) * k / 10, back(x0 + (xe - x0) * k / 10)) for k in range(11)]
    if x1 > AE:
        pts += [(max(x0, AE), -0.6), (x1, -0.6)]
    return pts


def wall(s, x0, x1):
    """A piece of the bridge's wall from x0 to x1 on the side s, from its foot up to the bridge's top."""
    K.prism_y('stone', -D, D, [(s * x, z) for x, z in under(x0, x1)] + [(s * x1, DT), (s * x0, DT)])


def head(c, w):
    """The wall over a small arch at c, its round head (half width w) cut from below."""
    pts = [(c - w * math.cos(math.pi * k / 12), OPEN_Z + w * math.sin(math.pi * k / 12)) for k in range(13)]
    K.prism_y('stone', -D, D, pts + [(c + w, DT), (c - w, DT)])


def voussoirs(x, z, r0, r1, n, key):
    """A ring of n dressed stones round a round arch (radius r0 to r1, its middle at x, z) on both faces,
    the keystone standing `key` metres higher."""
    for y, ny in ((-D, -1.0), (D, 1.0)):
        for k in range(n):
            t0, t1 = math.pi * (k + 0.06) / n, math.pi * (k + 0.94) / n
            out = key if k == n // 2 else 0.0
            K.relief('ring', x, y, 0.0, ny, 0.0, 0.14,
                     [((r1 + out) * math.cos(t0 + (t1 - t0) * j / 3), z + (r1 + out) * math.sin(t0 + (t1 - t0) * j / 3)) for j in range(4)] +
                     [(r0 * math.cos(t1 - (t1 - t0) * j / 3), z + r0 * math.sin(t1 - (t1 - t0) * j / 3)) for j in range(4)])


# ------------------------------------------------------------------ the bridge
K.prism_y('ring', -D, D, arc(AA, AB, 0.0, math.pi, 48) + arc(AE, BE, math.pi, 0.0, 48))
for y, ny in ((-D, -1.0), (D, 1.0)):
    for k in range(41):
        t0, t1 = math.pi * (k + 0.06) / 41, math.pi * (k + 0.94) / 41
        out = 0.6 if k == 20 else 0.0
        K.relief('ring', 0.0, y, 0.0, ny, 0.0, 0.18, arc(AE + out, BE + out, t0, t1, 3) + arc(AA, AB, t1, t0, 3))
edge = OPENS[0][0] - OPENS[0][1]
K.prism_y('stone', -D, D, [(-edge + 2 * edge * k / 16, back(-edge + 2 * edge * k / 16)) for k in range(17)] + [(edge, DT), (-edge, DT)])
for s in (-1, 1):
    for (c0, w0), (c1, w1) in zip(OPENS, OPENS[1:]):
        wall(s, c0 + w0, c1 - w1)
    wall(s, OPENS[-1][0] + OPENS[-1][1], BL)
    for c, w in OPENS:
        head(s * c, w)
        voussoirs(s * c, OPEN_Z, w, w + 0.5, 7, 0.2)
K.box('ring', -BL, -D - 0.32, BL, D + 0.32, DT - 1.3, DT - 0.85)
for y0, y1 in ((-D, -D + 0.45), (D - 0.45, D)):
    K.box('stone', -BL + 0.4, y0, BL - 0.4, y1, DT, DT + 0.95)
    K.box('ring', -BL + 0.4, y0 - 0.08, BL - 0.4, y1 + 0.08, DT + 0.95, DT + 1.12)
    for s in (-1, 1):
        K.box('ring', s * (BL - 1.0), y0 - 0.12, s * BL, y1 + 0.12, DT, DT + 1.4)

# ------------------------------------------------------------------ the line and the tunnel portals
K.box('ballast', -PF, -1.8, PF, 1.8, DT - 0.5, DT + 0.3)
for k in range(int(2 * PF / 0.7)):
    x = -PF + 0.35 + 0.7 * k
    K.box('sleeper', x - 0.13, -1.3, x + 0.13, 1.3, DT + 0.3, DT + 0.45)
for y in (-0.72, 0.72):
    K.box('steel', -PF, y - 0.05, PF, y + 0.05, DT + 0.45, RZ)
for s in (-1, 1):
    K.box('stone', s * PF, -3.9, s * (PX + 1.0), 3.9, H - 1.0, H + 6.6)
    K.box('ring', s * (PF - 0.2), -4.1, s * (PX + 1.1), 4.1, H + 6.0, H + 6.8)
    K.relief('dark', s * PF, 0.0, -s, 0.0, 0.0, 0.03,
             [(-PR, DT - 0.5), (PR, DT - 0.5)] + [(PR * math.cos(math.pi * k / 16), PZ + PR * math.sin(math.pi * k / 16)) for k in range(17)])
    for k in range(9):
        t0, t1 = math.pi * (k + 0.06) / 9, math.pi * (k + 0.94) / 9
        r1 = PR + 0.75 if k == 4 else PR + 0.55
        K.relief('ring', s * PF, 0.0, -s, 0.0, 0.0, 0.15,
                 [(r1 * math.cos(t0 + (t1 - t0) * j / 3), PZ + r1 * math.sin(t0 + (t1 - t0) * j / 3)) for j in range(4)] +
                 [(PR * math.cos(t1 - (t1 - t0) * j / 3), PZ + PR * math.sin(t1 - (t1 - t0) * j / 3)) for j in range(4)])
    course = (PZ - DT + 0.5) / 5
    for k in range(5):
        z0 = DT - 0.5 + course * k
        w = 0.85 if k % 2 else 0.55
        for u in (-1.0, 1.0):
            K.relief('ring', s * PF, 0.0, -s, 0.0, 0.0, 0.15,
                     [(u * PR, z0 + 0.03), (u * (PR + w), z0 + 0.03), (u * (PR + w), z0 + course - 0.03), (u * PR, z0 + course - 0.03)])

# ------------------------------------------------------------------ the train: a tank engine and two carriages
XF = 9.8                                           # the engine's front
K.box('loco', XF - 7.2, -1.35, XF, 1.35, RZ + 0.95, RZ + 1.2)
K.box('smoke', XF, -1.4, XF + 0.25, 1.4, RZ + 0.7, RZ + 1.35)
for y in (-0.9, 0.9):
    roller('steel', 0.17, (XF + 0.25, y, RZ + 1.0), 0.35, 'x', 0.17)
    roller('loco', 0.3, (XF - 1.6, y * 1.25, RZ + 0.9), 1.2, 'x', 0.3)
roller('loco', 0.85, (XF - 5.3, 0.0, RZ + 2.05), 4.3, 'x', 0.85)
roller('smoke', 0.9, (XF - 1.2, 0.0, RZ + 2.05), 1.0, 'x', 0.9)
roller('smoke', 0.72, (XF - 0.2, 0.0, RZ + 2.05), 0.08, 'x', 0.7)
for x in (XF - 4.7, XF - 3.6, XF - 2.3):
    roller('brass', 0.87, (x, 0.0, RZ + 2.05), 0.08, 'x', 0.87)
roller('smoke', 0.3, (XF - 0.75, 0.0, RZ + 2.75), 1.1, 'z', 0.36)
roller('smoke', 0.43, (XF - 0.75, 0.0, RZ + 3.85), 0.16, 'z', 0.43)
roller('brass', 0.45, (XF - 3.1, 0.0, RZ + 2.7), 0.55, 'z', 0.38)
roller('brass', 0.38, (XF - 3.1, 0.0, RZ + 3.25), 0.18, 'z', 0.12)
roller('brass', 0.1, (XF - 4.5, 0.0, RZ + 2.85), 0.4, 'z', 0.07)
for y0, y1 in ((-1.35, -0.6), (0.6, 1.35)):
    K.box('loco', XF - 5.0, y0, XF - 2.6, y1, RZ + 1.2, RZ + 2.55)
K.box('loco', XF - 7.2, -1.35, XF - 5.0, 1.35, RZ + 1.2, RZ + 3.55)
K.box('roof', XF - 7.35, -1.5, XF - 4.85, 1.5, RZ + 3.55, RZ + 3.75)
for y0, y1 in ((-1.38, -1.32), (1.32, 1.38)):
    K.box('glass', XF - 6.7, y0, XF - 5.6, y1, RZ + 2.45, RZ + 3.2)
for y in (-0.8, 0.8):
    K.box('glass', XF - 5.04, y - 0.3, XF - 4.98, y + 0.3, RZ + 2.75, RZ + 3.25)
for x in (XF - 1.9, XF - 3.5, XF - 5.1):
    for y in (-0.86, 0.72):
        roller('wheel', 0.75, (x, y, RZ + 0.75), 0.14, 'y', 0.75)
for y in (-0.86, 0.72):
    roller('wheel', 0.5, (XF - 6.5, y, RZ + 0.5), 0.14, 'y', 0.5)
K.box('steel', XF - 5.1, -0.95, XF - 1.9, -0.86, RZ + 0.62, RZ + 0.78)
K.box('steel', XF - 5.1, 0.86, XF - 1.9, 0.95, RZ + 0.62, RZ + 0.78)
K.box('loco', XF - 7.7, -0.2, XF - 7.2, 0.2, RZ + 0.85, RZ + 1.05)
for x0, x1 in ((XF - 7.7 - CAR, XF - 7.7), (XF - 8.2 - 2 * CAR, XF - 8.2 - CAR)):
    K.box('green', x0, -1.4, x1, 1.4, RZ + 1.05, RZ + 1.8)
    K.box('cream', x0, -1.4, x1, 1.4, RZ + 1.8, RZ + 2.95)
    K.box('green', x0, -1.4, x1, 1.4, RZ + 2.95, RZ + 3.3)
    K.prism_x('roof', x0 - 0.1, x1 + 0.1, [(1.5 * math.cos(math.pi * k / 10), RZ + 3.3 + 0.45 * math.sin(math.pi * k / 10)) for k in range(11)])
    for k in range(5):
        x = x0 + 0.55 + 1.0 * k
        for y0, y1 in ((-1.43, -1.37), (1.37, 1.43)):
            K.box('glass', x, y0, x + 0.7, y1, RZ + 2.05, RZ + 2.75)
    for bx in (x0 + 1.5, x1 - 1.5):
        K.box('smoke', bx - 1.1, -1.0, bx + 1.1, 1.0, RZ + 0.6, RZ + 1.05)
        for x in (bx - 0.7, bx + 0.7):
            for y in (-0.86, 0.72):
                roller('wheel', 0.45, (x, y, RZ + 0.45), 0.14, 'y', 0.45)
K.box('roof', XF - 8.2 - CAR, -0.6, XF - 7.7 - CAR, 0.6, RZ + 1.3, RZ + 3.1)

# ------------------------------------------------------------------ the gorge's floor, the ledges and the plateaus
rnd = random.Random(1938)


def flat(x, y):
    """Whether the ground at (x, y) is level enough for a bush or a tree (not a cliff's face)."""
    return abs(ground(x + 0.6, y) - ground(x - 0.6, y)) + abs(ground(x, y + 0.6) - ground(x, y - 0.6)) < 0.5


for x, y in ((-4.5, -6.0), (5.0, -8.0), (-6.0, -13.0), (6.5, -15.0), (5.5, 5.0), (-5.0, 9.0), (-6.5, 13.0), (4.0, 15.0)):
    K.blob('shrub', x, y, ground(x, y) + 0.4, rnd.uniform(0.7, 0.9), 0.8)
placed = 0
while placed < 40:
    x, y = rnd.uniform(-23.0, 23.0), rnd.uniform(-23.0, 23.0)
    z = ground(x, y)
    if PL.r(x, y) > PL.reach - 2.5 or z < 2.0 or (abs(y) < 4.5 and abs(x) < PX + 2.0) or not flat(x, y):
        continue
    K.blob('shrub', x, y, z + 0.35, rnd.uniform(0.6, 1.0), 0.7)
    placed += 1
placed = 0
while placed < 26:
    x, y = rnd.uniform(-23.0, 23.0), rnd.uniform(-23.0, 23.0)
    if PL.r(x, y) > PL.reach - 2.5 or (abs(y) < 3.5 and abs(x) < PX + 2.0) or abs(x - stream_x(y)) < 2.2 or not flat(x, y):
        continue
    K.blob('boulder', x, y, ground(x, y) + 0.15, rnd.uniform(0.5, 1.0), 0.6)
    placed += 1
for k, (x, y) in enumerate(((-17.0, -9.0), (-16.0, 8.0), (-20.5, -5.0), (16.5, -8.0), (17.0, 9.0), (21.0, 4.5), (14.2, -8.5), (12.9, 7.0),
                            (-10.8, 8.0))):
    tree(f'juniper{k}', *PL.xy(x, y), h=rnd.uniform(2.6, 3.4) * S, r=rnd.uniform(1.0, 1.3) * S, mat='vrJuniper', z=PL.p(0, 0, ground(x, y)).z)
SPOTS = [(x, y, ground(x, y)) for x, y in ((-4.0, -9.0), (-3.0, -10.2), (-16.5, -4.2), (16.2, -4.0))]
K.people(SPOTS, PL.people_scale(), seed=1938)
K.build({'stone': M['vrStone'], 'ring': M['vrRing'], 'ballast': M['vrBallast'], 'sleeper': M['vrSleeper'], 'steel': M['vrSteel'], 'dark': M['vrDark'],
         'loco': M['vrLoco'], 'smoke': M['vrSmoke'], 'brass': M['vrBrass'], 'wheel': M['vrWheel'], 'green': M['vrGreen'], 'cream': M['vrCream'],
         'roof': M['vrRoof'], 'glass': M['vrGlass'], 'shrub': M['vrShrub'], 'boulder': M['vrBoulder']})

# turned so the bridge's face looks towards the camera
R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('veresk-bridge')
