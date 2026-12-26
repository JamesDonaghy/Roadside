"""The new car's engine bay and boot, and its five removable mechanical parts. Used by create_car_parts.py.

Same space as the rough shape: centimetres, X forward, Z up, +Y on the car's left.
Parts are modelled where they sit in the car. Everything else here stays on the body.
"""
import math

from mathutils import Vector

import create_car_rough_shape as shape
from create_car_rough_shape import bevel, box, circle, cut, make, prism, span
from car_interior import rigid

# The hole for the engine, between the front wheels, below the shelves at each side.
WELL = [(103, 36), (190, 36), (190, 75), (97, 75), (97, 62)]
WELL_HALF = 45


def tube(name, points, radius, material, sides=10):
    """A round bar or hose along a line of points. Two points make a cylinder at any angle."""
    points = [Vector(p) for p in points]
    vertices, faces = [], []
    normal = None
    for i, point in enumerate(points):
        ahead = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        if normal is None:
            normal = ahead.orthogonal().normalized()
        normal = (normal - ahead * normal.dot(ahead)).normalized()
        other = ahead.cross(normal)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            vertices.append(point + (normal * math.cos(a) + other * math.sin(a)) * radius)
    for i in range(len(points) - 1):
        for k in range(sides):
            j = (k + 1) % sides
            faces.append((i * sides + k, i * sides + j, (i + 1) * sides + j, (i + 1) * sides + k))
    faces += [tuple(range(sides)), tuple(range(len(vertices) - sides, len(vertices)))]
    return make(name, vertices, faces, material)


def hose(name, points, radius, material, sides=10, steps=5):
    """A tube with its corners rounded off."""
    points = [Vector(p) for p in points]
    path = []
    for i in range(len(points) - 1):
        a, b, c, d = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        for k in range(steps):
            t = k / steps
            path.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return tube(name, path + [points[-1]], radius, material, sides)


def hull(points):
    """The outline around a set of (x, z) points."""
    points = sorted(set(points))
    result = []
    for ordered in (points, points[::-1]):
        side = []
        for p in ordered:
            while len(side) > 1 and ((side[-1][0] - side[-2][0]) * (p[1] - side[-2][1])
                                     - (side[-1][1] - side[-2][1]) * (p[0] - side[-2][0])) <= 0:
                side.pop()
            side.append(p)
        result += side[:-1]
    return result


# --- The removable parts -----------------------------------------------------------

def build_engine():
    """Four cylinders across the car, with the gearbox on the left and the belt on the right."""
    items = [bevel(box('Block', 129, 151, -20, 22, 50, 65, 'Steel'), 1.0),
             bevel(prism('Sump', [(131, 51), (149, 51), (147, 42.5), (135, 42.5)], -18, 20, 'Black'), 1.0),
             bevel(box('Head', 127.5, 152.5, -19.5, 21.5, 65.4, 71.5, 'Bare'), 0.7),
             box('Gasket', 128.5, 151.5, -20.2, 22.2, 64.7, 65.7, 'Black'),
             bevel(prism('Cover', [(131, 71), (149, 71), (148, 76), (144, 78), (136, 78), (132, 76)], -18.5, 20.5, 'Red'), 0.8)]
    for y in range(-14, 21, 10):
        items += [box('Rib', 134, 146, y - 0.5, y + 0.5, 77.5, 78.6, 'Bare'), box('BlockRib', 128.4, 151.6, y - 0.8, y + 0.8, 51, 64, 'Steel')]
    items += [tube('OilCap', [(140, 11, 77.5), (140, 11, 80)], 2.4, 'Black', 14),
              tube('Dipstick', [(150.5, 18, 55), (154, 19, 74)], 0.35, 'Steel', 6),
              tube('DipstickEnd', [(153.8, 17.6, 75), (153.8, 20.4, 75)], 0.9, 'Amber', 8)]
    # Gearbox, wider where it meets the engine.
    items += [bevel(prism('BellHousing', circle(140, 54, 12, 20), 22, 28, 'Bare'), 0.6),
              bevel(prism('Gearbox', circle(140, 53, 9.5, 12), 28, 40, 'Bare'), 1.2)]
    for index in range(8):
        a = math.radians(index * 45)
        items.append(prism('Bolt', circle(140 + 10.8 * math.cos(a), 54 + 10.8 * math.sin(a), 0.8, 6), 27.8, 28.8, 'Steel'))
    # Belt, pulleys and alternator.
    pulleys = [(140, 50, 6), (141, 64, 4.5), (155, 63, 3.2)]
    items += [prism('Pulley', circle(x, z, r, 20), -24, -20, 'Steel') for x, z, r in pulleys]
    items += [prism('PulleyBolt', circle(x, z, 1.1, 6), -24.8, -23.8, 'Bare') for x, z, _ in pulleys]
    belt = prism('Belt', hull([p for x, z, r in pulleys for p in circle(x, z, r + 0.6, 24)]), -23, -21, 'Black')
    cut(belt, prism('Belt', hull([p for x, z, r in pulleys for p in circle(x, z, r - 0.1, 24)]), -25, -19, 'Black'))
    items += [belt, bevel(prism('Alternator', circle(155, 63, 5, 16), -19, -9, 'Bare'), 0.8)]
    for y in (-17, -14, -11):
        items.append(prism('AlternatorVent', circle(155, 63, 5.15, 16), y - 0.4, y + 0.4, 'Black'))
    # Exhaust in front, intake behind.
    for y in (-3, 4, 11, 18):
        items.append(hose('Exhaust', [(151, y, 68), (156, y, 67), (158, (y + 8) / 2, 60), (157, 8, 52)], 1.6, 'Steel', 8, 4))
        items.append(hose('Intake', [(129, y, 69), (124, y, 70), (120.5, y, 73)], 1.7, 'Bare', 8, 4))
    items += [bevel(box('ExhaustEnd', 154.5, 160, 4.5, 11.5, 43, 53, 'Steel'), 0.8),
              bevel(box('IntakeBox', 117.5, 123.5, -6, 21, 71, 76.5, 'Bare'), 1.2),
              tube('Throttle', [(120.5, -5.5, 73.7), (120.5, -11, 73.7)], 2.8, 'Steel', 14),
              hose('AirHose', [(120.5, -10, 73.7), (123, -21, 74), (135, -29, 73), (150, -31.5, 71)], 3.1, 'Black', 12),
              tube('HoseClip', [(120.5, -10.8, 73.7), (120.7, -12, 73.7)], 3.4, 'Steel', 12)]
    # Plug leads run to the distributor on the end of the head.
    items += [bevel(prism('Distributor', circle(135, 69, 3.4, 12), 21, 26, 'Black'), 0.6)]
    for index, y in enumerate((-9, 1, 11, 18)):
        items.append(hose('PlugLead', [(151.8, y, 70.5), (153, y + 1, 74), (148 - index, 20, 79 - index * 0.5), (137, 25.5, 71)], 0.45, 'Black', 6, 5))
    items += [tube('WaterNeck', [(147, -10, 70), (158, -14, 73)], 2.2, 'Bare', 12), tube('WaterClip', [(156.5, -13.5, 72.6), (157.4, -13.8, 72.8)], 2.6, 'Steel', 12)]
    return items


def build_battery():
    items = [bevel(box('Case', 161, 177, 36.5, 59.5, 60.5, 76, 'Black'), 0.6), bevel(box('Lid', 160.6, 177.4, 36, 60, 76, 79, 'ClothDark'), 0.6),
             box('Label', 160.4, 161.2, 41, 55, 64, 73, 'White'), box('LabelBand', 160.3, 160.6, 41, 55, 69, 71.4, 'Amber')]
    for y, colour in ((40.5, 'Red'), (55.5, 'Black')):
        items += [tube('Terminal', [(165, y, 78.5), (165, y, 80.5)], 1.0, 'Bare', 12), tube('TerminalRing', [(165, y, 78.6), (165, y, 79.4)], 1.9, colour, 12)]
    for y in range(40, 58, 4):
        items.append(tube('CellCap', [(172, y, 78.8), (172, y, 79.5)], 1.2, 'Black', 10))
    return items


def build_air_filter():
    items = [bevel(box('FilterLow', 156, 180, -60, -37, 60.5, 68, 'Black'), 1.0), bevel(box('FilterLid', 156, 180, -60, -37, 68.6, 74, 'Black'), 1.2),
             box('FilterEdge', 155.4, 180.6, -60.6, -36.4, 67.9, 68.7, 'White')]
    items += [box('LidRib', 159, 177, y - 0.5, y + 0.5, 73.8, 74.7, 'Black') for y in (-55, -51, -47, -43)]
    for x in (162, 174):
        items += [box('Clip', x - 1, x + 1, y - 0.4, y + 0.4, 66, 71, 'Bare') for y in (-60.8, -36.2)]
    items += [tube('FilterOutlet', [(157, -41, 71), (151, -36, 71)], 2.7, 'Black', 12), tube('OutletClip', [(153.5, -38.1, 71), (152.6, -37.3, 71)], 3.1, 'Steel', 12)]
    return items


def build_radiator():
    items = [box('Core', 183.5, 186.5, -28, 28, 42, 74, 'Gap'), bevel(box('TankLeft', 181.8, 188, 28, 33, 40.5, 76, 'Black'), 0.8),
             bevel(box('TankRight', 181.8, 188, -33, -28, 40.5, 76, 'Black'), 0.8), box('FrameTop', 182.8, 187.2, -29, 29, 73.5, 75, 'Bare'),
             box('FrameLow', 182.8, 187.2, -29, 29, 41.5, 43, 'Bare')]
    items += [box('Fin', 183, 187, -28, 28, 44 + index * 1.75, 44.7 + index * 1.75, 'Steel') for index in range(17)]
    items += [tube('Cap', [(185, -30.5, 75.8), (185, -30.5, 77.8)], 2.3, 'Bare', 14),
              tube('TopHose', [(183, -30.5, 70), (174, -27, 71)], 2.2, 'Black', 12), tube('LowHose', [(183, 30.5, 45), (174, 27, 45)], 2.2, 'Black', 12)]
    # Electric fan on the engine side. The circle is drawn flat, then turned to face the engine.
    def turned(name, outline, x0, x1, material):
        vertices = [(x, 2 + p, 58 + q) for x in (x0, x1) for p, q in outline]
        n = len(outline)
        return make(name, vertices, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], material)
    ring = turned('FanRing', circle(0, 0, 14.5, 28), 178.5, 182.6, 'Black')
    items += [cut(ring, turned('FanRing', circle(0, 0, 13.5, 28), 170, 190, 'Black')), turned('Hub', circle(0, 0, 3.4, 14), 178, 182, 'Black')]
    for index in range(6):
        a = math.radians(index * 60)
        c, s = math.cos(a), math.sin(a)
        blade = [(3 * c + 1.2 * s, 3 * s - 1.2 * c), (13 * c + 1.2 * s, 13 * s - 1.2 * c), (13 * c - 3.6 * s, 13 * s + 3.6 * c), (3 * c - 1.8 * s, 3 * s + 1.8 * c)]
        items.append(turned('Blade', blade, 179.6, 180.4, 'ClothDark'))
        if index % 2 == 0:
            items.append(tube('FanArm', [(182, 2, 58), (182.4, 2 + 14 * c, 58 + 14 * s)], 0.6, 'Black', 6))
    return items


def build_fuel_tank():
    outline = [(-183, 54), (-180, 50.8), (-150, 50.8), (-147, 54), (-147, 67), (-150, 70.5), (-180, 70.5), (-183, 67)]
    items = [bevel(prism('Tank', outline, -30, 30, 'Steel'), 1.8, 3)]
    items.append(bevel(prism('Seam', [(-184, 60), (-146, 60), (-146, 61.2), (-184, 61.2)], -31, 31, 'Steel'), 0.3))
    for y in (-18, 18):
        band = prism('Band', [(x + (0.5 if x > -165 else -0.5), z + (0.5 if z > 60 else -0.1)) for x, z in outline], y - 1.6, y + 1.6, 'Black')
        items.append(band)
    items += [bevel(box('Press', -176, -154, y - 6.5, y + 6.5, 70, 71.3, 'Steel'), 0.6) for y in (-8, 8)]
    items += [tube('Filler', [(-170, -25, 69.5), (-170, -28, 73)], 2.6, 'Black', 12), tube('Sender', [(-158, 24, 70), (-158, 24, 71.8)], 3, 'Bare', 14),
              tube('SenderPlug', [(-158, 24, 71.5), (-158, 24, 73)], 1, 'White', 8)]
    return items


# --- What stays on the car ---------------------------------------------------------

def build_bay():
    bent, fixed = [], []
    for side in (1, -1):
        # Covers over the front wheels, with the suspension mount on top.
        x, middle = shape.WHEELS[0][0], shape.HUB_HEIGHT + 1.5
        cover = prism('Cover', circle(x, middle, 36.5, 28), *span(side, 45.5, 69), 'Paint')
        cut(cover, prism('Cover', circle(x, middle, 34, 28), *span(side, 47.5, 95), 'Gap'), box('Cover', x - 60, x + 60, *span(side, 40, 95), -20, 34, 'Paint'))
        bent.append(cover)
        fixed += [tube('Tower', [(x, side * 55, 64), (x, side * 55, 72)], 7.5, 'Paint', 20), tube('TowerCap', [(x, side * 55, 71.8), (x, side * 55, 73)], 5, 'Black', 18),
                  tube('TowerNut', [(x, side * 55, 72.8), (x, side * 55, 75)], 1.2, 'Steel', 6)]
        for k in range(3):
            a = math.radians(30 + k * 120)
            fixed.append(tube('TowerBolt', [(x + 6.3 * math.cos(a), side * 55 + 6.3 * math.sin(a), 71.8)] + [(x + 6.3 * math.cos(a), side * 55 + 6.3 * math.sin(a), 73)], 0.7, 'Steel', 6))
        # Drive shaft, frame rail and engine mount.
        fixed += [tube('Shaft', [(136, side * 27, 46), (126, side * 52, 33)], 1.6, 'Steel', 10), tube('ShaftBoot', [(134.5, side * 31, 44), (131.5, side * 38, 40)], 3.4, 'Black', 12),
                  bevel(box('Rail', 104, 189, *span(side, 38.5, 45.5), 35.5, 42, 'Paint'), 0.8),
                  bevel(box('MountBracket', 135, 145, *span(side, 41.5, 45.5), 42, 54, 'Black'), 0.6), tube('MountRubber', [(140, side * 40.5, 49), (140, side * 45, 49)], 3, 'Black', 14)]
    fixed += [bevel(box('Crossmember', 162, 171, -45.2, 45.2, 35.5, 39.5, 'Black'), 0.8),
              bevel(box('BatteryTray', 159, 179, 34.5, 61.5, 58.6, 60.3, 'Black'), 0.4), bevel(box('FilterTray', 158, 178, -60, -36, 58.6, 60.3, 'Black'), 0.4)]
    # Radiator feet: they stay when the radiator comes out.
    fixed += [bevel(box('RadiatorFoot', 180.5, 189.5, y - 3, y + 3, 35.8, 40.3, 'Black'), 0.5) for y in (-30.5, 30.5)]
    # Brakes and bottles along the back.
    fixed += [tube('Servo', [(98, 33, 73), (107, 33, 73)], 9, 'Black', 24), tube('MasterCylinder', [(106, 33, 73), (119, 33, 73)], 2.2, 'Bare', 12),
              bevel(box('BrakeFluid', 109, 118, 29.5, 36.5, 75, 80.5, 'White'), 0.8), tube('BrakeCap', [(113.5, 33, 80), (113.5, 33, 82)], 2, 'Black', 12),
              bevel(box('Washer', 98, 112, -62, -48, 60, 75, 'White'), 1.2), tube('WasherCap', [(108, -55, 74.5), (108, -55, 76.8)], 2.4, 'Black', 12),
              bevel(box('FuseBox', 98, 111, 49, 62, 60, 71.5, 'Black'), 0.8), bevel(box('FuseLid', 97.5, 111.5, 48.5, 62.5, 71.5, 73, 'ClothDark'), 0.5),
              bevel(box('Plate', 98.2, 98.9, -14, 4, 66, 72, 'Bare'), 0.2)]
    # Wires and hoses that stay behind. The battery leads end beside its terminals.
    fixed += [hose('Loom', [(108, 52, 75), (106, 44, 78), (101, 22, 76), (100, -10, 76), (101, -44, 76), (103, -50, 75)], 1.0, 'Black', 8),
              hose('LeadRed', [(110, 55, 76), (136, 64, 76), (152, 62, 76), (157.5, 45, 80)], 0.8, 'Red', 8),
              hose('LeadBlack', [(150, 63.5, 62), (153, 63, 72), (157.5, 57, 80)], 0.8, 'Black', 8),
              hose('LampLoom', [(150, 62.5, 61.5), (170, 62.5, 61.5), (188, 52, 62), (190, 20, 77), (190, -20, 77), (188, -52, 62)], 0.8, 'Black', 8),
              hose('HeaterHose', [(98, -22, 66), (104, -23, 67), (110, -23, 63)], 1.5, 'Black', 10), hose('HeaterHose', [(98, -28, 66), (104, -29, 67), (110, -29, 63)], 1.5, 'Black', 10)]
    return bent + rigid(fixed, (140, 0, 60))


def build_boot():
    items = [bevel(box('Carpet', -192, -117, -45, 45, 49.8, 50.5, 'ClothDark'), 0.3)]
    # Rests on each side of the tank, with a peg at each corner.
    for y in (-34.5, 34.5):
        items.append(bevel(box('Cradle', -184, -146, y - 2, y + 2, 50.2, 54.5, 'Black'), 0.6))
        items += [tube('CradlePeg', [(x, y, 54), (x, y, 56)], 0.9, 'Steel', 8) for x in (-179, -151)]
    # Filler pipe from the flap to beside the tank, and the wire for the gauge.
    items += [hose('FillerPipe', [(-175, -73, 83), (-174, -64, 81), (-172, -50, 76), (-170.5, -33, 75.5)], 2.8, 'Black', 12),
              tube('FillerClip', [(-171.5, -44, 75.8), (-171.4, -42.6, 75.7)], 3.2, 'Steel', 12), hose('SenderWire', [(-120, 40, 51), (-135, 41, 51), (-150, 40, 52), (-154, 34, 60)], 0.5, 'Black', 6)]
    # Jack and wheel brace, held against the left side.
    items += [bevel(box('JackBase', -190, -176, 50, 58, 50.2, 52, 'Red'), 0.4), tube('JackPost', [(-183, 54, 52), (-183, 54, 66)], 2, 'Red', 10), tube('JackHead', [(-183, 54, 66), (-183, 54, 68)], 3, 'Steel', 10),
              hose('WheelBrace', [(-188, 62, 51), (-188, 62, 70), (-188, 62, 74), (-186, 61, 76), (-178, 60, 77)], 0.8, 'Steel', 8)]
    sill = bevel(box('SillPlate', -201, -190.5, -46, 46, 57, 58.35, 'Black'), 0.3)
    items += [tube('Latch', [(-197, -3, 60.5), (-197, 3, 60.5)], 0.6, 'Steel', 8)]
    items += [tube('LatchPost', [(-197, y, 58), (-197, y, 60.5)], 0.6, 'Steel', 8) for y in (-3, 3)]
    return [sill] + rigid(items, (-160, 0, 60))


PARTS = {'Engine': build_engine, 'Battery': build_battery, 'AirFilter': build_air_filter,
         'Radiator': build_radiator, 'FuelTank': build_fuel_tank}
