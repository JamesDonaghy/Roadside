"""Check that hatchback Blueprint defaults inherit the native steering curve."""
import unreal

root = '/Game/Vehicle/Prototype'
expected = [(0, 0.85), (20, 0.85), (40, 0.8), (65, 0.6), (100, 0.4)]
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name)
    movement = unreal.get_default_object(cls).get_components_by_class(unreal.ChaosWheeledVehicleMovementComponent)[0]
    setup = movement.get_editor_property('steering_setup')
    curve = setup.get_editor_property('steering_curve')
    assert not curve.get_editor_property('external_curve'), 'Unexpected external steering curve'
    keys = curve.get_editor_property('editor_curve_data').get_editor_property('keys')
    actual = [(key.get_editor_property('time'), key.get_editor_property('value')) for key in keys]
    assert len(actual) == len(expected), f'{name}: {actual}'
    assert all(abs(t - et) < 0.01 and abs(v - ev) < 0.01
               for (t, v), (et, ev) in zip(actual, expected)), f'{name}: {actual}'
    unreal.log(f'Roadside steering curve verified for {name}: {actual}')
