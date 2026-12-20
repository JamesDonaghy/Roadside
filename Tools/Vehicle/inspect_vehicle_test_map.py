"""Verify the saved vehicle test map in a fresh Unreal editor process."""
import unreal

path = '/Game/Vehicle/Maps/Lvl_VehicleTest'
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not levels.load_level(path):
    raise RuntimeError('Could not open ' + path)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
mode = unreal.EditorAssetLibrary.load_blueprint_class('/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode')
if world.get_world_settings().get_editor_property('default_game_mode') != mode:
    raise RuntimeError('Test map does not use the first-person GameMode')
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
by_label = {a.get_actor_label(): a for a in actors}
for label in ['Ground', 'Road', 'Road edge -1', 'Road edge 1', 'Player Start', 'Hatchback', 'Sun', 'Sky Atmosphere', 'Sky Light']:
    if label not in by_label:
        raise RuntimeError('Missing map actor: ' + label)
vehicle = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving')
if by_label['Hatchback'].get_class() != vehicle:
    raise RuntimeError('Incorrect hatchback class')
if len([a for a in actors if a.get_actor_label().startswith('Centre dash ')]) != 37:
    raise RuntimeError('Unexpected road markings')
for label in ['Ground', 'Road']:
    mesh = by_label[label].get_component_by_class(unreal.StaticMeshComponent)
    if not mesh.get_material(0):
        raise RuntimeError('Missing material on ' + label)
sky_light = by_label['Sky Light'].get_component_by_class(unreal.SkyLightComponent)
sun = by_label['Sun'].get_component_by_class(unreal.DirectionalLightComponent)
if (sky_light.get_editor_property('mobility') != unreal.ComponentMobility.MOVABLE or
        sun.get_editor_property('mobility') != unreal.ComponentMobility.MOVABLE):
    raise RuntimeError('Test lighting must be movable')
unreal.log(f'Roadside test lighting mobility: sky={sky_light.get_editor_property("mobility")}, sun={sun.get_editor_property("mobility")}')
unreal.log(f'Roadside vehicle test map verified with {len(actors)} actors')
