# The Delloye pit at Lewarde, the Centre Historique Minier, for the Nord-Pas de Calais Mining Basin (France), in the
# high-quality look (hq.py, parts.py, scenery.py), laid out in metres. Shaft no. 2's 30-metre steel headframe: its four
# raking legs with girders and crossed braces, the deck and railing, the two winding wheels, the back legs raking down
# to their feet, the ropes running to the brick winding house; its brick bank house beneath it; the tall screening plant
# of the Aniche pits with round-arched windows in white surrounds, its covered conveyor on trestles to the loading bin
# over the siding; shaft no. 1's smaller headframe, bank house and winding house behind; the glazed hall; the siding
# with its coal hopper wagons; the yard's setts; the lawns' trees in stands and grass; visitors.
# Run: blender -b --factory-startup -P nord-pas-de-calais-mining-basin-lewarde.py -- out.png 1024 out.blend 256
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
PL = Plan(0.042)
S = PL.S
REACH = PL.reach
rng = random.Random(1931)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def fill(img, mask, colour):
    img[mask] = rgb(colour)


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def vnoise(X, Y, sc, seed):
    xs, ys = X / sc + seed * 17.13, Y / sc + seed * 31.71
    xi, yi = np.floor(xs), np.floor(ys)
    u, v = xs - xi, ys - yi
    u, v = u * u * (3.0 - 2.0 * u), v * v * (3.0 - 2.0 * v)
    h = lambda a, b: (np.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1.0
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v


def fbm(X, Y, sc, seed, octaves=3):
    tot, amp, norm = 0.0, 1.0, 0.0
    for k in range(octaves):
        tot = tot + amp * vnoise(X, Y, sc / 2 ** k, seed + k)
        norm += amp
        amp *= 0.5
    return tot / norm


def poly_dist(X, Y, pts):
    best = np.full(X.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(X - x0 - t * dx, Y - y0 - t * dy))
    return best


def picture(name, img, sx, rough=0.85, vary=0.08, bump=0.35):
    """A material showing img (rows bottom up, sRGB) laid flat from above, sx metres across, centred."""
    h, w, _ = img.shape
    im = bpy.data.images.new(name, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(img, 0.0, 1.0)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    mat = material(name, '#ffffff', rough, bump=bump, bump_scale=600)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (sx * S),) * 3
    mp.inputs['Location'].default_value = (0.5, 0.5, 0.0)
    l.new(obj, mp.inputs['Vector'])
    tx = n.new('ShaderNodeTexImage')
    tx.image, tx.projection, tx.extension = im, 'FLAT', 'EXTEND'
    l.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (2.0 * S)
    l.new(obj, nz.inputs['Vector'])
    rg = n.new('ShaderNodeMapRange')
    l.new(nz.outputs['Fac'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = 0.3, 0.7
    rg.inputs['To Min'].default_value, rg.inputs['To Max'].default_value = 1.0 - vary, 1.0 + vary * 0.4
    cm = n.new('ShaderNodeCombineColor')
    for k in range(3):
        l.new(rg.outputs['Result'], cm.inputs[k])
    mx = n.new('ShaderNodeMix')
    mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    l.new(tx.outputs['Color'], mx.inputs[6])
    l.new(cm.outputs['Color'], mx.inputs[7])
    l.new(mx.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat

# ------------------------------------------------------------------ the plan: the shaft no. 2 headframe over its bank house in the middle, its back legs running to the winding house on
# the right, the screening plant on the left, shaft no. 1's smaller headframe and winding house behind, the glazed hall and the coal train in front
HX, HY, HTOP = -4.0, 4.5, 24.0                  # shaft no. 2's headframe: its middle and its deck
H1X, H1Y, H1TOP = -14.0, 22.0, 15.0             # shaft no. 1's, behind the screening plant
TRACK_Y = -25.0                                 # the railway siding
GN, GR = 1001, 37.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3, n4 = fbm(X, Y, 9.0, 91), fbm(X, Y, 2.0, 92), fbm(X, Y, 20.0, 93), fbm(X, Y, 5.0, 94)
YARD = (RR + 3.0 * (n3 - 0.5) < 29.0) & (Y > -22.0) & (Y < 29.0) & (X > -30.0)
HG = np.zeros_like(X)                           # the pithead stands on level ground
VERGE = (((X > -27.0) & (X < -20.8) & (Y > -9.0) & (Y < -4.5)) | ((X > 4.5) & (X < 14.0) & (Y > -10.5) & (Y < -4.0))
         | ((X > 9.5) & (X < 16.0) & (Y > -1.0) & (Y < 10.0)) | ((X > -9.0) & (X < -1.0) & (Y > 12.5) & (Y < 17.0)))   # the lawn verges kept in the yard
YARD = YARD & ~VERGE
YF = YARD.astype(float)


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def hg(x, y):
    return sample(HG, x, y)


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#83ab4f') * (0.92 + 0.13 * n1)[..., None]                           # the lawns round the pithead, two-toned
    img += (rgb('#a3bf63') - img) * (0.5 * smooth((n4 - 0.56) / 0.1))[..., None]
    img += (rgb('#668e41') - img) * (0.4 * smooth((0.42 - n4) / 0.1))[..., None]
    rimg = img.copy()
    row = np.floor((Y + 0.15 * n2) / 1.0)                                             # the yard's setts in running bond, dusted with coal
    sx = (X / 1.4 + 0.5 * (row % 2)) % 1.0
    sy = ((Y + 0.15 * n2) / 1.0) % 1.0
    joint = (sx < 0.08) | (sy < 0.1)
    sett = rgb('#9e968b') * (0.9 + 0.14 * n2)[..., None]
    sett += (rgb('#6f6a63') - sett) * (0.5 * smooth((n3 - 0.58) / 0.12))[..., None]
    sett[joint] *= 0.74
    img[YARD] = sett[YARD]
    bal = (np.abs(Y - TRACK_Y) < 1.6) & (X > -19.6) & (X < 13.4)                      # the siding's ballast and sleepers
    img[bal] = (rgb('#857e74') * (0.92 + 0.1 * n2)[..., None])[bal]
    slp = bal & (np.abs(Y - TRACK_Y) < 1.25) & ((X % 0.68) < 0.24)
    img[slp] = rgb('#5c4c3d')
    rim = RR > REACH - 2.6
    img[rim] = rimg[rim]                                                              # only grass at the rim
    return img


IMG = ground_picture()
M['lwGround'] = picture('lwGround', IMG, 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['lwGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)


def zs(period):
    return math.pi / 10.0 / (period * S)


def canals(mat, axis, period, gap=0.3):
    """Rows running down a roof's slopes: a dark line between each row and the next, pressed in, `period` metres apart
    (axis 'X' on a roof whose ridge runs along y, 'Y' on one whose ridge runs along x)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type, wave.bands_direction, wave.wave_profile = 'BANDS', axis, 'SAW'
    wave.inputs['Scale'].default_value = zs(period)
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    edge = n.new('ShaderNodeMath')
    edge.operation = 'GREATER_THAN'
    edge.inputs[1].default_value = 0.82
    l.new(wave.outputs['Fac'], edge.inputs[0])
    dark = n.new('ShaderNodeMath')
    dark.operation = 'MULTIPLY'
    dark.inputs[1].default_value = gap
    l.new(edge.outputs['Value'], dark.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = (0.0, 0.0, 0.0, 1.0)
    if bsdf.inputs['Base Color'].links:
        l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = bsdf.inputs['Base Color'].default_value
    l.new(dark.outputs['Value'], mix.inputs['Factor'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.45
    bump.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    if bsdf.inputs['Normal'].links:
        l.new(bsdf.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['lwBrick'] = cavity(ashlar('lwBrick', '#a9533b', '#86412e', '#9c4d37', 0.5, 0.2, S), 0.02, 0.45)
M['lwTrim'] = material('lwTrim', '#e2dccf', 0.75, vary='#d3ccbe', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.3 * S))
M['lwRoofX'] = cavity(canals(material('lwRoofX', '#5e6266', 0.7, vary='#53575b', vary_scale=1.0 / (3.0 * S), bump=0.2, bump_scale=1.0 / (0.3 * S)), 'X', 0.55), 0.02, 0.55)
M['lwRoofY'] = cavity(canals(material('lwRoofY', '#5e6266', 0.7, vary='#53575b', vary_scale=1.0 / (3.0 * S), bump=0.2, bump_scale=1.0 / (0.3 * S)), 'Y', 0.55), 0.02, 0.55)
M['lwGlazing'] = canals(material('lwGlazing', '#a7bfcc', 0.1, vary='#93aebd', vary_scale=1.0 / (4.0 * S), coat=0.6), 'X', 1.2, gap=0.55)
M['lwSteel'] = material('lwSteel', '#3f4d47', 0.5, vary='#36433e', vary_scale=1.0 / (2.0 * S), metallic=0.35, bump=0.05)
M['lwClad'] = cavity(banded(material('lwClad', '#7e8a83', 0.55, vary='#727d77', vary_scale=1.0 / (3.0 * S), metallic=0.2), 'X', zs(0.25), 0.5), 0.02, 0.5)
M['lwConcrete'] = material('lwConcrete', '#b8b2a6', 0.85, vary='#a9a397', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.2 * S))
M['lwWagon'] = material('lwWagon', '#5b3d30', 0.6, vary='#4e342a', vary_scale=1.0 / (2.0 * S), metallic=0.3)
M['lwCoal'] = material('lwCoal', '#3a3734', 0.8, vary='#45413d', vary_scale=1.0 / (0.4 * S), bump=0.8, bump_scale=1.0 / (0.15 * S))
M['lwRail'] = material('lwRail', '#77716a', 0.4, metallic=0.6)
M['lwGlass'] = material('lwGlass', '#46535e', 0.2, vary='#56636e', vary_scale=1.0 / (2.0 * S), coat=0.4)
K = Kit(PL)


def beam(role, a, b, w, h=None, push=0.0):
    """A square steel member from a to b (metres), w by h, pushed `push` metres off its line, square to it and level."""
    h = h or w
    d = Vector((b[0] - a[0], b[1] - a[1], b[2] - a[2])).normalized()
    up = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.95 else Vector((1.0, 0.0, 0.0))
    u = d.cross(up).normalized()
    v = u.cross(d).normalized()
    bm = K.bm(role)
    ends = []
    for p in (a, b):
        c = Vector(p) + u * push
        ends.append([bm.verts.new(PL.p(*(c + u * (su * w / 2) + v * (sv * h / 2)))) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    add_prism(bm, ends[0], ends[1])


def headframe(tag, cx, cy, top, bx, by, tx, ty, levels, foot_x, wr, gap, wl):
    """A steel headframe: four raking legs, girders and crossed braces on every face, the deck and its railing, the two
    winding wheels on their bearings, and the two back legs (the bigue) raking down to their feet at foot_x."""
    side = 1 if foot_x > cx else -1

    def leg(sx, sy, z):
        t = z / top
        return (cx + sx * (bx + (tx - bx) * t), cy + sy * (by + (ty - by) * t), z)
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam('steel', leg(sx, sy, -0.2), leg(sx, sy, top + 0.2), wl)
    faces = [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]
    for z in levels:
        for (ax, ay), (bx_, by_) in faces:
            beam('steel', leg(ax, ay, z), leg(bx_, by_, z), wl * 0.6)
    for z0, z1 in zip(levels, levels[1:]):
        for (ax, ay), (bx_, by_) in faces:
            beam('steel', leg(ax, ay, z0), leg(bx_, by_, z1), wl * 0.4)
            beam('steel', leg(bx_, by_, z0), leg(ax, ay, z1), wl * 0.4, push=0.08)
    K.box('steel', cx - tx - 0.6, cy - ty - 0.7, cx + tx + 0.6, cy + ty + 0.7, top, top + 0.65)
    K.parapet([(cx - tx - 0.5, cy - ty - 0.6), (cx + tx + 0.5, cy - ty - 0.6), (cx + tx + 0.5, cy + ty + 0.6), (cx - tx - 0.5, cy + ty + 0.6)], top + 0.65, closed=True,
              h=1.1, spacing=1.1, role='steel')
    wz = top + 0.65 + wr + 0.5
    for k, y in enumerate((cy - gap, cy + gap)):
        rot = Matrix.Translation(PL.p(cx, y, wz)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
        annulus(f'{tag}Rim{k}', M['lwSteel'], wr * S, (wr - 0.32) * S, -0.18 * S, 0.18 * S, segs=40, matrix=rot)
        annulus(f'{tag}Groove{k}', M['lwCoal'], (wr + 0.07) * S, (wr - 0.07) * S, -0.07 * S, 0.07 * S, segs=40, matrix=rot)
        cylinder(f'{tag}Hub{k}', M['lwSteel'], 0.4 * S, 1.7 * S, (0, 0, -0.85 * S), segs=12, matrix=rot)
        for s in range(8):
            a = 2 * math.pi * (s + 0.25 * k) / 8
            bar(f'{tag}Spoke{k}{s}', M['lwSteel'], PL.p(cx + 0.35 * math.cos(a), y, wz + 0.35 * math.sin(a)), PL.p(cx + (wr - 0.25) * math.cos(a), y, wz + (wr - 0.25) * math.sin(a)), 0.14 * S)
        for dy in (-0.75, 0.75):                                                       # the bearings' trestles
            beam('steel', (cx - 1.1, y + dy, top + 0.6), (cx, y + dy, wz), 0.4)
            beam('steel', (cx + 1.1, y + dy, top + 0.6), (cx, y + dy, wz), 0.4, push=0.05)
    for sy in (-1, 1):                                                                 # the back legs and their feet
        beam('steel', (cx + side * tx, cy + sy * ty, top + 0.3), (foot_x, cy + sy * (by + 0.4), 0.3), wl * 1.2)
        K.box('concrete', foot_x - 0.9, cy + sy * (by + 0.4) - 0.9, foot_x + 0.9, cy + sy * (by + 0.4) + 0.9, -0.2, 0.8)
    for t0, t1 in ((0.12, 0.35), (0.35, 0.6), (0.6, 0.82)):                            # ties and crossed braces between them
        pa = [(cx + side * tx + (foot_x - cx - side * tx) * t, cy + sy * (ty + (by + 0.4 - ty) * t), top + 0.3 - (top) * t) for t in (t0, t1) for sy in (-1, 1)]
        beam('steel', pa[0], pa[1], wl * 0.55)
        beam('steel', pa[0], pa[3], wl * 0.32)
        beam('steel', pa[1], pa[2], wl * 0.32, push=0.06)
    return wz


def hall(x0, y0, x1, y1, h, rise, axis, roof, bays=0, win_h=0.0, gable_win=True, plinth=True):
    """A brick hall: walls with a plinth and a white cornice band, a gable roof of slates whose ridge runs along `axis`,
    the brick gables under it; `bays` tall round-arched windows in white surrounds along each long side, with brick
    pilasters between them, and a round window in each gable."""
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('brick', x0, y0, x1, y1, -0.2, h)
    if plinth:
        K.plinth('concrete', out, h=0.9, out=0.15)
    K.band('trim', out, h - 0.75, h - 0.3, 0.14)
    if axis == 'x':
        a0, a1, mid, half = y0, y1, (y0 + y1) / 2, (y1 - y0) / 2
    else:
        a0, a1, mid, half = x0, x1, (x0 + x1) / 2, (x1 - x0) / 2
    s = rise / half
    za = h + 0.35 - 0.7 * s
    shell = [(a0 - 0.7, za - 0.3), (mid, h + rise + 0.05), (a1 + 0.7, za - 0.3), (a1 + 0.7, za), (mid, h + rise + 0.35), (a0 - 0.7, za)]
    tri = [(a0, h - 0.05), (a1, h - 0.05), (mid, h + rise)]
    if axis == 'x':
        K.prism_x('brick', x0 + 0.01, x1 - 0.01, tri)
        K.prism_x(roof, x0 - 0.5, x1 + 0.5, shell)
    else:
        K.prism_y('brick', y0 + 0.01, y1 - 0.01, tri)
        K.prism_y(roof, y0 - 0.5, y1 + 0.5, shell)
    if bays:
        sides = ([((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))] if axis == 'x' else [((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))])
        for (ax, ay), (bx, by) in sides:
            L = math.hypot(bx - ax, by - ay)
            nx, ny = (by - ay) / L, -(bx - ax) / L
            K.pilasters(ax, ay, bx, by, bays, 0.6, h - 0.75, w=0.8, out=0.25, role='brick', capitals=False)
            for k in range(bays):
                t = (k + 0.5) / bays
                K.window(ax + (bx - ax) * t, ay + (by - ay) * t, 1.5, min(L / bays - 1.8, 3.2), win_h, nx, ny, shape='round', frame='trim', glass='glass',
                         sill=True, bars=True, depth=0.3)
    if gable_win:
        for (gx_, gy_), (nx, ny) in ((((x0, mid), (-1.0, 0.0)), ((x1, mid), (1.0, 0.0))) if axis == 'x' else (((mid, y0), (0.0, -1.0)), ((mid, y1), (0.0, 1.0)))):
            K.window(gx_, gy_, h + rise * 0.22, rise * 0.5, rise * 0.22, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=True, depth=0.3)
    return out


# ------------------------------------------------------------------ shaft no. 2: its bank house, the headframe over it, the ropes to the winding house
hall(-11.0, -2.0, 3.0, 11.0, 7.5, 3.2, 'x', 'roofY', bays=3, win_h=3.2)
WZ2 = headframe('h2', HX, HY, HTOP, 3.4, 2.8, 2.3, 2.0, [12.0, 16.0, 20.0, HTOP - 0.3], 14.0, 2.8, 1.3, 1.1)
W2X0 = 17.0
for y in (HY - 1.25, HY + 1.25):
    tube(f'rope2out{y:.1f}', M['lwCoal'], [PL.p(HX + 0.6, y, WZ2 + 2.43), PL.p(W2X0 - 0.3, y, 9.4)], 0.14 * S)
    tube(f'rope2in{y:.1f}', M['lwCoal'], [PL.p(HX - 2.5, y, WZ2), PL.p(HX - 2.5, y, 12.0)], 0.14 * S)

# ------------------------------------------------------------------ the winding house of shaft no. 2: its gable to the headframe, the ropes' openings, a lean-to on its side
hall(W2X0, -1.5, 28.0, 10.5, 10.0, 4.4, 'x', 'roofY', bays=2, win_h=5.0, gable_win=False)
for y in (HY - 1.25, HY + 1.25):
    K.opening('dark', W2X0, y, 8.0, 0.9, 1.5, -1.0, 0.0, 'rect', 0.4)
K.window(W2X0, HY, 11.2, 2.2, 1.0, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=True, depth=0.3)

# ------------------------------------------------------------------ the screening plant on the left: the tall hall of the Aniche pits, its walkway to the bank house
hall(-27.0, -3.0, -11.6, 12.0, 11.0, 3.6, 'x', 'roofY', bays=4, win_h=5.0)
beam('clad', (-11.8, 0.5, 8.0), (-10.8, 0.5, 8.0), 2.4, 2.6)

# ------------------------------------------------------------------ the covered conveyor from the screening plant to the loading bin over the siding, on its trestles
BIN = (-14.0, TRACK_Y)
P0, P1 = (-20.0, -2.6, 10.2), (BIN[0], BIN[1] + 2.0, 10.2)
beam('clad', P0, P1, 2.6, 2.8)
for t in (0.33, 0.66):
    x, y = P0[0] + (P1[0] - P0[0]) * t, P0[1] + (P1[1] - P0[1]) * t
    for dx in (-1.0, 1.0):
        beam('steel', (x + dx, y, -0.2), (x + dx, y, 8.9), 0.45)
    beam('steel', (x - 1.0, y, 3.0), (x + 1.0, y, 8.5), 0.3)
    beam('steel', (x - 1.3, y, 8.75), (x + 1.3, y, 8.75), 0.45)
bx, by = BIN
for dx in (-2.2, 2.2):                                                               # the bin on its four legs, the wagons pass under it
    for dy in (-2.0, 2.0):
        beam('steel', (bx + dx, by + dy, -0.2), (bx + dx, by + dy, 6.6), 0.5)
K.box('clad', bx - 2.6, by - 2.4, bx + 2.6, by + 2.4, 6.4, 11.6)
K.prism_x('roofY', bx - 3.0, bx + 3.0, [(by - 2.8, 11.5), (by + 2.8, 11.5), (by, 12.9)])
stack_pts = [(bx - 2.6, by - 2.4), (bx + 2.6, by - 2.4), (bx + 2.6, by + 2.4), (bx - 2.6, by + 2.4)]
bm = K.bm('clad')                                                                     # its hopper
add_prism(bm, [bm.verts.new(PL.p(x, y, 6.42)) for x, y in stack_pts], [bm.verts.new(PL.p(bx + (x - bx) * 0.3, by + (y - by) * 0.3, 4.6)) for x, y in stack_pts])

# ------------------------------------------------------------------ shaft no. 1 behind: its smaller headframe over a low bank house, its winding house
hall(H1X - 4.5, H1Y - 4.0, H1X + 4.5, H1Y + 4.0, 6.0, 2.6, 'y', 'roofX', bays=0, gable_win=False)
WZ1 = headframe('h1', H1X, H1Y, H1TOP, 2.4, 2.0, 1.7, 1.45, [8.6, 11.8, H1TOP - 0.3], H1X + 11.0, 1.8, 0.9, 0.65)
hall(0.0, 18.0, 8.0, 26.0, 7.0, 2.8, 'x', 'roofY', bays=1, win_h=3.0, gable_win=False)
for y in (H1Y - 0.9, H1Y + 0.9):
    tube(f'rope1out{y:.1f}', M['lwCoal'], [PL.p(H1X + 0.5, y, WZ1 + 1.75), PL.p(-0.3, y, 5.6)], 0.12 * S)
    K.opening('dark', 0.0, y, 5.0, 0.7, 1.2, -1.0, 0.0, 'rect', 0.35)

# ------------------------------------------------------------------ the glazed hall at the front right: brick walls, a roof of glass on steel ribs
hall(6.0, -21.0, 20.0, -12.0, 6.2, 3.0, 'x', 'glazing', bays=4, win_h=2.6, gable_win=True)

# ------------------------------------------------------------------ the siding: its rails, buffer stops, the coal wagons
for dy in (-0.72, 0.72):
    K.box('rail', -18.6, TRACK_Y + dy - 0.06, 12.5, TRACK_Y + dy + 0.06, -0.05, 0.22)
for x, sx in ((-18.75, -1), (12.65, 1)):                                          # the buffer stops, well inside the rim
    K.box('steel', x - 0.25, TRACK_Y - 1.2, x + 0.25, TRACK_Y + 1.2, -0.1, 1.2)
    beam('steel', (x + sx, TRACK_Y, 0.0), (x, TRACK_Y, 1.0), 0.3)


def wagon(x, coal):
    """A coal hopper wagon: its bogies, the body on them with sloping ends, its load heaped above the sides."""
    y = TRACK_Y
    for dx in (-2.4, 2.4):
        K.box('steel', x + dx - 1.1, y - 1.0, x + dx + 1.1, y + 1.0, 0.25, 1.0)
    K.prism_y('wagon', y - 1.4, y + 1.4, [(x - 3.3, 1.0), (x + 3.3, 1.0), (x + 3.8, 3.4), (x - 3.8, 3.4)])
    K.prism_y('coal', y - 1.25, y + 1.25, [(x - 3.55, 3.2), (x + 3.55, 3.2), (x + 3.6, 3.41), (x - 3.6, 3.41)])
    for k in range(5):
        K.relief('wagon', x - 2.8 + 1.4 * k, y - 1.4, 0.0, -1.0, -0.05, 0.12, [(-0.1, 1.0), (0.1, 1.0), (0.1, 3.4), (-0.1, 3.4)])
    if coal:
        for k in range(6):
            K.blob('coal', x - 2.8 + 1.12 * k + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.3, 0.3), 3.3, 0.95 + 0.2 * rng.random(), squat=0.55)


for x, coal in ((-14.0, True), (-5.5, True), (4.5, False)):
    wagon(x, coal)

# ------------------------------------------------------------------ the trees in stands round the pithead, the lawns' grass (scenery.py), visitors
# ------------------------------------------------------------------ the coal stockpile in its concrete bunker, the yard's lamps
K.box('concrete', -10.9, -12.9, -1.1, -12.5, -0.2, 1.5)
for x in (-10.9, -1.5):
    K.box('concrete', x, -19.0, x + 0.4, -12.55, -0.2, 1.45)
for k in range(34):
    x, y = rng.uniform(-9.8, -2.2), rng.uniform(-18.4, -13.2)
    back = (y + 18.4) / 5.2
    K.blob('coal', x, y, 0.1 + 1.1 * back + 0.3 * rng.random(), 0.9 + 0.7 * rng.random(), squat=0.5)


def lamp(x, y, ax, ay):
    """A yard lamp: its iron post, its arm reaching (ax, ay) and the lamp's hood."""
    K.box('steel', x - 0.13, y - 0.13, x + 0.13, y + 0.13, -0.1, 5.3)
    K.box('steel', min(x, x + ax) - 0.07, min(y, y + ay) - 0.07, max(x, x + ax) + 0.07, max(y, y + ay) + 0.07, 5.05, 5.19)
    K.box('trim', x + ax - 0.28, y + ay - 0.28, x + ax + 0.28, y + ay + 0.28, 4.72, 5.04)


for x, y, ax, ay in ((-9.5, -7.5, 0.9, 0.0), (5.5, -11.0, 0.0, 0.9), (1.5, -17.0, -0.9, 0.0), (13.5, -10.5, 0.0, 0.9)):
    lamp(x, y, ax, ay)

LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)
BUILT = [(-11.5, -2.5, 3.5, 11.5), (16.5, -2.0, 28.5, 11.0), (-27.5, -3.5, -11.0, 12.5), (5.5, -21.5, 20.5, -11.5), (-19.0, 17.5, -9.0, 26.5), (-0.5, 17.5, 8.5, 26.5),
         (-17.0, -28.0, -11.0, -22.0), (-11.2, -19.3, -0.8, -12.3), (-19.8, -26.8, 13.6, -23.2)]
CLEAR = [(-28.0, -10.0, 29.0, 28.0), (-22.0, -27.5, 21.0, -10.0)]


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return any(x0 - rm < xm < x1 + rm and y0 - rm < ym < y1 + rm for x0, y0, x1, y1 in CLEAR)


def keep_grass(x, y, r):
    xm, ym = x / S, y / S
    rm = r / S
    return any(x0 - rm < xm < x1 + rm and y0 - rm < ym < y1 + rm for x0, y0, x1, y1 in BUILT) or bool(sample(YF, xm, ym) > 0.3)


WOODS = ('#4f7a34', '#5e8b3c', '#46702f')
for k, (cx, cy, r) in enumerate(((-30.0, 0.0, 4.0), (-27.0, 18.0, 5.0), (-9.0, 29.0, 4.5), (11.0, 29.0, 4.5), (26.0, 18.0, 5.0), (30.0, 2.0, 4.0),
                                  (25.0, -19.0, 4.0), (-27.0, -18.0, 4.0))):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=2.4 * S, density=1.4, cap=110, seed=70 + k, colours=WOODS, gaps=0.06, edge=0.2, avoid=keep_clear)
grass_drifts(LANDS, None, size=0.55 * S, density=1.6, cap=1600, seed=79, colours=('#78a042', '#8dac52', '#68903c'), avoid=keep_grass)
SPOTS = [(-6.0, -6.0), (-2.5, -7.0), (8.0, -6.0), (-16.0, -13.0), (4.0, -9.0), (22.0, -14.0), (-25.0, -10.0)]
K.people([(x, y, 0.0) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1931)
K.build({'brick': M['lwBrick'], 'trim': M['lwTrim'], 'roofX': M['lwRoofX'], 'roofY': M['lwRoofY'], 'glazing': M['lwGlazing'], 'steel': M['lwSteel'],
         'clad': M['lwClad'], 'concrete': M['lwConcrete'], 'wagon': M['lwWagon'], 'coal': M['lwCoal'], 'rail': M['lwRail'], 'glass': M['lwGlass'],
         'dark': M['shadow'], 'door': M['door']}, name='lewarde')

# turned so the headframe's back legs and the winding house run off to the right, the screening plant to the left
R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('nord-pas-de-calais-mining-basin-lewarde')
