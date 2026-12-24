# The Climats of Burgundy in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the
# Château du Clos de Vougeot, the Cistercians' wine house in its walled vineyard on the Côte de Nuits, as
# the hero in the middle of the tile. The Renaissance logis of 1551 in pale limestone faces the camera:
# quoined corners, a plinth and a string course, two floors of stone cross-windows (mullion and transom
# standing proud of the glass), the arched carriage doorway in its pilasters and entablature, stone
# lucarnes with pediments along the eaves, and its steep hipped roof of dark flat tiles laid in courses
# with tall stone chimneys on the ridge. The square pavilion tower at its corner rises under a steep
# pyramid roof with its lead finial. Round the courtyard behind stand the old monastic buildings under
# great hipped roofs of mottled brown-red Burgundy tiles: the long cellier with its buttresses and
# lancets to the right, the cuverie with its huge roof behind, the wings closing the court. A low stone
# wall with its coping encloses the château, its gate between stone piers; a wayside cross stands by
# the gate, a gravel drive runs out through the vines, and the vineyard rings it lightly: rows of vines
# on their posts over the ochre soil, parcels (the climats) parted by grass tracks; trees in groups, people.
# Run: blender -b --factory-startup -P climats-of-burgundy.py -- climats-of-burgundy-1024.png 1024 climats-of-burgundy.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import noise

setup(base=False)

OX, OY = 6.0, 9.0                                                      # the château's middle, put in the tile's
PL = Plan(0.036, (OX, OY))
S = PL.S
K = Kit(PL)
RIN = (PLINTH_R - 0.01) / S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def edges(outline):
    """Each edge of an anticlockwise outline with its length, its direction and its outward normal."""
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        yield ax, ay, bx, by, length, ux, uy, uy, -ux


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def inside(poly, px, py):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


# ------------------------------------------------------------------ materials
M['cvStone'] = cavity(material('cvStone', '#d8c8a3', 0.88, vary='#c6b48e', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.12 * S)), 0.03, 0.7)
M['cvTrim'] = cavity(material('cvTrim', '#e7dcc0', 0.8, vary='#dccfb1', vary_scale=1.0 / S, bump=0.15, bump_scale=1.0 / (0.05 * S)), 0.02, 0.8)
M['cvOld'] = cavity(material('cvOld', '#cdbd99', 0.9, vary='#b9a883', vary_scale=1.0 / (0.9 * S), bump=0.45, bump_scale=1.0 / (0.15 * S)), 0.03, 0.65)
M['cvRoofA'] = material('cvRoofA', '#5f4b41', 0.75, vary='#4d3d35', vary_scale=1.0 / (0.7 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['cvRoofB'] = material('cvRoofB', '#8d5b43', 0.75, vary='#744936', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['cvRidge'] = material('cvRidge', '#6c4636', 0.7)
M['cvGlass'] = material('cvGlass', '#3b4750', 0.3, metallic=0.2)
M['cvDoor'] = material('cvDoor', '#5b3d28', 0.7, vary='#4e3423', vary_scale=1.0 / (0.3 * S))
M['cvWall'] = cavity(material('cvWall', '#c8b996', 0.92, vary='#b3a481', vary_scale=1.0 / (0.5 * S), bump=0.55, bump_scale=1.0 / (0.1 * S)), 0.03, 0.65)
M['cvCope'] = material('cvCope', '#bcae8f', 0.9, vary='#ab9d80', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.08 * S))
M['cvPot'] = material('cvPot', '#a4563c', 0.8)
M['cvPost'] = material('cvPost', '#5c4834', 0.85)
M['cvLead'] = material('cvLead', '#5f5d59', 0.45, metallic=0.5)
VINES = ('#58802e', '#64893a', '#4f7429')
for k, c in enumerate(VINES):
    M[f'cvVine{k}'] = material(f'cvVine{k}', c, 0.85, vary=('#6a9238', '#729640', '#5d8233')[k], vary_scale=1.0 / (0.5 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))


# ------------------------------------------------------------------ the plan: the château's buildings, its wall, the vineyard's tracks
LOGIS = (-14.0, -4.0, 14.0, 6.0)
TOWER = (-21.0, -6.0, -14.0, 1.0)
CELLIER = (14.0, -2.0, 34.0, 8.0)
CUVERIE = (12.0, 10.0, 30.0, 26.0)
WEST = (-14.0, 6.0, -4.0, 26.0)
NORTH = (-4.0, 18.0, 12.0, 26.0)
BUILDINGS = [LOGIS, TOWER, CELLIER, CUVERIE, WEST, NORTH]
ENCL = [(-24.0, -9.5), (36.0, -9.5), (37.5, -6.0), (36.5, 20.0), (31.0, 28.5), (-15.0, 29.5), (-21.0, 25.0), (-25.5, 4.0), (-25.5, -6.0)]
GATE = (-2.5, 2.5)                                                     # the gateway in the front wall
TRACKS_X = (-24.0, 21.0)                                               # grass tracks between the parcels, along the rows
TRACK_Y = -24.0                                                        # and the one across them


def encl_d(x, y):
    """How far (m) from the château's wall, positive outside it."""
    d = min(seg_d(x, y, ax, ay, bx, by) for (ax, ay), (bx, by) in zip(ENCL, ENCL[1:] + ENCL[:1]))
    return -d if inside(ENCL, x, y) else d


def on_drive(x, y, grow=0.0):
    return abs(x) < 2.6 + grow and y < -8.5


def on_track(x, y, grow=0.0):
    if encl_d(x, y) < 0.5:
        return False
    return any(abs(x - tx) < 1.5 + grow for tx in TRACKS_X) or abs(y - TRACK_Y) < 1.5 + grow


def near_house(x, y, m):
    return any(x0 - m < x < x1 + m and y0 - m < y < y1 + m for x0, y0, x1, y1 in BUILDINGS)


# ------------------------------------------------------------------ the ground: level round the château, the vineyard rolling gently, higher behind
def ground(x, y):
    tx, ty = x - OX, y - OY
    out = smooth((encl_d(x, y) - 1.0) / 8.0) * smooth((RIN - math.hypot(tx, ty)) / 7.0)
    return (0.45 * nz(x * 0.035, y * 0.035, 2.0) + 0.02 * ty) * out + 0.025 * nz(x * 0.5, y * 0.5, 4.0)


class Ground(Land):
    def pick(self, z, nzv, x, y):
        mx, my = x / S + OX, y / S + OY
        if math.hypot(x, y) > PLINTH_R - 0.03:
            return 0
        e = encl_d(mx, my)
        if e < 0.0:
            if near_house(mx, my, 3.5 + 0.6 * nzv) or my < -4.0 or (-4.0 < mx < 12.0 and 6.0 < my < 18.0):
                return self.i['gravel']
            return 0
        if on_drive(mx, my) or (e < 1.6 and GATE[0] - 1.0 < mx < GATE[1] + 1.0):
            return self.i['gravel']
        if on_track(mx, my) or e < 1.2:
            return self.i['track'] if nzv < 0.35 else 0
        if math.hypot(x, y) > PLINTH_R - 0.12:
            return 0                                                   # a grass headland round the vineyard's edge
        parcel = sum(1 for tx in TRACKS_X if mx > tx) + (3 if my < TRACK_Y else 0)
        return 0 if parcel in (1, 5) and nzv > 0.4 else self.i['soil']


land = Ground(base=lambda x, y: ground(x / S + OX, y / S + OY) * S, grass=('#77994a', '#81a252'), earth='#8a6b47')
land.i = {'soil': land.mat(material('cvSoil', '#8f7049', 0.95, vary='#7f6340', vary_scale=1.0 / (0.7 * S), bump=0.4, bump_scale=1.0 / (0.05 * S))),
          'gravel': land.mat(material('cvGravel', '#cdbf9e', 0.92, vary='#bfb190', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.03 * S))),
          'track': land.mat(material('cvTrack', '#a68f69', 0.95, vary='#97815d', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)))}
land.build()


# ------------------------------------------------------------------ the pieces: cross-windows, lancets, doorways, lucarnes, quoins, coursed hipped roofs
def croisee(x, y, z, w, h, nx, ny, frame='trim', sill=True):
    """A stone cross-window: the glass set back in its frame, the mullion and the transom standing proud of it."""
    K.opening('glass', x, y, z, w, h, nx, ny, 'rect', 0.2)
    K.relief(frame, x, y, nx, ny, -0.15, 0.34, [(u, z + v) for u, v in Kit.arch_band(w + 0.5, h + 0.25, w, h, 'rect')])
    K.relief(frame, x, y, nx, ny, -0.1, 0.24, [(-0.08, z), (0.08, z), (0.08, z + h), (-0.08, z + h)])
    K.relief(frame, x, y, nx, ny, -0.1, 0.24, [(-w / 2, z + h * 0.6 - 0.08), (w / 2, z + h * 0.6 - 0.08), (w / 2, z + h * 0.6 + 0.08), (-w / 2, z + h * 0.6 + 0.08)])
    if sill:
        hw = w / 2 + 0.4
        K.relief(frame, x, y, nx, ny, -0.15, 0.46, [(-hw, z - 0.22), (hw, z - 0.22), (hw, z), (-hw, z)])


def lancet(x, y, z, w, h, nx, ny):
    """A narrow pointed window deep in its splayed stone frame."""
    K.opening('dark', x, y, z, w, h, nx, ny, 'pointed', 0.2)
    K.relief('trim', x, y, nx, ny, -0.15, 0.3, [(u, z + v) for u, v in Kit.arch_band(w + 0.45, h + 0.3, w, h, 'pointed')])


def quoins(x, y, nx, ny, z0, z1, s, phase):
    """Long and short dressed stones up a corner at (x, y), on the face whose normal is (nx, ny), running
    s (+1 or -1) along the face from the corner; phase alternates them with the other face's."""
    z, k = z0, phase
    while z < z1 - 0.2:
        ln = s * (0.9 if k % 2 == 0 else 0.5)
        K.relief('trim', x, y, nx, ny, -0.1, 0.08, [(0.0, z), (ln, z), (ln, z + 0.48), (0.0, z + 0.48)])
        z += 0.55
        k += 1


def corners(box, z0, z1):
    x0, y0, x1, y1 = box
    for cx, cy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        dx, dy = (1.0 if cx == x0 else -1.0), (1.0 if cy == y0 else -1.0)
        ny = -dy
        quoins(cx, cy, 0.0, ny, z0, z1, int(dx * -ny), 0)
        nx = -dx
        quoins(cx, cy, nx, 0.0, z0, z1, int(dy * nx), 1)


def coursed_hip(role, box, z, rise, over=0.5, courses=12, lip=0.25, ridge='ridge'):
    """A hipped roof (a pyramid on a square) of flat tiles laid in courses, each course's lower edge
    standing `lip` proud of the one above, so every course casts its own shadow line; tiles along
    the ridge."""
    x0, y0, x1, y1 = box
    xa, ya, xb, yb = x0 - over, y0 - over, x1 + over, y1 + over
    half = min(xb - xa, yb - ya) / 2
    bm = K.bm(role)

    def ring(t, zz):
        d = half * t
        return [bm.verts.new(PL.p(px, py, zz)) for px, py in ((xa + d, ya + d), (xb - d, ya + d), (xb - d, yb - d), (xa + d, yb - d))]

    top = 0.985
    for i in range(courses):
        t0, t1 = top * i / courses, top * (i + 1) / courses
        add_prism(bm, ring(t0, z + rise * t0), ring(t1, z + rise * t1 + lip))
    zr = z + rise * top + lip
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    if xb - xa > yb - ya + 0.5:
        K.prism_x(ridge, xa + half - 0.3, xb - half + 0.3, [(cy - 0.32, zr - 0.35), (cy + 0.32, zr - 0.35), (cy + 0.18, zr + 0.2), (cy - 0.18, zr + 0.2)])
    elif yb - ya > xb - xa + 0.5:
        K.prism_y(ridge, ya + half - 0.3, yb - half + 0.3, [(cx - 0.32, zr - 0.35), (cx + 0.32, zr - 0.35), (cx + 0.18, zr + 0.2), (cx - 0.18, zr + 0.2)])
    return zr


def lucarne(x, y, nx, ny, z, w=1.7, h=2.5):
    """A stone dormer rising from the eaves: its stone front with a cross-window set back in it, a
    pediment over it, its little tiled roof running back into the roof."""
    fx, fy = x - nx * 0.3, y - ny * 0.3
    K.side_prism('trim', fx, fy, nx, ny, w, [(-3.2, z - 0.4), (0.0, z - 0.4), (0.0, z + h), (-3.2, z + h)])
    croisee(fx + nx * 0.02, fy + ny * 0.02, z + 0.3, w - 0.75, h - 0.75, nx, ny, sill=False)
    K.relief('trim', fx, fy, nx, ny, -0.1, 0.3, [(-w / 2 - 0.25, z + h), (w / 2 + 0.25, z + h), (w / 2 + 0.25, z + h + 0.3), (0.0, z + h + 1.25), (-w / 2 - 0.25, z + h + 0.3)])
    K.relief('roofA', fx, fy, nx, ny, -3.6, -0.15, [(-w / 2 - 0.15, z + h - 0.1), (w / 2 + 0.15, z + h - 0.1), (0.0, z + h + 1.05)])


def chimney(x, y, z0, z1, w=1.1, d=0.7):
    K.box('trim', x - w / 2, y - d / 2, x + w / 2, y + d / 2, z0, z1)
    K.box('trim', x - w / 2 - 0.12, y - d / 2 - 0.12, x + w / 2 + 0.12, y + d / 2 + 0.12, z1 - 0.3, z1)
    for s in (-1, 1):
        lathe(f'pot{len(POTS)}', M['cvPot'], [(0.16 * S, 0.0), (0.13 * S, 0.55 * S), (0.17 * S, 0.62 * S)], PL.p(x + s * w * 0.24, y, z1), segs=10)
        POTS.append((x, y))


POTS = []


def block(box, h, role, roof, rise, courses, front_faces=()):
    """A building: its walls, a plinth, a cornice under the eaves, quoins, and its coursed roof."""
    x0, y0, x1, y1 = box
    out = rect(*box)
    K.box(role, x0, y0, x1, y1, -0.3, h)
    K.band('trim', out, -0.3, 0.7, 0.18)
    K.band('trim', out, h - 0.45, h - 0.1, 0.25)
    K.band('trim', out, h - 0.15, h + 0.05, 0.42)
    corners(box, 0.7, h - 0.45)
    return coursed_hip(roof, box, h + 0.03, rise, over=0.5, courses=courses)


# ------------------------------------------------------------------ the Renaissance logis
ZL = 10.5
zr = block(LOGIS, ZL, 'stone', 'roofA', 8.5, 12)
K.band('trim', rect(*LOGIS), 5.0, 5.35, 0.22)                         # the string course between the floors
BAYS = [-12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0]
for x in BAYS:
    if x != 0.0:
        croisee(x, LOGIS[1], 1.4, 1.5, 2.8, 0.0, -1.0)
    croisee(x, LOGIS[1], 6.3, 1.5, 2.8, 0.0, -1.0)
    lucarne(x, LOGIS[1], 0.0, -1.0, ZL + 0.1)
# the carriage doorway: its arch in a band, pilasters, an entablature
K.opening('door', 0.0, LOGIS[1], 0.0, 2.8, 3.9, 0.0, -1.0, 'round', 0.3)
K.relief('trim', 0.0, LOGIS[1], 0.0, -1.0, -0.2, 0.36, [(u, v) for u, v in Kit.arch_band(3.5, 4.25, 2.8, 3.9, 'round')])
for s in (-1, 1):
    K.relief('trim', s * 2.2, LOGIS[1], 0.0, -1.0, -0.2, 0.42, [(-0.3, 0.0), (0.3, 0.0), (0.3, 4.6), (-0.3, 4.6)])
K.relief('trim', 0.0, LOGIS[1], 0.0, -1.0, -0.2, 0.5, [(-2.8, 4.6), (2.8, 4.6), (2.8, 5.0), (-2.8, 5.0)])
K.relief('trim', 0.0, LOGIS[1], 0.0, -1.0, -0.2, 0.36, [(-0.5, 3.8), (0.5, 3.8), (0.5, 4.5), (-0.5, 4.5)])       # its keystone
for k, x in enumerate((-9.0, -3.0, 3.0, 9.0)):
    chimney(x, (LOGIS[1] + LOGIS[3]) / 2, zr - 2.2, zr + 2.6)

# the pavilion tower at its corner, under its pyramid roof
ZT = 12.0
zt = block(TOWER, ZT, 'stone', 'roofA', 9.0, 12)
K.band('trim', rect(*TOWER), 5.0, 5.35, 0.22)
TX, TY = (TOWER[0] + TOWER[2]) / 2, (TOWER[1] + TOWER[3]) / 2
for z in (1.4, 6.3):
    croisee(TX, TOWER[1], z, 1.4, 2.7, 0.0, -1.0)
    croisee(TOWER[0], TY, z, 1.4, 2.7, -1.0, 0.0)
croisee(TX, TOWER[1], 9.4, 1.0, 1.6, 0.0, -1.0, sill=False)
cylinder('towerFinial', M['cvLead'], 0.14 * S, 2.4 * S, PL.p(TX, TY, zt - 0.4), segs=8)
lathe('towerFinialBall', M['cvLead'], [(0.0, 0.0), (0.32 * S, 0.2 * S), (0.32 * S, 0.5 * S), (0.0, 0.7 * S)], PL.p(TX, TY, zt + 0.7), segs=12, smooth=True)

# ------------------------------------------------------------------ the old monastic buildings round the court
zc = block(CELLIER, 6.0, 'old', 'roofB', 7.5, 11)
for x in (16.5, 20.5, 24.5, 28.5, 32.0):                               # the cellier's buttresses and lancets
    K.buttress(x, CELLIER[1], 0.0, -1.0, 0.9, 1.1, 5.2, steps=2, role='old')
for x in (18.5, 22.5, 30.5):
    lancet(x, CELLIER[1], 2.0, 0.55, 2.4, 0.0, -1.0)
K.opening('door', 26.5, CELLIER[1], 0.0, 2.6, 3.4, 0.0, -1.0, 'round', 0.3)
K.relief('trim', 26.5, CELLIER[1], 0.0, -1.0, -0.2, 0.34, [(u, v) for u, v in Kit.arch_band(3.3, 3.8, 2.6, 3.4, 'round')])
for y in (1.5, 5.0):
    lancet(CELLIER[2], y, 2.0, 0.55, 2.4, 1.0, 0.0)
block(CUVERIE, 6.5, 'old', 'roofB', 10.0, 12)
for y in (13.0, 18.0, 23.0):
    lancet(CUVERIE[2], y, 2.2, 0.6, 2.4, 1.0, 0.0)
block(WEST, 8.0, 'old', 'roofB', 7.0, 11)
for y in (10.0, 15.0, 20.0, 24.0):
    croisee(WEST[0], y, 1.6, 1.2, 2.2, -1.0, 0.0)
    croisee(WEST[0], y, 5.0, 1.2, 1.8, -1.0, 0.0, sill=False)
block(NORTH, 7.0, 'old', 'roofB', 6.0, 10)
chimney(-9.0, 16.0, 11.5, 15.6)
chimney(5.0, 22.0, 9.5, 13.6)


# ------------------------------------------------------------------ the clos wall, its gate and piers; the wayside cross
def wall_run(ax, ay, bx, by):
    length = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / length, (by - ay) / length
    nx, ny = uy, -ux
    K.solid('wall', [(ax, ay), (bx, by), (bx - nx * 0.6, by - ny * 0.6), (ax - nx * 0.6, ay - ny * 0.6)], -0.3, 2.0)
    mx, my = (ax + bx) / 2, (ay + by) / 2
    K.side_prism('cope', mx, my, nx, ny, length + 0.25, [(0.12, 1.95), (0.12, 2.12), (-0.3, 2.42), (-0.72, 2.12), (-0.72, 1.95)])


for k, ((ax, ay), (bx, by)) in enumerate(zip(ENCL, ENCL[1:] + ENCL[:1])):
    if k == 0:
        wall_run(ax, ay, GATE[0] - 0.6, by)
        wall_run(GATE[1] + 0.6, ay, bx, by)
    else:
        wall_run(ax, ay, bx, by)
for x in (GATE[0] - 0.6, GATE[1] + 0.6):
    K.box('trim', x - 0.6, ENCL[0][1] - 0.7, x + 0.6, ENCL[0][1] + 0.5, -0.3, 3.0)
    K.box('trim', x - 0.75, ENCL[0][1] - 0.85, x + 0.75, ENCL[0][1] + 0.65, 3.0, 3.3)
    K.blob('trim', x, ENCL[0][1] - 0.1, 3.75, 0.45)
CRX, CRY = -6.0, -13.5
for w, z in ((2.6, 0.35), (1.9, 0.7), (1.2, 1.05)):
    K.box('cope', CRX - w / 2, CRY - w / 2, CRX + w / 2, CRY + w / 2, -0.3, z)
K.box('trim', CRX - 0.2, CRY - 0.2, CRX + 0.2, CRY + 0.2, 1.0, 4.4)
K.box('trim', CRX - 0.75, CRY - 0.16, CRX + 0.75, CRY + 0.16, 3.4, 3.75)


# ------------------------------------------------------------------ the vineyard: rows of vines on their posts, along the slope
ROW = 2.0                                                              # the rows' spacing, drawn wider than the real metre to read
for k in range(int(2 * RIN / ROW) + 1):
    x = OX - RIN + ROW * (k + 0.5)
    if any(abs(x - tx) < 2.2 for tx in TRACKS_X) or abs(x) < 4.0:
        continue
    run = []
    y = OY - RIN
    while y < OY + RIN:
        ok = (math.hypot(x - OX, y - OY) < RIN - 4.0 and encl_d(x, y) > 2.6 and abs(y - TRACK_Y) > 2.0 and not on_drive(x, y, 1.0)
              and y < 34.0 + 3.0 * nz(x * 0.1, 0.0, 5.0))
        if ok:
            run.append(y)
        if run and (not ok or y + 1.15 >= OY + RIN):
            if len(run) > 3:
                tone = (sum(1 for tx in TRACKS_X if x > tx) + (1 if run[0] < TRACK_Y else 0)) % 3
                for yy in run:                                         # each vine its own rounded plant on its stock, a gap to the next
                    z = ground(x, yy)
                    jx, jy = 0.06 * nz(x, yy, 1.0), 0.08 * nz(yy, x, 2.0)
                    K.box('post', x + jx - 0.04, yy + jy - 0.04, x + jx + 0.04, yy + jy + 0.04, z - 0.1, z + 0.62)
                    lift = 0.07 * nz(x * 0.7, yy * 0.7, 3.0)
                    K.blob(f'vine{tone}', x + jx, yy + jy, z + 0.98 + lift, 0.4, 0.92)
                    K.blob(f'vine{tone}', x + jx + 0.1 * nz(yy, 0.5, 4.0), yy + jy - 0.24, z + 0.78 + lift, 0.28, 0.9)
                    K.blob(f'vine{(tone + 1) % 3}', x + jx - 0.08, yy + jy + 0.2, z + 1.22 + lift, 0.24, 0.9)
                for yy in run[::4] + [run[-1]]:
                    z = ground(x, yy)
                    K.box('post', x - 0.05, yy - 0.665, x + 0.05, yy - 0.565, z - 0.2, z + 1.55)    # a post in the gap
            run = []
        y += 1.15


# ------------------------------------------------------------------ trees in groups: by the château, at the vineyard's back
def avoid(x, y, r):
    mx, my = x / S + OX, y / S + OY
    rm = r / S
    return near_house(mx, my, 2.0 + rm) or abs(encl_d(mx, my)) < 1.2 + rm or (encl_d(mx, my) < 0.0 and my < -3.0 + rm)


def in_tile(fn):
    return lambda x, y: fn(x / S + OX, y / S + OY)


for k, (cx, cy, r) in enumerate(((-19.5, 14.0, 3.2), (33.5, 13.0, 2.8))):
    wood(land, ((cx - OX) * S, (cy - OY) * S, r * S), kind='broadleaf', size=0.08, density=1.2, cap=4, seed=41 + k, avoid=avoid, gaps=0.0, edge=0.1)
wood(land, in_tile(lambda x, y: (y - 36.0 - 3.0 * nz(x * 0.1, 0.0, 5.0)) / 3.0 if encl_d(x, y) > 3.0 else -1.0), kind='broadleaf', size=0.07,
     density=1.1, cap=40, seed=47, avoid=avoid, gaps=0.2)
grass_drifts(land, in_tile(lambda x, y: 0.6 if on_track(x, y) or 0.4 < encl_d(x, y) < 1.4 else -1.0), size=0.022, density=0.8, cap=160, seed=33,
             avoid=lambda x, y, r: on_drive(x / S + OX, y / S + OY, 0.5), colours=('#6f9042', '#7b9a4c', '#64873c'))
grass_drifts(land, in_tile(lambda x, y: 0.35 if encl_d(x, y) < -1.0 and not near_house(x, y, 4.5) and y > -3.0 else -1.0), size=0.02, density=0.5,
             cap=60, seed=35, colours=('#6f9042', '#7b9a4c', '#64873c'))


# ------------------------------------------------------------------ people: in the forecourt, at the gate, on the drive, at work in the vines
SPOTS = [(-8.5, -7.5), (-5.0, -6.5), (3.5, -7.0), (8.0, -8.0), (12.5, -6.0), (0.8, -11.0), (-1.2, -16.0), (1.0, -22.0), (-0.8, -29.0),
         (-13.4, -19.0), (10.6, -27.5), (26.6, -16.0), (-29.4, -12.0), (39.2, 4.0), (18.6, -31.0)]
SPOTS = [(x, y, ground(x, y)) for x, y in SPOTS]
K.people(SPOTS, PL.people_scale(1.5), seed=1551)

K.build({'stone': M['cvStone'], 'trim': M['cvTrim'], 'old': M['cvOld'], 'roofA': M['cvRoofA'], 'roofB': M['cvRoofB'], 'ridge': M['cvRidge'],
         'glass': M['cvGlass'], 'door': M['cvDoor'], 'dark': M['shadow'], 'wall': M['cvWall'], 'cope': M['cvCope'], 'post': M['cvPost'],
         'vine0': M['cvVine0'], 'vine1': M['cvVine1'], 'vine2': M['cvVine2']}, name='cv')
render('climats-of-burgundy')
