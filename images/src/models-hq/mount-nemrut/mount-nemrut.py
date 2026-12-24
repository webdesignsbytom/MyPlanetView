# Mount Nemrut in the high-quality look (hq.py, parts.py), laid out in metres. Only the summit's east
# terrace, cut out like a museum model, no mountain: the long stepped podium of big limestone blocks
# and on it the row of colossal seated figures, built of courses of huge blocks and worn to simple
# headless masses, a lion and an eagle at each end, Antiochus, Commagene, Zeus, Apollo and Heracles
# between them; their great fallen heads set out on the ground in front, simple and large, with big
# eyes, heavy brows and noses, beards on Zeus and Heracles, the tall tiaras, Apollo's cap, the crown of
# fruit and Heracles's curls, the lions' manes and the eagles' beaks; the stepped fire altar, a row of
# broken stelae on their bases, the trodden path and visitors; behind, the foot of the low tumulus of
# loose white chippings rising to the back.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P mount-nemrut.py -- mount-nemrut-1024.png 1024 mount-nemrut.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *


def weathered(mat, coats):
    """Weathering over a material's own colour: each coat (noise scale, stretch up the stone, from, to,
    most, colour) mixes its colour in where the noise is high; a stretch over 1 draws streaks down."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    base = n['Principled BSDF'].inputs['Base Color']
    colour = base.links[0].from_socket
    for scale, stretch, lo, hi, most, tint in coats:
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale, scale, scale / stretch)
        l.new(coord.outputs['Object'], mp.inputs['Vector'])
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0
        tex.inputs['Detail'].default_value = 5.0
        l.new(mp.outputs['Vector'], tex.inputs['Vector'])
        span = n.new('ShaderNodeMapRange')
        span.inputs['From Min'].default_value = lo
        span.inputs['From Max'].default_value = hi
        span.inputs['To Max'].default_value = most
        l.new(tex.outputs['Fac'], span.inputs['Value'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        l.new(span.outputs['Result'], mix.inputs[0])
        l.new(colour, mix.inputs[6])
        mix.inputs[7].default_value = lin(tint)
        colour = mix.outputs[2]
    l.new(colour, base)
    return mat


setup(base=False)
PL = Plan(0.085, origin=(0.0, 1.0))
S = PL.S
COATS = ((9.0, 6.0, 0.55, 0.74, 0.65, '#837c72'), (5.0, 1.0, 0.4, 0.7, 0.45, '#dac6a3'), (16.0, 1.0, 0.64, 0.78, 0.3, '#9c9a8e'))
M['nmBody'] = cavity(weathered(banded(material('nmBody', '#c8b08c', 0.9, vary='#b89f7c', vary_scale=6, bump=1.0, bump_scale=35), 'Z', 0.314 / (0.6 * S),
                                      strength=0.25), COATS), 0.1, 0.35)
M['nmHead'] = cavity(weathered(material('nmHead', '#d0c3aa', 0.9, vary='#c2b49a', vary_scale=6, bump=1.0, bump_scale=40), COATS), 0.08, 0.38)
for key, base, vary in (('nmBlockA', '#c4ab88', '#b69e7c'), ('nmBlockB', '#b9a07e', '#ab9373'), ('nmBlockC', '#cdb694', '#bfa887'),
                        ('nmCore', '#a38f72', '#978468')):
    M[key] = cavity(weathered(material(key, base, 0.9, vary=vary, vary_scale=7, bump=0.9, bump_scale=40), COATS), 0.08, 0.4)
BLOCKS = [M['nmBlockA'], M['nmBlockB'], M['nmBlockC']]
M['nmGround'] = material('nmGround', '#7b7165', 0.95, vary='#6c6357', vary_scale=18, bump=1.2, bump_scale=400)
M['nmPath'] = material('nmPath', '#9d907c', 0.95, vary='#918470', vary_scale=30, bump=0.6, bump_scale=500)
M['nmGravel'] = cavity(weathered(material('nmGravel', '#c9c4b9', 0.95, vary='#b6b0a4', vary_scale=40, bump=2.5, bump_scale=300),
                              ((80.0, 1.0, 0.45, 0.62, 0.7, '#959084'), (140.0, 1.0, 0.58, 0.72, 0.6, '#e9e5dd'))), 0.02, 0.55)
M['nmRock'] = material('nmRock', '#6f665b', 0.9, vary='#62594f', vary_scale=20, bump=1.2, bump_scale=120)
M['nmStone'] = material('nmStone', '#6c645a', 0.85, vary='#7c7469', vary_scale=40, bump=0.8, bump_scale=200)
M['nmChip'] = material('nmChip', '#8f897d', 0.9, vary='#a09a8e', vary_scale=40, bump=1.0, bump_scale=200)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


MOUND, FOOT = (0.0, 40.0), 32.0                    # the tumulus: its middle far behind, the radius of its foot
PATHS = [((-14.0, -12.5), (-4.0, -7.6)), ((-4.0, -7.6), (10.0, -7.4)), ((-4.0, -7.6), (-11.5, -6.0))]


def tumulus(mx, my):
    t = max(0.0, FOOT - math.hypot(mx - MOUND[0], my - MOUND[1]))
    return (0.33 * t + 0.15 * math.sin(1.3 * mx + 0.4) * math.sin(1.1 * my)) * smooth(t / 4.0)


def ground(mx, my):
    """The rocky terrace, nearly flat, and the foot of the tumulus rising behind it."""
    return 0.08 * math.sin(0.35 * mx + 0.6) * math.sin(0.3 * my) + tumulus(mx, my)


def path_distance(mx, my):
    best = 99.0
    for (ax, ay), (bx, by) in PATHS:
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((mx - ax) * dx + (my - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(mx - ax - dx * t, my - ay - dy * t))
    return best


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if tumulus(mx, my) > 0.04:
        return 2
    if path_distance(mx, my) < 1.0 + 0.2 * math.sin(0.9 * mx + my):
        return 1
    if nz < 0.85 or math.sin(0.7 * mx + 1.3) * math.sin(0.55 * my + 0.4) > 0.8:
        return 3
    return 0


NAMES = ['nmGround', 'nmPath', 'nmGravel', 'nmRock']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=300, segs=900, side=3)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(62)


def worn(mat, cx, cy, z0, z1, w0, d0, w1, d1, bite=0.12, dome=0.25, rows=5, a=0.0, lean=(0.0, 0.0), oval=0.22):
    """A block worn soft by weather: rounded rings from z0 (w0 wide, d0 deep) to z1 (w1, d1), turned by
    a (radians), the top's middle moved by `lean`, the edges eaten unevenly by up to `bite` metres and the
    top rounded `dome` metres higher; `oval` from a box's corners (0) to an oval (1)."""
    ph = rnd.uniform(0.0, 6.0)
    ca, sa = math.cos(a), math.sin(a)

    def ring(ex, ey, z, j, t):
        pts = []
        for i in range(40):
            u = 2 * math.pi * i / 40
            c, s = math.cos(u), math.sin(u)
            lam = min(ex / max(abs(c), 1e-6), ey / max(abs(s), 1e-6))
            ox, oy = ((1 - oval) * lam + oval * ex) * c, ((1 - oval) * lam + oval * ey) * s
            nz = 0.55 * math.sin(1.9 * i + 2.7 * j + ph) + 0.45 * math.sin(5.3 * i - 1.1 * j + 2 * ph)
            f = 1.0 - bite * (0.6 + 0.4 * nz) / max(math.hypot(ox, oy), 0.3)
            pts.append(PL.p(cx + lean[0] * t + (ox * ca - oy * sa) * f, cy + lean[1] * t + (ox * sa + oy * ca) * f, z))
        return pts
    rings = [ring((w0 + (w1 - w0) * j / rows) / 2, (d0 + (d1 - d0) * j / rows) / 2, z0 + (z1 - z0) * j / rows, j, j / rows) for j in range(rows + 1)]
    rings += [ring(0.42 * w1, 0.42 * d1, z1 + 0.6 * dome, rows + 1, 1.0), ring(0.24 * w1, 0.24 * d1, z1 + dome, rows + 2, 1.0)]
    loft(f'worn{len(bpy.data.objects)}', mat, rings)


def face_blocks(ox, oy, ux, uy, nx, ny, length, za, zb, first):
    """A course of big blocks along a face from (ox, oy) for `length` metres (u along it, n out of it):
    different lengths and stones, some a little proud, some with a corner chipped, now and then one gone."""
    u, k = 0.0, 0
    while u < length - 0.3:
        size = first if k == 0 else rnd.uniform(1.4, 3.2)
        size = length - u if length - u - size < 1.0 else size
        if 0 < k and u + size < length and rnd.random() < 0.07:
            u, k = u + size + 0.04, k + 1
            continue
        o = rnd.uniform(0.0, 0.05)
        pts = [(u, o), (u + size, o), (u + size, -0.35), (u, -0.35)]
        if rnd.random() < 0.45:
            c = rnd.uniform(0.12, 0.28)
            pts = [(u, o), (u + size - c, o), (u + size, o - c), (u + size, -0.35), (u, -0.35)]
        K.solid(rnd.choice(('blockA', 'blockB', 'blockC')), [(ox + ux * a + nx * b, oy + uy * a + ny * b) for a, b in pts], za, zb - rnd.uniform(0.0, 0.06))
        u, k = u + size + 0.04, k + 1


def disc(u, z, r, n=12):
    return [(u + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ------------------------------------------------------------------ the podium and the row of seated figures
ZP = 2.0                                            # the podium's top
KINDS = [('lion', 1.9, 0.0), ('eagle', 1.6, 0.0), ('god', 3.4, 6.4), ('god', 3.4, 5.8), ('zeus', 3.9, 7.0), ('god', 3.4, 6.2), ('god', 3.4, 5.6),
         ('eagle', 1.6, 0.0), ('lion', 1.9, 0.0)]           # left to right: what, how wide, how high the headless body stands
SPAN = sum(spec[1] for spec in KINDS) + 0.45 * (len(KINDS) - 1)
ROW, x = [], -SPAN / 2
for kind, w, top in KINDS:
    ROW.append((kind, x + w / 2, w, top))
    x += w + 0.45
for x0, y0, za, zb in ((-SPAN / 2 - 0.9, -0.6, -0.3, 1.0), (-SPAN / 2 - 0.4, 0.4, 1.0, ZP)):
    K.box('core', x0 + 0.33, y0 + 0.33, -x0, 6.6, za, zb)
    face_blocks(x0, y0, 1, 0, 0, -1, -2 * x0, za, zb, rnd.uniform(1.0, 2.4))
    face_blocks(x0, 6.6, 0, -1, -1, 0, 6.6 - y0, za, zb, rnd.uniform(1.6, 2.6))

B = M['nmBody']
for kind, cx, w, top in ROW:
    if kind == 'lion':                              # seated lion, headless: haunches, chest and forepaws
        worn(B, cx, 4.5, ZP, ZP + 1.7, w, 3.0, w - 0.2, 2.8, dome=0.4, oval=0.55)
        worn(B, cx, 2.6, ZP, ZP + 3.3, w - 0.3, 1.5, w - 0.7, 1.2, dome=0.45, oval=0.55)
        worn(B, cx, 1.4, ZP, ZP + 0.55, w - 0.2, 1.1, w - 0.3, 1.0, bite=0.08, dome=0.15, oval=0.5)
    elif kind == 'eagle':                           # the eagle standing on its block, wings folded, headless
        K.box('core', cx - 1.0, 2.4, cx + 1.0, 4.8, ZP, ZP + 0.4)
        worn(B, cx, 3.6, ZP + 0.4, ZP + 3.1, 1.5, 1.5, 1.8, 1.4, dome=0.55, oval=0.6)
        worn(B, cx, 4.6, ZP + 0.4, ZP + 1.3, 1.0, 0.8, 0.8, 0.6, bite=0.06, dome=0.15, oval=0.5)
    else:                                           # a god on his throne, the head gone: one worn mass of a body
        worn(B, cx, 3.9, ZP, ZP + 2.3, w, 3.4, w - 0.1, 3.3, bite=0.12, dome=0.1, oval=0.3)              # the throne
        worn(B, cx, 1.3, ZP, ZP + 0.45, w * 0.8, 1.5, w * 0.76, 1.4, bite=0.1, dome=0.12, oval=0.5)        # the feet
        worn(B, cx, 1.55, ZP + 0.3, ZP + 2.55, w * 0.74, 1.1, w * 0.72, 1.05, bite=0.1, dome=0.45, oval=0.7)  # the shins, the knees
        worn(B, cx, 2.9, ZP + 2.15, ZP + 3.15, w * 0.8, 3.4, w * 0.78, 3.2, bite=0.12, dome=0.4, oval=0.7)   # the lap
        worn(B, cx, 4.0, ZP + 2.9, ZP + top, w * 0.64, 2.7, w * 0.78, 2.3, bite=0.22, dome=0.8, rows=7, oval=0.75,
             lean=(rnd.uniform(-0.2, 0.2), -0.15))                                                             # the body


# ------------------------------------------------------------------ the fallen heads on the ground in front
HS = 1.3                                            # the heads drawn a little larger than life, so they read on the map


def sculpt(mat, x, y, z, a, spec, bite, chips):
    """A rounded sculpted mass (a head) from rings of (height, half width, half depth, forward), each an
    oval with softened sides, facing a; its surface worn unevenly by `bite` and dented by chips
    (angle round from the front, height, depth)."""
    nx, ny = math.sin(a), -math.cos(a)
    ph = rnd.uniform(0.0, 6.0)
    rings = []
    for j, (h, hw, hd, fw) in enumerate(spec):
        ring = []
        for i in range(40):
            u = 2 * math.pi * i / 40
            c, s = math.cos(u), math.sin(u)
            lam = min(hw / max(abs(c), 1e-6), hd / max(abs(s), 1e-6))
            ox, oy = (0.3 * lam + 0.7 * hw) * c, (0.3 * lam + 0.7 * hd) * s
            k = 1.0 - bite * (0.5 + 0.5 * math.sin(2.3 * i + 1.7 * j + ph)) / max(math.hypot(ox, oy), 0.2)
            for ca, ch, cd in chips:
                k -= cd * max(0.0, 1.0 - abs(math.atan2(math.sin(u - ca), math.cos(u - ca))) / 0.5) * max(0.0, 1.0 - abs(h - ch) / 0.35)
            ox, oy = ox * k, oy * k + fw
            ring.append(PL.p(x - ny * ox + nx * oy, y + nx * ox + ny * oy, z + h))
        rings.append(ring)
    loft(f'head{len(bpy.data.objects)}', mat, rings)


GOD = [(0.0, 0.5, 0.55, 0.05), (0.25, 0.66, 0.66, 0.08), (0.6, 0.82, 0.78, 0.06), (0.95, 0.88, 0.82, 0.03), (1.3, 0.88, 0.83, 0.0),
       (1.6, 0.84, 0.8, -0.02), (1.85, 0.74, 0.72, -0.03), (2.05, 0.56, 0.56, -0.04), (2.2, 0.3, 0.3, -0.04), (2.26, 0.06, 0.06, -0.04)]
BEAST = [(0.0, 0.55, 0.6, 0.05), (0.3, 0.7, 0.74, 0.06), (0.7, 0.76, 0.8, 0.04), (1.1, 0.74, 0.78, 0.0), (1.45, 0.62, 0.66, -0.03),
         (1.7, 0.4, 0.44, -0.04), (1.82, 0.08, 0.08, -0.04)]


def head(kind, x, y, turn):
    """A fallen head on the ground, facing turn degrees off -y (sizes in metres before HS): a rounded
    mass with softly carved features, the nose often broken, chipped here and there."""
    a = math.radians(turn)
    nx, ny = math.sin(a), -math.cos(a)
    z = ground(x, y) - 0.1
    chips = [(ca, rnd.uniform(0.4, 1.8), rnd.uniform(0.08, 0.14)) for ca in (rnd.uniform(-2.5, 0.0), rnd.uniform(0.0, 2.5))]
    spec = GOD if kind not in ('lion', 'eagle') else BEAST
    sculpt(M['nmHead'], x, y, z, a, [(h * HS, hw * HS, hd * HS, fw * HS) for h, hw, hd, fw in spec], 0.04 * HS, [(ca, ch * HS, cd) for ca, ch, cd in chips])

    def lump(u, h, out, r, squat):
        """A soft carved lump at u across the face and h up it, `out` metres proud of the front."""
        front = max(r[2] + r[3] for r in spec if abs(r[0] - h) < 0.36) - 0.35 * u * u / 0.88
        K.blob('head', x + (-ny * u + nx * (front + out - r)) * HS, y + (nx * u + ny * (front + out - r)) * HS, z + h * HS, r * HS, squat)

    def mass(fx, z0, z1, w0, d0, w1, d1, dome, lean=0.0):
        worn(M['nmHead'], x + nx * fx * HS, y + ny * fx * HS, z + z0 * HS, z + z1 * HS, w0 * HS, d0 * HS, w1 * HS, d1 * HS, bite=0.04 * HS,
             dome=dome * HS, rows=4, a=a, lean=(nx * lean * HS, ny * lean * HS), oval=0.6)
    if kind == 'lion':
        for u in (-0.17, 0.17):                     # the muzzle and the nose
            lump(u, 0.55, 0.3, 0.26, 0.8)
        lump(0.0, 0.8, 0.28, 0.17, 0.7)
        for s in (-1.0, 1.0):
            lump(s * 0.3, 1.18, 0.06, 0.12, 0.75)
        for k in range(9):                          # the mane round the face
            t = math.radians(-25.0 + 230.0 * k / 8)
            K.blob('head', x + (-ny * 0.98 * math.cos(t) + nx * 0.15) * HS, y + (nx * 0.98 * math.cos(t) + ny * 0.15) * HS,
                   z + (0.95 + 0.92 * math.sin(t)) * HS, 0.38 * HS, 1.0)
        return
    if kind == 'eagle':
        K.side_prism('head', x + nx * 0.6 * HS, y + ny * 0.6 * HS, nx, ny, 0.4 * HS,
                     [(d * HS, z + v * HS) for d, v in ((0.0, 1.1), (0.45, 1.02), (0.7, 0.8), (0.62, 0.55), (0.0, 0.6))])
        for s in (-1.0, 1.0):
            lump(s * 0.42, 1.2, 0.04, 0.14, 0.8)
        return
    for s in (-1.0, 1.0):                           # brows, eyes and lips, softly carved
        lump(s * 0.2, 1.46, 0.08, 0.21, 0.55)
        lump(s * 0.47, 1.43, 0.05, 0.19, 0.55)
        lump(s * 0.33, 1.22, 0.06, 0.19, 0.7)
    if rnd.random() < 0.6:                          # the nose, often broken off
        lump(0.0, 1.2, 0.12, 0.17, 0.9)
        lump(0.0, 1.02, 0.08, 0.15, 0.6)
    else:
        for h, r in ((1.22, 0.15), (1.05, 0.17), (0.9, 0.18)):
            lump(0.0, h, 0.24, r, 1.0)
    if kind in ('zeus', 'heracles'):                # the beard, a rounded mass, under a moustache
        mass(0.62, 0.0, 0.8, 1.3, 0.62, 1.4, 0.6, 0.18)
        for u in (-0.2, 0.2):
            lump(u, 0.8, 0.3, 0.17, 0.55)
    else:
        lump(-0.12, 0.66, 0.07, 0.16, 0.5)
        lump(0.12, 0.66, 0.07, 0.16, 0.5)
        lump(0.0, 0.56, 0.07, 0.17, 0.45)
    if kind in ('antiochus', 'zeus'):               # the tall tiara over a band
        mass(0.0, 1.75, 2.1, 1.9, 1.8, 1.92, 1.82, 0.05)
        mass(-0.1, 2.05, 3.4, 1.8, 1.7, 1.05, 1.0, 0.4, lean=-0.25)
    elif kind == 'apollo':                          # the soft cap, its tip falling forward
        mass(0.0, 1.8, 3.0, 1.85, 1.75, 0.6, 0.55, 0.3, lean=0.55)
    elif kind == 'tyche':                           # the crown of fruit and grain
        mass(0.0, 1.85, 2.3, 1.8, 1.7, 1.95, 1.8, 0.06)
        for k in range(7):
            t = 2 * math.pi * k / 7
            K.blob('head', x + 0.62 * math.cos(t) * HS, y + 0.58 * math.sin(t) * HS, z + 2.42 * HS, 0.27 * HS, 0.9)
        K.blob('head', x, y, z + 2.55 * HS, 0.3 * HS, 0.9)
    else:                                           # Heracles's curls
        for k in range(10):
            t = 2 * math.pi * k / 10
            r = 0.55 if k % 2 else 0.3
            K.blob('head', x + (r * math.cos(t) - nx * 0.1) * HS, y + (r * math.sin(t) - ny * 0.1) * HS, z + (2.1 + 0.08 * (k % 3)) * HS, 0.28 * HS, 0.85)


NAMES_TURNS = (('lion', 12.0), ('eagle', -8.0), ('antiochus', 6.0), ('tyche', -5.0), ('zeus', 3.0), ('apollo', -6.0), ('heracles', 8.0),
               ('eagle', -10.0), ('lion', -14.0))
for (kind, turn), spot in zip(NAMES_TURNS, ROW):
    head(kind, spot[1], -3.9 + 0.35 * math.sin(1.7 * spot[1]), turn - 12.0)      # turned a little more to the camera

# ------------------------------------------------------------------ the fire altar, the stelae, fallen stones
za = ground(-8.0, -9.6)
for k, half in enumerate((2.4, 1.75, 1.1)):
    K.box(('blockA', 'blockB', 'blockC')[k], -8.0 - half, -9.6 - half, -8.0 + half, -9.6 + half, za - 0.3 + 0.65 * k, za + 0.65 * (k + 1))
for k, top in enumerate((2.6, 1.4, 2.3, 1.7)):
    sy = -2.6 - 2.2 * k
    zs = ground(12.6, sy)
    K.box('core', 12.0, sy - 0.95, 13.2, sy + 0.95, zs - 0.2, zs + 0.45)
    worn(rnd.choice(BLOCKS), 12.6, sy, zs + 0.45, zs + 0.45 + top, 0.35, 1.55, 0.33, 1.5, bite=0.05, dome=0.08, rows=3)
    K.relief('blockB', 12.42, sy, -1.0, 0.0, 0.0, 0.05, [(-0.68, zs + 0.6), (0.68, zs + 0.6), (0.68, zs + 0.38 + top), (-0.68, zs + 0.38 + top)])
for x, y, w, d, h, t in ((-2.6, -11.0, 1.6, 0.9, 0.7, 0.4), (4.0, -12.0, 1.2, 1.0, 0.6, -0.3), (-12.4, -6.0, 1.4, 0.8, 0.6, 0.9),
                         (8.0, -10.6, 1.3, 0.8, 0.5, 0.2)):
    K.turned_box(rnd.choice(('blockA', 'blockB')), x, y, w, d, ground(x, y) - 0.15, ground(x, y) + h, t)

STONES, CHIPS, tries = [], [], 0                  # stones on the terrace, larger chips on the tumulus
while tries < 2600:
    tries += 1
    x, y = rnd.uniform(-16.0, 16.0), rnd.uniform(-16.0, 18.0)
    r = rnd.uniform(0.05, 0.17)
    if PL.r(x, y) > PL.reach - 0.6:
        continue
    if tumulus(x, y) > 0.2:
        if r > 0.14:                                # only the few larger rocks; the chippings are in the gravel's grain
            CHIPS.append((PL.p(x, y, ground(x, y) + 0.2 * r), 2.2 * r * S, 0.5))
    elif not (abs(x) < SPAN / 2 + 1.2 and -6.6 < y < 7.0 or abs(x + 8.0) < 2.8 and abs(y + 9.6) < 2.8 or abs(x - 12.6) < 1.1 and -10.0 < y < -1.4):
        STONES.append((PL.p(x, y, ground(x, y) + 0.2 * r), r * S, 0.6))
blob_cloud('stones', M['nmStone'], STONES, subdivisions=1)
blob_cloud('chips', M['nmChip'], CHIPS, subdivisions=1)

SPOTS = []
for x, y in ((-3.6, -8.0), (-2.0, -8.6), (2.6, -7.3), (6.8, -8.2), (-9.8, -5.6), (0.8, -12.2)):
    SPOTS.append((x, y, ground(x, y)))
K.people(SPOTS, PL.people_scale(1.0), seed=62)
K.build({'head': M['nmHead'], 'core': M['nmCore'], 'blockA': M['nmBlockA'], 'blockB': M['nmBlockB'], 'blockC': M['nmBlockC']})

# turned a little, so the heads look towards the camera
R_TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('mount-nemrut')
