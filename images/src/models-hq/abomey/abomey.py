# The Royal Palaces of Abomey, Benin, in the high-quality look (hq.py, parts.py), laid out in metres: a
# palace hall of the kings of Dahomey standing for the site. The long hall of red earth laid in courses,
# under its great hipped roof of thatch laid in overlapping courses with a bound ridge, its eaves thick;
# in front, the gallery on its raised floor: square earthen piers, each with a bas-relief in a framed,
# recessed panel (the kings' emblems in raised, painted figures: Glele's lion, Behanzin's shark, Ghezo's
# buffalo, a bird, Agaja's ship, a chameleon, crossed blades), carved wooden posts between them, the
# wall plate on top, the doorways in the shade behind. Before it the palace's earthen enclosure wall in
# courses, buttressed, capped with thatch, its outer face set with more bas-relief panels, and the gate
# house in it under its own roof of thatch; a round tomb house of earth under a cone of thatch in tiers,
# with a pot on its point and pots at its door; the courtyard of beaten red earth, its sandy paths; shade
# trees of branching trunks and leafy crowns, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P abomey.py -- abomey-1024.png 1024 abomey.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5509)
PL = Plan(0.08, origin=(0.0, 0.5))
S = PL.S


def coursed_thatch(name, light, dark, course):
    """Thatch (hq.py's straws streaking down the slope) with its courses pressed in as bands `course`
    metres apart, the two bumps chained so both show."""
    mat = thatch(name, light, dark, scale=80.0, streak=12.0)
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


M['abWall'] = cavity(banded(material('abWall', '#b4673c', 0.92, vary='#9b5631', vary_scale=7, bump=0.5, bump_scale=170), 'Z', 0.314 / (0.5 * S), strength=0.3), 0.03, 0.45)
M['abPlaster'] = cavity(material('abPlaster', '#a3582f', 0.85, vary='#97512c', vary_scale=9, bump=0.25, bump_scale=260), 0.02, 0.5)
M['abFloor'] = cavity(material('abFloor', '#8c4b2c', 0.8, vary='#7f4428', vary_scale=10, bump=0.25, bump_scale=220), 0.02, 0.5)
M['abYard'] = material('abYard', '#bb7d50', 0.96, vary='#a2663e', vary_scale=9, bump=0.7, bump_scale=480)
M['abPath'] = material('abPath', '#d3ab84', 0.95, vary='#c29a72', vary_scale=12, bump=0.5, bump_scale=520)
M['abGrass'] = material('abGrass', '#8e9e4e', 0.92, vary='#76883f', vary_scale=7, bump=0.5, bump_scale=300)
M['abThatch'] = coursed_thatch('abThatch', '#c9a86b', '#86683e', 0.32)
M['abWood'] = material('abWood', '#5b3f29', 0.8, vary='#4b3321', vary_scale=40, bump=0.2, bump_scale=300)
M['abBark'] = material('abBark', '#6a5642', 0.9, vary='#5a4837', vary_scale=30, bump=0.4, bump_scale=300)
M['abLeaf'] = material('abLeaf', '#4f8236', 0.85, vary='#5d9140', vary_scale=12, bump=0.3, bump_scale=110)
M['abLeafDark'] = material('abLeafDark', '#3c6a2b', 0.85, vary='#477732', vary_scale=12, bump=0.3, bump_scale=110)
M['abPot'] = material('abPot', '#9a5234', 0.75, vary='#8a4a2f', vary_scale=20)
PAINT = {'pWhite': '#f0e9da', 'pEarth': '#cf9466', 'pBlue': '#2f5f9e', 'pYellow': '#e2ad35', 'pBlack': '#2c2622', 'pOchre': '#d49a45'}
for key, colour in PAINT.items():
    M[key] = cavity(material(key, colour, 0.7), 0.015, 0.6)
Z0 = 0.05

# ------------------------------------------------------------------ the layout
HX, HY0, HY1 = 11.0, 0.0, 9.0              # the hall's walls
PY0, PY1 = -3.1, -2.3                      # the gallery's piers, front and back
ZF = Z0 + 0.45                             # the gallery's floor
ZT = Z0 + 3.1                              # the piers' tops
ZE = ZT + 0.85                             # the eaves
FY = -13.2                                 # the enclosure wall's line
FX0, FX1 = -9.6, 4.8                       # its ends
GX = -3.2                                  # the gate
FH = Z0 + 3.3                              # the wall's top
TX, TY = 11.6, -9.2                        # the round tomb house
DOOR = math.radians(-112.0)                # the way its door faces
PATHS = [((GX, -21.0), (GX, -12.5), 1.25), ((GX, -12.5), (-1.0, -4.6), 1.1), ((-11.5, -4.7), (11.5, -4.7), 0.75),
         ((2.0, -6.0), (TX + 2.2 * math.cos(DOOR), TY + 2.2 * math.sin(DOOR)), 0.8)]


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if any(seg_dist(mx, my, *a, *b) < w for a, b, w in PATHS):
        return 2
    if my < FY - 0.45 or PL.r(mx, my) > 17.2:
        return 0
    return 1


land = ground_tile(lambda x, y: Z0 * S, [M['abGrass'], M['abYard'], M['abPath']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ helpers: thatch in courses, the bas-relief panels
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


def rect_ring(cx, cy, a, b, z):
    return [(cx - a, cy - b, z), (cx + a, cy - b, z), (cx + a, cy + b, z), (cx - a, cy + b, z)]


def thatch_hip(cx, cy, a, b, ze, rise, tiers, lip=0.3, th=0.4):
    """A hipped roof of thatch (a x b half sizes at the eaves, ze high, the ridge `rise` above) laid in
    overlapping courses, each course's thick foot standing out over the one below; a bound roll of
    thatch along the ridge."""
    def at(t):
        return a - b * t, max(b - b * t, 0.06), ze + rise * t
    top = 0.9
    for i in range(tiers + 1):
        a0, b0, z0 = at(top * i / tiers)
        out = lip * (1.0 - 0.45 * i / tiers)
        if i < tiers:
            a1, b1, z1 = at(top * (i + 1) / tiers)
            end = rect_ring(cx, cy, a1 + 0.03, b1 + 0.03, z1 + 0.08)
        else:
            end = rect_ring(cx, cy, a - b + 0.15, 0.12, ze + rise + 0.2)
        loft('thatch', [rect_ring(cx, cy, a0 + out, b0 + out, z0 - th), rect_ring(cx, cy, a0 + out, b0 + out, z0), end])
    if a - b > 0.5:
        K.prism_x('thatch', cx - (a - b) - 0.45, cx + (a - b) + 0.45,
                  [(cy + 0.42 * math.cos(math.pi * k / 4), ze + rise + 0.2 + 0.32 * math.sin(math.pi * k / 4)) for k in range(8)])


def thatch_cone(name, x, y, r, ze, h, tiers, lip=0.28, th=0.38):
    """A round roof of thatch in tiers, r wide at the eaves (ze high), its point h above them."""
    def at(t):
        return r * (1.0 - t), ze + h * t
    prof = [(r * 0.6, ze - th)]
    top = 0.88
    for i in range(tiers):
        r0, z0 = at(top * i / tiers)
        r1, z1 = at(top * (i + 1) / tiers)
        out = lip * (1.0 - 0.4 * i / tiers)
        prof += [(r0 + out, z0 - th), (r0 + out, z0), (r1 + 0.04, z1 + 0.06)]
    rt, zt = at(top)
    prof += [(rt + 0.2, zt - 0.25), (rt + 0.2, zt), (0.12, ze + h + 0.15), (0.0, ze + h + 0.2)]
    lathe(name, M['abThatch'], [(rr * S, zz * S) for rr, zz in prof], PL.p(x, y, 0.0), segs=48)


def E(cu, cv, ru, rv, n=16):
    return [(cu + ru * math.cos(2 * math.pi * k / n), cv + rv * math.sin(2 * math.pi * k / n)) for k in range(n)]


def B(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def stroke(u0, v0, u1, v1, w):
    L = math.hypot(u1 - u0, v1 - v0)
    pu, pv = -(v1 - v0) / L * w / 2, (u1 - u0) / L * w / 2
    return [(u0 + pu, v0 + pv), (u1 + pu, v1 + pv), (u1 - pu, v1 - pv), (u0 - pu, v0 - pv)]


def arc(cu, cv, ro, ri, a0, a1, n=12):
    outer = [(cu + ro * math.cos(a0 + (a1 - a0) * k / n), cv + ro * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(cu + ri * math.cos(a0 + (a1 - a0) * k / n), cv + ri * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n, -1, -1)]
    return outer + inner


# the figures, in a panel's square (u across from -0.5 to 0.5, v up from 0 to 1), facing right
FIGS = {
    'lion': [E(-0.05, 0.5, 0.27, 0.12), E(0.25, 0.58, 0.14, 0.15), E(0.36, 0.55, 0.07, 0.06),
             B(-0.27, 0.18, -0.19, 0.46), B(-0.14, 0.18, -0.06, 0.44), B(0.06, 0.18, 0.14, 0.44), B(0.17, 0.18, 0.25, 0.48),
             stroke(-0.3, 0.52, -0.43, 0.72, 0.05), E(-0.43, 0.74, 0.045, 0.05)],
    'shark': [E(0.02, 0.5, 0.32, 0.11), [(-0.26, 0.5), (-0.46, 0.73), (-0.37, 0.5)], [(-0.26, 0.5), (-0.37, 0.5), (-0.46, 0.27)],
              [(-0.08, 0.58), (0.1, 0.58), (-0.1, 0.79)], [(0.0, 0.42), (0.12, 0.42), (-0.03, 0.32)]],
    'buffalo': [E(-0.04, 0.5, 0.27, 0.14), E(0.29, 0.5, 0.1, 0.09), [(0.22, 0.56), (0.15, 0.76), (0.26, 0.6)], [(0.33, 0.57), (0.45, 0.73), (0.36, 0.6)],
                B(-0.26, 0.18, -0.18, 0.44), B(-0.13, 0.18, -0.05, 0.42), B(0.06, 0.18, 0.14, 0.42), B(0.16, 0.18, 0.24, 0.46),
                stroke(-0.3, 0.52, -0.36, 0.3, 0.045)],
    'bird': [E(0.0, 0.47, 0.2, 0.1), [(-0.1, 0.52), (0.14, 0.54), (-0.04, 0.85)], E(0.21, 0.6, 0.075, 0.075), [(0.27, 0.63), (0.41, 0.59), (0.27, 0.56)],
             [(-0.17, 0.46), (-0.43, 0.59), (-0.39, 0.39)], B(-0.05, 0.2, -0.01, 0.4), B(0.05, 0.2, 0.09, 0.4)],
    'ship': [[(-0.42, 0.36), (0.42, 0.36), (0.32, 0.2), (-0.32, 0.2)], B(-0.025, 0.36, 0.025, 0.87), [(0.05, 0.42), (0.05, 0.84), (0.34, 0.46)],
             [(-0.05, 0.46), (-0.05, 0.8), (-0.29, 0.5)], [(0.025, 0.87), (0.16, 0.83), (0.025, 0.79)]],
    'chameleon': [E(-0.02, 0.5, 0.25, 0.1), [(0.2, 0.43), (0.41, 0.51), (0.2, 0.6)], [(-0.15, 0.58), (0.12, 0.58), (-0.02, 0.68)],
                  B(-0.18, 0.26, -0.12, 0.44), B(0.1, 0.26, 0.16, 0.44), arc(-0.31, 0.4, 0.13, 0.07, math.pi * 0.5, math.pi * 2.2)],
    'blades': [stroke(-0.32, 0.18, 0.32, 0.86, 0.08), stroke(0.32, 0.18, -0.32, 0.86, 0.08), E(0.0, 0.52, 0.13, 0.13), E(0.0, 0.52, 0.06, 0.06)],
}
LOOK = [('lion', 'pBlue', 'pYellow'), ('shark', 'pEarth', 'pBlue'), ('buffalo', 'pWhite', 'pBlack'), ('bird', 'pEarth', 'pWhite'),
        ('ship', 'pWhite', 'pBlue'), ('chameleon', 'pEarth', 'pYellow'), ('blades', 'pOchre', 'pBlack')]


def panel(x, y, nx, ny, zc, w, h, look, flip=1.0):
    """A bas-relief: a recessed panel painted `bg`, framed by a raised moulding of earth, its figure
    standing out of it in relief, painted."""
    fig, bg, col = look
    f = 0.13
    hw, hh = w / 2, h / 2
    for bar_ in (B(-hw - f, zc - hh - f, -hw, zc + hh + f), B(hw, zc - hh - f, hw + f, zc + hh + f),
                 B(-hw, zc + hh, hw, zc + hh + f), B(-hw, zc - hh - f, hw, zc - hh)):
        K.relief('plaster', x, y, nx, ny, -0.08, 0.14, bar_)
    K.relief(bg, x, y, nx, ny, -0.08, 0.03, B(-hw - f / 2, zc - hh - f / 2, hw + f / 2, zc + hh + f / 2))
    for i, piece in enumerate(FIGS[fig]):
        K.relief(col, x, y, nx, ny, 0.0, 0.1 + 0.006 * i, [(flip * u * w * 0.92, zc + (v - 0.5) * h * 0.92) for u, v in piece])


# ------------------------------------------------------------------ the hall: its walls of earth in courses, the gallery's piers and posts, the roof
K.box('wall', -HX, HY0, HX, HY1, Z0 - 0.3, ZE - 0.1)
K.box('floor', -HX - 0.5, PY0 - 0.55, HX + 0.5, HY0 + 0.05, Z0 - 0.3, ZF)                  # the gallery's raised floor
K.box('plaster', -HX - 0.65, PY0 - 0.85, HX + 0.65, PY0 - 0.5, Z0 - 0.3, Z0 + 0.22)        # its step
PW = 1.7
XS = [-HX + PW / 2 + k * (2 * HX - PW) / 6 for k in range(7)]
for k, x in enumerate(XS):
    K.box('wall', x - PW / 2, PY0, x + PW / 2, PY1, ZF - 0.05, ZT)
    K.box('plaster', x - PW / 2 - 0.08, PY0 - 0.08, x + PW / 2 + 0.08, PY1 + 0.08, ZF - 0.05, ZF + 0.3)
    K.box('plaster', x - PW / 2 - 0.06, PY0 - 0.06, x + PW / 2 + 0.06, PY1 + 0.06, ZT - 0.3, ZT)
    panel(x, PY0, 0.0, -1.0, ZF + 1.3, 1.12, 1.22, LOOK[k], 1.0 if k < 3 else -1.0)
K.box('wood', -HX - 0.4, PY0 - 0.05, HX + 0.4, PY1 + 0.05, ZT, ZT + 0.32)                 # the wall plate on the piers
for x0, x1 in zip(XS, XS[1:]):                                                            # the carved posts between them
    x, y = (x0 + x1) / 2, (PY0 + PY1) / 2
    cylinder(f'post{x:.1f}', M['abWood'], 0.13 * S, (ZT - ZF) * S, PL.p(x, y, ZF), segs=10)
    for z in (ZF + 0.5, ZF + 1.6, ZT - 0.45):
        cylinder(f'collar{x:.1f}_{z:.1f}', M['abWood'], 0.18 * S, 0.14 * S, PL.p(x, y, z), segs=10)
    K.box('wood', x - 0.3, y - 0.22, x + 0.3, y + 0.22, ZT - 0.22, ZT + 0.01)
    K.opening('door', x, HY0, ZF, 1.05, 2.0, 0.0, -1.0, 'rect', 0.3)                      # the doorways behind, in the shade
for y in (1.0, 4.5, 8.0):                                                                 # buttresses at the hall's ends
    for sx in (-1, 1):
        K.side_prism('wall', sx * HX, y, sx, 0.0, 0.9, [(-0.1, Z0 - 0.3), (1.0, Z0 - 0.3), (1.0, Z0 + 0.3), (0.25, ZE - 1.0), (-0.1, ZE - 1.0)])
thatch_hip(0.0, (PY0 - 0.85 + HY1 + 1.2) / 2, HX + 1.45, (HY1 + 1.2 - PY0 + 0.85) / 2, ZE, 5.4, 6)

# ------------------------------------------------------------------ the enclosure wall in front: earth in courses, buttressed, capped with thatch; the gate house
count = 0
for x0, x1 in ((FX0, GX - 1.9), (GX + 1.9, FX1)):
    K.box('wall', x0, FY - 0.45, x1, FY + 0.45, Z0 - 0.3, FH)
    K.box('plaster', x0 - 0.1, FY - 0.6, x1 + 0.1, FY + 0.6, Z0 - 0.3, Z0 + 0.35)           # its foot
    K.prism_x('thatch', x0 - 0.15, x1 + 0.15, [(FY - 0.85, FH - 0.15), (FY + 0.85, FH - 0.15), (FY + 0.85, FH + 0.05), (FY, FH + 0.75), (FY - 0.85, FH + 0.05)])
    n = max(1, round((x1 - x0) / 3.2))
    for k in range(n + 1):
        x = x0 + 0.5 + (x1 - x0 - 1.0) * k / n
        K.side_prism('wall', x, FY - 0.45, 0.0, -1.0, 0.75, [(-0.1, Z0 - 0.3), (1.1, Z0 - 0.3), (1.1, Z0 + 0.3), (0.3, FH - 0.55), (-0.1, FH - 0.55)])
        if k < n:
            panel(x + (x1 - x0 - 1.0) / n / 2, FY - 0.45, 0.0, -1.0, Z0 + 1.75, 1.15, 1.2, LOOK[(count * 3 + 1) % len(LOOK)], 1.0 if count % 2 else -1.0)
            count += 1
K.box('wall', GX - 2.0, FY - 0.9, GX + 2.0, FY + 1.5, Z0 - 0.3, Z0 + 3.7)
K.box('plaster', GX - 2.1, FY - 1.0, GX + 2.1, FY + 1.6, Z0 - 0.3, Z0 + 0.35)
K.opening('shade', GX, FY - 0.9, Z0, 1.9, 2.7, 0.0, -1.0, 'rect', 0.3)
K.opening('shade', GX, FY + 1.5, Z0, 1.9, 2.7, 0.0, 1.0, 'rect', 0.3)
K.relief('plaster', GX, FY - 0.9, 0.0, -1.0, -0.05, 0.12, [(-1.25, Z0), (-0.95, Z0), (-0.95, Z0 + 2.7), (0.95, Z0 + 2.7), (0.95, Z0), (1.25, Z0),
                                                         (1.25, Z0 + 3.0), (-1.25, Z0 + 3.0)])
K.box('wood', GX - 1.2, FY - 1.08, GX + 1.2, FY - 0.9, Z0 + 2.72, Z0 + 2.95)
K.prism_x('thatch', GX - 2.6, GX + 2.6, [(FY - 1.75, Z0 + 3.45), (FY + 2.35, Z0 + 3.45), (FY + 2.35, Z0 + 3.7), (FY + 0.3, Z0 + 4.75), (FY - 1.75, Z0 + 3.7)])
K.prism_x('thatch', GX - 2.75, GX + 2.75, [(FY + 0.3 + 0.4 * math.cos(math.pi * k / 4), Z0 + 4.7 + 0.28 * math.sin(math.pi * k / 4)) for k in range(8)])

# ------------------------------------------------------------------ the round tomb house, its cone of thatch in tiers, the pots
cylinder('tombFoot', M['abPlaster'], 2.25 * S, 0.65 * S, PL.p(TX, TY, Z0 - 0.3), segs=48)
cylinder('tombWall', M['abWall'], 2.0 * S, 2.75 * S, PL.p(TX, TY, Z0 - 0.3), segs=48)
thatch_cone('tombRoof', TX, TY, 2.75, Z0 + 2.2, 3.6, 3)
lathe('tombPot', M['abPot'], [(0.0, 0.0), (0.3 * S, 0.12 * S), (0.42 * S, 0.4 * S), (0.3 * S, 0.68 * S), (0.18 * S, 0.76 * S), (0.22 * S, 0.84 * S), (0.0, 0.84 * S)],
      PL.p(TX, TY, Z0 + 2.2 + 3.6 + 0.1), segs=20, smooth=True)
cd, sd = math.cos(DOOR), math.sin(DOOR)
K.opening('door', TX + 2.0 * cd, TY + 2.0 * sd, Z0 + 0.1, 0.9, 1.6, cd, sd, 'rect', 0.4)
for s in (-1, 1):
    a = DOOR + s * 0.6
    panel(TX + 2.0 * math.cos(a), TY + 2.0 * math.sin(a), math.cos(a), math.sin(a), Z0 + 1.2, 0.62, 0.7, LOOK[2 if s < 0 else 0], -s)
for k, (u, r_) in enumerate(((-1.3, 0.45), (-1.85, 0.35), (1.35, 0.4))):
    px, py = TX + 2.0 * cd - sd * u + cd * 0.7, TY + 2.0 * sd + cd * u + sd * 0.7
    lathe(f'pot{k}', M['abPot'], [(0.0, 0.0), (r_ * 0.6 * S, 0.0), (r_ * S, r_ * 0.7 * S), (r_ * 0.75 * S, r_ * 1.3 * S), (r_ * 0.55 * S, r_ * 1.45 * S),
                                  (r_ * 0.62 * S, r_ * 1.55 * S), (0.0, r_ * 1.5 * S)], PL.p(px, py, Z0 - 0.05), segs=16, smooth=True)


# ------------------------------------------------------------------ shade trees: branching trunks, crowns of leaves
def shade_tree(name, x, y, h, spread, seed):
    r = random.Random(seed)
    fork = PL.p(x + 0.15, y - 0.1, Z0 + h * 0.36)
    tube(name + 'Trunk', M['abBark'], [PL.p(x, y, Z0 - 0.2).to_tuple(), PL.p(x + 0.1, y, Z0 + h * 0.2).to_tuple(), fork.to_tuple()], 0.32 * S)
    crowns = [bmesh.new(), bmesh.new()]
    for j in range(4):
        a = 2 * math.pi * j / 4 + r.uniform(-0.4, 0.4)
        ex, ey, ez = x + math.cos(a) * spread * 0.55, y + math.sin(a) * spread * 0.55, Z0 + h * r.uniform(0.66, 0.76)
        tube(f'{name}Branch{j}', M['abBark'], [fork.to_tuple(), PL.p(x + math.cos(a) * spread * 0.3, y + math.sin(a) * spread * 0.3, Z0 + h * 0.56).to_tuple(),
                                                PL.p(ex, ey, ez - 0.3).to_tuple()], 0.12 * S)
        for i in range(4):
            q = PL.p(ex + r.uniform(-0.7, 0.7), ey + r.uniform(-0.7, 0.7), ez + r.uniform(-0.5, 0.9))
            bmesh.ops.create_icosphere(crowns[(i + j) % 2], subdivisions=2, radius=spread * r.uniform(0.33, 0.42) * S, matrix=Matrix.Translation(q))
    for i in range(4):
        q = PL.p(x + r.uniform(-0.9, 0.9), y + r.uniform(-0.9, 0.9), Z0 + h * r.uniform(0.8, 0.92))
        bmesh.ops.create_icosphere(crowns[i % 2], subdivisions=2, radius=spread * 0.44 * S, matrix=Matrix.Translation(q))
    finish(name + 'Leaf', crowns[0], M['abLeaf'], smooth_all=True)
    finish(name + 'LeafDark', crowns[1], M['abLeafDark'], smooth_all=True)


for k, (x, y, h, sp) in enumerate(((-13.5, 7.0, 9.5, 3.0), (13.0, 8.0, 10.0, 3.0), (14.6, -1.5, 7.0, 2.3), (-14.0, -5.0, 7.5, 2.4))):
    shade_tree(f'shade{k}', x, y, h, sp, 5509 + k)
K.people([(GX - 1.6, -15.6, Z0), (GX + 1.3, -15.0, Z0), (GX + 0.3, -10.8, Z0), (-1.6, -7.6, Z0), (3.0, -6.6, Z0), (7.5, -5.6, Z0),
          (2.0, -1.6, ZF), (-6.3, -1.4, ZF), (9.2, -11.2, Z0), (-8.0, -6.0, Z0)], PL.people_scale() * 0.85, seed=5509)
K.build({'wall': M['abWall'], 'plaster': M['abPlaster'], 'floor': M['abFloor'], 'thatch': M['abThatch'], 'wood': M['abWood'],
         'door': M['door'], 'shade': M['shadow'], 'glass': M['shadow'], **{key: M[key] for key in PAINT}})

# turned so the hall's gallery and the wall's panels face the camera
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('abomey')
