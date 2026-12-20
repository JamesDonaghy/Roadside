"""Export the existing Blender rig with axes suitable for a Chaos chassis.

Run with Blender's Python module available. The source blend is never modified.
"""
from pathlib import Path
import bpy

source = Path('ArtSource/Vehicle/RoadsideHatchback.blend').resolve()
output = Path('Intermediate/VehicleSource/SK_RoadsideHatchbackAligned.fbx').resolve()
output.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
bpy.ops.object.select_all(action='DESELECT')
bpy.data.objects['Armature'].select_set(True)
bpy.data.objects['RoadsideHatchback'].select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects['Armature']
bpy.ops.export_scene.fbx(filepath=str(output), use_selection=True, object_types={'ARMATURE', 'MESH'},
    add_leaf_bones=False, bake_anim=False, axis_forward='-Y', axis_up='Z',
    primary_bone_axis='Y', secondary_bone_axis='Z', use_armature_deform_only=True,
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='FACE')
print(f'Wrote {output}')
