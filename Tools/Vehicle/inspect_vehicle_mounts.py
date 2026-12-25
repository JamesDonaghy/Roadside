"""Verify native part mounts on both hatchback Blueprints."""
import unreal

root = '/Game/Vehicle/Prototype'
expected = {
    unreal.RoadsideVehicleMountType.FRONT_LEFT_DOOR: (23, -75, 110),
    unreal.RoadsideVehicleMountType.FRONT_RIGHT_DOOR: (23, 75, 110),
    unreal.RoadsideVehicleMountType.REAR_LEFT_DOOR: (-90, -75, 110),
    unreal.RoadsideVehicleMountType.REAR_RIGHT_DOOR: (-90, 75, 110),
    unreal.RoadsideVehicleMountType.BONNET: (145, 0, 101),
    unreal.RoadsideVehicleMountType.REAR_HATCH: (-173, 0, 119),
    unreal.RoadsideVehicleMountType.BATTERY: (150, -40, 83.5),
    unreal.RoadsideVehicleMountType.AIR_FILTER: (150, 30, 80),
    unreal.RoadsideVehicleMountType.RADIATOR: (188, 0, 83),
    unreal.RoadsideVehicleMountType.FUEL_TANK: (-165, 0, 85),
    unreal.RoadsideVehicleMountType.ENGINE: (145, -7.5, 84),
}
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name)
    vehicle = unreal.get_default_object(cls)
    mounts = vehicle.get_components_by_class(unreal.RoadsideVehicleMountComponent)
    assert len(mounts) == len(expected), f'{name}: unexpected mount count'
    for mount_type, position in expected.items():
        mount = vehicle.find_vehicle_mount(mount_type)
        assert mount and mount in mounts, f'{name}: missing {mount_type}'
        assert mount.get_editor_property('mount_type') == mount_type
        location = mount.get_editor_property('relative_location')
        assert max(abs(a - b) for a, b in zip((location.x, location.y, location.z), position)) < 0.1
    assert not vehicle.find_vehicle_mount(unreal.RoadsideVehicleMountType.NONE)
    unreal.log(f'Roadside part mounts verified for {name}')
