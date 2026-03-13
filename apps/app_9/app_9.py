import pygame
import requests
import datetime
import os
from dotenv import load_dotenv
import math
import json

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Load environment variables
load_dotenv()

# Screen settings
infoObject = pygame.display.Info()
SCREEN_WIDTH = infoObject.current_w
SCREEN_HEIGHT = infoObject.current_h
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

# Add get_scaled_font definition here so it is available before use
def get_scaled_font(size_ratio):
    # size_ratio: e.g. 0.05 for 5% of screen height
    return pygame.font.Font("D:\\HoloMat v2.0\\Arame-Regular.ttf", int(SCREEN_HEIGHT * size_ratio))

# Fonts
TITLE_FONT = get_scaled_font(0.075)
BUTTON_FONT = get_scaled_font(0.045)
MEASUREMENT_FONT = get_scaled_font(0.032)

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
    BUTTON_HOVER = (40, 40, 45)
    BUTTON_ACTIVE = (50, 50, 55)
    PANEL_GLOW = (0, 100, 255, 30)

class Button:
    def __init__(self, x, y, width, height, text, font_size=36):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = BUTTON_FONT
        self.is_hovered = False
        self.is_active = False

    def draw(self, screen):
        if self.is_active:
            color = Theme.BUTTON_ACTIVE
            offset = 2
        elif self.is_hovered:
            color = Theme.BUTTON_HOVER
            offset = 0
        else:
            color = Theme.PANEL
            offset = 0

        # Draw button shadow
        shadow_rect = self.rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        pygame.draw.rect(screen, (0, 0, 0, 128), shadow_rect, border_radius=15)
        
        # Draw main button
        button_rect = self.rect.copy()
        button_rect.x += offset
        button_rect.y += offset
        pygame.draw.rect(screen, color, button_rect, border_radius=15)
        pygame.draw.rect(screen, Theme.ACCENT, button_rect, 3, border_radius=15)
        
        # Draw text with shadow
        text_surface = self.font.render(self.text, True, Theme.WHITE)
        text_rect = text_surface.get_rect(center=button_rect.center)
        shadow_surface = self.font.render(self.text, True, (0, 0, 0, 128))
        shadow_rect = text_rect.copy()
        shadow_rect.x += 2
        shadow_rect.y += 2
        screen.blit(shadow_surface, shadow_rect)
        screen.blit(text_surface, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_hovered:
                self.is_active = True
                return True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.is_active = False
        return False

class CitySelector:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.font = get_scaled_font(0.035)
        self.is_expanded = False
        self.selected_city = "Delhi, India"
        self.cities = [
            "Delhi, India",
            "New York, USA",
            "London, UK",
            "Tokyo, Japan",
            "Paris, France",
            "Sydney, Australia",
            "Dubai, UAE",
            "Singapore, Singapore",
            "Moscow, Russia",
            "Cairo, Egypt"
        ]
        self.item_height = int(SCREEN_HEIGHT * 0.055)
        self.hovered_index = -1
        self.animation_offset = 0
        self._is_hovered = False

    def draw(self, screen):
        # Draw shadow
        shadow_rect = self.rect.copy()
        shadow_rect.x += 2
        shadow_rect.y += 2
        pygame.draw.rect(screen, Theme.BLACK, shadow_rect, border_radius=8)
        
        # Draw main button
        color = Theme.BUTTON_HOVER if self.is_hovered else Theme.PANEL
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, Theme.ACCENT, self.rect, 2, border_radius=8)
        
        # Draw selected city
        text_surface = self.font.render(self.selected_city, True, Theme.WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

        # Draw dropdown if expanded
        if self.is_expanded:
            dropdown_rect = pygame.Rect(
                self.rect.x,
                self.rect.y + self.rect.height,
                self.rect.width,
                len(self.cities) * self.item_height
            )
            
            # Draw dropdown shadow
            shadow_rect = dropdown_rect.copy()
            shadow_rect.x += 2
            shadow_rect.y += 2
            pygame.draw.rect(screen, Theme.BLACK, shadow_rect, border_radius=8)
            
            # Draw dropdown background
            pygame.draw.rect(screen, Theme.PANEL, dropdown_rect, border_radius=8)
            pygame.draw.rect(screen, Theme.ACCENT, dropdown_rect, 2, border_radius=8)

            for i, city in enumerate(self.cities):
                item_rect = pygame.Rect(
                    self.rect.x,
                    self.rect.y + self.rect.height + i * self.item_height,
                    self.rect.width,
                    self.item_height
                )
                
                # Highlight hovered item
                if i == self.hovered_index:
                    pygame.draw.rect(screen, Theme.BUTTON_HOVER, item_rect, border_radius=8)
                
                # Draw city name
                text_surface = self.font.render(city, True, Theme.WHITE)
                text_rect = text_surface.get_rect(midleft=(item_rect.x + 15, item_rect.centery))
                screen.blit(text_surface, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
            
            if self.is_expanded:
                # Check if mouse is over any dropdown item
                for i in range(len(self.cities)):
                    item_rect = pygame.Rect(
                        self.rect.x,
                        self.rect.y + self.rect.height + i * self.item_height,
                        self.rect.width,
                        self.item_height
                    )
                    if item_rect.collidepoint(event.pos):
                        self.hovered_index = i
                        return
                self.hovered_index = -1

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.is_expanded = not self.is_expanded
                return True
            
            if self.is_expanded:
                # Check if clicked on a dropdown item
                for i, city in enumerate(self.cities):
                    item_rect = pygame.Rect(
                        self.rect.x,
                        self.rect.y + self.rect.height + i * self.item_height,
                        self.rect.width,
                        self.item_height
                    )
                    if item_rect.collidepoint(event.pos):
                        self.selected_city = city
                        self.is_expanded = False
                        return True

        return False

    @property
    def is_hovered(self):
        return self._is_hovered

    @is_hovered.setter
    def is_hovered(self, value):
        self._is_hovered = value

# Weather API settings
API_KEY = "07ec88fce4e59fed2f7e7e49a2353d0d"
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "http://api.openweathermap.org/data/2.5/forecast"

class WeatherApp:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font_large = get_scaled_font(0.065)
        self.font_medium = get_scaled_font(0.045)
        self.font_small = get_scaled_font(0.032)
        self.font_forecast = get_scaled_font(0.037)
        self.city_selector = CitySelector(
            int(SCREEN_WIDTH * 0.026),  # x
            int(SCREEN_HEIGHT * 0.018), # y
            int(SCREEN_WIDTH * 0.22),   # width (increased)
            int(SCREEN_HEIGHT * 0.08)   # height (increased)
        )
        self.weather_data = None
        self.forecast_data = None
        self.last_update = 0
        self.update_interval = 300  # Update every 5 minutes
        self.animation_offset = 0
        self.exit_button = Button(
            SCREEN_WIDTH - int(SCREEN_WIDTH * 0.085),
            int(SCREEN_HEIGHT * 0.018),
            int(SCREEN_WIDTH * 0.075),
            int(SCREEN_HEIGHT * 0.08),
            "Exit"
        )
        self.weather_icons = {}
        self.load_weather_icons()
        self.load_weather_data()

    def load_weather_icons(self):
        # Create assets directory if it doesn't exist
        assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
        if not os.path.exists(assets_dir):
            os.makedirs(assets_dir)
            
        # Weather icon mapping
        icon_mapping = {
            'thunderstorm': '11d.png',
            'drizzle': '09d.png',
            'rain': '10d.png',
            'snow': '13d.png',
            'clear': '01d.png',
            'few_clouds': '02d.png',
            'scattered_clouds': '03d.png',
            'broken_clouds': '04d.png',
            'mist': '50d.png'
        }
        
        # Load each icon
        for weather_type, icon_name in icon_mapping.items():
            icon_path = os.path.join(assets_dir, icon_name)
            if os.path.exists(icon_path):
                self.weather_icons[weather_type] = pygame.image.load(icon_path)
            else:
                print(f"Warning: Icon {icon_name} not found in assets directory")

    def get_weather_icon(self, weather_id):
        if weather_id >= 200 and weather_id < 300:  # Thunderstorm
            return self.weather_icons.get('thunderstorm')
        elif weather_id >= 300 and weather_id < 400:  # Drizzle
            return self.weather_icons.get('drizzle')
        elif weather_id >= 500 and weather_id < 600:  # Rain
            return self.weather_icons.get('rain')
        elif weather_id >= 600 and weather_id < 700:  # Snow
            return self.weather_icons.get('snow')
        elif weather_id == 800:  # Clear
            return self.weather_icons.get('clear')
        elif weather_id == 801:  # Few clouds
            return self.weather_icons.get('few_clouds')
        elif weather_id == 802:  # Scattered clouds
            return self.weather_icons.get('scattered_clouds')
        elif weather_id >= 803 and weather_id < 900:  # Broken clouds
            return self.weather_icons.get('broken_clouds')
        elif weather_id >= 700 and weather_id < 800:  # Atmosphere
            return self.weather_icons.get('mist')
        else:  # Default to broken clouds
            return self.weather_icons.get('broken_clouds')

    def draw_weather_icon(self, weather_id, x, y, size):
        icon = self.get_weather_icon(weather_id)
        if icon:
            # Scale the icon to the desired size
            scaled_icon = pygame.transform.scale(icon, (size, size))
            # Center the icon at the given position
            icon_rect = scaled_icon.get_rect(center=(x, y))
            self.screen.blit(scaled_icon, icon_rect)
        else:
            # Fallback to the original drawing method if icon is not found
            self.draw_fallback_weather_icon(weather_id, x, y, size)

    def draw_fallback_weather_icon(self, weather_id, x, y, size):
        # Original weather icon drawing code as fallback
        if weather_id >= 200 and weather_id < 300:  # Thunderstorm
            color = Theme.WARN
            pygame.draw.circle(self.screen, color, (x, y), size)
            pygame.draw.line(self.screen, Theme.WHITE, (x-size//2, y), (x+size//2, y), 3)
        elif weather_id >= 300 and weather_id < 400:  # Drizzle
            color = Theme.LIGHT_BLUE
            for i in range(3):
                pygame.draw.circle(self.screen, color, (x-size//2 + i*size//2, y), size//3)
        elif weather_id >= 500 and weather_id < 600:  # Rain
            color = Theme.LIGHT_BLUE
            for i in range(5):
                pygame.draw.line(self.screen, color, (x-size//2 + i*size//4, y-size//2), 
                               (x-size//2 + i*size//4, y+size//2), 2)
        elif weather_id >= 600 and weather_id < 700:  # Snow
            color = Theme.WHITE
            for i in range(3):
                pygame.draw.circle(self.screen, color, (x-size//2 + i*size//2, y), size//3)
        elif weather_id >= 700 and weather_id < 800:  # Atmosphere
            color = Theme.TEXT
            pygame.draw.circle(self.screen, color, (x, y), size)
        elif weather_id == 800:  # Clear
            color = Theme.GOOD
            pygame.draw.circle(self.screen, color, (x, y), size)
        else:  # Clouds
            color = Theme.TEXT
            pygame.draw.circle(self.screen, color, (x, y), size)
            pygame.draw.circle(self.screen, Theme.BG, (x-size//4, y-size//4), size//2)

    def load_weather_data(self):
        try:
            # Current weather
            params = {
                'q': self.city_selector.selected_city,
                'appid': API_KEY,
                'units': 'metric'
            }
            response = requests.get(BASE_URL, params=params)
            self.weather_data = response.json()

            # Forecast
            forecast_response = requests.get(FORECAST_URL, params=params)
            self.forecast_data = forecast_response.json()
            self.last_update = pygame.time.get_ticks()
        except Exception as e:
            print(f"Error loading weather data: {e}")

    def draw_current_weather(self):
        if not self.weather_data:
            return

        # Draw title
        title_text = TITLE_FONT.render("Holo Weather", True, Theme.WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, int(SCREEN_HEIGHT * 0.05)))
        self.screen.blit(title_text, title_rect)

        # Main weather panel with shadow
        panel_y = int(SCREEN_HEIGHT * 0.12)  # Increased gap below title
        panel_height = int(SCREEN_HEIGHT * 0.45)  # Increased height
        panel_rect = pygame.Rect(
            int(SCREEN_WIDTH * 0.01),
            panel_y,
            int(SCREEN_WIDTH * 0.98),
            panel_height
        )
        shadow_rect = panel_rect.copy()
        shadow_rect.x += int(SCREEN_WIDTH * 0.001)
        shadow_rect.y += int(SCREEN_HEIGHT * 0.002)
        pygame.draw.rect(self.screen, Theme.BLACK, shadow_rect, border_radius=round(SCREEN_HEIGHT * 0.009))
        pygame.draw.rect(self.screen, Theme.PANEL, panel_rect, border_radius=round(SCREEN_HEIGHT * 0.009))
        pygame.draw.rect(self.screen, Theme.ACCENT, panel_rect, 2, border_radius=round(SCREEN_HEIGHT * 0.009))
        
        # City and temperature
        city_text = self.font_large.render(f"{self.city_selector.selected_city}", True, Theme.WHITE)
        temp = self.weather_data['main']['temp']
        temp_text = self.font_large.render(f"{temp:.1f}°C", True, Theme.ACCENT)
        
        # Add text shadows
        shadow_city = self.font_large.render(f"{self.city_selector.selected_city}", True, Theme.BLACK)
        shadow_temp = self.font_large.render(f"{temp:.1f}°C", True, Theme.BLACK)
        
        city_x = int(SCREEN_WIDTH * 0.026)
        city_y = int(SCREEN_HEIGHT * 0.148)
        temp_x = int(SCREEN_WIDTH * 0.026)
        temp_y = int(SCREEN_HEIGHT * 0.221)
        self.screen.blit(shadow_city, (city_x + 1, city_y + 1))
        self.screen.blit(shadow_temp, (temp_x + 1, temp_y + 1))
        self.screen.blit(city_text, (city_x, city_y))
        self.screen.blit(temp_text, (temp_x, temp_y))

        # Weather description
        weather_desc = self.weather_data['weather'][0]['description'].capitalize()
        desc_text = self.font_medium.render(weather_desc, True, Theme.TEXT)
        shadow_desc = self.font_medium.render(weather_desc, True, Theme.BLACK)
        desc_x = int(SCREEN_WIDTH * 0.026)
        desc_y = int(SCREEN_HEIGHT * 0.296)
        self.screen.blit(shadow_desc, (desc_x + 1, desc_y + 1))
        self.screen.blit(desc_text, (desc_x, desc_y))

        # Weather icon - size and position relative
        weather_id = self.weather_data['weather'][0]['id']
        icon_x = int(SCREEN_WIDTH * 0.78)
        icon_y = int(SCREEN_HEIGHT * 0.36)
        icon_size = int(SCREEN_HEIGHT * 0.54)
        self.draw_weather_icon(weather_id, icon_x, icon_y, icon_size)

        # Additional weather info
        humidity = self.weather_data['main']['humidity']
        wind_speed = self.weather_data['wind']['speed']
        
        info_text = [
            f"Humidity: {humidity}%",
            f"Wind: {wind_speed} m/s"
        ]
        info_x = int(SCREEN_WIDTH * 0.026)
        info_y = int(SCREEN_HEIGHT * 0.366)
        info_spacing = int(SCREEN_HEIGHT * 0.037)
        for i, text in enumerate(info_text):
            text_surface = self.font_small.render(text, True, Theme.TEXT)
            shadow_surface = self.font_small.render(text, True, Theme.BLACK)
            self.screen.blit(shadow_surface, (info_x + 1, info_y + i*info_spacing + 1))
            self.screen.blit(text_surface, (info_x, info_y + i*info_spacing))

    def draw_forecast(self):
        if not self.forecast_data:
            return

        # Forecast panel with shadow
        panel_y = int(SCREEN_HEIGHT * 0.074)
        panel_height = int(SCREEN_HEIGHT * 0.52)
        forecast_panel_y = panel_y + panel_height + int(SCREEN_HEIGHT * 0.02)  # Small gap between panels
        forecast_panel_height = int(SCREEN_HEIGHT * 0.35)  # Decreased height
        panel_rect = pygame.Rect(
            int(SCREEN_WIDTH * 0.01),
            forecast_panel_y,
            int(SCREEN_WIDTH * 0.98),
            forecast_panel_height
        )
        shadow_rect = panel_rect.copy()
        shadow_rect.x += int(SCREEN_WIDTH * 0.001)
        shadow_rect.y += int(SCREEN_HEIGHT * 0.002)
        pygame.draw.rect(self.screen, Theme.BLACK, shadow_rect, border_radius=round(SCREEN_HEIGHT * 0.009))
        pygame.draw.rect(self.screen, Theme.PANEL, panel_rect, border_radius=round(SCREEN_HEIGHT * 0.009))
        pygame.draw.rect(self.screen, Theme.ACCENT, panel_rect, 2, border_radius=round(SCREEN_HEIGHT * 0.009))

        # Title with shadow (moved here)
        title = self.font_forecast.render("5-Day Forecast", True, Theme.WHITE)
        shadow_title = self.font_forecast.render("5-Day Forecast", True, Theme.BLACK)
        title_x = int(SCREEN_WIDTH * 0.026)
        title_y = forecast_panel_y + int(SCREEN_HEIGHT * 0.02)
        self.screen.blit(shadow_title, (title_x + 1, title_y + 1))
        self.screen.blit(title, (title_x, title_y))

        # Draw forecast items
        x_start = int(SCREEN_WIDTH * 0.026)
        y_start = title_y + int(SCREEN_HEIGHT * 0.07)
        spacing = int((SCREEN_WIDTH - 2 * x_start) / 5)
        icon_size = int(SCREEN_HEIGHT * 0.22)
        icon_y_offset = int(SCREEN_HEIGHT * 0.13)
        temp_y = y_start + int(SCREEN_HEIGHT * 0.19)
        today = datetime.datetime.now().date()

        for i in range(5):
            forecast = self.forecast_data['list'][i*8]  # Get one forecast per day
            date = datetime.datetime.fromtimestamp(forecast['dt'])
            temp = forecast['main']['temp']
            weather_id = forecast['weather'][0]['id']

            # Format date text based on whether it's today, tomorrow, or another day
            if date.date() == today:
                date_text = "Today"
            elif date.date() == today + datetime.timedelta(days=1):
                date_text = "Tomorrow"
            else:
                date_text = date.strftime("%A")  # Full day name

            # Date with shadow
            text_surface = self.font_forecast.render(date_text, True, Theme.TEXT)
            shadow_surface = self.font_forecast.render(date_text, True, Theme.BLACK)
            date_x = x_start + i*spacing
            self.screen.blit(shadow_surface, (date_x + 1, y_start + 1))
            self.screen.blit(text_surface, (date_x, y_start))

            # Weather icon - size and position relative
            icon_x = x_start + i*spacing + spacing//2
            icon_y = y_start + icon_y_offset
            self.draw_weather_icon(weather_id, icon_x, icon_y, icon_size)

            # Temperature with shadow
            temp_text = self.font_forecast.render(f"{temp:.1f}°C", True, Theme.ACCENT)
            shadow_temp = self.font_forecast.render(f"{temp:.1f}°C", True, Theme.BLACK)
            temp_x = icon_x - temp_text.get_width()//2
            self.screen.blit(shadow_temp, (temp_x + 1, temp_y + 1))
            self.screen.blit(temp_text, (temp_x, temp_y))

    def run(self):
        running = True
        while running:
            current_time = pygame.time.get_ticks()
            
            # Update weather data periodically
            if current_time - self.last_update > self.update_interval * 1000:
                self.load_weather_data()

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                
                # Handle exit button
                if self.exit_button.handle_event(event):
                    running = False
                
                # Handle city selector
                if self.city_selector.handle_event(event):
                    self.load_weather_data()

            # Clear screen
            self.screen.fill(Theme.BG)

            # Draw weather information
            self.draw_current_weather()
            self.draw_forecast()
            
            # Draw UI elements
            self.city_selector.draw(self.screen)
            self.exit_button.draw(self.screen)

            # Update display
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()

def run(screen):
    app = WeatherApp(screen)
    app.run()

if __name__ == '__main__':
    screen = pygame.display.set_mode(SCREEN_SIZE, pygame.FULLSCREEN)
    pygame.display.set_caption("Holo Weather")
    run(screen)
