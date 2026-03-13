import pygame
import sys
import os
from dotenv import load_dotenv
import tkinter as tk
from tkinter import filedialog

load_dotenv()

pygame.init()

# Screen settings
SCREEN_WIDTH = int(os.getenv('SCREEN_WIDTH', 1366))
SCREEN_HEIGHT = int(os.getenv('SCREEN_HEIGHT', 768))
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
LIGHT_GRAY = (40, 40, 40)
LIGHT_BLUE = (0, 150, 255)
ACCENT_COLOR = (0, 200, 255)
HOVER_COLOR = (50, 50, 50)
GRID_COLOR = (30, 30, 30)
BACKGROUND_COLOR = (12, 12, 12)
MENU_BG = (25, 25, 25)
MENU_HOVER = (60, 60, 60)

BUTTON_FONT = pygame.font.Font("D:/HoloMat v2.0/Arame-Regular.ttf", 40)
TITLE_FONT = pygame.font.Font("D:/HoloMat v2.0/Arame-Regular.ttf", 60)
SMALL_FONT = pygame.font.Font("D:/HoloMat v2.0/Arame-Regular.ttf", 24)
MENU_FONT = pygame.font.Font("D:/HoloMat v2.0/Arame-Regular.ttf", 30)

BUTTON_BORDER_RADIUS = 20
GRID_LINE_WIDTH = 1

BLUEPRINTS = {
    "Arc Reactor 1": "D:/HoloMat v2.0/Blueprints/AR 1.jpg",
    "Arc Reactor 2": "D:/HoloMat v2.0/Blueprints/AR 2.jpg",
    "Arc Reactor Core": "D:/HoloMat v2.0/Blueprints/AR Core.jpg",
    "Mark 1": "D:/HoloMat v2.0/Blueprints/Mark1.jpg",
    "Mark 2": "D:/HoloMat v2.0/Blueprints/Mark2.jpg",
    "Mark 3": "D:/HoloMat v2.0/Blueprints/Mark3.jpg",
    "Mark 4": "D:/HoloMat v2.0/Blueprints/Mark4.jpg",
    "Mark 5": "D:/HoloMat v2.0/Blueprints/Mark5.jpg",
    "Mark 6": "D:/HoloMat v2.0/Blueprints/Mark6.jpg",
    "Mark 7": "D:/HoloMat v2.0/Blueprints/Mark7.jpg",
    "Mark 38": "D:/HoloMat v2.0/Blueprints/Mark38.jpg",
    "Mark 42": "D:/HoloMat v2.0/Blueprints/Mark42.jpg",
    "Mark 46": "D:/HoloMat v2.0/Blueprints/Mark46.jpg",
    "Hulkbuster": "D:/HoloMat v2.0/Blueprints/Hulkbuster.jpg",
    "War Machine": "D:/HoloMat v2.0/Blueprints/WM.jpg",
    "B-2 Bomber": "D:/HoloMat v2.0/Blueprints/B-2.jpg",
    "Bat Tumbler": "D:/HoloMat v2.0/Blueprints/Tumbler.jpg",
    "Bat Mobile": "D:/HoloMat v2.0/Blueprints/Batmobile.jpg",
    "Bat Mech": "D:/HoloMat v2.0/Blueprints/BM.jpg",
    "Batsuit": "D:/HoloMat v2.0/Blueprints/Batsuit.jpg",
    "Batgear": "D:/HoloMat v2.0/Blueprints/Batgear.jpg",
    "Superman Mech": "D:/HoloMat v2.0/Blueprints/SM.jpg",
    "Avengers Tower": "D:/HoloMat v2.0/Blueprints/AT.jpg",
    "Optimus Prime": "D:/HoloMat v2.0/Blueprints/OP.jpg",
    "Mjolnir": "D:/HoloMat v2.0/Blueprints/Mjolnir.jpg",
    "Captain America Shield": "D:/HoloMat v2.0/Blueprints/Captain America Shield.jpg"
}

IRON_MAN_BLUEPRINTS = { 
    # Mark suits
    "Mark 1": "D:/HoloMat v2.0/Armours/Mark1.jpg",
    "Mark 2": "D:/HoloMat v2.0/Armours/Mark2.jpg",
    "Mark 3": "D:/HoloMat v2.0/Armours/Mark3.jpg",
    "Mark 4": "D:/HoloMat v2.0/Armours/Mark4.jpg",
    "Mark 5": "D:/HoloMat v2.0/Armours/Mark5.jpg",
    "Mark 6": "D:/HoloMat v2.0/Armours/Mark6.jpg",
    "Mark 7": "D:/HoloMat v2.0/Armours/Mark7.jpg",
    "Mark 8": "D:/HoloMat v2.0/Armours/Mark8.jpg",
    "Mark 9": "D:/HoloMat v2.0/Armours/Mark9.jpg",
    "Mark 10": "D:/HoloMat v2.0/Armours/Mark10.jpg",
    "Mark 11": "D:/HoloMat v2.0/Armours/Mark11.jpg",
    "Mark 12": "D:/HoloMat v2.0/Armours/Mark12.jpg",
    "Mark 13": "D:/HoloMat v2.0/Armours/Mark13.jpg",
    "Mark 14": "D:/HoloMat v2.0/Armours/Mark14.jpg",
    "Mark 15": "D:/HoloMat v2.0/Armours/Mark15.jpg",
    "Mark 16": "D:/HoloMat v2.0/Armours/Mark16.jpg",
    "Mark 17": "D:/HoloMat v2.0/Armours/Mark17.jpg",
    "Mark 18": "D:/HoloMat v2.0/Armours/Mark18.jpg",
    "Mark 19": "D:/HoloMat v2.0/Armours/Mark19.jpg",
    "Mark 20": "D:/HoloMat v2.0/Armours/Mark20.jpg",
    "Mark 21": "D:/HoloMat v2.0/Armours/Mark21.jpg",
    "Mark 22": "D:/HoloMat v2.0/Armours/Mark22.jpg",
    "Mark 23": "D:/HoloMat v2.0/Armours/Mark23.jpg",
    "Mark 24": "D:/HoloMat v2.0/Armours/Mark24.jpg",
    "Mark 25": "D:/HoloMat v2.0/Armours/Mark25.jpg",
    "Mark 26": "D:/HoloMat v2.0/Armours/Mark26.jpg",
    "Mark 27": "D:/HoloMat v2.0/Armours/Mark27.jpg",
    "Mark 28": "D:/HoloMat v2.0/Armours/Mark28.jpg",
    "Mark 29": "D:/HoloMat v2.0/Armours/Mark29.jpg",
    "Mark 30": "D:/HoloMat v2.0/Armours/Mark30.jpg",
    "Mark 31": "D:/HoloMat v2.0/Armours/Mark31.jpg",
    "Mark 32": "D:/HoloMat v2.0/Armours/Mark32.jpg",
    "Mark 33": "D:/HoloMat v2.0/Armours/Mark33.jpg",
    "Mark 34": "D:/HoloMat v2.0/Armours/Mark34.jpg",
    "Mark 35": "D:/HoloMat v2.0/Armours/Mark35.jpg",
    "Mark 36": "D:/HoloMat v2.0/Armours/Mark36.jpg",
    "Mark 37": "D:/HoloMat v2.0/Armours/Mark37.jpg",
    "Mark 38": "D:/HoloMat v2.0/Armours/Mark38.jpg",
    "Mark 39": "D:/HoloMat v2.0/Armours/Mark39.jpg",
    "Mark 40": "D:/HoloMat v2.0/Armours/Mark40.jpg",
    "Mark 41": "D:/HoloMat v2.0/Armours/Mark41.jpg",
    "Mark 42": "D:/HoloMat v2.0/Armours/Mark42.jpg",
    "Mark 43": "D:/HoloMat v2.0/Armours/Mark43.jpg",
    "Mark 44": "D:/HoloMat v2.0/Armours/Mark 44.jpg",
    "Mark 45": "D:/HoloMat v2.0/Armours/Mark45.jpg",
    "Mark 46": "D:/HoloMat v2.0/Armours/Mark46.jpg",
    "Mark 47": "D:/HoloMat v2.0/Armours/Mark47.jpg",
    "Mark 50": "D:/HoloMat v2.0/Armours/Mark50.jpg",
    "Mark 85": "D:/HoloMat v2.0/Armours/Mark85.jpg",
    
    # War Machine suits
    "War Machine Mark 1": "D:/HoloMat v2.0/Armours/WM Mark1.jpg",
    "War Machine Mark 2": "D:/HoloMat v2.0/Armours/WM Mark2.jpg",
    "War Machine Mark 3": "D:/HoloMat v2.0/Armours/WM Mark3.jpg",
    "War Machine Mark 4": "D:/HoloMat v2.0/Armours/WM Mark4.jpg",
    "War Machine Mark 5": "D:/HoloMat v2.0/Armours/WM Mark5.jpg",
    
    # Other suits
    "Captain America Armour": "D:/HoloMat v2.0/Armours/Captain America Armour.jpg",
    "Iron Patriot": "D:/HoloMat v2.0/Armours/Iron Patriot.jpg",
    "Rescue": "D:/HoloMat v2.0/Armours/Rescue.jpg",
    "Iron Spider": "D:/HoloMat v2.0/Armours/Iron Spider.jpg"
}

class Blueprint:
    def __init__(self, name, image, x=300, y=100):
        self.name = name
        self.original_image = image
        self.current_image = image.copy()
        self.rect = pygame.Rect(x, y, SCREEN_WIDTH - 350, SCREEN_HEIGHT - 150)
        self.zoom_level = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.is_panning = False
        self.last_mouse_pos = None
        self.is_selected = False
        self.scale_to_fit()
        self.original_rect = self.rect.copy()

    def scale_to_fit(self):
        blueprint_ratio = self.original_image.get_width() / self.original_image.get_height()
        view_ratio = self.rect.width / self.rect.height
        
        if blueprint_ratio > view_ratio:
            new_width = self.rect.width
            new_height = int(new_width / blueprint_ratio)
        else:
            new_height = self.rect.height
            new_width = int(new_height * blueprint_ratio)
        
        self.current_image = pygame.transform.scale(self.original_image, (new_width, new_height))

    def update(self, mouse_pos, mouse_buttons, mouse_wheel):
        if self.is_selected:
            if mouse_buttons[1] or mouse_buttons[2]:
                if self.rect.collidepoint(mouse_pos):
                    if not self.is_panning:
                        self.is_panning = True
                        self.last_mouse_pos = mouse_pos
                    else:
                        if self.last_mouse_pos is not None:
                            dx = mouse_pos[0] - self.last_mouse_pos[0]
                            dy = mouse_pos[1] - self.last_mouse_pos[1]
                            self.rect.x += dx
                            self.rect.y += dy
                        self.last_mouse_pos = mouse_pos
            else:
                self.is_panning = False
                self.last_mouse_pos = None

            # Handle zooming
            if mouse_wheel != 0 and self.rect.collidepoint(mouse_pos):
                old_zoom = self.zoom_level
                self.zoom_level = max(0.1, min(5.0, self.zoom_level + mouse_wheel * 0.1))
                
                # Calculate new size
                new_width = int(self.original_image.get_width() * self.zoom_level)
                new_height = int(self.original_image.get_height() * self.zoom_level)
                
                # Scale the blueprint
                self.current_image = pygame.transform.scale(self.original_image, (new_width, new_height))

    def draw(self, screen):
        # Draw blueprint
        screen.blit(self.current_image, (self.rect.x, self.rect.y))

class Button:
    def __init__(self, rect, text, color=LIGHT_GRAY, hover_color=HOVER_COLOR):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        self.selected = False

    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=BUTTON_BORDER_RADIUS)
        text = BUTTON_FONT.render(self.text, True, WHITE)
        text_rect = text.get_rect(center=self.rect.center)
        screen.blit(text, text_rect)

    def update_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

class BlueprintMenu:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.visible = False
        self.items = list(BLUEPRINTS.keys())
        self.item_height = 50
        self.hovered_item = None
        self.scroll_offset = 0
        self.max_scroll = max(0, len(self.items) * self.item_height - height)

    def draw(self, screen):
        if not self.visible:
            return

        # Draw menu background
        pygame.draw.rect(screen, MENU_BG, self.rect, border_radius=BUTTON_BORDER_RADIUS)
        
        # Create a surface for the menu content
        content_surface = pygame.Surface((self.rect.width, len(self.items) * self.item_height))
        content_surface.fill(MENU_BG)
        
        # Draw all items on the content surface
        for i, item in enumerate(self.items):
            item_y = i * self.item_height
            item_rect = pygame.Rect(0, item_y, self.rect.width, self.item_height)
            color = MENU_HOVER if i == self.hovered_item else MENU_BG
            pygame.draw.rect(content_surface, color, item_rect)
            
            text = MENU_FONT.render(item, True, WHITE)
            text_rect = text.get_rect(midleft=(20, item_y + self.item_height // 2))
            content_surface.blit(text, text_rect)
        
        # Create a clipping rectangle for the visible area
        clip_rect = pygame.Rect(0, 0, self.rect.width, self.rect.height)
        
        # Draw the clipped content surface
        screen.blit(content_surface, (self.rect.x, self.rect.y), 
                   (0, self.scroll_offset, self.rect.width, self.rect.height))

    def handle_click(self, pos):
        if not self.visible:
            return None
            
        if not self.rect.collidepoint(pos):
            self.visible = False
            return None
            
        for i, item in enumerate(self.items):
            item_y = self.rect.y + i * self.item_height - self.scroll_offset
            if item_y <= pos[1] <= item_y + self.item_height:
                self.visible = False
                return item
        return None

    def handle_hover(self, pos):
        if not self.visible:
            return
            
        self.hovered_item = None
        for i, item in enumerate(self.items):
            item_y = self.rect.y + i * self.item_height - self.scroll_offset
            if item_y <= pos[1] <= item_y + self.item_height:
                self.hovered_item = i
                break

    def handle_scroll(self, y):
        if not self.visible:
            return
            
        # Scroll up or down based on mouse wheel direction
        self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset - y * 30))
        
        # Update hovered item based on new scroll position
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            mouse_y = pygame.mouse.get_pos()[1] - self.rect.y + self.scroll_offset
            self.hovered_item = int(mouse_y / self.item_height)
            if self.hovered_item >= len(self.items):
                self.hovered_item = None

class ArmoryMenu(BlueprintMenu):
    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height)
        self.items = list(IRON_MAN_BLUEPRINTS.keys())
        self.max_scroll = max(0, len(self.items) * self.item_height - height)

    def handle_click(self, pos):
        if not self.visible:
            return None
            
        if not self.rect.collidepoint(pos):
            self.visible = False
            return None
            
        for i, item in enumerate(self.items):
            item_y = self.rect.y + i * self.item_height - self.scroll_offset
            if item_y <= pos[1] <= item_y + self.item_height:
                self.visible = False
                return item
        return None

def draw_grid(screen, spacing=50):
    width, height = screen.get_size()
    for x in range(0, width, spacing):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, height), GRID_LINE_WIDTH)
    for y in range(0, height, spacing):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (width, y), GRID_LINE_WIDTH)

def open_file_dialog():
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    file_path = filedialog.askopenfilename(
        title="Select Blueprint",
        filetypes=[
            ("Image files", "*.png *.jpg *.jpeg *.bmp"),
            ("All files", "*.*")
        ]
    )
    root.destroy()
    return file_path

def load_blueprint(path):
    try:
        blueprint = pygame.image.load(path)
        return blueprint
    except Exception as e:
        print(f"Error loading blueprint: {e}")
        return None

def run(screen):
    clock = pygame.time.Clock()
    running = True

    # Place buttons at the top with margin
    button_height = 50
    button_spacing = 20
    num_buttons = 4
    top_margin = 40  # Adjust as needed
    left_margin = 36

    home_button = Button((left_margin, top_margin, 200, button_height), "EXIT")
    upload_button = Button((left_margin, top_margin + (button_height + button_spacing) * 1, 200, button_height), "Upload")
    load_button = Button((left_margin, top_margin + (button_height + button_spacing) * 2, 200, button_height), "Load")
    armory_button = Button((left_margin, top_margin + (button_height + button_spacing) * 3, 200, button_height), "Armory")

    # Menus
    menu_x = left_margin + 200 + 36  # Move menu to the right of buttons
    armory_menu = ArmoryMenu(menu_x, top_margin, 300, 400)
    blueprint_menu = BlueprintMenu(menu_x, top_margin, 300, 400)

    # Title at the top center
    title_text = TITLE_FONT.render("HoloPrint", True, WHITE)
    content_left = 520  # 36px gap after buttons
    content_width = SCREEN_WIDTH - content_left
    title_rect = title_text.get_rect(centerx=content_left + content_width // 2)
    title_rect.y = top_margin

    # Blueprint state
    active_blueprints = []
    selected_blueprint = None
    blueprint_rect = pygame.Rect(300, 0, SCREEN_WIDTH - 350, SCREEN_HEIGHT)

    def add_new_blueprint(name, image):
        # Calculate position for new blueprint
        if active_blueprints:
            # Position new blueprint below the last one
            last_bp = active_blueprints[-1]
            x = last_bp.rect.x
            y = last_bp.rect.y + last_bp.rect.height + 20
            
            # If the new position would go off screen, start a new column
            if y + last_bp.rect.height > SCREEN_HEIGHT - 100:  # Leave some margin at bottom
                # Find the rightmost blueprint
                rightmost_x = max(bp.rect.x for bp in active_blueprints)
                x = rightmost_x + last_bp.rect.width + 20  # Add spacing between columns
                y = 100  # Start from top again
        else:
            # First blueprint
            x = 300
            y = 100
        
        # Ensure the blueprint stays within screen boundaries
        max_x = SCREEN_WIDTH - 350  # Leave margin on right
        max_y = SCREEN_HEIGHT - 150  # Leave margin on bottom
        
        if x + 350 > max_x:  # If blueprint would go off right edge
            x = 300  # Reset to left side
            y = 100  # Reset to top
        
        new_blueprint = Blueprint(name, image, x, y)
        active_blueprints.append(new_blueprint)
        return new_blueprint

    while running:
        mouse_pos = pygame.mouse.get_pos()
        mouse_buttons = pygame.mouse.get_pressed()
        mouse_wheel = 0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if home_button.is_clicked(mouse_pos):
                    return
                elif upload_button.is_clicked(mouse_pos):
                    file_path = open_file_dialog()
                    if file_path:
                        image = load_blueprint(file_path)
                        if image:
                            new_blueprint = add_new_blueprint(os.path.basename(file_path), image)
                            selected_blueprint = new_blueprint
                            for bp in active_blueprints:
                                bp.is_selected = (bp == new_blueprint)
                elif load_button.is_clicked(mouse_pos):
                    blueprint_menu.visible = not blueprint_menu.visible
                    armory_menu.visible = False
                elif armory_button.is_clicked(mouse_pos):
                    armory_menu.visible = not armory_menu.visible
                    blueprint_menu.visible = False
                elif event.button == 1:  # Left click
                    # First check if clicked on any blueprint
                    clicked_blueprint = None
                    # Check blueprints in reverse order to select the topmost one
                    for bp in reversed(active_blueprints):
                        if bp.rect.collidepoint(mouse_pos):
                            clicked_blueprint = bp
                            break
                    
                    if clicked_blueprint:
                        selected_blueprint = clicked_blueprint
                        for bp in active_blueprints:
                            bp.is_selected = (bp == clicked_blueprint)
                    else:
                        # If not clicked on a blueprint, check menus
                        selected_blueprint = blueprint_menu.handle_click(mouse_pos)
                        if selected_blueprint:
                            blueprint_path = BLUEPRINTS[selected_blueprint]
                            image = load_blueprint(blueprint_path)
                            if image:
                                new_blueprint = add_new_blueprint(selected_blueprint, image)
                                selected_blueprint = new_blueprint
                                for bp in active_blueprints:
                                    bp.is_selected = (bp == new_blueprint)
                        else:
                            selected_blueprint = armory_menu.handle_click(mouse_pos)
                            if selected_blueprint:
                                blueprint_path = IRON_MAN_BLUEPRINTS[selected_blueprint]
                                image = load_blueprint(blueprint_path)
                                if image:
                                    new_blueprint = add_new_blueprint(selected_blueprint, image)
                                    selected_blueprint = new_blueprint
                                    for bp in active_blueprints:
                                        bp.is_selected = (bp == new_blueprint)
                            else:
                                # Deselect all blueprints if clicked on empty space
                                selected_blueprint = None
                                for bp in active_blueprints:
                                    bp.is_selected = False
            elif event.type == pygame.MOUSEWHEEL:
                if blueprint_menu.visible and blueprint_menu.rect.collidepoint(mouse_pos):
                    blueprint_menu.handle_scroll(event.y)
                elif armory_menu.visible and armory_menu.rect.collidepoint(mouse_pos):
                    armory_menu.handle_scroll(event.y)
                else:
                    mouse_wheel = event.y

        # Update hover states
        home_button.update_hover(mouse_pos)
        upload_button.update_hover(mouse_pos)
        load_button.update_hover(mouse_pos)
        armory_button.update_hover(mouse_pos)
        blueprint_menu.handle_hover(mouse_pos)
        armory_menu.handle_hover(mouse_pos)

        # Update blueprints
        for blueprint in active_blueprints:
            blueprint.update(mouse_pos, mouse_buttons, mouse_wheel)

        # Draw everything
        screen.fill(BACKGROUND_COLOR)
        draw_grid(screen)
        screen.blit(title_text, title_rect)
        
        # Draw blueprints
        for blueprint in active_blueprints:
            blueprint.draw(screen)
        
        home_button.draw(screen)
        upload_button.draw(screen)
        load_button.draw(screen)
        armory_button.draw(screen)
        blueprint_menu.draw(screen)
        armory_menu.draw(screen)

        pygame.display.flip()
        clock.tick(60)

def home_screen(screen):
    clock = pygame.time.Clock()
    start_button = Button((SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 - 25, 240, 55), "Start Viewer")
    
    # Add title and subtitle
    title_text = TITLE_FONT.render("HoloPrint", True, WHITE)
    subtitle_text = SMALL_FONT.render("Interactive Blueprint Viewer", True, LIGHT_GRAY)
    title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
    subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, title_rect.bottom + 20))

    while True:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.is_clicked(mouse_pos):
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
    pygame.display.set_caption('HoloPrint')
    home_screen(screen)
