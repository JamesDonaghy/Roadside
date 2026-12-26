"""Create the placeholder fuel can and fuel cap, BP_FuelCan, and assign the cap to both hatchbacks.

Run in Unreal. The can is a 16 x 30 x 36 cm box with a handle and spout, and its
origin is the centre of the box. Set Fuel Litres on each can placed in a level.
"""
import unreal

root = '/Game/Vehicle/Prototype'
assets = unreal.EditorAssetLibrary


def make_mesh(name, boxes, materials):
    """Each box is (size, centre, material index). Collision is one box around them all."""
    path = root + '/' + name
    if assets.does_asset_exist(path):
        return unreal.load_asset(path)
    origin = unreal.GeometryScriptPrimitiveOriginMode.CENTER
    mesh = unreal.DynamicMesh()
    unreal.GeometryScript_Materials.enable_material_i_ds(mesh)
    for size, centre, material in boxes:
        options = unreal.GeometryScriptPrimitiveOptions()
        options.set_editor_property('material_id', material)
        unreal.GeometryScript_Primitives.append_box(
            mesh, options, unreal.Transform(location=centre), *size, 0, 0, 0, origin)
    create = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    create.set_editor_property('enable_recompute_normals', True)
    create.set_editor_property('enable_recompute_tangents', True)
    create.set_editor_property('enable_collision', True)
    result = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, create)
    asset = result[0] if isinstance(result, tuple) else result
    if not asset:
        raise RuntimeError('Could not create ' + name)
    slots = []
    for material in materials:
        loaded = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_' + material)
        if not loaded:
            raise RuntimeError('Missing material: ' + material)
        slots.append(unreal.StaticMaterial(loaded, material))
    asset.set_editor_property('static_materials', slots)
    unreal.load_module('StaticMeshEditor')
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.remove_collisions(asset)
    if editor.add_simple_collisions(asset, unreal.ScriptCollisionShapeType.BOX) < 0:
        raise RuntimeError('Could not add collision to ' + name)
    if not assets.save_loaded_asset(asset, False):
        raise RuntimeError('Could not save ' + name)
    return asset


can = make_mesh('SM_FuelCan', [
    ([16, 30, 36], [0, 0, 0], 0),
    ([4, 16, 3], [0, -4, 23], 0), ([4, 3, 5], [0, -10.5, 20], 0), ([4, 3, 5], [0, 2.5, 20], 0),
    ([6, 6, 6], [0, 11, 21], 1)], ['TailLamp', 'Rubber'])
cap = make_mesh('SM_RoadsideHatchbackFuelCap', [([14, 3, 14], [0, 0, 0], 0)], ['Rubber'])

path = root + '/BP_FuelCan'
if not assets.does_asset_exist(path):
    factory = unreal.BlueprintFactory()
    factory.set_editor_property('parent_class', unreal.RoadsideFuelCan)
    blueprint = unreal.AssetToolsHelpers.get_asset_tools().create_asset('BP_FuelCan', root, unreal.Blueprint, factory)
    if not blueprint:
        raise RuntimeError('Could not create BP_FuelCan')
    unreal.get_default_object(assets.load_blueprint_class(path)).get_editor_property('part_mesh').set_static_mesh(can)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    if not assets.save_loaded_asset(blueprint, False):
        raise RuntimeError('Could not save BP_FuelCan')

for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    blueprint = unreal.load_asset(root + '/' + name)
    vehicle = unreal.get_default_object(assets.load_blueprint_class(root + '/' + name))
    vehicle.get_editor_property('fuel_filler').set_static_mesh(cap)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    if not assets.save_loaded_asset(blueprint, False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Fuel can is ready and both hatchbacks have a fuel cap')
