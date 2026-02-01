"""
src/objects/models.py - VERSÃO MELHORADA
Modelos: Humano Arqueiro Medieval, Flecha, Alvo, Ambiente de Floresta
"""

from core.math3d import Vector3, Matrix4, radians
from objects.primitives import create_sphere, create_cylinder, create_cone, create_plane
import OpenGL.GL as gl
import math


class Human:
    """
    ARQUEIRO MEDIEVAL - PERSONAGEM PRINCIPAL
    
    Arqueiro da floresta com roupas detalhadas:
    - Cabeça com cabelo
    - Túnica verde de arqueiro
    - Calças de couro
    - Botas robustas
    - Cinto com detalhes
    - Protetor de braço (braçadeira)
    """
    
    def __init__(self, position=None):
        self.position = position or Vector3.zero()
        self.parts = []
        self.arm_pull = 0.0
        
        self._build_body()
        
        # Meshes de alta qualidade
        self.sphere_mesh = create_sphere(1.0, 24, 20)
        self.cylinder_mesh = create_cylinder(1.0, 2.0, 20)
    
    def _build_body(self):
        """Constrói arqueiro medieval detalhado"""
        
        # PALETA DE CORES - ARQUEIRO DA FLORESTA
        skin = (0.95, 0.76, 0.65)           # Pele realista
        hair = (0.25, 0.15, 0.05)           # Cabelo castanho escuro
        tunic = (0.25, 0.45, 0.25)          # Túnica verde floresta
        tunic_shadow = (0.18, 0.35, 0.18)   # Sombras da túnica
        leather_pants = (0.4, 0.25, 0.15)   # Calças de couro
        leather_dark = (0.3, 0.18, 0.1)     # Detalhes couro escuro
        belt_gold = (0.7, 0.6, 0.2)         # Fivela dourada
        belt_leather = (0.2, 0.12, 0.05)    # Cinto de couro
        boots = (0.15, 0.1, 0.05)           # Botas robustas
        bracer = (0.5, 0.4, 0.3)            # Braçadeira de proteção
        
        # ===== CABEÇA E CABELO =====
        # Cabeça
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0, 1.75, 0),
            'scale': Vector3(0.15, 0.16, 0.14),
            'color': skin
        })
        
        # Cabelo (várias partes para volume)
        # Topo do cabelo
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0, 1.82, 0),
            'scale': Vector3(0.16, 0.12, 0.15),
            'color': hair
        })
        # Laterais do cabelo
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(-0.12, 1.75, 0),
            'scale': Vector3(0.08, 0.12, 0.12),
            'color': hair
        })
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0.12, 1.75, 0),
            'scale': Vector3(0.08, 0.12, 0.12),
            'color': hair
        })
        # Parte de trás do cabelo
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0, 1.73, 0.08),
            'scale': Vector3(0.14, 0.14, 0.1),
            'color': hair
        })
        
        # ===== PESCOÇO =====
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(0, 1.58, 0),
            'scale': Vector3(0.06, 0.08, 0.06),
            'rotation': Vector3(0, 0, 0),
            'color': skin
        })
        
        # Gola da túnica
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(0, 1.58, 0),
            'scale': Vector3(0.08, 0.06, 0.08),
            'rotation': Vector3(0, 0, 0),
            'color': tunic
        })
        
        # ===== TORSO - TÚNICA DE ARQUEIRO =====
        # Parte superior do peito
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0, 1.4, 0),
            'scale': Vector3(0.2, 0.16, 0.13),
            'color': tunic
        })
        # Parte média
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0, 1.2, 0),
            'scale': Vector3(0.22, 0.18, 0.14),
            'color': tunic
        })
        # Detalhes em sombra (costura)
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(0, 1.3, 0.13),
            'scale': Vector3(0.015, 0.3, 0.015),
            'rotation': Vector3(0, 0, 0),
            'color': tunic_shadow
        })
        # Parte inferior (mais larga)
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0, 1.0, 0),
            'scale': Vector3(0.23, 0.19, 0.15),
            'color': tunic
        })
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0, 0.82, 0),
            'scale': Vector3(0.24, 0.16, 0.15),
            'color': tunic_shadow
        })
        
        # ===== CINTO =====
        # Cinto principal
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(0, 0.95, 0),
            'scale': Vector3(0.24, 0.04, 0.16),
            'rotation': Vector3(radians(90), 0, 0),
            'color': belt_leather
        })
        # Fivela dourada
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0, 0.95, 0.15),
            'scale': Vector3(0.05, 0.06, 0.02),
            'color': belt_gold
        })
        
        # ===== BRAÇO ESQUERDO (segura arco) - ESTENDIDO =====
        # Ombro com manga da túnica
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(-0.26, 1.35, 0),
            'scale': Vector3(0.1, 0.1, 0.1),
            'color': tunic
        })
        
        # Manga curta
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(-0.32, 1.28, 0.08),
            'scale': Vector3(0.06, 0.12, 0.06),
            'rotation': Vector3(radians(45), 0, radians(25)),
            'color': tunic_shadow
        })
        
        # Braço superior (pele exposta)
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(-0.38, 1.24, 0.2),
            'scale': Vector3(0.052, 0.16, 0.052),
            'rotation': Vector3(radians(50), 0, radians(20)),
            'color': skin
        })
        
        # BRAÇADEIRA DE PROTEÇÃO (equipamento de arqueiro)
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(-0.42, 1.22, 0.3),
            'scale': Vector3(0.058, 0.12, 0.058),
            'rotation': Vector3(radians(55), 0, radians(18)),
            'color': bracer
        })
        # Detalhes da braçadeira (tiras)
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(-0.42, 1.24, 0.3),
            'scale': Vector3(0.06, 0.02, 0.06),
            'rotation': Vector3(radians(55), 0, radians(18)),
            'color': leather_dark
        })
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(-0.42, 1.2, 0.3),
            'scale': Vector3(0.06, 0.02, 0.06),
            'rotation': Vector3(radians(55), 0, radians(18)),
            'color': leather_dark
        })
        
        # Antebraço
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(-0.48, 1.18, 0.42),
            'scale': Vector3(0.045, 0.15, 0.045),
            'rotation': Vector3(radians(65), 0, radians(12)),
            'color': skin
        })
        
        # Mão esquerda (segurando arco)
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(-0.52, 1.14, 0.52),
            'scale': Vector3(0.065, 0.065, 0.065),
            'color': skin
        })
        
        # ===== BRAÇO DIREITO (puxa corda) - ANIMADO =====
        self.parts.append({
            'type': 'right_arm',
            'color': skin,
            'tunic_color': tunic,
            'tunic_shadow': tunic_shadow
        })
        
        # ===== PERNAS - CALÇAS DE COURO =====
        # Perna esquerda
        # Coxa
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(-0.09, 0.58, 0),
            'scale': Vector3(0.09, 0.28, 0.09),
            'rotation': Vector3(0, 0, 0),
            'color': leather_pants
        })
        # Joelheira (reforço)
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(-0.09, 0.42, 0),
            'scale': Vector3(0.095, 0.08, 0.095),
            'color': leather_dark
        })
        # Canela
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(-0.09, 0.22, 0),
            'scale': Vector3(0.08, 0.22, 0.08),
            'rotation': Vector3(0, 0, 0),
            'color': leather_pants
        })
        
        # Perna direita
        # Coxa
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(0.09, 0.58, 0),
            'scale': Vector3(0.09, 0.28, 0.09),
            'rotation': Vector3(0, 0, 0),
            'color': leather_pants
        })
        # Joelheira
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0.09, 0.42, 0),
            'scale': Vector3(0.095, 0.08, 0.095),
            'color': leather_dark
        })
        # Canela
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(0.09, 0.22, 0),
            'scale': Vector3(0.08, 0.22, 0.08),
            'rotation': Vector3(0, 0, 0),
            'color': leather_pants
        })
        
        # ===== BOTAS ROBUSTAS =====
        # Bota esquerda
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(-0.09, 0.06, 0.09),
            'scale': Vector3(0.11, 0.06, 0.14),
            'color': boots
        })
        # Detalhe da bota (topo)
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(-0.09, 0.1, 0.04),
            'scale': Vector3(0.088, 0.04, 0.088),
            'rotation': Vector3(0, 0, 0),
            'color': leather_dark
        })
        
        # Bota direita
        self.parts.append({
            'type': 'sphere',
            'offset': Vector3(0.09, 0.06, 0.09),
            'scale': Vector3(0.11, 0.06, 0.14),
            'color': boots
        })
        # Detalhe da bota (topo)
        self.parts.append({
            'type': 'cylinder',
            'offset': Vector3(0.09, 0.1, 0.04),
            'scale': Vector3(0.088, 0.04, 0.088),
            'rotation': Vector3(0, 0, 0),
            'color': leather_dark
        })
    
    def animate_pull(self, progress):
        """Anima o movimento de puxar a corda do arco"""
        self.arm_pull = progress
    
    def get_arrow_position(self):
        """Retorna posição de onde a flecha sai (mão direita)"""
        pull_offset = 0.28 * self.arm_pull
        
        return self.position + Vector3(
            0.38 - pull_offset,
            1.32,
            -0.05
        )
    
    def draw(self, shader):
        """Desenha o arqueiro parte por parte"""
        
        for part in self.parts:
            if part['type'] == 'right_arm':
                self._draw_right_arm(shader, part['color'], 
                                    part['tunic_color'], 
                                    part['tunic_shadow'])
                continue
            
            mesh = self.sphere_mesh if part['type'] == 'sphere' else self.cylinder_mesh
            
            offset = part['offset']
            world_pos = self.position + offset
            
            T = Matrix4.translation(world_pos.x, world_pos.y, world_pos.z)
            
            if 'rotation' in part:
                rot = part['rotation']
                Rx = Matrix4.rotation_x(rot.x)
                Ry = Matrix4.rotation_y(rot.y)
                Rz = Matrix4.rotation_z(rot.z)
                R = Rz * Ry * Rx
            else:
                R = Matrix4.identity()
            
            scale = part['scale']
            S = Matrix4.scale(scale.x, scale.y, scale.z)
            
            model = T * R * S
            
            shader.set_mat4('model', model)
            shader.set_vec3('objectColor', *part['color'])
            
            mesh.draw()
    
    def _draw_right_arm(self, shader, skin_color, tunic_color, tunic_shadow):
        """Desenha braço direito com animação de puxar corda"""
        pull = self.arm_pull
        
        # Ombro com manga
        shoulder_pos = self.position + Vector3(0.26, 1.35, 0)
        T = Matrix4.translation(shoulder_pos.x, shoulder_pos.y, shoulder_pos.z)
        S = Matrix4.scale(0.1, 0.1, 0.1)
        shader.set_mat4('model', T * S)
        shader.set_vec3('objectColor', *tunic_color)
        self.sphere_mesh.draw()
        
        # Manga curta
        arm_angle = -pull * radians(50)
        sleeve_pos = self.position + Vector3(
            0.32 - 0.08 * pull,
            1.3 - 0.03 * pull,
            -0.08 * pull
        )
        T = Matrix4.translation(sleeve_pos.x, sleeve_pos.y, sleeve_pos.z)
        R = Matrix4.rotation_z(arm_angle * 0.8)
        S = Matrix4.scale(0.06, 0.1, 0.06)
        shader.set_mat4('model', T * R * S)
        shader.set_vec3('objectColor', *tunic_shadow)
        self.cylinder_mesh.draw()
        
        # Braço superior (pele)
        upper_pos = self.position + Vector3(
            0.38 - 0.12 * pull,
            1.27 - 0.06 * pull,
            -0.12 * pull
        )
        T = Matrix4.translation(upper_pos.x, upper_pos.y, upper_pos.z)
        R = Matrix4.rotation_z(arm_angle)
        S = Matrix4.scale(0.052, 0.18, 0.052)
        shader.set_mat4('model', T * R * S)
        shader.set_vec3('objectColor', *skin_color)
        self.cylinder_mesh.draw()
        
        # Antebraço
        forearm_pos = self.position + Vector3(
            0.42 - 0.18 * pull,
            1.22 - 0.04 * pull,
            -0.16 * pull
        )
        T = Matrix4.translation(forearm_pos.x, forearm_pos.y, forearm_pos.z)
        R = Matrix4.rotation_z(arm_angle * 0.6)
        S = Matrix4.scale(0.045, 0.16, 0.045)
        shader.set_mat4('model', T * R * S)
        shader.set_vec3('objectColor', *skin_color)
        self.cylinder_mesh.draw()
        
        # Mão direita (puxa corda)
        hand_pos = self.get_arrow_position()
        T = Matrix4.translation(hand_pos.x, hand_pos.y, hand_pos.z)
        S = Matrix4.scale(0.065, 0.065, 0.065)
        shader.set_mat4('model', T * S)
        shader.set_vec3('objectColor', *skin_color)
        self.sphere_mesh.draw()
        
        # Dedos da mão (segurando corda)
        if pull > 0.1:
            finger_pos = hand_pos + Vector3(0.04, 0, -0.02)
            T = Matrix4.translation(finger_pos.x, finger_pos.y, finger_pos.z)
            S = Matrix4.scale(0.035, 0.015, 0.015)
            shader.set_mat4('model', T * S)
            shader.set_vec3('objectColor', *skin_color)
            self.sphere_mesh.draw()


class Bow:
    """ARCO MEDIEVAL - equipamento do arqueiro"""
    
    def __init__(self):
        self.mesh = create_cylinder(1.0, 2.0, 16)
        self.sphere_mesh = create_sphere(1.0, 16, 12)
        
        self.wood_color = (0.4, 0.25, 0.1)
        self.string_color = (0.9, 0.9, 0.85)
        self.grip_color = (0.3, 0.18, 0.08)
    
    def draw(self, shader, holder_pos, pull_amount=0.0):
        """Desenha arco na mão esquerda do arqueiro"""
        
        # Posição do arco (mão esquerda)
        bow_pos = holder_pos + Vector3(-0.52, 1.14, 0.52)
        
        # Arco superior
        T = Matrix4.translation(bow_pos.x, bow_pos.y + 0.5, bow_pos.z)
        R = Matrix4.rotation_z(radians(15)) * Matrix4.rotation_x(radians(70))
        S = Matrix4.scale(0.018, 0.6, 0.018)
        shader.set_mat4('model', T * R * S)
        shader.set_vec3('objectColor', *self.wood_color)
        self.mesh.draw()
        
        # Arco inferior
        T = Matrix4.translation(bow_pos.x, bow_pos.y - 0.5, bow_pos.z)
        R = Matrix4.rotation_z(radians(-15)) * Matrix4.rotation_x(radians(70))
        S = Matrix4.scale(0.018, 0.6, 0.018)
        shader.set_mat4('model', T * R * S)
        shader.set_vec3('objectColor', *self.wood_color)
        self.mesh.draw()
        
        # Empunhadura (grip)
        T = Matrix4.translation(bow_pos.x, bow_pos.y, bow_pos.z)
        R = Matrix4.rotation_x(radians(70))
        S = Matrix4.scale(0.035, 0.15, 0.035)
        shader.set_mat4('model', T * R * S)
        shader.set_vec3('objectColor', *self.grip_color)
        self.mesh.draw()
        
        # Corda do arco (muito fina)
        string_pull = pull_amount * 0.15
        T = Matrix4.translation(
            bow_pos.x - string_pull,
            bow_pos.y,
            bow_pos.z
        )
        R = Matrix4.rotation_x(radians(70))
        S = Matrix4.scale(0.004, 1.3, 0.004)
        shader.set_mat4('model', T * R * S)
        shader.set_vec3('objectColor', *self.string_color)
        self.mesh.draw()


class Arrow:
    """Flecha medieval detalhada"""
    
    def __init__(self, position, direction):
        self.position = position
        self.direction = direction.normalize()
        self.velocity = Vector3.zero()
        
        # Meshes
        self.tip_mesh = create_cone(0.025, 0.1, 12)
        self.shaft_mesh = create_cylinder(0.012, 0.6, 12)
        self.feather_mesh = create_cone(0.04, 0.08, 8)
        
        # Cores mais realistas
        self.tip_color = (0.7, 0.7, 0.75)     # Metal brilhante
        self.shaft_color = (0.55, 0.35, 0.15)  # Madeira clara
        self.feather_color = (0.8, 0.15, 0.15) # Penas vermelhas
    
    def get_rotation_to_direction(self):
        """Alinha flecha com direção de voo"""
        up = Vector3.up()
        if abs(self.direction.dot(up)) > 0.99:
            up = Vector3(1, 0, 0)
        
        right = up.cross(self.direction).normalize()
        new_up = self.direction.cross(right).normalize()
        
        m = Matrix4.identity()
        m.data[0, :3] = [right.x, right.y, right.z]
        m.data[1, :3] = [new_up.x, new_up.y, new_up.z]
        m.data[2, :3] = [self.direction.x, self.direction.y, self.direction.z]
        
        return m
    
    def draw(self, shader):
        """Desenha flecha completa"""
        T = Matrix4.translation(self.position.x, self.position.y, self.position.z)
        R = self.get_rotation_to_direction()
        base = T * R
        
        # Ponta de metal
        tip_offset = Matrix4.translation(0, 0, 0.3)
        shader.set_mat4('model', base * tip_offset)
        shader.set_vec3('objectColor', *self.tip_color)
        self.tip_mesh.draw()
        
        # Haste de madeira
        shader.set_mat4('model', base)
        shader.set_vec3('objectColor', *self.shaft_color)
        self.shaft_mesh.draw()
        
        # Penas estabilizadoras (3 penas)
        for i in range(3):
            angle = radians(120 * i)
            feather_rot = Matrix4.rotation_z(angle)
            feather_pos = Matrix4.translation(0, 0.03, -0.28)
            feather_scale = Matrix4.scale(1, 0.3, 1)
            
            shader.set_mat4('model', base * feather_rot * feather_pos * feather_scale)
            shader.set_vec3('objectColor', *self.feather_color)
            self.feather_mesh.draw()


class Target:
    """Alvo de tiro profissional"""
    
    def __init__(self, position, radius=1.2):
        self.position = position
        self.radius = radius
        self.mesh = create_sphere(1.0, 32, 24)
        self.stand_mesh = create_cylinder(1.0, 2.0, 16)
        
        # Cores do alvo (padrão olímpico)
        self.rings = [
            {'scale': 1.00, 'color': (1.0, 1.0, 1.0)},     # Branco externo
            {'scale': 0.85, 'color': (0.15, 0.15, 0.15)},  # Preto
            {'scale': 0.70, 'color': (0.25, 0.5, 0.95)},   # Azul vivo
            {'scale': 0.55, 'color': (0.95, 0.25, 0.25)},  # Vermelho vivo
            {'scale': 0.40, 'color': (1.0, 0.95, 0.3)},    # Amarelo ouro
            {'scale': 0.25, 'color': (1.0, 0.85, 0.1)},    # Centro dourado
        ]
        
        self.wood_color = (0.45, 0.3, 0.15)
    
    def get_score(self, hit_point):
        """Calcula pontuação baseado na distância"""
        dist = (hit_point - self.position).length()
        
        if dist < self.radius * 0.25:
            return 10  # Ouro
        elif dist < self.radius * 0.40:
            return 9   # Amarelo
        elif dist < self.radius * 0.55:
            return 8   # Vermelho
        elif dist < self.radius * 0.70:
            return 7   # Azul
        elif dist < self.radius * 0.85:
            return 6   # Preto
        elif dist < self.radius:
            return 5   # Branco
        return 0
    
    def draw(self, shader):
        """Desenha alvo com suporte"""
        
        # Suporte de madeira (tripé)
        for i in range(3):
            angle = radians(120 * i)
            leg_x = math.cos(angle) * 0.8
            leg_z = math.sin(angle) * 0.8
            
            T = Matrix4.translation(
                self.position.x + leg_x,
                self.position.y - 0.65,
                self.position.z + leg_z
            )
            R = Matrix4.rotation_x(radians(20)) * Matrix4.rotation_y(angle)
            S = Matrix4.scale(0.06, 0.7, 0.06)
            
            shader.set_mat4('model', T * R * S)
            shader.set_vec3('objectColor', *self.wood_color)
            self.stand_mesh.draw()
        
        # Barra horizontal
        T = Matrix4.translation(self.position.x, self.position.y, self.position.z)
        R = Matrix4.rotation_x(radians(90))
        S = Matrix4.scale(0.05, 0.3, 0.05)
        shader.set_mat4('model', T * R * S)
        shader.set_vec3('objectColor', *self.wood_color)
        self.stand_mesh.draw()
        
        # Anéis do alvo (de fora para dentro)
        for i, ring in enumerate(self.rings):
            offset = Vector3(0, 0, i * 0.008)
            pos = self.position + offset
            
            T = Matrix4.translation(pos.x, pos.y, pos.z)
            scale = ring['scale'] * self.radius
            S = Matrix4.scale(scale, scale, 0.06)
            
            shader.set_mat4('model', T * S)
            shader.set_vec3('objectColor', *ring['color'])
            self.mesh.draw()


class ForestGround:
    """Chão de floresta com grama e terra"""
    
    def __init__(self, size=50.0):
        self.mesh = create_plane(size)
        
        # Cor de grama de floresta
        self.grass_color = (0.25, 0.45, 0.25)
    
    def draw(self, shader):
        shader.set_mat4('model', Matrix4.identity())
        shader.set_vec3('objectColor', *self.grass_color)
        self.mesh.draw()


class Tree:
    """Árvore para ambiente de floresta"""
    
    def __init__(self, position, height=5.0, trunk_radius=0.3):
        self.position = position
        self.height = height
        self.trunk_radius = trunk_radius
        
        self.trunk_mesh = create_cylinder(1.0, 2.0, 12)
        self.foliage_mesh = create_sphere(1.0, 16, 12)
        
        # Cores naturais
        self.bark_color = (0.25, 0.15, 0.08)
        self.leaves_color = (0.15, 0.4, 0.15)
        self.leaves_dark = (0.1, 0.3, 0.1)
    
    def draw(self, shader):
        """Desenha árvore"""
        
        # Tronco
        trunk_pos = self.position + Vector3(0, self.height / 2, 0)
        T = Matrix4.translation(trunk_pos.x, trunk_pos.y, trunk_pos.z)
        S = Matrix4.scale(self.trunk_radius, self.height / 2, self.trunk_radius)
        
        shader.set_mat4('model', T * S)
        shader.set_vec3('objectColor', *self.bark_color)
        self.trunk_mesh.draw()
        
        # Copa (3 camadas de folhagem)
        foliage_y = self.position.y + self.height
        
        # Camada inferior
        T = Matrix4.translation(self.position.x, foliage_y, self.position.z)
        S = Matrix4.scale(2.0, 1.8, 2.0)
        shader.set_mat4('model', T * S)
        shader.set_vec3('objectColor', *self.leaves_dark)
        self.foliage_mesh.draw()
        
        # Camada média
        T = Matrix4.translation(self.position.x, foliage_y + 0.8, self.position.z)
        S = Matrix4.scale(1.7, 1.6, 1.7)
        shader.set_mat4('model', T * S)
        shader.set_vec3('objectColor', *self.leaves_color)
        self.foliage_mesh.draw()
        
        # Camada superior
        T = Matrix4.translation(self.position.x, foliage_y + 1.5, self.position.z)
        S = Matrix4.scale(1.3, 1.3, 1.3)
        shader.set_mat4('model', T * S)
        shader.set_vec3('objectColor', *self.leaves_color)
        self.foliage_mesh.draw()


class Rock:
    """Pedra/rocha para decoração da floresta"""
    
    def __init__(self, position, size=0.5):
        self.position = position
        self.size = size
        self.mesh = create_sphere(1.0, 12, 8)
        
        self.color = (0.4, 0.4, 0.45)
        self.moss_color = (0.2, 0.35, 0.2)
    
    def draw(self, shader):
        """Desenha pedra com musgo"""
        
        # Rocha principal (irregular)
        T = Matrix4.translation(self.position.x, self.position.y, self.position.z)
        S = Matrix4.scale(self.size, self.size * 0.6, self.size * 0.8)
        
        shader.set_mat4('model', T * S)
        shader.set_vec3('objectColor', *self.color)
        self.mesh.draw()
        
        # Musgo no topo
        moss_pos = self.position + Vector3(0, self.size * 0.5, 0)
        T = Matrix4.translation(moss_pos.x, moss_pos.y, moss_pos.z)
        S = Matrix4.scale(self.size * 0.7, self.size * 0.2, self.size * 0.6)
        
        shader.set_mat4('model', T * S)
        shader.set_vec3('objectColor', *self.moss_color)
        self.mesh.draw()


# Manter compatibilidade
Ground = ForestGround