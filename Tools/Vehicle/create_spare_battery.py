"""Create BP_SpareBattery, a loose battery to place in levels. Fits any hatchback.

Run in Unreal after create_hatchback_battery.py. Set Condition on each placed battery.
"""
import unreal

root = '/Game/Vehicle/Prototype'
path = root + '/BP_SpareBattery'
battery = unreal.load_asset(root + '/SM_RoadsideHatchbackBattery')
assert battery

if not unreal.EditorAssetLibrary.does_asset_exist(path):
    factory = unreal.BlueprintFactory()
    factory.set_editor_property('parent_class', unreal.RoadsideVehiclePart)
    if not unreal.AssetToolsHelpers.get_asset_tools().create_asset('BP_SpareBattery', root, unreal.Blueprint, factory):
        raise RuntimeError('Could not create BP_SpareBattery')

blueprint = unreal.load_asset(path)
spare = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(path))
spare.get_editor_property('part_mesh').set_static_mesh(battery)
unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
if not unreal.EditorAssetLibrary.save_loaded_asset(blueprint, False):
    raise RuntimeError('Could not save BP_SpareBattery')
unreal.log('BP_SpareBattery is ready')
