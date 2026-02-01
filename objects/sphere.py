from .object3d import Object3D
from engine.vector3 import Vector3

class Sphere(Object3D):
    def __init__(self, position=Vector3(0, 0, 0), radius=1.0, color=Vector3(1, 1, 1)):
        super().__init__(position, color)
        self.radius = radius
    
    def get_spheres(self):
        return [{
            'type': 'sphere',
            'position': self.position,
            'radius': self.radius,
            'color': self.color,
            'material': 'diffuse'
        }]