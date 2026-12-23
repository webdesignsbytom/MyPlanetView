# The Ducal Palace of Urbino in the high-quality look (hq.py, parts.py), laid out in metres, drawn smaller
# and closer together than it is. The Torricini front at the top of its hillside: the two slim round
# towers of warm brown brick with their stone bands, slit windows, corbelled stone crowns and pointed
# lead spires, framing the stack of three pale stone loggias, each an arch in its pilasters with its
# balustrade and entablature, over the doorway and windows. Behind, the long palace wings with their
# rows of stone-framed windows, cornices and low hipped roofs; beside them, the cathedral with its pale
# front, its pilasters and arched windows, and its dome on a drum with ribs and lantern; the brick
# houses of the town edge with their roofs. The paved terrace on its brick retaining wall with its
# stone stair, the lawn below with its path, cypresses and trees, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P urbino.py -- urbino-1024.png 1024 urbino.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(0.0, 8.0))
S = PL.S
M['urBrick'] = cavity(material('urBrick', '#9f7458', 0.85, vary='#966c52', vary_scale=18, bump=0.15, bump_scale=250), 0.03, 0.5)
M['urStone'] = cavity(material('urStone', '#e6dccb', 0.7, vary='#ddd2bf', vary_scale=14, bump=0.1, bump_scale=200), 0.03, 0.45)
M['urTile'] = cavity(banded(material('urTile', '#8c6a53', 0.7, vary='#83624c', vary_scale=20, bump=0.2, bump_scale=250), 'Z', 0.314 / (0.4 * S), strength=0.3), 0.02, 0.5)
M['urLead'] = material('urLead', '#727a80', 0.45, vary='#687076', vary_scale=20, bump=0.1, bump_scale=200)
M['urDome'] = cavity(material('urDome', '#c4c6bf', 0.5, vary='#babcb5', vary_scale=14, bump=0.1, bump_scale=200), 0.02, 0.4)
M['urPave'] = material('urPave', '#cfc3ae', 0.85, vary='#c4b8a2', vary_scale=30, bump=0.2, bump_scale=300)
M['urLawn'] = material('urLawn', '#6f9a47', 0.9, vary='#7fa652', vary_scale=8, bump=0.4, bump_scale=300)
M['urCypress'] = material('urCypress', '#355c33', 0.85, vary='#41693c', vary_scale=14, bump=0.3, bump_scale=120)
Z0 = 0.05
TW = 5.9                                              # the towers' distance from the middle
TR = 2.5                                              # their radius
LZ = (9.0, 15.0, 21.0)                                # the loggias' sills
T = 3.6                                               # the palace terrace above the lawn below
WY = (-3.6, -2.6)                                     # its retaining wall


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def gh(mx, my):
    return Z0 + T * smooth((my + 3.0) / 2.5) - 0.8 * smooth((-4.0 - my) / 14.0)


def ght(mx, my):
    """The ground measured from the terrace, on which the palace and the town are built."""
    return gh(mx, my) - T


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if my > -0.6:
        return 1
    if abs(mx + 11.0) < 1.0 and my < -7.8:
        return 2
    return 0


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['urLawn'], M['urPave'], M['gravel']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def cone(role, cx, cy, z0, z1, r, n):
    bm = K.bm(role)
    base = [bm.verts.new(PL.p(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z0)) for k in range(n)]
    apex = bm.verts.new(PL.p(cx, cy, z1))
    bm.faces.new(list(reversed(base)))
    for k in range(n):
        bm.faces.new((base[k], base[(k + 1) % n], apex))


def wing(x0, y0, x1, y1, z0, h, rows, front_sides):
    """A palace wing: brick walls, a stone base and cornice, rows of stone-framed windows on the faces
    given, and a low hipped roof."""
    out = rect(x0, y0, x1, y1)
    K.box('brick', x0, y0, x1, y1, z0, h)
    K.band('stone', out, z0, 0.8, 0.15)
    K.cornice('stone', out, h, out=0.5, h=0.6)
    for side in front_sides:
        if side == 'front':
            (ax, ay), (bx, by), nx, ny = (x0, y0), (x1, y0), 0.0, -1.0
        else:
            (ax, ay), (bx, by), nx, ny = (x0, y0), (x0, y1), -1.0, 0.0
        n = max(2, int(math.hypot(bx - ax, by - ay) / 3.0))
        for k in range(n):
            t = (k + 0.5) / n
            for z in rows:
                K.window(ax + (bx - ax) * t, ay + (by - ay) * t, z, 1.2, 2.1, nx, ny, frame='stone', glass='glass', hood='cornice', depth=0.25)
        K.string_course('stone', out, rows[-1] - 0.9, out=0.15, h=0.3)
    K.hip('tile', x0, y0, x1, y1, h + 0.5, 3.2, over=0.5)


# ------------------------------------------------------------------ the Torricini: the loggia stack between its towers
K.box('brick', -3.7, 0.0, 3.7, 7.0, -0.5, 28.0)
K.box('stone', -3.3, -0.25, 3.3, 0.0, -0.5, 28.0)
K.band('stone', rect(-3.7, 0.0, 3.7, 7.0), -0.5, 0.9, 0.15)
K.opening('stone', 0.0, 0.0, 0.0, 2.6, 4.2, 0.0, -1.0, 'round', 0.5)
K.opening('door', 0.0, 0.0, 0.0, 1.9, 3.8, 0.0, -1.0, 'round', 0.56)
for x in (-2.0, 2.0):
    K.window(x, 0.0, 5.2, 0.9, 1.6, 0.0, -1.0, frame='stone', glass='glass', hood='cornice', depth=0.3)
for z in LZ:
    K.box('stone', -3.6, -0.6, 3.6, -0.25, z - 0.5, z)
    for s in (-1, 1):
        K.box('stone', s * 2.55 - 0.42, -0.7, s * 2.55 + 0.42, -0.25, z, z + 5.4)
        K.box('stone', s * 2.55 - 0.55, -0.8, s * 2.55 + 0.55, -0.25, z + 5.1, z + 5.45)
    K.opening('stone', 0.0, -0.25, z, 4.0, 4.9, 0.0, -1.0, 'round', 0.5)
    K.opening('shade', 0.0, -0.25, z + 0.05, 3.3, 4.6, 0.0, -1.0, 'round', 0.56)
    K.box('stone', -1.75, -0.75, 1.75, -0.45, z + 0.95, z + 1.15)
    for k in range(7):
        x = -1.5 + 0.5 * k
        K.box('stone', x - 0.1, -0.7, x + 0.1, -0.5, z, z + 0.95)
    K.box('stone', -3.6, -0.9, 3.6, -0.25, z + 5.45, z + 6.0)
K.cornice('stone', rect(-3.7, -0.25, 3.7, 7.0), 28.0, out=0.5, h=0.6)
K.hip('tile', -3.7, -0.25, 3.7, 7.0, 28.5, 2.0, over=0.4)

# ------------------------------------------------------------------ the two towers
for s in (-1, 1):
    tx, ty = s * TW, 0.4
    cylinder(f'tower{s:+d}', M['urBrick'], TR * S, 33.0 * S, PL.p(tx, ty, -5.5), segs=40)
    for z in (-1.0, 8.0, 18.0, 24.0):
        cylinder(f'band{s:+d}{z:.0f}', M['urStone'], (TR + 0.12) * S, 0.45 * S, PL.p(tx, ty, z), segs=40)
    cylinder(f'corbels{s:+d}', M['urStone'], (TR + 0.3) * S, 1.1 * S, PL.p(tx, ty, 26.0), segs=40)
    cylinder(f'crown{s:+d}', M['urStone'], (TR + 0.45) * S, 0.45 * S, PL.p(tx, ty, 27.1), segs=40)
    cylinder(f'parapet{s:+d}', M['urBrick'], (TR + 0.3) * S, 1.6 * S, PL.p(tx, ty, 27.5), segs=40)
    cylinder(f'eave{s:+d}', M['urStone'], (TR + 0.5) * S, 0.3 * S, PL.p(tx, ty, 29.1), segs=40)
    cone('lead', tx, ty, 29.4, 35.5, TR + 0.45, 32)
    K.blob('stone', tx, ty, 35.6, 0.35)
    for k in range(14):
        a = 2 * math.pi * k / 14
        K.box('stone', tx + (TR + 0.38) * math.cos(a) - 0.18, ty + (TR + 0.38) * math.sin(a) - 0.18,
              tx + (TR + 0.38) * math.cos(a) + 0.18, ty + (TR + 0.38) * math.sin(a) + 0.18, 25.5, 26.1)
    for a_deg in (-150.0, -110.0, -70.0, -30.0):
        a = math.radians(a_deg)
        nx, ny = math.cos(a), math.sin(a)
        for z in (3.5, 12.0, 20.5):
            K.window(tx + TR * nx, ty + TR * ny, z, 0.45, 1.4, nx, ny, 'round', frame='stone', glass='shade', sill=False, depth=0.3)
        K.window(tx + (TR + 0.3) * nx, ty + (TR + 0.3) * ny, 27.9, 0.4, 0.8, nx, ny, 'rect', frame='stone', glass='shade', sill=False, bars=False, depth=0.3)

# ------------------------------------------------------------------ the palace behind, its wings, the cathedral
K.box('brick', -8.5, 7.0, 8.5, 22.0, -0.5, 20.0)
K.cornice('stone', rect(-8.5, 7.0, 8.5, 22.0), 20.0, out=0.5, h=0.6)
K.hip('tile', -8.5, 7.0, 8.5, 22.0, 20.5, 3.6, over=0.5)
for y in (10.0, 13.5, 17.0, 20.5):
    K.window(-8.5, y, 17.0, 1.1, 1.9, -1.0, 0.0, frame='stone', glass='glass', hood='cornice', depth=0.25)
wing(8.4, 1.0, 18.0, 12.0, -0.5, 16.5, (2.0, 6.5, 11.5), ('front',))
wing(-18.0, 2.0, -8.4, 11.0, -0.5, 15.0, (2.0, 6.5, 11.0), ('front', 'side'))
DC = (-15.0, 21.0)
K.box('stone', -19.0, 13.0, -11.0, 27.0, -0.5, 16.5)
K.cornice('stone', rect(-19.0, 13.0, -11.0, 27.0), 16.5, out=0.45, h=0.6)
K.box('stone', -19.0, 13.0, -11.0, 27.0, 17.1, 17.3)
K.pilasters(-19.0, 27.0, -19.0, 13.0, 4, 0.8, 16.0, w=1.0, out=0.35, role='stone')
for y in (14.75, 18.25, 21.75, 25.25):
    K.window(-19.0, y, 6.5, 1.2, 3.2, -1.0, 0.0, 'round', frame='stone', glass='glass', sill=False, depth=0.25)
cylinder('drum', M['urStone'], 4.6 * S, 5.4 * S, PL.p(*DC, 17.0), segs=40)
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    K.box('stone', DC[0] + 4.65 * math.cos(a) - 0.25, DC[1] + 4.65 * math.sin(a) - 0.25, DC[0] + 4.65 * math.cos(a) + 0.25, DC[1] + 4.65 * math.sin(a) + 0.25, 17.0, 22.4)
    b = a + math.pi / 12
    K.window(DC[0] + 4.6 * math.cos(b), DC[1] + 4.6 * math.sin(b), 18.2, 0.9, 2.4, math.cos(b), math.sin(b), 'round', frame='stone', glass='shade', sill=False, depth=0.3)
cylinder('drumCornice', M['urStone'], 4.95 * S, 0.5 * S, PL.p(*DC, 22.4), segs=40)
DOME = ((0.0, 0.0), (4.7, 0.0), (4.55, 1.2), (4.2, 2.6), (3.5, 4.0), (2.5, 5.1), (1.3, 5.8), (0.0, 6.0))
lathe('dome', M['urDome'], [(r * S, h * S) for r, h in DOME], PL.p(*DC, 22.9), segs=48)
for k in range(12):
    a = 2 * math.pi * k / 12
    tube(f'rib{k}', M['urStone'], [PL.p(DC[0] + (r + 0.05) * math.cos(a), DC[1] + (r + 0.05) * math.sin(a), 22.9 + h).to_tuple() for r, h in DOME[1:-1]], 0.14 * S)
cylinder('lantern', M['urStone'], 1.1 * S, 2.4 * S, PL.p(*DC, 28.4), segs=16)
cone('dome', DC[0], DC[1], 30.8, 32.4, 1.3, 16)
K.blob('stone', DC[0], DC[1], 32.5, 0.3)


# ------------------------------------------------------------------ the brick houses of the town edge
def casa(x0, y0, x1, y1, h, z0):
    out = rect(x0, y0, x1, y1)
    K.box('brick', x0, y0, x1, y1, z0, h)
    K.band('stone', out, h - 0.35, h, 0.12)
    n = max(2, int((x1 - x0) / 2.6))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        for z in [v for v in (1.2, 4.4, 7.6) if v + 2.0 < h]:
            if z > Z0 + 0.4 + ght(x, y0):
                K.window(x, y0, z, 0.9, 1.5, 0.0, -1.0, frame='stone', glass='glass', sill=True, depth=0.2)
    K.hip('tile', x0, y0, x1, y1, h, 2.2, over=0.5)


for x0, y0, x1, y1, h in ((19.0, -2.0, 25.0, 4.0, 9.5), (19.5, 4.5, 25.0, 10.0, 11.0), (18.5, 12.5, 24.0, 17.0, 9.0),
                          (-25.0, -2.0, -19.5, 3.0, 9.0), (-25.0, 3.5, -19.0, 9.0, 10.5), (-18.5, -12.0, -13.5, -7.0, 4.2)):
    casa(x0, y0, x1, y1, h, ght(x0, y0) - 0.2)

SPOTS = [(-1.5, -0.3, Z0), (2.0, -0.4, Z0), (6.0, -0.8, Z0), (-7.0, 0.4, Z0), (12.0, -0.2, Z0)]
K.people(SPOTS, PL.people_scale(), seed=1474)
K.build({'brick': M['urBrick'], 'stone': M['urStone'], 'tile': M['urTile'], 'lead': M['urLead'], 'dome': M['urDome'], 'shade': M['shadow'],
         'door': M['door'], 'glass': M['glass']})
for ob in set(bpy.data.objects) - BEFORE:                                 # all of it stands on the terrace
    ob.location.z += T * S

# ------------------------------------------------------------------ the terrace wall, its stair, the lawn below: cypresses, trees, people
K2 = Kit(PL)
half = math.sqrt((PL.reach - 0.4) ** 2 - (WY[0] - PL.oy) ** 2)
for x0, x1 in ((PL.ox - half, -12.1), (-9.9, PL.ox + half)):
    K2.box('brick', x0, WY[0], x1, WY[1], -0.4, T + 0.8)
    K2.box('stone', x0, WY[0] - 0.12, x1, WY[1] + 0.12, T + 0.8, T + 1.05)
    K2.box('stone', x0, WY[0] - 0.1, x1, WY[0], -0.4, 0.5)
n = 12
for k in range(n):
    y = -8.0 + 7.5 * k / n
    K2.box('stone', -12.0, y, -10.0, -0.5, -0.4, Z0 + T * (k + 1) / n)
for k, (x, y, h) in enumerate(((-15.5, -10.5, 9.0), (-8.0, -15.5, 8.0), (-12.5, -17.0, 7.0), (11.5, -9.0, 9.0), (14.5, -12.0, 8.0), (9.0, -15.0, 7.0))):
    g = gh(x, y)
    cylinder(f'cypressTrunk{k}', M['trunk'], 0.2 * S, 1.6 * S, PL.p(x, y, g), segs=8)
    K2.blob('cypress', x, y, g + h * 0.55, 1.1, h * 0.5 / 1.1)
for k, (x, y) in enumerate(((18.0, -9.0), (-21.0, -8.5))):
    tree(f'oak{k}', *PL.xy(x, y), h=7.0 * S, r=2.6 * S, mat='leafDark' if k else 'leaf', z=PL.p(0, 0, gh(x, y)).z)
K2.people([(-11.0, -9.5, gh(-11.0, -9.5)), (-4.0, -12.0, gh(-4.0, -12.0)), (5.0, -6.0, gh(5.0, -6.0))], PL.people_scale(), seed=1475)
K2.build({'brick': M['urBrick'], 'stone': M['urStone'], 'cypress': M['urCypress']}, name='low')

# turned so the Torricini face the camera, the cathedral's dome showing beside them
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('urbino')
