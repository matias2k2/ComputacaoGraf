"""
src/main.py - VERSÃO MELHORADA
SIMULAÇÃO 3D DE TIRO COM ARCO EM FLORESTA
Arqueiro Medieval em ambiente de floresta realista
"""

import sys
import pygame
from pygame.locals import *
import OpenGL.GL as gl
from pathlib import Path
import random

sys.path.insert(0, str(Path(__file__).parent))

from core.math3d import Vector3, radians
from rendering.camera import ThirdPersonCamera
from rendering.shader import Shader
from objects.models import Human, Bow, Arrow, Target, ForestGround, Tree, Rock
from physics.projectile import ArrowLauncher, ProjectilePhysics
from physics.collision import CollisionDetector


# Shaders com melhor iluminação
VERTEX_SHADER = """
#version 330 core
layout (location = 0) in vec3 aPos;
layout (location = 1) in vec3 aNormal;

uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;

out vec3 FragPos;
out vec3 Normal;

void main()
{
    FragPos = vec3(model * vec4(aPos, 1.0));
    Normal = mat3(transpose(inverse(model))) * aNormal;
    gl_Position = projection * view * vec4(FragPos, 1.0);
}
"""

FRAGMENT_SHADER = """
#version 330 core
in vec3 FragPos;
in vec3 Normal;
out vec4 FragColor;

uniform vec3 objectColor;
uniform vec3 lightColor;
uniform vec3 lightPos;
uniform vec3 viewPos;
uniform float ambientStrength;
uniform float diffuseStrength;
uniform float specularStrength;
uniform int shininess;

void main()
{
    // Iluminação ambiente (luz da floresta)
    vec3 ambient = ambientStrength * lightColor;
    
    // Difusa (luz do sol através das árvores)
    vec3 norm = normalize(Normal);
    vec3 lightDir = normalize(lightPos - FragPos);
    float diff = max(dot(norm, lightDir), 0.0);
    vec3 diffuse = diffuseStrength * diff * lightColor;
    
    // Especular suave (natural)
    vec3 viewDir = normalize(viewPos - FragPos);
    vec3 reflectDir = reflect(-lightDir, norm);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);
    vec3 specular = specularStrength * spec * lightColor;
    
    // Luz ambiente adicional de baixo (reflexão do chão)
    vec3 groundReflection = vec3(0.05, 0.08, 0.05);
    
    vec3 result = (ambient + diffuse + specular + groundReflection) * objectColor;
    FragColor = vec4(result, 1.0);
}
"""


class ForestArcheryGame:
    """
    🌲 JOGO DE TIRO COM ARCO NA FLORESTA 🏹
    
    Arqueiro medieval em ambiente de floresta realista
    """
    
    def __init__(self, width=1600, height=900):
        self.width = width
        self.height = height
        self.running = True
        
        # Inicializar Pygame
        pygame.init()
        pygame.display.set_mode((width, height), DOUBLEBUF | OPENGL)
        pygame.display.set_caption("🌲 Forest Archery 3D - Medieval Archer Simulator")
        
        # OpenGL
        self._setup_opengl()
        
        # Shader
        self.shader = Shader(VERTEX_SHADER, FRAGMENT_SHADER)
        
        # Câmara (terceira pessoa, atrás do arqueiro)
        self.camera = ThirdPersonCamera(
            target=Vector3(0, 1.6, 0),
            distance=7.0,
            height=2.8,
            angle_horizontal=180.0,
            angle_vertical=18.0,
            fov=65.0,
            aspect=width/height
        )
        
        # CRIAR CENA DE FLORESTA
        print("\n" + "="*70)
        print("🌲 CRIANDO AMBIENTE DE FLORESTA MEDIEVAL 🌲")
        print("="*70)
        
        # Chão de floresta
        print("✅ Grama de floresta criada")
        self.ground = ForestGround(size=80.0)
        
        # Arqueiro (jogador)
        print("✅ Arqueiro medieval criado")
        self.archer = Human(Vector3(0, 0, 0))
        
        # Arco do arqueiro
        print("✅ Arco medieval equipado")
        self.bow = Bow()
        
        # Alvo
        print("✅ Alvo de tiro posicionado")
        self.target = Target(
            position=Vector3(0, 1.5, -18),
            radius=1.3
        )
        
        # Árvores da floresta (distribuição natural)
        print("✅ Plantando árvores...")
        self.trees = self._create_forest()
        
        # Pedras e rochas
        print("✅ Adicionando rochas...")
        self.rocks = self._create_rocks()
        
        # Iluminação da floresta (luz do sol filtrada)
        self.light_pos = Vector3(12, 20, 8)
        self.light_color = (1.0, 0.98, 0.9)  # Luz do sol quente
        
        # Física e controles
        self.physics = ProjectilePhysics(gravity=9.8)
        self.launcher = ArrowLauncher(
            min_speed=18.0,
            max_speed=38.0,
            charge_time=2.5
        )
        self.collision = CollisionDetector()
        
        # Estado do jogo
        self.arrows = []
        self.score = 0
        self.shots = 0
        self.max_shots = 10
        self.best_score = 0
        
        # Tempo
        self.clock = pygame.time.Clock()
        self.fps = 60
        self.dt = 0.0
        self.total_time = 0.0
        
        # UI
        self.font_large = pygame.font.Font(None, 64)
        self.font = pygame.font.Font(None, 42)
        self.font_small = pygame.font.Font(None, 32)
        
        print("\n" + "="*70)
        print("🎯 FLORESTA PRONTA PARA TREINO DE ARQUERIA!")
        print("="*70)
        print("\n📋 CONTROLES:")
        print("  [ESPAÇO]  - Segurar para carregar, soltar para atirar")
        print("  [← →]     - Rotacionar câmara horizontalmente")
        print("  [↑ ↓]     - Rotacionar câmara verticalmente")
        print("  [+/-]     - Zoom da câmara")
        print("  [R]       - Reiniciar partida")
        print("  [ESC]     - Sair")
        print("\n💡 PONTUAÇÃO:")
        print("  Centro Dourado (10pts) → Amarelo (9pts) → Vermelho (8-7pts)")
        print("  Azul (7-6pts) → Preto (6-5pts) → Branco (5pts)")
        print("\n🎮 Você é um arqueiro medieval treinando na floresta!")
        print("="*70 + "\n")
    
    def _setup_opengl(self):
        """Configurar OpenGL com cores de floresta"""
        # Céu de floresta (azul suave com névoa)
        gl.glClearColor(0.6, 0.75, 0.85, 1.0)
        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glEnable(gl.GL_CULL_FACE)
        gl.glCullFace(gl.GL_BACK)
        
        # Névoa para profundidade
        gl.glEnable(gl.GL_FOG)
        gl.glFogi(gl.GL_FOG_MODE, gl.GL_LINEAR)
        gl.glFogfv(gl.GL_FOG_COLOR, [0.6, 0.75, 0.85, 1.0])
        gl.glFogf(gl.GL_FOG_START, 30.0)
        gl.glFogf(gl.GL_FOG_END, 60.0)
        
        gl.glViewport(0, 0, self.width, self.height)
    
    def _create_forest(self):
        """Criar floresta com árvores distribuídas naturalmente"""
        trees = []
        
        # Árvores nos lados (corredor para atirar)
        positions = [
            # Lado esquerdo
            (-8, 0, -5), (-10, 0, -10), (-12, 0, -15), (-9, 0, -20),
            (-7, 0, -8), (-11, 0, -18), (-13, 0, -12),
            # Lado direito
            (8, 0, -5), (10, 0, -10), (12, 0, -15), (9, 0, -20),
            (7, 0, -8), (11, 0, -18), (13, 0, -12),
            # Atrás do arqueiro
            (-6, 0, 3), (6, 0, 3), (0, 0, 5), (-4, 0, 6), (4, 0, 6),
            # Atrás do alvo (pano de fundo)
            (-8, 0, -25), (0, 0, -27), (8, 0, -25),
        ]
        
        for pos in positions:
            height = random.uniform(4.5, 7.0)
            radius = random.uniform(0.25, 0.4)
            trees.append(Tree(Vector3(*pos), height, radius))
        
        return trees
    
    def _create_rocks(self):
        """Criar pedras e rochas para decoração"""
        rocks = []
        
        positions = [
            (-3, 0.2, -3), (4, 0.15, -6), (-5, 0.25, -12),
            (6, 0.2, -14), (-2, 0.18, -9), (3, 0.22, -16),
            (-7, 0.2, 2), (5, 0.15, 1),
        ]
        
        for pos in positions:
            size = random.uniform(0.4, 0.8)
            rocks.append(Rock(Vector3(*pos), size))
        
        return rocks
    
    def handle_input(self):
        """Processar entrada do jogador"""
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.running = False
                elif event.key == K_SPACE and self.shots < self.max_shots:
                    self.launcher.start_charging()
                    print("\n⚡ Carregando arco...")
                elif event.key == K_r:
                    self.reset()
            
            elif event.type == KEYUP:
                if event.key == K_SPACE and self.launcher.charging:
                    self.shoot()
        
        # Controles contínuos
        keys = pygame.key.get_pressed()
        camera_speed = 90.0 * self.dt
        zoom_speed = 3.0 * self.dt
        
        if keys[K_LEFT]:
            self.camera.rotate_horizontal(-camera_speed)
        if keys[K_RIGHT]:
            self.camera.rotate_horizontal(camera_speed)
        if keys[K_UP]:
            self.camera.rotate_vertical(camera_speed)
        if keys[K_DOWN]:
            self.camera.rotate_vertical(-camera_speed)
        if keys[K_EQUALS] or keys[K_PLUS]:
            self.camera.zoom(-zoom_speed)
        if keys[K_MINUS]:
            self.camera.zoom(zoom_speed)
    
    def shoot(self):
        """Disparar flecha"""
        launch_pos = self.archer.get_arrow_position()
        direction = (self.target.position - launch_pos).normalize()
        
        arrow_visual = Arrow(launch_pos, direction)
        arrow_physics = self.launcher.release(launch_pos, direction)
        
        if arrow_physics:
            arrow_visual.physics_arrow = arrow_physics
            self.arrows.append(arrow_visual)
            self.shots += 1
            
            speed = arrow_physics.velocity.length()
            charge_pct = self.launcher.charge_progress * 100
            
            print(f"\n🏹 FLECHA #{self.shots} DISPARADA!")
            print(f"   💨 Velocidade: {speed:.1f} m/s")
            print(f"   ⚡ Carga: {charge_pct:.0f}%")
            print(f"   📊 Flechas restantes: {self.max_shots - self.shots}")
    
    def update(self):
        """Atualizar lógica do jogo"""
        self.total_time += self.dt
        
        # Atualizar animação do arqueiro
        if self.launcher.charging:
            self.launcher.update_charge(self.dt)
            self.archer.animate_pull(self.launcher.charge_progress)
        else:
            self.archer.animate_pull(0.0)
        
        # Atualizar flechas
        for arrow in self.arrows[:]:
            if hasattr(arrow, 'physics_arrow'):
                still_flying = arrow.physics_arrow.update(self.dt)
                
                # Sincronizar visual
                arrow.position = arrow.physics_arrow.position
                arrow.direction = arrow.physics_arrow.direction
                
                # Colisão com alvo
                if still_flying:
                    hit, dist = self.collision.arrow_target(
                        arrow.position,
                        self.target.position,
                        self.target.radius
                    )
                    
                    if hit:
                        points = self.target.get_score(arrow.position)
                        self.score += points
                        arrow.physics_arrow.stop()
                        
                        # Feedback de pontuação
                        if points == 10:
                            msg = "🎯 PERFEITO! CENTRO DOURADO!"
                        elif points >= 9:
                            msg = "⭐ EXCELENTE! Amarelo!"
                        elif points >= 7:
                            msg = "✨ ÓTIMO! Zona vermelha!"
                        elif points >= 5:
                            msg = "👍 BOM! No alvo!"
                        else:
                            msg = "📍 Acertou!"
                        
                        print(f"\n{msg}")
                        print(f"   🎯 Pontos: +{points}")
                        print(f"   📏 Distância do centro: {dist:.2f}m")
                        print(f"   📊 PONTUAÇÃO TOTAL: {self.score}")
                        
                        if self.score > self.best_score:
                            self.best_score = self.score
                            print(f"   🏆 NOVO RECORDE PESSOAL!")
                
                # Remover flechas que caíram
                if not still_flying and arrow.position.y <= 0.1:
                    self.arrows.remove(arrow)
                    print("   ↓ Flecha caiu no chão")
        
        # Atualizar câmara
        self.camera.follow(self.archer.position + Vector3(0, 1.6, 0))
    
    def render(self):
        """Renderizar cena da floresta"""
        gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
        
        self.shader.use()
        
        # Matrizes
        self.shader.set_mat4('view', self.camera.get_view_matrix())
        self.shader.set_mat4('projection', self.camera.get_projection_matrix())
        
        # Iluminação da floresta
        self.shader.set_vec3('lightPos', self.light_pos)
        self.shader.set_vec3('lightColor', *self.light_color)
        self.shader.set_vec3('viewPos', self.camera.position)
        self.shader.set_float('ambientStrength', 0.5)   # Luz ambiente da floresta
        self.shader.set_float('diffuseStrength', 0.7)
        self.shader.set_float('specularStrength', 0.2)  # Especular suave
        self.shader.set_int('shininess', 16)
        
        # RENDERIZAR CENA
        # 1. Chão de floresta
        self.ground.draw(self.shader)
        
        # 2. Árvores
        for tree in self.trees:
            tree.draw(self.shader)
        
        # 3. Rochas
        for rock in self.rocks:
            rock.draw(self.shader)
        
        # 4. Alvo
        self.target.draw(self.shader)
        
        # 5. Arqueiro (personagem principal)
        self.archer.draw(self.shader)
        
        # 6. Arco na mão do arqueiro
        self.bow.draw(self.shader, self.archer.position, self.archer.arm_pull)
        
        # 7. Flechas em voo
        for arrow in self.arrows:
            arrow.draw(self.shader)
        
        # UI 2D
        self.draw_ui()
        
        pygame.display.flip()
    
    def draw_ui(self):
        """Interface gráfica"""
        gl.glDisable(gl.GL_DEPTH_TEST)
        
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        gl.glOrtho(0, self.width, self.height, 0, -1, 1)
        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        
        # Painel de pontuação (canto superior esquerdo)
        score_surf = self.font_large.render(f"🎯 {self.score}", True, (255, 215, 0))
        self._draw_surface(score_surf, 30, 20)
        
        # Recorde
        if self.best_score > 0:
            record_surf = self.font_small.render(f"🏆 Recorde: {self.best_score}", True, (255, 180, 0))
            self._draw_surface(record_surf, 30, 85)
        
        # Flechas restantes
        arrows_left = self.max_shots - self.shots
        arrows_color = (100, 255, 100) if arrows_left > 3 else (255, 100, 100)
        arrows_surf = self.font.render(f"🏹 Flechas: {arrows_left}/{self.max_shots}", True, arrows_color)
        self._draw_surface(arrows_surf, self.width - 280, 30)
        
        # Barra de carga (centro inferior)
        if self.launcher.charging:
            self._draw_charge_bar()
        
        # Game Over
        if self.shots >= self.max_shots and len(self.arrows) == 0:
            # Fundo semi-transparente
            self._draw_overlay()
            
            # Mensagem final
            final_msg = "🎊 PARTIDA CONCLUÍDA! 🎊" if self.score >= 70 else "PARTIDA FINALIZADA"
            final_surf = self.font_large.render(final_msg, True, (255, 215, 0))
            
            score_surf = self.font.render(f"Pontuação Final: {self.score} pontos", True, (255, 255, 255))
            
            avg = self.score / self.max_shots
            avg_surf = self.font_small.render(f"Média por flecha: {avg:.1f} pts", True, (200, 200, 200))
            
            restart_surf = self.font.render("Pressione [R] para nova partida", True, (150, 255, 150))
            
            self._draw_surface(final_surf, self.width//2 - 300, self.height//2 - 100)
            self._draw_surface(score_surf, self.width//2 - 200, self.height//2 - 20)
            self._draw_surface(avg_surf, self.width//2 - 180, self.height//2 + 25)
            self._draw_surface(restart_surf, self.width//2 - 280, self.height//2 + 80)
        
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glEnable(gl.GL_DEPTH_TEST)
    
    def _draw_surface(self, surface, x, y):
        """Desenhar surface pygame"""
        data = pygame.image.tostring(surface, "RGBA", True)
        w, h = surface.get_size()
        gl.glRasterPos2i(x, y + h)
        gl.glDrawPixels(w, h, gl.GL_RGBA, gl.GL_UNSIGNED_BYTE, data)
    
    def _draw_charge_bar(self):
        """Barra de carregamento do arco"""
        progress = self.launcher.charge_progress
        
        bar_w = 500
        bar_h = 50
        bar_x = self.width // 2 - bar_w // 2
        bar_y = self.height - 120
        
        # Sombra
        gl.glColor4f(0.0, 0.0, 0.0, 0.3)
        gl.glBegin(gl.GL_QUADS)
        gl.glVertex2f(bar_x + 4, bar_y + 4)
        gl.glVertex2f(bar_x + bar_w + 4, bar_y + 4)
        gl.glVertex2f(bar_x + bar_w + 4, bar_y + bar_h + 4)
        gl.glVertex2f(bar_x + 4, bar_y + bar_h + 4)
        gl.glEnd()
        
        # Fundo
        gl.glColor3f(0.15, 0.15, 0.15)
        gl.glBegin(gl.GL_QUADS)
        gl.glVertex2f(bar_x, bar_y)
        gl.glVertex2f(bar_x + bar_w, bar_y)
        gl.glVertex2f(bar_x + bar_w, bar_y + bar_h)
        gl.glVertex2f(bar_x, bar_y + bar_h)
        gl.glEnd()
        
        # Progresso (gradiente verde -> amarelo -> vermelho)
        prog_w = bar_w * progress
        
        if progress < 0.5:
            r = progress * 2
            g = 1.0
        else:
            r = 1.0
            g = 2.0 - progress * 2
        
        gl.glBegin(gl.GL_QUADS)
        gl.glColor3f(0.2, 0.8, 0.2)
        gl.glVertex2f(bar_x, bar_y)
        gl.glColor3f(r, g, 0.1)
        gl.glVertex2f(bar_x + prog_w, bar_y)
        gl.glColor3f(r, g, 0.1)
        gl.glVertex2f(bar_x + prog_w, bar_y + bar_h)
        gl.glColor3f(0.2, 0.8, 0.2)
        gl.glVertex2f(bar_x, bar_y + bar_h)
        gl.glEnd()
        
        # Borda
        gl.glColor3f(1, 1, 1)
        gl.glLineWidth(4)
        gl.glBegin(gl.GL_LINE_LOOP)
        gl.glVertex2f(bar_x, bar_y)
        gl.glVertex2f(bar_x + bar_w, bar_y)
        gl.glVertex2f(bar_x + bar_w, bar_y + bar_h)
        gl.glVertex2f(bar_x, bar_y + bar_h)
        gl.glEnd()
        
        gl.glColor3f(1, 1, 1)
    
    def _draw_overlay(self):
        """Overlay escuro para game over"""
        gl.glEnable(gl.GL_BLEND)
        gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
        
        gl.glColor4f(0.0, 0.0, 0.0, 0.6)
        gl.glBegin(gl.GL_QUADS)
        gl.glVertex2f(0, 0)
        gl.glVertex2f(self.width, 0)
        gl.glVertex2f(self.width, self.height)
        gl.glVertex2f(0, self.height)
        gl.glEnd()
        
        gl.glDisable(gl.GL_BLEND)
        gl.glColor3f(1, 1, 1)
    
    def reset(self):
        """Reiniciar partida"""
        self.arrows.clear()
        self.score = 0
        self.shots = 0
        self.launcher.cancel()
        self.total_time = 0.0
        
        print("\n" + "="*70)
        print("🔄 NOVA PARTIDA INICIADA!")
        print("="*70 + "\n")
    
    def run(self):
        """Loop principal do jogo"""
        while self.running:
            self.dt = self.clock.tick(self.fps) / 1000.0
            
            self.handle_input()
            self.update()
            self.render()
        
        pygame.quit()
        
        print("\n" + "="*70)
        print("👋 Obrigado por jogar Forest Archery 3D!")
        if self.best_score > 0:
            print(f"🏆 Seu melhor resultado: {self.best_score} pontos")
        print("="*70 + "\n")


def main():
    """Executar jogo"""
    try:
        game = ForestArcheryGame(1600, 900)
        game.run()
    except Exception as e:
        print(f"\n❌ ERRO: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()


if __name__ == "__main__":
    main()