from engine.vector3 import Vector3

class Target3D:
    def __init__(self, position=Vector3(0, 0, 0)):
        self.position = position
        self.zones = []
        self.setup_zones()
    
    def setup_zones(self):
        self.zones = [
            {'radius': 0.2, 'score': 10, 'color': Vector3(1.0, 0.0, 0.0)},
            {'radius': 0.4, 'score': 5, 'color': Vector3(1.0, 1.0, 0.0)},
            {'radius': 0.6, 'score': 2, 'color': Vector3(0.0, 0.0, 1.0)}
        ]
    
    def check_collision(self, position):
        diff = position - self.position
        distance = diff.length()
        return distance <= self.zones[2]['radius']
    
    def get_score(self, position):
        diff = position - self.position
        distance = diff.length()
        for zone in self.zones:
            if distance <= zone['radius']:
                return zone['score']
        return 0
    
    def get_spheres(self):
        spheres = []
        for i, zone in enumerate(self.zones):
            spheres.append({
                'type': 'sphere',
                'position': self.position,
                'radius': zone['radius'],
                'color': zone['color'],
                'material': 'diffuse',
                'zone': i
            })
        return spheres