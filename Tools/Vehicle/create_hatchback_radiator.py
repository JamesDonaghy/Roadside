"""Create the placeholder radiator mesh and assign it to both hatchback Blueprints.

Run in Unreal. The mesh is an upright 6 x 80 x 16 cm core with a tank at each
end. Its origin is the centre of the core. RadiatorMount leaves a small gap
below it so the surfaces do not flicker.
"""
import unreal

root = '/Game/Vehicle/Prototype'
path = root + '/SM_RoadsideHatchbackRadiator'
core_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Trim')
tank_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Rubber')
assert core_material and tank_material

if not unreal.EditorAssetLibrary.does_asset_exist(path):
    primitives = unreal.GeometryScript_Primitives
    options = unreal.GeometryScriptPrimitiveOptions()
    origin = unreal.GeometryScriptPrimitiveOriginMode.CENTER
    mesh = unreal.DynamicMesh()
    primitives.append_box(mesh, options, unreal.Transform(), 4, 68, 15, 0, 0, 0, origin)
    unreal.GeometryScript_Materials.enable_material_i_ds(mesh)
    options.set_editor_property('material_id', 1)
    for y in (-37, 37):
        primitives.append_box(mesh, options, unreal.Transform(location=[0, y, 0]), 6, 6, 16, 0, 0, 0, origin)
    create = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    create.set_editor_property('enable_recompute_normals', True)
    create.set_editor_property('enable_recompute_tangents', True)
    create.set_editor_property('enable_collision', True)
    result = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, create)
    radiator = result[0] if isinstance(result, tuple) else result
    if not radiator:
        raise RuntimeError('Could not create the radiator mesh')
    radiator.set_editor_property('static_materials', [
        unreal.StaticMaterial(core_material, 'Core'), unreal.StaticMaterial(tank_material, 'Tanks')])
    unreal.load_module('StaticMeshEditor')
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.remove_collisions(radiator)
    if editor.add_simple_collisions(radiator, unreal.ScriptCollisionShapeType.BOX) < 0:
        raise RuntimeError('Could not add radiator collision')
    if not unreal.EditorAssetLibrary.save_loaded_asset(radiator, False):
        raise RuntimeError('Could not save the radiator mesh')

radiator = unreal.load_asset(path)
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    blueprint = unreal.load_asset(root + '/' + name)
    vehicle = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name))
    vehicle.get_editor_property('radiator_part').set_static_mesh(radiator)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    if not unreal.EditorAssetLibrary.save_loaded_asset(blueprint, False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Radiator mesh assigned to both hatchback Blueprints')
