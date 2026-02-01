from engine.vector3 import Vector3

class Shaders:
    @staticmethod
    def diffuse_shader(obj, light_dir, view_dir, normal, light_color):
        diffuse = max(0, normal.dot(light_dir))
        color = Vector3(
            obj['color'].x * light_color.x * diffuse,
            obj['color'].y * light_color.y * diffuse,
            obj['color'].z * light_color.z * diffuse
        )
        return color
    
    @staticmethod
    def specular_shader(obj, light_dir, view_dir, normal, light_color, shininess=32):
        reflect_dir = light_dir.reflect(normal)
        spec = max(0, view_dir.dot(reflect_dir))
        spec = pow(spec, shininess)
        color = Vector3(
            light_color.x * spec,
            light_color.y * spec,
            light_color.z * spec
        )
        return color