"""Import the new car's body, panels, wheels, mechanical parts and moving dashboard parts, and set up BP_RoadsideCar.

Run in Unreal with the editor closed, after create_car_parts.py. Safe to run again: it
replaces the car's own meshes and settings. The stand-in hatchback is only read.
"""
from pathlib import Path
import json
import unreal

ROOT = '/Game/Vehicle/Car'
STAND_IN = '/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving'
FOLDER = Path(unreal.Paths.project_dir()).resolve() / 'Intermediate/VehicleSource/Car'
places = json.loads((FOLDER / 'car_parts.json').read_text())
assets = unreal.AssetToolsHelpers.get_asset_tools()
library = unreal.EditorAssetLibrary
editing = unreal.MaterialEditingLibrary

# Flat colours until step 7 of CAR_DESIGN_PLAN.md: colour, roughness, metallic.
COLOURS = {
    'Paint': ((0.050, 0.150, 0.145), 0.45, 0), 'Cream': ((0.42, 0.36, 0.24), 0.5, 0),
    'Black': ((0.022, 0.022, 0.023), 0.62, 0), 'Gap': ((0.004, 0.004, 0.004), 0.9, 0),
    'Trim': ((0.045, 0.043, 0.040), 0.8, 0), 'Steel': ((0.20, 0.20, 0.19), 0.5, 0.75),
    'Bare': ((0.36, 0.36, 0.35), 0.42, 0.85), 'Tyre': ((0.018, 0.017, 0.016), 0.88, 0),
    'Lamp': ((0.62, 0.60, 0.52), 0.16, 0), 'Amber': ((0.55, 0.17, 0.015), 0.25, 0),
    'Red': ((0.30, 0.012, 0.010), 0.25, 0), 'White': ((0.52, 0.50, 0.45), 0.4, 0),
    'Cloth': ((0.115, 0.105, 0.085), 0.95, 0), 'ClothDark': ((0.040, 0.042, 0.045), 0.9, 0),
    'Lining': ((0.27, 0.25, 0.21), 0.95, 0),
    'Glass': ((0.012, 0.017, 0.018), 0.08, 0),
}
# What lights up with the headlights: colour, roughness, glow colour, brightness. Tune them in the MI_Car_ materials.
LIGHTS = {
    'Headlamp': ((0.62, 0.60, 0.52), 0.16, (1.0, 0.80, 0.52), 40), 'TailLamp': ((0.30, 0.012, 0.010), 0.25, (1.0, 0.02, 0.012), 4),
    'DialMark': ((0.62, 0.58, 0.48), 0.5, (1.0, 0.72, 0.38), 1.5), 'DialWarning': ((0.45, 0.03, 0.02), 0.5, (1.0, 0.04, 0.02), 1.5),
    'DialNeedle': ((0.65, 0.16, 0.02), 0.5, (1.0, 0.28, 0.03), 2),
}
GLASS_OPACITY = 0.3


def save(asset):
    if not library.save_loaded_asset(asset, False):
        raise RuntimeError('Could not save ' + asset.get_name())


def make_base_material(name, translucent):
    """One material shared by all solid colours, and one for glass. Unreal compiles them when first shown."""
    path = f'{ROOT}/Materials/{name}'
    if library.does_asset_exist(path):
        return library.load_asset(path)
    material = assets.create_asset(name, ROOT + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    material.set_editor_property('used_with_skeletal_mesh', True)
    properties = unreal.MaterialProperty
    colour = editing.create_material_expression(material, unreal.MaterialExpressionVectorParameter, -300, 0)
    colour.set_editor_property('parameter_name', 'Colour')
    editing.connect_material_property(colour, '', properties.MP_BASE_COLOR)
    scalars = [('Roughness', properties.MP_ROUGHNESS, 0.5), ('Metallic', properties.MP_METALLIC, 0.0)]
    if translucent:
        material.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
        scalars.append(('Opacity', properties.MP_OPACITY, GLASS_OPACITY))
    for index, (label, output, value) in enumerate(scalars):
        node = editing.create_material_expression(material, unreal.MaterialExpressionScalarParameter, -300, 250 + index * 100)
        node.set_editor_property('parameter_name', label)
        node.set_editor_property('default_value', value)
        editing.connect_material_property(node, '', output)
    save(material)
    return material


def make_light_material():
    """Glow is switched between 0 and 1 by the car. Its colour and brightness are set per material."""
    path = ROOT + '/Materials/M_CarLight'
    if library.does_asset_exist(path):
        return library.load_asset(path)
    material = assets.create_asset('M_CarLight', ROOT + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    material.set_editor_property('used_with_skeletal_mesh', True)
    properties = unreal.MaterialProperty

    def parameter(kind, label, y):
        node = editing.create_material_expression(material, kind, -600, y)
        node.set_editor_property('parameter_name', label)
        return node

    def multiply(a, b, y):
        node = editing.create_material_expression(material, unreal.MaterialExpressionMultiply, -300, y)
        editing.connect_material_expressions(a, '', node, 'A')
        editing.connect_material_expressions(b, '', node, 'B')
        return node

    scalar, vector = unreal.MaterialExpressionScalarParameter, unreal.MaterialExpressionVectorParameter
    editing.connect_material_property(parameter(vector, 'Colour', 0), '', properties.MP_BASE_COLOR)
    editing.connect_material_property(parameter(scalar, 'Roughness', 250), '', properties.MP_ROUGHNESS)
    strength = multiply(parameter(scalar, 'Glow', 350), parameter(scalar, 'Brightness', 450), 400)
    editing.connect_material_property(multiply(parameter(vector, 'GlowColour', 550), strength, 550), '', properties.MP_EMISSIVE_COLOR)
    save(material)
    return material


def get_material(name):
    path = f'{ROOT}/Materials/MI_Car_{name}'
    if library.does_asset_exist(path):
        return library.load_asset(path)
    glass = name == 'Glass'
    light = name in LIGHTS
    colour, roughness = (LIGHTS if light else COLOURS)[name][:2]
    instance = assets.create_asset('MI_Car_' + name, ROOT + '/Materials', unreal.MaterialInstanceConstant,
                                   unreal.MaterialInstanceConstantFactoryNew())
    instance.set_editor_property('parent', make_light_material() if light else
                                 make_base_material('M_CarGlass' if glass else 'M_Car', glass))
    editing.set_material_instance_vector_parameter_value(instance, 'Colour', unreal.LinearColor(*colour, 1))
    editing.set_material_instance_scalar_parameter_value(instance, 'Roughness', roughness)
    if light:
        editing.set_material_instance_vector_parameter_value(instance, 'GlowColour', unreal.LinearColor(*LIGHTS[name][2], 1))
        editing.set_material_instance_scalar_parameter_value(instance, 'Brightness', LIGHTS[name][3])
    else:
        editing.set_material_instance_scalar_parameter_value(instance, 'Metallic', COLOURS[name][2])
    if abs(editing.get_material_instance_vector_parameter_value(instance, 'Colour').r - colour[0]) > 0.001:
        raise RuntimeError('Could not set the colour of ' + name)
    save(instance)
    return instance


def import_mesh(part, name, skeletal):
    source = FOLDER / (part + '.fbx')
    if not source.is_file():
        raise RuntimeError(f'Missing {source}. Run create_car_parts.py first.')
    options = unreal.FbxImportUI()
    kind = unreal.FBXImportType.FBXIT_SKELETAL_MESH if skeletal else unreal.FBXImportType.FBXIT_STATIC_MESH
    for key, value in [('automated_import_should_detect_type', False), ('mesh_type_to_import', kind),
                       ('import_as_skeletal', skeletal), ('import_mesh', True), ('import_animations', False),
                       ('import_materials', False), ('import_textures', False), ('create_physics_asset', False)]:
        options.set_editor_property(key, value)
    if skeletal and library.does_asset_exist(f'{ROOT}/{name}_Skeleton'):
        options.set_editor_property('skeleton', library.load_asset(f'{ROOT}/{name}_Skeleton'))
    data = options.get_editor_property('skeletal_mesh_import_data' if skeletal else 'static_mesh_import_data')
    settings = [('convert_scene', True), ('convert_scene_unit', True), ('force_front_x_axis', True),
                ('import_rotation', unreal.Rotator(pitch=0, yaw=90, roll=0)),
                ('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)]
    settings += [('update_skeleton_reference_pose', True)] if skeletal else [('auto_generate_collision', False),
                                                                            ('combine_meshes', True)]
    for key, value in settings:
        data.set_editor_property(key, value)
    if library.does_asset_exist(f'{ROOT}/{name}'):
        # Unreal prefers the settings saved on the mesh it replaces.
        old = library.load_asset(f'{ROOT}/{name}')
        saved = unreal.new_object(unreal.FbxSkeletalMeshImportData if skeletal else unreal.FbxStaticMeshImportData, old)
        for key, value in settings:
            saved.set_editor_property(key, value)
        # Without a source file here, Unreal opens a file picker and waits, even when run with -unattended.
        saved.scripted_add_filename(str(source), 0, '')
        old.set_editor_property('asset_import_data', saved)
    task = unreal.AssetImportTask()
    for key, value in [('filename', str(source)), ('destination_path', ROOT),
                       ('destination_name', name), ('automated', True), ('replace_existing', True), ('save', False),
                       ('factory', unreal.FbxFactory()), ('options', options)]:
        task.set_editor_property(key, value)
    assets.import_asset_tasks([task])
    mesh = library.load_asset(f'{ROOT}/{name}')
    if not mesh:
        raise RuntimeError('Import failed: ' + part)
    return mesh


def slot_name(slot):
    return str(slot.get_editor_property('material_slot_name'))


def import_body():
    mesh = import_mesh('Body', 'SK_RoadsideCarBody', True)
    skeleton = mesh.get_editor_property('skeleton')
    save(skeleton)
    bones = {str(b.get_editor_property('name')): b.get_editor_property('component_transform')
             for b in unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).list_bones(mesh)}
    if abs(abs(bones['chassis'].rotation.w) - 1.0) > 0.001:
        raise RuntimeError('The chassis bone is not upright')
    for bone, wheel in [('wheel_fl', 'FrontLeftWheel'), ('wheel_fr', 'FrontRightWheel'),
                        ('wheel_rl', 'RearLeftWheel'), ('wheel_rr', 'RearRightWheel')]:
        if (bones[bone].translation - unreal.Vector(*places[wheel]['place'])).length() > 0.5:
            raise RuntimeError('Unexpected position: ' + bone)
    editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    for slot in mesh.get_editor_property('materials'):
        material = get_material(slot_name(slot))
        editor.set_material_slot_properties(mesh, slot_name(slot), {'MaterialInterface': material.get_path_name()})

    unreal.load_module('PhysicsAssetEditor')
    physics_editor = unreal.get_editor_subsystem(unreal.PhysicsAssetEditorSubsystem)
    path = ROOT + '/PA_RoadsideCarBody'
    if library.does_asset_exist(path):
        physics = library.load_asset(path)
    else:
        physics = physics_editor.create_physics_asset(path, mesh)
        body = physics_editor.create_empty_body(physics, 'chassis')
        # Lower body, bonnet and shoulders, windows, roof: centre and size.
        for centre, size in [((0, 0, 55), (412, 156, 58)), ((-40, 0, 90), (310, 146, 14)),
                             ((-45, 0, 108), (240, 136, 24)), ((-46, 0, 130), (180, 122, 24))]:
            if physics_editor.add_box_to_body(physics, body, unreal.Vector(*centre), unreal.Rotator(),
                                              unreal.Vector(*size)) < 0:
                raise RuntimeError('Could not add body collision')
    mesh.set_editor_property('physics_asset', physics)
    save(physics)
    save(mesh)
    return mesh


def import_part(part):
    mesh = import_mesh(part, 'SM_RoadsideCar' + part, False)
    for index, slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index, get_material(slot_name(slot)))
    size = mesh.get_bounding_box().max - mesh.get_bounding_box().min
    if max(abs(a - b) for a, b in zip((size.x, size.y, size.z), places[part]['size'])) > 0.5:
        raise RuntimeError(f'{part} imported at the wrong size or angle: {size}')
    unreal.load_module('StaticMeshEditor')
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.remove_collisions(mesh)
    if 'tilt' in places[part]:
        save(mesh)  # The steering wheel and needles never touch anything.
        return mesh
    editor.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.NDOP26)
    if editor.get_simple_collision_count(mesh) + editor.get_convex_collision_count(mesh) < 1:
        raise RuntimeError('No collision on ' + part)
    save(mesh)
    return mesh


def set_up_blueprint(body, parts):
    path = ROOT + '/BP_RoadsideCar'
    # The copy keeps the controls and other settings of the stand-in.
    blueprint = library.load_asset(path) if library.does_asset_exist(path) else library.duplicate_asset(STAND_IN, path)
    car = unreal.get_default_object(library.load_blueprint_class(path))
    mesh = car.get_editor_property('mesh')
    mesh.set_skeletal_mesh_asset(body)
    mesh.set_editor_property('override_materials', [])
    types = unreal.RoadsideVehicleMountType

    def place(part_type, location):
        car.find_vehicle_mount(part_type).set_editor_property('relative_location', unreal.Vector(*location))

    for part, prop, part_type in [
            ('Bonnet', 'bonnet_panel', types.BONNET), ('RearHatch', 'rear_hatch_panel', types.REAR_HATCH),
            ('FrontLeftDoor', 'front_left_door_panel', types.FRONT_LEFT_DOOR),
            ('FrontRightDoor', 'front_right_door_panel', types.FRONT_RIGHT_DOOR),
            ('RearLeftDoor', 'rear_left_door_panel', types.REAR_LEFT_DOOR),
            ('RearRightDoor', 'rear_right_door_panel', types.REAR_RIGHT_DOOR),
            ('Engine', 'engine_part', types.ENGINE), ('Battery', 'battery_part', types.BATTERY),
            ('AirFilter', 'air_filter_part', types.AIR_FILTER), ('Radiator', 'radiator_part', types.RADIATOR),
            ('FuelTank', 'fuel_tank_part', types.FUEL_TANK),
            ('FrontLeftWheel', 'front_left_wheel_visual', None), ('FrontRightWheel', 'front_right_wheel_visual', None),
            ('RearLeftWheel', 'rear_left_wheel_visual', None), ('RearRightWheel', 'rear_right_wheel_visual', None)]:
        component = car.get_editor_property(prop)
        component.set_static_mesh(parts[part])
        component.set_editor_property('override_materials', [])
        if part_type:
            place(part_type, places[part]['place'])
    for part, prop in [('SteeringWheel', 'steering_wheel'), ('SpeedNeedle', 'speed_needle'), ('TemperatureNeedle', 'temperature_needle'),
                       ('FuelNeedle', 'fuel_needle'), ('BatteryNeedle', 'battery_needle')]:
        component = car.get_editor_property(prop)
        component.set_static_mesh(parts[part])
        component.set_editor_property('relative_location', unreal.Vector(*places[part]['place']))
        component.set_editor_property('relative_rotation', unreal.Rotator(pitch=-places[part]['tilt'], yaw=0, roll=0))
    # The body already has a fuel flap, so only the position is needed.
    filler = car.get_editor_property('fuel_filler')
    filler.set_static_mesh(None)
    filler.set_editor_property('relative_location', unreal.Vector(*places['Fuel flap']['place']))
    x, y, z = places['Headlamp']['place']
    for prop, side in (('left_headlight', 1), ('right_headlight', -1)):
        car.get_editor_property(prop).set_editor_property('relative_location', unreal.Vector(x, y * side, z))
    # Eye height for the seat, tipped down enough to keep the dials in view.
    camera = car.get_editor_property('driver_camera')
    camera.set_editor_property('relative_location', unreal.Vector(-8, -35, 118))
    camera.set_editor_property('relative_rotation', unreal.Rotator(pitch=-4, yaw=0, roll=0))
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    save(blueprint)


# The newer importer ignores the settings above when it replaces a mesh, and turns the body's bones.
unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
meshes = {part: import_part(part) for part in places if part not in ('Body', 'Fuel flap', 'Headlamp')}
set_up_blueprint(import_body(), meshes)
unreal.log('BP_RoadsideCar is ready')
