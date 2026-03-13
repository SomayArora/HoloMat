import pygame
import json
import psutil
import datetime
import os
import requests
import threading

WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
BLACK = (0, 0, 0)
DARK = (10, 10, 30)
GLOW_BLUE = (0, 200, 255)
SCROLL_BG = (20, 20, 50)
SCROLL_FG = (0, 200, 255)
CLICK_RADIUS = 25
chatlog_path = r"D:\\J.A.R.V.I.S. v2.0\\Backend\Data\\ChatLog.json"
exit_btn_rect = pygame.Rect(1230, 200, 120, 40)
typed_command = ""
scroll_offset = 0

key_map = {
    'Q': (707, 518), 'W': (788, 492), 'E': (850, 474), 'R': (911, 454), 'T': (967, 445),
    'Y': (1020, 435), 'U': (1071, 431), 'I': (1123, 426), 'O': (1174, 429), 'P': (1228, 429),
    'A': (732, 585), 'S': (821, 557), 'D': (887, 539), 'F': (949, 521), 'G': (1009, 512),
    'H': (1068, 507), 'J': (1130, 502), 'K': (1202, 502), 'L': (1287, 513),
    'Z': (753, 654), 'X': (849, 616), 'C': (916, 599), 'V': (978, 587), 'B': (1032, 579),
    'N': (1089, 574), 'M': (1142, 574),
    '1': (670, 439), '2': (727, 417), '3': (784, 398), '4': (842, 378), '5': (904, 369),
    '6': (958, 359), '7': (1009, 353), '8': (1056, 348), '9': (1106, 347), '0': (1156, 342),
    ' ': (975, 692), 'Enter': (201, 603), 'Backspace': (487, 624), '[]': (1291, 434)
}

def draw_glow_rect(surface, rect, color):
    glow = pygame.Surface((rect.width + 8, rect.height + 8), pygame.SRCALPHA)
    pygame.draw.rect(glow, color + (100,), glow.get_rect(), border_radius=10)
    surface.blit(glow, (rect.x - 4, rect.y - 4))

def compute_content_height(chatlog, max_width, font):
    line_height = font.get_linesize()
    total = 0
    for entry in chatlog:
        # Safely get content
        if isinstance(entry, dict):
            content = entry.get("content", "")
        else:
            content = str(entry)
        words = content.split()
        line = ""
        lines = []
        for w in words:
            t = line + w + " "
            if font.size(t)[0] < max_width:
                line = t
            else:
                lines.append(line)
                line = w + " "
        if line:
            lines.append(line)
        total += len(lines) * line_height + line_height
    return total

def draw_chatlog(surface, chatlog, rect, offset, font):
    padding = 10
    line_height = font.get_linesize()
    x, y0 = rect.x + padding, rect.y + padding - offset
    max_width = rect.width - 2 * padding
    viewport_h = rect.height - 2 * padding

    for entry in chatlog:
        # Safely get role and content
        if isinstance(entry, dict):
            role = entry.get("role", "user")
            content = entry.get("content", "")
        else:
            role = "user"
            content = str(entry)
        color = CYAN if role == "assistant" else WHITE
        align_right = (role == "assistant")
        words = content.split()
        line = ""
        lines = []
        for w in words:
            t = line + w + " "
            if font.size(t)[0] < max_width:
                line = t
            else:
                lines.append(line)
                line = w + " "
        if line:
            lines.append(line)
        for l in lines:
            txt = font.render(l, True, color)
            txt_r = txt.get_rect()
            if align_right:
                txt_r.topright = (rect.right - padding, y0)
            else:
                txt_r.topleft = (x, y0)
            surface.blit(txt, txt_r)
            y0 += line_height
        y0 += line_height

    pygame.draw.rect(surface, SCROLL_BG, (rect.right - 8, rect.y + padding, 8, viewport_h), border_radius=4)
    content_h = compute_content_height(chatlog, max_width, font)
    if content_h > viewport_h:
        max_off = content_h - viewport_h
        thumb_h = max(int(viewport_h * (viewport_h / content_h)), 30)
        thumb_y = rect.y + padding + int(offset * (viewport_h - thumb_h) / max_off)
        pygame.draw.rect(surface, SCROLL_FG, (rect.right - 6, thumb_y, 6, thumb_h), border_radius=3)

def get_system_info():
    date = datetime.datetime.now().strftime("%d/%m/%Y")
    time = datetime.datetime.now().strftime("%H:%M:%S")
    global weather_cache, weather_last_update
    # Update weather every 60 seconds in a thread
    if pygame.time.get_ticks() - weather_last_update > 60000:
        threading.Thread(target=update_weather, daemon=True).start()
    with weather_lock:
        weather = weather_cache
    battery = psutil.sensors_battery()
    if battery is not None:
        battery_percent = f"{battery.percent}%"
        battery_status = str(battery.power_plugged)
    else:
        battery_percent = "N/A"
        battery_status = "N/A"
    return [
        f"Date: {date}",
        f"Time: {time}",
        weather,
        f"CPU Usage: {psutil.cpu_percent()}%",
        f"RAM Usage: {psutil.virtual_memory().percent}%",
        f"Disk Usage: {psutil.disk_usage('/').percent}%",
        f"Battery: {battery_percent}",
        f"Battery Status: {battery_status}"
    ]

def draw_text(surface, lines, pos, w, h, font):
    x, y = pos[0], pos[1]
    lh = font.get_linesize()  # Use the actual font line height
    for ln in lines:
        words = ln.split()
        line = ""
        for word in words:
            test_line = line + word + " "
            if font.size(test_line)[0] <= w:
                line = test_line
            else:
                if y + lh > pos[1] + h:
                    return
                surface.blit(font.render(line, True, CYAN), (x, y))
                y += lh
                line = word + " "
        if line:
            if y + lh > pos[1] + h:
                return
            surface.blit(font.render(line, True, CYAN), (x, y))
            y += lh

def update_weather():
    global weather_cache, weather_last_update
    try:
        weather = requests.get("https://wttr.in/?format=1", timeout=2).text.strip()
    except:
        weather = "Weather: N/A"
    with weather_lock:
        weather_cache = f"Weather: {weather}"
        weather_last_update = pygame.time.get_ticks()

def scale_key_map(original_map, orig_w, orig_h, new_w, new_h, y_offset):
    scaled = {}
    for k, (x, y) in original_map.items():
        sx = int(x * new_w / orig_w)
        sy = int(y * new_h / orig_h) + y_offset
        scaled[k] = (sx, sy)
    return scaled

def run(screen):
    global scroll_offset, typed_command

    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    screen_width, screen_height = screen.get_size()

    font = pygame.font.Font(r"D:/HoloMat v2.0/Arame-Regular.ttf", int(screen_height * 0.03))
    clock = pygame.time.Clock()

    key_sound = pygame.mixer.Sound(r"D:\\HoloMat v2.0\\audio\\quick_click.wav")
    keyboard_img = pygame.image.load(r"D:\\HoloMat v2.0\\apps\\app_8\\GUI.jpg")
    keyboard_img = pygame.transform.scale(keyboard_img, (screen_width, int(screen_height * 0.58)))

    margin = int(screen_width * 0.007)
    orig_keyboard_w, orig_keyboard_h = 1366, 768  # Use the original image's design resolution
    keyboard_height = keyboard_img.get_height()
    keyboard_y_offset = screen_height - keyboard_height
    global key_map
    key_map = scale_key_map(key_map, orig_keyboard_w, orig_keyboard_h, screen_width, keyboard_height, keyboard_y_offset)
    panel_h = int(screen_height * 0.40)
    if panel_h + margin > screen_height - keyboard_height - margin:
        panel_h = screen_height - keyboard_height - 2 * margin
    panel_w = int((screen_width - 4 * margin) / 3)
    chatlog_rect = pygame.Rect(margin, margin, panel_w, panel_h)
    terminal_rect = pygame.Rect(2 * margin + panel_w, margin, panel_w, panel_h)
    sysinfo_rect = pygame.Rect(3 * margin + 2 * panel_w, margin, panel_w, panel_h)
    exit_btn_w, exit_btn_h = int(panel_w * 0.36), int(panel_h * 0.18)
    exit_btn_x = sysinfo_rect.right - exit_btn_w - margin
    exit_btn_y = sysinfo_rect.bottom - exit_btn_h - margin
    global exit_btn_rect
    exit_btn_rect = pygame.Rect(exit_btn_x, exit_btn_y, exit_btn_w, exit_btn_h)

    # --- Optimization: Load chat log once ---
    try:
        with open(chatlog_path, "r") as f:
            chat_lines = json.load(f)
    except Exception:
        chat_lines = []

    running = True
    needs_redraw = True  # Only redraw when something changes

    sys_info = get_system_info()  # Cache system info, update every second
    sysinfo_timer = pygame.time.get_ticks()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button in (4, 5) and chatlog_rect.collidepoint(event.pos):
                    max_off = max(compute_content_height(chat_lines, chatlog_rect.width - 60, font)
                                  - (chatlog_rect.height - 60), 0)
                    if event.button == 4:
                        scroll_offset = max(scroll_offset - 30, 0)
                    else:
                        scroll_offset = min(scroll_offset + 30, max_off)
                    needs_redraw = True
                if exit_btn_rect.collidepoint(event.pos):
                    running = False
                    continue
                x, y = event.pos
                clicked = False
                # Adjust y to be relative to the keyboard image
                rel_y = y - keyboard_y_offset
                if rel_y >= 0:
                    for key, (kx, ky) in key_map.items():
                        if abs(x - kx) <= CLICK_RADIUS and abs(rel_y - ky) <= CLICK_RADIUS:
                            key_sound.play()
                            if key == "Enter":
                                chat_lines.append({"role": "user", "content": typed_command.strip()})
                                with open(chatlog_path, "w") as f:
                                    json.dump(chat_lines[-50:], f, indent=2)
                                typed_command = ""
                                scroll_offset = compute_content_height(chat_lines, chatlog_rect.width - 20, font) - (
                                            chatlog_rect.height - 20)
                                needs_redraw = True
                                clicked = True
                            elif key == "Backspace":
                                typed_command = typed_command[:-1]
                                needs_redraw = True
                                clicked = True
                            else:
                                typed_command += key
                                needs_redraw = True
                                clicked = True
                            break
                if not clicked and y > int(screen_height * 0.5):
                    typed_command += "[KEY]"
                    needs_redraw = True
            elif event.type == pygame.KEYDOWN:
                key_sound.play()
                if event.key == pygame.K_BACKSPACE:
                    typed_command = typed_command[:-1]
                    needs_redraw = True
                elif event.key == pygame.K_RETURN:
                    chat_lines.append({"role": "user", "content": typed_command.strip()})
                    with open(chatlog_path, "w") as f:
                        json.dump(chat_lines[-50:], f, indent=2)
                    typed_command = ""
                    scroll_offset = compute_content_height(chat_lines, chatlog_rect.width - 20, font) - (chatlog_rect.height - 20)
                    needs_redraw = True
                else:
                    typed_command += event.unicode
                    needs_redraw = True

        # Update system info every second
        if pygame.time.get_ticks() - sysinfo_timer > 1000:
            sys_info = get_system_info()
            sysinfo_timer = pygame.time.get_ticks()
            needs_redraw = True

        if needs_redraw:
            screen.fill(BLACK)
            for r in (chatlog_rect, terminal_rect, sysinfo_rect):
                draw_glow_rect(screen, r, GLOW_BLUE)
                pygame.draw.rect(screen, (0, 0, 0), r, border_radius=10)

            draw_chatlog(screen, chat_lines, chatlog_rect, scroll_offset, font)
            draw_text(screen, [typed_command], (terminal_rect.x + 10, terminal_rect.y + 10), terminal_rect.width - 20, terminal_rect.height - 20, font)
            draw_text(screen, sys_info, (sysinfo_rect.x + 10, sysinfo_rect.y + 10), sysinfo_rect.width - 20, sysinfo_rect.height - 20, font)

            screen.blit(keyboard_img, (0, screen_height - keyboard_img.get_height()))
            draw_glow_rect(screen, exit_btn_rect, (255, 0, 0))
            pygame.draw.rect(screen, (50, 10, 10), exit_btn_rect, border_radius=10)
            screen.blit(font.render("EXIT", True, WHITE), (exit_btn_rect.x + exit_btn_rect.width // 4, exit_btn_rect.y + exit_btn_rect.height // 4))

            pygame.display.flip()
            needs_redraw = False

        clock.tick(60)

    return screen

weather_cache = "Weather: ..."
weather_last_update = 0
weather_lock = threading.Lock()