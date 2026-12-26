"""Create shared interaction input and assign it to the existing Blueprints.

Run with the UE Python editor commandlet after building RoadsideEditor.
Close the editor before saving Blueprint assets.
"""
import unreal

folder = '/Game/Vehicle/Input'
tools = unreal.AssetToolsHelpers.get_asset_tools()


def get_or_create(name, asset_type, factory):
    path = folder + '/' + name
    return (unreal.EditorAssetLibrary.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path)
            else tools.create_asset(name, folder, asset_type, factory()))


action = get_or_create('IA_VehicleInteract', unreal.InputAction, unreal.InputAction_Factory)
context = get_or_create('IMC_VehicleInteraction', unreal.InputMappingContext, unreal.InputMappingContext_Factory)
if not action or not context:
    raise RuntimeError('Could not create vehicle interaction input')
action.set_editor_property('value_type', unreal.InputActionValueType.BOOLEAN)
context.unmap_all()
for name in ['E', 'Gamepad_FaceButton_Left']:
    key = unreal.Key()
    key.set_editor_property('key_name', unreal.Name(name))
    context.map_key(action, key)
for asset in [action, context]:
    if not unreal.EditorAssetLibrary.save_loaded_asset(asset, False):
        raise RuntimeError('Could not save ' + asset.get_name())

for path in ['/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter',
             '/Game/Vehicle/Prototype/BP_RoadsideHatchback',
             '/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving']:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(path)
    if not cls:
        raise RuntimeError('Missing Blueprint: ' + path)
    default = unreal.get_default_object(cls)
    default.set_editor_property('vehicle_interact_action', action)
    default.set_editor_property('vehicle_interact_context', context)
    if path.endswith('/BP_RoadsideHatchback'):
        driving = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(
            '/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving'))
        for property_name in ['vehicle_mapping_context', 'throttle_action', 'brake_reverse_action', 'steering_action', 'ignition_action',
                              'headlights_action']:
            default.set_editor_property(property_name, driving.get_editor_property(property_name))
    if not unreal.EditorAssetLibrary.save_loaded_asset(unreal.EditorAssetLibrary.load_asset(path), False):
        raise RuntimeError('Could not save ' + path)
unreal.log('Roadside vehicle interaction input configured')
