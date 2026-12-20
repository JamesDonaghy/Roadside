"""Original low-poly hatchback geometry in centimetres."""
import math


def build_geometry():
    vertices, faces, materials, owners = [], [], [], []

    def shape(points, polygons, material, bone=0):
        base = len(vertices)
        vertices.extend(points)
        owners.extend([bone] * len(points))
        faces.extend([[base + i for i in face] for face in polygons])
        materials.extend([material] * len(polygons))

    box_faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                 (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

    def box(x0, x1, y0, y1, z0, z1, material):
        shape([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
               (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)], box_faces, material)

    # Extruded side profile with a short bonnet and a sloping hatch.
    profile = [(-207,72),(203,72),(200,95),(91,108),(43,162),
               (-111,166),(-165,133),(-204,103)]
    n = len(profile)
    points = [(x,y,z) for y in (-75,75) for x,z in profile]
    sides = [tuple(range(n)), tuple(reversed(range(n,2*n)))]
    sides += [(i, i+n, (i+1)%n+n, (i+1)%n) for i in range(n)]
    shape(points, sides, 0)
    box(-199,195,-72,72,34,74,0)
    # Side glazing, pillars, rubbing strips and door handles.
    for side in (-1, 1):
        y = side * 75.4
        panels = [[(-154,116),(-105,157),(-38,157),(-38,113)],
                  [(-31,113),(-31,157),(38,154),(77,112)]]
        for panel in panels:
            face = (0,1,2,3) if side < 0 else (3,2,1,0)
            shape([(x,y,z) for x,z in panel], [face], 1)
        box(-190,187,min(y,y+side*2),max(y,y+side*2),72,79,2)
        for x in (-99, 17):
            box(x,x+17,min(y,y+side*3),max(y,y+side*3),101,105,3)
    shape([(46,-66,160),(46,66,160),(86,66,113),(86,-66,113)], [(0,1,2,3)], 1)
    shape([(-166,-65,134),(-166,65,134),(-115,65,165),(-115,-65,165)], [(3,2,1,0)], 1)
    box(192,208,-78,78,43,60,2)
    box(-213,-198,-78,78,43,60,2)
    for y in (-60, 30):
        box(200,205,y,y+30,76,93,4)
        box(-210,-204,y,y+30,76,96,5)

    wheels = [(125,-77,30),(125,77,30),(-135,-77,30),(-135,77,30)]
    def cylinder(center, radius, width, material, bone):
        x,y,z = center
        count = 20
        pts = [(x+radius*math.cos(2*math.pi*i/count), y+dy,
                z+radius*math.sin(2*math.pi*i/count))
               for dy in (-width/2,width/2) for i in range(count)]
        polys = [tuple(range(count)), tuple(reversed(range(count,2*count)))]
        polys += [(i,i+count,(i+1)%count+count,(i+1)%count) for i in range(count)]
        shape(pts, polys, material, bone)
    for index, center in enumerate(wheels, 1):
        cylinder(center,29,17,2,index)
        cylinder(center,15,18,3,index)

    return vertices, faces, materials, owners, wheels
