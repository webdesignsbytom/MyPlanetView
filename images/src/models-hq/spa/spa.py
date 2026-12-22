# Spa in the high-quality look (hq.py, parts.py), laid out in metres: the old baths of 1868 (Les Bains,
# Léon Suys) on the Place Royale standing for the town that gave all spas their name, in the French
# neo-Renaissance. The long front of pale stone in two storeys, arched windows below and corniced ones
# above, pilasters between; the central pavilion with its three great arched windows between paired
# columns, its entablature and attic under a tall slate pavilion roof with iron cresting; the end
# pavilions with quoins under their own steep roofs; the mansard roofs of the wings with their dormers,
# the steps to the entrance. Before it the square's paving, its lawns, lamp posts, lime trees at the
# sides, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P spa.py -- spa-1024.png 1024 spa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1868)
PL = Plan(0.041, origin=(0.0, -5.0))
S = PL.S
BX, BY0, BY1 = 22.0, -8.0, 8.0                        # the wings' block: half length, front, back
EX0, EX1, EY = 22.0, 30.0, -9.5                       # the end pavilions (from, to, front)
CXH, CY = 10.5, -11.0                                  # the central pavilion's half width and front
H1, HC = 6.0, 12.3                                     # the ground floor's top, the cornice's top

M['spStone'] = cavity(ashlar('spStone', '#e4d9c1', '#d6cab0', '#dccfb5', 1.6, 0.6, S), 0.03, 0.5)
M['spTrim'] = cavity(material('spTrim', '#efe8d8', 0.65, vary='#e6dece', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.5)
M['spSlate'] = cavity(banded(material('spSlate', '#4d545c', 0.6, vary='#454b52', vary_scale=8, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.3), 0.02, 0.5)
M['spGlass'] = material('spGlass', '#3e4c57', 0.2, vary='#4b5a66', vary_scale=4, coat=0.3)
M['spDoor'] = cavity(material('spDoor', '#4b3628', 0.65, vary='#3f2d21', vary_scale=30), 0.02, 0.5)
M['spIron'] = material('spIron', '#2f3337', 0.45, metallic=0.6)
M['spPave'] = ashlar('spPave', '#a8a092', '#8f887b', '#9f9788', 1.0, 1.0, S)
M['spPaveSide'] = material('spPaveSide', '#a0988b', 0.9, vary='#968e81', vary_scale=40, bump=0.2, bump_scale=300)   # the paving's edge at the rim, its colour
M['spLawn'] = material('spLawn', '#6f9e48', 0.9, vary='#7cab53', vary_scale=12, bump=0.3, bump_scale=200)
M['spGravel'] = material('spGravel', '#b9ae98', 0.95, vary='#ada28c', vary_scale=60, bump=0.3, bump_scale=320)
M['spLime'] = material('spLime', '#5a8338', 0.8, vary='#6a9343', vary_scale=30, bump=0.4, bump_scale=200)


# ------------------------------------------------------------------ the ground: the Place Royale's paving and lawns, gravel round the building
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < -14.0:
        return 1 if 5.0 < abs(X) < 20.0 and -31.0 < Y < -17.0 and abs(abs(X) - 12.5) > 1.2 else 0
    if Y > BY1 + 3.0:
        return 1
    return 2 if Y > BY1 + 1.0 or abs(X) > EX1 + 1.0 else 0


land = ground_tile(lambda x, y: 0.0, [M['spPave'], M['spLawn'], M['spGravel'], M['spPaveSide']], pick, rings=320, segs=960,
                   side=lambda z, x, y: 3 if pick(z, 1.0, x, y) == 0 else pick(z, 1.0, x, y))   # the paving's edge in its own colour, not a wall of setts
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def steep_roof(x0, y0, x1, y1, z, inset, h, cap, over=0.35):
    """A slate roof in the French manner: its steep lower slopes from the cornice up to an inset ring,
    and above it a low hip (cap > 0) or a flat top for cresting (cap 0). Returns the top's rectangle."""
    bm = K.bm('slate')
    lo = [bm.verts.new(PL.p(x, y, z + 0.02)) for x, y in ((x0 - over, y0 - over), (x1 + over, y0 - over), (x1 + over, y1 + over), (x0 - over, y1 + over))]
    hi = [bm.verts.new(PL.p(x, y, z + h)) for x, y in ((x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset))]
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    if cap > 0.0:
        K.hip('slate', x0 + inset, y0 + inset, x1 - inset, y1 - inset, z + h - 0.02, cap, over=0.0)
    return x0 + inset, y0 + inset, x1 - inset, y1 - inset


def cresting(x0, y0, x1, y1, z):
    """The iron cresting round a pavilion roof's flat top."""
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('iron', pts, z + 0.75, z + 0.85, 0.05)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        n = max(2, int(math.hypot(bx - ax, by - ay) / 0.5))
        for k in range(n):
            x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            K.box('iron', x - 0.04, y - 0.04, x + 0.04, y + 0.04, z - 0.05, z + 0.85 + 0.25 * (k % 2))


def column_pair(x, y, z1, r=0.5, ped=2.2):
    """Two engaged columns side by side on one pedestal from the ground, with their bases and capitals; z1 the capitals' top."""
    K.box('trim', x - 1.25, y - 0.7, x + 1.25, y + 0.9, -0.3, ped)
    shaft = z1 - ped
    for u in (-0.6, 0.6):
        lathe(f'col{x + u:+.1f}', M['spTrim'], [(r * 1.3 * S, 0.0), (r * 1.3 * S, 0.3 * S), (r * S, 0.45 * S), (r * 0.86 * S, (shaft - 0.9) * S),
                                                (r * 1.3 * S, (shaft - 0.2) * S), (r * 1.5 * S, shaft * S), (0.0, shaft * S)], PL.p(x + u, y, ped), segs=20, smooth=True)


# ------------------------------------------------------------------ the wings' block: walls, plinth, string course, cornice, windows, pilasters
K.box('stone', -BX - 0.5, BY0, BX + 0.5, BY1, -0.3, HC)                   # its ends run into the end pavilions
wings = [(-BX, BY0), (BX, BY0), (BX, BY1), (-BX, BY1)]
K.band('trim', wings, -0.3, 0.9, 0.25)
K.band('trim', wings, H1 - 0.1, H1 + 0.4, 0.2)
K.band('trim', wings, HC - 0.8, HC, 0.55)
for s in (-1, 1):
    for k in range(3):
        x = s * (CXH + 1.95 + 3.3 * k)
        K.window(x, BY0, 1.4, 1.9, 3.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        K.window(x, BY0, H1 + 1.2, 1.6, 2.9, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True)
    xa, xb = sorted((s * (CXH + 0.3), s * (CXH + 0.3 + 3.3 * 3)))
    K.pilasters(xa, BY0, xb, BY0, 3, H1 + 0.4, HC - 0.8, w=0.6, out=0.18, role='trim')
top = steep_roof(-BX, BY0, BX, BY1, HC, 1.9, 3.6, 1.6)
for s in (-1, 1):                                                          # the dormers in its steep slope
    for k in range(3):
        K.dormer(s * (CXH + 1.95 + 3.3 * k), BY0 + 0.9, HC + 0.9, 1.2, 1.7, 0.0, -1.0, wall='trim', roof='slate', glass='glass', out=0.9)

# ------------------------------------------------------------------ the end pavilions: quoins, windows, their steep roofs with cresting
for s in (-1, 1):
    xa, xb = sorted((s * EX0, s * EX1))
    pav = [(xa, EY), (xb, EY), (xb, BY1 + 0.5), (xa, BY1 + 0.5)]
    K.box('stone', xa, EY, xb, BY1 + 0.5, -0.3, HC + 0.8)
    K.band('trim', pav, -0.3, 0.95, 0.27)
    K.band('trim', pav, H1 - 0.05, H1 + 0.45, 0.22)
    K.band('trim', pav, HC, HC + 0.8, 0.6)
    for x, d in ((xa, 1.0), (xb, -1.0)):                                   # the quoins up its front corners, long and short in turn
        for k in range(13):
            w = 0.9 if k % 2 else 0.55
            K.box('trim', min(x - 0.08 * d, x + w * d), EY - 0.08, max(x - 0.08 * d, x + w * d), EY + 1.45 - w, 0.9 * k + 1.0, 0.9 * k + 1.75)
    xm = (xa + xb) / 2
    K.window(xm, EY, 1.4, 2.2, 3.8, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(xm, EY, H1 + 1.2, 1.8, 3.1, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, hood='pediment', bars=True)
    K.window(s * EX1, -3.5, H1 + 1.2, 1.6, 2.9, s, 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True)
    K.window(s * EX1, 3.0, H1 + 1.2, 1.6, 2.9, s, 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True)
    K.window(s * EX1, -3.5, 1.4, 1.8, 3.4, s, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(s * EX1, 3.0, 1.4, 1.8, 3.4, s, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    t = steep_roof(xa, EY, xb, BY1 + 0.5, HC + 0.8, 2.6, 5.6, 0.0, over=0.45)
    cresting(*t, HC + 6.42)
    K.dormer(xm, EY + 0.9, HC + 1.8, 1.3, 2.0, 0.0, -1.0, wall='trim', roof='slate', glass='glass', out=1.0)

# ------------------------------------------------------------------ the central pavilion: the three great arched windows, paired columns, entablature, attic, roof
CH = HC + 1.6                                                              # its cornice stands higher
K.box('stone', -CXH, CY, CXH, BY1 + 0.6, -0.3, CH)
cen = [(-CXH, CY), (CXH, CY), (CXH, BY1 + 0.6), (-CXH, BY1 + 0.6)]
K.band('trim', cen, -0.3, 1.0, 0.3)
K.band('trim', cen, CH - 1.2, CH - 0.5, 1.0)                               # the entablature, out over the columns
K.band('trim', cen, CH - 0.5, CH, 1.25)
for x in (-6.2, 0.0, 6.2):                                                 # the three great arched windows, their mullions and transoms
    K.opening('trim', x, CY, 1.0, 3.5, 9.6, 0.0, -1.0, 'round', 0.3)
    K.opening('glass', x, CY, 1.2, 3.0, 9.0, 0.0, -1.0, 'round', 0.36)
    for u in (-0.55, 0.55):
        K.opening('trim', x + u, CY, 1.2, 0.12, 8.0, 0.0, -1.0, 'rect', 0.42)
    for z in (4.0, 7.2):
        K.opening('trim', x, CY, z, 3.0, 0.14, 0.0, -1.0, 'rect', 0.42)
K.opening('door', 0.0, CY, 0.9, 2.4, 3.0, 0.0, -1.0, 'rect', 0.46)
for x in (-9.3, -3.1, 3.1, 9.3):                                           # the paired columns between the windows
    column_pair(x, CY - 0.3, CH - 1.2)
for k in range(15):                                                        # the balustrade along the cornice's front
    x = -CXH + 0.4 + (2 * CXH - 0.8) * k / 14
    K.box('trim', x - 0.15, CY - 1.1, x + 0.15, CY - 0.8, CH - 0.05, CH + 1.0)
K.box('trim', -CXH - 0.4, CY - 1.2, CXH + 0.4, CY - 0.7, CH + 1.0, CH + 1.25)
K.box('stone', -4.0, CY - 0.3, 4.0, CY + 1.2, CH - 0.2, CH + 3.2)          # the attic's frontispiece and its segmental pediment
K.relief('trim', 0.0, CY - 0.3, 0.0, -1.0, -0.05, 0.3, [(-4.4, CH + 3.25), (4.4, CH + 3.25)] + [(4.4 * math.cos(a), CH + 3.25 + 1.3 * math.sin(a))
                                                                                              for a in [math.pi * k / 12 for k in range(1, 12)]])
K.opening('trim', 0.0, CY - 0.3, CH + 0.4, 2.4, 2.5, 0.0, -1.0, 'round', 0.24)
K.opening('glass', 0.0, CY - 0.3, CH + 0.6, 1.8, 2.1, 0.0, -1.0, 'round', 0.3)
t = steep_roof(-CXH, CY, CXH, BY1 + 0.6, CH, 3.2, 7.5, 0.0, over=0.5)
cresting(*t, CH + 7.52)
for x in (-7.0, 7.0):                                                      # the dormers in its slope
    K.dormer(x, CY + 1.2, CH + 1.6, 1.4, 1.8, 0.0, -1.0, wall='trim', roof='slate', glass='glass', out=1.1)
for j in range(4):                                                         # the steps up to the door
    K.box('trim', -6.5 - 0.6 * j, CY - 1.6 - 0.75 * j, 6.5 + 0.6 * j, CY + 0.2, -0.3, 0.75 - 0.2 * j)

# ------------------------------------------------------------------ the square: lamp posts, lime trees, visitors
for x in (-12.5, 12.5):
    for y in (-30.0, -24.0, -18.0):
        K.lamp(x, y, 4.2, role='iron')
for k, (x, y) in enumerate(((-21.0, -27.0), (21.0, -27.0), (-26.0, -20.0), (26.0, -20.0))):   # lime trees at the square's sides, clear of the front
    c = PL.p(x, y, 0.0)
    tree(f'lime{k}', c.x, c.y, h=7.0 * S, r=2.6 * S, mat='spLime', z=c.z)
spots = [(rng.uniform(-4.0, 4.0), rng.uniform(-30.0, -16.0)) for _ in range(7)] + [(rng.uniform(-20.0, 20.0), rng.uniform(-17.0, -15.2)) for _ in range(6)]
K.people(spots, PL.people_scale(), seed=1869)
K.build({'stone': M['spStone'], 'trim': M['spTrim'], 'slate': M['spSlate'], 'glass': M['spGlass'], 'door': M['spDoor'], 'iron': M['spIron'],
         'lampGlass': M['spTrim']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('spa')
