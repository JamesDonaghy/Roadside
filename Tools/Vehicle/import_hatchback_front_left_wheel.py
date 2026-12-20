"""Import the separate front left wheel and its matching chassis mesh into Unreal.

Close the editor before running this commandlet. Blueprint assignment is done
separately after checking the imported panel bounds.
"""
from pathlib import Path
import unreal

root = '/Game/Vehicle/Prototype'
body_path = root + '/SK_RoadsideHatchbackFrontLeftWheelBody'
panel_path = root + '/SM_RoadsideHatchbackFrontLeftWheel'
folder = Path(unreal.Paths.project_dir()).resolve() / 'Intermediate/VehicleSource'
assets = unreal.AssetToolsHelpers.get_asset_tools()
for path in (body_path, panel_path):
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        raise RuntimeError('Asset already exists: ' + path)

def import_fbx(filename, name, options):
    source = folder / filename
    if not source.is_file():
        raise RuntimeError('Missing FBX: ' + str(source))
    task = unreal.AssetImportTask()
    for key, value in [('filename', str(source)), ('destination_path', root), ('destination_name', name),
                       ('automated', True), ('replace_existing', False), ('save', False),
                       ('factory', unreal.FbxFactory()), ('options', options)]:
        task.set_editor_property(key, value)
    assets.import_asset_tasks([task])
    result = unreal.EditorAssetLibrary.load_asset(root + '/' + name)
    if not result:
        raise RuntimeError('Import failed: ' + name)
    return result

original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackRearHatchBody')
skeleton = original.get_editor_property('skeleton')
options = unreal.FbxImportUI()
for key, value in [('automated_import_should_detect_type', False),
                   ('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH),
                   ('import_as_skeletal', True), ('import_mesh', True), ('import_animations', False),
                   ('import_materials', False), ('import_textures', False), ('create_physics_asset', False),
                   ('skeleton', skeleton)]:
    options.set_editor_property(key, value)
data = options.get_editor_property('skeletal_mesh_import_data')
for key, value in [('update_skeleton_reference_pose', False), ('convert_scene', True),
                   ('convert_scene_unit', True), ('force_front_x_axis', True),
                   ('import_rotation', unreal.Rotator(pitch=0, yaw=90, roll=0))]:
    data.set_editor_property(key, value)
body = import_fbx('SK_RoadsideHatchbackFrontLeftWheelBody.fbx', 'SK_RoadsideHatchbackFrontLeftWheelBody', options)
assert body.get_editor_property('skeleton') == skeleton
materials = {str(s.get_editor_property('material_slot_name')): s.get_editor_property('material_interface')
             for s in original.get_editor_property('materials')}
editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
for slot in body.get_editor_property('materials'):
    name = str(slot.get_editor_property('material_slot_name'))
    if name not in materials or not materials[name]:
        raise RuntimeError('Missing material: ' + name)
    editor.set_material_slot_properties(body, name, {'MaterialInterface': materials[name].get_path_name()})
body.set_editor_property('physics_asset', original.get_editor_property('physics_asset'))

options = unreal.FbxImportUI()
for key, value in [('automated_import_should_detect_type', False),
                   ('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH),
                   ('import_as_skeletal', False), ('import_mesh', True), ('import_materials', False),
                   ('import_textures', False)]:
    options.set_editor_property(key, value)
data = options.get_editor_property('static_mesh_import_data')
for key, value in [('convert_scene', True), ('convert_scene_unit', True), ('force_front_x_axis', True),
                   ('import_rotation', unreal.Rotator(pitch=0, yaw=90, roll=0)),
                   ('auto_generate_collision', False)]:
    data.set_editor_property(key, value)
panel = import_fbx('SM_RoadsideHatchbackFrontLeftWheel.fbx', 'SM_RoadsideHatchbackFrontLeftWheel', options)
bounds = panel.get_bounds()
unreal.log(f'Roadside front left wheel bounds origin={bounds.origin}, extent={bounds.box_extent}')
for asset in (body, panel):
    if not unreal.EditorAssetLibrary.save_loaded_asset(asset, False):
        raise RuntimeError('Could not save ' + asset.get_name())
unreal.log('Roadside front left wheel assets imported')
