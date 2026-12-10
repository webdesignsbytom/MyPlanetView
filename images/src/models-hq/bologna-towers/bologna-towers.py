# The Two Towers of Bologna in the high-quality look (hq.py), laid out in metres: the tall, slender
# Asinelli tower of brick, 97 metres, leaning a little, its rows of putlog holes, the corbelled
# battlements and the little lantern at its top, and the crenellated Rocchetta wrapped round its foot
# with its arcade; beside it the short Garisenda, cut down to 48 metres, leaning hard, its foot of
# pale selenite; Piazza di Porta Ravegnana round them, edged by red and ochre palazzi on their long
# porticoes, with their shutters and tiled roofs, and people.
# Run: blender -b --factory-startup -P bologna-towers.py -- bologna-towers-1024.png 1024 bologna-towers.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1119)
S = 0.034                       # scene units per metre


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
        br.inputs['Color2'].default_value = (0.86, 0.85, 0.83, 1)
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


M['brick'] = ashlar('towerBrick', '#a3604a', '#8a4f3c', '#b2705a', 0.6, 0.25)
M['brick2'] = ashlar('garisendaBrick', '#9a5b44', '#82493a', '#aa6a52', 0.6, 0.25)
M['selenite'] = ashlar('selenite', '#d8d1c2', '#bfb7a6', '#e2dccf', 1.1, 0.5)
M['dark'] = material('holeDark', '#2a2019', 0.9)
M['setts'] = masonry('bolognaSetts', '#a59c8d', '#857c6e', scale=260, rough=0.85, vary='#968d7e')
M['shutter'] = material('shutterGreen', '#4f6a4a', 0.6)
M['roofTile'] = material('coppi', '#b4613e', 0.75, vary='#a2553a', vary_scale=60, bump=0.4, bump_scale=500)
M['portico'] = material('porticoShade', '#6e4a3a', 0.9)
WALLS = [material(f'palazzo{i}', c, 0.85, vary=v, vary_scale=20, bump=0.15, bump_scale=300) for i, (c, v) in
         enumerate((('#b8573d', '#a94f37'), ('#cf8a4c', '#c27f44'), ('#c46a40', '#b65f39'), ('#d9a868', '#cc9c5d'), ('#a9472f', '#9c412b')))]
bpy.data.objects['turf'].data.materials[0] = M['setts']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def hexa(bm, lo, hi, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in lo], [bm.verts.new(P(x, y, z1)) for x, y in hi])


def lean(cx, cy, kx, ky):
    """The tower's lean: a shear about its foot."""
    f = P(cx, cy, 0.0)
    sh = Matrix(((1, 0, kx, 0), (0, 1, ky, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    return Matrix.Translation(f) @ sh @ Matrix.Translation(-f)


def merlons(bm, x0, y0, x1, y1, z, t, h=1.6, w=0.9, gap=0.8):
    """Swallow-tailed Ghibelline merlons along a wall top from (x0, y0) to (x1, y1), t thick."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int((L + gap) // (w + gap)))
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    shape = [(-0.5, 0.0), (0.5, 0.0), (0.5, 1.0), (0.14, 1.0), (0.0, 0.72), (-0.14, 1.0), (-0.5, 1.0)]
    for i in range(n):
        c = (L - (n * w + (n - 1) * gap)) / 2 + w / 2 + i * (w + gap)
        mx, my = x0 + ux * c, y0 + uy * c
        add_prism(bm, [bm.verts.new(P(mx + ux * a * w - nx * t / 2, my + uy * a * w - ny * t / 2, z + b * h)) for a, b in shape],
                  [bm.verts.new(P(mx + ux * a * w + nx * t / 2, my + uy * a * w + ny * t / 2, z + b * h)) for a, b in shape])


def holes(specs, cx, cy, half, z0, z1, rows, cols, keep=0.7, size=0.4):
    """Putlog holes and a few slit windows on the four faces of a square shaft."""
    for side, (nx, ny) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        for r in range(rows):
            z = z0 + (z1 - z0) * (r + 0.5) / rows
            hz = half(z)
            for c in range(cols):
                if rng.random() > keep:
                    continue
                t = (c + 0.5) / cols * 2 - 1
                x = cx + nx * hz - ny * t * hz * 0.8
                y = cy + ny * hz + nx * t * hz * 0.8
                q = P(x, y, z)
                specs.append((q.x, q.y, q.z, size * S, size * S, (nx, ny), 'rect'))


# ------------------------------------------------------------------ the Asinelli tower and its Rocchetta
AX, AY, AH = -5.0, 3.0, 89.5
A_LEAN = lean(AX, AY, -0.0225, 0.004)
ha = lambda z: 4.0 - 0.4 * z / AH
tw = bmesh.new()
hexa(tw, [(AX - 4.0, AY - 4.0), (AX + 4.0, AY - 4.0), (AX + 4.0, AY + 4.0), (AX - 4.0, AY + 4.0)],
     [(AX - 3.6, AY - 3.6), (AX + 3.6, AY - 3.6), (AX + 3.6, AY + 3.6), (AX - 3.6, AY + 3.6)], -0.3, AH)
mbox(tw, AX - 4.1, AX + 4.1, AY - 4.1, AY + 4.1, AH - 0.6, AH + 0.9)            # the corbelled top
for (x0, y0, x1, y1) in ((AX - 4.1, AY - 4.1, AX + 4.1, AY - 4.1), (AX + 4.1, AY - 4.1, AX + 4.1, AY + 4.1),
                         (AX + 4.1, AY + 4.1, AX - 4.1, AY + 4.1), (AX - 4.1, AY + 4.1, AX - 4.1, AY - 4.1)):
    ux, uy = (x1 - x0) / 8.2, (y1 - y0) / 8.2
    merlons(tw, x0 + ux * 0.7 - uy * 0.3, y0 + uy * 0.7 + ux * 0.3, x1 - ux * 0.7 - uy * 0.3, y1 - uy * 0.7 + ux * 0.3, AH + 0.9, 0.5, h=1.4, w=0.8, gap=0.7)
mbox(tw, AX - 1.8, AX + 1.8, AY - 1.8, AY + 1.8, AH + 0.5, AH + 6.2)             # the lantern
bmesh.ops.transform(tw, matrix=A_LEAN, verts=tw.verts)
finish('asinelli', tw, M['brick'], smooth_sides=False)
corb = bmesh.new()
for k in range(10):                                                              # the corbels under the battlements
    t = -3.4 + 6.8 * (k + 0.5) / 10
    for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        if nx:
            a, b = sorted((AX + nx * 3.5, AX + nx * 4.0))
            mbox(corb, a, b, AY + t - 0.25, AY + t + 0.25, AH - 2.0, AH - 0.55)
        else:
            a, b = sorted((AY + ny * 3.5, AY + ny * 4.0))
            mbox(corb, AX + t - 0.25, AX + t + 0.25, a, b, AH - 2.0, AH - 0.55)
bmesh.ops.transform(corb, matrix=A_LEAN, verts=corb.verts)
finish('corbels', corb, M['brick'], smooth_sides=False)
lr = bmesh.new()
bmesh.ops.create_cone(lr, cap_ends=True, cap_tris=False, segments=4, radius1=2.75 * S, radius2=0.0, depth=2.4 * S,
                      matrix=Matrix.Translation(P(AX, AY, AH + 7.4)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
bmesh.ops.create_cone(lr, cap_ends=True, cap_tris=False, segments=8, radius1=0.06 * S, radius2=0.06 * S, depth=3.0 * S,
                      matrix=Matrix.Translation(P(AX, AY, AH + 9.6)))
bmesh.ops.transform(lr, matrix=A_LEAN, verts=lr.verts)
finish('lanternRoof', lr, M['roofTile'], smooth_sides=False)
spec = []
holes(spec, AX, AY, lambda z: 4.0 - 0.4 * z / AH, 12.5, AH - 3.0, 24, 4, keep=0.55)
for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
    for z in (AH + 1.6,):
        q = P(AX + nx * 1.8, AY + ny * 1.8, z)
        spec.append((q.x, q.y, q.z, 1.4 * S, 2.8 * S, (nx, ny), 'round'))
windows('asinelliHoles', M['dark'], spec, depth=0.006, matrix=A_LEAN)

# the Rocchetta round its foot: two crenellated wings with an arcade below
roc = bmesh.new()
RH = 11.5
mbox(roc, AX - 9.5, AX + 7.0, AY - 9.5, AY - 4.0, -0.3, 3.2)
mbox(roc, AX - 9.5, AX + 7.0, AY - 9.5, AY - 4.0, 6.4, RH)
for x0, x1 in ((AX - 9.5, AX - 7.9), (AX - 4.1, AX - 2.5), (AX + 1.3, AX + 2.9), (AX + 5.4, AX + 7.0)):
    mbox(roc, x0, x1, AY - 9.5, AY - 4.0, 3.2, 6.4)
for xc in (AX - 6.0, AX - 0.6, AX + 4.15):
    hw = {AX - 6.0: 1.9, AX - 0.6: 1.9, AX + 4.15: 1.25}[xc]
    pts = arch_outline(hw, hw - 0.02, 3.2, 3.2)
    add_prism(roc, [roc.verts.new(P(xc + u, AY - 9.5, z)) for u, z in pts], [roc.verts.new(P(xc + u, AY - 4.0, z)) for u, z in pts])
mbox(roc, AX - 9.5, AX - 4.0, AY - 4.0, AY + 6.0, -0.3, RH)
merlons(roc, AX - 9.0, AY - 9.25, AX + 7.0, AY - 9.25, RH, 0.5)
merlons(roc, AX - 9.25, AY + 6.0, AX - 9.25, AY - 9.0, RH, 0.5)
merlons(roc, AX + 6.75, AY - 9.0, AX + 6.75, AY - 4.0, RH, 0.5)
finish('rocchetta', roc, M['brick'], smooth_sides=False)
spec = []
for x in (AX - 6.0, AX - 0.6, AX + 4.15):
    q = P(x, AY - 9.5, 8.0)
    spec.append((q.x, q.y, q.z, 1.1 * S, 1.8 * S, (0, -1), 'round'))
for y in (AY - 1.5, AY + 3.0):
    q = P(AX - 9.5, y, 7.6)
    spec.append((q.x, q.y, q.z, 1.1 * S, 1.8 * S, (-1, 0), 'round'))
    q = P(AX - 9.5, y, 1.2)
    spec.append((q.x, q.y, q.z, 1.3 * S, 2.4 * S, (-1, 0), 'round'))
windows('rocchettaWindows', M['dark'], spec, depth=0.008)

# ------------------------------------------------------------------ the Garisenda, leaning hard
BX, BY, BH = 8.0, -3.0, 48.0
B_LEAN = lean(BX, BY, 0.072, -0.016)
ga = bmesh.new()
hexa(ga, [(BX - 3.7, BY - 3.7), (BX + 3.7, BY - 3.7), (BX + 3.7, BY + 3.7), (BX - 3.7, BY + 3.7)],
     [(BX - 3.5, BY - 3.5), (BX + 3.5, BY - 3.5), (BX + 3.5, BY + 3.5), (BX - 3.5, BY + 3.5)], 3.3, BH)
bmesh.ops.transform(ga, matrix=B_LEAN, verts=ga.verts)
finish('garisenda', ga, M['brick2'], smooth_sides=False)
gs = bmesh.new()
mbox(gs, BX - 3.75, BX + 3.75, BY - 3.75, BY + 3.75, -0.3, 3.4)
bmesh.ops.transform(gs, matrix=B_LEAN, verts=gs.verts)
finish('garisendaFoot', gs, M['selenite'], smooth_sides=False)
spec = []
holes(spec, BX, BY, lambda z: 3.7 - 0.2 * z / BH, 6.0, BH - 1.5, 12, 4, keep=0.6)
q = P(BX, BY - 3.72, 0.2)
spec.append((q.x, q.y, q.z, 1.4 * S, 2.6 * S, (0, -1), 'round'))
windows('garisendaHoles', M['dark'], spec, depth=0.006, matrix=B_LEAN)

# ------------------------------------------------------------------ the palazzi on their porticoes
def palazzo(i, x0, x1, y0, y1, face, H, wall):
    """A palazzo over the street, its portico along the face turned to `face` ((0, -1), (1, 0) ...)."""
    bm = bmesh.new()
    nx, ny = face
    D = 3.6                                   # the portico's depth
    if ny:
        yf = y0 if ny < 0 else y1
        yi = yf - ny * D
        lo, hi = (yi, y1) if ny < 0 else (y0, yi)
        mbox(bm, x0, x1, lo, hi, -0.3, H)
        mbox(bm, x0, x1, min(yf, yi), max(yf, yi), 4.9, H)
        L = x1 - x0
    else:
        xf = x0 if nx < 0 else x1
        xi = xf - nx * D
        lo, hi = (xi, x1) if nx < 0 else (x0, xi)
        mbox(bm, lo, hi, y0, y1, -0.3, H)
        mbox(bm, min(xf, xi), max(xf, xi), y0, y1, 4.9, H)
        L = y1 - y0
    n = max(2, int(L / 3.4))
    bay = L / n
    for k in range(n + 1):                        # the portico's piers
        c = min(max(-L / 2 + k * bay, -L / 2 + 0.35), L / 2 - 0.35)
        if ny:
            xm = (x0 + x1) / 2 + c
            mbox(bm, xm - 0.35, xm + 0.35, min(yf, yi), max(yf, yi), -0.3, 3.0)
        else:
            ym = (y0 + y1) / 2 + c
            mbox(bm, min(xf, xi), max(xf, xi), ym - 0.35, ym + 0.35, -0.3, 3.0)
    for k in range(n):                            # the arches
        c = -L / 2 + (k + 0.5) * bay
        pts = arch_outline(bay / 2, min(bay / 2 - 0.36, 1.7), 3.0, 1.9)
        if ny:
            xm = (x0 + x1) / 2 + c
            add_prism(bm, [bm.verts.new(P(xm + u, yf, z)) for u, z in pts], [bm.verts.new(P(xm + u, yi, z)) for u, z in pts])
        else:
            ym = (y0 + y1) / 2 + c
            add_prism(bm, [bm.verts.new(P(xf, ym + u, z)) for u, z in pts], [bm.verts.new(P(xi, ym + u, z)) for u, z in pts])
    finish(f'palazzo{i}', bm, wall, smooth_sides=False)
    cx, cy = P((x0 + x1) / 2, (y0 + y1) / 2, 0).x, P((x0 + x1) / 2, (y0 + y1) / 2, 0).y
    hip_roof(f'palazzo{i}Roof', M['roofTile'], cx, cy, Z0 + H * S, (x1 - x0) * S, (y1 - y0) * S, min(x1 - x0, y1 - y0) * 0.28 * S, over=0.6 * S)
    sh = []
    for fl in range(int((H - 5.5) / 3.4)):
        z = 5.9 + fl * 3.4
        for k in range(n):
            c = -L / 2 + (k + 0.5) * bay
            if ny:
                q = P((x0 + x1) / 2 + c, yf, z)
            else:
                q = P(xf, (y0 + y1) / 2 + c, z)
            sh.append((q.x, q.y, q.z, 1.2 * S, 2.1 * S, face, 'rect'))
    for side in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # the other three walls' windows
        if side == face:
            continue
        sx, sy = side
        span = (y1 - y0) if sx else (x1 - x0)
        m = max(1, int(span / 3.4))
        for fl in range(-1, int((H - 5.5) / 3.4)):
            z = 1.4 if fl < 0 else 5.9 + fl * 3.4
            for k in range(m):
                c = -span / 2 + (k + 0.5) * span / m
                if sx:
                    xw = x1 if sx > 0 else x0
                    yw = (y0 + y1) / 2 + c
                    if ny and fl < 0 and (yw - yf) * ny > -D - 0.8:
                        continue
                    q = P(xw, yw, z)
                else:
                    yw = y1 if sy > 0 else y0
                    xw = (x0 + x1) / 2 + c
                    if nx and fl < 0 and (xw - xf) * nx > -D - 0.8:
                        continue
                    q = P(xw, yw, z)
                sh.append((q.x, q.y, q.z, 1.2 * S, 2.1 * S, side, 'rect'))
    windows(f'palazzo{i}Shutters', M['shutter'], sh, depth=0.006)
    dk = []                                       # the shade under the portico, on its back wall
    for k in range(n):
        c = -L / 2 + (k + 0.5) * bay
        if ny:
            q = P((x0 + x1) / 2 + c, yi, 0.0)
        else:
            q = P(xi, (y0 + y1) / 2 + c, 0.0)
        dk.append((q.x, q.y, q.z, 1.3 * S, 2.6 * S, face, 'rect'))
    windows(f'palazzo{i}Doors', M['portico'], dk, depth=0.006)


palazzo(0, -30.0, -13.0, 16.0, 28.0, (0, -1), 17.0, WALLS[0])
palazzo(1, -10.5, 5.5, 17.0, 29.0, (0, -1), 19.0, WALLS[1])
palazzo(2, 8.0, 26.0, 15.0, 27.0, (0, -1), 16.0, WALLS[2])
palazzo(3, -37.0, -25.0, -16.0, 9.0, (1, 0), 18.0, WALLS[3])
palazzo(4, 25.0, 37.0, -18.0, 8.0, (-1, 0), 17.0, WALLS[4])

for i, (x, y, rot, shirt) in enumerate(((-12.0, -10.0, 1.4, 'red'), (-10.5, -11.5, 1.9, 'white'), (2.0, -12.0, 4.6, 'blue'), (14.0, -16.0, 0.9, 'yellow'),
                                        (-5.0, -18.0, 2.2, 'green'), (19.0, -4.0, 0.3, 'denim'), (-19.0, 4.0, 3.5, 'white'), (-4.0, 12.0, 4.0, 'red'),
                                        (22.0, -20.0, 2.8, 'blue'), (-22.0, -22.0, 0.5, 'yellow'))):
    q = P(x, y, 0.0)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=Z0)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('bologna-towers')
