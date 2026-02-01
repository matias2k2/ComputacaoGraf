"""
+src/objects/primitives.py
Primitivas Geométricas 3D
Esferas, cilindros, cones para construir os modelos
"""

import numpy as np
import math
import OpenGL.GL as gl


class Mesh:
    """Malha 3D (vértices + normais + índices)"""
    
    def __init__(self, vertices, normals, indices):
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
        
        self.vao = None
        self.vbo = None
        self.nbo = None
        self.ebo = None
        self._setup()
    
    def _setup(self):
        """Configura buffers OpenGL"""
        self.vao = gl.glGenVertexArrays(1)
        gl.glBindVertexArray(self.vao)
        
        # VBO posições
        self.vbo = gl.glGenBuffers(1)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self.vbo)
        gl.glBufferData(gl.GL_ARRAY_BUFFER, self.vertices.nbytes, self.vertices, gl.GL_STATIC_DRAW)
        gl.glVertexAttribPointer(0, 3, gl.GL_FLOAT, gl.GL_FALSE, 0, None)
        gl.glEnableVertexAttribArray(0)
        
        # NBO normais
        self.nbo = gl.glGenBuffers(1)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self.nbo)
        gl.glBufferData(gl.GL_ARRAY_BUFFER, self.normals.nbytes, self.normals, gl.GL_STATIC_DRAW)
        gl.glVertexAttribPointer(1, 3, gl.GL_FLOAT, gl.GL_FALSE, 0, None)
        gl.glEnableVertexAttribArray(1)
        
        # EBO índices
        self.ebo = gl.glGenBuffers(1)
        gl.glBindBuffer(gl.GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        gl.glBufferData(gl.GL_ELEMENT_ARRAY_BUFFER, self.indices.nbytes, self.indices, gl.GL_STATIC_DRAW)
        
        gl.glBindVertexArray(0)
    
    def draw(self):
        gl.glBindVertexArray(self.vao)
        gl.glDrawElements(gl.GL_TRIANGLES, len(self.indices), gl.GL_UNSIGNED_INT, None)
        gl.glBindVertexArray(0)


def create_sphere(radius=1.0, slices=20, stacks=12):
    """Cria esfera UV"""
    vertices, normals, indices = [], [], []
    
    for i in range(stacks + 1):
        phi = math.pi * i / stacks
        for j in range(slices + 1):
            theta = 2 * math.pi * j / slices
            
            x = radius * math.sin(phi) * math.cos(theta)
            y = radius * math.cos(phi)
            z = radius * math.sin(phi) * math.sin(theta)
            
            vertices.append([x, y, z])
            normals.append([x/radius, y/radius, z/radius])
    
    for i in range(stacks):
        for j in range(slices):
            first = i * (slices + 1) + j
            second = first + slices + 1
            
            indices.append([first, second, first + 1])
            indices.append([second, second + 1, first + 1])
    
    return Mesh(vertices, normals, indices)


def create_cylinder(radius=1.0, height=2.0, slices=16):
    """Cria cilindro"""
    vertices, normals, indices = [], [], []
    half_h = height / 2
    
    for i in range(2):
        y = half_h if i == 0 else -half_h
        for j in range(slices + 1):
            theta = 2 * math.pi * j / slices
            x = radius * math.cos(theta)
            z = radius * math.sin(theta)
            
            vertices.append([x, y, z])
            normals.append([x/radius, 0, z/radius])
    
    for j in range(slices):
        first = j
        second = first + slices + 1
        indices.append([first, second, first + 1])
        indices.append([second, second + 1, first + 1])
    
    return Mesh(vertices, normals, indices)


def create_cone(radius=1.0, height=2.0, slices=16):
    """Cria cone (ponta da flecha)"""
    vertices, normals, indices = [], [], []
    
    vertices.append([0, height, 0])
    normals.append([0, 1, 0])
    
    for i in range(slices + 1):
        theta = 2 * math.pi * i / slices
        x = radius * math.cos(theta)
        z = radius * math.sin(theta)
        
        vertices.append([x, 0, z])
        n_len = math.sqrt(x*x + height*height + z*z)
        normals.append([x/n_len, height/n_len, z/n_len])
    
    for i in range(slices):
        indices.append([0, i + 1, i + 2])
    
    return Mesh(vertices, normals, indices)


def create_plane(size=10.0):
    """Cria plano (chão)"""
    s = size / 2
    vertices = [[-s, 0, -s], [s, 0, -s], [s, 0, s], [-s, 0, s]]
    normals = [[0, 1, 0]] * 4
    indices = [[0, 1, 2], [0, 2, 3]]
    return Mesh(vertices, normals, indices)