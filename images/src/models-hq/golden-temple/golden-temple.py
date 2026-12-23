# The Golden Temple in the high-quality look (hq.py, parts.py), laid out in metres (the pool drawn smaller
# than it is, so the temple can be seen, the complex filling the tile): the Harmandir Sahib in Amritsar
# standing on its railed platform in the Amrit Sarovar. Its lower storey white marble with inlaid floral
# panels in gilded frames round its doorways; the gilded upper storey with its arched windows and a
# jharokha balcony on each face; the parapet of little gilded domes, the domed kiosks on its corners, and
# the fluted lotus dome on its drum, an inverted lotus at its foot and the kalash on top. The causeway,
# Guru's Bridge, runs back over the water between its balustrades and gilded lamp standards to the
# Darshani Deori gateway, white below and gilded above with its domes; beyond it, across a little court
# where the two saffron Nishan Sahibs stand, the tall Akal Takht faces down the causeway: white storeys
# of arches and a long balcony, its upper facade gilded, its gold dome and corner kiosks on top. The
# parikrama runs round the pool, white marble inlaid with black borders and a chain of black lozenges with
# yellow hearts, marble steps going down to the water, pilgrims walking it and queueing on the causeway;
# ber (jujube) trees stand in their railed surrounds. Round it all rise the bungas: white buildings of two
# to four storeys, rows of arches under thin chhajjas, jharokha balconies, parapets of little merlons,
# white and gilded domes and corner kiosks; on the right the clock-tower entrance, the Ghanta Ghar, its
# tower with a clock on each face and domed kiosks on top.
# Run: blender -b --factory-startup -P golden-temple.py -- golden-temple-1024.png 1024 golden-temple.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.034, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1604)


def figured(name, ground, stops, size):
    """Marble inlaid with scrolling vines: thin bands of colour drawn along the contours of a smooth noise
    through a constant ramp of (position, colour) stops over the ground colour, its loops about `size` metres."""
    mat = material(name, ground, 0.35)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (size * S)
    tex.inputs['Detail'].default_value = 0.0
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].color = lin(ground)
    els[1].position, els[1].color = 0.99, lin(ground)
    for pos, col in stops:
        els.new(pos).color = lin(col)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['gtMarble'] = cavity(material('gtMarble', '#f6f3ec', 0.3, vary='#ece7de', vary_scale=0.3 / S, bump=0.03, bump_scale=1.0 / (0.6 * S)), 0.8 * S, 0.6)
M['gtWhiteA'] = cavity(material('gtWhiteA', '#f4efe5', 0.6, vary='#ebe4d6', vary_scale=0.2 / S), 0.8 * S, 0.55)
M['gtWhiteB'] = cavity(material('gtWhiteB', '#efe6d4', 0.6, vary='#e6dcc8', vary_scale=0.2 / S), 0.8 * S, 0.55)
M['gtWhiteC'] = cavity(material('gtWhiteC', '#f7f4ee', 0.6, vary='#eeeae2', vary_scale=0.2 / S), 0.8 * S, 0.55)
M['gtTrim'] = material('gtTrim', '#e2d6bd', 0.6)
M['gtShade'] = material('gtShade', '#463b33', 0.8)
M['gtGold'] = material('gtGold', '#dca744', 0.28, vary='#efc45a', vary_scale=0.5 / S, metallic=0.9, bump=0.15, bump_scale=1.0 / (0.3 * S))
M['gtDoor'] = material('gtDoor', '#c4ab70', 0.35, metallic=0.7)
M['gtInlay'] = figured('gtInlay', '#f3efe6', ((0.43, '#4f7a4a'), (0.47, '#c99f4c'), (0.52, '#f3efe6'), (0.62, '#4f7a4a'), (0.65, '#f3efe6')), 0.45)
M['gtWalk'] = material('gtWalk', '#f5f2ea', 0.35, vary='#ebe6dc', vary_scale=0.25 / S)
M['gtBlack'] = material('gtBlack', '#2e2a27', 0.3)
M['gtYellow'] = material('gtYellow', '#cf9f4a', 0.4)
M['gtPave'] = material('gtPave', '#ece5d7', 0.5, vary='#e2dacb', vary_scale=0.3 / S)
M['gtPoolBed'] = material('gtPoolBed', '#2f5450', 0.8)
M['gtWater'] = material('gtWater', '#2c645c', 0.08, vary='#346f66', vary_scale=0.1 / S, coat=0.5, bump=0.03, bump_scale=0.6 / S)
M['gtDial'] = material('gtDial', '#f4efe0', 0.4)
M['gtSaffron'] = material('gtSaffron', '#ee8e2b', 0.7)
M['gtBer'] = material('gtBer', '#7f9a5b', 0.85, vary='#73904f', vary_scale=0.6 / S)
M['gtBark'] = material('gtBark', '#5f4e3d', 0.9)

# ------------------------------------------------------------------ the plan
PX0, PX1, PY0, PY1 = -18.5, 18.5, -27.0, 11.0                    # the pool
COPE, WALK = 0.8, 6.5                                             # its coping, the parikrama round it
IX0, IX1, IY0, IY1 = PX0 - COPE, PX1 + COPE, PY0 - COPE, PY1 + COPE
WX0, WX1, WY0, WY1 = IX0 - WALK, IX1 + WALK, IY0 - WALK, IY1 + WALK
WL = -0.75                                                        # the water's surface
TX, TY = 0.0, -10.0                                               # the Harmandir Sahib
FH = 3.8                                                          # a storey of the bungas


def in_pool(X, Y):
    return PX0 < X < PX1 and PY0 < Y < PY1


def pick(z, nz, x, y):
    X, Y = x / S + PL.ox, y / S + PL.oy
    if in_pool(X, Y):
        return 1
    return 0


def level(x, y):
    if in_pool(x / S + PL.ox, y / S + PL.oy):
        return -2.0 * S
    return 0.0


ground = ground_tile(level, [M['gtPave'], M['gtPoolBed']], pick, rings=330, segs=1050)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
SOLIDS = {}                                                       # turned and smooth shapes, one mesh per material


def solid(mat):
    return SOLIDS.setdefault(mat, bmesh.new())


def turned(bm, prof, x, y, z, segs, ribs, flute):
    """A solid turned about (x, y) from (radius, height) pairs in metres, bottom to top, its radius fluted
    `ribs` times round by `flute`; a radius of 0 is a pole, any other end is closed."""
    rings = []
    for r, h in prof:
        if r == 0.0:
            rings.append([bm.verts.new(PL.p(x, y, z + h))])
        else:
            ring = []
            for k in range(segs):
                a = 2 * math.pi * k / segs
                rr = r * (1.0 + flute * math.cos(ribs * a))
                ring.append(bm.verts.new(PL.p(x + rr * math.cos(a), y + rr * math.sin(a), z + h)))
            rings.append(ring)
    for i in range(len(rings) - 1):
        lo, hi = rings[i], rings[i + 1]
        for k in range(segs):
            j = (k + 1) % segs
            if len(lo) == 1:
                bm.faces.new((lo[0], hi[j], hi[k]))
            elif len(hi) == 1:
                bm.faces.new((lo[k], lo[j], hi[0]))
            else:
                bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])


KALASH = ((0.1, 0.0), (0.16, 0.08), (0.09, 0.17), (0.18, 0.3), (0.07, 0.45), (0.12, 0.55), (0.04, 0.68), (0.05, 0.78), (0.0, 1.0))


def lotus(mat, x, y, z, r, h, ribs, finial):
    """A fluted lotus dome r wide and h high standing on z, swelling and then drawn up to a point; with a
    gilded kalash finial `finial` metres tall on top (none when 0)."""
    prof = [(r * (1.0 + 0.15 * math.sin(math.pi * t * 0.8)) * math.cos(math.pi / 2 * t) ** 0.9, h * (0.8 * math.sin(math.pi / 2 * t) + 0.2 * t * t))
            for t in (j / 14 for j in range(14))]
    turned(solid(mat), prof + [(0.0, h)], x, y, z, 4 * ribs, ribs, 0.06)
    if finial:
        turned(solid(M['gtGold']), [(f * finial, g * finial) for f, g in KALASH], x, y, z + 0.95 * h, 16, 0, 0.0)


def petals(x, y, z, r, n, length, width, slope):
    """An inverted lotus: n gilded petals lying round (x, y) at radius r and height z, sloping down at `slope`."""
    bm = solid(M['gtGold'])
    for k in range(n):
        a = 2 * math.pi * k / n
        m = Vector((math.cos(a) * math.cos(slope), math.sin(a) * math.cos(slope), -math.sin(slope)))
        t = Vector((-math.sin(a), math.cos(a), 0.0))
        nn = m.cross(t)
        rot = Matrix(((m.x, t.x, nn.x), (m.y, t.y, nn.y), (m.z, t.z, nn.z))).to_4x4()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(PL.p(x + r * math.cos(a), y + r * math.sin(a), z)) @ rot
                                   @ Matrix.Diagonal((length * S, width * S, length * 0.22 * S, 1.0)))


def chhatri(x, y, z, s, dome, posts):
    """A little domed kiosk s metres across: four slim posts on a base, its thin eave, a fluted dome."""
    K.box(posts, x - 0.55 * s, y - 0.55 * s, x + 0.55 * s, y + 0.55 * s, z - 0.1, z + 0.2)
    for u in (-1.0, 1.0):
        for v in (-1.0, 1.0):
            K.box(posts, x + u * 0.4 * s - 0.07 * s, y + v * 0.4 * s - 0.07 * s, x + u * 0.4 * s + 0.07 * s, y + v * 0.4 * s + 0.07 * s, z + 0.2, z + 0.2 + 0.85 * s)
    K.box(posts, x - 0.62 * s, y - 0.62 * s, x + 0.62 * s, y + 0.62 * s, z + 0.2 + 0.85 * s, z + 0.32 + 0.85 * s)
    lotus(dome, x, y, z + 0.32 + 0.85 * s, 0.42 * s, 0.85 * s, 8, 0.3 * s)


def sides(outline):
    """Each side of an outline going round anticlockwise: its ends and its outward normal."""
    n = len(outline)
    for k in range(n):
        (ax, ay), (bx, by) = outline[k], outline[(k + 1) % n]
        length = math.hypot(bx - ax, by - ay)
        yield ax, ay, bx, by, (by - ay) / length, -(bx - ax) / length


def arches(ax, ay, bx, by, n, z, w, h, nx, ny, frame, shape):
    """n openings of the given shape evenly along a wall from (ax, ay) to (bx, by), each in its frame."""
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.opening(frame, x, y, z - 0.12, w + 0.4, h + 0.3, nx, ny, shape, 0.22)
        K.opening('shade', x, y, z, w, h, nx, ny, shape, 0.3)


def jharokha(x, y, nx, ny, z, w, role, dome):
    """A jharokha: a balcony bay jutting a metre from the wall on a sloping corbel, an arched opening in its
    front, its thin eave and a little fluted dome on top."""
    a = math.atan2(nx, -ny)
    K.side_prism(role, x, y, nx, ny, w, [(-0.1, z - 0.7), (0.2, z - 0.7), (1.05, z), (-0.1, z)])
    K.turned_box(role, x + 0.5 * nx, y + 0.5 * ny, w, 1.0, z, z + 2.5, a)
    K.opening('shade', x + 1.0 * nx, y + 1.0 * ny, z + 0.35, w - 0.8, 1.7, nx, ny, 'round', 0.2)
    K.turned_box(role, x + 0.5 * nx, y + 0.5 * ny, w + 0.4, 1.5, z + 2.5, z + 2.7, a)
    lotus(dome, x + 0.5 * nx, y + 0.5 * ny, z + 2.7, 0.36 * w, 0.75 * w, 8, 0.25 * w)


# ------------------------------------------------------------------ the pool: its coping, steps down to the water, the water; the parikrama's inlay
POOL = [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)]
K.band('marble', POOL, -0.1, 0.12, COPE)
for k in range(3):
    K.band('marble', offset_outline(POOL, -0.45 * k), -2.0, -0.3 * (k + 1), -0.45)
K.box('water', PX0, PY0, PX1, PY1, -2.0, WL)


def inlay(X, Y):
    """What the parikrama's marble is at (X, Y): 0 white, 1 black, 2 yellow; a black border along each
    edge, a chain of black lozenges with yellow hearts down its middle, a ringed rosette at each corner."""
    ex, ey = max(IX0 - X, X - IX1), max(IY0 - Y, Y - IY1)
    d = max(ex, ey)
    if 0.35 < d < 0.55 or WALK - 0.55 < d < WALK - 0.35:
        return 1
    if ex > 0.0 and ey > 0.0:
        q = math.hypot(ex - WALK / 2, ey - WALK / 2)
        if 1.75 < q < 1.95 or 0.95 < q < 1.1:
            return 1
        if q < 0.5:
            return 2
        return 0
    t = X
    if ex > ey:
        t = Y
    u = (t + 1.6) % 3.2 - 1.6
    lozenge = (abs(u) + abs(d - WALK / 2)) / 1.35
    if 0.84 < lozenge < 1.0:
        return 1
    if lozenge < 0.3:
        return 2
    return 0


CELL = 0.125
walk = bmesh.new()
for j in range(round((WY1 - WY0) / CELL)):                       # row by row, each run of one marble a single quad
    y0 = WY0 + CELL * j
    i, ni = 0, round((WX1 - WX0) / CELL)
    while i < ni:
        x0 = WX0 + CELL * i
        mid = inlay(x0 + CELL / 2, y0 + CELL / 2)
        run = i + 1
        while run < ni and inlay(WX0 + CELL * (run + 0.5), y0 + CELL / 2) == mid and not (IX0 < WX0 + CELL * (run + 0.5) < IX1 and IY0 < y0 + CELL / 2 < IY1):
            run += 1
        if not (IX0 < x0 + CELL / 2 < IX1 and IY0 < y0 + CELL / 2 < IY1):
            x1 = WX0 + CELL * run
            vs = [walk.verts.new(PL.p(x, y, 0.02)) for x, y in ((x0, y0), (x1, y0), (x1, y0 + CELL), (x0, y0 + CELL))]
            walk.faces.new(vs).material_index = mid
        i = run
multi('parikrama', walk, [M['gtWalk'], M['gtBlack'], M['gtYellow']], smooth=False)

# ------------------------------------------------------------------ the Harmandir Sahib: platform, marble lower storey, gilded upper storey, domes
K.box('marble', TX - 9.0, TY - 9.0, TX + 9.0, TY + 9.0, -2.0, 0.35)
K.parapet([(TX + 2.9, TY + 8.7), (TX + 8.7, TY + 8.7), (TX + 8.7, TY - 8.7), (TX - 8.7, TY - 8.7), (TX - 8.7, TY + 8.7), (TX - 2.9, TY + 8.7)], 0.35,
          h=0.9, spacing=0.75, role='marble')
LOW = [(TX - 7.0, TY - 7.0), (TX + 7.0, TY - 7.0), (TX + 7.0, TY + 7.0), (TX - 7.0, TY + 7.0)]
K.solid('marble', LOW, 0.3, 7.6)
for ax, ay, bx, by, nx, ny in sides(LOW):
    mx, my = (ax + bx) / 2, (ay + by) / 2
    K.opening('gold', mx, my, 0.4, 3.6, 5.5, nx, ny, 'round', 0.24)             # the doorway, its gilded frame and doors
    K.opening('door', mx, my, 0.45, 2.7, 4.8, nx, ny, 'round', 0.3)
    for s in (-1.0, 1.0):
        ux, uy = -ny * s, nx * s
        K.opening('gold', mx + 3.6 * ux, my + 3.6 * uy, 1.0, 1.9, 3.9, nx, ny, 'round', 0.2)   # the arched niches either side
        K.opening('shade', mx + 3.6 * ux, my + 3.6 * uy, 1.15, 1.4, 3.4, nx, ny, 'round', 0.26)
        for u, z, w, h in ((5.9, 1.0, 1.3, 2.6), (5.9, 4.1, 1.3, 2.6), (3.6, 5.6, 1.9, 1.4), (1.95, 6.15, 1.0, 1.1)):   # the inlaid panels
            K.opening('gold', mx + u * ux, my + u * uy, z - 0.1, w + 0.2, h + 0.2, nx, ny, 'rect', 0.12)
            K.opening('inlay', mx + u * ux, my + u * uy, z, w, h, nx, ny, 'rect', 0.16)
    K.opening('inlay', mx, my, 6.15, 2.2, 1.1, nx, ny, 'rect', 0.16)
for u in (-1.0, 1.0):
    for v in (-1.0, 1.0):
        K.box('marble', TX + u * 7.0 - 0.45, TY + v * 7.0 - 0.45, TX + u * 7.0 + 0.45, TY + v * 7.0 + 0.45, 0.3, 7.6)
K.cornice('gold', LOW, 8.4, out=0.8, h=0.8)
UP = [(TX - 6.4, TY - 6.4), (TX + 6.4, TY - 6.4), (TX + 6.4, TY + 6.4), (TX - 6.4, TY + 6.4)]
K.solid('gold', UP, 8.3, 13.6)
for ax, ay, bx, by, nx, ny in sides(UP):
    for k in range(6):                                            # its windows, the jharokha in the middle of each face
        t = (k + 0.5) / 6
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.opening('gold', x, y, 9.1, 1.55, 3.0, nx, ny, 'round', 0.3)
        K.opening('shade', x, y, 9.25, 1.1, 2.6, nx, ny, 'round', 0.36)
    jharokha((ax + bx) / 2, (ay + by) / 2, nx, ny, 9.6, 3.0, 'gold', M['gtGold'])
K.cornice('gold', UP, 14.3, out=0.7, h=0.7)
for ax, ay, bx, by, nx, ny in sides(UP):                 # the parapet of little gilded domes
    for k in range(3, 9):
        t = k / 11
        lotus(M['gtGold'], ax + (bx - ax) * t + 0.3 * nx, ay + (by - ay) * t + 0.3 * ny, 14.3, 0.3, 0.8, 6, 0.0)
for u in (-1.0, 1.0):
    for v in (-1.0, 1.0):
        chhatri(TX + u * 5.5, TY + v * 5.5, 14.3, 2.4, M['gtGold'], 'gold')
turned(solid(M['gtGold']), [(4.0, 0.0), (4.0, 1.8), (4.4, 1.8), (4.4, 2.2), (0.0, 2.2)], TX, TY, 14.3, 64, 0, 0.0)   # the drum
petals(TX, TY, 16.6, 3.7, 20, 1.1, 0.5, 0.75)
lotus(M['gtGold'], TX, TY, 16.4, 4.3, 8.4, 16, 3.4)

# ------------------------------------------------------------------ the causeway, its balustrades and lamp standards
K.box('marble', TX - 3.0, TY + 9.0, TX + 3.0, IY1, -2.0, 0.05)
for s in (-1.0, 1.0):
    K.parapet([(TX + 2.9 * s, TY + 9.2), (TX + 2.9 * s, IY1 - 0.2)], 0.05, h=1.0, spacing=0.75, role='marble')
    for y in (TY + 10.6, TY + 13.6, TY + 16.6, TY + 19.6):
        K.box('gold', TX + 2.9 * s - 0.16, y - 0.16, TX + 2.9 * s + 0.16, y + 0.16, 1.0, 3.2)
        turned(solid(M['gtGold']), [(0.14, 0.0), (0.32, 0.18), (0.3, 0.6), (0.1, 0.72), (0.18, 0.86), (0.0, 1.1)], TX + 2.9 * s, y, 3.2, 12, 0, 0.0)

# ------------------------------------------------------------------ the Darshani Deori: white below, gilded above, its domes
DD = [(TX - 6.5, IY1 + 0.3), (TX + 6.5, IY1 + 0.3), (TX + 6.5, IY1 + 5.3), (TX - 6.5, IY1 + 5.3)]
K.solid('marble', DD, -0.1, 7.2)
for ax, ay, bx, by, nx, ny in sides(DD):
    mx, my = (ax + bx) / 2, (ay + by) / 2
    if math.hypot(bx - ax, by - ay) > 10.0:
        K.opening('gold', mx, my, 0.0, 4.4, 6.2, nx, ny, 'round', 0.26)
        K.opening('door', mx, my, 0.05, 3.4, 5.5, nx, ny, 'round', 0.32)
        for s in (-1.0, 1.0):
            K.opening('gold', mx - ny * s * 4.2, my + nx * s * 4.2, 0.9, 1.6, 3.4, nx, ny, 'round', 0.2)
            K.opening('shade', mx - ny * s * 4.2, my + nx * s * 4.2, 1.0, 1.2, 3.0, nx, ny, 'round', 0.26)
            K.opening('gold', mx - ny * s * 4.2, my + nx * s * 4.2, 4.9, 1.8, 1.6, nx, ny, 'rect', 0.12)
            K.opening('inlay', mx - ny * s * 4.2, my + nx * s * 4.2, 5.0, 1.6, 1.4, nx, ny, 'rect', 0.16)
    else:
        K.opening('gold', mx, my, 0.0, 2.6, 4.6, nx, ny, 'round', 0.24)              # the passages through it either side
        K.opening('shade', mx, my, 0.05, 2.0, 4.1, nx, ny, 'round', 0.3)
K.cornice('gold', DD, 7.8, out=0.6, h=0.6)
DU = offset_outline(DD, -0.4)
K.solid('gold', DU, 7.7, 11.6)
for ax, ay, bx, by, nx, ny in sides(DU):
    arches(ax, ay, bx, by, max(1, round(math.hypot(bx - ax, by - ay) / 2.4)), 8.4, 1.0, 2.3, nx, ny, 'gold', 'round')
K.cornice('gold', DU, 12.2, out=0.6, h=0.6)
K.merlons(DU, 12.2, closed=True, w=0.4, h=0.55, step=0.9, depth=0.3, role='gold')
for u in (-1.0, 1.0):
    for v in (-1.0, 1.0):
        chhatri(TX + u * 5.0, IY1 + 2.8 + v * 1.4, 12.2, 2.0, M['gtGold'], 'gold')
lotus(M['gtGold'], TX, IY1 + 2.8, 12.2, 1.9, 3.8, 12, 1.2)

# ------------------------------------------------------------------ the Akal Takht facing down the causeway, the Nishan Sahibs before it
AY0, AY1 = WY1 + 2.6, WY1 + 10.6
AT = [(TX - 8.0, AY0), (TX + 8.0, AY0), (TX + 8.0, AY1), (TX - 8.0, AY1)]
K.solid('whiteA', AT, -0.2, 20.6)
for ax, ay, bx, by, nx, ny in sides(AT):
    length = math.hypot(bx - ax, by - ay)
    arches(ax, ay, bx, by, max(1, round(length / 3.2)), 0.4, 2.0, 3.6, nx, ny, 'gold', 'round')
    for f in range(4):
        arches(ax, ay, bx, by, max(1, round(length / 2.4)), 5.7 + 3.9 * f, 1.1, 2.3, nx, ny, 'trim', 'round')
K.box('gold', TX - 5.0, AY0 - 0.3, TX + 5.0, AY0 + 0.2, 12.8, 20.6)              # the gilded upper facade
for k in range(4):
    for f in range(2):
        x = TX - 3.75 + 2.5 * k
        K.opening('gold', x, AY0 - 0.3, 13.4 + 3.9 * f, 1.5, 2.7, 0.0, -1.0, 'round', 0.3)
        K.opening('shade', x, AY0 - 0.3, 13.55 + 3.9 * f, 1.05, 2.3, 0.0, -1.0, 'round', 0.36)
for f in range(5):
    K.band('whiteA', AT, 4.6 + 3.9 * f, 4.85 + 3.9 * f, 0.6)
K.box('whiteA', TX - 7.5, AY0 - 1.4, TX + 7.5, AY0, 4.8, 5.05)                  # the long balcony, its gilded rail
K.parapet([(TX - 7.4, AY0 - 1.3), (TX + 7.4, AY0 - 1.3)], 5.05, h=0.95, spacing=0.5, role='gold')
for x in (TX - 6.2, TX + 6.2):                                  # jharokhas either side of the gilded facade
    jharokha(x, AY0, 0.0, -1.0, 13.6, 2.6, 'whiteA', M['gtGold'])
K.cornice('whiteA', AT, 21.2, out=0.7, h=0.7)
K.merlons(AT, 21.2, closed=True, w=0.45, h=0.6, step=0.9, depth=0.3, role='gold')
for u in (-1.0, 1.0):
    for v in (-1.0, 1.0):
        chhatri(TX + u * 6.5, (AY0 + AY1) / 2 + v * 2.6, 21.2, 2.2, M['gtGold'], 'gold')
turned(solid(M['gtWhiteA']), [(3.6, 0.0), (3.6, 1.6), (4.0, 1.6), (4.0, 1.9), (0.0, 1.9)], TX, (AY0 + AY1) / 2, 21.2, 48, 0, 0.0)
petals(TX, (AY0 + AY1) / 2, 23.2, 3.2, 16, 1.0, 0.45, 0.75)
lotus(M['gtGold'], TX, (AY0 + AY1) / 2, 23.0, 3.8, 7.0, 16, 2.8)
for x in (TX - 10.5, TX - 8.6):                                   # the Nishan Sahibs, their saffron flags
    turned(solid(M['gtSaffron']), [(0.3, 0.0), (0.24, 2.0), (0.14, 24.0), (0.0, 24.1)], x, WY1 + 1.3, 0.0, 12, 0, 0.0)
    turned(solid(M['gtGold']), [(0.25, 0.0), (0.12, 0.4), (0.3, 0.8), (0.0, 1.6)], x, WY1 + 1.3, 23.8, 12, 0, 0.0)
    K.relief('saffron', x, WY1 + 1.3, 0.0, -1.0, -0.03, 0.03, [(0.0, 19.6), (-3.4, 20.9), (0.0, 22.6)])
K.box('marble', TX - 12.0, WY1 + 0.2, TX - 7.2, WY1 + 2.4, -0.1, 0.45)

# ------------------------------------------------------------------ the bungas round the parikrama
TONES = ('whiteA', 'whiteB', 'whiteC')
WINDOW_ROWS = (('round', 2.5, 0.44, 2.2), ('pointed', 2.2, 0.46, 2.3), ('rect', 2.9, 0.4, 1.7),
               ('pointed', 1.35, 0.5, 2.5), ('round', 3.3, 0.5, 2.0), ('rect', 2.0, 0.45, 1.9))    # shape, spacing, width share, height
TONE_MATS = {'whiteA': M['gtWhiteA'], 'whiteB': M['gtWhiteB'], 'whiteC': M['gtWhiteC']}


def bunga(x0, y0, x1, y1, floors, crown, tone, seed):
    """One of the bungas: white walls in `floors` storeys, a row of arches on every face of each under a
    thin chhajja, jharokha balconies on some faces, a parapet of little merlons; on its roof `crown`: a white
    dome, a gilded one, kiosks at its corners, both, or a smaller domed pavilion."""
    assert max(PL.r(x, y) for x in (x0, x1) for y in (y0, y1)) < PL.reach - 1.0
    br = random.Random(seed)
    top = floors * FH
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    arcade = br.uniform(2.6, 3.4)
    rows = br.choices(WINDOW_ROWS, k=floors - 1)
    K.solid(tone, out, -0.2, top)
    for f in range(floors):
        K.band(tone, out, (f + 1) * FH - 0.4, (f + 1) * FH - 0.2, 0.55)
    for ax, ay, bx, by, nx, ny in sides(out):
        length = math.hypot(bx - ax, by - ay)
        arches(ax, ay, bx, by, max(1, round(length / arcade)), 0.3, 0.55 * arcade, 2.8, nx, ny, 'trim', 'round')
        for f, (shape, gap, fill, tall) in enumerate(rows, start=1):
            arches(ax, ay, bx, by, max(1, round(length / gap)), f * FH + 0.55, fill * gap, tall, nx, ny, 'trim', shape)
        if floors > 2 and br.random() < 0.6:
            jharokha((ax + bx) / 2, (ay + by) / 2, nx, ny, FH + 0.4, 2.6, tone, M['gtWhiteC'])
    K.merlons(out, top, closed=True, w=0.45, h=0.55, step=0.9, depth=0.3, role=tone)
    cx, cy, half = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) / 2
    if crown in ('dome', 'gold', 'both'):
        mat = M['gtWhiteC']
        if crown == 'gold':
            mat = M['gtGold']
        turned(solid(TONE_MATS[tone]), [(0.48 * half, 0.0), (0.48 * half, 0.9), (0.0, 0.9)], cx, cy, top, 32, 0, 0.0)
        lotus(mat, cx, cy, top + 0.9, 0.46 * half, 0.95 * half, 12, 0.35 * half)
    if crown in ('kiosks', 'both'):
        for u in (-1.0, 1.0):
            for v in (-1.0, 1.0):
                chhatri(cx + u * ((x1 - x0) / 2 - 1.3), cy + v * ((y1 - y0) / 2 - 1.3), top, 1.8, M['gtWhiteC'], tone)
    if crown == 'pavilion':
        inner = offset_outline(out, -2.2)
        K.solid(tone, inner, top, top + FH)
        for ax, ay, bx, by, nx, ny in sides(inner):
            arches(ax, ay, bx, by, max(1, round(math.hypot(bx - ax, by - ay) / 2.5)), top + 0.5, 1.1, 2.2, nx, ny, 'trim', 'round')
        K.merlons(inner, top + FH, closed=True, w=0.45, h=0.55, step=0.9, depth=0.3, role=tone)
        lotus(M['gtWhiteC'], cx, cy, top + FH, 0.36 * half, 0.75 * half, 12, 0.3 * half)


for k, (x0, y0, x1, y1, floors, crown) in enumerate((
        (-34.0, -24.0, WX0 - 1.2, -14.5, 2, 'kiosks'), (-37.5, -12.5, WX0 - 1.2, -2.0, 3, 'dome'), (-37.0, 0.0, WX0 - 1.2, 9.5, 4, 'gold'),
        (-34.0, 11.5, WX0 - 1.2, 22.0, 2, 'both'), (-25.0, WY1 + 1.8, -12.6, 31.0, 3, 'pavilion'), (-10.5, AY1 + 1.2, 10.5, 37.0, 3, 'kiosks'),
        (10.0, WY1 + 1.8, 25.0, 30.0, 3, 'both'), (12.0, 31.0, 20.0, 36.0, 2, 'dome'), (WX1 + 1.2, 8.5, 37.0, 19.5, 3, 'gold'),
        (WX1 + 1.2, -24.0, 35.0, -13.0, 2, 'kiosks'))):
    bunga(x0, y0, x1, y1, floors, crown, TONES[k % 3], 70 + k)

# ------------------------------------------------------------------ the Ghanta Ghar: the clock-tower entrance on the right
GX0, GX1, GY0, GY1 = WX1 + 1.2, 36.0, -11.0, 5.5
GT = [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)]
K.solid('whiteC', GT, -0.2, 2 * FH)
for ax, ay, bx, by, nx, ny in sides(GT):
    length = math.hypot(bx - ax, by - ay)
    arches(ax, ay, bx, by, max(1, round(length / 2.8)), 0.3, 1.5, 2.8, nx, ny, 'trim', 'round')
    arches(ax, ay, bx, by, max(1, round(length / 2.4)), FH + 0.55, 1.1, 2.2, nx, ny, 'trim', 'round')
K.band('whiteC', GT, FH - 0.4, FH - 0.2, 0.55)
K.merlons(GT, 2 * FH, closed=True, w=0.45, h=0.55, step=0.9, depth=0.3, role='whiteC')
CTX, CTY = GX0 + 3.6, (GY0 + GY1) / 2
TW = [(CTX - 3.4, CTY - 3.4), (CTX + 3.4, CTY - 3.4), (CTX + 3.4, CTY + 3.4), (CTX - 3.4, CTY + 3.4)]
K.solid('whiteC', TW, 0.0, 23.0)
K.opening('trim', GX0, CTY, 0.0, 4.0, 6.4, -1.0, 0.0, 'round', 0.3)             # the gateway under the tower
K.opening('shade', GX0, CTY, 0.05, 3.2, 5.8, -1.0, 0.0, 'round', 0.36)
for ax, ay, bx, by, nx, ny in sides(TW):
    for z in (8.4, 12.2):
        arches(ax, ay, bx, by, 2, z, 1.0, 2.4, nx, ny, 'trim', 'round')
    mx, my = (ax + bx) / 2 + 0.12 * nx, (ay + by) / 2 + 0.12 * ny
    bmesh.ops.create_cone(solid(M['gtDial']), cap_ends=True, segments=32, radius1=1.6 * S, radius2=1.6 * S, depth=0.25 * S,
                          matrix=Matrix.Translation(PL.p(mx, my, 18.4)) @ Matrix.Rotation(math.pi / 2, 4, Vector((-ny, nx, 0.0))))
    bmesh.ops.create_cone(solid(M['gtGold']), cap_ends=True, segments=32, radius1=1.85 * S, radius2=1.85 * S, depth=0.2 * S,
                          matrix=Matrix.Translation(PL.p(mx - 0.06 * nx, my - 0.06 * ny, 18.4)) @ Matrix.Rotation(math.pi / 2, 4, Vector((-ny, nx, 0.0))))
    K.relief('shade', mx + 0.16 * nx, my + 0.16 * ny, nx, ny, 0.0, 0.08, [(-0.06, 18.3), (0.06, 18.3), (0.06, 19.6), (-0.06, 19.6)])
    K.relief('shade', mx + 0.16 * nx, my + 0.16 * ny, nx, ny, 0.0, 0.08, [(0.0, 18.33), (0.95, 18.33), (0.95, 18.47), (0.0, 18.47)])
for z in (7.8, 15.6, 21.0):
    K.band('whiteC', TW, z - 0.2, z, 0.5)
K.cornice('whiteC', TW, 23.6, out=0.7, h=0.7)
K.merlons(TW, 23.6, closed=True, w=0.45, h=0.55, step=0.9, depth=0.3, role='whiteC')
for u in (-1.0, 1.0):
    for v in (-1.0, 1.0):
        chhatri(CTX + u * 2.3, CTY + v * 2.3, 23.6, 1.7, M['gtWhiteC'], 'whiteC')
turned(solid(M['gtWhiteC']), [(1.7, 0.0), (1.7, 1.2), (0.0, 1.2)], CTX, CTY, 23.6, 32, 0, 0.0)
lotus(M['gtWhiteC'], CTX, CTY, 24.8, 1.7, 3.6, 12, 1.4)
for y in (GY0 + 2.0, GY1 - 2.0):
    lotus(M['gtWhiteC'], GX0 + 2.0, y, 2 * FH, 1.1, 2.3, 8, 0.8)


# ------------------------------------------------------------------ the ber trees in their railed surrounds
def ber(x, y, h, r, seed):
    """A ber (jujube) tree in its railed marble surround: a crooked trunk forking into a few limbs under a
    broad round crown of small grey-green leaves."""
    tr = random.Random(seed)
    K.box('marble', x - 1.9, y - 1.9, x + 1.9, y + 1.9, -0.1, 0.5)
    K.parapet([(x - 1.75, y - 1.75), (x + 1.75, y - 1.75), (x + 1.75, y + 1.75), (x - 1.75, y + 1.75)], 0.5, closed=True, h=0.75, spacing=0.55, role='gold')
    bark = solid(M['gtBark'])
    fx, fy = x + tr.uniform(-0.4, 0.4), y + tr.uniform(-0.4, 0.4)
    turned(bark, [(0.35, 0.0), (0.24, 0.45 * h), (0.0, 0.5 * h)], x, y, 0.4, 10, 0, 0.0)
    crown = []
    for k in range(4):
        b = 2 * math.pi * k / 4 + tr.uniform(-0.4, 0.4)
        ex, ey = fx + 0.45 * r * math.cos(b), fy + 0.45 * r * math.sin(b)
        limb = Vector(PL.p(ex, ey, 0.82 * h)) - Vector(PL.p(x, y, 0.42 * h))
        bmesh.ops.create_cone(bark, cap_ends=True, segments=8, radius1=0.16 * S, radius2=0.08 * S, depth=limb.length,
                              matrix=Matrix.Translation((Vector(PL.p(ex, ey, 0.82 * h)) + Vector(PL.p(x, y, 0.42 * h))) / 2)
                              @ limb.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())
        crown.append((PL.p(ex, ey, 0.86 * h + tr.uniform(-0.2, 0.3)), r * tr.uniform(0.5, 0.62) * S, 0.72))
    crown.append((PL.p(fx, fy, 0.95 * h), 0.7 * r * S, 0.7))
    blob_cloud(f'ber{seed}', M['gtBer'], crown, subdivisions=3)


for k, (x, y, h, r) in enumerate(((-11.5, IY1 + 3.2, 5.8, 3.0), (IX1 + 3.2, -6.0, 6.2, 3.2), (9.0, IY1 + 3.4, 5.2, 2.7), (-13.0, -38.2, 5.6, 2.9),
                                  (12.5, -37.6, 5.4, 2.8))):
    ber(x, y, h, r, 400 + k)

# ------------------------------------------------------------------ pilgrims: round the parikrama, queueing on the causeway, by the temple
spots = []
while len(spots) < 70:
    X, Y = rng.uniform(WX0 + 0.6, WX1 - 0.6), rng.uniform(WY0 + 0.6, WY1 - 0.6)
    if not (IX0 - 0.3 < X < IX1 + 0.3 and IY0 - 0.3 < Y < IY1 + 0.3) and not (-7.0 < X < 7.0 and Y > IY1) \
            and all(math.hypot(X - bx, Y - by) > 2.6 for bx, by in ((-11.5, IY1 + 3.2), (IX1 + 3.2, -6.0), (9.0, IY1 + 3.4))):
        spots.append((X, Y, 0.02))
spots += [(TX + s * 1.1 + rng.uniform(-0.2, 0.2), TY + 9.8 + 1.15 * k, 0.05) for s in (-1.0, 1.0) for k in range(10)]
spots += [(TX + u, TY + v, 0.35) for u, v in ((-4.0, -8.1), (2.5, -8.2), (8.1, -3.0), (8.2, 4.5), (-8.1, 1.0), (-8.2, -5.0), (5.0, 8.1))]
spots += [(rng.uniform(-20.0, 20.0), rng.uniform(-40.0, WY0 - 0.8), 0.0) for _ in range(10)]
spots += [(rng.uniform(-6.5, 6.5), rng.uniform(WY1 + 0.4, AY0 - 0.5), 0.0) for _ in range(6)]
K.people(spots, PL.people_scale(1.5), seed=1604)

for mat, bm in SOLIDS.items():
    finish(f'{mat.name}Solid', bm, mat, smooth_all=True)
K.build({'marble': M['gtMarble'], 'gold': M['gtGold'], 'door': M['gtDoor'], 'inlay': M['gtInlay'], 'shade': M['gtShade'], 'trim': M['gtTrim'],
         'water': M['gtWater'], 'whiteA': M['gtWhiteA'], 'whiteB': M['gtWhiteB'], 'whiteC': M['gtWhiteC'], 'saffron': M['gtSaffron']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('golden-temple')
