"""
+src/physics/projectile.py
Física - Movimento Oblíquo da Flecha
Seção 8.4: Cinemática e Movimento Oblíquo
"""

import math
from core.math3d import Vector3


class ProjectilePhysics:
    """
    Movimento oblíquo - Seção 8.4
    
    Equações:
    x(t) = x₀ + v₀ₓ * t
    y(t) = y₀ + v₀ᵧ * t - 0.5 * g * t²
    z(t) = z₀ + v₀ᵤ * t
    """
    
    def __init__(self, gravity=9.8):
        self.gravity = gravity
    
    def calculate_position(self, initial_pos, initial_vel, time):
        """Calcula posição no tempo t"""
        x = initial_pos.x + initial_vel.x * time
        y = initial_pos.y + initial_vel.y * time - 0.5 * self.gravity * time * time
        z = initial_pos.z + initial_vel.z * time
        return Vector3(x, y, z)
    
    def calculate_velocity(self, initial_vel, time):
        """Calcula velocidade no tempo t"""
        vx = initial_vel.x
        vy = initial_vel.y - self.gravity * time
        vz = initial_vel.z
        return Vector3(vx, vy, vz)


class Arrow:
    """Flecha com física de projétil"""
    
    def __init__(self, position, direction):
        self.initial_position = position
        self.position = position
        self.direction = direction.normalize()
        self.velocity = Vector3.zero()
        self.physics = ProjectilePhysics()
        self.launched = False
        self.time_flying = 0.0
        self.stuck = False
    
    def launch(self, velocity):
        """Lança flecha com velocidade inicial"""
        self.velocity = velocity
        self.initial_velocity = velocity
        self.launched = True
        self.time_flying = 0.0
    
    def update(self, dt):
        """Atualiza física da flecha"""
        if not self.launched or self.stuck:
            return False
        
        self.time_flying += dt
        
        # Equações do movimento oblíquo
        self.position = self.physics.calculate_position(
            self.initial_position,
            self.initial_velocity,
            self.time_flying
        )
        
        self.velocity = self.physics.calculate_velocity(
            self.initial_velocity,
            self.time_flying
        )
        
        # Atualizar direção
        if self.velocity.length() > 0.1:
            self.direction = self.velocity.normalize()
        
        # Verificar chão
        if self.position.y < 0:
            self.position.y = 0
            self.stop()
            return False
        
        return True
    
    def stop(self):
        self.stuck = True
        self.launched = False
        self.velocity = Vector3.zero()


class ArrowLauncher:
    """Controla lançamento de flechas"""
    
    def __init__(self, min_speed=10.0, max_speed=30.0, charge_time=2.0):
        self.min_speed = min_speed
        self.max_speed = max_speed
        self.charge_time = charge_time
        self.charging = False
        self.charge_progress = 0.0
        self.elapsed = 0.0
    
    def start_charging(self):
        self.charging = True
        self.elapsed = 0.0
        self.charge_progress = 0.0
    
    def update_charge(self, dt):
        if self.charging:
            self.elapsed += dt
            self.charge_progress = min(1.0, self.elapsed / self.charge_time)
    
    def release(self, position, direction):
        if not self.charging:
            return None
        
        speed = self.min_speed + (self.max_speed - self.min_speed) * self.charge_progress
        velocity = direction.normalize() * speed
        
        arrow = Arrow(position, direction)
        arrow.launch(velocity)
        
        self.charging = False
        self.charge_progress = 0.0
        self.elapsed = 0.0
        
        return arrow
    
    def cancel(self):
        self.charging = False
        self.charge_progress = 0.0
        self.elapsed = 0.0