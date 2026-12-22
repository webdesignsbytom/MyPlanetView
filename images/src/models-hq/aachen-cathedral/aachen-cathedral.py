# Aachen Cathedral in the high-quality look (hq.py, parts.py), laid out in metres (drawn nearer together):
# Charlemagne's Palatine Chapel in its warm coursed stone: the sixteen-sided ambulatory on its blue-stone
# plinth, its two storeys of round-arched windows between corner lesenes, the string course and the
# cornice, its coursed slate roof rising to the octagon; the octagon with its pilasters, its tall
# round-arched windows with their glazing bars under their archivolts, the moulded cornice, the eight stone gables with their
# coping, crockets, finials and round windows, the slate roof folding between them, the eight-sided slate
# dome with its lead ribs and the lantern with its arched openings, bell cap, ball and cross. To the east
# the Gothic choir, the "glass house": its thirteen leaded windows twenty-odd metres tall with four lights,
# transoms and a tracery oculus, the blind arcading under them, the stepped buttresses rising to piers
# with crocketed pinnacles, the traceried gables (wimpergs) over every window and the balustrade along the
# eaves, the steep coursed slate roof with its dormers, its stone west gable and the open ridge turret
# with its spirelet and cross. To the west the tower: the Carolingian westwork with the bronze doors in
# their round arches and the two round stair turrets under slate cones, the Gothic storeys with their
# clasping buttresses, string courses and two-light windows, the balustrade and corner pinnacles, the
# belfry with its louvred openings, four crocketed gables with roses, and the slate needle spire with its
# ball and cross. The Hungarian Chapel with its pilasters, windows, portal and ribbed green copper dome on
# its windowed drum; the Gothic chapel against the choir with its buttresses, windows and crocketed
# gable; the cloister round its lawn, its traceried arcades, buttresses and coursed roofs. The cobbled
# square with its paved forecourt, lamps, trees and people. The statues on the choir's buttresses are
# sculpture and are left out. The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P aachen-cathedral.py -- aachen-cathedral-1024.png 1024 aachen-cathedral.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(805)
PL = Plan(0.036, origin=(8.5, -4.0))
S = PL.S

M['acOct'] = cavity(ashlar('acOct', '#dccdab', '#c9b995', '#d1c29f', 1.3, 0.55, S), 0.03, 0.5)
M['acStone'] = cavity(ashlar('acStone', '#d3cab5', '#bfb59f', '#c9c0aa', 1.4, 0.6, S), 0.03, 0.5)
M['acTrim'] = cavity(material('acTrim', '#e9e1cf', 0.7, vary='#dcd3be', vary_scale=14, bump=0.08, bump_scale=180), 0.02, 0.5)
M['acBlue'] = cavity(ashlar('acBlue', '#7f807d', '#6d6d6a', '#767774', 1.2, 0.55, S), 0.02, 0.5)
M['acSlate'] = cavity(banded(material('acSlate', '#4b5664', 0.55, vary='#414b58', vary_scale=14, bump=0.12, bump_scale=220), 'Z', 0.314 / (0.45 * S), strength=0.3), 0.02, 0.55)
M['acLead'] = material('acLead', '#9da3a6', 0.45, vary='#8f9598', vary_scale=10, metallic=0.3)
M['acGlass'] = ashlar('acGlass', '#41566b', '#2c343d', '#4f657b', 0.45, 0.6, S, rough=0.3)
M['acShade'] = material('acShade', '#2c2926', 0.85)
M['acLouvre'] = banded(material('acLouvre', '#4a3b2e', 0.8, vary='#3e3126', vary_scale=20), 'Z', 0.314 / (0.35 * S), strength=0.7)
M['acCopper'] = banded(material('acCopper', '#6ea58e', 0.5, vary='#5e957e', vary_scale=12, metallic=0.2), 'Z', 0.314 / (0.5 * S), strength=0.25)
M['acCopperRib'] = material('acCopperRib', '#5a8f79', 0.5, metallic=0.2)
M['acIron'] = material('acIron', '#2e3134', 0.5, metallic=0.6)
M['acLampGlass'] = material('acLampGlass', '#f4e7c4', 0.3)
M['acCobble'] = masonry('acCobble', '#a49b8e', '#776f63', scale=105.0, vary='#958b7e')
M['acSlab'] = ashlar('acSlab', '#cdc6b8', '#a49c8e', '#c2bbad', 1.0, 0.7, S)
M['acLawn'] = material('acLawn', '#5f9f3c', 0.85, vary='#6cab46', vary_scale=12, bump=0.25, bump_scale=300)

KX0, KX1, KY0, KY1 = 9.0, 31.0, -36.0, -20.0          # the cloister


# ------------------------------------------------------------------ the ground: cobbles, the paved forecourt and walk, the cloister's lawn
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if KX0 + 3.8 < X < KX1 - 3.8 and KY0 + 3.8 < Y < KY1 - 3.8:
        return 2
    if PL.r(X, Y) > PL.reach - 3.0:
        return 0
    if (X < -26.0 and abs(Y) < 7.5) or (-34.0 < Y < -26.0 and -24.0 < X < 6.0) or (-26.0 <= Y < -10.0 and -16.0 < X < -12.0):
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['acCobble'], M['acSlab'], M['acLawn']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ngon(n, r, a0=0.0, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def circle(r, zc, n=20):
    return [(r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def klathe(role, x, y, z0, prof, segs=16):
    """A solid of revolution in a role's mesh, from (radius, height) pairs in metres, bottom to top."""
    bm = K.bm(role)
    rings = []
    for r, z in prof:
        if r < 1e-4:
            rings.append([bm.verts.new(PL.p(x, y, z0 + z))] * segs)
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z0 + z)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            face = []
            for v in (a[k], a[j], b[j], b[k]):
                if v not in face:
                    face.append(v)
            if len(face) > 2:
                bm.faces.new(face)
    if prof[0][0] >= 1e-4:
        bm.faces.new(list(reversed(rings[0])))
    if prof[-1][0] >= 1e-4:
        bm.faces.new(rings[-1])


def blind(x, y, nx, ny, z, w, h, shape='pointed'):
    """A blind arch in relief on a wall."""
    K.relief('trim', x, y, nx, ny, -0.1, 0.2, [(u, z + v) for u, v in K.arch_band(w, h, w + 0.5, h + 0.3, shape)])


def gable(x, y, nx, ny, w, z, rise, wall='stone', d0=-0.3, d1=0.3, oculus=0.0):
    """A gable on a wall: its stone triangle, the coping up its rakes with crockets, a finial on top; with
    `oculus` a round window of that width in it, its stone rim and a cross of tracery."""
    hw = w / 2
    K.relief(wall, x, y, nx, ny, d0, d1, [(-hw, z), (hw, z), (0.0, z + rise)])
    K.relief('trim', x, y, nx, ny, d0 - 0.05, d1 + 0.12, [(-hw - 0.15, z), (-hw + 0.65, z), (0.0, z + rise - 0.75), (hw - 0.65, z), (hw + 0.15, z), (0.0, z + rise + 0.4)])
    for f in (0.2, 0.4, 0.6, 0.8):
        for s in (-1, 1):
            u = s * (hw + 0.1) * (1 - f)
            K.blob('trim', x - ny * u + nx * (d1 + 0.05), y + nx * u + ny * (d1 + 0.05), z + (rise + 0.3) * f + 0.3, 0.3)
    K.blob('trim', x, y, z + rise + 0.9, 0.45, 1.7)
    if oculus:
        zc = z + rise * 0.36
        K.relief('trim', x, y, nx, ny, d1 - 0.1, d1 + 0.15, circle(oculus * 0.65, zc))
        K.relief('glass', x, y, nx, ny, d1 - 0.1, d1 + 0.22, circle(oculus * 0.5, zc))
        K.relief('trim', x, y, nx, ny, d1 - 0.1, d1 + 0.27, [(-0.09, zc - oculus * 0.5), (0.09, zc - oculus * 0.5), (0.09, zc + oculus * 0.5), (-0.09, zc + oculus * 0.5)])
        K.relief('trim', x, y, nx, ny, d1 - 0.1, d1 + 0.26, [(-oculus * 0.5, zc - 0.09), (oculus * 0.5, zc - 0.09), (oculus * 0.5, zc + 0.09), (-oculus * 0.5, zc + 0.09)])


def tall_window(x, y, nx, ny, z, w, h, lights):
    """A Gothic window of the choir: mullions, a tracery oculus, and two transoms of tracery across it."""
    K.gothic_window(x, y, z, w, h, nx, ny, lights=lights, frame='trim', glass='glass', depth=0.35)
    for t in (0.34, 0.64):
        K.opening('trim', x, y, z + h * t, w, 0.24, nx, ny, 'rect', 0.49)


# ------------------------------------------------------------------ the sixteen-sided ambulatory
AR, AZ = 15.8, 15.0
OR_, DZ1 = 9.2, 31.0
AMB = ngon(16, AR)
K.solid('oct', AMB, -0.2, AZ)
K.plinth('blue', AMB, h=1.0, out=0.3)
K.string_course('trim', AMB, 7.8, out=0.25)
K.cornice('trim', AMB, AZ, out=0.6, h=0.9)
for k in range(16):
    a = 2 * math.pi * k / 16
    K.relief('trim', AR * math.cos(a), AR * math.sin(a), math.cos(a), math.sin(a), -0.3, 0.3, [(-0.45, 1.0), (0.45, 1.0), (0.45, AZ - 0.95), (-0.45, AZ - 0.95)])
    am = a + math.pi / 16
    nx, ny = math.cos(am), math.sin(am)
    if abs(nx) > 0.9:
        continue
    fr = AR * math.cos(math.pi / 16)
    K.window(fr * nx, fr * ny, 2.5, 1.6, 3.6, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
    K.window(fr * nx, fr * ny, 9.2, 1.7, 4.0, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
klathe('slate', 0.0, 0.0, AZ - 0.1, [(AR + 0.75, 0.0), (AR + 0.75, 0.35), (8.2, 5.4), (7.6, 5.4)], segs=16)

# ------------------------------------------------------------------ the octagon: drum, gables, the folding roof, the dome and its lantern
OCT = ngon(8, OR_)
K.solid('oct', OCT, AZ - 0.3, DZ1)
K.string_course('trim', OCT, AZ + 5.6, out=0.25)
K.cornice('trim', OCT, DZ1, out=0.8, h=1.1)
fr = OR_ * math.cos(math.pi / 8)
GW = 2 * OR_ * math.sin(math.pi / 8)
for k in range(8):
    a = 2 * math.pi * k / 8
    K.relief('trim', OR_ * math.cos(a), OR_ * math.sin(a), math.cos(a), math.sin(a), -0.4, 0.4, [(-0.6, AZ + 4.0), (0.6, AZ + 4.0), (0.6, DZ1 - 1.15), (-0.6, DZ1 - 1.15)])
    am = a + math.pi / 8
    nx, ny = math.cos(am), math.sin(am)
    fx, fy = fr * nx, fr * ny
    if nx < 0.9:
        K.window(fx, fy, AZ + 6.3, 3.2, 7.4, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
        K.opening('trim', fx, fy, AZ + 6.3, 0.16, 7.4, nx, ny, 'rect', 0.44)                    # its glazing bars
        for z in (AZ + 8.7, AZ + 11.1):
            K.opening('trim', fx, fy, z, 3.2, 0.14, nx, ny, 'rect', 0.43)
        K.relief('trim', fx, fy, nx, ny, -0.2, 0.42, [(u, AZ + 5.9 + z) for u, z in K.arch_band(4.2, 8.5, 4.8, 8.85, 'round')])
    K.relief('slate', fx, fy, nx, ny, -(fr - 1.2), 0.1, coursed_profile(-GW / 2 + 0.15, GW / 2 - 0.15, DZ1 - 0.2, 0.0, DZ1 + 5.3, 7, lip=0.12))
    gable(fx, fy, nx, ny, GW - 0.6, DZ1 - 0.2, 5.6, wall='oct', d0=-0.3, d1=0.35, oculus=1.2)
DOME = [(OR_ + 0.3, 0.0), (OR_ - 0.1, 2.6), (7.6, 5.4), (5.4, 7.8), (2.8, 9.4), (1.3, 10.0)]
lathe('dome', M['acSlate'], [(r * S, z * S) for r, z in DOME], PL.p(0.0, 0.0, DZ1 - 0.2), segs=8)
for k in range(8):
    a = 2 * math.pi * k / 8
    tube(f'domeRib{k}', M['acLead'], [PL.p((r + 0.12) * math.cos(a), (r + 0.12) * math.sin(a), DZ1 - 0.2 + z) for r, z in DOME[1:]], 0.16 * S)
LZ = DZ1 + 9.7
klathe('oct', 0.0, 0.0, LZ, [(1.75, 0.0), (1.75, 2.7)], segs=8)
klathe('trim', 0.0, 0.0, LZ + 2.6, [(2.05, 0.0), (2.05, 0.45), (1.6, 0.45)], segs=8)
klathe('trim', 0.0, 0.0, LZ - 0.1, [(1.95, 0.0), (1.95, 0.4), (1.6, 0.4)], segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    r = 1.75 * math.cos(math.pi / 8)
    K.opening('shade', r * math.cos(a), r * math.sin(a), LZ + 0.5, 0.65, 1.7, math.cos(a), math.sin(a), 'round', 0.2)
lathe('lanternCap', M['acSlate'], [(1.9 * S, 0.0), (1.75 * S, 0.7 * S), (1.0 * S, 1.8 * S), (0.4 * S, 2.7 * S), (0.0, 3.1 * S)], PL.p(0.0, 0.0, LZ + 3.0), segs=8)
lathe('octBall', M['gold'], [(0.0, 0.0), (0.45 * S, 0.2 * S), (0.45 * S, 0.55 * S), (0.0, 0.8 * S)], PL.p(0.0, 0.0, LZ + 6.0), segs=12, smooth=True)
cylinder('octCross', M['gold'], 0.12 * S, 2.6 * S, PL.p(0.0, 0.0, LZ + 6.7), segs=6)
bar('octCrossBar', M['gold'], PL.p(0.0, -0.8, LZ + 8.5), PL.p(0.0, 0.8, LZ + 8.5), 0.22 * S)

# ------------------------------------------------------------------ the Gothic choir, the glass house
CXA, CXB, CW, CZ, RZ = 12.0, 40.0, 7.0, 31.0, 46.0
APS = [(CXB + CW * math.cos(a), CW * math.sin(a)) for a in [-math.pi / 2 + math.pi * k / 5 for k in range(6)]]
CHO = [(CXA, -CW)] + APS + [(CXA, CW)]
K.solid('stone', CHO, -0.2, CZ)
K.plinth('blue', CHO, h=1.2, out=0.35)
K.string_course('trim', CHO, 5.0, out=0.3, h=0.4)
K.cornice('trim', CHO, CZ, out=0.6, h=1.0)
XS = [15.0 + 6.25 * k for k in range(5)]
for s in (-1, 1):
    for k, x in enumerate(XS):                                                    # the buttresses, piers and pinnacles
        K.buttress(x, s * CW, 0.0, float(s), 1.4, 2.6, 20.0, steps=2, role='stone')
        K.box('stone', x - 0.6, s * (CW - 0.1), x + 0.6, s * (CW + 1.35), 19.0, CZ + 1.6)
        K.pinnacle(x, s * (CW + 0.65), CZ + 1.6, 7.5, 1.1, shaft='stone', top='trim', crockets='trim')
        if k < 4:
            xm = x + 3.125
            tall_window(xm, s * CW, 0.0, float(s), 5.6, 4.0, 23.5, 4)
            for u in (-1.35, 0.0, 1.35):
                blind(xm + u, s * CW, 0.0, float(s), 1.5, 1.0, 2.9)
            gable(xm, s * CW, 0.0, float(s), 5.0, CZ - 1.2, 6.8, wall='stone', d0=-0.2, d1=0.75, oculus=1.6)
for k in range(5):                                                                # the apse's five windows
    (xa, ya), (xb, yb) = APS[k], APS[k + 1]
    xm, ym = (xa + xb) / 2, (ya + yb) / 2
    L = math.hypot(xm - CXB, ym)
    nx, ny = (xm - CXB) / L, ym / L
    tall_window(xm, ym, nx, ny, 5.6, 2.9, 23.5, 3)
    for u in (-0.75, 0.75):
        blind(xm - ny * u, ym + nx * u, nx, ny, 1.5, 0.9, 2.9)
    gable(xm, ym, nx, ny, 3.9, CZ - 1.2, 6.0, wall='stone', d0=-0.2, d1=0.75, oculus=1.2)
for k in range(1, 5):                                                             # the apse's buttresses
    vx, vy = APS[k]
    ang = math.atan2(vy, vx - CXB)
    c, s_ = math.cos(ang), math.sin(ang)
    K.buttress(vx, vy, c, s_, 1.4, 2.2, 20.0, steps=2, role='stone')
    K.turned_box('stone', vx + c * 0.5, vy + s_ * 0.5, 1.4, 1.2, 19.0, CZ + 1.6, ang)
    K.pinnacle(vx + c * 0.6, vy + s_ * 0.6, CZ + 1.6, 7.5, 1.1, shaft='stone', top='trim', crockets='trim')
EAVE = offset_outline(CHO, 0.35)
K.parapet([(13.5, -CW - 0.35)] + EAVE[1:-1] + [(13.5, CW + 0.35)], CZ, h=1.0, spacing=0.75, role='trim')
K.prism_x('slate', CXA + 0.3, CXB + 0.1, coursed_profile(-CW - 0.6, CW + 0.6, CZ + 0.3, 0.0, RZ, 16, lip=0.15))
K.polygon_roof('slate', offset_outline(CHO, 0.6)[1:7], (CXB, 0.0, RZ), CZ + 0.3)
K.prism_x('stone', CXA - 0.6, CXA + 0.4, [(-CW - 0.2, CZ - 0.2), (CW + 0.2, CZ - 0.2), (0.0, RZ + 0.3)])         # its west gable
K.prism_x('trim', CXA - 0.7, CXA + 0.5, [(-CW - 0.4, CZ - 0.2), (-CW + 0.5, CZ - 0.2), (0.0, RZ - 0.5), (CW - 0.5, CZ - 0.2), (CW + 0.4, CZ - 0.2), (0.0, RZ + 0.7)])
K.blob('trim', CXA - 0.1, 0.0, RZ + 1.3, 0.55, 1.7)
for x in (18.1, 24.4, 30.6, 36.9):                                                # dormers in the roof
    for s in (-1, 1):
        z = CZ + 3.2
        K.dormer(x, s * (CW + 0.6) * (RZ - z) / (RZ - CZ - 0.3), z, 1.2, 1.4, 0.0, float(s), wall='slate', roof='slate', glass='shade', out=1.0)
for x in (21.2, 33.8):
    for s in (-1, 1):
        z = CZ + 8.2
        K.dormer(x, s * (CW + 0.6) * (RZ - z) / (RZ - CZ - 0.3), z, 1.0, 1.2, 0.0, float(s), wall='slate', roof='slate', glass='shade', out=0.9)
TX_ = 16.5                                                                         # the ridge turret
klathe('slate', TX_, 0.0, RZ - 3.0, [(1.4, 0.0), (1.4, 3.4)], segs=8)
klathe('trim', TX_, 0.0, RZ + 0.3, [(1.6, 0.0), (1.6, 0.3), (1.3, 0.3)], segs=8)
klathe('shade', TX_, 0.0, RZ + 0.5, [(0.9, 0.0), (0.9, 2.4)], segs=8)
for k in range(8):
    a = 2 * math.pi * k / 8
    K.box('trim', TX_ + 1.25 * math.cos(a) - 0.13, 1.25 * math.sin(a) - 0.13, TX_ + 1.25 * math.cos(a) + 0.13, 1.25 * math.sin(a) + 0.13, RZ + 0.5, RZ + 2.9)
klathe('trim', TX_, 0.0, RZ + 2.9, [(1.55, 0.0), (1.55, 0.35), (1.2, 0.35)], segs=8)
K.spire(TX_, 0.0, RZ + 3.2, 1.35, 7.5, M['acSlate'], sides=8, finial='cross', finial_mat=M['gold'], name='ridgeSpire')

# ------------------------------------------------------------------ the westwork and the west tower
WX0, WX1, WY = -28.5, -19.5, 4.5
TW = [(WX0, -WY), (WX1, -WY), (WX1, WY), (WX0, WY)]
K.box('oct', -19.6, -7.0, -12.0, 7.0, -0.2, 22.0)                                 # the Carolingian westwork
K.plinth('blue', [(-19.6, -7.0), (-12.0, -7.0), (-12.0, 7.0), (-19.6, 7.0)], h=0.9)
K.cornice('trim', [(-19.6, -7.0), (-12.0, -7.0), (-12.0, 7.0), (-19.6, 7.0)], 22.0, out=0.5, h=0.8)
K.hip('slate', -19.6, -7.0, -12.0, 7.0, 21.9, 4.2, over=0.5)
for z in (4.5, 12.5):
    K.window(-15.8, -7.0, z, 1.5, 3.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', bars=False)
K.box('oct', WX0, -WY, WX1, WY, -0.2, 22.0)
K.box('stone', WX0, -WY, WX1, WY, 22.0, 40.0)
K.plinth('blue', TW, h=1.0, out=0.35)
K.string_course('trim', TW, 10.5)
K.string_course('trim', TW, 22.0, out=0.35, h=0.5)
K.string_course('trim', TW, 31.0)
K.cornice('trim', TW, 40.0, out=0.6, h=0.9)
for cx, cy in TW:                                                                 # the clasping buttresses at its corners
    sx, sy = (1.0 if cx > -24.0 else -1.0), (1.0 if cy > 0 else -1.0)
    K.buttress(cx, cy - sy * 0.75, sx, 0.0, 1.5, 1.6, 38.0, steps=3, role='stone')
    K.buttress(cx - sx * 0.75, cy, 0.0, sy, 1.5, 1.6, 38.0, steps=3, role='stone')
    K.pinnacle(cx, cy, 40.0, 7.5, 1.3, shaft='stone', top='trim', crockets='trim')
K.parapet(offset_outline(TW, 0.25), 40.0, closed=True, h=1.0, spacing=0.75, role='trim')
K.portal(WX0, 0.0, 0.0, 3.0, 5.4, -1.0, 0.0, orders=4, shape='round', frame='trim', inner='stone', door='bronze', step=0.45)
K.relief('trim', WX0, 0.0, -1.0, 0.0, -0.2, 0.35, [(u, z) for u, z in K.arch_band(6.6, 11.6, 7.4, 12.1, 'round')])
for nx, ny, cx, cy in ((-1.0, 0.0, WX0, 0.0), (0.0, -1.0, (WX0 + WX1) / 2, -WY), (0.0, 1.0, (WX0 + WX1) / 2, WY)):
    if ny:
        K.window(cx, cy, 4.5, 1.4, 3.2, nx, ny, shape='round', frame='trim', glass='glass', bars=False)
    K.gothic_window(cx, cy, 14.2, 2.4, 6.2, nx, ny, lights=2, frame='trim', glass='glass')
    K.gothic_window(cx, cy, 24.0, 2.6, 5.6, nx, ny, lights=2, frame='trim', glass='glass')
    blind(cx - ny * 2.4, cy + nx * 2.4, nx, ny, 32.4, 1.2, 5.6)
    blind(cx + ny * 2.4, cy - nx * 2.4, nx, ny, 32.4, 1.2, 5.6)
    K.gothic_window(cx, cy, 32.2, 1.8, 6.0, nx, ny, lights=2, frame='trim', glass='shade')
BX0, BX1, BW, BZ = WX0 + 1.2, WX1 - 1.2, WY - 1.2, 49.5                          # the belfry
BEL = [(BX0, -BW), (BX1, -BW), (BX1, BW), (BX0, BW)]
K.box('stone', BX0, -BW, BX1, BW, 39.8, BZ)
K.cornice('trim', BEL, BZ, out=0.4, h=0.7)
BCX = (BX0 + BX1) / 2
for nx, ny, cx, cy, half in ((0.0, -1.0, BCX, -BW, (BX1 - BX0) / 2), (-1.0, 0.0, BX0, 0.0, BW), (0.0, 1.0, BCX, BW, (BX1 - BX0) / 2), (1.0, 0.0, BX1, 0.0, BW)):
    for off in (-1.2, 1.2):
        ox, oy = cx - ny * off, cy + nx * off
        K.opening('louvre', ox, oy, 41.3, 1.5, 6.4, nx, ny, 'pointed', 0.3)
        K.relief('trim', ox, oy, nx, ny, -0.1, 0.45, [(u, 41.1 + z) for u, z in K.arch_band(1.5, 6.6, 2.1, 7.0, 'pointed')])
    K.relief('trim', cx, cy, nx, ny, -0.1, 0.3, [(-0.12, 41.1), (0.12, 41.1), (0.12, 47.0), (-0.12, 47.0)])
    gable(cx, cy, nx, ny, 2 * half - 0.4, BZ - 0.2, 5.6, wall='stone', d0=-0.3, d1=0.3, oculus=1.5)
K.spire(BCX, 0.0, BZ - 0.2, 3.4, 24.0, M['acSlate'], sides=8, finial='cross', finial_mat=M['gold'], name='spire')
for sy in (-1.0, 1.0):                                                           # the round stair turrets
    sx_, sy_ = -21.0, sy * (WY + 1.9)
    klathe('oct', sx_, sy_, -0.2, [(2.3, 0.0), (2.3, 33.2)], segs=24)
    klathe('blue', sx_, sy_, -0.2, [(2.55, 0.0), (2.55, 1.1), (2.3, 1.3)], segs=24)
    for z in (10.5, 22.0):
        klathe('trim', sx_, sy_, z - 0.2, [(2.5, 0.0), (2.5, 0.4)], segs=24)
    klathe('trim', sx_, sy_, 32.6, [(2.7, 0.0), (2.7, 0.7), (2.2, 0.7)], segs=24)
    klathe('slate', sx_, sy_, 33.2, [(2.75, 0.0), (0.0, 7.0)], segs=24)
    K.blob('gold', sx_, sy_, 40.4, 0.35, 1.3)
    for z in (6.0, 14.5, 26.0):
        K.opening('shade', sx_ + 2.3 * 0.2, sy_ + sy * 2.3 * 0.98, z, 0.35, 1.6, 0.2, sy * 0.98, 'round', 0.3)

# ------------------------------------------------------------------ the Hungarian Chapel
HX_, HY_ = -6.0, -19.0
UNG = [(HX_ - 4.5, HY_ - 4.5), (HX_ + 4.5, HY_ - 4.5), (HX_ + 4.5, HY_ + 6.0), (HX_ - 4.5, HY_ + 6.0)]
K.solid('oct', UNG, -0.2, 13.0)
K.plinth('blue', UNG, h=0.9)
K.cornice('trim', UNG, 13.0, out=0.7, h=1.0)
K.pilasters(HX_ - 4.2, HY_ - 4.5, HX_ + 4.2, HY_ - 4.5, 2, 0.9, 12.0, w=0.8, out=0.3, role='trim')
K.pilasters(HX_ - 4.5, HY_ + 4.5, HX_ - 4.5, HY_ - 4.2, 2, 0.9, 12.0, w=0.8, out=0.3, role='trim')
for u in (-2.1, 2.1):
    K.window(HX_ + u, HY_ - 4.5, 3.2, 1.6, 4.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', bars=False)
    K.relief('trim', HX_ + u, HY_ - 4.5, 0.0, -1.0, -0.1, 0.25, circle(0.75, 10.4))
    K.relief('glass', HX_ + u, HY_ - 4.5, 0.0, -1.0, -0.1, 0.32, circle(0.5, 10.4))
K.portal(HX_ - 4.5, HY_ - 2.1, 0.0, 1.6, 3.2, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='oct', door='door', step=0.35)
K.window(HX_ - 4.5, HY_ - 2.1, 6.4, 1.5, 3.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', bars=False)
K.window(HX_ - 4.5, HY_ + 2.4, 3.2, 1.5, 4.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', bars=False)
K.hip('copper', HX_ - 4.5, HY_ - 4.5, HX_ + 4.5, HY_ + 6.0, 12.95, 1.8, over=0.6)
K.dome(HX_, HY_, 12.9, 3.6, 4.4, M['acCopper'], ribs=8, rib_mat=M['acCopperRib'], drum=3.0, drum_mat=M['acOct'], cornice_mat=M['acTrim'], drum_windows=8,
       frame='trim', glass='glass', lantern_mat=M['acCopper'], finial='cross', finial_mat=M['gold'], name='ungarnDome')

# ------------------------------------------------------------------ the Gothic chapel against the choir
MAT = [(23.0, -14.5), (33.0, -14.5), (33.0, -6.8), (23.0, -6.8)]
K.solid('stone', MAT, -0.2, 14.0)
K.plinth('blue', MAT, h=1.0)
K.cornice('trim', MAT, 14.0, out=0.45, h=0.7)
for x in (23.6, 28.0, 32.4):
    K.buttress(x, -14.5, 0.0, -1.0, 1.1, 1.6, 12.5, steps=2, role='stone')
K.buttress(23.0, -10.6, -1.0, 0.0, 1.1, 1.6, 12.5, steps=2, role='stone')
for x in (25.8, 30.2):
    K.gothic_window(x, -14.5, 3.4, 2.3, 8.4, 0.0, -1.0, lights=2, frame='trim', glass='glass')
K.gothic_window(23.0, -8.7, 3.4, 2.0, 8.0, -1.0, 0.0, lights=2, frame='trim', glass='glass')
K.prism_y('slate', -14.4, -6.9, coursed_profile(22.6, 33.4, 13.9, 28.0, 20.6, 8, lip=0.14))
gable(28.0, -14.5, 0.0, -1.0, 10.4, 13.8, 7.0, wall='stone', d0=-0.3, d1=0.3, oculus=1.8)

# ------------------------------------------------------------------ the cloister round its lawn
for x0, y0, x1, y1 in ((KX0, KY0, KX1, KY0 + 4.0), (KX0, KY1 - 4.0, KX1, KY1), (KX0, KY0 + 4.0, KX0 + 4.0, KY1 - 4.0), (KX1 - 4.0, KY0 + 4.0, KX1, KY1 - 4.0)):
    K.box('stone', x0, y0, x1, y1, -0.2, 6.0)
KO = [(KX0, KY0), (KX1, KY0), (KX1, KY1), (KX0, KY1)]
K.plinth('blue', KO, h=0.7, out=0.25)
K.cornice('trim', KO, 6.0, out=0.4, h=0.6)
K.prism_x('slate', KX0 - 0.4, KX1 + 0.4, coursed_profile(KY0 - 0.4, KY0 + 4.4, 5.9, KY0 + 2.0, 9.0, 5, lip=0.12))
K.prism_x('slate', KX0 - 0.4, KX1 + 0.4, coursed_profile(KY1 - 4.4, KY1 + 0.4, 5.9, KY1 - 2.0, 9.0, 5, lip=0.12))
K.prism_y('slate', KY0 + 2.0, KY1 - 2.0, coursed_profile(KX0 - 0.4, KX0 + 4.4, 5.9, KX0 + 2.0, 9.0, 5, lip=0.12))
K.prism_y('slate', KY0 + 2.0, KY1 - 2.0, coursed_profile(KX1 - 4.4, KX1 + 0.4, 5.9, KX1 - 2.0, 9.0, 5, lip=0.12))
for k in range(6):                                                                # the arcades onto the lawn
    x = KX0 + 4.0 + (KX1 - KX0 - 8.0) * (k + 0.5) / 6
    for y, ny in ((KY1 - 4.0, -1.0), (KY0 + 4.0, 1.0)):
        K.gothic_window(x, y, 0.8, 1.6, 3.6, 0.0, ny, lights=2, frame='trim', glass='shade')
    K.buttress(KX0 + 4.0 + (KX1 - KX0 - 8.0) * k / 6, KY1 - 4.0, 0.0, -1.0, 0.5, 0.8, 5.0, steps=2, role='stone')
for k in range(3):
    y = KY0 + 4.0 + (KY1 - KY0 - 8.0) * (k + 0.5) / 3
    K.gothic_window(KX1 - 4.0, y, 0.8, 1.6, 3.6, -1.0, 0.0, lights=2, frame='trim', glass='shade')
    K.gothic_window(KX0 + 4.0, y, 0.8, 1.6, 3.6, 1.0, 0.0, lights=2, frame='trim', glass='shade')
for k in range(6):                                                                # its outer walls
    x = KX0 + (KX1 - KX0) * (k + 0.5) / 6
    K.gothic_window(x, KY0, 1.6, 1.3, 3.0, 0.0, -1.0, lights=2, frame='trim', glass='glass')
    K.buttress(KX0 + (KX1 - KX0) * (k + 1) / 6, KY0, 0.0, -1.0, 0.6, 0.9, 5.2, steps=2, role='stone')
for k in range(4):
    y = KY0 + (KY1 - KY0) * (k + 0.5) / 4
    K.gothic_window(KX0, y, 1.6, 1.3, 3.0, -1.0, 0.0, lights=2, frame='trim', glass='glass')
tree('cloisterTree', *PL.xy((KX0 + KX1) / 2, (KY0 + KY1) / 2), h=7.0 * S, r=2.6 * S, mat='leaf')

# ------------------------------------------------------------------ the square: lamps, trees and people
for x, y in ((-30.0, -9.5), (-17.0, -27.0), (-2.0, -27.0), (36.0, -18.0)):
    K.lamp(x, y, 4.0, 'iron')
for x, y in ((-14.0, 20.0), (2.0, 26.0), (24.0, 22.0), (40.0, 12.0)):
    if PL.r(x, y) < PL.reach - 5.0:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=10.0 * S * 1.15, r=3.6 * S, mat='leaf')
SPOTS = [(rng.uniform(-30.0, -15.0), rng.uniform(-24.0, -10.0)) for _ in range(9)] + [(rng.uniform(-1.0, 7.0), rng.uniform(-34.0, -20.0)) for _ in range(6)] + \
        [(rng.uniform(34.0, 44.0), rng.uniform(-24.0, -12.0)) for _ in range(5)]
K.people(SPOTS, PL.people_scale(), seed=805)
K.build({'oct': M['acOct'], 'stone': M['acStone'], 'trim': M['acTrim'], 'blue': M['acBlue'], 'slate': M['acSlate'], 'glass': M['acGlass'], 'shade': M['acShade'],
         'dark': M['acShade'], 'louvre': M['acLouvre'], 'copper': M['acCopper'], 'gold': M['gold'], 'door': M['door'], 'bronze': M['bronze'], 'iron': M['acIron'],
         'lampGlass': M['acLampGlass']})

R = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('aachen-cathedral')
