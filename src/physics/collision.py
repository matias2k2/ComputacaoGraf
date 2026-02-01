"""
+src/physics/collision.py
Detecção de Colisão - Seção 8.7
"""

from core.math3d import Vector3
import math


class CollisionDetector:
    """Detecção de colisão - Seção 8.7"""
    
    @staticmethod
    def point_sphere(point, sphere_pos, radius):
        """Verifica se ponto está em esfera"""
        distance = (point - sphere_pos).length()
        return distance < radius
    
    @staticmethod
    def arrow_target(arrow_pos, target_pos, target_radius):
        """
        Detecta colisão flecha-alvo
        Retorna: (colidiu, distancia_2d)
        """
        delta = arrow_pos - target_pos
        
        # Distância 2D (ignorar Z para colisão no plano)
        distance_2d = math.sqrt(delta.x**2 + delta.y**2)
        
        # Tolerância de profundidade
        z_tolerance = 0.5
        hit = (distance_2d < target_radius and abs(delta.z) < z_tolerance)
        
        return (hit, distance_2d)