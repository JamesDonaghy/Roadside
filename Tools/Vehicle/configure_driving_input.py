"""Create the hatchback's Enhanced Input assets and assign its Blueprint defaults.

Run in the UE 5.9 Python editor commandlet after building RoadsideEditor.
"""
import unreal

root = '/Game/Vehicle/Input'
tools = unreal.AssetToolsHelpers.get_asset_tools()


def get_or_create(name, asset_class, factory_class):
    path = root + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.EditorAssetLibrary.load_asset(path)
    return tools.create_asset(name, root, asset_class, factory_class())


def make_action(name, value_type=unreal.InputActionValueType.AXIS1D):
    action = get_or_create(name, unreal.InputAction, unreal.InputAction_Factory)
    if not action:
        raise RuntimeError('Could not create ' + name)
    action.set_editor_property('value_type', value_type)
    unreal.EditorAssetLibrary.save_loaded_asset(action, False)
    return action


throttle = make_action('IA_HatchbackThrottle')
brake = make_action('IA_HatchbackBrakeReverse')
steer = make_action('IA_HatchbackSteering')
ignition = make_action('IA_HatchbackIgnition', unreal.InputActionValueType.BOOLEAN)
headlights = make_action('IA_HatchbackHeadlights', unreal.InputActionValueType.BOOLEAN)
context = get_or_create('IMC_Hatchback', unreal.InputMappingContext, unreal.InputMappingContext_Factory)
if not context:
    raise RuntimeError('Could not create hatchback mapping context')

# Rebuild only this prototype's dedicated context.
context.unmap_all()
for action, keys in ((throttle, ('W', 'Gamepad_RightTriggerAxis')),
                     (brake, ('S', 'Gamepad_LeftTriggerAxis')),
                     (steer, ('D', 'A', 'Gamepad_LeftX')),
                     (ignition, ('R', 'Gamepad_FaceButton_Top')),
                     (headlights, ('L', 'Gamepad_DPad_Up'))):
    for key in keys:
        input_key = unreal.Key()
        input_key.set_editor_property('key_name', unreal.Name(key))
        context.map_key(action, input_key)

mapping_data = context.get_editor_property('default_key_mappings')
mappings = mapping_data.get_editor_property('mappings')
negate = unreal.new_object(unreal.InputModifierNegate, outer=context)
for index, mapping in enumerate(mappings):
    if str(mapping.get_editor_property('key').get_editor_property('key_name')) == 'A':
        mapping.set_editor_property('modifiers', [negate])
        mappings[index] = mapping
mapping_data.set_editor_property('mappings', mappings)
context.set_editor_property('default_key_mappings', mapping_data)
unreal.EditorAssetLibrary.save_loaded_asset(context, False)

source_bp = '/Game/Vehicle/Prototype/BP_RoadsideHatchback'
bp_path = '/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving'
if not unreal.EditorAssetLibrary.does_asset_exist(bp_path):
    if not unreal.EditorAssetLibrary.duplicate_asset(source_bp, bp_path):
        raise RuntimeError('Could not duplicate the hatchback Blueprint for driving tests')
for path in (source_bp, bp_path):
    bp_class = unreal.EditorAssetLibrary.load_blueprint_class(path)
    if not bp_class:
        raise RuntimeError('Missing hatchback Blueprint: ' + path)
    default = unreal.get_default_object(bp_class)
    for name, value in (('vehicle_mapping_context', context), ('throttle_action', throttle),
                        ('brake_reverse_action', brake), ('steering_action', steer),
                        ('ignition_action', ignition), ('headlights_action', headlights)):
        default.set_editor_property(name, value)
    if not unreal.EditorAssetLibrary.save_loaded_asset(unreal.EditorAssetLibrary.load_asset(path), False):
        raise RuntimeError('Could not save ' + path)
unreal.log('Roadside hatchback driving input configured')
