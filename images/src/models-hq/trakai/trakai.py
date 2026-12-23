# Trakai Island Castle in the high-quality look (hq.py, parts.py), laid out in metres with north up, then
# turned so it is seen from the south-west across Lake Galvė: the Ducal Palace on its own islet, its three
# wings of Gothic red brick on grey fieldstone under steep tiled roofs, white blind niches climbing their
# gables, the tall keep over its gateway, and two storeys of timber galleries round its courtyard; the moat
# and the drawbridge to the keep; the outer bailey, its curtain walls under little tiled roofs, its ranges
# along the south and east walls, its round towers under flared conical tile roofs, the square gate tower
# and the gatehouse to the palace, a well in its court; the wooden footbridges from the lakeshore over a
# reedy islet to the gate; the island's natural shore with reed beds, groups of oaks, limes and willows,
# visitors; and on the lake, yachts under sail and rowing boats.
# The ground is one piece with the base (ground_tile): its side the lake, cut flat and matte, and soil
# over beds of sand and clay.
# Run: blender -b --factory-startup -P trakai.py -- trakai-1024.png 1024 trakai.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.0155, origin=(2.0, 4.0))
S = PL.S
rng = random.Random(1409)                      # about when the island castle was finished
ZP = 2.5                                       # the island's level over the lake


class Raised(Plan):
    """The plan lifted to the island's level: every building is laid out on it."""

    def p(self, x, y, z=0.0):
        return Plan.p(self, x, y, z + ZP)


PR = Raised(S, origin=(PL.ox, PL.oy))

ISLE = [(-47.0, -69.0), (-20.0, -71.0), (20.0, -70.0), (47.0, -69.0), (56.0, -56.0), (56.0, -20.0), (54.0, 10.0), (50.0, 30.0), (44.0, 56.0),
        (34.0, 78.0), (8.0, 80.0), (-18.0, 78.0), (-26.0, 60.0), (-26.0, 32.0), (-40.0, 14.0), (-48.0, -10.0), (-52.0, -40.0)]   # the castle island's shore
ISLET = (-62.0, -12.0, 5.0)                    # the reedy islet the footbridges cross: x, y, radius
ISLET_TOP = 1.5
WOODED = (66.0, 52.0, 8.0)                     # a wooded islet out in the lake: x, y, radius
BAILEY = [(-40.0, -60.0), (44.0, -60.0), (44.0, 16.0), (-34.0, 16.0)]   # the outer bailey's walls, their outer faces, anticlockwise
T = 2.6                                        # the curtain walls' thickness
MOAT = (16.6, 27.6)                            # the moat between the bailey and the palace's islet
COURT = (-6.0, 40.0, 14.0, 58.0)               # the palace's courtyard
PATHS = [[(-90.0, -12.0), (-48.0, -12.0), (-42.0, -20.0)], [(-31.0, -20.0), (-14.0, -8.0), (4.0, 4.0), (4.0, 13.0)], [(-14.0, -8.0), (6.0, -30.0), (20.0, -40.0)]]
BRIDGES = [(-58.0, -45.0), (-80.0, -66.0)]    # the footbridges along y = -12: x from, x to
DECK = 1.8                                     # their decks over the lake
WELL = (-6.0, -14.0)


def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex colour) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    """The socket `src` mapped from lo..hi onto 0..amount."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def noise(mat, size, stretch=1.0, detail=3.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def grass(name, base, light, dry, lush):
    """Grass: paler and drier in patches, lusher in the hollows, in tufts close to."""
    mat = material(name, base, 0.95, vary=light, vary_scale=14, bump=0.9, bump_scale=900)
    mix_in(mat, ranged(mat, noise(mat, 9.0), 0.55, 0.68, 0.5), dry)
    mix_in(mat, ranged(mat, noise(mat, 5.0), 0.58, 0.7, 0.45), lush)
    return mat


def brick(name, base, dark, light):
    """Gothic brickwork: each brick its own tone, overburnt darker in patches and paler in others."""
    mat = material(name, base, 0.85, vary=dark, vary_scale=260, bump=0.15, bump_scale=600)
    mix_in(mat, ranged(mat, noise(mat, 5.0), 0.5, 0.72, 0.4), dark)
    mix_in(mat, ranged(mat, noise(mat, 2.5, 0.5), 0.55, 0.7, 0.3), light)
    return cavity(mat, 0.012, 0.6)


def tiles(name, base, dark):
    """Clay tiles in courses, weathered darker in patches."""
    mat = material(name, base, 0.75, vary=dark, vary_scale=60, bump=0.2, bump_scale=300)
    mix_in(mat, ranged(mat, noise(mat, 4.0), 0.52, 0.72, 0.45), dark)
    return banded(mat, 'Z', 0.314 / (0.42 * S), strength=0.35)


M['tkBrick'] = brick('tkBrick', '#934530', '#7c3828', '#a65a3d')
M['tkBrickDark'] = material('tkBrickDark', '#6c3324', 0.85, vary='#79392a', vary_scale=200)
M['tkField'] = masonry('tkField', '#8e877a', '#57524b', scale=140, rough=0.9, vary='#786f63')
M['tkTile'] = tiles('tkTile', '#b8613f', '#9a4c32')
M['tkPlaster'] = material('tkPlaster', '#e8e1d0', 0.85, vary='#ddd5c2', vary_scale=20)
M['tkTimber'] = material('tkTimber', '#6a5643', 0.8, vary='#75614c', vary_scale=40)
M['tkShade'] = material('tkShade', '#2f2a26', 0.85)
M['tkDoor'] = material('tkDoor', '#3a2f26', 0.6)
M['tkIron'] = material('tkIron', '#33363a', 0.5, metallic=0.4)
M['tkWater'] = material('tkWater', '#4e6f7a', 0.32, vary='#567781', vary_scale=6, bump=0.05, bump_scale=60)
M['tkWaterCut'] = material('tkWaterCut', '#3d5961', 0.6)
M['tkLawn'] = grass('tkLawn', '#5f8c3d', '#699645', '#86994f', '#507a34')
M['tkGrass'] = grass('tkGrass', '#5b8239', '#658c40', '#83924b', '#4b7330')
M['tkShore'] = material('tkShore', '#7d7158', 0.95, vary='#86795e', vary_scale=40, bump=0.6, bump_scale=400)
M['tkPath'] = material('tkPath', '#c2b596', 0.9, vary='#b8ab8c', vary_scale=200, bump=0.4, bump_scale=1500)
M['tkCobbles'] = masonry('tkCobbles', '#8b857a', '#666059', scale=500, rough=0.85, vary='#7f796e')
M['tkSoil'] = material('tkSoil', '#5a4a3a', 0.95, vary='#4f4133', vary_scale=30, bump=0.8, bump_scale=400)
M['tkBed'] = material('tkBed', '#9a8a6c', 0.9, vary='#8f8063', vary_scale=10, bump=0.6, bump_scale=300)
M['tkBed2'] = material('tkBed2', '#7a6c5a', 0.9, vary='#716352', vary_scale=10, bump=0.6, bump_scale=300)
M['tkLeaf'] = material('tkLeaf', '#4f7a34', 0.85, vary='#5a843c', vary_scale=40, bump=0.6, bump_scale=300)
M['tkLeafLight'] = material('tkLeafLight', '#6a9442', 0.85, vary='#749c4a', vary_scale=40, bump=0.6, bump_scale=300)
M['tkWillow'] = material('tkWillow', '#8aa46a', 0.85, vary='#94ac73', vary_scale=40, bump=0.6, bump_scale=300)
M['tkReed'] = material('tkReed', '#8a8f4e', 0.9, vary='#949652', vary_scale=200, bump=0.8, bump_scale=900)
M['tkReedDry'] = material('tkReedDry', '#ab9f68', 0.9, vary='#b5a970', vary_scale=200, bump=0.8, bump_scale=900)
M['tkBark'] = material('tkBark', '#5a4c3e', 0.85)
M['tkHullWhite'] = material('tkHullWhite', '#e9e8e2', 0.4, coat=0.3)
M['tkHullBlue'] = material('tkHullBlue', '#3d5f86', 0.45, coat=0.3)
M['tkHullWood'] = material('tkHullWood', '#8a6a48', 0.6, vary='#94734f', vary_scale=80)
M['tkDeck'] = material('tkDeck', '#b89a72', 0.7)
M['tkSpar'] = material('tkSpar', '#c9ccd0', 0.4, metallic=0.5)
M['tkSail'] = material('tkSail', '#f1efe8', 0.8)


# ------------------------------------------------------------------ the ground: the island, the islet, the lakeshore and the lake
def nz2(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


def seg_d(x, y, pts):
    """Distance from (x, y) to a line through points."""
    d = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        d = min(d, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return d


def poly_d(x, y, pts):
    """Signed distance to a closed outline: negative inside it."""
    inside = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    d = seg_d(x, y, pts + pts[:1])
    return -d if inside else d


def shores(x, y):
    """Signed distances to the shores of the island, the islets and the lakeshore (negative on land)."""
    isle = poly_d(x, y, ISLE) + 2.5 * nz2(x, y, 0.06, 1.0) + 1.2 * nz2(x, y, 0.18, 2.0)
    islet = math.hypot(x - ISLET[0], y - ISLET[1]) - ISLET[2] - 1.5 * nz2(x, y, 0.2, 3.0)
    a = (math.degrees(math.atan2(y - PL.oy, x - PL.ox)) % 360.0 - 90.0) / 160.0      # the lakeshore: a crescent along the rim from the north round to the south-west
    w = 24.0 * math.sin(math.pi * min(1.0, max(0.0, a)))
    main = PL.reach + 1.0 - w * (1.0 + 0.2 * nz2(x, y, 0.05, 4.0)) - PL.r(x, y)
    wooded = math.hypot(x - WOODED[0], y - WOODED[1]) - WOODED[2] - 1.8 * nz2(x, y, 0.15, 5.0)
    return isle, islet, main, wooded


def shore_d(x, y):
    return min(shores(x, y))


def bank(d, top):
    """The ground's height `d` metres from the shore: a gentle bank up to `top`."""
    return top * (1.0 - sst(-6.0, 0.8, d))


def height(x, y):
    if MOAT[0] < y < MOAT[1] and x > -60.0:
        return 0.0
    isle, islet, main, wooded = shores(x, y)
    return max(bank(isle, ZP), bank(islet, ISLET_TOP), bank(main, ZP), bank(wooded, 1.8))


def world_h(x, y):
    return height(x / S + PL.ox, y / S + PL.oy) * S


def pick(z, nz, x, y):
    x, y, h = x / S + PL.ox, y / S + PL.oy, z / S
    if h < 0.03:
        return 0
    if nz < 0.5 and MOAT[0] - 1.5 < y < MOAT[1] + 1.5:
        return 7                                                        # the moat's fieldstone sides
    if h < 0.7:
        return 2                                                        # the muddy shore
    if any(seg_d(x, y, p) < 1.5 for p in PATHS):
        return 3
    if COURT[0] < x < COURT[2] and COURT[1] < y < COURT[3]:
        return 4
    return 1 if poly_d(x, y, BAILEY) < 0.0 else 8


def side(z, x, y):
    """The lake, cut flat and matte; soil over beds of sand and clay under the land."""
    top = world_h(x, y)
    if top < 0.03 * S and z > -2.0 * S:
        return 6
    if z > top - 0.8 * S:
        return 5
    return 10 if int((z / S + 1.0 * nz2(x / S, y / S, 0.05, 6.0)) // 1.6) % 2 else 9


land = ground_tile(world_h, [M['tkWater'], M['tkLawn'], M['tkShore'], M['tkPath'], M['tkCobbles'], M['tkSoil'], M['tkWaterCut'], M['tkField'],
                             M['tkGrass'], M['tkBed'], M['tkBed2']], pick, rings=340, segs=1000, side=side, side_rows=50)
BEFORE = set(bpy.data.objects)
K = Kit(PR)
LIMBS = {}


# ------------------------------------------------------------------ small parts
def pipe(bm, pts, r0, r1, sides=8):
    """A tapering round pipe along points in the model into a shared mesh, its radii in metres."""
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
        b = t.cross(a)
        r = (r0 + (r1 - r0) * i / (len(pts) - 1)) * S
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def limb(key, pts, r0, r1, sides=8):
    pipe(LIMBS.setdefault(key, bmesh.new()), pts, r0, r1, sides)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ring(x, y, r, n=24):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def extrude(role, a, b, prof):
    """A section `prof` of (metres in from the line, height) drawn along the line from a to b."""
    bm = K.bm(role)
    (ax, ay), (bx, by) = a, b
    ln = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / ln, (bx - ax) / ln
    va = [bm.verts.new(PR.p(ax + nx * o, ay + ny * o, z)) for o, z in prof]
    vb = [bm.verts.new(PR.p(bx + nx * o, by + ny * o, z)) for o, z in prof]
    for k in range(len(prof)):
        j = (k + 1) % len(prof)
        bm.faces.new((va[k], va[j], vb[j], vb[k]))
    bm.faces.new(va)
    bm.faces.new(list(reversed(vb)))


def wall(a, b, h, base=4.0, z0=-2.8):
    """A curtain wall, its outer face on the line from a to b: fieldstone up to `base`, red brick above,
    under its little tiled roof, arrow slits along its outer face."""
    extrude('field', a, b, [(-0.3, z0), (T + 0.2, z0), (T + 0.2, base), (-0.3, base)])
    extrude('brick', a, b, [(0.0, base - 0.1), (T, base - 0.1), (T, h), (0.0, h)])
    extrude('tile', a, b, [(-0.6, h - 0.1), (T + 0.6, h - 0.1), (T / 2, h + 2.2)])
    (ax, ay), (bx, by) = a, b
    ln = math.hypot(bx - ax, by - ay)
    n = int(ln / 6.0)
    for k in range(1, n):
        t = k / n
        K.opening('shade', ax + (bx - ax) * t, ay + (by - ay) * t, base + 2.6, 0.45, 1.8, (by - ay) / ln, -(bx - ax) / ln, 'rect', 0.3)


def spire(name, x, y, z, r, rise):
    """A conical tile roof flaring out at its eaves, an iron finial on its point."""
    prof = [(0.9 * r, -0.4)] + [((1.16 - 0.2 * sst(0.0, 0.16, i / 12)) * r * (1.0 - i / 12), rise * i / 12) for i in range(13)]
    lathe(name, M['tkTile'], [(a * S, b * S) for a, b in prof], PR.p(x, y, z), segs=32, smooth=True)
    pipe(K.bm('iron'), [PR.p(x, y, z + rise - 0.6), PR.p(x, y, z + rise + 2.4)], 0.13, 0.05, 6)
    K.blob('iron', x, y, z + rise + 1.0, 0.3)


def tower(x, y, r, h, z0=-2.8):
    """A round tower of the bailey: fieldstone below, brick above, a corbelled band, slits, its tiled cone."""
    K.solid('field', ring(x, y, r + 0.3), z0, 5.0)
    K.solid('brick', ring(x, y, r), 4.9, h)
    K.band('brick', ring(x, y, r), h - 1.8, h - 1.0, 0.35)
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        for z in (7.0, 11.5):
            if z < h - 3.0:
                K.opening('shade', x + r * math.cos(a), y + r * math.sin(a), z, 0.5, 1.8, math.cos(a), math.sin(a), 'rect', 0.3)
    spire(f'spire{x:+.0f}{y:+.0f}', x, y, h, r + 0.4, 2.5 * r)


def roof(x0, y0, x1, y1, ridge, z, rise):
    """A steep gabled roof over a block, its brick gables under it, its ridge along `ridge`."""
    if ridge == 'y':
        m = (x0 + x1) / 2
        K.prism_y('brick', y0, y1, [(x0, z), (m, z + rise - 0.5), (x1, z)])
        K.prism_y('tile', y0 - 0.6, y1 + 0.6, [(x0 - 0.7, z - 0.4), (m, z + rise), (x1 + 0.7, z - 0.4), (x1 + 0.7, z + 0.1), (m, z + rise + 0.5), (x0 - 0.7, z + 0.1)])
    else:
        m = (y0 + y1) / 2
        K.prism_x('brick', x0, x1, [(y0, z), (m, z + rise - 0.5), (y1, z)])
        K.prism_x('tile', x0 - 0.6, x1 + 0.6, [(y0 - 0.7, z - 0.4), (m, z + rise), (y1 + 0.7, z - 0.4), (y1 + 0.7, z + 0.1), (m, z + rise + 0.5), (y0 - 0.7, z + 0.1)])


def niches(xc, y, z, half, top):
    """White blind niches climbing a south gable, tallest in the middle."""
    for k in range(5):
        u = -half + (k + 0.5) * 2 * half / 5
        zt = z + (top - z) * (1.0 - abs(u) / half) - 1.4
        K.relief('plaster', xc, y, 0, -1, -0.1, 0.06, [(u - 0.5, z + 0.8), (u + 0.5, z + 0.8), (u + 0.5, zt - 0.6), (u, zt), (u - 0.5, zt - 0.6)])


def windows(x, y, nx, ny, us, zs, w=1.3, h=2.4):
    """Pointed Gothic windows along a face: at offsets `us` along it, at heights `zs`."""
    for u in us:
        for z in zs:
            K.window(x - ny * u, y + nx * u, z, w, h, nx, ny, 'pointed', frame='brickDark', glass='glass', sill=False, bars=False, depth=0.35)


def gallery(x0, y0, x1, y1, nx, ny):
    """Two storeys of timber galleries along a courtyard wall from (x0, y0) to (x1, y1), standing out into
    the court along (nx, ny), under a lean-to roof."""
    dep = 2.2
    ln = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / ln, (y1 - y0) / ln

    def piece(u0, u1, o0, o1, za, zb):
        xs = [x0 + tx * u + nx * o for u in (u0, u1) for o in (o0, o1)]
        ys = [y0 + ty * u + ny * o for u in (u0, u1) for o in (o0, o1)]
        K.box('timber', min(xs), min(ys), max(xs), max(ys), za, zb)

    for z in (4.4, 8.8):
        piece(0.0, ln, 0.0, dep, z, z + 0.3)
        piece(0.0, ln, dep - 0.12, dep, z + 0.95, z + 1.1)
    n = int(ln / 2.2)
    for k in range(n + 1):
        u = 0.4 + (ln - 0.8) * k / n
        piece(u - 0.13, u + 0.13, dep - 0.26, dep, 0.0, 12.6)
    if tx == 0.0:
        K.prism_y('tile', min(y0, y1), max(y0, y1), [(x0, 13.6), (x0 + nx * (dep + 0.4), 12.3), (x0 + nx * (dep + 0.4), 12.7), (x0, 14.0)])
    else:
        K.prism_x('tile', min(x0, x1), max(x0, x1), [(y0, 13.6), (y0 + ny * (dep + 0.4), 12.3), (y0 + ny * (dep + 0.4), 12.7), (y0, 14.0)])


# ------------------------------------------------------------------ the outer bailey: its walls, towers, gate tower, ranges and well
for a, b in zip(BAILEY, BAILEY[1:] + BAILEY[:1]):
    wall(a, b, 11.0)
tower(-40.0, -60.0, 6.5, 17.0)
tower(44.0, -60.0, 7.0, 18.0)
tower(44.0, 16.0, 6.0, 16.0)
tower(-34.0, 16.0, 4.5, 13.0)

GT = (-42.5, -25.5, -31.5, -14.5)                                       # the gate tower astride the west wall
K.box('field', GT[0] - 0.3, GT[1] - 0.3, GT[2] + 0.3, GT[3] + 0.3, -2.8, 5.0)
K.box('brick', *GT, 4.9, 20.0)
K.band('brick', rect(*GT), 18.2, 19.0, 0.35)
K.hip('tile', GT[0] - 0.6, GT[1] - 0.6, GT[2] + 0.6, GT[3] + 0.6, 20.0, 9.0, over=0.0)
for x, nx in ((GT[0], -1), (GT[2], 1)):
    K.opening('shade', x, -20.0, 0.0, 3.6, 5.6, nx, 0, 'pointed', 0.6)
windows(GT[0], -20.0, -1, 0, (-2.6, 2.6), (10.5, 14.5), 1.1, 2.2)
windows(-37.0, GT[1], 0, -1, (-2.6, 2.6), (10.5, 14.5), 1.1, 2.2)
K.relief('plaster', GT[0], -20.0, -1, 0, -0.1, 0.06, [(-1.0, 6.6), (1.0, 6.6), (1.0, 8.4), (0.0, 9.4), (-1.0, 8.4)])

K.box('field', -0.3, 12.1, 8.3, 17.3, -2.8, 5.0)                       # the gatehouse to the palace, over the north wall
K.box('brick', 0.0, 12.4, 8.0, 17.0, 4.9, 15.0)
K.hip('tile', -0.6, 11.8, 8.6, 17.6, 15.0, 6.0, over=0.0)
for y, ny in ((17.0, 1), (12.4, -1)):
    K.opening('shade', 4.0, y, 0.0, 3.2, 5.0, 0, ny, 'pointed', 0.6)
windows(4.0, 12.4, 0, -1, (-2.0, 2.0), (9.0,), 1.1, 2.2)

K.box('field', -33.0, -57.4, 37.0, -49.0, -0.3, 1.2)                   # the range along the south wall
K.box('brick', -33.0, -57.4, 37.0, -49.0, 1.1, 7.8)
K.prism_x('tile', -33.5, 37.5, [(-57.6, 11.6), (-48.4, 7.4), (-48.4, 7.9), (-57.6, 12.1)])
windows(2.0, -49.0, 0, 1, [-30.0 + 4.4 * k - 2.0 for k in range(15)], (1.4, 4.7), 1.2, 2.0)
K.box('field', 33.0, -53.0, 41.4, 9.0, -0.3, 1.2)                      # and the range along the east wall
K.box('brick', 33.0, -53.0, 41.4, 9.0, 1.1, 7.8)
K.prism_y('tile', -53.5, 9.5, [(41.6, 11.6), (32.4, 7.4), (32.4, 7.9), (41.6, 12.1)])
windows(33.0, -22.0, -1, 0, [-26.0 + 4.4 * k for k in range(13)], (4.7,), 1.2, 2.0)
for y in (-46.0, -28.4, -10.8, 6.8):
    K.opening('door', 33.0, y, 0.0, 1.6, 2.8, -1, 0, 'pointed', 0.3)
for y in (-41.6, -24.0, -6.4):
    K.window(33.0, y, 1.4, 1.2, 2.0, -1, 0, 'pointed', frame='brickDark', glass='glass', sill=False, bars=False, depth=0.35)

K.solid('field', ring(*WELL, 1.6, 16), -0.3, 1.0)                       # the well in the bailey's court, under its little roof
K.solid('shade', ring(*WELL, 1.1, 16), 0.6, 1.02)
for dx in (-1.3, 1.3):
    K.box('timber', WELL[0] + dx - 0.12, WELL[1] - 0.12, WELL[0] + dx + 0.12, WELL[1] + 0.12, 0.9, 3.4)
K.prism_x('tile', WELL[0] - 1.8, WELL[0] + 1.8, [(WELL[1] - 1.5, 3.1), (WELL[1], 4.3), (WELL[1] + 1.5, 3.1)])

# ------------------------------------------------------------------ the Ducal Palace on its islet: its wings, the keep, the courtyard's galleries
PZ = 14.0                                                               # the wings' eaves
for x0, y0, x1, y1, ridge, rise in ((-18.0, 30.0, -6.0, 70.0, 'y', 11.0), (14.0, 30.0, 26.0, 70.0, 'y', 11.0),
                                    (-6.0, 58.0, 14.0, 70.0, 'x', 11.0), (-6.0, 30.0, 14.0, 40.0, 'x', 9.0)):
    K.box('field', x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, -2.8, 2.6)
    K.box('brick', x0, y0, x1, y1, 2.5, PZ)
    K.band('brick', rect(x0, y0, x1, y1), PZ - 1.0, PZ - 0.4, 0.3)
    roof(x0, y0, x1, y1, ridge, PZ, rise)
for xc in (-12.0, 20.0):
    niches(xc, 30.0, PZ, 6.0, PZ + 11.0)
    windows(xc, 30.0, 0, -1, (-3.5, 0.0, 3.5), (3.6, 7.6, 11.0))
windows(-18.0, 50.0, -1, 0, [-15.3 + 3.4 * k for k in range(10)], (3.6, 7.6, 11.0))
windows(-4.0, 30.0, 0, -1, (0.0,), (3.6, 7.6, 11.0))
windows(12.0, 30.0, 0, -1, (0.0,), (3.6, 7.6, 11.0))

KP = (-2.0, 28.4, 10.0, 43.0)                                           # the keep over the palace's gateway
K.box('field', KP[0] - 0.3, KP[1] - 0.3, KP[2] + 0.3, KP[3] + 0.3, -2.8, 2.6)
K.box('brick', *KP, 2.5, 30.0)
K.band('brick', rect(*KP), 28.6, 29.4, 0.35)
roof(*KP, 'y', 30.0, 11.0)
niches(4.0, KP[1], 30.0, 6.0, 41.0)
K.opening('shade', 4.0, KP[1], 0.0, 3.0, 5.0, 0, -1, 'pointed', 0.6)
windows(4.0, KP[1], 0, -1, (-2.5, 2.5), (9.0, 14.0, 19.0, 24.0), 1.2, 2.6)
windows(KP[0], 41.5, -1, 0, (0.0,), (9.0, 14.0, 19.0, 24.0), 1.2, 2.6)
windows(KP[0], 34.0, -1, 0, (-2.5, 2.5), (21.5, 25.5), 1.2, 2.6)
gallery(COURT[0], COURT[1], COURT[0], COURT[3], 1, 0)
gallery(COURT[2], COURT[1], COURT[2], COURT[3], -1, 0)
gallery(COURT[0], COURT[3], COURT[2], COURT[3], 0, -1)
gallery(KP[2], COURT[1], COURT[2], COURT[1], 0, 1)

zd = -0.35                                                              # the drawbridge from the gatehouse over the moat to the keep
K.box('timber', 2.2, 15.6, 5.8, 28.8, zd - 0.35, zd)
for y in (19.8, 24.4):
    for x in (2.5, 5.5):
        K.box('timber', x - 0.2, y - 0.2, x + 0.2, y + 0.2, -ZP - 0.3, zd - 0.3)
for x in (2.35, 5.65):
    K.parapet([(x, MOAT[0]), (x, MOAT[1])], zd, h=1.0, spacing=1.6, role='timber')

# ------------------------------------------------------------------ the footbridges over the lake, on their piles
zb = DECK - ZP
for xa, xb in BRIDGES:
    K.box('timber', xa, -13.6, xb, -10.4, zb - 0.35, zb)
    for y in (-13.5, -10.5):
        K.box('timber', min(xa, xb), y - 0.09, max(xa, xb), y + 0.09, zb + 0.95, zb + 1.1)
        n = int(abs(xb - xa) / 3.2)
        for k in range(n + 1):
            x = xa + (xb - xa) * k / n
            K.box('timber', x - 0.17, y - 0.17, x + 0.17, y + 0.17, -ZP - 0.4, zb + 1.15)

# ------------------------------------------------------------------ the boats: yachts under sail and rowing boats
SAILS = bmesh.new()


class Frame:
    """A boat's own frame: (back from its bow, across to its left, up) in metres, to points in the model,
    its bow at (x, y) on the plan, heading the plan angle `heading`, its keel's line at z0."""

    def __init__(self, x, y, heading, z0):
        self.x, self.y, self.z0, self.heading = x, y, z0, heading
        self.fx, self.fy = math.cos(heading), math.sin(heading)

    def xy(self, s, a):
        return self.x - self.fx * s - self.fy * a, self.y - self.fy * s + self.fx * a

    def p(self, s, a, z):
        return PL.p(*self.xy(s, a), self.z0 + z)

    def limb(self, key, pts, r0, r1, sides=8):
        limb(key, [self.p(*q) for q in pts], r0, r1, sides)


def hull(name, F, L, B, D, paint, open_=False):
    """A boat's hull in the frame F: a transom stern, a full middle and a sharp bow sheering up; open,
    with its gunwales and the boards inside, or decked over."""
    rings = []
    for i in range(15):
        t = i / 14                                                      # 0 at the stern, 1 at the bow
        b = max(0.03, 0.5 * B * (0.8 + 0.2 * sst(0.0, 0.4, t)) * math.sqrt(max(0.0, 1.0 - (max(0.0, t - 0.5) / 0.5) ** 2)))
        sh = D * (1.0 + 0.35 * t ** 3)
        kz = -0.4 * D * (1.0 - 0.6 * t)
        ring_ = [(-b, sh), (-0.96 * b, 0.45 * sh), (-0.6 * b, 0.25 * kz), (0.0, kz), (0.6 * b, 0.25 * kz), (0.96 * b, 0.45 * sh), (b, sh)]
        if open_:
            ring_ += [(0.85 * b, sh), (0.55 * b, 0.35 * sh), (-0.55 * b, 0.35 * sh), (-0.85 * b, sh)]
        rings.append([F.p(L * (1 - t), a, z) for a, z in ring_])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a_, b_ in zip(vs, vs[1:]):
        for j in range(n):
            f = bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
            f.material_index = 0 if j < 6 else 1
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    multi(name, bm, [M[paint], M['tkDeck']], smooth=True)


def sail(F, pts):
    SAILS.faces.new([SAILS.verts.new(F.p(*q)) for q in pts])


def sheer_band(F, L, B, D, key, drop):
    """A painted band along both sides under the gunwale."""
    for sd in (-1, 1):
        F.limb(key, [(L * (1 - i / 14), sd * (0.5 * B * (0.8 + 0.2 * sst(0.0, 0.4, i / 14)) * math.sqrt(max(0.0, 1.0 - (max(0.0, i / 14 - 0.5) / 0.5) ** 2)) + 0.04),
                      D * (1.0 + 0.35 * (i / 14) ** 3) - drop) for i in range(15)], 0.1, 0.1, 6)


for k, (x, y, hd) in enumerate(((-6.0, -80.0, 0.25), (64.0, -52.0, 2.0), (80.0, -2.0, 1.45))):
    F = Frame(x, y, hd, -0.45)
    hull(f'tkYacht{k}', F, 9.0, 3.0, 1.1, 'tkHullWhite')
    sheer_band(F, 9.0, 3.0, 1.1, 'tkHullBlue', 0.3)
    F.limb('tkSpar', [(3.6, 0.0, 1.0), (3.6, 0.0, 13.5)], 0.12, 0.07, 6)                       # the mast
    b = 0.35 if k % 2 else -0.35                                                                # the boom swung out to one side
    F.limb('tkSpar', [(3.7, 0.0, 2.1), (3.7 + 4.6 * math.cos(b), 4.6 * math.sin(b), 2.1)], 0.08, 0.08, 6)
    sail(F, [(3.75, 0.0, 2.2), (3.75, 0.0, 13.0), (3.7 + 4.5 * math.cos(b), 4.5 * math.sin(b), 2.2)])          # the mainsail
    sail(F, [(0.3, 0.0, 1.5), (3.4, 0.0, 12.0), (3.0, math.copysign(1.4, b), 1.7)])                          # the jib
for k, (x, y, hd) in enumerate(((22.0, -80.0, 2.6), (-26.0, -79.0, 0.9), (-58.0, -40.0, 1.9), (74.0, 22.0, 4.0))):
    F = Frame(x, y, hd, -0.25)
    hull(f'tkRowing{k}', F, 4.2, 1.5, 0.6, ('tkHullWhite', 'tkHullBlue', 'tkHullWood')[k % 3], open_=True)
    F.limb('tkDeck', [(1.9, -0.6, 0.38), (1.9, 0.6, 0.38)], 0.12, 0.12, 4)                     # the thwart
    for sd in (-1, 1):                                                                          # the oars, shipped out
        F.limb('tkHullWood', [(2.1, sd * 0.7, 0.6), (1.5, sd * 2.7, -0.05)], 0.05, 0.05, 5)
finish('tkSails', SAILS, M['tkSail'])


# ------------------------------------------------------------------ the trees: groups of oaks, limes and willows, behind the castle and to its sides
def tree_ok(x, y, cr):
    """Whether a tree may stand at (x, y) with a crown cr metres round: on the lakeshore clear of the
    bridge's landing, or on the island behind the castle or to its east, clear of the walls and the moat."""
    if PL.r(x, y) > PL.reach - cr - 2.0:
        return False
    isle, islet, main, wooded = shores(x, y)
    if main < -3.0:
        return abs(y + 12.0) > cr + 6.0
    if wooded < -2.0:
        return True
    if isle > -3.0 or MOAT[0] - cr < y < MOAT[1] + cr or poly_d(x, y, BAILEY) < cr + 4.0:
        return False
    if -22.0 - cr < x < 30.0 + cr and 26.0 < y < 74.0 + cr:
        return False
    return y > 10.0 or x > 50.0


CROWNS = {'tkLeaf': [], 'tkLeafLight': [], 'tkWillow': []}


def plant(tx, ty, cr, key):
    """A tree: a smooth crown of two blobs on its trunk."""
    g = height(tx, ty)
    top = g + 1.3 * cr + 1.8
    squat = 0.72 if key == 'tkWillow' else 0.85
    a = rng.uniform(0.0, 2 * math.pi)
    CROWNS[key].append((PL.p(tx, ty, top), cr * S, squat))
    CROWNS[key].append((PL.p(tx + 0.45 * cr * math.cos(a), ty + 0.45 * cr * math.sin(a), top + 0.3 * cr), 0.7 * cr * S, squat))
    limb('tkBark', [PL.p(tx, ty, g - 0.3), PL.p(tx, ty, top)], 0.12 * cr + 0.15, 0.07 * cr + 0.08, 6)


GROUPS = []
for _ in range(5000):
    if len(GROUPS) == 22:
        break
    cx, cy, ra = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy, rng.uniform(5.0, 9.0)
    if tree_ok(cx, cy, 3.0) and all(math.hypot(cx - a, cy - b) > ra + rb + 3.0 for a, b, rb in GROUPS):
        GROUPS.append((cx, cy, ra))
pts = []
for cx, cy, ra in GROUPS:
    for _ in range(int(ra * ra * 1.2)):
        a, dd = rng.uniform(0.0, 2 * math.pi), ra * math.sqrt(rng.random())
        tx, ty, cr = cx + dd * math.cos(a), cy + dd * math.sin(a), rng.uniform(2.8, 4.2)
        if tree_ok(tx, ty, cr) and all(math.hypot(tx - px, ty - py) > 0.62 * (cr + pr) for px, py, pr in pts):
            pts.append((tx, ty, cr))
            plant(tx, ty, cr, 'tkWillow' if shore_d(tx, ty) > -9.0 and rng.random() < 0.6 else rng.choice(('tkLeaf', 'tkLeaf', 'tkLeafLight')))
for tx, ty in ((-22.0, 6.0), (-12.0, 9.0)):                             # two limes in the bailey's court
    plant(tx, ty, 3.4, 'tkLeafLight')
for key, blobs in CROWNS.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)

# ------------------------------------------------------------------ reed beds along the shores
REEDS = {'tkReed': [], 'tkReedDry': []}


def reedy(x, y):
    """Whether reeds may grow at (x, y): in the shallows by a shore, clear of the bridges, the moat and the rim."""
    if PL.r(x, y) > PL.reach - 6.0 or (x < -40.0 and abs(y + 12.0) < 3.5) or (x > -58.0 and MOAT[0] - 4.0 < y < MOAT[1] + 4.0):
        return False
    return -0.6 < shore_d(x, y) < 3.8


beds = 0
for _ in range(9000):                                                   # in beds: clumps of reeds along stretches of shore
    if beds == 55:
        break
    cx, cy = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    if not reedy(cx, cy) or nz2(cx, cy, 0.045, 7.0) < -0.05:
        continue
    beds += 1
    dry = 0.8 if rng.random() < 0.35 else 0.2                          # how many of the bed's reeds are last year's, dry
    for _ in range(16):
        a, dd = rng.uniform(0.0, 2 * math.pi), 2.6 * math.sqrt(rng.random())
        x, y = cx + dd * math.cos(a), cy + dd * math.sin(a)
        if reedy(x, y):
            REEDS['tkReedDry' if rng.random() < dry else 'tkReed'].append((PL.p(x, y, rng.uniform(0.6, 1.1)), rng.uniform(0.45, 0.7) * S, rng.uniform(2.2, 3.0)))
for key, blobs in REEDS.items():
    blob_cloud(key + 'Beds', M[key], blobs, subdivisions=1)

# ------------------------------------------------------------------ visitors on the bridges, in the bailey, in the palace's courtyard
spots = [(rng.uniform(-57.0, -47.0), rng.uniform(-12.6, -11.4), zb) for _ in range(3)]
spots += [(rng.uniform(-79.0, -68.0), rng.uniform(-12.6, -11.4), zb) for _ in range(3)]
spots += [(rng.uniform(-50.0, -44.0), rng.uniform(-18.0, -12.0)) for _ in range(3)]
spots += [(rng.uniform(-28.0, 28.0), rng.uniform(-45.0, 8.0)) for _ in range(20)]
spots += [(rng.uniform(-2.0, 10.0), rng.uniform(44.0, 54.0)) for _ in range(5)]
spots += [(4.0, rng.uniform(18.0, 27.0), zd) for _ in range(2)]
spots = [s for s in spots if all(math.hypot(s[0] - a, s[1] - b) > 2.2 for a, b in (WELL, (-22.0, 6.0), (-12.0, 9.0)))]
K.people(spots, PR.people_scale(exaggerate=1.5), seed=1409)

K.build({'brick': M['tkBrick'], 'brickDark': M['tkBrickDark'], 'field': M['tkField'], 'tile': M['tkTile'], 'plaster': M['tkPlaster'],
         'timber': M['tkTimber'], 'shade': M['tkShade'], 'door': M['tkDoor'], 'iron': M['tkIron'], 'glass': M['glass']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)

# laid out with north up: turned so the castle is seen from the south-west, the bridges coming in on the left
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('trakai')
