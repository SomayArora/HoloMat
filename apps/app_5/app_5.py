import pygame
import sys
from dotenv import load_dotenv
import os

load_dotenv()

# Initialize Pygame
pygame.init()

# Screen settings
SCREEN_WIDTH = int(os.getenv('SCREEN_WIDTH', 1920))
SCREEN_HEIGHT = int(os.getenv('SCREEN_HEIGHT', 1080))
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

# Conversion factor
PIXEL_TO_MM = 0.27687

# Colors
BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
LIGHT_GRAY = (40, 40, 40)
LIGHT_BLUE = (0, 150, 255)
ACCENT_COLOR = (0, 200, 255)
HOVER_COLOR = (50, 50, 50)
GRID_COLOR = (30, 30, 30)
BACKGROUND_COLOR = (12, 12, 12)

# Fonts
BUTTON_FONT = pygame.font.Font("D:\\HoloMat v2.0\\Arame-Regular.ttf", 40)
TITLE_FONT = pygame.font.Font("D:\\HoloMat v2.0\\Arame-Regular.ttf", 60)
SMALL_FONT = pygame.font.Font("D:\\HoloMat v2.0\\Arame-Regular.ttf", 24)

# UI Constants
BUTTON_BORDER_RADIUS = 20
SLIDER_KNOB_RADIUS = 12
GRID_LINE_WIDTH = 1


def map_coords(x, y):
    return x, y


class ClickRing:
    def __init__(self, pos):
        self.pos = pos
        self.radius = 10
        self.alpha = 150
        self.growth_rate = 3
        self.fade_rate = 5

    def update(self):
        self.radius += self.growth_rate
        self.alpha = max(0, self.alpha - self.fade_rate)

    def draw(self, screen):
        if self.alpha > 0:
            surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surface, (255, 255, 255, self.alpha), (self.radius, self.radius), self.radius, 2)
            screen.blit(surface, (self.pos[0] - self.radius, self.pos[1] - self.radius))

    def is_visible(self):
        return self.alpha > 0


class Button:
    def __init__(self, rect, label, unit=None, selected=False):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.unit = unit
        self.selected = selected
        self.hovered = False

    def draw(self, screen):
        # Draw button background
        if self.selected:
            pygame.draw.rect(screen, ACCENT_COLOR, self.rect, border_radius=BUTTON_BORDER_RADIUS)
            text_color = BLACK
        elif self.hovered:
            pygame.draw.rect(screen, HOVER_COLOR, self.rect, border_radius=BUTTON_BORDER_RADIUS)
            pygame.draw.rect(screen, ACCENT_COLOR, self.rect, 2, border_radius=BUTTON_BORDER_RADIUS)
            text_color = WHITE
        else:
            pygame.draw.rect(screen, BLACK, self.rect, border_radius=BUTTON_BORDER_RADIUS)
            pygame.draw.rect(screen, LIGHT_GRAY, self.rect, 2, border_radius=BUTTON_BORDER_RADIUS)
            text_color = WHITE

        # Draw button text
        text_surface = BUTTON_FONT.render(self.label, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

    def update_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)


def draw_grid(screen, spacing):
    # Draw background
    screen.fill(BACKGROUND_COLOR)
    
    # Draw grid lines
    for x in range(0, SCREEN_WIDTH, spacing):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, SCREEN_HEIGHT), GRID_LINE_WIDTH)
    for y in range(0, SCREEN_HEIGHT, spacing):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (SCREEN_WIDTH, y), GRID_LINE_WIDTH)

    # Draw spacing indicator
    spacing_text = SMALL_FONT.render(f"Grid Spacing: {spacing}px", True, WHITE)
    screen.blit(spacing_text, (20, SCREEN_HEIGHT - 40))


class Slider:
    def __init__(self, center_x, center_y, height, min_value, max_value, initial_value):
        self.rect = pygame.Rect(center_x - 10, center_y - height // 2, 20, height)
        self.min_value = min_value
        self.max_value = max_value
        self.value = initial_value
        self.knob_y = self._calculate_knob_position()
        self.hovered = False
        self.dragging = False

    def _calculate_knob_position(self):
        ratio = (self.value - self.min_value) / (self.max_value - self.min_value)
        return int(self.rect.top + ratio * self.rect.height)

    def draw(self, screen):
        # Draw slider track
        pygame.draw.rect(screen, LIGHT_GRAY, self.rect, border_radius=10)
        
        # Draw current value on the left side
        value_text = SMALL_FONT.render(str(self.value), True, WHITE)
        value_rect = value_text.get_rect(midright=(self.rect.left - 10, self.knob_y))
        screen.blit(value_text, value_rect)

        # Draw knob
        knob_color = ACCENT_COLOR if self.hovered or self.dragging else LIGHT_BLUE
        pygame.draw.circle(screen, knob_color, (self.rect.centerx, self.knob_y), SLIDER_KNOB_RADIUS)
        pygame.draw.circle(screen, WHITE, (self.rect.centerx, self.knob_y), SLIDER_KNOB_RADIUS, 2)

    def update_knob_position(self, y):
        if self.rect.top <= y <= self.rect.bottom:
            self.knob_y = y
            ratio = (y - self.rect.top) / self.rect.height
            self.value = int(self.min_value + ratio * (self.max_value - self.min_value))

    def is_knob_clicked(self, pos):
        knob_rect = pygame.Rect(self.rect.centerx - SLIDER_KNOB_RADIUS, 
                              self.knob_y - SLIDER_KNOB_RADIUS, 
                              SLIDER_KNOB_RADIUS * 2, 
                              SLIDER_KNOB_RADIUS * 2)
        return knob_rect.collidepoint(pos)

    def update_hover(self, pos):
        knob_rect = pygame.Rect(self.rect.centerx - SLIDER_KNOB_RADIUS, 
                              self.knob_y - SLIDER_KNOB_RADIUS, 
                              SLIDER_KNOB_RADIUS * 2, 
                              SLIDER_KNOB_RADIUS * 2)
        self.hovered = knob_rect.collidepoint(pos)


def run(screen):
    button_spacing = 10
    button_width, button_height = 150, 50
    buttons = [
        Button((SCREEN_WIDTH // 4 - button_width // 2, SCREEN_HEIGHT - button_height - button_spacing, button_width,
                button_height), "cm", int(10 / PIXEL_TO_MM)),  # 10mm = 1cm
        Button((SCREEN_WIDTH // 2 - button_width // 2, SCREEN_HEIGHT - button_height - button_spacing, button_width,
                button_height), "in", int(25.4 / PIXEL_TO_MM)),  # 25.4mm = 1in
        Button((3 * SCREEN_WIDTH // 4 - button_width // 2, SCREEN_HEIGHT - button_height - button_spacing, button_width,
                button_height), "large", 150)
    ]

    selected_spacing = buttons[0].unit
    slider = Slider(SCREEN_WIDTH - 40, SCREEN_HEIGHT // 2, 200, 20, 200, selected_spacing)
    dragging_knob = False
    click_rings = []
    clock = pygame.time.Clock()

    home_button = Button((20, 20, 120, 45), "Exit")
    
    # Add title
    title_text = TITLE_FONT.render("HoloGrid", True, WHITE)
    title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 50))

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = map_coords(*event.pos)
                click_rings.append(ClickRing((x, y)))

                if home_button.is_clicked((x, y)):
                    return

                for button in buttons:
                    if button.is_clicked((x, y)):
                        selected_spacing = button.unit
                        slider.value = selected_spacing
                        slider.knob_y = slider._calculate_knob_position()
                        for b in buttons:
                            b.selected = False
                        button.selected = True

                if slider.is_knob_clicked((x, y)):
                    dragging_knob = True
                    slider.dragging = True

            elif event.type == pygame.MOUSEBUTTONUP:
                dragging_knob = False
                slider.dragging = False

            elif event.type == pygame.MOUSEMOTION:
                if dragging_knob:
                    x, y = map_coords(*event.pos)
                    slider.update_knob_position(y)
                    selected_spacing = slider.value
                    for b in buttons:
                        b.selected = False

        # Update hover states
        home_button.update_hover(mouse_pos)
        slider.update_hover(mouse_pos)
        for button in buttons:
            button.update_hover(mouse_pos)

        # Draw everything
        draw_grid(screen, selected_spacing)
        screen.blit(title_text, title_rect)

        for button in buttons:
            button.draw(screen)

        slider.draw(screen)
        home_button.draw(screen)

        for ring in click_rings[:]:
            ring.update()
            ring.draw(screen)
            if not ring.is_visible():
                click_rings.remove(ring)

        pygame.display.flip()
        clock.tick(60)


def home_screen(screen):
    clock = pygame.time.Clock()
    start_button = Button((SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 - 25, 240, 55), "Start Grid")
    
    # Add title and subtitle
    title_text = TITLE_FONT.render("HoloGrid", True, WHITE)
    subtitle_text = SMALL_FONT.render("Interactive Grid Visualization", True, LIGHT_GRAY)
    title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
    subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, title_rect.bottom + 20))

    while True:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.is_clicked(event.pos):
                    run(screen)

        screen.fill(BACKGROUND_COLOR)
        screen.blit(title_text, title_rect)
        screen.blit(subtitle_text, subtitle_rect)
        
        start_button.update_hover(mouse_pos)
        start_button.draw(screen)
        
        pygame.display.flip()
        clock.tick(60)


if __name__ == '__main__':
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption('HoloGrid')
    home_screen(screen)
