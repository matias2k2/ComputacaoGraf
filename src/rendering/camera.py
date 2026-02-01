"""
+src/rendering/camera.py
Sistema de Câmara em Terceira Pessoa
Seção 8.5: Câmara e Projeções
"""

import math
from core.math3d import Vector3, Matrix4, radians


class ThirdPersonCamera:
    """
    Câmara em terceira pessoa - Seção 8.5
    Segue o atirador e permite visualização da cena
    """
    
    def __init__(self, target=None, distance=8.0, height=3.0, 
                 angle_horizontal=0.0, angle_vertical=20.0, fov=60.0, aspect=16/9):
        """
        CORRIGIDO: Parâmetros com nomes corretos
        """
        self.target = target or Vector3.zero()
        self.distance = distance
        self.height = height
        self.angle_horizontal = angle_horizontal  # CORRIGIDO
        self.angle_vertical = angle_vertical      # CORRIGIDO
        self.fov = fov
        self.aspect_ratio = aspect
        self.near = 0.1
        self.far = 100.0
        
        self.position = Vector3.zero()
        self.view_matrix = Matrix4.identity()
        self.projection_matrix = Matrix4.identity()
        
        self._update()
    
    def _calculate_position(self):
        """Calcula posição em coordenadas esféricas"""
        theta = radians(self.angle_horizontal)
        phi = radians(self.angle_vertical)
        
        x = self.distance * math.cos(phi) * math.sin(theta)
        y = self.distance * math.sin(phi) + self.height
        z = self.distance * math.cos(phi) * math.cos(theta)
        
        return self.target + Vector3(x, y, z)
    
    def _update(self):
        """Atualiza matrizes de visualização e projeção"""
        self.position = self._calculate_position()
        
        # View matrix
        self.view_matrix = Matrix4.look_at(
            self.position,
            self.target,
            Vector3.up()
        )
        
        # Projection matrix
        self.projection_matrix = Matrix4.perspective(
            radians(self.fov),
            self.aspect_ratio,
            self.near,
            self.far
        )
    
    def follow(self, target):
        """Segue um novo alvo"""
        self.target = target
        self._update()
    
    def rotate_horizontal(self, delta):
        """Roda horizontalmente"""
        self.angle_horizontal += delta
        self._update()
    
    def rotate_vertical(self, delta):
        """Roda verticalmente (limitado)"""
        self.angle_vertical = max(-80, min(80, self.angle_vertical + delta))
        self._update()
    
    def zoom(self, delta):
        """Aproxima/afasta câmara"""
        self.distance = max(2.0, min(20.0, self.distance + delta))
        self._update()
    
    def get_view_matrix(self):
        return self.view_matrix
    
    def get_projection_matrix(self):
        return self.projection_matrix
    
    def update(self, dt):
        """Atualiza câmara (chamado no loop)"""
        self._update()