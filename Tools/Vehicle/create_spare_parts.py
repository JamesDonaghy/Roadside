"""Create the BP_Spare... Blueprints: loose parts to place in levels. Each fits any hatchback.

Run in Unreal after the create_hatchback_... mesh scripts. Set Condition, and the
fuel tank's Fuel Litres, on each placed part.
"""
import unreal

root = '/Game/Vehicle/Prototype'
types = unreal.RoadsideVehicleMountType
spares = {
    'Battery': types.BATTERY,
    'AirFilter': types.AIR_FILTER,
    'Radiator': types.RADIATOR,
    'FuelTank': types.FUEL_TANK,
    'Engine': types.ENGINE,
}

for part, part_type in spares.items():
    name = 'BP_Spare' + part
    path = root + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        continue
    mesh = unreal.load_asset(root + '/SM_RoadsideHatchback' + part)
    assert mesh, part
    factory = unreal.BlueprintFactory()
    factory.set_editor_property('parent_class', unreal.RoadsideVehiclePart)
    blueprint = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, root, unreal.Blueprint, factory)
    if not blueprint:
        raise RuntimeError('Could not create ' + name)
    spare = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(path))
    spare.set_editor_property('part_type', part_type)
    spare.get_editor_property('part_mesh').set_static_mesh(mesh)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    if not unreal.EditorAssetLibrary.save_loaded_asset(blueprint, False):
        raise RuntimeError('Could not save ' + name)
    unreal.log(name + ' is ready')
