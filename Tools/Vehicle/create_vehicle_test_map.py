"""Create the standalone flat-ground vehicle test map in the Unreal editor.

Run with the Python Editor Script Plugin after building RoadsideEditor.
Existing maps and materials are never replaced.
"""
import unreal

map_path = '/Game/Vehicle/Maps/Lvl_VehicleTest'
material_folder = '/Game/Vehicle/Maps/Materials'
if unreal.EditorAssetLibrary.does_asset_exist(map_path):
    raise RuntimeError('Test map already exists: ' + map_path)

tools = unreal.AssetToolsHelpers.get_asset_tools()


def make_material(name, color):
    path = material_folder + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.EditorAssetLibrary.load_asset(path)
    material = tools.create_asset(name, material_folder, unreal.Material, unreal.MaterialFactoryNew())
    if not material:
        raise RuntimeError('Could not create ' + path)
    expression = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionConstant3Vector, -250, 0)
    expression.set_editor_property('constant', unreal.LinearColor(*color, 1.0))
    unreal.MaterialEditingLibrary.connect_material_property(expression, '', unreal.MaterialProperty.MP_BASE_COLOR)
    if not unreal.EditorAssetLibrary.save_loaded_asset(material, False):
        raise RuntimeError('Could not save ' + path)
    return material


grass = make_material('M_VehicleTestGround', (0.16, 0.25, 0.09))
asphalt = make_material('M_VehicleTestAsphalt', (0.065, 0.07, 0.075))
white = make_material('M_VehicleTestWhite', (0.8, 0.8, 0.72))
yellow = make_material('M_VehicleTestYellow', (0.9, 0.58, 0.08))
cube = unreal.EditorAssetLibrary.load_asset('/Engine/BasicShapes/Cube')
vehicle = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving')
mode = unreal.EditorAssetLibrary.load_blueprint_class('/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode')
if not cube or not vehicle or not mode:
    raise RuntimeError('Missing cube, driving Blueprint or first-person GameMode')

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if not levels.new_level(map_path):
    raise RuntimeError('Could not create ' + map_path)


def spawn(actor_class, location, rotation=None):
    actor = actors.spawn_actor_from_class(actor_class, unreal.Vector(*location), rotation or unreal.Rotator())
    if not actor:
        raise RuntimeError('Could not spawn ' + str(actor_class))
    return actor


def slab(label, location, dimensions, material, collision=False):
    actor = spawn(unreal.StaticMeshActor, location)
    actor.set_actor_label(label)
    mesh = actor.get_component_by_class(unreal.StaticMeshComponent)
    mesh.set_static_mesh(cube)
    mesh.set_material(0, material)
    actor.set_actor_scale3d(unreal.Vector(*(v / 100.0 for v in dimensions)))
    if not collision:
        mesh.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return actor


# The ground provides continuous collision. Road paint has no collision.
slab('Ground', (0, 0, -25), (24000, 14000, 50), grass, True)
slab('Road', (0, 0, 0.4), (22000, 800, 0.8), asphalt)
for side in [-1, 1]:
    slab('Road edge ' + str(side), (0, side * 375, 0.95), (22000, 12, 0.2), white)
for x in range(-10800, 10801, 600):
    slab('Centre dash ' + str(x), (x, 0, 0.95), (300, 12, 0.2), yellow)

start = spawn(unreal.PlayerStart, (-9300, 650, 100))
start.set_actor_label('Player Start')
car = spawn(vehicle, (-8900, 650, 5))
car.set_actor_label('Hatchback')

sun = spawn(unreal.DirectionalLight, (0, 0, 800), unreal.Rotator(pitch=-45, yaw=-30, roll=0))
sun.set_actor_label('Sun')
sun_component = sun.get_component_by_class(unreal.DirectionalLightComponent)
sun_component.set_mobility(unreal.ComponentMobility.MOVABLE)
sun_component.set_editor_property('atmosphere_sun_light', True)
sun_component.set_intensity(75000.0)
sky = spawn(unreal.SkyAtmosphere, (0, 0, 0))
sky.set_actor_label('Sky Atmosphere')
light = spawn(unreal.SkyLight, (0, 0, 800))
light.set_actor_label('Sky Light')
sky_component = light.get_component_by_class(unreal.SkyLightComponent)
sky_component.set_mobility(unreal.ComponentMobility.MOVABLE)
sky_component.set_editor_property('real_time_capture', True)

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode', mode)
if not levels.save_current_level():
    raise RuntimeError('Could not save ' + map_path)
unreal.log('Roadside vehicle test map created: ' + map_path)
