
import pygame
import psutil
import datetime
import os
import math
import random
import platform
import GPUtil
from dotenv import load_dotenv

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Load environment variables
load_dotenv()

# Screen settings
SCREEN_WIDTH = int(os.getenv('SCREEN_WIDTH', 1366))
SCREEN_HEIGHT = int(os.getenv('SCREEN_HEIGHT', 768))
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

# Fonts
FONT_PATH = "D:/HoloMat/Arame-Regular.ttf"
TITLE_FONT = pygame.font.Font(FONT_PATH, 60)
METRIC_FONT = pygame.font.Font(FONT_PATH, 36)
SMALL_FONT = pygame.font.Font(FONT_PATH, 24)
TINY_FONT = pygame.font.Font(FONT_PATH, 18)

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

    def update(self, value, details=None):
        self.value = value
        self.details = details or []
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

        glow = pygame.Surface((self.rect.w+20, self.rect.h+20), pygame.SRCALPHA)
        pygame.draw.rect(glow, (*Theme.GLOW[:3], self.glow_alpha), (10, 10, self.rect.w, self.rect.h), border_radius=12)
        screen.blit(glow, (self.rect.x - 10, self.rect.y - 10))

        pygame.draw.rect(screen, Theme.PANEL, self.rect, border_radius=12)
        title = SMALL_FONT.render(self.title, True, Theme.TEXT)
        screen.blit(title, (self.rect.x + 12, self.rect.y + 12))

        val = METRIC_FONT.render(f"{self.value:.1f}%", True, color)
        screen.blit(val, (self.rect.x + 12, self.rect.y + 44))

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

        if hovered and self.details:
            dsurf = pygame.Surface((250, len(self.details)*22+10), pygame.SRCALPHA)
            dsurf.fill((*Theme.PANEL, 230))
            for i, line in enumerate(self.details):
                txt = TINY_FONT.render(line, True, Theme.TEXT)
                dsurf.blit(txt, (8, 5 + i*22))
            screen.blit(dsurf, (self.rect.right + 10, self.rect.top))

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
            w = wmi.WMI(namespace="root\OpenHardwareMonitor")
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
        ]],
        "Memory": [mem.percent, [
            f"Used: {mem.used / 1e9:.1f}GB",
            f"Free: {mem.available / 1e9:.1f}GB"
        ]],
        "Disk": [disk.percent, [
            f"Used: {disk.used / 1e9:.1f}GB",
            f"Free: {disk.free / 1e9:.1f}GB"
        ]],
        "Network": [(net.bytes_sent + net.bytes_recv) / 1e9, [
            f"Upload: {net.bytes_sent / 1e6:.1f}MB",
            f"Download: {net.bytes_recv / 1e6:.1f}MB"
        ]],
        "Battery": [battery.percent if battery else 0, [
            f"Charging: {'Yes' if battery and battery.power_plugged else 'No'}"
        ]],
        "GPU": [gpu.load * 100 if gpu else 0, [
            f"{gpu.name}" if gpu else "No GPU"
        ]]
    }

def run(screen):
    clock = pygame.time.Clock()
    metrics = get_system_metrics()
    panel_w, panel_h = 300, 240
    pad = 30
    start_x = (SCREEN_WIDTH - 3*panel_w - 2*pad) // 2
    start_y = 100
    panels = []
    for i, (name, (val, detail)) in enumerate(metrics.items()):
        x = start_x + (i%3)*(panel_w + pad)
        y = start_y + (i//3)*(panel_h + pad)
        panels.append(MetricPanel(x, y, panel_w, panel_h, name))
        panels[-1].update(val, detail)

    particles = [{"x": random.randint(0, SCREEN_WIDTH),
                  "y": random.randint(0, SCREEN_HEIGHT),
                  "speed": random.uniform(0.3, 1.5),
                  "size": random.randint(1, 2),
                  "alpha": random.randint(30, 80)} for _ in range(60)]

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: return

        screen.fill(Theme.BG)

        # Particle Background
        for p in particles:
            p['y'] += p['speed']
            if p['y'] > SCREEN_HEIGHT:
                p['y'] = 0
                p['x'] = random.randint(0, SCREEN_WIDTH)
            pygame.draw.circle(screen, (*Theme.ACCENT, p['alpha']), (int(p['x']), int(p['y'])), p['size'])

        # Title
        title = TITLE_FONT.render("System Monitor", True, Theme.WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 50))
        screen.blit(title, title_rect)

        # Update and draw panels
        sys = get_system_metrics()
        mouse = pygame.mouse.get_pos()
        for i, (name, (val, detail)) in enumerate(sys.items()):
            panels[i].update(val, detail)
            panels[i].draw(screen, mouse)

        pygame.display.flip()
        clock.tick(60)

if __name__ == '__main__':
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption("System Monitor")
    run(screen)
