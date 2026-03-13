import pygame
from pygame import mixer
import sys
import time
import math
from dotenv import load_dotenv
import os

load_dotenv()
pygame.init()
mixer.init()

SCREEN_WIDTH = int(os.getenv('SCREEN_WIDTH', 1920))
SCREEN_HEIGHT = int(os.getenv('SCREEN_HEIGHT', 1080))
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

# Colors
BLACK = (0, 0, 0)
LIGHT_BLUE = (173, 216, 230)
WHITE = (255, 255, 255)
NAVY_BLUE = (20, 20, 40)
HOVER_BLUE = (100, 149, 237)
CLICK_BLUE = (65, 105, 225)
GRID_COLOR = (40, 40, 40)

# Fonts
FONT_PATH = os.path.join(os.path.dirname(__file__), '../../Arame-Regular.ttf')
FONT_PATH = os.path.abspath(FONT_PATH)
TITLE_FONT = pygame.font.Font(FONT_PATH, 60)
BUTTON_FONT = pygame.font.Font(FONT_PATH, 36)
MEASUREMENT_FONT = pygame.font.Font(FONT_PATH, 25)

# Constants
PIXEL_TO_MM = 0.27687
GRID_SIZE = 50

def distance(p1, p2):
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def snap_to_grid(pos):
    x = round(pos[0] / GRID_SIZE) * GRID_SIZE
    y = round(pos[1] / GRID_SIZE) * GRID_SIZE
    return (x, y)

def play_sound(file_path):
    try:
        abs_path = os.path.join(os.path.dirname(__file__), '../../', file_path)
        abs_path = os.path.abspath(abs_path)
        if os.path.exists(abs_path):
            mixer.music.stop()
            mixer.music.load(abs_path)
            mixer.music.play()
    except Exception as e:
        print(f"Error playing sound: {e}")

def draw_grid(screen):
    for x in range(0, SCREEN_WIDTH, GRID_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, SCREEN_HEIGHT), 1)
    for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (SCREEN_WIDTH, y), 1)

def draw_line_with_measurement(screen, start_point, end_point):
    if start_point and end_point:
        # Draw line and endpoints
        pygame.draw.line(screen, LIGHT_BLUE, start_point, end_point, 2)
        pygame.draw.circle(screen, LIGHT_BLUE, start_point, 5)
        pygame.draw.circle(screen, LIGHT_BLUE, end_point, 5)

        # Calculate distance
        line_length_px = distance(start_point, end_point)
        line_length_mm = line_length_px * PIXEL_TO_MM
        line_length_cm = line_length_mm / 10

        # Calculate midpoint
        mid_x = (start_point[0] + end_point[0]) // 2
        mid_y = (start_point[1] + end_point[1]) // 2

        # Draw measurement text (without background)
        text = f'{line_length_cm:.1f} cm ({line_length_mm:.0f} mm)'
        text_surface = MEASUREMENT_FONT.render(text, True, LIGHT_BLUE)
        text_rect = text_surface.get_rect(center=(mid_x, mid_y - 20))
        screen.blit(text_surface, text_rect)

def draw_button(screen, rect, text, font, is_hovered=False, is_clicked=False):
    if is_clicked:
        color = CLICK_BLUE
        offset = 2  # Slight push effect when clicked
    elif is_hovered:
        color = HOVER_BLUE
        offset = 0
    else:
        color = NAVY_BLUE
        offset = 0

    # Draw button with shadow
    shadow_rect = rect.copy()
    shadow_rect.x += 3
    shadow_rect.y += 3
    pygame.draw.rect(screen, (0, 0, 0), shadow_rect, border_radius=15)
    
    # Draw main button
    button_rect = rect.copy()
    button_rect.x += offset
    button_rect.y += offset
    pygame.draw.rect(screen, color, button_rect, border_radius=15)
    pygame.draw.rect(screen, LIGHT_BLUE, button_rect, 3, border_radius=15)
    
    # Draw text with shadow
    text_surface = font.render(text, True, WHITE)
    text_rect = text_surface.get_rect(center=button_rect.center)
    shadow_surface = font.render(text, True, (0, 0, 0))
    shadow_rect = text_rect.copy()
    shadow_rect.x += 2
    shadow_rect.y += 2
    screen.blit(shadow_surface, shadow_rect)
    screen.blit(text_surface, text_rect)

def run(screen):
    running = True
    drawing = False
    start_point = None
    end_point = None
    permanent_lines = []
    show_grid = True  # Grid visibility state

    # Button definitions
    home_button_center = (150, 100)  # Restored to original position
    home_button_radius = 50
    clear_button_rect = pygame.Rect((SCREEN_SIZE[0] - 350,  # Bottom right
                                    SCREEN_SIZE[1] - 140, 300, 70))
    grid_toggle_rect = pygame.Rect((SCREEN_SIZE[0] - 350,  # Bottom right, above clear
                                   SCREEN_SIZE[1] - 230, 300, 70))
    
    # Button states
    home_button_hovered = False
    clear_button_hovered = False
    grid_toggle_hovered = False
    home_button_clicked = False
    clear_button_clicked = False
    grid_toggle_clicked = False

    # Create title text
    title_text = TITLE_FONT.render("HoloScale", True, WHITE)
    title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 50))

    while running:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    if distance(mouse_pos, home_button_center) <= home_button_radius:
                        home_button_clicked = True
                        play_sound('audio/back.wav')
                        running = False
                    elif clear_button_rect.collidepoint(mouse_pos):
                        clear_button_clicked = True
                        permanent_lines.clear()
                        play_sound('audio/back.wav')
                    elif grid_toggle_rect.collidepoint(mouse_pos):
                        grid_toggle_clicked = True
                        show_grid = not show_grid
                        play_sound('audio/quick_click.wav')
                    else:
                        start_point = snap_to_grid(mouse_pos) if pygame.key.get_mods() & pygame.KMOD_SHIFT else mouse_pos
                        drawing = True
                        play_sound('audio/quick_click.wav')

            elif event.type == pygame.MOUSEBUTTONUP:
                home_button_clicked = False
                clear_button_clicked = False
                grid_toggle_clicked = False
                if drawing and start_point and end_point:
                    permanent_lines.append((start_point, end_point))
                    play_sound('audio/quick_click.wav')
                drawing = False
                start_point = None
                end_point = None

            elif event.type == pygame.MOUSEMOTION:
                home_button_hovered = distance(mouse_pos, home_button_center) <= home_button_radius
                clear_button_hovered = clear_button_rect.collidepoint(mouse_pos)
                grid_toggle_hovered = grid_toggle_rect.collidepoint(mouse_pos)
                
                if drawing:
                    end_point = snap_to_grid(mouse_pos) if pygame.key.get_mods() & pygame.KMOD_SHIFT else mouse_pos

        screen.fill(BLACK)
        
        # Draw title
        screen.blit(title_text, title_rect)
        
        # Draw grid only if enabled
        if show_grid:
            draw_grid(screen)

        # Draw permanent lines
        for line in permanent_lines:
            draw_line_with_measurement(screen, line[0], line[1])

        # Draw current line
        if drawing and start_point and end_point:
            draw_line_with_measurement(screen, start_point, end_point)

        # Draw buttons
        draw_button(screen, pygame.Rect(home_button_center[0] - home_button_radius,
                                      home_button_center[1] - home_button_radius,
                                      home_button_radius * 2, home_button_radius * 2),
                   'Exit', BUTTON_FONT, home_button_hovered, home_button_clicked)
        
        draw_button(screen, clear_button_rect, 'Clear', BUTTON_FONT,
                   clear_button_hovered, clear_button_clicked)
        
        draw_button(screen, grid_toggle_rect, 'Toggle Grid', BUTTON_FONT,
                   grid_toggle_hovered, grid_toggle_clicked)

        pygame.display.flip()
        pygame.time.Clock().tick(60)

if __name__ == '__main__':
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption('HoloScale')
    run(screen)
