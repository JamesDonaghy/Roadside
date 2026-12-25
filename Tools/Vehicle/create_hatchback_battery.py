"""Create the placeholder battery mesh and assign it to both hatchback Blueprints.

Run in Unreal. The mesh is a car battery sized box (17 x 24 x 19 cm) with two
terminals. Its origin is the centre of the case, matching BatteryMount.
"""
import unreal

root = '/Game/Vehicle/Prototype'
path = root + '/SM_RoadsideHatchbackBattery'
case_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Rubber')
terminal_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Trim')
assert case_material and terminal_material

if not unreal.EditorAssetLibrary.does_asset_exist(path):
    primitives = unreal.GeometryScript_Primitives
    options = unreal.GeometryScriptPrimitiveOptions()
    origin = unreal.GeometryScriptPrimitiveOriginMode.CENTER
    mesh = unreal.DynamicMesh()
    primitives.append_box(mesh, options, unreal.Transform(), 17, 24, 19, 0, 0, 0, origin)
    unreal.GeometryScript_Materials.enable_material_i_ds(mesh)
    options.set_editor_property('material_id', 1)
    for y in (-8, 8):
        primitives.append_box(mesh, options, unreal.Transform(location=[-5, y, 10.5]), 2.5, 2.5, 2, 0, 0, 0, origin)
    create = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    create.set_editor_property('enable_recompute_normals', True)
    create.set_editor_property('enable_recompute_tangents', True)
    create.set_editor_property('enable_collision', True)
    result = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, create)
    battery = result[0] if isinstance(result, tuple) else result
    if not battery:
        raise RuntimeError('Could not create the battery mesh')
    battery.set_editor_property('static_materials', [
        unreal.StaticMaterial(case_material, 'Case'), unreal.StaticMaterial(terminal_material, 'Terminals')])
    unreal.load_module('StaticMeshEditor')
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.remove_collisions(battery)
    if editor.add_simple_collisions(battery, unreal.ScriptCollisionShapeType.BOX) < 0:
        raise RuntimeError('Could not add battery collision')
    if not unreal.EditorAssetLibrary.save_loaded_asset(battery, False):
        raise RuntimeError('Could not save the battery mesh')

battery = unreal.load_asset(path)
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    blueprint = unreal.load_asset(root + '/' + name)
    vehicle = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name))
    vehicle.get_editor_property('battery_part').set_static_mesh(battery)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    if not unreal.EditorAssetLibrary.save_loaded_asset(blueprint, False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Battery mesh assigned to both hatchback Blueprints')
