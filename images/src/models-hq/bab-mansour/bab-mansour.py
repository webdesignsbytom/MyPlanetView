# Bab Mansour in Meknes in the high-quality look (hq.py, parts.py), laid out in metres: the great gate of
# Moulay Ismail's imperial city on the Place el-Hedim. The central block with its great horseshoe arch in
# its carved orders and a ring of zellige, the rectangular alfiz round it, the spandrels in green, black
# and white tile mosaic, the panel of sebka (the raised net of lozenges) over it, the band of inscription
# across the top under the cornice and the pointed merlons; the two square bastions standing forward
# either side, each opened in a horseshoe arch on paired marble columns on its front and its outer side,
# with their own alfiz, sebka, inscription and merlons; the ochre rammed-earth walls running off to a
# tower at each end, their rows of putlog holes; the square's flagstones with lamps and people in front,
# the road through the gate and the gardens of orange trees and palms behind.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bab-mansour.py -- bab-mansour-1024.png 1024 bab-mansour.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1732)
PL = Plan(0.048, origin=(0.0, 2.0))
S = PL.S


def script_band(name, ground, ink, scale):
    """An inscription band: a pale tile ground with the curling strokes of the writing over it (the
    contour lines of a noise, stretched along the band)."""
    mat = material(name, ground, 0.45)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 2.2)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 1.0
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(ground)
    els[1].position, els[1].color = 0.46, lin(ink)
    els.new(0.54).color = lin(ground)
    l.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['bmStone'] = cavity(material('bmStone', '#c9a267', 0.88, vary='#bb935a', vary_scale=14, bump=0.2, bump_scale=220), 0.02, 0.5)
M['bmRelief'] = cavity(material('bmRelief', '#dcbb83', 0.8, vary='#d0ae76', vary_scale=14, bump=0.15, bump_scale=240), 0.02, 0.45)
M['bmPise'] = cavity(banded(material('bmPise', '#c49a62', 0.92, vary='#b48a54', vary_scale=10, bump=0.35, bump_scale=160), 'Z', 0.314 / (0.85 * S), strength=0.18), 0.02, 0.5)
M['bmZellige'] = mosaic('bmZellige', [(0.5, '#1d6646'), (0.16, '#e9e3d2'), (0.24, '#1a1f1d'), (0.1, '#c69b3c')], scale=1.0 / (0.32 * S), mortar='#7f7868')
M['bmScript'] = script_band('bmScript', '#ebe2c9', '#1d3b2e', 1.0 / (0.9 * S))
M['bmMarble'] = cavity(material('bmMarble', '#eee8dc', 0.45, vary='#e2dccd', vary_scale=12), 0.02, 0.6)
M['bmShade'] = material('bmShade', '#2a1d15', 0.95)
M['bmDoor'] = material('bmDoor', '#5b3a1e', 0.7, vary='#4c3018', vary_scale=40, bump=0.2, bump_scale=300)
M['bmGreenTile'] = cavity(banded(material('bmGreenTile', '#2a7653', 0.35, vary='#226546', vary_scale=20), 'X', 0.314 / (0.25 * S), strength=0.3), 0.02, 0.5)
M['bmPave'] = ashlar('bmPave', '#bdb3a3', '#a69c8c', '#b3a999', 2.2, 2.2, S)
for nd in M['bmPave'].node_tree.nodes:                   # square flags laid in a grid, each its own shade: never a brick bond
    if nd.bl_idname == 'ShaderNodeTexBrick':
        nd.offset = 0.0
        nd.inputs['Color2'].default_value = (0.8, 0.78, 0.75, 1.0)
M['bmEarth'] = material('bmEarth', '#b99a72', 0.95, vary='#a98a63', vary_scale=20, bump=0.3, bump_scale=200)
M['bmGarden'] = material('bmGarden', '#7a9a4a', 0.9, vary='#6c8c40', vary_scale=12, bump=0.3, bump_scale=200)
M['bmIron'] = material('bmIron', '#2d2f31', 0.5, metallic=0.6)
M['bmLampGlass'] = material('bmLampGlass', '#f4e7c4', 0.3)
M['bmFrond'] = material('bmFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)
M['bmFruit'] = material('bmFruit', '#e8902a', 0.5)

HC, HB, HW, HT = 19.0, 17.0, 11.0, 13.5        # the heights of the central block, the bastions, the walls and the end towers
YF, YB, YBK = 0.0, -5.0, 12.0                   # the central front, the bastions' fronts, the back


# ------------------------------------------------------------------ the ground: the Place el-Hedim, the road through the gate, the gardens behind
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < 4.0:
        return 0
    return 1 if abs(X) < 3.8 else 2


land = ground_tile(lambda x, y: 0.0, [M['bmPave'], M['bmEarth'], M['bmGarden']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the gate's own parts: the horseshoe arch, its orders, the alfiz, the sebka
def horseshoe(w, h, steps=14):
    """A Moroccan arch's outline as (u, z) points, from its right foot round to its left: the jambs w
    apart, then a horseshoe of two arcs bulging past them and meeting in a slight point at h."""
    a = w / 2
    beta = math.radians(28.0)
    e = 0.08 * a
    rho = (a + e) / math.cos(beta)
    zc = h - math.sqrt(rho * rho - e * e)
    zs = zc - rho * math.sin(beta)
    top = math.acos(e / rho)
    right = [(-e + rho * math.cos(t), zc + rho * math.sin(t)) for t in [-beta + (top + beta) * k / steps for k in range(steps + 1)]]
    left = [(-u, z) for u, z in reversed(right[:-1])]
    return [(a, 0.0)] + right + left + [(-a, 0.0)], zs


def arch_ring(role, x, y, nx, ny, inner, outer, d1):
    """The band between two horseshoe outlines of the same arch (its foot open)."""
    pin, pout = horseshoe(*inner)[0], horseshoe(*outer)[0]
    K.relief(role, x, y, nx, ny, -0.2, d1, pout + list(reversed(pin)))


def frame(role, x, y, nx, ny, u0, u1, z0, z1, b, d1, bottom=True):
    """A raised rectangular frame (the alfiz): its top and sides, and its foot unless it stands on the
    ground round a doorway."""
    strips = [[(u0, z1 - b), (u1, z1 - b), (u1, z1), (u0, z1)], [(u0, z0), (u0 + b, z0), (u0 + b, z1 - b), (u0, z1 - b)],
              [(u1 - b, z0), (u1, z0), (u1, z1 - b), (u1 - b, z1 - b)]]
    if bottom:
        strips.append([(u0 + b, z0), (u1 - b, z0), (u1 - b, z0 + b), (u0 + b, z0 + b)])
    for p in strips:
        K.relief(role, x, y, nx, ny, -0.15, d1, p)


def plinth(role, outline, gaps=None, h=0.9, out=0.25):
    """A plinth round a building, left open where a doorway comes down to the ground: gaps, by the
    outline's edge, as (from, to) metres along it."""
    turn = 1.0 if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1])) > 0 else -1.0
    for z0, z1, o in ((-0.2, h, out), (h - 0.01, h + 0.2, out * 0.5)):
        outer = offset_outline(outline, o)
        for k in range(len(outline)):
            j = (k + 1) % len(outline)
            (ax, ay), (bx, by) = outline[k], outline[j]
            length = math.hypot(bx - ax, by - ay)
            ox, oy = turn * (by - ay) / length * o, -turn * (bx - ax) / length * o
            cuts = [0.0] + [c for g in sorted(gaps.get(k, []) if gaps else []) for c in g] + [length]
            for t0, t1 in zip(cuts[::2], cuts[1::2]):
                p0 = (ax + (bx - ax) * t0 / length, ay + (by - ay) * t0 / length)
                p1 = (ax + (bx - ax) * t1 / length, ay + (by - ay) * t1 / length)
                q0 = outer[k] if t0 == 0.0 else (p0[0] + ox, p0[1] + oy)
                q1 = outer[j] if t1 == length else (p1[0] + ox, p1[1] + oy)
                K.solid(role, [p0, p1, q1, q0], z0, z1)


def sebka(x, y, nx, ny, u0, u1, z0, z1, pitch=1.5, ang=58.0, th=0.28):
    """The sebka: two families of raised bars crossing at a slant into a net of lozenges, cut to the
    panel, the two families standing out by different depths so they never share a face."""
    for k_fam, sgn in enumerate((-1.0, 1.0)):
        a = math.radians(ang)
        du, dz = math.cos(a) * sgn, math.sin(a)
        pu, pz = -dz, du
        cu, cz = (u0 + u1) / 2, (z0 + z1) / 2
        span = abs(pu) * (u1 - u0) + abs(pz) * (z1 - z0)
        for k in range(-int(span / pitch / 2) - 1, int(span / pitch / 2) + 2):
            ou, oz = cu + pu * k * pitch, cz + pz * k * pitch
            lo, hi = -1e9, 1e9
            for o, d, a0, a1 in ((ou, du, u0, u1), (oz, dz, z0, z1)):
                t0, t1 = sorted(((a0 - o) / d, (a1 - o) / d))
                lo, hi = max(lo, t0), min(hi, t1)
            if hi - lo < th:
                continue
            ends = [(ou + du * t, oz + dz * t) for t in (lo, hi)]
            hw = th / 2
            strip = [(ends[0][0] - pu * hw, ends[0][1] - pz * hw), (ends[1][0] - pu * hw, ends[1][1] - pz * hw),
                     (ends[1][0] + pu * hw, ends[1][1] + pz * hw), (ends[0][0] + pu * hw, ends[0][1] + pz * hw)]
            K.relief('relief', x, y, nx, ny, -0.05, 0.26 + 0.05 * k_fam, strip)


def tile_panel(x, y, nx, ny, u0, u1, z0, z1, net=True):
    """A panel of zellige in its stone frame, the sebka's net over it."""
    K.relief('zellige', x, y, nx, ny, -0.1, 0.1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
    if net:
        sebka(x, y, nx, ny, u0, u1, z0, z1)
    frame('relief', x, y, nx, ny, u0 - 0.45, u1 + 0.45, z0 - 0.45, z1 + 0.45, 0.55, 0.4)


def inscription(x, y, nx, ny, u0, u1, z0, z1):
    K.relief('script', x, y, nx, ny, -0.1, 0.14, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
    for zz in (z0 - 0.22, z1):
        K.relief('relief', x, y, nx, ny, -0.1, 0.3, [(u0 - 0.2, zz), (u1 + 0.2, zz), (u1 + 0.2, zz + 0.22), (u0 - 0.2, zz + 0.22)])


def great_arch(x, y, nx, ny, w, h, rings, alfiz, spandrel, door=True):
    """A horseshoe arch in its orders: the dark passage, the carved and tiled rings round it, the alfiz,
    and the spandrels of zellige between the arch and the frame."""
    K.relief('shade', x, y, nx, ny, -0.4, 0.04, horseshoe(w, h)[0])
    if door:
        for s in (-1, 1):
            K.relief('door', x, y, nx, ny, -0.3, 0.07, [(s * w * 0.5, 0.0), (s * w * 0.36, 0.0), (s * w * 0.36, h * 0.62), (s * w * 0.5, h * 0.6)])
    inner = (w, h)
    for k, (dw, role, d1) in enumerate(rings):
        outer = (inner[0] + dw, inner[1] + dw * 0.62)
        arch_ring(role, x, y, nx, ny, inner, outer, d1)
        inner = outer
    u0, u1, z1 = alfiz
    outline, zs = horseshoe(*inner)
    arc = list(reversed(outline[1:-1]))
    K.relief('zellige', x, y, nx, ny, -0.1, 0.1, [(u0, zs)] + arc + [(u1, zs), (u1, z1), (u0, z1)])
    if spandrel:
        for s in (-1, 1):                                                  # a rosette of carved stone in each spandrel
            u = s * (inner[0] / 2 + (abs(u1) - inner[0] / 2) * 0.5)
            K.relief('relief', x, y, nx, ny, -0.05, 0.3, [(u + 0.7 * math.cos(2 * math.pi * k / 16), z1 - 1.5 + 0.7 * math.sin(2 * math.pi * k / 16)) for k in range(16)])
    frame('relief', x, y, nx, ny, u0 - 0.6, u1 + 0.6, 0.0, z1 + 0.6, 0.6, 0.45, bottom=False)


def merlon_row(pts, z, closed=True):
    """Pointed merlons along a wall's top, standing on its outer edge."""
    K.merlons(offset_outline(pts, -0.38) if closed else pts, z, closed=closed, w=1.0, h=1.45, step=1.75, depth=0.75, role='stone', caps='stone')


def putlogs(x0, y0, x1, y1, nx, ny, z0, z1):
    """The rows of putlog holes left by the rammed earth's shuttering."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length / 1.3))
    z = z0
    while z < z1:
        for k in range(n):
            t = (k + 0.5 + 0.25 * ((int(z) % 2) - 0.5)) / n
            K.opening('shade', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, 0.22, 0.2, nx, ny, 'rect', 0.12)
        z += 1.7


# ------------------------------------------------------------------ the central block
CEN = [(-8.0, YF), (8.0, YF), (8.0, YBK), (-8.0, YBK)]
K.box('stone', -8.0, YF, 8.0, YBK, -0.2, HC)
plinth('relief', CEN, {0: [(3.25, 12.75)], 2: [(4.5, 11.5)]})
great_arch(0.0, YF, 0.0, -1.0, 7.0, 10.6, ((0.9, 'relief', 0.3), (1.0, 'zellige', 0.18), (0.6, 'relief', 0.36)), (-6.4, 6.4, 13.2), True)
tile_panel(0.0, YF, 0.0, -1.0, -6.6, 6.6, 14.5, 16.8)
inscription(0.0, YF, 0.0, -1.0, -7.6, 7.6, 17.5, 18.3)
K.cornice('relief', CEN, HC, out=0.45, h=0.5)
merlon_row(CEN, HC)
K.relief('shade', 0.0, YBK, 0.0, 1.0, -0.4, 0.04, horseshoe(6.0, 9.5)[0])          # the passage coming out at the back
arch_ring('relief', 0.0, YBK, 0.0, 1.0, (6.0, 9.5), (7.0, 10.1), 0.3)

# ------------------------------------------------------------------ the bastions, open in horseshoe arches on marble columns
for sx in (-1.0, 1.0):
    xa, xb = sorted((sx * 8.0, sx * 17.5))
    xc = (xa + xb) / 2
    xo = xb if sx > 0 else xa                                              # the outer side
    BAS = [(xa, YB), (xb, YB), (xb, YBK), (xa, YBK)]
    K.box('stone', xa, YB, xb, YBK, -0.2, HB)
    plinth('relief', BAS)
    for (px, py, nx, ny, w0) in ((xc, YB, 0.0, -1.0, 5.0), (xo, 0.0, sx, 0.0, 4.4)):
        great_arch(px, py, nx, ny, w0, w0 * 1.55, ((0.7, 'relief', 0.3), (0.7, 'zellige', 0.18)), (-w0 / 2 - 1.5, w0 / 2 + 1.5, w0 * 1.55 + 1.6), False, door=False)
        zs = horseshoe(w0, w0 * 1.55)[1]
        tx, ty = -ny, nx
        for s in (-1, 1):                                                  # the paired marble columns under the arch
            for j in (0, 1):
                u = s * (w0 / 2 - 0.35 - 0.62 * j)
                cx_, cy_ = px + tx * u + nx * 0.55, py + ty * u + ny * 0.55
                column(f'col{sx:+.0f}{px:.0f}{py:.0f}{s}{j}', M['bmMarble'], *PL.xy(cx_, cy_), PL.p(0, 0, 0.9).z, (zs - 1.4) * S, 0.24 * S, cap_mat=M['bmRelief'], segs=14)
            K.side_prism('relief', px + tx * s * (w0 / 2 - 0.66), py + ty * s * (w0 / 2 - 0.66), nx, ny, 1.6, [(-0.1, zs - 0.5), (1.0, zs - 0.5), (1.0, zs), (-0.1, zs)])
        top = w0 * 1.55 + 2.8
        tile_panel(px, py, nx, ny, -w0 / 2 - 1.2, w0 / 2 + 1.2, top, HB - 2.6)
        inscription(px, py, nx, ny, -w0 / 2 - 2.0, w0 / 2 + 2.0, HB - 1.9, HB - 0.9)
    xi = xa if sx > 0 else xb                                              # the inner side, facing the central arch
    tile_panel(xi, (YB + YF) / 2, -sx, 0.0, -1.7, 1.7, 9.0, 14.0)
    K.cornice('relief', BAS, HB, out=0.45, h=0.5)
    merlon_row(BAS, HB)

    # ------------------------------------------------------------------ the rammed-earth wall to the end tower, the tower
    wa, wb = sorted((sx * 17.2, sx * 23.3))
    K.box('pise', wa, 5.0, wb, 10.0, -0.2, HW)
    for y in (5.38, 9.62):
        merlon_row([(wa + 0.6, y), (wb - 0.6, y)], HW, closed=False)
    putlogs(wa, 5.0, wb, 5.0, 0.0, -1.0, 1.4, HW - 1.0)
    ta, tb = sorted((sx * 23.0, sx * 28.0))
    TOW = [(ta, 3.0), (tb, 3.0), (tb, 11.0), (ta, 11.0)]
    K.box('pise', ta, 3.0, tb, 11.0, -0.2, HT)
    K.band('relief', TOW, HT - 0.9, HT - 0.4, 0.2)
    merlon_row(TOW, HT)
    putlogs(ta, 3.0, tb, 3.0, 0.0, -1.0, 1.4, HT - 1.6)
    putlogs(tb if sx > 0 else ta, 3.0, tb if sx > 0 else ta, 11.0, sx, 0.0, 1.4, HT - 1.6)

# ------------------------------------------------------------------ the square: lamps and people; the gardens behind
for x, y in ((-15.0, -12.0), (15.0, -12.0), (-6.0, -20.0), (6.0, -20.0)):
    K.box('iron', x - 0.25, y - 0.25, x + 0.25, y + 0.25, 0.0, 0.6)
    K.lamp(x, y, 4.6, 'iron')
spots = [(rng.uniform(-22.0, 22.0), rng.uniform(-25.0, -7.0)) for _ in range(24)] + [(rng.uniform(-3.0, 3.0), rng.uniform(-6.0, -1.0)) for _ in range(3)]
K.people([s for s in spots if all(math.hypot(s[0] - lx, s[1] - ly) > 1.2 for lx, ly in ((-15.0, -12.0), (15.0, -12.0), (-6.0, -20.0), (6.0, -20.0)))],
         PL.people_scale(), seed=1732)
for k, (x, y) in enumerate(((-9.0, 18.0), (-14.0, 24.0), (-20.0, 17.0), (9.0, 19.0), (15.0, 25.0), (21.0, 17.0), (-7.0, 26.0), (7.0, 27.0))):
    if PL.r(x, y) < PL.reach - 4.0:
        K.orange_tree(x, y, h=5.0, r=2.2, name=f'orange{k}')
for k, (x, y) in enumerate(((-12.0, 24.0), (12.0, 25.0), (-20.0, 22.0), (20.0, 21.0))):
    if PL.r(x, y) < PL.reach - 5.0:
        K.palm(x, y, 12.0, name=f'palm{k}')
K.build({'stone': M['bmStone'], 'relief': M['bmRelief'], 'pise': M['bmPise'], 'zellige': M['bmZellige'], 'script': M['bmScript'], 'shade': M['bmShade'],
         'door': M['bmDoor'], 'iron': M['bmIron'], 'lampGlass': M['bmLampGlass'], 'palm': M['bmFrond'], 'fruit': M['bmFruit']})

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bab-mansour')
