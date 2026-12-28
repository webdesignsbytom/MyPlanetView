# The Abbey of St Gall in the high-quality look (hq.py, parts.py), laid out in metres and seen from the
# Klosterhof: the Baroque abbey cathedral of 1755-1766 and the abbey's three wings round their court
# behind it. Every window and door is cut into its wall for real (the walls are carved by booleans): the
# glass and the door leaves sit back in their reveals behind grey-green sandstone frames with keystones,
# sills and glazing bars. The long nave and choir in pale plaster on a sandstone plinth, between giant
# pilasters with bases and capitals, each bay with its tall round-arched window and the oval one over
# it, the architrave, frieze and modillion cornice; the rotunda bulging out in the middle, its pilasters,
# windows and the portal between columns under a segmental pediment with statues, its bell-shaped roof
# in tile courses with ox-eye dormers and its lantern; the hipped roofs of nave and choir in tile courses
# with hip and ridge rolls and two rows of dormers. The east front: two towers, each stage with its
# corner pilasters and cornice, the clocks with their dials, gilt rings, hour marks and hands, the belfry
# arches with louvres, the octagonal attic with urns at the corners, the green copper onion dome with its
# ribs, the open lantern, the second onion, the ball and the cross; the convex centre between them with
# its portal, tall window and oval, and the curved gable with its niche and statues. Behind, the abbey's
# wings with the library: plastered walls, their windows and tiled hipped roofs with dormers. The paved
# Klosterhof with granite bands, lamps, a few trees and people.
# Run: blender -b --factory-startup -P st-gall.py -- st-gall-1024.png 1024 st-gall.blend [samples]
import itertools, os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import import_model, stand_sourced
from parts import *

setup()
rng = random.Random(1766)
PL = Plan(0.0262, origin=(51.6, -2.0))
S = PL.S
UID = itertools.count()
BEFORE = set(bpy.data.objects)


def nm(prefix):
    return f'sg{prefix}{next(UID)}'


M['sgRender'] = cavity(material('sgRender', '#f0eadb', 0.74, vary='#e6dfcc', vary_scale=14, bump=0.04), 0.02, 0.45)
M['sgTrim'] = cavity(material('sgTrim', '#a4ab95', 0.66, vary='#969d87', vary_scale=16, bump=0.08, bump_scale=200), 0.02, 0.45)
M['sgReveal'] = material('sgReveal', '#8b917d', 0.8, vary='#828875', vary_scale=20)
M['sgGlass'] = material('sgGlass', '#475b6d', 0.4, vary='#526679', vary_scale=6)
M['sgSash'] = material('sgSash', '#d9dcd5', 0.6)
M['sgTile'] = cavity(banded(material('sgTile', '#a7573f', 0.72, vary='#954a33', vary_scale=10, bump=0.1, bump_scale=300), 'Z', 140.0, strength=0.22), 0.02, 0.5)
M['sgRidge'] = material('sgRidge', '#ad5c43', 0.7, vary='#a05238', vary_scale=20)
M['sgCopper'] = cavity(banded(material('sgCopper', '#62a088', 0.5, vary='#558f79', vary_scale=12, metallic=0.25), 'Z', 90.0, strength=0.18), 0.02, 0.5)
M['sgDial'] = material('sgDial', '#26375c', 0.45)
M['sgLouvre'] = material('sgLouvre', '#5a4a36', 0.8)
M['sgStatue'] = material('sgStatue', '#e9e3d5', 0.72, vary='#ddd6c6', vary_scale=20)
M['sgPave'] = ashlar('sgPave', '#d9d4c9', '#bab3a5', '#e1dcd2', 2.2, 1.5, S)
M['sgBand'] = material('sgBand', '#b3afa6', 0.75, vary='#aaa69c', vary_scale=40)
M['sgLamp'] = material('sgLamp', '#3c3b38', 0.5, metallic=0.5)
M['sgLampGlass'] = material('sgLampGlass', '#f4ecd2', 0.3)

ROLES = {'render': M['sgRender'], 'trim': M['sgTrim'], 'reveal': M['sgReveal'], 'glass': M['sgGlass'], 'sash': M['sgSash'], 'shadow': M['shadow'],
         'door': M['door'], 'tile': M['sgTile'], 'ridge': M['sgRidge'], 'copper': M['sgCopper'], 'gold': M['gold'], 'dial': M['sgDial'],
         'louvre': M['sgLouvre'], 'lamp': M['sgLamp'], 'lampGlass': M['sgLampGlass'], 'iron': M['iron']}
ORDER = list(ROLES)
K = Kit(PL)


# ------------------------------------------------------------------ shapes of openings, as (u along the wall, z up) from their foot
def shape(kind, w, h, n=12):
    """An opening's outline from its foot's right corner up, over its head and down to its left corner."""
    if kind == 'rect':
        return [(w / 2, 0.0), (w / 2, h), (-w / 2, h), (-w / 2, 0.0)]
    if kind == 'round':
        c = h - w / 2
        return [(w / 2, 0.0)] + [(w / 2 * math.cos(math.pi * k / n), c + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-w / 2, 0.0)]
    if kind == 'seg':
        rise = 0.2 * w
        r = (w * w / 4 + rise * rise) / (2 * rise)
        a = math.asin(w / 2 / r)
        return [(w / 2, 0.0)] + [(r * math.sin(a - 2 * a * k / n), h - r + r * math.cos(a - 2 * a * k / n)) for k in range(n + 1)] + [(-w / 2, 0.0)]
    # an oval (or a circle): all the way round
    return [(w / 2 * math.cos(2 * math.pi * k / (2 * n)), h / 2 + h / 2 * math.sin(2 * math.pi * k / (2 * n))) for k in range(2 * n)]


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


# ------------------------------------------------------------------ walls with their openings cut out for real
class Carve:
    """A wall mass with its openings cut into it by a boolean: its solids, and cutters whose sides become
    the reveals and whose back face the glass, the door leaf or the dark of a belfry, set back in the wall."""

    def __init__(self, name):
        self.name = name
        self.bm, self.cut = bmesh.new(), bmesh.new()

    @staticmethod
    def prism(bm, front, back, role, back_role=None):
        fv = [bm.verts.new(PL.p(*q)) for q in front]
        bv = [bm.verts.new(PL.p(*q)) for q in back]
        n = len(fv)
        f = bm.faces.new(fv)
        f.material_index = ORDER.index(role)
        f = bm.faces.new(list(reversed(bv)))
        f.material_index = ORDER.index(back_role or role)
        for k in range(n):
            j = (k + 1) % n
            f = bm.faces.new((fv[j], fv[k], bv[k], bv[j]))
            f.material_index = ORDER.index(role)

    def solid(self, role, outline, z0, z1):
        self.prism(self.bm, [(x, y, z0) for x, y in outline], [(x, y, z1) for x, y in outline], role)

    def box(self, role, x0, y0, x1, y1, z0, z1):
        self.solid(role, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

    def relief(self, role, x, y, nx, ny, d0, d1, prof):
        self.prism(self.bm, [(*at(x, y, nx, ny, u, d1), z) for u, z in prof], [(*at(x, y, nx, ny, u, d0), z) for u, z in prof], role)

    def lathe(self, role, cx, cy, z0, prof, segs, phase=0.0):
        bm = self.bm
        rings = [[bm.verts.new(PL.p(cx + r * math.cos(phase + 2 * math.pi * k / segs), cy + r * math.sin(phase + 2 * math.pi * k / segs), z0 + z))
                  for k in range(segs)] for r, z in prof]
        for a, b in zip(rings, rings[1:]):
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k])).material_index = ORDER.index(role)
        bm.faces.new(list(reversed(rings[0]))).material_index = ORDER.index(role)
        bm.faces.new(rings[-1]).material_index = ORDER.index(role)

    def hole(self, x, y, z, pts, nx, ny, depth, back='glass', side='reveal', out=1.2):
        self.prism(self.cut, [(*at(x, y, nx, ny, u, out), z + v) for u, v in pts], [(*at(x, y, nx, ny, u, -depth), z + v) for u, v in pts], side, back)

    def build(self, smooth=None):
        mats = [ROLES[r] for r in ORDER]
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        if self.cut.faces:
            bmesh.ops.recalc_face_normals(self.cut, faces=self.cut.faces)
            cm = bpy.data.meshes.new(self.name + 'Cut')
            self.cut.to_mesh(cm)
            for m in mats:
                cm.materials.append(m)
            cob = bpy.data.objects.new(self.name + 'Cut', cm)
            bpy.context.scene.collection.objects.link(cob)
            mod = ob.modifiers.new('openings', 'BOOLEAN')
            mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'EXACT', cob
            mod.material_mode = 'INDEX'
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
            ob.modifiers.clear()
            old = ob.data
            ob.data = new
            bpy.data.meshes.remove(old)
            bpy.data.objects.remove(cob)
            bpy.data.meshes.remove(cm)
        if smooth:
            ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons))
            ob.data.set_sharp_from_angle(angle=math.radians(smooth))
        self.bm.free()
        self.cut.free()
        return ob


# ------------------------------------------------------------------ the parts on a wall
def band(role, x, y, nx, ny, d0, d1, z, outer, inner):
    """A frame round an opening, open at its foot: the band between two outlines from shape()."""
    K.relief(role, x, y, nx, ny, d0, d1, [(u, z + v) for u, v in outer] + [(u, z + v) for u, v in reversed(inner)])


def ring(role, x, y, nx, ny, d0, d1, zc, ro_w, ro_h, ri_w, ri_h, n=12):
    """A frame all round an oval, as its two halves."""
    for s in (1, -1):
        o = [(s * ro_w / 2 * math.sin(math.pi * k / n), zc - ro_h / 2 * math.cos(math.pi * k / n)) for k in range(n + 1)]
        i = [(s * ri_w / 2 * math.sin(math.pi * k / n), zc - ri_h / 2 * math.cos(math.pi * k / n)) for k in range(n + 1)]
        K.relief(role, x, y, nx, ny, d0, d1, o + list(reversed(i)))


def glazing(x, y, nx, ny, z, w, h, depth, kind):
    """The glazing bars standing out of the glass at the back of the reveal: a mullion and transoms."""
    d0, d1 = -depth - 0.05, -depth + 0.07
    if kind == 'oval':
        K.relief('sash', x, y, nx, ny, d0, d1, rect(-0.06, z - 0.05, 0.06, z + h + 0.05))
        K.relief('sash', x, y, nx, ny, d0, d1, rect(-w / 2 - 0.05, z + h / 2 - 0.06, w / 2 + 0.05, z + h / 2 + 0.06))
        return
    K.relief('sash', x, y, nx, ny, d0, d1, rect(-0.065, z - 0.05, 0.065, z + h + 0.05))
    n = max(2, round(h / 1.35))
    for k in range(1, n):
        v = z + h * k / n
        K.relief('sash', x, y, nx, ny, d0, d1, rect(-w / 2 - 0.08, v - 0.06, w / 2 + 0.08, v + 0.06))


def win(g, x, y, nx, ny, z, w, h, kind='round', depth=0.75, f=0.36, proud=0.26, key=True, sill=True, hood=False):
    """A window cut into the wall: the glass set back behind its reveal, glazing bars, a sandstone frame of
    two fasciae standing proud, its keystone, its sill, and a hood when asked."""
    g.hole(x, y, z, shape(kind, w, h), nx, ny, depth)
    glazing(x, y, nx, ny, z, w, h, depth, kind)
    if kind == 'oval':
        ring('trim', x, y, nx, ny, -0.1, proud, z + h / 2, w + 2 * f, h + 2 * f, w - 0.06, h - 0.06)
        ring('trim', x, y, nx, ny, -0.1, proud * 0.55, z + h / 2, w + 2 * f + 0.4, h + 2 * f + 0.4, w + 2 * f - 0.05, h + 2 * f - 0.05)
        if key:
            for s in (1, -1):
                K.relief('trim', x, y, nx, ny, -0.1, proud + 0.14, [(-0.28, z + (h if s > 0 else 0.0) + s * (f - 0.1)), (0.28, z + (h if s > 0 else 0.0) + s * (f - 0.1)),
                                                                     (0.36, z + (h if s > 0 else 0.0) + s * (f + 0.32)), (-0.36, z + (h if s > 0 else 0.0) + s * (f + 0.32))])
        return
    band('trim', x, y, nx, ny, -0.1, proud, z - 0.1, shape(kind, w + 2 * f, h + f + 0.1), shape(kind, w - 0.06, h + 0.07))
    band('trim', x, y, nx, ny, -0.1, proud * 0.55, z - 0.1, shape(kind, w + 2 * f + 0.4, h + f + 0.3), shape(kind, w + 2 * f - 0.05, h + f + 0.07))
    top = z + h + f
    if key:
        K.relief('trim', x, y, nx, ny, -0.1, proud + 0.16, [(-0.3, top - f - 0.25), (0.3, top - f - 0.25), (0.42, top + 0.3), (-0.42, top + 0.3)])
    if sill:
        hw = w / 2 + f + 0.2
        K.relief('trim', x, y, nx, ny, -0.1, proud + 0.22, rect(-hw, z - 0.45, hw, z - 0.02))
        for s in (-1, 1):
            K.relief('trim', x, y, nx, ny, -0.1, proud + 0.08, [(s * (hw - 0.55), z - 0.44), (s * (hw - 0.12), z - 0.44), (s * (hw - 0.22), z - 0.95), (s * (hw - 0.45), z - 0.95)])
    if hood:
        hw = w / 2 + f + 0.5
        K.relief('trim', x, y, nx, ny, -0.1, proud + 0.3, rect(-hw, top + 0.35, hw, top + 0.6))
        K.relief('trim', x, y, nx, ny, -0.1, proud + 0.45, rect(-hw - 0.15, top + 0.6, hw + 0.15, top + 0.82))


def door(g, x, y, nx, ny, z, w, h, depth=1.0, f=0.45, proud=0.32):
    """A doorway cut into the wall: the leaves set back with their raised panels, the fanlight in its head
    with radiating bars, the frame of two fasciae and a keystone."""
    g.hole(x, y, z, shape('round', w, h), nx, ny, depth, back='door')
    spring = h - w / 2
    d0, d1 = -depth - 0.05, -depth + 0.08
    for s in (-1, 1):
        for za, zb in ((0.3, spring * 0.42), (spring * 0.48, spring - 0.25)):
            K.relief('door', x, y, nx, ny, d0, d1, rect(s * 0.14, z + za, s * (w / 2 - 0.18), z + zb) if s > 0 else rect(s * (w / 2 - 0.18), z + za, s * 0.14, z + zb))
    K.relief('shadow', x, y, nx, ny, d0, -depth + 0.03, rect(-0.04, z, 0.04, z + spring))
    K.relief('sash', x, y, nx, ny, d0, d1, rect(-w / 2 - 0.05, z + spring - 0.1, w / 2 + 0.05, z + spring + 0.1))
    r = w / 2 - 0.12
    K.relief('glass', x, y, nx, ny, d0, -depth + 0.04, [(r * math.cos(math.pi * k / 12), z + spring + 0.1 + r * math.sin(math.pi * k / 12)) for k in range(13)])
    for k in range(1, 6):
        a = math.pi * k / 6
        K.relief('sash', x, y, nx, ny, d0, d1, [(0.05 * math.sin(a), z + spring + 0.1 - 0.05 * math.cos(a)), (r * math.cos(a) + 0.05 * math.sin(a), z + spring + 0.1 + r * math.sin(a) - 0.05 * math.cos(a)),
                                                (r * math.cos(a) - 0.05 * math.sin(a), z + spring + 0.1 + r * math.sin(a) + 0.05 * math.cos(a)), (-0.05 * math.sin(a), z + spring + 0.1 + 0.05 * math.cos(a))])
    band('trim', x, y, nx, ny, -0.1, proud, z - 0.1, shape('round', w + 2 * f, h + f + 0.1), shape('round', w - 0.06, h + 0.07))
    band('trim', x, y, nx, ny, -0.1, proud * 0.55, z - 0.1, shape('round', w + 2 * f + 0.5, h + f + 0.35), shape('round', w + 2 * f - 0.05, h + f + 0.07))
    K.relief('trim', x, y, nx, ny, -0.1, proud + 0.2, [(-0.35, z + h - 0.3), (0.35, z + h - 0.3), (0.5, z + h + f + 0.4), (-0.5, z + h + f + 0.4)])
    for s in (-1, 1):                                                                            # the steps' plinth blocks either side
        K.relief('trim', x, y, nx, ny, -0.1, proud + 0.15, rect(s * (w / 2 + f + 0.3), z - 0.2, s * (w / 2 - 0.04), z + 0.9) if s > 0 else
                 rect(s * (w / 2 - 0.04), z - 0.2, s * (w / 2 + f + 0.3), z + 0.9))


def pilaster(x, y, nx, ny, z0, z1, w=1.2, out=0.32, role='trim'):
    """A giant pilaster: its base mouldings, shaft, astragal, flaring capital and abacus."""
    def r(d1, hw, za, zb):
        K.relief(role, x, y, nx, ny, -0.2, d1, rect(-hw, za, hw, zb))
    r(out + 0.14, w / 2 + 0.22, z0, z0 + 0.36)
    r(out + 0.07, w / 2 + 0.11, z0 + 0.35, z0 + 0.62)
    r(out, w / 2, z0 + 0.61, z1 - 0.98)
    r(out - 0.12, w / 2 - 0.22, z0 + 1.2, z1 - 1.6)                                               # the shaft's sunk panel stands back from its edges
    r(out + 0.06, w / 2 + 0.07, z1 - 1.0, z1 - 0.84)
    K.relief(role, x, y, nx, ny, -0.2, out + 0.14, [(-w / 2, z1 - 0.85), (w / 2, z1 - 0.85), (w / 2 + 0.28, z1 - 0.3), (-w / 2 - 0.28, z1 - 0.3)])
    r(out + 0.3, w / 2 + 0.38, z1 - 0.31, z1)


def entablature(outline, z, cornice=True):
    """The architrave, the plastered frieze and the cornice over the pilasters, from z (the capitals' top)."""
    K.band('trim', outline, z - 0.02, z + 0.35, 0.3)
    K.band('trim', outline, z + 0.34, z + 0.7, 0.36)
    K.band('render', outline, z + 0.69, z + 1.55, 0.12)
    if cornice:
        K.band('trim', outline, z + 1.54, z + 1.85, 0.32)
        K.band('trim', outline, z + 1.84, z + 2.25, 0.78)
        K.band('trim', outline, z + 2.24, z + 2.6, 1.05)


def modillions(x0, y0, x1, y1, z, spacing=1.0, out=0.78):
    """The little brackets under the cornice's corona along a wall from (x0, y0) to (x1, y1)."""
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    n = int(length / spacing)
    for k in range(n):
        t = (k + 0.5) / n
        K.relief('trim', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, nx, ny, -0.1, out, rect(-0.16, z + 1.82, 0.16, z + 2.1))


# ------------------------------------------------------------------ roofs in tile courses
def tile_hip(x0, y0, x1, y1, z, rise, courses, lip=0.16, gable_east=False):
    """A hipped roof over a rectangle, eaves at z: its slopes stepped in courses, each course's foot standing
    proud of the one below, its hips and ridge capped with rolls; with gable_east its east end is a gable,
    hidden behind a gable wall."""
    T = min(x1 - x0, y1 - y0) / 2 - 0.06
    prof = [(0.0, z - 0.4), (0.0, z)]
    for k in range(courses):
        t0, t1 = T * k / courses, T * (k + 1) / courses
        prof += [(t0 + 0.001, z + rise * k / courses + lip), (t1, z + rise * (k + 1) / courses)]
    bm = K.bm('tile')
    e = 0.0 if gable_east else 1.0
    rings = [[bm.verts.new(PL.p(px, py, zz)) for px, py in ((x0 + t, y0 + t), (x1 - t * e, y0 + t), (x1 - t * e, y1 - t), (x0 + t, y1 - t))] for t, zz in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    top = z + rise
    corners = ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1))
    for cx, cy, sx, sy in corners[:: 3] if gable_east else corners:
        bar(nm('hip'), M['sgRidge'], PL.p(cx + sx * 0.1, cy + sy * 0.1, z + lip + 0.05), PL.p(cx + sx * T, cy + sy * T, top + 0.12), 0.34 * S)
    if x1 - x0 >= y1 - y0:
        bar(nm('ridge'), M['sgRidge'], PL.p(x0 + T - 0.2, (y0 + y1) / 2, top + 0.12), PL.p(x1 - (T - 0.2) * e, (y0 + y1) / 2, top + 0.12), 0.42 * S)
    else:
        bar(nm('ridge'), M['sgRidge'], PL.p((x0 + x1) / 2, y0 + T - 0.2, top + 0.12), PL.p((x0 + x1) / 2, y1 - T + 0.2, top + 0.12), 0.42 * S)


def dormer(g, x, y, nx, ny, zb, w, hf, rise, back, kind='seg'):
    """A dormer on a roof, its front at (x, y) facing (nx, ny), its foot at zb: its plastered front and gable,
    its window cut in, a little frame and sill, and its own tiled roof with a ridge roll."""
    g.relief('render', x, y, nx, ny, -back, 0.0, [(-w / 2, zb - 1.2), (w / 2, zb - 1.2), (w / 2, zb + hf), (0.0, zb + hf + rise), (-w / 2, zb + hf)])
    ww, wh = w * 0.52, hf * 0.68
    z = zb + 0.32
    g.hole(x, y, z, shape(kind, ww, wh), nx, ny, 0.32)
    K.relief('sash', x, y, nx, ny, -0.37, -0.26, rect(-0.05, z - 0.05, 0.05, z + wh + 0.05))
    K.relief('sash', x, y, nx, ny, -0.37, -0.26, rect(-ww / 2 - 0.05, z + wh * 0.5 - 0.05, ww / 2 + 0.05, z + wh * 0.5 + 0.05))
    band('trim', x, y, nx, ny, -0.08, 0.14, z - 0.06, shape(kind, ww + 0.32, wh + 0.22), shape(kind, ww - 0.04, wh + 0.04))
    K.relief('trim', x, y, nx, ny, -0.08, 0.24, rect(-ww / 2 - 0.25, z - 0.22, ww / 2 + 0.25, z - 0.03))
    hw = w / 2 + 0.3
    sl = rise / (w / 2)
    for s in (-1, 1):
        K.relief('tile', x, y, nx, ny, -back - 0.3, 0.35, [(s * hw, zb + hf - 0.3 * sl - 0.12), (-s * 0.12, zb + hf + rise + 0.12 * sl - 0.12),
                                                            (-s * 0.12, zb + hf + rise + 0.12 * sl + 0.16), (s * hw, zb + hf - 0.3 * sl + 0.16)])
    K.relief('ridge', x, y, nx, ny, -back - 0.3, 0.4, rect(-0.16, zb + hf + rise + 0.1, 0.16, zb + hf + rise + 0.36))


# ------------------------------------------------------------------ the plan, in metres (x east, y north: the north side faces the Klosterhof and the camera)
H = 20.2                                         # the capitals' top; the cornice tops out at H + 2.6
EAVE = H + 2.55                                  # the roofs' eaves
Y = 13.0                                         # the nave's and choir's half width
RCX, RR = 51.0, 17.0                             # the rotunda's centre and radius
NX0, NX1 = 0.0, 40.0                             # the nave
CX0, CX1 = 62.0, 95.0                            # the choir, its east end inside the towers and the centre
TX0, TX1 = 93.8, 102.2                           # the towers
TY0, TY1 = 7.0, 15.4                             # their inner and outer faces (each side)
PLINTH = 1.4


# ------------------------------------------------------------------ the nave and the choir
nave = Carve('sgNave')
for x0, x1, n, wins in ((NX0, NX1, 6, (0, 6)), (CX0, TX0, 5, (0, 5))):
    BODY = [(x0, -Y), (x1, -Y), (x1, Y), (x0, Y)]
    nave.box('render', x0, -Y, x1 if x1 < 90 else CX1, Y, -0.2, EAVE - 0.3)
    K.plinth('trim', [(x0, -Y), (x1 if x1 < 90 else CX1, -Y), (x1 if x1 < 90 else CX1, Y), (x0, Y)], h=PLINTH, out=0.35)
    entablature([(x0, -Y), (x1 if x1 < 90 else CX1, -Y), (x1 if x1 < 90 else CX1, Y), (x0, Y)], H)
    modillions(x1 - 0.4 if x1 < 90 else x1, Y, x0 + 0.4, Y, H)
    bw = (x1 - x0) / n
    for k in range(n + 1):
        px = x0 + bw * k
        if (k == n and x1 < 90) or (k == 0 and x0 > 1) or (k == n and x1 > 90):
            continue
        pilaster(px, Y, 0.0, 1.0, PLINTH + 0.2, H)
    for k in range(*wins):
        wx = x0 + bw * (k + 0.5)
        win(nave, wx, Y, 0.0, 1.0, 3.4, 2.5, 8.6, 'round', hood=False)
        win(nave, wx, Y, 0.0, 1.0, 14.9, 1.8, 2.7, 'oval', depth=0.6, f=0.3, proud=0.22)
for y in (-7.5, 0.0, 7.5):                                                                       # the plain west end (out of sight)
    win(nave, NX0, y, -1.0, 0.0, 3.4, 2.5, 8.6, 'round')
for y in (-Y + 0.6, -3.75, 3.75, Y - 0.6):
    pilaster(NX0, y, -1.0, 0.0, PLINTH + 0.2, H)
nave.build()

# the roofs of nave and choir, run on into the rotunda's roof
tile_hip(NX0 - 0.9, -Y - 0.9, 56.0, Y + 0.9, EAVE, 11.0, 10)
tile_hip(46.0, -Y - 0.9, TX1 - 0.3, Y + 0.9, EAVE, 11.0, 10, gable_east=True)
SLOPE = 11.0 / (Y + 0.9 - 0.06)


def roof_z(y):
    return EAVE + SLOPE * (Y + 0.9 - y)


roofs = Carve('sgDormers')
for x0, x1, n in ((NX0, NX1, 6), (CX0, TX0, 5)):
    bw = (x1 - x0) / n
    for k in range(n):
        wx = x0 + bw * (k + 0.5)
        if x0 + 1.0 < wx < 38.0 or 66.0 < wx < 92.0:
            dormer(roofs, wx, 11.2, 0.0, 1.0, roof_z(11.2) - 0.1, 2.0, 2.1, 0.95, (2.1 + 0.95) / SLOPE + 0.6)
        if 0 < k and (x0 + 9.0 < wx - bw / 2 < 37.0 or 67.0 < wx - bw / 2 < 91.0):
            dormer(roofs, wx - bw / 2, 6.4, 0.0, 1.0, roof_z(6.4) - 0.1, 1.3, 1.3, 0.62, (1.3 + 0.62) / SLOPE + 0.5, kind='oval')

# ------------------------------------------------------------------ the rotunda
rot = Carve('sgRotunda')
rot.lathe('render', RCX, 0.0, 0.0, [(RR, -0.2), (RR, EAVE - 0.3)], 96)
K.band('trim', [(RCX + RR * math.cos(2 * math.pi * k / 96), RR * math.sin(2 * math.pi * k / 96)) for k in range(96)], -0.2, PLINTH, 0.35)
RO = [(RCX + RR * math.cos(2 * math.pi * k / 96), RR * math.sin(2 * math.pi * k / 96)) for k in range(96)]
entablature(RO, H)
A0, A1, NB = 50.0, 130.0, 5                                                                        # its bulge between the nave and the choir, in bays
for side in (1.0, -1.0):
    for k in range(NB + 1):
        a = math.radians(A0 + (A1 - A0) * k / NB) * side
        if k in (0, NB):
            continue
        c, s_ = math.cos(a), math.sin(a)
        pilaster(RCX + RR * c, RR * s_, c, s_, PLINTH + 0.2, H, w=1.15)
    for k in range(NB):
        a = math.radians(A0 + (A1 - A0) * (k + 0.5) / NB) * side
        c, s_ = math.cos(a), math.sin(a)
        px, py = RCX + RR * c, RR * s_
        if k == NB // 2:
            continue
        win(rot, px, py, c, s_, 3.4, 2.4, 8.6, 'round')
        win(rot, px, py, c, s_, 14.9, 1.8, 2.7, 'oval', depth=0.6, f=0.3, proud=0.22)
    for k in range(48):                                                                          # modillions round the bulge
        a = math.radians(A0 + (A1 - A0) * (k + 0.5) / 48) * side
        K.relief('trim', RCX + RR * math.cos(a), RR * math.sin(a), math.cos(a), math.sin(a), -0.1, 0.78, rect(-0.16, H + 1.82, 0.16, H + 2.1))

# the north portal: the door between two pairs of columns, their entablature and a segmental pediment, statues
PY = RR
door(rot, RCX, PY, 0.0, 1.0, 0.0, 3.0, 5.6)
for s in (-1, 1):
    for du in (2.7, 3.9):
        column(nm('portalCol'), M['sgTrim'], *PL.xy(RCX + s * du, PY + 1.0), PL.p(0, 0, PLINTH + 0.2).z, (8.6 - PLINTH - 0.2) * S, 0.45 * S, cap_mat=M['sgTrim'], segs=16)
        K.box('trim', RCX + s * du - 0.62, PY + 0.38, RCX + s * du + 0.62, PY + 1.62, -0.2, PLINTH + 0.2)
K.relief('trim', RCX, PY, 0.0, 1.0, -0.2, 1.75, rect(-4.7, 8.6, 4.7, 9.1))
K.relief('render', RCX, PY, 0.0, 1.0, -0.2, 1.55, rect(-4.5, 9.08, 4.5, 9.8))
K.relief('trim', RCX, PY, 0.0, 1.0, -0.2, 1.85, rect(-4.9, 9.78, 4.9, 10.35))
SEG = [(4.9 * math.cos(math.pi * k / 16), 10.33 + 1.9 * math.sin(math.pi * k / 16)) for k in range(17)]
K.relief('trim', RCX, PY, 0.0, 1.0, -0.2, 1.85, SEG + [(u * 0.88, 10.33 + (v - 10.33) * 0.7) for u, v in reversed(SEG)])
K.relief('render', RCX, PY, 0.0, 1.0, -0.2, 1.45, [(u * 0.88, 10.33 + (v - 10.33) * 0.7) for u, v in SEG])
win(rot, RCX, PY, 0.0, 1.0, 13.4, 2.6, 5.0, 'round', hood=False)
rot.build(smooth=30.0)

# the rotunda's roof: a bell in tile courses, ox-eye dormers round it, the lantern
RB, RT, RH = RR + 1.15, 3.6, 14.0


def rot_roof(s):
    return RB + (RT - RB) * s, EAVE + RH * (1.0 - (1.0 - s) ** 1.55)


prof = [(RB, EAVE - 0.4)]
NC = 12
for k in range(NC):
    (ra, za), (rb, zb) = rot_roof(k / NC), rot_roof((k + 1) / NC)
    ln = math.hypot(rb - ra, zb - za)
    prof += [(ra + 0.16 * (zb - za) / ln, za + 0.16 * (ra - rb) / ln * -1.0 + 0.0), (rb, zb)]
prof.append((0.0, EAVE + RH))
rr = lathe('sgRotRoof', M['sgTile'], [(r * S, (z) * S) for r, z in prof], PL.p(RCX, 0.0, 0.0), segs=96)
rr.data.polygons.foreach_set('use_smooth', [True] * len(rr.data.polygons))
rr.data.set_sharp_from_angle(angle=math.radians(40.0))
for k in range(16):                                                                              # the roll down each of its ribs
    a = 2 * math.pi * (k + 0.5) / 16
    pts = []
    for j in range(25):
        r_, z_ = rot_roof(j / 24)
        pts.append(PL.p(RCX + (r_ + 0.1) * math.cos(a), (r_ + 0.1) * math.sin(a), z_ + 0.2))
    tube(nm('rotRib'), M['sgRidge'], pts, 0.16 * S)
for k in range(5):                                                                               # ox-eye dormers on its north side
    a = math.radians(50.0 + 80.0 * (k + 0.5) / 5)
    r_, z_ = rot_roof(0.36)
    dormer(roofs, RCX + r_ * math.cos(a), r_ * math.sin(a), math.cos(a), math.sin(a), z_ - 0.1, 1.5, 1.4, 0.7, 3.4, kind='oval')
for k in range(5):
    a = -math.radians(50.0 + 80.0 * (k + 0.5) / 5)
    r_, z_ = rot_roof(0.36)
    dormer(roofs, RCX + r_ * math.cos(a), r_ * math.sin(a), math.cos(a), math.sin(a), z_ - 0.1, 1.5, 1.4, 0.7, 3.4, kind='oval')
roofs.build()


def lantern(cx, cy, z0, r, h, posts=8, cap=None, name='lantern'):
    """An open lantern: its base ring, posts round a dark core so its arches are open for real, the ring
    over them; `cap` the onion's profile on top. Returns the top of its cap."""
    lathe(nm(name + 'Base'), M['sgTrim'], [((r + 0.35) * S, 0.0), ((r + 0.35) * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(cx, cy, z0), segs=32)
    lathe(nm(name + 'Core'), M['shadow'], [(r * 0.55 * S, 0.0), (r * 0.55 * S, h * S), (0.0, h * S)], PL.p(cx, cy, z0 + 0.3), segs=16)
    for k in range(posts):
        a = 2 * math.pi * k / posts
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        K.turned_box('render', px, py, 0.55 * r * 0.6, 0.55 * r * 0.6, z0 + 0.4, z0 + h, a)
        K.turned_box('trim', px + 0.12 * math.cos(a), py + 0.12 * math.sin(a), 0.3 * r * 0.6 + 0.1, 0.3, z0 + 0.4, z0 + h - 0.1, a)
        b = a + math.pi / posts                                                                   # the arch over each opening
        ax, ay = cx + r * 0.95 * math.cos(b), cy + r * 0.95 * math.sin(b)
        wo = 2 * r * math.sin(math.pi / posts) + 0.1
        K.relief('render', ax, ay, math.cos(b), math.sin(b), -0.25, 0.15, [(u, z0 + h - 1.2 + v) for u, v in
                                                                         [(-wo / 2, 1.2), (wo / 2, 1.2)] + [(wo / 2 * math.cos(math.pi * j / 8), 0.75 * math.sin(math.pi * j / 8))
                                                                                                            for j in range(9)]])
    lathe(nm(name + 'Ring'), M['sgTrim'], [((r + 0.4) * S, 0.0), ((r + 0.55) * S, 0.25 * S), ((r + 0.55) * S, 0.55 * S), (0.0, 0.55 * S)], PL.p(cx, cy, z0 + h - 0.05), segs=32)
    top = z0 + h + 0.5
    if cap:
        onion(cx, cy, top, cap, name + 'Cap')
        top += cap[-1][1]
    return top


def onion(cx, cy, z0, prof, name, ribs=8):
    """A copper onion: its smooth swelling profile, ribs down it standing proud, a band round its foot."""
    ob = lathe(nm(name), M['sgCopper'], [(r * S, z * S) for r, z in prof] + [(0.0, prof[-1][1] * S)], PL.p(cx, cy, z0), segs=40, smooth=True)
    for k in range(ribs):
        a = 2 * math.pi * (k + 0.5) / ribs
        tube(nm(name + 'Rib'), M['sgCopper'], [PL.p(cx + (r + 0.05) * math.cos(a), cy + (r + 0.05) * math.sin(a), z0 + z) for r, z in prof[1:-1]], 0.11 * S)
    lathe(nm(name + 'Foot'), M['sgCopper'], [((prof[0][0] + 0.2) * S, 0.0), ((prof[0][0] + 0.2) * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(cx, cy, z0 - 0.05), segs=40)
    return ob


def cross(cx, cy, z0, h=3.4, name='cross'):
    lathe(nm(name + 'Ball'), M['gold'], [(0.0, 0.0), (0.5 * S, 0.3 * S), (0.5 * S, 0.7 * S), (0.0, 1.0 * S)], PL.p(cx, cy, z0), segs=16, smooth=True)
    cylinder(nm(name), M['gold'], 0.11 * S, h * S, PL.p(cx, cy, z0 + 0.9), segs=8)
    bar(nm(name + 'Bar'), M['gold'], PL.p(cx, cy - 0.85, z0 + 0.9 + h * 0.68), PL.p(cx, cy + 0.85, z0 + 0.9 + h * 0.68), 0.2 * S)
    bar(nm(name + 'BarX'), M['gold'], PL.p(cx - 0.85, cy, z0 + 0.9 + h * 0.68), PL.p(cx + 0.85, cy, z0 + 0.9 + h * 0.68), 0.2 * S)


ZT = EAVE + RH
lathe(nm('rotDrum'), M['sgRender'], [(RT * S, 0.0), (RT * S, 0.9 * S), ((RT + 0.25) * S, 0.9 * S), ((RT + 0.25) * S, 1.25 * S), (0.0, 1.25 * S)], PL.p(RCX, 0.0, ZT - 0.3), segs=32)
SMALL = [(2.5, 0.0), (2.6, 0.25), (2.35, 0.55), (2.6, 1.3), (2.5, 2.0), (1.9, 2.7), (1.1, 3.3), (0.55, 3.7), (0.4, 4.0)]
top = lantern(RCX, 0.0, ZT + 0.95, 2.4, 3.6, cap=SMALL, name='rotLantern')
cross(RCX, 0.0, top - 0.05, 3.0, 'rotCross')

# ------------------------------------------------------------------ the towers
towers = Carve('sgTowers')
BIG = [(4.0, 0.0), (4.2, 0.3), (3.9, 0.65), (3.8, 1.15), (4.15, 1.9), (4.6, 2.9), (4.65, 3.5), (4.4, 4.4), (3.7, 5.4), (2.8, 6.2), (2.05, 6.85),
       (1.75, 7.35), (1.8, 7.8)]
LITTLE = [(1.75, 0.0), (1.85, 0.2), (1.6, 0.45), (1.95, 1.2), (1.8, 1.8), (1.15, 2.45), (0.5, 2.95), (0.25, 3.3)]


def clock(x, y, z, nx, ny, r=1.9):
    """A clock on a tower face: its carved sandstone ring, the blue dial standing out of it, the gilt chapter
    ring, the hour marks and the hands."""
    ring('trim', x, y, nx, ny, -0.1, 0.32, z, 2 * r + 1.1, 2 * r + 1.1, 2 * r - 0.1, 2 * r - 0.1, n=16)
    rot_m = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cylinder(nm('dial'), M['sgDial'], r * S, 0.3 * S, (0.0, 0.0, 0.0), segs=40, matrix=Matrix.Translation(PL.p(x - nx * 0.1, y - ny * 0.1, z)) @ rot_m)
    annulus(nm('dialRing'), M['gold'], (r + 0.02) * S, (r - 0.22) * S, 0.0, 0.42 * S, segs=48, matrix=Matrix.Translation(PL.p(x - nx * 0.1, y - ny * 0.1, z)) @ rot_m)
    c = PL.p(x + nx * 0.2, y + ny * 0.2, z)
    tan, up = Vector((-ny, nx, 0.0)), Vector((0.0, 0.0, 1.0))
    for k in range(12):
        a = 2 * math.pi * k / 12
        d = tan * math.cos(a) + up * math.sin(a)
        bar(nm('mark'), M['gold'], c + d * r * 0.6 * S, c + d * r * (0.74 if k % 3 else 0.78) * S, (0.2 if k % 3 else 0.28) * S)
    for a, length in ((math.radians(62.0), 0.5), (math.radians(160.0), 0.75)):
        bar(nm('hand'), M['gold'], c + (tan * math.cos(a) + up * math.sin(a)) * -0.12 * r * S, c + (tan * math.cos(a) + up * math.sin(a)) * length * r * S, 0.17 * S)
    lathe(nm('boss'), M['gold'], [(0.0, 0.0), (0.22 * S, 0.0), (0.0, 0.2 * S)], c, segs=12, matrix=None)


def belfry(g, x, y, nx, ny, z, w=2.7, h=6.4):
    """A belfry arch cut deep into the tower: the dark inside, louvre boards slanting across it, the frame,
    impost blocks and the keystone."""
    g.hole(x, y, z, shape('round', w, h), nx, ny, 1.6, back='shadow', side='reveal')
    zz = z + 0.6
    while zz < z + h - w / 2 - 0.2:
        K.side_prism('louvre', x, y, nx, ny, w + 0.25, [(-1.25, zz + 0.38), (-0.55, zz), (-0.55, zz + 0.12), (-1.25, zz + 0.5)])
        zz += 0.6
    band('trim', x, y, nx, ny, -0.1, 0.3, z - 0.1, shape('round', w + 0.8, h + 0.5), shape('round', w - 0.06, h + 0.07))
    K.relief('trim', x, y, nx, ny, -0.1, 0.46, [(-0.3, z + h - 0.1), (0.3, z + h - 0.1), (0.42, z + h + 0.65), (-0.42, z + h + 0.65)])
    sp = z + h - w / 2
    for s in (-1, 1):
        K.relief('trim', x, y, nx, ny, -0.1, 0.42, rect(s * (w / 2 + 0.55), sp - 0.3, s * (w / 2 - 0.03), sp + 0.05) if s > 0 else rect(s * (w / 2 - 0.03), sp - 0.3, s * (w / 2 + 0.55), sp + 0.05))
    K.relief('trim', x, y, nx, ny, -0.1, 0.5, rect(-w / 2 - 0.6, z - 0.5, w / 2 + 0.6, z - 0.02))
    for k in range(7):                                                                           # a little balustrade across its foot
        u = -w / 2 + w * (k + 0.5) / 7
        K.relief('trim', x, y, nx, ny, -0.3, 0.12, rect(u - 0.1, z - 0.02, u + 0.1, z + 0.75))
    K.relief('trim', x, y, nx, ny, -0.3, 0.22, rect(-w / 2 - 0.05, z + 0.74, w / 2 + 0.05, z + 0.95))


Z1, Z2, Z3 = EAVE + 0.05, 31.6, 41.0                                                              # the stages' cornices: the eaves, the clock's, the belfry's
for cy in (-1.0, 1.0):
    y0, y1 = (TY0, TY1) if cy > 0 else (-TY1, -TY0)
    sq = [(TX0, y0), (TX1, y0), (TX1, y1), (TX0, y1)]
    towers.box('render', TX0, y0, TX1, y1, -0.2, Z3)
    K.plinth('trim', sq, h=PLINTH, out=0.38)
    entablature(sq, H)
    K.band('trim', sq, Z2 - 0.5, Z2 - 0.1, 0.35)
    K.band('trim', sq, Z2 - 0.11, Z2 + 0.35, 0.7)
    K.band('trim', sq, Z3 - 1.3, Z3 - 0.9, 0.3)
    K.band('render', sq, Z3 - 0.91, Z3 - 0.5, 0.12)
    K.band('trim', sq, Z3 - 0.51, Z3 - 0.2, 0.5)
    K.band('trim', sq, Z3 - 0.21, Z3 + 0.25, 0.95)
    mx, my = (TX0 + TX1) / 2, (y0 + y1) / 2
    for fx, fy, nx, ny in [(TX1, my, 1.0, 0.0), (mx, y1, 0.0, 1.0), (mx, y0, 0.0, -1.0), (TX0, my, -1.0, 0.0)]:
        half = (TY1 - TY0) / 2 if nx else (TX1 - TX0) / 2
        for s in (-1, 1):                                                                         # corner pilasters on each stage
            u = s * (half - 0.75)
            px, py = at(fx, fy, nx, ny, u)
            pilaster(px, py, nx, ny, PLINTH + 0.2, H, w=1.1)
            K.relief('trim', px, py, nx, ny, -0.2, 0.3, rect(-0.6, Z2 - 7.6, 0.6, Z2 - 0.5))
            K.relief('trim', px, py, nx, ny, -0.2, 0.38, rect(-0.7, Z2 - 8.0, 0.7, Z2 - 7.55))
            K.relief('trim', px, py, nx, ny, -0.2, 0.3, rect(-0.6, Z2 + 0.34, 0.6, Z3 - 1.3))
            K.relief('trim', px, py, nx, ny, -0.2, 0.42, rect(-0.72, Z3 - 1.95, 0.72, Z3 - 1.3))
        if nx < 0 or ny < 0:                                                                      # the west and south faces are out of sight
            continue
        if ny > 0 and cy < 0:                                                                     # the south tower's face over the centre
            belfry(towers, fx, fy, nx, ny, Z2 + 1.4, 2.7, 6.2)
            continue
        win(towers, fx, fy, nx, ny, 4.2, 2.3, 7.2, 'round', hood=True)
        win(towers, fx, fy, nx, ny, 14.8, 1.7, 2.6, 'oval', depth=0.6, f=0.3, proud=0.22)
        clock(fx, fy, (Z1 + Z2) / 2 + 0.35, nx, ny, 1.95)
        belfry(towers, fx, fy, nx, ny, Z2 + 1.4, 2.7, 6.2)
    # the octagonal attic over the square, urns on the corners, the onion, the lantern, the little onion, the cross
    ap = 3.55 / math.cos(math.pi / 8)
    att = Carve(nm('attic'))
    att.lathe('render', mx, my, Z3 + 0.2, [(ap, 0.0), (ap, 3.4)], 8, phase=math.pi / 8)
    for k in range(8):
        a = math.pi / 4 * k
        if math.cos(a) > -0.3 and (math.sin(a) * cy > -0.3):
            att.hole(mx + 3.55 * math.cos(a), my + 3.55 * math.sin(a), Z3 + 0.95, shape('oval', 1.1, 1.6), math.cos(a), math.sin(a), 0.4)
            ring('trim', mx + 3.55 * math.cos(a), my + 3.55 * math.sin(a), math.cos(a), math.sin(a), -0.1, 0.18, Z3 + 0.95 + 0.8, 1.6, 2.1, 1.04, 1.54)
        b = a + math.pi / 8
        K.relief('trim', mx + ap * 0.97 * math.cos(b), my + ap * 0.97 * math.sin(b), math.cos(b), math.sin(b), -0.25, 0.18,
                 rect(-0.3, Z3 + 0.2, 0.3, Z3 + 3.4))
    att.build()
    lathe(nm('atticCornice'), M['sgTrim'], [((ap + 0.2) * S, 0.0), ((ap + 0.2) * S, 0.3 * S), ((ap + 0.5) * S, 0.3 * S), ((ap + 0.5) * S, 0.6 * S), (0.0, 0.6 * S)],
          Vector((0, 0, 0)), segs=8, matrix=Matrix.Translation(PL.p(mx, my, Z3 + 3.55)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
    for ux, uy in ((TX0 + 0.55, y0 + 0.55), (TX1 - 0.55, y0 + 0.55), (TX1 - 0.55, y1 - 0.55), (TX0 + 0.55, y1 - 0.55)):
        lathe(nm('urn'), M['sgTrim'], [(r * S, z * S) for r, z in ((0.45, 0.0), (0.45, 0.2), (0.22, 0.3), (0.5, 0.7), (0.55, 1.0), (0.3, 1.35), (0.38, 1.5), (0.15, 1.7), (0.0, 1.95))],
              PL.p(ux, uy, Z3 + 0.25), segs=16, smooth=True)
    z_on = Z3 + 4.1
    onion(mx, my, z_on, BIG, 'towerOnion')
    top = lantern(mx, my, z_on + BIG[-1][1], 1.5, 3.2, cap=LITTLE, name='towerLantern')
    cross(mx, my, top - 0.05, 3.4, 'towerCross')

towers.build()

# ------------------------------------------------------------------ the convex centre between the towers
ARC = [(TX1 - 0.6 + 3.2 * math.cos(a), 7.0 * math.sin(a)) for a in [math.pi / 2 - math.pi * k / 24 for k in range(25)]]
CENTRE = [(TX0 + 1.0, 7.0)] + ARC + [(TX0 + 1.0, -7.0)]
ZC = 31.0                                                                                         # the centre's capitals; its cornice tops at ZC + 2.6
mid = Carve('sgCentre')
mid.solid('render', list(reversed(CENTRE)), -0.2, ZC + 2.3)
K.band('trim', list(reversed(CENTRE)), -0.2, PLINTH, 0.35)
entablature(list(reversed(CENTRE)), ZC)
FX = TX1 + 2.6
NICHES = []
door(mid, FX, 0.0, 1.0, 0.0, 0.0, 3.2, 6.2, depth=1.2)
for s in (-1, 1):                                                                                 # columns flanking the portal, a balcony over it
    for a in (0.42, 0.62):
        cx_, cy_ = TX1 - 0.6 + 3.2 * math.cos(a) + 0.7 * math.cos(a), s * (7.0 * math.sin(a) + 0.5 * math.sin(a))
        column(nm('centreCol'), M['sgTrim'], *PL.xy(cx_, cy_), PL.p(0, 0, PLINTH + 0.2).z, (8.2 - PLINTH - 0.2) * S, 0.42 * S, cap_mat=M['sgTrim'], segs=16)
K.relief('trim', FX - 0.2, 0.0, 1.0, 0.0, -1.0, 1.4, rect(-5.2, 8.2, 5.2, 8.75))
K.relief('trim', FX - 0.2, 0.0, 1.0, 0.0, -1.0, 1.8, rect(-5.4, 8.74, 5.4, 9.3))
for k in range(13):
    u = -4.6 + 9.2 * k / 12
    K.relief('trim', FX - 0.2, 0.0, 1.0, 0.0, 1.0, 1.5, rect(u - 0.12, 9.28, u + 0.12, 10.1))
K.relief('trim', FX - 0.2, 0.0, 1.0, 0.0, 0.9, 1.7, rect(-5.0, 10.08, 5.0, 10.35))
win(mid, FX, 0.0, 1.0, 0.0, 11.4, 3.0, 8.6, 'round', hood=True)
win(mid, FX, 0.0, 1.0, 0.0, 23.4, 2.2, 3.2, 'oval', depth=0.6, f=0.34)
for s in (-1, 1):
    for a in (0.55, 1.05):
        c, s_ = math.cos(a), math.sin(a)
        pilaster(TX1 - 0.6 + 3.2 * c, s * 7.0 * s_, c * 7.0 / math.hypot(7.0 * c, 3.2 * s_), s * s_ * 3.2 / math.hypot(7.0 * c, 3.2 * s_), PLINTH + 0.2, ZC, w=1.1)
    nxn, nyn = math.cos(0.8), s * math.sin(0.8)                                                  # a niche either side of the tall window
    px, py = TX1 - 0.6 + 3.2 * math.cos(0.8), s * 7.0 * math.sin(0.8)
    nn = math.hypot(7.0 * math.cos(0.8), 3.2 * math.sin(0.8))
    nxn, nyn = 7.0 * math.cos(0.8) / nn, s * 3.2 * math.sin(0.8) / nn
    mid.hole(px, py, 12.0, shape('round', 1.6, 4.0), nxn, nyn, 0.8, back='reveal')
    band('trim', px, py, nxn, nyn, -0.1, 0.22, 11.9, shape('round', 2.2, 4.4), shape('round', 1.54, 4.06))
    K.relief('trim', px, py, nxn, nyn, -0.1, 0.45, rect(-1.0, 11.5, 1.0, 11.95))
    NICHES.append((px - nxn * 0.45, py - nyn * 0.45, 11.95, 3.2, nxn, nyn))
mid.build()

# the curved gable over the centre: its wall, the raking cornice, the niche with its figure, statues on top
GZ = ZC + 2.55
GABLE = [(-6.6, GZ - 0.3), (6.6, GZ - 0.3)] + [(6.6 * math.cos(math.pi * k / 20), GZ + 1.2 + 5.0 * math.sin(math.pi * k / 20) ** 1.3) for k in range(21)]
gab = Carve('sgGable')
gab.relief('render', TX1 + 1.4, 0.0, 1.0, 0.0, -1.0, 0.0, GABLE)
gab.hole(TX1 + 1.4, 0.0, GZ + 0.6, shape('round', 2.4, 3.9), 1.0, 0.0, 0.7, back='reveal')
gab.build()
band('trim', TX1 + 1.4, 0.0, 1.0, 0.0, -0.1, 0.24, GZ + 0.5, shape('round', 3.1, 4.4), shape('round', 2.34, 4.03))
RAKE = [(6.6 * math.cos(math.pi * k / 20), GZ + 1.2 + 5.0 * math.sin(math.pi * k / 20) ** 1.3) for k in range(21)]
RN = []
for k, (u, v) in enumerate(RAKE):
    (ua, va), (ub, vb) = RAKE[max(k - 1, 0)], RAKE[min(k + 1, len(RAKE) - 1)]
    ln = math.hypot(ub - ua, vb - va)
    RN.append(((vb - va) / ln, -(ub - ua) / ln))
K.relief('trim', TX1 + 1.4, 0.0, 1.0, 0.0, -1.15, 0.6, [(u + a * 0.5, v + b * 0.5) for (u, v), (a, b) in zip(RAKE, RN)] +
         [(u - a * 0.06, v - b * 0.06) for (u, v), (a, b) in reversed(list(zip(RAKE, RN)))])
K.relief('trim', TX1 + 1.4, 0.0, 1.0, 0.0, -1.15, 0.85, [(u + a * 0.7, v + b * 0.7) for (u, v), (a, b) in zip(RAKE, RN)] +
         [(u + a * 0.42, v + b * 0.42) for (u, v), (a, b) in reversed(list(zip(RAKE, RN)))])
for s in (-1, 1):
    K.box('trim', TX1 + 1.0 - 0.6, s * 6.4 - 0.6, TX1 + 1.0 + 0.6, s * 6.4 + 0.6, GZ - 0.3, GZ + 1.3)

# ------------------------------------------------------------------ statues (a scanned Baroque saint, CC0: SOURCE.md)
SRC = import_model('nepomuk', 'sgSaintSrc')
if SRC is not None:
    stand_sourced(SRC, cut=0.2, turn=0.0, height=S, z=0.0, mat=M['sgStatue'], report=False)
    if len(SRC.data.polygons) > 3000:
        mod = SRC.modifiers.new('decimate', 'DECIMATE')
        mod.ratio = 3000.0 / len(SRC.data.polygons)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(SRC.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        SRC.modifiers.clear()
        SRC.data = me
    for p in SRC.data.polygons:
        p.use_smooth = True


def statue(x, y, z, h, nx, ny):
    if SRC is None:
        return
    ob = SRC.copy()
    ob.name = nm('statue')
    bpy.context.scene.collection.objects.link(ob)
    ob.location = PL.p(x, y, z)
    ob.rotation_euler = (0.0, 0.0, math.atan2(ny, nx) + math.pi / 2)
    ob.scale = (h, h, h)


for x, y, z, h, nx, ny in NICHES:
    statue(x, y, z, h, nx, ny)
statue(TX1 + 1.0, 0.0, GZ + 0.62, 3.0, 1.0, 0.0)                                                   # the figure in the gable's niche
statue(TX1 + 0.6, 0.0, GZ + 6.5, 3.2, 1.0, 0.0)                                                    # on the crest
for s in (-1, 1):
    statue(TX1 + 1.0, s * 6.4, GZ + 1.3, 2.8, 1.0, 0.0)
    statue(RCX + s * 4.3, PY + 1.0, 12.05, 2.6, 0.0, 1.0)                                          # on the rotunda portal's pediment
K.box('trim', RCX - 0.6, PY + 0.4, RCX + 0.6, PY + 1.6, 12.2, 12.6)
statue(RCX, PY + 1.0, 12.6, 2.8, 0.0, 1.0)
if SRC is not None:
    bpy.data.objects.remove(SRC)

# ------------------------------------------------------------------ the abbey's wings round their court behind the church, the library in the west one
wings = Carve('sgWings')
WE, WH = 16.0, 6.5
WINGS = [(14.0, -38.0, 28.0, -Y + 0.05), (14.0, -38.0, 76.0, -26.0), (62.0, -38.0, 76.0, -Y - 4.5)]
WU = [(14.0, -38.0), (76.0, -38.0), (76.0, -Y - 4.5), (62.0, -Y - 4.5), (62.0, -26.0), (28.0, -26.0), (28.0, -Y + 0.05), (14.0, -Y + 0.05)]
wings.solid('render', WU, -0.2, WE)
for k in range(9):                                                                                # the court side of the south wing, three floors
    x = 29.5 + 31.0 * (k + 0.5) / 9
    for z in (2.4, 6.6, 10.8):
        win(wings, x, -26.0, 0.0, 1.0, z, 1.4, 2.6, 'seg', depth=0.5, f=0.22, proud=0.16, key=False)
for k in range(4):                                                                                # the library wing's tall windows on its court side
    y = -25.0 + 11.0 * (k + 0.5) / 4
    win(wings, 28.0, y, 1.0, 0.0, 5.6, 1.8, 5.6, 'round', depth=0.55, f=0.25, proud=0.18)
for k in range(5):                                                                                # the east wing's east side
    y = -37.0 + 19.0 * (k + 0.5) / 5
    for z in (2.4, 6.6, 10.8):
        win(wings, 76.0, y, 1.0, 0.0, z, 1.4, 2.6, 'seg', depth=0.5, f=0.22, proud=0.16, key=False)
wings.build()
for x0, y0, x1, y1 in WINGS:
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], WE - 0.9, WE - 0.55, 0.25)
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], WE - 0.56, WE - 0.05, 0.65)
    K.plinth('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h=0.9, out=0.25)
WROOF = [(13.3, -38.7, 28.7, -Y - 0.6), (13.3, -38.7, 76.7, -25.3), (61.3, -38.7, 76.7, -Y - 3.8)]
for x0, y0, x1, y1 in WROOF:
    tile_hip(x0, y0, x1, y1, WE - 0.1, WH, 6)
wroofs = Carve('sgWingDormers')
sl = WH / ((-25.3 + 38.7) / 2 - 0.06)
for k in range(7):
    x = 31.0 + 28.0 * (k + 0.5) / 7
    dormer(wroofs, x, -26.4, 0.0, 1.0, WE - 0.1 + sl * 1.1 - 0.1, 1.5, 1.6, 0.7, (1.6 + 0.7) / sl + 0.5)
sl = WH / ((76.7 - 61.3) / 2 - 0.06)
for k in range(3):
    y = -36.0 + 18.0 * (k + 0.5) / 3
    dormer(wroofs, 75.6, y, 1.0, 0.0, WE - 0.1 + sl * 1.1 - 0.1, 1.5, 1.6, 0.7, (1.6 + 0.7) / sl + 0.5)
wroofs.build()

# ------------------------------------------------------------------ the Klosterhof: paving, granite bands, lamps, trees and people
R0 = PL.reach + 2.0
slab('klosterhof', M['sgPave'], [PL.xy(PL.ox + R0 * math.cos(2 * math.pi * k / 96), PL.oy + R0 * math.sin(2 * math.pi * k / 96)) for k in range(96)], G - 0.003, G, margin=0.005)
RB_ = 50.0                                                                                        # the bands stop short of the rim, which wraps in the paving


def chord(c, centre):
    """Half the length of the circle RB_ about the tile's middle at c along the other axis."""
    return math.sqrt(max(RB_ ** 2 - (c - centre) ** 2, 0.0))


for y in (24.0, 36.0, 48.0):                                                                     # granite bands across the paving, each a hair above the last
    hx = chord(y, PL.oy)
    slab(nm('bandX'), M['sgBand'], [PL.xy(x, yy) for x, yy in ((PL.ox - hx, y - 0.35), (PL.ox + hx, y - 0.35), (PL.ox + hx, y + 0.35), (PL.ox - hx, y + 0.35))],
         G - 0.003, G + 0.0005, margin=0.005)
for x in (9.0, 23.0, 37.0, RCX - 2.4, RCX + 2.4, 65.0, 79.0, 93.0):
    ye = PL.oy + chord(x, PL.ox)
    slab(nm('bandY'), M['sgBand'], [PL.xy(xx, y) for xx, y in ((x - 0.35, 20.2), (x + 0.35, 20.2), (x + 0.35, ye), (x - 0.35, ye))], G - 0.003, G + 0.0009, margin=0.005)
hx = chord(19.9, PL.oy)
slab(nm('apron'), M['sgBand'], [PL.xy(x, y) for x, y in ((PL.ox - hx, 19.6), (PL.ox + hx, 19.6), (PL.ox + hx, 20.2), (PL.ox - hx, 20.2))], G - 0.003, G + 0.0013, margin=0.005)

def lamp(x, y, h=4.6):
    """A lamp post: its moulded foot, a tapering post with a collar, the lantern with its glass and cap."""
    lathe(nm('lampFoot'), M['sgLamp'], [(0.32 * S, 0.0), (0.32 * S, 0.35 * S), (0.18 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(x, y, 0.0), segs=12)
    cylinder(nm('lampPost'), M['sgLamp'], 0.11 * S, (h - 0.6) * S, PL.p(x, y, 0.55), segs=8, r2=0.07 * S)
    lathe(nm('lampHead'), M['sgLampGlass'], [(0.2 * S, 0.0), (0.36 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(x, y, h - 0.05), segs=8)
    lathe(nm('lampCap'), M['sgLamp'], [(0.44 * S, 0.0), (0.12 * S, 0.4 * S), (0.0, 0.5 * S)], PL.p(x, y, h + 0.62), segs=8)


for x in (16.0, 30.0, 44.0, 58.0, 72.0, 86.0):
    lamp(x, 24.9)
for x in (23.0, 37.0, 65.0, 79.0):                                                               # benches between the lamps, facing the church
    for dx in (-2.6, 2.6):
        bx = x + dx
        for sx in (-0.75, 0.75):
            K.box('trim', bx + sx - 0.15, 26.0, bx + sx + 0.15, 26.5, -0.1, 0.42)
        K.box('door', bx - 1.05, 25.95, bx + 1.05, 26.55, 0.42, 0.52)
spots = []
while len(spots) < 40:
    x, y = rng.uniform(4.0, 104.0), rng.uniform(21.0, 52.0)
    if PL.r(x, y) < PL.reach - 4.0:
        spots.append((x, y))
for gx, gy, n in ((RCX - 3.0, 22.0, 5), (RCX + 6.0, 30.0, 4), (30.0, 33.0, 4), (78.0, 38.0, 3), (62.0, 44.0, 4), (20.0, 42.0, 3), (90.0, 28.0, 3), (12.0, 30.0, 3)):
    spots += [(gx + rng.uniform(-1.6, 1.6), gy + rng.uniform(-1.4, 1.4)) for _ in range(n)]
spots += [(FX + rng.uniform(1.5, 4.0), rng.uniform(-3.0, 3.0)) for _ in range(4)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1766)

K.build(ROLES)

R = Matrix.Rotation(math.radians(178.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    if ob.parent is None:
        ob.matrix_world = R @ ob.matrix_world
render('st-gall')
