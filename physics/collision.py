from engine.vector3 import Vector3
import math

class CollisionSystem:
    def __init__(self):
        pass
    
    def sphere_sphere_collision(self, pos1, radius1, pos2, radius2):
        distance = (pos1 - pos2).length()
        return distance <= (radius1 + radius2)
    
    def ray_sphere_intersection(self, ray_origin, ray_dir, sphere_center, sphere_radius):
        oc = ray_origin - sphere_center
        a = ray_dir.dot(ray_dir)
        b = 2.0 * oc.dot(ray_dir)
        c = oc.dot(oc) - sphere_radius * sphere_radius
        discriminant = b * b - 4 * a * c
        
        if discriminant < 0:
            return None
        
        t1 = (-b - math.sqrt(discriminant)) / (2.0 * a)
        t2 = (-b + math.sqrt(discriminant)) / (2.0 * a)
        
        if t1 > 0:
            return t1
        elif t2 > 0:
            return t2
        
        return None
    
    def point_in_sphere(self, point, sphere_center, sphere_radius):
        return (point - sphere_center).length() <= sphere_radius