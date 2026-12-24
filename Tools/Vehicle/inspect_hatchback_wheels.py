"""Verify the four wheel assets and both vehicle Blueprint defaults."""
import unreal

root = '/Game/Vehicle/Prototype'
body = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackWheelsBody')
original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackRearHatchBody')
assert body and original
assert body.get_editor_property('skeleton') == original.get_editor_property('skeleton')
assert body.get_editor_property('physics_asset') == original.get_editor_property('physics_asset')
bones = {str(bone.get_editor_property('name'))
         for bone in unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).list_bones(body)}
expected = [('FrontLeft', 'front_left_wheel_visual', 'wheel_fl'),
            ('FrontRight', 'front_right_wheel_visual', 'wheel_fr'),
            ('RearLeft', 'rear_left_wheel_visual', 'wheel_rl'),
            ('RearRight', 'rear_right_wheel_visual', 'wheel_rr')]
assert all(socket in bones for _, _, socket in expected), bones
unreal.load_module('StaticMeshEditor')
mesh_editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for label, prop, socket in expected:
    wheel = unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchback' + label + 'Wheel')
    assert wheel
    assert mesh_editor.get_simple_collision_count(wheel) + mesh_editor.get_convex_collision_count(wheel) > 0
    bounds = wheel.get_bounds()
    assert max(abs(v) for v in (bounds.origin.x, bounds.origin.y, bounds.origin.z)) < 0.5, (label, bounds.origin)
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name)
    assert cls
    vehicle = unreal.get_default_object(cls)
    mesh = vehicle.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    assert mesh.get_editor_property('skeletal_mesh_asset') == body
    for label, prop, socket in expected:
        visual = vehicle.get_editor_property(prop)
        assert visual.get_editor_property('static_mesh') == unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchback' + label + 'Wheel')
        assert visual.get_attach_parent() == mesh and str(visual.get_attach_socket_name()) == socket
        assert visual.get_collision_enabled() == unreal.CollisionEnabled.QUERY_ONLY
    unreal.log('Four wheel assets and Blueprint defaults verified for ' + name)
unreal.log('Roadside four-wheel setup verified')
