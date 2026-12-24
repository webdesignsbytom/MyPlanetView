# The South Pole in the high-quality look (hq.py, parts.py, scenery.py): the ceremonial pole, the barber's
# pole white with its red band winding up it standing proud, its chrome ball on top, and on it the big
# blue sign reading SOUTH POLE in raised letters inside a raised frame, fixed on upside down. Round it
# the flags of the Antarctic Treaty's first twelve on their poles, each flag rippling, every colour its
# own piece. The polar plateau round it, its snow carved by the wind into sastrugi.
# Run: blender -b --factory-startup -P south-pole.py -- south-pole-1024.png 1024 south-pole.blend [samples]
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


# ------------------------------------------------------------------ flags: cloth with its own thickness, each colour its own piece, rippling
FLAG_COLOURS = {}


def flag_mat(c):
    if c not in FLAG_COLOURS:
        FLAG_COLOURS[c] = material(f'flag{c[1:]}', c, 0.7, bump=0.1, bump_scale=300.0)
    return FLAG_COLOURS[c]


def flag(name, x, y, z, a, w, h, design, wave=0.018, phase=0.0):
    """A flag on its pole at (x, y), its top edge at z, flying in the direction a, w long and h high.
    design: pieces (colour, polygon in (u, v) of 0..1, layer): each piece a solid its own thickness,
    later layers standing a little proud of the ones under them; the cloth ripples along its length."""
    c, s_ = math.cos(a), math.sin(a)
    n = (-s_, c)

    def place(u, v, d):
        off = wave * math.sin(2 * math.pi * (1.4 * u) + phase) * min(1.0, u * 3.0)
        return (x + c * u * w + n[0] * (off + d), y + s_ * u * w + n[1] * (off + d), z - h + v * h)

    by = {}
    for colour, poly, layer in design:
        bm = by.setdefault(colour, bmesh.new())
        t = 0.0035 + 0.0016 * layer
        pts = []
        for (u0, v0), (u1, v1) in zip(poly, poly[1:] + poly[:1]):
            k = max(1, int(abs(u1 - u0) / 0.08))
            pts += [(u0 + (u1 - u0) * j / k, v0 + (v1 - v0) * j / k) for j in range(k)]
        add_prism(bm, [bm.verts.new(place(u, v, -t)) for u, v in pts], [bm.verts.new(place(u, v, t)) for u, v in pts])
    for colour, bm in by.items():
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        finish(f'{name}{colour[1:]}', bm, flag_mat(colour), smooth_sides=False)


def R(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def disc(cu, cv, r, aspect, n=16):
    return [(cu + r * math.cos(2 * math.pi * k / n) / aspect, cv + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def clip(poly, u0, v0, u1, v1):
    """The polygon cut to the rectangle (Sutherland-Hodgman)."""
    for axis, lim, keep_above in ((0, u0, True), (0, u1, False), (1, v0, True), (1, v1, False)):
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            pin = (p[axis] >= lim) if keep_above else (p[axis] <= lim)
            qin = (q[axis] >= lim) if keep_above else (q[axis] <= lim)
            if pin:
                out.append(p)
            if pin != qin:
                t = (lim - p[axis]) / (q[axis] - p[axis])
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        poly = out
    return poly


def diag(u0, v0, u1, v1, t):
    """A diagonal band from (u0, v0) to (u1, v1), t wide (in v), cut to the rectangle between them."""
    return clip([(u0, v0 - t), (u1, v1 - t), (u1, v1 + t), (u0, v0 + t)], min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1))


NAVY, RED, WHITE = '#1f3b7a', '#c8302c', '#f6f4ee'


def union_jack(u0=0.0, v0=0.0, u1=1.0, v1=1.0, base=0):
    du, dv = u1 - u0, v1 - v0
    U = lambda u: u0 + u * du
    V = lambda v: v0 + v * dv
    out = [(NAVY, R(u0, v0, u1, v1), base)]
    for (a, b), (c_, d) in (((0, 0), (1, 1)), ((0, 1), (1, 0))):
        out.append((WHITE, diag(U(a), V(b), U(c_), V(d), 0.1 * dv), base + 1))
        out.append((RED, diag(U(a), V(b), U(c_), V(d), 0.035 * dv), base + 2))
    out.append((WHITE, R(U(0.0), V(0.37), U(1.0), V(0.63)), base + 3))
    out.append((WHITE, R(U(0.42), V(0.0), U(0.58), V(1.0)), base + 3))
    out.append((RED, R(U(0.0), V(0.43), U(1.0), V(0.57)), base + 4))
    out.append((RED, R(U(0.465), V(0.0), U(0.535), V(1.0)), base + 4))
    return out


# ------------------------------------------------------------------ the polar plateau, carved by the wind into sastrugi
PX, PY = 0.0, 0.1
WIND = 0.45


def snow(x, y):
    u, v = x * math.cos(WIND) + y * math.sin(WIND), -x * math.sin(WIND) + y * math.cos(WIND)
    crest = 1.0 - abs(nz(u * 1.0, v * 6.0, 3.3))
    fine = 1.0 - abs(nz(u * 2.4, v * 15.0, 7.7))
    z = 0.05 * crest ** 5 * (0.5 + 0.5 * nz(x, y, 2.2, 1.9)) + 0.012 * fine ** 5 + 0.006 * nz(x, y, 1.3, 0.4)
    rp = math.hypot(x - PX, y - PY)
    z = z * min(1.0, rp / 0.25) + 0.02 * max(0.0, 1.0 - rp / 0.22) ** 2
    return z


land = Land(base=snow, grass=('#f1f5fa', '#e8eef6'), earth='#f1f5fa', cut='#e8eef6')
land.build()

# ------------------------------------------------------------------ the ceremonial pole, its chrome ball, the sign fixed upside down
Z0 = G + land.z(PX, PY) - 0.04
H = 2.02
striped_pole(PX, PY, Z0, H, top='chrome', ball=0.11)
BA = TA + math.radians(12.0)
W_, H_, T_ = 1.5, 0.74, 0.04
M = board_matrix(PX, PY, Z0 + H - 0.56, BA, 0.055 + T_ / 2 + 0.03, upside=True)
sign('south', M, rounded(W_, H_, 0.07), T_, [('SOUTH', 0.165, 0.25, W_ - 0.2), ('POLE', -0.165, 0.25, W_ - 0.2)])
mount('south', PX, PY, 0.055, M, T_, (0.22, -0.22))

# ------------------------------------------------------------------ the flags of the Treaty's first twelve round it
Y_, B_, K_, G_, LB = '#f2c230', '#2a56a8', '#1c1c1c', '#2f7d45', '#74acdf'
DESIGNS = [
    [(LB, R(0, 0, 1, 1), 0), (WHITE, R(0, 0.333, 1, 0.667), 1), (Y_, disc(0.5, 0.5, 0.09, 1.5), 2)],                                   # Argentina
    [(NAVY, R(0, 0, 1, 1), 0)] + union_jack(0.0, 0.5, 0.5, 1.0, 1) + [(WHITE, disc(0.25, 0.25, 0.1, 1.5, 7), 6), (WHITE, disc(0.75, 0.3, 0.06, 1.5, 7), 6)],   # Australia
    [(K_, R(0, 0, 0.334, 1), 0), (Y_, R(0.333, 0, 0.667, 1), 0), (RED, R(0.666, 0, 1, 1), 0)],                                             # Belgium
    [(RED, R(0, 0, 1, 0.5), 0), (WHITE, R(0.333, 0.5, 1, 1), 0), (B_, R(0, 0.5, 0.334, 1), 0), (WHITE, disc(0.167, 0.75, 0.09, 1.5, 5), 1)],   # Chile
    [(B_, R(0, 0, 0.334, 1), 0), (WHITE, R(0.333, 0, 0.667, 1), 0), (RED, R(0.666, 0, 1, 1), 0)],                                            # France
    [(WHITE, R(0, 0, 1, 1), 0), (RED, disc(0.5, 0.5, 0.3, 1.5, 24), 1)],                                                                  # Japan
    [(NAVY, R(0, 0, 1, 1), 0)] + union_jack(0.0, 0.5, 0.5, 1.0, 1) + [(RED, disc(0.75, 0.3, 0.06, 1.5, 6), 6), (RED, disc(0.68, 0.62, 0.05, 1.5, 6), 6)],     # New Zealand
    [(RED, R(0, 0, 1, 1), 0), (WHITE, R(0.27, 0, 0.42, 1), 1), (WHITE, R(0, 0.4, 1, 0.6), 1), (B_, R(0.31, 0, 0.38, 1), 2), (B_, R(0, 0.45, 1, 0.55), 2)],  # Norway
    [(RED, R(0, 0.5, 1, 1), 0), (B_, R(0, 0, 1, 0.5), 0), (WHITE, R(0, 0.33, 1, 0.67), 1), (G_, R(0, 0.4, 1, 0.6), 2), (K_, [(0, 0.15), (0.3, 0.5), (0, 0.85)], 3)],  # South Africa
    union_jack(),                                                                                                                         # the United Kingdom
    [(WHITE, R(0, 0, 1, 1), 0)] + [(RED, R(0, k / 7, 1, (k + 0.5) / 7 + 0.0), 1) for k in range(0, 7, 2)][:4] + [(NAVY, R(0, 0.45, 0.42, 1), 2)],  # the United States
    [(WHITE, R(0, 0.666, 1, 1), 0), (B_, R(0, 0.333, 1, 0.667), 0), (RED, R(0, 0, 1, 0.334), 0)]]                                           # Russia
FLY = TA + math.radians(4.0)
for k, design in enumerate(DESIGNS):
    a = math.radians(55.3) + 2 * math.pi * k / len(DESIGNS)        # turned so no flag hides behind the pole
    fx, fy = PX + 0.95 * math.cos(a), PY + 0.82 * math.sin(a)
    fz = G + land.z(fx, fy) - 0.02
    cylinder(f'flagPole{k}', PM['chrome'], 0.009, 0.68, (fx, fy, fz), segs=12)
    bm = bmesh.new()
    ellipsoid(bm, Matrix.Identity(4), (fx, fy, fz + 0.69), (0.016, 0.016, 0.016))
    finish(f'flagKnob{k}', bm, PM['gold'], smooth_all=True)
    flag(f'flag{k}', fx, fy, fz + 0.66, FLY, 0.25, 0.165, design, phase=k * 0.9)

render('south-pole')
