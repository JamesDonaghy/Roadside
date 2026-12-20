"""Verify the saved aligned chassis and driving Blueprint in a fresh editor process."""
import unreal

root = '/Game/Vehicle/Prototype'
mesh = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackAligned')
physics = unreal.EditorAssetLibrary.load_asset(root + '/PA_RoadsideHatchbackAligned')
bp = unreal.EditorAssetLibrary.load_blueprint_class(root + '/BP_RoadsideHatchbackDriving')
if not mesh or not physics or not bp:
    raise RuntimeError(f'Missing aligned asset or Blueprint: mesh={mesh}, physics={physics}, bp={bp}')
if not mesh.get_editor_property('skeleton'):
    raise RuntimeError('Aligned mesh has no saved skeleton')
if mesh.get_editor_property('physics_asset') != physics:
    raise RuntimeError('Incorrect physics asset')
unreal.load_module('PhysicsAssetEditor')
editor = unreal.get_editor_subsystem(unreal.PhysicsAssetEditorSubsystem)
if list(map(str, editor.get_all_body_names(physics))) != ['chassis']:
    raise RuntimeError('Expected only a chassis physics body')
bones = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).list_bones(mesh)
transforms = {str(b.get_editor_property('name')): b.get_editor_property('component_transform') for b in bones}
if abs(abs(transforms['chassis'].rotation.w) - 1.0) > 0.001:
    raise RuntimeError('Chassis is rotated')
for name, pos in [('wheel_fl', (125, -77, 30)), ('wheel_fr', (125, 77, 30)),
                  ('wheel_rl', (-135, -77, 30)), ('wheel_rr', (-135, 77, 30))]:
    delta = transforms[name].translation - unreal.Vector(*pos)
    if max(abs(delta.x), abs(delta.y), abs(delta.z)) > 0.5:
        raise RuntimeError('Incorrect wheel position: ' + name)
component = unreal.get_default_object(bp).get_components_by_class(unreal.SkeletalMeshComponent)[0]
if component.get_editor_property('skeletal_mesh_asset') != mesh:
    raise RuntimeError('Driving Blueprint uses the wrong mesh')
body_instance = component.get_editor_property('body_instance')
if not body_instance.get_editor_property('simulate_physics'):
    raise RuntimeError('Driving Blueprint has Simulate Physics disabled')
movement = unreal.get_default_object(bp).get_components_by_class(unreal.ChaosWheeledVehicleMovementComponent)[0]
engine = movement.get_editor_property('engine_setup')
curve = engine.get_editor_property('torque_curve')
if curve.get_editor_property('external_curve'):
    raise RuntimeError('Unexpected external torque curve')
keys = curve.get_editor_property('editor_curve_data').get_editor_property('keys')
if len(keys) < 2 or max(k.get_editor_property('value') for k in keys) <= 0:
    raise RuntimeError('Engine torque curve is empty or unusable')
if not movement.get_editor_property('mechanical_sim_enabled'):
    raise RuntimeError('Mechanical simulation is disabled')
unreal.log(f'Roadside engine torque curve: {[(k.get_editor_property("time"), k.get_editor_property("value")) for k in keys]}')
setups = movement.get_editor_property('wheel_setups')
if [str(s.get_editor_property('bone_name')) for s in setups] != ['wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr']:
    raise RuntimeError('Unexpected wheel setup bone names')
if not movement.get_editor_property('enable_center_of_mass_override'):
    raise RuntimeError('Center of mass override is disabled')
com = movement.get_editor_property('center_of_mass_override')
if abs(com.z - 55) > 0.1:
    raise RuntimeError('Unexpected center of mass height')
for setup in setups:
    wheel = unreal.get_default_object(setup.get_editor_property('wheel_class'))
    if wheel.get_editor_property('spring_rate') >= 250 or wheel.get_editor_property('spring_preload') >= 50:
        raise RuntimeError('Suspension was not softened')
    if abs(wheel.get_editor_property('suspension_damping_ratio') - 0.75) > 0.01:
        raise RuntimeError('Unexpected suspension damping')
unreal.log('Roadside aligned chassis verified')
