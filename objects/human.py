from engine.vector3 import Vector3
import math

class HumanArcher:
    def __init__(self, position=Vector3(0, 0, 0)):
        self.position = position
        self.spheres = []
        self.animation_time = 0
        self.animation_state = "idle"
        self.bow_position = Vector3(-0.25, 1.35, 0)
        self.bow_rotation = 0
        self.setup_body()
    
    def setup_body(self):
        self.spheres = [
            {'position': Vector3(0, 1.7, 0), 'radius': 0.15, 'color': Vector3(0.9, 0.8, 0.7)},
            {'position': Vector3(0, 1.3, 0), 'radius': 0.2, 'color': Vector3(0.2, 0.4, 0.8)},
            {'position': Vector3(-0.3, 1.4, 0), 'radius': 0.08, 'color': Vector3(0.9, 0.8, 0.7)},
            {'position': Vector3(0.3, 1.4, 0), 'radius': 0.08, 'color': Vector3(0.9, 0.8, 0.7)},
            {'position': Vector3(-0.1, 0.7, 0), 'radius': 0.1, 'color': Vector3(0.3, 0.3, 0.6)},
            {'position': Vector3(0.1, 0.7, 0), 'radius': 0.1, 'color': Vector3(0.3, 0.3, 0.6)}
        ]
    
    def update(self, dt):
        self.animation_time += dt
        
        if self.animation_state == "drawing":
            t = min(self.animation_time * 2, 1.0)
            self.spheres[3]['position'] = Vector3(0.3 + t * -0.2, 1.4 + t * -0.1, t * 0.1)
            
        elif self.animation_state == "releasing":
            t = min(self.animation_time * 5, 1.0)
            self.spheres[3]['position'] = Vector3(0.3 - (1 - t) * 0.2, 1.4 - (1 - t) * 0.1, (1 - t) * 0.1)
            if t >= 1.0:
                self.animation_state = "idle"
    
    def draw_bow(self):
        self.animation_state = "drawing"
        self.animation_time = 0
    
    def release_arrow(self):
        self.animation_state = "releasing"
        self.animation_time = 0
    
    def get_spheres(self):
        spheres = []
        for sphere in self.spheres:
            pos = self.position + sphere['position']
            spheres.append({
                'type': 'sphere',
                'position': pos,
                'radius': sphere['radius'],
                'color': sphere['color'],
                'material': 'diffuse'
            })
        
        spheres.append({
            'type': 'bow',
            'position': self.position + self.bow_position,
            'rotation': self.bow_rotation,
            'color': Vector3(0.6, 0.4, 0.2),
            'material': 'glossy'
        })
        
        return spheres
    
    def get_arrow_start_position(self):
        return self.position + Vector3(0.1, 1.5, 0)
    
    def reset(self):
        self.animation_state = "idle"
        self.animation_time = 0
        self.setup_body()