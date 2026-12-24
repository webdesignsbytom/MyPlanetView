# The Red Fort in the high-quality look (hq.py, parts.py), laid out in metres with the Lahori Gate to the
# front: Shah Jahan's fort in Delhi, its whole circuit drawn small enough to close inside the tile. The
# walls are red sandstone in courses, each block its own shade, battered, battlemented with pointed
# merlons, broken by round bastions each with its chhatri; the dry moat round them with its grassy
# banks. The Lahori Gate: its tall recessed arch with the doorway at its heart, panelled arches either
# side in two storeys, the jharokha balcony under its curved marble roof over the arch, the gallery of
# little arches, the eave, the row of seven small white-domed chhatris along the top, the two octagonal
# towers each crowned with an open pavilion and its white dome, the Indian flag on its pole over the
# gate; in front, the barbican's walls with its own gate in the side and the bridge to it over the moat.
# Behind the walls, on the axis through the gate, the Naubat Khana, then the Diwan-i-Aam, the hall of
# public audience with its arcade of pointed arches, its corner chhatris, before its garden court; along
# the back wall the white marble palaces, the Hammam, the Diwan-i-Khas with gilded domes on its corner
# chhatris, the Khas Mahal with the Musamman Burj's gilded dome behind, the Rang Mahal with its basin,
# the Mumtaz Mahal, the Nahr-i-Bihisht's channel running before them; the Moti Masjid's three white
# domes in its walled court; the Hayat Bakhsh Bagh, a charbagh of four lawns between its channels, the
# Zafar Mahal in its tank, the Sawan and Bhadon pavilions at its ends; lawns and trees. Outside, lawns,
# paths and flowerbeds under rows of neem trees, crowds of visitors. The fort is drawn about a third of
# its size, its walls and buildings closer together; the people half as large again as life.
# Run: blender -b --factory-startup -P red-fort.py -- red-fort-1024.png 1024 red-fort.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(45957)
OX, OY = 0.0, 22.0                                             # the tile's middle on the plan, so the fort sits forward
PL = Plan(0.0105, origin=(OX, OY))
S = PL.S
REACH = PL.reach
K = Kit(PL)
FORT = [(-106.0, -25.0), (106.0, -25.0), (122.0, 55.0), (85.0, 112.0), (-85.0, 112.0), (-122.0, 55.0)]   # the walls' outer face, anticlockwise
BARB = [(-26.0, -60.0), (26.0, -60.0), (26.0, -31.0), (-26.0, -31.0)]                                    # the barbican before the gate
MOAT_Z = -4.5

MATS_K = {
    'red': cavity(ashlar('rfRed', '#b3583e', '#a24e37', '#a6503a', 1.4, 0.6, S), 0.008, 0.55),
    'recess': cavity(material('rfRecess', '#95472f', 0.85, vary='#8b432d', vary_scale=40), 0.008, 0.6),
    'shade': material('rfShade', '#3a2822', 0.9, emission=('#4a342b', 0.25)), 'door': material('rfDoor', '#4b3527', 0.75, emission=('#4b3527', 0.15)),
    'marble': cavity(material('rfMarble', '#f1ede5', 0.35, vary='#e7e1d5', vary_scale=40, bump=0.05, bump_scale=300), 0.008, 0.6),
    'gold': material('rfGold', '#d4a84a', 0.3, metallic=0.9),
    'water': material('rfWater', '#4f8790', 0.08, vary='#5b939b', vary_scale=30, coat=0.6),
    'trunk': material('rfTrunk', '#5a4a3b', 0.9),
    'saffron': material('rfSaffron', '#f2973a', 0.6), 'flagWhite': material('rfFlagWhite', '#f4f2ec', 0.6),
    'flagGreen': material('rfFlagGreen', '#21883a', 0.6), 'navy': material('rfChakra', '#23306e', 0.6),
    'iron': material('rfIron', '#3a3c40', 0.5, metallic=0.5),
    'buff': cavity(material('rfBarracks', '#d8c7a2', 0.85, vary='#cdbb95', vary_scale=40), 0.008, 0.6),
}


for mat_ in (MATS_K['red'], MATS_K['marble']):                       # light bounced into the bastions' tops and the deep reveals: no black holes
    bsdf_ = mat_.node_tree.nodes['Principled BSDF']
    mat_.node_tree.links.new(bsdf_.inputs['Base Color'].links[0].from_socket, bsdf_.inputs['Emission Color'])
    bsdf_.inputs['Emission Strength'].default_value = 0.12


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def poly_sd(px, py, poly):
    """Signed distance (metres) from points to a polygon, negative inside."""
    d = np.full(np.shape(px), 1e9)
    inside = np.zeros(np.shape(px), bool)
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.minimum(d, np.hypot(px - ax - t * dx, py - ay - t * dy))
        if dy:
            inside ^= ((ay > py) != (by > py)) & (px < ax + (py - ay) * dx / dy)
    return np.where(inside, -d, d)


def line_dist(px, py, pts):
    d = np.full(np.shape(px), 1e9)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.minimum(d, np.hypot(px - ax - t * dx, py - ay - t * dy))
    return d


def box_mask(x0, y0, x1, y1):
    return (GX > x0) & (GX < x1) & (GY > y0) & (GY < y1)


# ------------------------------------------------------------------ the ground: lawns, paths, the moat, the gardens' channels
STEP = 0.5
AXIS = np.arange(-REACH - 1.0, REACH + 1.0 + STEP / 2, STEP)
AXX, AXY = AXIS + OX, AXIS + OY
GX, GY = np.meshgrid(AXX, AXY)
D = np.minimum(poly_sd(GX, GY, FORT), poly_sd(GX, GY, BARB))
H = np.where(D > 0.3, MOAT_Z + (0.0 - MOAT_Z) * sstep(10.5, 14.0, D), 0.0)
APPROACH = [(40.0, -46.0), (52.0, -58.0), (66.0, -84.0), (80.0, -118.0), (90.0, -160.0)]
CBX, CBY = -84.0, 42.0                                         # the Hayat Bakhsh Bagh
CHANNELS = [box_mask(CBX - 1.1, CBY - 20.0, CBX + 1.1, CBY + 20.0), box_mask(CBX - 20.0, CBY - 1.1, CBX + 20.0, CBY + 1.1), box_mask(CBX - 8.0, CBY - 8.0, CBX + 8.0, CBY + 8.0),
            box_mask(-62.0, 80.6, 86.0, 82.0), np.hypot(GX - 42.0, GY - 70.0) < 3.6]
WET = np.zeros(GX.shape, bool)
for m in CHANNELS:
    WET |= m
H = np.where(WET, -0.7, H)
# 0 lawn, 1 sandstone paving, 2 gravel, 3 the moat's grass, 4 the garden's lawns, 5 flowerbeds, 6 marble paving
ZONE = np.zeros(GX.shape, np.int8)
ZONE[(D > 0.3) & (D < 14.2)] = 3
ZONE[(D >= 14.8) & (D < 19.5)] = 2
ZONE[(D > 19.5) & (np.abs(GX) < 4.0)] = 1
ZONE[(D > 19.5) & (np.abs(GX) > 5.0) & (np.abs(GX) < 8.0) & (GY < -84.0)] = 5
ZONE[(D > 19.5) & (np.abs(GY + 112.0 + 0.12 * GX) < 2.0)] = 2
ZONE[(D > 13.0) & (line_dist(GX, GY, APPROACH) < 4.0)] = 1
ZONE[(D < 0.0) & (np.abs(GX) < 4.5) & (GY < 42.0)] = 1
ZONE[(D < 0.0) & box_mask(-40.0, 26.0, 40.0, 42.0) & ~box_mask(-36.0, 29.0, -5.0, 39.0) & ~box_mask(5.0, 29.0, 36.0, 39.0)] = 1
ZONE[(D < 0.0) & box_mask(-66.0, 76.0, 90.0, 86.0)] = 6
ZONE[(D < 0.0) & box_mask(CBX - 22.0, CBY - 22.0, CBX + 22.0, CBY + 22.0)] = 4
ZONE[(D < 0.0) & box_mask(CBX - 22.0, CBY - 22.0, CBX + 22.0, CBY + 22.0) & ((np.abs(GX - CBX) < 3.4) | (np.abs(GY - CBY) < 3.4) | ~box_mask(CBX - 19.0, CBY - 19.0, CBX + 19.0, CBY + 19.0))] = 1
ZONE[(D < 0.0) & box_mask(-92.0, 68.0, -70.0, 88.0)] = 6
ZONE[(D < 0.0) & box_mask(56.0, 3.0, 100.0, 47.0) & ((np.abs(GX - 78.0) < 2.0) | (np.abs(GY - 25.0) < 2.0))] = 2
ZONE[(D < 0.0) & box_mask(-3.0, 58.0, 3.0, 76.0)] = 1
ZONE[(D < 0.0) & box_mask(-36.0, -12.0, -8.0, 6.0) & (np.abs(GY + 3.0) < 1.8)] = 2


def at(X, Y):
    return (min(len(AXIS) - 1, max(0, int(round((Y - AXY[0]) / STEP)))), min(len(AXIS) - 1, max(0, int(round((X - AXX[0]) / STEP)))))


def ground(X, Y):
    fx = min(max((X - AXX[0]) / STEP, 0.0), len(AXIS) - 1.001)
    fy = min(max((Y - AXY[0]) / STEP, 0.0), len(AXIS) - 1.001)
    i, j = int(fx), int(fy)
    a, b = fx - i, fy - j
    return float(H[j, i] * (1 - a) * (1 - b) + H[j, i + 1] * a * (1 - b) + H[j + 1, i] * (1 - a) * b + H[j + 1, i + 1] * a * b)


GROUND_MATS = [material('rfLawn', '#6f9d45', 0.9, vary='#7aa84e', vary_scale=40, bump=0.25, bump_scale=700),
               ashlar('rfPaving', '#d6c09c', '#b29c79', '#cdb692', 1.0, 0.6, S),
               material('rfGravel', '#cdb58f', 0.95, vary='#c2a983', vary_scale=120, bump=0.3, bump_scale=900),
               material('rfMoat', '#76a14a', 0.9, vary='#6a9442', vary_scale=40, bump=0.25, bump_scale=700),
               material('rfGarden', '#5e8f3d', 0.9, vary='#6a9b45', vary_scale=60, bump=0.3, bump_scale=900),
               material('rfMarigolds', '#dca43a', 0.8, vary='#d08a32', vary_scale=200, bump=0.5, bump_scale=1500),
               ashlar('rfMarblePaving', '#e6dfd2', '#c9c0b0', '#ddd5c6', 1.0, 1.0, S)]


def pick(z, nz, x, y):
    return int(ZONE[at(x / S + OX, y / S + OY)])


land = ground_tile(lambda x, y: ground(x / S + OX, y / S + OY) * S, GROUND_MATS, pick, rings=440, segs=1400)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ helpers: domes, chhatris, octagons, wall sections
DOMES = {}


def revolve(bm, x, y, z, prof, segs):
    rings = []
    for r, zz in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(PL.p(x, y, z + zz))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + zz)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(segs):
                bm.faces.new((a[0], b[(k + 1) % segs], b[k]))
        elif len(b) == 1:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[0]))
        else:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))


def dome(role, x, y, z, R, finial='gold'):
    """A Mughal dome swelling from its neck to a lotus-bud point, on its band, with its kalash finial."""
    revolve(DOMES.setdefault(role, bmesh.new()), x, y, z, [(0.0, 0.0), (0.84 * R, 0.0), (0.97 * R, 0.16 * R), (1.02 * R, 0.4 * R), (0.95 * R, 0.68 * R),
                                                          (0.75 * R, 0.96 * R), (0.47 * R, 1.2 * R), (0.2 * R, 1.4 * R), (0.06 * R, 1.53 * R), (0.0, 1.57 * R)], 24)
    K.box('red' if role == 'red' else 'marble', x - 0.9 * R, y - 0.9 * R, x + 0.9 * R, y + 0.9 * R, z - 0.25, z + 0.02)
    K.blob(finial, x, y, z + 1.6 * R + 0.25, max(0.22, 0.12 * R), 1.3)
    K.blob(finial, x, y, z + 1.6 * R + 0.75, max(0.16, 0.08 * R), 1.1)
    K.box(finial, x - 0.06, y - 0.06, x + 0.06, y + 0.06, z + 1.5 * R, z + 1.6 * R + 1.5)


def octagon(x, y, r, rot=math.pi / 8):
    return [(x + r * math.cos(rot + 2 * math.pi * k / 8), y + r * math.sin(rot + 2 * math.pi * k / 8)) for k in range(8)]


def chhatri(x, y, z, r, h, dome_role='marble', post_role='red', finial='gold'):
    """An open domed pavilion: its octagonal plinth, eight posts, the chajja eave sloping out, the dome."""
    K.solid(post_role, octagon(x, y, r * 1.05), z - 0.35, z)
    for k in range(8):
        a = math.pi / 8 + 2 * math.pi * k / 8
        px, py = x + 0.82 * r * math.cos(a), y + 0.82 * r * math.sin(a)
        K.box(post_role, px - 0.13 * r, py - 0.13 * r, px + 0.13 * r, py + 0.13 * r, z, z + h)
    bm = K.bm(post_role)
    lo = [bm.verts.new(PL.p(px, py, z + h - 0.05)) for px, py in octagon(x, y, r * 1.38)]
    hi = [bm.verts.new(PL.p(px, py, z + h + 0.35)) for px, py in octagon(x, y, r * 0.95)]
    add_prism(bm, lo, hi)
    K.solid(post_role, octagon(x, y, r * 0.9), z + h + 0.3, z + h + 0.65)
    dome(dome_role, x, y, z + h + 0.65, 0.82 * r, finial)


def parapet(role, outline, z, h=1.1, t=0.45):
    """A low wall round a flat roof's edge."""
    K.band(role, offset_outline(outline, -t), z, z + h, t)


def chajja(role, outline, z, out=1.3):
    """The sloping stone eave round a building."""
    bm = K.bm(role)
    inner, outer = outline, offset_outline(outline, out)
    n = len(outline)
    for k in range(n):
        j = (k + 1) % n
        a = [bm.verts.new(PL.p(px, py, zz)) for (px, py), zz in ((inner[k], z), (outer[k], z - 0.45), (outer[j], z - 0.45), (inner[j], z))]
        b = [bm.verts.new(PL.p(px, py, zz + 0.3)) for (px, py), zz in ((inner[k], z), (outer[k], z - 0.45), (outer[j], z - 0.45), (inner[j], z))]
        add_prism(bm, a, b)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arcade(role, x0, x1, y, ny, z, n, w, h, depth=1.0):
    """n pointed arches across a face (y, facing ny) from x0 to x1."""
    for k in range(n):
        K.opening(role, x0 + (x1 - x0) * (k + 0.5) / n, y, z, w, h, 0.0, ny, 'pointed', depth)


def side_arcade(role, x, y0, y1, nx, z, n, w, h, depth=1.0):
    for k in range(n):
        K.opening(role, x, y0 + (y1 - y0) * (k + 0.5) / n, z, w, h, nx, 0.0, 'pointed', depth)


def palace(x0, y0, x1, y1, h, bays, role='marble', plinth=0.0, chhatris=(), gilt=False):
    """A white marble pavilion of the palaces: its plinth, the arcade along its front, the chajja, the
    parapet, the domed chhatris at its corners."""
    out = rect(x0, y0, x1, y1)
    if plinth:
        K.box(role, x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0, -0.3, plinth)
    K.box(role, x0, y0, x1, y1, -0.3, plinth + h)
    arcade('shade', x0 + 1.0, x1 - 1.0, y0, -1.0, plinth, bays, (x1 - x0 - 2.0) / bays * 0.62, h * 0.66, 0.9)
    side_arcade('shade', x0, y0 + 1.0, y1 - 1.0, -1.0, plinth, max(1, int((y1 - y0) / 6.0)), 2.8, h * 0.62, 0.9)
    side_arcade('shade', x1, y0 + 1.0, y1 - 1.0, 1.0, plinth, max(1, int((y1 - y0) / 6.0)), 2.8, h * 0.62, 0.9)
    chajja(role, out, plinth + h * 0.82, 1.2)
    parapet(role, out, plinth + h)
    for cx, cy in chhatris:
        chhatri(cx, cy, plinth + h, 1.9, 2.6, dome_role='gold' if gilt else 'marble', post_role=role)


# ------------------------------------------------------------------ the walls: battered, coursed, battlemented, their bastions with chhatris
WH = 18.0
for k in range(len(FORT)):
    (ax, ay), (bx, by) = FORT[k], FORT[(k + 1) % len(FORT)]
    L = math.hypot(bx - ax, by - ay)
    ix, iy = -(by - ay) / L, (bx - ax) / L                    # into the fort
    sec = [(0.0, MOAT_Z - 0.6), (7.0, MOAT_Z - 0.6), (7.0, WH), (1.0, WH)]
    bm = K.bm('red')
    add_prism(bm, [bm.verts.new(PL.p(ax + ix * u, ay + iy * u, z)) for u, z in sec], [bm.verts.new(PL.p(bx + ix * u, by + iy * u, z)) for u, z in sec])
    K.merlons([(ax + ix * 1.5, ay + iy * 1.5), (bx + ix * 1.5, by + iy * 1.5)], WH, closed=False, w=1.3, h=1.4, step=2.4, depth=0.8, role='red', caps='red')
    K.relief('red', ax + (bx - ax) * 0.5, ay + (by - ay) * 0.5, -ix, -iy, -0.2, 0.45, [(-L / 2, WH - 2.2), (L / 2, WH - 2.2), (L / 2, WH - 1.6), (-L / 2, WH - 1.6)])
BASTIONS = [(x, y) for x, y in FORT] + [(-60.0, -25.0), (60.0, -25.0), (114.0, 15.0), (-114.0, 15.0), (-42.0, 112.0)]
for k, (x, y) in enumerate(BASTIONS):
    r = 9.0 if k < 6 else 7.5
    bm = DOMES.setdefault('redDrum', bmesh.new())
    revolve(bm, x, y, MOAT_Z - 0.6, [(0.0, 0.0), (r + 1.0, 0.0), (r, WH + 0.6 - MOAT_Z), (0.0, WH + 0.6 - MOAT_Z)], 36)
    K.merlons([(x + (r - 0.5) * math.cos(2 * math.pi * j / 20), y + (r - 0.5) * math.sin(2 * math.pi * j / 20)) for j in range(20)], WH + 0.6, closed=True,
              w=1.3, h=1.4, step=2.4, depth=0.8, role='red', caps='red')
    chhatri(x, y, WH + 0.6, 2.8, 3.4)

# ------------------------------------------------------------------ the Lahori Gate
GF, GB, GH = -31.0, -13.0, 26.0                                                    # its front, back and the parapet's foot
K.box('red', -21.0, GF, 21.0, GB, MOAT_Z - 0.6, GH)
K.relief('recess', 0.0, GF, 0.0, -1.0, -0.2, 0.25, [(-6.4, 0.0), (6.4, 0.0), (6.4, 19.4), (-6.4, 19.4)])        # the pishtaq's panel
K.relief('red', 0.0, GF, 0.0, -1.0, -0.2, 0.55, [(-7.4, 0.0), (-6.4, 0.0), (-6.4, 19.4), (6.4, 19.4), (6.4, 0.0), (7.4, 0.0), (7.4, 20.4), (-7.4, 20.4)])
K.opening('shade', 0.0, GF, 0.0, 9.6, 17.0, 0.0, -1.0, 'pointed', 1.4)                                           # its deep arch
K.opening('door', 0.0, GF, 0.0, 4.4, 8.6, 0.0, -1.0, 'pointed', 1.6)
for s_ in (-1, 1):
    K.opening('recess', s_ * 13.5, GF, 1.5, 5.0, 8.5, 0.0, -1.0, 'pointed', 0.5)                                   # the panelled arches either side
    K.opening('shade', s_ * 13.5, GF, 2.2, 2.4, 5.4, 0.0, -1.0, 'pointed', 0.6)
    for u in (10.5, 16.5):
        K.opening('recess', s_ * u, GF, 11.5, 4.0, 7.0, 0.0, -1.0, 'pointed', 0.5)
        K.opening('shade', s_ * u, GF, 12.6, 1.8, 3.8, 0.0, -1.0, 'pointed', 0.6)
K.relief('red', 0.0, GF, 0.0, -1.0, -0.2, 0.6, [(-21.0, 10.4), (21.0, 10.4), (21.0, 11.0), (-21.0, 11.0)])        # string course
arcade('shade', -18.0, 18.0, GF, -1.0, 21.4, 9, 1.8, 3.0, 0.7)                                                    # the gallery of little arches
chajja('red', rect(-21.0, GF, 21.0, GB), 25.2, 1.3)
K.merlons([(-20.5, GF + 0.5), (20.5, GF + 0.5)], GH, closed=False, w=1.3, h=1.5, step=2.3, depth=0.8, role='red', caps='red')
for k in range(7):
    chhatri(-15.0 + 5.0 * k, GF + 3.2, GH, 1.55, 2.3)
JZ = 19.6                                                                                                       # the jharokha over the arch
K.box('marble', -3.0, GF - 1.8, 3.0, GF + 0.2, JZ - 0.4, JZ)
for k in range(5):
    K.box('marble', -2.6 + k * 1.3, GF - 1.6, -2.2 + k * 1.3, GF, JZ - 1.4, JZ - 0.4)
for px in (-2.6, -0.9, 0.9, 2.6):
    K.box('marble', px - 0.16, GF - 1.6, px + 0.16, GF - 1.28, JZ, JZ + 2.4)
K.prism_x('marble', -3.3, 3.3, [(GF - 2.3, JZ + 2.3), (GF + 0.3, JZ + 2.3)] + [(GF - 1.0 + 1.3 * math.cos(a), JZ + 2.3 + 1.1 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 9)][::-1])
for s_ in (-1, 1):                                                                                               # the octagonal towers and their pavilions
    tx, ty = s_ * 24.5, -27.0
    K.solid('red', octagon(tx, ty, 6.6), MOAT_Z - 0.6, 29.0)
    for z in (10.4, 20.0):
        K.band('red', octagon(tx, ty, 6.6), z, z + 0.6, 0.35)
    for k in (2, 3, 4) if s_ < 0 else (4, 5, 6):
        a = 2 * math.pi * (k + 0.5) / 8
        nx, ny = math.cos(a), math.sin(a)
        fx, fy = tx + 6.1 * nx, ty + 6.1 * ny
        K.opening('recess', fx, fy, 2.0, 3.0, 6.6, nx, ny, 'pointed', 0.5)
        K.opening('recess', fx, fy, 12.0, 3.0, 6.0, nx, ny, 'pointed', 0.5)
        K.opening('shade', fx, fy, 22.0, 1.4, 3.0, nx, ny, 'pointed', 0.6)
    chajja('red', octagon(tx, ty, 6.6), 28.6, 1.0)
    K.merlons(octagon(tx, ty, 6.2), 29.0, closed=True, w=1.2, h=1.3, step=2.2, depth=0.7, role='red', caps='red')
    chhatri(tx, ty, 29.0, 3.7, 4.2)
K.box('iron', -0.15, -21.15, 0.15, -20.85, GH, GH + 13.0)                                                        # the flag on its pole
FLAG = {'saffron': bmesh.new(), 'flagWhite': bmesh.new(), 'flagGreen': bmesh.new()}
for band, (z0, z1) in zip(('saffron', 'flagWhite', 'flagGreen'), ((GH + 12.6, GH + 11.4), (GH + 11.4, GH + 10.2), (GH + 10.2, GH + 9.0))):
    bm = FLAG[band]
    cols = []
    for k in range(9):
        u = 5.4 * k / 8
        dy = 0.35 * math.sin(u * 1.4) * (u / 5.4)
        cols.append([bm.verts.new(PL.p(0.15 + u, -21.0 + dy, z)) for z in (z1, z0)])
    for c0, c1 in zip(cols, cols[1:]):
        bm.faces.new((c0[0], c1[0], c1[1], c0[1]))
for band, bm in FLAG.items():
    finish(f'rf{band}', bm, MATS_K[band], smooth_all=True)
K.blob('navy', 2.85, -21.1, GH + 10.8, 0.42)

# ------------------------------------------------------------------ the barbican, its gate in the side, the bridge over the moat
BH = 13.0
for x0, y0, x1, y1 in ((-26.0, -60.0, 26.0, -57.0), (-26.0, -60.0, -23.0, -31.0), (23.0, -60.0, 26.0, -31.0)):
    K.box('red', x0, y0, x1, y1, MOAT_Z - 0.6, BH)
K.merlons([(-25.5, -59.5), (25.5, -59.5)], BH, closed=False, w=1.3, h=1.4, step=2.4, depth=0.8, role='red', caps='red')
K.merlons([(25.5, -59.5), (25.5, -31.5)], BH, closed=False, w=1.3, h=1.4, step=2.4, depth=0.8, role='red', caps='red')
K.merlons([(-25.5, -59.5), (-25.5, -31.5)], BH, closed=False, w=1.3, h=1.4, step=2.4, depth=0.8, role='red', caps='red')
chajja('red', rect(-26.0, -60.0, 26.0, -57.0), BH - 1.2, 0.9)
for u in (-17.0, -6.0, 6.0, 17.0):
    K.opening('recess', u, -60.0, 2.0, 4.0, 7.5, 0.0, -1.0, 'pointed', 0.5)
for sx in (-1, 1):
    chhatri(sx * 24.5, -58.5, BH, 1.7, 2.4)
K.portal(26.0, -46.0, 0.0, 4.6, 7.8, 1.0, 0.0, orders=2, shape='pointed', frame='red', inner='recess', door='shade')
K.box('red', 26.0, -49.6, 41.5, -42.4, MOAT_Z - 0.6, 0.0)
for sy in (-1, 1):
    K.box('red', 26.0, -46.0 + sy * 3.6, 41.5, -46.0 + sy * 3.2, 0.0, 1.1)
    K.opening('shade', 34.0, -46.0 + sy * 3.6, MOAT_Z - 0.6, 5.0, 3.8, 0.0, sy, 'pointed', 0.3)

# ------------------------------------------------------------------ the Chhatta Chowk and the Naubat Khana on the axis
K.box('red', -9.0, GB, 9.0, 8.0, -0.3, 9.0)
parapet('red', rect(-9.0, GB, 9.0, 8.0), 9.0, 0.9)
K.box('red', -15.0, 8.0, 15.0, 20.0, -0.3, 16.0)
K.opening('shade', 0.0, 8.0, 0.0, 4.4, 7.0, 0.0, -1.0, 'pointed', 1.0)
for u in (-11.0, -6.0, 6.0, 11.0):
    K.opening('recess', u, 8.0, 1.0, 3.0, 5.4, 0.0, -1.0, 'pointed', 0.5)
arcade('shade', -14.0, 14.0, 8.0, -1.0, 9.6, 7, 2.0, 3.8, 0.7)
chajja('red', rect(-15.0, 8.0, 15.0, 20.0), 14.6, 1.0)
parapet('red', rect(-15.0, 8.0, 15.0, 20.0), 16.0)

# ------------------------------------------------------------------ the Diwan-i-Aam: its arcade of nine bays, three deep, its corner chhatris
DX0, DY0, DX1, DY1, DH = -30.0, 42.0, 30.0, 58.0, 11.0
K.box('red', DX0 - 1.2, DY0 - 1.2, DX1 + 1.2, DY1 + 1.2, -0.3, 1.2)
K.box('red', DX0, DY0, DX1, DY1, -0.3, 1.2 + DH)
arcade('shade', DX0 + 0.4, DX1 - 0.4, DY0, -1.0, 1.2, 9, 4.4, 7.6, 1.2)
side_arcade('shade', DX0, DY0 + 0.4, DY1 - 0.4, -1.0, 1.2, 3, 3.8, 7.4, 1.2)
side_arcade('shade', DX1, DY0 + 0.4, DY1 - 0.4, 1.0, 1.2, 3, 3.8, 7.4, 1.2)
for k in range(10):                                                                                              # the double piers between the bays
    x = DX0 + 0.4 + (DX1 - DX0 - 0.8) * k / 9
    K.box('red', x - 0.55, DY0 - 0.5, x + 0.55, DY0 + 0.2, 1.2, 1.2 + 7.8)
chajja('red', rect(DX0, DY0, DX1, DY1), 1.2 + DH - 1.4, 1.6)
parapet('red', rect(DX0, DY0, DX1, DY1), 1.2 + DH, 1.2)
for cx, cy in ((DX0 + 1.5, DY0 + 1.5), (DX1 - 1.5, DY0 + 1.5), (DX0 + 1.5, DY1 - 1.5), (DX1 - 1.5, DY1 - 1.5)):
    chhatri(cx, cy, 1.2 + DH, 1.9, 2.6)
K.box('marble', -4.0, DY1 - 3.0, 4.0, DY1 + 0.6, 1.2, 6.0)                                                      # the marble throne canopy within
K.prism_x('marble', -4.4, 4.4, [(DY1 - 3.4, 6.0), (DY1 + 0.6, 6.0)] + [(DY1 - 1.4 + 2.0 * math.cos(a), 6.0 + 1.3 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 9)][::-1])

# ------------------------------------------------------------------ the palaces along the back wall, the Nahr-i-Bihisht before them, the Musamman Burj
palace(-62.0, 88.0, -48.0, 104.0, 7.0, 3)                                                                        # the Hammam
for cx in (-58.0, -52.0):
    dome('marble', cx, 96.0, 7.3, 2.2)
palace(-40.0, 84.0, -14.0, 102.0, 9.0, 5, plinth=1.4, chhatris=((-38.6, 85.4), (-15.4, 85.4), (-38.6, 100.6), (-15.4, 100.6)), gilt=True)   # the Diwan-i-Khas
palace(-6.0, 88.0, 18.0, 104.0, 9.0, 5, chhatris=((-4.6, 89.4), (16.6, 89.4)))                                                          # the Khas Mahal
K.solid('marble', octagon(6.0, 109.0, 6.0), MOAT_Z - 0.6, 15.0)                                                                         # the Musamman Burj
chajja('marble', octagon(6.0, 109.0, 6.0), 14.6, 1.0)
dome('gold', 6.0, 109.0, 15.3, 4.4)
palace(26.0, 86.0, 58.0, 104.0, 9.0, 7)                                                                                                  # the Rang Mahal
palace(66.0, 88.0, 86.0, 104.0, 8.0, 5, chhatris=((67.4, 89.4), (84.6, 89.4)))                                                          # the Mumtaz Mahal
K.solid('marble', octagon(42.0, 70.0, 4.4), -0.7, 0.35)                                                                                  # the Rang Mahal's basin
K.solid('water', octagon(42.0, 70.0, 3.6), -0.6, 0.2)
K.box('water', -62.0, 80.6, 86.0, 82.0, -0.6, -0.25)
K.box('marble', -62.0, 80.0, 86.0, 80.6, -0.7, 0.15)
K.box('marble', -62.0, 82.0, 86.0, 82.6, -0.7, 0.15)

# ------------------------------------------------------------------ the Moti Masjid: its walled court, the prayer hall of white marble under three domes
MX0, MY0, MX1, MY1 = -92.0, 68.0, -70.0, 88.0
for x0, y0, x1, y1 in ((MX0, MY0, MX1, MY0 + 1.2), (MX0, MY1 - 1.2, MX1, MY1), (MX0, MY0, MX0 + 1.2, MY1), (MX1 - 1.2, MY0, MX1, MY1)):
    K.box('red', x0, y0, x1, y1, -0.3, 6.5)
K.merlons([(MX0 + 0.6, MY0 + 0.6), (MX1 - 0.6, MY0 + 0.6)], 6.5, closed=False, w=0.9, h=0.9, step=1.6, depth=0.5, role='red', caps='red')
K.box('marble', MX0 + 1.2, MY0 + 1.2, MX1 - 1.2, MY0 + 8.5, -0.3, 7.0)
arcade('shade', MX0 + 2.0, MX1 - 2.0, MY0 + 8.5, 1.0, 0.4, 3, 3.6, 4.8, 0.8)
parapet('marble', rect(MX0 + 1.2, MY0 + 1.2, MX1 - 1.2, MY0 + 8.5), 7.0, 0.9)
for cx, R in ((MX0 + 5.5, 2.2), ((MX0 + MX1) / 2, 2.8), (MX1 - 5.5, 2.2)):
    K.solid('marble', octagon(cx, MY0 + 4.8, R * 0.95), 7.0, 8.0)
    dome('marble', cx, MY0 + 4.8, 8.0, R)

# ------------------------------------------------------------------ the Hayat Bakhsh Bagh: channels, the Zafar Mahal in its tank, the Sawan and Bhadon pavilions
K.box('water', CBX - 1.1, CBY - 20.0, CBX + 1.1, CBY + 20.0, -0.7, -0.3)
K.box('water', CBX - 20.0, CBY - 1.1, CBX + 20.0, CBY + 1.1, -0.7, -0.3)
K.box('water', CBX - 8.0, CBY - 8.0, CBX + 8.0, CBY + 8.0, -0.7, -0.3)
for x0, y0, x1, y1 in ((CBX - 8.6, CBY - 8.6, CBX + 8.6, CBY - 8.0), (CBX - 8.6, CBY + 8.0, CBX + 8.6, CBY + 8.6), (CBX - 8.6, CBY - 8.6, CBX - 8.0, CBY + 8.6), (CBX + 8.0, CBY - 8.6, CBX + 8.6, CBY + 8.6)):
    K.box('red', x0, y0, x1, y1, -0.7, 0.2)
K.box('red', CBX - 4.4, CBY - 4.4, CBX + 4.4, CBY + 4.4, -0.7, 0.5)
K.box('red', CBX - 3.5, CBY - 3.5, CBX + 3.5, CBY + 3.5, 0.5, 5.5)
arcade('shade', CBX - 3.2, CBX + 3.2, CBY - 3.5, -1.0, 0.5, 3, 1.4, 3.0, 0.5)
side_arcade('shade', CBX + 3.5, CBY - 3.2, CBY + 3.2, 1.0, 0.5, 3, 1.4, 3.0, 0.5)
chajja('red', rect(CBX - 3.5, CBY - 3.5, CBX + 3.5, CBY + 3.5), 5.0, 0.8)
for sx in (-1, 1):
    for sy in (-1, 1):
        chhatri(CBX + sx * 2.6, CBY + sy * 2.6, 5.5, 0.85, 1.4)
for py in (CBY - 22.5, CBY + 22.5):
    palace(CBX - 5.0, py - 2.5, CBX + 5.0, py + 2.5, 5.0, 3)

# ------------------------------------------------------------------ the British barracks on the lawns to the south
for y0, y1 in ((6.0, 17.0), (31.0, 42.0)):
    K.box('buff', 60.0, y0, 98.0, y1, -0.3, 12.5)
    for f in range(3):
        arcade('shade', 61.0, 97.0, y0, -1.0, 0.6 + 4.0 * f, 11, 1.8, 2.8, 0.6)
    chajja('buff', rect(60.0, y0, 98.0, y1), 12.0, 0.6)
    parapet('buff', rect(60.0, y0, 98.0, y1), 12.5, 0.8)

# ------------------------------------------------------------------ trees: neem in rows and groups, small trees in the garden's quarters
TREES = []
for y in range(-88, -124, -12):
    for sx in (-1, 1):
        TREES.append((sx * 11.5 + rng.uniform(-0.6, 0.6), y + rng.uniform(-1.0, 1.0), rng.uniform(7.5, 9.5), rng.uniform(3.4, 4.2)))
for cx, cy, n in ((-90.0, -70.0, 5), (-122.0, -38.0, 3), (100.0, -72.0, 4), (124.0, -32.0, 3), (-55.0, -106.0, 4), (45.0, -108.0, 3),
                  (64.0, 24.0, 3), (92.0, 24.0, 2), (-40.0, 10.0, 3), (40.0, 8.0, 3), (-50.0, 66.0, 2), (60.0, 64.0, 3)):
    for _ in range(n):
        TREES.append((cx + rng.uniform(-6.0, 6.0), cy + rng.uniform(-6.0, 6.0), rng.uniform(7.0, 10.0), rng.uniform(3.2, 4.4)))
for qx in (-1, 1):
    for qy in (-1, 1):
        for k in range(2):
            TREES.append((CBX + qx * (9.0 + 7.0 * k), CBY + qy * (14.0 - 5.0 * k), 4.6, 2.0))
LEAF = []
for k, (x, y, h, r) in enumerate(TREES):
    if PL.r(x, y) > REACH - r - 3.0:
        continue
    rr = random.Random(k)
    K.box('trunk', x - 0.3, y - 0.3, x + 0.3, y + 0.3, -0.3, h * 0.55)
    for _ in range(rr.randint(8, 12)):
        a, e = rr.uniform(0, 2 * math.pi), rr.uniform(0.0, 0.8)
        LEAF.append((x + r * e * math.cos(a), y + r * e * math.sin(a), h * 0.66 + rr.uniform(-0.3, 0.3) * r, r * rr.uniform(0.45, 0.65), 0.8))
mb = bpy.data.metaballs.new('rfLeaves')
mb.resolution = mb.render_resolution = 0.002
for x, y, z, r, squat in LEAF:
    el = mb.elements.new(type='ELLIPSOID')
    el.co = PL.p(x, y, z)
    el.radius = 1.6 * r * S
    el.size_z = squat
mb.materials.append(material('rfNeem', '#4c7a33', 0.85, vary='#5a8a3a', vary_scale=300, bump=0.6, bump_scale=2000, emission=('#4c7a33', 0.15)))
bpy.context.collection.objects.link(bpy.data.objects.new('rfLeaves', mb))

# ------------------------------------------------------------------ build; crowds outside, visitors within
finish('rfBastions', DOMES.pop('redDrum'), MATS_K['red'], smooth_sides=True)
for role, bm in DOMES.items():
    finish(f'rfDome{role}', bm, MATS_K[role], smooth_all=True)
K.build(MATS_K, 'rf')
spots = []
for _ in range(40):                                                                                              # on the approach to the barbican's gate
    s = rng.random()
    k = min(len(APPROACH) - 2, int(s * (len(APPROACH) - 1)))
    t = s * (len(APPROACH) - 1) - k
    (ax, ay), (bx, by) = APPROACH[k], APPROACH[k + 1]
    spots.append((ax + (bx - ax) * t + rng.uniform(-3.0, 3.0), ay + (by - ay) * t + rng.uniform(-3.0, 3.0)))
for _ in range(110):                                                                                             # on the lawns and paths before the fort
    x, y = rng.uniform(-125.0, 125.0), rng.uniform(-122.0, -72.0)
    j, i = at(x, y)
    if D[j, i] > 16.0:
        spots.append((x, y))
for _ in range(22):                                                                                              # along the promenade by the moat
    j, i = at(rng.uniform(-150.0, 150.0), rng.uniform(-70.0, 60.0))
    if ZONE[j, i] == 2 and D[j, i] > 14.0:
        spots.append((AXX[i], AXY[j]))
for cx, cy, sx, sy, n in ((0.0, 34.0, 34.0, 7.0, 22), (0.0, 72.0, 50.0, 3.0, 14), (0.0, 0.0, 3.0, 10.0, 6), (CBX, CBY, 18.0, 18.0, 12), (78.0, 24.0, 18.0, 4.0, 8),
                       (0.0, -46.0, 18.0, 10.0, 10)):
    for _ in range(n):
        x, y = cx + rng.uniform(-sx, sx), cy + rng.uniform(-sy, sy)
        if not WET[at(x, y)]:
            spots.append((x, y, ground(x, y)))
K.people(spots, PL.people_scale(1.5), seed=1648)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('red-fort')
