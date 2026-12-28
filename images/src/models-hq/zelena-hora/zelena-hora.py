# The pilgrimage church of St John of Nepomuk at Zelena Hora in the high-quality look (hq.py, parts.py),
# laid out in metres: Santini's Baroque-Gothic church of the 1720s on its five-pointed star. Each point
# ends in a narrow front under a tall pointed gable, with its coping, a real pointed opening and a gilt
# star, a pointed portal below and a pointed window over it, diagonal buttresses on its corners; the faces
# between the points carry tall lancets, the walls between them pointed windows over smaller ones. Every
# window and door is a real opening cut into the wall: the glass and the door leaves set back in their
# reveals, white mullions and transoms, grey-ochre surrounds, sills and hood moulds. The roofs are
# red-brown tiles laid in courses: each point's gabled roof with its ridge rising to the centre and its
# valleys, the central roof round the drum; the tall drum with its pointed windows, pilasters and cornice,
# the ten-sided tiled dome with its hip rolls, the open lantern and the gilt star. Round it the ambit, the
# ten-pointed star of the cloister in ten bowed wings: real round arches of the arcade open to the field
# and the walk behind them, small windows in the outer walls, tiled roofs with their ridges; five gates
# with pointed passages through them under pointed gables, five chapels with pointed windows, tiled
# pyramid roofs and open lanterns. The gravel paths from the gates to the church's points, and pilgrims.
# Run: blender -b --factory-startup -P zelena-hora.py -- zelena-hora-1024.png 1024 zelena-hora.blend [samples]
import math, os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
BEFORE = set(bpy.data.objects)
PL = Plan(0.047, origin=(0.0, 0.0))
S = PL.S
K = Kit(PL)
rng = random.Random(690)
T = 0.7                                          # how deep every window and door sits in its wall
UID = iter(range(100000))

# ------------------------------------------------------------------ materials
RENDER = cavity(material('zhRender', '#f2eee6', 0.8, vary='#e8e3d8', vary_scale=1.0 / (3.0 * S), bump=0.06, bump_scale=1.0 / (0.12 * S)), 0.012, 0.5)
TRIM = cavity(material('zhTrim', '#b7a487', 0.72, vary='#ab9879', vary_scale=1.0 / (2.0 * S), bump=0.08, bump_scale=1.0 / (0.1 * S)), 0.012, 0.55)
FRAME = material('zhFrame', '#f4f1ea', 0.6)
GLASS = material('zhGlass', '#384a5b', 0.35, vary='#435667', vary_scale=1.0 / (0.8 * S))
DOOR = material('zhDoor', '#5d3f2a', 0.6, vary='#4f3523', vary_scale=1.0 / (0.3 * S))
TILE = cavity(material('zhTile', '#9c4a31', 0.78, vary='#8b4029', vary_scale=1.0 / (2.5 * S), bump=0.18, bump_scale=1.0 / (0.15 * S)), 0.012, 0.55)
RIDGE = material('zhRidge', '#7a3926', 0.7)
GILT = material('zhGilt', '#e0ad45', 0.28, metallic=0.9)
GRAVEL = material('zhGravel', '#ddd3bd', 0.92, vary='#d0c4aa', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
PAVE = material('zhPave', '#bdb5a6', 0.9, vary='#b0a898', vary_scale=1.0 / (1.0 * S), bump=0.2, bump_scale=1.0 / (0.3 * S))


# ------------------------------------------------------------------ openings cut into walls
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def moved(pts, du, dz):
    return [(u + du, z + dz) for u, z in pts]


def arch_top(w, h, shape, n=8):
    """An opening's head, w wide with its crown at h: the springing height and the points from the right
    springing over the crown to the left."""
    if shape == 'round':
        zs = h - w / 2
        return zs, [(w / 2 * math.cos(math.pi * k / (2 * n)), zs + w / 2 * math.sin(math.pi * k / (2 * n))) for k in range(2 * n + 1)]
    if shape == 'pointed':
        r = w * 0.85
        c = w / 2 - r
        a1 = math.acos(-c / r)
        zs = h - r * math.sin(a1)
        right = [(c + r * math.cos(a1 * k / n), zs + r * math.sin(a1 * k / n)) for k in range(n + 1)]
        right[-1] = (0.0, h)
        return zs, right + [(-u, z) for u, z in reversed(right[:-1])]
    return h, [(w / 2, h), (-w / 2, h)]


def head_fills(w, h, shape):
    """The wall left in the corners of an arched opening's box, either side of its head."""
    if shape == 'rect':
        return []
    zs, pts = arch_top(w, h, shape)
    m = len(pts) // 2
    return [[(w / 2, h)] + pts[m::-1], [(-w / 2, h)] + pts[:m - 1:-1]]


def band(wo, ho, wi, hi, shape):
    """The band between two openings of one shape standing on the same sill: open at the foot."""
    po, pi = arch_top(wo, ho, shape)[1], arch_top(wi, hi, shape)[1]
    return [(-wo / 2, 0.0)] + po[::-1] + [(wo / 2, 0.0), (wi / 2, 0.0)] + pi + [(-wi / 2, 0.0)]


def hood_band(wo, ho, wi, hi, shape, drop=0.35):
    """A hood mould round an arched head only, its ends dropping a little below the springing."""
    zo, po = arch_top(wo, ho, shape)
    zi, pi = arch_top(wi, hi, shape)
    zf = min(zo, zi) - drop
    return [(wo / 2, zf)] + po + [(-wo / 2, zf), (-wi / 2, zf)] + pi[::-1] + [(wi / 2, zf)]


def wall(ax, ay, bx, by, z0, z1, holes=(), role='render', t=T):
    """A wall's face from (ax, ay) to (bx, by), its outside to the right of that line, standing z0 to z1
    and t deep behind its face, with real openings through it: holes of (u along the wall, sill, width,
    height, shape). The wall is laid as the pieces between the openings, so each opening is a hole."""
    length = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    nx, ny = dy, -dx
    boxes = [(u - w / 2, u + w / 2, zb, zb + h) for u, zb, w, h, shape in holes]
    cuts = sorted({0.0, length, *[b[0] for b in boxes], *[b[1] for b in boxes]})
    runs = []
    for ua, ub in zip(cuts, cuts[1:]):
        if ub - ua < 1e-3:
            continue
        mid = (ua + ub) / 2
        spans, z = [], z0
        for c0, c1 in sorted((b[2], b[3]) for b in boxes if b[0] < mid < b[1]):
            if c0 > z + 1e-3:
                spans.append((z, c0))
            z = max(z, c1)
        if z < z1 - 1e-3:
            spans.append((z, z1))
        if runs and runs[-1][2] == spans:
            runs[-1][1] = ub
        else:
            runs.append([ua, ub, spans])
    for ua, ub, spans in runs:
        for za, zb in spans:
            K.relief(role, ax, ay, nx, ny, -t - 0.1, 0.0, quad(ua, za, ub, zb))
    for u, zb, w, h, shape in holes:
        for poly in head_fills(w, h, shape):
            K.relief(role, ax, ay, nx, ny, -t - 0.1, 0.0, moved(poly, u, zb))
    return ax, ay, dx, dy, nx, ny


def face(cx, cy, nx, ny, length, z0, z1, holes=(), role='render', t=T):
    """wall() for a face centred on (cx, cy) with the outward normal (nx, ny)."""
    dx, dy = -ny, nx
    return wall(cx - dx * length / 2, cy - dy * length / 2, cx + dx * length / 2, cy + dy * length / 2, z0, z1, holes, role, t)


def dress(F, u, zb, w, h, shape='pointed', hood=None, transoms=2, t=T, fill='glass', sw=0.28, mullion=True, sill=True):
    """What an opening in a wall F (from wall()) shows: the glass (or a door's leaves) at the back of its
    reveal, the white frame with its mullion and transoms just in front of it, and on the face the
    grey-ochre surround, the sill and a hood mould ('label') round the head."""
    ax, ay, dx, dy, nx, ny = F
    x, y = ax + dx * u, ay + dy * u
    K.opening(fill, x - nx * t, y - ny * t, zb, w, h, nx, ny, 'rect', 0.12)
    zs = arch_top(w, h, shape)[0]
    if fill == 'glass':
        d0, d1, fw = -t - 0.03, -t + 0.15, min(0.14, w * 0.12)
        K.relief('frame', x, y, nx, ny, d0, d1, moved(band(w - 0.01, h - 0.005, w - 2 * fw, h - fw, shape), 0.0, zb))
        K.relief('frame', x, y, nx, ny, d0, d1, quad(-w / 2 + 0.005, zb, w / 2 - 0.005, zb + fw * 1.3))
        if mullion:
            K.relief('frame', x, y, nx, ny, d0, d1, quad(-fw / 2, zb, fw / 2, zs))
        for k in range(1, transoms + 1):
            zt = zb + (zs - zb) * k / (transoms + 1)
            K.relief('frame', x, y, nx, ny, d0, d1, quad(-w / 2, zt - fw / 2, w / 2, zt + fw / 2))
        if shape != 'rect':
            K.relief('frame', x, y, nx, ny, d0, d1, quad(-w / 2, zs - fw / 2, w / 2, zs + fw / 2))
    K.relief('trim', x, y, nx, ny, -0.08, 0.16, moved(band(w + 2 * sw, h + sw, w + 0.05, h + 0.025, shape), 0.0, zb))
    if fill == 'glass' and sill:
        K.relief('trim', x, y, nx, ny, -0.15, 0.28, quad(-(w / 2 + sw + 0.12), zb - 0.24, w / 2 + sw + 0.12, zb + 0.04))
    if hood == 'label':
        K.relief('trim', x, y, nx, ny, -0.08, 0.3, moved(hood_band(w + 2 * sw + 0.4, h + sw + 0.24, w + 2 * sw - 0.02, h + sw - 0.01, shape), 0.0, zb))


def gable(F, uc, zb, half, apex, hole, t=0.9, star=0.0):
    """A pointed gable on the face of a wall F, centred at u = uc, from zb up to its apex, t deep: built
    in two halves round a real pointed opening (sill, width, height) glazed at its back, with its
    surround, the coping along its rakes and, if star, a gilt star on its apex."""
    ax, ay, dx, dy, nx, ny = F
    x, y = ax + dx * uc, ay + dy * uc
    hs, hw, hh = hole
    zs, pts = arch_top(hw, hh, 'pointed')
    m = len(pts) // 2
    left = [(0.0, zb), (-half, zb), (0.0, apex), (0.0, hs + hh)] + moved(pts[m + 1:], 0.0, hs) + [(-hw / 2, hs), (0.0, hs)]
    K.relief('render', x, y, nx, ny, -t, 0.0, left)
    K.relief('render', x, y, nx, ny, -t, 0.0, [(-u, z) for u, z in reversed(left)])
    K.opening('glass', x - nx * (t - 0.2), y - ny * (t - 0.2), hs, hw, hh, nx, ny, 'rect', 0.1)
    K.relief('trim', x, y, nx, ny, -0.08, 0.14, moved(band(hw + 0.36, hh + 0.18, hw + 0.04, hh + 0.02, 'pointed'), 0.0, hs))
    K.relief('trim', x, y, nx, ny, -0.12, 0.24, quad(-hw / 2 - 0.3, hs - 0.2, hw / 2 + 0.3, hs + 0.03))
    rise = (apex - zb) / half
    K.relief('trim', x, y, nx, ny, -t - 0.1, 0.2, [(-half - 0.22, zb), (0.0, apex + 0.22 * rise + 0.12), (half + 0.22, zb), (half - 0.22, zb),
                                                    (0.0, apex - 0.22 * rise + 0.1), (-half + 0.22, zb)])
    K.relief('trim', x, y, nx, ny, -t - 0.1, 0.25, quad(-half - 0.3, zb - 0.25, -half + 0.4, zb + 0.15))
    K.relief('trim', x, y, nx, ny, -t - 0.1, 0.25, quad(half - 0.4, zb - 0.25, half + 0.3, zb + 0.15))
    top = apex + 0.22 * rise + 0.1
    if star:
        K.relief('trim', x, y, nx, ny, -0.55, -0.25, quad(-0.12, top - 0.2, 0.12, top + 0.5))
        gilt_star(x - nx * 0.4, y - ny * 0.4, top + 0.5 + star, nx, ny, star, star * 0.42, star * 0.22)
    else:
        K.relief('trim', x, y, nx, ny, -0.7, -0.2, quad(-0.25, top - 0.25, 0.25, top + 0.55))
        K.blob('gold', x - nx * 0.45, y - ny * 0.45, top + 0.8, 0.32)


def gilt_star(x, y, z, nx, ny, R, r, th):
    """A five-pointed gilt star standing upright facing (nx, ny), raised to a point on both faces."""
    bm = K.bm('gold')
    rim = []
    for i in range(10):
        a = math.pi / 2 + math.pi * i / 5
        q = R if i % 2 == 0 else r
        u, w = q * math.cos(a), q * math.sin(a)
        rim.append(bm.verts.new(PL.p(x - ny * u, y + nx * u, z + w)))
    front = bm.verts.new(PL.p(x + nx * th, y + ny * th, z))
    back = bm.verts.new(PL.p(x - nx * th, y - ny * th, z))
    for i in range(10):
        bm.faces.new((front, rim[i], rim[(i + 1) % 10]))
        bm.faces.new((back, rim[(i + 1) % 10], rim[i]))


def lesene(F, u, z0, z1, w=0.5, out=0.16, role='trim'):
    ax, ay, dx, dy, nx, ny = F
    x, y = ax + dx * u, ay + dy * u
    K.relief(role, x, y, nx, ny, -0.1, out, quad(-w / 2, z0, w / 2, z1))
    K.relief(role, x, y, nx, ny, -0.1, out + 0.1, quad(-w / 2 - 0.08, z1 - 0.3, w / 2 + 0.08, z1))


def outward(p, q):
    length = math.hypot(q[0] - p[0], q[1] - p[1])
    return (q[1] - p[1]) / length, -(q[0] - p[0]) / length


# ------------------------------------------------------------------ tiled roofs
def zclip(P, z, above):
    out = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        ka, kb = (a.z >= z) == above, (b.z >= z) == above
        if ka:
            out.append(a)
        if ka != kb:
            out.append(a.lerp(b, (z - a.z) / (b.z - a.z)))
    return [p for i, p in enumerate(out) if (p - out[i - 1]).length > 1e-5]


def tiles(poly, z0, dz=0.5, lip=0.1, th=0.2, role='tile'):
    """A flat roof face (points (x, y, z) in metres) laid in courses of tiles: the face cut into strips
    dz high from z0 up, each strip's foot raised `lip` off the face so it stands over the course below
    and casts its line, each strip a solid th thick."""
    P = [Vector(p) for p in poly]
    n = Vector((0.0, 0.0, 0.0))
    for a, b in zip(P, P[1:] + P[:1]):
        n += a.cross(b)
    if n.length < 1e-6:
        return
    n.normalize()
    if n.z < 0:
        n = -n
    zmin, zmax = min(p.z for p in P), max(p.z for p in P)
    k = math.floor((zmin - z0) / dz + 1e-6)
    bm = K.bm(role)
    while z0 + k * dz < zmax - 1e-3:
        lo, hi = max(z0 + k * dz - 0.05, zmin), z0 + (k + 1) * dz
        k += 1
        strip = zclip(zclip(P, lo, True), hi, False)
        if len(strip) < 3:
            continue
        top = [p + n * (lip * (hi - p.z) / (hi - lo)) for p in strip]
        add_prism(bm, [bm.verts.new(PL.p(*q)) for q in top], [bm.verts.new(PL.p(*(q - n * th))) for q in top])


def hp(poly, f):
    """The part of a polygon (points (x, y) or (x, y, z)) where c + a x + b y >= 0, f = (c, a, b)."""
    c, a, b = f
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = c + a * p[0] + b * p[1], c + a * q[0] + b * q[1]
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            s = fp / (fp - fq)
            out.append(tuple(pv + (qv - pv) * s for pv, qv in zip(p, q)))
    return out


def line(p, q):
    """The distance in from a wall's face from p to q (outside on the right), as (c, a, b)."""
    nx, ny = outward(p, q)
    return (p[0] * nx + p[1] * ny, -nx, -ny)


def lsub(f, g, k=0.0):
    return (f[0] - g[0] + k, f[1] - g[1], f[2] - g[2])


def meet(f, g):
    """Where two lines c + a x + b y = 0 cross."""
    det = f[1] * g[2] - f[2] * g[1]
    return ((-f[0] * g[2] + f[2] * g[0]) / det, (-f[1] * g[0] + f[0] * g[1]) / det)


def lantern(name, cx, cy, z0, a, h, sides=5, cap_h=1.8, t=0.3, rot=-math.pi / 2 + math.pi / 5, sw=0.14):
    """An open lantern: a ring of walls with a real pointed opening in each face, glazed, posts on its
    corners, its cornice, a faceted tiled cap with rolls on its hips, a gilt ball and spike."""
    r = a / math.cos(math.pi / sides)
    pts = [(cx + r * math.cos(rot + 2 * math.pi * k / sides), cy + r * math.sin(rot + 2 * math.pi * k / sides)) for k in range(sides)]
    side = 2 * a * math.tan(math.pi / sides)
    ow = min(side * 0.46, 0.8)
    for k in range(sides):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % sides]
        F = wall(ax, ay, bx, by, z0, z0 + h, [(side / 2, z0 + h * 0.16, ow, h * 0.62, 'pointed')], t=t)
        dress(F, side / 2, z0 + h * 0.16, ow, h * 0.62, t=t, transoms=0, sw=sw, sill=False)
    K.solid('render', offset_outline(pts, -t), z0, z0 + h)
    p = a * 0.16
    for px, py in pts:
        K.box('trim', px - p, py - p, px + p, py + p, z0, z0 + h)
    K.band('trim', pts, z0 + h - 0.05, z0 + h + a * 0.28, a * 0.25)
    K.band('trim', pts, z0 - a * 0.25, z0 + 0.05, a * 0.15)
    rr = r + a * 0.2
    prof = [(rr, 0.0), (rr * 0.9, 0.22 * cap_h), (rr * 0.66, 0.48 * cap_h), (rr * 0.36, 0.76 * cap_h), (rr * 0.14, 0.94 * cap_h), (0.06, cap_h)]
    zc = z0 + h + a * 0.28
    lathe(name + 'Cap', TILE, [(q * S, zz * S) for q, zz in prof], (0.0, 0.0, 0.0), segs=sides,
          matrix=Matrix.Translation(PL.p(cx, cy, zc)) @ Matrix.Rotation(rot, 4, 'Z'))
    for k in range(sides):
        ang = rot + 2 * math.pi * k / sides
        tube(f'{name}Rib{k}', RIDGE, [PL.p(cx + (q + 0.05) * math.cos(ang), cy + (q + 0.05) * math.sin(ang), zc + zz) for q, zz in prof[:-1]], a * 0.07 * S)
    b = a * 0.34
    lathe(name + 'Ball', GILT, [(0.0, 0.0), (b * 0.84 * S, b * 0.24 * S), (b * S, b * S), (b * 0.84 * S, b * 1.76 * S), (0.0, 2 * b * S)],
          PL.p(cx, cy, zc + cap_h - 0.05), segs=16, smooth=True)
    return zc + cap_h + 2 * b


# ------------------------------------------------------------------ the church on its five-pointed star
A = [-math.pi / 2 + 2 * math.pi * k / 5 for k in range(5)]   # the points, one to the front
RP, WP, RI, WI = 13.0, 3.8, 9.2, 4.0            # the points' fronts and the faces between them: how far out, how wide
EZ, EC = 14.0, 13.15                            # the walls' top, the cornice's top
PITCH, OV = 1.3, 0.8                            # the roofs' rise a metre, the eaves' reach
ZW = EZ + 0.08                                  # the roofs' height over the walls' faces
OUT = []
for k in range(5):
    for ang, r, w in ((A[k], RP, WP), (A[k] + math.pi / 5, RI, WI)):
        cx, cy, tx, ty = r * math.cos(ang), r * math.sin(ang), -math.sin(ang), math.cos(ang)
        OUT += [(cx - tx * w / 2, cy - ty * w / 2), (cx + tx * w / 2, cy + ty * w / 2)]

FRONTS = []
for k in range(5):
    for e in range(4):
        (ax, ay), (bx, by) = OUT[4 * k + e], OUT[(4 * k + e + 1) % 20]
        L = math.hypot(bx - ax, by - ay)
        if e == 0:                              # the point's front: the portal and a window over it
            holes = [(L / 2, 0.0, 1.9, 4.0, 'pointed'), (L / 2, 5.6, 1.4, 5.2, 'pointed')]
            F = wall(ax, ay, bx, by, -0.2, 13.4, holes)
            FRONTS.append((F, L))
            dress(F, L / 2, 0.0, 1.9, 4.0, hood='label', fill='door')
            zs, head = arch_top(1.9, 4.0, 'pointed')
            ex, ey = ax + (bx - ax) / 2, ay + (by - ay) / 2
            nx, ny = F[4], F[5]
            K.relief('glass', ex, ey, nx, ny, -T + 0.04, -T + 0.1, head)
            K.relief('trim', ex, ey, nx, ny, -T + 0.04, -T + 0.16, quad(-0.95, zs - 0.08, 0.95, zs + 0.08))
            K.relief('trim', ex, ey, nx, ny, -T + 0.04, -T + 0.14, quad(-0.06, 0.0, 0.06, zs))
            for zp in (0.5, 1.4):
                for s in (-1, 1):
                    K.relief('trim', ex, ey, nx, ny, -T + 0.04, -T + 0.12, quad(s * 0.2, zp, s * 0.75, zp + 0.7))
            K.relief('trim', ex, ey, nx, ny, -0.1, 0.75, quad(-1.5, -0.2, 1.5, 0.18))
            dress(F, L / 2, 5.6, 1.4, 5.2, hood='label', transoms=2)
            spans = [(0.0, L / 2 - 1.25), (L / 2 + 1.25, L)]
        elif e == 2:                            # the face between two points: a tall lancet
            F = wall(ax, ay, bx, by, -0.2, EZ, [(L / 2, 2.2, 1.7, 8.6, 'pointed')])
            dress(F, L / 2, 2.2, 1.7, 8.6, hood='label', transoms=3)
            spans = [(0.0, L)]
        else:                                   # a point's side: a pointed window and a small one over it
            F = wall(ax, ay, bx, by, -0.2, EZ, [(L / 2, 2.4, 1.5, 6.0, 'pointed'), (L / 2, 9.6, 1.0, 2.2, 'pointed')])
            dress(F, L / 2, 2.4, 1.5, 6.0, hood='label', transoms=2)
            dress(F, L / 2, 9.6, 1.0, 2.2, transoms=0, sw=0.22)
            spans = [(0.0, L)]
        for u0, u1 in spans:                    # the plinth
            K.relief('trim', ax, ay, F[4], F[5], -0.1, 0.3, quad(u0, -0.2, u1, 1.1))
            K.relief('trim', ax, ay, F[4], F[5], -0.1, 0.18, quad(u0, 1.1, u1, 1.3))
K.solid('render', offset_outline(OUT, -T), -0.2, EZ)
K.cornice('trim', OUT, EC, out=0.7, h=0.7)
for k in range(5):                              # diagonal buttresses on the points' corners
    for c, n1, n2 in ((OUT[4 * k], outward(OUT[4 * k - 1], OUT[4 * k]), outward(OUT[4 * k], OUT[4 * k + 1])),
                      (OUT[4 * k + 1], outward(OUT[4 * k], OUT[4 * k + 1]), outward(OUT[4 * k + 1], OUT[4 * k + 2]))):
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        bl = math.hypot(bx, by)
        bx, by = bx / bl, by / bl
        K.side_prism('render', c[0], c[1], bx, by, 0.85, [(-0.7, -0.2), (1.35, -0.2), (1.35, 3.6), (0.95, 4.3), (0.95, 7.6), (0.55, 8.3), (0.55, 11.2), (-0.7, 12.5)])
        K.side_prism('trim', c[0], c[1], bx, by, 1.0, [(-0.7, -0.2), (1.47, -0.2), (1.47, 1.2), (-0.7, 1.2)])
        K.side_prism('trim', c[0], c[1], bx, by, 0.93, [(1.3, 3.45), (1.42, 3.45), (1.42, 3.65), (0.98, 4.38), (0.9, 4.25)])
        K.side_prism('trim', c[0], c[1], bx, by, 0.93, [(0.9, 7.45), (1.02, 7.45), (1.02, 7.62), (0.6, 8.38), (0.5, 8.25)])
for F, L in FRONTS:                             # the pointed gables over the points
    gable(F, L / 2, EC - 0.4, WP / 2 + 0.8, 18.6, (15.2, 0.7, 1.7), star=0.75)

Z0R, DZR = ZW - PITCH * OV, 0.55
for k in range(5):                              # the roofs, a wedge between two points at a time
    ak, ak1 = A[k], A[k] + 2 * math.pi / 5
    W = [(0.0, 0.0)] + [(60.0 * math.cos(ak + s * math.pi / 5), 60.0 * math.sin(ak + s * math.pi / 5)) for s in (0, 1, 2)]
    SR, IN, SL = line(OUT[4 * k + 1], OUT[4 * k + 2]), line(OUT[4 * k + 2], OUT[4 * k + 3]), line(OUT[4 * k + 3], OUT[(4 * k + 4) % 20])
    z_of = lambda f, x, y: ZW + PITCH * (f[0] + f[1] * x + f[2] * y)
    for f, ang in ((SR, ak), (SL, ak1)):        # a point's slope, from its eaves up to its ridge and valley
        poly = W
        for h in ((f[0] + OV, f[1], f[2]), lsub(f, IN), (RP - 0.5, -math.cos(ang), -math.sin(ang))):
            poly = hp(poly, h)
        tiles([(x, y, z_of(f, x, y)) for x, y in poly], Z0R, DZR)
        g = lsub(f, IN)                         # the ridge on the point's axis and the valley
        s = -g[0] / (g[1] * math.cos(ang) + g[2] * math.sin(ang))
        X = (s * math.cos(ang), s * math.sin(ang))
        r0 = (RP - 0.5) * math.cos(ang), (RP - 0.5) * math.sin(ang)
        if f is SR:
            tube(f'zhRidge{k}', RIDGE, [PL.p(px, py, z_of(f, px, py) + 0.16) for px, py in (r0, X)], 0.2 * S)
        ex, ey = meet((f[0] + OV, f[1], f[2]), (IN[0] + OV, IN[1], IN[2]))
        tube(f'zhValley{next(UID)}', RIDGE, [PL.p(ex, ey, z_of(f, ex, ey) + 0.1), PL.p(X[0], X[1], z_of(f, X[0], X[1]) + 0.1)], 0.11 * S)
    poly = W                                    # the central roof over the face between the points, up to the drum
    for h in ((IN[0] + OV, IN[1], IN[2]), lsub(IN, SR, 0.3), lsub(IN, SL, 0.3)):
        poly = hp(poly, h)
    tiles([(x, y, z_of(IN, x, y)) for x, y in poly], Z0R, DZR)

# ------------------------------------------------------------------ the drum, the dome, the lantern and the star
DR, DZ1 = 5.0, 27.6
DRC = DR / math.cos(math.pi / 10)
DANG = [-math.pi / 2 + math.pi / 10 + 2 * math.pi * m / 10 for m in range(10)]
DEC = [(DRC * math.cos(a), DRC * math.sin(a)) for a in DANG]
for m in range(10):
    (ax, ay), (bx, by) = DEC[m], DEC[(m + 1) % 10]
    L = math.hypot(bx - ax, by - ay)
    F = wall(ax, ay, bx, by, 16.0, DZ1, [(L / 2, 21.6, 1.2, 4.4, 'pointed')], t=0.6)
    dress(F, L / 2, 21.6, 1.2, 4.4, hood='label', transoms=1, t=0.6, sw=0.24)
    a = DANG[m]
    K.side_prism('trim', ax, ay, math.cos(a), math.sin(a), 0.6, [(-0.3, 18.5), (0.24, 18.5), (0.24, 26.8), (-0.3, 26.8)])
K.solid('render', offset_outline(DEC, -0.6), 12.0, DZ1 + 0.2)
K.string_course('trim', DEC, 21.15, out=0.22, h=0.3)
K.cornice('trim', DEC, DZ1, out=0.6, h=0.8)
DOME = [(DRC + 0.8, 0.0), (DRC + 0.45, 0.55), (DRC - 0.1, 1.5), (DRC - 0.85, 2.6), (DRC - 1.75, 3.6), (DRC - 2.7, 4.35), (DRC - 3.55, 4.8)]
ring = lambda r, z, m: (r * math.cos(DANG[m % 10]), r * math.sin(DANG[m % 10]), DZ1 + z)
for (r0, z0), (r1, z1) in zip(DOME, DOME[1:]):
    for m in range(10):
        tiles([ring(r0, z0, m), ring(r0, z0, m + 1), ring(r1, z1, m + 1), ring(r1, z1, m)], DZ1, 0.42)
K.solid('tile', [ring(DOME[-1][0], 0.0, m)[:2] for m in range(10)], DZ1 + DOME[-1][1] - 0.3, DZ1 + DOME[-1][1])
for m in range(10):
    tube(f'zhDomeHip{m}', RIDGE, [PL.p(*ring(r + 0.1, z + 0.12, m)) for r, z in DOME], 0.17 * S)
ZT = lantern('zhLantern', 0.0, 0.0, DZ1 + 4.65, 1.25, 2.8, cap_h=1.9)
cylinder('zhSpike', GILT, 0.1 * S, 3.0 * S, PL.p(0.0, 0.0, ZT - 0.1), segs=8, r2=0.04 * S)
gilt_star(0.0, 0.0, ZT + 1.75, -0.309, -0.951, 1.3, 0.55, 0.26)

# ------------------------------------------------------------------ the ambit: the cloister in ten bowed wings, five gates and five chapels
RC, HALF, BOW, AH, SUB = 25.0, 2.2, 2.0, 4.6, 6
PW, OVW = 1.0, 0.75
ZWW = AH + 0.08
ZEW, ZRW = ZWW - PW * OVW, ZWW + PW * HALF
CZW = ZWW - PW * 0.45 - 0.03
VERT = [-math.pi / 2 + 2 * math.pi * m / 10 for m in range(10)]
rp = lambda a, r: (r * math.cos(a), r * math.sin(a))
GW, GD, GZ, PG, OVG = 6.6, 7.2, 7.0, 1.0, 0.6     # a gate: along the ring, across it, its walls' top, its roof
ZWG = GZ + 0.08
CZG = ZWG - PG * 0.45 - 0.03
CR, CZ, PC, OVC = 4.0, 7.4, 1.15, 0.5             # a chapel: its corners' reach, its walls' top, its roof
ZWC = CZ + 0.08
CZC = ZWC - PC * 0.45 - 0.03


def end_plane(mc, sgn):
    """The side of the gate or chapel at corner mc that a wing leaving it (sgn 1) or reaching it (sgn -1)
    runs into, as (c, a, b): c + a x + b y >= 0 outside it, so the wing's roof stops against it."""
    a = VERT[mc % 10]
    c = rp(a, RC)
    na, ap = (a + sgn * math.pi / 2, GW / 2) if mc % 2 == 0 else (a + sgn * 3 * math.pi / 5, CR * math.cos(math.pi / 5))
    nx, ny = math.cos(na), math.sin(na)
    return (-(c[0] * nx + c[1] * ny) - ap + 0.15, nx, ny)


for m in range(10):
    cs = [(VERT[m] + 2 * math.pi / 10 * j / SUB, RC - BOW * math.sin(math.pi * j / SUB)) for j in range(SUB + 1)]
    e0, e1 = end_plane(m, 1), end_plane(m + 1, -1)
    for j in range(SUB):
        (aa, ra), (ab, rb) = cs[j], cs[j + 1]
        ea, eb, ca, cb, na, nb = rp(aa, ra + HALF + OVW), rp(ab, rb + HALF + OVW), rp(aa, ra), rp(ab, rb), rp(aa, ra - HALF - OVW), rp(ab, rb - HALF - OVW)
        for tri in (((*ea, ZEW), (*eb, ZEW), (*cb, ZRW)), ((*ea, ZEW), (*cb, ZRW), (*ca, ZRW)), ((*na, ZEW), (*ca, ZRW), (*cb, ZRW)), ((*na, ZEW), (*cb, ZRW), (*nb, ZEW))):
            tiles(hp(hp(list(tri), e0), e1), ZEW)
        if j in (0, SUB - 1):
            continue                              # inside the gate or chapel
        oa, ob, ia, ib = rp(aa, ra + HALF), rp(ab, rb + HALF), rp(aa, ra - HALF), rp(ab, rb - HALF)
        Lo, Li = math.dist(oa, ob), math.dist(ia, ib)
        F = wall(*oa, *ob, -0.2, AH, [(Lo / 2, 2.1, 0.8, 1.1, 'rect')], t=0.6)
        dress(F, Lo / 2, 2.1, 0.8, 1.1, 'rect', transoms=1, t=0.6, sw=0.2)
        K.relief('trim', *oa, F[4], F[5], -0.1, 0.16, quad(-0.05, -0.2, Lo + 0.05, 0.7))
        Fi = wall(*ib, *ia, -0.2, AH, [(Li / 2, 0.0, 1.6, 3.0, 'round')], t=0.6)
        K.relief('render', *ib, Fi[4], Fi[5], -2.1, -1.9, quad(0.0, -0.2, Li, AH))
        x, y = ib[0] + Fi[2] * Li / 2, ib[1] + Fi[3] * Li / 2
        K.relief('trim', x, y, Fi[4], Fi[5], -0.1, 0.16, moved(band(1.6 + 0.44, 3.0 + 0.22, 1.62, 3.01, 'round'), 0.0, 0.0))
        K.relief('trim', x, y, Fi[4], Fi[5], -0.1, 0.28, [(-0.17, 2.9), (0.17, 2.9), (0.24, 3.36), (-0.24, 3.36)])
        lesene(Fi, 0.0, -0.2, CZW - 0.55, w=0.42)
        for G_, L_ in ((F, Lo), (Fi, Li)):
            K.relief('trim', G_[0], G_[1], G_[4], G_[5], -0.1, 0.2, quad(-0.05, CZW - 0.6, L_ + 0.05, CZW - 0.3))
            K.relief('trim', G_[0], G_[1], G_[4], G_[5], -0.1, 0.45, quad(-0.05, CZW - 0.3, L_ + 0.05, CZW))
        K.solid('pave', [rp(aa, ra + HALF - 0.6), rp(ab, rb + HALF - 0.6), rp(ab, rb - HALF + 0.6), rp(aa, ra - HALF + 0.6)], -0.2, 0.12)
    tube(f'zhWingRidge{m}', RIDGE, [PL.p(*rp(a, r), ZRW + 0.14) for a, r in cs[1:-1]], 0.19 * S)


def local(c, rr, tt, u, v):
    return (c[0] + tt[0] * u + rr[0] * v, c[1] + tt[1] * u + rr[1] * v)


for m, a in enumerate(VERT):
    c = rp(a, RC)
    rr, tt = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    if m % 2 == 0:                                # a gate, its pointed passage through it under two gables
        for s in (1, -1):
            fc = local(c, rr, tt, 0.0, s * GD / 2)
            F = face(*fc, s * rr[0], s * rr[1], GW, -0.2, GZ, [(GW / 2, 0.0, 3.0, 4.4, 'pointed')])
            fx, fy = fc
            K.relief('trim', fx, fy, F[4], F[5], -0.08, 0.2, moved(band(3.0 + 0.6, 4.4 + 0.3, 3.04, 4.42, 'pointed'), 0.0, 0.0))
            K.relief('trim', fx, fy, F[4], F[5], -0.08, 0.34, moved(hood_band(3.0 + 1.0, 4.4 + 0.52, 3.0 + 0.58, 4.4 + 0.29, 'pointed'), 0.0, 0.0))
            K.relief('trim', fx, fy, F[4], F[5], -0.1, 0.28, quad(-GW / 2 - 0.05, -0.2, -2.0, 0.9))
            K.relief('trim', fx, fy, F[4], F[5], -0.1, 0.28, quad(2.0, -0.2, GW / 2 + 0.05, 0.9))
            for u in (-GW / 2 + 0.3, GW / 2 - 0.3):
                K.relief('trim', fx, fy, F[4], F[5], -0.1, 0.22, quad(u - 0.32, -0.2, u + 0.32, CZG - 0.5))
            gable(F, GW / 2, CZG - 0.4, GW / 2 + OVG + 0.1, ZWG + PG * GW / 2 + 0.9, (ZWG + 0.5, 0.65, 1.5), t=0.8)
            face(*local(c, rr, tt, s * GW / 2, 0.0), s * tt[0], s * tt[1], GD, -0.2, GZ)
        for u0, u1 in ((-GW / 2 + 0.2, -1.5), (1.5, GW / 2 - 0.2)):
            K.solid('render', [local(c, rr, tt, u, v) for u, v in ((u0, -GD / 2 + 0.3), (u1, -GD / 2 + 0.3), (u1, GD / 2 - 0.3), (u0, GD / 2 - 0.3))], -0.2, GZ)
        K.solid('render', [local(c, rr, tt, u, v) for u, v in ((-1.5, -GD / 2 + 0.3), (1.5, -GD / 2 + 0.3), (1.5, GD / 2 - 0.3), (-1.5, GD / 2 - 0.3))], 4.4, GZ)
        box_pts = [local(c, rr, tt, u, v) for u, v in ((-GW / 2, -GD / 2), (GW / 2, -GD / 2), (GW / 2, GD / 2), (-GW / 2, GD / 2))]
        K.cornice('trim', box_pts, CZG, out=0.45, h=0.6)
        vv, zr = GD / 2 - 0.45, ZWG + PG * GW / 2
        for s in (-1, 1):
            ue = s * (GW / 2 + OVG)
            tiles([(*local(c, rr, tt, ue, -vv), ZWG - PG * OVG), (*local(c, rr, tt, ue, vv), ZWG - PG * OVG),
                   (*local(c, rr, tt, 0.0, vv), zr), (*local(c, rr, tt, 0.0, -vv), zr)], ZWG - PG * OVG)
        tube(f'zhGateRidge{m}', RIDGE, [PL.p(*local(c, rr, tt, 0.0, v), zr + 0.15) for v in (-vv, vv)], 0.2 * S)
    else:                                         # a chapel: five sides, pointed windows, a tiled pyramid roof and a lantern
        pent = [rp(a + 2 * math.pi * i / 5, CR) for i in range(5)]
        pent = [(c[0] + px, c[1] + py) for px, py in pent]
        for i in range(5):
            (ax, ay), (bx, by) = pent[i], pent[(i + 1) % 5]
            L = math.hypot(bx - ax, by - ay)
            if i in (0, 2, 4):
                sill, h = (2.4, 3.0) if i != 2 else (2.0, 3.4)
                F = wall(ax, ay, bx, by, -0.2, CZ, [(L / 2, sill, 1.25, h, 'pointed')])
                dress(F, L / 2, sill, 1.25, h, hood='label', transoms=1, sw=0.24)
            else:
                F = wall(ax, ay, bx, by, -0.2, CZ)
            K.relief('trim', ax, ay, F[4], F[5], -0.1, 0.26, quad(-0.05, -0.2, L + 0.05, 0.9))
        K.solid('render', offset_outline(pent, -T), -0.2, CZ)
        for px, py in pent:
            K.side_prism('trim', px, py, (px - c[0]) / CR, (py - c[1]) / CR, 0.55, [(-0.3, -0.2), (0.2, -0.2), (0.2, CZC - 0.6), (-0.3, CZC - 0.6)])
        K.cornice('trim', pent, CZC, out=0.45, h=0.6)
        ap = CR * math.cos(math.pi / 5)
        eave = [rp(a + 2 * math.pi * i / 5, (ap + OVC) / math.cos(math.pi / 5)) for i in range(5)]
        eave = [(c[0] + px, c[1] + py, ZWC - PC * OVC) for px, py in eave]
        zap = ZWC + PC * ap
        for i in range(5):
            tiles([eave[i], eave[(i + 1) % 5], (c[0], c[1], zap)], ZWC - PC * OVC)
            tube(f'zhChapelHip{m}{i}', RIDGE, [PL.p(eave[i][0], eave[i][1], eave[i][2] + 0.12), PL.p(c[0], c[1], zap + 0.12)], 0.16 * S)
        lantern(f'zhChapelLantern{m}', c[0], c[1], zap - PC * 0.8, 0.62, 1.35, cap_h=1.0, t=0.16, rot=a, sw=0.08)

# ------------------------------------------------------------------ the paths through the gates to the church, and the pilgrims
SL_ = [0]
for k, a in enumerate(A):
    SL_[0] += 1
    pts = [local((0.0, 0.0), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)), u, v) for u, v in ((-1.3, 12.6), (1.3, 12.6), (1.3, 45.0), (-1.3, 45.0))]
    slab(f'zhPath{k}', GRAVEL, [PL.xy(x, y) for x, y in pts], G - 0.002, G + 0.0005 + 0.00018 * SL_[0], margin=0.03)
spots = []
for k, a in enumerate(A):
    for _ in range(3):
        r, off = rng.uniform(14.5, 20.5), rng.uniform(-0.9, 0.9)
        spots.append((r * math.cos(a) - off * math.sin(a), r * math.sin(a) + off * math.cos(a)))
for _ in range(7):
    a, r = rng.uniform(0.0, 2 * math.pi), rng.uniform(15.0, 19.0)
    spots.append((r * math.cos(a), r * math.sin(a)))
for _ in range(3):
    r, off = rng.uniform(29.0, 30.0), rng.uniform(-0.8, 0.8)
    spots.append((off, -r))
K.people(spots, PL.people_scale(exaggerate=1.5), seed=690)

K.build({'render': RENDER, 'trim': TRIM, 'frame': FRAME, 'glass': GLASS, 'door': DOOR, 'tile': TILE, 'pave': PAVE, 'gold': GILT})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('zelena-hora')
