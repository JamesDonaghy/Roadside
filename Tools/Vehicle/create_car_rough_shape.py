"""Build the rough outside shape of the new car and render it. See CAR_DESIGN_PLAN.md, step 1.

Run from the project root with Blender's Python module available:
    python Tools/Vehicle/create_car_rough_shape.py [--overwrite] [--samples 96] [view ...]
Writes ArtSource/Vehicle/RoughShape/. An existing .blend is only replaced with --overwrite.

Centimetres. X is forward, Z is up and Blender's +Y is the car's left, which Unreal calls -Y.
Parts are modelled with flat sides, then curve_body bends everything together.
"""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy  # Must come first: it makes the other Blender modules available.
import addon_utils
import bmesh
from mathutils import Vector

FOLDER = Path('ArtSource/Vehicle/RoughShape').resolve()
WHEELS = [(125, 77), (125, -77), (-135, 77), (-135, -77)]
WHEEL_RADIUS, WHEEL_WIDTH, HUB_HEIGHT = 29, 17, 30
SIDE = 80        # Half the body width before bending.
CABIN = 75.5     # Half the width of the window section.
MATERIALS = ['Paint', 'Black', 'Glass', 'Cream', 'Steel', 'Tyre', 'Lamp', 'Amber', 'Red', 'White', 'Gap', 'Bare']
random.seed(4)


# --- Shape helpers -----------------------------------------------------------------

def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


def curve_body(v):
    """Bends flat-sided parts into the body's shape: narrower ends and roof, rounded nose, crowned top."""
    x, y, z = v
    t = min(abs(y) / SIDE, 1.05)
    if z < 72:
        width = 0.955 + 0.045 * smooth(18, 72, z)
    elif z < 97:
        width = 1 - 0.018 * smooth(72, 97, z)
    else:
        width = 0.982 - 0.17 * (z - 97) / 47
    end = min(max((abs(x) - 120) / 90, 0), 1.1)
    width *= 1 - (0.085 if x > 0 else 0.06) * end * end
    bend = 11 * smooth(135, 205, x) - 8 * smooth(135, 205, -x)
    if z > 94:
        bend += 7 * smooth(20, 65, x) - 6 * smooth(125, 155, -x)
    crown = 2.6 * smooth(78, 100, z) * (1 - min(t, 1) ** 2)
    # An old knock on the rear right corner.
    knock = max(0, 1 - (Vector((x, y, z)) - Vector((-196, -78, 68))).length / 24) ** 1.3 * 5
    return Vector((x - bend * t ** 2.4 + knock, y * width + knock * 0.7, z + crown))


def make(name, vertices, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    for slot in MATERIALS:
        mesh.materials.append(bpy.data.materials[slot])
    for polygon in mesh.polygons:
        polygon.material_index = MATERIALS.index(material)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    item = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(item)
    return item


def prism(name, outline, y0, y1, material):
    """A side-view outline of (x, z) points, stretched across the car."""
    n = len(outline)
    vertices = [(x, y, z) for y in (y0, y1) for x, z in outline]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return make(name, vertices, faces, material)


def box(name, x0, x1, y0, y1, z0, z1, material):
    return prism(name, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, material)


def circle(x, z, radius, count, start=0.0, sweep=360.0):
    points = count if sweep == 360 else count + 1
    return [(x + radius * math.cos(math.radians(start + sweep * i / count)),
             z + radius * math.sin(math.radians(start + sweep * i / count))) for i in range(points)]


def apply(item, modifier):
    with bpy.context.temp_override(object=item, active_object=item, selected_objects=[item]):
        bpy.ops.object.modifier_apply(modifier=modifier.name)


def bevel(item, width, segments=2, angle=30):
    modifier = item.modifiers.new('Bevel', 'BEVEL')
    modifier.width, modifier.segments = width, segments
    modifier.limit_method, modifier.angle_limit = 'ANGLE', math.radians(angle)
    apply(item, modifier)
    return item


def cut(item, *cutters):
    """Cuts each shape out. The cut faces take the cutter's material."""
    for cutter in cutters:
        modifier = item.modifiers.new('Cut', 'BOOLEAN')
        modifier.operation, modifier.solver = 'DIFFERENCE', 'MANIFOLD'
        modifier.material_mode = 'INDEX'
        modifier.object = cutter
        apply(item, modifier)
        bpy.data.objects.remove(cutter)
    return item


def groove(points, y0, y1, width=1.0, closed=True):
    """Panel gaps along a side-view path.

    Each piece differs by a hair: cutters that share a face can leave holes in the body.
    """
    pairs = list(zip(points, points[1:] + points[:1])) if closed else list(zip(points, points[1:]))
    result = []
    base = width
    for index, ((ax, az), (bx, bz)) in enumerate(pairs):
        width = base + 0.013 * index
        nudge = 0.037 * (index + 1)
        near, far = (y0 + nudge, y1 + nudge) if y0 > 0 else (y0 - nudge, y1 - nudge)
        length = math.hypot(bx - ax, bz - az)
        dx, dz = (bx - ax) / length * width / 2, (bz - az) / length * width / 2
        outline = [(ax - dx - dz, az - dz + dx), (ax - dx + dz, az - dz - dx),
                   (bx + dx + dz, bz + dz - dx), (bx + dx - dz, bz + dz + dx)]
        result.append(prism('Gap', outline, near, far, 'Gap'))
    return result


def inside(point, outline):
    x, z = point
    hit = False
    for (ax, az), (bx, bz) in zip(outline, outline[1:] + outline[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            hit = not hit
    return hit


def finish(item, step=9.0, bend=True, sharp=32, recolour=None):
    """Adds enough geometry to bend, bends it, and sets soft and hard edges."""
    bm = bmesh.new()
    bm.from_mesh(item.data)
    if bend:
        bm.verts.ensure_lookup_table()
        for axis in range(3):
            low = min(v.co[axis] for v in bm.verts)
            high = max(v.co[axis] for v in bm.verts)
            place = math.ceil(low / step) * step + 0.013
            while place < high:
                normal = Vector((axis == 0, axis == 1, axis == 2))
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=0.0005,
                                       plane_co=normal * place, plane_no=normal)
                place += step
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        if recolour:
            recolour(bm.faces)
        for vertex in bm.verts:
            vertex.co = curve_body(vertex.co)
    for face in bm.faces:
        face.smooth = True
    for edge in bm.edges:
        edge.smooth = len(edge.link_faces) == 2 and edge.calc_face_angle(4) < math.radians(sharp) \
            and edge.link_faces[0].material_index == edge.link_faces[1].material_index
    bm.to_mesh(item.data)
    bm.free()
    return item


def open_edges(item):
    """Edges without a face on both sides. Anything above 0 means there is a hole."""
    bm = bmesh.new()
    bm.from_mesh(item.data)
    count = sum(len(edge.link_faces) != 2 for edge in bm.edges)
    bm.free()
    return count


def span(side, a, b):
    return (side * a, side * b) if side > 0 else (side * b, side * a)


# --- The car -----------------------------------------------------------------------

BODY = [(-196, 30), (-186, 23), (188, 23), (199, 33), (204, 56), (203, 79), (197, 86),
        (112, 97), (-196, 97), (-203, 92), (-205, 66), (-201, 38)]
ROOF = [(113, 93), (52, 139.5), (40, 143.5), (-122, 142.5), (-143, 138), (-200, 93)]
# Doors, split where the window section sits on the lower body.
FRONT_DOOR_LOW = [(-31, 102), (-31, 38), (93, 38), (95, 102)]
FRONT_DOOR_HIGH = [(95, 90), (87, 99), (44, 135.5), (-31, 137), (-31, 90)]
REAR_DOOR_LOW = [(-31, 38), (-89, 38), (-93, 56), (-101, 68), (-121, 80), (-121, 102)]
REAR_DOOR_HIGH = [(-31, 137), (-115, 136.5), (-121, 100), (-121, 90)]
FRONT_GLASS = [(80, 100.5), (42, 132.5), (-26, 133), (-26, 100.5)]
REAR_GLASS = [(-36, 100.5), (-36, 133), (-110.5, 132.5), (-116, 100.5)]
SIDE_GLASS = [(-126, 102), (-121.5, 130), (-134, 130), (-160, 102)]


def along(a, b, t, out=0.0):
    """A point part way from a to b, pushed out to the right of that direction."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, nz = (b[1] - a[1]) / length, -(b[0] - a[0]) / length
    return (a[0] + (b[0] - a[0]) * t + nx * out, a[1] + (b[1] - a[1]) * t + nz * out)


def strip(a, b, t0, t1, low, high):
    return [along(a, b, t0, low), along(a, b, t1, low), along(a, b, t1, high), along(a, b, t0, high)]


def build_body(seams=True):
    """The lower body. Without seams there are no panel gaps, for cutting real panels from it."""
    body = bevel(prism('Body', BODY, -SIDE, SIDE, 'Paint'), 4.5, 3)
    wells = []
    for x, y in WHEELS:
        y0, y1 = span(1 if y > 0 else -1, 50, 95)
        wells.append(prism('Well', circle(x, HUB_HEIGHT + 1.5, 34, 28), y0, y1, 'Gap'))
    cut(body, *wells)
    if seams:
        for side in (1, -1):
            y0, y1 = span(side, SIDE - 1.3, SIDE + 4)
            cut(body, *groove(FRONT_DOOR_LOW, y0, y1, closed=False), *groove(REAR_DOOR_LOW, y0, y1, closed=False))
            # Carry the upright gaps over the ledge under the windows.
            y0, y1 = span(side, 70, SIDE + 4)
            cut(body, *[box('Gap', x - 0.47, x + 0.47, y0, y1, 91.3, 100, 'Gap') for x in (94.8, -31, -121)])
    top_a, top_b = (197, 86), (112, 97)
    if seams:
        # Bonnet and hatch gaps.
        for side in (1, -1):
            cut(body, prism('Gap', strip(top_a, top_b, -0.05, 0.93, -6, 1.6), side * 66 - 0.5, side * 66 + 0.5, 'Gap'),
                box('Gap', -210, -200, side * 48.5 - 0.5, side * 48.5 + 0.5, 58, 100, 'Gap'))
        cut(body, prism('Gap', strip(top_a, top_b, 0.925, 0.935, -5, 1.6), -66, 66, 'Gap'),
            box('Gap', 201.5, 210, -66, 66, 80.2, 81.2, 'Gap'), box('Gap', -210, -201.5, -48.5, 48.5, 57.5, 58.5, 'Gap'))
    # Fuel flap.
    cut(body, *groove([(-168, 77), (-182, 77), (-182, 90), (-168, 90)], -SIDE - 4, -SIDE + 1.1, 0.8))
    # One dark front panel holds the lamps and grille. Tail lamps and plate sit in recesses.
    cut(body, box('Recess', 196, 212, -71, 71, 60, 78, 'Black'))
    for side in (1, -1):
        y0, y1 = span(side, 51, 76)
        cut(body, box('Recess', -212, -202, y0, y1, 66, 88, 'Black'))
    cut(body, box('Recess', -212, -203, -27, 27, 65, 79, 'Black'))
    for index in range(3):
        cut(body, prism('Vent', strip(top_a, top_b, 0.80 + index * 0.035, 0.815 + index * 0.035, -5, 1.4), -32, -4, 'Gap'))
    return body


def build_cabin(seams=True):
    """The window section and its glass, ordered: windscreen, rear, then front, rear and quarter for each side."""
    cabin = bevel(prism('Cabin', ROOF, -CABIN, CABIN, 'Paint'), 5, 3)
    for side in (1, -1):
        if seams:
            y0, y1 = span(side, CABIN - 1.2, CABIN + 5)
            cut(cabin, *groove(FRONT_DOOR_HIGH, y0, y1, closed=False), *groove(REAR_DOOR_HIGH, y0, y1, closed=False))
        y0, y1 = span(side, CABIN - 2.4, CABIN + 5)
        cut(cabin, *[bevel(prism('Window', shape, y0, y1, 'Black'), 1.6, 2, 5)
                     for shape in (FRONT_GLASS, REAR_GLASS, SIDE_GLASS)])
    screen, back = (ROOF[0], ROOF[1]), (ROOF[4], ROOF[5])
    cut(cabin, prism('Screen', strip(*reversed(screen), 0.05, 0.93, 3, -2.2), -67, 67, 'Black'),
        prism('Back', strip(*reversed(back), 0.20, 0.93, -2.2, 3), -59, 59, 'Black'))
    for side in (1, -1) if seams else ():
        cut(cabin, prism('Gap', strip(*reversed(back), -0.02, 1.02, -1.2, 3), side * 66 - 0.5, side * 66 + 0.5, 'Gap'))
    glass = [prism('Windscreen', strip(*reversed(screen), 0.07, 0.915, -0.6, -1.8), -65.5, 65.5, 'Glass'),
             prism('RearScreen', strip(*reversed(back), 0.215, 0.915, -1.8, -0.6), -57.5, 57.5, 'Glass')]
    for side in (1, -1):
        y0, y1 = span(side, CABIN - 2.2, CABIN - 1.1)
        glass += [prism('SideGlass', shape, y0, y1, 'Glass') for shape in (FRONT_GLASS, REAR_GLASS, SIDE_GLASS)]
    return cabin, glass


def paint_odd_door(faces, outline):
    """The front left door came from another car."""
    for face in faces:
        c = face.calc_center_median()
        if c.y > 60 and face.material_index == MATERIALS.index('Paint') and inside((c.x, c.z), outline):
            face.material_index = MATERIALS.index('Cream')


def build_details():
    items = []

    def add(item, width=0.0, segments=2):
        if width:
            bevel(item, width, segments)
        items.append(item)
        return item

    add(box('Underbody', -185, 185, -50, 50, 17, 32, 'Gap'))
    for side in (1, -1):
        def slab(name, x0, x1, a, b, z0, z1, material, width=0.0):
            return add(box(name, x0, x1, *span(side, a, b), z0, z1, material), width)

        # Square, bolted-on arches wide enough to cover the tyres.
        for x, _ in WHEELS[::2]:
            middle = HUB_HEIGHT + 1.5
            outer = circle(x, middle, 41, 10, -8, 196)
            inner = circle(x, middle, 34.5, 20, -8, 196)
            add(prism('Arch', outer + inner[::-1], *span(side, 70, 87), 'Black'), 1.2)
            for bolt in range(5):
                a = math.radians(18 + bolt * 36)
                bx, bz = x + 37.8 * math.cos(a), middle + 37.8 * math.sin(a)
                add(prism('Bolt', circle(bx, bz, 1.0, 6), *span(side, 86.5, 87.7), 'Steel'))
            slab('MudFlap', x - 40, x - 38.5, 67, 85, 12, 30, 'Black')
        slab('Sill', -95, 84, 74, 82, 20, 33, 'Black', 1.5)
        slab('Strip', -30, 83, 78, 81.8, 57, 63, 'Black', 1.0)
        slab('Strip', -91, -32, 78, 81.8, 57, 63, 'Black', 1.0)
        slab('Gutter', -126, 41, CABIN - 1, CABIN + 1.2, 138.6, 140, 'Black')
        for x in (-24, -112):
            slab('HandleCup', x, x + 16, 79, 80.3, 82, 88.5, 'Gap', 0.3)
            slab('Handle', x + 1, x + 15, 80, 82.4, 84.8, 87.6, 'Black', 0.8)
        slab('MirrorArm', 71, 76, 76, 85, 100, 103, 'Black', 0.8)
        slab('Mirror', 69, 77, 83, 98, 100, 111, 'Black', 1.8)
        slab('MirrorGlass', 68.5, 69.4, 84.5, 96.5, 101.5, 109.5, 'Glass')
        # Front lamps, with the indicator wrapping the corner.
        slab('LampSurround', 195, 203, 36, 70, 61, 77, 'Black', 0.8)
        slab('Headlamp', 198, 203.8, 38, 68, 62.5, 75.5, 'Lamp', 1.0)
        for index in range(1, 6):
            y = 38 + index * 5
            slab('LampRib', 203, 204.1, y - 0.25, y + 0.25, 63.5, 74.5, 'White')
        slab('Indicator', 191, 202.8, 72, 80.5, 61.5, 76.5, 'Amber', 0.8)
        # Tail lamps: three plain blocks outside the hatch.
        slab('TailLamp', -206, -200, 63, 75, 67.5, 86.5, 'Red', 0.7)
        slab('TailIndicator', -206, -200, 57.3, 62.2, 67.5, 86.5, 'Amber', 0.7)
        slab('ReverseLamp', -206, -200, 52.3, 56.5, 67.5, 86.5, 'White', 0.7)
        # Bumpers wrap round to the arches.
        slab('BumperEnd', 165, 200, 75, 83.5, 37, 55, 'Black', 1.6)
        slab('BumperEnd', -199, -175, 75, 83.5, 37, 55, 'Black', 1.6)
        slab('LowerEnd', 160, 201, 70, 82.5, 22, 38, 'Black', 1.6)
        slab('LowerEnd', -201, -171, 70, 82.5, 22, 38, 'Black', 1.6)
        slab('Overrider', 210, 215, 30, 36, 35, 57, 'Black', 1.2)
        slab('FogLamp', 208, 212.6, 48, 59, 42.5, 49.5, 'Lamp', 0.8)
    add(box('FrontBumper', 194, 211, -83.5, 83.5, 37, 55, 'Black'), 2.2)
    add(box('RearBumper', -212, -194, -83.5, 83.5, 37, 55, 'Black'), 2.2)
    add(box('FrontValance', 180, 203, -82.5, 82.5, 21, 38, 'Black'), 2)
    add(box('RearValance', -203, -182, -82.5, 82.5, 22, 38, 'Black'), 2)
    add(box('BumperSteel', 210.5, 212, -25, 25, 41.5, 50.5, 'Steel'), 0.4)
    for index in range(5):
        z = 61.5 + index * 3.2
        add(box('Grille', 198, 202, -34, 34, z, z + 1.6, 'Black'), 0.4)
    add(box('Plate', -205, -203.5, -24, 24, 66.5, 77.5, 'White'), 0.3)
    add(box('PlateLamp', -207, -203, -14, 14, 80, 83, 'Black'), 0.6)
    add(box('HatchLip', -150, -132, -61, 61, 139, 142, 'Black'), 1)
    add(box('Exhaust', -209, -170, -50, -44.5, 24, 29, 'Steel'), 1.5)
    # A bare metal patch bolted over the rear left corner.
    add(box('Patch', -186, -160, 79.4, 80.7, 72, 91, 'Bare'), 0.3)
    for x in (-184, -173, -162):
        for z in (74, 89):
            add(prism('Rivet', circle(x, z, 0.8, 8), 80.4, 81.4, 'Steel'))
    for y in (-30, 22):
        a, b = ROOF[0], ROOF[1]
        add(prism('Wiper', strip(b, a, 0.86, 0.885, -0.8, 1.2), y - 24, y + 24, 'Black'))
    return items


def build_roof_rack():
    """An idea to judge, not part of the car yet. Only drawn in its own picture."""
    parts = [box('RackRail', -112, 30, *span(side, 50, 53), 151, 154, 'Black') for side in (1, -1)]
    parts += [box('RackBar', x - 1.5, x + 1.5, -52, 52, 151.5, 153.5, 'Black') for x in (-104, -60, -16, 22)]
    for side in (1, -1):
        parts += [box('RackFoot', x - 3, x + 3, *span(side, 50, 57), 142, 152, 'Black') for x in (-104, 22)]
        parts.append(bevel(box('WorkLampBody', 27, 34, *span(side, 22, 38), 154, 165, 'Black'), 1.2))
        parts.append(bevel(box('WorkLamp', 33.5, 35, *span(side, 23.5, 36.5), 155.5, 163.5, 'Lamp'), 0.6))
    for part in parts:
        for vertex in part.data.vertices:
            vertex.co.y *= 0.93
        finish(part, bend=False)
        part.hide_render = True
    return parts


def build_wheel(x, y, index):
    """Steel wheels. One has lost its hub cap."""
    side = 1 if y > 0 else -1
    outer = side * WHEEL_WIDTH / 2
    parts = []

    def ring(name, profile, material, count=32):
        n = len(profile)
        vertices = [(x + r * math.cos(2 * math.pi * i / count), y + w * side, HUB_HEIGHT + r * math.sin(2 * math.pi * i / count))
                    for i in range(count) for w, r in profile]
        faces = [(i * n + k, i * n + (k + 1) % n, ((i + 1) % count) * n + (k + 1) % n, ((i + 1) % count) * n + k)
                 for i in range(count) for k in range(n)]
        parts.append(make(name, vertices, faces, material))

    half = WHEEL_WIDTH / 2
    r = WHEEL_RADIUS
    ring('Tyre', [(-half + 2, 17), (-half, 20), (-half, 25.5), (-half + 2, r - 1.2), (half - 2, r - 1.2), (half, 25.5),
                  (half, 20), (half - 2, 17)], 'Tyre', 40)
    for i in range(26):
        a = 2 * math.pi * i / 26
        for lane, shift in ((-5.2, 0), (0, 0.5), (5.2, 0)):
            b = a + shift * 2 * math.pi / 26
            block = box('Tread', -2.3, 2.3, y + lane - 2.2, y + lane + 2.2, r - 1.6, r, 'Tyre')
            for vertex in block.data.vertices:
                px, pz = vertex.co.x, vertex.co.z
                vertex.co.x = x + px * math.cos(b) + pz * math.sin(b)
                vertex.co.z = HUB_HEIGHT - px * math.sin(b) + pz * math.cos(b)
            parts.append(block)
    ring('Rim', [(-half + 3, 16.5), (-half + 3, 18), (half - 1.2, 18.4), (half - 0.4, 17.6), (half - 1.4, 16.2)], 'Steel')
    y0, y1 = sorted((y + side * (half - 6), y + side * (half - 4)))
    disc = prism('Disc', circle(x, HUB_HEIGHT, 16.8, 32), y0, y1, 'Steel')
    cut(disc, *[prism('Slot', circle(x + 11.6 * math.cos(math.radians(a)), HUB_HEIGHT + 11.6 * math.sin(math.radians(a)), 2.3, 12),
                      y0 - 3, y1 + 3, 'Gap') for a in range(0, 360, 45)])
    parts.append(disc)
    y0, y1 = sorted((y + side * (half - 4.2), y + side * (half - (3 if index == 0 else 0.8))))
    parts.append(bevel(prism('Hub', circle(x, HUB_HEIGHT, 5.2 if index == 0 else 7.2, 20), y0, y1, 'Steel'), 0.8))
    if index == 0:
        for a in range(45, 405, 90):
            y0, y1 = sorted((y + side * (half - 4.2), y + side * (half - 1.8)))
            parts.append(prism('Nut', circle(x + 7.6 * math.cos(math.radians(a)), HUB_HEIGHT + 7.6 * math.sin(math.radians(a)), 1.1, 6),
                               y0, y1, 'Bare'))
    return [finish(part, bend=False) for part in parts]


# --- Materials: simple previews of paint, rust and grime ----------------------------

def material(name, colour, roughness=0.5, metallic=0.0, fade=0.0, rust=0.0, grime=0.5, emission=0.0):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    nodes, links = result.node_tree.nodes, result.node_tree.links
    shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    result.diffuse_color = (*colour, 1)

    def node(kind, **values):
        n = nodes.new(kind)
        for key, value in values.items():
            setattr(n, key, value)
        return n

    def maths(operation, a, b, c=None):
        n = node('ShaderNodeMath', operation=operation)
        n.use_clamp = True
        for socket, value in zip(n.inputs, (a, b, c)):
            if isinstance(value, (int, float)):
                socket.default_value = value
            elif value is not None:
                links.new(value, socket)
        return n.outputs[0]

    def noise(scale, detail=6):
        n = node('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, detail
        links.new(place.outputs['Position'], n.inputs['Vector'])
        return n.outputs[0]

    def ramp(value, low, high):
        n = node('ShaderNodeMapRange')
        links.new(value, n.inputs['Value'])
        n.inputs['From Min'].default_value, n.inputs['From Max'].default_value = low, high
        return n.outputs[0]

    def mix(amount, a, b):
        n = node('ShaderNodeMix', data_type='RGBA')
        links.new(amount, n.inputs[0])
        for socket, value in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(value, tuple):
                socket.default_value = (*value, 1)
            else:
                links.new(value, socket)
        return n.outputs[2]

    place = node('ShaderNodeNewGeometry')
    split, normal = node('ShaderNodeSeparateXYZ'), node('ShaderNodeSeparateXYZ')
    links.new(place.outputs['Position'], split.inputs[0])
    links.new(place.outputs['Normal'], normal.inputs[0])
    height = split.outputs[2]
    result_colour = colour
    rough = roughness
    if fade:
        pale = tuple(0.55 * c + 0.45 * (sum(colour) / 3 + 0.16) for c in colour)
        up = maths('MULTIPLY', ramp(normal.outputs[2], 0.2, 1.0), ramp(noise(0.018), 0.25, 0.7))
        result_colour = mix(maths('MULTIPLY', up, fade), result_colour, pale)
        blotch = maths('MULTIPLY', ramp(noise(0.05), 0.45, 0.8), 0.35)
        result_colour = mix(blotch, result_colour, tuple(c * 0.6 for c in colour))
    if rust:
        low = ramp(height, 66, 34)
        spots = ramp(maths('ADD', noise(0.07, 10), maths('MULTIPLY', low, 0.15)), 0.69 - 0.03 * rust, 0.72)
        result_colour = mix(spots, result_colour, (0.12, 0.043, 0.018))
        rough = maths('ADD', roughness, maths('MULTIPLY', spots, 0.4))
    if grime:
        dirt = maths('MULTIPLY', ramp(height, 80, 22), ramp(noise(0.045, 8), 0.25, 0.65))
        dirt = maths('MULTIPLY', dirt, grime)
        result_colour = mix(dirt, result_colour, (0.085, 0.066, 0.046))
        rough = maths('ADD', rough, maths('MULTIPLY', dirt, 0.4))
    if isinstance(result_colour, tuple):
        shader.inputs['Base Color'].default_value = (*result_colour, 1)
    else:
        links.new(result_colour, shader.inputs['Base Color'])
    if isinstance(rough, float):
        shader.inputs['Roughness'].default_value = rough
    else:
        links.new(rough, shader.inputs['Roughness'])
    shader.inputs['Metallic'].default_value = metallic
    if emission:
        shader.inputs['Emission Color'].default_value = (*colour, 1)
        shader.inputs['Emission Strength'].default_value = emission
    return result


def make_materials():
    material('Paint', (0.050, 0.150, 0.145), 0.42, fade=0.9, rust=1.0, grime=0.85)
    material('Cream', (0.42, 0.36, 0.24), 0.5, fade=0.4, rust=1.0, grime=0.85)
    material('Black', (0.022, 0.022, 0.023), 0.62, grime=0.6)
    material('Gap', (0.004, 0.004, 0.004), 0.9, grime=0.15)
    material('Glass', (0.012, 0.017, 0.018), 0.08, grime=0.0)
    material('Steel', (0.20, 0.20, 0.19), 0.5, 0.75, rust=1.6, grime=0.7)
    material('Bare', (0.36, 0.36, 0.35), 0.42, 0.85, rust=1.2, grime=0.3)
    material('Tyre', (0.018, 0.017, 0.016), 0.88, grime=0.8)
    material('Lamp', (0.62, 0.60, 0.52), 0.16, grime=0.2)
    material('Amber', (0.55, 0.17, 0.015), 0.25, grime=0.2)
    material('Red', (0.30, 0.012, 0.010), 0.25, grime=0.2)
    material('White', (0.52, 0.50, 0.45), 0.4, grime=0.4)


# --- Pictures ----------------------------------------------------------------------

VIEWS = {  # Camera position, target, lens in mm (or width in cm for a flat view), night
    '1_front_left': ((560, 430, 165), (6, 0, 72), 55, False),
    '2_rear_right': ((-540, -440, 185), (-6, 0, 74), 55, False),
    '3_left_side': ((0, 1500, 85), (0, 0, 85), None, False),
    '4_right_side': ((0, -1500, 85), (0, 0, 85), None, False),
    '5_front': ((1500, 0, 85), (0, 0, 85), None, False),
    '6_rear': ((-1500, 0, 85), (0, 0, 85), None, False),
    '7_top': ((0, 0, 1500), (0, 0, 0), None, False),
    '8_eye_level': ((330, 330, 168), (40, 10, 78), 32, False),
    '9_night': ((640, 400, 110), (60, 0, 68), 46, True),
    '10_roof_rack_idea': ((560, 430, 185), (6, 0, 82), 52, False),
}


def render(names, samples, rack):
    addon_utils.enable('cycles')
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    preferences = bpy.context.preferences.addons['cycles'].preferences
    try:
        preferences.compute_device_type = 'OPTIX'
        preferences.get_devices()
        for device in preferences.devices:
            device.use = device.type == 'OPTIX'
        scene.cycles.device = 'GPU'
    except TypeError:
        pass  # No NVIDIA card: the processor renders the same pictures more slowly.
    scene.cycles.samples, scene.cycles.use_denoising = samples, True
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.render.image_settings.file_format, scene.render.image_settings.quality = 'JPEG', 90
    scene.view_settings.view_transform = 'AgX'
    stage = bpy.data.collections.new('Preview')
    scene.collection.children.link(stage)

    def light(name, kind, location, target, energy, colour, size=1.0):
        data = bpy.data.lights.new(name, kind)
        data.energy, data.color = energy, colour
        if kind == 'AREA':
            data.size = size
        item = bpy.data.objects.new(name, data)
        item.location = location
        item.rotation_euler = (Vector(target) - Vector(location)).to_track_quat('-Z', 'Y').to_euler()
        stage.objects.link(item)
        return item

    ground_material = material('PreviewGround', (0.16, 0.16, 0.155), 0.75, grime=0)
    bpy.ops.mesh.primitive_plane_add(size=30000)
    ground = bpy.context.object
    ground.name = 'PreviewGround'
    ground.data.materials.append(ground_material)
    world = bpy.data.worlds.new('Preview')
    scene.world = world
    world.use_nodes = True
    sky = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    sun = light('PreviewSun', 'SUN', (500, 700, 900), (0, 0, 0), 3.6, (1.0, 0.92, 0.82))
    sun.data.angle = math.radians(12)
    lamps = []
    for side in (1, -1):
        lamp = light('PreviewHeadlamp', 'SPOT', (216, side * 52, 69), (900, side * 80, 0), 3.0e6, (1.0, 0.78, 0.5))
        lamp.data.spot_size, lamp.data.spot_blend = math.radians(75), 0.8
        lamps.append(lamp)
    moon = light('PreviewMoon', 'AREA', (100, 900, 700), (0, 0, 60), 5.0e6, (0.45, 0.62, 0.85), 500)
    camera = bpy.data.objects.new('PreviewCamera', bpy.data.cameras.new('PreviewCamera'))
    camera.data.clip_start, camera.data.clip_end = 10, 100000
    stage.objects.link(camera)
    scene.camera = camera
    lens = bpy.data.materials['Lamp'].node_tree.nodes
    lens = next(n for n in lens if n.type == 'BSDF_PRINCIPLED').inputs
    for name in names:
        position, target, view, night = VIEWS[name]
        camera.location = position
        camera.rotation_euler = (Vector(target) - Vector(position)).to_track_quat('-Z', 'Y').to_euler()
        if view:
            camera.data.type, camera.data.lens = 'PERSP', view
        else:
            camera.data.type, camera.data.ortho_scale = 'ORTHO', 470
            if name.endswith('top'):
                camera.rotation_euler = (0, 0, 0)
        sun.hide_render, moon.hide_render = night, not night
        for part in rack:
            part.hide_render = 'rack' not in name
        for lamp in lamps:
            lamp.hide_render = not night
        sky.inputs[0].default_value = (0.030, 0.045, 0.060, 1) if night else (0.58, 0.63, 0.66, 1)
        sky.inputs[1].default_value = 1.0 if night else 1.15
        lens['Emission Color'].default_value = (1.0, 0.72, 0.42, 1)
        lens['Emission Strength'].default_value = 14 if night else 0
        scene.render.filepath = str(FOLDER / (name + '.jpg'))
        bpy.ops.render.render(write_still=True)


def main():
    arguments = argparse.ArgumentParser()
    arguments.add_argument('--overwrite', action='store_true')
    arguments.add_argument('--samples', type=int, default=96)
    arguments.add_argument('--no-pictures', action='store_true', help='only build and check the shape')
    arguments.add_argument('views', nargs='*')
    options = arguments.parse_args(sys.argv[1:])
    unknown = set(options.views) - set(VIEWS)
    if unknown:
        raise SystemExit(f'Unknown views: {sorted(unknown)}. Choose from {sorted(VIEWS)}')
    blend = FOLDER / 'RoadsideCarRoughShape.blend'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 0.01
    make_materials()
    body = build_body()
    cabin, glass = build_cabin()
    details = build_details()
    finish(body, recolour=lambda faces: paint_odd_door(faces, FRONT_DOOR_LOW))
    finish(cabin, recolour=lambda faces: paint_odd_door(faces, FRONT_DOOR_HIGH))
    for item in glass + details:
        finish(item)
    for index, (x, y) in enumerate(WHEELS):
        build_wheel(x, y, index)
    rack = build_roof_rack()
    for item in (body, cabin):
        print('CHECK %s: %d open edges' % (item.name, open_edges(item)))
    corners = [v.co for item in bpy.data.objects if item.type == 'MESH' and item not in rack for v in item.data.vertices]
    size = [max(c[axis] for c in corners) - min(c[axis] for c in corners) for axis in range(3)]
    triangles = sum(len(p.vertices) - 2 for item in bpy.data.objects if item.type == 'MESH' and item not in rack for p in item.data.polygons)
    print('SIZE length %.0f width %.0f height %.0f, body width %.0f, %d triangles' % (
        *size, max(v.co.y for v in body.data.vertices) * 2, triangles))
    FOLDER.mkdir(parents=True, exist_ok=True)
    if options.overwrite or not blend.exists():
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(blend))
        print('Wrote', blend)
    else:
        print('Kept the existing', blend)
    if not options.no_pictures:
        render(options.views or list(VIEWS), options.samples, rack)


if __name__ == '__main__':
    main()
