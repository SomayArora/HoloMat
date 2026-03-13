import pygame
from pygame import mixer
import time
import os
import sys
import math
import random
from dotenv import load_dotenv
from PIL import Image

load_dotenv()   

pygame.init()
mixer.init()

SCREEN_WIDTH = int(os.getenv('SCREEN_WIDTH', 1920))
SCREEN_HEIGHT = int(os.getenv('SCREEN_HEIGHT', 1080))
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

BLACK = (0, 0, 0)
DARK_BLUE = (10, 10, 20)
BLUE = (0, 150, 255)
CYAN = (0, 255, 255)
WHITE = (255, 255, 255)

HOME_TOGGLE_DELAY = 1.0
APP_SELECT_DELAY = 1.0

class Particle:
    def __init__(self, center, radius, scale_factor=1.0):
        self.center = center
        self.radius = radius
        self.angle = random.uniform(0, 2 * math.pi)
        self.speed = random.uniform(0.01, 0.03)
        self.scale_factor = scale_factor

    def update(self):
        self.angle += self.speed
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

    def draw(self, screen):
        x = int(self.center[0] + math.cos(self.angle) * self.radius)
        y = int(self.center[1] + math.sin(self.angle) * self.radius)
        pygame.draw.circle(screen, CYAN, (x, y), max(1, int(2 * self.scale_factor)))

def play_sound(file_path):
    if os.path.exists(file_path):
        mixer.music.load(file_path)
        mixer.music.play()

def play_startup_gif(screen, gif_path):
    try:
        img = Image.open(gif_path)
        frames = []
        durations = []
        while True:
            frame = img.copy().convert('RGBA')
            frames.append(pygame.image.fromstring(frame.tobytes(), frame.size, 'RGBA'))
            durations.append(img.info.get('duration', 100))
            img.seek(len(frames))
    except EOFError:
        pass
    except Exception as e:
        print("Error displaying GIF:", e)
    for i, frame in enumerate(frames):
        orig_w, orig_h = frame.get_width(), frame.get_height()
        new_size = (int(orig_w * 2.0), int(orig_h * 2.0))
        scaled_frame = pygame.transform.scale(frame, new_size)
        # Center the GIF on the screen
        x = (SCREEN_SIZE[0] - new_size[0]) // 2
        y = (SCREEN_SIZE[1] - new_size[1]) // 2
        screen.blit(scaled_frame, (x, y))
        pygame.display.flip()
        pygame.time.delay(durations[i])

class SciFiCircle:
    def __init__(self, center, radius, app_index, final_pos, is_main=False, scale_factor=1.0):
        self.center = center
        self.radius = radius
        self.app_index = app_index
        self.final_pos = final_pos
        self.is_main = is_main
        self.visible = is_main
        self.hover_time = 0
        self.is_hovered_flag = False
        self.animation_start_time = None
        self.is_animating = False
        self.animation_start_pos = None
        self.image = self.load_image()
        self.angle = 0
        self.rotation_speed = 0.5
        self.pulse_phase = random.uniform(0, 2 * math.pi)
        self.pulse_speed = random.uniform(0.02, 0.05)
        self.rings = []
        self.particles = [Particle(self.center, radius + int(10 * scale_factor), scale_factor) for _ in range(10)]
        self.initialize_rings()

    def initialize_rings(self):
        for i in range(3):
            self.rings.append({
                'radius': self.radius * (1 + (i + 1) * 0.2),
                'angle': random.uniform(0, 2 * math.pi),
                'speed': random.uniform(0.5, 1.5),
                'alpha': random.randint(50, 150)
            })

    def load_image(self):
        path = './logo.jpg' if self.is_main else f'./apps/app_{self.app_index}/app_{self.app_index}.jpg'
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.scale(img, (2 * self.radius, 2 * self.radius))
            
            # Create a circular mask
            mask = pygame.Surface((2 * self.radius, 2 * self.radius), pygame.SRCALPHA)
            pygame.draw.circle(mask, (255, 255, 255, 255), (self.radius, self.radius), self.radius)
            
            # Apply the mask to the image
            img.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            return img
        else:
            s = pygame.Surface((2 * self.radius, 2 * self.radius), pygame.SRCALPHA)
            pygame.draw.circle(s, DARK_BLUE, (self.radius, self.radius), self.radius)
            return s

    def update(self):
        self.angle += self.rotation_speed
        self.pulse_phase += self.pulse_speed
        for ring in self.rings:
            ring['angle'] += ring['speed'] * 0.02
            ring['alpha'] = int(50 + 100 * math.sin(self.pulse_phase + ring['angle']))
        for p in self.particles:
            p.center = self.center
            p.update()
        if self.animation_start_time is not None:
            t = (time.time() - self.animation_start_time) / 0.8
            if t < 1.0:
                # Add easing function for smoother animation
                t = 1 - (1 - t) * (1 - t)  # Quadratic ease-out
                
                # For closing animation, move towards the center icon
                if not self.visible:
                    if self.animation_start_pos:
                        start_x = self.animation_start_pos[0]
                        start_y = self.animation_start_pos[1]
                        end_x = SCREEN_WIDTH // 2
                        end_y = SCREEN_HEIGHT // 2
                        cx = int((1 - t) * start_x + t * end_x)
                        cy = int((1 - t) * start_y + t * end_y)
                        self.center = (cx, cy)
                else:
                    # Opening animation
                    if self.final_pos:
                        start_x = SCREEN_WIDTH // 2
                        start_y = SCREEN_HEIGHT // 2
                        end_x = self.final_pos[0]
                        end_y = self.final_pos[1]
                        cx = int((1 - t) * start_x + t * end_x)
                        cy = int((1 - t) * start_y + t * end_y)
                        self.center = (cx, cy)
            else:
                if self.final_pos:
                    self.center = self.final_pos if self.visible else (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
                self.animation_start_time = None
                self.is_animating = False
                self.animation_start_pos = None

    def draw(self, screen):
        if not (self.visible or self.is_animating): return

        # Draw the bright glowing ring with more layers and higher intensity
        glow_surface = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        for i in range(5):  # Increased from 3 to 5 layers
            alpha = 180 - i * 25  # Increased base alpha and reduced falloff
            pygame.draw.circle(glow_surface, (*CYAN, alpha), (self.radius * 2, self.radius * 2), self.radius + i * 4, width=4)
        screen.blit(glow_surface, (self.center[0] - self.radius * 2, self.center[1] - self.radius * 2))

        # Add an additional bright core glow
        core_glow = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        for i in range(3):
            alpha = 200 - i * 40  # Very bright core
            pygame.draw.circle(core_glow, (*WHITE, alpha), (self.radius * 2, self.radius * 2), self.radius + i * 2, width=3)
        screen.blit(core_glow, (self.center[0] - self.radius * 2, self.center[1] - self.radius * 2))

        for ring in self.rings:
            s = pygame.Surface((ring['radius'] * 2.2, ring['radius'] * 2.2), pygame.SRCALPHA)
            s = s.convert_alpha()
            pygame.draw.circle(s, BLUE, (ring['radius'] * 1.1, ring['radius'] * 1.1), ring['radius'], 2)
            s.set_alpha(ring['alpha'])
            screen.blit(s, (self.center[0] - ring['radius'] * 1.1, self.center[1] - ring['radius'] * 1.1))

        if self.is_hovered_flag:
            hover_glow = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
            for i in range(6):  # Increased from 3 to 6 layers
                alpha = 200 - i * 30  # Increased base alpha
                pygame.draw.circle(hover_glow, (*CYAN, alpha), (self.radius * 2, self.radius * 2), self.radius + i * 6, width=5)
            screen.blit(hover_glow, (self.center[0] - self.radius * 2, self.center[1] - self.radius * 2))

            # Add an additional bright white core on hover
            hover_core = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
            for i in range(3):
                alpha = 255 - i * 50  # Maximum brightness
                pygame.draw.circle(hover_core, (*WHITE, alpha), (self.radius * 2, self.radius * 2), self.radius + i * 3, width=4)
            screen.blit(hover_core, (self.center[0] - self.radius * 2, self.center[1] - self.radius * 2))

        for p in self.particles:
            p.draw(screen)

        circle_surface = pygame.Surface((self.radius * 2.2, self.radius * 2.2), pygame.SRCALPHA)
        alpha = int(100 * (1 + math.sin(self.pulse_phase)) / 2)
        pygame.draw.circle(circle_surface, (*BLUE, alpha), (self.radius * 1.1, self.radius * 1.1), self.radius)
        screen.blit(circle_surface, (self.center[0] - self.radius * 1.1, self.center[1] - self.radius * 1.1))

        img_rect = self.image.get_rect(center=self.center)
        screen.blit(self.image, img_rect)

    def is_hovered(self, pos):
        return math.hypot(pos[0] - self.center[0], pos[1] - self.center[1]) <= self.radius

def create_circles():
    circles = []
    center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

    # Scale UI elements based on screen height for better aspect ratio handling.
    # The base values are designed for a 1080p screen.
    scale_factor = SCREEN_HEIGHT / 1080.0
    main_radius = int(150 * scale_factor)
    app_radius = int(90 * scale_factor)
    dist = int(400 * scale_factor)

    main = SciFiCircle(center, main_radius, 0, center, is_main=True, scale_factor=scale_factor)
    circles.append(main)
    
    # Original 8 apps in a circle
    for i in range(8):
        angle = math.radians((360 / 8) * i)
        x = center[0] + int(dist * math.cos(angle))
        y = center[1] + int(dist * math.sin(angle))
        circles.append(SciFiCircle(center, app_radius, i + 1, (x, y), scale_factor=scale_factor))
    
    # 4 new apps: two on the left, two on the right
    side_offset = int(dist * 1.5)
    vertical_gap = int(dist * 0.6)
    
    # Left side
    circles.append(SciFiCircle(center, app_radius, 9, (center[0] - side_offset, center[1] - vertical_gap), is_main=False, scale_factor=scale_factor))
    circles.append(SciFiCircle(center, app_radius, 10, (center[0] - side_offset, center[1] + vertical_gap), is_main=False, scale_factor=scale_factor))
    
    # Right side
    circles.append(SciFiCircle(center, app_radius, 11, (center[0] + side_offset, center[1] - vertical_gap), is_main=False, scale_factor=scale_factor))
    circles.append(SciFiCircle(center, app_radius, 12, (center[0] + side_offset, center[1] + vertical_gap), is_main=False, scale_factor=scale_factor))
    
    return circles

def run_home_screen(screen):
    play_startup_gif(screen, "startup.gif")
    play_sound("./audio/startup.wav")
    if not pygame.display.get_init():
        pygame.display.init()
        screen = pygame.display.set_mode((1920, 1080), pygame.FULLSCREEN)

    circles = create_circles()
    main_circle = circles[0]
    running = True
    apps_visible = False
    last_toggle_time = 0
    last_app_select_time = 0

    while running:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for circle in circles:
                    if circle.is_hovered(mouse_pos):
                        if not circle.is_main and not circle.visible: continue
                        circle.is_hovered_flag = True
                        circle.hover_time = time.time()
                        if circle.is_main:
                            play_sound("./audio/home.wav")
                            if time.time() - last_toggle_time > HOME_TOGGLE_DELAY:
                                apps_visible = not apps_visible
                                last_toggle_time = time.time()
                                for app in circles[1:]:
                                    app.visible = apps_visible
                                    app.animation_start_pos = app.center
                                    app.animation_start_time = time.time()
                                    app.is_animating = True
                                last_app_select_time = time.time() + APP_SELECT_DELAY
                        elif apps_visible and time.time() - last_app_select_time > APP_SELECT_DELAY:
                            last_app_select_time = time.time()
                            play_sound("./audio/confirmation.wav")
                            app_path = f'apps.app_{circle.app_index}.app_{circle.app_index}'
                            try:
                                app_module = __import__(app_path, fromlist=['run'])
                                pygame.display.quit()
                                pygame.display.init()
                                screen = pygame.display.set_mode((1920, 1080), pygame.FULLSCREEN)
                                app_module.run(screen)
                                pygame.display.quit()
                                pygame.display.init()
                                screen = pygame.display.set_mode((1920, 1080), pygame.FULLSCREEN)
                            except (ImportError, AttributeError) as e:
                                print(f"Could not run app {circle.app_index}: {e}")

            elif event.type == pygame.MOUSEBUTTONUP:
                for circle in circles:
                    circle.is_hovered_flag = False

        for circle in circles:
            circle.is_hovered_flag = circle.is_hovered(mouse_pos)
            circle.update()

        screen.fill(BLACK)
        for circle in circles:
            circle.draw(screen)

        pygame.display.flip()
        pygame.time.delay(16)

if __name__ == '__main__':
    os.environ['SDL_VIDEO_WINDOW_POS'] = '-3440,0'
    screen = pygame.display.set_mode((1920, 1080), pygame.FULLSCREEN)
    pygame.display.set_caption('HoloMat v2.0')
    run_home_screen(screen)
