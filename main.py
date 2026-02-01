#!/usr/bin/env python3
# The 3D Archery Game - Versão Completa

import pygame
import numpy as np
import math
import sys
from pygame.locals import *
from engine.vector3 import Vector3
from engine.camera import Camera
from objects.human import HumanArcher
from objects.target import Target3D
from physics.projectile import ProjectilePhysics
from render.renderer import Renderer

class Game3D:
    def __init__(self, width=1024, height=768):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height), HWSURFACE | DOUBLEBUF)
        pygame.display.set_caption("3D Archery - Ray Tracing Simulation")
        self.clock = pygame.time.Clock()
        self.running = True
        self.fps = 60
        self.camera = Camera(position=Vector3(0, 2, -5), target=Vector3(0, 1, 0), fov=60)
        self.archer = HumanArcher(position=Vector3(-2, 0, 0))
        self.target = Target3D(position=Vector3(5, 1, 0))
        self.physics = ProjectilePhysics(gravity=Vector3(0, -9.8, 0))
        self.arrows = []
        self.renderer = Renderer(width, height)
        self.charge_power = 0
        self.max_charge = 100
        self.charging = False
        self.score = 0
        self.setup_lights()
        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 24)
    
    def setup_lights(self):
        self.lights = [
            {'position': Vector3(-5, 5, -5), 'color': Vector3(1.0, 1.0, 1.0), 'intensity': 1.0},
            {'position': Vector3(5, 3, -3), 'color': Vector3(0.8, 0.8, 1.0), 'intensity': 0.5}
        ]
        self.ambient_light = Vector3(0.2, 0.2, 0.2)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.running = False
                elif event.key == K_SPACE:
                    self.charging = True
                elif event.key == K_r:
                    self.reset_game()
                elif event.key == K_1:
                    self.fps = 30
                elif event.key == K_2:
                    self.fps = 60
                elif event.key == K_3:
                    self.fps = 120
            elif event.type == KEYUP:
                if event.key == K_SPACE and self.charging:
                    self.shoot_arrow()
                    self.charging = False
                    self.charge_power = 0
        
        keys = pygame.key.get_pressed()
        if keys[K_w]:
            self.archer.position.z -= 0.1
        if keys[K_s]:
            self.archer.position.z += 0.1
        if keys[K_a]:
            self.archer.position.x -= 0.1
        if keys[K_d]:
            self.archer.position.x += 0.1
        if keys[K_q]:
            self.archer.position.y += 0.1
        if keys[K_e]:
            self.archer.position.y -= 0.1
        
        if self.charging and self.charge_power < self.max_charge:
            self.charge_power += 1
    
    def shoot_arrow(self):
        direction = (self.target.position - self.archer.position).normalized()
        force = self.charge_power / self.max_charge
        vertical_angle = 15 + (force * 30)
        rad_angle = math.radians(vertical_angle)
        direction = Vector3(direction.x, math.sin(rad_angle), direction.z).normalized()
        arrow_speed = 20 + (force * 30)
        initial_velocity = direction * arrow_speed
        self.arrows.append({
            'position': self.archer.get_arrow_start_position(),
            'velocity': initial_velocity,
            'active': True,
            'trail': []
        })
        self.archer.release_arrow()
    
    def update(self, dt):
        for arrow in self.arrows[:]:
            if arrow['active']:
                arrow['velocity'] += self.physics.gravity * dt
                arrow['position'] += arrow['velocity'] * dt
                arrow['trail'].append(arrow['position'].copy())
                if len(arrow['trail']) > 20:
                    arrow['trail'].pop(0)
                if self.target.check_collision(arrow['position']):
                    arrow['active'] = False
                    score = self.target.get_score(arrow['position'])
                    self.score += score
                if arrow['position'].y < -10 or arrow['position'].length() > 100:
                    arrow['active'] = False
        
        self.arrows = [a for a in self.arrows if a['active'] or len(a['trail']) > 0]
        self.archer.update(dt)
        self.update_camera(dt)
    
    def update_camera(self, dt):
        offset = Vector3(0, 1.5, -3)
        camera_pos = self.archer.position + offset
        self.camera.position = self.camera.position.lerp(camera_pos, 5 * dt)
        self.camera.target = self.archer.position + Vector3(0, 1, 0)
        self.camera.forward = (self.camera.target - self.camera.position).normalized()
        self.camera.right = Vector3(0, 1, 0).cross(self.camera.forward).normalized()
        self.camera.up = self.camera.forward.cross(self.camera.right).normalized()
    
    def render(self):
        self.screen.fill((30, 30, 50))
        scene_objects = [
            *self.archer.get_spheres(),
            *self.target.get_spheres(),
            {'type': 'plane', 'position': Vector3(0, -0.5, 0), 'normal': Vector3(0, 1, 0), 'color': Vector3(0.3, 0.6, 0.3), 'material': 'diffuse'}
        ]
        self.renderer.render(self.screen, scene_objects, self.arrows, self.camera, self.lights, self.ambient_light)
        self.render_ui()
        pygame.display.flip()
    
    def render_ui(self):
        score_text = self.font.render(f"Pontuação: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 10))
        
        arrows_text = self.small_font.render(f"Flechas ativas: {len([a for a in self.arrows if a['active']])}", True, (200, 200, 200))
        self.screen.blit(arrows_text, (10, 50))
        
        fps_text = self.small_font.render(f"FPS: {int(self.clock.get_fps())}", True, (200, 200, 200))
        self.screen.blit(fps_text, (10, 70))
        
        if self.charging:
            power_bar_width = 200
            power_height = 20
            power_fill = (self.charge_power / self.max_charge) * power_bar_width
            pygame.draw.rect(self.screen, (100, 100, 100), (10, 90, power_bar_width, power_height))
            color = (255, int(255 * (1 - self.charge_power/self.max_charge)), 0)
            pygame.draw.rect(self.screen, color, (10, 90, power_fill, power_height))
            pygame.draw.rect(self.screen, (255, 255, 255), (10, 90, power_bar_width, power_height), 2)
            power_text = self.small_font.render("Força do Arco", True, (255, 255, 255))
            self.screen.blit(power_text, (10, 115))
        
        instructions = [
            "ESPACO: Carregar e atirar",
            "WASD QE: Mover arqueiro",
            "R: Reiniciar jogo",
            "1/2/3: Mudar FPS (30/60/120)",
            "ESC: Sair"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.small_font.render(instruction, True, (200, 200, 200))
            self.screen.blit(text, (10, self.height - 150 + i * 25))
    
    def reset_game(self):
        self.score = 0
        self.arrows = []
        self.charge_power = 0
        self.charging = False
        self.archer.reset()
        self.camera.position = Vector3(0, 2, -5)
        self.camera.target = Vector3(0, 1, 0)
    
    def run(self):
        while self.running:
            dt = self.clock.tick(self.fps) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game3D()
    game.run()