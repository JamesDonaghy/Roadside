"""Check saved interaction defaults in a fresh Unreal editor process."""
import unreal

action = unreal.EditorAssetLibrary.load_asset('/Game/Vehicle/Input/IA_VehicleInteract')
context = unreal.EditorAssetLibrary.load_asset('/Game/Vehicle/Input/IMC_VehicleInteraction')
if not action or not context:
    raise RuntimeError('Missing vehicle interaction input')
data = context.get_editor_property('default_key_mappings')
mappings = data.get_editor_property('mappings')
keys = {str(m.get_editor_property('key').get_editor_property('key_name')) for m in mappings
        if m.get_editor_property('action') == action}
if keys != {'E', 'Gamepad_FaceButton_Left'}:
    raise RuntimeError(f'Unexpected interaction keys: {keys}')
for path in ['/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter',
             '/Game/Vehicle/Prototype/BP_RoadsideHatchback',
             '/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving']:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(path)
    if not cls:
        raise RuntimeError('Missing Blueprint: ' + path)
    default = unreal.get_default_object(cls)
    if (default.get_editor_property('vehicle_interact_action') != action or
            default.get_editor_property('vehicle_interact_context') != context):
        raise RuntimeError('Missing interaction defaults: ' + path)
    if '/Vehicle/Prototype/' in path and not all(default.get_editor_property(name) for name in
            ['vehicle_mapping_context', 'throttle_action', 'brake_reverse_action', 'steering_action']):
        raise RuntimeError('Missing driving defaults: ' + path)
    if '/Vehicle/Prototype/' in path:
        auto_ai = default.get_editor_property('auto_possess_ai')
        if auto_ai != unreal.AutoPossessAI.DISABLED:
            raise RuntimeError(f'Automatic AI possession is enabled for {path}: {auto_ai}')
        mesh = default.get_components_by_class(unreal.SkeletalMeshComponent)[0]
        unreal.log(f'Roadside vehicle collision: {path} {mesh.get_collision_object_type()}')
        if not default.get_editor_property('use_first_person_driving_camera'):
            raise RuntimeError('First-person driving camera is disabled: ' + path)
        camera = default.get_editor_property('driver_camera')
        if not camera:
            raise RuntimeError('Missing driver camera: ' + path)
        unreal.log(f'Roadside driver camera: {path} {camera.get_editor_property("relative_location")}')
mode = unreal.EditorAssetLibrary.load_blueprint_class('/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode')
unreal.log(f'Roadside interaction verified; first-person default pawn: {unreal.get_default_object(mode).get_editor_property("default_pawn_class")}')
