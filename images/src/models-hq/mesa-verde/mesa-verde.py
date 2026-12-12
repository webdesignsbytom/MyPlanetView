# Cliff Palace, Mesa Verde, in the high-quality look (hq.py): the Ancestral Puebloans' village built
# into a great alcove under the overhanging rim of the mesa: its packed rooms of shaped sandstone
# blocks rising to four storeys at the back under the alcove's smoke-darkened roof, with their
# T-shaped doors, small windows and roof beams; the Round Tower and the painted Square Tower, and two
# smaller towers; the kivas, round and roofless, sunk into the floor along the front with their
# pilasters; the sandstone cliff above with its streaks of desert varnish hanging from the rim, the
# pinyon and juniper thick on the mesa top, and the canyon falling away in front over its slickrock
# ledge and bench, with junipers and fallen boulders. The ground is the canyon's own rock and earth,
# cut at the tile's edge.
# Run: blender -b --factory-startup -P mesa-verde.py -- mesa-verde-1024.png 1024 mesa-verde.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1190)
S = 0.030                       # scene units per metre

def streaked(mat, streak='#5f4c3b', scale=(14.0, 14.0, 0.3), fade=None):
    """Desert varnish: dark streaks running down a cliff face."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0
    nz.inputs['Detail'].default_value = 2.0
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.52, (1, 1, 1, 1)
    els[1].position, els[1].color = 0.6, lin(streak)
    l.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    bsdf = n['Principled BSDF']
    src = bsdf.inputs['Base Color'].links[0].from_socket
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 0.7
    if fade:                                                       # strongest at the rim, fading down the face
        sep = n.new('ShaderNodeSeparateXYZ')
        l.new(coord.outputs['Object'], sep.inputs['Vector'])
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = fade
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = 0.1, 0.8
        l.new(sep.outputs['Z'], mr.inputs['Value'])
        l.new(mr.outputs['Result'], mul.inputs['Factor'])
    l.new(src, mul.inputs['A'])
    l.new(ramp.outputs['Color'], mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['cliff'] = streaked(layered('cliffSandstone', ['#d0ae80', '#c8a576', '#c09c6e', '#cba97b'], scale=2.4, distortion=2.6, detail=0.0, bump=0.35, bump_scale=40), fade=(G + 12.0 * S, G + 38.0 * S))
M['mesaTop'] = material('mesaTop', '#a98a66', 0.92, vary='#98805f', vary_scale=10, bump=0.25, bump_scale=200)
M['alcove'] = layered('alcoveRoof', ['#9c8366', '#86705a', '#6f5c4a', '#8f785f'], scale=4.0, distortion=1.2, detail=2.0, bump=0.3, bump_scale=40)
M['slick'] = material('slickrock', '#c7a77c', 0.85, vary='#b8966b', vary_scale=5, bump=0.35, bump_scale=60)
def by_slope(mat, steep, lo=0.7, hi=0.9):
    """Bare rock where the ground is steep, mixed in smoothly by the surface's slope."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs['Vector'])
    ramp = n.new('ShaderNodeMapRange')
    ramp.inputs['From Min'].default_value, ramp.inputs['From Max'].default_value = hi, lo
    l.new(sep.outputs['Z'], ramp.inputs['Value'])
    bsdf = n['Principled BSDF']
    src = bsdf.inputs['Base Color'].links[0].from_socket
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(ramp.outputs['Result'], mix.inputs['Factor'])
    l.new(src, mix.inputs['A'])
    mix.inputs['B'].default_value = lin(steep)
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['soil'] = material('canyonSoil', '#b38c63', 0.92, vary='#a27e58', vary_scale=8, bump=0.25, bump_scale=200)
M['scrub'] = material('scrub', '#a89065', 0.92, vary='#9a8a5e', vary_scale=14, bump=0.3, bump_scale=200)
M['ground'] = by_slope(material('canyonGround', '#b38c63', 0.92, vary='#a27e58', vary_scale=8, bump=0.25, bump_scale=200), '#c9a97e')
M['boulder'] = material('boulder', '#a3876a', 0.9, vary='#8e7559', vary_scale=6, bump=0.4, bump_scale=80)
M['floorDust'] = material('alcoveFloor', '#c9aa82', 0.92, vary='#bb9b74', vary_scale=10, bump=0.2, bump_scale=200)
M['rooms'] = masonry('puebloStone', '#c6a27a', '#866a4f', scale=190.0)
M['plaster'] = material('puebloPlaster', '#dcc6a3', 0.85, vary='#cfb893', vary_scale=20, bump=0.1, bump_scale=200)
M['paint'] = material('towerPaint', '#a4473a', 0.8)
M['recess'] = material('puebloDoor', '#2e231b', 0.8)
M['kiva'] = material('kivaFloor', '#7a604a', 0.9, vary='#6c5442', vary_scale=10)
M['beam'] = material('viga', '#5a4430', 0.8)
M['juniper'] = material('juniper', '#4f6538', 0.85, vary='#4a633a', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['soil']          # the canyon's earth, not grass, to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
RC = (PLINTH_R - 0.006) / S     # the tile's edge, in metres
YC = -2.0                       # the cliff's front line
A, D0 = 40.0, 22.0              # the alcove's half width and depth
ZF, ZT = 15.0, 38.0             # the alcove's floor and the mesa top


def smooth(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def depth(x):
    return D0 * math.sqrt(max(0.0, 1.0 - (x / A) ** 2))


def lip(x):
    return 15.0 * max(0.0, 1.0 - (x / A) ** 2) ** 0.35


def floor_z(x, y):
    d = max(depth(x), 1.0)
    return ZF + 2.5 * min(1.0, max(0.0, (y - YC) / d))


def roof_z(x, t):
    """The alcove roof's underside, t = 0 at its lip, 1 at the back wall."""
    h = lip(x)
    return ZF + h * (1 - t) + 0.6 * h * t + 3.0 * math.sin(math.pi * t) * h / 14.0


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def bench(X):
    return 21.0 + 3.0 * math.sin(X / 13.0 + 0.7)                  # a sandstone bench part way down the canyon


def slope_z(X, Y, dy):
    u = min(1.0, (dy - 5.0) / (RC + YC - 5.0))
    z = (ZF - 8.0) * (1.0 - u) ** 0.85 + 2.5 * (1.0 - smooth(-0.8, 0.8, dy - bench(X))) * (1.0 - u) ** 0.85
    return z + 0.6 * math.sin(X / 7.0) * math.sin(Y / 6.0) * smooth(8.0, 14.0, dy) * (1.0 - u)


def canyon_z(X, Y):
    dy = YC - Y
    if dy < 5.0:                                                  # the slickrock ledge under the village
        z = ZF - (ZF - slope_z(X, Y, 5.0)) * (dy / 5.0) ** 1.6
    else:
        z = slope_z(X, Y, dy)
    return z * (1.0 - smooth(0.9, 0.99, math.hypot(X, Y) / RC))


def rowgrid(name, mats, y0, y1, nrows, ncols, xr, hz, pick, smooth=False):
    """Ground in rows running along the cliff, so a ledge parallel to it stays a clean line."""
    bm = bmesh.new()
    grid = []
    for i in range(nrows + 1):
        Y = y0 + (y1 - y0) * i / nrows
        xa, xb = xr(Y)
        grid.append([bm.verts.new(P(xa + (xb - xa) * j / ncols, Y, hz(xa + (xb - xa) * j / ncols, Y))) for j in range(ncols + 1)])
    for i in range(nrows):
        for j in range(ncols):
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        f.material_index = pick(c.x / S, c.y / S, f.normal.z)
    multi(name, bm, mats, smooth=smooth)


rowgrid('canyon', [M['ground']], -RC * 0.999, YC, 190, 360,
        lambda Y: (-math.sqrt(max(0.0, RC * RC - Y * Y)) * 0.999, math.sqrt(max(0.0, RC * RC - Y * Y)) * 0.999),
        canyon_z, lambda X, Y, nz: 0, smooth=True)
KIVAS = []                                                         # the kivas along the front: (x, y, radius)
krng = random.Random(77)
kx = -A * 0.78
while kx < A * 0.8:
    r = krng.uniform(2.0, 2.5)
    if depth(kx) >= 2 * r + 2.5:
        KIVAS.append((kx, YC + max(r + 1.0, 0.16 * depth(kx)), r))
        kx += 2 * r + krng.uniform(2.5, 6.0)
    else:
        kx += 2 * r


def pit_floor(X, Y):
    for kx, ky, r in KIVAS:
        if (X - kx) ** 2 + (Y - ky) ** 2 < (r + 0.2) ** 2:
            return floor_z(kx, ky) - 2.0                          # sunk into the floor, its edge under the wall
    return floor_z(X, Y)


rowgrid('alcoveFloor', [M['floorDust']], YC, YC + D0 + 0.3, 140, 400,
        lambda Y: (-(A * math.sqrt(max(0.0, 1.0 - ((Y - YC) / D0) ** 2)) + 0.3), A * math.sqrt(max(0.0, 1.0 - ((Y - YC) / D0) ** 2)) + 0.3),
        pit_floor, lambda X, Y, nz: 0)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


# ------------------------------------------------------------------ the mesa: its cliff, the alcove's back wall, the rim cut at the tile's edge
XR = math.sqrt(RC ** 2 - YC ** 2)
NX = 80
XS = [-A * math.cos(math.pi * k / NX) for k in range(NX + 1)]  # across the alcove, close together at its ends
outline = [(-XR, YC)] + [(x, YC + depth(x)) for x in XS] + [(XR, YC)]
a0, a1 = math.atan2(YC, XR), math.pi - math.atan2(YC, XR)
outline += [(RC * math.cos(a0 + (a1 - a0) * k / 90), RC * math.sin(a0 + (a1 - a0) * k / 90)) for k in range(1, 90)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(((x * S, y * S, G - 0.001))) for x, y in outline], [bm.verts.new(P(x, y, ZT)) for x, y in outline])
bm.faces.ensure_lookup_table()
bm.faces[1].material_index = 1                                    # the top: the mesa's soil
for f in bm.faces:
    f.smooth = False
multi('mesa', bm, [M['cliff'], M['mesaTop']], smooth=False)

rings = []
NT = 14
for x in XS[1:-1]:
    d = depth(x)
    sec = [(YC, ZT), (YC, ZF + lip(x))]
    sec += [(YC + d * t, roof_z(x, t)) for t in (j / NT for j in range(1, NT))]
    sec += [(YC + d + 0.3, roof_z(x, 1.0)), (YC + d, ZT)]          # its top meets the mesa's top exactly
    rings.append([(x * S, y * S, Z0 + z * S) for y, z in sec])
bm = bmesh.new()
vs = [[bm.verts.new(p) for p in ring] for ring in rings]
n = len(rings[0])
for a, b in zip(vs, vs[1:]):
    for k in range(n):
        j = (k + 1) % n
        f = bm.faces.new((a[k], a[j], b[j], b[k]))
        f.material_index = 0 if k == 0 or k == n - 2 else (2 if k == n - 1 else 1)   # its front the cliff, its top the mesa, below the roof
for ring, rev in ((vs[0], True), (vs[-1], False)):
    f = bm.faces.new(list(reversed(ring)) if rev else ring)
    f.material_index = 0
multi('overhang', bm, [M['cliff'], M['alcove'], M['mesaTop']], smooth=False)

# ------------------------------------------------------------------ the village
rooms, plaster, paint, doors, beams = bmesh.new(), bmesh.new(), bmesh.new(), [], bmesh.new()
STOREY = 2.1


def room(x0, x1, t0, t1, storeys, plastered=False):
    xm = (x0 + x1) / 2
    d = depth(xm)
    y0, y1 = YC + t0 * d, YC + t1 * d
    base = floor_z(xm, y0) - 0.4
    cap = min(roof_z(x0, t1), roof_z(x1, t1), roof_z(xm, t0)) - 0.5
    top = min(floor_z(xm, y0) + storeys * STOREY, cap)
    if top - base < 1.6:
        return
    mbox(plaster if plastered else rooms, x0, x1, y0, y1, base, top)
    n = int((top - floor_z(xm, y0)) / STOREY + 0.2)
    for s in range(n):
        z = floor_z(xm, y0) + s * STOREY
        if rng.random() < 0.55:                                  # a T-shaped door or a little window
            u = rng.uniform(x0 + 0.8, x1 - 0.8)
            if rng.random() < 0.6:
                doors.append((u * S, (y0 - 0.04) * S, Z0 + (z + 0.35) * S, 0.5 * S, 0.9 * S, (0, -1), 'rect'))
                doors.append((u * S, (y0 - 0.04) * S, Z0 + (z + 1.2) * S, 0.95 * S, 0.45 * S, (0, -1), 'rect'))
            else:
                doors.append((u * S, (y0 - 0.04) * S, Z0 + (z + 0.9) * S, 0.4 * S, 0.4 * S, (0, -1), 'rect'))
        if s > 0 and rng.random() < 0.7:                           # the ends of roof beams
            for k in range(int((x1 - x0) / 0.8)):
                u = x0 + 0.4 + k * 0.8
                mbox(beams, u - 0.09, u + 0.09, y0 - 0.35, y0 + 0.2, z - 0.25, z - 0.07)


specials = {'round': 10.0, 'square': -16.0, 'round2': -24.0, 'square2': 22.0}
for t0, t1, lo, hi in ((0.7, 0.96, 3, 4), (0.5, 0.68, 2, 3), (0.3, 0.48, 1, 2)):
    x = -A * 0.86
    while x < A * 0.86:
        w = rng.uniform(2.8, 4.4)
        if t0 == 0.7 and min(abs(x + w / 2 - specials[k]) for k in ('square', 'square2')) < 3.0:
            x += w + 0.1
            continue
        if t0 == 0.3 and min(abs(x + w / 2 - specials[k]) for k in ('round', 'round2')) < 3.2:
            x += w + 0.1
            continue
        if rng.random() > 0.07:
            room(x, x + w, t0 + rng.uniform(-0.02, 0.03), t1, rng.randint(lo, hi), plastered=rng.random() < 0.18)
        x += w + rng.uniform(0.05, 0.4)
# the Square Tower: four storeys at the back, its upper floors plastered and painted
xs = specials['square']
d = depth(xs)
mbox(rooms, xs - 2.3, xs + 2.3, YC + 0.72 * d, YC + 0.95 * d, floor_z(xs, YC + 0.72 * d) - 0.4, floor_z(xs, YC + 0.72 * d) + 8.4)
mbox(plaster, xs - 2.32, xs + 2.32, YC + 0.72 * d - 0.02, YC + 0.72 * d + 0.3, floor_z(xs, YC + 0.72 * d) + 5.2, floor_z(xs, YC + 0.72 * d) + 8.0)
mbox(paint, xs - 2.33, xs + 2.33, YC + 0.72 * d - 0.03, YC + 0.72 * d + 0.3, floor_z(xs, YC + 0.72 * d) + 5.2, floor_z(xs, YC + 0.72 * d) + 5.9)
xs2 = specials['square2']                                         # another tower at the back, three storeys
d = depth(xs2)
mbox(plaster, xs2 - 1.9, xs2 + 1.9, YC + 0.74 * d, YC + 0.95 * d, floor_z(xs2, YC + 0.74 * d) - 0.4, floor_z(xs2, YC + 0.74 * d) + 7.0)
for s_ in range(3):
    doors.append((xs2 * S, (YC + 0.74 * d - 0.04) * S, Z0 + (floor_z(xs2, YC + 0.74 * d) + 0.9 + 2.1 * s_) * S, 0.45 * S, 0.45 * S, (0, -1), 'rect'))
finish('rooms', rooms, M['rooms'], smooth_sides=False)
finish('plastered', plaster, M['plaster'], smooth_sides=False)
finish('painted', paint, M['paint'], smooth_sides=False)
finish('vigas', beams, M['beam'], smooth_sides=False)
windows('doors', M['recess'], doors, depth=0.12 * S)
# the Round Tower
xr = specials['round']
yr = YC + 0.38 * depth(xr)
cylinder('roundTower', M['rooms'], 2.2 * S, 8.6 * S, P(xr, yr, floor_z(xr, yr) - 0.4), segs=32)
windows('roundTowerWindows', M['recess'], [((xr + 2.22 * math.cos(a)) * S, (yr + 2.22 * math.sin(a)) * S, Z0 + (floor_z(xr, yr) + z) * S, 0.35 * S, 0.35 * S, (math.cos(a), math.sin(a)), 'rect')
                                            for a, z in ((-1.9, 3.0), (-1.3, 5.4), (-2.3, 6.1))], depth=0.1 * S)
xr2 = specials['round2']
yr2 = YC + 0.4 * depth(xr2)
cylinder('roundTower2', M['rooms'], 1.8 * S, 6.4 * S, P(xr2, yr2, floor_z(xr2, yr2) - 0.4), segs=32)
windows('roundTower2Windows', M['recess'], [((xr2 + 1.82 * math.cos(a)) * S, (yr2 + 1.82 * math.sin(a)) * S, Z0 + (floor_z(xr2, yr2) + z) * S, 0.35 * S, 0.35 * S, (math.cos(a), math.sin(a)), 'rect')
                                             for a, z in ((-1.6, 2.6), (-2.2, 4.6))], depth=0.1 * S)
# the kivas along the front: round, roofless, their walls ringed with pilasters
bm, fl = bmesh.new(), bmesh.new()
for kx, ky, r in KIVAS:
    fz = floor_z(kx, ky)
    ring = [(math.cos(2 * math.pi * k / 32), math.sin(2 * math.pi * k / 32)) for k in range(32)]
    lo = [bm.verts.new(P(kx + (r + 0.45) * c, ky + (r + 0.45) * s, fz - 2.1)) for c, s in ring]
    hi = [bm.verts.new(P(kx + (r + 0.45) * c, ky + (r + 0.45) * s, fz + 0.35)) for c, s in ring]
    li = [bm.verts.new(P(kx + r * c, ky + r * s, fz - 2.1)) for c, s in ring]
    lh = [bm.verts.new(P(kx + r * c, ky + r * s, fz + 0.35)) for c, s in ring]
    for k in range(32):
        j = (k + 1) % 32
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
        bm.faces.new((li[j], li[k], lh[k], lh[j]))
        bm.faces.new((hi[k], hi[j], lh[j], lh[k]))
        bm.faces.new((lo[j], lo[k], li[k], li[j]))
    for k in range(6):                                            # the pilasters that held the roof
        a = 2 * math.pi * k / 6 + 0.3
        cx, cy = kx + (r - 0.3) * math.cos(a), ky + (r - 0.3) * math.sin(a)
        mbox(bm, cx - 0.32, cx + 0.32, cy - 0.32, cy + 0.32, fz - 2.0, fz - 0.6)
    mbox(bm, kx - 0.35, kx + 0.35, ky - 0.35, ky + 0.35, fz - 2.0, fz - 1.75)   # the hearth's rim
    bmesh.ops.create_cone(fl, cap_ends=True, cap_tris=False, segments=32, radius1=r * S, radius2=r * S, depth=0.1 * S, matrix=Matrix.Translation(P(kx, ky, fz - 1.97)))
finish('kivas', bm, M['rooms'], smooth_sides=False)
finish('kivaFloors', fl, M['kiva'], smooth_sides=False)
for k, (x, rot, shirt) in enumerate(((-29.0, 0.3, 'red'), (-27.6, 0.6, 'blue'), (27.0, 2.8, 'white'), (29.0, 2.9, 'yellow'))):
    y = YC + 0.5
    person(f'p{k}', x * S, y * S, rot, shirt, scale=1.75 * S / 0.075, z=Z0 + floor_z(x, y) * S)

# ------------------------------------------------------------------ pinyon and juniper on the mesa top and down the canyon
blobs = []
trunks = bmesh.new()
placed = []
tries = 0
n_top = n_low = 0
while (n_top < 150 or n_low < 42) and tries < 30000:
    tries += 1
    X, Y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if math.hypot(X, Y) > RC - 2.5:
        continue
    on_top = Y > YC + 1.5
    if on_top and n_top >= 150:
        continue
    if not on_top:
        if n_low >= 42 or Y > YC - 8.0 or abs(YC - Y - bench(X)) < 2.5 or (abs(X) < 12 and Y > YC - 16.0) or math.hypot(X, Y) > RC - 4.0:
            continue
    if any(math.hypot(X - a, Y - b) < (3.0 if on_top else 4.5) for a, b in placed):
        continue
    placed.append((X, Y))
    if on_top:
        n_top += 1
    else:
        n_low += 1
    zb = ZT if on_top else canyon_z(X, Y)
    h = rng.uniform(2.8, 4.4) if on_top else rng.uniform(3.5, 5.5)
    mbox(trunks, X - 0.18, X + 0.18, Y - 0.18, Y + 0.18, zb - 0.3, zb + h * 0.4)
    for j in range(3):
        blobs.append((P(X + rng.uniform(-0.7, 0.7), Y + rng.uniform(-0.7, 0.7), zb + h * (0.45 + 0.2 * j)), (1.9 - 0.4 * j) * h / 5.0 * S, 0.85))
finish('trunks', trunks, M['trunk'], smooth_sides=False)
blob_cloud('junipers', M['juniper'], blobs, subdivisions=2)
rocks = []                                                        # boulders fallen from the cliff
while len(rocks) < 12:
    X, Y = rng.uniform(-RC, RC), rng.uniform(-RC, YC - 6.0)
    if math.hypot(X, Y) > RC - 4.0 or any(math.hypot(X - a, Y - b) < 2.5 for a, b in placed):
        continue
    r = rng.uniform(0.6, 1.3)
    rocks.append((P(X, Y, canyon_z(X, Y) + 0.35 * r), r * S, 0.8))
blob_cloud('boulders', M['boulder'], rocks, subdivisions=2)

R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('mesa-verde')
