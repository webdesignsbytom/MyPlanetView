# The Magnetic South Pole in the high-quality look (hq.py, parts.py, scenery.py): the barber's pole, white
# with its red band winding up it standing proud, on the biggest of the ice floes, and on it the big
# blue sign reading MAGNETIC SOUTH POLE in raised letters inside a raised frame and the yellow arrow
# reading IT MOVED, both fixed on upside down. The sea off Adelie Land round it, the floes with their
# blue-white sides and pale skirts of ice under the water, brash ice afloat between them.
# Run: blender -b --factory-startup -P magnetic-south-pole.py -- magnetic-south-pole-1024.png 1024 magnetic-south-pole.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
TA = -math.radians(32.0)                                  # a frame turned by TA has its -y toward the camera


def nz(x, y, f=1.0, s=0.29):
    return mnoise.noise(Vector((x * f, y * f, s)))


def seg_dist(x, y, line):
    best = 9.0
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


FONT = None
for _f in ('C:/Windows/Fonts/ariblk.ttf', 'C:/Windows/Fonts/arialbd.ttf'):
    if os.path.exists(_f):
        FONT = bpy.data.fonts.load(_f)
        break

PM = {'red': material('poRed', '#c8302c', 0.4, vary='#bb2a27', vary_scale=20.0),
      'white': material('poWhite', '#f6f3ec', 0.4),
      'board': material('poBoard', '#1d3a70', 0.45, vary='#1a3566', vary_scale=30.0, bump=0.1, bump_scale=200.0),
      'letter': material('poLetter', '#fbf8f0', 0.35),
      'iron': material('poIron', '#4a4f55', 0.45, metallic=0.6),
      'gold': material('poGold', '#d9ac45', 0.25, metallic=0.9),
      'chrome': material('poChrome', '#eef2f5', 0.06, metallic=1.0),
      'ice': material('poIce', '#bfe2f0', 0.25, vary='#a9d6ea', vary_scale=12.0, bump=0.2, bump_scale=90.0, sss=0.15),
      'bear': material('poBear', '#efe2c0', 0.85, vary='#e4d3ab', vary_scale=40.0, bump=0.25, bump_scale=260.0, sss=0.05),
      'black': material('poBlack', '#1d1c1b', 0.4)}


def ellipsoid(bm, m, c, r, rot=None, segs=18, rings=10):
    """An ellipsoid of radii r at c (turned by rot), placed by the matrix m, into bm."""
    g = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    M = m @ Matrix.Translation(c) @ (rot if rot is not None else Matrix.Identity(4)) @ Matrix.Diagonal((r[0], r[1], r[2], 1.0))
    bmesh.ops.transform(bm, matrix=M, verts=g['verts'])


def striped_pole(x, y, z0, h, r=0.055, turns=7.0, top='gold', ball=0.075):
    """The barber's pole: white, a red band winding up it standing proud, a collar at its foot and a
    ball on top."""
    cylinder('pole', PM['white'], r, h, (x, y, z0), segs=48)
    bm = bmesh.new()
    steps = int(turns * 40)
    w = (h - 0.08) / (turns + 0.5) * 0.48
    rings = []
    for j in range(steps + 1):
        a = 2 * math.pi * turns * j / steps
        z = z0 + 0.04 + (h - 0.08 - w) * j / steps
        c, s_ = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((x + c * rr, y + s_ * rr, zz)) for rr, zz in ((r - 0.003, z), (r + 0.007, z + 0.004), (r + 0.007, z + w - 0.004), (r - 0.003, z + w))])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish('poleBand', bm, PM['red'])
    lathe('poleFoot', PM['white'], [(r + 0.04, 0.0), (r + 0.04, 0.035), (r + 0.02, 0.06), (r + 0.012, 0.075), (r - 0.002, 0.08)], (x, y, z0), segs=48, smooth=True)
    lathe('poleCap', PM['white'], [(r - 0.002, 0.0), (r + 0.018, 0.012), (r + 0.018, 0.04), (0.02, 0.055)], (x, y, z0 + h - 0.01), segs=48, smooth=True)
    bm = bmesh.new()
    ellipsoid(bm, Matrix.Identity(4), (x, y, z0 + h + 0.04 + ball * 0.9), (ball, ball, ball), segs=32, rings=16)
    finish('poleBall', bm, PM[top], smooth_all=True)


def rounded(w, h, rr, n=4):
    pts = []
    for cx, cy, a0 in ((w / 2 - rr, -h / 2 + rr, -math.pi / 2), (w / 2 - rr, h / 2 - rr, 0.0), (-w / 2 + rr, h / 2 - rr, math.pi / 2), (-w / 2 + rr, -h / 2 + rr, math.pi)):
        for j in range(n + 1):
            a = a0 + (math.pi / 2) * j / n
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def arrow_outline(w, h, way):
    pts = [(-w / 2, -h / 2), (w / 2 - h * 0.55, -h / 2), (w / 2, 0.0), (w / 2 - h * 0.55, h / 2), (-w / 2, h / 2)]
    return [(u * way, v) for u, v in pts] if way > 0 else [(u * way, v) for u, v in reversed(pts)]


def sign(name, M, outline, t, lines, frame=0.035, board='board', letter='letter'):
    """A sign board placed by M (its front toward local -y, u along x, v up z): the panel, a raised frame
    round its edge, lines of raised letters (text, v, cap height, widest)."""
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(M @ Vector((u, -t / 2, v))) for u, v in outline], [bm.verts.new(M @ Vector((u, t / 2, v))) for u, v in outline])
    finish(name + 'Board', bm, PM[board], bevel=0.004, smooth_sides=False)
    inner = offset_outline(outline, -frame)
    bm = bmesh.new()
    n = len(outline)
    for k in range(n):
        j = (k + 1) % n
        quad = [outline[k], outline[j], inner[j], inner[k]]
        add_prism(bm, [bm.verts.new(M @ Vector((u, -t / 2 - 0.016, v))) for u, v in quad], [bm.verts.new(M @ Vector((u, -t / 2 + 0.002, v))) for u, v in quad])
    finish(name + 'Frame', bm, PM[letter], bevel=0.003, smooth_sides=False)
    for k, (text, v, cap, widest) in enumerate(lines):
        cu = bpy.data.curves.new(f'{name}Text{k}', 'FONT')
        cu.body = text
        if FONT is not None:
            cu.font = FONT
        cu.align_x, cu.align_y = 'CENTER', 'CENTER'
        cu.size = 1.0
        ob = bpy.data.objects.new(f'{name}Text{k}', cu)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(PM[letter])
        bpy.context.view_layer.update()
        kk = min(cap / max(ob.dimensions.y, 1e-6), widest / max(ob.dimensions.x, 1e-6))
        cu.extrude = 0.011 / kk
        cu.bevel_depth = 0.0025 / kk
        cu.bevel_resolution = 1
        ob.matrix_world = M @ Matrix.Translation((0.0, -t / 2 - 0.0095, v)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Diagonal((kk, kk, kk, 1.0))


def mount(name, x, y, r, M, t, vs, back=0.0):
    """Clamps round the pole and the brackets from them to the sign's back."""
    for k, v in enumerate(vs):
        p = M @ Vector((back, t / 2 - 0.004, v))
        annulus(f'{name}Clamp{k}', PM['iron'], r + 0.014, r - 0.006, p.z - 0.022, p.z + 0.022, segs=32, center=(x, y))
        bar(f'{name}Bracket{k}', PM['iron'], (x, y, p.z), (p.x, p.y, p.z), 0.026, bevel=0.003)


def board_matrix(x, y, z, a, off, upside=False, along=0.0):
    """The sign's frame: on the pole at (x, y), its centre `off` in front of the pole's axis and `along` to
    the side, at height z, its front turned to face a; turned over (upside down) when told."""
    R = Matrix.Rotation(a, 4, 'Z')
    c = Vector((x, y, z)) + R @ Vector((along, -off, 0.0))
    return Matrix.Translation(c) @ R @ (Matrix.Rotation(math.pi, 4, 'Y') if upside else Matrix.Identity(4))


def bear(x, y, z, heading, k=0.28, look=0.55):
    """A polar bear sculpted as one smooth body (metaball elements melting into one another), in metres
    and drawn k tile units to the metre: the long tapering neck raised `look` radians, the low wedge of a
    head with its long muzzle, small round ears set back, the shoulders' hump, the rump higher than the
    shoulders, a short tail; four thick legs walking, the near front paw forward, broad flat paws planted
    on the snow. A black nose pad and dark eyes. Warm cream-white fur with a sheen."""
    mb = bpy.data.metaballs.new('bear')
    mb.resolution = 0.05
    mb.render_resolution = 0.022
    mb.threshold = 0.6

    def ball(p, r, stiff=2.0):
        e = mb.elements.new(type='BALL')
        e.co, e.radius, e.stiffness = p, r, stiff
        return e

    def capsule(p0, p1, r, stiff=2.0):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        e = mb.elements.new(type='CAPSULE')
        e.co, e.radius, e.stiffness = (p0 + p1) / 2, r, stiff
        e.size_x = d.length / 2
        e.rotation = d.normalized().to_track_quat('X', 'Z')
        return e

    # the body: rump, barrel, shoulders with their hump, the belly
    ball((-0.62, 0.0, 0.9), 0.5)
    capsule((-0.5, 0.0, 0.82), (0.3, 0.0, 0.8), 0.5)
    ball((0.28, 0.0, 0.84), 0.5)
    ball((0.16, 0.0, 1.0), 0.3)
    ball((-0.15, 0.0, 0.66), 0.44)
    ball((-0.98, 0.0, 0.96), 0.12)                          # the tail
    # the neck, raised, tapering to the head; the head a low wedge running into a long muzzle
    c, s_ = math.cos(look), math.sin(look)
    base = Vector((0.5, 0.0, 0.92))
    along = Vector((c, 0.0, s_))
    capsule(base, base + along * 0.45, 0.32, 1.6)
    neck_end = base + along * 0.5
    hc, hs = math.cos(look * 0.55), math.sin(look * 0.55)
    hdir = Vector((hc, 0.0, hs))
    up = Vector((-hs, 0.0, hc))
    head = neck_end + hdir * 0.12 + up * 0.03
    ball(head, 0.3)
    capsule(head + hdir * 0.08 - up * 0.03, head + hdir * 0.36 - up * 0.06, 0.15)
    for sy in (-1.0, 1.0):
        ball(head - hdir * 0.06 + up * 0.17 + Vector((0.0, sy * 0.11, 0.0)), 0.085)
    # the legs: walking, the near front paw forward
    LEGS = ((0.42, 0.17, 0.14), (0.22, -0.17, -0.06), (-0.62, 0.17, -0.1), (-0.48, -0.17, 0.1))
    for lx, ly, step in LEGS:
        top = Vector((lx, ly, 0.72))
        foot = Vector((lx + step, ly, 0.1))
        capsule(top, foot, 0.19, 2.2)
        ball((top + foot) / 2 + Vector((0.0, 0.0, 0.08)), 0.24)
        capsule(foot + Vector((-0.06, 0.0, -0.03)), foot + Vector((0.16, 0.0, -0.03)), 0.12, 2.5)
    ob = bpy.data.objects.new('bear', mb)
    bpy.context.scene.collection.objects.link(ob)
    fur = material('poFur', '#f4ecd9', 0.75, vary='#ece0c6', vary_scale=60.0, bump=0.3, bump_scale=420.0, sss=0.12)
    bsdf = fur.node_tree.nodes['Principled BSDF']
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = 0.6
        bsdf.inputs['Sheen Roughness'].default_value = 0.4
    mb.materials.append(fur)
    W = Matrix.Translation((x, y, z)) @ Matrix.Rotation(heading, 4, 'Z') @ Matrix.Diagonal((k, k, k, 1.0))
    ob.matrix_world = W
    # the nose pad and the eyes
    bm = bmesh.new()
    tip = head + hdir * 0.47 - up * 0.05
    ellipsoid(bm, W, tuple(tip), (0.055, 0.065, 0.045), rot=Matrix.Rotation(-look * 0.55, 4, 'Y'))
    for sy in (-1.0, 1.0):
        ellipsoid(bm, W, tuple(head + hdir * 0.13 + up * 0.06 + Vector((0.0, sy * 0.075, 0.0))), (0.028, 0.028, 0.028))
    finish('bearFace', bm, PM['black'], smooth_all=True)
    return ob


def ice_blocks(name, lines, land, seed, size=(0.025, 0.06), step=0.032, keep=None):
    """Broken ice heaped along the pressure ridges' crests: blocks of every size, tilted every way."""
    rng = random.Random(seed)
    bm = bmesh.new()
    for line in lines:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            L = math.hypot(bx - ax, by - ay)
            for k in range(int(L / step)):
                t = (k + rng.random()) / int(L / step)
                for _ in range(rng.choice((1, 1, 2))):
                    x = ax + (bx - ax) * t + rng.uniform(-0.03, 0.03)
                    y = ay + (by - ay) * t + rng.uniform(-0.03, 0.03)
                    s = rng.uniform(*size)
                    if math.hypot(x, y) > PLINTH_R - 0.03 - s or (keep and keep(x, y)):
                        continue
                    M = (Matrix.Translation((x, y, G + land.z(x, y) + s * 0.15)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z')
                         @ Matrix.Rotation(rng.uniform(-0.7, 0.7), 4, 'X') @ Matrix.Rotation(rng.uniform(-0.5, 0.5), 4, 'Y'))
                    bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Diagonal((s * rng.uniform(0.8, 1.5), s * rng.uniform(0.7, 1.2), s * rng.uniform(0.35, 0.7), 1.0)))
    finish(name, bm, PM['ice'], bevel=0.003, smooth_sides=False)


# ------------------------------------------------------------------ the magnetic pole's signposts: the board on top, the arrow that says it moved
YEL = material('poYellow', '#efc23a', 0.45, vary='#e6b72f', vary_scale=30.0)
INK = material('poInk', '#1d2533', 0.4)
PM['yellow'], PM['ink'] = YEL, INK


def magnetic_signs(name, x, y, z0, h, a, upside, south):
    striped_pole(x, y, z0, h, top='gold')
    W_, H_, T_ = 1.62, 0.8, 0.04
    M = board_matrix(x, y, z0 + h - (0.56 if upside else 0.5), a, 0.055 + T_ / 2 + 0.03, upside=upside)
    sign(name, M, rounded(W_, H_, 0.07), T_, [('MAGNETIC', 0.17, 0.2, W_ - 0.2), ('SOUTH POLE' if south else 'NORTH POLE', -0.15, 0.2, W_ - 0.18)])
    mount(name, x, y, 0.055, M, T_, (0.24, -0.24))
    AW, AH = 1.0, 0.25
    za = z0 + h - 1.18
    Ma = board_matrix(x, y, za, a, 0.055 + T_ / 2 + 0.006, upside=upside, along=(AW / 2 - 0.07) * (-1.0 if upside else 1.0))
    sign(name + 'Arrow', Ma, arrow_outline(AW, AH, 1), T_, [('IT MOVED', 0.0, 0.11, AW - 0.36)], frame=0.022, board='yellow', letter='ink')
    mount(name + 'Arrow', x, y, 0.055, Ma, T_, (0.0,), back=-AW / 2 + 0.07)


# ------------------------------------------------------------------ the sea off Adélie Land, its ice floes; the post on the biggest
PX, PY = -0.02, 0.18                                       # the pole
SEA = -0.03
FLOE_AT = [(0.0, 0.05, 0.6, 0.018), (0.95, 0.42, 0.3, 0.016), (1.12, -0.16, 0.17, 0.013), (0.72, -0.64, 0.12, 0.011), (-0.95, -0.3, 0.3, 0.016),
           (-0.7, 0.78, 0.22, 0.014), (-1.2, 0.36, 0.12, 0.011), (-0.2, -1.0, 0.13, 0.012), (0.25, -1.13, 0.07, 0.01), (0.32, 1.1, 0.14, 0.012)]
_fr = random.Random(5)
FLOES = []                                                 # each an angular plate: its outline, its reach, its top
for cx, cy, r, top in FLOE_AT:
    n = _fr.randint(6, 9)
    angs = sorted(_fr.uniform(0, 2 * math.pi) for _ in range(n))
    angs = [a for k, a in enumerate(angs) if k == 0 or a - angs[k - 1] > 0.35]
    pts = [(cx + r * _fr.uniform(0.72, 1.15) * math.cos(a), cy + r * _fr.uniform(0.72, 1.15) * math.sin(a)) for a in angs]
    FLOES.append((cx, cy, r * 1.2, top, pts))


def smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def floe_d(x, y):
    """How far inside the nearest floe's edge (x, y) lies (below 0 in the water), and that floe's top."""
    best, top = -9.0, 0.012
    for cx, cy, reach, t, pts in FLOES:
        if math.hypot(x - cx, y - cy) > reach + 0.25:
            continue
        d = seg_dist(x, y, pts + pts[:1])
        inside = False
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
                inside = not inside
        d = d if inside else -d
        if d > best:
            best, top = d, t
    return best, top


def surface(x, y):
    d, t = floe_d(x, y)
    top = t + 0.004 * nz(x, y, 6.0, 1.5) + 0.004 * (1.0 - abs(nz(x * 3.0, y * 12.0, 2.0))) ** 4
    rp = math.hypot(x - PX, y - PY)
    top += 0.022 * max(0.0, 1.0 - rp / 0.2) ** 2
    if d <= 0.0:
        return SEA
    return SEA + (top - SEA) * smooth01(d / 0.012)


class Sea:
    """The sea, the pale skirts of ice under the water round each floe, the floes' blue-white sides."""
    order = 3

    def __init__(self, land):
        self.i_sea = land.mat(material('msSea', '#1b4f72', 0.26, vary='#22608a', vary_scale=3.0, bump=0.08, bump_scale=40.0, coat=0.25))
        self.i_skirt = land.mat(material('msSkirt', '#3f8fa6', 0.26, vary='#4c9db2', vary_scale=8.0, bump=0.05, bump_scale=40.0, coat=0.25))
        self.i_side = land.mat(material('msSide', '#b4dcec', 0.3, vary='#a3d1e6', vary_scale=20.0, bump=0.2, bump_scale=120.0, sss=0.15))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        d, _ = floe_d(x, y)
        if d < -0.035:
            return self.i_sea
        if d < 0.0005:
            return self.i_skirt
        if d < 0.009:
            return self.i_side
        return None

    def clear(self, x, y, r):
        return floe_d(x, y)[0] > 0.02 + r

    def dress(self):
        pass


land = Land(base=surface, grass=('#eef3f9', '#e7eef6'), earth='#eef3f9', cut='#e7eef6')
land.add(Sea(land))
land.build()

# brash ice: broken bits afloat between the floes
rng = random.Random(77)
bm = bmesh.new()
n = 0
while n < 30:
    x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4)
    d, _ = floe_d(x, y)
    if math.hypot(x, y) > 1.38 or not -0.065 < d < -0.028:
        continue
    s = rng.uniform(0.012, 0.03)
    M = Matrix.Translation((x, y, G + SEA + s * 0.1)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z') @ Matrix.Rotation(rng.uniform(-0.25, 0.25), 4, 'X')
    bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Diagonal((s * rng.uniform(0.9, 1.6), s, s * 0.5, 1.0)))
    n += 1
finish('brash', bm, PM['ice'], bevel=0.003, smooth_sides=False)

# ------------------------------------------------------------------ the signposts, upside down
Z0 = G + land.z(PX, PY) - 0.04
BA = TA + math.radians(12.0)
magnetic_signs('mag', PX, PY, Z0, 2.08, BA, True, True)

render('magnetic-south-pole')
