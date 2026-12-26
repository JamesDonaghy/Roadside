"""Where the new car is rusty, dirty, rubbed and faded, and the patterns that break the wear up.

Used by create_car_parts.py. The amounts are stored in each model, so wear stays on a door or wheel that is taken off:
    vertex colour: red is rust, green is dirt, blue is rubbing
    second and third UV maps: position in the car in metres (X and Z, then Y), and how much sun reaches the surface
M_Car in Unreal, made by import_car.py, turns them into the finished look. The textures are original and seamless.
"""
import struct
import zlib

import numpy as np

from create_car_rough_shape import HUB_HEIGHT, WHEELS

PATCH, KNOCK = (-173, 80, 82), (-196, -78, 68)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def distance(x, y, z, point):
    return np.sqrt((x - point[0]) ** 2 + (y - point[1]) ** 2 + (z - point[2]) ** 2)


def most(*amounts):
    return np.maximum.reduce(np.broadcast_arrays(*amounts))


def body_wear(x, y, z, up):
    """Rust, dirt, rubbing and sun for points on the body and its panels. Up is how much a surface faces the sky."""
    arch = np.minimum(*[np.abs(np.hypot(x - wx, z - HUB_HEIGHT - 1.5) - 40) for wx, _ in WHEELS[::2]])
    rust = most(0.10,
                0.85 * smooth(52, 36, z),                                  # Sills and the bottoms of the doors.
                0.75 * smooth(16, 3, arch) * (z < 82),                     # Round the wheel arches.
                0.95 * smooth(26, 11, distance(x, y, z, PATCH)),           # Under the bolted patch.
                0.80 * smooth(30, 6, distance(x, y, z, KNOCK)),            # The old knock.
                0.42 * smooth(6, 1, np.abs(z - 140)),                      # The gutters.
                0.45 * smooth(186, 198, x) * smooth(70, 80, z),            # The front edge of the bonnet.
                0.50 * smooth(-194, -204, x) * smooth(70, 60, z))          # The bottom of the hatch.
    # Wheels throw dirt backwards.
    spray = most(*[smooth(70, 25, np.abs(x - wx + 38)) for wx, _ in WHEELS[::2]]) * smooth(88, 45, z)
    dirt = most(smooth(80, 24, z), 0.75 * spray, 0.10)
    handle = np.minimum(*[distance(x, np.abs(y), z, (hx, 80, 85)) for hx in (-16, -104)])
    rubbed = most(0.12, 0.8 * smooth(20, 8, handle), 0.6 * smooth(190, 204, np.abs(x)) * smooth(60, 50, z),
                  0.5 * smooth(190, 199, x) * smooth(74, 84, z))
    sun = smooth(0.1, 0.9, up) * 0.85 + 0.15 * smooth(60, 100, z)
    # Cabin, boot and engine bay: dusty low down and under the bonnet, never faded.
    outside = (np.abs(y) > 66) | (x > 192) | (x < -190) | ((z > 92) & (up > 0.3))
    bay = (x > 95) & (z > 25)
    return (np.where(outside, rust, np.where(bay, 0.22, 0.1)),
            np.where(outside, dirt, np.where(bay, 0.5, 0.12 + 0.6 * smooth(48, 30, z))),
            np.where(outside, rubbed, 0.15), np.where(outside, sun, 0))


def wear(part, x, y, z, up):
    if part == 'SteeringWheel' or part.endswith('Needle'):
        return 0.0, 0.05, 0.5, 0.0
    if part.endswith('Wheel'):
        return 0.55, 0.8, 0.3, 0.0
    if part in ('Engine', 'Radiator', 'FuelTank', 'Battery', 'AirFilter'):
        return 0.35, 0.35 + 0.25 * np.maximum(up, 0), 0.3, 0.0
    return body_wear(x, y, z, up)


def store(part, item):
    """Call while the item is still at its place in the car, after its first UV map is made."""
    mesh = item.data
    # Adding a layer can move the others in memory, so make them all first and then look them up by name.
    mesh.color_attributes.new(name='Wear', type='FLOAT_COLOR', domain='CORNER')
    for name in ('Place', 'PlaceSun'):
        mesh.uv_layers.new(name=name)
    count = len(mesh.loops)
    corners, points, normals = np.empty(count, np.int32), np.empty(len(mesh.vertices) * 3), np.empty(count * 3)
    mesh.loops.foreach_get('vertex_index', corners)
    mesh.vertices.foreach_get('co', points)
    mesh.corner_normals.foreach_get('vector', normals)
    x, y, z = points.reshape(-1, 3)[corners].T
    rust, dirt, rubbed, sun = wear(part, x, y, z, normals.reshape(-1, 3)[:, 2])

    def fill(target, key, *columns):
        target.foreach_set(key, np.stack([np.broadcast_to(c, count) for c in columns], axis=1).astype(np.float32).ravel())

    fill(mesh.color_attributes['Wear'].data, 'color', rust, dirt, rubbed, 1)
    fill(mesh.uv_layers['Place'].data, 'uv', x / 100, z / 100)
    fill(mesh.uv_layers['PlaceSun'].data, 'uv', y / 100, sun)


# --- Textures ------------------------------------------------------------------------

def noise(size, low, high, slope, seed):
    """Seamless noise with features between low and high per tile. Every value from 0 to 1 is equally common."""
    spectrum = np.fft.fft2(np.random.default_rng(seed).standard_normal((size, size)))
    frequency = np.fft.fftfreq(size) * size
    radius = np.hypot(*np.meshgrid(frequency, frequency))
    keep = np.where((radius >= low) & (radius <= high), np.maximum(radius, 1) ** -slope, 0)
    values = np.fft.ifft2(spectrum * keep).real
    order = np.empty(size * size)
    order[np.argsort(values, axis=None)] = np.linspace(0, 1, size * size)
    return order.reshape(size, size)


def save_png(path, channels):
    pixels = np.clip(np.stack(channels, axis=-1) * 255 + 0.5, 0, 255).astype(np.uint8)
    rows = b''.join(b'\0' + row.tobytes() for row in pixels)

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))

    header = struct.pack('>IIBBBBB', pixels.shape[1], pixels.shape[0], 8, 2, 0, 0, 0)
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + chunk(b'IDAT', zlib.compress(rows, 6)) + chunk(b'IEND', b''))


def save_normal(path, height, strength):
    """Turns heights into a normal map, with green pointing down as Unreal expects."""
    x = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * -strength
    y = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * -strength
    length = np.sqrt(x * x + y * y + 1)
    save_png(path, [channel / length * 0.5 + 0.5 for channel in (x, y, np.ones_like(x))])


def make_textures(folder):
    # Red: broad patches. Green: ragged spots for rust. Blue: fine speckle.
    save_png(folder / 'T_CarWear.png', [noise(1024, 2, 60, 1.7, 1), noise(1024, 5, 400, 1.45, 2), noise(1024, 40, 500, 0.6, 3)])
    save_normal(folder / 'T_CarGrain_N.png', noise(512, 20, 110, 0.4, 4), 1.3)
    size = 512
    across, down = np.meshgrid(np.arange(size), np.arange(size))
    threads = 32 * np.pi / size
    over = (np.floor(across * 32 / size) + np.floor(down * 32 / size)) % 2
    weave = np.where(over > 0, np.abs(np.sin(across * threads)), np.abs(np.sin(down * threads)))
    save_normal(folder / 'T_CarCloth_N.png', weave + 0.35 * noise(size, 30, 200, 0.3, 5), 2.2)
