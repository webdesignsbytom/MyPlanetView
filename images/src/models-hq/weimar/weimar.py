# Weimar, Germany, in the high-quality look (hq.py, parts.py), laid out in metres: the Goethe and Schiller
# Monument on Theaterplatz, the two poets in bronze side by side on their bronze plinth, the laurel
# wreath held between them, on the tall granite pedestal with its moulded base and cornice and its
# gilt inscription, on two granite steps in a square of flagstones. Behind it the German National
# Theatre's front: the rusticated ground floor with its three arched doorways under the balcony and its
# balustrade, the giant order of four columns and the corner pilasters before the tall pedimented
# windows of the foyer, the entablature with the theatre's name in gilt letters, the cornice and the
# attic; the two wings either side with their rusticated ground floors, string courses, framed and
# hooded windows, cornices and hipped slate roofs with dormers; the auditorium's hipped roof and the
# tall stage house behind. The square's setts, lime trees, lamps, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P weimar.py -- weimar-1024.png 1024 weimar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1857)
PL = Plan(0.06, origin=(0.0, 2.0))
S = PL.S

M['wmFront'] = cavity(ashlar('wmFront', '#ece3cc', '#d3c8af', '#e4dac2', 1.6, 0.6, S), 0.02, 0.55)
M['wmRust'] = cavity(ashlar('wmRust', '#ddd2b9', '#a99d85', '#d3c7ad', 1.5, 0.75, S), 0.03, 0.5)
M['wmTrim'] = cavity(material('wmTrim', '#f3eee2', 0.6, vary='#e9e3d4', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['wmSlate'] = cavity(banded(material('wmSlate', '#5b6068', 0.7, vary='#4f545c', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['wmLead'] = material('wmLead', '#7c8288', 0.55, vary='#70767c', vary_scale=20)
M['wmGranite'] = cavity(material('wmGranite', '#8f8682', 0.6, vary='#7d7470', vary_scale=60, bump=0.25, bump_scale=400), 0.02, 0.5)
M['wmGraniteDark'] = cavity(material('wmGraniteDark', '#6f6763', 0.6, vary='#625b58', vary_scale=60, bump=0.25, bump_scale=400), 0.02, 0.5)
M['wmBronze'] = cavity(material('wmBronze', '#4b4a3b', 0.42, vary='#5d5f49', vary_scale=40, metallic=0.65), 0.02, 0.45)
M['wmGilt'] = material('wmGilt', '#d0a84a', 0.3, metallic=0.9)
M['wmGlass'] = material('wmGlass', '#3e4c58', 0.3, vary='#4a5a68', vary_scale=4)
M['wmDoor'] = material('wmDoor', '#4a3524', 0.7, vary='#3f2d1f', vary_scale=30)
M['wmShade'] = material('wmShade', '#2e2a26', 0.9)
M['wmIron'] = material('wmIron', '#2e3134', 0.5, metallic=0.6)
M['wmLampGlass'] = material('wmLampGlass', '#f4e7c4', 0.3)
M['wmSetts'] = ashlar('wmSetts', '#b3aa9a', '#8f8678', '#a89f8e', 0.5, 0.4, S)
M['wmFlags'] = ashlar('wmFlags', '#d2cbbb', '#aaa292', '#c8c0af', 1.4, 1.4, S)
M['wmBed'] = material('wmBed', '#7d6a52', 0.95, vary='#6e5d47', vary_scale=40, bump=0.4, bump_scale=300)

FY = 6.0                                    # the theatre's front wall
MX, MY = 0.0, -10.5                         # the monument
E = 1.75                                    # the monument drawn larger than life, so it reads
TREES = [(-17.5, -8.0), (17.0, -9.5), (-13.5, -14.5), (12.5, -15.5)]


# ------------------------------------------------------------------ the ground: setts, the monument's flagstones, tree beds
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X - MX) < 8.5 and abs(Y - MY) < 7.0:
        return 1
    if any(math.hypot(X - tx, Y - ty) < 1.6 for tx, ty in TREES):
        return 2
    return 0


land = ground_tile(lambda x, y: 0.0, [M['wmSetts'], M['wmFlags'], M['wmBed']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def quad(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the theatre's wings
def wing(x0, x1, side):
    """A wing either side of the front: its rusticated ground floor, two storeys of framed windows,
    string courses, the cornice, a hipped slate roof with dormers; windows on its outer end too."""
    y0, y1, h = FY + 1.2, 15.0, 15.5
    out = quad(x0, y0, x1, y1)
    K.box('front', x0, y0, x1, y1, -0.2, h)
    K.band('rust', out, -0.2, 5.0, 0.18)
    K.string_course('trim', out, 5.2, out=0.3, h=0.4)
    K.string_course('trim', out, 10.4, out=0.2, h=0.3)
    K.cornice('trim', out, h + 0.2, out=0.8, h=1.0)
    K.hip('slate', x0, y0, x1, y1, h + 0.1, 4.2, over=0.7)
    n = 3
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        K.window(x, y0 - 0.18, 1.2, 1.5, 2.5, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        K.window(x, y0, 6.4, 1.5, 2.7, 0.0, -1.0, frame='trim', glass='glass', sill=True, hood='pediment')
        K.window(x, y0, 11.4, 1.4, 2.2, 0.0, -1.0, frame='trim', glass='glass', sill=True, hood='cornice')
        K.dormer(x, y0 + 1.6, h + 1.0, 1.5, 1.6, 0.0, -1.0, wall='trim', roof='lead', glass='glass', out=1.0)
    xe = x0 if side < 0 else x1
    for k in range(3):
        y = y0 + (y1 - y0) * (k + 0.5) / 3
        K.window(xe + side * 0.18, y, 1.2, 1.5, 2.5, side, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        K.window(xe, y, 6.4, 1.5, 2.7, side, 0.0, frame='trim', glass='glass', sill=True, hood='pediment')
        K.window(xe, y, 11.4, 1.4, 2.2, side, 0.0, frame='trim', glass='glass', sill=True, hood='cornice')
    cx, cy = x0 + (x1 - x0) * 0.3, y1 - 2.0                                  # a chimney: its stack, cap and pot
    K.box('front', cx - 0.45, cy - 0.45, cx + 0.45, cy + 0.45, h + 2.0, h + 5.55)
    K.box('trim', cx - 0.57, cy - 0.57, cx + 0.57, cy + 0.57, h + 5.35, h + 5.6)
    K.box('trim', cx - 0.15, cy - 0.15, cx + 0.15, cy + 0.15, h + 5.55, h + 5.95)


wing(-18.0, -9.5, -1.0)
wing(9.5, 18.0, 1.0)

# ------------------------------------------------------------------ the auditorium and the stage house behind
AUD = quad(-12.0, 14.0, 12.0, 22.0)
K.box('front', -12.0, 14.0, 12.0, 22.0, -0.2, 18.0)
K.cornice('trim', AUD, 18.2, out=0.7, h=0.9)
K.string_course('trim', AUD, 5.2, out=0.25, h=0.35)
K.hip('slate', -12.0, 14.0, 12.0, 22.0, 18.1, 4.5, over=0.6)
for y in (16.0, 20.0):
    K.window(-12.0, y, 6.4, 1.4, 3.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(-12.0, y, 12.0, 1.4, 2.6, -1.0, 0.0, frame='trim', glass='glass', sill=True, hood='cornice')
STAGE = quad(-8.0, 16.5, 8.0, 21.5)
K.box('front', -8.0, 16.5, 8.0, 21.5, 18.0, 28.0)
K.cornice('trim', STAGE, 28.2, out=0.6, h=0.8)
K.hip('slate', -8.0, 16.5, 8.0, 21.5, 28.1, 2.6, over=0.5)
K.pilasters(-8.0, 16.5, 8.0, 16.5, 4, 20.0, 27.2, w=0.9, out=0.25, role='trim')
for k in range(4):
    K.window(-6.0 + 4.0 * k, 16.5, 22.0, 1.3, 3.2, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for y in (17.75, 20.25):
    K.window(-8.0, y, 22.0, 1.1, 3.0, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the front: the risalit, its rusticated floor and portals, the balcony
FRONT = quad(-9.5, FY, 9.5, 16.0)
K.box('front', -9.5, FY, 9.5, 16.0, -0.2, 19.6)
PY = FY - 2.6                               # the ground floor's front, carrying the balcony
K.box('rust', -9.0, PY, 9.0, FY + 0.1, -0.2, 5.8)
K.band('rust', FRONT, -0.2, 5.8, 0.15)
K.box('trim', -9.3, PY - 0.3, 9.3, FY + 0.1, 5.8, 6.25)
for x in (-5.2, 0.0, 5.2):
    K.portal(x, PY, 0.0, 2.8, 4.3, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='rust', door='door')
    K.relief('trim', x, PY, 0.0, -1.0, -0.1, 0.55, [(-0.35, 4.75), (0.35, 4.75), (0.45, 5.55), (-0.45, 5.55)])
for x in (-8.1, 8.1):
    K.window(x, PY, 1.4, 0.8, 2.0, 0.0, -1.0, frame='trim', glass='glass', sill=True)
K.parapet([(-8.9, PY - 0.05), (-6.6, PY - 0.05)], 6.25, h=1.1, spacing=0.45, role='trim')
for xa, xb in ((-6.6, -2.2), (-2.2, 2.2), (2.2, 6.6)):
    K.parapet([(xa + 0.8, PY - 0.05), (xb - 0.8, PY - 0.05)], 6.25, h=1.1, spacing=0.45, role='trim')
K.parapet([(6.6, PY - 0.05), (8.9, PY - 0.05)], 6.25, h=1.1, spacing=0.45, role='trim')

# ------------------------------------------------------------------ the giant order, the foyer's windows, the entablature and its gilt name
CY = PY + 0.9
for k, x in enumerate((-6.6, -2.2, 2.2, 6.6)):
    lathe(f'colBase{k}', M['wmTrim'], [(1.0 * S, 0.0), (1.0 * S, 0.35 * S), (0.85 * S, 0.55 * S), (0.85 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(x, CY, 6.25), segs=28)
    lathe(f'col{k}', M['wmTrim'], [(0.72 * S, 0.0), (0.7 * S, 5.0 * S), (0.6 * S, 10.0 * S), (0.0, 10.0 * S)], PL.p(x, CY, 6.9), segs=28)
    lathe(f'colNeck{k}', M['wmTrim'], [(0.68 * S, 0.0), (0.68 * S, 0.25 * S), (0.0, 0.25 * S)], PL.p(x, CY, 16.6), segs=28)
    K.box('trim', x - 0.95, CY - 0.5, x + 0.95, CY + 0.5, 16.85, 17.25)
    K.box('trim', x - 1.05, CY - 0.7, x + 1.05, CY + 0.7, 17.2, 17.45)
    for s in (-1, 1):
        lathe(f'volute{k}{s:+d}', M['wmTrim'], [(0.0, 0.0), (0.22 * S, 0.0), (0.3 * S, 0.3 * S), (0.22 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(x + s * 0.9, CY - 0.55, 16.75), segs=14)
for x in (-9.0, 9.0):
    K.relief('trim', x, FY, 0.0, -1.0, -0.2, 0.5, [(-0.6, 6.25), (0.6, 6.25), (0.6, 17.45), (-0.6, 17.45)])
    K.relief('trim', x, FY, 0.0, -1.0, -0.2, 0.7, [(-0.75, 16.9), (0.75, 16.9), (0.75, 17.45), (-0.75, 17.45)])
for x in (-4.4, 0.0, 4.4):
    K.window(x, FY, 7.6, 2.3, 5.6, 0.0, -1.0, frame='trim', glass='glass', sill=True, hood='pediment')
    K.window(x, FY, 14.6, 2.0, 1.4, 0.0, -1.0, frame='trim', glass='glass', sill=False, bars=False)
for x in (-7.8, 7.8):
    K.opening('trim', x, FY, 8.6, 1.4, 4.2, 0.0, -1.0, 'round', 0.3)
    K.opening('shade', x, FY, 8.8, 1.0, 3.8, 0.0, -1.0, 'round', 0.4)
ENT = quad(-9.6, PY - 0.4, 9.6, 16.0)
K.box('trim', -9.4, PY + 0.3, 9.4, FY + 0.2, 17.45, 19.6)
K.band('trim', ENT, 17.45, 18.1, 0.05)
K.cornice('trim', ENT, 20.3, out=0.9, h=1.0)
x = -7.6
for word in ('DEUTSCHES', 'NATIONALTHEATER'):
    for ch in word:
        w = 0.42 if ch in 'MNH' else (0.16 if ch == 'I' else 0.34)
        K.relief('gilt', x + w / 2, PY + 0.3, 0.0, -1.0, -0.1, 0.06, [(-w / 2, 18.45), (w / 2, 18.45), (w / 2, 19.15), (-w / 2, 19.15)])
        x += w + 0.24
    x += 0.7
K.box('front', -9.0, PY + 0.8, 9.0, 16.0, 20.2, 22.4)
K.cornice('trim', quad(-9.0, PY + 0.8, 9.0, 16.0), 22.6, out=0.45, h=0.6)
K.pilasters(-9.0, PY + 0.8, 9.0, PY + 0.8, 6, 20.3, 22.0, w=0.7, out=0.2, role='trim', capitals=False)
K.box('lead', -8.6, PY + 1.2, 8.6, 15.6, 22.5, 23.4)

# ------------------------------------------------------------------ the monument: steps, the granite pedestal, its inscription, the bronze pair
def mono(x0, y0, x1, y1, z0, z1, role):
    K.box(role, MX + x0 * E, MY + y0 * E, MX + x1 * E, MY + y1 * E, z0 * E, z1 * E)


mono(-3.6, -2.7, 3.6, 2.7, -0.2, 0.35, 'granite')
mono(-3.0, -2.15, 3.0, 2.15, 0.33, 0.7, 'granite')
mono(-2.55, -1.75, 2.55, 1.75, 0.68, 1.15, 'graniteDark')
mono(-2.35, -1.55, 2.35, 1.55, 1.13, 1.4, 'granite')
mono(-2.15, -1.35, 2.15, 1.35, 1.38, 3.55, 'granite')
mono(-2.3, -1.5, 2.3, 1.5, 3.53, 3.7, 'granite')
mono(-2.5, -1.7, 2.5, 1.7, 3.68, 3.95, 'graniteDark')
mono(-2.25, -1.45, 2.25, 1.45, 3.93, 4.15, 'granite')
mono(-2.0, -1.2, 2.0, 1.2, 4.13, 4.35, 'bronze')
K.relief('graniteDark', MX, MY - 1.35 * E, 0.0, -1.0, -0.1, 0.06, [(u * E, z * E) for u, z in ((-1.75, 1.7), (1.75, 1.7), (1.75, 3.25), (-1.75, 3.25))])
for line, z in (('DEM DICHTERPAAR', 2.85), ('GOETHE UND SCHILLER', 2.45), ('DAS VATERLAND', 2.05)):
    u = -len(line) * 0.15 / 2
    for ch in line:
        if ch != ' ':
            w = 0.03 if ch == 'I' else 0.05
            K.relief('gilt', MX + (u + 0.05) * E, MY - 1.35 * E, 0.0, -1.0, -0.1, 0.09, [(-w * E, z * E), (w * E, z * E), (w * E, (z + 0.17) * E), (-w * E, (z + 0.17) * E)])
        u += 0.15
for k, (src, dx, h, turn, cut) in enumerate((('st-cyril', -0.95, 3.75, 190.0, 0.24), ('st-cyril', 0.95, 3.9, 172.0, 0.24))):
    poet = import_model(src, f'poet{k}')
    stand_sourced(poet, cut=cut, turn=turn, height=h * E * S, z=0.0, mat=M['wmBronze'], report=False)
    poet.data.transform(Matrix.Translation(PL.p(MX + dx * E, MY, 4.35 * E)))
annulus('wreath', M['wmBronze'], 0.3 * E * S, 0.2 * E * S, -0.06 * E * S, 0.06 * E * S, segs=24,
        matrix=Matrix.Translation(PL.p(MX, MY - 0.5 * E, 6.3 * E)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))

# ------------------------------------------------------------------ lime trees, lamps, people
for k, (x, y) in enumerate(TREES):
    p = PL.p(x, y, 0.0)
    tree(f'lime{k}', p.x, p.y, h=9.0 * S, r=2.8 * S, z=p.z, mat='leaf')
    K.band('graniteDark', quad(x - 1.6, y - 1.6, x + 1.6, y + 1.6), -0.1, 0.2, 0.15)
for x, y in ((-7.5, -1.5), (7.5, -1.5), (-8.0, -13.0), (8.0, -13.0)):
    K.lamp(x, y, h=4.2, role='iron')
K.people([(-4.0, -16.5), (-2.5, -17.0), (6.8, -12.0), (-10.0, -4.0), (10.5, -6.0), (3.5, -1.0), (-3.0, -0.5), (14.0, -1.5), (-14.5, -14.0),
          (0.5, -18.5), (-6.0, -19.5), (7.0, -20.0), (16.0, -15.0), (-15.0, 0.0)], PL.people_scale(), seed=1857)
K.build({'front': M['wmFront'], 'rust': M['wmRust'], 'trim': M['wmTrim'], 'slate': M['wmSlate'], 'lead': M['wmLead'], 'granite': M['wmGranite'],
         'graniteDark': M['wmGraniteDark'], 'bronze': M['wmBronze'], 'gilt': M['wmGilt'], 'glass': M['wmGlass'], 'door': M['wmDoor'],
         'shade': M['wmShade'], 'iron': M['wmIron'], 'lampGlass': M['wmLampGlass']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('weimar')
