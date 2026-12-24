# The Margravial Opera House, Bayreuth, in the high-quality look (hq.py, parts.py), laid out in metres,
# drawn smaller than it is. The sandstone front on the street: its centre stepping forward, the four
# columns carrying the balcony with its balustrade, the three arched doors behind them, the engaged
# columns and arched windows above, the entablature, the attic with the gilt crest and crown, the
# balustrade and urns along the top; the side bays with their windows, plinth, string course and
# cornice; the roof behind. The rest of the house cut open along its side, its roof taken off: the
# parterre's floor and benches, the tiers of wooden boxes along the far wall and round the back in
# teal with gilt rails and posts and cream fronts, the margrave's box with its canopy, drapes and crown,
# the cove at the top; the proscenium with its columns, crest and crown and its deep teal curtain; the
# stage with its painted wings, borders and backdrop, the stage house's walls and its bare roof
# trusses. Town houses either side on the street, the cobbled street and pavement, lamps, a paved lane
# and a garden on the cut side with hedges, benches, flower beds and trees; people in the street, the parterre and on the stage.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bayreuth-opera.py -- bayreuth-opera-1024.png 1024 bayreuth-opera.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.052, origin=(3.0, 0.0))
S = PL.S
M['byStone'] = cavity(ashlar('byStone', '#cdb98f', '#d9c9a6', '#c3ae84', 1.8, 0.6, S), 0.03, 0.4)
M['byTrim'] = cavity(material('byTrim', '#ded2b4', 0.6, vary='#d3c6a6', vary_scale=16, bump=0.08, bump_scale=200), 0.02, 0.4)
M['byRender'] = cavity(material('byRender', '#e4dac3', 0.8, vary='#dbd0b7', vary_scale=12, bump=0.06, bump_scale=200), 0.02, 0.35)
M['byRoof'] = cavity(material('byRoof', '#6f655d', 0.7, vary='#655b53', vary_scale=18, bump=0.15, bump_scale=300), 0.02, 0.45)
M['byTeal'] = cavity(material('byTeal', '#2f6b6c', 0.55, vary='#2a6263', vary_scale=20), 0.02, 0.5)
M['byTealDark'] = material('byTealDark', '#1f4547', 0.7)
M['byCream'] = cavity(material('byCream', '#efe5cc', 0.55, vary='#e7dcc0', vary_scale=16), 0.02, 0.4)
M['byGold'] = material('byGold', '#c9a24a', 0.35, vary='#b8913d', vary_scale=24, metallic=0.85)
M['byWood'] = material('byWood', '#76533a', 0.6, vary='#6a4931', vary_scale=30, bump=0.1, bump_scale=200)
M['byDrape'] = cavity(material('byDrape', '#1d5254', 0.75, vary='#184749', vary_scale=10, bump=0.2, bump_scale=60), 0.02, 0.5)
M['bySky'] = material('bySky', '#a9c9c3', 0.8, vary='#bcd6cf', vary_scale=4)
M['byCobble'] = cavity(rubble('byCobble', '#a9a397', '#8a857a', 0.35, 0.3, S, vary='#9e988c'), 0.02, 0.4)
M['byFlags'] = cavity(rubble('byFlags', '#cfc8b9', '#ada698', 1.0, 0.8, S, vary='#c4bdad'), 0.02, 0.4)
M['byLamp'] = material('byLamp', '#f6eed2', 0.4)
M['byFlowers'] = material('byFlowers', '#e2ab2c', 0.7, vary='#6e9a3c', vary_scale=40, bump=0.4, bump_scale=200)
for k, c in (('hOchre', '#e2c78c'), ('hSage', '#c6d0ad'), ('hCream', '#ece1c6'), ('hBlue', '#c3d0d6')):
    M[k] = cavity(material(k, c, 0.8, bump=0.05, bump_scale=200), 0.02, 0.35)
Z0 = 0.05
FL = 1.0                                            # the parterre's floor
TZ = (4.0, 7.0, 10.0, 13.0)                         # the tiers' floors


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if mx < -15.0:
        return 0
    if mx < -12.0 or (-12.6 < my < -9.5 and mx > -6.0):
        return 1
    if my < -12.6 and mx > -6.0 and abs(my + 16.0) < 0.9:
        return 3
    return 2


land = ground_tile(lambda x, y: Z0 * S, [M['byCobble'], M['byFlags'], M['lawn'], M['gravel']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def urn(name, x, y, z, s=1.0):
    lathe(name, M['byTrim'], [(r * s * S, h * s * S) for r, h in ((0.0, 0.0), (0.3, 0.0), (0.3, 0.15), (0.16, 0.3), (0.4, 0.7), (0.34, 1.0), (0.12, 1.2),
                                                                  (0.16, 1.32), (0.0, 1.6))], PL.p(x, y, z), segs=12, smooth=True)


def balusters(x0, y0, x1, y1, z, h=1.0, step=0.35):
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
    for k in range(n + 1):
        x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
        K.box('trim', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z, z + h)
    K.box('trim', min(x0, x1) - 0.12, min(y0, y1) - 0.12, max(x0, x1) + 0.12, max(y0, y1) + 0.12, z + h, z + h + 0.16)


# ------------------------------------------------------------------ the front block and its sandstone front on the street
K.box('stone', -12.0, -10.0, -5.0, 10.0, -0.5, 15.5)
K.box('stone', -12.6, -4.6, -12.0, 4.6, -0.5, 15.5)                      # the centre stepping forward
K.plinth('trim', rect(-12.0, -10.0, -5.0, 10.0), h=0.6, out=0.2)
K.plinth('trim', rect(-12.6, -4.6, -12.0, 4.6), h=0.7, out=0.2)
K.string_course('trim', rect(-12.0, -10.0, -5.0, 10.0), 6.0, out=0.2, h=0.3)
K.cornice('trim', rect(-12.0, -10.0, -5.0, 10.0), 15.5, out=0.55, h=0.8)
K.cornice('trim', rect(-12.6, -4.6, -12.0, 4.6), 15.6, out=0.55, h=0.8)
for y in (-7.3, 7.3):                                                    # the side bays
    K.window(-12.0, y, 1.2, 1.4, 3.2, -1.0, 0.0, 'round', frame='trim', glass='glass', bars=False)
    K.window(-12.0, y, 7.0, 1.4, 3.4, -1.0, 0.0, 'rect', frame='trim', glass='glass', hood='pediment')
    K.window(-12.0, y, 13.0, 1.2, 1.2, -1.0, 0.0, 'rect', frame='trim', glass='glass', sill=False, bars=False)
    K.relief('trim', -12.0, y + 1.75 * (1 if y > 0 else -1), -1.0, 0.0, -0.2, 0.22, [(-0.35, 0.6), (0.35, 0.6), (0.35, 14.7), (-0.35, 14.7)])
for x in (-10.0, -7.0):                                                  # the side facing the lane
    K.window(x, -10.0, 1.2, 1.3, 3.2, 0.0, -1.0, 'round', frame='trim', glass='glass', bars=False)
    K.window(x, -10.0, 7.0, 1.3, 3.4, 0.0, -1.0, 'rect', frame='trim', glass='glass', hood='cornice')
    K.window(x, -10.0, 13.0, 1.1, 1.2, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=False, bars=False)
for y in (-2.7, 0.0, 2.7):                                               # the centre: doors, arched windows, attic windows
    K.window(-12.6, y, 0.3, 1.5, 4.0, -1.0, 0.0, 'round', frame='trim', glass='door', sill=False, bars=False)
    K.window(-12.6, y, 7.0, 1.5, 4.0, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=False, bars=False)
    K.window(-12.6, y, 13.75, 1.1, 0.9, -1.0, 0.0, 'rect', frame='trim', glass='glass', sill=False, bars=False)
K.box('trim', -15.2, -4.9, -12.6, 4.9, -0.3, 0.2)                        # the steps
K.colonnade(-14.3, -4.1, -14.3, 4.1, 4, 0.2, 5.8, 0.32, M['byStone'], cap_mat=M['byTrim'], name='porch')
K.box('trim', -14.9, -4.8, -12.6, 4.8, 6.0, 6.45)                        # the balcony and its balustrade
balusters(-14.75, -4.6, -14.75, 4.6, 6.45)
for s in (-1, 1):
    balusters(-14.75, s * 4.6, -12.75, s * 4.6, 6.45)
K.colonnade(-12.95, -4.2, -12.95, 4.2, 4, 6.45, 6.15, 0.3, M['byStone'], cap_mat=M['byTrim'], name='upper')
K.box('trim', -13.35, -4.7, -12.6, 4.7, 12.6, 13.3)                      # the entablature
for s in (-1, 1):                                                        # the balustrade along the top
    balusters(-12.3, s * 5.1, -12.3, s * 9.9, 15.5, h=0.9)
    urn(f'urnSide{s}', -12.3, s * 9.6, 16.6, 0.9)
    urn(f'urnCentre{s}', -12.85, s * 4.3, 15.6, 1.0)
K.box('stone', -12.9, -3.6, -11.0, 3.6, 15.6, 18.0)                      # the attic, its crest and crown
K.box('trim', -13.1, -3.8, -10.8, 3.8, 18.0, 18.35)
K.relief('gold', -12.9, 0.0, -1.0, 0.0, -0.1, 0.18, [(-1.0, 16.0), (1.0, 16.0), (1.15, 17.0), (0.6, 17.7), (0.0, 17.85), (-0.6, 17.7), (-1.15, 17.0)])
lathe('crown', M['byGold'], [(r * S, h * S) for r, h in ((0.0, 0.0), (0.7, 0.0), (0.75, 0.3), (0.55, 0.5), (0.8, 0.9), (0.45, 1.0), (0.2, 1.3), (0.25, 1.5), (0.0, 1.7))],
      PL.p(-11.95, 0.0, 18.35), segs=16, smooth=True)
K.hip('roof', -12.0, -10.0, -5.0, 10.0, 15.5, 5.5, over=0.2)

# ------------------------------------------------------------------ the auditorium, cut open: walls, floor, benches
K.box('render', -5.0, 7.7, 15.0, 8.5, -0.5, 16.0)                       # the far wall
K.box('render', -5.0, -8.5, 15.0, -7.7, -0.5, 3.2)                      # the near wall, cut down
K.box('trim', -5.0, -8.6, 15.0, -7.6, 3.2, 3.4)
for x in (0.0, 5.0, 10.0):
    K.window(x, -8.5, 1.0, 1.1, 1.6, 0.0, -1.0, 'rect', frame='trim', glass='glass', depth=0.25)
K.box('wood', -5.0, -7.7, 14.2, 7.7, -0.5, FL)
K.box('tealDark', -5.0, 7.5, 14.2, 7.7, FL, 15.0)
for k in range(10):
    x = -1.2 + 1.2 * k
    for y0, y1 in ((-6.6, -0.7), (0.7, 5.2)):
        K.box('teal', x, y0, x + 0.45, y1, FL, FL + 0.45)
        K.box('wood', x - 0.12, y0, x, y1, FL, FL + 0.95)
K.box('wood', 12.2, -5.5, 12.4, 5.5, FL, FL + 0.9)                      # the orchestra's rail

# ------------------------------------------------------------------ the tiers of boxes: along the far wall and round the back
POSTS = [-3.0 + 1.85 * k for k in range(9)]
for i, z in enumerate(TZ):
    top = z + 2.65 if i < 3 else 15.0
    K.box('cream', -3.0, 5.6, 12.4, 7.5, z - 0.35, z)
    K.box('teal', -3.0, 5.6, 12.4, 5.8, z, z + 1.05)
    K.box('gold', -3.05, 5.52, 12.45, 5.85, z + 1.05, z + 1.17)
    K.box('gold', -3.0, 5.55, 12.4, 5.62, z + 0.15, z + 0.25)
    for x in POSTS:
        K.box('gold', x - 0.09, 5.55, x + 0.09, 5.75, z + 1.17, top)
    spans = ((-7.7, -2.6), (2.6, 5.6)) if i < 2 else ((-7.7, 5.6),)
    for y0, y1 in spans:
        K.box('cream', -5.0, y0, -3.0, y1, z - 0.35, z)
        K.box('teal', -3.2, y0, -3.0, y1, z, z + 1.05)
        K.box('gold', -3.25, y0, -2.95, y1, z + 1.05, z + 1.17)
for x in POSTS:                                                          # the pillars under the first tier
    K.box('cream', x - 0.15, 5.5, x + 0.15, 5.8, FL, TZ[0] - 0.35)
K.box('cream', -5.0, 6.4, 14.2, 7.7, 15.0, 16.0)                         # the cove at the top
K.box('gold', -5.0, 6.32, 14.2, 6.42, 14.8, 15.0)

# ------------------------------------------------------------------ the margrave's box: two tiers high, its canopy, drapes and crown
K.box('teal', -5.0, -2.6, -1.8, 2.6, TZ[0] - 0.35, TZ[0])
K.box('teal', -2.0, -2.6, -1.8, 2.6, TZ[0], TZ[0] + 1.05)
K.box('gold', -2.05, -2.65, -1.75, 2.65, TZ[0] + 1.05, TZ[0] + 1.17)
K.box('cream', -5.0, -2.9, -1.5, 2.9, 10.2, 10.55)
K.box('gold', -5.0, -2.95, -1.45, 2.95, 10.55, 10.7)
for s in (-1, 1):
    K.box('cream', -2.0, s * 2.6 - 0.15, -1.7, s * 2.6 + 0.15, TZ[0] + 1.17, 10.2)
    K.box('drape', -2.1, min(s * 2.0, s * 2.5), -1.6, max(s * 2.0, s * 2.5), 6.0, 10.2)
lathe('royalCrown', M['byGold'], [(r * S, h * S) for r, h in ((0.0, 0.0), (0.8, 0.0), (0.85, 0.35), (0.6, 0.55), (0.9, 1.0), (0.5, 1.1), (0.22, 1.45), (0.28, 1.65),
                                                               (0.0, 1.9))], PL.p(-3.2, 0.0, 10.7), segs=16, smooth=True)

# ------------------------------------------------------------------ the proscenium, its columns, crest, crown and curtain
K.box('cream', 14.2, -7.7, 15.0, -5.0, FL, 16.0)
K.box('cream', 14.2, 5.0, 15.0, 7.7, FL, 16.0)
K.box('cream', 14.2, -5.0, 15.0, 5.0, 12.6, 16.0)
for s in (-1, 1):
    K.box('teal', 13.5, min(s * 5.2, s * 7.4), 14.2, max(s * 5.2, s * 7.4), FL, 2.4)
    K.colonnade(13.85, s * 5.6, 13.85, s * 7.0, 2, 2.4, 9.9, 0.28, M['byCream'], cap_mat=M['byGold'], name=f'proscenium{s}')
    K.relief('drape', 14.2, s * 4.55, -1.0, 0.0, 0.0, 0.3, [(-0.6, 2.4), (0.6, 2.4), (0.4, 7.0), (0.7, 12.6), (-0.7, 12.6), (-0.4, 7.0)])
    K.blob('gold', 13.85, s * 4.55, 7.0, 0.3, 1.2)
K.box('gold', 13.45, -7.7, 14.2, 7.7, 12.3, 12.75)
K.relief('drape', 14.2, 0.0, -1.0, 0.0, 0.0, 0.25, [(-5.0, 12.6), (5.0, 12.6)] + [(5.0 - 10.0 * k / 20, 11.0 + 0.45 * abs(math.cos(math.pi * k / 4))) for k in range(21)])
K.relief('gold', 14.2, 0.0, -1.0, 0.0, -0.1, 0.3, [(-0.8, 12.9), (0.8, 12.9), (1.0, 13.6), (0.85, 14.3), (0.4, 14.7), (0.0, 14.8), (-0.4, 14.7), (-0.85, 14.3), (-1.0, 13.6)])
lathe('stageCrown', M['byGold'], [(r * S, h * S) for r, h in ((0.0, 0.0), (0.5, 0.0), (0.55, 0.25), (0.4, 0.4), (0.6, 0.7), (0.35, 0.8), (0.15, 1.05), (0.2, 1.2), (0.0, 1.35))],
      PL.p(14.0, 0.0, 14.7), segs=16, smooth=True)

# ------------------------------------------------------------------ the stage house: its walls, the stage, wings, borders, backdrop, trusses
K.box('wood', 15.0, -8.7, 27.2, 8.7, -0.5, 2.4)
K.box('render', 15.0, 8.7, 28.0, 9.5, -0.5, 20.0)
K.box('render', 14.2, 7.7, 15.0, 9.5, -0.5, 16.0)
K.box('render', 27.2, -9.5, 28.0, 8.7, -0.5, 20.0)
K.box('render', 14.2, -9.5, 27.2, -8.7, -0.5, 3.2)
K.box('render', 14.2, -8.7, 15.0, -7.7, -0.5, 3.2)
K.box('trim', 14.2, -9.6, 27.2, -8.6, 3.2, 3.4)
K.prism_x('render', 14.2, 15.0, [(-7.7, 16.0), (9.5, 16.0), (9.5, 20.0), (0.0, 26.0), (-7.7, 21.15)])
K.prism_x('render', 27.2, 28.0, [(-9.5, 20.0), (9.5, 20.0), (0.0, 26.0)])
K.box('trim', 13.9, -7.7, 14.2, 9.5, 15.8, 16.2)                         # the stage house's front: its cornice, corner strips, oval window
for y in (-7.3, 9.1):
    K.box('trim', 13.95, y - 0.4, 14.2, y + 0.4, 16.2, 20.0 if y > 0 else 21.0)
K.window(14.2, 0.9, 20.4, 1.4, 1.8, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=False, bars=False)
K.box('trim', -5.0, 7.6, 14.2, 8.6, 16.0, 16.25)                         # the cut walls' copings
K.box('trim', 15.0, 8.6, 28.1, 9.6, 20.0, 20.25)
for k, x in enumerate((17.0, 19.4, 21.8, 24.2)):
    h = 9.5 - 0.6 * k
    for s in (-1, 1):
        y0, y1 = sorted((s * (4.8 - 0.2 * k), s * 7.8))
        K.box('cream', x, y0, x + 0.12, y1, 2.4, 2.4 + h)
        K.box('teal', x - 0.05, (y0 + y1) / 2 - 0.35, x, (y0 + y1) / 2 + 0.35, 2.4, 2.4 + h - 1.0)
        K.box('gold', x - 0.06, y0, x, y1, 2.4 + h - 1.0, 2.4 + h - 0.7)
    K.box('drape', x - 0.6, -8.7, x - 0.45, 8.7, 12.8, 14.0)
K.box('sky', 26.8, -8.7, 27.2, 8.7, 2.4, 15.0)
for y in (-6.0, -2.0, 2.0, 6.0):
    K.box('cream', 26.7, y - 0.5, 26.8, y + 0.5, 2.4, 9.0)
K.box('cream', 26.7, -7.0, 26.8, 7.0, 9.0, 10.2)
K.box('gold', 26.66, -7.0, 26.7, 7.0, 9.6, 9.8)
for x in (17.5, 21.5, 25.5):
    for a, b in (((x, -9.5, 20.0), (x, 0.0, 26.0)), ((x, 0.0, 26.0), (x, 9.5, 20.0)), ((x, -9.5, 20.0), (x, 9.5, 20.0)), ((x, 0.0, 20.0), (x, 0.0, 26.0))):
        bar(f'truss{x:.0f}{a[1]:+.0f}{b[1]:+.0f}{b[2]:.0f}', M['byWood'], PL.p(*a), PL.p(*b), 0.35 * S)
bar('trussRidge', M['byWood'], PL.p(15.0, 0.0, 25.9), PL.p(27.2, 0.0, 25.9), 0.3 * S)

# ------------------------------------------------------------------ the town houses either side on the street
K.house(-12.0, 10.5, -4.0, 14.5, 11.0, 'hOchre', roof='roof', trim='trim', front=(-1.0, 0.0))
K.house(-12.0, 14.5, -4.5, 18.5, 12.0, 'hSage', roof='roof', trim='trim', front=(-1.0, 0.0), roof_kind='hip')
K.house(-12.0, -14.5, -6.0, -10.5, 7.5, 'hCream', roof='roof', trim='trim', front=(-1.0, 0.0))
K.house(-12.0, -18.5, -6.5, -14.5, 8.0, 'hBlue', roof='roof', trim='trim', front=(-1.0, 0.0), roof_kind='hip')
for y in (-9.0, 9.0, -17.0):
    K.lamp(-14.6, y, h=4.5, role='iron')

# ------------------------------------------------------------------ the garden on the cut side: hedges, benches, flower beds, a few low trees
for x0, x1 in ((-5.5, 4.0), (6.0, 16.0), (18.0, 26.5)):
    K.box('hedge', x0, -13.4, x1, -12.8, -0.1, 0.9)
for x in (0.0, 9.0, 20.0):
    K.box('wood', x - 0.9, -17.6, x + 0.9, -17.2, 0.4, 0.5)
    K.box('wood', x - 0.9, -17.75, x + 0.9, -17.62, 0.4, 0.95)
    for dx in (-0.8, 0.8):
        K.box('iron', x + dx - 0.05, -17.6, x + dx + 0.05, -17.2, -0.1, 0.4)
for k, (x, y) in enumerate(((4.5, -19.5), (14.5, -19.8), (23.5, -16.5))):
    annulus(f'bedRim{k}', M['byTrim'], 1.5 * S, 1.3 * S, PL.p(0, 0, Z0 - 0.1).z, PL.p(0, 0, Z0 + 0.3).z, segs=32, center=PL.xy(x, y))
    K.blob('flowers', x, y, 0.2, 1.3, 0.35)
for k, (x, y, h, r) in enumerate(((0.5, -21.0, 6.5, 2.0), (9.5, -22.5, 7.0, 2.1), (18.5, -21.0, 6.5, 2.0))):
    tree(f'tree{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='leaf' if k % 2 else 'leafDark', z=PL.p(0, 0, Z0).z)

# ------------------------------------------------------------------ people: the street, the parterre, the stage
SPOTS = [(-17.0, -6.0, Z0), (-18.5, 3.0, Z0), (-16.0, 12.0, Z0), (-13.8, -12.0, Z0), (-19.5, -14.0, Z0), (3.0, -11.0, Z0), (10.0, -15.5, Z0),
         (0.0, 0.0, FL), (6.0, -0.2, FL), (-2.0, -7.0, FL), (19.0, -1.5, 2.4), (21.0, 1.2, 2.4)]
K.people(SPOTS, PL.people_scale(), seed=1748)
K.build({'stone': M['byStone'], 'trim': M['byTrim'], 'render': M['byRender'], 'roof': M['byRoof'], 'teal': M['byTeal'], 'tealDark': M['byTealDark'],
         'cream': M['byCream'], 'gold': M['byGold'], 'wood': M['byWood'], 'drape': M['byDrape'], 'sky': M['bySky'], 'glass': M['glass'], 'door': M['door'],
         'iron': M['iron'], 'lampGlass': M['byLamp'], 'hedge': M['leafDark'], 'flowers': M['byFlowers'], 'hOchre': M['hOchre'], 'hSage': M['hSage'], 'hCream': M['hCream'], 'hBlue': M['hBlue']})

# turned so the front and the open side both face the camera
R = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bayreuth-opera')
