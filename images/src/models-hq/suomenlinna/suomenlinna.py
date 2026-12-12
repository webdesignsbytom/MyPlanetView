# Suomenlinna in the high-quality look (hq.py), laid out in metres (the fortress drawn on one island,
# its trace simplified, the islands smaller): the sea fortress off Helsinki on its pink-grey granite,
# the bastioned walls of dressed granite with their grassy earth ramparts behind, the old cannon on
# the bastions, the King's Gate in the curtain wall with the King's Steps down to the quay; inside,
# the church that is also a lighthouse, its dome lit by the lantern on top, the yellow and red-brick
# barracks under their dark roofs, lindens and firs; on a skerry beside it a red wooden house with
# its jetty, and the blue-and-white ferry coming in; people.
# Run: blender -b --factory-startup -P suomenlinna.py -- suomenlinna-1024.png 1024 suomenlinna.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material

setup(top='water')
rng = random.Random(1748)
S = 0.019
TURN = math.radians(-12.0)

M['wallG'] = masonry('suomWall', '#a69d95', '#746c66', scale=46, rough=0.88, vary='#978e86')
M['coping'] = material('suomCoping', '#b7aea6', 0.85, vary='#aaa198', vary_scale=20, bump=0.2, bump_scale=200)
M['rock'] = material('suomGranite', '#a8968c', 0.75, vary='#8e7e76', vary_scale=9, bump=0.55, bump_scale=55)
M['grassS'] = material('suomGrass', '#6f9c45', 0.85, vary='#5f8c3c', vary_scale=6, bump=0.2, bump_scale=200)
M['gravel'] = material('suomGravel', '#c9bfae', 0.9, vary='#bdb3a2', vary_scale=30, bump=0.15, bump_scale=400)
M['gateStone'] = banded(material('kingsGate', '#b2aaa1', 0.85, vary='#a69d94', vary_scale=20, bump=0.25, bump_scale=160), 'Z', 1 / (1.1 * S), 0.3)
M['plaque'] = material('gatePlaque', '#e2ddd2', 0.5)
M['church'] = material('suomChurch', '#e8d9a8', 0.85, vary='#dfcf9c', vary_scale=20, bump=0.08, bump_scale=250)
M['trim'] = material('suomTrim', '#f3efe3', 0.6)
M['tin'] = banded(material('suomTin', '#566164', 0.5, vary='#4e595c', vary_scale=20, metallic=0.3), 'X', 1 / (0.6 * S), 0.25)
M['tinY'] = banded(material('suomTinY', '#566164', 0.5, vary='#4e595c', vary_scale=20, metallic=0.3), 'Y', 1 / (0.6 * S), 0.25)
M['dome'] = banded(material('suomDome', '#6c8f86', 0.5, vary='#628379', vary_scale=10, metallic=0.25), 'Z', 1 / (0.5 * S), 0.2)
M['beacon'] = material('suomBeacon', '#ffe27a', 0.3, emission=('#ffd24a', 6.0))
M['ochre'] = material('suomOchre', '#d5ad5e', 0.85, vary='#c9a152', vary_scale=20, bump=0.08, bump_scale=250)
M['brickR'] = cavity(material('suomBrick', '#9c4d37', 0.88, vary='#8e432f', vary_scale=60, bump=0.2, bump_scale=350), 0.02, 0.5)
M['falun'] = banded(material('falunRed', '#8f2e22', 0.85, vary='#82281d', vary_scale=30), 'Z', 1 / (0.25 * S), 0.3)
M['blackRoof'] = material('suomBlackRoof', '#2f3133', 0.7)
M['plank'] = wood_material('suomPlank', '#8a7357', '#6a5640')
M['ferryBlue'] = material('ferryBlue', '#1d4f91', 0.4)
M['ferryWhite'] = material('ferryWhite', '#f2f2ee', 0.45)
M['cannon'] = material('suomCannon', '#2f3133', 0.4, metallic=0.7)
M['glassL'] = material('suomLantern', '#cfe0e6', 0.1, transmission=0.6)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the wall's trace, the island and its ramparts as one ground
GR, WR = 3.0, 6.0                      # the island's level above the sea; the wall above it
TRACE = [(-30.0, -28.0), (14.0, -28.0), (18.0, -34.0), (32.0, -46.0), (44.0, -30.0), (40.0, -24.0), (46.0, -6.0),
         (56.0, 4.0), (48.0, 16.0), (40.0, 18.0), (28.0, 40.0), (-10.0, 44.0), (-34.0, 34.0), (-44.0, 20.0),
         (-58.0, 10.0), (-48.0, -2.0), (-44.0, -16.0), (-50.0, -40.0), (-34.0, -36.0)]
TIPS = [3, 7, 14, 17]                  # the bastions' points


def sdist(x, y):
    """Metres from the wall's face: positive inside the trace."""
    inside = False
    d2 = 1e18
    n = len(TRACE)
    for k in range(n):
        ax, ay = TRACE[k]
        bx, by = TRACE[(k + 1) % n]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
        ex, ey = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey)))
        d2 = min(d2, (x - ax - t * ex) ** 2 + (y - ay - t * ey) ** 2)
    d = math.sqrt(d2)
    return d if inside else -d


def wob(x, y):
    return math.sin(0.21 * x + 1.3) * math.cos(0.17 * y - 0.4) + 0.5 * math.sin(0.43 * x - 0.37 * y + 2.1)


def rampart(d):
    """The earth rampart behind the wall, d metres in: the parapet's crest, the terreplein, the inner slope."""
    return (WR - 0.3) + 1.7 * smooth((d - 2.0) / 2.0) - 1.1 * smooth((d - 5.0) / 2.0) - (WR + 0.3) * smooth((d - 11.0) / 8.0)


SKERRY = (-62.0, -20.0)
GX, GF = -8.0, -28.0                                     # the King's Gate: its middle and the wall's face
NST = 9
YQ = GF - 1.6 - 0.7 * NST


def land_m(x, y):
    d = sdist(x, y)
    if d >= 0.95:                                        # the rampart rises behind the wall's face, inside the wall
        return GR + rampart(d)
    e = max(0.0, -d)
    berm = 3.0 + 1.5 * wob(x, y)
    h = GR * (1.0 - smooth((e - berm) / 5.5)) - 1.5 * smooth((e - berm - 3.0) / 4.0)
    lobe = math.hypot(x / 38.0, (y - 46.0) / 13.0)            # the island going on behind the walls
    h = max(h, (GR - 0.4) * (1.0 - smooth((lobe - 0.85 - 0.08 * wob(x, y)) / 0.3)) - 1.5 * smooth((lobe - 1.0) / 0.3))
    sk = math.hypot(x - SKERRY[0], y - SKERRY[1]) * (1.0 + 0.12 * wob(x, y))
    h = max(h, 2.2 - 3.7 * smooth((sk - 3.6) / 3.4))
    if abs(x - GX) < 7.4 and YQ - 6.5 < y < GF - 1.4:       # the rock cut away under the King's Steps and the quay
        k = max(0.0, (GF - 1.6 - y) / 0.7)
        h = min(h, (GR - 0.27 * (k + 1) if k < NST else 0.6) - 0.25)
    return h


def rim_at(x, y):
    return smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.1)


def ground(x, y):
    rm = rim_at(x, y)
    return land_m(x, y) * rm - 1.0 * (1.0 - rm)


def H(x, y):
    return ground(x / S, y / S) * S - 0.0005


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if sdist(xm, ym) > 0.95:
        return 0
    return 1 if nz < 0.86 or z < 2.5 * S else 0


terrain('ground', H, [M['grassS'], M['rock']], pick, rings=250, segs=760)


def inset(poly, d):
    out = []
    n = len(poly)
    for k in range(n):
        p0, p1, p2 = Vector(poly[k - 1]), Vector(poly[k]), Vector(poly[(k + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        b = (n1 + n2).normalized()
        out.append(p1 + b * d / max(0.3, b.dot(n1)))
    return out


def ring_wall(name, mat, outer, inner, z0, z1, zi):
    bm = bmesh.new()
    ob_ = [bm.verts.new(P(p[0], p[1], z0)) for p in outer]
    ot = [bm.verts.new(P(p[0], p[1], z1)) for p in outer]
    ib = [bm.verts.new(P(p[0], p[1], zi)) for p in inner]
    it = [bm.verts.new(P(p[0], p[1], z1)) for p in inner]
    n = len(outer)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((ob_[k], ob_[j], ot[j], ot[k]))
        bm.faces.new((ib[j], ib[k], it[k], it[j]))
    edges = [bm.edges.get((ot[k], ot[(k + 1) % n])) for k in range(n)] + [bm.edges.get((it[k], it[(k + 1) % n])) for k in range(n)]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    return finish(name, bm, mat, smooth_sides=False)


ZW = GR + WR                                            # the wall's top
ring_wall('wall', M['wallG'], TRACE, inset(TRACE, 2.0), -2.0, ZW - 0.6, ZW - 1.6)
ring_wall('coping', M['coping'], inset(TRACE, -0.3), inset(TRACE, 1.2), ZW - 0.7, ZW + 0.1, ZW - 0.7)

# ------------------------------------------------------------------ the cannon on the bastions and along the front
CAN = []
for k in TIPS:
    p0, p1, p2 = Vector(TRACE[k - 1]), Vector(TRACE[k]), Vector(TRACE[(k + 1) % len(TRACE)])
    e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
    n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
    b = (n1 + n2).normalized()
    t = 9.0 / b.dot(n1)
    for side in (-1, 1):
        q = p1 + b * t + Vector((-b.y, b.x)) * side * 2.6
        CAN.append((q, -b))
for x in (-22.0, 6.0):
    CAN.append((Vector((x, -19.0)), Vector((0.0, -1.0))))
for k, (q, out) in enumerate(CAN):
    a = math.atan2(out.y, out.x)
    zc = GR + rampart(sdist(q.x, q.y))
    box(f'carriage{k}', M['plank'], P(q.x, q.y, zc + 0.45), (2.2 * S, 1.6 * S, 0.9 * S), rot_z=a, bevel=0.0002)
    for s in (-1, 1):
        for f in (-0.6, 0.6):
            w = q + out * f + Vector((-out.y, out.x)) * s * 0.85
            c = P(w.x, w.y, zc + 0.45)
            cylinder(f'wheel{k}{s}{f}', M['plank'], 0.45 * S, 0.18 * S, (0, 0, 0), segs=12,
                     matrix=Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, 0, -0.09 * S)))
    c = P(q.x - out.x * 0.8, q.y - out.y * 0.8, zc + 1.25)
    cylinder(f'cannon{k}', M['cannon'], 0.36 * S, 3.6 * S, (0, 0, 0), segs=12, r2=0.26 * S,
             matrix=Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(86), 4, 'Y'))

# ------------------------------------------------------------------ the King's Gate in the front curtain, the King's Steps, the quay
block('gate', M['gateStone'], GX - 8.0, GX + 8.0, GF - 1.6, GF + 1.0, 2.0, ZW + 1.8)
block('gateCornice', M['coping'], GX - 8.5, GX + 8.5, GF - 2.0, GF + 1.0, ZW + 1.4, ZW + 2.0)
block('gateAttic', M['gateStone'], GX - 4.6, GX + 4.6, GF - 1.3, GF + 0.6, ZW + 2.0, ZW + 4.0)
block('gateAtticCap', M['coping'], GX - 5.0, GX + 5.0, GF - 1.6, GF + 0.8, ZW + 4.0, ZW + 4.4)
block('gatePlaque', M['plaque'], GX - 2.8, GX + 2.8, GF - 1.36, GF - 1.0, ZW + 2.4, ZW + 3.7)
for s in (-1, 1):
    block(f'gatePilaster{s}', M['coping'], GX + s * 5.6 - 0.7, GX + s * 5.6 + 0.7, GF - 1.9, GF - 1.4, 2.0, ZW + 1.4)
c = P(GX, GF - 1.62, 0)
glazed('gateArch', [(c.x, c.y, G + GR * S, 4.4 * S, 6.2 * S, (0, -1), 'round')], M['coping'], glass=M['cannon'], depth=0.3 * S, bars=False)
for k in range(NST):
    top = GR - 0.27 * (k + 1)
    y1 = GF - 1.6 - 0.7 * k
    block(f'step{k}', M['coping'], GX - 6.0, GX + 6.0, y1 - 0.7, y1, -2.0, top)
for s in (-1, 1):
    bm = bmesh.new()
    xs = (GX + s * 6.0, GX + s * 7.0)
    pts = [(GF - 1.6, GR + 0.6), (YQ, 0.6 + 0.6), (YQ, -2.0), (GF - 1.6, -2.0)]
    add_prism(bm, [bm.verts.new(P(xs[0], y, z)) for y, z in pts], [bm.verts.new(P(xs[1], y, z)) for y, z in pts])
    finish(f'stepWall{s}', bm, M['wallG'], smooth_sides=False)
block('quay', M['wallG'], GX - 11.0, GX + 11.0, YQ - 6.0, YQ, -2.0, 0.6)
block('quayTop', M['coping'], GX - 11.2, GX + 11.2, YQ - 6.2, YQ, 0.5, 0.75)
for x in (GX - 9.5, GX - 3.0, GX + 3.0, GX + 9.5):
    cylinder(f'bollard{x:.0f}', M['cannon'], 0.3 * S, 0.8 * S, P(x, YQ - 5.4, 0.75), segs=10)

# ------------------------------------------------------------------ the church that is also a lighthouse
CHX, CHY = 0.0, 12.0
block('churchCore', M['church'], CHX - 7.0, CHX + 7.0, CHY - 7.0, CHY + 7.0, GR - 0.3, GR + 12.0)
block('churchCornice', M['trim'], CHX - 7.3, CHX + 7.3, CHY - 7.3, CHY + 7.3, GR + 11.4, GR + 12.0)
hip_roof('churchCoreRoof', M['tin'], *P(CHX, CHY, 0).xy, G + (GR + 12.0) * S, 14.6 * S, 14.6 * S, 2.0 * S, over=0.0)
ARMS = (((0, -1), 'y'), ((0, 1), 'y'), ((-1, 0), 'x'), ((1, 0), 'x'))
CW, CD = [], []
for (dx, dy), along in ARMS:
    if along == 'y':
        x0, x1 = CHX - 5.0, CHX + 5.0
        y0, y1 = sorted((CHY + dy * 6.9, CHY + dy * 13.0))
    else:
        y0, y1 = CHY - 5.0, CHY + 5.0
        x0, x1 = sorted((CHX + dx * 6.9, CHX + dx * 13.0))
    block(f'arm{dx}{dy}', M['church'], x0, x1, y0, y1, GR - 0.3, GR + 9.5)
    block(f'armCornice{dx}{dy}', M['trim'], x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, GR + 9.0, GR + 9.5)
    gable_roof(f'armRoof{dx}{dy}', M['tinY'] if along == 'y' else M['tin'], (x0 - 0.3) * S, (x1 + 0.3) * S, (y0 - 0.3) * S, (y1 + 0.3) * S,
               G + (GR + 9.5) * S, 3.6 * S, over=0.0, along=along)
    for u in (-2.6, 2.6):                               # round-headed windows on the arms' ends
        if along == 'y':
            c = P(CHX + u, CHY + dy * 13.02, 0)
        else:
            c = P(CHX + dx * 13.02, CHY + u, 0)
        CW.append((c.x, c.y, G + (GR + 2.6) * S, 1.6 * S, 4.0 * S, (dx, dy), 'round'))
c = P(CHX, CHY - 13.02, 0)
CD.append((c.x, c.y, G + (GR - 0.1) * S, 2.2 * S, 4.2 * S, (0, -1), 'round'))
c = P(CHX - 13.02, CHY, 0)
CD.append((c.x, c.y, G + (GR - 0.1) * S, 2.2 * S, 4.2 * S, (-1, 0), 'round'))
for (nx, ny) in ((0, -1), (-1, 0)):                     # windows high on the core, above the arms
    for u in (-5.6, 5.6):
        c = P(CHX + (u if ny else nx * 7.02), CHY + (ny * 7.02 if ny else u), 0)
        CW.append((c.x, c.y, G + (GR + 9.9) * S, 1.0 * S, 1.4 * S, (nx, ny), 'round'))
glazed('churchWindows', CW, M['trim'], depth=0.25 * S, bars=False)
glazed('churchDoor', CD, M['trim'], glass=M['plank'], depth=0.3 * S, bars=False)
cylinder('drum', M['church'], 5.0 * S, 4.4 * S, P(CHX, CHY, GR + 12.6), segs=48)
cylinder('drumCornice', M['trim'], 5.3 * S, 0.5 * S, P(CHX, CHY, GR + 16.6), segs=48)
DW = []
for k in range(8):
    a = 2 * math.pi * k / 8 + math.pi / 8
    p = P(CHX + 5.02 * math.cos(a), CHY + 5.02 * math.sin(a), 0)
    DW.append((p.x, p.y, G + (GR + 13.6) * S, 1.1 * S, 2.4 * S, (math.cos(a), math.sin(a)), 'round'))
glazed('drumWindows', DW, M['trim'], depth=0.2 * S, bars=False)
lathe('churchDome', M['dome'], [(r * S, z * S) for r, z in ((5.2, 0.0), (5.1, 1.0), (4.6, 2.6), (3.6, 3.9), (2.3, 4.7), (1.6, 4.9))], P(CHX, CHY, GR + 17.1), segs=48, smooth=True)
cylinder('lanternBase', M['trim'], 1.9 * S, 0.5 * S, P(CHX, CHY, GR + 21.9), segs=24)
cylinder('lanternGlass', M['glassL'], 1.5 * S, 2.4 * S, P(CHX, CHY, GR + 22.4), segs=16)
cylinder('beacon', M['beacon'], 0.8 * S, 1.6 * S, P(CHX, CHY, GR + 22.8), segs=16)
for k in range(8):
    a = 2 * math.pi * k / 8
    c = P(CHX + 1.5 * math.cos(a), CHY + 1.5 * math.sin(a), GR + 22.4)
    cylinder(f'lanternBar{k}', M['trim'], 0.12 * S, 2.4 * S, c, segs=6)
lathe('lanternCap', M['dome'], [(1.9 * S, 0.0), (1.9 * S, 0.3 * S), (1.2 * S, 1.2 * S), (0.3 * S, 1.8 * S), (0.0, 1.9 * S)], P(CHX, CHY, GR + 24.8), segs=24, smooth=True)
cylinder('lanternSpike', M['cannon'], 0.08 * S, 1.4 * S, P(CHX, CHY, GR + 26.6), segs=8)

# ------------------------------------------------------------------ the barracks, the paths, the trees
BW = []


def barracks(name, wall, x0, x1, y0, y1, h, rise):
    worst = min(sdist(x, y) for x in (x0, x1) for y in (y0, y1))
    if worst < 17.0:
        print(f'[suomenlinna] {name} is {worst:.1f} m from the wall')
    block(name, wall, x0, x1, y0, y1, GR - 0.3, GR + h)
    block(name + 'Cornice', M['trim'], x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25, GR + h - 0.4, GR + h)
    hip_roof(name + 'Roof', M['blackRoof'], (x0 + x1) / 2 * S, (y0 + y1) / 2 * S, G + (GR + h) * S, (x1 - x0 + 0.6) * S, (y1 - y0 + 0.6) * S, rise * S, over=0.0)
    for f in range(int(h / 3.2)):
        z = GR + 0.9 + f * 3.2
        n = int((x1 - x0) / 2.6)
        for k in range(n):
            c = P(x0 + (x1 - x0) * (k + 0.5) / n, y0 - 0.02, 0)
            BW.append((c.x, c.y, G + z * S, 1.0 * S, 1.6 * S, (0, -1), 'rect'))
        n = int((y1 - y0) / 2.6)
        for k in range(n):
            c = P(x0 - 0.02, y0 + (y1 - y0) * (k + 0.5) / n, 0)
            BW.append((c.x, c.y, G + z * S, 1.0 * S, 1.6 * S, (-1, 0), 'rect'))


barracks('barracksA', M['ochre'], -32.0, -14.0, 18.0, 25.0, 8.0, 3.2)
barracks('barracksB', M['brickR'], 10.0, 22.0, 20.0, 26.5, 7.0, 3.0)
barracks('barracksC', M['ochre'], -27.0, -19.0, -6.0, 8.0, 7.0, 3.0)
barracks('barracksD', M['ochre'], 18.0, 26.0, -6.0, 6.0, 6.5, 2.8)
glazed('barracksWindows', BW, M['trim'], depth=0.2 * S, bars=True)
bm = bmesh.new()                                        # gravel paths from the gate to the church and round it
for x0, x1, y0, y1 in ((GX - 2.0, GX + 2.0, -10.0, 1.0), (GX - 2.0, CHX + 2.0, 1.0, 4.0), (-14.0, GX - 2.0, -3.0, -0.5), (GX + 2.0, 14.0, -3.0, -0.5)):
    add_prism(bm, [bm.verts.new(P(x, y, GR - 0.3)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))],
              [bm.verts.new(P(x, y, GR + 0.06)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
finish('paths', bm, M['gravel'], smooth_sides=False)
TREES = [(-8.0, 22.0), (8.0, 31.0), (-14.0, 30.0), (-4.0, 33.0), (28.0, 9.0), (30.0, -4.0), (-30.0, 12.0), (-34.0, -4.0), (-16.0, -10.0),
         (14.0, -10.0), (2.0, -9.0), (-20.0, 31.0), (16.0, 34.0)]
for k, (x, y) in enumerate(TREES):
    if sdist(x, y) < 17.0:
        print(f'[suomenlinna] tree {k} is {sdist(x, y):.1f} m from the wall')
    c = P(x, y, GR)
    tree(f'linden{k}', c.x, c.y, h=rng.uniform(7.0, 9.0) * S, r=rng.uniform(2.6, 3.4) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)
for k in range(30):                                     # firs on the island behind the walls
    x, y = rng.uniform(-36.0, 36.0), rng.uniform(46.0, 60.0)
    g = ground(x, y)
    if g < GR - 0.8 or sdist(x, y) > -4.0 or math.hypot(x * S, y * S) > 1.36:
        continue
    c = P(x, y, g - 0.2)
    fir(f'fir{k}', c.x, c.y, h=rng.uniform(7.0, 10.0) * S, r=rng.uniform(1.8, 2.4) * S, z=c.z)

# ------------------------------------------------------------------ the skerry: a red wooden house, its jetty, birches
SX, SY = SKERRY
ZS = 2.2
block('redHousePlinth', M['wallG'], SX - 3.2, SX + 2.7, SY - 2.2, SY + 2.6, ZS - 1.6, ZS + 0.1)
block('redHouse', M['falun'], SX - 3.0, SX + 2.5, SY - 2.0, SY + 2.4, ZS, ZS + 3.4)
gable_roof('redHouseRoof', M['blackRoof'], (SX - 3.3) * S, (SX + 2.8) * S, (SY - 2.4) * S, (SY + 2.8) * S, G + (ZS + 3.4) * S, 2.4 * S, over=0.0, along='x')
for x, y in ((SX - 3.0, SY - 2.0), (SX + 2.5, SY - 2.0), (SX - 3.0, SY + 2.4)):
    block(f'cornerBoard{x:.0f}{y:.0f}', M['trim'], x - 0.15, x + 0.15, y - 0.15, y + 0.15, ZS, ZS + 3.4)
HW = []
for u in (-1.8, 1.2):
    c = P(SX + u, SY - 2.02, 0)
    HW.append((c.x, c.y, G + (ZS + 1.1) * S, 1.0 * S, 1.3 * S, (0, -1), 'rect'))
c = P(SX - 3.02, SY + 0.2, 0)
HW.append((c.x, c.y, G + (ZS + 1.1) * S, 1.0 * S, 1.3 * S, (-1, 0), 'rect'))
glazed('redHouseWindows', HW, M['trim'], depth=0.15 * S, bars=True)
c = P(SX - 0.3, SY - 2.02, 0)
glazed('redHouseDoor', [(c.x, c.y, G + ZS * S, 1.0 * S, 2.0 * S, (0, -1), 'rect')], M['trim'], glass=M['plank'], depth=0.15 * S, bars=False)
block('jetty', M['plank'], SX - 1.4, SX + 0.6, SY - 11.0, SY - 4.0, 0.5, 0.8)
for y in (SY - 10.5, SY - 7.5, SY - 4.5):
    for x in (SX - 1.2, SX + 0.4):
        cylinder(f'jettyPost{x:.0f}{y:.0f}', M['plank'], 0.15 * S, 2.6 * S, P(x, y, -1.8), segs=8)
for k, (x, y) in enumerate(((SX + 3.6, SY + 2.6), (SX + 3.2, SY - 2.0), (SX - 1.0, SY + 3.8))):
    c = P(x, y, ground(x, y) - 0.2)
    tree(f'birch{k}', c.x, c.y, h=6.5 * S, r=1.8 * S, z=c.z)

# ------------------------------------------------------------------ the ferry coming in to the quay
FXc, FYc, FA = -30.0, -55.0, math.radians(8.0)
ca, sa = math.cos(FA), math.sin(FA)


def F(u, v, z):
    return P(FXc + u * ca - v * sa, FYc + u * sa + v * ca, z)


bm = bmesh.new()
rows = []
for i in range(11):
    t = i / 10
    u = -10.0 + 20.0 * t
    w = 3.0 * (1.0 - max(0.0, (t - 0.7) / 0.3) ** 1.6) + 0.05
    rows.append([bm.verts.new(F(u, -w, 2.4)), bm.verts.new(F(u, -w * 0.92, -0.6)), bm.verts.new(F(u, w * 0.92, -0.6)), bm.verts.new(F(u, w, 2.4))])
for A, B in zip(rows, rows[1:]):
    for k in range(3):
        bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    bm.faces.new((A[3], A[0], B[0], B[3]))
bm.faces.new(list(reversed(rows[0])))
bm.faces.new(rows[-1])
ob = finish('ferryHull', bm, M['ferryBlue'], smooth_sides=False)
bm = bmesh.new()                                        # the white band and deck over the hull
for z0, z1, inset_w in ((2.4, 3.0, 0.0),):
    rows = []
    for i in range(11):
        t = i / 10
        u = -10.0 + 20.0 * t
        w = 3.0 * (1.0 - max(0.0, (t - 0.7) / 0.3) ** 1.6) + 0.05 + 0.02
        rows.append([bm.verts.new(F(u, -w, z0)), bm.verts.new(F(u, -w, z1)), bm.verts.new(F(u, w, z1)), bm.verts.new(F(u, w, z0))])
    for A, B in zip(rows, rows[1:]):
        for k in range(3):
            bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
finish('ferryBand', bm, M['ferryWhite'], smooth_sides=False)
box_m('ferryCabin', M['ferryWhite'], Matrix.Translation(F(-2.0, 0.0, 4.4)) @ Matrix.Rotation(FA, 4, 'Z'), (11.0 * S, 4.8 * S, 2.8 * S), bevel=0.0003)
box_m('ferryWheelhouse', M['ferryWhite'], Matrix.Translation(F(2.6, 0.0, 6.6)) @ Matrix.Rotation(FA, 4, 'Z'), (3.4 * S, 3.6 * S, 1.8 * S), bevel=0.0003)
box_m('ferryWheelRoof', M['ferryBlue'], Matrix.Translation(F(2.6, 0.0, 7.6)) @ Matrix.Rotation(FA, 4, 'Z'), (3.8 * S, 4.0 * S, 0.3 * S))
box_m('ferryFunnel', M['ferryBlue'], Matrix.Translation(F(-4.0, 0.0, 7.0)) @ Matrix.Rotation(FA, 4, 'Z'), (1.4 * S, 1.2 * S, 2.4 * S))
FW = []
for k in range(6):
    c = F(-6.8 + k * 1.9, -2.42, 0)
    FW.append((c.x, c.y, G + 4.0 * S, 1.2 * S, 1.0 * S, (sa, -ca), 'rect'))
c = F(2.6, -1.82, 0)
FW.append((c.x, c.y, G + 6.4 * S, 2.6 * S, 0.8 * S, (sa, -ca), 'rect'))
windows('ferryWindows', M['window'], FW, depth=0.12 * S)

# ------------------------------------------------------------------ people on the quay, the ramparts, in the yard and on the ferry
PEOPLE = [(GX - 6.0, YQ - 3.0, 0.75), (GX + 4.0, YQ - 2.0, 0.75), (GX + 7.5, YQ - 4.5, 0.75), (GX - 1.0, YQ - 4.0, 0.75),
          (GX + 2.0, GF - 4.0, GR - 0.27 * 3), (-6.0, -6.0, GR + 0.06), (4.0, -1.5, GR + 0.06), (-10.0, 3.0, GR + 0.06),
          (6.0, 2.5, GR + 0.06), (-30.0, -20.0, None), (-12.0, -21.0, None), (36.0, -28.0, None), (44.0, 2.0, None)]
for k, (x, y, z) in enumerate(PEOPLE):
    if z is None:
        z = GR + rampart(sdist(x, y))
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.85)
for k, u in enumerate((-8.0, 7.5)):
    c = F(u, 0.0, 3.0)
    person(f'fp{k}', c.x, c.y, rng.random() * 6, ('yellow', 'red')[k], z=c.z, scale=0.85)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('suomenlinna')
