from .vector3 import Vector3
import math

class Camera:
    def __init__(self, position=Vector3(0, 0, 0), target=Vector3(0, 0, 1), fov=60):
        self.position = position
        self.target = target
        self.fov = fov
        self.forward = (target - position).normalized()
        self.up = Vector3(0, 1, 0)
        self.right = self.up.cross(self.forward).normalized()
        self.up = self.forward.cross(self.right).normalized()
    
    def get_ray(self, x, y, width, height):
        nx = (2 * x) / width - 1
        ny = 1 - (2 * y) / height
        aspect_ratio = width / height
        fov_rad = math.radians(self.fov)
        scale = math.tan(fov_rad * 0.5)
        ray_dir = (
            self.forward +
            self.right * (nx * scale * aspect_ratio) +
            self.up * (ny * scale)
        ).normalized()
        return ray_dir