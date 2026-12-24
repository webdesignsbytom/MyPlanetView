# Kathmandu Durbar Square in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the old royal
# square's Newar pagoda temples, each on its stepped brick plinth edged in stone, a stair up its front between brick
# rails with stone guardian lions on their ends; brick cellas with carved doorways under gilded toranas, latticed
# tikijhya windows on the upper storeys; tiered roofs laid in stepped tile courses with hip rolls, held on carved
# struts with their figures, gilded bells hanging from every eave and corner, gilded finials and the long gilded
# banner down the top roof. The Maju Deval on its nine steps (the square's meeting place, people on its stairs),
# the Trailokya Mohan Narayan, a small Narayan shrine, the tall Taleju on its twelve steps behind; the old palace's
# long brick front with carved bands, rows of latticed windows, a peacock window and projecting bay windows under
# its tiled roof on struts; the nine-storey Basantapur tower; the white Gaddi Baithak with its two-storey colonnade,
# pilasters, arched windows, cornices and balustrades. The square paved in brick courses, stone slabs round the
# temples; pigeons and people.
# Run: blender -b --factory-startup -P kathmandu-durbar.py -- kathmandu-durbar-1024.png 1024 kathmandu-durbar.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land

setup(base=False)
OX, OY = 1.5, 5.0                                                      # the tile's middle, in the plan's metres
PL = Plan(0.042, (OX, OY))
S = PL.S
K = Kit(PL)
RIN = (PLINTH_R - 0.01) / S
rng = random.Random(2313)
FACES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))
LIP = 0.18                                                             # how far each tile course stands out over the one below

# ------------------------------------------------------------------ materials
BRICK = cavity(ashlar('kdBrick', '#a9573e', '#6f3e2d', '#984b33', 0.34, 0.12, S), 0.02, 0.6)
STONE = cavity(material('kdStone', '#a29481', 0.85, vary='#968874', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.05 * S)), 0.02, 0.6)
WOOD = cavity(material('kdWood', '#5b3b29', 0.75, vary='#4f3324', vary_scale=1.0 / (0.4 * S), bump=0.4, bump_scale=1.0 / (0.04 * S)), 0.02, 0.5)
CARVE = cavity(material('kdCarve', '#76513a', 0.8, vary='#664431', vary_scale=1.0 / (0.2 * S), bump=0.7, bump_scale=1.0 / (0.03 * S)), 0.02, 0.5)
TILE = cavity(material('kdTile', '#6c4636', 0.85, vary='#5e3c2e', vary_scale=1.0 / (0.5 * S), bump=0.4, bump_scale=1.0 / (0.06 * S)), 0.02, 0.55)
SHADE = material('kdShade', '#4e3528', 0.9)
WHITE = cavity(material('kdWhite', '#ebe6db', 0.7, vary='#e2dccf', vary_scale=1.0 / (1.0 * S), bump=0.15, bump_scale=1.0 / (0.05 * S)), 0.02, 0.7)
WTRIM = cavity(material('kdWTrim', '#f3efe6', 0.65, vary='#ece7dc', vary_scale=1.0 / (0.8 * S)), 0.02, 0.7)
GLASS = material('kdGlass', '#56646f', 0.3)
LION = cavity(material('kdLion', '#a59a88', 0.85, vary='#988d7b', vary_scale=1.0 / (0.3 * S), bump=0.4, bump_scale=1.0 / (0.04 * S)), 0.02, 0.6)
MATS = {'brick': BRICK, 'stone': STONE, 'wood': WOOD, 'carve': CARVE, 'tile': TILE, 'shade': SHADE, 'white': WHITE, 'wtrim': WTRIM,
        'glass': GLASS, 'lion': LION, 'gold': M['gold'], 'door': WOOD,
        'pigeon': material('kdPigeon', '#858892', 0.7), 'pigeonh': material('kdPigeonHead', '#646b78', 0.6)}
for k, (c, v) in enumerate((('#a0604a', '#945842'), ('#94573f', '#894f39'), ('#aa6a51', '#9e6249'))):
    MATS[f'p{k}'] = material(f'kdPaver{k}', c, 0.9, vary=v, vary_scale=1.0 / (0.4 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
for k, (c, v) in enumerate((('#aba08f', '#a09584'), ('#a19685', '#968b7a'), ('#b4a998', '#a99e8d'))):
    MATS[f's{k}'] = material(f'kdSlab{k}', c, 0.9, vary=v, vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))


# ------------------------------------------------------------------ the ground: the joints between the pavers
class Ground(Land):
    def pick(self, z, nzv, x, y):
        return self.joint


land = Ground(base=lambda x, y: 0.0, grass=('#7a5d4e', '#7a5d4e'), earth='#7a5d4e')
land.joint = land.mat(material('kdJoint', '#7a5c4c', 0.95, vary='#6f5344', vary_scale=1.0 / (2.0 * S)))
land.build()


# ------------------------------------------------------------------ helpers
def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def sq(cx, cy, a):
    return rect(cx - a, cy - a, cx + a, cy + a)


def fpt(cx, cy, nx, ny, d, s):
    """The point d out along the normal (nx, ny) from (cx, cy), and s along the face."""
    return (cx + nx * d - ny * s, cy + ny * d + nx * s)


def subtract(r, o):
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


def beam(bm, a, b, tx, ty, w, t):
    """A plank from a to b ((x, y, z) in metres), w wide along (tx, ty) and t thick."""
    A, B = PL.p(*a), PL.p(*b)
    T = Vector((tx, ty, 0.0)).normalized()
    D = (B - A).normalized()
    Nn = D.cross(T).normalized()
    hw, ht = w * S / 2, t * S / 2
    vs = [bm.verts.new(Q + T * i * hw + Nn * j * ht) for Q in (A, B) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([vs[k] for k in f])


def frustum(bm, cx, cy, rings):
    """A solid through rectangular rings of (half-width x, half-width y, z)."""
    vs = [[bm.verts.new(PL.p(cx + sx * hx, cy + sy * hy, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for hx, hy, z in rings]
    for a_, b_ in zip(vs, vs[1:]):
        for k in range(4):
            bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])


def bar(role, fx, fy, nx, ny, u0, z0, u1, z1, d0, d1):
    K.relief(role, fx, fy, nx, ny, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


# ------------------------------------------------------------------ carved woodwork: doorways, lattice windows, the peacock window, bay windows
def doorway(fx, fy, nx, ny, s, z, w, h):
    """A doorway: its jambs, a lintel and sill with their ears, the two-leaved door set back, a gilded torana over it."""
    bar('shade', fx, fy, nx, ny, s - w / 2 - 0.06, z, s + w / 2 + 0.06, z + h + 0.04, -0.1, 0.1)
    bar('wood', fx, fy, nx, ny, s - 0.05, z + 0.1, s + 0.05, z + h - 0.05, -0.05, 0.16)
    for zz in (z + h * 0.3, z + h * 0.7):
        bar('wood', fx, fy, nx, ny, s - w / 2, zz, s + w / 2, zz + 0.09, -0.05, 0.14)
    for e in (-1.0, 1.0):
        bar('wood', fx, fy, nx, ny, s + e * w / 2, z, s + e * (w / 2 + 0.28), z + h, -0.1, 0.3)
    bar('wood', fx, fy, nx, ny, s - w / 2 - 0.7, z + h, s + w / 2 + 0.7, z + h + 0.3, -0.1, 0.36)
    bar('wood', fx, fy, nx, ny, s - w / 2 - 0.5, z - 0.06, s + w / 2 + 0.5, z + 0.1, -0.1, 0.32)
    R, zt = w / 2 + 0.38, z + h + 0.28
    K.relief('gold', fx, fy, nx, ny, -0.05, 0.33, [(s + R * math.cos(math.pi * k / 14), zt + R * math.sin(math.pi * k / 14)) for k in range(15)])
    K.relief('carve', fx, fy, nx, ny, -0.05, 0.26, [(s + (R - 0.16) * math.cos(math.pi * k / 14), zt + 0.06 + (R - 0.16) * math.sin(math.pi * k / 14)) for k in range(15)])
    x, y = fpt(fx, fy, nx, ny, 0.3, s)
    K.blob('gold', x, y, zt + 0.42 * R, 0.2, 1.3)


def tikijhya(fx, fy, nx, ny, s, z, w, h):
    """A latticed window: the lattice in front of the dark, its frame, a lintel and sill with their ears."""
    bar('shade', fx, fy, nx, ny, s - w / 2 - 0.05, z - 0.02, s + w / 2 + 0.05, z + h + 0.02, -0.1, 0.05)
    m = max(2, round(w / 0.26))
    for k in range(1, m):
        u = s - w / 2 + w * k / m
        bar('carve', fx, fy, nx, ny, u - 0.04, z, u + 0.04, z + h, 0.0, 0.15)
    q = max(2, round(h / 0.26))
    for k in range(1, q):
        zz = z + h * k / q
        bar('carve', fx, fy, nx, ny, s - w / 2, zz - 0.035, s + w / 2, zz + 0.035, 0.0, 0.12)
    for e in (-1.0, 1.0):
        bar('wood', fx, fy, nx, ny, s + e * w / 2, z - 0.02, s + e * (w / 2 + 0.2), z + h + 0.02, -0.1, 0.26)
    bar('wood', fx, fy, nx, ny, s - w / 2 - 0.5, z + h, s + w / 2 + 0.5, z + h + 0.22, -0.1, 0.3)
    bar('wood', fx, fy, nx, ny, s - w / 2 - 0.45, z - 0.2, s + w / 2 + 0.45, z, -0.1, 0.3)


def peacock(fx, fy, nx, ny, s, z, w, h):
    """The palace's peacock window: a wide lattice under a carved fan of radiating ribs, the gilded bird at its heart."""
    tikijhya(fx, fy, nx, ny, s, z, w, h)
    R, zc = w / 2 + 0.25, z + h + 0.2
    K.relief('carve', fx, fy, nx, ny, -0.05, 0.2, [(s + R * math.cos(math.pi * k / 16), zc + R * math.sin(math.pi * k / 16)) for k in range(17)])
    for k in range(1, 8):
        a = math.pi * k / 8
        ca, sa = math.cos(a), math.sin(a)
        K.relief('wood', fx, fy, nx, ny, -0.05, 0.3, [(s + r * ca + e * 0.06 * sa, zc + r * sa - e * 0.06 * ca) for r, e in ((0.4, 1), (R - 0.1, 1), (R - 0.1, -1), (0.4, -1))])
    K.relief('wood', fx, fy, nx, ny, -0.05, 0.3, [(s + (R + 0.12) * math.cos(math.pi * k / 16), zc + (R + 0.12) * math.sin(math.pi * k / 16)) for k in range(17)]
             + [(s + (R - 0.05) * math.cos(math.pi * k / 16), zc + (R - 0.05) * math.sin(math.pi * k / 16)) for k in range(16, -1, -1)])
    x, y = fpt(fx, fy, nx, ny, 0.28, s)
    K.blob('gold', x, y, zc + 0.28, 0.34, 1.1)


def bay(fx, fy, nx, ny, s, z, w, h):
    """A bay window standing out on carved corbels: lattices on its three faces, its own tiled pent roof."""
    tx, ty = -ny, nx
    K.solid('carve', [fpt(fx, fy, nx, ny, d, s + e) for d, e in ((-0.1, -w / 2 - 0.2), (1.0, -w / 2 - 0.2), (1.0, w / 2 + 0.2), (-0.1, w / 2 + 0.2))], z - 0.42, z - 0.05)
    for e in (-1.0, 1.0):
        x, y = fpt(fx, fy, nx, ny, 0.0, s + e * (w / 2 - 0.1))
        K.side_prism('carve', x, y, nx, ny, 0.24, [(-0.1, z - 0.4), (0.85, z - 0.4), (-0.1, z - 1.5)])
    K.solid('wood', [fpt(fx, fy, nx, ny, d, s + e) for d, e in ((-0.1, -w / 2), (0.9, -w / 2), (0.9, w / 2), (-0.1, w / 2))], z - 0.06, z + h + 0.3)
    x, y = fpt(fx, fy, nx, ny, 0.9, s)
    tikijhya(x, y, nx, ny, 0.0, z + 0.25, w - 0.7, h - 0.45)
    for e in (-1.0, 1.0):
        x, y = fpt(fx, fy, nx, ny, 0.45, s + e * w / 2)
        tikijhya(x, y, e * tx, e * ty, 0.0, z + 0.35, 0.36, h - 0.65)
    x, y = fpt(fx, fy, nx, ny, 0.0, s)
    K.side_prism('tile', x, y, nx, ny, w + 0.7, [(-0.1, z + h + 1.15), (1.4, z + h + 0.22), (1.4, z + h + 0.42), (-0.1, z + h + 1.4)])


# ------------------------------------------------------------------ roofs, struts, bells, finials
def roof(cx, cy, ex, ey, ze, tx, ty, rise, n=5):
    """A tiled roof from its eaves (ex, ey half-wide, at ze) up to (tx, ty): courses each standing out over the one
    below, a hip roll down every corner."""
    bm = K.bm('tile')
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        x0, y0, z0 = ex + (tx - ex) * t0, ey + (ty - ey) * t0, ze + rise * t0
        x1, y1, z1 = ex + (tx - ex) * t1, ey + (ty - ey) * t1, ze + rise * t1
        frustum(bm, cx, cy, [(x0 + LIP, y0 + LIP, z0 - 0.3), (x0 + LIP, y0 + LIP, z0 + 0.06), (x1, y1, z1), (max(0.05, x1 - 0.35), max(0.05, y1 - 0.35), z1 - 0.35)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(bm, (cx + sx * (ex + LIP - 0.06), cy + sy * (ey + LIP - 0.06), ze + 0.17), (cx + sx * tx, cy + sy * ty, ze + rise + 0.1), -sy, sx, 0.24, 0.24)


def struts(cx, cy, hx, hy, ex, ey, zw, ze):
    """The carved struts under the eaves: from a bracket on the wall up and out to the eave, a figure carved on each;
    at the corners the bigger diagonal struts with their winged beasts."""
    bm = K.bm('carve')
    for nx, ny in FACES:
        tx, ty = -ny, nx
        L, dw, de = (hy, hx, ex) if nx else (hx, hy, ey)
        fx, fy = cx + nx * dw, cy + ny * dw
        n = max(2, round(2 * L / 1.1))
        for i in range(n):
            s = -L + 0.45 + (2 * L - 0.9) * i / (n - 1)
            a = (*fpt(cx, cy, nx, ny, dw + 0.1, s), zw)
            b = (*fpt(cx, cy, nx, ny, de - 0.5, s * (1.0 + 0.6 / L)), ze - 0.15)
            beam(bm, a, b, tx, ty, 0.3, 0.17)
            bar('wood', fx, fy, nx, ny, s - 0.24, zw - 0.36, s + 0.24, zw + 0.08, -0.05, 0.32)
            for f, r, squat in ((0.42, 0.18, 1.7), (0.68, 0.13, 1.0)):
                K.blob('carve', a[0] + (b[0] - a[0]) * f + nx * 0.1, a[1] + (b[1] - a[1]) * f + ny * 0.1, a[2] + (b[2] - a[2]) * f - 0.08, r, squat)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = (cx + sx * (hx + 0.05), cy + sy * (hy + 0.05), zw + 0.2)
            b = (cx + sx * (ex - 0.6), cy + sy * (ey - 0.6), ze - 0.15)
            beam(bm, a, b, -sy, sx, 0.36, 0.2)
            K.blob('carve', (a[0] + b[0]) / 2 + sx * 0.12, (a[1] + b[1]) / 2 + sy * 0.12, (a[2] + b[2]) / 2 - 0.1, 0.26, 1.3)


def bell(x, y, z, r):
    bm = K.bm('gold')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.035 * S, radius2=0.035 * S, depth=0.34 * S, matrix=Matrix.Translation(PL.p(x, y, z - 0.12)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=r * S, radius2=0.42 * r * S, depth=1.15 * r * S, matrix=Matrix.Translation(PL.p(x, y, z - 0.28 - 0.575 * r)))


def bells(cx, cy, hx, hy, z):
    """Gilded bells hanging all along an eave, bigger ones at its corners."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            bell(cx + sx * (hx - 0.16), cy + sy * (hy - 0.16), z, 0.3)
    for nx, ny in FACES:
        L, d = (hy, hx) if nx else (hx, hy)
        n = max(2, int(2 * L / 1.5))
        for i in range(1, n):
            bell(*fpt(cx, cy, nx, ny, d - 0.16, -L + 2 * L * i / n), z, 0.17)


def finial(cx, cy, z):
    lathe(f'kdGajur{cx:.0f}_{cy:.0f}', M['gold'], [(r * S, q * S) for r, q in ((0.62, 0.0), (0.68, 0.25), (0.36, 0.5), (0.58, 0.85), (0.58, 1.05), (0.26, 1.3),
                                                                             (0.4, 1.55), (0.15, 1.9), (0.23, 2.1), (0.06, 2.6), (0.0, 3.0))], PL.p(cx, cy, z), segs=24, smooth=True)


def pagoda(cx, cy, z0, storeys, doors=3, banner=True):
    """A Newar pagoda: for each storey its brick walls with doorways or lattice windows on every side, a carved cornice
    beam and frieze, the tiled roof over it on its struts, bells on its eaves; a gilded finial and banner on the last."""
    z, tiers = z0, []
    for k, (wh, h, eh, rise) in enumerate(storeys):
        last = k == len(storeys) - 1
        K.box('brick', cx - wh, cy - wh, cx + wh, cy + wh, z - 0.25, z + h)
        if k == 0:
            K.band('stone', sq(cx, cy, wh), z - 0.1, z + 0.32, 0.1)
        K.band('wood', sq(cx, cy, wh), z + h - 0.42, z + h - 0.05, 0.16)
        K.band('carve', sq(cx, cy, wh), z + h - 0.7, z + h - 0.42, 0.09)
        for nx, ny in FACES:
            fx, fy = cx + nx * wh, cy + ny * wh
            if k == 0 and doors:
                w = min(1.15, wh * 0.34) if doors == 3 else min(1.4, wh * 0.5)
                for s in ((-wh * 0.6, 0.0, wh * 0.6) if doors == 3 else (0.0,)):
                    doorway(fx, fy, nx, ny, s, z + 0.32, w, min(2.2, h * 0.6))
            else:
                three = wh > 2.4
                for s in ((-wh * 0.58, 0.0, wh * 0.58) if three else (0.0,)):
                    tikijhya(fx, fy, nx, ny, s, z + max(0.45, h * 0.24), 0.75 if three else 0.95, min(1.4, h * 0.42))
        ze = z + h + 0.05
        top = 0.45 if last else storeys[k + 1][0] - 0.05
        roof(cx, cy, eh, eh, ze, top, top, rise)
        struts(cx, cy, wh, wh, eh, eh, z + max(0.3, h - 2.0), ze)
        bells(cx, cy, eh + LIP, eh + LIP, ze - 0.3)
        tiers.append((ze, rise, eh, top))
        z = ze + rise - 0.25
    finial(cx, cy, z + 0.15)
    if banner:
        # the gilded patāka: from under the finial down the front of every roof, dropping from each eave onto the
        # roof below and hanging free a little under the lowest
        bm = K.bm('gold')

        def over(k, d):
            ze_, rise_, eh_, top_ = tiers[k]
            return ze_ + 0.06 + (rise_ - 0.06) * (eh_ + LIP - d) / (eh_ + LIP - top_) + 0.28

        d = tiers[-1][3] + 0.1
        for k in range(len(tiers) - 1, -1, -1):
            ze_, rise_, eh_, top_ = tiers[k]
            de = eh_ + LIP + 0.08
            beam(bm, (cx, cy - d, over(k, d)), (cx, cy - de, ze_ + 0.3), 1.0, 0.0, 0.5, 0.06)
            low = over(k - 1, de) if k else ze_ - 1.0
            beam(bm, (cx, cy - de, ze_ + 0.36), (cx, cy - de, low), 1.0, 0.0, 0.5, 0.06)
            d = de


# ------------------------------------------------------------------ the stepped plinths, their stairs, rails and guardian lions
def lion(x, y, nx, ny, z):
    """A stone guardian lion sitting on its pedestal, facing out."""
    for f, h, r, squat in ((-0.18, 0.34, 0.36, 0.8), (0.08, 0.56, 0.32, 1.1), (0.14, 0.94, 0.35, 0.95), (0.27, 0.98, 0.29, 1.0), (0.5, 0.92, 0.14, 0.9),
                           (0.3, 0.14, 0.13, 1.6), (-0.42, 0.5, 0.11, 1.8)):
        K.blob('lion', x + nx * f, y + ny * f, z + h, r, squat)


def plinth(cx, cy, steps, a0, a1, rise, stairs=((0.0, -1.0),), sw=1.3):
    """Brick steps narrowing upwards, each edged in stone; a stair cut into the front between brick rails coped in
    stone, a guardian lion on each rail's end."""
    H = steps * rise
    cuts = []
    for nx, ny in stairs:
        p0, p1 = fpt(cx, cy, nx, ny, a1 + 0.09, -(sw + 0.5)), fpt(cx, cy, nx, ny, a0 + 2.0, sw + 0.5)
        cuts.append((min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1])))
    for i in range(steps):
        a = a0 - (a0 - a1) * i / (steps - 1)
        z1 = (i + 1) * rise
        for role, e, zb, zt in (('brick', 0.0, -0.2 if i == 0 else z1 - rise - 0.05, z1 - 0.14), ('stone', 0.07, z1 - 0.16, z1)):
            pieces = [(cx - a - e, cy - a - e, cx + a + e, cy + a + e)]
            if i < steps - 1:
                for o in cuts:
                    pieces = [q for p in pieces for q in subtract(p, o)]
            for x0, y0, x1, y1 in pieces:
                K.box(role, x0, y0, x1, y1, zb, zt)
    for nx, ny in stairs:
        T = 2 * steps
        d_out, d_in = a0 + 0.7, a1 + 0.04
        run = (d_out - d_in) / T
        for j in range(T):
            d0 = d_out - j * run
            K.solid('stone', [fpt(cx, cy, nx, ny, d, s) for d, s in ((d_in, -sw - 0.05), (d0, -sw - 0.05), (d0, sw + 0.05), (d_in, sw + 0.05))], -0.1, H * (j + 1) / T - 0.03)
        for e in (-1.0, 1.0):
            x, y = fpt(cx, cy, nx, ny, 0.0, e * (sw + 0.275))
            K.side_prism('brick', x, y, nx, ny, 0.55, [(d_in - 0.3, -0.1), (d_out + 0.35, -0.1), (d_out + 0.35, 1.0), (d_out - 0.45, 1.0), (d_in, H + 0.75), (d_in - 0.3, H + 0.75)])
            K.side_prism('stone', x, y, nx, ny, 0.67, [(d_out + 0.42, 0.94), (d_out + 0.42, 1.12), (d_out - 0.45, 1.12), (d_in, H + 0.87), (d_in - 0.36, H + 0.87),
                                                       (d_in - 0.36, H + 0.69), (d_in - 0.06, H + 0.69), (d_out - 0.5, 0.94)])
            lx, ly = fpt(cx, cy, nx, ny, d_out - 0.05, e * (sw + 0.275))
            lion(lx, ly, nx, ny, 1.12)
    return H


# ------------------------------------------------------------------ the temples
TEMPLES = []


def temple(cx, cy, steps, a0, a1, rise, storeys, stairs=((0.0, -1.0),), sw=1.3, doors=3):
    TEMPLES.append((cx, cy, a0))
    pagoda(cx, cy, plinth(cx, cy, steps, a0, a1, rise, stairs, sw), storeys, doors)


MAJU = (-12.0, -4.0, 9, 7.4, 4.4, 0.5)
temple(*MAJU, [(3.3, 3.4, 6.0, 3.0), (2.5, 2.0, 4.7, 2.4), (1.8, 1.8, 3.5, 2.9)], stairs=((0.0, -1.0), (1.0, 0.0)), sw=1.5)   # the Maju Deval
temple(-15.0, 19.0, 12, 7.8, 4.4, 0.56, [(3.4, 3.8, 6.6, 3.1), (2.6, 2.5, 5.2, 2.6), (1.9, 2.1, 3.9, 3.2)], sw=1.3)       # the Taleju
temple(8.0, -12.0, 5, 5.2, 3.9, 0.6, [(2.6, 3.0, 4.9, 2.5), (1.95, 1.9, 3.8, 2.1), (1.45, 1.6, 2.8, 2.4)], sw=1.2)         # the Trailokya Mohan Narayan
temple(-23.0, -10.0, 3, 3.2, 2.5, 0.55, [(1.7, 2.5, 3.3, 1.9), (1.25, 1.4, 2.4, 1.9)], sw=0.8, doors=1)                  # a small Narayan shrine

# ------------------------------------------------------------------ the old palace's front
PX0, PX1, PY0, PY1, PH = 0.0, 21.0, 15.0, 23.0, 10.5
PALACE = rect(PX0, PY0, PX1, PY1)
K.box('brick', PX0, PY0, PX1, PY1, -0.2, PH)
K.band('stone', PALACE, -0.2, 0.6, 0.12)
for zb in (3.6, 7.0):
    K.band('wood', PALACE, zb - 0.3, zb + 0.05, 0.18)
    K.band('carve', PALACE, zb - 0.55, zb - 0.3, 0.1)
K.band('wood', PALACE, PH - 0.45, PH - 0.05, 0.18)
for i in range(9):
    x = PX0 + 1.3 + 2.3 * i
    if i == 4:
        doorway(x, PY0, 0.0, -1.0, 0.0, 0.6, 1.5, 2.4)
        peacock(x, PY0, 0.0, -1.0, 0.0, 4.25, 2.2, 1.75)
    else:
        tikijhya(x, PY0, 0.0, -1.0, 0.0, 1.0, 1.1, 1.7)
        if i in (1, 7):
            bay(x, PY0, 0.0, -1.0, 0.0, 7.7, 1.9, 1.5)
        else:
            tikijhya(x, PY0, 0.0, -1.0, 0.0, 4.3, 1.0, 1.6)
            tikijhya(x, PY0, 0.0, -1.0, 0.0, 7.65, 1.0, 1.5)
for y in (PY0 + 1.6, PY0 + 4.0, PY0 + 6.4):
    for zb, h in ((1.0, 1.7), (4.3, 1.6), (7.65, 1.5)):
        tikijhya(PX0, y, -1.0, 0.0, 0.0, zb, 1.0, h)
PCX, PCY, PHX, PHY = (PX0 + PX1) / 2, (PY0 + PY1) / 2, (PX1 - PX0) / 2, (PY1 - PY0) / 2
roof(PCX, PCY, PHX + 1.5, PHY + 1.5, PH + 0.05, PHX + 1.5 - (PHY + 1.5 - 0.3), 0.3, 4.2, n=6)
beam(K.bm('tile'), (PCX - (PHX - PHY + 0.3), PCY, PH + 4.35), (PCX + (PHX - PHY + 0.3), PCY, PH + 4.35), 0.0, 1.0, 0.36, 0.3)
struts(PCX, PCY, PHX, PHY, PHX + 1.5, PHY + 1.5, PH - 2.0, PH + 0.05)

# ------------------------------------------------------------------ the nine-storey Basantapur tower
TX, TY, TW = 25.0, 18.5, 4.2
TSQ = sq(TX, TY, TW)
K.box('brick', TX - TW, TY - TW, TX + TW, TY + TW, -0.2, 14.2)
K.band('stone', TSQ, -0.2, 0.6, 0.12)
for zb in (3.0, 5.8, 8.6, 11.4):
    K.band('wood', TSQ, zb - 0.3, zb + 0.05, 0.18)
    K.band('carve', TSQ, zb - 0.55, zb - 0.3, 0.1)
K.band('wood', TSQ, 13.75, 14.25, 0.26)
for f, (zb, h) in enumerate(((0.95, 1.6), (3.55, 1.6), (6.35, 1.6), (9.15, 1.6), (11.95, 1.35))):
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
        fx, fy = TX + nx * TW, TY + ny * TW
        if f == 3:
            bay(fx, fy, nx, ny, 0.0, zb, 2.0, h)
            for s in (-2.6, 2.6):
                tikijhya(fx, fy, nx, ny, s, zb, 0.9, h)
        else:
            for s in (-2.4, 0.0, 2.4):
                tikijhya(fx, fy, nx, ny, s, zb, 1.0, h)
pagoda(TX, TY, 14.2, [(3.7, 2.7, 5.4, 1.8), (2.9, 2.2, 4.5, 1.5), (2.2, 1.9, 3.5, 1.4), (1.6, 1.6, 2.6, 1.8)], doors=0, banner=False)

# ------------------------------------------------------------------ the Gaddi Baithak: white, neoclassical, its colonnade on the square
GX0, GX1, GY0, GY1 = 19.0, 31.0, -9.0, 3.0
GOUT = rect(GX0, GY0, GX1, GY1)
K.plinth('wtrim', GOUT, h=1.0, out=0.3)
K.box('white', GX0, GY0, GX1, GY1, -0.2, 10.0)
K.cornice('wtrim', GOUT, 5.9, out=0.45, h=0.6)
K.cornice('wtrim', GOUT, 10.6, out=0.8, h=0.9)
K.pilasters(GX0, GY0, GX1, GY0, 5, 1.2, 5.2, w=0.7, out=0.25, role='wtrim')
K.pilasters(GX0, GY0, GX1, GY0, 5, 6.0, 9.6, w=0.6, out=0.22, role='wtrim')
for i in range(5):
    x = GX0 + 12.0 * (i + 0.5) / 5
    K.window(x, GY0, 1.9, 1.1, 2.4, 0.0, -1.0, shape='round', frame='wtrim', glass='glass', sill=True, hood='cornice', bars=False)
    K.window(x, GY0, 6.6, 1.0, 2.2, 0.0, -1.0, shape='round', frame='wtrim', glass='glass', sill=True, hood='cornice', bars=False)
for i in range(5):
    y = GY0 + 12.0 * (i + 0.5) / 5
    K.window(GX0, y, 1.6, 1.2, 2.7, -1.0, 0.0, shape='round', frame='wtrim', glass='glass', sill=False, bars=False)
    K.window(GX0, y, 6.5, 1.1, 2.3, -1.0, 0.0, shape='round', frame='wtrim', glass='glass', sill=True, bars=False)
K.box('wtrim', GX0 - 2.9, GY0 + 0.2, GX0 + 0.1, GY1 - 0.2, -0.2, 1.25)                     # the portico's floor
for j in range(4):
    K.box('wtrim', GX0 - 2.9 - 0.45 * (j + 1), GY0 + 3.6, GX0 - 2.88 - 0.45 * j, GY1 - 3.6, -0.2, 1.25 - 0.28 * (j + 1))
K.colonnade(GX0 - 2.1, GY0 + 0.6, GX0 - 2.1, GY1 - 0.6, 8, 1.25, 3.8, 0.3, WTRIM, cap_mat=WTRIM, name='kdColLow')
K.box('wtrim', GX0 - 2.7, GY0 + 0.2, GX0 + 0.05, GY1 - 0.2, 5.0, 5.95)                     # the entablature and the gallery's floor
K.parapet([(GX0 - 2.45, GY0 + 0.5), (GX0 - 2.45, GY1 - 0.5)], 5.95, h=0.9, spacing=0.45, role='wtrim')
K.colonnade(GX0 - 2.1, GY0 + 0.6, GX0 - 2.1, GY1 - 0.6, 8, 5.95, 3.65, 0.26, WTRIM, cap_mat=WTRIM, name='kdColHigh')
K.box('wtrim', GX0 - 2.7, GY0 + 0.2, GX0 + 0.05, GY1 - 0.2, 9.6, 10.55)
K.box('wtrim', GX0 - 3.0, GY0 + 0.05, GX0 + 0.05, GY1 - 0.05, 10.55, 10.8)
K.parapet([(GX0 + 0.3, GY0 - 0.4), (GX1 + 0.4, GY0 - 0.4), (GX1 + 0.4, GY1 + 0.4), (GX0 + 0.3, GY1 + 0.4)], 10.58, h=0.9, spacing=0.6, role='wtrim')
K.parapet([(GX0 - 2.75, GY0 + 0.4), (GX0 - 2.75, GY1 - 0.4)], 10.78, h=0.9, spacing=0.6, role='wtrim')

# ------------------------------------------------------------------ the paving: brick courses, stone slabs round the temples
HOLES = [(cx - a0 - 1.3, cy - a0 - 1.3, cx + a0 + 1.3, cy + a0 + 1.3) for cx, cy, a0 in TEMPLES]
HOLES += [(PX0 - 0.15, PY0 - 0.15, PX1 + 0.15, PY1 + 0.15), (TX - TW - 0.15, TY - TW - 0.15, TX + TW + 0.15, TY + TW + 0.15),
          (GX0 - 4.8, GY0 - 0.4, GX1 + 0.4, GY1 + 0.4)]


def lay(piece, role, z1):
    x0, y0, x1, y1 = piece
    if x1 - x0 < 0.2 or y1 - y0 < 0.2:
        return
    poly = clip_to_plinth(rect(x0, y0, x1, y1), margin=0.4, center=(OX, OY), radius=RIN)
    if len(poly) >= 3:
        K.solid(role, poly, -0.05, z1)


PW, PD, J = 1.2, 0.55, 0.07
for r in range(int(2 * RIN / PD) + 2):
    y0 = OY - RIN + r * PD
    off = (r % 2) * PW / 2
    for c in range(-1, int(2 * RIN / PW) + 2):
        x0 = OX - RIN + c * PW + off
        if math.hypot(x0 + PW / 2 - OX, y0 + PD / 2 - OY) > RIN + 1.0:
            continue
        pieces = [(x0 + J / 2, y0 + J / 2, x0 + PW - J / 2, y0 + PD - J / 2)]
        for o in HOLES:
            pieces = [q for p in pieces for q in subtract(p, o)]
        role, z1 = f'p{rng.randrange(3)}', 0.1 + rng.uniform(-0.015, 0.015)
        for p in pieces:
            lay(p, role, z1)
for cx, cy, a0 in TEMPLES:
    inner, outer, pitch = a0 + 0.05, a0 + 1.3, 1.25
    n = int(2 * outer / pitch) + 1
    for i in range(n):
        for j in range(n):
            x0, y0 = cx - outer + i * pitch, cy - outer + j * pitch
            piece = (x0 + 0.04, y0 + 0.04, min(x0 + pitch - 0.04, cx + outer), min(y0 + pitch - 0.04, cy + outer))
            role, z1 = f's{rng.randrange(3)}', 0.13 + rng.uniform(-0.015, 0.015)
            for p in subtract(piece, (cx - inner, cy - inner, cx + inner, cy + inner)):
                lay(p, role, z1)

# ------------------------------------------------------------------ pigeons and people
for fx_, fy_, n in ((-2.0, -17.0, 26), (14.0, 4.0, 18), (-26.0, 3.0, 16), (2.0, 9.0, 12)):
    for _ in range(n):
        x, y, a = fx_ + rng.uniform(-3.0, 3.0), fy_ + rng.uniform(-2.2, 2.2), rng.uniform(0.0, 2 * math.pi)
        K.blob('pigeon', x, y, 0.32, 0.24, 0.75)
        K.blob('pigeonh', x + 0.22 * math.cos(a), y + 0.22 * math.sin(a), 0.5, 0.12, 1.0)
def on_stair(cx, cy, nx, ny, steps, a0, a1, rise, d, s):
    """A spot on a tread of a plinth's stair, d out from the temple's middle and s across."""
    T, d_out = 2 * steps, a0 + 0.7
    j = min(T - 1, int((d_out - d) / ((d_out - a1 - 0.04) / T)))
    return (*fpt(cx, cy, nx, ny, d, s), steps * rise * (j + 1) / T - 0.03)


SPOTS = [on_stair(MAJU[0], MAJU[1], nx, ny, *MAJU[2:], d, s) for nx, ny, d, s in ((0.0, -1.0, 7.5, -0.8), (0.0, -1.0, 6.5, 0.7), (0.0, -1.0, 5.4, -0.4),
                                                                                    (1.0, 0.0, 7.1, 0.6), (1.0, 0.0, 5.9, -0.7))]
SPOTS +=[(x, y, 0.1) for x, y in ((-4.0, -21.0), (2.0, -24.0), (-18.0, -20.0), (13.0, -1.0), (-2.0, 5.0), (19.0, -16.0), (-27.0, 4.0), (5.0, 9.0),
                                    (-8.0, 10.0), (12.0, 11.5), (3.5, -2.0), (-21.0, 9.0), (16.0, -5.0), (25.0, -14.0), (8.5, -20.5), (-30.0, -2.0))]
K.people(SPOTS, PL.people_scale(1.5), seed=2313)

K.build(MATS, name='kd')
render('kathmandu-durbar')
