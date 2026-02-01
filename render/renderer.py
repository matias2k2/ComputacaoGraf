import pygame
import math
from engine.vector3 import Vector3

class Renderer:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.max_depth = 3
        self.shadow_bias = 0.001
    
    def render(self, screen, objects, arrows, camera, lights, ambient_light):
        self.render_objects(screen, objects, arrows, camera, lights, ambient_light)
        self.render_arrows(screen, arrows, camera)
        self.render_effects(screen, camera)
    
    def render_objects(self, screen, objects, arrows, camera, lights, ambient_light):
        for obj in objects:
            if obj['type'] == 'sphere':
                self.render_sphere(screen, obj, camera, lights, ambient_light)
            elif obj['type'] == 'plane':
                self.render_plane(screen, obj, camera, lights, ambient_light)
    
    def render_sphere(self, screen, sphere, camera, lights, ambient_light):
        screen_pos = self.project_3d_to_2d(sphere['position'], camera)
        if screen_pos:
            distance = (sphere['position'] - camera.position).length()
            radius = max(5, int(sphere['radius'] * 500 / (distance + 1)))
            color = self.calculate_lighting(sphere, camera.position, lights, ambient_light)
            pygame_color = (
                min(255, int(color.x * 255)),
                min(255, int(color.y * 255)),
                min(255, int(color.z * 255))
            )
            pygame.draw.circle(screen, pygame_color, (int(screen_pos[0]), int(screen_pos[1])), radius)
            highlight_radius = radius // 2
            highlight_pos = (int(screen_pos[0] - radius//3), int(screen_pos[1] - radius//3))
            highlight_color = (
                min(255, pygame_color[0] + 50),
                min(255, pygame_color[1] + 50),
                min(255, pygame_color[2] + 50)
            )
            pygame.draw.circle(screen, highlight_color, highlight_pos, highlight_radius)
    
    def render_plane(self, screen, plane, camera, lights, ambient_light):
        grid_size = 2
        grid_color = (100, 150, 100)
        
        for i in range(-10, 11):
            start_3d = Vector3(i * grid_size, 0, -10 * grid_size)
            end_3d = Vector3(i * grid_size, 0, 10 * grid_size)
            start_2d = self.project_3d_to_2d(start_3d, camera)
            end_2d = self.project_3d_to_2d(end_3d, camera)
            if start_2d and end_2d:
                pygame.draw.line(screen, grid_color, start_2d, end_2d, 1)
            
            start_3d = Vector3(-10 * grid_size, 0, i * grid_size)
            end_3d = Vector3(10 * grid_size, 0, i * grid_size)
            start_2d = self.project_3d_to_2d(start_3d, camera)
            end_2d = self.project_3d_to_2d(end_3d, camera)
            if start_2d and end_2d:
                pygame.draw.line(screen, grid_color, start_2d, end_2d, 1)
    
    def render_arrows(self, screen, arrows, camera):
        for arrow in arrows:
            arrow_2d = self.project_3d_to_2d(arrow['position'], camera)
            if arrow_2d:
                speed = arrow['velocity'].length()
                intensity = min(255, int(speed * 10))
                color = (255, 255 - intensity, 0)
                pygame.draw.circle(screen, color, (int(arrow_2d[0]), int(arrow_2d[1])), 5)
            
            if len(arrow['trail']) > 1:
                trail_points = []
                for i, point in enumerate(arrow['trail']):
                    point_2d = self.project_3d_to_2d(point, camera)
                    if point_2d:
                        alpha = int(255 * (i / len(arrow['trail'])))
                        trail_points.append((point_2d, alpha))
                
                for i in range(len(trail_points) - 1):
                    pos1, alpha1 = trail_points[i]
                    pos2, alpha2 = trail_points[i + 1]
                    line_surf = pygame.Surface((abs(pos2[0] - pos1[0]) + 5, abs(pos2[1] - pos1[1]) + 5), pygame.SRCALPHA)
                    avg_alpha = (alpha1 + alpha2) // 2
                    line_color = (255, 200, 100, avg_alpha)
                    pygame.draw.line(line_surf, line_color, (2, 2), (pos2[0] - pos1[0] + 2, pos2[1] - pos1[1] + 2), 3)
                    screen.blit(line_surf, (min(pos1[0], pos2[0]) - 2, min(pos1[1], pos2[1]) - 2))
    
    def render_effects(self, screen, camera):
        for i in range(3):
            flare_pos = (
                self.width // 4 * (i + 1),
                self.height // 2 + int(50 * math.sin(pygame.time.get_ticks() / 1000 + i))
            )
            flare_size = 20 + i * 10
            flare_color = (255, 255, 200, 50)
            flare_surf = pygame.Surface((flare_size * 2, flare_size * 2), pygame.SRCALPHA)
            pygame.draw.circle(flare_surf, flare_color, (flare_size, flare_size), flare_size)
            screen.blit(flare_surf, (flare_pos[0] - flare_size, flare_pos[1] - flare_size))
    
    def project_3d_to_2d(self, point_3d, camera):
        view_vector = point_3d - camera.position
        dot = view_vector.dot(camera.forward)
        if dot <= 0:
            return None
        
        right_component = view_vector.dot(camera.right)
        up_component = view_vector.dot(camera.up)
        fov_scale = 500 / dot
        screen_x = self.width // 2 + right_component * fov_scale
        screen_y = self.height // 2 - up_component * fov_scale
        
        if (0 <= screen_x <= self.width and 0 <= screen_y <= self.height):
            return (screen_x, screen_y)
        return None
    
    def calculate_lighting(self, obj, view_pos, lights, ambient_light):
        total_light = Vector3(0, 0, 0)
        total_light.x += ambient_light.x * obj['color'].x
        total_light.y += ambient_light.y * obj['color'].y
        total_light.z += ambient_light.z * obj['color'].z
        
        for light in lights:
            light_dir = (light['position'] - obj['position']).normalized()
            distance = (light['position'] - obj['position']).length()
            attenuation = 1.0 / (1.0 + 0.1 * distance + 0.01 * distance * distance)
            diffuse = max(0, light_dir.dot(Vector3(0, 1, 0)))
            light_contrib = Vector3(
                light['color'].x * diffuse * attenuation * light['intensity'],
                light['color'].y * diffuse * attenuation * light['intensity'],
                light['color'].z * diffuse * attenuation * light['intensity']
            )
            total_light.x += light_contrib.x * obj['color'].x
            total_light.y += light_contrib.y * obj['color'].y
            total_light.z += light_contrib.z * obj['color'].z
        
        total_light.x = max(0, min(1, total_light.x))
        total_light.y = max(0, min(1, total_light.y))
        total_light.z = max(0, min(1, total_light.z))
        return total_light