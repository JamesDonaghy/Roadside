"""Create the placeholder fuel tank mesh and assign it to both hatchback Blueprints.

Run in Unreal. The mesh is a 36 x 60 x 20 cm tank with a filler neck on top. Its
origin is the centre of the tank. FuelTankMount leaves a small gap below it so
the surfaces do not flicker.
"""
import unreal

root = '/Game/Vehicle/Prototype'
path = root + '/SM_RoadsideHatchbackFuelTank'
tank_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Trim')
neck_material = unreal.load_asset(root + '/Materials/M_RoadsideHatchback_Rubber')
assert tank_material and neck_material

if not unreal.EditorAssetLibrary.does_asset_exist(path):
    primitives = unreal.GeometryScript_Primitives
    options = unreal.GeometryScriptPrimitiveOptions()
    origin = unreal.GeometryScriptPrimitiveOriginMode.CENTER
    mesh = unreal.DynamicMesh()
    primitives.append_box(mesh, options, unreal.Transform(), 36, 60, 20, 0, 0, 0, origin)
    unreal.GeometryScript_Materials.enable_material_i_ds(mesh)
    options.set_editor_property('material_id', 1)
    primitives.append_box(mesh, options, unreal.Transform(location=[0, 20, 11]), 8, 8, 4, 0, 0, 0, origin)
    create = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    create.set_editor_property('enable_recompute_normals', True)
    create.set_editor_property('enable_recompute_tangents', True)
    create.set_editor_property('enable_collision', True)
    result = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, create)
    fuel_tank = result[0] if isinstance(result, tuple) else result
    if not fuel_tank:
        raise RuntimeError('Could not create the fuel tank mesh')
    fuel_tank.set_editor_property('static_materials', [
        unreal.StaticMaterial(tank_material, 'Tank'), unreal.StaticMaterial(neck_material, 'Neck')])
    unreal.load_module('StaticMeshEditor')
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.remove_collisions(fuel_tank)
    if editor.add_simple_collisions(fuel_tank, unreal.ScriptCollisionShapeType.BOX) < 0:
        raise RuntimeError('Could not add fuel tank collision')
    if not unreal.EditorAssetLibrary.save_loaded_asset(fuel_tank, False):
        raise RuntimeError('Could not save the fuel tank mesh')

fuel_tank = unreal.load_asset(path)
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    blueprint = unreal.load_asset(root + '/' + name)
    vehicle = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name))
    vehicle.get_editor_property('fuel_tank_part').set_static_mesh(fuel_tank)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    if not unreal.EditorAssetLibrary.save_loaded_asset(blueprint, False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Fuel tank mesh assigned to both hatchback Blueprints')
