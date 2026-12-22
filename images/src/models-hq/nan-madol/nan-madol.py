# Nan Madol, Pohnpei, the Federated States of Micronesia, in the high-quality look (hq.py, parts.py), laid out in
# metres: Nandauwas, the royal mortuary islet of the Saudeleur dynasty's city of islets in the lagoon, built
# from about 1180. Its outer wall of prismatic basalt columns laid like a log cabin, a course of columns
# along the wall over a course of columns end on, the boulders packed between, the wall rising higher at its
# corners; the entrance and its steps on the west; the inner wall the same, round the central tomb under
# its roof of columns; the islet's platform of coral rubble edged in basalt, standing out of the lagoon;
# the channels round it, coconut palms and mangroves on the neighbouring islets, an outrigger canoe.
# Run: blender -b --factory-startup -P nan-madol.py -- nan-madol-1024.png 1024 nan-madol.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1180)
PL = Plan(0.056, origin=(0.0, 1.0))
S = PL.S
M['nmLagoon'] = material('nmLagoon', '#2e8f8c', 0.08, vary='#3aa49c', vary_scale=3, bump=0.05, bump_scale=40, coat=0.8)
bpy.data.objects['turf'].data.materials[0] = M['nmLagoon']   # hq.py paints the rim as the ground meeting it
M['nmBasalt'] = cavity(material('nmBasalt', '#3c3a38', 0.7, vary='#4a4744', vary_scale=12, bump=0.3, bump_scale=200), 0.02, 0.45)
M['nmBasaltEnd'] = material('nmBasaltEnd', '#55524c', 0.8, vary='#625e57', vary_scale=20, bump=0.2, bump_scale=200)
M['nmBoulder'] = material('nmBoulder', '#5e5a52', 0.9, vary='#6e6a5f', vary_scale=8, bump=0.5, bump_scale=100)
M['nmCoral'] = material('nmCoral', '#9d968a', 0.95, vary='#7f7a6e', vary_scale=18, bump=0.9, bump_scale=60)
M['nmMoss'] = material('nmMoss', '#5f8a3a', 0.85, vary='#4e7a30', vary_scale=8, bump=0.4, bump_scale=200)
M['nmMangrove'] = material('nmMangrove', '#3f7a35', 0.8, vary='#346c2c', vary_scale=14, bump=0.4, bump_scale=90)
M['nmWood'] = material('nmWood', '#7a5a3a', 0.8)
M['nmDark'] = material('nmDark', '#1f1c19', 0.95)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def column(x0, y0, x1, y1, z, r=0.28, role='basalt'):
    """A basalt column lying from (x0, y0) to (x1, y1), its axis at height z: a prism of five or six sides."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    px, py = -uy, ux
    sides = rng.choice((5, 6))
    turn = rng.uniform(0, math.pi)
    ring = [(math.cos(turn + 2 * math.pi * k / sides) * r * rng.uniform(0.9, 1.08), math.sin(turn + 2 * math.pi * k / sides) * r * rng.uniform(0.9, 1.08))
            for k in range(sides)]
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x0 + px * a, y0 + py * a, z + b)) for a, b in ring], [bm.verts.new(PL.p(x1 + px * a, y1 + py * a, z + b)) for a, b in ring])


def log_wall(pts, base, top, thick, course=0.5, closed=True, gap=None):
    """A wall of basalt columns laid log-cabin fashion round the outline pts: courses along the wall on its
    two faces over courses of columns end on through it, boulders between; top(u) gives its height
    along it (higher at the corners). gap: (segment index, from, to) left open for the entrance."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for si, ((xa, ya), (xb, yb)) in enumerate(segs):
        length = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / length, (yb - ya) / length
        nx, ny = uy, -ux                                                       # outward for a counter-clockwise outline
        u = 0.0
        while u < length:
            w = min(1.2, length - u)
            um = u + w / 2
            h = top(si, um, length)
            if not (gap and gap[0] == si and gap[1] < um < gap[2]):
                K.solid('boulder', [(xa + ux * u - nx * (thick - 0.4), ya + uy * u - ny * (thick - 0.4)), (xa + ux * (u + w) - nx * (thick - 0.4), ya + uy * (u + w) - ny * (thick - 0.4)),
                                    (xa + ux * (u + w) - nx * 0.3, ya + uy * (u + w) - ny * 0.3), (xa + ux * u - nx * 0.3, ya + uy * u - ny * 0.3)], base - 0.2, h - 0.3)
            u += w
        z, k = base, 0
        while z < max(top(si, uu, length) for uu in (0.0, length / 2, length)) - 0.1:
            if k % 2 == 0:                                                     # columns along the wall, on both faces
                for off in (0.28, thick - 0.28):
                    u = rng.uniform(-0.8, 0.0)
                    while u < length:
                        l = rng.uniform(3.0, 5.0)
                        ua, ub = max(0.0, u), min(length, u + l)
                        um = (ua + ub) / 2
                        if ub - ua > 0.8 and z < top(si, um, length) and not (gap and gap[0] == si and gap[1] - 0.6 < um < gap[2] + 0.6):
                            column(xa + ux * ua - nx * off, ya + uy * ua - ny * off, xa + ux * ub - nx * off, ya + uy * ub - ny * off, z + 0.28)
                        u += l + 0.05
            else:                                                              # columns end on, through the wall
                u = rng.uniform(0.2, 0.8)
                while u < length:
                    if z < top(si, u, length) and not (gap and gap[0] == si and gap[1] < u < gap[2]):
                        column(xa + ux * u + nx * 0.35, ya + uy * u + ny * 0.35, xa + ux * u - nx * (thick + 0.35), ya + uy * u - ny * (thick + 0.35), z + 0.28,
                               role='basaltEnd' if rng.random() < 0.3 else 'basalt')
                    u += rng.uniform(1.1, 1.6)
            z += course
            k += 1


# ------------------------------------------------------------------ the islet: its platform of coral rubble edged in basalt
IX, IY, CUT = 20.5, 18.5, 6.0
ISLET = [(-IX + CUT, -IY), (IX - CUT, -IY), (IX, -IY + CUT), (IX, IY - CUT), (IX - CUT, IY), (-IX + CUT, IY), (-IX, IY - CUT), (-IX, -IY + CUT)]
K.solid('coral', ISLET, -0.2, 1.0)
log_wall(ISLET, -0.1, lambda si, u, L: 1.25, 1.2, closed=True, gap=(6, 9.5, 15.5))
for k in range(5):                                                                 # the landing steps up from the lagoon on the west
    K.box('basalt', -IX - 2.4 + k * 0.45, -2.6, -IX + 0.2, 2.6, -0.2, 0.25 * (k + 1))

# ------------------------------------------------------------------ the outer wall, rising at its corners, open on the west
OX, OY = 17.0, 15.0
OUTER = [(-OX, -OY), (OX, -OY), (OX, OY), (-OX, OY)]


def outer_top(si, u, length):
    d = min(u, length - u)
    return 4.2 + 3.6 * math.exp(-(d / 4.0) ** 2)


log_wall(OUTER, 1.0, outer_top, 3.0, gap=(3, 12.0, 18.0))
for k in range(4):                                                                 # the steps up into the entrance
    K.box('basalt', -OX - 1.6 + k * 0.6, -2.2, -OX + 3.2, 2.2, 0.8, 1.2 + 0.35 * k)

# ------------------------------------------------------------------ the inner wall round the central tomb
NX, NY, NCX, NCY = 7.5, 6.5, 2.0, 1.0
INNER = [(NCX - NX, NCY - NY), (NCX + NX, NCY - NY), (NCX + NX, NCY + NY), (NCX - NX, NCY + NY)]


def inner_top(si, u, length):
    d = min(u, length - u)
    return 3.4 + 2.0 * math.exp(-(d / 2.5) ** 2)


log_wall(INNER, 1.0, inner_top, 2.0, gap=(3, 5.5, 7.5))
TX, TY = NCX + 1.0, NCY
K.solid('boulder', [(TX - 2.4, TY - 1.8), (TX + 2.4, TY - 1.8), (TX + 2.4, TY + 1.8), (TX - 2.4, TY + 1.8)], 0.8, 1.9)      # the tomb
for k in range(9):
    y = TY - 1.6 + 3.2 * k / 8
    column(TX - 2.8, y, TX + 2.8, y, 2.15, r=0.22)
K.opening('dark', TX - 2.4, TY, 1.0, 0.9, 0.8, -1.0, 0.0, 'rect', 0.4)
FERNS = []
for _ in range(26):                                                             # ferns along the foot of the walls, inside the court
    side = rng.randrange(4)
    t = rng.uniform(-1.0, 1.0)
    x, y = [(t * (OX - 4.0), -OY + 3.6), (OX - 3.6, t * (OY - 4.0)), (t * (OX - 4.0), OY - 3.6), (-OX + 3.6, t * (OY - 4.0))][side]
    if abs(x - NCX) < NX + 2.2 and abs(y - NCY) < NY + 2.2:
        continue
    for j in range(3):
        FERNS.append((PL.p(x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), 1.25).to_tuple(), rng.uniform(0.45, 0.7) * S, 0.6))
blob_cloud('ferns', M['nmMoss'], FERNS, subdivisions=2)

# ------------------------------------------------------------------ palms and mangroves on the islets round about, an outrigger canoe
for k, (x, y, h) in enumerate(((17.8, 13.5, 11.0), (-18.6, 11.0, 10.0), (6.0, 17.2, 10.5), (-6.5, 17.4, 9.0))):
    if PL.r(x, y) < PL.reach - 3.0:
        K.palm(x, y, h, z=1.0, name=f'palm{k}')
MANGROVE = []
for k in range(70):
    a = rng.uniform(0, 2 * math.pi)
    x, y = 25.0 * math.cos(a), 23.0 * math.sin(a) + 1.0
    if PL.r(x, y) < PL.reach - 2.0 and y > 4.0 and (abs(x) > IX - 1.0 or y > IY - 1.0):
        MANGROVE.append((PL.p(x, y, 1.4 + rng.uniform(0.0, 0.8)).to_tuple(), rng.uniform(1.2, 1.9) * S, 0.7))
blob_cloud('mangroves', M['nmMangrove'], MANGROVE, subdivisions=2)
CX0, CY0, CA = -IX - 3.2, -7.0, 1.45
c, s_ = math.cos(CA), math.sin(CA)
hull = [(CX0 + c * u * 3.0 - s_ * v * 0.4, CY0 + s_ * u * 3.0 + c * v * 0.4) for u, v in ((-1, 0), (-0.7, -1), (0.7, -1), (1, 0), (0.7, 1), (-0.7, 1))]
K.solid('wood', hull, -0.15, 0.45)
K.solid('dark', [(CX0 + (x - CX0) * 0.78, CY0 + (y - CY0) * 0.78) for x, y in hull], 0.3, 0.47)
K.solid('wood', [(CX0 - s_ * u - c * 1.6 * 0 + c * v, CY0 + c * u + s_ * v) for u, v in ((-1.8, -2.2), (-1.6, -2.2), (-1.6, 2.2), (-1.8, 2.2))], 0.3, 0.42)
K.solid('wood', [(CX0 - s_ * -1.9 + c * v, CY0 + c * -1.9 + s_ * v) for v in (-2.4, 2.4)] + [(CX0 - s_ * -1.6 + c * v, CY0 + c * -1.6 + s_ * v) for v in (2.4, -2.4)], 0.0, 0.25)
K.people([(rng.uniform(-12.0, 12.0), rng.uniform(-11.0, -6.0), 1.0) for _ in range(5)] + [(rng.uniform(-20.5, -18.0), rng.uniform(-6.0, 6.0), 1.0) for _ in range(3)],
         PL.people_scale(), seed=1180)

K.build({'basalt': M['nmBasalt'], 'basaltEnd': M['nmBasaltEnd'], 'boulder': M['nmBoulder'], 'coral': M['nmCoral'], 'wood': M['nmWood'], 'dark': M['nmDark'],
         'palm': M['nmMangrove']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('nan-madol')
