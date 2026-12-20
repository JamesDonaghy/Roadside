"""Create a cabin-view mesh from the original Blender prototype.

Run from the project root with Blender Python available. The original blend is
preserved. Pass --overwrite to replace the derived blend and intermediate FBX.
"""
from pathlib import Path
import argparse
import bpy
import bmesh

parser = argparse.ArgumentParser()
parser.add_argument('--overwrite', action='store_true')
args = parser.parse_args()
source = Path('ArtSource/Vehicle/RoadsideHatchback.blend').resolve()
output = Path('ArtSource/Vehicle/RoadsideHatchbackCabin.blend').resolve()
fbx = Path('Intermediate/VehicleSource/SK_RoadsideHatchbackCabin.fbx').resolve()
if not args.overwrite and (output.exists() or fbx.exists()):
    raise RuntimeError('Cabin output exists. Use --overwrite only to replace it.')
bpy.ops.wm.open_mainfile(filepath=str(source))
body = bpy.data.objects['RoadsideHatchback']
mesh = body.data
glass = bpy.data.materials.new('M_HatchbackWindshield')
mesh.materials.append(glass)
glass_index = len(mesh.materials) - 1
bm = bmesh.new()
bm.from_mesh(mesh)
outer = [f for f in bm.faces if f.material_index == 0 and 65 < f.calc_center_median().x < 69
         and 133 < f.calc_center_median().z < 137 and f.normal.x > 0.5]
inner = [f for f in bm.faces if f.material_index == 1 and 64 < f.calc_center_median().x < 68
         and 134 < f.calc_center_median().z < 139 and f.normal.x < -0.5]
if len(outer) != 1 or len(inner) != 1:
    raise RuntimeError('Expected one outer windshield face and one opaque inner face')
outer[0].material_index = glass_index
bm.faces.remove(inner[0])
bm.to_mesh(mesh)
bm.free()
mesh.update()
fbx.parent.mkdir(parents=True, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output))
bpy.ops.object.select_all(action='DESELECT')
bpy.data.objects['Armature'].select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects['Armature']
bpy.ops.export_scene.fbx(filepath=str(fbx), use_selection=True, object_types={'ARMATURE', 'MESH'},
    add_leaf_bones=False, bake_anim=False, axis_forward='-Y', axis_up='Z',
    primary_bone_axis='Y', secondary_bone_axis='Z', use_armature_deform_only=True,
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='FACE')
print(f'Wrote {output} and {fbx}')
