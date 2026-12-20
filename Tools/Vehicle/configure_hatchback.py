"""Create prototype materials, physics and a placeable Blueprint in Unreal.

Run after import_hatchback.py. Existing unrelated assets are never replaced.
"""
import unreal

root = '/Game/Vehicle/Prototype'
mesh = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchback')
if not mesh:
    raise RuntimeError('Import the hatchback first')
tools = unreal.AssetToolsHelpers.get_asset_tools()
slots = mesh.get_editor_property('materials')
mesh_editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
colors = {'Paint': (0.055,0.30,0.25), 'Glass': (0.035,0.075,0.09),
          'Rubber': (0.025,0.028,0.03), 'Trim': (0.32,0.34,0.32),
          'Headlamp': (0.85,0.76,0.49), 'TailLamp': (0.55,0.035,0.018)}
for slot in slots:
    name = str(slot.get_editor_property('material_slot_name'))
    key = name.replace('M_Hatchback', '')
    if key not in colors:
        raise RuntimeError('Unexpected material slot: ' + name)
    asset_name = 'M_RoadsideHatchback_' + key
    path = root + '/Materials/' + asset_name
    material = unreal.EditorAssetLibrary.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if not material:
        material = tools.create_asset(asset_name, root + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
        expression = unreal.MaterialEditingLibrary.create_material_expression(material, unreal.MaterialExpressionConstant3Vector, -250, 0)
        expression.set_editor_property('constant', unreal.LinearColor(*colors[key], 1))
        unreal.MaterialEditingLibrary.connect_material_property(expression, '', unreal.MaterialProperty.MP_BASE_COLOR)
        unreal.EditorAssetLibrary.save_loaded_asset(material)
    mesh_editor.set_material_slot_properties(mesh, name, {'MaterialInterface': material.get_path_name()})

physics_path = root + '/PA_RoadsideHatchback'
physics = unreal.EditorAssetLibrary.load_asset(physics_path) if unreal.EditorAssetLibrary.does_asset_exist(physics_path) else None
unreal.load_module('PhysicsAssetEditor')
physics_editor = unreal.get_editor_subsystem(unreal.PhysicsAssetEditorSubsystem)
if not physics:
    physics = physics_editor.create_physics_asset(physics_path, mesh)
if not physics:
    raise RuntimeError('Could not create the physics asset')
if physics_editor.get_body_count(physics) == 0:
    body = physics_editor.create_empty_body(physics, 'chassis')
    if body < 0:
        raise RuntimeError('Could not create chassis body')
    bones = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).list_bones(mesh)
    root_transform = bones[0].get_editor_property('component_transform')
    center = unreal.MathLibrary.inverse_transform_location(root_transform, unreal.Vector(0, 0, 85))
    rotation = unreal.MathLibrary.inverse_transform_rotation(root_transform, unreal.Rotator(0, 0, 0))
    if physics_editor.add_box_to_body(physics, body, center, rotation, unreal.Vector(380, 140, 90)) < 0:
        raise RuntimeError('Could not create chassis collision box')
mesh.set_editor_property('physics_asset', physics)
unreal.EditorAssetLibrary.save_loaded_asset(physics, False)
unreal.EditorAssetLibrary.save_loaded_asset(mesh, False)

bp_path = root + '/BP_RoadsideHatchback'
bp = unreal.EditorAssetLibrary.load_asset(bp_path) if unreal.EditorAssetLibrary.does_asset_exist(bp_path) else None
if not bp:
    factory = unreal.BlueprintFactory()
    factory.set_editor_property('parent_class', unreal.RoadsideHatchback)
    bp = tools.create_asset('BP_RoadsideHatchback', root, unreal.Blueprint, factory)
if not bp:
    raise RuntimeError('Could not create hatchback Blueprint')
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
generated_class = unreal.EditorAssetLibrary.load_blueprint_class(bp_path)
default = unreal.get_default_object(generated_class)
components = default.get_components_by_class(unreal.SkeletalMeshComponent)
if len(components) != 1:
    raise RuntimeError(f'Expected one vehicle skeletal component, got {len(components)}')
components[0].set_skeletal_mesh_asset(mesh)
unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
unreal.log('Roadside hatchback prototype configured')
