import pygame
import sys
import time

pygame.init()
pygame.font.init()

# Screen settings
WIDTH, HEIGHT = 1920, 1080
screen = None  # Global screen will be set in run()

# Fonts and colors
FONT = pygame.font.SysFont("consolas", 22)
TITLE_FONT = pygame.font.SysFont("consolas", 32, bold=True)
TEXT_COLOR = (0, 255, 255)
BG_COLOR = (10, 10, 20)
KEY_COLOR = (0, 180, 180)
KEY_HOVER = (0, 255, 255)
WHITE = (255, 255, 255)

# Cursor
cursor_visible = True
cursor_timer = 0
cursor_interval = 500

# Terminal data
lines = []
current_input = ""
keyboard = []

# ─────────────────────────────────────────────────────────────
# Command handling
def get_response(command):
    cmd = command.lower().strip()
    if cmd == "help":
        return [
            "Available Commands:",
            "- help            : Show this message",
            "- launch music    : Launch the music player",
            "- clear           : Clear the terminal",
            "- shutdown        : Exit terminal",
            "- status          : Show system status"
        ]
    elif cmd == "launch music":
        return ["🎵 Launching Music Player... (simulated)"]
    elif cmd == "status":
        return ["System is running at 99.8% efficiency."]
    elif cmd == "shutdown":
        return ["Shutting down..."]
    elif cmd == "clear":
        lines.clear()
        return []
    else:
        return [f"'{command}' is not recognized as a command. Type 'help'."]

# ─────────────────────────────────────────────────────────────
# GUI keyboard layout
keyboard_layout = [
    list("QWERTYUIOP"),
    list("ASDFGHJKL"),
    list("ZXCVBNM"),
    ["SPACE", "BACK", "ENTER", "CLEAR"]
]

class KeyButton:
    def __init__(self, label, x, y, w, h, action):
        self.label = label
        self.rect = pygame.Rect(x, y, w, h)
        self.action = action
        self.hovered = False

    def draw(self, surface):
        color = KEY_HOVER if self.hovered else KEY_COLOR
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=10)
        text = FONT.render(self.label, True, WHITE)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)

    def update(self, mouse_pos, click):
        self.hovered = self.rect.collidepoint(mouse_pos)
        if self.hovered and click:
            self.action(self.label)

def build_keyboard():
    global keyboard
    keyboard = []
    start_x = 300
    start_y = HEIGHT - 250
    key_w = 80
    key_h = 50
    padding = 10

    for row_index, row in enumerate(keyboard_layout[:3]):
        for i, key in enumerate(row):
            x = start_x + i * (key_w + padding)
            y = start_y + row_index * (key_h + padding)
            keyboard.append(KeyButton(key, x, y, key_w, key_h, handle_key))

    control_y = start_y + 3 * (key_h + padding)
    control_keys = keyboard_layout[3]
    control_widths = {"SPACE": 160, "BACK": 100, "ENTER": 100, "CLEAR": 100}
    x = start_x
    for key in control_keys:
        w = control_widths[key]
        keyboard.append(KeyButton(key, x, control_y, w, key_h, handle_key))
        x += w + padding

def handle_key(key):
    global current_input, lines
    if key == "ENTER":
        lines.append("> " + current_input)
        response = get_response(current_input)
        lines.extend(response)
        if current_input.strip().lower() == "shutdown":
            pygame.display.quit()
            pygame.time.wait(100)
            pygame.display.init()
            pygame.display.set_caption("Home Screen")
            return pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
        current_input = ""
    elif key == "BACK":
        current_input = current_input[:-1]
    elif key == "CLEAR":
        current_input = ""
    elif key == "SPACE":
        current_input += " "
    else:
        current_input += key

# ─────────────────────────────────────────────────────────────
# Drawing UI
def draw_terminal(screen):
    screen.fill(BG_COLOR)
    title = TITLE_FONT.render("JARVIS TERMINAL", True, TEXT_COLOR)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 20))

    y = 80
    for line in lines[-20:]:
        txt = FONT.render(line, True, TEXT_COLOR)
        screen.blit(txt, (40, y))
        y += 28

    input_text = "> " + current_input
    input_text += "_" if cursor_visible else " "
    input_surface = FONT.render(input_text, True, TEXT_COLOR)
    screen.blit(input_surface, (40, y))

    for key in keyboard:
        key.draw(screen)

    pygame.display.flip()

# ─────────────────────────────────────────────────────────────
# App Entry Point
def run(screen_ref=None):
    global screen, cursor_visible, cursor_timer

    pygame.display.quit()
    pygame.time.wait(100)
    pygame.display.init()
    pygame.display.set_caption("Jarvis Terminal")
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)

    build_keyboard()
    clock = pygame.time.Clock()
    running = True

    while running:
        now = pygame.time.get_ticks()
        if now - cursor_timer > cursor_interval:
            cursor_visible = not cursor_visible
            cursor_timer = now

        click = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                click = True

        mpos = pygame.mouse.get_pos()
        for key in keyboard:
            key.update(mpos, click)

        draw_terminal(screen)
        clock.tick(60)

    # Return updated screen for home screen to continue
    pygame.display.quit()
    pygame.time.wait(100)
    pygame.display.init()
    pygame.display.set_caption("Home Screen")
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    return screen
