# Mantua in the high-quality look (hq.py, parts.py, scenery.py): the Castello di San Giorgio of the Gonzagas'
# Ducal Palace. The square red-brick castle in its moat: four wings round a courtyard with its arcaded loggia,
# a square tower at each corner, walls and towers crowned by corbelled machicolations and swallowtail merlons,
# low terracotta roofs behind them, rows of windows in pale stone frames; the stone bridge over the moat to the
# south gate. Behind, a wing of the palace and the bell tower of Santa Barbara, its brick shaft carrying a round
# colonnaded lantern and a little dome. The moat's water dark and still between brick revetments; the paved
# piazza before the bridge, lawns and trees in clumps round about, visitors.
# Run: blender -b --factory-startup -P mantua.py -- mantua-1024.png 1024 mantua.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.022
PM = Plan(S)
TH = math.radians(-25.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.0, -0.06
HW, MO = 26.0, 38.0                     # the castle's half-width, the moat's outer half-width (metres)
MOAT_Z, WATER_Z = -3.2, -1.7
PIAZZA = (-26.0, 26.0, -52.0, -MO - 0.5)
BELL = (26.0, 47.0)
WING = (-20.0, 14.0, 43.0, 53.0)


def to_tile(u, v):
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST, -u * ST + v * CT)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


class Site:
    """The moat dug round the castle, the piazza's paving before the bridge, the court before the palace wing."""
    order = 0

    def __init__(self, land):
        self.pave = land.mat(ashlar('mnPaving', '#bdb4a3', '#a39a8a', '#c6bdac', 1.0, 0.7, S))
        self.mud = land.mat(material('mnMoatBed', '#6b6250', 0.95))

    def shape(self, x, y, z):
        u, v = to_local(x, y)
        c = max(abs(u), abs(v))
        if HW - 2.0 < c < MO + 0.5:
            return MOAT_Z * S
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        c = max(abs(u), abs(v))
        if HW - 2.0 < c < MO + 0.5:
            return self.mud
        if in_rect(u, v, PIAZZA) or in_rect(u, v, (WING[0] - 4.0, BELL[0] + 8.0, MO + 0.5, WING[2])):
            return self.pave
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.5
        if max(abs(u), abs(v)) < MO + m or in_rect(u, v, PIAZZA, m):
            return False
        return not (in_rect(u, v, (WING[0] - 4.0, BELL[0] + 8.0, MO, WING[3]), m))

    def dress(self):
        pass


land = Land(grass=('#6f9443', '#88a754'), earth='#7d6a4f')
land.add(Site(land))
land.build(rings=340, segs=1100)
ZC = land.z(to_tile(0.0, -MO - 6.0)[0], to_tile(0.0, -MO - 6.0)[1])

# ------------------------------------------------------------------ materials
BRICK = ashlar('mnBrick', '#a5694f', '#8d5a44', '#ae7359', 0.28, 0.08, S)
BRICK2 = ashlar('mnBrick2', '#966450', '#805645', '#9f6d58', 0.28, 0.08, S)
STONE = cavity(material('mnStone', '#d9d0bf', 0.85, vary='#cbc2b0', vary_scale=1.0 / (1.0 * S), bump=0.2, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)
ROOF = material('mnRoof', '#a86e52', 0.75, vary='#9a644a', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
PAVE = material('mnCourt', '#c4bba9', 0.9, vary='#b7ae9c', vary_scale=1.0 / (1.5 * S))
WATER = material('mnWater', '#4d8590', 0.06, vary='#457b86', vary_scale=1.0 / (6.0 * S), bump=0.05, bump_scale=1.0 / (0.6 * S))
LEAD = material('mnLead', '#6f757a', 0.5)
SHADE = material('mnShade', '#2b2724', 0.95)
MATS = {'brick': BRICK, 'brick2': BRICK2, 'stone': STONE, 'roof': ROOF, 'pave': PAVE, 'lead': LEAD, 'shade': SHADE, 'dark': SHADE,
        'trim': STONE, 'glass': SHADE, 'water': WATER}


def crown(K, x0, y0, x1, y1, z, role='brick'):
    """Corbelled machicolations round a rectangle's top at z, and swallowtail merlons on the parapet."""
    for a0, b0, a1, b1 in ((x0 - 0.7, y0 - 0.7, x1 + 0.7, y0 + 0.9), (x0 - 0.7, y1 - 0.9, x1 + 0.7, y1 + 0.7),
                           (x0 - 0.7, y0 - 0.7, x0 + 0.9, y1 + 0.7), (x1 - 0.9, y0 - 0.7, x1 + 0.7, y1 + 0.7)):   # a ring, never a lid
        K.box(role, a0, b0, a1, b1, z, z + 1.4)
        K.box('stone', a0 - 0.05, b0 - 0.05, a1 + 0.05, b1 + 0.05, z - 0.12, z + 0.05)
    for (ax, ay), (bx, by), (nx, ny) in (((x0, y0), (x1, y0), (0.0, -1.0)), ((x1, y0), (x1, y1), (1.0, 0.0)),
                                         ((x1, y1), (x0, y1), (0.0, 1.0)), ((x0, y1), (x0, y0), (-1.0, 0.0))):
        L = math.hypot(bx - ax, by - ay)
        n = max(2, int(L / 1.9))
        for i in range(n):
            t = (i + 0.5) / n
            px, py = ax + (bx - ax) * t + 0.45 * nx, ay + (by - ay) * t + 0.45 * ny
            ex, ey = (bx - ax) / L, (by - ay) / L
            K.opening('shade', px + 0.3 * nx, py + 0.3 * ny, z + 0.2, 0.55, 0.8, nx, ny, 'rect', 0.3)
            for s in (-1.0, 1.0):                                 # a merlon's two horns, its notch between
                hx, hy = px + s * 0.32 * ex, py + s * 0.32 * ey
                K.box(role, hx - 0.22, hy - 0.22, hx + 0.22, hy + 0.22, z + 1.4, z + 2.9)
            K.box(role, px - 0.55 * abs(ex) - 0.22 * abs(nx), py - 0.55 * abs(ey) - 0.22 * abs(ny),
                  px + 0.55 * abs(ex) + 0.22 * abs(nx), py + 0.55 * abs(ey) + 0.22 * abs(ny), z + 1.4, z + 2.3)


def windows(K, ax, ay, bx, by, nx, ny, n, zs):
    for i in range(n):
        t = (i + 0.5) / n
        for z in zs:
            K.window(ax + (bx - ax) * t, ay + (by - ay) * t, z, 1.3, 2.3, nx, ny, 'rect', frame='trim', glass='glass', sill=True, bars=False)


def castle():
    K = Kit(Plan(S))
    WD = 11.0                                                     # the wings' depth
    zt = 19.5
    # the four wings round the courtyard, on a battered foot rising out of the moat
    K.box('brick', -HW - 1.2, -HW - 1.2, HW + 1.2, HW + 1.2, MOAT_Z - 0.5, 0.5)
    for x0, y0, x1, y1 in ((-HW, -HW, HW, -HW + WD), (-HW, HW - WD, HW, HW), (-HW, -HW + WD, -HW + WD, HW - WD), (HW - WD, -HW + WD, HW, HW - WD)):
        K.box('brick', x0, y0, x1, y1, 0.0, zt)
    K.box('pave', -HW + WD, -HW + WD, HW - WD, HW - WD, 0.4, 0.55)
    crown(K, -HW, -HW, HW, HW, zt)
    # low roofs behind the parapet, one along each wing
    for y in (-HW + WD / 2, HW - WD / 2):
        K.prism_x('roof', -HW + 0.6, HW - 0.6, [(y - WD / 2 + 0.6, zt + 0.6), (y + WD / 2 - 0.6, zt + 0.6), (y, zt + 3.4)])
    for x in (-HW + WD / 2, HW - WD / 2):
        K.prism_y('roof', -HW + WD - 0.2, HW - WD + 0.2, [(x - WD / 2 + 0.6, zt + 0.6), (x + WD / 2 - 0.6, zt + 0.6), (x, zt + 3.4)])
    # the courtyard's loggia: arcades on its four sides
    c = HW - WD
    for i in range(6):
        t = -c + 2 * c * (i + 0.5) / 6
        K.opening('shade', t, -c, 0.6, 2.6, 4.2, 0.0, 1.0, 'round', 0.6)
        K.opening('shade', t, c, 0.6, 2.6, 4.2, 0.0, -1.0, 'round', 0.6)
        K.opening('shade', -c, t, 0.6, 2.6, 4.2, 1.0, 0.0, 'round', 0.6)
        K.opening('shade', c, t, 0.6, 2.6, 4.2, -1.0, 0.0, 'round', 0.6)
        for z in (7.5, 12.5):
            K.opening('shade', t, -c, z, 1.1, 2.0, 0.0, 1.0, 'rect', 0.3)
            K.opening('shade', t, c, z, 1.1, 2.0, 0.0, -1.0, 'rect', 0.3)
    # windows on the outer faces, between the towers
    for (ax, ay, bx, by, nx, ny) in ((-HW + 7, -HW, HW - 7, -HW, 0.0, -1.0), (-HW + 7, HW, HW - 7, HW, 0.0, 1.0),
                                     (-HW, -HW + 7, -HW, HW - 7, -1.0, 0.0), (HW, -HW + 7, HW, HW - 7, 1.0, 0.0)):
        windows(K, ax, ay, bx, by, nx, ny, 6, (5.5, 11.0, 15.8))
    K.opening('shade', 0.0, -HW, 0.5, 3.4, 5.0, 0.0, -1.0, 'round', 0.8)          # the south gate
    K.box('stone', -2.6, -HW - 0.4, 2.6, -HW, 0.5, 6.2)
    K.opening('shade', 0.0, -HW - 0.4, 0.5, 3.4, 5.0, 0.0, -1.0, 'round', 0.8)
    # the corner towers
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx, cy = sx * HW, sy * HW
            K.box('brick', cx - 6.0, cy - 6.0, cx + 6.0, cy + 6.0, MOAT_Z - 0.5, 24.5)
            crown(K, cx - 6.0, cy - 6.0, cx + 6.0, cy + 6.0, 24.5)
            K.hip('roof', cx - 5.2, cy - 5.2, cx + 5.2, cy + 5.2, 25.8, 3.0, over=0.2)
            for nx, ny in ((sx, 0.0), (0.0, sy)):
                for z in (6.0, 12.0, 18.0):
                    K.window(cx + 6.0 * nx, cy + 6.0 * ny, z, 1.1, 2.0, nx, ny, 'rect', frame='trim', glass='glass', sill=True, bars=False)
    # the bridge over the moat to the gate, on two arches
    K.box('stone', -2.8, -MO - 0.5, 2.8, -HW - 1.2, MOAT_Z - 0.3, 0.55)
    for y in (-35.0, -30.6):
        K.opening('shade', -2.8, y, MOAT_Z, 2.6, 2.6, -1.0, 0.0, 'round', 0.4)
        K.opening('shade', 2.8, y, MOAT_Z, 2.6, 2.6, 1.0, 0.0, 'round', 0.4)
    for s in (-1.0, 1.0):
        K.box('stone', 2.8 * s - 0.3, -MO - 0.5, 2.8 * s + 0.3, -HW - 1.2, 0.55, 1.5)
    # the moat's outer revetment and its low parapet
    for x0, y0, x1, y1 in ((-MO - 0.8, -MO - 0.8, -3.0, -MO), (3.0, -MO - 0.8, MO + 0.8, -MO), (-MO - 0.8, MO, MO + 0.8, MO + 0.8),
                           (-MO - 0.8, -MO, -MO, MO), (MO, -MO, MO + 0.8, MO)):
        K.box('stone', x0, y0, x1, y1, MOAT_Z - 0.3, 1.0)            # pale stone, so the moat's rim is never a red line
    K.build(MATS, 'mnCastle')
    # the moat's water
    bm = bmesh.new()
    zw = PM.p(0.0, 0.0, WATER_Z).z
    outer = [bm.verts.new((u * S, v * S, zw)) for u, v in ((-MO, -MO), (MO, -MO), (MO, MO), (-MO, MO))]
    inner = [bm.verts.new((u * S, v * S, zw)) for u, v in ((-HW - 1.0, -HW - 1.0), (HW + 1.0, -HW - 1.0), (HW + 1.0, HW + 1.0), (-HW - 1.0, HW + 1.0))]
    for k in range(4):
        bm.faces.new((outer[k], outer[(k + 1) % 4], inner[(k + 1) % 4], inner[k]))
    me = bpy.data.meshes.new('mnMoat')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(WATER)
    bpy.context.collection.objects.link(bpy.data.objects.new('mnMoat', me))


def palace():
    """The palace wing behind and Santa Barbara's bell tower."""
    K = Kit(Plan(S))
    x0, x1, y0, y1 = WING
    K.box('brick2', x0, y0, x1, y1, -1.0, 15.0)
    K.prism_x('roof', x0 - 0.4, x1 + 0.4, [(y0 - 0.6, 14.8), (y1 + 0.6, 14.8), ((y0 + y1) / 2, 18.4)])
    windows(K, x0 + 1.0, y0, x1 - 1.0, y0, 0.0, -1.0, 8, (3.0, 8.5))
    K.box('stone', x0, y0 - 0.25, x1, y0, 13.6, 14.2)
    bx, by = BELL
    K.box('brick', bx - 4.2, by - 4.2, bx + 4.2, by + 4.2, -1.0, 33.0)
    for z in (11.0, 22.0):
        K.box('stone', bx - 4.5, by - 4.5, bx + 4.5, by + 4.5, z, z + 0.5)
    K.box('stone', bx - 4.6, by - 4.6, bx + 4.6, by + 4.6, 32.6, 33.6)
    for nx, ny in ((0.0, -1.0), (0.0, 1.0), (1.0, 0.0), (-1.0, 0.0)):
        K.opening('shade', bx + 4.2 * nx, by + 4.2 * ny, 26.0, 2.0, 4.8, nx, ny, 'round', 0.5)
        for z in (6.0, 16.0):
            K.opening('shade', bx + 4.2 * nx, by + 4.2 * ny, z, 0.6, 2.2, nx, ny, 'rect', 0.4)
    K.build(MATS, 'mnBell')
    base = PM.p(bx, by, 0.0)
    lathe('mnLanternBase', STONE, [(3.9 * S, 33.5 * S), (3.9 * S, 34.4 * S), (0.0, 34.4 * S)], base, segs=24)
    lathe('mnLantern', STONE, [(2.6 * S, 34.3 * S), (2.6 * S, 39.5 * S), (3.0 * S, 39.8 * S), (3.0 * S, 40.4 * S), (0.0, 40.4 * S)], base, segs=24)
    for i in range(12):                                           # the lantern's ring of columns
        a = 2 * math.pi * i / 12
        cylinder(f'mnLanternCol{i}', STONE, 0.28 * S, 5.2 * S, PM.p(bx + 3.3 * math.cos(a), by + 3.3 * math.sin(a), 34.4), segs=8)
    lathe('mnLanternDome', LEAD, [(3.0 * S, 40.3 * S), (2.7 * S, 41.6 * S), (1.8 * S, 42.8 * S), (0.6 * S, 43.5 * S), (0.3 * S, 44.4 * S),
                                  (0.0, 44.6 * S)], base, segs=16)
    cylinder('mnFinial', LEAD, 0.12 * S, 2.0 * S, PM.p(bx, by, 44.4), segs=8)


def group(build):
    before = set(bpy.data.objects)
    build()
    mw = Matrix.Translation((OX, OY, ZC)) @ Matrix.Rotation(TH, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


group(castle)
group(palace)


# ------------------------------------------------------------------ trees in clumps round about, grass, visitors
def clumps(x, y):
    u, v = to_local(x, y)
    if max(abs(u), abs(v)) < MO + 4.0 or in_rect(u, v, PIAZZA, 4.0) or in_rect(u, v, (WING[0] - 6.0, BELL[0] + 10.0, MO, WING[3] + 3.0)):
        return -1.0
    return (mnoise.noise(Vector((x * 1.3, y * 1.3, 5.2))) + 0.25) * 7.0


wood(land, clumps, kind='broadleaf', size=0.065, density=2.4, cap=170, seed=19, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.1, edge=0.0)
grass_drifts(land, None, size=0.028, density=1.8, cap=800, seed=7, colours=('#6a8c3c', '#86a04c', '#5f8236'))

KP = Kit(PM)
spots = []
for u, v in ((-1.0, -44.0), (1.2, -45.0), (-12.0, -50.0), (14.0, -47.0), (0.0, -33.0), (-8.0, 40.5), (4.0, 0.0), (-6.0, -6.0)):
    x, y = to_tile(u, v)
    z = (0.55 + ZC / S) if max(abs(u), abs(v)) < HW else land.z(x, y) / S
    if abs(u) < 2.5 and -MO < v < -HW:
        z = 0.55 + ZC / S
    spots.append((x / S, y / S, z))
KP.people(spots, PM.people_scale(1.5), seed=15623665)
KP.build({'dark': SHADE}, 'mnPeople')

render('mantua')
