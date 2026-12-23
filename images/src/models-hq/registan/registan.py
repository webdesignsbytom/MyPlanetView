# The Registan in Samarkand in the high-quality look (hq.py, parts.py), laid out in metres with the square's
# open south side towards the camera: Ulugh Beg's madrasa on the left, Tilya-Kori's at the back and Sher-Dor's
# on the right, the two side ones turned a little towards the viewer. Each has its pishtaq, the great portal:
# its face in eight-pointed-star girih mosaic, a band of white lettering on blue across its top, beaded borders
# up its sides, turquoise colonnettes at its corners with little domed turrets over them, the deep pointed arch
# rolled in turquoise and white; in the arch the iwan's mosaic back wall with its marble-framed door, grilled
# window and band of lettering, and the muqarnas hood stepping out over them tier on tier, its cells white and
# turquoise with drops between; over the arch the spandrels, Sher-Dor's with the tiger chasing the white doe
# under the sun with a face, the others with great star rosettes among white scrolls. Beside the portal the
# facade's two storeys of arched cells, each with its turquoise roll, its mosaic, a door or a grille, the
# walls between in square-Kufic banna'i, a frieze of lettering along the top; the flanks with their own cells;
# the minarets at the front corners leaning a little, in banna'i with mosaic bands, lettering under the
# muqarnas gallery, a lantern and cap; Sher-Dor's two fluted turquoise domes and Tilya-Kori's dome on their
# tiled drums with their bands of lettering; little domes over the cells on the roofs. The square paved in
# pale stone with a dark border, a great eight-pointed star in its middle and bands out to the portals, crowds
# on it; lawns, paths and groups of trees round the outside, lamps along the front.
# Run: blender -b --factory-startup -P registan.py -- registan-1024.png 1024 registan.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.0205)
S = PL.S
rng = random.Random(1420)                      # Ulugh Beg's madrasa was finished about 1420

DB, CB, TQ, LT, WH, YE = '#1b2f74', '#2457a8', '#2f9fb8', '#62c3cf', '#f1e8d2', '#dca63a'
BRK, MORT, DARK = '#c99a63', '#e4d6b6', '#6e6a63'


# ------------------------------------------------------------------ pictures for the tilework
def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def grid(w, h):
    return np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)


def fill(img, mask, colour):
    img[mask] = rgb(colour)


def picture(name, img, sx, sz=None, loc=(0.0, 0.0, 0.0), rough=0.42, extend=False, proj='BOX', coat=0.12, vary=0.08):
    """A material showing `img` (rows bottom up, sRGB) on the objects' own coordinates, one picture sx tile
    units across and sz high, shifted by loc (in pictures); the glaze a little uneven over it."""
    h, w, _ = img.shape
    im = bpy.data.images.new(name, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(img, 0.0, 1.0)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    mat = material(name, '#ffffff', rough, coat=coat)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / sx, 1.0 / sx, 1.0 / (sx if sz is None else sz))
    mp.inputs['Location'].default_value = loc
    l.new(obj, mp.inputs['Vector'])
    tx = n.new('ShaderNodeTexImage')
    tx.image, tx.projection, tx.projection_blend = im, proj, 0.2
    tx.extension = 'EXTEND' if extend else 'REPEAT'
    l.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (6.0 * S)
    l.new(obj, nz.inputs['Vector'])
    rg = n.new('ShaderNodeMapRange')
    l.new(nz.outputs['Fac'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = 0.3, 0.7
    rg.inputs['To Min'].default_value, rg.inputs['To Max'].default_value = 1.0 - vary, 1.0 + vary * 0.4
    cm = n.new('ShaderNodeCombineColor')
    for k in range(3):
        l.new(rg.outputs['Result'], cm.inputs[k])
    mx = n.new('ShaderNodeMix')
    mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    l.new(tx.outputs['Color'], mx.inputs[6])
    l.new(cm.outputs['Color'], mx.inputs[7])
    l.new(mx.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


def girih8(pal, k=4, n=512):
    """Eight-pointed stars in white strapwork, kites round each star's heart, lozenges where four meet:
    pal is the field, the stars, their hearts, the strapwork and the lozenges."""
    U, V = grid(n, n)
    x, y = (U * k) % 1.0 - 0.5, (V * k) % 1.0 - 0.5
    ax, ay = np.abs(x), np.abs(y)
    sq, di = np.maximum(ax, ay), (ax + ay) / math.sqrt(2.0)
    star, octa = np.minimum(sq, di), np.maximum(sq, di)
    four = (0.5 - ax) + (0.5 - ay)
    spoke = np.hypot(x, y) * np.abs(np.sin(4.0 * np.arctan2(y, x) - math.pi / 2)) / 4.0
    img = np.empty((n, n, 3))
    img[:] = rgb(pal[0])
    fill(img, star < 0.335, pal[1])
    fill(img, (spoke < 0.012) & (octa > 0.15) & (star < 0.335), pal[3])
    fill(img, octa < 0.15, pal[2])
    fill(img, np.abs(octa - 0.15) < 0.016, pal[3])
    fill(img, np.abs(star - 0.335) < 0.02, pal[3])
    fill(img, four < 0.1, pal[4])
    fill(img, np.abs(four - 0.1) < 0.016, pal[3])
    return img


def bannai(glaze, alt, brick=BRK, mortar=MORT, n=512, rows=32, per=16, seed=0.0):
    """Banna'i: brick laid in stretcher bond, glazed bricks among them making a diamond lattice, a lozenge
    and a ring of them in each diamond; each brick's colour a little different."""
    U, V = grid(n, n)
    row = np.floor(V * rows)
    shift = (row % 2) * 0.5
    cf = U * per + shift
    col = np.floor(cf)
    fu, fv = cf - col, V * rows - row
    cu, cv = ((col + 0.5 - shift) / per) % 1.0, (row + 0.5) / rows
    a, b = ((cu + cv) * 2.0) % 1.0, ((cu - cv) * 2.0) % 1.0
    dd = np.abs(a - 0.5) + np.abs(b - 0.5)
    h = (np.sin(col * 12.9898 + row * 78.233 + seed) * 43758.5453) % 1.0
    img = np.empty((n, n, 3))
    img[:] = rgb(brick)
    img *= (0.9 + 0.16 * h)[..., None]
    fill(img, (np.minimum(a, 1 - a) < 0.05) | (np.minimum(b, 1 - b) < 0.05), glaze)
    fill(img, dd < 0.14, alt)
    fill(img, np.abs(dd - 0.3) < 0.04, glaze)
    fill(img, (fu < 0.05) | (fu > 0.95) | (fv < 0.09) | (fv > 0.91), mortar)
    return img


def kufic(ground, ink, mortar, seed, m=12, n=480):
    """Square Kufic: a motif of glazed bricks turning four ways about its middle, like lettering in a maze."""
    r = random.Random(seed)
    h = m // 2
    q = np.zeros((h, h), bool)
    q[0, :] = True
    q[:, 0] = True
    for i in range(2, h, 2):
        j = r.randint(1, 2)
        while j < h:
            ln = r.randint(2, 4)
            q[i, j:j + ln] = True
            j += ln + r.randint(1, 2)
    for j in range(2, h, 2):
        i = r.randint(1, 3)
        while i < h:
            ln = r.randint(1, 3)
            if r.random() < 0.6:
                q[i:i + ln, j] = True
            i += ln + 1
    full = np.zeros((m, m), bool)
    full[:h, :h] = q
    full[:h, h:] = np.rot90(q, -1)
    full[h:, h:] = np.rot90(q, 2)
    full[h:, :h] = np.rot90(q, 1)
    U, V = grid(n, n)
    ci, cj = np.floor(V * m).astype(int), np.floor(U * m).astype(int)
    fu, fv = U * m - cj, V * m - ci
    img = np.empty((n, n, 3))
    img[:] = rgb(ground)
    fill(img, full[ci, cj], ink)
    fill(img, (fu < 0.07) | (fv < 0.07), mortar)
    return img


def calligraphy(seed, L, H, n=1024, ground=DB, ink=WH, edge=TQ):
    """White lettering on blue, L metres of it and H high: tall alifs, teeth, loops and bowls on a broken
    base line, dots over them, a turquoise edge top and bottom."""
    hgt = max(48, int(n * H / L))
    U, V = grid(n, hgt)
    X, Z = U * L, V * H
    img = np.empty((hgt, n, 3))
    img[:] = rgb(ground)
    fill(img, (V < 0.1) | (V > 0.9), edge)
    r = random.Random(seed)
    b, sw = 0.3 * H, max(0.06 * H, 0.09)
    x = 0.25
    while x < L - 0.4:
        k = r.random()
        if k < 0.36:
            fill(img, (np.abs(X - x) < sw * 0.55) & (Z > b) & (Z < r.uniform(0.66, 0.84) * H), ink)
            x += r.uniform(0.18, 0.32) * H
        elif k < 0.56:
            fill(img, (np.abs(X - x) < sw * 0.6) & (Z > b) & (Z < b + r.uniform(0.12, 0.22) * H), ink)
            x += r.uniform(0.14, 0.24) * H
        elif k < 0.74:
            rx, rz = r.uniform(0.1, 0.16) * H, r.uniform(0.09, 0.13) * H
            e = ((X - x - rx) / rx) ** 2 + ((Z - b - rz) / rz) ** 2
            fill(img, (e < 1.0) & (e > 0.35), ink)
            x += 2 * rx + r.uniform(0.08, 0.16) * H
        elif k < 0.9:
            rx, rz = r.uniform(0.18, 0.28) * H, r.uniform(0.12, 0.17) * H
            e = ((X - x - rx) / rx) ** 2 + ((Z - b) / rz) ** 2
            fill(img, (e < 1.0) & (e > 0.45) & (Z < b + 0.02 * H), ink)
            x += 2 * rx + r.uniform(0.06, 0.12) * H
        else:
            for _ in range(r.randint(1, 2)):
                dx, dz = r.uniform(-0.05, 0.1) * H, r.uniform(0.55, 0.72) * H
                fill(img, np.hypot(X - x - dx, Z - dz) < sw * 0.75, ink)
            x += r.uniform(0.08, 0.15) * H
    run = np.zeros(X.shape, bool)
    x = 0.1
    while x < L:
        ln = r.uniform(0.6, 1.8) * H
        run |= (X > x) & (X < x + ln)
        x += ln + r.uniform(0.12, 0.3) * H
    fill(img, run & (np.abs(Z - b) < sw * 0.5), ink)
    return img


def beads(vertical, n=256):
    """A border's beads along its length: turquoise lengths, white beads, blue between, a yellow bead."""
    t = (np.arange(n) + 0.5) / n
    col = np.empty((n, 3))
    col[:] = rgb(TQ)
    col[t < 0.16] = rgb(WH)
    col[(t > 0.16) & (t < 0.24)] = rgb(DB)
    col[t > 0.92] = rgb(DB)
    col[np.abs(t - 0.58) < 0.07] = rgb(YE)
    return np.repeat(col[:, None, :], 4, axis=1) if vertical else np.repeat(col[None, :, :], 4, axis=0)


def calli_mat(name, z0, h, seed, L=10.0, ground=DB):
    """A band of lettering on whatever lies from z0 (tile units, the objects' own frame) up h metres."""
    return picture(name, calligraphy(seed, L, h, ground=ground), L * S, h * S, loc=(0.0, 0.0, -z0 / (h * S)))


def spandrel(kind, Wi, Hs, half, rise2, seed, n=360):
    """The left spandrel's picture, X 0..Wi from the frame to the arch's crown and Z 0..Hs up from the
    springing, the arch (half-width `half`, rising `rise2`) cut from its lower right: white scrolls with
    turquoise leaves and yellow flowers on blue, and on it Sher-Dor's tiger chasing the doe under the sun
    with a face, or a great ten-pointed star rosette."""
    nh = max(64, int(n * Hs / Wi))
    U, V = grid(n, nh)
    X, Z = U * Wi, V * Hs
    c = max(0.0, (rise2 * rise2 - half * half) / (2 * half))
    rho = half + c

    def arch_z(x):
        s = Wi - np.asarray(x, float)
        return np.where(s < half, np.sqrt(np.maximum(0.0, rho * rho - (s + c) ** 2)), 0.0)

    img = np.empty((nh, n, 3))
    img[:] = rgb(DB)
    r = random.Random(seed)
    for _ in range(int(Wi * Hs / 2.6)):
        sx, sz, R = r.uniform(0, Wi), r.uniform(0, Hs), r.uniform(0.45, 0.85)
        d = np.hypot(X - sx, Z - sz)
        a0 = r.uniform(0, 2 * math.pi)
        fill(img, (np.abs(d - R) < 0.08) & (np.cos(np.arctan2(Z - sz, X - sx) - a0) > -0.35), WH)
        lx, lz = sx + R * math.cos(a0), sz + R * math.sin(a0)
        fill(img, ((X - lx) / 0.3) ** 2 + ((Z - lz) / 0.17) ** 2 < 1.0, TQ)
        if r.random() < 0.5:
            fill(img, d < 0.15, YE)
    if kind == 'tiger':
        x0, tl = Wi * 0.07, 4.2
        zb = float(arch_z(np.linspace(x0 - 0.3, x0 + tl + 1.0, 40)).max()) + 0.35
        zc = zb + 1.75
        body = ((X - x0 - tl / 2) / (tl / 2)) ** 2 + ((Z - zc) / 0.78) ** 2 < 1.0
        legs = np.zeros(X.shape, bool)
        for lx in (0.55, 1.25, tl - 1.2, tl - 0.5):
            legs |= (np.abs(X - x0 - lx) < 0.17) & (Z > zb) & (Z < zc)
        head = np.hypot(X - x0 - tl - 0.3, Z - zc - 0.4) < 0.72
        ears = (np.hypot(X - x0 - tl - 0.05, Z - zc - 1.05) < 0.2) | (np.hypot(X - x0 - tl + 0.45, Z - zc - 0.95) < 0.2)
        dt = np.hypot(X - x0 + 0.2, Z - zc - 0.85)
        tail = (np.abs(dt - 0.85) < 0.12) & (X < x0 + 0.1) & (Z > zc - 0.2)
        tiger = body | legs | head | ears | tail
        fill(img, tiger, '#e39a2b')
        fill(img, tiger & (np.sin((X - x0) * 2 * math.pi / 0.55) > 0.5) & ~head, '#3a2412')
        fill(img, body & (Z < zc - 0.4), '#f4e3b5')
        fill(img, ((X - x0 - tl - 0.65) / 0.3) ** 2 + ((Z - zc - 0.25) / 0.2) ** 2 < 1.0, '#f4e3b5')
        fill(img, np.hypot(X - x0 - tl - 0.42, Z - zc - 0.62) < 0.1, '#2a1a0c')
        x1 = x0 + tl + 1.4                                              # the doe running ahead of it
        zd = float(arch_z(np.linspace(x1, x1 + 2.2, 20)).max()) + 0.3
        doe = ((X - x1 - 0.9) / 0.9) ** 2 + ((Z - zd - 1.0) / 0.42) ** 2 < 1.0
        for lx in (0.35, 1.45):
            doe |= (np.abs(X - x1 - lx) < 0.08) & (Z > zd) & (Z < zd + 1.0)
        doe |= (np.abs(X - x1 - 1.7 - (Z - zd - 1.1) * 0.35) < 0.14) & (Z > zd + 1.0) & (Z < zd + 1.8)
        doe |= ((X - x1 - 2.05) / 0.32) ** 2 + ((Z - zd - 1.85) / 0.2) ** 2 < 1.0
        fill(img, doe, '#f6efe0')
        sx, sz = x0 + tl * 0.42, zc + 1.95                             # the sun with a face, rising from its back
        d = np.hypot(X - sx, Z - sz)
        ang = np.arctan2(Z - sz, X - sx)
        fill(img, (d < 1.35) & (np.cos(12 * ang) > 0.1), '#e8a62c')
        fill(img, d < 0.85, '#f2c230')
        fill(img, (np.hypot(X - sx + 0.28, Z - sz - 0.15) < 0.09) | (np.hypot(X - sx - 0.28, Z - sz - 0.15) < 0.09), '#6b3a12')
        fill(img, (np.abs(d - 0.42) < 0.06) & (Z < sz - 0.12), '#6b3a12')
    else:
        xc, R = Wi * 0.32, Wi * 0.3
        while True:
            zc = float(arch_z(np.linspace(xc - R, xc + R, 30)).max()) + R + 0.2
            if zc + R + 0.2 <= Hs or R < 1.5:
                break
            R *= 0.92
        d = np.hypot(X - xc, Z - zc)
        ang = np.arctan2(Z - zc, X - xc)
        edge = R * (0.7 + 0.3 * np.abs(np.cos(5 * ang)))
        fill(img, d < edge, TQ)
        fill(img, np.abs(d - edge) < 0.1, WH)
        inner = R * 0.6 * (0.6 + 0.4 * np.abs(np.cos(5 * ang + math.pi / 2)) ** 3)
        fill(img, d < inner, YE)
        fill(img, np.abs(d - inner) < 0.08, WH)
        fill(img, d < R * 0.22, CB)
        fill(img, np.abs(d - R * 0.22) < 0.07, WH)
    return img


# ------------------------------------------------------------------ materials
M['rgBannai'] = picture('rgBannai', bannai(DB, TQ), 6.0 * S, rough=0.75, coat=0.0, vary=0.1)
M['rgBannaiM'] = picture('rgBannaiM', bannai(CB, TQ, seed=3.0), 4.2 * S, rough=0.7, coat=0.0, vary=0.1)
M['rgGirihN'] = picture('rgGirihN', girih8((TQ, DB, WH, LT, YE)), 7.2 * S)
M['rgGirihS'] = picture('rgGirihS', girih8((DB, TQ, YE, WH, CB)), 5.6 * S)
M['rgBeadV'] = picture('rgBeadV', beads(True), 1.0, 1.3 * S, vary=0.04)
M['rgBeadH'] = picture('rgBeadH', beads(False), 1.3 * S, 1.0, vary=0.04)
M['rgTQ'] = material('rgTQ', '#2a9cb6', 0.35, vary='#35acc4', vary_scale=40, coat=0.2)
M['rgRopeW'] = material('rgRopeW', '#efe7d3', 0.4, coat=0.1)
M['rgMuqW'] = material('rgMuqW', '#ece3cc', 0.45, coat=0.1)
M['rgMuqT'] = material('rgMuqT', '#3aaac2', 0.4, coat=0.15)
M['rgMuqB'] = material('rgMuqB', '#2a55a3', 0.4, coat=0.15)
M['rgMuqY'] = material('rgMuqY', '#d6a443', 0.45, coat=0.1)
M['rgMarble'] = material('rgMarble', '#d9d3c6', 0.5, vary='#cbc4b4', vary_scale=20, bump=0.1, bump_scale=200)
M['rgDoor'] = material('rgDoor', '#6a4529', 0.7, vary='#5c3b23', vary_scale=60, bump=0.3, bump_scale=400)
M['rgGrille'] = material('rgGrille', '#34435f', 0.6, vary='#3e4d6b', vary_scale=60)
M['rgDome'] = cavity(material('rgDome', '#2aa6bd', 0.3, vary='#3cb8cc', vary_scale=30, coat=0.25), 0.02, 0.55)
M['rgBrass'] = material('rgBrass', '#c8a24a', 0.3, metallic=0.8)
M['rgRoof'] = material('rgRoof', '#b8936b', 0.9, vary='#a9845d', vary_scale=20, bump=0.4, bump_scale=300)
M['rgTrunk'] = material('rgTrunk', '#5d4a37', 0.9)
M['rgLeaf'] = material('rgLeaf', '#4f7f35', 0.85, vary='#5a8a3c', vary_scale=40, bump=0.6, bump_scale=300)
M['rgLeaf2'] = material('rgLeaf2', '#6b9443', 0.85, vary='#759e4a', vary_scale=40, bump=0.6, bump_scale=300)
M['rgPath'] = material('rgPath', '#c4b18f', 0.95, vary='#b5a281', vary_scale=60, bump=0.6, bump_scale=900)
M['rgCut'] = material('rgCut', '#8c7a61', 0.95, vary='#7d6c55', vary_scale=30, bump=0.6, bump_scale=300)
M['rgIron'] = material('rgIron', '#33373b', 0.5, metallic=0.5)
M['rgLampGlass'] = material('rgLampGlass', '#f4ecd6', 0.4)


def lawn(name, base, light, dry):
    """Grass, drier and paler in patches."""
    mat = material(name, base, 0.95, vary=light, vary_scale=14, bump=0.8, bump_scale=900)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (8.0 * S),) * 3
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = 3.0
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    rg = n.new('ShaderNodeMapRange')
    rg.clamp = True
    l.new(nz.outputs['Fac'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = 0.52, 0.68
    rg.inputs['To Max'].default_value = 0.45
    base_ = n['Principled BSDF'].inputs['Base Color']
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    l.new(rg.outputs['Result'], mx.inputs['Factor'])
    l.new(base_.links[0].from_socket, mx.inputs[6])
    mx.inputs[7].default_value = lin(dry)
    l.new(mx.outputs[2], base_)
    return mat


M['rgLawn'] = lawn('rgLawn', '#6c9a44', '#76a34b', '#93a457')


# ------------------------------------------------------------------ the three madrasas' places
FRONT = -50.0                                  # the square's front edge
MIDDLE = -19.0                                 # its great star's middle
SPLAY = math.radians(28.0)                     # the side madrasas turned towards the viewer, so their portals show
MADRASAS = [
    dict(key='ub', at=(-35.0, -17.0), turn=math.pi / 2 - SPLAY, W=52.0, D=15.0, Hw=17.0, Pw=24.0, Hp=35.0, P=4.0, aw=13.0, zs=19.0,
         rise=9.6, bays=2, art='rosette', gir=(CB, DB, YE, WH, TQ), kuf=(BRK, DB, '#b48a5c'), minarets=(3.0, 2.0), domes=()),
    dict(key='sd', at=(35.0, -17.0), turn=-(math.pi / 2 - SPLAY), W=52.0, D=15.0, Hw=17.0, Pw=24.0, Hp=35.0, P=4.0, aw=13.0, zs=16.5,
         rise=9.4, bays=2, art='tiger', gir=(DB, TQ, YE, WH, CB), kuf=(BRK, TQ, '#b48a5c'), minarets=(2.0, 2.6),
         domes=((-16.5, 8.0, 5.2, 5.5), (16.5, 8.0, 5.2, 5.5))),
    dict(key='tk', at=(0.0, 21.0), turn=0.0, W=68.0, D=18.0, Hw=15.0, Pw=22.0, Hp=28.0, P=3.5, aw=12.0, zs=14.5,
         rise=8.8, bays=4, art='rosette', gir=(TQ, DB, WH, YE, CB), kuf=(DB, TQ, '#2a3f86'), minarets=(), domes=((-20.0, 9.5, 7.0, 3.5),)),
]


def local(md, x, y):
    """A point on the square's plan in madrasa md's own frame: u along its facade, v back from it."""
    (cx, cy), t = md['at'], md['turn']
    dx, dy = x - cx, y - cy
    return dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)


def plan_pt(md, u, v):
    (cx, cy), t = md['at'], md['turn']
    return cx + u * math.cos(t) - v * math.sin(t), cy + u * math.sin(t) + v * math.cos(t)


def in_square(x, y, m=0.0):
    """In front of all three madrasas, clear of their portals and arcades by m."""
    ok = True
    for md in MADRASAS:
        u, v = local(md, x, y)
        ok = ok & (v < np.where(np.abs(u) < md['Pw'] / 2 + 1.0 + m, -(md['P'] + m), -(2.0 + m)))
    return ok


# ------------------------------------------------------------------ arches and walls
def arch_pts(uc, w, zs, rise, n=10):
    """A pointed arch's outline from its left springing over its crown to its right springing, (u, z)."""
    h = w / 2
    c = max(0.0, (rise * rise - h * h) / (2 * h))
    rho = h + c
    left = [(uc - h * (1 - i / n), zs + math.sqrt(max(0.0, rho * rho - (h * (1 - i / n) + c) ** 2))) for i in range(n + 1)]
    return left + [(2 * uc - u, z) for u, z in reversed(left[:-1])]


def arch_hw(w, rise, dz):
    """The arch's half-width dz above its springing."""
    h = w / 2
    if dz <= 0:
        return h
    c = max(0.0, (rise * rise - h * h) / (2 * h))
    return max(0.0, math.sqrt(max(0.0, (h + c) ** 2 - dz * dz)) - c)


def ring_pts(uc, z0, w, zs, rise, t):
    """The band t wide round a pointed arch, down both its jambs to z0."""
    outer = [(uc - w / 2 - t, z0)] + arch_pts(uc, w + 2 * t, zs, rise + t) + [(uc + w / 2 + t, z0)]
    inner = [(uc + w / 2, z0)] + list(reversed(arch_pts(uc, w, zs, rise))) + [(uc - w / 2, z0)]
    return outer + inner


class Wall:
    """A wall's face on a madrasa's plan: u along it, d out from it, z up."""

    def __init__(self, K, x, y, nx, ny):
        self.K, self.x, self.y, self.nx, self.ny = K, x, y, nx, ny

    def at(self, u, d):
        return self.x - self.ny * u + self.nx * d, self.y + self.nx * u + self.ny * d

    def relief(self, role, d0, d1, prof):
        self.K.relief(role, self.x, self.y, self.nx, self.ny, d0, d1, prof)

    def rect(self, role, u0, u1, z0, z1, d0, d1):
        self.relief(role, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])

    def panel(self, role, u, z, w, h, d, shape='rect', depth=0.2):
        x, y = self.at(u, d)
        self.K.opening(role, x, y, z, w, h, self.nx, self.ny, shape, depth)


def arcade(wl, u0, u1, z0, z1, n, deep=1.4, doors=True):
    """A storey of n arched cells from u0 to u1 and z0 to z1, `deep` metres deep: the wall in square Kufic
    pierced by pointed arches, a turquoise roll round each, beaded borders between the bays and along the
    top, and in each cell its mosaic and a door with a grille over it, or a tall grille."""
    bw, h = (u1 - u0) / n, z1 - z0
    w, zs = bw * 0.6, z0 + h * 0.46
    rise = min(w * 0.8, z1 - zs - 0.8)
    prof = [(u0, z0)]
    for k in range(n):
        uc = u0 + bw * (k + 0.5)
        prof += [(uc - w / 2, z0)] + arch_pts(uc, w, zs, rise) + [(uc + w / 2, z0)]
    wl.relief('kufic', -0.1, deep, prof + [(u1, z0), (u1, z1), (u0, z1)])
    for k in range(n):
        uc = u0 + bw * (k + 0.5)
        wl.relief('tq', deep - 0.05, deep + 0.14, ring_pts(uc, z0, w, zs, rise, 0.32))
        wl.relief('girihN', -0.05, 0.08, [(uc - w / 2 - 0.2, z0)] + arch_pts(uc, w + 0.4, zs, rise + 0.2) + [(uc + w / 2 + 0.2, z0)])
        if doors:
            zd = max(z0, 0.9)
            dh = (zs - zd) * 1.02
            wl.panel('marble', uc, zd, w * 0.46 + 0.5, dh + 0.3, 0.09, 'rect', 0.14)
            wl.panel('door', uc, zd, w * 0.46, dh, 0.1, 'pointed', 0.2)
            wl.panel('marble', uc, zs + 0.45, w * 0.42 + 0.4, rise * 0.62 + 0.3, 0.09, 'pointed', 0.14)
            wl.panel('grille', uc, zs + 0.6, w * 0.42, rise * 0.62, 0.1, 'pointed', 0.2)
        else:
            wl.panel('marble', uc, z0 + 0.6, w * 0.56 + 0.4, zs - z0 + rise * 0.55, 0.09, 'pointed', 0.14)
            wl.panel('grille', uc, z0 + 0.75, w * 0.56, zs - z0 + rise * 0.55 - 0.3, 0.1, 'pointed', 0.2)
    for k in range(n + 1):
        u = u0 + bw * k
        wl.rect('beadV', u - 0.28, u + 0.28, z0, z1, deep - 0.05, deep + 0.12)
    wl.rect('beadH', u0 - 0.28, u1 + 0.28, z1 - 0.5, z1, deep - 0.05, deep + 0.17)
    if doors:
        wl.rect('marble', u0, u1, -0.3, 0.9, deep - 0.1, deep + 0.3)


def front_range(wl, md, u0, u1, n):
    """A stretch of wall's two storeys of cells, the frieze of lettering over them and the cornice."""
    Hw = md['Hw']
    mid = Hw * 0.48
    arcade(wl, u0, u1, -0.2, mid, n, doors=True)
    arcade(wl, u0, u1, mid, Hw - 2.4, n, doors=False)
    wl.rect('frieze', u0, u1, Hw - 2.4, Hw - 0.5, -0.05, 1.55)
    wl.rect('beadH', u0 - 0.3, u1 + 0.3, Hw - 0.5, Hw + 0.2, -0.05, 1.75)


def pishtaq(K, md):
    """The great portal: the pierced screen in girih standing out P metres, its arch rolled in turquoise and
    white, the frame of lettering and beads, the spandrels' pictures, the corner colonnettes and turrets; in
    the iwan its back wall with door, grille and lettering, and the muqarnas hood."""
    key, Pw, Hp, P, aw, zs, rise = md['key'], md['Pw'], md['Hp'], md['P'], md['aw'], md['zs'], md['rise']
    wl = Wall(K, 0.0, 0.0, 0.0, -1.0)
    wl.relief('girih', -0.1, P, [(-Pw / 2, -0.2), (-aw / 2, -0.2)] + arch_pts(0.0, aw, zs, rise, 14) + [(aw / 2, -0.2), (Pw / 2, -0.2), (Pw / 2, Hp), (-Pw / 2, Hp)])
    wl.relief('girihN', -0.05, 0.08, [(-aw / 2 - 0.3, -0.2)] + arch_pts(0.0, aw + 0.6, zs, rise + 0.3, 14) + [(aw / 2 + 0.3, -0.2)])
    Zm = zs - 1.6                                                      # the muqarnas' foot
    wl.panel('marble', 0.0, 0.9, aw * 0.34 + 0.9, Zm * 0.42 + 0.4, 0.09, 'rect', 0.14)
    wl.panel('door', 0.0, 0.9, aw * 0.34, Zm * 0.42 - 0.9, 0.1, 'pointed', 0.2)
    wl.panel('marble', 0.0, Zm * 0.5 - 0.3, aw * 0.3 + 0.6, Zm * 0.3 + 0.5, 0.09, 'pointed', 0.14)
    wl.panel('grille', 0.0, Zm * 0.5, aw * 0.3, Zm * 0.28, 0.1, 'pointed', 0.2)
    wl.rect('niche', -aw / 2 - 0.3, aw / 2 + 0.3, Zm * 0.84, Zm * 0.97, -0.05, 0.16)
    wl.rect('marble', -aw / 2 - 0.3, aw / 2 + 0.3, -0.3, 0.9, -0.05, 0.6)
    T = 7                                                              # the muqarnas: tiers stepping out as they rise
    dz = (zs + rise - Zm) / T
    for i in range(T):
        zb, zt = Zm + i * dz, Zm + (i + 1) * dz
        hb, ht = arch_hw(aw, rise, zb - zs), arch_hw(aw, rise, zt - zs)
        di = P * (0.3 + 0.62 * (i + 1) / T)
        wl.rect('muqB' if i % 2 else 'muqY', -hb - 0.4, hb + 0.4, zb, zt + 0.01, -0.05, di)
        if ht < 0.4:
            continue
        nc = max(1, int(2 * ht / 1.5))
        cw = 2 * ht / nc
        for j in range(nc):
            wl.panel('muqW' if (i + j) % 2 else 'muqT', -ht + cw * (j + 0.5), zb + 0.08, cw * 0.78, dz * 0.86, di, 'pointed', 0.16)
        for j in range(1, nc):
            x, y = wl.at(-ht + cw * j, di)
            K.blob('muqW', x, y, zb + 0.05, 0.24, 1.3)
    for t, r, mat in ((0.3, 0.34, M['rgTQ']), (1.15, 0.24, M['rgRopeW'])):
        pts = [(-aw / 2 - t, 1.2)] + arch_pts(0.0, aw + 2 * t, zs, rise + t, 16) + [(aw / 2 + t, 1.2)]
        tube(f'{key}Roll{t}', mat, [PL.p(u, -P, z) for u, z in pts], r * S)
    top = Hp - 2.9
    wl.rect('band', -Pw / 2 + 1.0, Pw / 2 - 1.0, top, Hp - 0.8, P - 0.05, P + 0.22)
    wl.rect('beadH', -Pw / 2 - 0.15, Pw / 2 + 0.15, Hp - 0.8, Hp + 0.25, -0.25, P + 0.3)
    Wi = Pw / 2 - 2.3
    for s in (-1, 1):
        wl.rect('beadV', s * (Pw / 2 - 1.0), s * Wi, 1.2, top, P - 0.05, P + 0.2)
        wl.rect('marble', s * (Pw / 2 + 0.2), s * (aw / 2 + 0.3), -0.3, 1.1, P - 0.1, P + 0.35)
    left = arch_pts(0.0, aw + 2.8, zs, rise + 1.4, 16)[:17]
    wl.relief('artL', P - 0.05, P + 0.1, [(-Wi, zs)] + left + [(0.0, top), (-Wi, top)])
    wl.relief('artR', P - 0.05, P + 0.1, [(Wi, zs)] + [(-u, z) for u, z in left] + [(0.0, top), (Wi, top)])
    for s in (-1, 1):
        c = PL.p(s * Pw / 2, -P, 0.0)
        cylinder(f'{key}Col{s}', M['rgBeadV'], 0.55 * S, (Hp + 0.3) * S, (c.x, c.y, c.z - 0.2 * S), segs=20)
        t0 = Hp + 0.15
        cylinder(f'{key}Turret{s}', M['rgGirihS'], 0.95 * S, 2.6 * S, (c.x, c.y, c.z + t0 * S), segs=20)
        lathe(f'{key}TurretRing{s}', M['rgMuqW'], [(1.2 * S, 0.0), (1.2 * S, 0.3 * S), (0.0, 0.3 * S)], (c.x, c.y, c.z + (t0 + 2.45) * S), segs=20)
        lathe(f'{key}TurretCap{s}', M['rgDome'], [(1.1 * S, 0.0), (1.05 * S, 0.5 * S), (0.75 * S, 1.3 * S), (0.3 * S, 1.8 * S), (0.05 * S, 2.0 * S)],
              (c.x, c.y, c.z + (t0 + 2.7) * S), segs=20, smooth=True)
        lathe(f'{key}TurretTop{s}', M['rgBrass'], [(0.08 * S, 0.0), (0.22 * S, 0.25 * S), (0.05 * S, 0.5 * S), (0.03 * S, 1.0 * S)],
              (c.x, c.y, c.z + (t0 + 4.65) * S), segs=10)
    return Wi, top


def minaret(key, u, yy, r0, r1, h, lean=0.0, ldir=(1.0, 0.0), seed=1):
    """A minaret at (u, yy) on its madrasa's plan, the shaft r0 tapering to r1, h tall, leaning `lean` degrees
    towards ldir: an octagonal marble foot, the shaft in banna'i, bands of mosaic edged in white, lettering
    under the muqarnas gallery, its cells round each step, the rail, the lantern and its cap."""
    before = set(bpy.data.objects)
    f = PL.p(u, yy, 0.0)
    base = (f.x, f.y, f.z)
    zs, zg = 2.4, h - 4.4
    rz = lambda z: r0 + (r1 - r0) * (z - zs) / (zg - zs)

    def ring(name, mat, r, z0, z1, segs=40):
        lathe(name, mat, [(r * S, z0 * S), (r * S, z1 * S)], base, segs=segs)

    lathe(f'{key}Foot', M['rgMarble'], [((r0 + 0.6) * S, -0.3 * S), ((r0 + 0.6) * S, (zs - 0.4) * S), ((r0 + 0.25) * S, zs * S), (0.0, zs * S)], base, segs=8)
    lathe(f'{key}Shaft', M['rgBannaiM'], [(r0 * S, (zs - 0.1) * S), (r1 * S, zg * S), (0.0, zg * S)], base, segs=40, smooth=True)
    for k, t in enumerate((0.3, 0.55, 0.78) if h > 25 else (0.5,)):
        zb = zs + (zg - zs) * t
        r = rz(zb + 0.9) + 0.14
        ring(f'{key}Band{k}', M['rgGirihS'], r, zb, zb + 1.8)
        ring(f'{key}BandLo{k}', M['rgMuqW'], r + 0.08, zb - 0.12, zb + 0.12)
        ring(f'{key}BandHi{k}', M['rgMuqW'], r + 0.08, zb + 1.68, zb + 1.92)
    zc0 = zg - 2.3
    ring(f'{key}Text', calli_mat(f'{key}Text', f.z + zc0 * S, 2.0, seed, L=6.0), rz(zc0) + 0.12, zc0, zc0 + 2.0)
    colours = ('rgMuqW', 'rgMuqT', 'rgMuqB', 'rgMuqW')
    cells = {}
    for i in range(4):
        r = r1 + 0.28 * (i + 1)
        z0 = zg - 0.05 + i * 0.7
        lathe(f'{key}Gallery{i}', M[colours[i]], [(r * S, z0 * S), (r * S, (z0 + 0.75) * S), (0.0, (z0 + 0.75) * S)], base, segs=16)
        cr = r * math.cos(math.pi / 16)
        for k in range(16):
            a = 2 * math.pi * (k + 0.5) / 16
            cells.setdefault('rgMuqW' if colours[i] == 'rgMuqT' else 'rgMuqT', []).append(
                (f.x + cr * math.cos(a) * S, f.y + cr * math.sin(a) * S, f.z + (z0 + 0.08) * S, 2 * math.pi * r / 16 * 0.62 * S, 0.58 * S,
                 (math.cos(a), math.sin(a)), 'pointed'))
    for role, specs in cells.items():
        windows(f'{key}Cells{role}', M[role], specs, depth=0.16 * S)
    zt = zg + 2.75
    lathe(f'{key}Rail', M['rgMuqW'], [((r1 + 1.25) * S, zt * S), ((r1 + 1.25) * S, (zt + 0.35) * S), (0.0, (zt + 0.35) * S)], base, segs=32)
    rl = r1 * 0.8
    ring(f'{key}Lantern', M['rgGirihS'], rl, zt + 0.3, zt + 2.3, segs=32)
    specs = []
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        specs.append((f.x + rl * math.cos(a) * S, f.y + rl * math.sin(a) * S, f.z + (zt + 0.6) * S, min(0.9, rl * 0.55) * S, 1.3 * S,
                      (math.cos(a), math.sin(a)), 'pointed'))
    windows(f'{key}LanternOpen', M['rgGrille'], specs, depth=0.2 * S)
    zk = zt + 2.3
    lathe(f'{key}Cap', M['rgDome'], [((rl + 0.35) * S, 0.0), ((rl + 0.35) * S, 0.3 * S), ((rl + 0.1) * S, 0.5 * S), (rl * 0.85 * S, 1.2 * S),
                                     (rl * 0.5 * S, 1.9 * S), (0.12 * S, 2.3 * S)], (f.x, f.y, f.z + zk * S), segs=32, smooth=True)
    lathe(f'{key}Finial', M['rgBrass'], [(0.06 * S, 0.0), (0.3 * S, 0.25 * S), (0.32 * S, 0.45 * S), (0.05 * S, 0.75 * S), (0.04 * S, 1.5 * S)],
          (f.x, f.y, f.z + (zk + 2.25) * S), segs=12)
    if lean:
        ax = Vector((-ldir[1], ldir[0], 0.0)).normalized()
        Lm = Matrix.Translation(f) @ Matrix.Rotation(math.radians(lean), 4, ax) @ Matrix.Translation(-f)
        for ob in set(bpy.data.objects) - before:
            ob.matrix_world = Lm @ ob.matrix_world


def melon(K, key, u, yy, Hw, R, drum, seed):
    """A fluted turquoise dome on the roof at Hw: its square base, the drum in mosaic with its band of
    lettering, a white cornice, the dome bulging over the drum in its ribs, and the brass finial."""
    K.box('bannai', u - R - 0.8, yy - R - 0.8, u + R + 0.8, yy + R + 0.8, Hw - 0.3, Hw + 1.6)
    c = PL.p(u, yy, 0.0)
    za, zb, zc = Hw + 1.5, Hw + 1.5 + drum * 0.42, Hw + 1.5 + drum
    cylinder(f'{key}Drum', M['rgGirihS'], R * 0.97 * S, (zb - za + 0.05) * S, (c.x, c.y, c.z + za * S), segs=64)
    cylinder(f'{key}DrumText', calli_mat(f'{key}DrumText', c.z + zb * S, zc - zb, seed, L=9.0), R * S, (zc - zb) * S, (c.x, c.y, c.z + zb * S), segs=64)
    lathe(f'{key}Cornice', M['rgMuqW'], [((R + 0.35) * S, 0.0), ((R + 0.35) * S, 0.45 * S), (0.0, 0.45 * S)], (c.x, c.y, c.z + (zc - 0.1) * S), segs=64)
    ribs, H = 24, 1.45 * R
    rings = []
    for i in range(23):
        t = i / 22
        rr = max(0.03 * R, R * (1.0 + 0.2 * math.sin(math.pi * t * 1.1)) * (1 - t ** 2.4) ** 0.75)
        ring = []
        for q in range(ribs * 6):
            a = 2 * math.pi * q / (ribs * 6)
            m = 1.0 - 0.06 * (1.0 - abs(math.sin(ribs * a / 2)) ** 0.6) * (1.0 - t) ** 0.5
            ring.append((c.x + rr * m * math.cos(a) * S, c.y + rr * m * math.sin(a) * S, c.z + (zc + 0.3 + H * t) * S))
        rings.append(ring)
    loft(f'{key}Dome', M['rgDome'], rings, smooth=True)
    zt = zc + 0.3 + H
    lathe(f'{key}Finial', M['rgBrass'], [(0.18 * S, -0.2 * S), (0.4 * S, 0.3 * S), (0.45 * S, 0.6 * S), (0.1 * S, 1.0 * S), (0.06 * S, 2.2 * S)],
          (c.x, c.y, c.z + zt * S), segs=12)


# ------------------------------------------------------------------ the ground: the paved square, lawns and paths round it
PATHS = [[(-9.0, -58.0), (-22.0, -64.0), (-38.0, -59.0), (-52.0, -46.0)], [(9.0, -58.0), (22.0, -64.0), (38.0, -59.0), (52.0, -46.0)],
         [(-22.0, 10.0), (-30.0, 16.0), (-40.0, 24.0), (-46.0, 36.0)], [(22.0, 10.0), (30.0, 16.0), (40.0, 24.0), (46.0, 36.0)],
         [(-52.0, -46.0), (-61.0, -30.0), (-67.0, -10.0)], [(52.0, -46.0), (61.0, -30.0), (67.0, -10.0)]]


def seg_d(x, y, pts):
    best = 1e9
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return best


def is_lawn(x, y):
    return (y < FRONT + 2.0 and abs(x) > 24.0) or (y < -55.0 and abs(x) > 9.0) or not bool(in_square(x, y, -3.0))


def paving(n=2048):
    """The square's paving: courses of pale stone slabs, each a little different, and in the square a dark
    border with a line inside it, a great eight-pointed star in the middle with its octagon and spokes, bands
    out to the three portals and the front, and smaller stars in the quarters."""
    U, V = grid(n, n)
    X, Y = (U - 0.5) * 3.0 / S, (V - 0.5) * 3.0 / S
    hsh = lambda a, b: (np.sin(a * 12.9898 + b * 78.233) * 43758.5453) % 1.0
    row = np.floor(Y / 1.15)
    ln = 1.3 + 0.9 * hsh(row, 1.7)
    q = (X + hsh(row, 3.1) * ln) / ln
    idx = np.floor(q)
    tone = hsh(row * 1.3 + 0.7, idx)
    img = np.empty((n, n, 3))
    img[:] = rgb('#dcd1b9')
    fill(img, tone > 0.3, '#d0c4a8')
    fill(img, tone > 0.55, '#cbc2b1')
    fill(img, tone > 0.8, '#d8c6a2')
    fill(img, ((q - idx) * ln < 0.08) | ((Y / 1.15 - row) * 1.15 < 0.08), '#aea38c')
    vs = [local(md, X, Y)[1] for md in MADRASAS]

    def inside(m, front):
        ok = Y > front
        for v in vs:
            ok = ok & (v < m)
        return ok

    R1 = inside(-8.75, FRONT + 0.75)
    fill(img, inside(-7.25, FRONT - 0.75) & ~R1, DARK)
    fill(img, inside(-10.0, FRONT + 2.0) & ~inside(-10.4, FRONT + 2.4), DARK)
    dx, dy = X, Y - MIDDLE
    ax, ay = np.abs(dx), np.abs(dy)
    st = np.minimum(np.maximum(ax, ay), (ax + ay) / math.sqrt(2))
    oc = np.maximum(np.maximum(ax, ay), (ax + ay) / math.sqrt(2))
    rr = np.hypot(dx, dy)
    fill(img, st < 9.5, '#c9a874')
    fill(img, (rr * np.abs(np.sin(4.0 * np.arctan2(dy, dx) - math.pi / 2)) / 4.0 < 0.14) & (oc > 6.0) & (st < 9.5), DARK)
    fill(img, oc < 6.0, '#ddd1b4')
    fill(img, np.abs(st - 9.5) < 0.6, DARK)
    fill(img, np.abs(oc - 6.0) < 0.4, DARK)
    st2 = np.minimum(np.maximum(ax, ay), (ax + ay) / math.sqrt(2))
    fill(img, st2 < 2.6, '#9a8f7c')
    fill(img, np.abs(st2 - 2.6) < 0.3, DARK)
    for md in MADRASAS + [None]:
        tx, ty = plan_pt(md, 0.0, -md['P']) if md else (0.0, -70.0)
        L = math.hypot(tx, ty - MIDDLE)
        ux, uy = tx / L, (ty - MIDDLE) / L
        along = dx * ux + dy * uy
        across = np.abs(dx * uy - dy * ux)
        fill(img, (np.abs(across - 1.6) < 0.32) & (along > 0) & R1 & (st > 10.1), DARK)
    for cx, cy in ((-16.0, -37.0), (16.0, -37.0), (-15.0, -3.0), (15.0, -3.0)):
        bx, by = np.abs(X - cx), np.abs(Y - cy)
        s3 = np.minimum(np.maximum(bx, by), (bx + by) / math.sqrt(2))
        fill(img, s3 < 3.0, '#c9a874')
        fill(img, np.abs(s3 - 3.0) < 0.3, DARK)
        fill(img, np.maximum(np.maximum(bx, by), (bx + by) / math.sqrt(2)) < 1.2, '#ddd1b4')
    return img


M['rgPave'] = picture('rgPave', paving(), 3.0, 3.0, loc=(0.5, 0.5, 0.0), proj='FLAT', extend=True, rough=0.8, coat=0.0, vary=0.06)


def pick(z, nz, x, y):
    x, y = x / S, y / S
    if any(seg_d(x, y, p) < 1.4 for p in PATHS):
        return 2
    return 1 if is_lawn(x, y) else 0


land = ground_tile(lambda x, y: 0.0, [M['rgPave'], M['rgLawn'], M['rgPath'], M['rgCut']], pick, rings=220, segs=720, side=3)
BEFORE = set(bpy.data.objects)


# ------------------------------------------------------------------ the madrasas, each built facing the camera and then turned into its place
for n_md, md in enumerate(MADRASAS):
    key, W, D, Hw, Pw = md['key'], md['W'], md['D'], md['Hw'], md['Pw']
    made = set(bpy.data.objects)
    K = Kit(PL)
    K.box('bannai', -W / 2, 0.0, W / 2, D, -0.3, Hw)
    front = Wall(K, 0.0, 0.0, 0.0, -1.0)
    ends = W / 2 - (3.2 if md['minarets'] else 2.6)
    front_range(front, md, -ends, -Pw / 2 + 0.2, md['bays'])
    front_range(front, md, Pw / 2 - 0.2, ends, md['bays'])
    nf = max(1, round((D - 5.0) / 6.0))
    front_range(Wall(K, -W / 2, 0.0, -1.0, 0.0), md, -(D - 2.2), -3.2, nf)
    front_range(Wall(K, W / 2, 0.0, 1.0, 0.0), md, 3.2, D - 2.2, nf)
    Wi, top = pishtaq(K, md)
    for k, (u, yy, R, drum) in enumerate(md['domes']):
        melon(K, f'{key}Dome{k}', u, yy, Hw, R, drum, 40 + n_md * 5 + k)
    K.box('roof', -W / 2 + 0.12, 0.12, W / 2 - 0.12, D - 0.12, Hw - 0.3, Hw + 0.06)   # the flat clay roof
    if md['minarets']:
        for s, lean in zip((-1, 1), md['minarets']):
            minaret(f'{key}Minaret{s}', s * (W / 2 - 1.0), -1.4, 2.8, 2.2, 34.0, lean, (s, 0.0), seed=60 + n_md * 3 + s)
    else:
        for s in (-1, 1):
            minaret(f'{key}Guldasta{s}', s * (W / 2 - 0.6), -1.0, 1.8, 1.45, Hw + 8.0, 0.0, seed=70 + s)
    for s in (-1, 1):
        minaret(f'{key}Back{s}', s * (W / 2 - 0.4), D - 0.4, 1.5, 1.2, Hw + 4.0, 0.0, seed=80 + n_md * 3 + s)
    half, rise2 = md['aw'] / 2 + 1.4, md['rise'] + 1.4
    art = spandrel(md['art'], Wi, top - md['zs'], half, rise2, 90 + n_md)
    zsp = PL.p(0.0, 0.0, md['zs']).z
    sxp, szp = Wi * S, (top - md['zs']) * S
    mats = {'bannai': M['rgBannai'], 'girihN': M['rgGirihN'], 'girihS': M['rgGirihS'], 'beadV': M['rgBeadV'], 'beadH': M['rgBeadH'], 'tq': M['rgTQ'],
            'marble': M['rgMarble'], 'door': M['rgDoor'], 'grille': M['rgGrille'], 'muqW': M['rgMuqW'], 'muqT': M['rgMuqT'], 'muqB': M['rgMuqB'],
            'muqY': M['rgMuqY'], 'roof': M['rgRoof'],
            'girih': picture(f'rg{key}Girih', girih8(md['gir']), 16.0 * S),
            'kufic': picture(f'rg{key}Kufic', kufic(*md['kuf'], 11 + n_md), 5.4 * S, rough=0.6, coat=0.05),
            'frieze': calli_mat(f'rg{key}Frieze', PL.p(0, 0, Hw - 2.4).z, 1.9, 20 + n_md),
            'band': calli_mat(f'rg{key}Band', PL.p(0, 0, md['Hp'] - 2.9).z, 2.1, 30 + n_md, L=12.0),
            'niche': calli_mat(f'rg{key}Niche', PL.p(0, 0, (md['zs'] - 1.6) * 0.84).z, (md['zs'] - 1.6) * 0.13, 35 + n_md, L=9.0),
            'artL': picture(f'rg{key}ArtL', art, sxp, szp, loc=(1.0, 0.0, -zsp / szp), extend=True, vary=0.04),
            'artR': picture(f'rg{key}ArtR', np.ascontiguousarray(art[:, ::-1]), sxp, szp, loc=(0.0, 0.0, -zsp / szp), extend=True, vary=0.04)}
    K.build(mats, name=key)
    (cx, cy), t = md['at'], md['turn']
    Pm = Matrix.Translation((cx * S, cy * S, 0.0)) @ Matrix.Rotation(t, 4, 'Z')
    for ob in set(bpy.data.objects) - made:
        ob.matrix_world = Pm @ ob.matrix_world


# ------------------------------------------------------------------ trees in groups on the lawns, lamps along the front, the crowds
KS = Kit(PL)


def clear_of_buildings(x, y, m):
    for md in MADRASAS:
        u, v = local(md, x, y)
        if abs(u) < md['W'] / 2 + m and -md['P'] - m < v < md['D'] + m:
            return False
    return True


CROWNS = {'rgLeaf': [], 'rgLeaf2': []}
GROUPS = ((-27.0, -61.0, 6.0), (-50.0, -50.0, 5.0), (27.0, -61.0, 6.0), (50.0, -50.0, 5.0), (-63.0, 0.0, 6.0), (63.0, 0.0, 6.0),
          (-50.0, 24.0, 7.0), (50.0, 24.0, 7.0), (-30.0, 44.0, 6.0), (30.0, 46.0, 6.0))
trees = []
for gx, gy, gr in GROUPS:
    for _ in range(int(gr * gr * 0.9)):
        a, dd = rng.uniform(0, 2 * math.pi), gr * math.sqrt(rng.random())
        tx, ty, cr = gx + dd * math.cos(a), gy + dd * math.sin(a), rng.uniform(2.4, 3.6)
        if (PL.r(tx, ty) > PL.reach - cr - 2.0 or not is_lawn(tx, ty) or not clear_of_buildings(tx, ty, cr + 1.5)
                or any(seg_d(tx, ty, p) < cr * 0.6 + 1.5 for p in PATHS) or any(math.hypot(tx - a2, ty - b2) < 0.7 * (cr + r2) for a2, b2, r2 in trees)):
            continue
        trees.append((tx, ty, cr))
        h = rng.uniform(2.6, 3.6)
        KS.solid('trunk', [(tx + 0.3 * math.cos(k * math.pi / 4), ty + 0.3 * math.sin(k * math.pi / 4)) for k in range(8)], -0.2, h + cr * 0.5)
        key = 'rgLeaf' if rng.random() < 0.6 else 'rgLeaf2'
        CROWNS[key].append((PL.p(tx, ty, h + cr * 0.9), cr * S, 0.85))
        CROWNS[key].append((PL.p(tx + 0.4 * cr * math.cos(a), ty + 0.4 * cr * math.sin(a), h + cr * 1.25), 0.72 * cr * S, 0.85))
for key, blobs in CROWNS.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)
for lx in (-21.0, -10.0, 10.0, 21.0):
    KS.lamp(lx, FRONT - 2.5, 4.2, 'iron')
for md in MADRASAS[:2]:
    for u in (-18.0, 18.0):
        KS.lamp(*plan_pt(md, u, -6.0), 4.2, 'iron')

spots = []


def crowd(cx, cy, sd, n):
    tries = 0
    while n > 0 and tries < n * 60:
        tries += 1
        x, y = rng.gauss(cx, sd), rng.gauss(cy, sd * 0.8)
        if (PL.r(x, y) < PL.reach - 4.0 and bool(in_square(x, y, 1.5)) and not is_lawn(x, y)
                and all((x - a) ** 2 + (y - b) ** 2 > 1.3 ** 2 for a, b in spots)):
            spots.append((x, y))
            n -= 1


for cx, cy, sd, n in ((0.0, 9.0, 4.0, 16), (-24.0, -20.0, 3.5, 13), (24.0, -18.0, 3.5, 13), (-7.0, -28.0, 2.6, 15), (10.0, -10.0, 2.2, 9),
                      (2.0, -42.0, 5.0, 16), (-14.0, -48.0, 4.0, 10), (15.0, -50.0, 4.0, 10), (-14.0, -1.0, 3.0, 6), (-2.0, -18.0, 6.0, 10),
                      (0.0, -60.0, 3.5, 14), (-5.0, -66.0, 2.0, 5), (5.0, -54.0, 2.5, 6)):
    crowd(cx, cy, sd, n)
for p in PATHS[:2]:                                                      # a few strolling on the front lawns' paths
    for t in (0.3, 0.65):
        (x0, y0), (x1, y1) = p[1], p[2]
        spots.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
KS.people(spots, PL.people_scale(exaggerate=1.5), seed=1420)
KS.build({'trunk': M['rgTrunk'], 'iron': M['rgIron'], 'lampGlass': M['rgLampGlass']}, name='scene')

# laid out with the square's open side to the south: turned so it faces the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('registan')
