"""The inside of the new car: seats, dashboard, steering wheel and trim. Used by create_car_parts.py.

Same space as the rough shape: centimetres, X forward, Z up, +Y on the car's left, where the driver sits.
"""
import math

import bpy
from mathutils import Matrix, Vector

import create_car_rough_shape as shape
from create_car_rough_shape import bevel, box, circle, cut, make, prism, span

DRIVER = 35            # Middle of the driver's seat, to the left of the car's middle.
# High enough for the dials to show through it.
STEERING_WHEEL = Vector((37, DRIVER, 88))
STEERING_WHEEL_TILT = 24
PREVIEW_MATERIALS = {    # Colour, roughness and grime for the Blender preview.
    'Cloth': ((0.115, 0.105, 0.085), 0.95, 0.3), 'ClothDark': ((0.040, 0.042, 0.045), 0.9, 0.3),
    'Lining': ((0.27, 0.25, 0.21), 0.95, 0.0),
    # Separate materials for whatever lights up in the game.
    'Headlamp': ((0.62, 0.60, 0.52), 0.16, 0.1), 'TailLamp': ((0.30, 0.012, 0.010), 0.25, 0.1),
    'DialMark': ((0.62, 0.58, 0.48), 0.5, 0.0), 'DialWarning': ((0.45, 0.03, 0.02), 0.5, 0.0),
    'DialNeedle': ((0.65, 0.16, 0.02), 0.5, 0.0),
}


class Face:
    """A tilted flat surface facing the driver. Shapes on it are drawn as (right, up) and raised towards them."""

    def __init__(self, origin, tilt):
        a = math.radians(tilt)
        self.origin, self.tilt = Vector(origin), tilt
        towards, up, right = Vector((-math.cos(a), 0, math.sin(a))), Vector((math.sin(a), 0, math.cos(a))), Vector((0, -1, 0))
        self.matrix = Matrix.Translation(self.origin) @ Matrix((right, towards, up)).transposed().to_4x4()

    def place(self, item):
        item.data.transform(self.matrix)
        item.data.flip_normals()  # The axes above are mirrored.
        return item

    def plate(self, name, outline, low, high, material):
        return self.place(prism(name, outline, low, high, material))


def rigid(items, anchor):
    """Moves items with the bent body around them, without bending the items themselves."""
    offset = shape.curve_body(Vector(anchor)) - Vector(anchor)
    for item in items:
        item.data.transform(Matrix.Translation(offset))
        item['rigid'] = True
    return items


def rectangle(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def build_front_seat(side):
    middle = side * DRIVER
    items = []

    def pad(name, outline, half, material, width=2.5, offset=0.0):
        items.append(bevel(prism(name, outline, middle + offset - half, middle + offset + half, material), width, 3))

    # Cushion and backrest: a softer middle between firm side bolsters.
    pad('Cushion', [(-32, 45), (17, 47), (19, 53), (13, 56.5), (-30, 53)], 16, 'Cloth')
    pad('Back', [(-34, 51), (-26, 52), (-39.5, 105), (-49, 105)], 15.5, 'Cloth')
    for edge in (-1, 1):
        pad('CushionSide', [(-32, 44), (17, 46), (18, 55), (11, 59.5), (-30, 57)], 4, 'ClothDark', 2.2, edge * 19.5)
        pad('BackSide', [(-35, 50), (-22, 53), (-35, 96), (-42, 103), (-50, 103)], 4, 'ClothDark', 2.2, edge * 18.5)
    pad('BackShell', [(-37, 47), (-33, 47), (-47, 104.5), (-51, 104.5)], 21, 'Trim', 1.2)
    pad('Headrest', [(-50, 110), (-41.5, 109), (-43.5, 124), (-50, 124)], 11, 'ClothDark')
    for edge in (-5, 5):
        pad('HeadrestPost', [(-46.5, 102), (-45.3, 102), (-46.6, 112), (-47.8, 112)], 0.6, 'Steel', 0.2, edge)
    # Seams across the cloth, sunk into the padding.
    for item, lines in ((items[0], [((-20, 53.4), 12), ((-6, 54.6), 12), ((7, 55.8), 12)]),
                        (items[1], [((-29.5, 66), -15), ((-33.2, 80), -15), ((-36.7, 94), -15)])):
        cut(item, *[box('Seam', x - (0.35 if tilt > 0 else 1.4), x + (0.35 if tilt > 0 else 2), middle - 13.5, middle + 13.5,
                        z - (1 if tilt > 0 else 0.35), z + (2.5 if tilt > 0 else 0.35), 'ClothDark')
                    for (x, z), tilt in lines])
    for edge in (-16, 16):
        pad('Rail', rectangle(-34, 16, 33, 37), 1.5, 'Steel', 0.4, edge)
        pad('SeatFrame', rectangle(-30, 12, 37, 46), 1.2, 'Black', 0.4, edge)
    if side > 0:
        # Tape over a split in the driver's seat.
        items.append(prism('Tape', [(-12, 55.2), (-3, 56.0), (-3, 56.35), (-12, 55.55)], middle - 13, middle - 3, 'Bare'))
        items.append(prism('Tape', [(-9.5, 55.55), (-5.5, 55.9), (-5.5, 56.5), (-9.5, 56.1)], middle - 15, middle - 1, 'Bare'))
    return rigid(items, (-15, middle, 60))


def build_rear_seat():
    items = [box('RearBase', -98, -69, -64, 64, 32, 47, 'Trim'), box('RearBase', -123, -98, -46, 46, 32, 50, 'Trim'),
             bevel(prism('RearCushion', [(-99, 45), (-66, 46), (-64.5, 55), (-69, 59), (-97, 55)], -64, 64, 'ClothDark'), 2.5, 3),
             bevel(prism('RearBack', [(-104, 52), (-95.5, 53), (-107, 101), (-114, 101)], -62, 62, 'ClothDark'), 2.5, 3)]
    for side in (1, -1):
        y0, y1 = span(side, 6, 54)
        items += [bevel(prism('RearPad', [(-97, 52), (-68, 55), (-68, 59.5), (-72, 60.3), (-96, 56.6)], y0, y1, 'Cloth'), 1.5, 3),
                  bevel(prism('RearPad', [(-98, 58), (-95, 59), (-104.6, 98), (-108, 98)], y0, y1, 'Cloth'), 1.2, 3)]
    return items


def build_dashboard():
    """The parts that follow the shape of the body, then the ones that keep their own."""
    main = bevel(prism('Dashboard', [(90, 62), (68, 61), (60, 67), (57.5, 83), (63, 90.5), (72, 92), (103, 92), (103, 88), (90, 88)],
                       -68.5, 68.5, 'Trim'), 1.6, 3)
    lower = bevel(prism('KneePanel', [(88, 48), (76, 49), (69, 63), (88, 63)], -68, 68, 'Black'), 1.0)
    bent = [main, lower]
    fixed = []

    # Middle column with the radio, heater and a cubby, running into the floor tunnel.
    bent.append(bevel(prism('Console', [(88, 33), (54, 33), (49, 46), (55.5, 85), (62, 90), (88, 90)], -13, 13, 'Trim'), 1.2))
    bent.append(bevel(prism('Tunnel', [(60, 32), (-62, 32), (-62, 40), (-30, 43), (52, 43), (60, 48)], -9, 9, 'Trim'), 1.8))
    front = Face((55.0, 0, 82), 9.4)
    items = [front.plate('Cubby', rectangle(-10.5, 10.5, -31, -24), -0.5, 0.25, 'Gap'),
             front.plate('Radio', rectangle(-10.5, 10.5, -21.5, -14.5), -0.5, 0.7, 'Black'),
             front.plate('RadioDisplay', rectangle(-4.5, 5.5, -17.6, -15.4), 0.5, 0.9, 'Gap'),
             front.plate('Tape slot', rectangle(-4.5, 5.5, -20.4, -19), 0.5, 0.85, 'Gap'),
             front.plate('Heater', rectangle(-10.5, 10.5, -12.8, -6.8), -0.5, 0.5, 'Black')]
    for x in (-7.5, 8.2):
        items.append(front.plate('RadioKnob', circle(x, -18, 1.3, 14), 0.6, 2.2, 'Trim'))
    for row, x in ((-8.6, -3), (-11, 4)):
        items += [front.plate('HeaterSlot', rectangle(-8.5, 8.5, row - 0.25, row + 0.25), 0.4, 0.6, 'Gap'),
                  front.plate('HeaterLever', rectangle(x - 0.7, x + 0.7, row - 0.8, row + 0.8), 0.5, 1.7, 'White')]
    for low in (-9.8, 0.6):
        items += vent(front, low, low + 9.2, -5.3, 0.9)
    fixed += rigid(items, (55, 0, 75))

    # Outer vents and the glove box, facing back into the cabin.
    face = Face((57.6, 0, 82.6), -8.9)
    for side in (1, -1):
        middle = -side * 60.5
        fixed += rigid(vent(face, middle - 6, middle + 6, -6.5, -0.5), (57.6, side * 60.5, 80))
    lid = [bevel(face.plate('GloveBox', rectangle(18.5, 52, -13.8, -1), -0.5, 0.6, 'Black'), 0.5),
           bevel(face.plate('GloveCatch', rectangle(33, 38, -4.4, -2.4), 0.4, 1.3, 'Steel'), 0.3)]
    fixed += rigid(lid, (57.6, -35, 76))
    fixed += build_dials()

    # Gear lever, handbrake and pedals.
    lever = [prism('GearGaiter', [(14, 42.5), (30, 42.5), (24.5, 49), (20.5, 49)], -5, 5, 'Black'),
             prism('GearLever', [(21.8, 47), (23.2, 47), (20.7, 61), (19.3, 61)], -0.7, 0.7, 'Steel'),
             bevel(prism('GearKnob', circle(20, 63, 2.5, 14), -2.3, 2.3, 'Black'), 0.9),
             bevel(prism('Handbrake', [(-22, 42), (-17, 42), (6, 50.5), (5, 53), (-22, 46)], -1.4, 1.4, 'Black'), 0.7)]
    for x, half in ((DRIVER + 13, 3), (DRIVER + 2, 3.4), (DRIVER - 9, 2.4)):
        lever += [bevel(prism('Pedal', [(74, 40), (75.5, 39.5), (79.5, 47), (78, 47.7)], x - half, x + half, 'Black'), 0.4),
                  prism('PedalArm', [(77, 44), (78, 43.5), (86, 58), (85, 58.5)], x - 0.6, x + 0.6, 'Steel')]
    return bent, fixed + rigid(lever, (20, 0, 45))


def vent(face, x0, x1, z0, z1):
    items = [bevel(face.plate('VentFrame', rectangle(x0, x1, z0, z1), -0.5, 0.7, 'Black'), 0.3),
             face.plate('VentHole', rectangle(x0 + 0.8, x1 - 0.8, z0 + 0.8, z1 - 0.8), 0.5, 0.75, 'Gap')]
    for index in range(3):
        z = z0 + (z1 - z0) * (index + 1) / 4
        items.append(face.plate('VentSlat', rectangle(x0 + 0.8, x1 - 0.8, z - 0.3, z + 0.3), 0.6, 1.0, 'Trim'))
    return items


def lettering(face, text, x, z, size, material='DialMark'):
    """Flat text on a dial, centred on (x, z)."""
    curve = bpy.data.curves.new('Text', 'FONT')
    curve.body, curve.size, curve.resolution_u = text, size, 2
    curve.align_x, curve.align_y = 'CENTER', 'CENTER'
    holder = bpy.data.objects.new('Text', curve)
    bpy.context.scene.collection.objects.link(holder)
    bpy.context.view_layer.update()
    flat = bpy.data.meshes.new_from_object(holder.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    item = face.place(make('Lettering', [(x + v.co.x, 0.62, z + v.co.y) for v in flat.vertices],
                           [tuple(p.vertices) for p in flat.polygons], material))
    towards = face.matrix.to_3x3() @ Vector((0, 1, 0))
    for polygon in item.data.polygons:
        if polygon.normal.dot(towards) < 0:
            polygon.flip()
    bpy.data.objects.remove(holder)
    return item


# Name, middle (across the panel), size, marks, which marks warn, numbers or letters beside marks, and the label.
# Needles sweep 270 degrees clockwise from the lower left. RoadsideHatchback.cpp has the matching ranges.
DIAL_FACE = Face((58.65, DRIVER, 91), 11.6)
DIAL_START, DIAL_SWEEP = 225, 270
DIALS = [
    ('Speed', -5.35, 5.1, 9, (), {0: '0', 2: '40', 4: '80', 6: '120', 8: '160'}, 'km/h'),
    ('Temperature', 5.35, 5.1, 7, (5, 6), {0: '20', 2: '60', 4: '100', 6: '140'}, 'TEMP C'),
    ('Fuel', -14.0, 3.3, 5, (0,), {0: 'E', 4: 'F'}, 'FUEL'),
    ('Battery', 14.0, 3.3, 5, (0,), {0: '0', 4: '100'}, 'BATT'),
]


def body_offset(anchor):
    return shape.curve_body(Vector(anchor)) - Vector(anchor)


def build_dials():
    """Speed and engine temperature, with smaller fuel and battery dials. The needles are separate parts."""
    half = 20.5
    hood = bevel(prism('DialHood', [(57, 83), (60.2, 98.6), (52, 100.8), (52, 102.4), (67, 102.4), (84, 91), (84, 83)],
                       DRIVER - half, DRIVER + half, 'Trim'), 0.8)
    ends = [bevel(prism('DialHoodEnd', [(56, 83), (52, 100.8), (52, 102.4), (67, 102.4), (84, 91), (84, 83)], *y, 'Trim'), 0.7)
            for y in ((DRIVER - half - 1.2, DRIVER - half + 1.2), (DRIVER + half - 1.2, DRIVER + half + 1.2))]
    face = DIAL_FACE
    items = [hood, *ends]
    items.append(face.plate('DialPanel', rectangle(-19.2, 19.2, -6.6, 6.6), -0.4, 0.15, 'Black'))
    for _, x, radius, marks, warnings, numbers, label in DIALS:
        items += [face.plate('DialRim', circle(x, 0, radius, 32), 0.1, 0.45, 'Steel'),
                  face.plate('Dial', circle(x, 0, radius - 0.35, 32), 0.3, 0.55, 'Gap')]
        large = radius > 4
        for index in range(marks):
            a = math.radians(DIAL_START - DIAL_SWEEP * index / (marks - 1))
            c, s, near, far = math.cos(a), math.sin(a), radius - (1.5 if large else 1.2), radius - 0.55
            w = 0.14
            colour = 'DialWarning' if index in warnings else 'DialMark'
            items.append(face.plate('Tick', [(x + near * c + w * s, near * s - w * c), (x + far * c + w * s, far * s - w * c),
                                             (x + far * c - w * s, far * s + w * c), (x + near * c - w * s, near * s + w * c)],
                                    0.5, 0.65, colour))
            if index in numbers:
                reach = radius - (2.35 if large else 1.75)
                items.append(lettering(face, numbers[index], x + reach * c, reach * s, 1.25 if large else 1.05, colour))
        items.append(lettering(face, label, x, -radius * 0.62, 1.05 if large else 0.85))
    return rigid(items, (62, DRIVER, 91))


def build_needles():
    """Each needle points at the start of its dial, modelled flat around its own middle.

    Returns name: (items, position, tilt in degrees).
    """
    flat = Face((0, 0, 0), 0)
    a = math.radians(DIAL_START)
    c, s = math.cos(a), math.sin(a)
    needles = {}
    for name, x, radius, *_ in DIALS:
        far, w = radius - 1.0, 0.24 if radius > 4 else 0.18
        items = [flat.plate('Needle', [(-0.9 * c + w * s, -0.9 * s - w * c), (far * c + 0.06 * s, far * s - 0.06 * c),
                                       (far * c - 0.06 * s, far * s + 0.06 * c), (-0.9 * c - w * s, -0.9 * s + w * c)], 0.72, 0.86, 'DialNeedle'),
                 flat.plate('NeedleCap', circle(0, 0, 0.7, 14), 0.6, 1.0, 'Black')]
        needles[name + 'Needle'] = (items, DIAL_FACE.matrix @ Vector((x, 0, 0)) + body_offset((62, DRIVER, 91)), DIAL_FACE.tilt)
    return needles


def build_steering_wheel():
    """A separate part, modelled flat around its own middle so that it can turn. Returned like a needle."""
    face = Face((0, 0, 0), 0)
    around, across = 48, 10
    radius, thickness = 18.3, 1.25
    vertices = []
    for i in range(around):
        a = 2 * math.pi * i / around
        for k in range(across):
            b = 2 * math.pi * k / across
            r = radius + thickness * math.cos(b)
            vertices.append((r * math.cos(a), thickness * math.sin(b), r * math.sin(a)))
    faces = [(i * across + k, i * across + (k + 1) % across, ((i + 1) % around) * across + (k + 1) % across,
              ((i + 1) % around) * across + k) for i in range(around) for k in range(across)]
    items = [face.place(make('WheelRim', vertices, faces, 'Black'))]
    for side in (1, -1):
        items.append(bevel(face.plate('Spoke', [(side * 4, -3.2), (side * 18, -1.4), (side * 18, 1.0), (side * 4, 2.2)], -1.6, -0.4, 'Black'), 0.4))
    items += [bevel(face.plate('Spoke', [(-1.7, -18), (1.7, -18), (2.6, -3), (-2.6, -3)], -1.6, -0.4, 'Black'), 0.4),
              bevel(face.plate('Horn', [(-6.5, -4.6), (6.5, -4.6), (7.2, 0), (6, 4), (-6, 4), (-7.2, 0)], -2.6, 0.3, 'Trim'), 0.9, 3)]
    return items, STEERING_WHEEL + body_offset(STEERING_WHEEL), STEERING_WHEEL_TILT


def build_steering_column():
    face = Face(STEERING_WHEEL, STEERING_WHEEL_TILT)
    column = [bevel(face.plate('Column', circle(0, -0.5, 4.2, 16), -24, -2.6, 'Trim'), 0.8)]
    for side in (1, -1):
        column.append(bevel(face.plate('Stalk', [(side * 3, -0.2), (side * 15, 1.8), (side * 15, 3.0), (side * 3, 1.2)], -6.4, -5.4, 'Black'), 0.3))
    return rigid(column, STEERING_WHEEL)


def build_door_trim(side):
    """Returns the front and the rear door's inner panel. They come off with the door."""
    y0, y1 = span(side, 69.4, 72.6)
    # Wider than the door itself, so no daylight shows through the gaps around it.
    front = [bevel(prism('DoorCard', [(-27, 35.5), (87.5, 35.5), (87.5, 94), (-27, 95)], y0, y1, 'Trim'), 0.8)]
    rear = [bevel(prism('DoorCard', [(-35, 35.5), (-90.6, 35.5), (-94.6, 55.3), (-102.2, 66.6), (-122.6, 78.9), (-122.6, 94), (-35, 95)], y0, y1, 'Trim'), 0.8)]
    inner = span(side, 68.6, 69.8)
    front.append(bevel(prism('DoorCloth', [(-20, 74), (48, 74), (48, 90), (-20, 91)], *inner, 'Cloth'), 0.4))
    rear.append(bevel(prism('DoorCloth', [(-42, 74), (-94, 74), (-106, 84), (-106, 90), (-42, 91)], *inner, 'Cloth'), 0.4))
    for items, start in ((front, -14), (rear, -84)):
        items += [bevel(box('ArmRest', start, start + 36, *span(side, 63.5, 70), 67, 72, 'Black'), 1.5, 3),
                  bevel(box('DoorPull', start + 38, start + 45, *span(side, 67.4, 69.2), 77, 80, 'Steel'), 0.5),
                  bevel(prism('Winder', circle(start + 24, 58, 2, 14), *span(side, 67.2, 70), 'Black'), 0.4),
                  bevel(box('WinderArm', start + 23, start + 33, *span(side, 66.4, 67.6), 57.2, 58.8, 'Black'), 0.4),
                  bevel(prism('WinderKnob', circle(start + 32, 58, 1.2, 12), *span(side, 63.8, 67), 'Black'), 0.4)]
    front.append(bevel(prism('DoorPocket', [(-18, 44), (18, 44), (18, 54), (-18, 54)], *span(side, 65.5, 70), 'Black'), 0.8))
    return front, rear


def build_ceiling():
    items = [prism('Lining', [(39, 137.9), (39, 138.7), (-119, 137.7), (-119, 136.9)], -66, 66, 'Lining')]
    for side in (1, -1):
        items.append(bevel(prism('Visor', [(44, 135.2), (43, 137), (28, 137.4), (28, 136)], *span(side, 13, 56), 'Lining'), 0.6))
    mirror = [bevel(prism('CabinMirror', [(38.6, 126.5), (41.5, 126), (42.3, 131), (39.4, 131.5)], -9, 9, 'Black'), 0.8),
              prism('CabinMirrorGlass', [(38.3, 127), (38.8, 126.9), (39.5, 130.9), (39.0, 131)], -8.2, 8.2, 'Glass'),
              prism('CabinMirrorPost', [(41, 129), (42.5, 129), (44.5, 138), (43, 138)], -1, 1, 'Black')]
    return items + rigid(mirror, (40, 0, 128))


def build_floor():
    items = []
    for side in (1, -1):
        items += [bevel(box('Mat', 22, 72, *span(side, 14, 62), 32.8, 34, 'Black'), 0.4),
                  bevel(box('Mat', -66, -40, *span(side, 12, 60), 32.8, 34, 'Black'), 0.4)]
    return items


def build_interior():
    """Everything inside, grouped by the part of the car it belongs to."""
    bent, fixed = build_dashboard()
    groups = {'Body': bent + fixed + build_steering_column() + build_front_seat(1) + build_front_seat(-1)
              + build_rear_seat() + build_ceiling() + build_floor()}
    for side, label in ((1, 'Left'), (-1, 'Right')):
        groups['Front' + label + 'Door'], groups['Rear' + label + 'Door'] = build_door_trim(side)
    return groups


def build_moving_parts():
    return {'SteeringWheel': build_steering_wheel(), **build_needles()}
