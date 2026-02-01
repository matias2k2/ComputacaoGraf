"""
src/core/math3d.py
Módulo de Álgebra Linear - Vetores e Matrizes 3D
Seção 8.2 e 8.3: Vetores, Geometria Analítica, Transformações
"""

import numpy as np
import math


class Vector3:
    """Vetor 3D - Seção 8.2"""
    
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)
    
    def __add__(self, other):
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other):
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar):
        return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def __rmul__(self, scalar):
        return self.__mul__(scalar)
    
    def __truediv__(self, scalar):
        return Vector3(self.x / scalar, self.y / scalar, self.z / scalar)
    
    def dot(self, other):
        """Produto escalar - usado em iluminação"""
        return self.x * other.x + self.y * other.y + self.z * other.z
    
    def cross(self, other):
        """Produto vetorial - para normais"""
        return Vector3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )
    
    def length(self):
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)
    
    def normalize(self):
        l = self.length()
        return self / l if l > 0 else Vector3()
    
    def to_array(self):
        return np.array([self.x, self.y, self.z], dtype=np.float32)
    
    def __repr__(self):
        return f"Vec3({self.x:.2f}, {self.y:.2f}, {self.z:.2f})"
    
    @staticmethod
    def zero():
        return Vector3(0, 0, 0)
    
    @staticmethod
    def up():
        return Vector3(0, 1, 0)
    
    @staticmethod
    def forward():
        return Vector3(0, 0, -1)


class Matrix4:
    """Matriz 4x4 - Seção 8.3: Transformações"""
    
    def __init__(self, data=None):
        self.data = np.identity(4, dtype=np.float32) if data is None else np.array(data, dtype=np.float32)
    
    @staticmethod
    def identity():
        return Matrix4()
    
    @staticmethod
    def translation(x, y, z):
        """Translação - Seção 8.3"""
        m = Matrix4()
        m.data[0, 3] = x
        m.data[1, 3] = y
        m.data[2, 3] = z
        return m
    
    @staticmethod
    def rotation_x(rad):
        """Rotação X - Seção 8.3"""
        c, s = math.cos(rad), math.sin(rad)
        m = Matrix4()
        m.data[1, 1] = c
        m.data[1, 2] = -s
        m.data[2, 1] = s
        m.data[2, 2] = c
        return m
    
    @staticmethod
    def rotation_y(rad):
        c, s = math.cos(rad), math.sin(rad)
        m = Matrix4()
        m.data[0, 0] = c
        m.data[0, 2] = s
        m.data[2, 0] = -s
        m.data[2, 2] = c
        return m
    
    @staticmethod
    def rotation_z(rad):
        c, s = math.cos(rad), math.sin(rad)
        m = Matrix4()
        m.data[0, 0] = c
        m.data[0, 1] = -s
        m.data[1, 0] = s
        m.data[1, 1] = c
        return m
    
    @staticmethod
    def scale(sx, sy, sz):
        """Escala - Seção 8.3"""
        m = Matrix4()
        m.data[0, 0] = sx
        m.data[1, 1] = sy
        m.data[2, 2] = sz
        return m
    
    @staticmethod
    def perspective(fov_rad, aspect, near, far):
        """Projeção perspectiva - Seção 8.5"""
        f = 1.0 / math.tan(fov_rad / 2.0)
        m = Matrix4()
        m.data = np.zeros((4, 4), dtype=np.float32)
        m.data[0, 0] = f / aspect
        m.data[1, 1] = f
        m.data[2, 2] = (far + near) / (near - far)
        m.data[2, 3] = (2 * far * near) / (near - far)
        m.data[3, 2] = -1.0
        return m
    
    @staticmethod
    def look_at(eye, target, up):
        """Câmara Look-At - Seção 8.5"""
        forward = (eye - target).normalize()
        right = up.cross(forward).normalize()
        cam_up = forward.cross(right)
        
        m = Matrix4()
        m.data[0, :3] = [right.x, right.y, right.z]
        m.data[1, :3] = [cam_up.x, cam_up.y, cam_up.z]
        m.data[2, :3] = [forward.x, forward.y, forward.z]
        m.data[0, 3] = -right.dot(eye)
        m.data[1, 3] = -cam_up.dot(eye)
        m.data[2, 3] = -forward.dot(eye)
        return m
    
    def __mul__(self, other):
        result = Matrix4()
        result.data = np.dot(self.data, other.data)
        return result
    
    def to_opengl(self):
        return self.data.T.flatten()


def radians(degrees):
    return degrees * math.pi / 180.0