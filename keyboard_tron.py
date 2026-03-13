import pygame
import sys

pygame.init()
WIDTH, HEIGHT = 1920, 1080
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("TRON Virtual Keyboard")

font = pygame.font.Font("D:\HoloMat\Arame-Regular.ttf", 36)
key_font = pygame.font.Font("D:\HoloMat\Arame-Regular.ttf", 28)

keys_layout = [
    "QWERTYUIOP",
    "ASDFGHJKL",
    "ZXCVBNM"
]

typed_text = ""
button_size = (80, 80)
gap = 10
start_y = 300
bg_color = (0, 0, 0)


def draw_glowing_button(x, y, w, h, label):
    glow_color = (0, 255, 255)
    base_color = (10, 20, 20)

    pygame.draw.rect(screen, glow_color, (x - 3, y - 3, w + 6, h + 6), border_radius=12)
    pygame.draw.rect(screen, base_color, (x, y, w, h), border_radius=12)

    text_surface = key_font.render(label, True, glow_color)
    text_rect = text_surface.get_rect(center=(x + w // 2, y + h // 2))
    screen.blit(text_surface, text_rect)
    return pygame.Rect(x, y, w, h)


def draw_keyboard():
    buttons = []
    y = start_y
    for row in keys_layout:
        x = (WIDTH - (len(row) * (button_size[0] + gap))) // 2
        row_buttons = []
        for ch in row:
            rect = draw_glowing_button(x, y, *button_size, ch)
            row_buttons.append((rect, ch))
            x += button_size[0] + gap
        buttons.extend(row_buttons)
        y += button_size[1] + gap
    return buttons


def draw_output():
    output_surface = font.render(typed_text, True, (0, 255, 255))
    screen.blit(output_surface, (100, 100))


def main():
    global typed_text
    clock = pygame.time.Clock()

    while True:
        screen.fill(bg_color)
        draw_output()
        buttons = draw_keyboard()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                for rect, ch in buttons:
                    if rect.collidepoint(event.pos):
                        typed_text += ch

        pygame.display.flip()
        clock.tick(60)


main()
