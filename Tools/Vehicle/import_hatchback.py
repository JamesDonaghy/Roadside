"""Import the generated FBX in the UE editor Python commandlet.

Run generate_hatchback.py first. Existing assets are never replaced.
"""
from pathlib import Path
import os
import unreal

source = Path(unreal.Paths.project_dir()).resolve() / 'Intermediate/VehicleSource/SK_RoadsideHatchback.fbx'
destination = '/Game/Vehicle/Prototype'
asset_path = destination + '/SK_RoadsideHatchback'
if not source.is_file():
    raise RuntimeError(f'Missing generated source: {source}')
replace = os.environ.get('ROADSIDE_REIMPORT') == '1'
if unreal.EditorAssetLibrary.does_asset_exist(asset_path) and not replace:
    raise RuntimeError(f'Asset already exists; refusing to replace {asset_path}')

options = unreal.FbxImportUI()
options.set_editor_property('automated_import_should_detect_type', False)
options.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)
options.set_editor_property('import_as_skeletal', True)
options.set_editor_property('import_mesh', True)
options.set_editor_property('import_animations', False)
options.set_editor_property('import_materials', True)
options.set_editor_property('import_textures', False)
options.set_editor_property('create_physics_asset', False)
import_data = options.get_editor_property('skeletal_mesh_import_data')
import_data.set_editor_property('update_skeleton_reference_pose', True)
import_data.set_editor_property('convert_scene', True)
import_data.set_editor_property('convert_scene_unit', True)
import_data.set_editor_property('force_front_x_axis', True)

task = unreal.AssetImportTask()
task.set_editor_property('filename', str(source))
task.set_editor_property('destination_path', destination)
task.set_editor_property('destination_name', 'SK_RoadsideHatchback')
task.set_editor_property('automated', True)
task.set_editor_property('replace_existing', replace)
task.set_editor_property('save', True)
task.set_editor_property('factory', unreal.FbxFactory())
task.set_editor_property('options', options)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
paths = task.get_editor_property('imported_object_paths')
unreal.log(f'Roadside hatchback imported: {paths}')
mesh = unreal.EditorAssetLibrary.load_asset(asset_path)
if not isinstance(mesh, unreal.SkeletalMesh):
    raise RuntimeError('Expected a skeletal mesh at ' + asset_path)
physics = mesh.get_editor_property('physics_asset')
unreal.log(f'Roadside hatchback physics asset: {physics}')
skeleton = mesh.get_editor_property('skeleton')
unreal.log(f'Roadside hatchback skeleton: {skeleton}')
packages = [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
            if p.get_name().startswith(destination)]
if packages:
    unreal.EditorLoadingAndSavingUtils.save_packages(packages, True)
unreal.EditorAssetLibrary.save_loaded_asset(mesh)
if physics:
    unreal.EditorAssetLibrary.save_loaded_asset(physics)
