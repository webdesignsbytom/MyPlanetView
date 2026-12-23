# Bourges Cathedral (the Cathedral of Saint-Étienne), France, in the high-quality look (hq.py, parts.py), laid
# out in metres: the High Gothic cathedral with no transept, its long body stepping up in three heights from
# the low outer aisles to the inner aisles to the nave, pale limestone under blue-grey slate. The west front
# with its five portals in a row, each in its orders of arches under a crocketed gable, the door, the
# tympanum, the lintel and the trumeau, the buttresses between them with their pinnacles and the balustrade
# over them; the great west window (the grand housteau) as a rose in its square frame over a row of lancets,
# the balustrade at the foot of the gable, the gable with its little rose and crockets between two octagonal
# turrets with spirelets. The north tower (the Tour de Beurre, taller and flamboyant): corner shafts with
# big pinnacles, gabled windows, the pierced balustrade, the octagonal lantern and its dome and gilt finial;
# the south tower (the Tour Sourde), plain and square with its buttresses, louvred windows, cornice and
# corner pinnacles, held up by the massive buttress pier (the pilier butant) joined to it by an arch. Down
# both sides: the outer aisles' windows and the porches over the Romanesque doorways at the third bay, the
# inner aisles' clerestory, the nave's clerestory and balustrade, the buttress piers and intermediate piers
# with their pinnacles and the steep double flying buttresses, two tiers to each; the hemicycle of the choir
# with its five small radiating chapels corbelled out between the buttresses. The steps up to the portals,
# the paved close, the old town's houses, some half-timbered, and the archbishops' garden to the south-east:
# lawns in box hedges with beds of lavender, gravel walks, the round basin and its fountain, the clipped lime
# trees in rows; people. The statues and the carving of the portals are sculpture and are left out, and
# the bays are drawn a little wider and fewer than they are.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bourges-cathedral.py -- bourges-cathedral-1024.png 1024 bourges-cathedral.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.0202, origin=(0.0, -1.5))
S = PL.S

M['bgStone'] = cavity(material('bgStone', '#e9ddc3', 0.7, vary='#d8caab', vary_scale=22, bump=0.22, bump_scale=240), 0.02, 0.5)
M['bgShade'] = cavity(material('bgShade', '#cbbb9a', 0.75, vary='#baa986', vary_scale=22, bump=0.22, bump_scale=240), 0.02, 0.5)
M['bgTrim'] = material('bgTrim', '#f3ead6', 0.6, vary='#e4d9c1', vary_scale=20, bump=0.15, bump_scale=240)
M['bgSlate'] = banded(material('bgSlate', '#535d6b', 0.55, vary='#47505d', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 70.0, 0.3)
M['bgLead'] = material('bgLead', '#727b87', 0.45, vary='#636c78', vary_scale=14, metallic=0.3)
M['bgGlass'] = material('bgGlass', '#2c3850', 0.25, vary='#3b3150', vary_scale=8)
M['bgDark'] = material('bgDark', '#383431', 0.8, vary='#2e2a28', vary_scale=30)
M['bgDoor'] = material('bgDoor', '#5a3f2c', 0.7, vary='#4d3524', vary_scale=40)
M['bgStep'] = material('bgStep', '#d4c8b0', 0.8, vary='#c4b79d', vary_scale=30, bump=0.2, bump_scale=260)
M['bgSquare'] = ashlar('bgSquare', '#a59e93', '#888177', '#9b9489', 2.2, 1.6, S)
M['bgCobble'] = material('bgCobble', '#8d8881', 0.9, vary='#7d7871', vary_scale=60, bump=0.35, bump_scale=420)
M['bgLawn'] = material('bgLawn', '#6f9a45', 0.95, vary='#80aa52', vary_scale=14, bump=0.3, bump_scale=200)
M['bgGravel'] = material('bgGravel', '#d8cbb0', 0.95, vary='#c9bb9f', vary_scale=40, bump=0.3, bump_scale=380)
M['bgFlowers'] = material('bgFlowers', '#9a8ccc', 0.9, vary='#d9d3ee', vary_scale=60, bump=0.4, bump_scale=300)     # lavender
M['bgHedge'] = material('bgHedge', '#2f5b2f', 0.9, vary='#3a6a37', vary_scale=30, bump=0.4, bump_scale=200)
M['bgLime'] = material('bgLime', '#4f7f3b', 0.85, vary='#5f8f45', vary_scale=18, bump=0.45, bump_scale=140)
M['bgBark'] = material('bgBark', '#5e4a3b', 0.85, vary='#4e3c2f', vary_scale=30)
M['bgSpray'] = material('bgSpray', '#eaf2f5', 0.3)
M['bgTimber'] = material('bgTimber', '#6b4a35', 0.8, vary='#5c3e2b', vary_scale=30)
M['bgTile'] = banded(material('bgTile', '#8f5f47', 0.8, vary='#7d513b', vary_scale=20, bump=0.2, bump_scale=200), 'Z', 70.0, 0.3)
WALLS = (('#ebe1cd', '#ddd2bc'), ('#d9c4a0', '#cbb690'), ('#e6d6b8', '#d8c7a7'), ('#c9b79b', '#bba98d'))
for i, (c, v) in enumerate(WALLS):
    M[f'bgWall{i}'] = material(f'bgWall{i}', c, 0.85, vary=v, vary_scale=24, bump=0.15, bump_scale=200)

XF = -60.0                    # the west front's wall
XP = -63.2                    # the face of the range of five portals
XT0, XT1 = -61.5, -48.0       # the towers, west face to east face
XW, XE = -50.0, 40.0          # the first bay line, the hemicycle's centre
BAYS = [XW + 6.0 * k for k in range(16)]
YN, YI, YO = 7.6, 14.2, 20.6  # the walls of the nave, the inner aisles and the outer aisles
YC = 8.8                      # the central block of the front
YT0, YT1 = 13.8, 27.5         # the towers, inner face to outer face
ZN, ZR = 40.0, 52.0           # the nave's walls and ridge
ZI, ZIR = 25.0, 29.5          # the inner aisles' walls, their roofs against the nave
ZO, ZOR = 12.5, 16.5          # the outer aisles' walls, their roofs against the inner aisles
ZF = 1.2                      # the portals' floor, up the steps
ZP = 13.5                     # the top of the range of portals
BX, BY = 10.0, -53.0          # the garden's basin
PANELS = [(-19.0, -48.5, 4.0, -41.5), (16.0, -48.5, 40.0, -41.5), (-19.0, -65.0, 4.0, -58.0), (16.0, -63.0, 32.0, -58.0)]


# ------------------------------------------------------------------ the ground: the close, the streets, the garden
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if X > -24.0 and Y < -36.0:                                                   # the archbishops' garden
        if Y > -40.5 or X < -21.0 or abs(X - BX) < 2.0 or abs(Y - BY) < 2.0 or math.hypot(X - BX, Y - BY) < 6.0:
            return 3
        for x0, y0, x1, y1 in PANELS:
            if x0 < X < x1 and y0 < Y < y1:
                u, v = (X - (x0 + x1) / 2) / ((x1 - x0) * 0.33), (Y - (y0 + y1) / 2) / ((y1 - y0) * 0.3)
                return 4 if u * u + v * v < 1.0 else 2
        return 2
    if X > 30.0 and math.hypot(X - XE, Y) > 30.0:                                 # lawns round the chevet
        return 2
    if -36.0 < Y < 31.0:                                                          # the close round the cathedral
        return 0
    return 1


land = ground_tile(lambda x, y: 0.0, [M['bgSquare'], M['bgCobble'], M['bgLawn'], M['bgGravel'], M['bgFlowers']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def samples(x0=XW, n=18):
    """Points on the body's axis with the outward normal there: along the south side, round the
    hemicycle and back along the north side."""
    pts = [(x0, 0.0, 0.0, -1.0)]
    for k in range(n + 1):
        a = -math.pi / 2 + math.pi * k / n
        pts.append((XE, 0.0, math.cos(a), math.sin(a)))
    pts.append((x0, 0.0, 0.0, 1.0))
    return pts


def stadium(r, x0=XW):
    """The body's outline r metres out from its axis."""
    return [(ax + nx * r, ay + ny * r) for ax, ay, nx, ny in samples(x0)]


def lean_roof(r_out, z_out, r_in, z_in, thick=0.4):
    """A lean-to roof round the body, from its eaves (r_out out, at z_out) up to the wall at r_in, z_in."""
    bm, sm = K.bm('slate'), samples()

    def ring(r, z):
        return [bm.verts.new(PL.p(ax + nx * r, ay + ny * r, z)) for ax, ay, nx, ny in sm]

    ot, it, ob, ib = ring(r_out, z_out), ring(r_in, z_in), ring(r_out, z_out - thick), ring(r_in, z_in - thick)
    for k in range(len(sm) - 1):
        j = k + 1
        bm.faces.new((ot[k], ot[j], it[j], it[k]))
        bm.faces.new((ob[k], ib[k], ib[j], ob[j]))
        bm.faces.new((ot[k], ob[k], ob[j], ot[j]))
        bm.faces.new((it[k], it[j], ib[j], ib[k]))
    for k in (0, len(sm) - 1):
        bm.faces.new((ot[k], it[k], ib[k], ob[k]))


def crocket_gable(x, y, nx, ny, half, z0, z1, d=0.45):
    """A gable's coping up both edges, crockets along them and a finial at the top."""
    for sgn in (-1, 1):
        K.relief('trim', x, y, nx, ny, -0.1, d, [(sgn * (half + 0.5), z0 - 0.2), (0.0, z1 + 0.7), (0.0, z1 - 0.5), (sgn * (half - 0.5), z0 - 0.2)])
        for t in (0.2, 0.4, 0.6, 0.8):
            u = sgn * (half + 0.3) * (1 - t)
            K.blob('trim', x - ny * u + nx * d, y + nx * u + ny * d, z0 + (z1 - z0) * t + 0.6, 0.4)
    K.blob('trim', x + nx * d * 0.5, y + ny * d * 0.5, z1 + 1.3, 0.6, 1.6)


def gabled_window(x, y, z, w, h, nx, ny, glass='dark'):
    """A tall pointed window with a crocketed gable over its head."""
    K.gothic_window(x, y, z, w, h, nx, ny, lights=2, frame='trim', glass=glass)
    hw = w / 2 + 0.8
    K.relief('trim', x, y, nx, ny, -0.1, 0.4, [(-hw, z + h - 0.2), (hw, z + h - 0.2), (0.0, z + h + 3.4)])
    for sgn in (-1, 1):
        for t in (0.3, 0.65):
            u = sgn * hw * (1 - t)
            K.blob('trim', x - ny * u + nx * 0.4, y + nx * u + ny * 0.4, z + h - 0.2 + 3.6 * t + 0.25, 0.3)
    K.blob('trim', x + nx * 0.3, y + ny * 0.3, z + h + 3.7, 0.4, 1.5)


# ------------------------------------------------------------------ the body: outer aisles, inner aisles, nave
for r, z in ((YO, ZO), (YI, ZI), (YN, ZN)):
    K.solid('stone', stadium(r), -0.5, z)
K.plinth('trim', stadium(YO), h=1.0, out=0.3)
K.string_course('trim', stadium(YO), 2.6, out=0.2, h=0.3)
for r, z, out in ((YO, ZO, 0.6), (YI, ZI, 0.6), (YN, ZN, 0.7)):
    K.cornice('trim', stadium(r), z, out=out, h=0.9)
K.string_course('trim', stadium(YI), ZOR + 0.6, out=0.15, h=0.25)
K.string_course('trim', stadium(YN), ZIR + 0.6, out=0.15, h=0.25)
K.parapet(stadium(YN + 0.15, x0=XT1), ZN, h=1.0, spacing=0.9)

# the roofs: lean-tos over the aisles and the nave's steep roof, a half cone over the hemicycle
lean_roof(YO + 0.7, ZO - 0.1, YI, ZOR)
lean_roof(YI + 0.7, ZI - 0.1, YN, ZIR)
K.prism_x('slate', XW + 1.0, XE + 0.02, [(-(YN - 0.4), ZN + 0.2), (YN - 0.4, ZN + 0.2), (0.0, ZR)])
K.polygon_roof('slate', [(XE + (YN - 0.4) * math.cos(a), (YN - 0.4) * math.sin(a)) for a in [-math.pi / 2 + math.pi * k / 18 for k in range(19)]],
               (XE, 0.0, ZR), ZN + 0.2)
K.box('lead', XT1, -0.18, XE, 0.18, ZR - 0.15, ZR + 0.45)
for k in range(13):
    K.blob('lead', XT1 + 3.0 + 6.5 * k, 0.0, ZR + 0.75, 0.32, 1.5)
K.blob('lead', XE, 0.0, ZR + 1.1, 0.6, 1.8)

# windows: the outer aisles', the inner aisles' clerestory and the nave's clerestory, bay by bay
for s in (-1, 1):
    for k in range(1, 15):
        xc = BAYS[k] + 3.0
        if k != 1:
            K.gothic_window(xc, s * YO, 3.4, 2.4, 6.2, 0.0, s, lights=2, frame='trim', glass='glass')
        K.gothic_window(xc, s * YI, 17.4, 2.8, 5.8, 0.0, s, lights=2, frame='trim', glass='glass')
        K.gothic_window(xc, s * YN, 30.4, 3.2, 7.6, 0.0, s, lights=2, frame='trim', glass='glass')
for d in (-72.0, -36.0, 0.0, 36.0, 72.0):
    a = math.radians(d)
    c, s_ = math.cos(a), math.sin(a)
    K.gothic_window(XE + YI * c, YI * s_, 17.4, 2.4, 5.8, c, s_, lights=2, frame='trim', glass='glass')
    K.gothic_window(XE + YN * c, YN * s_, 30.4, 2.4, 7.6, c, s_, lights=2, frame='trim', glass='glass')


# ------------------------------------------------------------------ buttress piers, intermediate piers, flying buttresses
def buttressing(px, py, nx, ny):
    """At one bay line, (px, py) on the axis, (nx, ny) outward: the buttress pier against the outer aisle
    stepping back twice with its pinnacle, the intermediate pier on the inner aisle's wall with its own,
    and the two tiers of flying buttresses over each aisle."""
    x, y = px + nx * YO, py + ny * YO
    K.side_prism('stone', x, y, nx, ny, 2.2, [(-0.3, -0.5), (4.4, -0.5), (4.4, 7.4), (3.9, 8.6), (3.9, 17.2), (3.4, 18.4), (3.4, 26.6), (-0.3, 26.6)])
    K.side_prism('trim', x, y, nx, ny, 2.5, [(-0.3, 26.6), (3.6, 26.6), (3.6, 27.1), (-0.3, 27.1)])
    K.pinnacle(x + nx * 1.9, y + ny * 1.9, 27.1, 8.0, 1.5, shaft='stone', top='trim', crockets='trim')
    mx, my = px + nx * YI, py + ny * YI
    K.side_prism('stone', mx, my, nx, ny, 1.6, [(-0.6, ZO), (1.5, ZO), (1.5, 31.6), (-0.6, 31.6)])
    K.side_prism('trim', mx, my, nx, ny, 1.9, [(-0.7, 31.6), (1.6, 31.6), (1.6, 32.0), (-0.7, 32.0)])
    K.pinnacle(mx + nx * 0.45, my + ny * 0.45, 32.0, 6.4, 1.2, shaft='stone', top='trim', crockets='trim')

    def at(r):
        return px + nx * r, py + ny * r

    K.flying_buttress(*at(YO + 1.0), 24.6, *at(YI + 1.5), 27.8, w=0.8, thick=1.0, drop=3.6)
    K.flying_buttress(*at(YO + 1.0), 19.6, *at(YI + 1.5), 21.8, w=0.7, thick=0.8, drop=2.6)
    K.flying_buttress(*at(YI + 0.2), 30.6, *at(YN), 36.6, w=0.8, thick=1.0, drop=3.6)
    K.flying_buttress(*at(YI + 0.2), 27.6, *at(YN), 31.6, w=0.7, thick=0.8, drop=2.6)


for s in (-1, 1):
    for x in BAYS[1:15]:
        buttressing(x, 0.0, 0.0, float(s))
for d in (-90.0, -54.0, -18.0, 18.0, 54.0, 90.0):
    buttressing(XE, 0.0, math.cos(math.radians(d)), math.sin(math.radians(d)))

# the radiating chapels, corbelled out between the buttresses round the hemicycle
for k, d in enumerate((-72.0, -36.0, 0.0, 36.0, 72.0)):
    a = math.radians(d)
    cx, cy = XE + (YO + 0.5) * math.cos(a), (YO + 0.5) * math.sin(a)
    base = PL.p(cx, cy, 1.0)
    lathe(f'chapel{k}', M['bgStone'], [(0.0, 0.0), (0.7 * S, 0.0), (2.8 * S, 3.6 * S), (2.8 * S, 10.6 * S), (0.0, 10.6 * S)], base, segs=20)
    lathe(f'chapelBands{k}', M['bgTrim'], [(2.75 * S, 3.4 * S), (3.0 * S, 3.6 * S), (3.0 * S, 4.0 * S), (2.75 * S, 4.0 * S)], base, segs=20)
    lathe(f'chapelCornice{k}', M['bgTrim'], [(2.75 * S, 10.1 * S), (3.15 * S, 10.3 * S), (3.15 * S, 10.8 * S), (0.0, 10.8 * S)], base, segs=20)
    lathe(f'chapelRoof{k}', M['bgSlate'], [(3.1 * S, 10.7 * S), (0.0, 14.6 * S)], base, segs=20)
    for e in (-50.0, 0.0, 50.0):
        b = a + math.radians(e)
        wx, wy = cx + 2.75 * math.cos(b), cy + 2.75 * math.sin(b)
        K.opening('trim', wx, wy, 5.6, 1.4, 4.9, math.cos(b), math.sin(b), 'pointed', 0.3)
        K.opening('glass', wx, wy, 5.9, 0.85, 4.3, math.cos(b), math.sin(b), 'pointed', 0.42)

# the porches over the Romanesque doorways at the third bay, south and north
for s in (-1, 1):
    y0, y1 = s * YO, s * (YO + 6.2)
    K.box('stone', -45.4, y0, -36.6, y1, -0.5, 12.4)
    K.prism_y('stone', y0, y1, [(-45.4, 12.4), (-36.6, 12.4), (-41.0, 17.3)])
    K.prism_y('slate', y0, y1 + s * 0.6, [(-46.0, 12.3), (-41.0, 18.0), (-36.0, 12.3), (-36.5, 12.3), (-41.0, 17.45), (-45.5, 12.3)])
    K.band('trim', [(-45.4, min(y0, y1)), (-36.6, min(y0, y1)), (-36.6, max(y0, y1)), (-45.4, max(y0, y1))], 11.8, 12.4, 0.3)
    K.portal(-41.0, y1, 0.0, 3.6, 7.0, 0.0, float(s), orders=3, shape='pointed', frame='trim', inner='shade', door='door')
    K.opening('shade', -41.0, y1, 13.0, 1.6, 2.6, 0.0, float(s), 'pointed', 0.3)
    for xs, nxs in ((-36.6, 1.0), (-45.4, -1.0)):
        K.opening('trim', xs, s * (YO + 3.4), -0.1, 3.6, 8.2, nxs, 0.0, 'pointed', 0.3)
        K.opening('dark', xs, s * (YO + 3.4), 0.0, 2.8, 7.6, nxs, 0.0, 'pointed', 0.36)


# ------------------------------------------------------------------ the west front
# the central block, its gable and the parts over the inner aisles
K.box('stone', XF, -YC, XT1, YC, -0.5, ZN)
K.prism_x('stone', XF, XT1, [(-YC, ZN), (YC, ZN), (0.0, 54.0)])
crocket_gable(XF, 0.0, -1.0, 0.0, YC, ZN, 54.0)
K.rose(XF, 0.0, 45.6, 1.7, -1.0, 0.0, M['bgTrim'], M['bgGlass'], spokes=10, name='gableRose')
K.relief('shade', XF, 0.0, -1.0, 0.0, -0.1, 0.12, [(-6.4, 22.0), (6.4, 22.0), (6.4, 35.2), (-6.4, 35.2)])
K.rose(XF, 0.0, 28.6, 4.6, -1.0, 0.0, M['bgTrim'], M['bgGlass'], spokes=18, name='westRose')
K.row('trim', XF, 5.6, XF, -5.6, 5, 15.2, 1.9, 5.4, 'pointed', 0.3)
K.row('glass', XF, 5.6, XF, -5.6, 5, 15.6, 1.2, 4.7, 'pointed', 0.4)
K.box('trim', XF - 0.9, -YC, XF, YC, ZN - 2.3, ZN - 1.75)
K.parapet([(XF - 0.5, YC), (XF - 0.5, -YC)], ZN - 1.75, h=1.0, spacing=0.9)
for s in (-1, 1):
    K.prism_x('stone', XF, XT1, [(s * YT0, -0.5), (s * YC, -0.5), (s * YC, 30.0), (s * YT0, 27.0)])
    K.gothic_window(XF, s * 11.6, 15.8, 2.2, 8.0, -1.0, 0.0, lights=2, frame='trim', glass='glass')
    y = s * YC                                                                     # the turrets either side of the gable
    K.box('stone', XF - 1.4, y - 1.0, XF + 0.4, y + 1.0, -0.5, 36.0)
    base = PL.p(XF - 0.5, y, 36.0)
    lathe(f'turret{s}', M['bgStone'], [(1.15 * S, 0.0), (1.15 * S, 11.0 * S), (0.0, 11.0 * S)], base, segs=8)
    lathe(f'turretCornice{s}', M['bgTrim'], [(1.15 * S, 10.5 * S), (1.45 * S, 10.7 * S), (1.45 * S, 11.3 * S), (0.0, 11.3 * S)], base, segs=8)
    K.spire(XF - 0.5, y, 47.3, 1.3, 6.5, M['bgStone'], sides=8, crockets='trim', finial='stone', name=f'turretSpire{s}')
    for z in (38.5, 43.0):
        K.opening('dark', XF - 1.55, y, z, 0.4, 2.4, -1.0, 0.0, 'rect', 0.3)

# the range of five portals, the buttresses between them, the balustrade over them and the steps
K.box('stone', XP, -(YT1 - 0.5), XF, YT1 - 0.5, -0.5, ZP)
K.box('trim', XP - 0.4, -(YT1 - 0.5), XP, YT1 - 0.5, ZP - 0.7, ZP - 0.1)
K.parapet([(XP + 0.3, YT1 - 0.6), (XP + 0.3, -(YT1 - 0.6))], ZP, h=1.0, spacing=0.9)
PORTALS = [(0.0, 5.4, 9.4, 4, 6.0), (10.9, 3.6, 7.6, 3, 5.2), (-10.9, 3.6, 7.6, 3, 5.2), (19.3, 3.2, 7.0, 3, 5.0), (-19.3, 3.2, 7.0, 3, 5.0)]
for y, w, h, orders, gable in PORTALS:
    K.portal(XP, y, ZF, w, h, -1.0, 0.0, orders=orders, shape='pointed', frame='trim', inner='shade', door='door', gable=gable, crockets='trim')
    ht = 0.62 * w + 0.3                                                            # the tympanum in the door's head
    zt = ZF + h - ht
    K.opening('trim', XP, y, zt, w, ht, -1.0, 0.0, 'pointed', 0.3)
    K.opening('shade', XP, y, zt + ht * 0.36, w * 0.8, 0.18, -1.0, 0.0, 'rect', 0.34)
    K.opening('shade', XP, y, zt - 0.45, w, 0.45, -1.0, 0.0, 'rect', 0.34)
    K.opening('trim', XP, y, ZF, 0.5, zt - 0.45 - ZF, -1.0, 0.0, 'rect', 0.3)
for s in (-1, 1):
    for y0, y1 in ((4.9, 7.45), (14.35, 16.05), (22.55, YT1 - 0.5)):
        yc, w = s * (y0 + y1) / 2, y1 - y0
        K.side_prism('stone', XP, yc, -1.0, 0.0, w, [(-0.3, -0.5), (1.5, -0.5), (1.5, 12.6), (0.7, 14.2), (0.7, 15.6), (-0.3, 15.6)])
        K.pinnacle(XP - 0.2, yc, 15.6, 5.4, min(1.4, w - 0.3), shaft='stone', top='trim', crockets='trim')
prof = [(XP + 0.2, -0.5), (XP + 0.2, ZF)]
x = XP - 1.0
for k in range(6):
    prof += [(x, ZF - 0.2 * k), (x, ZF - 0.2 * (k + 1))]
    x -= 0.6
prof.append((x + 0.6, -0.5))
K.prism_y('step', -23.0, 23.0, prof)


# ------------------------------------------------------------------ the towers
def square(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# the Tour Sourde, south: plain and square, buttressed, its flat top behind a balustrade
SOUTH = square(XT0, -YT1, XT1, -YT0)
K.box('stone', XT0, -YT1, XT1, -YT0, -0.5, 56.0)
for z in (26.0, 40.0):
    K.string_course('trim', SOUTH, z, out=0.3, h=0.4)
K.cornice('trim', SOUTH, 56.0, out=0.7, h=1.0)
K.parapet([(XT0 + 0.3, -YT1 + 0.3), (XT1 - 0.3, -YT1 + 0.3), (XT1 - 0.3, -YT0 - 0.3), (XT0 + 0.3, -YT0 - 0.3)], 56.0, closed=True, h=1.1, spacing=0.9)
K.hip('lead', XT0 + 1.2, -YT1 + 1.2, XT1 - 1.2, -YT0 - 1.2, 56.0, 1.6, over=0.0)
for y in (-14.9, -26.4):
    K.buttress(XT0, y, -1.0, 0.0, 2.4, 1.6, 46.0, steps=3, z0=ZP)
for x in (-60.3, -49.2):
    K.buttress(x, -YT1, 0.0, -1.0, 2.4, 2.2, 46.0, steps=3, z0=-0.5)
for cx, cy in ((XT0 + 0.9, -YT1 + 0.9), (XT1 - 0.9, -YT1 + 0.9), (XT1 - 0.9, -YT0 - 0.9), (XT0 + 0.9, -YT0 - 0.9)):
    K.pinnacle(cx, cy, 56.0, 5.0, 1.4, shaft='stone', top='trim', crockets='trim')
for y in (-18.4, -23.0):
    K.gothic_window(XT0, y, 42.0, 2.4, 10.0, -1.0, 0.0, lights=2, frame='trim', glass='dark')
for x in (-57.2, -52.4):
    K.gothic_window(x, -YT1, 42.0, 2.4, 10.0, 0.0, -1.0, lights=2, frame='trim', glass='dark')
K.gothic_window(XT0, -20.7, 28.4, 2.4, 8.0, -1.0, 0.0, lights=2, frame='trim', glass='glass')
K.row('shade', XT0, -16.6, XT0, -24.7, 3, 16.0, 2.0, 8.0, 'pointed', 0.3)
K.row('shade', -58.8, -YT1, -50.8, -YT1, 3, 15.0, 2.0, 8.5, 'pointed', 0.3)
K.opening('door', -55.0, -YT1, 0.0, 1.8, 3.4, 0.0, -1.0, 'pointed', 0.3)

# the pilier butant: the great buttress pier holding up the Tour Sourde, joined to it by an arch
for x0, y0, x1, z0, z1 in ((-59.0, -36.0, -52.0, -0.5, 14.0), (-58.4, -35.3, -52.6, 14.0, 27.0), (-57.8, -34.6, -53.2, 27.0, 38.0)):
    K.box('stone', x0, y0, x1, -31.0, z0, z1)
    K.band('trim', square(x0, y0, x1, -31.0), z1 - 0.4, z1, 0.25)
K.box('trim', -58.0, -34.8, -53.0, -30.9, 38.0, 38.5)
K.pinnacle(-55.5, -32.8, 38.5, 9.0, 2.6, shaft='stone', top='trim', crockets='trim')
K.flying_buttress(-55.5, -32.0, 30.0, -55.5, -YT1, 34.0, w=4.4, thick=2.4, drop=9.0)
K.opening('shade', -55.5, -36.0, 2.0, 3.6, 9.5, 0.0, -1.0, 'pointed', 0.3)
K.opening('shade', -55.5, -35.3, 16.0, 3.0, 8.5, 0.0, -1.0, 'pointed', 0.3)
K.opening('shade', -59.0, -33.5, 2.0, 2.6, 9.5, -1.0, 0.0, 'pointed', 0.3)
K.opening('shade', -58.4, -33.2, 16.0, 2.2, 8.5, -1.0, 0.0, 'pointed', 0.3)

# the Tour de Beurre, north: flamboyant, its corner shafts and pinnacles, gabled windows, the lantern and dome
NORTH = square(XT0, YT0, XT1, YT1)
K.box('stone', XT0, YT0, XT1, YT1, -0.5, 52.0)
for z in (24.0, 35.5):
    K.string_course('trim', NORTH, z, out=0.3, h=0.4)
K.cornice('trim', NORTH, 52.0, out=0.7, h=1.0)
K.parapet([(XT0 + 0.3, YT0 + 0.3), (XT1 - 0.3, YT0 + 0.3), (XT1 - 0.3, YT1 - 0.3), (XT0 + 0.3, YT1 - 0.3)], 52.0, closed=True, h=1.2, spacing=0.8)
for cx in (XT0 - 0.3, XT1 + 0.3):
    for cy in (YT0 - 0.3, YT1 + 0.3):
        K.box('stone', cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2, -0.5, 50.5)
        for z in (24.0, 35.5, 44.0):
            K.band('trim', square(cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2), z - 0.2, z + 0.2, 0.2)
        K.pinnacle(cx, cy, 50.5, 11.0, 2.0, shaft='stone', top='trim', crockets='trim')
for y in (17.9, 23.4):
    gabled_window(XT0, y, 36.0, 2.6, 11.0, -1.0, 0.0)
for x in (-57.6, -51.9):
    gabled_window(x, YT0, 36.0, 2.6, 11.0, 0.0, -1.0)
gabled_window(XT0, 20.65, 26.0, 2.6, 6.0, -1.0, 0.0, glass='glass')
K.gothic_window(-54.75, YT0, 28.5, 2.4, 5.0, 0.0, -1.0, lights=2, frame='trim', glass='glass')
K.row('shade', XT0, 25.2, XT0, 16.1, 3, 15.5, 2.0, 7.5, 'pointed', 0.3)
LX, LY = (XT0 + XT1) / 2, (YT0 + YT1) / 2
base = PL.p(LX, LY, 52.0)
lathe('beurreLantern', M['bgStone'], [(3.4 * S, 0.0), (3.4 * S, 7.5 * S), (0.0, 7.5 * S)], base, segs=8)
lathe('beurreLanternBands', M['bgTrim'], [(3.4 * S, 0.0), (3.7 * S, 0.0), (3.7 * S, 0.5 * S), (3.4 * S, 0.5 * S)], base, segs=8)
lathe('beurreLanternCornice', M['bgTrim'], [(3.4 * S, 7.0 * S), (3.8 * S, 7.2 * S), (3.8 * S, 7.7 * S), (0.0, 7.7 * S)], base, segs=8)
lathe('beurreDome', M['bgLead'], [(3.5 * S, 0.0), (3.5 * S, 0.4 * S), (3.0 * S, 1.5 * S), (2.0 * S, 2.8 * S), (1.0 * S, 3.9 * S), (0.45 * S, 4.8 * S), (0.0, 5.3 * S)],
      PL.p(LX, LY, 59.6), segs=8, smooth=True)
lathe('beurreFinial', M['gold'], [(0.0, 0.0), (0.4 * S, 0.25 * S), (0.4 * S, 0.7 * S), (0.12 * S, 0.9 * S), (0.12 * S, 2.3 * S), (0.0, 2.5 * S)], PL.p(LX, LY, 64.7), segs=12)
for k in range(8):
    a = math.radians(22.5 + 45.0 * k)
    K.opening('trim', LX + 3.14 * math.cos(a), LY + 3.14 * math.sin(a), 53.0, 1.9, 5.0, math.cos(a), math.sin(a), 'pointed', 0.32)
    K.opening('dark', LX + 3.14 * math.cos(a), LY + 3.14 * math.sin(a), 53.3, 1.2, 4.4, math.cos(a), math.sin(a), 'pointed', 0.4)


# ------------------------------------------------------------------ the archbishops' garden
for x0, y0, x1, y1 in PANELS:                                                      # box hedges round the lawns
    K.box('hedge', x0, y0, x1, y0 + 0.6, -0.1, 0.8)
    K.box('hedge', x0, y1 - 0.6, x1, y1, -0.1, 0.8)
    K.box('hedge', x0, y0 + 0.6, x0 + 0.6, y1 - 0.6, -0.1, 0.8)
    K.box('hedge', x1 - 0.6, y0 + 0.6, x1, y1 - 0.6, -0.1, 0.8)
c = PL.p(BX, BY, 0.0)
annulus('basinRim', M['bgTrim'], 4.8 * S, 4.2 * S, c.z - 0.2 * S, c.z + 0.6 * S, segs=48, center=(c.x, c.y))
cylinder('basinWater', M['water'], 4.25 * S, 0.65 * S, PL.p(BX, BY, -0.2), segs=48)
lathe('basinJet', M['bgSpray'], [(0.0, 0.0), (0.7 * S, 0.0), (0.25 * S, 1.4 * S), (0.0, 2.8 * S)], PL.p(BX, BY, 0.4), segs=12, smooth=True)
LIMES = [(a, -38.2, b, -38.2) for a, b in ((-19.0, -8.0), (-5.0, 6.0), (14.0, 25.0), (28.0, 39.0), (42.0, 53.0))] + \
        [(-22.2, a, -22.2, b) for a, b in ((-44.0, -53.0), (-56.0, -65.0))]
for k, (x0, y0, x1, y1) in enumerate(LIMES):                                       # lime trees clipped into curtains on their trunks
    length = math.hypot(x1 - x0, y1 - y0)
    along_x = abs(x1 - x0) > abs(y1 - y0)
    size = (length * S, 3.0 * S, 3.6 * S) if along_x else (3.0 * S, length * S, 3.6 * S)
    box(f'limes{k}', M['bgLime'], PL.p((x0 + x1) / 2, (y0 + y1) / 2, 5.4), size, bevel=0.5 * S)
    for t in (0.12, 0.5, 0.88):
        cylinder(f'limeTrunk{k}_{t}', M['bgBark'], 0.28 * S, 3.8 * S, PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, -0.1), segs=8)
for k, (x, y, h) in enumerate(((46.0, -47.0, 9.0), (55.0, -40.0, 10.0), (64.0, 22.0, 10.0), (66.0, -14.0, 9.5), (58.0, 32.0, 9.0))):
    if PL.r(x, y) < PL.reach - 4.0:
        c = PL.p(x, y, 0.0)
        tree(f'tree{k}', c.x, c.y, h=h * S, r=3.6 * S, mat='bgLime', z=c.z)


# ------------------------------------------------------------------ the old town's houses
def fits(x0, y0, x1, y1, margin=1.5):
    return all(PL.r(x, y) < PL.reach - margin for x in (x0 - 0.5, x1 + 0.5) for y in (y0 - 0.5, y1 + 0.5))


def half_timber(x0, y0, x1, y1, h):
    """Posts and rails on a house's south front over its stone ground floor."""
    length = x1 - x0
    n = max(1, int(length / 2.8))
    for k in range(n + 1):
        K.relief('timber', x0 + length * k / n, y0, 0.0, -1.0, -0.1, 0.12, [(-0.16, 3.0), (0.16, 3.0), (0.16, h - 0.5), (-0.16, h - 0.5)])
    for f in range(1, int((h - 1.0) / 3.3) + 1):
        K.relief('timber', (x0 + x1) / 2, y0, 0.0, -1.0, -0.1, 0.09, [(-length / 2, 3.3 * f + 0.25), (length / 2, 3.3 * f + 0.25), (length / 2, 3.3 * f + 0.55), (-length / 2, 3.3 * f + 0.55)])


HOUSES = [(-48.0, -50.0, -41.0, -41.0, 11.5, 0, 'slate', True), (-41.0, -50.0, -34.0, -41.0, 12.5, 1, 'tile', False), (-34.0, -50.0, -26.5, -41.0, 11.0, 2, 'slate', True),
          (-38.0, -61.0, -32.0, -53.0, 10.5, 3, 'tile', True), (-32.0, -62.0, -26.0, -53.0, 12.0, 0, 'slate', False),
          (-58.0, 32.0, -51.0, 40.0, 12.0, 1, 'slate', True), (-51.0, 32.0, -44.0, 41.0, 13.0, 0, 'tile', False), (-44.0, 32.0, -37.0, 40.0, 11.0, 2, 'slate', True),
          (-37.0, 33.0, -30.0, 41.0, 12.5, 3, 'slate', False), (-28.0, 33.0, -20.0, 41.0, 12.0, 0, 'slate', True), (-20.0, 33.0, -13.0, 42.0, 13.0, 2, 'tile', False),
          (-12.0, 33.0, -4.0, 41.0, 12.0, 1, 'slate', False), (-4.0, 33.0, 4.0, 42.0, 13.0, 3, 'slate', True), (4.0, 33.0, 12.0, 41.0, 11.5, 0, 'tile', False),
          (12.0, 33.0, 20.0, 42.0, 12.5, 2, 'slate', True), (22.0, 32.0, 30.0, 40.0, 12.0, 1, 'slate', False), (30.0, 31.0, 38.0, 39.0, 11.0, 3, 'tile', True),
          (38.0, 31.0, 45.0, 38.0, 12.5, 0, 'slate', False), (46.0, 30.0, 53.0, 37.0, 11.0, 2, 'slate', True), (53.0, 28.0, 59.0, 35.0, 10.0, 1, 'tile', False),
          (-36.0, 44.0, -28.0, 52.0, 12.0, 2, 'slate', False), (-28.0, 44.0, -20.0, 52.0, 11.0, 0, 'tile', True), (-20.0, 44.0, -12.0, 52.0, 12.5, 3, 'slate', False),
          (-12.0, 44.0, -4.0, 53.0, 12.0, 1, 'slate', True), (-4.0, 44.0, 4.0, 52.0, 11.5, 2, 'tile', False), (4.0, 44.0, 12.0, 53.0, 13.0, 0, 'slate', False),
          (12.0, 44.0, 20.0, 52.0, 12.0, 3, 'slate', True), (20.0, 44.0, 28.0, 52.0, 11.0, 1, 'tile', False), (28.0, 43.0, 36.0, 50.0, 12.0, 2, 'slate', False),
          (36.0, 42.0, 44.0, 49.0, 11.5, 0, 'slate', True)]
for x0, y0, x1, y1, h, wall, roof, timber in HOUSES:
    if fits(x0, y0, x1, y1):
        K.house(x0, y0, x1, y1, h, f'wall{wall}', roof=roof, trim='htrim', front=(0.0, -1.0), door='door', glass='hglass')
        if timber:
            half_timber(x0, y0, x1, y1, h)

# ------------------------------------------------------------------ people
SPOTS = [(-70.0, -6.0), (-69.0, 8.0), (-68.5, -15.0), (-64.0, 1.0, ZF), (-64.0, -11.5, ZF), (-58.0, -40.0), (-49.0, -32.0), (-30.0, -31.5), (-12.0, -30.0),
         (6.0, -32.5), (24.0, -30.5), (44.0, -33.0), (10.0, -45.0), (10.5, -61.0), (-20.5, -55.0), (26.0, -53.0), (40.0, -39.0), (-6.5, -39.0),
         (-55.0, -44.0), (-68.5, 19.0), (58.0, -24.0)]
K.people(SPOTS, PL.people_scale(), seed=207)
K.build({'stone': M['bgStone'], 'shade': M['bgShade'], 'trim': M['bgTrim'], 'slate': M['bgSlate'], 'lead': M['bgLead'], 'glass': M['bgGlass'],
         'dark': M['bgDark'], 'door': M['bgDoor'], 'step': M['bgStep'], 'hedge': M['bgHedge'], 'timber': M['bgTimber'], 'htrim': M['bgTrim'],
         'hglass': M['window'], 'tile': M['bgTile'], 'wall0': M['bgWall0'], 'wall1': M['bgWall1'], 'wall2': M['bgWall2'], 'wall3': M['bgWall3']})

# turned so the west front and the long south side both face the camera
R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bourges-cathedral')
