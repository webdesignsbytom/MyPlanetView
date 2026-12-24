# Saltaire, West Yorkshire, in the high-quality look (hq.py, parts.py), laid out in metres: Titus Salt's
# model village of 1851-76 by the canal and the river. Salts Mill's long block in honey sandstone ashlar,
# five storeys of stone-framed sash windows over its plinth, quoins, string course and corbelled cornice
# under a hipped slate roof; the two Italianate towers on its front with their round-arched windows,
# belvederes and pyramid roofs, the arched entrance between them; its chimney in the manner of an Italian
# campanile, with its plinth, string courses, arcaded belvedere and corbelled cornice. The Congregational
# (now United Reformed) church: its semicircular portico of columns on curved steps, the round tower over
# it with its arched windows, its ring of columns and little dome; the nave with pilasters, round-arched
# windows, cornice and parapet. The workers' terraces in the same stone under slate roofs: sash windows,
# coloured doors under stone lintels, chimney stacks with pots on the party walls. The Leeds-Liverpool
# canal in its stone copings with a humped stone road bridge and a narrowboat; the towpath; the River
# Aire below its grassy bank; trees, lamps and people. The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P saltaire.py -- saltaire-1024.png 1024 saltaire.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.030, origin=(-2.0, 16.0))
S = PL.S

def dressed(mat, shade=0.97, groove=0.05):
    """Ashlar dressed smooth: the blocks barely differ in shade and the joints are faint, so the wall reads
    as smooth stone, not brick."""
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeTexBrick':
            nd.inputs['Color2'].default_value = (shade, shade, shade, 1.0)
            nd.inputs['Mortar Size'].default_value = 0.025 * S
        elif nd.bl_idname == 'ShaderNodeBump':
            nd.inputs['Strength'].default_value = groove
    return mat


M['slStone'] = dressed(ashlar('slStone', '#c4a26c', '#c9a874', '#c8a771', 3.2, 0.6, S))
M['slTrim'] = material('slTrim', '#dcc79c', 0.8, vary='#d2bd92', vary_scale=30, bump=0.2, bump_scale=200)
M['slSlate'] = banded(material('slSlate', '#4b5058', 0.7, vary='#444950', vary_scale=30), 'Z', 1.0 / (0.35 * S), strength=0.3)
M['slGlass'] = material('slGlass', '#2f3a48', 0.3)
M['slDoor'] = material('slDoor', '#4a3424', 0.6)
M['slDark'] = material('slDark', '#26272b', 0.85)
M['slPot'] = material('slPot', '#b5774a', 0.8)
M['slIron'] = material('slIron', '#2a2a2d', 0.5)
DOORS = {'doorA': '#1f3a5f', 'doorB': '#2d5a3a', 'doorC': '#1e1e22', 'doorD': '#4c3a63'}
for key, hexa in DOORS.items():
    M['sl' + key] = material('sl' + key, hexa, 0.5)
M['slRiver'] = material('slRiver', '#4a6f7a', 0.05, vary='#56808a', vary_scale=3, coat=0.7, bump=0.1, bump_scale=40)
M['slCanal'] = material('slCanal', '#3f5f52', 0.05, vary='#4a6b5d', vary_scale=3, coat=0.7)
M['slSetts'] = masonry('slSetts', '#77716a', '#4f4a44', scale=1 / (0.6 * S), rough=0.9, vary='#857f77')
M['slLawn'] = material('slLawn', '#6f9c48', 0.95, vary='#7ea852', vary_scale=14, bump=0.3, bump_scale=200)
M['slGravel'] = material('slGravel', '#bdb3a0', 0.9, vary='#b1a793', vary_scale=200, bump=0.3, bump_scale=600)
M['slTree'] = material('slTree', '#4a7a37', 0.85, vary='#578a40', vary_scale=14, bump=0.5, bump_scale=120)
M['slLamp'] = material('slLamp', '#f3e2b0', 0.3)
M['slBoatGreen'] = material('slBoatGreen', '#2f5a3c', 0.45, coat=0.3)
M['slBoatCream'] = material('slBoatCream', '#efe4c4', 0.5)
M['slBoatYellow'] = material('slBoatYellow', '#e8b93a', 0.45, coat=0.3)

G = 1.5                                      # the village's ground above the river
CANAL = (-15.5, -8.0)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ground(X, Y):
    """The river at 0 below its grassy bank, the canal's water at 0.9, the village at G."""
    if CANAL[0] < Y < CANAL[1]:
        return 0.9
    if Y < -21.5:
        return G * smooth((Y + 25.0) / 3.5)
    return G


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if CANAL[0] < Y < CANAL[1]:
        return 4
    if z < 0.05 * S:
        return 0
    if Y < CANAL[0]:
        if -19.6 < Y < -17.6:
            return 3
        return 2
    if -38.0 < X < -20.0 and -8.0 < Y < 27.0 or X < -46.6 and 4.0 < Y < 22.0:
        return 2
    return 1


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['slRiver'], M['slSetts'], M['slLawn'], M['slGravel'], M['slCanal']], pick, rings=360, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
# The village is drawn with its ground at 0 and lifted by G at the end; the narrowboat is drawn after, on the canal.


def ring(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def corners(role, x0, y0, x1, y1, z0, z1, w=0.9, out=0.15):
    """Quoins at a block's four corners, standing out `out` metres from both faces."""
    for cx, sx in ((x0, 1.0), (x1, -1.0)):
        for cy, sy in ((y0, 1.0), (y1, -1.0)):
            K.box(role, cx - sx * out, cy - sy * out, cx + sx * (w - out), cy + sy * (w - out), z0, z1)


def corbels(x0, y0, x1, y1, z, step=1.2):
    """A row of corbels under a cornice along a wall from (x0, y0) to (x1, y1), its face to the right."""
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    for k in range(int(length / step)):
        t = (k + 0.5) / int(length / step)
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        K.side_prism('trim', px, py, nx, ny, 0.3, [(-0.1, z - 0.7), (0.15, z - 0.7), (0.45, z), (-0.1, z)])


# ------------------------------------------------------------------ Salts Mill
MX0, MX1, MY0, MY1, MH = -10.0, 38.0, 0.0, 18.0, 21.0
TOWERS = ((8.0, 13.5), (19.5, 25.0))
DOOR = 16.5
K.box('stone', MX0, MY0, MX1, MY1, -0.5, MH)
K.band('trim', ring(MX0, MY0, MX1, MY1), -0.5, 1.0, 0.15)
K.band('trim', ring(MX0, MY0, MX1, MY1), 4.0, 4.35, 0.15)
corners('trim', MX0, MY0, MX1, MY1, 1.0, MH - 1.0)
K.band('trim', ring(MX0, MY0, MX1, MY1), MH - 1.0, MH - 0.6, 0.3)
K.band('trim', ring(MX0, MY0, MX1, MY1), MH - 0.6, MH, 0.7)
corbels(MX0, MY0, MX1, MY0, MH - 1.0, 1.4)
corbels(MX0, MY1, MX0, MY0, MH - 1.0, 1.4)
K.hip('slate', MX0, MY0, MX1, MY1, MH, 3.2, over=0.5)
for f in range(5):
    z = 1.4 + 4.0 * f
    for k in range(15):
        x = MX0 + 1.6 + 3.2 * k
        if all(abs(x - (a + b) / 2) > 3.6 for a, b in TOWERS) and abs(x - DOOR) > 2.6:
            K.window(x, MY0, z, 1.3, 2.3, 0.0, -1.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
    for k in range(5):
        K.window(MX0, MY0 + 2.2 + 3.4 * k, z, 1.3, 2.3, -1.0, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
for tx0, tx1 in TOWERS:                                                         # the Italianate towers on the front
    tcx = (tx0 + tx1) / 2
    K.box('stone', tx0, MY0 - 1.5, tx1, 5.0, -0.5, 27.0)
    corners('trim', tx0, MY0 - 1.5, tx1, 5.0, 1.0, 26.2, w=0.8)
    K.band('trim', ring(tx0, MY0 - 1.5, tx1, 5.0), -0.5, 1.0, 0.15)
    K.band('trim', ring(tx0, MY0 - 1.5, tx1, 5.0), 21.6, 22.0, 0.2)
    K.band('trim', ring(tx0, MY0 - 1.5, tx1, 5.0), 26.2, 27.0, 0.6)
    corbels(tx0, MY0 - 1.5, tx1, MY0 - 1.5, 26.2, 0.9)
    for z in (1.4, 5.4, 9.4, 13.4, 17.4):
        K.window(tcx, MY0 - 1.5, z, 1.3, 2.5, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
    for su in (-1.0, 1.0):
        K.window(tcx + su * 1.1, MY0 - 1.5, 22.6, 0.8, 2.6, 0.0, -1.0, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.3)
    K.window(tx0, 1.75, 22.6, 0.8, 2.6, -1.0, 0.0, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.3)
    K.polygon_roof('slate', [(tx0 - 0.4, MY0 - 1.9), (tx1 + 0.4, MY0 - 1.9), (tx1 + 0.4, 5.4), (tx0 - 0.4, 5.4)], (tcx, 1.75, 31.0), 27.0)
    K.blob('iron', tcx, 1.75, 31.2, 0.25, 1.0)
K.portal(DOOR, MY0, 0.0, 3.0, 4.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='stone', door='door')
for z in (6.4, 11.4, 16.4):
    K.window(DOOR, MY0, z, 1.8, 3.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)

# the chimney, an Italian campanile
CHX, CHY = -2.0, 24.0
K.box('stone', CHX - 3.2, CHY - 3.2, CHX + 3.2, CHY + 3.2, -0.5, 5.0)
K.band('trim', ring(CHX - 3.2, CHY - 3.2, CHX + 3.2, CHY + 3.2), 4.5, 5.2, 0.3)
CHM_AT = PL.p(CHX, CHY, 0.0)
CHM = Matrix.Translation(CHM_AT) @ Matrix.Rotation(math.radians(45.0), 4, 'Z') @ Matrix.Translation(-CHM_AT)
lathe('chimneyShaft', M['slStone'], [(2.6 * math.sqrt(2.0) * S, 0.0), (2.1 * math.sqrt(2.0) * S, 39.0 * S)], PL.p(CHX, CHY, 5.2), segs=4, matrix=CHM)
for z in (16.0, 30.0):
    hw = 2.6 - 0.5 * (z - 5.2) / 39.0
    K.band('trim', ring(CHX - hw, CHY - hw, CHX + hw, CHY + hw), z, z + 0.5, 0.25)
BH = 2.5
K.box('stone', CHX - BH, CHY - BH, CHX + BH, CHY + BH, 44.0, 49.5)
K.band('trim', ring(CHX - BH, CHY - BH, CHX + BH, CHY + BH), 43.6, 44.4, 0.4)
corners('trim', CHX - BH, CHY - BH, CHX + BH, CHY + BH, 44.4, 49.5, w=0.6, out=0.12)
for fx, fy, nx, ny in ((CHX, CHY - BH, 0.0, -1.0), (CHX - BH, CHY, -1.0, 0.0), (CHX, CHY + BH, 0.0, 1.0), (CHX + BH, CHY, 1.0, 0.0)):
    for su in (-1.0, 1.0):
        u = su * 0.9
        K.window(fx - ny * u, fy + nx * u, 45.0, 0.9, 3.0, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.3)
K.band('trim', ring(CHX - BH, CHY - BH, CHX + BH, CHY + BH), 49.5, 50.0, 0.4)
K.band('trim', ring(CHX - BH, CHY - BH, CHX + BH, CHY + BH), 50.0, 50.6, 0.8)
corbels(CHX - BH, CHY - BH, CHX + BH, CHY - BH, 49.5, 0.8)
corbels(CHX - BH, CHY + BH, CHX - BH, CHY - BH, 49.5, 0.8)
K.box('stone', CHX - 1.8, CHY - 1.8, CHX + 1.8, CHY + 1.8, 50.0, 51.6)
K.band('trim', ring(CHX - 1.8, CHY - 1.8, CHX + 1.8, CHY + 1.8), 51.2, 51.8, 0.3)

# ------------------------------------------------------------------ the Congregational church
CX, CY = -28.0, 4.0
K.box('stone', -33.0, CY, -23.0, 26.0, -0.5, 12.0)
K.band('trim', ring(-33.0, CY, -23.0, 26.0), -0.5, 0.9, 0.15)
K.band('trim', ring(-33.0, CY, -23.0, 26.0), 11.2, 12.0, 0.5)
K.band('trim', ring(-33.0, CY, -23.0, 26.0), 12.0, 12.9, -0.35)
K.pilasters(-33.0, 26.0, -33.0, CY, 6, 0.9, 11.2, w=0.9, out=0.3, role='trim')
for k in range(6):
    K.window(-33.0, 26.0 - 22.0 * (k + 0.5) / 6, 3.4, 1.6, 4.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
K.hip('slate', -32.6, CY + 0.4, -23.4, 25.6, 12.0, 2.6, over=0.0)
lathe('urcSteps', M['slTrim'], [(6.6 * S, 0.0), (6.6 * S, 0.45 * S), (6.0 * S, 0.45 * S), (6.0 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(CX, CY, 0.0), segs=48)
lathe('urcCore', M['slStone'], [(3.4 * S, 0.0), (3.4 * S, 8.0 * S), (0.0, 8.0 * S)], PL.p(CX, CY, 0.9), segs=48)
K.opening('door', CX, CY - 3.4, 0.9, 1.6, 3.6, 0.0, -1.0, 'round', 0.4)
for k in range(9):
    a = math.radians(180.0 + 22.5 * k)
    px, py = CX + 5.1 * math.cos(a), CY + 5.1 * math.sin(a)
    K.colonnade(px, py, px, py, 1, 0.9, 8.0, 0.42, M['slTrim'], name=f'urcPortico{k}')
lathe('urcEntablature', M['slTrim'], [(5.7 * S, 0.0), (5.7 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(CX, CY, 8.9), segs=48)
lathe('urcAttic', M['slStone'], [(5.2 * S, 0.0), (5.2 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(CX, CY, 9.8), segs=48)
lathe('urcTower', M['slStone'], [(3.6 * S, 0.0), (3.6 * S, 6.0 * S), (0.0, 6.0 * S)], PL.p(CX, CY, 10.5), segs=48)
lathe('urcTowerBand', M['slTrim'], [(3.9 * S, 0.0), (3.9 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(CX, CY, 16.5), segs=48)
for a in (-90.0, 180.0, 0.0, 90.0):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    K.window(CX + 3.6 * c, CY + 3.6 * s_, 12.0, 1.1, 2.8, c, s_, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
lathe('urcCore2', M['slStone'], [(2.3 * S, 0.0), (2.3 * S, 5.4 * S), (0.0, 5.4 * S)], PL.p(CX, CY, 17.1), segs=32)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    px, py = CX + 3.1 * math.cos(a), CY + 3.1 * math.sin(a)
    K.colonnade(px, py, px, py, 1, 17.1, 5.0, 0.3, M['slTrim'], name=f'urcRing{k}')
lathe('urcTopCornice', M['slTrim'], [(3.7 * S, 0.0), (3.7 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(CX, CY, 22.1), segs=32)
K.dome(CX, CY, 22.8, 2.9, 2.9, M['slStone'], ribs=8, rib_mat=M['slTrim'], lantern_mat=M['slTrim'], finial='ball', finial_mat=M['slTrim'], name='urcDome')


# ------------------------------------------------------------------ the workers' terraces
def terrace(x0, y0, x1, y1, n, front, seed):
    """A terrace of n houses: two storeys of stone under a slate roof along the row, sash windows and
    coloured doors under stone lintels on the front, chimney stacks with pots on the party walls."""
    H, along_x = 7.2, front[1] != 0.0
    K.box('stone', x0, y0, x1, y1, -0.5, H)
    K.band('trim', ring(x0, y0, x1, y1), -0.5, 0.4, 0.08)
    K.band('trim', ring(x0, y0, x1, y1), H - 0.35, H, 0.25)
    if along_x:
        mid, rise = (y0 + y1) / 2, (y1 - y0) * 0.32
        K.prism_x('slate', x0 - 0.3, x1 + 0.3, [(y0 - 0.4, H - 0.1), (y1 + 0.4, H - 0.1), (mid, H + rise)])
        K.prism_x('stone', x0, x1, [(y0, H), (y1, H), (mid, H + rise - 0.3)])
        fa, fb, face = (x0, y0), (x1, y0), y0
    else:
        mid, rise = (x0 + x1) / 2, (x1 - x0) * 0.32
        K.prism_y('slate', y0 - 0.3, y1 + 0.3, [(x0 - 0.4, H - 0.1), (x1 + 0.4, H - 0.1), (mid, H + rise)])
        K.prism_y('stone', y0, y1, [(x0, H), (x1, H), (mid, H + rise - 0.3)])
        fa, fb, face = (x0, y1), (x0, y0), x0
    nx, ny = front
    doors = list(DOORS)
    for k in range(n + 1):
        t = k / n
        px, py = fa[0] + (fb[0] - fa[0]) * t, fa[1] + (fb[1] - fa[1]) * t
        if along_x:
            K.chimney(px, mid, H + rise - 1.0, 2.2, w=0.9, role='stone', cap='trim')
            pots = ((px - 0.22, mid), (px + 0.22, mid))
        else:
            K.chimney(mid, py, H + rise - 1.0, 2.2, w=0.9, role='stone', cap='trim')
            pots = ((mid, py - 0.22), (mid, py + 0.22))
        for j, (qx, qy) in enumerate(pots):
            cylinder(f'pot{face:+.0f}_{k}_{j}', M['slPot'], 0.13 * S, 0.5 * S, PL.p(qx, qy, H + rise + 1.55), segs=8)
        if k == n:
            break
        qa, qb = (fb[0] - fa[0]) / n, (fb[1] - fa[1]) / n
        dx, dy = px + qa * 0.25, py + qb * 0.25                             # the door's bay
        wx, wy = px + qa * 0.68, py + qb * 0.68                             # the window's bay
        K.window(dx, dy, 0.0, 1.0, 2.2, nx, ny, frame='trim', glass=doors[(k + seed) % 4], sill=False, bars=False, depth=0.25)
        K.relief('trim', dx, dy, nx, ny, -0.1, 0.25, [(-0.8, 2.45), (0.8, 2.45), (0.8, 2.85), (-0.8, 2.85)])
        K.window(wx, wy, 0.9, 1.2, 1.6, nx, ny, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
        K.window(dx, dy, 4.2, 1.0, 1.5, nx, ny, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
        K.window(wx, wy, 4.2, 1.2, 1.5, nx, ny, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)


terrace(-40.0, 30.0, -14.0, 37.5, 5, (0.0, -1.0), 0)
terrace(-32.0, 44.0, -8.0, 51.0, 5, (0.0, -1.0), 1)
terrace(-43.0, -7.0, -35.5, 0.5, 2, (0.0, -1.0), 2)
terrace(-46.0, 4.0, -39.5, 22.0, 3, (-1.0, 0.0), 3)

# ------------------------------------------------------------------ the canal: copings, the road bridge; the towpath
for y0, y1 in ((CANAL[0] - 0.7, CANAL[0] + 0.4), (CANAL[1] - 0.4, CANAL[1] + 0.7)):
    K.clipped('trim', [(-90.0, y0), (90.0, y0), (90.0, y1), (-90.0, y1)], -1.2, 0.12)
ARCH = [(-15.5 + 7.5 * (1 - math.cos(math.pi * t / 10)) / 2, -0.6 + 2.1 * math.sin(math.pi * t / 10)) for t in range(11)]
BRIDGE = [(-17.0, -0.6)] + ARCH + [(-6.5, -0.6), (-6.5, 0.2), (-9.0, 1.7), (-11.75, 2.2), (-14.5, 1.7), (-17.0, 0.2)]
K.prism_x('stone', -18.5, -12.5, BRIDGE)
for xa, xb in ((-18.7, -18.0), (-13.0, -12.3)):
    K.prism_x('trim', xa, xb, [(-17.0, 0.2), (-14.5, 1.7), (-11.75, 2.2), (-9.0, 1.7), (-6.5, 0.2), (-6.5, 1.25), (-9.0, 2.75), (-11.75, 3.25), (-14.5, 2.75), (-17.0, 1.25)])


def tree(j, x, y, h):
    bar(f'treeTrunk{j}', M['trunk'], PL.p(x, y, -0.2), PL.p(x, y, h - 3.0), 0.4 * S)
    K.blob('tree', x, y, h - 2.4, 3.0, 0.8)
    for a in range(6):
        ang = 2 * math.pi * a / 6 + j
        K.blob('tree', x + 2.2 * math.cos(ang), y + 2.2 * math.sin(ang), h - 3.0 + 0.3 * (a % 2), 2.1, 0.75)
    K.blob('tree', x + 0.3, y - 0.2, h - 0.9, 2.1, 0.75)


for k in range(3):                                                             # Row E's front gardens: low walls, hedges
    y0 = 4.0 + 6.0 * k
    K.box('trim', -49.0, y0 + 0.1, -48.6, y0 + 5.9, 0.0, 0.9)
    K.box('trim', -49.0, y0 - 0.15, -46.0, y0 + 0.15, 0.0, 0.9)
    K.blob('tree', -47.4, y0 + 1.6, 0.7, 0.9, 0.8)
    K.blob('tree', -47.6, y0 + 4.4, 0.7, 0.9, 0.8)
for j, (x, y, h) in enumerate(((-30.0, -19.0, 9.5), (2.0, -19.5, 8.5), (24.0, -19.0, 9.0), (-36.0, 25.5, 9.0), (-16.0, 26.5, 8.5), (-9.0, 32.0, 9.0),
                               (12.0, 26.0, 9.5), (26.0, 30.0, 9.0), (36.0, 24.0, 8.5), (-44.0, 30.0, 8.0), (-36.0, 41.0, 8.0), (-4.0, 47.0, 8.5))):
    if PL.r(x, y) + 4.5 < PL.reach - 0.6:
        tree(j, x, y, h)
for x, y in ((-30.0, -17.0), (-8.0, -17.0), (14.0, -17.0), (30.0, -17.0), (-19.6, -4.0), (-11.4, -4.0), (-19.6, 14.0), (-11.4, 14.0)):
    K.lamp(x, y, h=4.0, role='iron')
SPOTS = [(-30.0, -18.5), (-20.0, -18.0), (-5.0, -18.6), (10.0, -18.2), (24.0, -18.5), (-15.5, -11.75, 2.2), (-15.5, -3.0), (-15.5, 8.0),
         (2.0, -4.0), (DOOR, -2.5), (30.0, -5.0), (-28.0, -3.5, 0.9), (-30.0, -7.0), (-26.0, 28.0), (-36.0, 27.5), (-40.0, -8.5), (-30.0, 40.5)]
K.people(SPOTS, PL.people_scale(), seed=1853)
ROLES = {'stone': M['slStone'], 'trim': M['slTrim'], 'slate': M['slSlate'], 'glass': M['slGlass'], 'door': M['slDoor'], 'dark': M['slDark'],
         'iron': M['slIron'], 'tree': M['slTree'], 'lampGlass': M['slLamp']}
for key in DOORS:
    ROLES[key] = M['sl' + key]
K.build(ROLES)
LIFT = Matrix.Translation((0.0, 0.0, G * S))
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = LIFT @ ob.matrix_world

# ------------------------------------------------------------------ the narrowboat, on the canal's water at 0.9
B = Kit(PL)
NB0, NB1, NBY = 0.0, 17.0, -11.75
B.box('hull', NB0 + 0.6, NBY - 1.0, NB1, NBY + 1.0, 0.5, 1.4)
B.solid('hull', [(NB1, NBY - 1.0), (NB1 + 2.0, NBY), (NB1, NBY + 1.0)], 0.5, 1.55)
B.solid('hull', [(NB0 + 0.6, NBY - 1.0), (NB0 + 0.6, NBY + 1.0), (NB0, NBY)], 0.5, 1.4)
B.box('cream', NB0 + 0.55, NBY - 1.05, NB1, NBY + 1.05, 1.28, 1.42)
B.box('hull', NB0 + 2.5, NBY - 0.85, NB0 + 15.0, NBY + 0.85, 1.42, 2.5)
B.box('yellow', NB0 + 2.45, NBY - 0.9, NB0 + 15.05, NBY + 0.9, 2.28, 2.5)
B.box('cream', NB0 + 2.35, NBY - 0.95, NB0 + 15.15, NBY + 0.95, 2.5, 2.62)
for k in range(7):
    B.opening('glass', NB0 + 3.6 + 1.7 * k, NBY - 0.85, 1.7, 0.45, 0.45, 0.0, -1.0, 'round', 0.1)
cylinder('boatStove', M['slIron'], 0.1 * S, 0.6 * S, PL.p(NB0 + 13.5, NBY + 0.3, 2.62), segs=8)
bar('boatTiller', M['slIron'], PL.p(NB0 + 0.4, NBY, 1.5), PL.p(NB0 - 0.6, NBY, 2.3), 0.06 * S)
B.people([(NB0 + 1.2, NBY, 1.4)], PL.people_scale(), seed=3)
B.build({'hull': M['slBoatGreen'], 'cream': M['slBoatCream'], 'yellow': M['slBoatYellow'], 'glass': M['slGlass']}, name='boat')

# turned so the mill's front, the church's portico and the terraces face the camera
R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('saltaire')
