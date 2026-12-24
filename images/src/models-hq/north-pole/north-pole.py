# The North Pole in the high-quality look (hq.py, parts.py, scenery.py): the barber's pole, white with
# its red band winding up it standing proud, a gold ball on top, and on it the big blue sign reading
# NORTH POLE in raised letters inside a raised frame, clamped on with brackets. It stands on the sea ice:
# snow drifting in low waves, pressure ridges heaped with broken blocks of blue ice, meltwater pools
# lying blue with slush round their edges. A polar bear stands looking up at the sign.
# Run: blender -b --factory-startup -P north-pole.py -- north-pole-1024.png 1024 north-pole.blend [samples]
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


def bear(x, y, z, heading, size=0.5, look=0.6):
    """A polar bear standing four-square, its head raised `look` radians toward what it's looking at."""
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(heading, 4, 'Z') @ Matrix.Diagonal((size, size, size, 1.0))
    bm = bmesh.new()
    ellipsoid(bm, m, (0.0, 0.0, 0.56), (0.42, 0.23, 0.25))
    ellipsoid(bm, m, (-0.3, 0.0, 0.57), (0.25, 0.22, 0.26))
    ellipsoid(bm, m, (0.24, 0.0, 0.6), (0.24, 0.21, 0.27))
    up = Matrix.Rotation(-look, 4, 'Y')
    hx, hz = 0.5 + 0.12 * math.cos(look), 0.72 + 0.16 * math.sin(look)
    ellipsoid(bm, m, (0.46, 0.0, 0.7), (0.2, 0.14, 0.16), rot=Matrix.Rotation(-look * 0.6, 4, 'Y'))
    ellipsoid(bm, m, (hx + 0.08 * math.cos(look), 0.0, hz + 0.08 * math.sin(look)), (0.15, 0.12, 0.12), rot=up)
    sx, sz = hx + 0.21 * math.cos(look), hz + 0.21 * math.sin(look)
    ellipsoid(bm, m, (sx, 0.0, sz), (0.1, 0.065, 0.065), rot=up)
    for sy in (-1.0, 1.0):
        ellipsoid(bm, m, (hx + 0.02, sy * 0.08, hz + 0.13), (0.035, 0.03, 0.035))
        for lx in (0.3, -0.32):
            ellipsoid(bm, m, (lx, sy * 0.12, 0.3), (0.085, 0.075, 0.3))
            ellipsoid(bm, m, (lx + 0.04, sy * 0.12, 0.04), (0.12, 0.08, 0.045))
    ellipsoid(bm, m, (-0.55, 0.0, 0.62), (0.05, 0.04, 0.04))
    finish('bear', bm, PM['bear'], smooth_all=True)
    bm = bmesh.new()
    ellipsoid(bm, m, (sx + 0.09 * math.cos(look), 0.0, sz + 0.09 * math.sin(look)), (0.03, 0.035, 0.028), rot=up)
    for sy in (-1.0, 1.0):
        ellipsoid(bm, m, (hx + 0.1 * math.cos(look) + 0.03, sy * 0.07, hz + 0.1 * math.sin(look) + 0.05), (0.016, 0.016, 0.016))
    finish('bearNose', bm, PM['black'], smooth_all=True)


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


# ------------------------------------------------------------------ the sea ice: snow, pressure ridges, meltwater pools
PX, PY = 0.0, 0.12                                         # the pole
RIDGES = [([(-1.7, 1.0), (-0.95, 0.66), (-0.3, 0.6), (0.4, 0.3), (0.95, -0.28), (1.7, -0.8)], 0.15, 0.19),
          ([(-1.75, -0.45), (-1.05, -0.72), (-0.55, -1.15), (-0.3, -1.7)], 0.09, 0.14)]
POOLS = [(-0.5, -0.3, 0.23, 0.12, 0.35), (0.78, 0.72, 0.17, 0.095, -0.5), (-0.95, 0.2, 0.1, 0.06, 0.9)]
POOL_Z = -0.016


def smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def pool_e(x, y):
    """Below 1 inside a pool."""
    best = 9.0
    for cx, cy, rx, ry, a in POOLS:
        dx, dy = x - cx, y - cy
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        best = min(best, (u / rx) ** 2 + (v / ry) ** 2 + 0.22 * nz(x, y, 9.0, 5.5))
    return best


def snow(x, y):
    u, v = x * 0.9 + y * 0.43, -x * 0.43 + y * 0.9
    z = 0.006 * nz(x, y, 2.0, 1.1) + 0.012 * (1.0 - abs(nz(u * 1.3, v * 5.5, 6.1))) ** 5 + 0.0015 * nz(x, y, 22.0, 3.1)
    for line, hgt, wid in RIDGES:
        d = seg_dist(x, y, line) + 0.03 * nz(x, y, 5.0, 4.4)
        if d < wid:
            z += hgt * (1.0 - max(0.0, d) / wid) ** 1.7 * (0.65 + 0.35 * nz(x, y, 6.0, 4.9))
    rp = math.hypot(x - PX, y - PY)
    z += 0.025 * max(0.0, 1.0 - rp / 0.2) ** 2
    e = pool_e(x, y)
    if e < 1.0:
        return POOL_Z
    if e < 1.6:
        z = POOL_Z + (z - POOL_Z) * smooth01((e - 1.0) / 0.6) + 0.002
    return z


class Pools:
    """The meltwater lying blue on the ice, slush round its edge, the ridges' trampled snow."""
    order = 4

    def __init__(self, land):
        self.i_w = land.mat(material('npMelt', '#3fa9c9', 0.05, vary='#56bfd8', vary_scale=6.0, bump=0.03, bump_scale=40.0, coat=0.6))
        self.i_s = land.mat(material('npSlush', '#bfe0ec', 0.5, vary='#cde8f1', vary_scale=30.0, bump=0.1, bump_scale=200.0, sss=0.1))
        self.i_b = land.mat(material('npRidge', '#cfe2ee', 0.55, vary='#cfe2ee', vary_scale=40.0, bump=0.2, bump_scale=160.0, sss=0.1))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        e = pool_e(x, y)
        if e < 1.0:
            return self.i_w
        if e < 1.22:
            return self.i_s
        if any(seg_dist(x, y, line) < wid * 0.45 for line, _, wid in RIDGES):
            return self.i_b
        return None

    def clear(self, x, y, r):
        return pool_e(x, y) > 1.3

    def dress(self):
        pass


land = Land(base=snow, grass=('#eef3f9', '#e7eef6'), earth='#eef3f9', cut='#e7eef6')
land.add(Pools(land))
land.build()
ice_blocks('ridgeIce', [r[0] for r in RIDGES], land, 41, size=(0.035, 0.085), step=0.026, keep=lambda x, y: pool_e(x, y) < 1.4)

# ------------------------------------------------------------------ the pole and its sign
Z0 = G + land.z(PX, PY) - 0.04
H = 2.02
striped_pole(PX, PY, Z0, H, top='gold')
BA = TA + math.radians(12.0)
W_, H_, T_ = 1.5, 0.74, 0.04
M = board_matrix(PX, PY, Z0 + H - 0.47, BA, 0.055 + T_ / 2 + 0.03)
sign('north', M, rounded(W_, H_, 0.07), T_, [('NORTH', 0.165, 0.25, W_ - 0.2), ('POLE', -0.165, 0.25, W_ - 0.2)])
mount('north', PX, PY, 0.055, M, T_, (0.22, -0.22))

# ------------------------------------------------------------------ the polar bear looking up at it
BX, BY = 0.5, -0.4
bear(BX, BY, G + land.z(BX, BY) - 0.005, math.atan2(PY - BY, PX - BX) + 0.35, size=0.6, look=0.75)

render('north-pole')
