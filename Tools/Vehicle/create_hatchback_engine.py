"""Create the placeholder engine mesh and assign it to both hatchback Blueprints.

Run in Unreal. The mesh is a 44 x 34 x 18 cm block with a raised cover and four
plug leads. Its origin is the centre of the block. EngineMount leaves a small gap
below it so the surfaces do not flicker.
"""
import unreal

root = '/Game/Vehicle/Prototype'
path = root + '/SM_RoadsideHatchbackEngine'
block_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Trim')
cover_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Rubber')
assert block_material and cover_material

if not unreal.EditorAssetLibrary.does_asset_exist(path):
    primitives = unreal.GeometryScript_Primitives
    options = unreal.GeometryScriptPrimitiveOptions()
    origin = unreal.GeometryScriptPrimitiveOriginMode.CENTER
    mesh = unreal.DynamicMesh()
    primitives.append_box(mesh, options, unreal.Transform(), 44, 34, 18, 0, 0, 0, origin)
    unreal.GeometryScript_Materials.enable_material_i_ds(mesh)
    options.set_editor_property('material_id', 1)
    primitives.append_box(mesh, options, unreal.Transform(location=[0, 0, 10]), 36, 14, 3, 0, 0, 0, origin)
    for x in (-13.5, -4.5, 4.5, 13.5):
        primitives.append_box(mesh, options, unreal.Transform(location=[x, 11, 10]), 3, 3, 3, 0, 0, 0, origin)
    create = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    create.set_editor_property('enable_recompute_normals', True)
    create.set_editor_property('enable_recompute_tangents', True)
    create.set_editor_property('enable_collision', True)
    result = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, create)
    engine = result[0] if isinstance(result, tuple) else result
    if not engine:
        raise RuntimeError('Could not create the engine mesh')
    engine.set_editor_property('static_materials', [
        unreal.StaticMaterial(block_material, 'Block'), unreal.StaticMaterial(cover_material, 'Cover')])
    unreal.load_module('StaticMeshEditor')
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.remove_collisions(engine)
    if editor.add_simple_collisions(engine, unreal.ScriptCollisionShapeType.BOX) < 0:
        raise RuntimeError('Could not add engine collision')
    if not unreal.EditorAssetLibrary.save_loaded_asset(engine, False):
        raise RuntimeError('Could not save the engine mesh')

engine = unreal.load_asset(path)
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    blueprint = unreal.load_asset(root + '/' + name)
    vehicle = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name))
    vehicle.get_editor_property('engine_part').set_static_mesh(engine)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    if not unreal.EditorAssetLibrary.save_loaded_asset(blueprint, False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Engine mesh assigned to both hatchback Blueprints')
