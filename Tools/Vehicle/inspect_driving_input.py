"""Validate the saved driving Blueprint and input mappings in an editor commandlet."""
import unreal

path = '/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving'
bp_class = unreal.EditorAssetLibrary.load_blueprint_class(path)
if not bp_class:
    raise RuntimeError('Driving Blueprint missing')
default = unreal.get_default_object(bp_class)
context = default.get_editor_property('vehicle_mapping_context')
actions = [default.get_editor_property(name) for name in
           ('throttle_action', 'brake_reverse_action', 'steering_action', 'ignition_action',
            'headlights_action')]
if not context or not all(actions):
    raise RuntimeError('Driving Blueprint is missing input assets')
mapping_data = context.get_editor_property('default_key_mappings')
mappings = mapping_data.get_editor_property('mappings')
actual = {}
for mapping in mappings:
    key = str(mapping.get_editor_property('key').get_editor_property('key_name'))
    action = mapping.get_editor_property('action')
    modifiers = [m.get_class().get_name() for m in mapping.get_editor_property('modifiers')]
    actual[key] = (action.get_name(), modifiers)
expected = {'W', 'S', 'A', 'D', 'Gamepad_RightTriggerAxis', 'Gamepad_LeftTriggerAxis', 'Gamepad_LeftX',
            'R', 'Gamepad_FaceButton_Top', 'L', 'Gamepad_DPad_Up'}
if set(actual) != expected or 'InputModifierNegate' not in actual['A'][1]:
    raise RuntimeError(f'Unexpected driving mappings: {actual}')
if not default.get_components_by_class(unreal.SkeletalMeshComponent)[0].get_editor_property('skeletal_mesh_asset'):
    raise RuntimeError('Driving Blueprint has no mesh')
mode_class = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Vehicle/Prototype/BP_HatchbackDriveTestGameMode')
if not mode_class or unreal.get_default_object(mode_class).get_editor_property('default_pawn_class') != bp_class:
    raise RuntimeError('Driving test GameMode does not spawn the driving Blueprint')
unreal.log(f'Roadside driving mappings verified: {actual}')
