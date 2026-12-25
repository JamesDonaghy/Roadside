"""Create the placeholder air filter mesh and assign it to both hatchback Blueprints.

Run in Unreal. The mesh is a flat 30 x 34 x 10 cm filter box with a raised lid
and an intake. Its origin is the centre of the box, 5 cm above its base. AirFilterMount
leaves a small gap below it so the surfaces do not flicker.
"""
import unreal

root = '/Game/Vehicle/Prototype'
path = root + '/SM_RoadsideHatchbackAirFilter'
box_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Trim')
detail_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Rubber')
assert box_material and detail_material

if not unreal.EditorAssetLibrary.does_asset_exist(path):
    primitives = unreal.GeometryScript_Primitives
    options = unreal.GeometryScriptPrimitiveOptions()
    origin = unreal.GeometryScriptPrimitiveOriginMode.CENTER
    mesh = unreal.DynamicMesh()
    primitives.append_box(mesh, options, unreal.Transform(), 30, 34, 10, 0, 0, 0, origin)
    unreal.GeometryScript_Materials.enable_material_i_ds(mesh)
    options.set_editor_property('material_id', 1)
    primitives.append_box(mesh, options, unreal.Transform(location=[0, 0, 6]), 24, 28, 2, 0, 0, 0, origin)
    primitives.append_box(mesh, options, unreal.Transform(location=[19, 0, 0]), 8, 8, 6, 0, 0, 0, origin)
    create = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    create.set_editor_property('enable_recompute_normals', True)
    create.set_editor_property('enable_recompute_tangents', True)
    create.set_editor_property('enable_collision', True)
    result = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, create)
    air_filter = result[0] if isinstance(result, tuple) else result
    if not air_filter:
        raise RuntimeError('Could not create the air filter mesh')
    air_filter.set_editor_property('static_materials', [
        unreal.StaticMaterial(box_material, 'Box'), unreal.StaticMaterial(detail_material, 'Detail')])
    unreal.load_module('StaticMeshEditor')
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.remove_collisions(air_filter)
    if editor.add_simple_collisions(air_filter, unreal.ScriptCollisionShapeType.BOX) < 0:
        raise RuntimeError('Could not add air filter collision')
    if not unreal.EditorAssetLibrary.save_loaded_asset(air_filter, False):
        raise RuntimeError('Could not save the air filter mesh')

air_filter = unreal.load_asset(path)
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    blueprint = unreal.load_asset(root + '/' + name)
    vehicle = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name))
    vehicle.get_editor_property('air_filter_part').set_static_mesh(air_filter)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    if not unreal.EditorAssetLibrary.save_loaded_asset(blueprint, False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Air filter mesh assigned to both hatchback Blueprints')
