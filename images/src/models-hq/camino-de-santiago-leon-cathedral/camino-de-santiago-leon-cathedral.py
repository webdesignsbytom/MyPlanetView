# León Cathedral (Santa María de Regla), Spain, on the Camino de Santiago, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: the French Gothic cathedral in León's warm golden sandstone under blue-grey slate.
# The west front: the porch of three deep portals under crocketed gables, their tympana, lintels and trumeaux, the
# buttresses between them with pinnacles, the balustrade; over it the great rose, the gable with its small rose and
# crockets between two turrets with spirelets; the two towers standing out beside the aisles, buttressed, with their
# belfries' gabled windows, corner pinnacles, octagonal lanterns and crocketed spires, the south one the taller. The
# body: the aisles and the clerestory's great windows, the buttress piers with their pinnacles and the double flying
# buttresses bay by bay, the transept with a rose, a gallery and a portal at each end, the choir's hemicycle with its
# five radiating chapels; the Plaza de Regla's paving before it, the lawns and trees behind the chevet, people.
# Run: blender -b --factory-startup -P camino-de-santiago-leon-cathedral.py -- out.png 1024 out.blend 256
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
OX, OY = -1.8, 5.9                              # the tile's middle on the plan, so the front and the chevet both fit
PL = Plan(0.027, origin=(OX, OY))
S = PL.S
REACH = PL.reach
rng = random.Random(1255)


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

# ------------------------------------------------------------------ the plan: the body along x, the west front at -x, its two towers out beside the aisles, the transept, the choir and
# its hemicycle at +x; the Plaza de Regla before the west front, the street down the south side, lawns and trees behind the chevet
XF = -32.0                      # the nave's west wall
XP = -39.0                      # the face of the porch's three portals
XT0, XT1 = -40.0, -30.0         # the towers, west face to east face
YT0, YT1 = 15.0, 25.0           # the towers, inner face to outer face
XW, XE = -32.0, 28.0            # the body's west end, the hemicycle's centre
XC0, XC1 = -2.0, 10.0           # the transept, west and east walls
YX = 22.0                       # the transept's ends
YN, YA = 7.0, 14.0              # the walls of the nave and of the aisles
ZN, ZR = 30.0, 41.0             # the nave's walls and ridge
ZA, ZAR = 13.0, 17.5            # the aisles' walls, their roofs against the nave
ZF = 1.2                        # the porch's floor, up the steps
ZP = 15.0                       # the top of the porch
NAVE_BAYS = [XW + 6.0 * k for k in range(6)]          # -32 .. -2
CHOIR_BAYS = [XC1 + 6.0 * k for k in range(4)]        # 10 .. 28
GN, GR = 1001, 56.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx + OX, gx + OY)
RR = np.hypot(X - OX, Y - OY)
n1, n2, n3, n4 = fbm(X, Y, 9.0, 31), fbm(X, Y, 2.0, 32), fbm(X, Y, 20.0, 33), fbm(X, Y, 5.0, 34)
GARDEN = ((X > 16.0) & (Y < -18.0)) | (X > 38.0) | (Y > 30.0) | ((X > 22.0) & (Y > 18.0)) | ((X > -26.0) & (Y < -27.0))   # the lawns, and a lawn panel along the south street
GF = GARDEN.astype(float)


def sample(grid, x, y):
    fx = min(max((x - OX + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y - OY + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#83ab4f') * (0.92 + 0.13 * n1)[..., None]                           # the lawns, two-toned
    img += (rgb('#a3bf63') - img) * (0.5 * smooth((n4 - 0.56) / 0.1))[..., None]
    img += (rgb('#668e41') - img) * (0.4 * smooth((0.42 - n4) / 0.1))[..., None]
    rimg = img.copy()
    row = np.floor((Y + 0.1 * n2) / 1.3)                                              # the squares' paving: big slabs in courses
    sx = (X / 1.9 + 0.37 * (row % 3)) % 1.0
    sy = ((Y + 0.1 * n2) / 1.3) % 1.0
    pave = rgb('#cbbfa6') * (0.92 + 0.1 * n2)[..., None]
    pave += (rgb('#b4a78d') - pave) * (0.5 * smooth((n3 - 0.55) / 0.15))[..., None]
    pave[(sx < 0.05) | (sy < 0.07)] *= 0.86
    cols = np.floor(X / 1.9 + 0.37 * (row % 3))
    keep = np.modf(np.abs(np.sin(row * 12.9898 + cols * 78.233)) * 43758.5453)[0]    # one draw per slab
    edge = RR - (REACH - 7.0 + 2.0 * (n1 - 0.5))                                     # the paving frays into the grass a few metres inside the rim
    paved = ((edge < 0.0) | ((edge < 3.0) & (keep > edge / 3.0))) & ~GARDEN
    img[paved] = pave[paved]
    walk = GARDEN & (X > 16.0) & (np.abs(Y + 30.0 - 0.25 * (X - 16.0)) < 1.1) & (RR < REACH - 3.0)  # a gravel walk through the lawn by the choir
    img[walk] = (rgb('#d6c9ad') * (0.95 + 0.08 * n2)[..., None])[walk]
    rim = RR > REACH - 2.6
    img[rim] = rimg[rim]                                                              # only grass at the rim
    return img


IMG = ground_picture()
M['lnGround'] = picture('lnGround', IMG, 2 * GR)
land = ground_tile(lambda x, y: 0.0, [M['lnGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)


def zs(period):
    return math.pi / 10.0 / (period * S)


M['lnStone'] = cavity(material('lnStone', '#e3c68e', 0.7, vary='#d3b27a', vary_scale=1.0 / (1.6 * S), bump=0.22, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)   # León's warm golden sandstone
M['lnShade'] = cavity(material('lnShade', '#c9a974', 0.75, vary='#b99a68', vary_scale=1.0 / (1.6 * S), bump=0.22, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)
M['lnTrim'] = material('lnTrim', '#f1deb6', 0.6, vary='#e3cda2', vary_scale=1.0 / (1.8 * S), bump=0.15, bump_scale=1.0 / (0.15 * S))
M['lnSlate'] = cavity(banded(material('lnSlate', '#56606c', 0.55, vary='#4a535f', vary_scale=1.0 / (2.5 * S), bump=0.15, bump_scale=1.0 / (0.2 * S)), 'Z', zs(0.6), 0.35), 0.02, 0.6)
M['lnLead'] = material('lnLead', '#737c88', 0.45, vary='#646d79', vary_scale=1.0 / (2.5 * S), metallic=0.3)
M['lnGlass'] = material('lnGlass', '#2e3a54', 0.25, vary='#3f3356', vary_scale=1.0 / (3.0 * S))
M['lnDark'] = material('lnDark', '#3a3532', 0.8, vary='#302b29', vary_scale=1.0 / (1.5 * S))
M['lnDoor'] = material('lnDoor', '#5a3f2c', 0.7, vary='#4d3524', vary_scale=1.0 / (1.0 * S))
M['lnStep'] = material('lnStep', '#d9c8a6', 0.8, vary='#c9b794', vary_scale=1.0 / (1.0 * S), bump=0.2, bump_scale=1.0 / (0.1 * S))
K = Kit(PL)


def samples(x0=XW, n=18):
    """Points on the body's axis with the outward normal there: along the south side, round the hemicycle and back along
    the north side."""
    pts = [(x0, 0.0, 0.0, -1.0)]
    for k in range(n + 1):
        a = -math.pi / 2 + math.pi * k / n
        pts.append((XE, 0.0, math.cos(a), math.sin(a)))
    pts.append((x0, 0.0, 0.0, 1.0))
    return pts


def stadium(r, x0=XW):
    """The body's outline r metres out from its axis."""
    return [(ax + nx * r, ay + ny * r) for ax, ay, nx, ny in samples(x0)]


def lean_roof(r_out, z_out, r_in, z_in, thick=0.4):
    """A lean-to roof round the body, from its eaves (r_out out, at z_out) up to the wall at r_in, z_in."""
    bm, sm = K.bm('slate'), samples()

    def ring(r, z):
        return [bm.verts.new(PL.p(ax + nx * r, ay + ny * r, z)) for ax, ay, nx, ny in sm]

    ot, it, ob, ib = ring(r_out, z_out), ring(r_in, z_in), ring(r_out, z_out - thick), ring(r_in, z_in - thick)
    for k in range(len(sm) - 1):
        j = k + 1
        bm.faces.new((ot[k], ot[j], it[j], it[k]))
        bm.faces.new((ob[k], ib[k], ib[j], ob[j]))
        bm.faces.new((ot[k], ob[k], ob[j], ot[j]))
        bm.faces.new((it[k], it[j], ib[j], ib[k]))
    for k in (0, len(sm) - 1):
        bm.faces.new((ot[k], it[k], ib[k], ob[k]))


def crocket_gable(x, y, nx, ny, half, z0, z1, d=0.45):
    """A gable's coping up both edges, crockets along them and a finial at the top."""
    for sgn in (-1, 1):
        K.relief('trim', x, y, nx, ny, -0.1, d, [(sgn * (half + 0.5), z0 - 0.2), (0.0, z1 + 0.7), (0.0, z1 - 0.5), (sgn * (half - 0.5), z0 - 0.2)])
        for t in (0.2, 0.4, 0.6, 0.8):
            u = sgn * (half + 0.3) * (1 - t)
            K.blob('trim', x - ny * u + nx * d, y + nx * u + ny * d, z0 + (z1 - z0) * t + 0.6, 0.45)
    K.blob('trim', x + nx * d * 0.5, y + ny * d * 0.5, z1 + 1.3, 0.65, 1.6)


def gabled_window(x, y, z, w, h, nx, ny, glass='dark'):
    """A tall pointed window with a crocketed gable over its head."""
    K.gothic_window(x, y, z, w, h, nx, ny, lights=2, frame='trim', glass=glass)
    hw = w / 2 + 0.8
    K.relief('trim', x, y, nx, ny, -0.1, 0.4, [(-hw, z + h - 0.2), (hw, z + h - 0.2), (0.0, z + h + 3.4)])
    for sgn in (-1, 1):
        for t in (0.3, 0.65):
            u = sgn * hw * (1 - t)
            K.blob('trim', x - ny * u + nx * 0.4, y + nx * u + ny * 0.4, z + h - 0.2 + 3.6 * t + 0.25, 0.32)
    K.blob('trim', x + nx * 0.3, y + ny * 0.3, z + h + 3.7, 0.42, 1.5)


def square(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the body: the aisles and the ambulatory, the nave and the choir, their roofs
for r, z in ((YA, ZA), (YN, ZN)):
    K.solid('stone', stadium(r), -0.5, z)
K.plinth('trim', stadium(YA), h=1.0, out=0.3)
K.cornice('trim', stadium(YA), ZA, out=0.6, h=0.9)
K.cornice('trim', stadium(YN), ZN, out=0.7, h=0.9)
K.string_course('trim', stadium(YN), ZAR + 0.6, out=0.15, h=0.25)
K.parapet(stadium(YN + 0.15, x0=XC1), ZN, h=1.0, spacing=0.9)                     # the balustrades along the choir and the nave, broken by the transept
for s in (-1, 1):
    K.parapet([(XW + 1.0, s * (YN + 0.15)), (XC0, s * (YN + 0.15))], ZN, h=1.0, spacing=0.9)
lean_roof(YA + 0.7, ZA - 0.1, YN, ZAR)
K.prism_x('slate', XW + 1.0, XE + 0.02, [(-(YN - 0.4), ZN + 0.2), (YN - 0.4, ZN + 0.2), (0.0, ZR)])
K.polygon_roof('slate', [(XE + (YN - 0.4) * math.cos(a), (YN - 0.4) * math.sin(a)) for a in [-math.pi / 2 + math.pi * k / 18 for k in range(19)]], (XE, 0.0, ZR), ZN + 0.2)
K.box('lead', XW + 1.0, -0.18, XE, 0.18, ZR - 0.15, ZR + 0.45)

# the windows: the aisles' and the clerestory's great windows, bay by bay, and round the hemicycle
for s in (-1, 1):
    for x0 in NAVE_BAYS[:5] + CHOIR_BAYS[:3]:
        xc = x0 + 3.0
        K.gothic_window(xc, s * YA, 3.2, 2.6, 6.4, 0.0, s, lights=2, frame='trim', glass='glass')
        K.gothic_window(xc, s * YN, 17.6, 3.6, 9.6, 0.0, s, lights=3, frame='trim', glass='glass')
for d in (-72.0, -36.0, 0.0, 36.0, 72.0):
    a = math.radians(d)
    c, s_ = math.cos(a), math.sin(a)
    K.gothic_window(XE + YN * c, YN * s_, 17.6, 2.6, 9.6, c, s_, lights=2, frame='trim', glass='glass')


# ------------------------------------------------------------------ buttress piers and the double flying buttresses
def buttressing(px, py, nx, ny):
    """At one bay line, (px, py) on the axis, (nx, ny) outward: the buttress pier against the aisle's wall stepping back
    twice with its pinnacle, and the two flying buttresses springing from it to the clerestory."""
    x, y = px + nx * YA, py + ny * YA
    K.side_prism('stone', x, y, nx, ny, 2.0, [(-0.3, -0.5), (4.2, -0.5), (4.2, 8.2), (3.7, 9.4), (3.7, 17.0), (3.2, 18.2), (3.2, 23.4), (-0.3, 23.4)])
    K.side_prism('trim', x, y, nx, ny, 2.3, [(-0.3, 23.4), (3.4, 23.4), (3.4, 23.9), (-0.3, 23.9)])
    K.pinnacle(x + nx * 1.8, y + ny * 1.8, 23.9, 8.4, 1.5, shaft='stone', top='trim', crockets='trim')

    def at(r):
        return px + nx * r, py + ny * r

    K.flying_buttress(*at(YA + 1.0), 21.8, *at(YN), 27.4, w=0.8, thick=1.0, drop=3.4)
    K.flying_buttress(*at(YA + 1.0), 16.8, *at(YN), 21.6, w=0.7, thick=0.8, drop=2.6)


for s in (-1, 1):
    for x in NAVE_BAYS[1:5] + CHOIR_BAYS[1:3]:
        buttressing(x, 0.0, 0.0, float(s))
for d in (-90.0, -54.0, -18.0, 18.0, 54.0, 90.0):
    buttressing(XE, 0.0, math.cos(math.radians(d)), math.sin(math.radians(d)))

# the radiating chapels round the hemicycle, between the buttresses
for k, d in enumerate((-72.0, -36.0, 0.0, 36.0, 72.0)):
    a = math.radians(d)
    cx, cy = XE + (YA + 0.5) * math.cos(a), (YA + 0.5) * math.sin(a)
    base = PL.p(cx, cy, -0.5)
    lathe(f'chapel{k}', M['lnStone'], [(0.0, 0.0), (2.8 * S, 0.0), (2.8 * S, 10.6 * S), (0.0, 10.6 * S)], base, segs=10)
    lathe(f'chapelCornice{k}', M['lnTrim'], [(2.75 * S, 10.1 * S), (3.15 * S, 10.3 * S), (3.15 * S, 10.8 * S), (0.0, 10.8 * S)], base, segs=10)
    lathe(f'chapelRoof{k}', M['lnSlate'], [(3.1 * S, 10.7 * S), (0.0, 14.4 * S)], base, segs=10)
    for e in (-40.0, 0.0, 40.0):
        b = a + math.radians(e)
        wx, wy = cx + 2.7 * math.cos(b), cy + 2.7 * math.sin(b)
        K.opening('trim', wx, wy, 3.6, 1.4, 5.2, math.cos(b), math.sin(b), 'pointed', 0.3)
        K.opening('glass', wx, wy, 3.9, 0.85, 4.6, math.cos(b), math.sin(b), 'pointed', 0.42)

# ------------------------------------------------------------------ the transept: its arms, gables and roof, its two fronts each with a rose, a gallery and a portal
K.box('stone', XC0, -YX, XC1, YX, -0.5, ZN - 0.02)
K.prism_y('stone', -YX + 0.01, YX - 0.01, [(XC0, ZN - 0.05), (XC1, ZN - 0.05), ((XC0 + XC1) / 2, ZR - 0.6)])
K.prism_y('slate', -YX - 0.6, YX + 0.6, [(XC0 - 0.45, ZN + 0.15), ((XC0 + XC1) / 2, ZR), (XC1 + 0.45, ZN + 0.15), (XC1 + 0.05, ZN + 0.15), ((XC0 + XC1) / 2, ZR - 0.45),
                                       (XC0 - 0.05, ZN + 0.15)])
K.cornice('trim', square(XC0, -YX, XC1, YX), ZN, out=0.7, h=0.9)
TX = (XC0 + XC1) / 2
for s in (-1, 1):
    y = s * YX
    K.rose(TX, y, 20.4, 4.4, 0.0, float(s), M['lnTrim'], M['lnGlass'], spokes=16, name=f'transeptRose{s}')
    xa, xb = (TX - 4.2, TX + 4.2) if s < 0 else (TX + 4.2, TX - 4.2)
    K.row('trim', xa, y, xb, y, 4, 12.4, 1.5, 2.6, 'pointed', 0.3)
    K.portal(TX, y, 0.0, 3.6, 7.2, 0.0, float(s), orders=3, shape='pointed', frame='trim', inner='shade', door='door', gable=4.6, crockets='trim')
    crocket_gable(TX, y, 0.0, float(s), (XC1 - XC0) / 2, ZN, ZR - 0.6)
    for x in (XC0, XC1):                                                            # the corner buttresses and their pinnacles; the arms' own clerestory
        K.buttress(x, y, 0.0, float(s), 2.0, 2.0, ZN - 2.0, steps=3, z0=-0.5)
        K.pinnacle(x, y + s * 0.8, ZN - 2.0, 7.4, 1.6, shaft='stone', top='trim', crockets='trim')
        K.gothic_window(x, s * 18.0, 17.6, 2.8, 9.0, -1.0 if x == XC0 else 1.0, 0.0, lights=2, frame='trim', glass='glass')

# ------------------------------------------------------------------ the west front: the nave's front with the great rose, its gable and turrets
K.box('stone', XF - 1.5, -YN - 1.6, XF, YN + 1.6, -0.5, ZN + 0.5)
K.prism_x('stone', XF - 1.5, XF, [(-YN - 1.6, ZN + 0.45), (YN + 1.6, ZN + 0.45), (0.0, 44.0)])
crocket_gable(XF - 1.5, 0.0, -1.0, 0.0, YN + 1.6, ZN + 0.45, 44.0)
K.rose(XF - 1.5, 0.0, 36.2, 1.9, -1.0, 0.0, M['lnTrim'], M['lnGlass'], spokes=10, name='gableRose')
K.relief('shade', XF - 1.5, 0.0, -1.0, 0.0, -0.1, 0.12, [(-6.9, 16.6), (6.9, 16.6), (6.9, 29.9), (-6.9, 29.9)])
K.rose(XF - 1.5, 0.0, 23.2, 5.9, -1.0, 0.0, M['lnTrim'], M['lnGlass'], spokes=18, name='westRose')
K.box('trim', XF - 2.4, -YN - 1.6, XF - 1.5, YN + 1.6, ZN - 0.4, ZN + 0.1)
K.parapet([(XF - 2.0, YN + 1.5), (XF - 2.0, -YN - 1.5)], ZN + 0.1, h=1.0, spacing=0.9)
for s in (-1, 1):                                                                  # the turrets either side of the gable, with their spirelets
    y = s * (YN + 1.6)
    K.box('stone', XF - 2.9, y - 1.1, XF - 0.6, y + 1.1, -0.5, 37.0)
    base = PL.p(XF - 1.75, y, 37.0)
    lathe(f'turret{s}', M['lnStone'], [(1.2 * S, 0.0), (1.2 * S, 9.0 * S), (0.0, 9.0 * S)], base, segs=8)
    lathe(f'turretCornice{s}', M['lnTrim'], [(1.2 * S, 8.5 * S), (1.5 * S, 8.7 * S), (1.5 * S, 9.3 * S), (0.0, 9.3 * S)], base, segs=8)
    K.spire(XF - 1.75, y, 46.3, 1.35, 7.0, M['lnStone'], sides=8, crockets='trim', finial='stone', name=f'turretSpire{s}')
    for z in (39.0, 43.0):
        K.opening('dark', XF - 2.95, y, z, 0.4, 2.2, -1.0, 0.0, 'rect', 0.3)

# ------------------------------------------------------------------ the porch: three deep portals under crocketed gables, the buttresses between them with their pinnacles, the balustrade, the steps
K.box('stone', XP, -(YT0 + 0.3), XF - 1.4, YT0 + 0.3, -0.5, ZP)
K.box('trim', XP - 0.4, -(YT0 + 0.3), XP, YT0 + 0.3, ZP - 0.7, ZP - 0.1)
K.parapet([(XP + 0.3, YT0 + 0.2), (XP + 0.3, -(YT0 + 0.2))], ZP, h=1.0, spacing=0.9)
PORTALS = [(0.0, 5.6, 10.0, 4, 6.4), (9.8, 4.0, 8.6, 3, 5.4), (-9.8, 4.0, 8.6, 3, 5.4)]
for y, w, h, orders, gable in PORTALS:
    K.portal(XP, y, ZF, w, h, -1.0, 0.0, orders=orders, shape='pointed', frame='trim', inner='shade', door='door', gable=gable, crockets='trim')
    ht = 0.62 * w + 0.3                                                            # the tympanum in the door's head, the lintel, the trumeau
    zt = ZF + h - ht
    K.opening('trim', XP, y, zt, w, ht, -1.0, 0.0, 'pointed', 0.3)
    K.opening('shade', XP, y, zt + ht * 0.36, w * 0.8, 0.18, -1.0, 0.0, 'rect', 0.34)
    K.opening('shade', XP, y, zt - 0.45, w, 0.45, -1.0, 0.0, 'rect', 0.34)
    K.opening('trim', XP, y, ZF, 0.5, zt - 0.45 - ZF, -1.0, 0.0, 'rect', 0.3)
for s in (-1, 1):
    yc = s * 5.5
    K.side_prism('stone', XP, yc, -1.0, 0.0, 1.5, [(-0.3, -0.5), (1.5, -0.5), (1.5, 13.0), (0.7, 14.4), (0.7, 16.2), (-0.3, 16.2)])
    K.pinnacle(XP - 0.2, yc, 16.2, 5.6, 1.4, shaft='stone', top='trim', crockets='trim')
prof = [(XP + 0.2, -0.5), (XP + 0.2, ZF)]
x = XP - 1.0
for k in range(6):
    prof += [(x, ZF - 0.2 * k), (x, ZF - 0.2 * (k + 1))]
    x -= 0.55
prof.append((x + 0.55, -0.5))
K.prism_y('step', -(YT0 + 0.1), YT0 + 0.1, prof)


# ------------------------------------------------------------------ the two towers: buttressed square shafts, their belfries, the octagonal lanterns and the crocketed spires
def tower(s, lantern_top, spire_h):
    y0, y1 = sorted((s * YT0, s * YT1))
    yc, xc = (y0 + y1) / 2, (XT0 + XT1) / 2
    yo = s * YT1
    out = square(XT0, y0, XT1, y1)
    K.box('stone', XT0, y0, XT1, y1, -0.5, 44.0)
    for z in (14.6, 29.0):
        K.string_course('trim', out, z, out=0.3, h=0.4)
    K.cornice('trim', out, 44.0, out=0.7, h=1.0)
    K.parapet([(XT0 + 0.3, y0 + 0.3), (XT1 - 0.3, y0 + 0.3), (XT1 - 0.3, y1 - 0.3), (XT0 + 0.3, y1 - 0.3)], 44.0, closed=True, h=1.1, spacing=0.9)
    for y in (y0 + 0.75, y1 - 0.75):                                                 # the clasping buttresses on the west face and the outer face
        K.buttress(XT0, y, -1.0, 0.0, 1.4, 1.7, 38.0, steps=3, z0=-0.5)
    for x in (XT0 + 0.75, XT1 - 0.75):
        K.buttress(x, yo, 0.0, float(s), 1.4, 1.7, 38.0, steps=3, z0=-0.5)
    for cx in (XT0 + 0.9, XT1 - 0.9):
        for cy in (y0 + 0.9, y1 - 0.9):
            K.pinnacle(cx, cy, 44.0, 5.6, 1.4, shaft='stone', top='trim', crockets='trim')
    for d in (-1.8, 1.8):                                                            # the belfry's gabled windows, west and outer faces
        gabled_window(XT0, yc + d, 30.6, 2.0, 8.8, -1.0, 0.0)
        gabled_window(xc + d, yo, 30.6, 2.0, 8.8, 0.0, float(s))
    K.gothic_window(XT0, yc, 17.0, 2.6, 8.4, -1.0, 0.0, lights=2, frame='trim', glass='glass')
    K.gothic_window(xc, yo, 17.0, 2.6, 8.4, 0.0, float(s), lights=2, frame='trim', glass='glass')
    K.row('shade', XT0, yc + 2.4, XT0, yc - 2.4, 3, 3.0, 1.4, 7.0, 'pointed', 0.3)
    base = PL.p(xc, yc, 44.0)                                                        # the octagonal lantern, its openings, the spire
    lathe(f'lantern{s}', M['lnStone'], [(3.7 * S, 0.0), (3.7 * S, (lantern_top - 44.0) * S), (0.0, (lantern_top - 44.0) * S)], base, segs=8)
    lathe(f'lanternCornice{s}', M['lnTrim'], [(3.7 * S, (lantern_top - 44.6) * S), (4.05 * S, (lantern_top - 44.4) * S), (4.05 * S, (lantern_top - 43.9) * S), (0.0, (lantern_top - 43.9) * S)],
          base, segs=8)
    for k in range(8):
        a = math.radians(22.5 + 45.0 * k)
        K.opening('trim', xc + 3.42 * math.cos(a), yc + 3.42 * math.sin(a), 45.0, 1.7, lantern_top - 47.4, math.cos(a), math.sin(a), 'pointed', 0.32)
        K.opening('dark', xc + 3.42 * math.cos(a), yc + 3.42 * math.sin(a), 45.3, 1.05, lantern_top - 48.0, math.cos(a), math.sin(a), 'pointed', 0.4)
    K.spire(xc, yc, lantern_top + 0.1, 3.2, spire_h, M['lnStone'], sides=8, crockets='trim', finial='cross', finial_mat=M['lnLead'], bands=(0.3, 0.58), band_mat=M['lnTrim'],
            name=f'spire{s}')
    for k in range(8):                                                               # pinnacles round the spire's foot
        a = math.radians(22.5 + 45.0 * k)
        K.pinnacle(xc + 3.6 * math.cos(a), yc + 3.6 * math.sin(a), lantern_top + 0.1, 3.4, 0.7, shaft='stone', top='trim')


tower(-1, 52.0, 19.0)                                                                # the south tower (of the clock), a little the taller
tower(1, 50.0, 18.0)                                                                 # the north tower (of the bells)

# ------------------------------------------------------------------ the trees in stands on the lawns behind the chevet and to the north, the lawns' grass (scenery.py), people
LANDS = Land(base=lambda x, y: 0.0)
CLEAR = [(-43.5, -28.0, 12.5, 28.0), (12.0, -19.5, 48.0, 19.5)]


def keep_clear(x, y, r):
    xm, ym, rm = x / S + OX, y / S + OY, r / S
    return any(x0 - rm < xm < x1 + rm and y0 - rm < ym < y1 + rm for x0, y0, x1, y1 in CLEAR) or sample(GF, xm, ym) < 0.5


WOODS = ('#4f7a34', '#5e8b3c', '#46702f')
for k, (cx, cy, r) in enumerate(((28.0, -30.0, 6.0), (44.0, -20.0, 5.0), (46.0, 18.0, 5.5), (30.0, 30.0, 6.5), (6.0, 40.0, 6.0), (-16.0, 40.0, 5.5), (-22.0, -33.0, 3.8), (0.0, -42.0, 3.8))):
    wood(LANDS, ((cx - OX) * S, (cy - OY) * S, r * S), kind='broadleaf', size=2.6 * S, density=1.4, cap=90, seed=50 + k, colours=WOODS, gaps=0.06, edge=0.2, avoid=keep_clear)
grass_drifts(LANDS, None, size=0.6 * S, density=1.6, cap=1400, seed=59, colours=('#78a042', '#8dac52', '#68903c'), avoid=keep_clear)
SPOTS = [(-46.0, -6.0), (-47.0, 3.5), (-44.5, 10.5), (-43.0, -15.0), (-47.5, -2.0), (-36.0, -24.0), (-20.0, -21.0), (-6.0, -24.5), (16.0, -24.0), (-44.0, 19.0),
         (-28.0, -19.5), (-12.0, -23.5), (7.0, -25.5), (-40.0, -19.0), (-31.0, -24.5)]
K.people([(x, y, 0.0) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1255)
K.build({'stone': M['lnStone'], 'shade': M['lnShade'], 'trim': M['lnTrim'], 'slate': M['lnSlate'], 'lead': M['lnLead'], 'glass': M['lnGlass'],
         'dark': M['lnDark'], 'door': M['lnDoor'], 'step': M['lnStep']}, name='leon')

# turned so the west front looks at the camera and the long south side with its flying buttresses runs off behind it
R = Matrix.Rotation(math.radians(25.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('camino-de-santiago-leon-cathedral')
