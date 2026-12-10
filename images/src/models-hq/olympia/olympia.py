# Olympia in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit): the
# sanctuary of Zeus where the Games began, its grey shelly limestone ruins on the grass under Aleppo
# pines: the Temple of Zeus's great stepped platform, its columns' stumps on top and their drums lying
# where the earthquakes threw them, in rows like fallen stacks of coins, the one column raised again
# standing at full height with its capital; the long Temple of Hera behind, a few of its Doric columns
# standing again among the stumps; the round Philippeion, three of its Ionic columns raised again under
# a piece of their entablature; the vaulted tunnel through the embankment into the stadium, its earth
# track between grassy banks and the stone starting line; paths, and visitors.
# Run: blender -b --factory-startup -P olympia.py -- olympia-1024.png 1024 olympia.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(776)
S = 0.027                       # scene units per metre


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


M['blocks'] = ashlar('olympiaBlocks', '#cdbf9f', '#9a8d70', '#c0b18f', 1.6, 0.45)
M['poros'] = material('poros', '#cfc2a3', 0.88, vary='#beae8c', vary_scale=10, bump=0.45, bump_scale=260)
M['porosFallen'] = material('porosFallen', '#c2b596', 0.9, vary='#b0a283', vary_scale=10, bump=0.5, bump_scale=260)
M['track'] = material('stadiumTrack', '#d8c49c', 0.95, vary='#cbb68c', vary_scale=6, bump=0.2, bump_scale=300)
M['path'] = material('olympiaPath', '#dccdaa', 0.95, vary='#cfbf9b', vary_scale=8, bump=0.2, bump_scale=300)
M['bank'] = material('bankGrass', '#79b84f', 0.85, vary='#6caa46', vary_scale=8, bump=0.15, bump_scale=400)
M['pine'] = material('aleppoPine', '#3f6d3a', 0.85, vary='#355f31', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
RC = (PLINTH_R - 0.006) / S


XO, YO = 2.0, -7.0                # the whole site moved toward the camera


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def lathe_m(name, mat, prof, x, y, z, segs=16, smooth=False):
    """A lathe from a profile in metres."""
    return lathe(name, mat, [(r * S, q * S) for r, q in prof], P(x, y, z), segs=segs, smooth=smooth)


def doric(name, x, y, z, h, r, mat=None):
    """A whole Doric column: the shaft with its slight swell, its sixteen faces reading as flutes, the
    echinus and the square abacus."""
    mat = mat or M['poros']
    lathe_m(name, mat, [(0.0, 0.0), (r, 0.0), (r * 0.98, h * 0.4), (r * 0.8, h * 0.85), (0.0, h * 0.85)], x, y, z, segs=16)
    lathe_m(name + 'Echinus', mat, [(0.0, 0.0), (r * 0.8, 0.0), (r * 0.86, h * 0.012), (r * 1.18, h * 0.07), (0.0, h * 0.07)], x, y, z + h * 0.85, segs=24, smooth=True)
    bm = bmesh.new()
    mbox(bm, x - r * 1.25, x + r * 1.25, y - r * 1.25, y + r * 1.25, z + h * 0.92, z + h)
    finish(name + 'Abacus', bm, mat, smooth_sides=False)


def stump(name, x, y, z, h, r):
    lathe_m(name, M['poros'], [(0.0, 0.0), (r, 0.0), (r * 0.99, h), (0.0, h)], x, y, z, segs=16)


def drum(bm, x, y, r, length, ang, z=None):
    """A column drum lying on its side, its axis turned `ang` from x."""
    m = Matrix.Translation(P(x, y, r if z is None else z + r)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=r * S, radius2=r * S, depth=length * S, matrix=m)


fallen = bmesh.new()
paths = bmesh.new()

# ------------------------------------------------------------------ the Temple of Zeus
ZX0, ZX1, ZY0, ZY1 = -32.0, 32.0, -20.0, 8.0
ZT = 2.55                        # the stylobate's top
zb = bmesh.new()
mbox(zb, ZX0, ZX1, ZY0, ZY1, 0.0, 1.2)                            # the foundations, standing bare
for k in range(3):                                                # the three steps
    d = 0.5 + 0.5 * k
    mbox(zb, ZX0 + d, ZX1 - d, ZY0 + d, ZY1 - d, 1.2 + 0.45 * k, 1.65 + 0.45 * k)
finish('zeusPlatform', zb, M['blocks'], smooth_sides=False)
cella = bmesh.new()
for x0, x1, y0, y1 in ((-22.0, 22.0, -12.5, -11.3), (-22.0, 22.0, -0.7, 0.5), (-22.0, -20.8, -12.5, 0.5), (20.8, 22.0, -12.5, 0.5), (-11.0, -9.8, -12.5, 0.5)):
    mbox(cella, x0, x1, y0, y1, ZT, ZT + rng.uniform(0.7, 1.4))
finish('zeusCella', cella, M['blocks'], smooth_sides=False)
CX = [-28.5 + 4.75 * i for i in range(13)]
CY = [-17.5 + 4.6 * j for j in range(6)]
RZ_, HZ = 1.1, 10.4
standing = (CX[8], CY[0])                                         # the column raised again in 2004
for i, x in enumerate(CX):
    for j, y in enumerate(CY):
        if 0 < i < 12 and 0 < j < 5:
            continue
        if (x, y) == standing:
            doric('zeusColumn', x, y, ZT, HZ, RZ_)
            continue
        if rng.random() < 0.78:
            stump(f'zeusStump{i}_{j}', x, y, ZT, rng.choice((0.5, 0.9, 1.4, 1.9)), RZ_ * 0.98)
# the drums lying in rows where the columns fell, outward from the front and the west end
for i in (1, 3, 4, 6, 10, 11):
    x0 = CX[i] + rng.uniform(-0.6, 0.6)
    ang = math.pi / 2 + rng.uniform(-0.18, 0.18)
    for k in range(rng.randint(5, 8)):
        yk = ZY0 - 1.6 - k * 1.55
        drum(fallen, x0 + (yk - ZY0) * math.cos(ang) * 0.3 + rng.uniform(-0.25, 0.25), yk, RZ_ * rng.uniform(0.94, 1.0), 1.4, ang + rng.uniform(-0.25, 0.25))
    bmesh.ops.create_cube(fallen, size=1.0, matrix=Matrix.Translation(P(x0 + rng.uniform(-1, 1), ZY0 - 3.2 - 8 * 1.55, 0.5)) @ Matrix.Rotation(rng.uniform(0, 1), 4, 'Z') @ Matrix.Diagonal((2.6 * S, 2.6 * S, 1.0 * S, 1)))
for j in (0, 1):
    for k in range(rng.randint(4, 6)):
        xk = ZX0 - 1.6 - k * 1.55
        drum(fallen, xk, CY[j] + rng.uniform(-0.4, 0.4), RZ_ * rng.uniform(0.94, 1.0), 1.4, rng.uniform(-0.25, 0.25))
for k in range(9):                                                # and a few on the platform
    drum(fallen, rng.uniform(ZX0 + 4, ZX1 - 4), rng.choice((rng.uniform(-10.5, -7.0), rng.uniform(-5.0, -2.0))), RZ_ * 0.95, 1.4, rng.uniform(0, math.pi), z=ZT)

# ------------------------------------------------------------------ the Temple of Hera
HX0, HX1, HY0, HY1 = -42.0, -4.0, 16.0, 32.0
HT = 1.3
hb = bmesh.new()
mbox(hb, HX0, HX1, HY0, HY1, 0.0, 0.6)
for k in range(2):
    mbox(hb, HX0 + 0.4 * (k + 1), HX1 - 0.4 * (k + 1), HY0 + 0.4 * (k + 1), HY1 - 0.4 * (k + 1), 0.6 + 0.35 * k, 0.95 + 0.35 * k)
for x0, x1, y0, y1 in ((-37.0, -10.0, 20.0, 21.0), (-37.0, -10.0, 27.0, 28.0), (-37.0, -36.0, 20.0, 28.0), (-11.0, -10.0, 20.0, 22.5), (-11.0, -10.0, 25.5, 28.0)):
    mbox(hb, x0, x1, y0, y1, HT, HT + rng.uniform(0.6, 1.1))       # the cella's orthostats
finish('heraPlatform', hb, M['blocks'], smooth_sides=False)
HXC = [HX0 + 1.9 + (HX1 - HX0 - 3.8) * i / 15 for i in range(16)]
HYC = [HY0 + 1.9 + (HY1 - HY0 - 3.8) * j / 5 for j in range(6)]
UP = {(2, 0), (3, 0), (4, 0), (6, 0), (0, 1), (0, 2), (9, 0), (15, 3)}
for i, x in enumerate(HXC):
    for j, y in enumerate(HYC):
        if 0 < i < 15 and 0 < j < 5:
            continue
        if (i, j) in UP:
            doric(f'heraColumn{i}_{j}', x, y, HT, 5.2, 0.6)
        elif rng.random() < 0.85:
            stump(f'heraStump{i}_{j}', x, y, HT, rng.uniform(0.3, 1.6), 0.6)
for k in range(5):                                                # capitals lying in the grass
    bmesh.ops.create_cube(fallen, size=1.0, matrix=Matrix.Translation(P(rng.uniform(HX0, HX1), HY0 - rng.uniform(2.0, 4.0), 0.3)) @ Matrix.Rotation(rng.uniform(0, 1), 4, 'Z') @ Matrix.Diagonal((1.6 * S, 1.6 * S, 0.55 * S, 1)))

# ------------------------------------------------------------------ the Philippeion
PXC, PYC = -45.0, 1.0
lathe_m('philippeionBase', M['blocks'], [(0.0, 0.0), (8.2, 0.0), (8.2, 0.35), (7.8, 0.35), (7.8, 0.7), (7.4, 0.7), (7.4, 1.05), (0.0, 1.05)], PXC, PYC, 0.0, segs=64)
annulus('philippeionWall', M['poros'], 5.4 * S, 4.8 * S, Z0 + 1.05 * S, Z0 + 2.0 * S, segs=48, center=((PXC + XO) * S, (PYC + YO) * S))
UP3 = (-2.1, -2.45, -2.8)                                         # the three raised columns' bearings
for k in range(18):
    a = 2 * math.pi * k / 18
    x, y = PXC + 6.7 * math.cos(a), PYC + 6.7 * math.sin(a)
    if any(abs(a - (u % (2 * math.pi))) < 0.05 for u in UP3):
        lathe_m(f'ionic{k}', M['poros'], [(0.0, 0.0), (0.42, 0.0), (0.42, 0.25), (0.33, 0.35), (0.31, 5.0), (0.0, 5.0)], x, y, 1.05, segs=16)
        bm = bmesh.new()                                         # the Ionic capital: its volutes as a bolster
        mbox(bm, x - 0.55, x + 0.55, y - 0.55, y + 0.55, 6.05, 6.3)
        finish(f'ionicAbacus{k}', bm, M['poros'], smooth_sides=False)
        cylinder(f'ionicVolute{k}', M['poros'], 0.24 * S, 1.3 * S, (0, 0, 0), segs=12,
                 matrix=Matrix.Translation(P(x, y, 5.8)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -0.65 * S)))
    else:
        stump(f'ionicStump{k}', x, y, 1.05, rng.uniform(0.3, 0.9), 0.33)
ent = bmesh.new()                                                 # the piece of entablature over them
pts_in = [(PXC + 6.0 * math.cos(a), PYC + 6.0 * math.sin(a)) for a in (UP3[0] + 0.08 - (UP3[0] - UP3[2] + 0.16) * t / 8 for t in range(9))]
pts_out = [(PXC + 7.4 * math.cos(a), PYC + 7.4 * math.sin(a)) for a in (UP3[0] + 0.08 - (UP3[0] - UP3[2] + 0.16) * t / 8 for t in range(9))]
ring = pts_out + list(reversed(pts_in))
add_prism(ent, [ent.verts.new(P(x, y, 6.3)) for x, y in ring], [ent.verts.new(P(x, y, 7.4)) for x, y in ring])
finish('philippeionEntablature', ent, M['poros'], smooth_sides=False)

# ------------------------------------------------------------------ the tunnel and the stadium
EX0, EX1 = 6.0, 16.0                                              # the west embankment
TY = 24.0                                                         # the tunnel's line
emb = bmesh.new()
for y0, y1 in ((9.0, TY - 2.5), (TY + 2.5, 41.0)):
    prof = [(EX0, 0.0), (EX0 + 4.0, 4.6), (EX1 - 3.0, 4.6), (EX1 + 3.0, 0.0)]
    add_prism(emb, [emb.verts.new(P(x, y0, z)) for x, z in prof], [emb.verts.new(P(x, y1, z)) for x, z in prof])
for y0, y1 in ((8.0, 18.0), (30.0, 40.0)):                         # the banks along the track
    prof = [(y0, 0.0), (y0 + 4.0, 4.0), (y1 - 4.0, 4.0), (y1, 0.0)] if y0 < TY else [(y0, 0.0), (y0 + 4.0, 4.0), (y1 - 4.0, 4.0), (y1, 0.0)]
    xa, xb = EX1 - 2.0, math.sqrt(max(0.0, (RC - 1.5) ** 2 - max(abs(y0 + YO), abs(y1 + YO)) ** 2)) - XO
    add_prism(emb, [emb.verts.new(P(xa, y, z)) for y, z in prof], [emb.verts.new(P(xb, y, z)) for y, z in prof])
finish('embankments', emb, M['bank'], smooth_sides=False)
tun = bmesh.new()
outline = arch_outline(3.6, 1.85, 0.0, 4.6, steps=14)            # the vaulted passage's west front
front = [tun.verts.new(P(EX0 + 3.0, TY + u, z)) for u, z in outline]
back = [tun.verts.new(P(EX1 - 2.0, TY + u, z)) for u, z in outline]
add_prism(tun, front, back)
mbox(tun, EX0 + 2.6, EX0 + 3.0, TY - 3.6, TY + 3.6, 0.0, 4.8)
finish('tunnel', tun, M['blocks'], smooth_sides=False)
dark = bmesh.new()
mbox(dark, EX0 + 3.2, EX1 - 2.2, TY - 1.84, TY + 1.84, 0.0, 0.05)
finish('tunnelFloor', dark, M['path'], smooth_sides=False)
xt = math.sqrt(max(0.0, (RC - 1.5) ** 2 - max(abs(18.0 + YO), abs(30.0 + YO)) ** 2)) - XO
mbox(paths, EX1 - 2.0, xt, 18.0, 30.0, 0.0, 0.12)                 # the track
line = bmesh.new()
mbox(line, EX1 + 6.0, EX1 + 6.6, 18.0, 30.0, 0.12, 0.2)           # the stone starting line
finish('startingLine', line, M['poros'], smooth_sides=False)

# ------------------------------------------------------------------ paths through the Altis
for x0, x1, y0, y1 in ((-36.0, EX0 + 3.0, 10.0, 13.0), (ZX1 + 2.0, ZX1 + 5.0, -32.0, 10.0)):
    mbox(paths, x0, x1, y0, y1, 0.0, 0.1)
finish('paths', paths, M['path'], smooth_sides=False)
finish('fallenStones', fallen, M['porosFallen'], smooth_sides=False)

# ------------------------------------------------------------------ Aleppo pines and a few cypresses; visitors
spots = []
KEEP_OUT = ((ZX0 - 11, ZX1 + 2, ZY0 - 16, ZY1 + 2), (HX0 - 1, HX1 + 1, HY0 - 4, HY1 + 1), (PXC - 9, PXC + 9, PYC - 9, PYC + 9),
            (EX0 - 1, 90, 7, 45), (-37, 10, 9, 14), (ZX1 + 1, ZX1 + 6, -34, 11))


def free(x, y, r):
    if math.hypot(x + XO, y + YO) > RC - 7.0:
        return False
    if any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in KEEP_OUT):
        return False
    return all(math.hypot(x - a, y - b) > r for a, b in spots)


def tree(x, y, kind):
    spots.append((x, y))
    q = P(x, y, 0)
    if kind == 'cypress':
        cypress(f'cypress{len(spots)}', q.x, q.y, h=rng.uniform(11.0, 15.0) * S, r=rng.uniform(1.6, 2.1) * S)
    else:
        h = rng.uniform(11.0, 15.0)
        cylinder(f'pineTrunk{len(spots)}', M['trunk'], 0.4 * S, h * 0.78 * S, P(x, y, 0), segs=8, r2=0.28 * S)
        blob_cloud(f'pine{len(spots)}', M['pine'], [(P(x + rng.uniform(-2.5, 2.5), y + rng.uniform(-2.5, 2.5), h * rng.uniform(0.78, 0.95)), rng.uniform(2.6, 3.6) * S, 0.5) for _ in range(5)])


tries = 0
while len(spots) < 22 and tries < 8000:
    tries += 1
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if free(x, y, 6.5):
        tree(x, y, 'cypress' if rng.random() < 0.2 else 'pine')
for k, (x, y, rot, shirt) in enumerate(((-36.5, -24.0, 1.0, 'red'), (-36.0, -21.0, 1.3, 'blue'), (35.5, -10.0, 2.0, 'yellow'), (35.0, -6.0, 2.4, 'white'),
                                        (-20.0, 11.5, 0.2, 'green'), (-17.0, 11.0, 0.0, 'red'), (2.0, 11.5, -0.3, 'blue'), (24.0, 23.0, 1.6, 'white'),
                                        (28.0, 26.0, 1.5, 'yellow'), (-30.0, 12.0, 0.5, 'denim'), (-12.0, -36.0, 1.8, 'white'), (14.0, -37.0, 2.2, 'red'))):
    q = P(x, y, 0.12)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('olympia')
