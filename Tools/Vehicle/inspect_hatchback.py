"""Report imported hatchback metadata from the Unreal Python commandlet."""
import json
from pathlib import Path
import unreal

mesh = unreal.EditorAssetLibrary.load_asset('/Game/Vehicle/Prototype/SK_RoadsideHatchback')
if not mesh:
    raise RuntimeError('Hatchback mesh is missing')
report = {'mesh': mesh.get_path_name()}
for name in ('skeleton', 'physics_asset', 'materials'):
    value = mesh.get_editor_property(name)
    if name == 'materials':
        report[name] = [str(v.get_editor_property('material_slot_name')) for v in value]
    else:
        report[name] = value.get_path_name() if value else None
subsystem = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
report['bone_methods'] = [n for n in dir(subsystem) if 'bone' in n or 'bound' in n]
report['mesh_methods'] = [n for n in dir(mesh) if 'bone' in n or 'bound' in n]
report['bounds'] = str(mesh.get_bounds())
report['list_bones_doc'] = subsystem.list_bones.__doc__
report['bones'] = [str(b) for b in subsystem.list_bones(mesh)]
physics = mesh.get_editor_property('physics_asset')
unreal.load_module('PhysicsAssetEditor')
physics_editor = unreal.get_editor_subsystem(unreal.PhysicsAssetEditorSubsystem)
report['physics_bodies'] = list(map(str, physics_editor.get_all_body_names(physics)))
report['wheel_positions'] = {str(b.get_editor_property('name')): str(b.get_editor_property('component_transform').translation)
                             for b in subsystem.list_bones(mesh)}
bp_class = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Vehicle/Prototype/BP_RoadsideHatchback')
if not bp_class:
    raise RuntimeError('Hatchback Blueprint is missing')
default = unreal.get_default_object(bp_class)
components = default.get_components_by_class(unreal.SkeletalMeshComponent)
report['blueprint_mesh'] = str(components[0].get_editor_property('skeletal_mesh_asset')) if components else None
report['material_interfaces'] = [str(v.get_editor_property('material_interface')) for v in mesh.get_editor_property('materials')]
report['chassis_box'] = str(physics_editor.get_box_properties(physics, 0, 0))
old_physics = '/Game/Vehicle/Prototype/SK_RoadsideHatchback_PhysicsAsset'
if unreal.EditorAssetLibrary.does_asset_exist(old_physics):
    report['unused_import_physics_referencers'] = list(map(str, unreal.EditorAssetLibrary.find_package_referencers_for_asset(old_physics, True)))
path = Path(unreal.Paths.project_saved_dir()).resolve() / 'Logs/HatchbackInspection.json'
path.write_text(json.dumps(report, indent=2), encoding='utf-8')
unreal.log('Hatchback inspection written to ' + str(path))
