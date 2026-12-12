# The Prague Astronomical Clock in the high-quality look (hq.py), drawn as the thing itself: the Old
# Town Hall's Gothic tower standing alone on the square's setts, as its east side has since 1945, with
# the clock on its south face (the calendar plate below, the astronomical dial in its blue, orange and
# black with the gilded zodiac ring, the sun and moon hands, the two Apostles' windows above and the
# crocketed stone canopy over them), the chapel's oriel on the east face, the gallery with its four
# corner turrets and the tall slate roof; a crowd watching the clock and two of the square's lamps.
# No statues (only from sourced scans), no neighbouring houses or churches.
# Run: blender -b --factory-startup -P astronomical-clock.py -- astronomical-clock-1024.png 1024 astronomical-clock.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1410)
S = 0.034                       # scene units per metre: the tower is 69.5 m tall


def ashlar(name, base, mortar, vary, w, h, rough=0.82):
    """Coursed ashlar on every face: blocks w x h metres, laid on x and z on the faces turned to y, on
    y and z on those turned to x, and as paving on the tops."""
    mat = material(name, base, rough, vary=vary, vary_scale=12)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    cols, facs = [], []
    for a, b in (('X', 'Z'), ('Y', 'Z'), ('X', 'Y')):
        comb = n.new('ShaderNodeCombineXYZ')
        l.new(sep.outputs[a], comb.inputs['X'])
        l.new(sep.outputs[b], comb.inputs['Y'])
        br = n.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = (1, 1, 1, 1)
        br.inputs['Color2'].default_value = (0.78, 0.77, 0.75, 1)
        br.inputs['Mortar'].default_value = lin(mortar)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = 0.07 * S
        br.inputs['Brick Width'].default_value = w * S
        br.inputs['Row Height'].default_value = h * S
        l.new(comb.outputs['Vector'], br.inputs['Vector'])
        cols.append(br.outputs['Color'])
        facs.append(br.outputs['Fac'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])           # the object's own normal, as the blocks are laid in its space
    pick = []
    for axis in ('X', 'Z'):
        ab = n.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        l.new(nsep.outputs[axis], ab.inputs[0])
        gt = n.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = 0.5
        l.new(ab.outputs[0], gt.inputs[0])
        pick.append(gt.outputs[0])

    def choose(kind, outs):
        m1 = n.new('ShaderNodeMix')
        m1.data_type = kind
        l.new(pick[0], m1.inputs['Factor'])
        key = 'A' if kind == 'RGBA' else 2
        sa, sb = (m1.inputs['A'], m1.inputs['B']) if kind == 'RGBA' else (m1.inputs[2], m1.inputs[3])
        l.new(outs[0], sa)
        l.new(outs[1], sb)
        m2 = n.new('ShaderNodeMix')
        m2.data_type = kind
        l.new(pick[1], m2.inputs['Factor'])
        ta, tb = (m2.inputs['A'], m2.inputs['B']) if kind == 'RGBA' else (m2.inputs[2], m2.inputs[3])
        l.new(m1.outputs['Result'] if kind == 'RGBA' else m1.outputs[0], ta)
        l.new(outs[2], tb)
        return m2.outputs['Result'] if kind == 'RGBA' else m2.outputs[0]

    colour = choose('RGBA', cols)
    fac = choose('FLOAT', facs)
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    src = bsdf.inputs['Base Color'].links[0].from_socket
    l.new(src, mul.inputs['A'])
    l.new(colour, mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.55
    bump.inputs['Distance'].default_value = 0.0015
    l.new(fac, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['tower'] = ashlar('orlojTower', '#9c917f', '#6f6658', '#8e8371', 1.1, 0.55)
M['trim'] = material('orlojTrim', '#b0a591', 0.7, vary='#a29782', vary_scale=12, bump=0.1, bump_scale=200)
M['frame'] = material('orlojFrame', '#877d6e', 0.75, vary='#786f61', vary_scale=14, bump=0.12, bump_scale=200)
M['setts'] = ashlar('oldTownSetts', '#9d968c', '#7c766d', '#8e877c', 0.5, 0.5)
M['slate'] = banded(material('orlojSlate', '#383c42', 0.5, vary='#30343a', vary_scale=14, metallic=0.2), 'Z', 900.0, strength=0.25)
M['recess'] = material('orlojWindow', '#2a2d31', 0.6)
M['dialBlue'] = material('dialBlue', '#2f63ab', 0.35, vary='#3a70ba', vary_scale=6)
M['dialRing'] = material('dialRing', '#22487f', 0.35)
M['night'] = material('dialNight', '#16181d', 0.4)
M['dawn'] = material('dialDawn', '#c8622c', 0.45)
M['dusk'] = material('dialDusk', '#86352b', 0.45)
M['spandrel'] = material('dialSpandrel', '#25334f', 0.5)
M['calBlue'] = material('calendarBlue', '#203f78', 0.4)
M['herald'] = material('heraldRed', '#a3262a', 0.45)
M['silver'] = material('moonSilver', '#dcdee2', 0.25, metallic=0.9)
M['lamp'] = material('lampIron', '#26332d', 0.45, metallic=0.6)
M['lampGlass'] = material('lampGlass', '#efe2bd', 0.3)
PAINT = [material(f'medallion{k}', c, 0.55) for k, c in enumerate(['#8a5a2b', '#5b7a3a', '#a8743a', '#6e4b2a', '#4f6d8a', '#b08a3a'])]
bpy.data.objects['turf'].data.materials[0] = M['setts']         # Old Town Square's setts run to the tile's edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
T = 5.6                         # the tower's half width
F = -T                          # its south face, where the clock is


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1, rot=None):
    m = Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1))
    if rot is not None:
        m = rot @ m
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def face_poly(bm, pts, y0, y1):
    """A plate on the south face: the outline pts in (x, z), its front at y0 and its back at y1."""
    front = [bm.verts.new(P(x, y0, z)) for x, z in pts]
    back = [bm.verts.new(P(x, y1, z)) for x, z in pts]
    add_prism(bm, list(reversed(front)), list(reversed(back)))


def circ(cx, cz, r, n=72):
    return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def clip(subject, clipper):
    """Sutherland-Hodgman: the part of a polygon inside a convex one (both anticlockwise)."""
    out = subject
    for i in range(len(clipper)):
        a, b = clipper[i], clipper[(i + 1) % len(clipper)]
        inp, out = out, []
        if not inp:
            break
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

        def cut(p, q):
            dx, dz = q[0] - p[0], q[1] - p[1]
            den = (b[0] - a[0]) * dz - (b[1] - a[1]) * dx
            t = ((b[0] - a[0]) * (a[1] - p[1]) - (b[1] - a[1]) * (a[0] - p[0])) / den
            return (p[0] + dx * t, p[1] + dz * t)
        for k in range(len(inp)):
            p, q = inp[k - 1], inp[k]
            if side(q):
                if not side(p):
                    out.append(cut(p, q))
                out.append(q)
            elif side(p):
                out.append(cut(p, q))
    return out


def face_disc(bm, cx, cz, r, y0, y1, n=64):
    face_poly(bm, circ(cx, cz, r, n), y0, y1)


def face_ring(bm, cx, cz, ro, ri, y0, y1, n=72):
    pts = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
    of = [bm.verts.new(P(cx + ro * c, y0, cz + ro * s)) for c, s in pts]
    ob = [bm.verts.new(P(cx + ro * c, y1, cz + ro * s)) for c, s in pts]
    inf = [bm.verts.new(P(cx + ri * c, y0, cz + ri * s)) for c, s in pts]
    ib = [bm.verts.new(P(cx + ri * c, y1, cz + ri * s)) for c, s in pts]
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((of[k], of[j], inf[j], inf[k]))
        bm.faces.new((ob[j], ob[k], ib[k], ib[j]))
        bm.faces.new((of[j], of[k], ob[k], ob[j]))
        bm.faces.new((inf[k], inf[j], ib[j], ib[k]))


def face_bar(bm, cx, cz, a, r0, r1, w, y0, y1):
    """A strip on the south face from radius r0 to r1 about (cx, cz), at angle a (radians, from +x)."""
    c, s = math.cos(a), math.sin(a)
    nx, nz = -s * w / 2, c * w / 2
    face_poly(bm, [(cx + c * r0 + nx, cz + s * r0 + nz), (cx + c * r0 - nx, cz + s * r0 - nz),
                   (cx + c * r1 - nx, cz + s * r1 - nz), (cx + c * r1 + nx, cz + s * r1 + nz)], y0, y1)


# ------------------------------------------------------------------ the tower
bm = bmesh.new()
mbox(bm, -T, T, -T, T, -0.3, 46.0)
finish('tower', bm, M['tower'], bevel=0.004, smooth_sides=False)
bm = bmesh.new()
mbox(bm, -T - 0.35, T + 0.35, -T - 0.35, T + 0.35, -0.3, 1.0)             # the plinth course
for z in (23.0, 31.6, 40.4):                                               # string courses
    mbox(bm, -T - 0.18, T + 0.18, -T - 0.18, T + 0.18, z, z + 0.45)
for k in range(9):                                                         # the corbel table under the gallery
    u = -T + 1.0 + k * (2 * T - 2.0) / 8
    for side in range(4):
        rot = Matrix.Rotation(side * math.pi / 2, 4, 'Z')

        mbox(bm, u - 0.28, u + 0.28, -T - 0.9, -T, 44.3, 46.0, rot=Matrix.Translation((0, 0, Z0)) @ rot @ Matrix.Translation((0, 0, -Z0)))
mbox(bm, -T - 1.0, T + 1.0, -T - 1.0, T + 1.0, 46.0, 46.6)                # the gallery's floor
for side in range(4):                                                      # its parapet
    rot = Matrix.Translation((0, 0, Z0)) @ Matrix.Rotation(side * math.pi / 2, 4, 'Z') @ Matrix.Translation((0, 0, -Z0))
    mbox(bm, -T - 1.0, T + 1.0, -T - 1.0, -T - 0.62, 46.6, 48.3, rot=rot)
    mbox(bm, -T - 1.12, T + 1.12, -T - 1.12, -T - 0.52, 48.3, 48.6, rot=rot)
finish('towerTrim', bm, M['trim'], bevel=0.003, smooth_sides=False)

# the windows on the two faces in view (south and east), and the blind tracery of the parapet
specs = []
for nrm in ((0, -1), (1, 0)):
    nx, ny = nrm
    tx, ty = -ny, nx

    def at(u, off=0.04):
        return ((nx * (T + off) + tx * u) * S, (ny * (T + off) + ty * u) * S)
    for u in (-1.8, 1.8):
        specs.append((*at(u), Z0 + 36.0 * S, 1.3 * S, 3.8 * S, nrm, 'pointed'))
    for z in (25.0, 33.2):
        specs.append((*at(0.0), Z0 + z * S, 1.0 * S, 3.2 * S, nrm, 'pointed'))
    for k in range(8):
        u = -T - 0.6 + (k + 0.5) * (2 * T + 1.2) / 8
        specs.append((*at(u, 1.02), Z0 + 47.0 * S, 0.8 * S, 1.0 * S, nrm, 'round'))
specs.append((*((T + 0.04) * S, 2.6 * S), Z0 + 0.0, 1.6 * S, 3.4 * S, (1, 0), 'pointed'))   # the east door
windows('towerWindows', M['recess'], specs, depth=0.08 * S)

# the four corner turrets, corbelled out at the gallery, and their needle roofs
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = sx * (T + 0.25), sy * (T + 0.25)
        lathe(f'turret{sx:+d}{sy:+d}', M['tower'], [(0.0, 0.0), (0.3 * S, 0.0), (0.9 * S, 1.2 * S), (1.45 * S, 2.3 * S), (1.45 * S, 11.2 * S), (0.0, 11.2 * S)],
              P(cx, cy, 40.8), segs=8)
        lathe(f'turretCap{sx:+d}{sy:+d}', M['trim'], [(0.0, 0.0), (1.6 * S, 0.0), (1.6 * S, 0.5 * S), (0.0, 0.5 * S)], P(cx, cy, 51.7), segs=8)
        lathe(f'turretSpire{sx:+d}{sy:+d}', M['slate'], [(1.62 * S, 0.0), (0.9 * S, 3.6 * S), (0.0, 8.6 * S)], P(cx, cy, 52.2), segs=8)
        lathe(f'turretBall{sx:+d}{sy:+d}', M['gold'], [(0.0, 0.0), (0.25 * S, 0.25 * S), (0.0, 0.5 * S)], P(cx, cy, 60.7), segs=12, smooth=True)
        a = math.atan2(cy, cx)
        tspecs = []
        for d in (-0.5, 0.5):
            nx, ny = math.cos(a + d), math.sin(a + d)
            tspecs.append(((cx + nx * 1.43) * S, (cy + ny * 1.43) * S, Z0 + 47.6 * S, 0.4 * S, 2.0 * S, (nx, ny), 'pointed'))
        windows(f'turretSlits{sx:+d}{sy:+d}', M['recess'], tspecs, depth=0.06 * S)

# the tall slate roof, its dormers, the gilded ball and spike
pyramid('roof', M['slate'], 0.0, 0.0, Z0 + 48.0 * S, 10.8 * S, 18.0 * S)
for side in range(4):
    rot = Matrix.Translation((0, 0, Z0)) @ Matrix.Rotation(side * math.pi / 2, 4, 'Z') @ Matrix.Translation((0, 0, -Z0))
    bm = bmesh.new()
    mbox(bm, -0.55, 0.55, -4.75, -2.8, 51.0, 52.9)
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    finish(f'dormer{side}', bm, M['trim'], smooth_sides=False)
    bm = bmesh.new()
    front = [bm.verts.new(P(x, -4.85, z)) for x, z in ((-0.72, 52.8), (0.72, 52.8), (0.0, 54.0))]
    back = [bm.verts.new(P(x, -2.6, z)) for x, z in ((-0.72, 52.8), (0.72, 52.8), (0.0, 54.0))]
    add_prism(bm, front, back)
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    finish(f'dormerRoof{side}', bm, M['slate'], smooth_sides=False)
    bm = bmesh.new()
    mbox(bm, -0.3, 0.3, -4.8, -4.7, 51.2, 52.5)
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    finish(f'dormerWindow{side}', bm, M['recess'], smooth_sides=False)
lathe('roofBall', M['gold'], [(0.0, 0.0), (0.18 * S, 0.0), (0.55 * S, 0.5 * S), (0.55 * S, 0.8 * S), (0.18 * S, 1.3 * S), (0.0, 1.3 * S)], P(0, 0, 65.7), segs=20, smooth=True)
cylinder('roofSpike', M['gold'], 0.09 * S, 2.6 * S, P(0, 0, 66.9), segs=8, r2=0.0)

# ------------------------------------------------------------------ the chapel's oriel on the east face
YO = -2.0
def oriel_ring(scale):
    return [(T + 1.75 * scale * math.cos(a), YO + 1.75 * scale * math.sin(a)) for a in (-math.pi / 2, -math.pi / 4, 0.0, math.pi / 4, math.pi / 2)]
rings = [(0.08, 8.4), (0.45, 9.6), (0.8, 10.8), (1.0, 11.6), (1.0, 20.2)]
bm = bmesh.new()
loops = [[bm.verts.new(P(x, y, z)) for x, y in oriel_ring(s)] for s, z in rings]
for a, b in zip(loops, loops[1:]):
    for k in range(len(a) - 1):
        bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bm.faces.new((a[-1], a[0], b[0], b[-1]))
bm.faces.new(loops[0])
bm.faces.new(list(reversed(loops[-1])))
finish('oriel', bm, M['tower'], smooth_sides=False)
bm = bmesh.new()
lo = [bm.verts.new(P(x, y, 20.2)) for x, y in oriel_ring(1.08)]
hi = [bm.verts.new(P(x, y, 20.75)) for x, y in oriel_ring(1.08)]
add_prism(bm, lo, hi)
finish('orielCornice', bm, M['trim'], smooth_sides=False)
bm = bmesh.new()
base = [bm.verts.new(P(x, y, 20.75)) for x, y in oriel_ring(1.08)]
tip = bm.verts.new(P(T + 0.2, YO, 27.5))
for k in range(len(base) - 1):
    bm.faces.new((base[k], base[k + 1], tip))
bm.faces.new((base[-1], base[0], tip))
bm.faces.new(list(reversed(base)))
finish('orielRoof', bm, M['slate'], smooth_sides=False)
lathe('orielFinial', M['gold'], [(0.0, 0.0), (0.14 * S, 0.3 * S), (0.0, 1.6 * S)], P(T + 0.2, YO, 27.3), segs=8)
ospecs = []
pts = oriel_ring(1.0)
for k in range(4):
    (xa, ya), (xb, yb) = pts[k], pts[k + 1]
    mx, my =(xa + xb) / 2, (ya + yb) / 2
    nx, ny = (yb - ya), -(xb - xa)
    ln = math.hypot(nx, ny)
    ospecs.append(((mx + nx / ln * 0.04) * S, (my + ny / ln * 0.04) * S, Z0 + 12.4 * S, 0.8 * S, 6.4 * S, (nx, ny), 'pointed'))
windows('orielWindows', M['recess'], ospecs, depth=0.06 * S)

# ------------------------------------------------------------------ the clock
bm = bmesh.new()
mbox(bm, -3.0, 3.0, F - 0.45, F + 0.01, 2.4, 16.6)                       # the clock's stone frame
finish('clockFrame', bm, M['frame'], bevel=0.003, smooth_sides=False)
bm = bmesh.new()
mbox(bm, -3.3, 3.3, F - 0.95, F + 0.01, 0.8, 2.4)                          # the sill under the calendar
mbox(bm, -3.3, 3.3, F - 0.95, F + 0.01, 8.3, 8.75)                         # the ledges between the dials
mbox(bm, -3.2, 3.2, F - 0.9, F + 0.01, 14.4, 14.8)
for sx in (-1, 1):                                                         # the pilasters and their pinnacles
    mbox(bm, sx * 2.75 - 0.36, sx * 2.75 + 0.36, F - 0.85, F + 0.01, 1.6, 18.2)
face_ring(bm, 0.0, 5.75, 1.98, 1.6, F - 0.55, F + 0.01)                     # the calendar's stone roundel
face_poly(bm, [(-2.3, 16.6), (2.3, 16.6), (0.0, 20.8)], F - 0.55, F + 0.01)  # the canopy's gable
for k in range(1, 7):                                                      # its crockets
    t = k / 7
    for sx in (-1, 1):
        x, z = sx * 2.3 * (1 - t), 16.6 + 4.2 * t
        mbox(bm, x - 0.17, x + 0.17, F - 0.5, F - 0.12, z + 0.05, z + 0.4)
finish('clockTrim', bm, M['trim'], bevel=0.002, smooth_sides=False)
for sx in (-1, 1):
    pyramid(f'pinnacle{sx:+d}', M['trim'], sx * 2.75 * S, (F - 0.42) * S, Z0 + 18.2 * S, 0.8 * S, 3.4 * S)
    lathe(f'pinnacleKnob{sx:+d}', M['trim'], [(0.0, 0.0), (0.16 * S, 0.12 * S), (0.0, 0.4 * S)], P(sx * 2.75, F - 0.42, 21.5), segs=8, smooth=True)
cylinder('canopyFinial', M['trim'], 0.16 * S, 1.6 * S, P(0.0, F - 0.33, 20.6), segs=8, r2=0.03 * S)

# the calendar plate
bm = bmesh.new()
face_disc(bm, 0.0, 5.75, 1.6, F - 0.5, F - 0.2)
finish('calendar', bm, M['calBlue'], smooth_sides=False)
bm = bmesh.new()
face_ring(bm, 0.0, 5.75, 1.62, 1.5, F - 0.58, F - 0.3)
face_ring(bm, 0.0, 5.75, 0.98, 0.9, F - 0.56, F - 0.3)
for k in range(12):
    a = math.pi / 2 + 2 * math.pi * k / 12
    face_disc(bm, 1.22 * math.cos(a), 5.75 + 1.22 * math.sin(a), 0.25, F - 0.56, F - 0.3, n=20)
    face_disc(bm, 0.72 * math.cos(a + math.pi / 12), 5.75 + 0.72 * math.sin(a + math.pi / 12), 0.12, F - 0.56, F - 0.3, n=14)
face_ring(bm, 0.0, 5.75, 0.44, 0.38, F - 0.6, F - 0.3)
face_poly(bm, [(0.0, 7.33), (-0.16, 7.85), (0.16, 7.85)], F - 0.62, F - 0.3)        # the pointer at the top
for x0, x1, z1 in ((-0.22, -0.12, 5.95), (-0.06, 0.06, 6.02), (0.12, 0.22, 5.95)):   # the Old Town's castle in its arms
    face_poly(bm, [(x0, 5.55), (x1, 5.55), (x1, z1), (x0, z1)], F - 0.63, F - 0.55)
face_poly(bm, [(-0.25, 5.52), (0.25, 5.52), (0.25, 5.7), (-0.25, 5.7)], F - 0.63, F - 0.55)
finish('calendarGold', bm, M['gold'], smooth_sides=False)
for k in range(12):
    a = math.pi / 2 + 2 * math.pi * k / 12
    bm = bmesh.new()
    face_disc(bm, 1.22 * math.cos(a), 5.75 + 1.22 * math.sin(a), 0.2, F - 0.6, F - 0.5, n=20)
    finish(f'medallion{k}', bm, PAINT[k % len(PAINT)], smooth_sides=False)
bm = bmesh.new()
face_disc(bm, 0.0, 5.75, 0.38, F - 0.58, F - 0.3, n=32)
finish('calendarArms', bm, M['herald'], smooth_sides=False)

# the astronomical dial
CZ = 11.6
bm = bmesh.new()
face_poly(bm, [(-2.7, 8.9), (2.7, 8.9), (2.7, 14.3), (-2.7, 14.3)], F - 0.52, F - 0.3)
finish('dialSpandrels', bm, M['spandrel'], smooth_sides=False)
bm = bmesh.new()
face_disc(bm, 0.0, CZ, 1.76, F - 0.62, F - 0.4)
finish('dialDay', bm, M['dialBlue'], smooth_sides=False)
dial = circ(0.0, CZ, 1.75)
for name, mat, cz, r, y in (('dialDawn', 'dawn', CZ - 1.25, 1.8, 0.64), ('dialDusk', 'dusk', CZ - 1.5, 1.8, 0.66), ('dialNight', 'night', CZ - 1.75, 1.8, 0.68)):
    bm = bmesh.new()
    face_poly(bm, clip(dial, circ(0.0, cz, r)), F - y, F - 0.45)
    finish(name, bm, M[mat], smooth_sides=False)
bm = bmesh.new()
face_ring(bm, 0.0, CZ, 2.06, 1.74, F - 0.66, F - 0.4)
finish('dialRomanRing', bm, M['dialRing'], smooth_sides=False)
bm = bmesh.new()
face_ring(bm, 0.0, CZ, 2.46, 2.04, F - 0.64, F - 0.4)
finish('dialBohemianRing', bm, M['night'], smooth_sides=False)
bm = bmesh.new()
face_ring(bm, 0.0, CZ, 2.52, 2.44, F - 0.7, F - 0.4)
face_ring(bm, 0.0, CZ, 2.07, 2.02, F - 0.7, F - 0.4)
face_ring(bm, 0.0, CZ, 1.77, 1.73, F - 0.7, F - 0.4)
for k in range(24):                                                     # the hours: Roman on the inner ring, Bohemian on the outer
    a = 2 * math.pi * k / 24
    face_bar(bm, 0.0, CZ, a, 1.8, 2.0, 0.11, F - 0.69, F - 0.6)
    face_bar(bm, 0.0, CZ, a + 0.07, 2.12, 2.36, 0.16, F - 0.68, F - 0.6)
for sx in (-1, 1):                                                       # the gilded leaves in the spandrels
    for z in (9.45, 13.75):
        face_disc(bm, sx * 2.2, z, 0.28, F - 0.58, F - 0.45, n=16)
ZC = CZ + 0.6                                                            # the zodiac ring, off the dial's middle
face_ring(bm, 0.0, ZC, 1.3, 1.1, F - 0.74, F - 0.62)
face_ring(bm, 0.0, ZC, 1.05, 1.0, F - 0.74, F - 0.62)
SUN_A, MOON_A = math.radians(128), math.radians(38)
face_bar(bm, 0.0, CZ, SUN_A, -0.3, 1.95, 0.1, F - 0.8, F - 0.7)             # the sun's hand, the golden hand at its tip
face_poly(bm, [(math.cos(SUN_A) * 1.88 + dx, CZ + math.sin(SUN_A) * 1.88 + dz) for dx, dz in ((-0.13, -0.1), (0.13, -0.1), (0.13, 0.1), (-0.13, 0.1))], F - 0.82, F - 0.7)
face_disc(bm, math.cos(SUN_A) * 1.12, CZ + math.sin(SUN_A) * 1.12, 0.22, F - 0.84, F - 0.7, n=24)
face_bar(bm, 0.0, CZ, MOON_A, -0.2, 1.5, 0.06, F - 0.86, F - 0.76)
face_disc(bm, 0.0, CZ, 0.13, F - 0.9, F - 0.7, n=20)
finish('dialGold', bm, M['gold'], smooth_sides=False)
bm = bmesh.new()
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    face_bar(bm, 0.0, ZC, a, 1.13, 1.27, 0.06, F - 0.77, F - 0.7)
finish('zodiacSigns', bm, M['night'], smooth_sides=False)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.19 * S, matrix=Matrix.Translation(P(math.cos(MOON_A) * 1.45, F - 0.95, CZ + math.sin(MOON_A) * 1.45)))
finish('moon', bm, M['silver'], smooth_all=True)

# the Apostles' windows, the cockerel's window above them
windows('apostleWindows', M['recess'], [(x * S, (F - 0.47) * S, Z0 + 15.0 * S, 0.85 * S, 1.45 * S, (0, -1), 'round') for x in (-0.8, 0.8)], depth=0.06 * S)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.2 * S, matrix=Matrix.Translation(P(0.0, F - 0.62, 17.35)) @ Matrix.Diagonal((1.2, 0.8, 1.0, 1)))
finish('cockerel', bm, M['gold'], smooth_all=True)

# ------------------------------------------------------------------ the crowd watching the clock, and two of the square's lamps
spots = []
tries = 0
while len(spots) < 30 and tries < 4000:
    tries += 1
    x = rng.uniform(-10.0, 10.0)
    y = rng.uniform(F - 16.0, F - 3.5)
    if math.hypot(x / 10.0, (y - (F - 9.0)) / 6.5) > 1.0:
        continue
    if any(math.hypot(x - a, y - b) < 1.05 for a, b in spots):
        continue
    spots.append((x, y))
SHIRTS = ['red', 'blue', 'yellow', 'green', 'white', 'denim', 'red', 'white']
for k, (x, y) in enumerate(spots):
    face = math.atan2(F - y, -x) + rng.uniform(-0.3, 0.3)
    person(f'p{k}', x * S, y * S, face, SHIRTS[k % len(SHIRTS)], scale=1.75 * S / 0.075 * rng.uniform(0.92, 1.05))
for k, (x, y) in enumerate(((-13.0, F - 12.0), (13.5, F - 13.5))):
    lathe(f'lampPost{k}', M['lamp'], [(0.0, 0.0), (0.32 * S, 0.0), (0.3 * S, 0.5 * S), (0.16 * S, 0.9 * S), (0.1 * S, 1.2 * S), (0.09 * S, 4.2 * S),
                                       (0.2 * S, 4.4 * S), (0.0, 4.45 * S)], P(x, y, 0.0), segs=12, smooth=True)
    cylinder(f'lampGlass{k}', M['lampGlass'], 0.34 * S, 0.75 * S, P(x, y, 4.42), segs=6, r2=0.42 * S)
    cylinder(f'lampCap{k}', M['lamp'], 0.5 * S, 0.45 * S, P(x, y, 5.17), segs=6, r2=0.05 * S)

R = Matrix.Rotation(math.radians(-55.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('astronomical-clock')
