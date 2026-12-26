"""Turn the approved car shape into a hollow body with separate panels, wheels and mechanical parts, and export them.

Run from the project root with Blender's Python module available:
    python Tools/Vehicle/create_car_parts.py [--overwrite]
Writes ArtSource/Vehicle/Car/RoadsideCar.blend, and FBX files, textures and car_parts.json into
Intermediate/VehicleSource/Car for import_car.py. An existing .blend is only replaced with --overwrite.

The shape itself comes from create_car_rough_shape.py. Everything is cut while the sides are flat, then bent.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import create_car_rough_shape as shape
import car_engine_bay
import car_interior
import car_wear
from create_car_rough_shape import box, circle, cut, prism, span, strip

BLEND = Path('ArtSource/Vehicle/Car/RoadsideCar.blend').resolve()
FOLDER = Path('Intermediate/VehicleSource/Car').resolve()
# Trim is the plain inside of the cabin, boot and engine bay.
shape.MATERIALS += ['Trim', *car_interior.PREVIEW_MATERIALS]

FRONT_DOOR = [(-31, 38), (93, 38), (95, 96), (87, 99), (44, 135.5), (-31, 137)]
REAR_DOOR = [(-31, 38), (-31, 137), (-115, 136.5), (-121, 100), (-121, 80), (-101, 68), (-93, 56), (-89, 38)]
# Shelves at each side of the engine bay. The hole between them is in car_engine_bay.py.
BAY = [(98, 60), (192, 60), (192, 100), (117, 100), (117, 84), (98, 78)]
CABIN_LOW = [(88, 33), (88, 92), (-197, 92), (-197, 50), (-122, 50), (-122, 33)]
CABIN_HIGH = [(123.5, 85), (52, 139.5), (40, 143.5), (-122, 142.5), (-143, 138), (-210.1, 85)]
WALL = 72.5   # Half the width of the space inside.
GAP = 0.45    # Half the gap between two panels.


def inset(outline, distance):
    """Moves every side of a side-view outline inwards. Negative distances grow it."""
    n = len(outline)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
    turn = 1 if area > 0 else -1
    result = []
    for i in range(n):
        p, q, r = (Vector(outline[k % n]) for k in (i - 1, i, i + 1))
        a, b = (q - p).normalized(), (r - q).normalized()
        na, nb = Vector((-a.y, a.x)) * turn, Vector((-b.y, b.x)) * turn
        result.append(tuple(q + (na + nb) * (distance / (1 + na.dot(nb)))))
    return result


def combine(item, other, operation):
    modifier = item.modifiers.new('Combine', 'BOOLEAN')
    modifier.operation, modifier.solver, modifier.material_mode = operation, 'MANIFOLD', 'INDEX'
    modifier.object = other
    shape.apply(item, modifier)
    bpy.data.objects.remove(other)
    return item


def copy(item, name):
    result = item.copy()
    result.data = item.data.copy()
    result.name = name
    bpy.context.scene.collection.objects.link(result)
    return result


def cabin_space():
    return [prism('Space', CABIN_LOW, -WALL, WALL, 'Trim'),
            prism('Space', inset(CABIN_HIGH, 4), -WALL + 0.02, WALL - 0.02, 'Trim')]


def bonnet_region(grow):
    outline = [(118.5, 92.2), (194, 82.4), (196, 81), (215, 81), (215, 102), (118.5, 102)]
    return prism('Region', inset(outline, -grow), -66 - grow, 66 + grow, 'Paint')


def hatch_region(grow):
    top, low = Vector((-143, 138)), Vector((-196.2, 96))
    out = Vector((-0.62, 0.785))
    window = [tuple(p) for p in (top + out * 4, low + out * 4, low - out * 4.5, top - out * 4.5)]
    region = prism('Region', inset(window, -grow), -66 - grow, 66 + grow, 'Paint')
    tail = box('Tail', -215 - grow, -190 + grow, -48.5 - grow, 48.5 + grow, 58 - grow, 99, 'Paint')
    return combine(region, tail, 'UNION')


def door_region(outline, side, grow):
    # Panels stop at the space inside, while the opening in the body reaches past it.
    y0, y1 = span(side, WALL + 0.05 if grow < 0 else WALL - 5, 95)
    return prism('Region', inset(outline, -grow), y0, y1, 'Paint')


def join(name, items):
    for item in items:
        assert [m.name for m in item.data.materials] == shape.MATERIALS, item.name
    with bpy.context.temp_override(active_object=items[0], object=items[0], selected_editable_objects=items,
                                   selected_objects=items):
        bpy.ops.object.join()
    items[0].name = items[0].data.name = name
    return items[0]


def tidy(name, item):
    """Drops unused materials, adds simple box-mapped UVs, one repeat per metre, and stores the wear."""
    mesh = item.data
    used = sorted({p.material_index for p in mesh.polygons})
    materials = [mesh.materials[i] for i in used]
    indices = [used.index(p.material_index) for p in mesh.polygons]
    mesh.materials.clear()
    for material in materials:
        mesh.materials.append(material)
    mesh.polygons.foreach_set('material_index', indices)
    layer = mesh.uv_layers.new(name='UVMap')
    for polygon in mesh.polygons:
        axis = max(range(3), key=lambda k: abs(polygon.normal[k]))
        u, v = [(1, 2), (0, 2), (0, 1)][axis]
        for loop in polygon.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            layer.data[loop].uv = (co[u] / 100, co[v] / 100)
    car_wear.store(name, item)


def repaint(item, old, new):
    old, new = shape.MATERIALS.index(old), shape.MATERIALS.index(new)
    for polygon in item.data.polygons:
        if polygon.material_index == old:
            polygon.material_index = new


def build_shell():
    """Returns the hollow body, a dictionary of panels cut from it, and the glass."""
    body = shape.build_body(seams=False)
    cabin, glass = shape.build_cabin(seams=False)
    solid = combine(body, cabin, 'UNION')
    screen, back = (shape.ROOF[0], shape.ROOF[1]), (shape.ROOF[4], shape.ROOF[5])
    # Set the glass into its frame instead of on top of it.
    glass[0].data.transform(Matrix.Translation((-1.0, 0, -1.3)))
    glass[1].data.transform(Matrix.Translation((1.0, 0, -1.3)))
    # Openings all the way through, leaving a lip for the glass to sit against.
    cut(solid, prism('Screen', strip(*reversed(screen), 0.08, 0.905, 0, 12), -64.5, 64.5, 'Black'),
        prism('Back', strip(*reversed(back), 0.225, 0.905, 0, 12), -56.5, 56.5, 'Black'))
    for side in (1, -1):
        y0, y1 = span(side, 60, shape.CABIN)
        cut(solid, *[prism('Window', inset(outline, 1.2), y0, y1, 'Black')
                     for outline in (shape.FRONT_GLASS, shape.REAR_GLASS, shape.SIDE_GLASS)])

    panels = {'Bonnet': combine(copy(solid, 'Bonnet'), bonnet_region(-GAP), 'INTERSECT'),
              'RearHatch': cut(combine(copy(solid, 'RearHatch'), hatch_region(-GAP), 'INTERSECT'), *cabin_space())}
    doors = [(end + label + 'Door', outline, side) for side, label in ((1, 'Left'), (-1, 'Right'))
             for end, outline in (('Front', FRONT_DOOR), ('Rear', REAR_DOOR))]
    for name, outline, side in doors:
        panels[name] = combine(copy(solid, name), door_region(outline, side, -GAP), 'INTERSECT')

    cut(solid, *cabin_space(), prism('Space', BAY, -66, 66, 'Paint'),
        prism('Space', car_engine_bay.WELL, -car_engine_bay.WELL_HALF, car_engine_bay.WELL_HALF, 'Paint'), bonnet_region(GAP), hatch_region(GAP),
        *[door_region(outline, side, GAP) for _, outline, side in doors])
    return solid, panels, glass


def build_car():
    solid, panels, glass = build_shell()
    groups = {'Body': [solid, glass[0]], 'RearHatch': [panels['RearHatch'], glass[1]], 'Bonnet': [panels['Bonnet']]}
    for index, label in enumerate(('Left', 'Right')):
        front, rear, quarter = glass[2 + index * 3:5 + index * 3]
        groups['Front' + label + 'Door'] = [panels['Front' + label + 'Door'], front]
        groups['Rear' + label + 'Door'] = [panels['Rear' + label + 'Door'], rear]
        groups['Body'].append(quarter)
    for item in shape.build_details():
        kind = item.name.split('.')[0]
        centre = sum((Vector(corner) for corner in item.bound_box), Vector()) / 8
        label = 'Left' if centre.y > 0 else 'Right'
        if kind == 'Headlamp':
            repaint(item, 'Lamp', 'Headlamp')
        elif kind == 'TailLamp':
            repaint(item, 'Red', 'TailLamp')
        if kind in ('HatchLip', 'Plate', 'PlateLamp'):
            groups['RearHatch'].append(item)
        elif kind in ('Strip', 'Handle', 'HandleCup', 'Mirror', 'MirrorArm', 'MirrorGlass'):
            groups[('Front' if centre.x > -31 else 'Rear') + label + 'Door'].append(item)
        else:
            groups['Body'].append(item)
    for side in (1, -1):
        # Rubber seals behind the door gaps, bolts through the bumper and a lock under each front handle.
        for outline in (FRONT_DOOR, REAR_DOOR):
            seal = prism('Seal', inset(outline, -1.7), *span(side, 69.6, 72.2), 'Gap')
            groups['Body'].append(cut(seal, prism('Seal', inset(outline, 1.5), *span(side, 60, 80), 'Gap')))
        for x in (171, 181, -181, -191):
            groups['Body'].append(prism('Bolt', circle(x, 46, 1.1, 6), *span(side, 83, 84.3), 'Steel'))
        groups['Front' + ('Left' if side > 0 else 'Right') + 'Door'].append(
            prism('Lock', circle(-4, 86, 1.1, 14), *span(side, 79, 80.7), 'Steel'))
        # The post between the doors, and covers over the rear wheels inside the car.
        groups['Body'].append(box('Post', -36, -26, *span(side, 64, 71.5), 32, 141, 'Trim'))
        x = shape.WHEELS[2][0]
        cover = prism('Cover', circle(x, shape.HUB_HEIGHT + 1.5, 36.5, 28), *span(side, 47, 78), 'Trim')
        cut(cover, prism('Cover', circle(x, shape.HUB_HEIGHT + 1.5, 34, 28), *span(side, 50, 95), 'Gap'),
            box('Cover', x - 60, x + 60, *span(side, 40, 95), -20, 24, 'Trim'))
        groups['Body'].append(cover)
    # A made-up registration, readable from behind.
    groups['RearHatch'].append(car_interior.lettering(car_interior.Face((-205, 0, 72), 0), 'RSD 417', 0, 0, 9.5, 'Gap'))
    for name, items in car_interior.build_interior().items():
        groups[name] += items
    groups['Body'] += car_engine_bay.build_bay() + car_engine_bay.build_boot()
    for name in ('Body', 'Bonnet', 'RearHatch', 'FrontLeftDoor', 'FrontRightDoor', 'RearLeftDoor', 'RearRightDoor'):
        holes = shape.open_edges(groups[name][0])
        print('CHECK %s: %d open edges, %d faces' % (name, holes, len(groups[name][0].data.polygons)))
        if holes:
            raise RuntimeError(name + ' has holes')
    repaint(panels['FrontLeftDoor'], 'Paint', 'Cream')
    parts = {}
    for name, items in groups.items():
        for item in items:
            shape.finish(item, bend=not item.get('rigid'))
        parts[name] = join(name, items)
    for name, build in car_engine_bay.PARTS.items():
        parts[name] = join(name, [shape.finish(item, bend=False) for item in build()])
    for name, (items, pivot, tilt) in car_interior.build_moving_parts().items():
        parts[name] = join(name, [shape.finish(item, bend=False) for item in items])
        parts[name]['pivot'], parts[name]['tilt'] = pivot, tilt
    for index, ((x, y), name) in enumerate(zip(shape.WHEELS, ('FrontLeft', 'FrontRight', 'RearLeft', 'RearRight'))):
        parts[name + 'Wheel'] = join(name + 'Wheel', shape.build_wheel(x, y, index))
    return parts


def build_skeleton(body):
    """One upright chassis bone and a bone in the middle of each wheel, named as the C++ expects."""
    rig = bpy.data.objects.new('Armature', bpy.data.armatures.new('Armature'))
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    chassis = rig.data.edit_bones.new('chassis')
    chassis.head, chassis.tail = (0, 0, 0), (0, 0, 10)
    for (x, y), name in zip(shape.WHEELS, ('wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr')):
        bone = rig.data.edit_bones.new(name)
        bone.head, bone.tail = (x, y, shape.HUB_HEIGHT), (x, y, shape.HUB_HEIGHT + 10)
        bone.parent = chassis
    bpy.ops.object.mode_set(mode='OBJECT')
    body.vertex_groups.new(name='chassis').add(range(len(body.data.vertices)), 1.0, 'REPLACE')
    body.parent = rig
    body.modifiers.new('Armature', 'ARMATURE').object = rig
    return rig


def export(items, name, **extra):
    bpy.ops.object.select_all(action='DESELECT')
    for item in items:
        item.select_set(True)
    bpy.context.view_layer.objects.active = items[0]
    bpy.ops.export_scene.fbx(filepath=str(FOLDER / (name + '.fbx')), use_selection=True, add_leaf_bones=False,
                             bake_anim=False, axis_forward='-Y', axis_up='Z', apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='FACE',
                             colors_type='LINEAR', **extra)


def main():
    arguments = argparse.ArgumentParser()
    arguments.add_argument('--overwrite', action='store_true')
    options = arguments.parse_args(sys.argv[1:])
    if BLEND.exists() and not options.overwrite:
        raise SystemExit(f'{BLEND} exists. Use --overwrite only if nobody has edited it by hand.')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 0.01
    shape.make_materials()
    shape.material('Trim', (0.045, 0.043, 0.040), 0.8, grime=0.3)
    for name, (colour, roughness, grime) in car_interior.PREVIEW_MATERIALS.items():
        shape.material(name, colour, roughness, grime=grime)
    parts = build_car()
    places = {}
    for name, item in parts.items():
        tidy(name, item)
        corners = [v.co for v in item.data.vertices]
        low, high = (Vector([pick(c[k] for c in corners) for k in range(3)]) for pick in (min, max))
        if name == 'Body':
            centre = Vector()
        elif 'pivot' in item:
            # Already modelled around its own middle.
            centre = Vector(item['pivot'])
        elif name.endswith('Wheel'):
            x, y = shape.WHEELS[('FrontLeft', 'FrontRight', 'RearLeft', 'RearRight').index(name[:-5])]
            centre = Vector((x, y, shape.HUB_HEIGHT))
        else:
            centre = Vector([round(value, 1) for value in (low + high) / 2])
        if 'pivot' in item:
            item.rotation_euler = (0, math.radians(item['tilt']), 0)
        else:
            item.data.transform(Matrix.Translation(-centre))
        item.location = centre
        # Unreal's Y points right, Blender's points left.
        places[name] = {'place': [centre.x, -centre.y, centre.z], 'size': [round(v, 1) for v in high - low]}
        if 'tilt' in item:
            places[name]['tilt'] = item['tilt']
        print('PART %s at %s size %s, %d triangles' % (
            name, places[name]['place'], places[name]['size'], sum(len(p.vertices) - 2 for p in item.data.polygons)))
    rig = build_skeleton(parts['Body'])
    flap = shape.curve_body(Vector((-175, -shape.SIDE, 83.5)))
    lamp = shape.curve_body(Vector((206, 53, 69)))
    places['Fuel flap'] = {'place': [flap.x, -flap.y, flap.z]}
    places['Headlamp'] = {'place': [lamp.x, -lamp.y, lamp.z]}

    BLEND.parent.mkdir(parents=True, exist_ok=True)
    FOLDER.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    export([rig, parts['Body']], 'Body', object_types={'ARMATURE', 'MESH'}, primary_bone_axis='Y',
           secondary_bone_axis='Z', use_armature_deform_only=False)
    for name, item in parts.items():
        if name != 'Body':
            item.location = item.rotation_euler = (0, 0, 0)
            export([item], name, object_types={'MESH'})
    car_wear.make_textures(FOLDER)
    (FOLDER / 'car_parts.json').write_text(json.dumps(places, indent=1))
    print('Wrote', BLEND, 'and', FOLDER)


if __name__ == '__main__':
    main()
