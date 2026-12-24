# Jaipur's Jantar Mantar in the high-quality look (hq.py, parts.py), laid out in metres, drawn smaller
# than it is and closer together, every instrument set by its own meridian. In the middle the Vrihat
# Samrat Yantra, the giant sundial: its gnomon rising north at the latitude's angle, the staircase up it
# between the two marble edges, the arches through its walls, the chhatri on top; its two great quadrants,
# each an arc of the equator's plane round the gnomon's edge, marble faces graduated, on their masonry.
# West: the two sunken bowls of the Jai Prakash, marble and sandstone segments ringed with altitude
# circles and crossed by their wires; the Laghu Samrat; the Unnatamsa's ring on its frame. East: the two
# Ram Yantras, cylinders of radial piers round their middle pillars, floor sectors in marble; the
# Narivalaya's tilted drum; the Dhruva's sloping wall; the Dakshin Bhitti's meridian wall with its marble
# arcs. North: the Digamsa's pillar in its two round walls, the Chakra Yantra's rings on their pillars, and
# behind them the City Palace's wall with its crenellations, bastions with chhatris and the gate. South:
# the Rashivalaya, twelve small sundials in a curving row, each tilted and turned for its own sign. All in
# ochre-yellow lime plaster and white marble. Sandstone paths and aprons, lawns in beds bordered with
# hedges and marigolds, groups of neem trees, visitors.
# The ground is one piece with the base (ground_tile), its colours one picture over the whole tile.
# Run: blender -b --factory-startup -P jantar-mantar.py -- jantar-mantar-1024.png 1024 jantar-mantar.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.033)
S = PL.S
rng = random.Random(1734)                      # finished in 1734
PHI0 = math.radians(26.9)                      # Jaipur's latitude: the gnomons' angle
CUR = [0.0, 0.0, 0.0]                          # the instrument being built: its middle and its turn


def P(u, v, z):
    """A point of the instrument being built: u east, v north along its meridian, z up, in metres."""
    c, s_ = math.cos(CUR[2]), math.sin(CUR[2])
    return Vector(((CUR[0] + u * c - v * s_) * S, (CUR[1] + u * s_ + v * c) * S, G + z * S))


def at(x, y, rot=0.0):
    CUR[0], CUR[1], CUR[2] = x, y, rot


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def fill(img, mask, colour):
    img[mask] = rgb(colour)


def vnoise(X, Y, sc, seed):
    xs, ys = X / sc + seed * 17.13, Y / sc + seed * 31.71
    xi, yi = np.floor(xs), np.floor(ys)
    u, v = xs - xi, ys - yi
    u, v = u * u * (3.0 - 2.0 * u), v * v * (3.0 - 2.0 * v)
    h = lambda a, b: (np.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1.0
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v


def fbm(X, Y, sc, seed, octaves=3):
    tot, amp, norm = 0.0, 1.0, 0.0
    for k in range(octaves):
        tot = tot + amp * vnoise(X, Y, sc / 2 ** k, seed + k)
        norm += amp
        amp *= 0.5
    return tot / norm


def poly_dist(X, Y, pts):
    best = np.full(X.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(X - x0 - t * dx, Y - y0 - t * dy))
    return best


def picture(name, img, sx, centre=(0.0, 0.0), rough=0.6, vary=0.08, bump=0.3):
    """A material showing img (rows bottom up, sRGB) laid flat from above, sx metres across, centred."""
    h, w, _ = img.shape
    im = bpy.data.images.new(name, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(img, 0.0, 1.0)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    mat = material(name, '#ffffff', rough, bump=bump, bump_scale=600)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (sx * S),) * 3
    mp.inputs['Location'].default_value = (0.5 - centre[0] / sx, 0.5 - centre[1] / sx, 0.0)
    l.new(obj, mp.inputs['Vector'])
    tx = n.new('ShaderNodeTexImage')
    tx.image, tx.projection, tx.extension = im, 'FLAT', 'EXTEND'
    l.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (3.0 * S)
    l.new(obj, nz.inputs['Vector'])
    rg = n.new('ShaderNodeMapRange')
    l.new(nz.outputs['Fac'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = 0.3, 0.7
    rg.inputs['To Min'].default_value, rg.inputs['To Max'].default_value = 1.0 - vary, 1.0 + vary * 0.4
    cm = n.new('ShaderNodeCombineColor')
    for k in range(3):
        l.new(rg.outputs['Result'], cm.inputs[k])
    mx = n.new('ShaderNodeMix')
    mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    l.new(tx.outputs['Color'], mx.inputs[6])
    l.new(cm.outputs['Color'], mx.inputs[7])
    l.new(mx.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


def plaster(name, base, light, dark, scale=2.2):
    """Lime plaster washed ochre: mottled, weathered darker in patches and streaks down the walls."""
    mat = material(name, base, 0.85, vary=light, vary_scale=18, bump=0.5, bump_scale=260)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (scale * S), 1.0 / (scale * S), 1.0 / (4.0 * scale * S))
    l.new(obj, mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = 4.0
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    rg = n.new('ShaderNodeMapRange')
    rg.clamp = True
    l.new(nz.outputs['Fac'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = 0.52, 0.72
    rg.inputs['To Max'].default_value = 0.5
    base_ = n['Principled BSDF'].inputs['Base Color']
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    l.new(rg.outputs['Result'], mx.inputs['Factor'])
    l.new(base_.links[0].from_socket, mx.inputs[6])
    mx.inputs[7].default_value = lin(dark)
    l.new(mx.outputs[2], base_)
    return cavity(mat, 0.03, 0.45)


M['jmOchre'] = plaster('jmOchre', '#ddb15e', '#e5bd6c', '#bf8f45')
M['jmMarble'] = cavity(material('jmMarble', '#f3efe7', 0.35, vary='#e7e1d5', vary_scale=30, bump=0.1, bump_scale=200), 0.02, 0.5)
M['jmMark'] = material('jmMark', '#5a4a3c', 0.6)
M['jmDark'] = material('jmDark', '#3c2a1e', 0.9)
M['jmMetal'] = material('jmMetal', '#6f5c42', 0.4, metallic=0.7)
M['jmPink'] = plaster('jmPink', '#d79c70', '#dfa97c', '#bf835b', scale=3.0)
M['jmWhite'] = cavity(material('jmWhite', '#f2ebdf', 0.6, vary='#e8e0d2', vary_scale=12), 0.03, 0.5)
M['jmTrunk'] = material('jmTrunk', '#5c4836', 0.9)
M['jmLeaf1'] = material('jmLeaf1', '#4f7f35', 0.85, vary='#5a8a3c', vary_scale=40, bump=0.6, bump_scale=300)
M['jmLeaf2'] = material('jmLeaf2', '#6a9441', 0.85, vary='#759e4a', vary_scale=40, bump=0.6, bump_scale=300)
M['jmLeaf3'] = material('jmLeaf3', '#3e6c38', 0.85, vary='#477642', vary_scale=40, bump=0.6, bump_scale=300)
M['jmSoil'] = material('jmSoil', '#8c6f51', 0.95, vary='#7f6449', vary_scale=30, bump=0.5, bump_scale=300)

OC, MB, DK = bmesh.new(), bmesh.new(), bmesh.new()                                     # ochre masonry, marble, marks
ARCHES = []
APRONS = []                                                                           # paved round each instrument


def side_prism(bm, u0, u1, prof):
    """A solid from a (v, z) profile standing between u0 and u1."""
    add_prism(bm, [bm.verts.new(P(u0, v, z)) for v, z in prof], [bm.verts.new(P(u1, v, z)) for v, z in prof])


def front_prism(bm, v0, v1, prof):
    """A solid from a (u, z) profile standing between v0 and v1."""
    add_prism(bm, [bm.verts.new(P(u, v0, z)) for u, z in prof], [bm.verts.new(P(u, v1, z)) for u, z in prof])


def mbox(bm, u0, u1, v0, v1, z0, z1):
    add_prism(bm, [bm.verts.new(P(u, v, z0)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))],
              [bm.verts.new(P(u, v, z1)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])


def rev(bm, z0, prof, segs=48, lobes=0, cu=0.0, cv=0.0, ring=False):
    """A turned solid from (radius, height, lobe depth) rings about (cu, cv); with ring, the profile is a
    closed loop turned into a ring, its hole left open (no discs laid over it)."""
    rings = []
    for r, dz, a in prof:
        rings.append([bm.verts.new(P(cu + r * (1 + a * math.cos(lobes * t)) * math.cos(t), cv + r * (1 + a * math.cos(lobes * t)) * math.sin(t), z0 + dz))
                      for t in (2 * math.pi * k / segs for k in range(segs))])
    for a_, b_ in list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if ring else []):
        for k in range(segs):
            bm.faces.new((a_[k], a_[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    if not ring:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])


def sector(bm, r0, r1, a0, a1, z0, z1, n=6):
    pts = [(r1 * math.cos(a0 + (a1 - a0) * j / n), r1 * math.sin(a0 + (a1 - a0) * j / n)) for j in range(n + 1)]
    pts += [(r0 * math.cos(a1 - (a1 - a0) * j / n), r0 * math.sin(a1 - (a1 - a0) * j / n)) for j in range(n + 1)]
    add_prism(bm, [bm.verts.new(P(u, v, z0)) for u, v in pts], [bm.verts.new(P(u, v, z1)) for u, v in pts])


# ------------------------------------------------------------------ the Samrat sundials
QN = [0]


def quadrant(side, O, R, w, k, AX, DN, major=12):
    """One quadrant: an arc of the equator's plane round the gnomon's edge (its centre O on the edge), w
    wide along the edge, from level with O at the side down to the gnomon's foot, the masonry under it to
    the ground; its marble face graduated, a line every few divisions, a stronger one every `major`."""
    bm = bmesh.new()
    e = Vector((side, 0.0, 0.0))
    tmax = math.acos(min(0.99, 1.7 * k / R))
    n = 120
    rows = []
    for i in range(n + 1):
        t = tmax * i / n
        c = O + R * (math.cos(t) * e + math.sin(t) * DN)
        a, b = c - AX * (w / 2), c + AX * (w / 2)
        rows.append([bm.verts.new(P(a.x, a.y, a.z)), bm.verts.new(P(b.x, b.y, b.z)), bm.verts.new(P(b.x, b.y, -0.2)), bm.verts.new(P(a.x, a.y, -0.2))])
    for i in range(n):
        A0, B0, Bg0, Ag0 = rows[i]
        A1, B1, Bg1, Ag1 = rows[i + 1]
        f = bm.faces.new((A0, B0, B1, A1))
        f.material_index = 2 if (i % major == 0 or (i % 6 == 0 and k > 0.5)) else 1
        bm.faces.new((B0, Bg0, Bg1, B1))
        bm.faces.new((Ag0, A0, A1, Ag1))
        bm.faces.new((Bg0, Ag0, Ag1, Bg1))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    QN[0] += 1
    multi(f'quadrant{QN[0]}', bm, [M['jmOchre'], M['jmMarble'], M['jmMark']], smooth=False)


def samrat(k, phi=PHI0, arches=True, kiosk=True):
    """A Samrat Yantra k times the size of the great one: the gnomon, its stairs, kiosk and quadrants."""
    tanp = math.tan(phi)
    AX = Vector((0.0, math.cos(phi), math.sin(phi)))
    DN = Vector((0.0, math.sin(phi), -math.cos(phi)))
    L, W = 45.0 * k, 3.6 * k
    vS = -0.53 * L
    vN = vS + L
    H = L * tanp
    t = 0.3 * k
    for s in (-1, 1):                                                                 # the two edges that cast the shadow, capped in marble
        u0, u1 = sorted((s * (W / 2 - 0.5 * k), s * W / 2))
        side_prism(OC, u0, u1, [(vS + t / tanp, 0.0), (vN, 0.0), (vN, H - t)])
        side_prism(MB, u0 - 0.03 * k, u1 + 0.03 * k, [(vS, 0.0), (vN, H), (vN, H - t - 0.06 * k), (vS + (t + 0.06 * k) / tanp, 0.0)])
    run = 0.6 * k if k > 0.3 else 1.2 * k
    rise = run * tanp
    v0 = vS + 0.55 * k / tanp
    prof = [(v0, 0.0)]
    i = 0
    stop = vN - (4.0 * k if kiosk else 0.5 * k)
    while v0 + (i + 1) * run < stop:
        prof += [(v0 + i * run, (i + 1) * rise), (v0 + (i + 1) * run, (i + 1) * rise)]
        i += 1
    prof += [(vN, i * rise), (vN, 0.0)]
    side_prism(OC, -W / 2 + 0.45 * k, W / 2 - 0.45 * k, prof)                          # the stairs between the edges
    mbox(OC, -W / 2 - 0.3 * k, W / 2 + 0.3 * k, vS - 0.6 * k, vN + 0.6 * k, -0.3, 0.35 * k)   # the plinth
    mbox(MB, -W / 2 - 0.35 * k, W / 2 + 0.35 * k, vS - 0.65 * k, vN + 0.65 * k, 0.35 * k, 0.42 * k)
    if kiosk:
        mbox(OC, -W / 2 - 0.3 * k, W / 2 + 0.3 * k, vN - 4.2 * k, vN + 0.3 * k, H - 2.6 * k, H + 0.3 * k)
        mbox(MB, -W / 2 - 0.4 * k, W / 2 + 0.4 * k, vN - 4.3 * k, vN + 0.4 * k, H + 0.3 * k, H + 0.45 * k)
        zc, vc = H + 0.45 * k, vN - 2.05 * k                                          # the chhatri
        for su in (-1, 1):
            for sv in (-1, 1):
                mbox(OC, su * 1.3 * k - 0.18 * k, su * 1.3 * k + 0.18 * k, vc + sv * 1.3 * k - 0.18 * k, vc + sv * 1.3 * k + 0.18 * k, zc, zc + 2.7 * k)
                mbox(MB, su * 1.3 * k - 0.24 * k, su * 1.3 * k + 0.24 * k, vc + sv * 1.3 * k - 0.24 * k, vc + sv * 1.3 * k + 0.24 * k, zc, zc + 0.3 * k)
        for sv in (-1, 1):                                                            # the cusped arches between the pillars
            v_ = vc + sv * 1.3 * k
            front_prism(OC, v_ - 0.1 * k, v_ + 0.1 * k, [(-1.12 * k, zc + 2.0 * k), (-0.5 * k, zc + 2.15 * k), (0.0, zc + 2.45 * k), (0.5 * k, zc + 2.15 * k),
                                                        (1.12 * k, zc + 2.0 * k), (1.12 * k, zc + 2.72 * k), (-1.12 * k, zc + 2.72 * k)])
        mbox(OC, -1.75 * k, 1.75 * k, vc - 1.75 * k, vc + 1.75 * k, zc + 2.7 * k, zc + 3.1 * k)
        add_prism(OC, [OC.verts.new(P(su * 2.15 * k, vc + sv * 2.15 * k, zc + 3.1 * k)) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                  [OC.verts.new(P(su * 1.55 * k, vc + sv * 1.55 * k, zc + 3.55 * k)) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        rev(OC, zc + 3.5 * k, ((1.5 * k, 0.0, 0), (1.55 * k, 0.35 * k, 0), (1.42 * k, 0.95 * k, 0), (1.1 * k, 1.45 * k, 0), (0.6 * k, 1.8 * k, 0),
                               (0.15 * k, 1.95 * k, 0)), segs=40, cv=vc)
        rev(MB, zc + 5.42 * k, ((0.2 * k, 0.0, 0), (0.28 * k, 0.25 * k, 0), (0.12 * k, 0.5 * k, 0), (0.05 * k, 1.0 * k, 0)), segs=16, cv=vc)
    R = 14.0 * k
    zo = 0.89 * R + 1.0 * k
    O = Vector((0.0, vS + zo / tanp, zo))
    for side in (-1, 1):
        quadrant(side, O, R, 4.6 * k, k, AX, DN, major=24 if k > 0.5 else 30)
    if arches:
        for v in (vS + 0.36 * L, vS + 0.62 * L, vS + 0.8 * L):
            h = min(6.0 * k, 0.45 * (v - vS) * tanp)
            for s in (-1, 1):
                q = P(s * W / 2, v, 0.35 * k)
                ARCHES.append((q.x, q.y, q.z, 2.4 * k * S, h * S, (s, 0.0), 'arch'))
    return L, H


# ------------------------------------------------------------------ the Jai Prakash bowls: marble and sandstone segments, rings, wires
def dish_picture(r, n=512):
    U, V = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
    X, Y = (U - 0.5) * 2.2 * r, (V - 0.5) * 2.2 * r
    rr = np.clip(np.hypot(X, Y) / r, 0.0, 1.0)
    alt = np.degrees(np.arccos(rr))                                                   # the altitude a point of the bowl stands for
    az = (np.degrees(np.arctan2(Y, X)) + 360.0) % 360.0
    img = np.empty((n, n, 3))
    img[:] = rgb('#f2eee5')
    seg = az % 30.0
    fill(img, seg > 22.0, '#dcc8a3')                                                  # the sandstone walkways between the marble segments
    fill(img, ((seg <= 22.0) & (seg > 21.2)) | (seg < 0.8), '#8f7b66')
    fill(img, (np.abs((alt + 7.5) % 15.0 - 7.5) < 0.6) & (seg <= 22.0), '#6b5a4a')
    fill(img, (np.abs((az + 3.75) % 7.5 - 3.75) < 0.35) & (seg <= 22.0) & (alt < 75.0), '#9c8a76')
    fill(img, rr > 0.985, '#dcc8a3')
    return img


JPN = [0]


def jai_prakash(r=4.0):
    rev(OC, 0.0, ((r + 0.6, -0.2, 0), (r + 0.6, 1.5, 0), (r - 0.05, 1.5, 0), (r - 0.05, -0.2, 0)), segs=72, ring=True)
    rev(MB, 1.5, ((r + 0.75, 0.0, 0), (r + 0.75, 0.22, 0), (r - 0.1, 0.22, 0), (r - 0.1, 0.0, 0)), segs=72, ring=True)
    for j in range(0, 8, 2):                                                          # the steps up to the rim
        a = 2 * math.pi * (j + 0.5) / 8
        c, s_ = math.cos(a), math.sin(a)
        for st in range(3):
            rr_ = r + 0.6 + 0.45 * (3 - st)
            q = [(rr_ * c - 0.7 * s_, rr_ * s_ + 0.7 * c), (rr_ * c + 0.7 * s_, rr_ * s_ - 0.7 * c),
                 ((r + 0.5) * c + 0.7 * s_, (r + 0.5) * s_ - 0.7 * c), ((r + 0.5) * c - 0.7 * s_, (r + 0.5) * s_ + 0.7 * c)]
            add_prism(OC, [OC.verts.new(P(u, v, -0.2)) for u, v in q], [OC.verts.new(P(u, v, 0.4 + 0.38 * st)) for u, v in q])
    bm = bmesh.new()
    prof = [(r + 0.05, -0.1, 0.0)]
    for j in range(13):
        a = math.radians(90.0 * j / 12)
        prof.append((max(0.08, (r + 0.05) * math.cos(a)), 1.6 - 1.35 * math.sin(a), 0.012 if 0 < j < 12 else 0.0))
    rev(bm, 0.0, prof, segs=120, lobes=12)
    JPN[0] += 1
    mat = picture(f'jmDish{JPN[0]}', dish_picture(r + 0.05), 2.2 * (r + 0.05), centre=(CUR[0], CUR[1]), rough=0.35, vary=0.04, bump=0.05)
    finish(f'jaiPrakash{JPN[0]}', bm, mat, smooth_sides=True)
    for a in (0.0, math.pi / 2):
        bar(f'wire{JPN[0]}_{a:.1f}', M['jmMark'], P((r + 0.7) * math.cos(a), (r + 0.7) * math.sin(a), 1.95),
            P(-(r + 0.7) * math.cos(a), -(r + 0.7) * math.sin(a), 1.95), 0.04 * S)
    for a in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2):
        c, s_ = math.cos(a), math.sin(a)
        mbox(OC, (r + 0.68) * c - 0.14, (r + 0.68) * c + 0.14, (r + 0.68) * s_ - 0.14, (r + 0.68) * s_ + 0.14, 1.7, 2.1)
    rev(DK, 1.9, ((0.18, 0.0, 0), (0.18, 0.1, 0)), segs=16)


# ------------------------------------------------------------------ the Ram Yantras
def ram_yantra(phase, r=4.9):
    rev(OC, 0.0, ((r + 0.9, -0.2, 0), (r + 0.9, 0.35, 0), (0.1, 0.35, 0)), segs=72)
    rev(MB, 0.35, ((r + 0.95, 0.0, 0), (r + 0.95, 0.06, 0), (r + 0.5, 0.06, 0), (r + 0.5, 0.0, 0)), segs=72, ring=True)
    for j in range(12):
        a = 2 * math.pi * j / 12 + phase
        sector(OC, r - 1.0, r - 0.4, a - math.radians(7.5), a + math.radians(7.5), 0.3, 4.4)
        sector(MB, r - 1.05, r - 0.35, a - math.radians(8.0), a + math.radians(8.0), 4.4, 4.62)
        sector(OC, 0.75, r - 0.95, a - math.radians(7.5), a + math.radians(7.5), 0.3, 1.05)
        sector(MB, 0.75, r - 0.95, a - math.radians(7.0), a + math.radians(7.0), 1.05, 1.13)
        for m in range(1, 5):                                                         # the graduations on the floor sectors
            rm = 0.75 + (r - 1.7) * m / 5
            sector(DK, rm, rm + 0.06, a - math.radians(6.5), a + math.radians(6.5), 1.1, 1.15, n=3)
        q = P((r - 0.4) * math.cos(a), (r - 0.4) * math.sin(a), 0.0)
        ARCHES.append((q.x, q.y, G + 1.6 * S, 0.7 * S, 1.6 * S, (math.cos(a + CUR[2]), math.sin(a + CUR[2])), 'arch'))
    rev(OC, 0.3, ((0.42, 0.0, 0), (0.42, 4.1, 0), (0.58, 4.1, 0), (0.58, 4.35, 0), (0.05, 4.35, 0)), segs=24)


# ------------------------------------------------------------------ the smaller instruments
def narivalaya(phi=PHI0):
    """The Narivalaya: a drum on its pedestal, its faces turned to the poles, a pin at each face's middle."""
    mbox(OC, -1.3, 1.3, -1.6, 1.6, -0.2, 1.6)
    mbox(MB, -1.4, 1.4, -1.7, 1.7, 1.6, 1.72)
    rot = Matrix.Rotation(-(math.pi / 2 - phi), 4, 'X')
    base = P(0.0, 0.0, 2.9)
    for d, r_, mat, nm in ((1.6, 1.55, M['jmOchre'], 'drum'), (1.7, 1.42, M['jmMarble'], 'face')):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r_ * S, radius2=r_ * S, depth=d * S,
                              matrix=Matrix.Translation(base) @ Matrix.Rotation(CUR[2], 4, 'Z') @ rot)
        finish(f'nari{nm}', bm, mat)
    ax = (Matrix.Rotation(CUR[2], 4, 'Z') @ rot).to_3x3() @ Vector((0.0, 0.0, 1.0))
    bar('nariPin', M['jmMetal'], base - ax * 1.25 * S, base + ax * 1.25 * S, 0.05 * S)


def dhruva(phi=PHI0, L=8.0):
    h = L * math.tan(phi)
    side_prism(OC, -0.35, 0.35, [(-L / 2, -0.2), (L / 2, -0.2), (L / 2, h)])
    side_prism(MB, -0.4, 0.4, [(-L / 2, 0.0), (L / 2, h), (L / 2, h - 0.2), (-L / 2 + 0.2 / math.tan(phi), 0.0)])
    mbox(OC, -0.8, 0.8, -L / 2 - 0.5, L / 2 + 0.5, -0.2, 0.3)


def digamsa():
    for r0, r1, h in ((3.4, 3.8, 1.8), (2.2, 2.6, 1.8)):
        rev(OC, 0.0, ((r1, -0.2, 0), (r1, h, 0), (r0, h, 0), (r0, -0.2, 0)), segs=64, ring=True)
        rev(MB, h, ((r1 + 0.06, 0.0, 0), (r1 + 0.06, 0.12, 0), (r0 - 0.06, 0.12, 0), (r0 - 0.06, 0.0, 0)), segs=64, ring=True)
    for j in range(36):
        a = 2 * math.pi * j / 36
        sector(DK, 3.45, 3.75, a - 0.012, a + 0.012, 1.9, 1.96, n=1)
    rev(OC, 0.0, ((0.55, -0.2, 0), (0.55, 3.6, 0), (0.7, 3.6, 0), (0.7, 3.85, 0), (0.05, 3.85, 0)), segs=24)


def ring(name, centre, a_vec, b_vec, r, thick):
    pts = [tuple(centre + (a_vec * math.cos(2 * math.pi * k / 48) + b_vec * math.sin(2 * math.pi * k / 48)) * r * S) for k in range(49)]
    tube(name, M['jmMetal'], pts, thick * S, resolution=3)


def chakra(phi=PHI0):
    """The Chakra Yantra: two rings turning about the polar axis between their pillars."""
    for su in (-1.6, 1.6):
        for sv, h in ((-2.4, 2.2), (2.4, 2.2 + 4.8 * math.tan(phi))):
            rev(OC, 0.0, ((0.35, -0.2, 0), (0.35, h, 0), (0.45, h, 0), (0.45, h + 0.2, 0), (0.05, h + 0.2, 0)), segs=16, cu=su, cv=sv)
        c = P(su, 0.0, 2.3 + 2.4 * math.tan(phi))
        axw = Matrix.Rotation(CUR[2], 3, 'Z') @ Vector((0.0, math.cos(phi), math.sin(phi)))
        side = Vector((math.cos(CUR[2]), math.sin(CUR[2]), 0.0))
        tw = math.radians(25.0 if su < 0 else -35.0)
        b_vec = (side * math.cos(tw) + axw.cross(side) * math.sin(tw)).normalized()
        ring(f'chakra{su:.0f}', c, axw, b_vec, 2.1, 0.09)
        bar(f'chakraAxis{su:.0f}', M['jmMetal'], P(su, -2.4, 2.4), P(su, 2.4, 2.4 + 4.8 * math.tan(phi)), 0.06 * S)


def unnatamsa():
    for su in (-1.6, 1.6):
        mbox(OC, su - 0.3, su + 0.3, -0.3, 0.3, -0.2, 6.6)
        mbox(MB, su - 0.36, su + 0.36, -0.36, 0.36, 6.6, 6.75)
    mbox(OC, -1.9, 1.9, -0.22, 0.22, 6.2, 6.6)
    rev(OC, 0.0, ((3.6, -0.2, 0), (3.6, 0.3, 0), (0.1, 0.3, 0)), segs=48)
    rev(MB, 0.3, ((3.0, 0.0, 0), (3.0, 0.05, 0), (0.2, 0.05, 0)), segs=48)
    ring('unnatamsa', P(0.0, 0.0, 3.4), Vector((-math.sin(CUR[2]), math.cos(CUR[2]), 0.0)), Vector((0.0, 0.0, 1.0)), 2.7, 0.11)
    bar('unnatamsaHanger', M['jmMetal'], P(0.0, 0.0, 6.2), P(0.0, 0.0, 6.05), 0.05 * S)


def dakshin_bhitti():
    """The meridian wall: tall, its east and west faces carrying marble arcs marked off in degrees."""
    mbox(OC, -0.6, 0.6, -4.8, 4.8, -0.2, 5.6)
    mbox(MB, -0.66, 0.66, -4.86, 4.86, 5.6, 5.75)
    for s in (-1, 1):
        u0, u1 = sorted((s * 0.6, s * 0.67))
        outer = [(3.9 * math.cos(math.pi + math.pi * j / 24), 5.3 + 3.9 * math.sin(math.pi + math.pi * j / 24)) for j in range(25)]
        inner = [(3.4 * math.cos(math.pi + math.pi * j / 24), 5.3 + 3.4 * math.sin(math.pi + math.pi * j / 24)) for j in range(24, -1, -1)]
        side_prism(MB, u0, u1, outer + inner)
        for j in range(1, 12):
            a = math.pi + math.pi * j / 12
            c, s_ = math.cos(a), math.sin(a)
            w0, w1 = sorted((s * 0.66, s * 0.69))
            side_prism(DK, w0, w1, [(3.4 * c - 0.03, 5.3 + 3.4 * s_), (3.9 * c - 0.03, 5.3 + 3.9 * s_), (3.9 * c + 0.03, 5.3 + 3.9 * s_), (3.4 * c + 0.03, 5.3 + 3.4 * s_)])
    mbox(OC, -1.0, 1.0, -5.3, 5.3, -0.2, 0.35)


# ------------------------------------------------------------------ the instruments, placed
at(0.0, -1.0)
samrat(0.9)
APRONS.append(('rect', -17.0, -24.5, 17.0, 20.5))
at(-24.0, 17.5)
samrat(0.25)
APRONS.append(('rect', -30.5, 10.0, -17.5, 25.0))
for x, y in ((-27.0, -8.5), (-27.0, 2.5)):
    at(x, y)
    jai_prakash(4.0)
    APRONS.append(('circle', x, y, 7.0))
for x, y, ph in ((26.0, -8.0, 0.0), (26.0, 5.0, math.radians(15.0))):
    at(x, y)
    ram_yantra(ph)
    APRONS.append(('circle', x, y, 7.2))
at(20.5, 18.5)
narivalaya()
APRONS.append(('circle', 20.5, 18.5, 3.2))
at(31.0, 18.0)
dhruva()
APRONS.append(('rect', 29.5, 12.5, 32.5, 23.5))
at(37.5, -4.0)
dakshin_bhitti()
APRONS.append(('rect', 35.5, -10.0, 39.5, 2.0))
at(-13.0, 28.0)
digamsa()
APRONS.append(('circle', -13.0, 28.0, 5.0))
at(11.0, 28.5)
chakra()
APRONS.append(('rect', 7.5, 24.5, 14.5, 32.5))
at(-38.5, -9.0)
unnatamsa()
APRONS.append(('circle', -38.5, -9.0, 4.2))
RASHI = []                                                                            # the Rashivalaya: twelve little Samrats round the south, each set for its sign
angs = [a for a in np.linspace(-152.0, -28.0, 13) if abs(a + 90.0) > 4.0][:12]
for a in angs:
    th = math.radians(a)
    x, y = 33.0 * math.cos(th), 33.0 * math.sin(th) + 2.0
    at(x, y, th + math.pi / 2 + math.radians(rng.uniform(-14.0, 14.0)))
    samrat(rng.uniform(0.13, 0.16), math.radians(rng.uniform(14.0, 48.0)), arches=False, kiosk=False)
    RASHI.append((x, y))
finish('masonry', OC, M['jmOchre'], smooth_sides=False)
finish('marble', MB, M['jmMarble'], smooth_sides=False)
finish('marks', DK, M['jmMark'], smooth_sides=False)
windows('arches', M['jmDark'], ARCHES, depth=0.45 * S)

# ------------------------------------------------------------------ the City Palace's wall and gate, behind
K = Kit(PL)
WY, WX = 36.5, 21.0
K.box('pink', -WX, WY - 0.8, WX, WY + 0.8, -0.3, 6.4)
K.box('white', -WX, WY - 0.95, WX, WY - 0.8, 0.0, 0.7)
K.box('white', -WX, WY - 0.95, WX, WY - 0.8, 5.6, 5.85)
K.box('white', -WX - 0.15, WY - 1.0, WX + 0.15, WY + 1.0, 6.4, 6.6)
K.merlons([(-WX + 1.0, WY - 0.6), (WX - 1.0, WY - 0.6)], 6.6, closed=False, w=0.8, h=1.1, step=1.6, depth=0.5, role='pink')
for k in range(-6, 7):
    x = k * 3.1
    if abs(x + 4.0) > 6.5:
        K.relief('white', x, WY - 0.8, 0.0, -1.0, -0.1, 0.06, [(-0.75, 1.6), (0.75, 1.6), (0.75, 4.2), (0.0, 4.9), (-0.75, 4.2)])
        K.relief('pink', x, WY - 0.8, 0.0, -1.0, -0.1, 0.1, [(-0.55, 1.75), (0.55, 1.75), (0.55, 4.1), (0.0, 4.65), (-0.55, 4.1)])
for sx in (-1, 1):                                                                    # the bastions, their chhatris
    x = sx * WX
    lathe(f'bastion{sx}', M['jmPink'], [(2.3 * S, -0.3 * S), (2.3 * S, 7.6 * S), (0.0, 7.6 * S)], PL.p(x, WY, 0.0).to_tuple(), segs=40)
    annulus(f'bastionBand{sx}', M['jmWhite'], 2.42 * S, 2.0 * S, PL.p(0, 0, 6.6).z, PL.p(0, 0, 6.85).z, segs=40, center=PL.xy(x, WY))
    annulus(f'bastionTop{sx}', M['jmWhite'], 2.5 * S, 2.0 * S, PL.p(0, 0, 7.6).z, PL.p(0, 0, 7.8).z, segs=40, center=PL.xy(x, WY))
    for j in range(6):
        a = 2 * math.pi * j / 6
        K.box('white', x + 0.9 * math.cos(a) - 0.11, WY + 0.9 * math.sin(a) - 0.11, x + 0.9 * math.cos(a) + 0.11, WY + 0.9 * math.sin(a) + 0.11, 7.7, 9.5)
    lathe(f'bastionDome{sx}', M['jmWhite'], [(1.35 * S, 0.0), (1.35 * S, 0.2 * S), (1.2 * S, 0.7 * S), (0.85 * S, 1.15 * S), (0.4 * S, 1.45 * S),
                                             (0.08 * S, 1.6 * S), (0.0, 1.62 * S)], PL.p(x, WY, 9.5).to_tuple(), segs=32, smooth=True)
GXc = -4.0                                                                            # the gate
K.box('pink', GXc - 5.2, WY - 2.2, GXc + 5.2, WY + 1.6, -0.3, 10.2)
K.box('white', GXc - 5.35, WY - 2.35, GXc + 5.35, WY + 1.75, 10.2, 10.5)
K.box('white', GXc - 5.35, WY - 2.35, GXc + 5.35, WY - 2.2, 6.9, 7.15)
K.box('white', GXc - 5.35, WY - 2.35, GXc + 5.35, WY - 2.2, 0.0, 0.7)
K.merlons([(GXc - 4.7, WY - 2.0), (GXc + 4.7, WY - 2.0)], 10.5, closed=False, w=0.7, h=0.9, step=1.3, depth=0.45, role='pink')
cusp = [(-2.0, 0.0), (2.0, 0.0), (2.0, 4.0), (1.7, 4.6), (1.75, 5.0), (1.2, 5.4), (1.15, 5.8), (0.5, 6.0), (0.0, 6.5), (-0.5, 6.0), (-1.15, 5.8),
        (-1.2, 5.4), (-1.75, 5.0), (-1.7, 4.6), (-2.0, 4.0)]
K.relief('white', GXc, WY - 2.2, 0.0, -1.0, -0.1, 0.12, [(u * 1.25, z * 1.12 - 0.2) for u, z in cusp])
K.relief('dark', GXc, WY - 2.2, 0.0, -1.0, -0.1, 0.18, cusp)
for u in (-3.6, 3.6):
    K.relief('white', GXc + u, WY - 2.2, 0.0, -1.0, -0.1, 0.06, [(-0.6, 1.6), (0.6, 1.6), (0.6, 4.6), (0.0, 5.2), (-0.6, 4.6)])
    K.relief('dark', GXc + u, WY - 2.2, 0.0, -1.0, -0.1, 0.1, [(-0.4, 1.8), (0.4, 1.8), (0.4, 4.4), (0.0, 4.85), (-0.4, 4.4)])
for u in (-2.6, 0.0, 2.6):                                                            # the jharokhas over the arch
    K.box('white', GXc + u - 0.9, WY - 3.0, GXc + u + 0.9, WY - 2.1, 7.6, 7.8)
    K.relief('dark', GXc + u, WY - 2.95, 0.0, -1.0, -0.1, 0.05, [(-0.55, 7.8), (0.55, 7.8), (0.55, 8.8), (0.0, 9.2), (-0.55, 8.8)])
    for su in (-0.8, 0.8):
        K.box('white', GXc + u + su - 0.08, WY - 3.0, GXc + u + su + 0.08, WY - 2.84, 7.8, 9.2)
    K.box('white', GXc + u - 1.0, WY - 3.1, GXc + u + 1.0, WY - 2.1, 9.2, 9.35)
    lathe(f'jharokha{u:.0f}', M['jmWhite'], [(0.85 * S, 0.0), (0.8 * S, 0.3 * S), (0.55 * S, 0.65 * S), (0.2 * S, 0.85 * S), (0.0, 0.9 * S)],
          PL.p(GXc + u, WY - 2.6, 9.35).to_tuple(), segs=24, smooth=True, sy=0.6)
for u in (-4.3, 4.3):                                                                 # chhatris on the gate
    for su in (-0.75, 0.75):
        for sv in (-0.75, 0.75):
            K.box('white', GXc + u + su - 0.1, WY - 0.3 + sv - 0.1, GXc + u + su + 0.1, WY - 0.3 + sv + 0.1, 10.5, 12.2)
    K.box('white', GXc + u - 1.05, WY - 1.35, GXc + u + 1.05, WY + 0.75, 12.2, 12.4)
    lathe(f'gateDome{u:.0f}', M['jmWhite'], [(0.95 * S, 0.0), (0.95 * S, 0.15 * S), (0.85 * S, 0.55 * S), (0.55 * S, 0.9 * S), (0.2 * S, 1.1 * S),
                                             (0.0, 1.15 * S)], PL.p(GXc + u, WY - 0.3, 12.4).to_tuple(), segs=24, smooth=True)
K.build({'pink': M['jmPink'], 'white': M['jmWhite'], 'dark': M['jmDark']}, name='palace')

# ------------------------------------------------------------------ the ground: sandstone paths and aprons, lawns in beds, hedges, marigolds
PATHS = [[(0.0, -48.0), (0.0, -24.0)], [(-17.0, -1.5), (-21.0, -3.0), (-33.0, -3.0), (-36.0, -6.0)], [(17.0, -1.5), (21.0, -1.5), (35.5, -2.0)],
         [(0.0, 20.5), (-2.0, 27.0), (-4.0, 34.5)], [(15.0, 14.0), (20.5, 18.5), (29.0, 18.0)], [(-15.0, 12.0), (-17.5, 17.0)],
         [(-17.5, 22.0), (-13.0, 28.0), (-4.0, 30.0), (4.0, 30.0), (11.0, 28.5)], [(-10.0, -24.5), (-20.0, -22.0), (-27.0, -15.5)],
         [(10.0, -24.5), (20.0, -22.0), (26.0, -15.0)], [(17.0, 8.0), (21.0, 12.0)]]
GN, GR = 1201, 48.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
PAVED = np.full(X.shape, 1e9)                                                         # how far outside the paving, metres
for p in PATHS:
    PAVED = np.minimum(PAVED, poly_dist(X, Y, p) - 1.6)
for ap in APRONS:
    if ap[0] == 'circle':
        PAVED = np.minimum(PAVED, np.hypot(X - ap[1], Y - ap[2]) - ap[3])
    else:
        _, x0, y0, x1, y1 = ap
        ox, oy = np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1)
        PAVED = np.minimum(PAVED, np.where((ox > 0) | (oy > 0), np.hypot(np.maximum(ox, 0.0), np.maximum(oy, 0.0)), np.maximum(ox, oy)))
PAVED = np.minimum(PAVED, np.abs(np.hypot(X, Y - 2.0) - 33.0) - 4.2)                  # the Rashivalaya's curving terrace
PAVED = np.minimum(PAVED, np.where(np.abs(X) < 24.0, np.abs(Y - (WY - 3.5)) - 1.6, 1e9))   # the walk along the palace wall
n1, n2, n3 = fbm(X, Y, 6.0, 31), fbm(X, Y, 2.0, 32), fbm(X, Y, 14.0, 33)
BED = PAVED - 1.0 + 2.2 * (n3 - 0.5) + 0.8 * (n1 - 0.5)                               # the lawns' beds, with their wavering edges


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#d4bf98')                                                           # gravel
    fill(img, n2 > 0.6, '#cbb48b')
    fill(img, n2 < 0.38, '#dbc8a4')
    pav = PAVED < 0.0
    row = np.floor((Y + 100.0) / 0.9)
    col = np.floor((X + 100.0 + (row % 2) * 0.7) / 1.4)
    tone = (np.sin(row * 12.9898 + col * 78.233) * 43758.5453) % 1.0
    fill(img, pav, '#dcc7a6')                                                         # sandstone slabs, each its own shade
    fill(img, pav & (tone > 0.55), '#d3bc98')
    fill(img, pav & (tone > 0.85), '#e3d0b0')
    fill(img, pav & (tone < 0.12), '#cdb18d')
    fill(img, pav & (((Y + 100.0) % 0.9 < 0.05) | ((X + 100.0 + (row % 2) * 0.7) % 1.4 < 0.05)), '#bda583')
    fill(img, pav & (PAVED > -0.35), '#c4a982')                                       # kerbs
    lawn = BED > 0.0
    fill(img, lawn, '#74a24a')
    fill(img, lawn & (n1 > 0.58), '#80ad54')
    fill(img, lawn & (n1 < 0.4), '#6a9743')
    fill(img, lawn & (n2 > 0.68), '#8bb35c')
    fill(img, lawn & (BED < 0.55), '#4f7a35')                                         # the hedge round each bed
    gold = lawn & (BED >= 0.55) & (BED < 1.15) & (n3 > 0.45)
    fill(img, gold, '#e0a53a')                                                        # marigolds inside it, in some beds
    fill(img, gold & (n2 > 0.55), '#e8b946')
    return img


M['jmGround'] = picture('jmGround', ground_picture(), 2 * GR, rough=0.85, vary=0.07, bump=0.35)
land = ground_tile(lambda x, y: 0.0, [M['jmGround'], M['jmSoil']], lambda z, nz, x, y: 0, rings=160, segs=480)


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


# ------------------------------------------------------------------ neem trees in groups, on the lawns and behind the wall
KT = Kit(PL)
CROWNS = {'jmLeaf1': [], 'jmLeaf2': [], 'jmLeaf3': []}
TREES = []


def grove(cx, cy, rad, n, cr0, cr1, ok):
    for _ in range(n * 8):
        if n <= 0:
            break
        a, dd = rng.uniform(0, 2 * math.pi), rad * math.sqrt(rng.random())
        x, y, cr = cx + dd * math.cos(a), cy + dd * math.sin(a), rng.uniform(cr0, cr1)
        if PL.r(x, y) > PL.reach - cr - 0.8 or not ok(x, y, cr) or any(math.hypot(x - a2, y - b2) < 0.62 * (cr + r2) for a2, b2, r2 in TREES):
            continue
        TREES.append((x, y, cr))
        h = rng.uniform(1.8, 2.6)
        KT.solid('trunk', [(x + 0.3 * math.cos(math.pi * j / 4), y + 0.3 * math.sin(math.pi * j / 4)) for j in range(8)], -0.2, h + cr * 0.5)
        key = rng.choice(('jmLeaf1', 'jmLeaf1', 'jmLeaf2', 'jmLeaf3'))
        b = rng.uniform(0, 2 * math.pi)
        CROWNS[key].append((PL.p(x, y, h + cr * 0.8), cr * S, 0.8))
        CROWNS[key].append((PL.p(x + 0.45 * cr * math.cos(b), y + 0.45 * cr * math.sin(b), h + cr * 1.05), 0.75 * cr * S, 0.85))
        CROWNS[key].append((PL.p(x - 0.4 * cr * math.cos(b + 0.9), y - 0.4 * cr * math.sin(b + 0.9), h + cr * 0.95), 0.68 * cr * S, 0.85))
        n -= 1


lawn_ok = lambda x, y, cr: sample(BED, x, y) > 1.5 and sample(PAVED, x, y) > cr * 0.6
for cx, cy, rad, n in ((-38.0, 12.0, 5.0, 4), (-33.0, 24.0, 5.0, 4), (-40.0, -22.0, 3.0, 2), (38.0, 12.0, 4.0, 3), (40.0, -18.0, 3.0, 2),
                       (-26.0, 32.0, 4.0, 3), (24.0, 31.0, 5.0, 4), (33.0, 26.0, 3.0, 2), (-8.0, 22.0, 3.0, 2), (-30.0, -24.0, 2.0, 1),
                       (30.0, -25.0, 2.0, 1)):
    grove(cx, cy, rad, n + 1, 2.6, 3.8, lawn_ok)
for cx, cy, rad, n in ((-14.0, 41.0, 4.0, 3), (8.0, 41.0, 4.0, 3), (-2.0, 43.0, 2.0, 1), (17.0, 39.5, 2.0, 1), (-21.0, 39.0, 2.0, 1)):
    grove(cx, cy, rad, n, 2.6, 3.4, lambda x, y, cr: y > WY + 1.0 + cr * 0.5)
for key, blobs in CROWNS.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)
KT.build({'trunk': M['jmTrunk']}, name='trees')

# ------------------------------------------------------------------ visitors
SPOTS = []


def crowd(cx, cy, sd, n):
    tries = 0
    while n > 0 and tries < 400:
        tries += 1
        x, y = rng.gauss(cx, sd), rng.gauss(cy, sd)
        if PL.r(x, y) < PL.reach - 2.5 and sample(PAVED, x, y) < -0.3 and all((x - p[0]) ** 2 + (y - p[1]) ** 2 > 1.2 ** 2 for p in SPOTS):
            SPOTS.append((x, y, 0.0))
            n -= 1


for cx, cy, sd, n in ((0.0, -30.0, 4.0, 6), (0.0, -24.0, 5.0, 5), (-20.0, -2.0, 3.0, 4), (-27.0, -14.0, 2.5, 3), (21.0, -1.5, 3.0, 4), (26.0, -15.0, 2.0, 2),
                      (-17.0, 8.0, 3.0, 3), (16.0, 10.0, 3.0, 3), (-2.0, 31.0, 4.0, 4), (20.5, 21.5, 2.0, 2), (-24.0, 9.0, 3.0, 2), (37.0, -12.0, 2.0, 2),
                      (-4.0, 31.5, 2.0, 3)):
    crowd(cx, cy, sd, n)
for x, y in RASHI[::2]:
    crowd(x * 0.92, y * 0.92 + 0.2, 1.2, 1)
KT.people(SPOTS, PL.people_scale(exaggerate=1.5), seed=1734)

render('jantar-mantar')
