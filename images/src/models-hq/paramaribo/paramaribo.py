# The historic inner city of Paramaribo, Suriname, in the high-quality look (hq.py, parts.py), laid out in
# metres: the Cathedral Basilica of Saints Peter and Paul, the great wooden church of the old city, in the
# middle of a block of the wooden town. The cathedral built all of timber: cream-painted weatherboard walls
# in real lapped courses, white trim; its west front between the two square towers, the deep pointed
# portal in its stepped orders under a gable, the three lancets and the rose window with its spokes and
# cusps under the screen gable with its coping and cross; the towers in their stages with clasping corner
# pilasters and string courses, their doors, tall two-light windows and round windows, the belfries with
# pairs of louvred pointed openings, the cornices, the corner pinnacles with crockets, and the eight-sided
# spires in coursed slate with lead rolls up their hips, louvred lucarnes and crosses; the long nave with its
# clerestory of round windows over the aisles' lean-to roofs, tall two-light pointed windows with tracery and
# hood moulds down the aisle between pilasters, eaves cornices on brackets, the coursed slate roofs with
# their ridge and the apse at the east end. Round it the wooden houses of the old town: white weatherboard
# on red-brick bases with vents, sash windows set back in their frames with glazing bars and green shutters
# open against the walls, doors with fanlights under cornices, front steps with white railings, a balcony,
# a veranda on posts with its balustrade, steep coursed shingle roofs with dormers and barge boards, white
# picket fences. Royal palms with ringed grey trunks, green crownshafts and full fronds, mahogany and
# tamarind trees in grouped crowns, hedges; the forecourt, the street (Henck Arronstraat) and its
# pavements, garden paths, street lamps and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P paramaribo.py -- paramaribo-1024.png 1024 paramaribo.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
S = 0.035
PL = Plan(S, origin=(0.0, 21.0))
K = Kit(PL)
rng = random.Random(5303)
Z0 = 0.3                                              # the ground's top, in metres above the turf
LIP, COURSE = 0.09, 0.55                              # a weatherboard's lap and its course


# ------------------------------------------------------------------ materials
def paint(name, base, vary, rough=0.7, bump=0.06, cav=0.55):
    return cavity(material(name, base, rough, vary=vary, vary_scale=22, bump=bump, bump_scale=240), 0.02, cav)


def shingles(name, base, vary, axis, period=0.42):
    """Slates or shingles: the courses are in the roof's shape, the joints between them pressed in here."""
    m = material(name, base, 0.72, vary=vary, vary_scale=16, bump=0.16, bump_scale=260)
    return cavity(banded(m, axis, 0.314 / (period * S), strength=0.22), 0.02, 0.5)


def ringed(name, base, ring, period):
    """A palm trunk: grey with darker leaf-scar rings round it every `period` metres."""
    mat = material(name, base, 0.85, vary=base, vary_scale=20, bump=0.2, bump_scale=200)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Z'
    wave.wave_profile = 'SAW'
    wave.inputs['Scale'].default_value = 0.314 / (period * S)
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    edge = n.new('ShaderNodeMath')
    edge.operation = 'GREATER_THAN'
    edge.inputs[1].default_value = 0.78
    l.new(wave.outputs['Fac'], edge.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = lin(base)
    mix.inputs['B'].default_value = lin(ring)
    l.new(edge.outputs['Value'], mix.inputs['Factor'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['pmBoard'] = paint('pmBoard', '#efe1b4', '#e6d6a6')          # the cathedral's cream weatherboard
M['pmTrim'] = paint('pmTrim', '#f8f6ef', '#efece2', rough=0.6)
M['pmBase'] = paint('pmBase', '#d8d3c7', '#cac4b6', rough=0.85, bump=0.15)
M['pmHouse'] = paint('pmHouse', '#f5f3ec', '#ebe8de')          # the houses' white weatherboard
M['pmShutter'] = paint('pmShutter', '#2e6a47', '#275d3d', rough=0.6)
M['pmDoor'] = paint('pmDoor', '#6c4a2b', '#5c3e23', rough=0.55)
M['pmGlass'] = material('pmGlass', '#3f505d', 0.35, vary='#4a5d6b', vary_scale=6)
M['pmDark'] = material('pmDark', '#2f2b27', 0.85)
M['pmLouvre'] = paint('pmLouvre', '#dedad0', '#d2cec3')
M['pmIron'] = material('pmIron', '#3d3b38', 0.45, metallic=0.6)
M['pmBrick'] = masonry('pmBrick', '#93604c', '#cbbca8', scale=120.0, vary='#875542')
M['cRoofX'] = shingles('cRoofX', '#6d7682', '#626b77', 'X')
M['cRoofY'] = shingles('cRoofY', '#6d7682', '#626b77', 'Y')
M['cSpire'] = paint('cSpire', '#6a737f', '#5f6874', rough=0.65, bump=0.14)
M['ridge'] = paint('ridge', '#4f565f', '#474e56', rough=0.6)
ROOFS = [('#59616b', '#4f5761'), ('#777e86', '#6c737b'), ('#6b6661', '#615c57'), ('#535d5a', '#4a5451')]
for i, (c, v) in enumerate(ROOFS):
    M[f'hRoof{i}X'] = shingles(f'hRoof{i}X', c, v, 'X', 0.36)
    M[f'hRoof{i}Y'] = shingles(f'hRoof{i}Y', c, v, 'Y', 0.36)
M['pmHedge'] = material('pmHedge', '#3f7a36', 0.85, vary='#356b2e', vary_scale=10, bump=0.4, bump_scale=120)
M['pmMahog'] = material('pmMahog', '#3a7232', 0.82, vary='#31652b', vary_scale=9, bump=0.45, bump_scale=110)
M['pmTamar'] = material('pmTamar', '#5b8f3b', 0.82, vary='#4f8233', vary_scale=9, bump=0.45, bump_scale=110)
M['pmFlower'] = material('pmFlower', '#e5b53c', 0.7, vary='#d9a52f', vary_scale=12, bump=0.3, bump_scale=120)
M['pmFrond'] = material('pmFrond', '#4f8d38', 0.75, vary='#447e30', vary_scale=10)
M['pmCrown'] = material('pmCrown', '#7aa346', 0.6, vary='#6e9640', vary_scale=10)
M['pmPalmTrunk'] = ringed('pmPalmTrunk', '#aaa59b', '#7f7a71', 0.42)
M['pmLamp'] = material('pmLamp', '#f3eedc', 0.4)
M['pmDeck'] = paint('pmDeck', '#8e7b63', '#7f6d56', rough=0.8, bump=0.1)
M['pmLawn'] = material('pmLawn', '#7dac4b', 0.9, vary='#709e42', vary_scale=6, bump=0.3, bump_scale=400)
M['pmPave'] = masonry('pmPave', '#dcd4c2', '#b9b09d', scale=70.0, vary='#d2c9b6')
M['pmRoad'] = material('pmRoad', '#6c6e6f', 0.9, vary='#626465', vary_scale=40, bump=0.3, bump_scale=500)
M['pmWalk'] = masonry('pmWalk', '#c9c2b3', '#a49c8c', scale=55.0, vary='#bfb8a8')
M['pmPath'] = material('pmPath', '#d6c7a2', 0.92, vary='#c9b990', vary_scale=30, bump=0.4, bump_scale=400)


# ------------------------------------------------------------------ the ground: lawns, forecourt, the street and its pavements, paths
HOUSES = []                                           # (x0, y0, x1, y1, door x) of each house, for the paths and the gardens


def ground_kind(mx, my):
    if -15.0 < my < -9.0:
        return 2                                      # the street
    if -17.0 < my <= -15.0 or -9.0 <= my < -7.6:
        return 3                                      # its pavements
    if abs(mx) < 14.0 and -7.6 <= my < -2.0:
        return 1                                      # the cathedral's forecourt
    if 11.2 < abs(mx) < 13.6 and -2.0 <= my < 53.5:
        return 1                                      # the paving along its flanks
    if math.hypot(mx, my - 52.0) < 8.6 and my >= 50.0:
        return 1
    if 15.5 < abs(mx) < 17.4 and -7.6 <= my < 47.0:
        return 4                                      # garden paths down each side
    for x0, y0, x1, y1, dx in HOUSES:
        if abs(mx - dx) < 0.95 and y0 - 9.0 < my < y0 and my >= -7.6:
            return 4
    return 0


def H(x, y):
    return Z0 * S


def pick(z, nz, x, y):
    return ground_kind(x / S + PL.ox, y / S + PL.oy)


# the houses round the cathedral: (x0, y0, x1, y1, kind, roof colour, seed); kind A five bays, ridge along the street, a stoop
# and a dormer; B three bays with a balcony; C gable to the street with a veranda on posts
HOUSE_SPECS = [(-28.0, -5.0, -18.4, 5.0, 'B', 0, 11), (-36.0, 10.0, -23.6, 20.0, 'A', 1, 13), (-33.0, 25.0, -24.4, 37.0, 'C', 2, 14),
               (18.4, -3.0, 27.0, 9.0, 'C', 3, 12), (22.0, 12.0, 34.4, 22.0, 'A', 0, 16), (21.0, 28.0, 30.6, 38.0, 'B', 2, 17)]
HOUSES.extend((x0, y0, x1, y1, (x0 + x1) / 2) for x0, y0, x1, y1, _, _, _ in HOUSE_SPECS)
land = ground_tile(H, [M['pmLawn'], M['pmPave'], M['pmRoad'], M['pmWalk'], M['pmPath']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)


# ------------------------------------------------------------------ geometry in a wall's own frame: F = (x, y, nx, ny), u along it, d out of it
def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def at(F, u, d=0.0):
    x, y, nx, ny = F
    return x - ny * u + nx * d, y + nx * u + ny * d


def P(F, u, z, d):
    x, y = at(F, u, d)
    return PL.p(x, y, z)


def R(F, role, d0, d1, prof):
    K.relief(role, F[0], F[1], F[2], F[3], d0, d1, prof)


def head_pts(uc, w, h1, shape, n=12):
    """An opening's head from its left spring (uc - w/2, h1) over to its right one."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'round':
        return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    rad = 0.8 * w                                     # a two-centred pointed arch
    cx = uc - hw + rad
    ta = math.acos((uc - cx) / rad)
    m = n // 2
    left = [(cx + rad * math.cos(math.pi + (ta - math.pi) * k / m), h1 + rad * math.sin(math.pi + (ta - math.pi) * k / m)) for k in range(m + 1)]
    return left + [(2 * uc - u, z) for u, z in reversed(left[:-1])]


def apex_of(uc, w, h1, shape):
    return max(z for _, z in head_pts(uc, w, h1, shape))


def band(uc, wo, wi, z0, h1, shape, up_o=0.0, up_i=0.0):
    """The U-shaped band between two openings of one shape (a frame, an arch's order), open at its foot."""
    outer = head_pts(uc, wo, h1 + up_o, shape)
    inner = head_pts(uc, wi, h1 + up_i, shape)
    return tidy([(uc - wo / 2, z0)] + outer + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + inner[::-1] + [(uc - wi / 2, z0)])


def outline(o, g=0.0, zbot=None):
    uc, w, h0, h1, shape = o['u'], o['w'], o['h0'], o['h1'], o['shape']
    if shape == 'circle':
        r, zc = w / 2 + g, (h0 + h1) / 2
        return [(uc + r * math.cos(2 * math.pi * k / 32), zc + r * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    z0 = h0 - g if zbot is None else zbot
    head = head_pts(uc, w + 2 * g, h1 + (g if shape == 'rect' else 0.0), shape)
    return tidy([(uc - w / 2 - g, z0), (uc + w / 2 + g, z0)] + head[::-1])


def op(u, w, h0, h1, shape, kind, **opt):
    o = dict(u=u, w=w, h0=h0, h1=h1, shape=shape, kind=kind, b=0.2, proud=0.16)
    o.update(opt)
    return o


def circle_op(u, d, zc, **opt):
    return op(u, d, zc - d / 2, zc + d / 2, 'circle', 'circle', **opt)


def obstacles(o):
    """The parts of the wall an opening fills from the wall's back to its face: the boards stop at them."""
    b = o['b']
    if o['shape'] == 'circle':
        return [outline(o, b)]
    if o['kind'] == 'portal':
        return [outline(o, o['step'] * o['orders'], zbot=o['zbot'])]
    if o['kind'] == 'hdoor':
        return [outline(o, b, zbot=o['zbot'])]
    return [rect(o['u'] - o['w'] / 2 - b - 0.1, o['h0'] - 0.2, o['u'] + o['w'] / 2 + b + 0.1, o['h0'] + 0.02),
            outline(o, b, zbot=o['h0'] + 0.02)]


def span(poly, z):
    xs = []
    n = len(poly)
    for i in range(n):
        (u0, z0), (u1, z1) = poly[i], poly[(i + 1) % n]
        if (z0 <= z < z1) or (z1 <= z < z0):
            xs.append(u0 + (u1 - u0) * (z - z0) / (z1 - z0))
    if len(xs) < 2:
        return None
    return min(xs), max(xs)


def boards(role, F, region, t, ops, course=COURSE, lip=LIP):
    """A wall of lapped weatherboards over a convex region of the wall (u, z), t thick from its face back to the
    building's core: each course's foot stands `lip` proud of the course under it, and the courses stop at the
    openings' frames, so every window and door is a real hole through the wall."""
    obs = []
    for o in ops:
        for p in obstacles(o):
            obs.append((p, min(z for _, z in p), max(z for _, z in p)))
    zlo, zhi = min(z for _, z in region), max(z for _, z in region)
    cuts = {zlo, zhi}
    z = zlo
    while z < zhi - 1e-6:
        cuts.add(z)
        z += course
    cuts.update(z for _, z in region)
    for p, a, b in obs:
        cuts.update((a, b))
        if len(p) > 4:                                # a curved head: cut finer, so the boards follow the curve
            n = max(1, int(math.ceil((b - a) / 0.16)))
            cuts.update(a + (b - a) * k / n for k in range(1, n))
    kept = []
    for c in sorted(c for c in cuts if zlo - 1e-9 <= c <= zhi + 1e-9):
        if not kept or c - kept[-1] > 0.005:
            kept.append(c)
    if zhi - kept[-1] > 1e-9:
        kept[-1] = zhi
    cuts = kept
    bm = K.bm(role)
    back = -t - 0.04

    def piece(u0a, u1a, u0b, u1b, za, zb, fa, fb):
        front = [bm.verts.new(P(F, u, z, d)) for u, z, d in ((u0a, za, fa), (u1a, za, fa), (u1b, zb, fb), (u0b, zb, fb))]
        rear = [bm.verts.new(P(F, u, z, back)) for u, z in ((u0a, za), (u1a, za), (u1b, zb), (u0b, zb))]
        add_prism(bm, front, rear)

    for za, zb in zip(cuts, cuts[1:]):
        top = zlo + (math.floor((za - zlo) / course + 1e-6) + 1) * course
        fa, fb = lip * (top - za) / course, lip * (top - zb) / course
        ea, eb = za + 1e-5, zb - 1e-5
        ra, rb = span(region, ea), span(region, eb)
        if not ra or not rb:
            continue
        ivs = []
        for p, a, b in obs:
            if a <= za + 0.006 and b >= zb - 0.006:
                sa, sb = span(p, ea), span(p, eb)
                if sa is None and sb is None:
                    continue
                sa = sa or ((sb[0] + sb[1]) / 2,) * 2
                sb = sb or ((sa[0] + sa[1]) / 2,) * 2
                ivs.append([sa[0], sa[1], sb[0], sb[1]])
        ivs.sort(key=lambda v: v[0] + v[2])
        merged = []
        for v in ivs:
            if merged and (v[0] < merged[-1][1] or v[2] < merged[-1][3]):
                m = merged[-1]
                m[0], m[1], m[2], m[3] = min(m[0], v[0]), max(m[1], v[1]), min(m[2], v[2]), max(m[3], v[3])
            else:
                merged.append(v)
        la, lb = ra[0], rb[0]
        for v in merged + [None]:
            ea_, eb_ = (ra[1], rb[1]) if v is None else (min(v[0], ra[1]), min(v[2], rb[1]))
            ea_, eb_ = max(ea_, la), max(eb_, lb)
            if ea_ - la > 0.01 or eb_ - lb > 0.01:
                piece(la, ea_, lb, eb_, za, zb, fa, fb)
            if v is None:
                break
            la, lb = max(la, min(v[1], ra[1])), max(lb, min(v[3], rb[1]))


def ring(F, role, uc, zc, r0, r1, d0, d1, n=28):
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        R(F, role, d0, d1, [(uc + r1 * math.cos(a), zc + r1 * math.sin(a)), (uc + r1 * math.cos(b), zc + r1 * math.sin(b)),
                            (uc + r0 * math.cos(b), zc + r0 * math.sin(b)), (uc + r0 * math.cos(a), zc + r0 * math.sin(a))])


def spoke(F, role, uc, zc, ang, r0, r1, hw, d0, d1):
    ca, sa = math.cos(ang), math.sin(ang)
    R(F, role, d0, d1, [(uc + r0 * ca - hw * sa, zc + r0 * sa + hw * ca), (uc + r1 * ca - hw * sa, zc + r1 * sa + hw * ca),
                        (uc + r1 * ca + hw * sa, zc + r1 * sa - hw * ca), (uc + r0 * ca + hw * sa, zc + r0 * sa - hw * ca)])


def hood(F, role, uc, wi, wo, h1, shape, d0, d1):
    """A hood mould over an arch, with its label stops."""
    R(F, role, d0, d1, tidy(head_pts(uc, wo, h1, shape) + head_pts(uc, wi, h1, shape)[::-1]))
    for s in (-1, 1):
        u = uc + s * (wi + wo) / 4
        R(F, role, d0, d1 + 0.04, rect(u - (wo - wi) / 4 - 0.05, h1 - 0.32, u + (wo - wi) / 4 + 0.05, h1 + 0.02))


def tracery(F, role, bk, uc, wi, h0, h1, shape, lights):
    """Mullions dividing a window into lights, each light under its own little arch, an oculus in the head."""
    lw = wi / lights
    for k in range(1, lights):
        u = uc - wi / 2 + lw * k
        R(F, role, bk - 0.01, bk + 0.2, rect(u - 0.08, h0 - 0.02, u + 0.08, h1 + 0.02))
    if lights < 2 or shape == 'rect':
        return
    for k in range(lights):
        lc = uc - wi / 2 + lw * (k + 0.5)
        R(F, role, bk - 0.01, bk + 0.18, band(lc, lw + 0.04, lw - 0.18, h1 - 0.02, h1, shape))
    ai, al = apex_of(uc, wi, h1, shape), apex_of(uc, lw, h1, shape)
    rr = max(0.2, (ai - al) * 0.38)
    ring(F, role, uc, (ai + al) / 2, rr - 0.11, rr, bk - 0.01, bk + 0.18, 16)


def fill(F, t, o):
    """What stands in an opening, set back in the wall, and its frame round it."""
    kind, shape = o['kind'], o['shape']
    uc, w, h0, h1 = o['u'], o['w'], o['h0'], o['h1']
    tr, gl = o.get('trim', 'pmTrim'), o.get('glass', 'pmGlass')
    b, pr = o['b'], o['proud']
    bk, back = -t, -t - 0.03
    if shape == 'circle':
        r, zc = w / 2, (h0 + h1) / 2
        ring(F, tr, uc, zc, r + 0.01, r + b, back, pr, 36)
        ring(F, tr, uc, zc, r + b - 0.03, r + b + 0.16, -0.05, pr - 0.03, 36)
        ring(F, tr, uc, zc, r - 0.14, r + 0.02, bk - 0.02, -0.5 * t, 36)
        R(F, gl, bk - 0.03, bk + 0.03, outline(o, 0.03))
        nsp = o.get('spokes', 4)
        ring(F, tr, uc, zc, r * 0.24, r * 0.36, bk - 0.01, bk + 0.18, 18)
        for k in range(nsp):
            spoke(F, tr, uc, zc, 2 * math.pi * k / nsp + math.pi / 4, r * 0.34, r - 0.1, 0.07 if r < 1.2 else 0.1, bk - 0.01, bk + 0.17)
        if nsp >= 8:
            for k in range(nsp):
                ang = 2 * math.pi * (k + 0.5) / nsp + math.pi / 4
                ring(F, tr, uc + r * 0.7 * math.cos(ang), zc + r * 0.7 * math.sin(ang), r * 0.08, r * 0.14, bk - 0.01, bk + 0.15, 12)
            ring(F, tr, uc, zc, r * 0.52, r * 0.58, bk - 0.01, bk + 0.16, 36)
        return
    if kind == 'hdoor':
        house_door(F, t, o)
        return
    R(F, tr, back, pr, band(uc, w + 2 * b, w + 0.02, h0, h1, shape, b if shape == 'rect' else 0.0, 0.01 if shape == 'rect' else 0.0))
    R(F, tr, back, pr + (0.12 if kind != 'fdoor' else 0.05), rect(uc - w / 2 - b - 0.1, h0 - 0.2, uc + w / 2 + b + 0.1, h0 + 0.02))
    if kind == 'gothic':
        oi = o.get('order', 0.16)
        wi = w - 2 * oi
        R(F, tr, bk - 0.02, -0.55 * t, band(uc, w + 0.04, wi, h0, h1, shape))
        R(F, gl, bk - 0.03, bk + 0.03, outline(o, 0.03))
        tracery(F, tr, bk, uc, wi, h0, h1, shape, o.get('lights', 2))
        if o.get('hood'):
            hood(F, tr, uc, w + 2 * b - 0.04, w + 2 * b + 0.36, h1, shape, -0.05, pr + 0.1)
    elif kind == 'louvre':
        R(F, 'pmDark', bk - 0.03, bk + 0.03, outline(o, 0.03))
        x, y = at(F, uc)
        z, top = h0 + 0.1, h1 - 0.05
        while z + 0.26 < top:
            K.side_prism('pmLouvre', x, y, F[2], F[3], w + 0.06, [(bk + 0.06, z + 0.26), (-0.14, z), (-0.14, z - 0.07), (bk + 0.06, z + 0.19)])
            z += 0.33
        if shape != 'rect':
            R(F, tr, bk - 0.02, bk + 0.1, tidy(head_pts(uc, w + 0.04, h1, shape)))
            ap = apex_of(uc, w, h1, shape)
            rr = min(0.3, (ap - h1) * 0.32)
            ring(F, tr, uc, h1 + (ap - h1) * 0.42, rr - 0.08, rr, bk + 0.08, bk + 0.2, 12)
        if o.get('hood'):
            hood(F, tr, uc, w + 2 * b - 0.04, w + 2 * b + 0.3, h1, shape, -0.05, pr + 0.1)
    else:                                             # sash windows, attic windows, a balcony's glazed door
        R(F, gl, bk - 0.03, bk + 0.03, outline(o, 0.03))
        bar = o.get('bar', 'pmTrim')
        R(F, bar, bk - 0.01, bk + 0.08, rect(uc - 0.045, h0 - 0.01, uc + 0.045, h1 + 0.02))
        rows = (0.5,) if kind == 'attic' else (0.27, 0.5, 0.75)
        for f in rows:
            zz = h0 + (h1 - h0) * f
            hh = 0.06 if f == 0.5 else 0.04
            R(F, bar, bk - 0.01, bk + 0.08, rect(uc - w / 2 - 0.02, zz - hh, uc + w / 2 + 0.02, zz + hh))
        if o.get('shut'):
            sw = w / 2 + 0.03
            for s in (-1, 1):
                ua = uc + s * (w / 2 + b + 0.01)
                u0, u1 = sorted((ua, ua + s * sw))
                ztop = h1 + b * 0.6
                R(F, o['shut'], 0.03, 0.13, rect(u0, h0 - 0.02, u1, ztop))
                for zz in (h0 + 0.08, (h0 + ztop) / 2, ztop - 0.08):
                    R(F, o['shut'], 0.05, 0.17, rect(u0 + 0.02, zz - 0.05, u1 - 0.02, zz + 0.05))
                for uu in (u0 + 0.05, u1 - 0.05):
                    R(F, o['shut'], 0.05, 0.16, rect(uu - 0.04, h0, uu + 0.04, ztop - 0.02))
        if o.get('cornice'):
            hw = w / 2 + b + 0.14
            top = h1 + b
            R(F, tr, -0.05, pr + 0.12, rect(uc - hw + 0.06, top - 0.02, uc + hw - 0.06, top + 0.12))
            R(F, tr, -0.05, pr + 0.24, rect(uc - hw, top + 0.12, uc + hw, top + 0.26))


def house_door(F, t, o):
    """A house's front door: panelled leaves set back in a frame between pilasters, the fanlight over it with
    its bars, a cornice or a little pediment over all."""
    uc, w, h0, h1, b, pr = o['u'], o['w'], o['h0'], o['h1'], o['b'], o['proud']
    tr, dm, zbot = o.get('trim', 'pmTrim'), o.get('door', 'pmShutter'), o['zbot']
    bk, back = -t, -t - 0.03
    R(F, tr, back, pr, band(uc, w + 2 * b, w + 0.02, zbot, h1, 'rect', b, 0.01))
    R(F, tr, back, 0.02, rect(uc - w / 2 - 0.02, zbot, uc + w / 2 + 0.02, h0))
    dz = h1 - 0.5
    R(F, dm, bk - 0.03, bk + 0.06, rect(uc - w / 2 - 0.02, h0 - 0.02, uc + w / 2 + 0.02, dz))
    for s in (-1, 1):
        u0, u1 = sorted((uc + s * 0.07, uc + s * (w / 2 - 0.1)))
        R(F, dm, bk, bk + 0.12, rect(u0, h0 + 0.15, u1, h0 + 0.42 * (dz - h0)))
        R(F, dm, bk, bk + 0.12, rect(u0, h0 + 0.52 * (dz - h0), u1, dz - 0.15))
    R(F, tr, bk - 0.03, bk + 0.12, rect(uc - w / 2 - 0.02, dz - 0.02, uc + w / 2 + 0.02, dz + 0.08))
    R(F, 'pmGlass', bk - 0.03, bk + 0.03, rect(uc - w / 2 - 0.02, dz + 0.06, uc + w / 2 + 0.02, h1 + 0.02))
    for k in (1, 2):
        u = uc - w / 2 + w * k / 3
        R(F, tr, bk - 0.01, bk + 0.08, rect(u - 0.035, dz + 0.06, u + 0.035, h1 + 0.02))
    top = h1 + b
    for s in (-1, 1):
        u = uc + s * (w / 2 + b - 0.06)
        R(F, tr, -0.05, pr + 0.08, rect(u - 0.13, zbot, u + 0.13, top))
    hw = w / 2 + b + 0.22
    R(F, tr, -0.05, pr + 0.2, rect(uc - hw + 0.08, top, uc + hw - 0.08, top + 0.16))
    R(F, tr, -0.05, pr + 0.32, rect(uc - hw, top + 0.16, uc + hw, top + 0.32))
    if o.get('pediment'):
        R(F, tr, -0.05, pr + 0.26, [(uc - hw, top + 0.32), (uc + hw, top + 0.32), (uc, top + 0.32 + hw * 0.42)])


def portal(F, t, o):
    """A doorway set deep in the wall in its stepped orders of pointed arches, each with its capitals and bases,
    the panelled doors under a lintel and tympanum, a hood mould and a gable over all with a cross."""
    uc, w, h0, h1, shape = o['u'], o['w'], o['h0'], o['h1'], o['shape']
    n, st, pr, zbot = o['orders'], o['step'], o['proud'], o['zbot']
    tr = o.get('trim', 'pmTrim')
    bk, back = -t, -t - 0.03
    a, b = uc - w / 2, uc + w / 2
    R(F, 'pmBase', back, 0.02, rect(a - 0.02, zbot, b + 0.02, h0))
    R(F, 'pmDoor', bk - 0.03, bk + 0.06, rect(a - 0.02, h0 - 0.02, b + 0.02, h1))
    for s in (-1, 1):
        u0, u1 = sorted((uc + s * 0.12, uc + s * (w / 2 - 0.14)))
        R(F, 'pmDoor', bk, bk + 0.13, rect(u0, h0 + 0.25, u1, h0 + 0.45 * (h1 - h0)))
        R(F, 'pmDoor', bk, bk + 0.13, rect(u0, h0 + 0.55 * (h1 - h0), u1, h1 - 0.2))
    R(F, tr, bk - 0.03, bk + 0.2, rect(a - 0.02, h1 - 0.02, b + 0.02, h1 + 0.3))
    R(F, tr, bk - 0.03, bk + 0.08, tidy(head_pts(uc, w + 0.04, h1, shape)))
    ap = apex_of(uc, w, h1, shape)
    ring(F, tr, uc, h1 + (ap - h1) * 0.45, 0.22, 0.34 if w > 2.0 else 0.28, bk + 0.05, bk + 0.22, 14)
    for k in range(1, n + 1):
        wi, wo = w + 2 * st * (k - 1) + (0.02 if k == 1 else 0.0), w + 2 * st * k
        d1 = bk + (pr - bk) * k / n
        R(F, tr, back, d1, band(uc, wo, wi, zbot, h1, shape))
        for s in (-1, 1):
            u = uc + s * (w / 2 + st * (k - 0.5))
            R(F, tr, back, d1 + 0.08, rect(u - st / 2 - 0.04, h1 - 0.38, u + st / 2 + 0.04, h1 + 0.02))
            R(F, tr, back, d1 + 0.06, rect(u - st / 2 - 0.03, zbot, u + st / 2 + 0.03, h0 + 0.4))
    wo = w + 2 * st * n
    hood(F, tr, uc, wo - 0.04, wo + 0.4, h1, shape, -0.05, pr + 0.12)
    gable = o.get('gable', 0.0)
    if gable:
        base = apex_of(uc, wo + 0.4, h1, shape) - 0.7
        hw = wo / 2 + 0.3
        R(F, tr, -0.05, pr + 0.04, [(uc - hw, base), (uc + hw, base), (uc, base + gable)])
        R(F, tr, -0.05, pr + 0.18, [(uc - hw - 0.2, base - 0.1), (uc, base + gable + 0.28), (uc + hw + 0.2, base - 0.1), (uc + hw - 0.22, base - 0.1),
                                    (uc, base + gable - 0.2), (uc - hw + 0.22, base - 0.1)])
        if gable >= 1.8:
            ring(F, tr, uc, base + gable * 0.5, 0.2, 0.3, -0.05, pr + 0.08, 14)
        px, py = at(F, uc, pr * 0.5)
        if o.get('finial') == 'cross':
            cross(px, py, base + gable + 0.2, 1.3)
        elif o.get('finial') == 'blob':
            K.blob(tr, px, py, base + gable + 0.45, 0.28, 1.4)


def face(role, F, region, t, ops, course=COURSE, lip=LIP):
    boards(role, F, region, t, ops, course, lip)
    for o in ops:
        if o['kind'] == 'portal':
            portal(F, t, o)
        else:
            fill(F, t, o)


def faces_of(x0, y0, x1, y1):
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    return {'S': ((xc, y0, 0.0, -1.0), x1 - x0), 'N': ((xc, y1, 0.0, 1.0), x1 - x0),
            'W': ((x0, yc, -1.0, 0.0), y1 - y0), 'E': ((x1, yc, 1.0, 0.0), y1 - y0)}


def corner_posts(role, x0, y0, x1, y1, z0, z1, out=0.16, inn=0.56):
    """Corner boards (or clasping pilasters) at a block's four corners, covering the courses' ends."""
    for cx, sx in ((x0, -1), (x1, 1)):
        for cy, sy in ((y0, -1), (y1, 1)):
            K.box(role, cx + sx * out, cy + sy * out, cx - sx * inn, cy - sy * inn, z0, z1)


def ring_band(role, x0, y0, x1, y1, z0, z1, out):
    """A moulding round a block: from a hair inside its boards out to `out` beyond its face."""
    K.band(role, [(x0 + 0.12, y0 + 0.12), (x1 - 0.12, y0 + 0.12), (x1 - 0.12, y1 - 0.12), (x0 + 0.12, y1 - 0.12)], z0, z1, out + 0.12)


# ------------------------------------------------------------------ roofs in courses
def kloft(role, rings):
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(rings[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def beam(role, a, b, w, h):
    """A bar w wide and h high from a to b (plan metres and height), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    v = B - A
    side = v.cross(Vector((0, 0, 1)))
    if side.length < 1e-9:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(v).normalized()
    sw, sh = side * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(A + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)],
              [bm.verts.new(B + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)])


def slope_pts(a0, z0, a1, z1, n, lip):
    pts = [(a0, z0)]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        pts.append((a0 + (a1 - a0) * t0, z0 + (z1 - z0) * t0 + lip))
        pts.append((a0 + (a1 - a0) * t1, z0 + (z1 - z0) * t1))
    return pts


def gable_roof(role, along, a0, a1, p0, p1, zw, pitch, ov=0.55, ovg=0.45, th=0.24, course=0.8, lip=0.1, ridge='ridge', barge=None):
    """A pitched roof of courses (slates, shingles) over a block whose walls stop at zw, its ridge along x or y:
    a0..a1 along the ridge, p0..p1 across it; the ridge capped, barge boards under its gable ends. Returns the
    underside's height at the ridge."""
    tp = math.tan(math.radians(pitch))
    mid, half = (p0 + p1) / 2, (p1 - p0) / 2
    zu = zw - 0.05
    ze, zr = zu - ov * tp, zu + half * tp
    n = max(2, round((half + ov) / math.cos(math.radians(pitch)) / course))
    shell = coursed_profile(p0 - ov, p1 + ov, ze + th, mid, zr + th, n, lip) + [(p1 + ov, ze), (mid, zr), (p0 - ov, ze)]
    prism = K.prism_x if along == 'x' else K.prism_y
    prism(role, a0 - ovg, a1 + ovg, shell)
    zt = zr + th
    prism(ridge, a0 - ovg - 0.06, a1 + ovg + 0.06, [(mid - 0.26, zt - 0.1), (mid + 0.26, zt - 0.1), (mid + 0.15, zt + 0.2), (mid - 0.15, zt + 0.2)])
    if barge:
        prof = [(p0 - ov, ze + 0.02), (mid, zr + 0.02), (p1 + ov, ze + 0.02), (p1 + ov, ze - 0.32), (mid, zr - 0.38), (p0 - ov, ze - 0.32)]
        for e in (a0 - ovg, a1 + ovg):
            prism(barge, e - 0.12, e + 0.12, prof)
    return zr


def coursed_spire(role, cx, cy, z0, apo, h, n, sides=8, lip=0.12, flare=1.15, rolls='ridge', rot=0.0):
    """A pointed roof on a polygon, laid in courses of slates each standing proud of the one above, its eaves
    flared out, lead rolls up its hips. Returns its tip."""
    def ringp(rad, z):
        return [(cx + rad * math.cos(rot + 2 * math.pi * k / sides), cy + rad * math.sin(rot + 2 * math.pi * k / sides), z) for k in range(sides)]
    rad0 = apo / math.cos(math.pi / sides)
    zs = [z0 + h * (k / n) ** flare for k in range(n + 1)]
    rs = [max(0.05, rad0 * (1 - k / n)) for k in range(n + 1)]
    for k in range(n):
        kloft(role, [ringp(rs[k], zs[k] - 0.04), ringp(rs[k], zs[k] + lip), ringp(rs[k + 1], zs[k + 1])])
    if rolls:
        for j in range(sides):
            a = rot + 2 * math.pi * j / sides
            pts = [(cx + (rs[k] + 0.05) * math.cos(a), cy + (rs[k] + 0.05) * math.sin(a), zs[k] + lip + 0.04) for k in range(n)]
            for p, q in zip(pts, pts[1:]):
                beam(rolls, p, q, 0.18, 0.15)
    return z0 + h


def cross(x, y, z, h, role='pmIron'):
    """A cross on a ball."""
    lathe(f'crossBall{len(CROSSES)}', M[role], [(0.0, 0.0), (0.3 * S, 0.12 * S), (0.34 * S, 0.34 * S), (0.2 * S, 0.6 * S), (0.0, 0.66 * S)],
          PL.p(x, y, z - 0.15), segs=12, smooth=True)
    K.box(role, x - 0.07, y - 0.07, x + 0.07, y + 0.07, z + 0.3, z + 0.3 + h)
    K.box(role, x - h * 0.3, y - 0.07, x + h * 0.3, y + 0.07, z + 0.3 + h * 0.62, z + 0.3 + h * 0.74)
    K.box(role, x - 0.07, y - h * 0.3, x + 0.07, y + h * 0.3, z + 0.3 + h * 0.62, z + 0.3 + h * 0.74)
    CROSSES.append((x, y))


CROSSES = []


# ------------------------------------------------------------------ the cathedral: the plan
Z = lambda h: Z0 + h                                 # a height above the ground
AX, NX = 11.5, 6.0                                    # the aisles' and the nave's half widths
Y0, Y1 = 3.0, 52.0                                    # the nave from behind the front to the apse
ZA, ZL, ZC, ZR = Z(9.0), Z(12.0), Z(16.8), Z(23.4)   # aisle eaves, the lean-to's top, clerestory eaves, the nave roof's ridge (underside)
FX, FY, FZ, FG = 5.5, -0.5, Z(18.0), Z(25.4)          # the west front: half width, face, the gable's foot and apex
TW, TY0, TY1 = 3.3, -2.8, 3.8                         # the towers: half width, front and back
ZS1, ZS2, ZS3, ZB = Z(9.4), Z(19.0), Z(26.0), Z(32.6) # the towers' stages and their top
T = 0.45                                              # the boards' depth from face to core
ZG = Z0 - 0.4                                         # the walls' foot, under the ground
BAYS = [3.8 + 2.7 + 5.4 * k for k in range(9)]        # the bays' middles down the nave
PIERS = [3.8 + 5.4 * k for k in range(1, 9)]


def side_wall_trim(F, u0, u1, zbase, ztop, piers, brackets=True):
    """Down a long side wall: its stone plinth (when it reaches the ground), pilasters between the bays, the eaves
    cornice in three steps and the brackets under it."""
    if zbase < Z0:
        R(F, 'pmBase', -0.05, 0.28, rect(u0, ZG, u1, Z(0.9)))
        R(F, 'pmTrim', -0.05, 0.2, rect(u0, Z(0.9), u1, Z(1.05)))
        zp = Z(1.05)
    else:
        zp = zbase
    for u in piers:
        R(F, 'pmTrim', -0.05, 0.24, rect(u - 0.36, zp, u + 0.36, ztop - 0.78))
        R(F, 'pmTrim', -0.05, 0.32, rect(u - 0.46, ztop - 1.12, u + 0.46, ztop - 0.78))
        R(F, 'pmTrim', -0.05, 0.3, rect(u - 0.46, zp, u + 0.46, zp + 0.4))
    R(F, 'pmTrim', -0.05, 0.2, rect(u0, ztop - 0.78, u1, ztop - 0.5))
    R(F, 'pmTrim', -0.05, 0.36, rect(u0, ztop - 0.5, u1, ztop - 0.22))
    R(F, 'pmTrim', -0.05, 0.52, rect(u0, ztop - 0.22, u1, ztop + 0.08))
    if brackets:
        k = 0
        u = u0 + 0.7
        while u < u1 - 0.5:
            if all(abs(u - p) > 0.75 for p in piers):
                x, y = at(F, u)
                K.side_prism('pmTrim', x, y, F[2], F[3], 0.2, [(-0.05, ztop - 1.15), (0.12, ztop - 1.15), (0.46, ztop - 0.8), (0.46, ztop - 0.75), (-0.05, ztop - 0.75)])
            u += 1.35
            k += 1


# the aisles: the boarded west (camera) side with its windows, the core
yc = (3.7 + Y1) / 2
F_AISLE = (-AX, yc, -1.0, 0.0)
au0, au1 = yc - Y1, yc - 3.7
aisle_ops = [op(yc - y, 1.8, Z(2.2), Z(5.7), 'pointed', 'gothic', b=0.24, proud=0.17, lights=2, hood=True) for y in BAYS]
face('pmBoard', F_AISLE, rect(au0, ZG, au1, ZA), T, aisle_ops)
side_wall_trim(F_AISLE, au0, au1, ZG, ZA, [yc - y for y in PIERS])
K.box('pmBoard', -AX + T, Y0, AX - 0.003, Y1 - 0.003, ZG, ZA - 0.03)
K.box('pmTrim', -AX - 0.2, Y1 - 0.6, -AX + 0.6, Y1 + 0.2, ZG + 0.02, ZA - 0.5)
K.box('pmBase', -AX - 0.3, Y1 - 0.7, -AX + 0.7, Y1 + 0.3, ZG + 0.01, Z(0.9))

# the lean-to roofs over the aisles
tl = (ZL - (ZA - 0.05)) / (AX - NX)
for sx in (-1, 1):
    za = ZA - 0.05 - 0.95 * tl
    prof = slope_pts(sx * (AX + 0.95), za + 0.26, sx * (NX - 0.3), ZL + 0.3 * tl + 0.26, 8, 0.1) + [(sx * (NX - 0.3), ZL + 0.3 * tl), (sx * (AX + 0.95), za)]
    K.prism_y('cRoofY', TY1 - 0.05, Y1 + 0.45, prof)

# the clerestory, its round windows, the nave roof
yc2 = (3.5 + Y1) / 2
F_CLER = (-NX, yc2, -1.0, 0.0)
cu0, cu1 = yc2 - Y1, yc2 - 3.5
face('pmBoard', F_CLER, rect(cu0, ZL - 1.2, cu1, ZC), T, [circle_op(yc2 - y, 1.7, Z(14.0), b=0.3, proud=0.17, spokes=4) for y in BAYS])
side_wall_trim(F_CLER, cu0, cu1, ZL + 0.25, ZC, [yc2 - y for y in PIERS])
K.box('pmBoard', -NX + T, Y0, NX - 0.003, Y1 - 0.003, ZA - 1.0, ZC - 0.03)
K.box('pmTrim', -NX - 0.2, Y1 - 0.6, -NX + 0.6, Y1 + 0.2, ZL, ZC - 0.5)
K.prism_y('pmBoard', Y0, Y1 - 0.003, [(-NX + T, ZC - 0.04), (NX - 0.003, ZC - 0.04), (0.0, ZR - 0.06)])
gable_roof('cRoofY', 'y', 2.9, Y1 + 0.25, -NX, NX, ZC, math.degrees(math.atan((ZR - ZC + 0.05) / NX)), ov=0.95, ovg=0.45, th=0.3, course=0.85)

# the apse: five boarded faces of a half decagon, its roof in courses
APSE = [(NX * math.cos(math.pi * k / 5), Y1 + NX * math.sin(math.pi * k / 5)) for k in range(6)]
ZAP = Z(14.2)
for k in range(5):
    (ax_, ay_), (bx_, by_) = APSE[k], APSE[k + 1]
    L = math.hypot(bx_ - ax_, by_ - ay_)
    nx_, ny_ = math.cos(math.pi * (k + 0.5) / 5), math.sin(math.pi * (k + 0.5) / 5)
    mx_, my_ = (ax_ + bx_) / 2, (ay_ + by_) / 2
    face('pmBoard', (mx_, my_, nx_, ny_), rect(-L / 2, ZG, L / 2, ZAP), T, [op(0.0, 1.3, Z(3.0), Z(8.6), 'pointed', 'gothic', b=0.22, lights=1, hood=True)])
    R((mx_, my_, nx_, ny_), 'pmBase', -0.05, 0.28, rect(-L / 2, ZG, L / 2, Z(0.9)))
    R((mx_, my_, nx_, ny_), 'pmTrim', -0.05, 0.4, rect(-L / 2 - 0.1, ZAP - 0.5, L / 2 + 0.1, ZAP + 0.05))
K.solid('pmBoard', offset_outline(APSE + [(-NX, Y1 - 1.0), (NX, Y1 - 1.0)], -T), ZG, ZAP - 0.03)
for (px_, py_) in APSE[1:-1]:
    K.box('pmTrim', px_ - 0.32, py_ - 0.32, px_ + 0.32, py_ + 0.32, ZG + 0.02, ZAP - 0.45)
ta = (ZR - ZC + 0.05) / NX
RA = NX + 0.8
nap = 9
for k in range(nap):
    r0, r1 = RA * (1 - k / nap), RA * (1 - (k + 1) / nap)
    z0_, z1_ = ZAP - 0.05 - 0.8 * ta + (RA - r0) * ta + 0.26, ZAP - 0.05 - 0.8 * ta + (RA - r1) * ta + 0.26

    def half_ring(r, z):
        return [(r * math.cos(math.pi * j / 5), Y1 + r * math.sin(math.pi * j / 5), z) for j in range(6)] + [(-r * 0.85, Y1 - 0.5, z), (r * 0.85, Y1 - 0.5, z)]
    kloft('cSpire', [half_ring(r0, z0_ - 0.26), half_ring(r0, z0_ + 0.1), half_ring(max(r1, 0.05), z1_)])
for j in range(1, 5):
    a = math.pi * j / 5
    beam('ridge', (RA * math.cos(a), Y1 + RA * math.sin(a), ZAP - 0.05 - 0.8 * ta + 0.42), (0.2 * math.cos(a), Y1 + 0.2 * math.sin(a), ZAP - 0.05 - 0.8 * ta + (RA - 0.2) * ta + 0.38), 0.2, 0.16)

# ------------------------------------------------------------------ the west front between the towers
F_FRONT = (0.0, FY, 0.0, -1.0)
front_ops = [
    op(0.0, 2.8, Z(0.45), Z(3.2), 'pointed', 'portal', orders=3, step=0.42, zbot=ZG, gable=1.4, proud=0.22, finial='blob'),
    op(-2.0, 0.9, Z(9.9), Z(12.3), 'pointed', 'gothic', b=0.2, lights=1, hood=True),
    op(0.0, 1.1, Z(9.9), Z(12.9), 'pointed', 'gothic', b=0.2, lights=1, hood=True),
    op(2.0, 0.9, Z(9.9), Z(12.3), 'pointed', 'gothic', b=0.2, lights=1, hood=True),
    circle_op(0.0, 4.2, Z(17.5), b=0.36, proud=0.2, spokes=12),
]
face('pmBoard', F_FRONT, [(-FX + 0.05, ZG), (FX - 0.05, ZG), (FX - 0.05, FZ), (0.0, FG), (-FX + 0.05, FZ)], T, front_ops)
for u0, u1 in ((-FX + 0.05, -3.0), (3.0, FX - 0.05)):
    R(F_FRONT, 'pmBase', -0.05, 0.28, rect(u0, ZG, u1, Z(0.9)))
    R(F_FRONT, 'pmTrim', -0.05, 0.2, rect(u0, Z(0.9), u1, Z(1.05)))
R(F_FRONT, 'pmTrim', -0.05, 0.28, rect(-FX + 0.05, ZS1 - 0.2, FX - 0.05, ZS1 + 0.12))
R(F_FRONT, 'pmTrim', -0.05, 0.4, rect(-FX + 0.05, ZS1 + 0.12, FX - 0.05, ZS1 + 0.3))
K.box('pmBoard', -FX, FY + T, FX, Y0 + 0.2, ZG, FZ - 0.03)
K.prism_y('pmBoard', FY + T, Y0 + 0.2, [(-FX, FZ - 0.04), (FX, FZ - 0.04), (0.0, FG - 0.06)])
# the screen gable's coping up both rakes, its cross
slope = (FG - FZ) / FX
for sx in (-1, 1):
    beam('pmTrim', (sx * (FX + 0.05), (FY + Y0) / 2, FZ - 0.05 * slope + 0.08), (-sx * 0.2, (FY + Y0) / 2, FG - 0.2 * slope + 0.08), Y0 - FY + 0.7, 0.62)
K.box('pmTrim', -0.4, FY - 0.25, 0.4, FY + 0.9, FG + 0.1, FG + 0.75)
cross(0.0, FY + 0.32, FG + 0.85, 2.2)


def steps(F, uc, width, n, rise, tread, out0, role='pmBase'):
    """Steps up to a door from the ground, each a block of its own."""
    for k in range(n):
        R(F, role, -0.05, out0 + tread * (n - k), rect(uc - width / 2, Z0 - 0.12 if k == 0 else Z0 + k * rise, uc + width / 2, Z0 + (k + 1) * rise))


steps(F_FRONT, 0.0, 7.2, 3, 0.15, 0.45, 0.3)

# ------------------------------------------------------------------ the towers
for sx in (-1, 1):
    cx, cy = sx * (FX + TW), (TY0 + TY1) / 2
    x0, x1, y0, y1 = cx - TW, cx + TW, TY0, TY1
    fs = faces_of(x0, y0, x1, y1)
    F_S, F_W = fs['S'][0], fs['W'][0]
    belfry = [op(u, 1.45, Z(27.0), Z(30.2), 'pointed', 'louvre', b=0.2, hood=True) for u in (-1.25, 1.25)]
    s_ops = [op(0.0, 1.6, Z(0.45), Z(2.9), 'pointed', 'portal', orders=1, step=0.4, zbot=ZG, gable=0.9, proud=0.2),
             op(0.0, 0.8, Z(6.2), Z(7.8), 'pointed', 'gothic', b=0.2, lights=1, hood=True),
             op(0.0, 1.6, Z(11.0), Z(15.6), 'pointed', 'gothic', b=0.24, lights=2, hood=True),
             circle_op(0.0, 1.7, Z(22.4), b=0.3, spokes=4)] + belfry
    face('pmBoard', F_S, rect(-TW, ZG, TW, ZB), T, s_ops)
    w_ops = belfry if sx > 0 else [op(0.0, 0.8, Z(4.6), Z(6.8), 'pointed', 'gothic', b=0.2, lights=1, hood=True),
                                   op(0.0, 1.6, Z(11.0), Z(15.6), 'pointed', 'gothic', b=0.24, lights=2, hood=True),
                                   circle_op(0.0, 1.7, Z(22.4), b=0.3, spokes=4)] + belfry
    face('pmBoard', F_W, rect(-TW, ZG, TW, ZB), T, w_ops)
    K.box('pmBoard', x0 + T, y0 + T, x1 - 0.003, y1 - 0.003, ZG, ZB - 0.03)
    corner_posts('pmTrim', x0, y0, x1, y1, ZG + 0.02, ZB - 0.7, out=0.25, inn=0.6)
    for u0, u1 in ((-TW, -1.32), (1.32, TW)):
        R(F_S, 'pmBase', -0.05, 0.34, rect(u0, ZG, u1, Z(0.9)))
    R(F_W, 'pmBase', -0.05, 0.34, rect(-TW, ZG, TW, Z(0.9)))
    steps(F_S, 0.0, 3.0, 3, 0.15, 0.35, 0.3)
    for z in (ZS1, ZS2, ZS3):
        ring_band('pmTrim', x0, y0, x1, y1, z - 0.2, z + 0.12, 0.38)
        ring_band('pmTrim', x0, y0, x1, y1, z + 0.12, z + 0.3, 0.24)
    ring_band('pmTrim', x0, y0, x1, y1, ZB - 0.72, ZB - 0.45, 0.32)
    ring_band('pmTrim', x0, y0, x1, y1, ZB - 0.45, ZB - 0.2, 0.52)
    ring_band('pmTrim', x0, y0, x1, y1, ZB - 0.2, ZB, 0.72)
    # the corner pinnacles, the spire in coursed slate, its lucarnes and cross
    for px in (x0 + 0.5, x1 - 0.5):
        for py in (y0 + 0.5, y1 - 0.5):
            K.pinnacle(px, py, ZB, 4.6, 1.0, shaft='pmTrim', top='cSpire', crockets='pmTrim')
    tip = coursed_spire('cSpire', cx, cy, ZB - 0.02, 2.8, 15.0, 18, sides=8, lip=0.12, flare=1.15, rolls='ridge', rot=-math.pi / 8)
    cross(cx, cy, tip - 0.25, 2.2)
    DL = 2.95
    for nx_, ny_ in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
        Fl = (cx + nx_ * DL, cy + ny_ * DL, nx_, ny_)
        face('pmBoard', Fl, [(-0.65, ZB - 0.1), (0.65, ZB - 0.1), (0.65, ZB + 2.35), (0.0, ZB + 3.17), (-0.65, ZB + 2.35)], 0.3,
             [op(0.0, 0.62, ZB + 0.55, ZB + 1.65, 'pointed', 'louvre', b=0.12, proud=0.14)], course=0.42, lip=0.08)
        K.solid('pmBoard', [at(Fl, -0.62, -0.3), at(Fl, 0.62, -0.3), at(Fl, 0.62, -DL), at(Fl, -0.62, -DL)], ZB - 0.1, ZB + 2.32)
        R(Fl, 'pmBoard', -DL, -0.3, [(-0.62, ZB + 2.3), (0.62, ZB + 2.3), (0.0, ZB + 3.08)])
        R(Fl, 'pmTrim', -0.45, 0.14, rect(-0.78, ZB - 0.1, -0.58, ZB + 2.35))
        R(Fl, 'pmTrim', -0.45, 0.14, rect(0.58, ZB - 0.1, 0.78, ZB + 2.35))
        zu, tp, th = ZB + 2.3, 0.8 / 0.65, 0.14
        ze, zr = zu - 0.25 * tp, zu + 0.65 * tp
        R(Fl, 'cSpire', -DL + 0.5, 0.32, coursed_profile(-0.9, 0.9, ze + th, 0.0, zr + th, 3, 0.07) + [(0.9, ze), (0.0, zr), (-0.9, ze)])
        R(Fl, 'ridge', -DL + 0.5, 0.36, [(-0.1, zr + th - 0.05), (0.1, zr + th - 0.05), (0.06, zr + th + 0.1), (-0.06, zr + th + 0.1)])
        R(Fl, 'pmTrim', 0.18, 0.34, [(-0.9, ze + 0.02), (0.0, zr + 0.02), (0.9, ze + 0.02), (0.9, ze - 0.2), (0.0, zr - 0.24), (-0.9, ze - 0.2)])

# ------------------------------------------------------------------ the wooden houses round it
SHT = 3.3                                             # a storey


def win(u, z0, h, w=0.9, **k):
    return op(u, w, z0, z0 + h, 'rect', 'sash', b=0.13, proud=0.14, shut='pmShutter', cornice=True, bar='pmTrim', **k)


def stoop(F, uc, ztop, width=1.8, tread=0.3, out0=0.12, rail='pmTrim'):
    """A brick stoop up to a front door, its white railings either side."""
    n = max(2, round((ztop - Z0) / 0.21))
    rise = (ztop - Z0) / n
    steps(F, uc, width, n, rise, tread, out0, role='pmBrick')
    dfar = out0 + tread * n
    for s in (-1, 1):
        u = uc + s * (width / 2 - 0.07)
        for d, z in ((dfar - 0.1, Z0 + rise), (out0 + 0.08, ztop)):
            px, py = at(F, u, d)
            K.box(rail, px - 0.07, py - 0.07, px + 0.07, py + 0.07, z - 0.05, z + 1.05)
        a, b = at(F, u, dfar - 0.1), at(F, u, out0 + 0.08)
        beam(rail, (a[0], a[1], Z0 + rise + 0.95), (b[0], b[1], ztop + 0.95), 0.08, 0.08)
        for k in range(1, n):
            d = dfar - 0.1 - (dfar - out0 - 0.18) * k / n
            px, py = at(F, u, d)
            z = Z0 + rise * (1 + k)
            K.box(rail, px - 0.03, py - 0.03, px + 0.03, py + 0.03, z - 0.02, z + 0.9)


def dormer(Fd, zf, roof, wd=1.7, hf=1.85, depth=3.2):
    """A dormer on a roof's slope: its boarded front with a sash window set back in it, corner boards, its own
    little roof in courses with barge boards; Fd its front's frame, zf the roof's top where it stands."""
    t, hw = 0.25, wd / 2
    zt = zf + hf
    tp, ov, th = 1.0, 0.25, 0.16
    zr = zt - 0.05 + hw * tp
    face('pmHouse', Fd, [(-hw, zf - 0.7), (hw, zf - 0.7), (hw, zt), (0.0, zr + 0.06), (-hw, zt)], t,
         [op(0.0, 0.75, zf + 0.35, zf + 1.42, 'rect', 'sash', b=0.12, proud=0.13, bar='pmTrim')], course=0.45, lip=0.08)
    K.solid('pmHouse', [at(Fd, -hw + 0.02, -t), at(Fd, hw - 0.02, -t), at(Fd, hw - 0.02, -depth), at(Fd, -hw + 0.02, -depth)], zf - 0.7, zt - 0.03)
    R(Fd, 'pmHouse', -depth, -t, [(-hw + 0.02, zt - 0.04), (hw - 0.02, zt - 0.04), (0.0, zr - 0.05)])
    for s in (-1, 1):
        R(Fd, 'pmTrim', -t - 0.12, 0.13, rect(s * hw - 0.12, zf - 0.4, s * hw + 0.1, zt))
    ze = zt - 0.05 - ov * tp
    R(Fd, roof, -depth, 0.32, coursed_profile(-hw - ov, hw + ov, ze + th, 0.0, zr + th, 3, 0.07) + [(hw + ov, ze), (0.0, zr), (-hw - ov, ze)])
    R(Fd, 'ridge', -depth, 0.36, [(-0.13, zr + th - 0.06), (0.13, zr + th - 0.06), (0.08, zr + th + 0.12), (-0.08, zr + th + 0.12)])
    R(Fd, 'pmTrim', 0.16, 0.34, [(-hw - ov, ze + 0.02), (0.0, zr + 0.02), (hw + ov, ze + 0.02), (hw + ov, ze - 0.22), (0.0, zr - 0.26), (-hw - ov, ze - 0.22)])


def house(x0, y0, x1, y1, kind, rc, seed):
    """A two-storey wooden house of the old town on its red-brick base."""
    hr = random.Random(seed)
    W, D = x1 - x0, y1 - y0
    zw = Z(1.1)
    zm = zw + SHT
    zt = zm + 3.2
    t = 0.35
    along = 'y' if kind == 'C' else 'x'
    pitch = 46.0 if kind == 'C' else 50.0
    tp = math.tan(math.radians(pitch))
    roof = f'hRoof{rc}{"Y" if along == "y" else "X"}'
    droof = f'hRoof{rc}{"X" if along == "y" else "Y"}'
    fs = faces_of(x0, y0, x1, y1)
    (FS, LS), (FW, LW) = fs['S'], fs['W']
    door = op(0.0, 1.2, zw + 0.02, zw + 2.6, 'rect', 'hdoor', b=0.18, proud=0.15, zbot=zw - 0.12, pediment=(kind != 'A'))
    if kind == 'A':
        s_ops = [door] + [win(u, zw + 0.75, 1.7) for u in (-4.5, -2.25, 2.25, 4.5)] + [win(u, zm + 0.6, 1.55) for u in (-4.5, -2.25, 0.0, 2.25, 4.5)]
    elif kind == 'B':
        s_ops = [door] + [win(u, zw + 0.75, 1.7) for u in (-2.6, 2.6)] + [win(u, zm + 0.6, 1.55) for u in (-2.6, 2.6)]
        s_ops.append(op(0.0, 1.1, zm + 0.2, zm + 2.3, 'rect', 'fdoor', b=0.14, proud=0.14, shut='pmShutter', bar='pmTrim'))
    else:
        s_ops = [door] + [win(u, zw + 0.75, 1.7) for u in (-2.45, 2.45)] + [win(u, zm + 0.8, 1.4) for u in (-2.45, 0.0, 2.45)]
    if along == 'x':
        zr_s = zt - 0.05 + D / 2 * tp
        w_region = [(-D / 2, zw - 0.08), (D / 2, zw - 0.08), (D / 2, zt), (0.0, zr_s + 0.08), (-D / 2, zt)]
        w_ops = [win(u, zw + 0.75, 1.7) for u in (-2.4, 2.4)] + [win(u, zm + 0.6, 1.55) for u in (-2.4, 2.4)]
        w_ops += [op(0.0, 0.8, zt + 0.6, zt + 1.7, 'rect', 'attic', b=0.12, proud=0.14, cornice=True, bar='pmTrim'),
                  circle_op(0.0, 0.6, zt + 3.0, b=0.12, proud=0.14, spokes=4)]
        s_region = rect(-W / 2, zw - 0.08, W / 2, zt)
    else:
        zr_s = zt - 0.05 + W / 2 * tp
        s_region = [(-W / 2, zw - 0.08), (W / 2, zw - 0.08), (W / 2, zt), (0.0, zr_s + 0.08), (-W / 2, zt)]
        s_ops += [op(0.0, 0.85, zt + 0.85, zt + 1.95, 'rect', 'attic', b=0.12, proud=0.14, cornice=True, bar='pmTrim'),
                  circle_op(0.0, 0.55, zt + 2.95, b=0.12, proud=0.14, spokes=4)]
        w_region = rect(-D / 2, zw - 0.08, D / 2, zt)
        w_ops = [win(u, zw + 0.75, 1.7) for u in (-3.6, 0.0, 3.6)] + [win(u, zm + 0.6, 1.55) for u in (-3.6, 0.0, 3.6)]
    face('pmHouse', FS, s_region, t, s_ops, course=0.45, lip=0.08)
    face('pmHouse', FW, w_region, t, w_ops, course=0.45, lip=0.08)
    K.box('pmHouse', x0 + t, y0 + t, x1 - 0.003, y1 - 0.003, zw - 0.5, zt - 0.03)
    if along == 'x':
        K.prism_x('pmHouse', x1 - 0.4, x1 - 0.003, [(y0 + t, zt - 0.04), (y1 - 0.003, zt - 0.04), ((y0 + y1) / 2, zr_s - 0.06)])
    else:
        K.prism_y('pmHouse', y1 - 0.4, y1 - 0.003, [(x0 + t, zt - 0.04), (x1 - 0.003, zt - 0.04), ((x0 + x1) / 2, zr_s - 0.06)])
    # the brick base with its vents, the water table, corner boards, the floor band and the eaves
    K.box('pmBrick', x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, ZG, zw)
    for F, L, ops in ((FS, W, s_ops), (FW, D, w_ops)):
        for o in ops:
            if o['kind'] == 'sash' and o['h0'] < zm:
                R(F, 'pmDark', 0.06, 0.16, rect(o['u'] - 0.28, Z(0.35), o['u'] + 0.28, Z(0.62)))
                R(F, 'pmTrim', 0.06, 0.15, rect(o['u'] - 0.36, Z(0.29), o['u'] + 0.36, Z(0.68)))
    ring_band('pmTrim', x0, y0, x1, y1, zw - 0.06, zw + 0.12, 0.2)
    corner_posts('pmTrim', x0, y0, x1, y1, zw - 0.06, zt - 0.02, out=0.14, inn=0.5)
    ring_band('pmTrim', x0, y0, x1, y1, zm - 0.1, zm + 0.1, 0.16)
    ring_band('pmTrim', x0, y0, x1, y1, zt - 0.55, zt - 0.05, 0.14)
    ring_band('pmTrim', x0, y0, x1, y1, zt - 0.2, zt - 0.03, 0.34)
    if along == 'x':
        gable_roof(roof, 'x', x0, x1, y0, y1, zt, pitch, barge='pmTrim')
    else:
        gable_roof(roof, 'y', y0, y1, x0, x1, zt, pitch, barge='pmTrim')
    xc = (x0 + x1) / 2
    if kind == 'A':
        stoop(FS, 0.0, zw + 0.02)
        e = 1.8
        dormer((xc, y0 + e, 0.0, -1.0), zt - 0.05 + e * tp + 0.24, droof)
    elif kind == 'B':
        stoop(FS, 0.0, zw + 0.02)
        K.balcony(xc, y0 - 0.12, zm + 0.2, 2.6, 0.0, -1.0, depth=1.1, slab='pmTrim', rail='pmTrim')
        e = 1.9
        for u in (-2.4, 2.4):
            dormer((xc + u, y0 + e, 0.0, -1.0), zt - 0.05 + e * tp + 0.24, droof, wd=1.5)
    else:
        veranda(x0, y0, x1, zw, zm, roof.replace('Y', 'X'))
        e = 1.7
        dormer((x0 + e, (y0 + y1) / 2 + 1.0, -1.0, 0.0), zt - 0.05 + e * tp + 0.24, droof)


def veranda(x0, y0, x1, zw, zm, roof):
    """A veranda across a house's front: its deck on brick piers, white posts, a balustrade, its lean-to roof in
    courses, the steps up in the middle."""
    dp = 2.4
    yv = y0 - dp
    K.box('pmDeck', x0 - 0.1, yv, x1 + 0.1, y0 + 0.2, zw - 0.25, zw)
    for px in (x0 + 0.25, (x0 + x1) / 2 - 1.3, (x0 + x1) / 2 + 1.3, x1 - 0.25):
        K.box('pmBrick', px - 0.28, yv + 0.05, px + 0.28, yv + 0.6, ZG, zw - 0.25)
    posts = [x0 + 0.25, x0 + (x1 - x0) * 0.35, x1 - (x1 - x0) * 0.35, x1 - 0.25]
    for px in posts:
        K.box('pmTrim', px - 0.13, yv + 0.2, px + 0.13, yv + 0.46, zw, zm - 0.12)
        K.box('pmTrim', px - 0.2, yv + 0.13, px + 0.2, yv + 0.53, zw, zw + 0.22)
        K.box('pmTrim', px - 0.2, yv + 0.13, px + 0.2, yv + 0.53, zm - 0.4, zm - 0.12)
    K.box('pmTrim', x0 - 0.1, yv + 0.1, x1 + 0.1, yv + 0.56, zm - 0.12, zm + 0.12)
    for a, b in ((posts[0], posts[1]), (posts[2], posts[3]), ):
        K.box('pmTrim', a + 0.13, yv + 0.27, b - 0.13, yv + 0.39, zw + 0.86, zw + 0.98)
        K.box('pmTrim', a + 0.13, yv + 0.27, b - 0.13, yv + 0.39, zw + 0.12, zw + 0.22)
        n = max(2, int((b - a - 0.26) / 0.24))
        for k in range(1, n):
            px = a + 0.13 + (b - a - 0.26) * k / n
            K.box('pmTrim', px - 0.035, yv + 0.3, px + 0.035, yv + 0.36, zw + 0.22, zw + 0.86)
    K.box('pmTrim', x0 - 0.1, yv + 0.2, x0 + 0.05, y0 - 0.1, zw + 0.86, zw + 0.98)
    prof = slope_pts(yv - 0.35, zm - 0.2 + 0.16, y0 + 0.3, zm + 0.42 + 0.16, 4, 0.07) + [(y0 + 0.3, zm + 0.42), (yv - 0.35, zm - 0.2)]
    K.prism_x(roof, x0 - 0.35, x1 + 0.35, prof)
    F = (x0 + (x1 - x0) / 2, yv, 0.0, -1.0)
    steps(F, 0.0, 1.8, 5, (zw - Z0) / 5, 0.3, -0.05, role='pmBrick')


for x0, y0, x1, y1, kind, rc, seed in HOUSE_SPECS:
    house(x0, y0, x1, y1, kind, rc, seed)


# ------------------------------------------------------------------ fences, hedges, lamps
def fence(xa, xb, y, gate=None):
    x = xa
    while x <= xb + 1e-6:
        if gate is None or abs(x - gate) > 1.0:
            K.box('pmTrim', x - 0.04, y - 0.04, x + 0.04, y + 0.04, Z0 - 0.05, Z0 + 0.92)
            K.blob('pmTrim', x, y, Z0 + 0.95, 0.06, 1.6)
        x += 0.24
    for a, b in (((xa, xb),) if gate is None else ((xa, gate - 1.0), (gate + 1.0, xb))):
        for z in (Z0 + 0.22, Z0 + 0.68):
            K.box('pmTrim', a, y + 0.04, b, y + 0.11, z, z + 0.09)
        for px in (a, b):
            K.box('pmTrim', px - 0.09, y - 0.09, px + 0.09, y + 0.09, Z0 - 0.05, Z0 + 1.12)


fence(-28.4, -18.0, -7.4, gate=-23.2)
fence(18.0, 27.4, -7.4, gate=22.7)

TREE_BLOBS = {'pmMahog': [], 'pmTamar': [], 'pmHedge': [], 'pmFlower': []}


def hedge(xa, ya, xb, yb, h=1.0, role='pmHedge', step=0.42):
    L = math.hypot(xb - xa, yb - ya)
    n = max(1, int(L / step))
    for k in range(n + 1):
        x, y = xa + (xb - xa) * k / n, ya + (yb - ya) * k / n
        r = 0.5 + 0.08 * rng.random()
        TREE_BLOBS[role].append((PL.p(x, y, Z0 + h - r * 1.1), r * S, 1.15 + 0.15 * rng.random()))


def bush(x, y, r, role='pmHedge', flowers=False):
    for k in range(4):
        a = 2 * math.pi * k / 4 + rng.random()
        TREE_BLOBS[role].append((PL.p(x + 0.4 * r * math.cos(a), y + 0.4 * r * math.sin(a), Z0 + r * 0.7), r * (0.6 + 0.15 * rng.random()) * S, 0.9))
    TREE_BLOBS[role].append((PL.p(x, y, Z0 + r * 1.1), r * 0.6 * S, 0.9))
    if flowers:
        for k in range(5):
            a = 2 * math.pi * rng.random()
            TREE_BLOBS['pmFlower'].append((PL.p(x + 0.75 * r * math.cos(a), y + 0.75 * r * math.sin(a), Z0 + r * (0.8 + 0.5 * rng.random())), 0.22 * S, 1.0))


def big_tree(x, y, h, r, role, seed):
    """A mahogany or tamarind: its trunk and limbs, and one crown of grouped soft blobs."""
    tr = random.Random(seed)
    zc = Z0 + h - r * 0.9
    top = (x + tr.uniform(-0.3, 0.3), y + tr.uniform(-0.3, 0.3))
    tube(f'trunk{seed}', M['trunk'], [PL.p(x, y, Z0 - 0.2), PL.p((x + top[0]) / 2, (y + top[1]) / 2, Z0 + h * 0.3), PL.p(top[0], top[1], zc - r * 0.3)], 0.34 * S)
    for k in range(3):
        a = 2 * math.pi * k / 3 + tr.random()
        tube(f'limb{seed}_{k}', M['trunk'], [PL.p(top[0], top[1], Z0 + h * 0.35), PL.p(x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), zc)], 0.17 * S)
    blobs = [(0.0, 0.0, 0.15, 0.62)]
    for k in range(7):
        a = 2 * math.pi * k / 7 + tr.random() * 0.5
        blobs.append((0.62 * math.cos(a), 0.62 * math.sin(a), tr.uniform(-0.2, 0.1), tr.uniform(0.42, 0.52)))
    for k in range(4):
        a = 2 * math.pi * k / 4 + tr.random()
        blobs.append((0.3 * math.cos(a), 0.3 * math.sin(a), 0.42, tr.uniform(0.38, 0.46)))
    for bx, by, bz, br in blobs:
        TREE_BLOBS[role].append((PL.p(x + bx * r, y + by * r, zc + bz * r), br * r * S, 0.82))


def royal_palm(x, y, h, seed):
    """A royal palm: its smooth grey trunk swelling a little, ringed with leaf scars, the green crownshaft, and a
    full crown of arching feathery fronds."""
    pr = random.Random(seed)
    ht = h - 2.4
    prof = []
    n = int(ht / 0.42)
    for k in range(n + 1):
        z = ht * k / n
        r = 0.27 + 0.12 * max(0.0, 1 - z / 1.5) + 0.05 * math.sin(math.pi * min(1.0, z / ht))
        prof.append((r * S, z * S))
        if k < n:
            prof.append(((r + 0.035) * S, (z + 0.05) * S))
            prof.append((r * S, (z + 0.1) * S))
    lathe(f'palmTrunk{seed}', M['pmPalmTrunk'], prof, PL.p(x, y, Z0 - 0.2), segs=14, smooth=True)
    lathe(f'palmShaft{seed}', M['pmCrown'], [(0.3 * S, 0.0), (0.34 * S, 0.7 * S), (0.31 * S, 1.7 * S), (0.2 * S, 2.35 * S), (0.0, 2.5 * S)],
          PL.p(x, y, Z0 - 0.2 + ht), segs=14, smooth=True)
    bm = K.bm('pmFrond')
    cz = Z0 - 0.2 + h
    tiers = [(5, 52.0, 3.1, 0.9), (6, 18.0, 3.9, 1.3), (5, -12.0, 3.7, 1.6)]
    for ti, (cnt, elev, L, droop) in enumerate(tiers):
        for j in range(cnt):
            a = 2 * math.pi * (j + 0.5 * ti + pr.uniform(-0.15, 0.15)) / cnt
            e = math.radians(elev + pr.uniform(-8, 8))
            ca, sa = math.cos(a), math.sin(a)
            side = (-sa, ca)

            def rach(s):
                hd = L * s * math.cos(e)
                return (x + ca * hd, y + sa * hd, cz + L * s * math.sin(e) - droop * s * s)
            for k in range(1, 15):
                s = 0.08 + 0.9 * k / 14
                px, py, pz = rach(s)
                qx, qy, qz = rach(min(1.0, s + 0.02))
                tx, ty, tz = qx - px, qy - py, qz - pz
                tl = math.sqrt(tx * tx + ty * ty + tz * tz) or 1.0
                tx, ty, tz = tx / tl, ty / tl, tz / tl
                ll = 1.05 * (1.0 - 0.55 * abs(s - 0.4) / 0.6)
                for sd in (-1, 1):
                    ex = px + sd * side[0] * ll * 0.84 + tx * 0.25
                    ey = py + sd * side[1] * ll * 0.84 + ty * 0.25
                    ez = pz - ll * 0.48 + tz * 0.25
                    vs = [bm.verts.new(PL.p(px - tx * 0.08, py - ty * 0.08, pz - tz * 0.08)), bm.verts.new(PL.p(px + tx * 0.08, py + ty * 0.08, pz + tz * 0.08)),
                          bm.verts.new(PL.p(ex + tx * 0.03, ey + ty * 0.03, ez + tz * 0.03)), bm.verts.new(PL.p(ex - tx * 0.03, ey - ty * 0.03, ez - tz * 0.03))]
                    bm.faces.new(vs)
            pts = [rach(k / 10) for k in range(11)]
            for p, q in zip(pts, pts[1:]):
                beam('pmFrond', p, q, 0.09, 0.07)


# hedges along the garden paths and round the yards, bushes, flowering shrubs
for sx in (-1, 1):
    hedge(sx * 17.9, 6.5 if sx < 0 else 10.5, sx * 17.9, 46.0)
    hedge(sx * 14.1, 4.5, sx * 14.1, 50.5, h=0.8)
hedge(-28.3, -6.9, -28.3, -0.5)
hedge(-11.5, -17.7, 11.5, -17.7, h=0.9)              # the verge beyond the street
for x in (-9.0, -4.5, 0.0, 4.5, 9.0):
    bush(x, -19.2, 0.75, flowers=True)
hedge(27.3, -6.9, 27.3, 0.5)
for x, y, r, fl in ((-21.0, 8.0, 1.1, True), (-20.5, 22.0, 1.0, False), (-22.0, 40.0, 1.2, True), (-19.5, 31.0, 0.9, True),
                    (-26.0, -6.3, 0.8, True), (-19.8, -6.3, 0.8, True), (19.8, -6.4, 0.8, True), (26.0, -6.4, 0.8, True),
                    (20.0, 24.0, 1.0, True), (19.5, 42.0, 1.1, False), (-36.0, 8.0, 1.0, True), (35.5, 10.5, 1.0, True), (-32.5, -1.5, 1.1, True), (-30.5, 22.5, 0.9, True)):
    bush(x, y, r, flowers=fl)

for args in ((-20.0, 50.5, 13.0, 4.0, 'pmMahog', 31), (-30.0, 42.0, 12.0, 3.7, 'pmTamar', 32), (-9.0, 57.5, 13.0, 4.0, 'pmMahog', 33),
             (17.5, 50.0, 12.5, 4.0, 'pmTamar', 34), (27.5, 45.0, 12.0, 3.8, 'pmMahog', 35), (36.0, 27.0, 11.0, 3.3, 'pmTamar', 36),
             (32.8, 2.0, 10.0, 3.1, 'pmMahog', 37), (17.6, 24.5, 12.0, 3.5, 'pmMahog', 38), (8.0, 58.0, 12.0, 3.6, 'pmTamar', 39)):
    big_tree(*args)
for k, (x, y, h) in enumerate(((16.6, -7.0, 16.5), (-33.0, 6.5, 15.5), (-37.2, 22.5, 17.0), (34.5, 25.0, 16.0), (15.8, 37.0, 17.5),
                               (-17.5, 55.0, 16.0), (19.5, 11.0, 15.0))):
    royal_palm(x, y, h, 50 + k)

for x in (-24.0, -9.5, 9.5, 24.0):
    K.lamp(x, -8.25, 4.6, role='pmIron')

# people on the forecourt, the pavements, the street and the garden paths
spots = [(rng.uniform(-9.5, 9.5), rng.uniform(-7.2, -3.6), Z0) for _ in range(9)]
spots += [(rng.uniform(-30.0, 30.0), rng.uniform(-16.6, -15.3), Z0) for _ in range(5)]
spots += [(rng.uniform(-30.0, 30.0), rng.uniform(-8.9, -7.8), Z0) for _ in range(4)]
spots += [(rng.uniform(-12.0, 12.0), rng.uniform(-14.0, -10.0), Z0) for _ in range(3)]
spots += [(-16.5, 18.0, Z0), (16.4, 6.0, Z0), (16.5, 30.0, Z0), (-23.2, -6.6, Z0), (22.7, -6.9, Z0)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=5303)

K.build({'pmBoard': M['pmBoard'], 'pmTrim': M['pmTrim'], 'pmBase': M['pmBase'], 'pmHouse': M['pmHouse'], 'pmShutter': M['pmShutter'],
         'pmDoor': M['pmDoor'], 'pmGlass': M['pmGlass'], 'pmDark': M['pmDark'], 'pmLouvre': M['pmLouvre'], 'pmIron': M['pmIron'],
         'pmBrick': M['pmBrick'], 'cRoofX': M['cRoofX'], 'cRoofY': M['cRoofY'], 'cSpire': M['cSpire'], 'ridge': M['ridge'],
         'pmDeck': M['pmDeck'], 'pmFrond': M['pmFrond'], 'lampGlass': M['pmLamp'],
         **{f'hRoof{i}{a}': M[f'hRoof{i}{a}'] for i in range(len(ROOFS)) for a in 'XY'}})
for role, blobs in TREE_BLOBS.items():
    if blobs:
        blob_cloud(f'{role}Crowns', M[role], blobs, subdivisions=2)

ROT = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = ROT @ ob.matrix_world
render('paramaribo')
