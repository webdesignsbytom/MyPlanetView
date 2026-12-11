# The Bauhaus building at Dessau in the high-quality look (hq.py), laid out in metres (its wings drawn a
# little closer, and the Prellerhaus turned so its balconies face the camera): Gropius's white pinwheel of
# flat-roofed wings on a dark grey plinth; the workshop wing wrapped in its curtain wall of glass on thin
# dark mullions, the white stair strip at its end with the vertical letters BAUHAUS; the two-storey bridge
# on its pillars over the road to the vocational school's wing with its ribbon windows; the low wing of the
# hall and canteen; the five-storey Prellerhaus of studios with its little cantilevered balconies; round
# about lawns, paths, a few trees and people.
# Run: blender -b --factory-startup -P bauhaus.py -- bauhaus-1024.png 1024 bauhaus.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1926)
S = 0.036               # metres to the tile's units
CX0, CY0 = 1.0, 2.0     # the plan's middle
RC = 1.48 / S

M['bhWhite'] = cavity(material('bhWhite', '#f3f2ee', 0.8, vary='#e8e7e2', vary_scale=20, bump=0.08, bump_scale=300), 0.02, 0.5)
M['bhPlinth'] = material('bhPlinth', '#56585b', 0.8, vary='#4c4e51', vary_scale=20, bump=0.1, bump_scale=200)
M['bhGlass'] = material('bhGlass', '#56718a', 0.12, vary='#6683a0', vary_scale=2, metallic=0.2, coat=0.7)
M['bhFrame'] = material('bhFrame', '#26282b', 0.45, metallic=0.4)
M['bhRoof'] = material('bhRoof', '#a9a8a3', 0.9, vary='#9c9b96', vary_scale=40, bump=0.2, bump_scale=500)
M['bhLawn'] = material('bhLawn', '#5ea53c', 0.85, vary='#549637', vary_scale=8, bump=0.15, bump_scale=400)
M['bhPave'] = material('bhPave', '#cfc9bd', 0.8, vary='#c2bbad', vary_scale=40, bump=0.15, bump_scale=500)
M['bhRoad'] = material('bhRoad', '#6b6966', 0.9, vary='#62605d', vary_scale=40, bump=0.15, bump_scale=600)
M['bhRed'] = material('bhRed', '#b7372c', 0.6)
bpy.data.objects['turf'].data.materials[0] = M['bhLawn']


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
WHITE, PLINTH, GLASS, FRAME, ROOF = (bmesh.new() for _ in range(5))


def box3(bm, x0, y0, x1, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def block(x0, y0, x1, y1, zp, z1):
    """A wing: the dark plinth to zp, white walls to z1, a parapet and the flat roof."""
    box3(PLINTH, x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, -0.2, zp)
    box3(WHITE, x0, y0, x1, y1, zp, z1)
    box3(WHITE, x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, z1, z1 + 0.7)
    box3(ROOF, x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, z1 + 0.7, z1 + 0.75)


def ribbon(face, a0, a1, c, z0, z1, step=1.1, out=0.05):
    """A ribbon window on a face ('-y', '+y', '-x', '+x' at coordinate c), from a0 to a1 along it."""
    s = -1 if face[0] == '-' else 1
    if face[1] == 'y':
        box3(GLASS, a0, c, a1, c + s * out, z0, z1)
        box3(FRAME, a0 - 0.08, c + s * out, a1 + 0.08, c + s * (out + 0.05), z0 - 0.08, z0)
        box3(FRAME, a0 - 0.08, c + s * out, a1 + 0.08, c + s * (out + 0.05), z1, z1 + 0.08)
        n = max(1, int((a1 - a0) / step))
        for k in range(n + 1):
            u = a0 + (a1 - a0) * k / n
            box3(FRAME, u - 0.05, c + s * out, u + 0.05, c + s * (out + 0.05), z0, z1)
    else:
        box3(GLASS, c, a0, c + s * out, a1, z0, z1)
        box3(FRAME, c + s * out, a0 - 0.08, c + s * (out + 0.05), a1 + 0.08, z0 - 0.08, z0)
        box3(FRAME, c + s * out, a0 - 0.08, c + s * (out + 0.05), a1 + 0.08, z1, z1 + 0.08)
        n = max(1, int((a1 - a0) / step))
        for k in range(n + 1):
            u = a0 + (a1 - a0) * k / n
            box3(FRAME, c + s * out, u - 0.05, c + s * (out + 0.05), u + 0.05, z0, z1)


def curtain(face, a0, a1, c, z0, z1, pw=1.05, ph=0.95):
    """The curtain wall: one sheet of glass on a fine grid of dark mullions, hung in front of the floors."""
    s = -1 if face[0] == '-' else 1
    ribbon(face, a0, a1, c, z0, z1, step=pw, out=0.35)
    n = int((z1 - z0) / ph)
    for k in range(1, n):
        z = z0 + (z1 - z0) * k / n
        if face[1] == 'y':
            box3(FRAME, a0, c + s * 0.35, a1, c + s * 0.38, z - 0.03, z + 0.03)
        else:
            box3(FRAME, c + s * 0.35, a0, c + s * 0.38, a1, z - 0.03, z + 0.03)


# ------------------------------------------------------------------ the workshop wing and its curtain wall
WX0, WX1, WY0, WY1 = -26.0, -4.0, -20.0, -3.0
ZP, ZW = 2.6, 16.2
block(WX0, WY0, WX1, WY1, ZP, ZW)
curtain('-y', WX0 - 0.35, WX1 - 4.0, WY0, ZP + 0.3, ZW - 0.6)
curtain('-x', WY0 - 0.35, WY1 - 5.0, WX0, ZP + 0.3, ZW - 0.6)
curtain('+x', WY0 - 0.35, WY1 - 1.0, WX1, ZP + 0.3, ZW - 0.6)
for k in range(10):                                                    # the plinth's basement windows
    ribbon('-y', WX0 + 1.0 + 2.1 * k, WX0 + 2.4 + 2.1 * k, WY0 - 0.15, 0.6, 1.9, step=0.7, out=0.04)
# the white stair strip at the wing's end, the letters running down it
box3(WHITE, WX0 - 0.05, WY1 - 5.0, WX0 + 0.6, WY1, ZP, ZW)
for k in range(4):
    ribbon('-x', WY1 - 4.2, WY1 - 3.0, WX0 - 0.05, ZP + 1.5 + 3.4 * k, ZP + 3.0 + 3.4 * k, step=0.6, out=0.04)
box3(PLINTH, WX0 - 0.2, WY1 - 2.6, WX0 - 0.05, WY1 - 0.6, -0.2, 2.6)

# ------------------------------------------------------------------ the bridge over the road and the vocational school
BX0, BX1, BY0, BY1 = -21.0, -9.0, WY1, 11.0
ZB0, ZB1 = 5.0, 12.4
box3(WHITE, BX0, BY0, BX1, BY1, ZB0, ZB1)
box3(WHITE, BX0 - 0.1, BY0, BX1 + 0.1, BY1, ZB1, ZB1 + 0.7)
box3(ROOF, BX0 + 0.3, BY0, BX1 - 0.3, BY1, ZB1 + 0.7, ZB1 + 0.75)
for z0 in (ZB0 + 0.9, ZB0 + 4.6):
    ribbon('-x', BY0 + 0.3, BY1 - 0.3, BX0, z0, z0 + 2.2)
    ribbon('+x', BY0 + 0.3, BY1 - 0.3, BX1, z0, z0 + 2.2)
for y in (BY0 + 3.0, BY0 + 7.0):
    for x in (BX0 + 1.0, BX1 - 1.0):
        box3(WHITE, x - 0.35, y - 0.35, x + 0.35, y + 0.35, -0.2, ZB0)
SX0, SX1, SY0, SY1 = -25.0, -5.0, BY1, 24.0
block(SX0, SY0, SX1, SY1, ZP, 15.4)
for k in range(3):
    z0 = ZP + 1.2 + 4.0 * k
    ribbon('-x', SY0 + 1.0, SY1 - 1.0, SX0, z0, z0 + 2.2)
    ribbon('+x', SY0 + 1.0, SY1 - 1.0, SX1, z0, z0 + 2.2)
    ribbon('+y', SX0 + 1.0, SX1 - 1.0, SY1, z0, z0 + 2.2)

# ------------------------------------------------------------------ the low wing and the Prellerhaus
LX0, LX1, LY0, LY1 = WX1, 13.0, -13.0, -4.0
block(LX0, LY0, LX1, LY1, 1.0, 6.4)
ribbon('-y', LX0 + 1.0, LX1 - 1.0, LY0, 2.0, 5.2)
ribbon('+y', LX0 + 1.0, LX1 - 1.0, LY1, 2.0, 5.2)
box3(WHITE, LX0 + 3.0, LY0 - 2.6, LX0 + 9.0, LY0, 5.6, 6.0)                          # the canopy over the door
box('door', M['bhRed'], P(LX0 + 6.0, LY0 - 0.04, 1.0 + 1.3), (2.0 * S, 0.06 * S, 2.6 * S), bevel=0)
PX0, PX1, PY0, PY1 = LX1, 25.0, -16.0, 12.0
ZPR = 18.4
block(PX0, PY0, PX1, PY1, ZP, ZPR)
BAL = bmesh.new()
for f in range(5):
    z = ZP + 0.4 + 3.1 * f
    ribbon('+x', PY0 + 1.0, PY1 - 1.0, PX1, z + 1.0, z + 2.6, step=1.4)
    for k in range(4):
        x = PX0 + 1.6 + 2.6 * k
        ribbon('-y', x - 0.6, x + 0.6, PY0, z + 0.3, z + 2.6, step=0.6)
        box3(WHITE, x - 0.95, PY0 - 1.3, x + 0.95, PY0, z, z + 0.18)
        for (ax, ay, bx, by) in ((x - 0.9, PY0 - 1.25, x + 0.9, PY0 - 1.25), (x - 0.9, PY0 - 1.25, x - 0.9, PY0), (x + 0.9, PY0 - 1.25, x + 0.9, PY0)):
            tube(f'rail{f}_{k}_{ax:.1f}_{ay:.1f}', M['bhFrame'], [P(ax, ay, z + 1.0), P(bx, by, z + 1.0)], 0.04 * S)
        for (ax, ay) in ((x - 0.9, PY0 - 1.25), (x + 0.9, PY0 - 1.25)):
            box3(FRAME, ax - 0.03, ay - 0.03, ax + 0.03, ay + 0.03, z + 0.18, z + 1.0)
    if f < 4:
        ribbon('-x', PY0 + 10.0, PY1 - 1.0, PX0, z + 1.0, z + 2.6, step=1.4) if f >= 2 else None
# the letters BAUHAUS down the stair strip
cu = bpy.data.curves.new('lettering', 'FONT')
cu.body = 'B\nA\nU\nH\nA\nU\nS'
cu.size = 1.3 * S
cu.space_line = 0.82
cu.extrude = 0.04 * S
cu.align_x = 'CENTER'
letters = bpy.data.objects.new('lettering', cu)
bpy.context.scene.collection.objects.link(letters)
letters.data.materials.append(M['bhFrame'])
letters.rotation_euler = (math.pi / 2, 0.0, -math.pi / 2)
letters.location = P(WX0 - 0.1, WY1 - 1.6, ZW - 1.9)

# ------------------------------------------------------------------ the ground: the road, paths, trees, people
slab('road', M['bhRoad'], [((x - CX0) * S, (y - CY0) * S) for x, y in ((-60.0, 0.5), (60.0, 0.5), (60.0, 7.5), (-60.0, 7.5))], G - 0.003, G + 0.002)
slab('pathFront', M['bhPave'], [((x - CX0) * S, (y - CY0) * S) for x, y in ((-28.0, -24.0), (26.0, -24.0), (26.0, -21.0), (-28.0, -21.0))], G - 0.003, G + 0.0021)
slab('pathSide', M['bhPave'], [((x - CX0) * S, (y - CY0) * S) for x, y in ((-31.0, -24.0), (-28.0, -24.0), (-28.0, 30.0), (-31.0, 30.0))], G - 0.003, G + 0.0022)
slab('court', M['bhPave'], [((x - CX0) * S, (y - CY0) * S) for x, y in ((LX0 + 1.0, LY0 - 3.0), (PX0 - 0.2, LY0 - 3.0), (PX0 - 0.2, -21.0), (LX0 + 1.0, -21.0))], G - 0.003, G + 0.0023)
CROWNS = []
for k, (x, y) in enumerate(((30.0, -20.0), (31.0, 0.0), (8.0, 18.0), (16.0, 22.0), (-33.0, -12.0), (-34.0, 8.0), (2.0, 10.0))):
    if rad(x, y) > RC - 3.0:
        continue
    h = rng.uniform(7.0, 9.0)
    cylinder(f'trunk{k}', M['trunk'], 0.3 * S, h * 0.65 * S, P(x, y, 0.0), segs=8, r2=0.2 * S)
    for j in range(10):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 2.2)
        CROWNS.append((P(x + d * math.cos(a), y + d * math.sin(a), h * 0.7 + rng.uniform(0.3, 2.8)).to_tuple(), rng.uniform(1.5, 2.1) * S, 0.85))
blob_cloud('trees', M['leaf'], CROWNS)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(200):
    zone = rng.random()
    if zone < 0.45:
        x, y = rng.uniform(-27.0, 25.0), rng.uniform(-23.6, -21.4)
    elif zone < 0.7:
        x, y = rng.uniform(-30.6, -28.4), rng.uniform(-22.0, 24.0)
    else:
        x, y = rng.uniform(LX0 + 1.5, PX0 - 1.0), rng.uniform(-20.5, LY0 - 3.2)
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)
    k += 1
    if k >= 22:
        break

finish('white', WHITE, M['bhWhite'], smooth_sides=False)
finish('plinth', PLINTH, M['bhPlinth'], smooth_sides=False)
finish('glass', GLASS, M['bhGlass'], smooth_sides=False)
finish('frames', FRAME, M['bhFrame'], smooth_sides=False)
finish('roofs', ROOF, M['bhRoof'], smooth_sides=False)

bpy.context.view_layer.update()
R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bauhaus')
