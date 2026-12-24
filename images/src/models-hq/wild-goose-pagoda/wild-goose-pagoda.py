# Xi'an's Giant Wild Goose Pagoda in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres.
# The pagoda rises in the middle of the tile on its great square platform: the platform's walls laid in
# courses over a plinth, its moulded stone coping with a balustrade round the top, the broad stair up its
# front between stringer walls. The pagoda's seven storeys step in one above the other, each in brick
# laid in courses with its plinth course; pilaster strips stand proud of the coursed bays between them
# (nine bays on the lowest two storeys, seven, then five), corner piers, capitals, a double architrave;
# in the middle of every side the round-arched doorway set deep in its stone frame on its sill. Over each
# storey the eave is corbelled out in brick: the saw-tooth course of bricks set on the diagonal, five
# rows stepping out, the chamfered lip, then five rows stepping back in to the next storey. On top the
# stepped cap, the finial's base, its lotus and the gourd finial. Before it, to the right, the Da Ci'en
# Temple's main hall on its coursed terrace with balustrade and stair: red columns on stone bases, the
# lattice doors set back behind the verandah, the painted beams and the bracket sets (dougong) under the
# eaves, the hip-and-gable roof of rolled tiles with its upturned corners, ridge beasts and dragon-tail
# ridge ends. To the left the drum and bell towers: coursed brick bases with arched passages, the
# pavilions on top. The bronze censer on the axis; the courts paved in stone slabs out to the rim, lawns
# with kerbs and shrubs, trees in groups behind, visitors.
# Run: blender -b --factory-startup -P wild-goose-pagoda.py -- wild-goose-pagoda-1024.png 1024 wild-goose-pagoda.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts

setup(base=False)

PL = Plan(0.03)
S = PL.S
K = Kit(PL)
RIN = (PLINTH_R - 0.01) / S
rng = random.Random(652)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def square(cx, cy, h):
    return rect(cx - h, cy - h, cx + h, cy + h)


def sqbox(role, cx, cy, h, z0, z1):
    K.box(role, cx - h, cy - h, cx + h, cy + h, z0, z1)


def flare(role, cx, cy, h0, z0, h1, z1):
    """A square course whose face leans out from half-width h0 at z0 to h1 at z1: a chamfered lip."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in square(cx, cy, h0)], [bm.verts.new(PL.p(x, y, z1)) for x, y in square(cx, cy, h1)])


def coursed(role, outline, z0, z1, pitch=0.62, joint=0.12, out=0.1):
    """Masonry in courses over a core in the joints' colour: ring after ring standing `out` proud of it,
    a recessed joint between each."""
    n = max(1, round((z1 - z0) / pitch))
    p = (z1 - z0) / n
    for i in range(n):
        K.band(role, outline, z0 + p * i, z0 + p * (i + 1) - joint, out)


def doorway(x, y, nx, ny, z, w, h, depth=0.7, reveal=0.85):
    """A round-arched doorway set deep: the dark opening, its stone frame standing well proud round it, its sill."""
    K.opening('shade', x, y, z, w, h, nx, ny, 'round', depth)
    K.relief('stone', x, y, nx, ny, 0.0, reveal, [(u, z + v) for u, v in Kit.arch_band(w + 0.8, h + 0.4, w, h, 'round')])
    K.relief('stone', x, y, nx, ny, 0.0, reveal + 0.1, [(-w / 2 - 0.5, z - 0.2), (w / 2 + 0.5, z - 0.2), (w / 2 + 0.5, z + 0.02), (-w / 2 - 0.5, z + 0.02)])


def column(x, y, z0, z1, r):
    """A red column with its entasis on a round stone base."""
    bmesh.ops.create_cone(K.bm('col'), cap_ends=True, cap_tris=False, segments=12, radius1=r * S, radius2=r * 0.86 * S, depth=(z1 - z0 - 0.3) * S,
                          matrix=Matrix.Translation(PL.p(x, y, (z0 + 0.3 + z1) / 2)))
    bmesh.ops.create_cone(K.bm('stone'), cap_ends=True, cap_tris=False, segments=12, radius1=r * 1.7 * S, radius2=r * 1.4 * S, depth=0.34 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + 0.15)))


def lattice(x, y, nx, ny, w, z0, z1, leaves=4):
    """Lattice doors (or windows) in a wall: the dark room behind, the frame of stiles and rails standing
    proud, the lattice of bars in the upper leaves set back behind the frame, solid panels below."""
    K.opening('panel', x, y, z0, w, z1 - z0, nx, ny, 'rect', 0.3)
    lw = w / leaves
    zm = z0 + 0.38 * (z1 - z0)
    for i in range(leaves + 1):
        u = -w / 2 + lw * i
        K.relief('lac', x, y, nx, ny, 0.0, 0.34, [(u - 0.08, z0), (u + 0.08, z0), (u + 0.08, z1), (u - 0.08, z1)])
    for zz in (z0, zm, z1 - 0.15):
        K.relief('lac', x, y, nx, ny, 0.0, 0.34, [(-w / 2, zz), (w / 2, zz), (w / 2, zz + 0.15), (-w / 2, zz + 0.15)])
    for i in range(leaves):
        u0, u1 = -w / 2 + lw * i + 0.08, -w / 2 + lw * (i + 1) - 0.08
        K.relief('lac', x, y, nx, ny, 0.0, 0.24, [(u0 + 0.06, z0 + 0.22), (u1 - 0.06, z0 + 0.22), (u1 - 0.06, zm - 0.07), (u0 + 0.06, zm - 0.07)])
        for f in (1.0 / 3.0, 2.0 / 3.0):
            u = u0 + (u1 - u0) * f
            K.relief('lat', x, y, nx, ny, 0.0, 0.26, [(u - 0.05, zm + 0.15), (u + 0.05, zm + 0.15), (u + 0.05, z1 - 0.15), (u - 0.05, z1 - 0.15)])
        zz = zm + 0.45
        while zz < z1 - 0.3:
            K.relief('lat', x, y, nx, ny, 0.0, 0.26, [(u0, zz - 0.05), (u1, zz - 0.05), (u1, zz + 0.05), (u0, zz + 0.05)])
            zz += 0.3


def dougong(x, y, nx, ny, z, s=1.0):
    """One bracket set on the beam at (x, y), facing out along (nx, ny): the big block, then three tiers,
    each an arm along the wall crossed by an arm reaching out under the eave, small blocks on their ends,
    each tier reaching further out than the one below."""
    a = math.atan2(ny, nx)
    tx, ty = -ny, nx
    K.turned_box('dgG', x, y, 0.64 * s, 0.64 * s, z, z + 0.3 * s, a)
    for k, (along, out, role, other) in enumerate(((0.9, 0.75, 'dgB', 'dgG'), (1.15, 1.35, 'dgG', 'dgB'), (1.35, 1.95, 'dgB', 'dgG'))):
        zb = z + (0.3 + 0.36 * k) * s
        K.turned_box(role, x, y, 0.24 * s, along * s, zb, zb + 0.2 * s, a)
        c = (out - 0.3) / 2 * s
        K.turned_box(role, x + nx * c, y + ny * c, (out + 0.3) * s, 0.26 * s, zb, zb + 0.2 * s, a)
        for sg in (-1, 1):
            e = sg * (along / 2 - 0.12) * s
            K.turned_box(other, x + tx * e, y + ty * e, 0.3 * s, 0.3 * s, zb + 0.2 * s, zb + 0.36 * s, a)
        tip = (out - 0.15) * s
        K.turned_box(other, x + nx * tip, y + ny * tip, 0.3 * s, 0.3 * s, zb + 0.2 * s, zb + 0.36 * s, a)


def bracket_ring(x0, y0, x1, y1, nbx, nby, z, s):
    """Bracket sets round a hall: on every column and in the middle of every bay, the corner ones turned out."""
    for i in range(1, 2 * nbx):
        x = x0 + (x1 - x0) * i / (2 * nbx)
        dougong(x, y0, 0.0, -1.0, z, s)
        dougong(x, y1, 0.0, 1.0, z, s)
    for j in range(1, 2 * nby):
        y = y0 + (y1 - y0) * j / (2 * nby)
        dougong(x0, y, -1.0, 0.0, z, s)
        dougong(x1, y, 1.0, 0.0, z, s)
    for x, y, sx, sy in ((x0, y0, -1, -1), (x1, y0, 1, -1), (x1, y1, 1, 1), (x0, y1, -1, 1)):
        dougong(x, y, sx * 0.7071, sy * 0.7071, z, s * 1.1)


def beasts(cx, cy, z0, w, d, ridge, h, kick, gable, ridge_h, n, r):
    """The row of little glazed beasts down each hip from the upturned corner, the first one larger."""
    for e in (1, 3):
        for u in (-1, 1):
            for k in range(n):
                px, py, pz = Kit.east_roof_point(0.035 + 0.045 * k, e, u, w, d, ridge, h, kick, 1.5, gable)
                rr = r * (1.25 if k == 0 else 1.0)
                K.blob('beast', cx + px, cy + py, z0 + pz + ridge_h * 0.5 + rr * 1.2, rr, 1.5)


# ------------------------------------------------------------------ materials
M['wgBrick'] = cavity(material('wgBrick', '#c8ad86', 0.88, vary='#b69a73', vary_scale=1.0 / (1.2 * S), bump=0.35, bump_scale=1.0 / (0.1 * S)), 0.03, 0.7)
M['wgJoint'] = material('wgJoint', '#8c775b', 0.94, vary='#806c52', vary_scale=1.0 / (0.8 * S))
M['wgBase'] = cavity(material('wgBase', '#b89e7a', 0.9, vary='#a88e6b', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.1 * S)), 0.03, 0.7)
M['wgBaseJ'] = material('wgBaseJ', '#7f6b53', 0.94)
M['wgStone'] = cavity(material('wgStone', '#cec7b7', 0.85, vary='#c0b9a8', vary_scale=1.0 / (0.8 * S), bump=0.25, bump_scale=1.0 / (0.08 * S)), 0.02, 0.75)
M['wgStoneJ'] = material('wgStoneJ', '#9a9385', 0.92)
M['wgShade'] = material('wgShade', '#3e3026', 0.9)
M['wgPanel'] = material('wgPanel', '#4a3229', 0.85)
M['wgLacq'] = material('wgLacq', '#a3352b', 0.55, vary='#922e25', vary_scale=1.0 / (0.8 * S))
M['wgLat'] = material('wgLat', '#b4473a', 0.6)
M['wgCol'] = material('wgCol', '#ab3329', 0.5, vary='#9c2d24', vary_scale=1.0 / (0.6 * S))
M['wgDgG'] = material('wgDgG', '#2f6b5a', 0.6)
M['wgDgB'] = material('wgDgB', '#345a87', 0.6)
M['wgTile'] = material('wgTile', '#5c6165', 0.62, vary='#52575b', vary_scale=1.0 / (1.0 * S), bump=0.25, bump_scale=1.0 / (0.12 * S))
M['wgRidge'] = material('wgRidge', '#4d5154', 0.6)
M['wgBeast'] = material('wgBeast', '#45494b', 0.5)
M['wgBronze'] = material('wgBronze', '#6e5b3f', 0.45, metallic=0.55, vary='#5f4e36', vary_scale=1.0 / (0.4 * S))
M['wgKerb'] = material('wgKerb', '#b3ac9c', 0.88, vary='#a7a090', vary_scale=1.0 / (0.6 * S))
SLABS = ('#cbc5b6', '#c2bcac', '#d3cdbf')
for k, c in enumerate(SLABS):
    M[f'wgSlab{k}'] = material(f'wgSlab{k}', c, 0.88, vary=('#c1bbac', '#b8b2a2', '#c9c3b4')[k], vary_scale=1.0 / (0.9 * S), bump=0.25, bump_scale=1.0 / (0.06 * S))
SHRUBS = ('#4f7a37', '#5c8740', '#476f31')
for k, c in enumerate(SHRUBS):
    M[f'wgShrub{k}'] = material(f'wgShrub{k}', c, 0.85, vary=('#5b8641', '#68934a', '#527b3a')[k], vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.1 * S))


# ------------------------------------------------------------------ the plan
PCX, PCY = -4.0, 8.0                                                   # the pagoda's middle
PA, PZ = 21.0, 4.2                                                     # its platform's half-width and height
HCX, HCY = 17.5, -27.0                                                 # the main hall's middle
NBX, NBY, BX, BY = 7, 4, 3.4, 3.0
HW, HD = NBX * BX, NBY * BY
T, COLH = 1.4, 5.4                                                     # its terrace's height, its columns' with the beams
TW, TD = HW / 2 + 2.4, HD / 2 + 2.4
TOWERS = ((-41.5, -6.5), (-37.0, 14.0))                                # the drum and bell towers
CEN = (PCX, -27.0)                                                     # the censer
L1 = (-33.4, -35.0, -13.8, -23.8)                                      # the front lawn; the others run out to the rim
SW = 5.0                                                               # the platform stair's half-width
Y_STAIR = PCY - PA - 0.4 - 14 * 0.5                                    # its foot


def on_lawn(x, y):
    return (L1[0] < x < L1[2] and L1[1] < y < L1[3]) or (x > 22.6 and y > -15.4) or y > 35.0 or (x < -30.6 and y > 21.0)


def near_building(x, y, m):
    if abs(x - PCX) < PA + 0.5 + m and PCY - PA - 0.5 - m < y < PCY + PA + 0.5 + m:
        return True
    if abs(x - PCX) < SW + 0.9 + m and Y_STAIR - 0.5 - m < y < PCY - PA:
        return True
    if abs(x - HCX) < TW + 0.4 + m and HCY - TD - 2.9 - m < y < HCY + TD + 0.4 + m:
        return True
    return any(abs(x - tx) < 4.0 + m and abs(y - ty) < 4.0 + m for tx, ty in TOWERS)


# ------------------------------------------------------------------ the ground: stone joints under the paving, lawns
class Ground(Land):
    def pick(self, z, nzv, x, y):
        return 0 if on_lawn(x / S, y / S) else self.i['joint']


land = Ground(base=lambda x, y: 0.0, grass=('#6f9a43', '#79a34a'), earth='#8a7a62')
land.i = {'joint': land.mat(material('wgPaveJ', '#958e80', 0.95, vary='#8a8375', vary_scale=1.0 / (2.0 * S)))}
land.build()


# ------------------------------------------------------------------ paving: real slabs, cut round the buildings and at the rim
PITCH, HS = 2.8, 1.31


def subtract(r, o):
    """What is left of rectangle r with rectangle o taken out, as up to four rectangles."""
    if r[2] <= o[0] or r[0] >= o[2] or r[3] <= o[1] or r[1] >= o[3]:
        return [r]
    out = []
    if r[0] < o[0]:
        out.append((r[0], r[1], o[0], r[3]))
    if r[2] > o[2]:
        out.append((o[2], r[1], r[2], r[3]))
    xl, xh = max(r[0], o[0]), min(r[2], o[2])
    if r[1] < o[1]:
        out.append((xl, r[1], xh, o[1]))
    if r[3] > o[3]:
        out.append((xl, o[3], xh, r[3]))
    return out


def pave(region, holes, z0, z1, lawn=None):
    x0, y0, x1, y1 = region
    for i in range(int((x0 - PCX) / PITCH) - 1, int((x1 - PCX) / PITCH) + 2):
        for j in range(int(y0 / PITCH) - 1, int(y1 / PITCH) + 2):
            cx, cy = PCX + PITCH * i, PITCH * j
            if lawn and lawn(cx, cy):
                continue
            pieces = [(max(cx - HS, x0), max(cy - HS, y0), min(cx + HS, x1), min(cy + HS, y1))]
            pieces = [p for p in pieces if p[2] - p[0] > 0.25 and p[3] - p[1] > 0.25]
            for o in holes:
                pieces = [q for p in pieces for q in subtract(p, o)]
            top = z1 + rng.uniform(-0.02, 0.025)
            role = f'slab{rng.randrange(3)}'
            for a0, b0, a1, b1 in pieces:
                if a1 - a0 < 0.25 or b1 - b0 < 0.25:
                    continue
                poly = clip_to_plinth([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], margin=0.4, radius=RIN)
                if len(poly) >= 3:
                    K.solid(role, poly, z0, top)


GROUND_HOLES = [(PCX - PA - 0.5, PCY - PA - 0.5, PCX + PA + 0.5, PCY + PA + 0.5),
                (PCX - SW - 0.9, Y_STAIR - 0.4, PCX + SW + 0.9, PCY - PA),
                (HCX - TW - 0.35, HCY - TD - 0.25 - 5 * 0.45 - 0.35, HCX + TW + 0.35, HCY + TD + 0.35),
                (CEN[0] - 1.75, CEN[1] - 1.75, CEN[0] + 1.75, CEN[1] + 1.75)]
GROUND_HOLES += [(tx - 3.95, ty - 3.95, tx + 3.95, ty + 3.95) for tx, ty in TOWERS]
pave((-RIN, -RIN, RIN, RIN), GROUND_HOLES, -0.05, 0.11, lawn=on_lawn)
pave((PCX - PA + 0.45, PCY - PA + 0.45, PCX + PA - 0.45, PCY + PA - 0.45),
     [(PCX - 13.75, PCY - 13.75, PCX + 13.75, PCY + 13.75), (PCX - 2.9, PCY - 15.3, PCX + 2.9, PCY - 13.7)], PZ - 0.14, PZ)


# ------------------------------------------------------------------ lawns: kerbs, shrubs
def kerb(x0, y0, x1, y1):
    K.box('kerb', x0, y0, x1, y1, -0.05, 0.2)


def rim_x(y):
    return math.sqrt((RIN - 0.6) ** 2 - y * y)


kerb(L1[0], L1[1], L1[2], L1[1] + 0.3)
kerb(L1[0], L1[3] - 0.3, L1[2], L1[3])
kerb(L1[0], L1[1] + 0.3, L1[0] + 0.3, L1[3] - 0.3)
kerb(L1[2] - 0.3, L1[1] + 0.3, L1[2], L1[3] - 0.3)
kerb(22.6, -15.4, rim_x(-15.1), -15.1)
kerb(22.6, -15.1, 22.9, 35.3)
kerb(-30.6, 35.0, 22.9, 35.3)
kerb(-30.9, 21.0, -30.6, 35.3)
kerb(-rim_x(21.3), 21.0, -30.6, 21.3)
for k, x in enumerate((-30.4, -26.4, -22.4, -18.4, -15.6)):
    for y in (-32.6, -26.4):
        r = 1.0 + 0.15 * math.sin(k * 2.1 + y)
        t = (k + int(y)) % 3
        K.blob(f'shrub{t}', x, y, 0.55 * r, r, 0.85)
        K.blob(f'shrub{(t + 1) % 3}', x + 0.7, y + 0.35, 0.45 * r, 0.72 * r, 0.85)
        K.blob(f'shrub{(t + 2) % 3}', x - 0.6, y - 0.3, 0.42 * r, 0.66 * r, 0.85)
for x, y in ((-24.4, -29.4), (-20.4, -29.5)):
    K.blob('shrub1', x, y, 0.7, 1.25, 0.9)
    K.blob('shrub0', x + 0.9, y + 0.4, 0.55, 0.9, 0.9)


# ------------------------------------------------------------------ the platform: coursed walls, coping, balustrade, stair
sqbox('basej', PCX, PCY, PA, -0.2, PZ - 0.5)
K.band('base', square(PCX, PCY, PA), -0.2, 0.5, 0.3)
coursed('base', square(PCX, PCY, PA), 0.62, PZ - 0.75, pitch=0.6, joint=0.1)
K.band('stone', square(PCX, PCY, PA), PZ - 0.75, PZ - 0.6, 0.25)
sqbox('stonej', PCX, PCY, PA - 0.4, PZ - 0.55, PZ - 0.1)
K.band('stone', square(PCX, PCY, PA - 0.4), PZ - 0.6, PZ + 0.08, 0.8)
x0, x1, y0, y1 = PCX - PA, PCX + PA, PCY - PA, PCY + PA
K.parapet([(x0, y0), (PCX - SW - 0.4, y0)], PZ + 0.08, h=1.0, spacing=1.75, role='stone')
K.parapet([(PCX + SW + 0.4, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], PZ + 0.08, h=1.0, spacing=1.75, role='stone')
for i in range(14):
    K.box('stone', PCX - SW, Y_STAIR + 0.5 * i, PCX + SW, PCY - PA + 0.2, -0.1, (PZ + 0.04) * (i + 1) / 14)    # the top tread 4 cm under the coping, never level with it
for s in (-1, 1):
    xa, xb = sorted((PCX + s * SW, PCX + s * (SW + 0.8)))
    K.prism_x('stone', xa, xb, [(Y_STAIR - 0.3, -0.1), (PCY - PA + 0.2, -0.1), (PCY - PA + 0.2, PZ + 1.0), (PCY - PA - 0.9, PZ + 1.0), (Y_STAIR - 0.3, 0.9)])
    K.box('stone', xa - 0.1, Y_STAIR - 0.5, xb + 0.1, Y_STAIR + 0.1, -0.1, 1.15)


# ------------------------------------------------------------------ the pagoda's own plinth and the steps to its door
sqbox('stone', PCX, PCY, 13.4, PZ - 0.2, PZ + 1.0)
K.band('stone', square(PCX, PCY, 13.4), PZ - 0.2, PZ + 0.25, 0.25)
K.band('stone', square(PCX, PCY, 13.4), PZ + 0.75, PZ + 1.0, 0.3)
for i in range(3):
    K.box('stone', PCX - 2.8, PCY - 13.7 - 1.5 + 0.5 * i, PCX + 2.8, PCY - 13.2, PZ - 0.1, PZ + 0.07 + 0.3 * (i + 1))


# ------------------------------------------------------------------ the seven storeys
STOREYS = [(12.5, 10.0, 9), (11.3, 8.0, 9), (10.2, 7.4, 7), (9.2, 6.9, 7), (8.2, 6.4, 5), (7.2, 6.0, 5), (6.2, 5.6, 5)]
FACES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))


def storey(k, a, H, nb, z0, an):
    """One storey: coursed bays between pilaster strips and corner piers, the architrave, the doorway in
    the middle of every side, and over it the corbelled brick eave stepping out and back in to the next."""
    core = a - 0.4
    wall = H - 2.32
    zt = z0 + wall
    sqbox('joint', PCX, PCY, core, z0 - 0.05, zt + 0.02)
    K.band('brick', square(PCX, PCY, core), z0, z0 + 0.6, 0.55)
    coursed('brick', square(PCX, PCY, core), z0 + 0.72, zt - 0.7)
    w = 3.0 if k == 0 else 1.9 - 0.07 * k
    h = 5.0 if k == 0 else min(3.3, wall - 1.75)
    zd = z0 + 0.6
    c = w + 1.7
    side = (nb - 1) // 2
    us = [c / 2] + [c / 2 + (a - c / 2) * i / side for i in range(1, side)]
    us = us + [-u for u in us]
    for nx, ny in FACES:
        fx, fy = PCX + nx * core, PCY + ny * core
        for u in us:
            K.relief('brick', fx, fy, nx, ny, -0.05, 0.45, [(u - 0.33, zd), (u + 0.33, zd), (u + 0.33, zt - 0.95), (u - 0.33, zt - 0.95)])
            K.relief('brick', fx, fy, nx, ny, -0.05, 0.55, [(u - 0.45, zt - 0.95), (u + 0.45, zt - 0.95), (u + 0.45, zt - 0.7), (u - 0.45, zt - 0.7)])
        doorway(fx, fy, nx, ny, zd, w, h)
        if k == 0 and ny < 0:                                         # the two steps up to the ground storey's door
            K.relief('stone', fx, fy, nx, ny, 0.0, 1.7, [(-2.4, z0 - 0.05), (2.4, z0 - 0.05), (2.4, z0 + 0.3), (-2.4, z0 + 0.3)])
            K.relief('stone', fx, fy, nx, ny, 0.0, 1.1, [(-2.2, z0 + 0.25), (2.2, z0 + 0.25), (2.2, z0 + 0.6), (-2.2, z0 + 0.6)])
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        K.box('brick', PCX + sx * (a + 0.05), PCY + sy * (a + 0.05), PCX + sx * (core - 0.6), PCY + sy * (core - 0.6), zd, zt - 0.95)
        K.box('brick', PCX + sx * (a + 0.15), PCY + sy * (a + 0.15), PCX + sx * (core - 0.7), PCY + sy * (core - 0.7), zt - 0.95, zt - 0.7)
    K.band('brick', square(PCX, PCY, core), zt - 0.7, zt - 0.2, 0.6)
    K.band('brick', square(PCX, PCY, core), zt - 0.2, zt, 0.7)
    sqbox('brick', PCX, PCY, a + 0.2, zt - 0.02, zt + 0.26)
    for nx, ny in FACES:                                              # the saw-tooth course: bricks set on the diagonal
        L = a + 0.2
        n = int(2 * L / 0.7)
        for i in range(n):
            u = -L + (i + 0.5) * 2 * L / n
            K.turned_box('brick', PCX + nx * L - ny * u, PCY + ny * L + nx * u, 0.42, 0.42, zt, zt + 0.26, math.pi / 4)
    for j in range(5):                                                # five rows corbelled out
        sqbox('brick', PCX, PCY, a + 0.45 + 0.22 * j, zt + 0.24 + 0.2 * j, zt + 0.46 + 0.2 * j)
    flare('brick', PCX, PCY, a + 1.4, zt + 1.24, a + 1.62, zt + 1.42)
    sqbox('brick', PCX, PCY, a + 1.62, zt + 1.4, zt + 1.52)
    for j in range(5):                                                # and five stepping back in
        sqbox('brick', PCX, PCY, (a + 1.5) - ((a + 1.5) - (an + 0.3)) * (j + 1) / 5.5, zt + 1.5 + 0.18 * j, zt + 1.7 + 0.18 * j)
    return zt + 2.32


z = PZ + 1.0
for k, (a, H, nb) in enumerate(STOREYS):
    an = STOREYS[k + 1][0] if k + 1 < len(STOREYS) else 2.2
    z = storey(k, a, H, nb, z, an)

# the stepped cap, the finial's base, its lotus, the gourd finial
zc = z + 0.08
for j in range(6):
    sqbox('brick', PCX, PCY, 2.4 - 0.3 * j, zc + 0.3 * j - 0.02, zc + 0.3 * (j + 1))
sqbox('brick', PCX, PCY, 1.15, zc + 1.78, zc + 2.2)
sqbox('brick', PCX, PCY, 1.32, zc + 2.18, zc + 2.36)
lathe('wgLotus', M['wgBrick'], [(0.6 * S, 0.0), (1.15 * S, 0.3 * S), (1.35 * S, 0.55 * S), (1.2 * S, 0.62 * S), (0.55 * S, 0.66 * S)],
      PL.p(PCX, PCY, zc + 2.36), segs=24, smooth=True)
for k in range(12):
    ang = 2 * math.pi * (k + 0.5) / 12
    K.blob('petal', PCX + 1.22 * math.cos(ang), PCY + 1.22 * math.sin(ang), zc + 2.68, 0.3, 1.35)
lathe('wgFinial', M['wgBrick'], [(r * S, q * S) for r, q in ((0.75, 0.0), (1.0, 0.4), (0.75, 0.85), (0.95, 1.4), (0.95, 1.9), (0.6, 2.5), (0.38, 3.1),
                                                           (0.5, 3.45), (0.25, 4.0), (0.33, 4.3), (0.1, 4.9), (0.0, 5.4))], PL.p(PCX, PCY, zc + 2.9), segs=32, smooth=True)


# ------------------------------------------------------------------ the main hall
K.box('stonej', HCX - TW, HCY - TD, HCX + TW, HCY + TD, -0.2, T - 0.4)
K.band('stone', rect(HCX - TW, HCY - TD, HCX + TW, HCY + TD), -0.2, 0.3, 0.2)
coursed('stone', rect(HCX - TW, HCY - TD, HCX + TW, HCY + TD), 0.42, T - 0.55, pitch=0.5, joint=0.1, out=0.08)
K.box('stone', HCX - TW + 0.35, HCY - TD + 0.35, HCX + TW - 0.35, HCY + TD - 0.35, T - 0.45, T - 0.02)
K.band('stone', rect(HCX - TW + 0.35, HCY - TD + 0.35, HCX + TW - 0.35, HCY + TD - 0.35), T - 0.55, T + 0.05, 0.6)
tx0, tx1, ty0, ty1 = HCX - TW + 0.05, HCX + TW - 0.05, HCY - TD + 0.05, HCY + TD - 0.05
K.parapet([(tx0, ty0), (HCX - 3.5, ty0)], T + 0.05, h=0.85, spacing=1.4, role='stone')
K.parapet([(HCX + 3.5, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1), (tx0, ty0)], T + 0.05, h=0.85, spacing=1.4, role='stone')
ys = HCY - TD - 0.25
yf = ys - 5 * 0.45
for i in range(5):
    K.box('stone', HCX - 3.0, yf + 0.45 * i, HCX + 3.0, HCY - TD + 0.3, -0.1, (T + 0.01) * (i + 1) / 5)
for s in (-1, 1):
    xa, xb = sorted((HCX + s * 3.0, HCX + s * 3.6))
    K.prism_x('stone', xa, xb, [(yf - 0.25, -0.1), (HCY - TD + 0.3, -0.1), (HCY - TD + 0.3, T + 0.75), (ys - 0.3, T + 0.75), (yf - 0.25, 0.55)])

hx0, hx1, hy0, hy1 = HCX - HW / 2, HCX + HW / 2, HCY - HD / 2, HCY + HD / 2
COLS = {(round(hx0 + BX * i, 3), y) for i in range(NBX + 1) for y in (hy0, hy1)}
COLS |= {(x, round(hy0 + BY * j, 3)) for j in range(1, NBY) for x in (hx0, hx1)}
for x, y in sorted(COLS):
    column(x, y, T, T + COLH - 0.7, 0.34)
inner = offset_outline(rect(hx0, hy0, hx1, hy1), -0.35)
K.band('dgB', inner, T + COLH - 0.75, T + COLH - 0.36, 0.7)
K.band('dgG', inner, T + COLH - 0.38, T + COLH, 0.7)
bracket_ring(hx0, hy0, hx1, hy1, NBX, NBY, T + COLH, 1.0)
YW = hy0 + 1.5                                                         # the front wall, set back behind the verandah
K.box('lac', hx0 + 0.45, YW, hx1 - 0.45, hy1 - 0.45, T - 0.05, T + COLH + 1.2)
for i in range(NBX):
    x = hx0 + BX * (i + 0.5)
    if i in (0, NBX - 1):                                              # lattice windows on a sill wall in the end bays
        x += 0.2 if i == 0 else -0.2
        lattice(x, YW, 0.0, -1.0, BX - 1.0, T + 1.1, T + COLH - 1.0)
        K.relief('lac', x, YW, 0.0, -1.0, 0.0, 0.42, [(-(BX - 0.8) / 2, T + 0.95), ((BX - 0.8) / 2, T + 0.95), ((BX - 0.8) / 2, T + 1.1), (-(BX - 0.8) / 2, T + 1.1)])
    else:
        lattice(x, YW, 0.0, -1.0, BX - 0.6, T + 0.05, T + COLH - 1.0)
for x in [hx0 + 0.67, hx1 - 0.67] + [hx0 + BX * i for i in range(1, NBX)]:
    K.relief('lac', x, YW, 0.0, -1.0, 0.0, 0.4, [(-0.22, T), (0.22, T), (0.22, T + COLH - 0.7), (-0.22, T + COLH - 0.7)])
K.relief('lac', HCX, YW, 0.0, -1.0, 0.0, 0.36, [(-HW / 2 + 0.45, T + COLH - 1.0), (HW / 2 - 0.45, T + COLH - 1.0), (HW / 2 - 0.45, T + COLH - 0.7), (-HW / 2 + 0.45, T + COLH - 0.7)])
for y in (HCY - 1.5, HCY + 1.5):                                       # the lattice windows in the end wall
    lattice(hx0 + 0.45, y, -1.0, 0.0, BY - 0.8, T + 1.2, T + COLH - 1.2, leaves=2)
ZE = T + COLH + 1.75
K.east_roof('wgHallRoof', M['wgTile'], HCX, HCY, ZE, HW + 4.6, HD + 4.6, HW - HD, 5.6, 1.5, ridge_h=1.3, roll_step=1.0, ends='chiwen', ends_mat=M['wgRidge'],
            gable=0.5, gable_mat=M['wgLacq'])
beasts(HCX, HCY, ZE, HW + 4.6, HD + 4.6, HW - HD, 5.6, 1.5, 0.5, 1.3, 5, 0.24)


# ------------------------------------------------------------------ the drum and bell towers
for k, (cx, cy) in enumerate(TOWERS):
    BH, BHW = 4.6, 3.6
    sqbox('joint', cx, cy, BHW, -0.2, BH - 0.4)
    K.band('brick', square(cx, cy, BHW), -0.2, 0.55, 0.35)
    coursed('brick', square(cx, cy, BHW), 0.67, BH - 0.62)
    K.band('stone', square(cx, cy, BHW), BH - 0.62, BH - 0.45, 0.22)
    sqbox('stone', cx, cy, BHW + 0.32, BH - 0.45, BH)
    for nx, ny in FACES:
        doorway(cx + nx * BHW, cy + ny * BHW, nx, ny, 0.55, 1.8, 2.8, reveal=0.75)
    K.parapet(square(cx, cy, BHW + 0.12), BH, closed=True, h=0.85, spacing=1.2, role='stone')
    PV = 2.7
    pts = {(round(cx - PV + 1.8 * i, 3), y) for i in range(4) for y in (cy - PV, cy + PV)}
    pts |= {(x, round(cy - PV + 1.8 * j, 3)) for j in (1, 2) for x in (cx - PV, cx + PV)}
    for x, y in sorted(pts):
        column(x, y, BH, BH + 3.2 - 0.55, 0.24)
    K.box('lac', cx - 2.3, cy - 2.3, cx + 2.3, cy + 2.3, BH - 0.05, BH + 3.9)
    inner = offset_outline(square(cx, cy, PV), -0.25)
    K.band('dgB', inner, BH + 3.2 - 0.55, BH + 3.2 - 0.27, 0.5)
    K.band('dgG', inner, BH + 3.2 - 0.29, BH + 3.2, 0.5)
    bracket_ring(cx - PV, cy - PV, cx + PV, cy + PV, 3, 3, BH + 3.2, 0.6)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
        fx, fy = cx + nx * 2.3, cy + ny * 2.3
        lattice(fx, fy, nx, ny, 1.4, BH + 0.02, BH + 2.5, leaves=2)
        for u in (-1.8, 1.8):
            lattice(fx - ny * u, fy + nx * u, nx, ny, 1.3, BH + 1.0, BH + 2.5, leaves=2)
    ze = BH + 3.2 + 0.6 * 1.38 + 0.4
    K.east_roof(f'wgTowerRoof{k}', M['wgTile'], cx, cy, ze, 2 * PV + 3.4, 2 * PV + 3.4, 3.0, 3.6, 1.1, ridge_h=0.9, roll_step=0.8, ends='chiwen',
                ends_mat=M['wgRidge'], gable=0.5, gable_mat=M['wgLacq'])
    beasts(cx, cy, ze, 2 * PV + 3.4, 2 * PV + 3.4, 3.0, 3.6, 1.1, 0.5, 0.9, 3, 0.18)


# ------------------------------------------------------------------ the bronze censer on the axis
CX, CY = CEN
K.box('stone', CX - 1.7, CY - 1.7, CX + 1.7, CY + 1.7, -0.1, 0.35)
K.box('stone', CX - 1.3, CY - 1.3, CX + 1.3, CY + 1.3, 0.3, 0.6)
for k in range(3):
    ang = 2 * math.pi * k / 3 + math.pi / 2
    bmesh.ops.create_cone(K.bm('bronze'), cap_ends=True, cap_tris=False, segments=8, radius1=0.17 * S, radius2=0.13 * S, depth=1.0 * S,
                          matrix=Matrix.Translation(PL.p(CX + 0.72 * math.cos(ang), CY + 0.72 * math.sin(ang), 1.1)))
lathe('wgCenser', M['wgBronze'], [(0.35 * S, 0.0), (0.95 * S, 0.12 * S), (1.2 * S, 0.5 * S), (1.22 * S, 0.95 * S), (1.05 * S, 1.2 * S), (1.25 * S, 1.28 * S),
                                  (1.25 * S, 1.42 * S), (0.9 * S, 1.42 * S)], PL.p(CX, CY, 1.35), segs=24, smooth=True)
for s in (-1, 1):                                                      # its two upright handles on the rim
    for yy in (-0.3, 0.16):
        K.box('bronze', CX + s * 1.15 - 0.07, CY + yy, CX + s * 1.15 + 0.07, CY + yy + 0.14, 2.72, 3.3)
    K.box('bronze', CX + s * 1.15 - 0.07, CY - 0.3, CX + s * 1.15 + 0.07, CY + 0.3, 3.25, 3.4)
lathe('wgCenserNeck', M['wgBronze'], [(0.7 * S, 0.0), (0.7 * S, 0.5 * S)], PL.p(CX, CY, 2.75), segs=20)
K.east_roof('wgCenserLid', M['wgBronze'], CX, CY, 3.45, 2.0, 2.0, 0.0, 0.7, 0.3, rolls=False, ridge_h=0.22)
lathe('wgCenserDrum', M['wgBronze'], [(0.38 * S, 0.0), (0.38 * S, 0.42 * S), (0.5 * S, 0.47 * S), (0.0, 0.52 * S)], PL.p(CX, CY, 4.05), segs=16)
K.east_roof('wgCenserLid2', M['wgBronze'], CX, CY, 4.72, 1.3, 1.3, 0.0, 0.5, 0.22, rolls=False, ridge_h=0.16)
K.blob('bronze', CX, CY, 5.35, 0.18, 1.2)


# ------------------------------------------------------------------ trees in groups on the lawns behind and beside, tussocks
def in_tile(fn):
    return lambda x, y: fn(x / S, y / S)


def tree_mask(x, y):
    return max(min(x - 24.5, y + 13.0) / 3.0, (y - 37.5) / 3.0, min(-32.8 - x, y - 23.5) / 3.0)


def avoid(x, y, r):
    return near_building(x / S, y / S, 1.5 + r / S)


wood(land, in_tile(tree_mask), kind='broadleaf', size=0.08, density=1.0, cap=70, seed=47, avoid=avoid, gaps=0.35, edge=0.25)
grass_drifts(land, in_tile(lambda x, y: 0.4 if on_lawn(x, y) else -1.0), size=0.02, density=0.5, cap=120, seed=33,
             avoid=avoid, colours=('#6f9042', '#7b9a4c', '#64873c'))


# ------------------------------------------------------------------ visitors: in the court, on the stair, on the platform, at the hall
def stair_z(y):
    return (PZ + 0.04) * (min(13, max(0, int((y - Y_STAIR) / 0.5))) + 1) / 14


SPOTS = [(-6.5, -22.5, 0.12), (-1.5, -24.5, 0.12), (-8.5, -30.5, 0.12), (0.8, -31.5, 0.12), (-2.5, -37.5, 0.12), (-11.0, -19.5, 0.12),
         (4.0, -18.0, 0.12), (-10.5, -41.0, 0.12), (8.0, -16.0, 0.12), (12.0, -39.5, 0.12), (22.0, -40.0, 0.12), (36.0, -18.0, 0.12),
         (-32.0, -15.0, 0.12), (-35.5, 4.5, 0.12), (-10.0, 32.0, 0.12), (8.0, 32.5, 0.12), (14.0, -32.2, T + 0.05), (19.5, -32.2, T + 0.05),
         (-13.0, -9.5, PZ), (6.0, -10.5, PZ), (-18.5, 2.0, PZ), (12.0, -6.0, PZ), (-1.0, -8.2, PZ)]
SPOTS += [(-5.5, -17.0, stair_z(-17.0)), (-2.6, -15.2, stair_z(-15.2))]
K.people(SPOTS, PL.people_scale(1.5), seed=652)

K.build({'brick': M['wgBrick'], 'joint': M['wgJoint'], 'base': M['wgBase'], 'basej': M['wgBaseJ'], 'stone': M['wgStone'], 'stonej': M['wgStoneJ'],
         'shade': M['wgShade'], 'panel': M['wgPanel'], 'lac': M['wgLacq'], 'lat': M['wgLat'], 'col': M['wgCol'], 'dgG': M['wgDgG'], 'dgB': M['wgDgB'],
         'beast': M['wgBeast'], 'bronze': M['wgBronze'], 'kerb': M['wgKerb'], 'petal': M['wgBrick'],
         'slab0': M['wgSlab0'], 'slab1': M['wgSlab1'], 'slab2': M['wgSlab2'], 'shrub0': M['wgShrub0'], 'shrub1': M['wgShrub1'], 'shrub2': M['wgShrub2']},
        name='wg')
render('wild-goose-pagoda')
