"""Import an aligned chassis and assign it to the driving test Blueprint.

Run after export_aligned_hatchback.py and an editor build. Existing prototype
assets remain intact. Close the editor before running this commandlet.
"""
from pathlib import Path
import os
import unreal

root = '/Game/Vehicle/Prototype'
mesh_path = root + '/SK_RoadsideHatchbackAligned'
physics_path = root + '/PA_RoadsideHatchbackAligned'
source = Path(unreal.Paths.project_dir()).resolve() / 'Intermediate/VehicleSource/SK_RoadsideHatchbackAligned.fbx'
if not source.is_file():
    raise RuntimeError('Export the aligned FBX first')
replace = os.environ.get('ROADSIDE_REIMPORT_ALIGNED') == '1'
if unreal.EditorAssetLibrary.does_asset_exist(mesh_path) and not replace:
    raise RuntimeError('Aligned mesh already exists. Inspect it before importing again.')

options = unreal.FbxImportUI()
for key, value in [('automated_import_should_detect_type', False),
                   ('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH),
                   ('import_as_skeletal', True), ('import_mesh', True), ('import_animations', False),
                   ('import_materials', False), ('import_textures', False), ('create_physics_asset', False)]:
    options.set_editor_property(key, value)
data = options.get_editor_property('skeletal_mesh_import_data')
for key, value in [('update_skeleton_reference_pose', True), ('convert_scene', True),
                   ('convert_scene_unit', True), ('force_front_x_axis', True),
                   ('import_rotation', unreal.Rotator(pitch=0, yaw=90, roll=0))]:
    data.set_editor_property(key, value)
task = unreal.AssetImportTask()
for key, value in [('filename', str(source)), ('destination_path', root),
                   ('destination_name', 'SK_RoadsideHatchbackAligned'), ('automated', True),
                   ('replace_existing', replace),
                   ('save', False), ('factory', unreal.FbxFactory()), ('options', options)]:
    task.set_editor_property(key, value)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
if not mesh:
    raise RuntimeError('Aligned mesh import failed')
skeleton = mesh.get_editor_property('skeleton')
if not skeleton or not unreal.EditorAssetLibrary.save_loaded_asset(skeleton, False):
    raise RuntimeError('Could not save the aligned skeleton')

bones = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).list_bones(mesh)
transforms = {str(b.get_editor_property('name')): b.get_editor_property('component_transform') for b in bones}
rotation = transforms['chassis'].rotation
if abs(abs(rotation.w) - 1.0) > 0.001:
    raise RuntimeError('Chassis axes are not aligned')
for name, position in [('wheel_fl', (125, -77, 30)), ('wheel_fr', (125, 77, 30)),
                       ('wheel_rl', (-135, -77, 30)), ('wheel_rr', (-135, 77, 30))]:
    delta = transforms[name].translation - unreal.Vector(*position)
    if max(abs(delta.x), abs(delta.y), abs(delta.z)) > 0.5:
        raise RuntimeError('Unexpected wheel position: ' + name)

original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchback')
materials = {str(s.get_editor_property('material_slot_name')): s.get_editor_property('material_interface')
             for s in original.get_editor_property('materials')}
mesh_editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
for slot in mesh.get_editor_property('materials'):
    name = str(slot.get_editor_property('material_slot_name'))
    if name not in materials or not materials[name]:
        raise RuntimeError('Missing original material: ' + name)
    mesh_editor.set_material_slot_properties(mesh, name, {'MaterialInterface': materials[name].get_path_name()})

unreal.load_module('PhysicsAssetEditor')
physics_editor = unreal.get_editor_subsystem(unreal.PhysicsAssetEditorSubsystem)
physics = unreal.EditorAssetLibrary.load_asset(physics_path) if unreal.EditorAssetLibrary.does_asset_exist(physics_path) else None
if not physics:
    physics = physics_editor.create_physics_asset(physics_path, mesh)
    if not physics or physics_editor.get_body_count(physics) != 0:
        raise RuntimeError('Expected an empty new physics asset')
    body = physics_editor.create_empty_body(physics, 'chassis')
    if body < 0 or physics_editor.add_box_to_body(physics, body, unreal.Vector(0, 0, 85),
            unreal.Rotator(pitch=0, yaw=0, roll=0), unreal.Vector(380, 140, 90)) < 0:
        raise RuntimeError('Could not create aligned chassis collision')
mesh.set_editor_property('physics_asset', physics)
for asset in [physics, mesh]:
    if not unreal.EditorAssetLibrary.save_loaded_asset(asset, False):
        raise RuntimeError('Could not save ' + asset.get_name())

for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    bp_path = root + '/' + name
    bp_class = unreal.EditorAssetLibrary.load_blueprint_class(bp_path)
    component = unreal.get_default_object(bp_class).get_components_by_class(unreal.SkeletalMeshComponent)[0]
    component.set_skeletal_mesh_asset(mesh)
    if not unreal.EditorAssetLibrary.save_loaded_asset(unreal.EditorAssetLibrary.load_asset(bp_path), False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Roadside aligned chassis imported and assigned')
