from engine.vector3 import Vector3

class ProjectilePhysics:
    def __init__(self, gravity=Vector3(0, -9.8, 0), drag_coefficient=0.1):
        self.gravity = gravity
        self.drag_coefficient = drag_coefficient
    
    def update_position(self, position, velocity, dt):
        new_velocity = velocity + self.gravity * dt
        speed = new_velocity.length()
        if speed > 0:
            drag_force = new_velocity.normalized() * (-self.drag_coefficient * speed * speed)
            new_velocity += drag_force * dt
        new_position = position + new_velocity * dt
        return new_position, new_velocity
    
    def calculate_trajectory(self, start_pos, initial_velocity, steps=100, dt=0.1):
        positions = []
        pos = start_pos.copy()
        vel = initial_velocity.copy()
        for _ in range(steps):
            positions.append(pos.copy())
            pos, vel = self.update_position(pos, vel, dt)
            if pos.y < 0:
                break
        return positions