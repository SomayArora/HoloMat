import pygame
import sys
import os
from PyQt5.QtWidgets import QApplication

def run(screen):
    # Stop any playing music
    pygame.mixer.music.stop()
    
    # Add parent directory to path so we can import viewer
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    
    try:
        import viewer
        # Ensure pygame is initialized
        if not pygame.get_init():
            pygame.init()
        # Set the window caption
        pygame.display.set_caption("HoloMat")
        # Run the viewer
        return viewer.run(screen)
    except Exception as e:
        print(f"Error running viewer: {e}")
        return screen
