import pygame
import sys
import os
import math
import random
from dotenv import load_dotenv

load_dotenv()
pygame.init()
mixer = pygame.mixer
mixer.init()

# Screen settings
SCREEN_WIDTH = int(os.getenv('SCREEN_WIDTH', 1920))
SCREEN_HEIGHT = int(os.getenv('SCREEN_HEIGHT', 1080))
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
LIGHT_BLUE = (173, 216, 230)
NAVY_BLUE = (20, 20, 40)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)

# Level configurations with reduced difficulty
LEVEL_CONFIGS = {
    1: {
        'enemy_rows': 2,
        'enemy_cols': 5,
        'enemy_speed': 0.8,
        'enemy_shoot': False,
        'enemy_shoot_chance': 0,
        'powerup_chance': 0.8,
        'background_color': (20, 20, 40),
        'enemy_colors': [RED, ORANGE],
        'score_multiplier': 1.2,
        'enemy_type': 'enemy1'
    },
    2: {
        'enemy_rows': 3,
        'enemy_cols': 7,
        'enemy_speed': 1,
        'enemy_shoot': False,
        'enemy_shoot_chance': 0,
        'powerup_chance': 0.7,
        'background_color': (30, 30, 60),
        'enemy_colors': [RED, ORANGE, YELLOW],
        'score_multiplier': 1.5,
        'enemy_type': 'enemy2'
    },
    3: {
        'enemy_rows': 1,
        'enemy_cols': 1,
        'enemy_speed': 2,
        'enemy_shoot': True,
        'enemy_shoot_chance': 0.05,
        'powerup_chance': 0.6,
        'background_color': (40, 40, 80),
        'enemy_colors': [PURPLE],
        'score_multiplier': 3,
        'enemy_type': 'boss'
    },
    4: {
        'enemy_rows': 4,
        'enemy_cols': 7,
        'enemy_speed': 1.5,
        'enemy_shoot': False,
        'enemy_shoot_chance': 0,
        'powerup_chance': 0.6,
        'background_color': (50, 50, 100),
        'enemy_colors': [RED, ORANGE, YELLOW, GREEN, BLUE],
        'score_multiplier': 2.5,
        'enemy_type': 'enemy2'
    },
    5: {
        'enemy_rows': 4,
        'enemy_cols': 9,
        'enemy_speed': 1.8,
        'enemy_shoot': False,
        'enemy_shoot_chance': 0,
        'powerup_chance': 0.5,
        'background_color': (60, 60, 120),
        'enemy_colors': [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE],
        'score_multiplier': 3,
        'enemy_type': 'enemy1'
    }
}

# Power-up types with longer durations
POWERUP_TYPES = {
    'SPEED': {'color': BLUE, 'duration': 10000},
    'SHIELD': {'color': GREEN, 'duration': 15000},
    'RAPID_FIRE': {'color': YELLOW, 'duration': 18000}
}

def play_sound(file_path):
    try:
        mixer.music.load(file_path)
        mixer.music.play()
    except pygame.error as e:
        print(f"Error playing sound {file_path}: {e}")
        # Don't print error for every failed sound play to avoid spam
        return False
    return True

def map_coords(x, y):
    # For 1366x768 resolution
    return x, y

class Star:
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.size = random.randint(1, 3)
        self.speed = random.uniform(0.5, 2)
        self.brightness = random.randint(100, 255)
        self.color = (
            random.randint(150, 255),  # Red
            random.randint(150, 255),  # Green
            random.randint(150, 255)   # Blue
        )

    def update(self):
        self.y += self.speed
        if self.y > SCREEN_HEIGHT:
            self.y = 0
            self.x = random.randint(0, SCREEN_WIDTH)

    def draw(self, screen):
        color = (
            int(self.color[0] * (self.brightness / 255)),
            int(self.color[1] * (self.brightness / 255)),
            int(self.color[2] * (self.brightness / 255))
        )
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)

class PowerUp:
    def __init__(self, x, y, type):
        self.rect = pygame.Rect(x, y, 30, 30)
        self.type = type
        self.color = POWERUP_TYPES[type]['color']
        self.speed = 2
        self.angle = 0
        self.rotation_speed = 2
        self.particles = []
        self.particle_timer = 0

    def update(self):
        self.rect.y += self.speed
        self.angle += self.rotation_speed

        # Update particles
        self.particle_timer += 1
        if self.particle_timer >= 2:
            self.particle_timer = 0
            for _ in range(2):
                angle = random.uniform(0, 2 * math.pi)
                distance = random.uniform(10, 20)
                self.particles.append({
                    'x': self.rect.centerx + math.cos(angle) * distance,
                    'y': self.rect.centery + math.sin(angle) * distance,
                    'size': random.randint(2, 4),
                    'speed': random.uniform(0.5, 1.5),
                    'life': random.randint(15, 25),
                    'angle': angle
                })

        # Update existing particles
        for particle in self.particles[:]:
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.particles.remove(particle)

    def draw(self, screen):
        # Draw particles
        for particle in self.particles:
            alpha = int((particle['life'] / 25) * 255)
            color = (*self.color, alpha)
            particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, color, (particle['size'], particle['size']), particle['size'])
            screen.blit(particle_surface, (int(particle['x'] - particle['size']), int(particle['y'] - particle['size'])))

        # Draw power-up glow
        glow_surface = pygame.Surface((40, 40), pygame.SRCALPHA)
        for radius in range(20, 0, -2):
            alpha = int(100 * (radius / 20))
            pygame.draw.circle(glow_surface, (*self.color, alpha), (20, 20), radius)
        screen.blit(glow_surface, (self.rect.centerx - 20, self.rect.centery - 20))

        # Draw rotating power-up effect
        points = []
        for i in range(5):
            angle = self.angle + (i * 72)
            x = self.rect.centerx + math.cos(math.radians(angle)) * 15
            y = self.rect.centery + math.sin(math.radians(angle)) * 15
            points.append((x, y))
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.polygon(screen, WHITE, points, 2)

class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 96, 96)
        self.speed = 6
        self.shield = False
        self.rapid_fire = False
        self.speed_boost = False
        self.powerup_timers = {}
        self.last_shot = 0
        self.shoot_delay = 250
        self.target_x = x
        self.engine_particles = []
        self.engine_timer = 0
        self.shield_particles = []
        self.shield_timer = 0

    def update(self, keys, mouse_pos=None):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed * (1.5 if self.speed_boost else 1)
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed * (1.5 if self.speed_boost else 1)

        if mouse_pos is not None:
            mouse_x, _ = map_coords(*mouse_pos)
            if abs(self.rect.centerx - mouse_x) > 5:
                if self.rect.centerx < mouse_x:
                    self.rect.x += min(self.speed * (1.5 if self.speed_boost else 1), mouse_x - self.rect.centerx)
                else:
                    self.rect.x -= min(self.speed * (1.5 if self.speed_boost else 1), self.rect.centerx - mouse_x)

        self.rect.left = max(0, min(self.rect.left, SCREEN_WIDTH - self.rect.width))

        # Update engine particles with enhanced effects
        self.engine_timer += 1
        if self.engine_timer >= 2:
            self.engine_timer = 0
            # Add multiple particles for more dramatic effect
            for _ in range(3):
                self.engine_particles.append({
                    'x': self.rect.centerx + random.randint(-15, 15),
                    'y': self.rect.bottom,
                    'size': random.randint(3, 8),
                    'speed': random.uniform(2, 5),
                    'life': random.randint(20, 35),
                    'color': (
                        random.randint(200, 255),  # Red
                        random.randint(100, 200),  # Green
                        random.randint(0, 100)     # Blue
                    )
                })

        # Update existing engine particles
        for particle in self.engine_particles[:]:
            particle['y'] += particle['speed']
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.engine_particles.remove(particle)

        # Update shield particles
        if self.shield:
            self.shield_timer += 1
            if self.shield_timer >= 2:
                self.shield_timer = 0
                for _ in range(2):
                    angle = random.uniform(0, 2 * math.pi)
                    distance = random.uniform(40, 60)
                    self.shield_particles.append({
                        'x': self.rect.centerx + math.cos(angle) * distance,
                        'y': self.rect.centery + math.sin(angle) * distance,
                        'size': random.randint(2, 4),
                        'speed': random.uniform(0.5, 1.5),
                        'life': random.randint(15, 25),
                        'angle': angle
                    })

        # Update existing shield particles
        for particle in self.shield_particles[:]:
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.shield_particles.remove(particle)

    def draw(self, screen, player_img):
        # Draw engine particles with glow effect
        for particle in self.engine_particles:
            alpha = int((particle['life'] / 35) * 255)
            color = (*particle['color'], alpha)
            particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, color, (particle['size'], particle['size']), particle['size'])
            screen.blit(particle_surface, (int(particle['x'] - particle['size']), int(particle['y'] - particle['size'])))

        # Draw shield particles
        if self.shield:
            for particle in self.shield_particles:
                alpha = int((particle['life'] / 25) * 255)
                color = (0, 255, 0, alpha)
                particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
                pygame.draw.circle(particle_surface, color, (particle['size'], particle['size']), particle['size'])
                screen.blit(particle_surface, (int(particle['x'] - particle['size']), int(particle['y'] - particle['size'])))

        # Draw player ship with glow effect
        glow_surface = pygame.Surface((120, 120), pygame.SRCALPHA)
        for radius in range(15, 0, -2):
            alpha = int(100 * (radius / 15))
            pygame.draw.circle(glow_surface, (0, 150, 255, alpha), (60, 60), radius)
        screen.blit(glow_surface, (self.rect.centerx - 60, self.rect.centery - 60))

        # Draw player ship
        screen.blit(player_img, self.rect.topleft)

        # Draw shield effect
        if self.shield:
            shield_radius = 60 + math.sin(pygame.time.get_ticks() * 0.01) * 5
            shield_surface = pygame.Surface((shield_radius * 2 + 10, shield_radius * 2 + 10), pygame.SRCALPHA)
            for radius in range(int(shield_radius), int(shield_radius - 10), -2):
                alpha = int(100 * (radius / shield_radius))
                pygame.draw.circle(shield_surface, (0, 255, 0, alpha), 
                                 (shield_radius + 5, shield_radius + 5), radius, 2)
            screen.blit(shield_surface, 
                       (self.rect.centerx - shield_radius - 5, 
                        self.rect.centery - shield_radius - 5))

class PowerUpDisplay:
    def __init__(self, type):
        self.type = type
        self.color = POWERUP_TYPES[type]['color']
        self.alpha = 255
        self.y_offset = 0
        self.life = 60  # Display for 1 second at 60 FPS
        self.font = pygame.font.Font(None, 36)

    def update(self):
        self.life -= 1
        self.alpha = int((self.life / 60) * 255)
        self.y_offset -= 1  # Move upward

    def draw(self, screen):
        if self.life <= 0:
            return False

        # Create text surface with the powerup name
        text = self.font.render(f"Power Up: {self.type}", True, self.color)
        text.set_alpha(self.alpha)
        
        # Draw glow effect
        glow_surface = pygame.Surface((text.get_width() + 20, text.get_height() + 20), pygame.SRCALPHA)
        for radius in range(10, 0, -2):
            alpha = int((self.alpha * 0.5) * (radius / 10))
            pygame.draw.rect(glow_surface, (*self.color, alpha),
                           (10 - radius, 10 - radius, 
                            text.get_width() + radius * 2, 
                            text.get_height() + radius * 2),
                           border_radius=5)
        
        # Draw the text with glow
        screen.blit(glow_surface, (SCREEN_WIDTH // 2 - text.get_width() // 2 - 10, 
                                 SCREEN_HEIGHT // 2 - text.get_height() // 2 - 10 + self.y_offset))
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2,
                          SCREEN_HEIGHT // 2 - text.get_height() // 2 + self.y_offset))
        return True

def draw_bullet(screen, bullet, is_enemy=False):
    # Create bullet glow effect
    glow_surface = pygame.Surface((12, 24), pygame.SRCALPHA)
    color = (255, 0, 0, 100) if is_enemy else (0, 150, 255, 100)
    
    # Draw multiple layers of glow
    for radius in range(6, 0, -1):
        alpha = int(100 * (radius / 6))
        pygame.draw.rect(glow_surface, (*color[:3], alpha), 
                        (6 - radius, 12 - radius * 2, radius * 2, radius * 4))
    
    screen.blit(glow_surface, (bullet.x - 3, bullet.y - 6))
    
    # Draw the actual bullet
    bullet_color = RED if is_enemy else (0, 200, 255)
    pygame.draw.rect(screen, bullet_color, bullet)

class Enemy:
    def __init__(self, x, y, type, color):
        self.type = type
        self.color = color
        self.speed = 1
        self.direction = 1
        self.shoot_delay = random.randint(2000, 4000)
        self.last_shot = 0
        self.angle = 0
        self.rotation_speed = random.uniform(-2, 2)
        self.health = 1 if type != 'boss' else 5
        self.is_boss = type == 'boss'
        
        # Set different sizes for boss and regular enemies
        if self.is_boss:
            self.rect = pygame.Rect(x, y, 192, 192)  # Boss is 2x player size
            self.particles = []  # Particle system for boss
        else:
            self.rect = pygame.Rect(x, y, 48, 48)
        
        # Load enemy images
        try:
            if type == 'enemy1':
                self.image = pygame.image.load(r"D:\HoloMat v2.0\apps\app_3\enemy1.png")
            elif type == 'enemy2':
                self.image = pygame.image.load(r"D:\HoloMat v2.0\apps\app_3\enemy2.png")
            elif type == 'boss':
                self.image = pygame.image.load(r"D:\HoloMat v2.0\apps\app_3\boss.png")
            
            # Scale images based on type
            if self.is_boss:
                self.image = pygame.transform.scale(self.image, (192, 192))
            else:
                self.image = pygame.transform.scale(self.image, (48, 48))
        except pygame.error as e:
            print(f"Error loading enemy image: {e}")
            self.image = None

    def update(self):
        if self.is_boss:
            # Boss movement pattern with more dramatic movement
            self.rect.x += self.speed * self.direction
            if self.rect.right >= SCREEN_WIDTH or self.rect.left <= 0:
                self.direction *= -1
                self.rect.y += 20
            
            # Update boss particles
            if random.random() < 0.3:  # 30% chance to spawn particle
                self.particles.append({
                    'x': self.rect.centerx + random.randint(-50, 50),
                    'y': self.rect.centery + random.randint(-50, 50),
                    'size': random.randint(2, 5),
                    'speed': random.uniform(0.5, 2),
                    'life': random.randint(20, 40),
                    'color': (random.randint(150, 255), random.randint(0, 100), random.randint(150, 255))
                })
            
            # Update existing particles
            for particle in self.particles[:]:
                particle['y'] += particle['speed']
                particle['life'] -= 1
                if particle['life'] <= 0:
                    self.particles.remove(particle)
        else:
            # Regular enemy movement
            self.rect.x += self.speed * self.direction
        self.angle += self.rotation_speed

    def draw(self, screen):
        if self.is_boss:
            # Draw boss particles
            for particle in self.particles:
                alpha = int((particle['life'] / 40) * 255)
                color = (*particle['color'], alpha)
                particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
                pygame.draw.circle(particle_surface, color, (particle['size'], particle['size']), particle['size'])
                screen.blit(particle_surface, (int(particle['x'] - particle['size']), int(particle['y'] - particle['size'])))

            # Draw boss glow effect
            glow_surface = pygame.Surface((220, 220), pygame.SRCALPHA)
            for radius in range(20, 0, -2):
                alpha = int(100 * (radius / 20))
                pygame.draw.circle(glow_surface, (*self.color, alpha), (110, 110), radius)
            screen.blit(glow_surface, (self.rect.centerx - 110, self.rect.centery - 110))

        if self.image:
            # Draw enemy image with rotation
            rotated_image = pygame.transform.rotate(self.image, self.angle)
            screen.blit(rotated_image, self.rect.topleft)
        else:
            # Fallback to polygon drawing if image loading failed
            points = []
            size = 20 if not self.is_boss else 80
            for i in range(5):
                angle = self.angle + (i * 72)
                x = self.rect.centerx + math.cos(math.radians(angle)) * size
                y = self.rect.centery + math.sin(math.radians(angle)) * size
                points.append((x, y))
            pygame.draw.polygon(screen, self.color, points)
            pygame.draw.polygon(screen, WHITE, points, 2)
        
        # Draw health bar for boss
        if self.is_boss:
            health_width = 160  # Increased health bar width
            health_height = 10  # Increased health bar height
            health_x = self.rect.centerx - health_width // 2
            health_y = self.rect.top - 20
            pygame.draw.rect(screen, RED, (health_x, health_y, health_width, health_height))
            pygame.draw.rect(screen, GREEN, (health_x, health_y, health_width * (self.health / 5), health_height))

def show_level_transition(screen, level):
    font = pygame.font.Font(None, 74)
    text = font.render(f'Level {level}', True, WHITE)
    text_rect = text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
    
    for i in range(60):  # 1 second transition
        screen.fill(BLACK)
        alpha = int((i / 60) * 255)
        text.set_alpha(alpha)
        screen.blit(text, text_rect)
        pygame.display.flip()
        pygame.time.delay(16)

def draw_hud(screen, total_score, score, lives, level):
    # Create a semi-transparent background for the HUD
    hud_surface = pygame.Surface((200, 200))
    hud_surface.set_alpha(128)
    hud_surface.fill((0, 0, 0))
    screen.blit(hud_surface, (SCREEN_WIDTH - 220, 20))

    # Draw HUD elements
    font = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 28)
    
    # Draw total score with a glowing effect
    total_score_text = font.render(f'Total: {total_score + score}', True, WHITE)
    total_score_rect = total_score_text.get_rect(topright=(SCREEN_WIDTH - 30, 30))
    screen.blit(total_score_text, total_score_rect)
    
    # Draw current level with a special effect
    level_text = font.render(f'Level {level}', True, YELLOW)
    level_rect = level_text.get_rect(topright=(SCREEN_WIDTH - 30, 70))
    screen.blit(level_text, level_rect)
    
    # Draw lives with heart symbols
    lives_text = font.render(f'Lives: {"❤" * lives}', True, RED)
    lives_rect = lives_text.get_rect(topright=(SCREEN_WIDTH - 30, 110))
    screen.blit(lives_text, lives_rect)

class Brick:
    def __init__(self, x, y, width, height, color):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.health = 1
        self.particles = []
        self.hit_animation = 0
        self.glow_color = tuple(min(c + 50, 255) for c in color)
        self.powerup_chance = 0.4

    def draw(self, screen):
        # Draw brick glow
        glow_surface = pygame.Surface((self.rect.width + 10, self.rect.height + 10), pygame.SRCALPHA)
        for radius in range(5, 0, -1):
            alpha = int(50 * (radius / 5))
            pygame.draw.rect(glow_surface, (*self.glow_color, alpha),
                           (5 - radius, 5 - radius, 
                            self.rect.width + radius * 2, 
                            self.rect.height + radius * 2),
                           border_radius=5)
        screen.blit(glow_surface, (self.rect.x - 5, self.rect.y - 5))

        # Draw brick with hit animation
        if self.hit_animation > 0:
            self.hit_animation -= 1
            hit_color = (255, 255, 255)
        else:
            hit_color = self.color

        pygame.draw.rect(screen, hit_color, self.rect, border_radius=5)
        pygame.draw.rect(screen, self.glow_color, self.rect, 2, border_radius=5)

        # Draw particles
        for particle in self.particles[:]:
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.particles.remove(particle)
                continue

            alpha = int((particle['life'] / particle['max_life']) * 255)
            color = (*self.color, alpha)
            particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, color, (particle['size'], particle['size']), particle['size'])
            screen.blit(particle_surface, (int(particle['x'] - particle['size']), int(particle['y'] - particle['size'])))

    def hit(self):
        self.hit_animation = 5
        # Create particles on hit
        for _ in range(10):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 5)
            self.particles.append({
                'x': self.rect.centerx,
                'y': self.rect.centery,
                'dx': math.cos(angle) * speed,
                'dy': math.sin(angle) * speed,
                'size': random.randint(2, 4),
                'life': random.randint(20, 30),
                'max_life': 30
            })

    def update(self):
        # Update particles
        for particle in self.particles:
            particle['x'] += particle['dx']
            particle['y'] += particle['dy']
            particle['dy'] += 0.1  # Gravity effect

class Ball:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 20, 20)
        self.dx = 5
        self.dy = -5
        self.speed = 5
        self.trail = []
        self.glow_color = (0, 150, 255)

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy

        # Update trail
        self.trail.append((self.rect.centerx, self.rect.centery))
        if len(self.trail) > 10:
            self.trail.pop(0)

    def draw(self, screen):
        # Draw trail
        for i, (x, y) in enumerate(self.trail):
            alpha = int((i / len(self.trail)) * 255)
            size = int(20 * (i / len(self.trail)))
            trail_surface = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(trail_surface, (*self.glow_color, alpha), (size//2, size//2), size//2)
            screen.blit(trail_surface, (x - size//2, y - size//2))

        # Draw ball glow
        glow_surface = pygame.Surface((30, 30), pygame.SRCALPHA)
        for radius in range(15, 0, -2):
            alpha = int(100 * (radius / 15))
            pygame.draw.circle(glow_surface, (*self.glow_color, alpha), (15, 15), radius)
        screen.blit(glow_surface, (self.rect.centerx - 15, self.rect.centery - 15))

        # Draw ball
        pygame.draw.circle(screen, (0, 200, 255), self.rect.center, 10)
        pygame.draw.circle(screen, (255, 255, 255), self.rect.center, 10, 2)

class Paddle:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 150, 20)
        self.speed = 8
        self.particles = []
        self.glow_color = (0, 255, 150)

    def update(self, target_x):
        # Smooth movement towards target
        if abs(self.rect.centerx - target_x) > 5:
            if self.rect.centerx < target_x:
                self.rect.x += min(self.speed, target_x - self.rect.centerx)
            else:
                self.rect.x -= min(self.speed, self.rect.centerx - target_x)

        # Update particles
        for particle in self.particles[:]:
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.particles.remove(particle)
                continue

            particle['x'] += particle['dx']
            particle['y'] += particle['dy']
            particle['dy'] += 0.1  # Gravity effect

    def draw(self, screen):
        # Draw paddle glow
        glow_surface = pygame.Surface((self.rect.width + 20, self.rect.height + 20), pygame.SRCALPHA)
        for radius in range(10, 0, -2):
            alpha = int(50 * (radius / 10))
            pygame.draw.rect(glow_surface, (*self.glow_color, alpha),
                           (10 - radius, 10 - radius, 
                            self.rect.width + radius * 2, 
                            self.rect.height + radius * 2),
                           border_radius=10)
        screen.blit(glow_surface, (self.rect.x - 10, self.rect.y - 10))

        # Draw paddle
        pygame.draw.rect(screen, (0, 255, 150), self.rect, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), self.rect, 2, border_radius=10)

        # Draw particles
        for particle in self.particles:
            alpha = int((particle['life'] / particle['max_life']) * 255)
            color = (*self.glow_color, alpha)
            particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, color, (particle['size'], particle['size']), particle['size'])
            screen.blit(particle_surface, (int(particle['x'] - particle['size']), int(particle['y'] - particle['size'])))

    def add_particles(self):
        for _ in range(5):
            angle = random.uniform(-math.pi/4, math.pi/4)
            speed = random.uniform(2, 5)
            self.particles.append({
                'x': self.rect.centerx,
                'y': self.rect.top,
                'dx': math.cos(angle) * speed,
                'dy': math.sin(angle) * speed,
                'size': random.randint(2, 4),
                'life': random.randint(20, 30),
                'max_life': 30
            })

class GameButton:
    def __init__(self, x, y, radius, image_path, title):
        self.center = (x, y)
        self.radius = radius
        self.title = title
        self.hover = False
        self.angle = 0
        self.particles = []
        self.glow_intensity = 0
        self.glow_direction = 1
        
        # Load and scale image
        self.image = None
        if image_path is not None:
            try:
                # Load and scale image to fit circle
                self.image = pygame.image.load(image_path)
                # Create a circular mask
                mask = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(mask, (255, 255, 255, 255), (radius, radius), radius)
                # Scale image to fit circle
                self.image = pygame.transform.scale(self.image, (radius * 2, radius * 2))
                # Apply circular mask
                self.image = self.image.convert_alpha()
                self.image.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            except pygame.error as e:
                print(f"Error loading image {image_path}: {e}")
                self.image = None

    def update(self, mouse_pos):
        # Check if mouse is hovering
        x, y = map_coords(*mouse_pos)
        self.hover = math.hypot(x - self.center[0], y - self.center[1]) <= self.radius
        
        # Update glow effect
        self.glow_intensity += 0.05 * self.glow_direction
        if self.glow_intensity >= 1:
            self.glow_intensity = 1
            self.glow_direction = -1
        elif self.glow_intensity <= 0:
            self.glow_intensity = 0
            self.glow_direction = 1

        # Update rotation
        self.angle += 0.5 if self.hover else 0.2

        # Update particles
        if self.hover and random.random() < 0.3:
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(self.radius * 0.8, self.radius)
            self.particles.append({
                'x': self.center[0] + math.cos(angle) * distance,
                'y': self.center[1] + math.sin(angle) * distance,
                'size': random.randint(2, 4),
                'speed': random.uniform(0.5, 1.5),
                'life': random.randint(20, 40),
                'angle': angle
            })

        # Update existing particles
        for particle in self.particles[:]:
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.particles.remove(particle)
                continue

            # Move particles outward
            particle['x'] += math.cos(particle['angle']) * particle['speed']
            particle['y'] += math.sin(particle['angle']) * particle['speed']

    def draw(self, screen):
        # Draw outer glow
        glow_surface = pygame.Surface((self.radius * 2.5, self.radius * 2.5), pygame.SRCALPHA)
        for radius in range(int(self.radius * 1.2), int(self.radius * 0.8), -2):
            alpha = int(100 * (radius / (self.radius * 1.2)) * self.glow_intensity)
            pygame.draw.circle(glow_surface, (0, 150, 255, alpha), 
                             (self.radius * 1.25, self.radius * 1.25), radius)
        screen.blit(glow_surface, (self.center[0] - self.radius * 1.25, 
                                 self.center[1] - self.radius * 1.25))

        # Draw particles
        for particle in self.particles:
            alpha = int((particle['life'] / 40) * 255)
            color = (0, 150, 255, alpha)
            particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, color, (particle['size'], particle['size']), particle['size'])
            screen.blit(particle_surface, (int(particle['x'] - particle['size']), 
                                         int(particle['y'] - particle['size'])))

        # Draw button background
        pygame.draw.circle(screen, NAVY_BLUE, self.center, self.radius)
        
        # Draw rotating border
        if self.hover:
            border_surface = pygame.Surface((self.radius * 2.2, self.radius * 2.2), pygame.SRCALPHA)
            for i in range(8):
                angle = self.angle + (i * 45)
                start_pos = (self.radius * 1.1 + math.cos(math.radians(angle)) * self.radius,
                           self.radius * 1.1 + math.sin(math.radians(angle)) * self.radius)
                end_pos = (self.radius * 1.1 + math.cos(math.radians(angle + 180)) * self.radius,
                          self.radius * 1.1 + math.sin(math.radians(angle + 180)) * self.radius)
                pygame.draw.line(border_surface, (0, 150, 255, 150), start_pos, end_pos, 3)
            screen.blit(border_surface, (self.center[0] - self.radius * 1.1, 
                                       self.center[1] - self.radius * 1.1))

        # Draw image or icon
        if self.image:
            # Create a circular mask for the image
            mask = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(mask, (255, 255, 255, 255), (self.radius, self.radius), self.radius)
            
            # Apply the mask to the image
            masked_image = self.image.copy()
            masked_image.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            
            # Draw the masked image
            screen.blit(masked_image, (self.center[0] - self.radius, self.center[1] - self.radius))
        else:
            # Draw a home icon if no image is provided
            icon_size = self.radius * 0.6
            points = [
                (self.center[0], self.center[1] - icon_size),  # Top
                (self.center[0] - icon_size, self.center[1] + icon_size * 0.3),  # Bottom left
                (self.center[0] + icon_size, self.center[1] + icon_size * 0.3),  # Bottom right
            ]
            pygame.draw.polygon(screen, WHITE, points)
            # Draw door
            door_width = icon_size * 0.4
            door_height = icon_size * 0.5
            door_rect = pygame.Rect(
                self.center[0] - door_width/2,
                self.center[1] + icon_size * 0.3 - door_height,
                door_width,
                door_height
            )
            pygame.draw.rect(screen, NAVY_BLUE, door_rect)

        # Draw title
        font = pygame.font.Font("D:\HoloMat v2.0\Arame-Regular.ttf", 36)
        text = font.render(self.title, True, WHITE)
        text_rect = text.get_rect(center=(self.center[0], self.center[1] + self.radius + 30))
        
        # Draw text glow
        glow_surface = pygame.Surface((text_rect.width + 20, text_rect.height + 20), pygame.SRCALPHA)
        for radius in range(10, 0, -2):
            alpha = int(100 * (radius / 10) * self.glow_intensity)
            pygame.draw.rect(glow_surface, (0, 150, 255, alpha),
                           (10 - radius, 10 - radius, 
                            text_rect.width + radius * 2, 
                            text_rect.height + radius * 2),
                           border_radius=5)
        screen.blit(glow_surface, (text_rect.x - 10, text_rect.y - 10))
        screen.blit(text, text_rect)

def space_invaders(screen):
    # Initialize font
    font = pygame.font.Font(r"D:\HoloMat v2.0\Arame-Regular.ttf", 36)
    
    # Load and scale images
    try:
        player_img = pygame.image.load(r"D:\HoloMat v2.0\apps\app_3\player.png")
        player_img = pygame.transform.scale(player_img, (96, 96))
    except pygame.error as e:
        print(f"Error loading images: {e}")
        player_img = pygame.Surface((96, 96))
        player_img.fill(BLUE)

    # Initialize game objects
    player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
    current_level = 1
    total_score = 0
    lives = 5
    powerup_displays = []

    # Create stars for background
    stars = [Star() for _ in range(100)]

    while current_level <= 5:
        # Get level configuration
        config = LEVEL_CONFIGS[current_level]
        
        # Show level transition
        show_level_transition(screen, current_level)

        # Initialize level objects
        bullets = []
        enemy_bullets = []
        powerups = []
        score = 0
        level_complete = False

        # Create enemy grid
        enemies = []
        if current_level == 3:  # Boss level
            # Create single boss enemy in the center
            x = SCREEN_WIDTH // 2 - 24
            y = 100
            enemies.append(Enemy(x, y, 'boss', PURPLE))
        else:
            # Create regular enemy grid
            for row in range(config['enemy_rows']):
                for col in range(config['enemy_cols']):
                    x = 150 + col * 70
                    y = 50 + row * 60
                    color = config['enemy_colors'][row % len(config['enemy_colors'])]
                    enemies.append(Enemy(x, y, config['enemy_type'], color))

        # Game loop variables
        home_button_center = (60, 50)
        home_button_radius = 50
        running = True
        clock = pygame.time.Clock()
        last_powerup_spawn = pygame.time.get_ticks()
        powerup_spawn_delay = 3000
        last_sound_play = 0
        sound_cooldown = 100

        while running and not level_complete:
            current_time = pygame.time.get_ticks()
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    x, y = map_coords(*event.pos)
                    if math.hypot(x - home_button_center[0], y - home_button_center[1]) <= home_button_radius:
                        return

            # Handle player input
            keys = pygame.key.get_pressed()
            mouse_pos = pygame.mouse.get_pos()
            player.update(keys, mouse_pos)

            # Auto-fire
            if current_time - player.last_shot > (player.shoot_delay // 2 if player.rapid_fire else player.shoot_delay):
                bullets.append(pygame.Rect(player.rect.centerx - 3, player.rect.top, 6, 15))
                player.last_shot = current_time
                if current_time - last_sound_play > sound_cooldown:
                    play_sound(r'D:\HoloMat v2.0\apps\app_3\laser.mp3')
                    last_sound_play = current_time

            # Update bullets
            for bullet in bullets[:]:
                bullet.y -= 12
                if bullet.bottom < 0:
                    bullets.remove(bullet)

            # Update enemy bullets
            if config['enemy_shoot']:
                for bullet in enemy_bullets[:]:
                    bullet.y += 5
                    if bullet.top > SCREEN_HEIGHT:
                        enemy_bullets.remove(bullet)

            # Update enemies
            move_down = False
            for enemy in enemies:
                enemy.update()
                if enemy.rect.right >= SCREEN_WIDTH or enemy.rect.left <= 0:
                    move_down = True

                # Enemy shooting
                if config['enemy_shoot'] and current_time - enemy.last_shot > enemy.shoot_delay:
                    if random.random() < config['enemy_shoot_chance']:
                        enemy_bullets.append(pygame.Rect(enemy.rect.centerx - 2, enemy.rect.bottom, 5, 10))
                        enemy.last_shot = current_time

            if move_down:
                for enemy in enemies:
                    enemy.direction *= -1
                    enemy.rect.y += 15

            # Spawn powerups
            if current_time - last_powerup_spawn > powerup_spawn_delay:
                if enemies and random.random() < config['powerup_chance']:
                    enemy = random.choice(enemies)
                    powerup_type = random.choice(list(POWERUP_TYPES.keys()))
                    powerups.append(PowerUp(enemy.rect.centerx, enemy.rect.centery, powerup_type))
                    last_powerup_spawn = current_time

            # Update powerups
            for powerup in powerups[:]:
                powerup.update()
                if powerup.rect.top > SCREEN_HEIGHT:
                    powerups.remove(powerup)
                elif powerup.rect.colliderect(player.rect):
                    player.powerup_timers[powerup.type] = current_time + POWERUP_TYPES[powerup.type]['duration']
                    powerups.remove(powerup)
                    # Add powerup display animation
                    powerup_displays.append(PowerUpDisplay(powerup.type))

            # Update powerup displays
            powerup_displays = [display for display in powerup_displays if display.update()]

            # Update powerup states
            player.shield = current_time < player.powerup_timers.get('SHIELD', 0)
            player.rapid_fire = current_time < player.powerup_timers.get('RAPID_FIRE', 0)
            player.speed_boost = current_time < player.powerup_timers.get('SPEED', 0)

            # Check collisions
            for bullet in bullets[:]:
                for enemy in enemies[:]:
                    if bullet.colliderect(enemy.rect):
                        if bullet in bullets:
                            bullets.remove(bullet)
                        if enemy.is_boss:
                            enemy.health -= 1
                            if enemy.health <= 0:
                                enemies.remove(enemy)
                                score += int(500 * config['score_multiplier'])
                        else:
                            enemies.remove(enemy)
                            score += int(100 * config['score_multiplier'])
                        break

            # Check enemy bullet collisions
            if config['enemy_shoot']:
                for bullet in enemy_bullets[:]:
                    if bullet.colliderect(player.rect):
                        if not player.shield:
                            lives -= 1
                            if lives <= 0:
                                return
                        enemy_bullets.remove(bullet)
                        break

            # Check level completion
            if not enemies:
                level_complete = True
                total_score += score

            # Update stars
            for star in stars:
                star.update()

            # Draw everything
            screen.fill(config['background_color'])
            
            # Draw stars
            for star in stars:
                star.draw(screen)

            # Draw player
            player.draw(screen, player_img)

            # Draw bullets with new effects
            for bullet in bullets:
                draw_bullet(screen, bullet)
            
            for bullet in enemy_bullets:
                draw_bullet(screen, bullet, True)

            # Draw enemies with glow effect
            for enemy in enemies:
                # Draw enemy glow
                glow_surface = pygame.Surface((60, 60))
                glow_surface.set_alpha(50)
                glow_surface.fill(enemy.color)
                screen.blit(glow_surface, (enemy.rect.x - 6, enemy.rect.y - 6))
                # Draw enemy
                enemy.draw(screen)

            # Draw powerups with enhanced effects
            for powerup in powerups:
                # Draw powerup glow
                glow_surface = pygame.Surface((40, 40))
                glow_surface.set_alpha(100)
                glow_surface.fill(powerup.color)
                screen.blit(glow_surface, (powerup.rect.x - 5, powerup.rect.y - 5))
                # Draw powerup
                powerup.draw(screen)

            # Draw powerup displays
            for display in powerup_displays:
                display.draw(screen)

            # Draw HUD
            draw_hud(screen, total_score, score, lives, current_level)

            # Draw home button with glow effect
            pygame.draw.circle(screen, NAVY_BLUE, home_button_center, home_button_radius)
            glow_surface = pygame.Surface((home_button_radius * 2 + 10, home_button_radius * 2 + 10))
            glow_surface.set_alpha(100)
            glow_surface.fill(LIGHT_BLUE)
            screen.blit(glow_surface, (home_button_center[0] - home_button_radius - 5, 
                                     home_button_center[1] - home_button_radius - 5))
            pygame.draw.circle(screen, LIGHT_BLUE, home_button_center, home_button_radius, 5)
            text_surface = font.render('Home', True, WHITE)
            screen.blit(text_surface, text_surface.get_rect(center=home_button_center))

            pygame.display.flip()
            clock.tick(60)

        if level_complete:
            current_level += 1

    # Show game completion
    font = pygame.font.Font(None, 74)
    text = font.render('Game Completed!', True, WHITE)
    text_rect = text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
    screen.blit(text, text_rect)
    pygame.display.flip()
    pygame.time.delay(3000)

def brick_breaker(screen):
    # Initialize game objects
    paddle = Paddle(SCREEN_WIDTH // 2 - 75, SCREEN_HEIGHT - 50)
    ball = Ball(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    powerups = []  # Initialize powerups list
    powerup_displays = []  # Add this line
    
    # Create bricks with different colors
    bricks = []
    colors = [
        (255, 50, 50),   # Red
        (255, 150, 50),  # Orange
        (255, 255, 50),  # Yellow
        (50, 255, 50),   # Green
        (50, 150, 255)   # Blue
    ]
    
    for row in range(5):
        for col in range(10):
            x = 100 + col * 120
            y = 50 + row * 30
            color = colors[row]
            brick = Brick(x, y, 110, 25, color)
            # Add power-up chance to each brick
            brick.powerup_chance = 0.4  # 40% chance for each brick to drop a power-up
            bricks.append(brick)

    # Game variables
    home_button_center = (100, SCREEN_HEIGHT - 100)
    home_button_radius = 50
    running = True
    score = 0
    lives = 3
    
    # Background stars
    stars = [Star() for _ in range(50)]

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = map_coords(*event.pos)
                if math.hypot(x - home_button_center[0], y - home_button_center[1]) <= home_button_radius:
                    running = False

        # Update paddle position
        mouse_x, _ = map_coords(*pygame.mouse.get_pos())
        paddle.update(mouse_x)

        # Update ball
        ball.update()

        # Update powerups
        for powerup in powerups[:]:
            powerup.update()
            if powerup.rect.top > SCREEN_HEIGHT:
                powerups.remove(powerup)
            elif powerup.rect.colliderect(paddle.rect):
                # Apply power-up effect
                if powerup.type == 'SPEED':
                    ball.speed *= 1.5
                elif powerup.type == 'SHIELD':
                    paddle.shield = True
                elif powerup.type == 'RAPID_FIRE':
                    ball.dx *= 1.5
                powerups.remove(powerup)
                # Add powerup display animation
                powerup_displays.append(PowerUpDisplay(powerup.type))

        # Update powerup displays
        powerup_displays = [display for display in powerup_displays if display.update()]

        # Ball collision with walls
        if ball.rect.left <= 0 or ball.rect.right >= SCREEN_WIDTH:
            ball.dx *= -1
            play_sound(r'D:\HoloMat v2.0\apps\app_3\wall_hit.mp3')
        if ball.rect.top <= 0:
            ball.dy *= -1
            play_sound(r'D:\HoloMat v2.0\apps\app_3\wall_hit.mp3')

        # Ball collision with paddle
        if ball.rect.colliderect(paddle.rect):
            # Calculate bounce angle based on where the ball hits the paddle
            relative_intersect_x = (paddle.rect.centerx - ball.rect.centerx) / (paddle.rect.width / 2)
            bounce_angle = relative_intersect_x * (math.pi / 3)  # Max 60 degrees
            
            ball.dx = -ball.speed * math.sin(bounce_angle)
            ball.dy = -ball.speed * math.cos(bounce_angle)
            
            paddle.add_particles()
            play_sound(r'D:\HoloMat v2.0\apps\app_3\bounce.mp3')

        # Ball collision with bricks
        for brick in bricks[:]:
            if ball.rect.colliderect(brick.rect):
                brick.hit()
                ball.dy *= -1
                bricks.remove(brick)
                score += 10
                play_sound(r'D:\HoloMat v2.0\apps\app_3\bounce.mp3')
                
                # Spawn power-up with increased chance
                if random.random() < brick.powerup_chance:
                    powerup_type = random.choice(list(POWERUP_TYPES.keys()))
                    powerups.append(PowerUp(brick.rect.centerx, brick.rect.centery, powerup_type))
                break

        # Ball out of bounds
        if ball.rect.top >= SCREEN_HEIGHT:
            lives -= 1
            if lives <= 0:
                running = False
            else:
                ball = Ball(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
                play_sound(r'D:\HoloMat v2.0\apps\app_3\explosion.mp3')

        # Update stars
        for star in stars:
            star.update()

        # Draw everything
        screen.fill((20, 20, 40))  # Dark blue background
        
        # Draw stars
        for star in stars:
            star.draw(screen)

        # Draw bricks
        for brick in bricks:
            brick.draw(screen)

        # Draw powerups
        for powerup in powerups:
            powerup.draw(screen)

        # Draw paddle
        paddle.draw(screen)

        # Draw ball
        ball.draw(screen)

        # Draw score and lives
        font = pygame.font.Font(None, 36)
        score_text = font.render(f'Score: {score}', True, WHITE)
        lives_text = font.render(f'Lives: {"❤" * lives}', True, RED)
        screen.blit(score_text, (20, 20))
        screen.blit(lives_text, (20, 60))

        # Draw home button with glow effect
        pygame.draw.circle(screen, NAVY_BLUE, home_button_center, home_button_radius)
        glow_surface = pygame.Surface((home_button_radius * 2 + 10, home_button_radius * 2 + 10), pygame.SRCALPHA)
        for radius in range(5, 0, -1):
            alpha = int(100 * (radius / 5))
            pygame.draw.circle(glow_surface, (0, 150, 255, alpha), 
                             (home_button_radius + 5, home_button_radius + 5), 
                             home_button_radius + radius)
        screen.blit(glow_surface, (home_button_center[0] - home_button_radius - 5, 
                                 home_button_center[1] - home_button_radius - 5))
        pygame.draw.circle(screen, LIGHT_BLUE, home_button_center, home_button_radius, 5)
        text_surface = font.render('Home', True, WHITE)
        screen.blit(text_surface, text_surface.get_rect(center=home_button_center))

        # Draw powerup displays
        for display in powerup_displays:
            display.draw(screen)

        pygame.display.flip()
        pygame.time.delay(16)  # Cap at ~60 FPS

def run(screen):
    running = True
    circle_radius = 100
    
    # Create game buttons
    space_invaders_btn = GameButton(
        SCREEN_WIDTH // 3, 
        SCREEN_HEIGHT // 2,
        circle_radius,
        r'D:\HoloMat v2.0\apps\app_3\space_invaders.jpg',
        'Space Invaders'
    )
    
    brick_breaker_btn = GameButton(
        2 * SCREEN_WIDTH // 3, 
        SCREEN_HEIGHT // 2,
        circle_radius,
        r'D:\HoloMat v2.0\apps\app_3\brick_breaker.jpg',
        'Brick Breaker'
    )
    
    home_btn = GameButton(
        50 + circle_radius, 
        SCREEN_HEIGHT - 50 - circle_radius,
        circle_radius,
        None,
        'Home'
    )

    # Create background stars
    stars = [Star() for _ in range(100)]

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = map_coords(*event.pos)
                
                if math.hypot(x - space_invaders_btn.center[0], y - space_invaders_btn.center[1]) <= circle_radius:
                    play_sound(r'D:\HoloMat v2.0\apps\app_3\game_start.mp3')
                    space_invaders(screen)
                elif math.hypot(x - brick_breaker_btn.center[0], y - brick_breaker_btn.center[1]) <= circle_radius:
                    play_sound(r'D:\HoloMat v2.0\apps\app_3\game_start.mp3')
                    brick_breaker(screen)
                elif math.hypot(x - home_btn.center[0], y - home_btn.center[1]) <= circle_radius:
                    play_sound('audio/back.wav')
                    running = False

        # Update game buttons
        mouse_pos = pygame.mouse.get_pos()
        space_invaders_btn.update(mouse_pos)
        brick_breaker_btn.update(mouse_pos)
        home_btn.update(mouse_pos)

        # Update stars
        for star in stars:
            star.update()

        # Draw everything
        screen.fill((20, 20, 40))  # Dark blue background
        
        # Draw stars
        for star in stars:
            star.draw(screen)

        # Draw title
        font = pygame.font.Font("D:\HoloMat v2.0\Arame-Regular.ttf", 74)
        title = font.render('Holocade', True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        
        # Draw title glow
        glow_surface = pygame.Surface((title_rect.width + 40, title_rect.height + 40), pygame.SRCALPHA)
        for radius in range(20, 0, -2):
            alpha = int(100 * (radius / 20))
            pygame.draw.rect(glow_surface, (0, 150, 255, alpha),
                           (20 - radius, 20 - radius, 
                            title_rect.width + radius * 2, 
                            title_rect.height + radius * 2),
                           border_radius=10)
        screen.blit(glow_surface, (title_rect.x - 20, title_rect.y - 20))
        screen.blit(title, title_rect)

        # Draw game buttons
        space_invaders_btn.draw(screen)
        brick_breaker_btn.draw(screen)
        home_btn.draw(screen)

        pygame.display.flip()
        pygame.time.delay(16)  # Cap at ~60 FPS

if __name__ == '__main__':
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption('Holocade')
    run(screen)
