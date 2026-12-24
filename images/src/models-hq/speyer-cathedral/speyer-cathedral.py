# Speyer Cathedral in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the vast
# Romanesque imperial cathedral in coursed red sandstone: the long nave, its clerestory's deep round-arched
# windows with splayed reveals between the lesenes, the open dwarf gallery under the eaves; the aisles with
# their lesenes, round-arched corbel tables and windows under lean-to roofs; the west block with its portal
# in four orders, its great window, its gable with the rising arcade and the rose, and the domed octagon
# over it between the two square west towers; the transept with its gables, the octagonal crossing tower
# with its dwarf gallery and ribbed dome; the choir, the two east towers and the round apse between them,
# the dwarf gallery running round it; the four towers' arcaded belfry storeys under their steep pyramid
# roofs; every roof in green copper with its standing seams and ridge rolls. A modest forecourt to the
# west with the great stone bowl of the Domnapf, a paved walk round the walls, the Domgarten's lawns and
# plane trees in groups, visitors.
# Laid out with x along the church (west to east) and y across it (north positive), then turned a little
# to the camera.
# Run: blender -b --factory-startup -P speyer-cathedral.py -- speyer-cathedral-1024.png 1024 speyer-cathedral.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from hq import window_outline

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.0228, origin=(-19.0, 0.0))
S = PL.S


def soften(mat, k):
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeBump' and abs(nd.inputs['Distance'].default_value - 0.0015) < 1e-6:
            nd.inputs['Strength'].default_value = k
    return mat


M['spStone'] = cavity(soften(ashlar('spStone', '#c7896c', '#a9765f', '#d6a586', 1.8, 0.72, S), 0.3), 0.02, 0.5)
M['spTrim'] = cavity(soften(ashlar('spTrim', '#d6a185', '#b98a72', '#ddac92', 1.2, 0.55, S), 0.25), 0.02, 0.45)
M['spRecess'] = material('spRecess', '#a66c55', 0.85, vary='#9b634d', vary_scale=20)
M['spCopper'] = material('spCopper', '#6c9f8a', 0.5, vary='#5f927d', vary_scale=18, bump=0.05, bump_scale=200, metallic=0.25)
M['spSeam'] = material('spSeam', '#83b4a0', 0.45, vary='#79aa96', vary_scale=18, metallic=0.25)
M['spGlass'] = material('spGlass', '#36414c', 0.32)
M['spDoor'] = material('spDoor', '#4b3527', 0.7, vary='#402c20', vary_scale=30)
M['spPave'] = soften(ashlar('spPave', '#cbc3b4', '#a8a093', '#bfb7a8', 1.3, 0.9, S), 0.3)
M['spPath'] = material('spPath', '#c9b99c', 0.95, vary='#bdad90', vary_scale=60, bump=0.2, bump_scale=500)
M['spBowl'] = cavity(soften(ashlar('spBowl', '#b98469', '#96654f', '#c4917a', 0.9, 0.5, S), 0.3), 0.02, 0.5)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def sdf_rect(x, y, rect_):
    x0, y0, x1, y1 = rect_
    qx = abs(x - (x0 + x1) / 2) - (x1 - x0) / 2
    qy = abs(y - (y0 + y1) / 2) - (y1 - y0) / 2
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)


def seg_d(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


# ------------------------------------------------------------------ the ground: the forecourt, the walk round the walls, the Domgarten's lawns
FOOT = [(-71.0, -15.5, -52.0, 15.5), (-52.0, -16.0, -14.0, 16.0), (-57.7, -16.7, -49.3, 16.7), (-14.0, -27.0, 14.0, 27.0),
        (14.0, -8.0, 32.0, 8.0), (18.6, -16.8, 27.4, 16.8)]
FORE = (-83.0, -15.0, -71.0, 15.0)
PATHS = [[(-30.0, -18.0), (-31.0, -40.0), (-34.0, -66.0)], [(20.0, -28.0), (24.0, -45.0), (30.0, -60.0)], [(-75.0, 15.0), (-70.0, 34.0), (-62.0, 50.0)]]


def foot_d(xm, ym):
    return min(min(sdf_rect(xm, ym, r) for r in FOOT), math.hypot(xm - 32.0, ym) - 8.2)


class Ground(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) < RIM_IN:
            xm, ym = to_m(x, y)
            if foot_d(xm, ym) < 3.2 or sdf_rect(xm, ym, FORE) < 0.0:
                return IPAVE
            if any(seg_d(xm, ym, p[k], p[k + 1]) < 1.6 for p in PATHS for k in range(len(p) - 1)):
                return IPATH
        return Land.pick(self, z, nzv, x, y)


land = Ground(base=lambda x, y: 0.0, grass=('#6f9f47', '#79a94e'))
IPAVE = land.mat(M['spPave'])
IPATH = land.mat(M['spPath'])
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ helpers on a wall: (x, y) a point on its face, (nx, ny) out of it, u along it
def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def slab(role, x, y, nx, ny, d0, d1, u0, z0, u1, z1):
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0, z0, u1, z1))


def frame_outline(w_out, h_out, w_in, h_in):
    """A round-arched band between two openings, as (u, z) points, open at the foot."""
    outer = window_outline(w_out, h_out, 'round')
    inner = window_outline(w_in, h_in, 'round')
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


def splay(x, y, nx, ny, z, w, h, depth=0.6, flare=0.35, border=0.3, role='trim'):
    """A deep round-arched window: its reveal splaying out from the glass to an arched surround standing
    `depth` proud of the wall, the sill sloping with it."""
    bm = K.bm(role)

    def ring(ww, hh, z0, d):
        return [bm.verts.new(PL.p(x - ny * u + nx * d, y + nx * u + ny * d, z0 + v)) for u, v in window_outline(ww, hh, 'round')]
    i0 = ring(w, h, z, 0.0)
    i1 = ring(w + 2 * flare, h + 1.5 * flare, z - 0.5 * flare, depth)
    wo, ho, zo = w + 2 * flare + 2 * border, h + 1.5 * flare + 1.5 * border, z - 0.5 * flare - 0.5 * border
    o1 = ring(wo, ho, zo, depth)
    o0 = ring(wo, ho, zo, 0.0)
    n = len(i0)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((i0[k], i0[j], i1[j], i1[k]))
        bm.faces.new((i1[k], i1[j], o1[j], o1[k]))
        bm.faces.new((o1[k], o1[j], o0[j], o0[k]))
        bm.faces.new((o0[k], o0[j], i0[j], i0[k]))
    K.opening('glass', x, y, z, w, h, nx, ny, 'round', 0.08)


def gallery(x, y, nx, ny, u0, u1, z, h=2.3, bay=1.5):
    """The dwarf gallery: an open arcade on its ledge, the dark passage behind its arches, its cornice over."""
    n = max(2, round((u1 - u0) / bay))
    bw = (u1 - u0) / n
    slab('trim', x, y, nx, ny, 0.0, 0.75, u0, z - 0.4, u1, z)
    for i in range(n):
        uc = u0 + bw * (i + 0.5)
        K.opening('dark', *at(x, y, nx, ny, uc), z, bw - 0.32, h - 0.2, nx, ny, 'round', 0.1)
        K.relief('trim', x, y, nx, ny, 0.0, 0.6, [(uc + a, z + b) for a, b in Kit.arch_band(bw, h, bw - 0.32, h - 0.2, 'round')])
    slab('trim', x, y, nx, ny, 0.0, 0.85, u0, z + h, u1, z + h + 0.4)
    slab('trim', x, y, nx, ny, 0.0, 1.05, u0, z + h + 0.4, u1, z + h + 0.7)


def frieze(x, y, nx, ny, u0, u1, z, size=1.2, h=0.8):
    """A round-arched corbel table hanging under z, its course over it."""
    n = max(2, round((u1 - u0) / size))
    bw = (u1 - u0) / n
    for i in range(n):
        uc = u0 + bw * (i + 0.5)
        K.relief('trim', x, y, nx, ny, 0.0, 0.22, [(uc + a, z - h + b) for a, b in Kit.arch_band(bw, h, bw - 0.28, h - 0.16, 'round')])
        K.opening('recess', *at(x, y, nx, ny, uc), z - h, bw - 0.28, h - 0.16, nx, ny, 'round', 0.08)
    slab('trim', x, y, nx, ny, 0.0, 0.4, u0, z, u1, z + 0.3)


def lesene(x, y, nx, ny, u, z0, z1, w=1.1, out=0.32):
    slab('trim', x, y, nx, ny, 0.0, out, u - w / 2, z0, u + w / 2, z1)


def strip(pts, inner, outer):
    """A band along an open (u, z) line, `outer` metres out from it (left of its travel) and `inner` in."""
    ns = []
    for a, b in zip(pts, pts[1:]):
        du, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(du, dz)
        ns.append((-dz / ln, du / ln))

    def off(k, o):
        if k == 0 or k == len(pts) - 1:
            nn = ns[0] if k == 0 else ns[-1]
            return pts[k][0] + nn[0] * o, pts[k][1] + nn[1] * o
        a, b = ns[k - 1], ns[k]
        dot = a[0] * b[0] + a[1] * b[1]
        return pts[k][0] + o * (a[0] + b[0]) / (1 + dot), pts[k][1] + o * (a[1] + b[1]) / (1 + dot)
    return [off(k, outer) for k in range(len(pts))] + [off(k, -inner) for k in reversed(range(len(pts)))]


def gable_wall(x, y, nx, ny, hw, z, rise, oculus=0.0):
    """A stone gable over a wall: its coping standing proud, a rising arcade under it, a rose."""
    K.relief('stone', x, y, nx, ny, -0.9, 0.0, [(-hw, z), (hw, z), (0.0, z + rise)])
    K.relief('trim', x, y, nx, ny, -1.0, 0.3, strip([(-hw - 0.2, z), (0.0, z + rise), (hw + 0.2, z)], 0.1, 0.45))
    n = max(4, int(hw / 1.3))
    bw = hw / n
    for s in (-1, 1):
        for i in range(n - 1):
            uc = s * (hw - bw * (i + 0.5))
            top = z + rise * (1 - abs(uc) / hw) - 0.55
            if oculus and abs(uc) < oculus + 1.5 or top - 0.9 < z + 1.2:
                continue
            K.relief('trim', x, y, nx, ny, 0.0, 0.22, [(uc + a, top - 0.9 + b) for a, b in Kit.arch_band(bw, 0.9, bw - 0.26, 0.74, 'round')])
            K.relief('trim', x, y, nx, ny, 0.0, 0.18, rect(uc - 0.13, z + 0.4, uc + 0.13, top - 0.9))
    if oculus:
        px, py = at(x, y, nx, ny, 0.0)
        K.rose(px, py, z + rise * 0.4, oculus, nx, ny, M['spTrim'], M['spGlass'], spokes=8, name=f'rose{x:.0f}{y:.0f}')


def pitched(along, a0, a1, b0, b1, ze, zr, t=0.35, over=0.6, seam=1.3):
    """A copper roof pitched over b0..b1, its ridge along `along` from a0 to a1: standing seams down both
    slopes and a roll on the ridge."""
    bm_ = (b0 + b1) / 2
    slope = (zr - ze) / (bm_ - b0)
    ze2 = ze - slope * over
    prism = K.prism_y if along == 'y' else K.prism_x
    sides = ((b0 - over, ze2), (b1 + over, ze2))
    for be, zz in sides:
        prism('copper', a0, a1, [(be, zz), (bm_, zr), (bm_, zr + t), (be, zz + t)])
    n = int((a1 - a0) / seam)
    for k in range(1, n):
        a = a0 + (a1 - a0) * k / n
        for be, zz in sides:
            prism('seam', a - 0.09, a + 0.09, [(be, zz + t - 0.03), (bm_, zr + t - 0.03), (bm_, zr + t + 0.14), (be, zz + t + 0.14)])
    prism('seam', a0, a1, [(bm_ - 0.3, zr + t - 0.06), (bm_ + 0.3, zr + t - 0.06), (bm_ + 0.3, zr + t + 0.16), (bm_, zr + t + 0.34), (bm_ - 0.3, zr + t + 0.16)])


def lean_to(along, a0, a1, hi, lo, t=0.35, seam=1.3):
    prism = K.prism_y if along == 'y' else K.prism_x
    (bh, zh), (bl, zl) = hi, lo
    prism('copper', a0, a1, [(bh, zh), (bl, zl), (bl, zl + t), (bh, zh + t)])
    n = int((a1 - a0) / seam)
    for k in range(1, n):
        a = a0 + (a1 - a0) * k / n
        prism('seam', a - 0.09, a + 0.09, [(bh, zh + t - 0.03), (bl, zl + t - 0.03), (bl, zl + t + 0.14), (bh, zh + t + 0.14)])


def rib(a, b, w=0.18, t=0.16):
    """A standing seam from a to b (metres), on the surface under that line."""
    d = Vector(b) - Vector(a)
    side = d.cross(Vector((0.0, 0.0, 1.0))).normalized() * (w / 2)
    up = side.cross(d).normalized()
    if up.z < 0.0:
        up = -up
    bm = K.bm('seam')

    def quad(p):
        return [bm.verts.new(PL.p(*q)) for q in (p - side, p + side, p + side + up * t, p - side + up * t)]
    add_prism(bm, quad(Vector(a) - up * 0.04), quad(Vector(b) - up * 0.04))


def biforium(x, y, nx, ny, u, z, w, h, lights=2):
    """A belfry opening: an arched frame standing proud on its sill, its lights dark between colonnettes."""
    K.relief('trim', x, y, nx, ny, 0.0, 0.45, [(u + a, z + b) for a, b in frame_outline(w + 0.7, h + 0.35, w, h)])
    slab('trim', x, y, nx, ny, 0.0, 0.55, u - w / 2 - 0.45, z - 0.3, u + w / 2 + 0.45, z)
    lw = (w - 0.3 * (lights - 1)) / lights
    for i in range(lights):
        uc = u - w / 2 + lw / 2 + i * (lw + 0.3)
        K.opening('dark', *at(x, y, nx, ny, uc), z, lw, h - 0.15, nx, ny, 'round', 0.1)
        if i:
            cu = uc - lw / 2 - 0.15
            slab('trim', x, y, nx, ny, 0.0, 0.3, cu - 0.14, z, cu + 0.14, z + h - lw / 2 - 0.2)
            slab('trim', x, y, nx, ny, 0.0, 0.36, cu - 0.24, z + h - lw / 2 - 0.45, cu + 0.24, z + h - lw / 2 - 0.2)


# ------------------------------------------------------------------ the nave, its clerestory and the aisles
NX0, NX1, NY, AY = -52.0, -14.0, 7.0, 16.0
NXC = (NX0 + NX1) / 2
K.box('stone', NX0, -NY, NX1, NY, -0.2, 33.0)
K.box('stone', NX0, -AY, NX1, AY, -0.2, 16.0)
BAYX = [NX0 + 0.8 + k * (NX1 - NX0 - 1.6) / 6 for k in range(7)]
for s in (-1, 1):
    ny = float(s)
    slab('trim', NXC, s * AY, 0.0, ny, 0.0, 0.4, NX0 - NXC, -0.2, NX1 - NXC, 1.3)
    for x in BAYX:
        lesene(NXC, s * AY, 0.0, ny, x - NXC, 1.3, 14.3)
    for k in range(6):
        xa, xb = BAYX[k] + 0.55, BAYX[k + 1] - 0.55
        frieze(NXC, s * AY, 0.0, ny, xa - NXC, xb - NXC, 14.3)
        splay(*at(NXC, s * AY, 0.0, ny, (xa + xb) / 2 - NXC), 0.0, ny, 5.2, 2.0, 5.0)
    slab('trim', NXC, s * AY, 0.0, ny, 0.0, 0.55, NX0 - NXC, 14.6, NX1 - NXC, 15.4)
    slab('trim', NXC, s * AY, 0.0, ny, 0.0, 0.8, NX0 - NXC, 15.4, NX1 - NXC, 16.0)
    lean_to('x', NX0, NX1, (s * NY, 21.6), (s * (AY + 0.8), 15.7))
    for x in BAYX:                                                       # the clerestory
        lesene(NXC, s * NY, 0.0, ny, x - NXC, 21.7, 28.6, w=1.0)
    for k in range(6):
        xa, xb = BAYX[k] + 0.5, BAYX[k + 1] - 0.5
        splay(*at(NXC, s * NY, 0.0, ny, (xa + xb) / 2 - NXC), 0.0, ny, 22.9, 2.2, 4.4, depth=0.55)
    gallery(NXC, s * NY, 0.0, ny, NX0 - NXC + 0.3, NX1 - NXC, 29.0)
pitched('x', NX0 - 1.0, -6.0, -NY, NY, 33.0, 44.5)

# ------------------------------------------------------------------ the west block: portal, window, gable and rose; its domed octagon
WX0, WX1, WY = -71.0, NX0, 15.5
K.box('stone', WX0, -WY, WX1, WY, -0.2, 34.0)
slab('trim', WX0, 0.0, -1.0, 0.0, 0.0, 0.45, -WY, -0.2, WY, 1.6)
for u in (-WY + 0.7, -5.6, 5.6, WY - 0.7):
    lesene(WX0, 0.0, -1.0, 0.0, u, 1.6, 29.2, w=1.4, out=0.4)
K.portal(WX0, 0.0, 1.6, 4.4, 7.6, -1.0, 0.0, orders=4, shape='round', frame='trim', inner='stone', door='doorw', step=0.6)
for k in range(3):
    slab('trim', WX0, 0.0, -1.0, 0.0, 0.0, 3.2 - 0.9 * k, -4.6 + 0.4 * k, -0.2 + 0.3 * k, 4.6 - 0.4 * k, 0.15 + 0.3 * k)
splay(WX0, 0.0, -1.0, 0.0, 14.5, 3.4, 8.0, depth=0.8, flare=0.5, border=0.4)
for u in (-10.4, 10.4):
    splay(*at(WX0, 0.0, -1.0, 0.0, u), -1.0, 0.0, 7.0, 2.2, 5.6)
    splay(*at(WX0, 0.0, -1.0, 0.0, u), -1.0, 0.0, 19.5, 2.2, 5.6)
gallery(WX0, 0.0, -1.0, 0.0, -WY + 1.4, WY - 1.4, 29.6, bay=1.6)
gable_wall(WX0, 0.0, -1.0, 0.0, WY, 34.0, 11.6, oculus=1.8)
pitched('x', WX0 + 0.4, WX1 + 1.0, -WY, WY, 34.0, 45.0)
slab('trim', -63.8, -WY, 0.0, -1.0, 0.0, 0.4, -7.2, -0.2, 6.1, 1.6)            # its south face, west of the tower
lesene(-63.8, -WY, 0.0, -1.0, -6.5, 1.6, 33.1, w=1.4, out=0.4)
for u in (-3.0, 3.0):
    splay(*at(-63.8, -WY, 0.0, -1.0, u), 0.0, -1.0, 8.0, 2.0, 5.4)
    splay(*at(-63.8, -WY, 0.0, -1.0, u), 0.0, -1.0, 21.0, 2.0, 5.4)
frieze(-63.8, -WY, 0.0, -1.0, -5.8, 6.1, 33.4)


def octagon(cx, cy, rf, z0, z1, z_win, dome_h, lights, gal_bays, name):
    """An octagonal tower: lesenes on its corners, windows in each face, the dwarf gallery under its
    cornice, and its ribbed copper dome, its lantern, ball and cross."""
    rv = rf / math.cos(math.pi / 8)
    rot = Matrix.Translation(PL.p(cx, cy, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z') @ Matrix.Translation(-PL.p(cx, cy, 0.0))
    lathe(name, M['spStone'], [(rv * S, 0.0), (rv * S, (z1 - z0) * S), (0.0, (z1 - z0) * S)], PL.p(cx, cy, z0), segs=8, matrix=rot)
    side = 2 * rf * math.tan(math.pi / 8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        nx, ny = math.cos(a), math.sin(a)
        fx, fy = cx + rf * nx, cy + rf * ny
        for s in (-1, 1):
            lesene(fx, fy, nx, ny, s * (side / 2 - 0.45), z0, z1 - 4.2, w=0.9)
        for u in ((-side * 0.2, side * 0.2) if lights == 2 else (0.0,)):
            splay(*at(fx, fy, nx, ny, u), nx, ny, z_win, 1.3, 3.6, depth=0.45, flare=0.25, border=0.22)
        gallery(fx, fy, nx, ny, -side / 2 + 0.9, side / 2 - 0.9, z1 - 4.0, h=2.2, bay=(side - 1.8) / gal_bays)
    lathe(name + 'Cornice', M['spTrim'], [((rv + 1.0) * S, 0.0), ((rv + 1.0) * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(cx, cy, z1 - 0.3), segs=8, matrix=rot)
    prof = [(rv * 1.04 * math.cos(t * math.pi / 2) ** 0.8, dome_h * math.sin(t * math.pi / 2)) for t in [k / 12 for k in range(13)]]
    prof[-1] = (0.0, dome_h)
    lathe(name + 'Dome', M['spCopper'], [(r * S, z * S) for r, z in prof], PL.p(cx, cy, z1 + 0.2), segs=8, matrix=rot)
    for k in range(8):
        a = math.pi / 8 + 2 * math.pi * k / 8
        tube(f'{name}Rib{k}', M['spSeam'], [PL.p(cx + (r + 0.12) * math.cos(a), cy + (r + 0.12) * math.sin(a), z1 + 0.2 + z) for r, z in prof[:-2]], 0.22 * S)
        b = 2 * math.pi * k / 8
        ap = math.cos(math.pi / 8)
        tube(f'{name}Seam{k}', M['spSeam'], [PL.p(cx + (r * ap + 0.06) * math.cos(b), cy + (r * ap + 0.06) * math.sin(b), z1 + 0.2 + z) for r, z in prof[:-3]],
             0.12 * S)
    lz = z1 + 0.2 + dome_h - 0.4
    lathe(name + 'Lantern', M['spStone'], [(1.4 * S, 0.0), (1.4 * S, 2.8 * S), (1.75 * S, 2.8 * S), (1.75 * S, 3.2 * S), (0.0, 3.2 * S)],
          PL.p(cx, cy, lz), segs=8, matrix=rot)
    for k in range(8):
        a = 2 * math.pi * k / 8
        K.opening('dark', cx + 1.3 * math.cos(a), cy + 1.3 * math.sin(a), lz + 0.5, 0.7, 1.8, math.cos(a), math.sin(a), 'round', 0.2)
    lathe(name + 'LanternCap', M['spCopper'], [(1.7 * S, 0.0), (0.0, 2.6 * S)], PL.p(cx, cy, lz + 3.2), segs=8, matrix=rot)
    top = lz + 5.6
    lathe(name + 'Ball', M['gold'], [(0.0, 0.0), (0.32 * S, 0.12 * S), (0.36 * S, 0.4 * S), (0.0, 0.7 * S)], PL.p(cx, cy, top), segs=12, smooth=True)
    bar(name + 'Cross', M['gold'], PL.p(cx, cy, top + 0.6), PL.p(cx, cy, top + 3.0), 0.18 * S)
    bar(name + 'CrossArm', M['gold'], PL.p(cx, cy - 0.75, top + 2.2), PL.p(cx, cy + 0.75, top + 2.2), 0.18 * S)


octagon(-61.5, 0.0, 6.8, 34.0, 50.0, 41.6, 8.0, 1, 3, 'westOctagon')


# ------------------------------------------------------------------ the four towers
def tower(cx, cy, hw, H, roof_h, faces, lower):
    """A square tower: lesenes on its corners, storeys marked by arch friezes, windows below and the
    belfry's twin and triple arcades above, under a steep copper pyramid with its hip rolls and finial."""
    K.box('stone', cx - hw, cy - hw, cx + hw, cy + hw, -0.2, H)
    levels = [z for z in (12.0, 22.0, 34.0, 40.5, 46.5) if z < H]
    for nx, ny in faces:
        fx, fy = cx + nx * hw, cy + ny * hw
        for s in (-1, 1):
            lesene(fx, fy, nx, ny, s * (hw - 0.55), 0.0, H - 0.45, w=1.1, out=0.35)
        for z in levels:
            frieze(fx, fy, nx, ny, -hw + 1.1, hw - 1.1, z - 0.3, size=1.1, h=0.7)
        for z0, z1 in zip([0.0] + levels, levels + [H]):
            if z0 < lower:
                if z0 >= 6.0:
                    splay(fx, fy, nx, ny, z0 + 2.2, 1.0, min(4.0, z1 - z0 - 4.0), depth=0.45, flare=0.25, border=0.2)
            elif z1 < H:
                biforium(fx, fy, nx, ny, 0.0, z0 + 1.0, 3.2, z1 - z0 - 2.4, lights=2)
            else:
                biforium(fx, fy, nx, ny, 0.0, z0 + 0.9, 4.6, z1 - z0 - 2.2, lights=3)
    K.band('trim', [(cx - hw, cy - hw), (cx + hw, cy - hw), (cx + hw, cy + hw), (cx - hw, cy + hw)], H - 0.45, H - 0.05, 0.4)
    K.hip('copper', cx - hw, cy - hw, cx + hw, cy + hw, H - 0.05, roof_h, over=0.6)
    apex = (cx, cy, H - 0.05 + roof_h)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        rib((cx + sx * (hw + 0.6), cy + sy * (hw + 0.6), H - 0.05), apex, w=0.3, t=0.2)
    for f in (-0.5, 0.5):
        rib((cx - hw - 0.6, cy + f * (hw + 0.6), H - 0.05), apex, w=0.14, t=0.14)
        rib((cx + f * (hw + 0.6), cy - hw - 0.6, H - 0.05), apex, w=0.14, t=0.14)
    top = apex[2]
    lathe(f'towerBall{cx:.0f}{cy:.0f}', M['gold'], [(0.0, 0.0), (0.4 * S, 0.15 * S), (0.45 * S, 0.5 * S), (0.0, 0.9 * S)], PL.p(cx, cy, top - 0.1), segs=12, smooth=True)
    bar(f'towerCross{cx:.0f}{cy:.0f}', M['gold'], PL.p(cx, cy, top + 0.7), PL.p(cx, cy, top + 3.0), 0.2 * S)
    bar(f'towerCrossArm{cx:.0f}{cy:.0f}', M['gold'], PL.p(cx - 0.8, cy, top + 2.2), PL.p(cx + 0.8, cy, top + 2.2), 0.2 * S)


tower(-53.5, -12.5, 4.2, 52.0, 15.0, ((0.0, -1.0), (-1.0, 0.0)), 34.0)
tower(-53.5, 12.5, 4.2, 52.0, 15.0, ((0.0, -1.0), (-1.0, 0.0)), 34.0)
tower(23.0, -12.4, 4.4, 52.5, 18.0, ((0.0, -1.0), (-1.0, 0.0)), 34.0)
tower(23.0, 12.4, 4.4, 52.5, 18.0, ((0.0, -1.0), (-1.0, 0.0)), 34.0)

# ------------------------------------------------------------------ the transept and the crossing tower
TX0, TX1, TY = -14.0, 14.0, 27.0
K.box('stone', TX0, -TY, TX1, TY, -0.2, 33.0)
slab('trim', 0.0, -TY, 0.0, -1.0, 0.0, 0.45, TX0, -0.2, TX1, 1.4)
for u in (TX0 + 0.7, -4.8, 4.8, TX1 - 0.7):
    lesene(0.0, -TY, 0.0, -1.0, u, 1.4, 28.6, w=1.4, out=0.4)
for u in (-9.4, 0.0, 9.4):
    splay(*at(0.0, -TY, 0.0, -1.0, u), 0.0, -1.0, 6.0, 2.4, 6.0)
    splay(*at(0.0, -TY, 0.0, -1.0, u), 0.0, -1.0, 18.6, 2.4, 6.0)
gallery(0.0, -TY, 0.0, -1.0, TX0 + 1.4, TX1 - 1.4, 29.4)
gable_wall(0.0, -TY, 0.0, -1.0, 14.0, 33.0, 12.1, oculus=1.7)
gable_wall(0.0, TY, 0.0, 1.0, 14.0, 33.0, 12.1)
slab('trim', TX0, -21.5, -1.0, 0.0, 0.0, 0.45, -5.5, -0.2, 5.5, 1.4)    # its west face, south of the aisle
for u in (-5.0, 5.0):
    lesene(TX0, -21.5, -1.0, 0.0, u, 1.4, 31.2, w=1.2, out=0.4)
splay(TX0, -21.5, -1.0, 0.0, 6.0, 2.2, 5.6)
splay(TX0, -21.5, -1.0, 0.0, 19.0, 2.2, 5.6)
frieze(TX0, -21.5, -1.0, 0.0, -4.4, 4.4, 32.4)
pitched('y', -TY + 0.4, TY - 0.4, TX0, TX1, 33.0, 44.5)
octagon(0.0, 0.0, 8.4, 33.0, 55.0, 46.0, 9.5, 2, 4, 'crossing')

# ------------------------------------------------------------------ the choir and the apse
CX0, CX1, CYw = TX1, 32.0, 8.0
K.box('stone', CX0, -CYw, CX1, CYw, -0.2, 33.0)
splay(16.3, -CYw, 0.0, -1.0, 20.0, 1.8, 5.0, depth=0.5)
gallery(16.3, -CYw, 0.0, -1.0, -2.1, 2.1, 29.4, bay=1.4)
pitched('x', 6.0, CX1 - 0.4, -CYw, CYw, 33.0, 44.5)
gable_wall(CX1, 0.0, 1.0, 0.0, CYw, 33.0, 12.1)
AR, AH = 8.2, 30.5
K.apse(CX1, 0.0, AR, AH, 8.5, 0.0, wall='stone', roof='copper', trim='trim', recess='recess', bays=0, windows=(), plinth=1.3)
for k in range(1, 6):
    a = -math.pi / 2 + math.pi * k / 6
    c, s_ = math.cos(a), math.sin(a)
    lesene(CX1 + AR * c, AR * s_, c, s_, 0.0, 1.3, 26.4, w=1.0, out=0.3)
for d in (-75.0, -45.0, -15.0, 15.0, 45.0, 75.0):
    a = math.radians(d)
    c, s_ = math.cos(a), math.sin(a)
    splay(CX1 + AR * c, AR * s_, c, s_, 11.5, 1.9, 6.2, depth=0.5, flare=0.3, border=0.25)
    splay(CX1 + AR * c, AR * s_, c, s_, 2.4, 1.3, 2.2, depth=0.4, flare=0.2, border=0.2)
NG = 22
for k in range(NG):                                                      # the dwarf gallery round the apse
    a = -math.pi / 2 + math.pi * (k + 0.5) / NG
    c, s_ = math.cos(a), math.sin(a)
    bw = math.pi * AR / NG
    px, py = CX1 + AR * c, AR * s_
    slab('trim', px, py, c, s_, 0.0, 0.75, -bw / 2, 26.4, bw / 2, 26.8)
    K.opening('dark', px, py, 26.8, bw - 0.3, 2.1, c, s_, 'round', 0.1)
    K.relief('trim', px, py, c, s_, 0.0, 0.6, [(a_, 26.8 + b_) for a_, b_ in Kit.arch_band(bw, 2.3, bw - 0.3, 2.1, 'round')])
    slab('trim', px, py, c, s_, 0.0, 0.85, -bw / 2, 29.1, bw / 2, 29.6)
for k in range(1, 24, 2):
    a = -math.pi / 2 + math.pi * k / 24
    rib((CX1 + (AR + 0.45) * math.cos(a), (AR + 0.45) * math.sin(a), AH + 0.05), (CX1, 0.0, AH + 8.4))

# ------------------------------------------------------------------ the Domnapf, plane trees, visitors
DX, DY = -77.5, -2.5
K.box('stone', DX - 3.6, DY - 3.6, DX + 3.6, DY + 3.6, -0.2, 0.2)
lathe('domnapfFoot', M['spBowl'], [(1.5 * S, 0.0), (1.5 * S, 0.35 * S), (1.0 * S, 0.5 * S), (0.85 * S, 1.1 * S), (0.0, 1.1 * S)], PL.p(DX, DY, 0.0), segs=24)
lathe('domnapf', M['spBowl'], [(r * S, z * S) for r, z in ((0.9, 0.0), (1.9, 0.45), (2.6, 1.1), (2.8, 1.45), (2.5, 1.45), (2.2, 1.2), (0.0, 0.95))],
      PL.p(DX, DY, 1.05), segs=40, smooth=True)


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S
    if foot_d(xm, ym) < 4.5 + m or sdf_rect(xm, ym, FORE) < 2.0 + m:
        return True
    return any(seg_d(xm, ym, p[k], p[k + 1]) < 2.2 + m for p in PATHS for k in range(len(p) - 1))


PLANE = ('#4f8a3a', '#5b9641', '#467d33')
for (gx, gy, gr), seed in (((-50.0, -38.0, 8.0), 71), ((2.0, -46.0, 7.0), 72), ((36.0, -24.0, 5.0), 73), ((-42.0, 36.0, 8.0), 74),
                           ((2.0, 44.0, 8.0), 75), ((36.0, 28.0, 5.5), 76), ((-72.0, -30.0, 5.0), 77)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.085, density=1.6, cap=12, seed=seed, gaps=0.05, edge=0.2, colours=PLANE,
         avoid=keep_clear)
grass_drifts(land, area=None, size=0.02, density=2.0, cap=300, seed=78, colours=('#79a94e', '#6a9a44', '#84b057'), avoid=keep_clear)

spots = [(-80.0, -10.0), (-79.0, 6.0), (-75.0, -9.0), (-74.5, 4.0), (-81.0, 1.0), (-76.0, 10.0), (-73.5, -12.5), (-80.5, -5.5),
         (-66.0, -18.5), (-60.0, -18.8), (-46.0, -18.5), (-38.0, -18.7), (-31.0, -24.0), (-31.5, -33.0), (-24.0, -18.6), (-18.0, -18.8),
         (-9.0, -29.5), (-3.0, -29.8), (6.0, -29.6), (11.0, -29.4), (20.5, -33.0), (17.0, -19.0), (26.0, -19.4), (34.0, -10.5), (-72.5, 18.0),
         (-70.0, 30.0), (-33.0, -50.0), (24.0, -48.0), (-83.0, -1.0), (-68.0, -16.0)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=88)

K.build({'stone': M['spStone'], 'trim': M['spTrim'], 'recess': M['spRecess'], 'copper': M['spCopper'], 'seam': M['spSeam'],
         'glass': M['spGlass'], 'dark': M['shadow'], 'doorw': M['spDoor']})

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('speyer-cathedral')
