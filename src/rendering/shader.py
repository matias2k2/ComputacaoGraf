"""
+src/rendering/shader.py
Gerenciador de Shaders OpenGL
"""

import OpenGL.GL as gl
import numpy as np


class Shader:
    """Programa Shader (vertex + fragment)"""
    
    def __init__(self, vertex_src, fragment_src):
        self.program = None
        self.uniforms = {}
        
        # Compilar shaders
        vs = self._compile(vertex_src, gl.GL_VERTEX_SHADER)
        fs = self._compile(fragment_src, gl.GL_FRAGMENT_SHADER)
        
        # Linkar programa
        self.program = gl.glCreateProgram()
        gl.glAttachShader(self.program, vs)
        gl.glAttachShader(self.program, fs)
        gl.glLinkProgram(self.program)
        
        # Verificar linkagem
        if not gl.glGetProgramiv(self.program, gl.GL_LINK_STATUS):
            error = gl.glGetProgramInfoLog(self.program).decode()
            raise RuntimeError(f"Erro ao linkar: {error}")
        
        gl.glDeleteShader(vs)
        gl.glDeleteShader(fs)
    
    def _compile(self, source, shader_type):
        """Compila um shader"""
        shader = gl.glCreateShader(shader_type)
        gl.glShaderSource(shader, source)
        gl.glCompileShader(shader)
        
        if not gl.glGetShaderiv(shader, gl.GL_COMPILE_STATUS):
            error = gl.glGetShaderInfoLog(shader).decode()
            raise RuntimeError(f"Erro ao compilar: {error}")
        
        return shader
    
    def use(self):
        gl.glUseProgram(self.program)
    
    def get_uniform(self, name):
        if name not in self.uniforms:
            self.uniforms[name] = gl.glGetUniformLocation(self.program, name)
        return self.uniforms[name]
    
    def set_int(self, name, value):
        gl.glUniform1i(self.get_uniform(name), value)
    
    def set_float(self, name, value):
        gl.glUniform1f(self.get_uniform(name), value)
    
    def set_vec3(self, name, x, y=None, z=None):
        if y is None:  # Se passar Vector3 ou array
            if hasattr(x, 'to_array'):
                arr = x.to_array()
                gl.glUniform3f(self.get_uniform(name), arr[0], arr[1], arr[2])
            else:
                gl.glUniform3f(self.get_uniform(name), x[0], x[1], x[2])
        else:
            gl.glUniform3f(self.get_uniform(name), x, y, z)
    
    def set_mat4(self, name, mat):
        if hasattr(mat, 'to_opengl'):
            data = mat.to_opengl()
        else:
            data = mat.flatten()
        gl.glUniformMatrix4fv(self.get_uniform(name), 1, gl.GL_FALSE, data)