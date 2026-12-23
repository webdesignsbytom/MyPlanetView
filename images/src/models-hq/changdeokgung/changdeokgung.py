# Changdeokgung, Seoul, in the high-quality look (hq.py, parts.py), laid out in metres, its courtyard drawn
# smaller. Injeongjeon, the throne hall, on its two-tier granite terrace with the stairs up the middle
# and at the sides, the carved slab between the middle flights: its pillars in a muted red-brown on stone
# bases, the latticed doors between them, the beams painted green, the clusters of brackets under the
# eaves; the lower roof all round, the upper storey with its little windows, and the upper hip-and-gable
# roof, grey tiles with their rolls, white ridges, the ridge ends, the corners turned up. The courtyard
# paved with rough granite, the raised royal path down its middle, the two rows of rank stones. The
# roofed corridors round it, white walls framed in timber with their windows outside, pillars open to
# the courtyard inside, their tiled roofs one ring, hipped at the outer corners with the eaves turned up, white ridges. In the middle of the front corridor the gate
# Injeongmun, its pillars, three doors, beams, brackets and roof, its steps. Outside, the paved forecourt;
# pines and broadleaf trees behind, pines in tidy groups at the sides; people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P changdeokgung.py -- changdeokgung-1024.png 1024 changdeokgung.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.048, origin=(0.0, 0.0))
S = PL.S
M['cdGranite'] = cavity(ashlar('cdGranite', '#c4bfb4', '#d8d3c8', '#b5b0a5', 1.6, 0.6, S), 0.03, 0.4)
M['cdStone'] = cavity(material('cdStone', '#cbc6bb', 0.75, vary='#bdb8ad', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.45)
M['cdPost'] = cavity(material('cdPost', '#7a4a3a', 0.6, vary='#6f4335', vary_scale=20, bump=0.05), 0.02, 0.5)
M['cdGreen'] = cavity(material('cdGreen', '#4a8a72', 0.6, vary='#42806a', vary_scale=20), 0.02, 0.5)
M['cdBlue'] = material('cdBlue', '#3f6a8c', 0.6)
M['cdOchre'] = material('cdOchre', '#d1a34a', 0.6)
M['cdLattice'] = chequer('cdLattice', '#b98f5f', '#7a5a3c', scale=260.0, rough=0.7)
M['cdPlaster'] = cavity(material('cdPlaster', '#efe9dc', 0.8, vary='#e6dfd0', vary_scale=12, bump=0.05, bump_scale=200), 0.02, 0.35)
M['cdTile'] = cavity(banded(material('cdTile', '#5b5e60', 0.6, vary='#4e5153', vary_scale=10, bump=0.15, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.03, 0.5)
M['cdCorr'] = cavity(banded(material('cdCorr', '#505457', 0.42, vary='#45494c', vary_scale=10, bump=0.15, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.03, 0.5)
M['cdBark'] = material('cdBark', '#7a4e36', 0.9, vary='#5f3c2a', vary_scale=30, bump=0.5, bump_scale=300)
M['cdPine'] = material('cdPine', '#3a6435', 0.85, vary='#46733e', vary_scale=14, bump=0.3, bump_scale=120)
M['cdRidge'] = material('cdRidge', '#e9e5dc', 0.8)
M['cdDoor'] = cavity(material('cdDoor', '#6e3f31', 0.6, vary='#633729', vary_scale=40), 0.02, 0.5)
M['cdCourt'] = cavity(rubble('cdCourt', '#c9c3b6', '#a39d90', 0.9, 0.7, S, vary='#bcb6a9'), 0.02, 0.4)
M['cdFore'] = cavity(rubble('cdFore', '#d2cbbd', '#ada698', 0.7, 0.5, S, vary='#c6bfb1'), 0.02, 0.4)
M['cdLawn'] = material('cdLawn', '#6f9a49', 0.9, vary='#5f8a3e', vary_scale=8, bump=0.4, bump_scale=300)
Z0 = 0.05
CI = (-17.0, -14.0, 17.0, 14.0)                  # the courtyard inside the corridors
CO = (-21.0, -18.0, 21.0, 18.0)                  # the corridors' outer walls


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if CI[0] < mx < CI[2] and CI[1] < my < CI[3]:
        return 1
    if my < CO[1] and (abs(mx) < 13.0 or my > -23.0):
        return 2
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['cdLawn'], M['cdCourt'], M['cdFore']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def stair(x0, x1, yf, yb, z0, z1, n):
    """A flight of n steps rising from the front (yf) to the back (yb), each block running on to the back."""
    for k in range(n):
        y = yf + (yb - yf) * k / n
        K.box('stone', x0, y, x1, yb, z0 - 0.3, z0 + (z1 - z0) * (k + 1) / n)
    for c0, c1 in ((x0 - 0.35, x0), (x1, x1 + 0.35)):
        K.prism_x('granite', c0, c1, [(yf, z0 - 0.3), (yb, z0 - 0.3), (yb, z1 + 0.15), (yf, z0 + 0.15)])


def pillars(xs, ys, z0, h, r, name):
    """Pillars on round stone bases at every (x, y) of the ring xs by ys."""
    k = 0
    for x in xs:
        for y in ys:
            if x in (xs[0], xs[-1]) or y in (ys[0], ys[-1]):
                cylinder(f'{name}{k}', M['cdPost'], r * S, h * S, PL.p(x, y, z0), segs=14)
                lathe(f'{name}Base{k}', M['cdStone'], [(r * 1.7 * S, 0.0), (r * 1.7 * S, 0.2 * S), (r * 1.25 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(x, y, z0 - 0.05), segs=14)
                k += 1


def brackets(ring, z, step=1.1, scale=1.0):
    """The clusters of painted brackets over the beams, round a ring of pillars."""
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(L / step))
        a = math.atan2(by - ay, bx - ax)
        for k in range(n + 1):
            x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            for role, w, d, z0, z1 in (('green', 0.42, 0.95, 0.0, 0.25), ('blue', 0.55, 1.3, 0.25, 0.45), ('green', 0.68, 1.7, 0.45, 0.68), ('green', 0.8, 2.0, 0.68, 0.88)):
                K.turned_box(role, x, y, w * scale, d * scale, z + z0 * scale, z + z1 * scale, a)
        for k in range(n):
            x, y = ax + (bx - ax) * (k + 0.5) / n, ay + (by - ay) * (k + 0.5) / n
            K.turned_box('ochre', x, y, 0.5 * scale, 0.6 * scale, z + 0.06 * scale, z + 0.26 * scale, a)


def beams(ring, z):
    K.band('green', offset_outline(ring, -0.2), z, z + 0.4, 0.38)
    K.band('ochre', offset_outline(ring, -0.2), z + 0.4, z + 0.45, 0.42)
    K.band('green', offset_outline(ring, -0.2), z + 0.45, z + 0.8, 0.45)


# ------------------------------------------------------------------ the two-tier terrace and its stairs
T1, T2 = 1.1, 2.2
K.box('granite', -12.0, 0.0, 12.0, 13.6, -0.5, Z0 + T1)
K.box('granite', -10.0, 2.0, 10.0, 12.8, Z0 + T1 - 0.1, Z0 + T2)
K.band('stone', rect(-12.0, 0.0, 12.0, 13.6), Z0 + T1 - 0.15, Z0 + T1, 0.12)
K.band('stone', rect(-10.0, 2.0, 10.0, 12.8), Z0 + T2 - 0.15, Z0 + T2, 0.12)
for x0, x1 in ((-2.6, -0.8), (0.8, 2.6), (-8.6, -6.8), (6.8, 8.6)):
    stair(x0, x1, -1.6, 0.0, Z0, Z0 + T1, 4)
    stair(x0, x1, 0.4, 2.0, Z0 + T1, Z0 + T2, 4)
for yf, yb, z0, z1 in ((-1.6, 0.0, Z0, Z0 + T1), (0.4, 2.0, Z0 + T1, Z0 + T2)):    # the carved slab between the middle flights
    K.prism_x('stone', -0.8, 0.8, [(yf, z0 - 0.3), (yb, z0 - 0.3), (yb, z1), (yf, z0 + 0.05)])
K.box('stone', -2.6, 0.0, 2.6, 0.4, Z0 + T1 - 0.3, Z0 + T1)

# ------------------------------------------------------------------ Injeongjeon: pillars, doors, beams, brackets, two roofs
FL = Z0 + T2 + 0.35
K.box('stone', -8.4, 3.2, 8.4, 11.8, Z0 + T2 - 0.1, FL)
HX = [-7.5, -4.5, -1.5, 1.5, 4.5, 7.5]
HY = [4.0, 5.75, 7.5, 9.25, 11.0]
CH = 5.0
pillars(HX, HY, FL, CH, 0.32, 'hallPillar')
for a, b in zip(HX, HX[1:]):                                              # the latticed doors on the front, their transoms
    K.box('lattice', a + 0.32, 4.02, b - 0.32, 4.22, FL, FL + 3.9)
    K.box('green', a + 0.32, 4.0, b - 0.32, 4.24, FL + 3.9, FL + CH)
for a, b in zip(HY, HY[1:]):
    for x in (-7.5, 7.5):
        K.box('lattice', x - 0.1, a + 0.32, x + 0.1, b - 0.32, FL, FL + 3.9)
        K.box('green', x - 0.12, a + 0.32, x + 0.12, b - 0.32, FL + 3.9, FL + CH)
K.box('plaster', -7.4, 10.8, 7.4, 11.0, FL, FL + CH)
RING = rect(-7.5, 4.0, 7.5, 11.0)
beams(RING, FL + CH - 0.8)
brackets(RING, FL + CH, step=1.25)
K.box('green', -8.2, 3.3, 8.2, 11.7, FL + CH + 0.86, FL + CH + 1.0)
K.east_roof('roofLow', M['cdTile'], 0.0, 7.5, FL + CH + 1.3, 19.6, 11.6, 12.0, 2.4, 0.7, ridge_h=0.6, roll_r=0.11, roll_step=0.7)
UZ0, UZ1 = FL + CH + 1.0, FL + CH + 4.4                                   # the upper storey
K.box('green', -6.0, 5.3, 6.0, 9.7, UZ0, UZ1)
for x in (-4.5, -1.5, 1.5, 4.5):
    K.opening('lattice', x, 5.3, UZ1 - 1.9, 1.7, 1.0, 0.0, -1.0, 'rect', 0.25)
for x in (-6.0, -3.0, 0.0, 3.0, 6.0):
    K.relief('post', x, 5.3, 0.0, -1.0, -0.1, 0.18, [(-0.22, UZ0), (0.22, UZ0), (0.22, UZ1 - 0.6), (-0.22, UZ1 - 0.6)])
K.opening('lattice', -6.0, 7.5, UZ1 - 1.9, 1.7, 1.0, -1.0, 0.0, 'rect', 0.25)
beams(rect(-6.0, 5.3, 6.0, 9.7), UZ1 - 0.8)
brackets(rect(-6.0, 5.3, 6.0, 9.7), UZ1, step=1.2)
K.east_roof('roofHigh', M['cdTile'], 0.0, 7.5, UZ1 + 1.2, 17.0, 10.6, 9.0, 4.2, 0.9, ridge_h=0.8, roll_r=0.12, roll_step=0.7,
            ends='chiwen', ends_mat=M['cdRidge'], gable=0.5, gable_mat=M['cdGreen'])

# ------------------------------------------------------------------ the courtyard: the royal path, the rank stones
K.box('stone', -1.0, CI[1], 1.0, -1.6, Z0 - 0.2, Z0 + 0.16)
for x0, x1 in ((-2.4, -1.0), (1.0, 2.4)):
    K.box('stone', x0, CI[1], x1, -1.6, Z0 - 0.2, Z0 + 0.07)
for y in range(-12, -1, 2):
    for x in (-4.2, 4.2):
        K.box('stone', x - 0.28, y - 0.2, x + 0.28, y + 0.2, Z0 - 0.1, Z0 + 0.6)

# ------------------------------------------------------------------ the corridors round the courtyard, their walls, pillars and roofs
EZ = Z0 + 0.4 + 3.4                                                       # the corridors' eaves
K.band('stone', rect(CI[0], CI[1], CI[2], CI[3]), Z0 - 0.2, Z0 + 0.4, CO[2] - CI[2])
for x0, y0, x1, y1 in ((CO[0], CO[1], -7.2, CO[1] + 0.3), (7.2, CO[1], CO[2], CO[1] + 0.3), (CO[0], CO[3] - 0.3, CO[2], CO[3]), (CO[0], CO[1], CO[0] + 0.3, CO[3]),
                       (CO[2] - 0.3, CO[1], CO[2], CO[3])):
    K.box('plaster', x0, y0, x1, y1, Z0 + 0.3, EZ)
for (ax, ay), (bx, by), n in (((CO[0], CO[1]), (CO[2], CO[1]), (0.0, -1.0)), ((CO[0], CO[1]), (CO[0], CO[3]), (-1.0, 0.0))):
    for k in range(13):
        t = k / 12
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if abs(x) > 7.5:
            K.relief('post', x, y, n[0], n[1], -0.1, 0.12, [(-0.2, Z0 + 0.3), (0.2, Z0 + 0.3), (0.2, EZ), (-0.2, EZ)])
        tm = (k + 0.5) / 12
        xm, ym = ax + (bx - ax) * tm, ay + (by - ay) * tm
        if k < 12 and abs(xm) > 8.0:
            K.opening('lattice', xm, ym, Z0 + 1.9, 1.1, 0.9, n[0], n[1], 'rect', 0.2)
for k in range(11):                                                       # the pillars open to the courtyard
    x = CI[0] + 0.3 + (CI[2] - CI[0] - 0.6) * k / 10
    for y in (CI[1] + 0.3, CI[3] - 0.3):
        if not (y < 0 and abs(x) < 7.0):
            cylinder(f'corrPillar{k}{y:+.0f}', M['cdPost'], 0.2 * S, 3.4 * S, PL.p(x, y, Z0 + 0.4), segs=10)
for k in range(1, 8):
    y = CI[1] + 0.3 + (CI[3] - CI[1] - 0.6) * k / 8
    for x in (CI[0] + 0.3, CI[2] - 0.3):
        cylinder(f'corrPillarS{k}{x:+.0f}', M['cdPost'], 0.2 * S, 3.4 * S, PL.p(x, y, Z0 + 0.4), segs=10)
K.band('green', rect(CI[0] + 0.3, CI[1] + 0.3, CI[2] - 0.3, CI[3] - 0.3), EZ - 0.45, EZ, 0.2)
# The corridors' roofs as one tiled ring: hollow slopes, hipped at the outer corners where the eaves turn
# up a little, valleys at the inner corners, open over the gate. a runs along a side, d out from its ridge.
RISE, HW, KICK, KL, GATE, RR = 2.0, 2.9, 0.6, 6.0, 6.6, 0.11
LX, LY = (CO[2] + CI[2]) / 2, (CO[3] + CI[3]) / 2                       # the ridges' rectangle
ZE, ZR = EZ - 0.1, EZ - 0.1 + RISE                                       # eaves and ridge


def roof_z(t, a, L, outer):
    z = ZE + RISE * t ** 1.5
    if outer:
        z += KICK * (1 - t) ** 2 * max(0.0, 1 - (L + HW - abs(a)) / KL) ** 2
    return z


def roof_span(t, L, sgn, cut):
    e = L + sgn * HW * (1 - t)
    return {'left': (-e, -GATE), 'right': (GATE, e)}.get(cut, (-e, e))


def roof_slope(bm, rb, L, to_xy, sgn, cut):
    NT, NA = 8, int(2 * (L + HW) / 0.6)
    rows = []
    for j in range(NT + 1):
        t = j / NT
        lo, hi = roof_span(t, L, sgn, cut)
        rows.append([bm.verts.new(PL.p(*to_xy(a, sgn * HW * (1 - t)), roof_z(t, a, L, sgn > 0)))
                     for a in (lo + (hi - lo) * i / NA for i in range(NA + 1))])
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(NA):
            bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    lip = [bm.verts.new(v.co - Vector((0, 0, 0.25 * S))) for v in rows[0]]   # the eave's thickness
    for i in range(NA):
        bm.faces.new((rows[0][i + 1], rows[0][i], lip[i], lip[i + 1]))
    if cut:                                                               # the slope's end under the gate's roof
        a = -GATE if cut == 'left' else GATE
        hub = bm.verts.new(PL.p(*to_xy(a, 0.0), ZE))
        col = [rows[j][-1 if cut == 'left' else 0] for j in range(NT + 1)]
        for v0, v1 in zip(col, col[1:]):
            bm.faces.new((hub, v0, v1))
    k = 0
    while 0.35 + 0.7 * k < L + HW:                                        # the tile rolls down the slope
        for a in (-0.35 - 0.7 * k, 0.35 + 0.7 * k):
            k_a = abs(a)
            if (cut and k_a < GATE + 0.2) or (cut == 'left' and a > 0) or (cut == 'right' and a < 0):
                continue
            if sgn > 0:
                t0, t1 = 0.0, min(0.97, 1 - (k_a - L) / HW - 0.04)
            else:
                t0, t1 = max(0.0, 1 - (L - k_a) / HW + 0.04), 0.97
            if t1 - t0 < 0.05:
                continue
            pts = [PL.p(*to_xy(a, sgn * HW * (1 - t)), roof_z(t, a, L, sgn > 0) + RR * 0.8)
                   for t in (t0 + (t1 - t0) * i / 6 for i in range(7))]
            for p0, p1 in zip(pts, pts[1:]):
                dv = p1 - p0
                rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                bmesh.ops.create_cone(rb, cap_ends=True, segments=6, radius1=RR * S, radius2=RR * S, depth=dv.length,
                                      matrix=Matrix.Translation((p0 + p1) / 2) @ rot)
        k += 1


roof_bm, roll_bm = bmesh.new(), bmesh.new()
for sgn in (1, -1):
    for cut in ('left', 'right'):
        roof_slope(roof_bm, roll_bm, LX, lambda a, d: (a, -(LY + d)), sgn, cut)   # front, either side of the gate
    roof_slope(roof_bm, roll_bm, LX, lambda a, d: (a, LY + d), sgn, None)         # back
    roof_slope(roof_bm, roll_bm, LY, lambda a, d: (-(LX + d), a), sgn, None)      # left
    roof_slope(roof_bm, roll_bm, LY, lambda a, d: (LX + d, a), sgn, None)         # right
finish('corridorRoof', roof_bm, M['cdCorr'], smooth_all=True)
finish('corridorRolls', roll_bm, M['cdCorr'], smooth_all=True)
for x0, x1 in ((-LX - 0.3, -GATE), (GATE, LX + 0.3)):                    # the white ridges
    K.box('ridge', x0, -LY - 0.3, x1, -LY + 0.3, ZR - 0.2, ZR + 0.35)
K.box('ridge', -LX - 0.3, LY - 0.3, LX + 0.3, LY + 0.3, ZR - 0.2, ZR + 0.35)
for x in (-LX, LX):
    K.box('ridge', x - 0.3, -LY - 0.3, x + 0.3, LY + 0.3, ZR - 0.2, ZR + 0.35)
for sx in (-1, 1):                                                        # and down the hips, turning up at the eaves
    for sy in (-1, 1):
        tube(f'corrHip{sx}{sy}', M['cdRidge'], [PL.p(sx * (LX + HW * (1 - t)), sy * (LY + HW * (1 - t)), roof_z(t, LX + HW * (1 - t), LX, True) + 0.18).to_tuple()
                                                for t in (i / 10 for i in range(11))], 0.2 * S)

# ------------------------------------------------------------------ the gate Injeongmun
GY = (CO[1] + CI[1]) / 2
K.box('granite', -7.2, GY - 3.4, 7.2, GY + 3.4, -0.5, Z0 + 0.6)
stair(-2.4, 2.4, GY - 4.6, GY - 3.4, Z0, Z0 + 0.6, 3)
GX = [-5.0, -1.7, 1.7, 5.0]
GYS = [GY - 2.5, GY, GY + 2.5]
pillars(GX, GYS, Z0 + 0.6, 4.2, 0.28, 'gatePillar')
for a, b in zip(GX, GX[1:]):
    K.box('door', a + 0.3, GY - 0.12, b - 0.3, GY + 0.12, Z0 + 0.6, Z0 + 4.2)
    K.box('green', a + 0.3, GY - 0.14, b - 0.3, GY + 0.14, Z0 + 4.2, Z0 + 4.8)
GRING = rect(-5.0, GY - 2.5, 5.0, GY + 2.5)
beams(GRING, Z0 + 4.0)
brackets(GRING, Z0 + 4.8, step=1.15, scale=0.85)
K.box('green', -5.6, GY - 3.1, 5.6, GY + 3.1, Z0 + 5.5, Z0 + 5.62)
K.east_roof('gateRoof', M['cdTile'], 0.0, GY, Z0 + 5.9, 15.0, 9.6, 7.0, 3.2, 0.7, ridge_h=0.6, roll_r=0.11, roll_step=0.7,
            ends='chiwen', ends_mat=M['cdRidge'], gable=0.5, gable_mat=M['cdGreen'])

# ------------------------------------------------------------------ trees behind and in the forecourt, people
for k, (x, y, h, r, mat) in enumerate(((-15.0, 22.5, 9.0, 3.0, 'leafDark'), (-4.0, 24.5, 10.0, 3.2, 'leaf'), (8.0, 23.5, 9.5, 3.0, 'leafDark'),
                                       (16.5, 21.0, 8.5, 2.8, 'leaf'), (-23.0, 12.0, 8.0, 2.6, 'leaf'), (-14.0, -23.0, 6.5, 2.4, 'leaf'), (14.0, -23.0, 6.5, 2.4, 'leafDark'))):
    tree(f'tree{k}', *PL.xy(x, y), h=h * S, r=r * S, mat=mat, z=PL.p(0, 0, Z0).z)


def pine(name, x, y, h, spread, seed):
    r = random.Random(seed)
    lean = r.uniform(-0.6, 0.6)
    top = (x + lean, y + r.uniform(-0.4, 0.4), Z0 + h)
    tube(name + 'Trunk', M['cdBark'], [PL.p(x, y, Z0 - 0.2).to_tuple(), PL.p(x + lean * 0.3, y, Z0 + h * 0.45).to_tuple(), PL.p(*top).to_tuple()], 0.24 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7 + r.uniform(-0.3, 0.3)
        zz = Z0 + h * r.uniform(0.5, 0.9)
        ex, ey = top[0] + math.cos(a) * spread * r.uniform(0.3, 0.55), top[1] + math.sin(a) * spread * r.uniform(0.3, 0.55)
        tube(f'{name}Branch{j}', M['cdBark'], [PL.p(x + lean * (zz - Z0) / h, y, zz - 0.6).to_tuple(), PL.p(ex, ey, zz).to_tuple()], 0.08 * S)
        K.blob('pine', ex, ey, zz + 0.25, spread * r.uniform(0.42, 0.5), 0.45)
    K.blob('pine', top[0], top[1], top[2], spread * 0.5, 0.48)


PINES = ((-24.5, -12.5, 7.0), (-26.5, -9.5, 6.2), (-24.2, -7.2, 5.6), (-25.0, 5.5, 6.8), (-26.6, 8.5, 6.0),     # in tidy groups on the green at the sides
         (24.5, -11.5, 7.2), (26.5, -8.5, 6.4), (24.2, -5.8, 5.8), (25.0, 5.0, 7.0), (26.6, 8.0, 6.2), (24.6, 10.8, 6.6))
for k, (x, y, h) in enumerate(PINES):
    pine(f'pine{k}', x, y, h, 2.5, 940 + k)
SPOTS = [(-3.0, -2.5, Z0), (5.5, -3.0, Z0), (-8.0, -1.0, Z0), (10.0, -4.5, Z0), (2.0, 1.0, Z0 + T1), (-5.0, 2.8, Z0 + T2), (0.5, -22.0, Z0), (-4.5, -25.0, Z0),
         (6.0, -21.0, Z0), (-9.0, -21.5, Z0)]
K.people(SPOTS, PL.people_scale(), seed=940)
K.build({'granite': M['cdGranite'], 'stone': M['cdStone'], 'post': M['cdPost'], 'green': M['cdGreen'], 'blue': M['cdBlue'], 'ochre': M['cdOchre'],
         'lattice': M['cdLattice'], 'plaster': M['cdPlaster'], 'tile': M['cdTile'], 'ridge': M['cdRidge'], 'door': M['cdDoor'], 'pine': M['cdPine']})

# turned so the gate and the hall face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('changdeokgung')
