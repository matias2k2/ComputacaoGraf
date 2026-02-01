from engine.vector3 import Vector3

class Object3D:
    def __init__(self, position=Vector3(0, 0, 0), color=Vector3(1, 1, 1)):
        self.position = position
        self.color = color
        self.scale = Vector3(1, 1, 1)
        self.rotation = Vector3(0, 0, 0)
    
    def translate(self, translation):
        self.position = self.position + translation
    
    def rotate(self, rotation):
        self.rotation = self.rotation + rotation
    
    def get_spheres(self):
        return []