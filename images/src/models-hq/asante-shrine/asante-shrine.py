# The Asante traditional buildings, Ghana, in the high-quality look (hq.py, parts.py), laid out in metres:
# a shrine house of the kind at Besease standing for them. Four rooms round a courtyard under steep hipped
# roofs of thatch laid in overlapping courses with bound ridges; their walls polished red below and lime
# white above, divided by raised pilasters into panels worked in deep relief: double spirals like ram's
# horns, rings, fern fronds, lattices and chevrons, the red dado with raised zigzags and ribs. The front
# room's doorway in its framed surround; beyond its roof, the back room open to the courtyard on its
# raised platform, its square columns and wall plate, the relief on its back wall; the side rooms open
# the same way; in the courtyard the shrine, a forked post holding a brass basin, and the pots by it. The
# beaten red earth round the house, the sandy path to the door, the bush beyond; oil palms with arching
# fronds, plantains, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P asante-shrine.py -- asante-shrine-1024.png 1024 asante-shrine.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.115, origin=(0.0, 0.0))
S = PL.S


def coursed_thatch(name, light, dark, course):
    """Thatch (hq.py's straws streaking down the slope) with its courses pressed in as bands `course`
    metres apart, the two bumps chained so both show."""
    mat = thatch(name, light, dark, scale=60.0, streak=12.0)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    straw = [x for x in n if x.bl_idname == 'ShaderNodeBump'][0]
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Z'
    wave.wave_profile = 'SAW'
    wave.inputs['Scale'].default_value = 0.314 / (course * S)
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    bands = n.new('ShaderNodeBump')
    bands.inputs['Strength'].default_value = 0.35
    bands.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bands.inputs['Height'])
    l.new(straw.outputs['Normal'], bands.inputs['Normal'])
    l.new(bands.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return cavity(mat, 0.03, 0.45)


M['asRed'] = cavity(material('asRed', '#8b3626', 0.38, vary='#7a2f21', vary_scale=8, bump=0.12, bump_scale=200), 0.025, 0.5)
M['asWhite'] = cavity(material('asWhite', '#f1ebdf', 0.85, vary='#e4dccb', vary_scale=9, bump=0.22, bump_scale=220), 0.03, 0.42)
M['asThatch'] = coursed_thatch('asThatch', '#c3a066', '#80633a', 0.28)
M['asYard'] = material('asYard', '#b46c45', 0.95, vary='#9b5a39', vary_scale=9, bump=0.7, bump_scale=520)
M['asCourt'] = material('asCourt', '#94462d', 0.55, vary='#88402a', vary_scale=10, bump=0.2, bump_scale=300)
M['asPath'] = material('asPath', '#d0a27a', 0.95, vary='#bf916b', vary_scale=12, bump=0.5, bump_scale=560)
M['asBush'] = material('asBush', '#6e9a45', 0.9, vary='#5b8739', vary_scale=7, bump=0.5, bump_scale=300)
M['asWood'] = material('asWood', '#5a3e29', 0.8, vary='#4a3221', vary_scale=40, bump=0.2, bump_scale=300)
M['asBrass'] = material('asBrass', '#b8913a', 0.35, metallic=0.85)
M['asPot'] = material('asPot', '#7d4a33', 0.7, vary='#6e4130', vary_scale=20)
M['asPalmTrunk'] = banded(material('asPalmTrunk', '#6c5944', 0.95, vary='#5b4a38', vary_scale=40, bump=0.6, bump_scale=400), 'Z', 0.314 / (0.3 * S), strength=0.6)
M['asFrond'] = material('asFrond', '#4f8a33', 0.8, vary='#5d9a3c', vary_scale=14)
M['asFrondDark'] = material('asFrondDark', '#3d7229', 0.8, vary='#467e2f', vary_scale=14)
M['asPlantain'] = material('asPlantain', '#6aa841', 0.75, vary='#5c9838', vary_scale=10)
M['asStem'] = material('asStem', '#7f9a4a', 0.8)
Z0 = 0.05
CX, CY = 4.0, 5.8                 # the courtyard's half width and half depth
D = 2.8                           # each room's depth
WT = 0.4                          # the walls' thickness
ZR = Z0 + 1.2                     # the top of the polished red dado
ZW = Z0 + 3.5                     # the walls' top
ZP = Z0 + 0.85                    # the open rooms' platforms
OX, OY = CX + D, CY + D           # the house's outer faces


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if abs(mx) < CX and abs(my) < CY:
        return 2
    if my < -OY and abs(mx) < 0.9 + 0.06 * (-OY - my):           # the path from the door, widening
        return 3
    if PL.r(mx, my) > 12.4:
        return 0
    return 1


land = ground_tile(lambda x, y: Z0 * S, [M['asBush'], M['asYard'], M['asCourt'], M['asPath']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ helpers: thatch in courses, the relief
def loft(role, rings):
    """A closed solid through rings of (x, y, z) points, each ring the same number of points."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(*q)) for q in ring] for ring in rings]
    bm.faces.new(list(reversed(vs[0])))
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(vs[-1])


def rect_ring(cx, cy, a, b, z, along_y):
    ax, by = (b, a) if along_y else (a, b)
    return [(cx - ax, cy - by, z), (cx + ax, cy - by, z), (cx + ax, cy + by, z), (cx - ax, cy + by, z)]


def thatch_hip(cx, cy, a, b, ze, rise, tiers, along_y=False, lip=0.28, th=0.38):
    """A steep hipped roof of thatch (a half its length, b half its depth at the eaves, ze high, the
    ridge `rise` above) laid in overlapping courses, each course's thick foot standing out over the one
    below; a bound roll of thatch along the ridge."""
    def at(t):
        return a - b * t, max(b - b * t, 0.05), ze + rise * t
    top = 0.9
    for i in range(tiers + 1):
        a0, b0, z0 = at(top * i / tiers)
        out = lip * (1.0 - 0.45 * i / tiers)
        if i < tiers:
            a1, b1, z1 = at(top * (i + 1) / tiers)
            end = rect_ring(cx, cy, a1 + 0.03, b1 + 0.03, z1 + 0.08, along_y)
        else:
            end = rect_ring(cx, cy, a - b + 0.12, 0.1, ze + rise + 0.18, along_y)
        loft('thatch', [rect_ring(cx, cy, a0 + out, b0 + out, z0 - th, along_y), rect_ring(cx, cy, a0 + out, b0 + out, z0, along_y), end])
    roll = [(0.3 * math.cos(math.pi * k / 4), ze + rise + 0.18 + 0.24 * math.sin(math.pi * k / 4)) for k in range(8)]
    if along_y:
        K.prism_y('thatch', cy - (a - b) - 0.35, cy + (a - b) + 0.35, [(cx + c, z) for c, z in roll])
    else:
        K.prism_x('thatch', cx - (a - b) - 0.35, cx + (a - b) + 0.35, [(cy + c, z) for c, z in roll])


def B(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def stroke(u0, z0, u1, z1, w):
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * w / 2, (u1 - u0) / L * w / 2
    return [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)]


def spiral(cu, cz, r0, r1, turns, bw, sense, start):
    """A raised coil: a band of width bw winding out from r0 to r1, `sense` 1 or -1 for its hand."""
    n = int(turns * 22)
    outer, inner = [], []
    for k in range(n + 1):
        t = k / n
        a = start + sense * t * turns * 2 * math.pi
        r = r0 + (r1 - r0) * t
        outer.append((cu + (r + bw / 2) * math.cos(a), cz + (r + bw / 2) * math.sin(a)))
        inner.append((cu + max(r - bw / 2, 0.005) * math.cos(a), cz + max(r - bw / 2, 0.005) * math.sin(a)))
    return outer + inner[::-1]


def half_ring(cu, cz, ro, ri, a0):
    outer = [(cu + ro * math.cos(a0 + math.pi * k / 12), cz + ro * math.sin(a0 + math.pi * k / 12)) for k in range(13)]
    inner = [(cu + ri * math.cos(a0 + math.pi * k / 12), cz + ri * math.sin(a0 + math.pi * k / 12)) for k in range(12, -1, -1)]
    return outer + inner


def motif(kind, uc, zc, w, h):
    """The shapes of a relief motif centred at (uc, zc) in a panel w x h."""
    s = min(w, h)
    if kind == 'horns':                      # a double spiral, like ram's horns, their ends meeting below
        r1, turns = s * 0.24, 1.5
        d, z2 = r1 * 1.1, zc + h * 0.1
        e = r1 * math.sqrt(0.5)
        return [spiral(uc - d, z2, 0.03, r1, turns, 0.075, 1, -math.pi / 4 - turns * 2 * math.pi),
                spiral(uc + d, z2, 0.03, r1, turns, 0.075, -1, -3 * math.pi / 4 + turns * 2 * math.pi),
                stroke(uc - d + e, z2 - e, uc, zc - h * 0.4, 0.075), stroke(uc + d - e, z2 - e, uc, zc - h * 0.4, 0.075)]
    if kind == 'rings':                      # a ring round a boss, four little bosses about it
        r = s * 0.32
        shapes = [half_ring(uc, zc, r, r - 0.08, 0.0), half_ring(uc, zc, r, r - 0.08, math.pi)]
        shapes.append([(uc + 0.11 * math.cos(math.pi * k / 6), zc + 0.11 * math.sin(math.pi * k / 6)) for k in range(12)])
        for k in range(4):
            a = math.pi / 4 + math.pi / 2 * k
            q = (uc + r * 1.35 * math.cos(a), zc + r * 1.35 * math.sin(a))
            shapes.append([(q[0] + 0.06 * math.cos(math.pi * j / 4), q[1] + 0.06 * math.sin(math.pi * j / 4)) for j in range(8)])
        return shapes
    if kind == 'fern':                       # a fern frond: a stem and its leaves climbing it
        shapes = [B(uc - 0.04, zc - h * 0.42, uc + 0.04, zc + h * 0.4)]
        for k in range(5):
            z = zc - h * 0.3 + k * h * 0.15
            L = w * (0.36 - 0.05 * k)
            shapes += [stroke(uc, z, uc - L, z + L * 0.55, 0.06), stroke(uc, z, uc + L, z + L * 0.55, 0.06)]
        return shapes
    if kind == 'lattice':                    # crossing bars
        shapes = []
        for k in range(3):
            u = uc - w * 0.3 + k * w * 0.3
            shapes += [stroke(u - w * 0.15, zc - h * 0.38, u + w * 0.15, zc + h * 0.38, 0.06), stroke(u + w * 0.15, zc - h * 0.38, u - w * 0.15, zc + h * 0.38, 0.06)]
        return shapes
    shapes = []                              # 'chevrons': rows of raised chevrons
    for k in range(3):
        z = zc - h * 0.28 + k * h * 0.26
        shapes += [stroke(uc - w * 0.38, z, uc, z + h * 0.16, 0.07), stroke(uc, z + h * 0.16, uc + w * 0.38, z, 0.07)]
    return shapes


def panel(role, x, y, nx, ny, uc, zc, w, h, kind):
    """A panel of relief on a wall (normal nx, ny): a raised frame and its motif standing out deep."""
    f = 0.09
    for bar_ in (B(uc - w / 2 - f, zc - h / 2 - f, uc - w / 2, zc + h / 2 + f), B(uc + w / 2, zc - h / 2 - f, uc + w / 2 + f, zc + h / 2 + f),
                 B(uc - w / 2, zc + h / 2, uc + w / 2, zc + h / 2 + f), B(uc - w / 2, zc - h / 2 - f, uc + w / 2, zc - h / 2)):
        K.relief(role, x, y, nx, ny, -0.05, 0.1, bar_)
    for i, shape in enumerate(motif(kind, uc, zc, w, h)):
        K.relief(role, x, y, nx, ny, -0.05, 0.12 + 0.004 * (i % 3), shape)


def dado(x, y, nx, ny, u0, u1):
    """The red dado's relief between two pilasters: a raised zigzag along it, ribs under it."""
    n = max(2, int((u1 - u0) / 0.55))
    for k in range(n):
        ua, ub = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        K.relief('red', x, y, nx, ny, -0.05, 0.1, stroke(ua, ZR - 0.32, (ua + ub) / 2, ZR - 0.16, 0.07))
        K.relief('red', x, y, nx, ny, -0.05, 0.1, stroke((ua + ub) / 2, ZR - 0.16, ub, ZR - 0.32, 0.07))
        K.relief('red', x, y, nx, ny, -0.05, 0.08, B((ua + ub) / 2 - 0.05, Z0 + 0.1, (ua + ub) / 2 + 0.05, ZR - 0.5))


def pilaster(x, y, nx, ny, u, z1=ZW - 0.05, w=0.34):
    K.relief('red', x, y, nx, ny, -0.05, 0.16, B(u - w / 2 - 0.03, Z0 - 0.3, u + w / 2 + 0.03, ZR))
    K.relief('white', x, y, nx, ny, -0.05, 0.13, B(u - w / 2, ZR, u + w / 2, z1))
    K.relief('white', x, y, nx, ny, -0.05, 0.2, B(u - w / 2 - 0.07, z1 - 0.18, u + w / 2 + 0.07, z1))


def decorate(x, y, nx, ny, u0, u1, kinds, door=None):
    """A wall's outer face from u0 to u1 (u along it, from the point x, y): pilasters, between them
    panels of relief in the white, the dado's relief in the red. `door` (u, w) leaves a bay for a door."""
    edges = [u0 + 0.2]
    if door is not None:
        edges += [door[0] - door[1] / 2 - 0.3, door[0] + door[1] / 2 + 0.3]
    edges.append(u1 - 0.2)
    bays = []
    for a, b in zip(edges, edges[1:]):
        if door is not None and a < door[0] < b:
            continue
        n = max(1, round((b - a) / 2.1))
        bays += [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n) for k in range(n)]
    us = sorted({round(u, 3) for bay in bays for u in bay})
    for u in us:
        pilaster(x, y, nx, ny, u)
    for k, (a, b) in enumerate(bays):
        w = b - a - 0.55
        panel('white', x, y, nx, ny, (a + b) / 2, (ZR + ZW) / 2 - 0.12, w, ZW - ZR - 0.75, kinds[k % len(kinds)])
        dado(x, y, nx, ny, a + 0.25, b - 0.25)


# ------------------------------------------------------------------ the four rooms: walls red below and white above
def walls(x0, y0, x1, y1):
    K.box('red', x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04, Z0 - 0.3, ZR)
    K.box('white', x0, y0, x1, y1, ZR - 0.02, ZW)


for sy in (-1, 1):                                                      # the front and back rooms, the whole width
    yo, yi = sy * OY, sy * CY
    walls(-OX, min(yo, yo - sy * WT), OX, max(yo, yo - sy * WT))        # the outer wall
    for sx in (-1, 1):                                                  # the end walls
        walls(min(sx * OX, sx * (OX - WT)), min(yo, yi), max(sx * OX, sx * (OX - WT)), max(yo, yi))
for sx in (-1, 1):                                                      # the side rooms between them
    xo = sx * OX
    walls(min(xo, xo - sx * WT), -CY, max(xo, xo - sx * WT), CY)
# the front room: its courtyard wall with the passage through, the outer doorway
walls(-OX + WT, -CY - WT, -0.8, -CY)
walls(0.8, -CY - WT, OX - WT, -CY)
K.box('white', -0.8, -CY - WT, 0.8, -CY, ZW - 0.8, ZW)
K.box('red', -OX + WT, -OY + WT, OX - WT, -CY - WT, Z0 - 0.3, Z0 + 0.1)          # its floor
K.opening('door', 0.0, -OY, Z0 + 0.05, 1.25, 2.2, 0.0, -1.0, 'rect', 0.3)
K.relief('white', 0.0, -OY, 0.0, -1.0, -0.05, 0.14, [(-0.95, Z0 + 0.05), (-0.63, Z0 + 0.05), (-0.63, Z0 + 2.25), (0.63, Z0 + 2.25), (0.63, Z0 + 0.05),
                                                     (0.95, Z0 + 0.05), (0.95, Z0 + 2.6), (-0.95, Z0 + 2.6)])
K.box('wood', -0.85, -OY - 0.2, 0.85, -OY + 0.1, Z0 + 2.25, Z0 + 2.42)
K.box('red', -1.0, -OY - 0.55, 1.0, -OY, Z0 - 0.3, Z0 + 0.2)                    # the doorstep
decorate(-OX, -OY, 0.0, -1.0, 0.0, 2 * OX, ['horns', 'rings', 'fern', 'lattice', 'horns', 'chevrons'], door=(OX, 1.25))
decorate(-OX, OY, -1.0, 0.0, 0.0, 2 * OY, ['rings', 'horns', 'chevrons', 'fern', 'lattice', 'horns', 'rings'])
decorate(OX, -OY, 1.0, 0.0, 0.0, 2 * OY, ['fern', 'horns', 'rings', 'chevrons', 'horns', 'lattice', 'fern'])


def open_room(cx, cy, nx, ny, length, cols):
    """A room open to the courtyard (its face at (cx, cy), facing nx, ny, `length` long): the raised
    platform polished red, its steps, the square columns and the wall plate, relief on the back wall."""
    tx, ty = -ny, nx
    bx, by = cx - nx * (D - WT), cy - ny * (D - WT)                  # the back wall's inner face
    xs = [cx + tx * length / 2, cx - tx * length / 2, bx + tx * length / 2, bx - tx * length / 2]
    ys = [cy + ty * length / 2, cy - ty * length / 2, by + ty * length / 2, by - ty * length / 2]
    K.box('red', min(xs), min(ys), max(xs), max(ys), Z0 - 0.3, ZP)
    K.box('red', cx - tx * 0.9 + nx * 0.45, cy - ty * 0.9 + ny * 0.45, cx + tx * 0.9, cy + ty * 0.9, Z0 - 0.3, Z0 + 0.42)
    for k in range(cols):
        u = -length / 2 + length * (k + 0.5) / cols
        px, py = cx + tx * u - nx * 0.3, cy + ty * u - ny * 0.3
        K.box('white', px - 0.2, py - 0.2, px + 0.2, py + 0.2, ZP - 0.05, ZW - 0.3)
        K.box('red', px - 0.25, py - 0.25, px + 0.25, py + 0.25, ZP - 0.05, ZP + 0.55)
        K.box('white', px - 0.3, py - 0.3, px + 0.3, py + 0.3, ZW - 0.55, ZW - 0.32)
    ex, ey = cx - nx * 0.3 - tx * length / 2, cy - ny * 0.3 - ty * length / 2
    fx, fy = cx - nx * 0.3 + tx * length / 2, cy - ny * 0.3 + ty * length / 2
    K.box('white', min(ex, fx) - 0.25, min(ey, fy) - 0.25, max(ex, fx) + 0.25, max(ey, fy) + 0.25, ZW - 0.32, ZW)
    for k in range(max(1, cols - 1)):
        u = -length / 2 + length * (k + 1) / cols
        panel('white', bx, by, nx, ny, u, (ZP + ZW) / 2 + 0.1, 1.25, 1.15, ['horns', 'rings', 'fern'][k % 3])


open_room(0.0, CY, 0.0, -1.0, 2 * CX, 4)                                       # the back room
open_room(CX, 0.0, -1.0, 0.0, 2 * CY, 4)                                       # the side rooms
open_room(-CX, 0.0, 1.0, 0.0, 2 * CY, 4)
for sx in (-1, 1):                                                              # the back room's ends at the side rooms
    walls(min(sx * CX, sx * (CX + WT)), CY, max(sx * CX, sx * (CX + WT)), OY - WT)
# the roofs
for sy in (-1, 1):
    thatch_hip(0.0, sy * (CY + D / 2), OX + 0.5, D / 2 + 0.5, ZW + 0.3, (D / 2 + 0.5) * 1.75, 5)
for sx in (-1, 1):
    thatch_hip(sx * (CX + D / 2), 0.0, CY + 0.3, D / 2 + 0.5, ZW + 0.3, (D / 2 + 0.5) * 1.75, 5, along_y=True)

# ------------------------------------------------------------------ the shrine in the courtyard: a forked post with its brass basin, pots
NX, NY = 1.3, 3.9
tube('shrinePost', M['asWood'], [PL.p(NX, NY, Z0 - 0.2).to_tuple(), PL.p(NX + 0.05, NY, Z0 + 1.3).to_tuple()], 0.09 * S)
for s in (-1, 1):
    tube(f'shrineFork{s}', M['asWood'], [PL.p(NX + 0.05, NY, Z0 + 1.25).to_tuple(), PL.p(NX + 0.05 + s * 0.3, NY, Z0 + 1.75).to_tuple()], 0.06 * S)
lathe('shrineBasin', M['asBrass'], [(0.05 * S, 0.0), (0.3 * S, 0.06 * S), (0.42 * S, 0.2 * S), (0.4 * S, 0.22 * S), (0.0, 0.16 * S)], PL.p(NX + 0.05, NY, Z0 + 1.6), segs=24, smooth=True)
for k, (x, y, r_) in enumerate(((NX + 0.9, NY + 0.4, 0.3), (NX + 1.4, NY - 0.1, 0.24), (NX - 0.8, NY + 0.6, 0.27))):
    lathe(f'pot{k}', M['asPot'], [(0.0, 0.0), (r_ * 0.6 * S, 0.0), (r_ * S, r_ * 0.7 * S), (r_ * 0.75 * S, r_ * 1.3 * S), (r_ * 0.55 * S, r_ * 1.45 * S),
                                  (r_ * 0.62 * S, r_ * 1.55 * S), (0.0, r_ * 1.5 * S)], PL.p(x, y, Z0 - 0.05), segs=16, smooth=True)


# ------------------------------------------------------------------ oil palms and plantains
def leaf(bm, base, a, elev, length, width, droop, serrate, fold=0.3, n=14, stalk=0.0):
    """A frond or a leaf: a strip arching out from `base` at azimuth a, rising at `elev` and drooping,
    folded along its midrib, its edges cut in leaflets when `serrate`, bare for its first `stalk`."""
    d = Vector((math.cos(a), math.sin(a), 0.0))
    side = Vector((-math.sin(a), math.cos(a), 0.0))
    rows = []
    for i in range(n + 1):
        t = i / n
        c = base + d * (length * t * math.cos(elev)) + Vector((0, 0, length * (t * math.sin(elev) - droop * t * t)))
        tb = max(0.0, (t - stalk) / (1.0 - stalk))
        w = width * (math.sin(math.pi * min(tb * 1.15, 1.0)) ** 0.6 if t > stalk else 0.04)
        if serrate and i % 2:
            w *= 0.45
        rows.append((bm.verts.new(c - side * w + Vector((0, 0, -fold * w))), bm.verts.new(c + Vector((0, 0, 0.02 * S))), bm.verts.new(c + side * w + Vector((0, 0, -fold * w)))))
    for r0, r1 in zip(rows, rows[1:]):
        bm.faces.new((r0[0], r0[1], r1[1], r1[0]))
        bm.faces.new((r0[1], r0[2], r1[2], r1[1]))


def oil_palm(name, x, y, h, crown, seed):
    r = random.Random(seed)
    top = PL.p(x + 0.3, y + 0.15, Z0 + h)
    tube(name + 'Trunk', M['asPalmTrunk'], [PL.p(x, y, Z0 - 0.2).to_tuple(), PL.p(x + 0.12, y + 0.05, Z0 + h * 0.5).to_tuple(), top.to_tuple()], 0.3 * S)
    lathe(name + 'Boss', M['asPalmTrunk'], [(0.3 * S, 0.0), (0.55 * S, 0.5 * S), (0.4 * S, 1.0 * S), (0.0, 1.2 * S)], top - Vector((0, 0, 0.6 * S)), segs=12)
    bms = [bmesh.new(), bmesh.new()]
    for j in range(18):
        a = 2 * math.pi * j / 18 + r.uniform(-0.12, 0.12)
        lower = j % 2
        leaf(bms[lower], top + Vector((0, 0, 0.3 * S)), a, math.radians(r.uniform(5, 22) if lower else r.uniform(32, 55)), crown * S * r.uniform(0.85, 1.05),
             0.38 * S, 0.75 if lower else 0.45, True)
    finish(name + 'Fronds', bms[0], M['asFrond'], smooth_all=True)
    finish(name + 'FrondsLow', bms[1], M['asFrondDark'], smooth_all=True)


def plantain(name, x, y, h, seed):
    r = random.Random(seed)
    cylinder(name + 'Stem', M['asStem'], 0.2 * S, h * 0.48 * S, PL.p(x, y, Z0 - 0.1), segs=10, r2=0.14 * S)
    bm = bmesh.new()
    for j in range(6):
        a = 2 * math.pi * j / 6 + r.uniform(-0.3, 0.3)
        leaf(bm, PL.p(x, y, Z0 + h * 0.42), a, math.radians(r.uniform(50, 62)), h * 0.95 * S, 0.45 * S, 0.8, False, fold=0.1, n=12, stalk=0.22)
    finish(name + 'Leaves', bm, M['asPlantain'], smooth_all=True)


for k, (x, y, h, c) in enumerate(((-9.5, 3.0, 9.5, 2.6), (9.9, -0.6, 8.6, 2.6), (-2.5, 9.6, 10.5, 2.6), (3.0, 9.6, 9.8, 2.6))):
    oil_palm(f'palm{k}', x, y, h, c, 5510 + k)
for k, (x, y, h) in enumerate(((-8.9, -6.4, 3.0), (9.0, -6.0, 3.0), (-10.0, -3.4, 2.8), (10.0, 3.0, 3.0))):
    plantain(f'plantain{k}', x, y, h, 6510 + k)
K.people([(-0.6, -10.4, Z0), (1.3, -11.2, Z0), (-4.2, -10.0, Z0), (4.6, -10.0, Z0), (-0.8, 7.0, ZP), (-2.0, 3.4, Z0), (-8.4, 1.0, Z0)],
         PL.people_scale() * 0.65, seed=5510)
K.build({'white': M['asWhite'], 'red': M['asRed'], 'thatch': M['asThatch'], 'wood': M['asWood'], 'door': M['door'], 'shade': M['shadow'],
         'glass': M['shadow']})

# turned so the front room's face with its doorway and relief faces the camera, the back room seen over its roof
R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('asante-shrine')
