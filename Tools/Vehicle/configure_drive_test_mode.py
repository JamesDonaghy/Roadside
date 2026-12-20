"""Create a GameMode for testing the hatchback without changing project defaults."""
import unreal

folder = '/Game/Vehicle/Prototype'
name = 'BP_HatchbackDriveTestGameMode'
path = folder + '/' + name
vehicle = unreal.EditorAssetLibrary.load_blueprint_class(folder + '/BP_RoadsideHatchbackDriving')
if not vehicle:
    raise RuntimeError('Driving Blueprint missing')

if unreal.EditorAssetLibrary.does_asset_exist(path):
    mode = unreal.EditorAssetLibrary.load_asset(path)
else:
    factory = unreal.BlueprintFactory()
    factory.set_editor_property('parent_class', unreal.GameModeBase)
    mode = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Blueprint, factory)
if not mode:
    raise RuntimeError('Could not create driving test GameMode')

unreal.BlueprintEditorLibrary.compile_blueprint(mode)
mode_class = unreal.EditorAssetLibrary.load_blueprint_class(path)
default = unreal.get_default_object(mode_class)
default.set_editor_property('default_pawn_class', vehicle)
if not unreal.EditorAssetLibrary.save_loaded_asset(mode, False):
    raise RuntimeError('Could not save driving test GameMode')
unreal.log('Roadside driving test GameMode configured')
