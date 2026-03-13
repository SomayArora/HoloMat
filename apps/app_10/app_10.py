import pygame
import psutil
import datetime
import os
import math
import random
import platform
import GPUtil
from dotenv import load_dotenv
import screen_brightness_control as sbc
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Initialize audio control
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))

# Load environment variables
load_dotenv()

# Screen settings
SCREEN_WIDTH = int(os.getenv('SCREEN_WIDTH', 1920))
SCREEN_HEIGHT = int(os.getenv('SCREEN_HEIGHT', 1080))
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

# Colors and Theme
class Theme:
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    LIGHT_BLUE = (0, 150, 255)
    ACCENT = (0, 200, 255)
    HOVER = (30, 30, 30)
    GRID = (20, 20, 20)
    BG = (0, 0, 0)
    PANEL = (15, 15, 20)
    TEXT = (200, 200, 200)
    GLOW = (0, 150, 255, 100)
    WARN = (255, 165, 0)
    CRIT = (255, 50, 50)
    GOOD = (0, 255, 0)
    SLIDER_BG = (40, 40, 40)
    SLIDER_FG = (0, 150, 255)

# Fonts
FONT_PATH = "D:/HoloMat v2.0/Arame-Regular.ttf"
# Responsive font sizes based on screen size
TITLE_FONT_SIZE = max(48, int(SCREEN_HEIGHT * 0.09))
METRIC_FONT_SIZE = 45
SMALL_FONT_SIZE =  38
TINY_FONT_SIZE = 25
TITLE_FONT = pygame.font.Font(FONT_PATH, TITLE_FONT_SIZE)
METRIC_FONT = pygame.font.Font(FONT_PATH, METRIC_FONT_SIZE)
SMALL_FONT = pygame.font.Font(FONT_PATH, SMALL_FONT_SIZE)
TINY_FONT = pygame.font.Font(FONT_PATH, TINY_FONT_SIZE)

class MetricPanel:
    def __init__(self, x, y, width, height, title, warning=80, critical=90):
        self.rect = pygame.Rect(x, y, width, height)
        self.title = title
        self.history = []
        self.max_points = 100
        self.warning = warning
        self.critical = critical
        self.value = 0
        self.trend = 0
        self.details = []
        self.glow_alpha = 0
        self.glow_dir = 1
        self.hover_alpha = 0
        self.component_name = ""

    def update(self, value, details=None, component_name=""):
        self.value = value
        self.component_name = component_name
        # Add component name as the first detail
        self.details = [component_name] + (details or [])
        self.history.append(value)
        if len(self.history) > self.max_points:
            self.history.pop(0)
        if len(self.history) > 1:
            self.trend = 1 if value > self.history[-2] else (-1 if value < self.history[-2] else 0)
        self.glow_alpha += 2 * self.glow_dir
        if self.glow_alpha >= 100 or self.glow_alpha <= 0:
            self.glow_dir *= -1

    def draw(self, screen, mouse):
        hovered = self.rect.collidepoint(mouse)
        color = Theme.WHITE
        if self.value >= self.critical: color = Theme.CRIT
        elif self.value >= self.warning: color = Theme.WARN

        # Update hover effect
        if hovered:
            self.hover_alpha = min(255, self.hover_alpha + 15)
        else:
            self.hover_alpha = max(0, self.hover_alpha - 15)

        # Draw glow effect
        glow = pygame.Surface((self.rect.w+20, self.rect.h+20), pygame.SRCALPHA)
        pygame.draw.rect(glow, (*Theme.GLOW[:3], self.glow_alpha), (10, 10, self.rect.w, self.rect.h), border_radius=12)
        screen.blit(glow, (self.rect.x - 10, self.rect.y - 10))

        # Draw panel background with hover effect
        panel_surface = pygame.Surface((self.rect.w, self.rect.h), pygame.SRCALPHA)
        pygame.draw.rect(panel_surface, (*Theme.PANEL, 255), (0, 0, self.rect.w, self.rect.h), border_radius=12)
        if self.hover_alpha > 0:
            pygame.draw.rect(panel_surface, (*Theme.ACCENT, self.hover_alpha//2), (0, 0, self.rect.w, self.rect.h), border_radius=12)
        screen.blit(panel_surface, self.rect)

        # Draw title
        title = SMALL_FONT.render(self.title, True, Theme.TEXT)
        screen.blit(title, (self.rect.x + 12, self.rect.y + 12))

        # Draw value
        val = METRIC_FONT.render(f"{self.value:.1f}%", True, color)
        screen.blit(val, (self.rect.x + 12, self.rect.y + 44))

        # Draw trend arrow
        if self.trend:
            arrow = "↑" if self.trend > 0 else "↓"
            tcol = Theme.CRIT if self.trend > 0 else Theme.GOOD
            trend = SMALL_FONT.render(arrow, True, tcol)
            screen.blit(trend, (self.rect.x + 150, self.rect.y + 44))
        
        # Draw graph
        graph = pygame.Rect(self.rect.x + 12, self.rect.y + 100, self.rect.w - 24, self.rect.h - 120)
        pygame.draw.rect(screen, Theme.GRID, graph, border_radius=8)
        if len(self.history) > 1:
            pts = [(graph.x + i * graph.w / (self.max_points-1), graph.bottom - val * graph.h / 100)
                   for i, val in enumerate(self.history)]
            pygame.draw.lines(screen, Theme.ACCENT, False, pts, 2)

        # Draw details on hover
        if hovered and self.details:
            # Create a semi-transparent overlay for details
            details_surface = pygame.Surface((self.rect.w - 24, len(self.details) * 22 + 10), pygame.SRCALPHA)
            details_surface.fill((*Theme.PANEL, 230))
            
            # Draw each detail line
            for i, line in enumerate(self.details):
                # Use accent color for component name
                color = Theme.ACCENT if i == 0 else Theme.TEXT
                txt = TINY_FONT.render(line, True, color)
                details_surface.blit(txt, (8, 5 + i*22))
            
            # Position the details at the bottom of the panel
            details_rect = details_surface.get_rect()
            details_rect.bottom = self.rect.bottom - 12
            details_rect.left = self.rect.left + 12
            
            # Draw the details surface
            screen.blit(details_surface, details_rect)

class Slider:
    def __init__(self, x, y, width, height, min_val=0, max_val=100, initial_val=50):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.dragging = False
        self.handle_radius = height // 2
        self.handle_pos = self._value_to_pos(initial_val)
        self.handle_rect = pygame.Rect(
            self.handle_pos - self.handle_radius,
            self.rect.y - self.handle_radius,
            self.handle_radius * 2,
            self.handle_radius * 2
        )

    def _value_to_pos(self, value):
        return self.rect.x + (value - self.min_val) / (self.max_val - self.min_val) * self.rect.width

    def _pos_to_value(self, pos):
        return self.min_val + (pos - self.rect.x) / self.rect.width * (self.max_val - self.min_val)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left mouse button
                # Check if click is on the slider track or handle
                if self.rect.collidepoint(event.pos) or self.handle_rect.collidepoint(event.pos):
                    self.dragging = True
                    # Update position immediately on click
                    pos = max(self.rect.x, min(event.pos[0], self.rect.right))
                    self.value = max(self.min_val, min(self._pos_to_value(pos), self.max_val))
                    self.handle_pos = self._value_to_pos(self.value)
                    self.handle_rect.centerx = int(self.handle_pos)
                    return True
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            pos = max(self.rect.x, min(event.pos[0], self.rect.right))
            self.value = max(self.min_val, min(self._pos_to_value(pos), self.max_val))
            self.handle_pos = self._value_to_pos(self.value)
            self.handle_rect.centerx = int(self.handle_pos)
            return True
        return False

    def draw(self, screen):
        # Draw slider track
        pygame.draw.rect(screen, Theme.SLIDER_BG, self.rect, border_radius=self.rect.height//2)
        
        # Draw filled portion
        fill_rect = pygame.Rect(self.rect.x, self.rect.y, 
                              int(self.handle_pos - self.rect.x), self.rect.height)
        pygame.draw.rect(screen, Theme.SLIDER_FG, fill_rect, border_radius=self.rect.height//2)
        
        # Draw handle with hover effect
        handle_color = Theme.ACCENT if self.dragging else Theme.WHITE
        pygame.draw.circle(screen, handle_color, 
                         (int(self.handle_pos), self.rect.centery), 
                         self.handle_radius)
        
        # Draw value text
        value_text = TINY_FONT.render(f"{int(self.value)}%", True, Theme.TEXT)
        text_rect = value_text.get_rect(midtop=(self.handle_pos, self.rect.bottom + 5))
        screen.blit(value_text, text_rect)

class SettingsScreen:
    def __init__(self):
        self.active = False
        # Get current brightness and volume values
        try:
            current_brightness = sbc.get_brightness()[0]
        except:
            current_brightness = 50
        try:
            # Use getattr to avoid linter error for COM method
            current_volume = int(getattr(volume, 'GetMasterVolumeLevelScalar')() * 100)
        except:
            current_volume = 50
            
        # Basic settings - Initialize with placeholder y, actual y set in draw
        self.brightness_slider = Slider(SCREEN_WIDTH//4, 0, 
                                      SCREEN_WIDTH//2, 20, 0, 100, current_brightness)
        self.volume_slider = Slider(SCREEN_WIDTH//4, 0, 
                                  SCREEN_WIDTH//2, 20, 0, 100, current_volume)
        
        # Display settings - Initialize with placeholder y, actual y set in draw
        self.refresh_rate_slider = Slider(SCREEN_WIDTH//4, 0,
                                        SCREEN_WIDTH//2, 20, 30, 240, 60)
        
        self.back_button = {
            'rect': pygame.Rect(20, 20, 180, 70),
            'hover': False,
            'alpha': 0
        }
        self.last_brightness = current_brightness
        self.last_volume = current_volume
        self.last_refresh_rate = 60

    def handle_event(self, event):
        if not self.active:
            return False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button['rect'].collidepoint(event.pos):
                self.active = False
                return True

        # Handle slider events
        brightness_changed = self.brightness_slider.handle_event(event)
        volume_changed = self.volume_slider.handle_event(event)
        refresh_rate_changed = self.refresh_rate_slider.handle_event(event)

        # Apply changes if sliders were moved
        if brightness_changed and self.brightness_slider.value != self.last_brightness:
            try:
                sbc.set_brightness(self.brightness_slider.value)
                self.last_brightness = self.brightness_slider.value
            except:
                pass

        if volume_changed and self.volume_slider.value != self.last_volume:
            try:
                # Use getattr to avoid linter error for COM method
                getattr(volume, 'SetMasterVolumeLevelScalar')(self.volume_slider.value / 100, None)
                self.last_volume = self.volume_slider.value
            except:
                pass

        if refresh_rate_changed and self.refresh_rate_slider.value != self.last_refresh_rate:
            self.last_refresh_rate = self.refresh_rate_slider.value
            # Note: Actual refresh rate change would require additional system-specific code

        return False

    def draw(self, screen):
        if not self.active:
            return

        # Draw semi-transparent background
        overlay = pygame.Surface(SCREEN_SIZE, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        # Draw title
        title = TITLE_FONT.render("Settings", True, Theme.WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 80))
        screen.blit(title, title_rect)

        # Define vertical layout parameters
        current_y = 150 # Starting Y position for the first section's title
        padding = 30 # Equal spacing between all elements

        # --- Basic Settings Section ---
        # Basic Settings Title
        section_title_render = METRIC_FONT.render("Basic Settings", True, Theme.ACCENT)
        section_title_rect = section_title_render.get_rect(topleft=(SCREEN_WIDTH//4, current_y))
        screen.blit(section_title_render, section_title_rect.topleft)
        current_y = section_title_rect.bottom + padding

        # Brightness Label and Slider
        brightness_label_render = METRIC_FONT.render("Brightness", True, Theme.TEXT)
        brightness_label_rect = brightness_label_render.get_rect(topleft=(SCREEN_WIDTH//4, current_y))
        screen.blit(brightness_label_render, brightness_label_rect.topleft)
        current_y = brightness_label_rect.bottom + padding

        self.brightness_slider.rect.y = current_y
        self.brightness_slider.handle_rect.centery = self.brightness_slider.rect.centery
        self.brightness_slider.draw(screen)
        current_y = current_y + self.brightness_slider.rect.height + padding

        # Volume Label and Slider
        volume_label_render = METRIC_FONT.render("Volume", True, Theme.TEXT)
        volume_label_rect = volume_label_render.get_rect(topleft=(SCREEN_WIDTH//4, current_y))
        screen.blit(volume_label_render, volume_label_rect.topleft)
        current_y = volume_label_rect.bottom + padding

        self.volume_slider.rect.y = current_y
        self.volume_slider.handle_rect.centery = self.volume_slider.rect.centery
        self.volume_slider.draw(screen)
        current_y = current_y + self.volume_slider.rect.height + padding

        # --- Display Settings Section ---
        # Display Settings Title
        display_settings_title_render = METRIC_FONT.render("Display Settings", True, Theme.ACCENT)
        display_settings_title_rect = display_settings_title_render.get_rect(topleft=(SCREEN_WIDTH//4, current_y))
        screen.blit(display_settings_title_render, display_settings_title_rect.topleft)
        current_y = display_settings_title_rect.bottom + padding

        # Refresh Rate Label and Slider
        refresh_label_render = METRIC_FONT.render("Refresh Rate", True, Theme.TEXT)
        refresh_label_rect = refresh_label_render.get_rect(topleft=(SCREEN_WIDTH//4, current_y))
        screen.blit(refresh_label_render, refresh_label_rect.topleft)
        current_y = refresh_label_rect.bottom + padding

        self.refresh_rate_slider.rect.y = current_y
        self.refresh_rate_slider.handle_rect.centery = self.refresh_rate_slider.rect.centery
        self.refresh_rate_slider.draw(screen)

        # Draw back button
        mouse_pos = pygame.mouse.get_pos()
        self.back_button['hover'] = self.back_button['rect'].collidepoint(mouse_pos)
        self.back_button['alpha'] = min(255, self.back_button['alpha'] + 15) if self.back_button['hover'] else max(0, self.back_button['alpha'] - 15)

        button_surface = pygame.Surface((self.back_button['rect'].w, self.back_button['rect'].h), pygame.SRCALPHA)
        pygame.draw.rect(button_surface, (*Theme.PANEL, 255), (0, 0, button_surface.get_width(), button_surface.get_height()), border_radius=10)
        if self.back_button['alpha'] > 0:
            pygame.draw.rect(button_surface, (*Theme.ACCENT, self.back_button['alpha']//2), 
                           (0, 0, button_surface.get_width(), button_surface.get_height()), border_radius=10)
        screen.blit(button_surface, self.back_button['rect'])

        back_text = METRIC_FONT.render("Back", True, Theme.TEXT)
        text_rect = back_text.get_rect(center=self.back_button['rect'].center)
        screen.blit(back_text, text_rect)

def get_system_metrics():
    try:
        gpus = GPUtil.getGPUs()
        gpu = gpus[0] if gpus else None
    except:
        gpu = None
    cpu_freq = psutil.cpu_freq()
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    net = psutil.net_io_counters()
    battery = psutil.sensors_battery()
    cpu_temp = "N/A"
    try:
        if platform.system() == "Windows":
            import wmi
            w = wmi.WMI(namespace="root\\OpenHardwareMonitor")
            sensors = w.Sensor()
            for s in sensors:
                if s.SensorType == 'Temperature' and 'CPU' in s.Name:
                    cpu_temp = f"{s.Value:.1f}°C"
                    break
    except:
        pass

    return {
        "CPU": [psutil.cpu_percent(), [
            f"Cores: {psutil.cpu_count()}",
            f"Freq: {cpu_freq.current:.1f}MHz" if cpu_freq else "Freq: N/A",
            f"Temp: {cpu_temp}"
        ], "CPU: i5-14400F 14TH GEN"],
        "Memory": [mem.percent, [
            f"Used: {mem.used / 1e9:.1f}GB",
            f"Free: {mem.available / 1e9:.1f}GB"
        ], f"RAM: {mem.total / 1e9:.0f}GB"],
        "Disk": [disk.percent, [
            f"Used: {disk.used / 1e9:.1f}GB",
            f"Free: {disk.free / 1e9:.1f}GB"
        ], f"Storage: {disk.total / 1e9:.0f}GB"],
        "Network": [(net.bytes_sent + net.bytes_recv) / 1e9, [
            f"Upload: {net.bytes_sent / 1e6:.1f}MB",
            f"Download: {net.bytes_recv / 1e6:.1f}MB"
        ], "Network: Active"],
        "Battery": [battery.percent if battery else 0, [
            f"Charging: {'Yes' if battery and battery.power_plugged else 'No'}"
        ], f"Battery: {battery.percent}%" if battery else "Battery: N/A"],
        "GPU": [gpu.load * 100 if gpu else 0, [
            f"{gpu.name}" if gpu else "No GPU"
        ], f"GPU: {gpu.name}" if gpu else "GPU: None"]
    }

def run(screen):
    clock = pygame.time.Clock()
    metrics = get_system_metrics()
    # Calculate panel and button sizes/positions dynamically (moderate)
    num_cols = 3
    num_rows = 2
    panel_w = int(SCREEN_WIDTH * 0.295)  # between 0.28 and 0.32
    panel_h = int(SCREEN_HEIGHT * 0.385) # between 0.32 and 0.37
    pad_x = int(SCREEN_WIDTH * 0.027)    # between 0.025 and 0.03
    pad_y = int(SCREEN_HEIGHT * 0.035)   # between 0.03 and 0.04
    total_width = num_cols * panel_w + (num_cols - 1) * pad_x
    total_height = num_rows * panel_h + (num_rows - 1) * pad_y
    start_x = (SCREEN_WIDTH - total_width) // 2
    start_y = int(SCREEN_HEIGHT * 0.115) # between 0.10 and 0.13
    panels = []
    for i, (name, (val, detail, component)) in enumerate(metrics.items()):
        x = start_x + (i % num_cols) * (panel_w + pad_x)
        y = start_y + (i // num_cols) * (panel_h + pad_y)
        panels.append(MetricPanel(x, y, panel_w, panel_h, name))
        panels[-1].update(val, detail, component)

    # Create exit button with moderate size, proportional to screen
    exit_button = {
        'rect': pygame.Rect(int(SCREEN_WIDTH * 0.017), int(SCREEN_HEIGHT * 0.022), int(SCREEN_WIDTH * 0.10), int(SCREEN_HEIGHT * 0.07)),
        'hover': False,
        'alpha': 0
    }

    # Create settings button, moderate size
    settings_button = {
        'rect': pygame.Rect(SCREEN_WIDTH - int(SCREEN_WIDTH * 0.15), int(SCREEN_HEIGHT * 0.022), int(SCREEN_WIDTH * 0.13), int(SCREEN_HEIGHT * 0.08)),
        'hover': False,
        'alpha': 0
    }

    # Create settings screen
    settings_screen = SettingsScreen()

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: return
            if e.type == pygame.MOUSEBUTTONDOWN or e.type == pygame.MOUSEBUTTONUP or e.type == pygame.MOUSEMOTION:
                if not settings_screen.active:
                    if e.type == pygame.MOUSEBUTTONDOWN and exit_button['rect'].collidepoint(e.pos):
                        return
                    if e.type == pygame.MOUSEBUTTONDOWN and settings_button['rect'].collidepoint(e.pos):
                        settings_screen.active = True
                else:
                    if settings_screen.handle_event(e):
                        continue

        # Fill screen with pure black
        screen.fill((0, 0, 0))

        if not settings_screen.active:
            # Update button hover states
            mouse_pos = pygame.mouse.get_pos()
            exit_button['hover'] = exit_button['rect'].collidepoint(mouse_pos)
            exit_button['alpha'] = min(255, exit_button['alpha'] + 15) if exit_button['hover'] else max(0, exit_button['alpha'] - 15)
            
            settings_button['hover'] = settings_button['rect'].collidepoint(mouse_pos)
            settings_button['alpha'] = min(255, settings_button['alpha'] + 15) if settings_button['hover'] else max(0, settings_button['alpha'] - 15)

            # Draw exit button
            button_surface = pygame.Surface((exit_button['rect'].w, exit_button['rect'].h), pygame.SRCALPHA)
            pygame.draw.rect(button_surface, (*Theme.PANEL, 255), (0, 0, exit_button['rect'].w, exit_button['rect'].h), border_radius=10)
            if exit_button['alpha'] > 0:
                pygame.draw.rect(button_surface, (*Theme.ACCENT, exit_button['alpha']//2), 
                               (0, 0, exit_button['rect'].w, exit_button['rect'].h), border_radius=10)
            screen.blit(button_surface, exit_button['rect'])

            # Draw settings button
            settings_surface = pygame.Surface((settings_button['rect'].w, settings_button['rect'].h), pygame.SRCALPHA)
            pygame.draw.rect(settings_surface, (*Theme.PANEL, 255), (0, 0, settings_button['rect'].w, settings_button['rect'].h), border_radius=10)
            if settings_button['alpha'] > 0:
                pygame.draw.rect(settings_surface, (*Theme.ACCENT, settings_button['alpha']//2), 
                               (0, 0, settings_button['rect'].w, settings_button['rect'].h), border_radius=10)
            screen.blit(settings_surface, settings_button['rect'])

            # Draw exit text
            exit_text = METRIC_FONT.render("Exit", True, Theme.TEXT)
            text_rect = exit_text.get_rect(center=exit_button['rect'].center)
            screen.blit(exit_text, text_rect)

            # Draw settings text
            settings_text = METRIC_FONT.render("Settings", True, Theme.TEXT)
            settings_text_rect = settings_text.get_rect(center=settings_button['rect'].center)
            screen.blit(settings_text, settings_text_rect)

            # Title
            title = TITLE_FONT.render("System Monitor", True, Theme.WHITE)
            title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 50))
            screen.blit(title, title_rect)

            # Update and draw panels
            sys = get_system_metrics()
            for i, (name, (val, detail, component)) in enumerate(sys.items()):
                panels[i].update(val, detail, component)
                panels[i].draw(screen, mouse_pos)

        # Draw settings screen if active
        settings_screen.draw(screen)

        pygame.display.flip()
        clock.tick(60)

if __name__ == '__main__':
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption("System Monitor")
    run(screen)
