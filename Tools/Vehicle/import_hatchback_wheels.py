"""Import the four separate wheel meshes and wheel-free skeletal body."""
from pathlib import Path
import unreal

root = '/Game/Vehicle/Prototype'
source_folder = Path(unreal.Paths.project_dir()) / 'Intermediate/VehicleSource'
assets = unreal.AssetToolsHelpers.get_asset_tools()

def import_asset(filename, name, import_type, skeleton=None):
    task = unreal.AssetImportTask()
    options = unreal.FbxImportUI()
    for key, value in [('automated_import_should_detect_type', False),
                       ('mesh_type_to_import', import_type), ('import_as_skeletal', import_type == unreal.FBXImportType.FBXIT_SKELETAL_MESH),
                       ('import_mesh', True), ('import_animations', False), ('import_materials', False),
                       ('import_textures', False), ('create_physics_asset', False)]:
        options.set_editor_property(key, value)
    if skeleton:
        options.set_editor_property('skeleton', skeleton)
    data = options.get_editor_property('skeletal_mesh_import_data' if skeleton else 'static_mesh_import_data')
    for key, value in [('convert_scene', True), ('convert_scene_unit', True), ('force_front_x_axis', True),
                       ('import_rotation', unreal.Rotator(pitch=0, yaw=90, roll=0))]:
        data.set_editor_property(key, value)
    if skeleton:
        data.set_editor_property('update_skeleton_reference_pose', False)
    if not skeleton:
        data.set_editor_property('auto_generate_collision', False)
    for key, value in [('filename', str(source_folder / filename)), ('destination_path', root),
                       ('destination_name', name), ('automated', True), ('replace_existing', True),
                       ('save', False), ('factory', unreal.FbxFactory()), ('options', options)]:
        task.set_editor_property(key, value)
    assets.import_asset_tasks([task])
    asset = unreal.EditorAssetLibrary.load_asset(root + '/' + name)
    if not asset:
        raise RuntimeError('Import failed: ' + name)
    return asset

original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackRearHatchBody')
if not original:
    raise RuntimeError('Could not load original chassis body')
skeleton = original.get_editor_property('skeleton')
body = import_asset('SK_RoadsideHatchbackWheelsBody.fbx', 'SK_RoadsideHatchbackWheelsBody',
                    unreal.FBXImportType.FBXIT_SKELETAL_MESH, skeleton)
if body.get_editor_property('skeleton') != skeleton:
    raise RuntimeError('Wheel-free body did not retain the original skeleton')
old_materials = {str(slot.get_editor_property('material_slot_name')): slot.get_editor_property('material_interface')
                 for slot in original.get_editor_property('materials')}
skeletal_editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
for slot in body.get_editor_property('materials'):
    name = str(slot.get_editor_property('material_slot_name'))
    if name in old_materials and old_materials[name]:
        skeletal_editor.set_material_slot_properties(body, name, {'MaterialInterface': old_materials[name].get_path_name()})
body.set_editor_property('physics_asset', original.get_editor_property('physics_asset'))

wheel_names = ['FrontLeft', 'FrontRight', 'RearLeft', 'RearRight']
wheels = {}
unreal.load_module('StaticMeshEditor')
static_mesh_editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for label in wheel_names:
    name = 'SM_RoadsideHatchback' + label + 'Wheel'
    wheel = import_asset(name + '.fbx', name, unreal.FBXImportType.FBXIT_STATIC_MESH)
    for index, slot in enumerate(wheel.get_editor_property('static_materials')):
        mat_name = str(slot.get_editor_property('material_slot_name'))
        if mat_name in old_materials and old_materials[mat_name]:
            wheel.set_material(index, old_materials[mat_name])
    if static_mesh_editor.get_simple_collision_count(wheel) + static_mesh_editor.get_convex_collision_count(wheel) == 0:
        if static_mesh_editor.add_simple_collisions(wheel, unreal.ScriptCollisionShapeType.NDOP26) < 0:
            raise RuntimeError('Could not add convex collision to ' + name)
    if static_mesh_editor.get_simple_collision_count(wheel) + static_mesh_editor.get_convex_collision_count(wheel) == 0:
        raise RuntimeError('Wheel has no detached collision: ' + name)
    wheels[label] = wheel

for bp_name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    bp_path = root + '/' + bp_name
    bp = unreal.EditorAssetLibrary.load_asset(bp_path)
    cls = unreal.EditorAssetLibrary.load_blueprint_class(bp_path)
    if not bp or not cls:
        raise RuntimeError('Missing Blueprint: ' + bp_name)
    vehicle = unreal.get_default_object(cls)
    mesh = vehicle.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    mesh.set_skeletal_mesh_asset(body)
    for index, slot in enumerate(body.get_editor_property('materials')):
        mesh.set_material(index, slot.get_editor_property('material_interface'))
    for label, prop, socket in zip(wheel_names,
            ['front_left_wheel_visual', 'front_right_wheel_visual', 'rear_left_wheel_visual', 'rear_right_wheel_visual'],
            ['wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr']):
        visual = vehicle.get_editor_property(prop)
        visual.set_static_mesh(wheels[label])
        visual.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
        if visual.get_attach_parent() != mesh or str(visual.get_attach_socket_name()) != socket:
            raise RuntimeError(f'{bp_name}: {label} visual is not attached to {socket}')
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    if not unreal.EditorAssetLibrary.save_loaded_asset(bp, False):
        raise RuntimeError('Could not save ' + bp_name)

for asset in [body, *wheels.values()]:
    if not unreal.EditorAssetLibrary.save_loaded_asset(asset, False):
        raise RuntimeError('Could not save ' + asset.get_name())
unreal.log('Imported wheel-free hatchback body and four wheel visuals into both vehicle Blueprints')
