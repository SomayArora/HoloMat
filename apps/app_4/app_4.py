import pygame
import os
import random
import time
import sys
import io
from mutagen.mp3 import MP3

# Initialize mixer and font
pygame.mixer.init()
pygame.font.init()

# Fonts and colors
FONT = pygame.font.Font("D:\\HoloMat v2.0\\Arame-Regular.ttf", 30)
HOME_FONT = pygame.font.Font("D:\\HoloMat v2.0\\Arame-Regular.ttf", 40)
PLAYLIST_TITLE_FONT = pygame.font.Font("D:\\HoloMat v2.0\\Arame-Regular.ttf", 50)
# Modern color scheme
BG_COLOR = (18, 18, 18)  # Dark background
TEXT_COLOR = (255, 255, 255)  # White text
ACCENT_COLOR = (29, 185, 84)  # Spotify green
BANNER_COLOR = (40, 40, 40)  # Slightly lighter than background
GLOW_COLOR = (29, 185, 84)  # Spotify green for glow
SECONDARY_TEXT = (150, 150, 150)  # Gray text for secondary information
PLAYER_BG = (35, 35, 35)  # Lighter background for player bar
SIDEBAR_BG = (0, 0, 0)  # Black sidebar
SIDEBAR_WIDTH = 350  # Width of the sidebar

# Layout constants
WIDTH, HEIGHT = 1920, 1080
PLAYER_HEIGHT = 140
clock = pygame.time.Clock()

# Playlist data
PLAYLIST_PATH = r"C:\\Users\\Somay Arora\\Music"
PLAYLISTS = {
    "ALL TIME FAVOURITES": r"D:\\HoloMat v2.0\\apps\\app_4\\covers/all time favourites.png",
    "SIGMA": r"D:\\HoloMat v2.0\\apps\\app_4\\covers/sigma.png",
    "SAD HOURS": r"D:\\HoloMat v2.0\\apps\\app_4\\covers/sad hours.png",
    "AIR FORCE": r"D:\\HoloMat v2.0\\apps\\app_4\\covers/air force.png",
    "MUMMY": r"D:\\HoloMat v2.0\\apps\\app_4\\covers/mummy.png",
    "TURKISH": r"D:\\HoloMat v2.0\\apps\\app_4\\covers/turkish.png",
    "BHAJAN": r"D:\\HoloMat v2.0\\apps\\app_4\\covers/bhajan.png",
    "PHONKS": r"D:\\HoloMat v2.0\\apps\\app_4\\covers/phonks.png"
}

# Icons
def load_icon(path, size):
    return pygame.transform.scale(pygame.image.load(path), size)

play_img = load_icon(r"D:\\HoloMat v2.0\\apps\\app_4\\icons/play.png", (50, 50))
pause_img = load_icon(r"D:\\HoloMat v2.0\\apps\\app_4\\icons/pause.png", (50, 50))
prev_img = load_icon(r"D:\\HoloMat v2.0\\apps\\app_4\\icons/previous.png", (50, 50))
skip_img = load_icon(r"D:\\HoloMat v2.0\\apps\\app_4\\icons/next.png", (50, 50))
shuffle_on_img = load_icon(r"D:\\HoloMat v2.0\\apps\\app_4\\icons/shuffle_on.png", (40, 40))
shuffle_off_img = load_icon(r"D:\\HoloMat v2.0\\apps\\app_4\\icons/shuffle_off.png", (40, 40))

# Player state
current_playlist = None
songs = []
song_index = 0
paused = True
shuffle = False
song_start_time = 0
pause_offset = 0
song_name = ""
song_artist = ""
song_album = ""
song_duration = 0
song_current_time = 0
is_home = True  # Add this new variable

# Add these to your global variables at the top
scroll_offset = 0
SCROLLBAR_WIDTH = 10
SCROLLBAR_COLOR = (60, 60, 60)
SCROLLBAR_HOVER_COLOR = (80, 80, 80)
SCROLLBAR_ACTIVE_COLOR = (100, 100, 100)
is_scrolling = False
scroll_start_y = 0
scroll_start_offset = 0
is_mouse_over_scrollbar = False

def format_time(seconds):
    return f"{int(seconds // 60):02}:{int(seconds % 60):02}"

def get_album_art(path):
    try:
        audio = MP3(path)
        # Try to get album art from the MP3 file
        if hasattr(audio, 'tags') and audio.tags:
            for tag in audio.tags.values():
                if hasattr(tag, 'mime') and tag.mime.startswith('image/'):
                    # Convert the image data to a pygame surface
                    image_data = tag.data
                    image_file = io.BytesIO(image_data)
                    return pygame.image.load(image_file)
    except:
        pass
    
    # If no album art found, return a default image
    try:
        return pygame.image.load(r"D:\\HoloMat v2.0\\apps\\app_4\\icons/default_album.png")
    except:
        # If even the default image fails, create a colored rectangle
        surf = pygame.Surface((100, 100))
        surf.fill((40, 40, 40))
        return surf

def get_playlist_duration(playlist_name):
    total_duration = 0
    folder = os.path.join(PLAYLIST_PATH, playlist_name.lower())
    if os.path.exists(folder):
        for f in os.listdir(folder):
            if f.endswith(".mp3"):
                try:
                    audio = MP3(os.path.join(folder, f))
                    total_duration += audio.info.length
                except:
                    pass
    return total_duration

def draw_ui(screen):
    global song_name, song_artist, song_album, song_duration, song_current_time, current_playlist, songs, song_index, is_home
    global scroll_offset, is_scrolling, scroll_start_y, scroll_start_offset, is_mouse_over_scrollbar

    screen.fill(BG_COLOR)

    # Draw sidebar
    pygame.draw.rect(screen, SIDEBAR_BG, (0, 0, SIDEBAR_WIDTH, HEIGHT - PLAYER_HEIGHT))
    
    # Draw home button
    home_text = HOME_FONT.render("HOME", True, TEXT_COLOR if is_home else SECONDARY_TEXT)
    screen.blit(home_text, (20, 20))
    
    # Draw playlist list in sidebar
    y_offset = 80  # Increased to make room for home button
    for name in PLAYLISTS.keys():
        text = FONT.render(name.upper(), True, TEXT_COLOR if name != current_playlist else ACCENT_COLOR)
        screen.blit(text, (20, y_offset))
        y_offset += 40
    
    # Draw exit button at the bottom of sidebar
    exit_text = HOME_FONT.render("EXIT", True, SECONDARY_TEXT)
    exit_y = HEIGHT - PLAYER_HEIGHT - 60  # 60 pixels from bottom of sidebar
    screen.blit(exit_text, (20, exit_y))
    
    # Draw main content area
    if current_playlist:
        # Draw playlist header
        header_y = 20
        # Increase cover size in header (e.g., 28% of HEIGHT)
        cover_size = int(HEIGHT * 0.28)  # Increased from 0.18
        try:
            cover = pygame.transform.scale(pygame.image.load(PLAYLISTS[current_playlist]), (cover_size, cover_size))
            screen.blit(cover, (SIDEBAR_WIDTH + 20, header_y))
        except Exception as e:
            print(f"Image error: {e}")
        
        # Draw playlist title with larger font
        title = PLAYLIST_TITLE_FONT.render(current_playlist.upper(), True, TEXT_COLOR)
        screen.blit(title, (SIDEBAR_WIDTH + cover_size + 40, header_y + 20))
        
        # Draw number of songs
        songs_count = len(songs)
        count_text = FONT.render(f"{songs_count} songs", True, SECONDARY_TEXT)
        screen.blit(count_text, (SIDEBAR_WIDTH + cover_size + 40, header_y + 70))
        
        # Draw total duration
        total_duration = get_playlist_duration(current_playlist)
        duration_text = FONT.render(f"Total duration: {format_time(total_duration)}", True, SECONDARY_TEXT)
        screen.blit(duration_text, (SIDEBAR_WIDTH + cover_size + 40, header_y + 100))
        
        # --- Adaptive sizing for song panels ---
        song_panel_height = int(HEIGHT * 0.10)  # Large panels
        album_art_size = int(song_panel_height * 0.60)  # Smaller album art in panel
        song_font_size = int(song_panel_height * 0.38)
        artist_font_size = int(song_panel_height * 0.30)
        SONG_FONT = pygame.font.Font("D:\\HoloMat v2.0\\Arame-Regular.ttf", song_font_size)
        ARTIST_FONT = pygame.font.Font("D:\\HoloMat v2.0\\Arame-Regular.ttf", artist_font_size)
        # -----------------------

        # Calculate scrollbar dimensions
        list_area_height = HEIGHT - PLAYER_HEIGHT - header_y - (cover_size + 40)
        total_songs_height = len(songs) * song_panel_height
        if total_songs_height > 0:
            min_scrollbar_height = 80  # Minimum scrollbar height in pixels (increase for more/less elongation)
            scrollbar_height = max(min_scrollbar_height, min(list_area_height, int(list_area_height * (list_area_height / total_songs_height))))
            scrollbar_y = header_y + cover_size + 40 + (scroll_offset / total_songs_height) * (list_area_height - scrollbar_height)
        else:
            scrollbar_height = 0
            scrollbar_y = 0

        # Draw scrollbar
        if total_songs_height > list_area_height:
            scrollbar_rect = pygame.Rect(WIDTH - SCROLLBAR_WIDTH, scrollbar_y, SCROLLBAR_WIDTH, scrollbar_height)
            scrollbar_color = SCROLLBAR_ACTIVE_COLOR if is_scrolling else (SCROLLBAR_HOVER_COLOR if is_mouse_over_scrollbar else SCROLLBAR_COLOR)
            pygame.draw.rect(screen, scrollbar_color, scrollbar_rect)

        # Draw song list with clipping
        list_y = header_y + cover_size + 40 - scroll_offset
        for i, song in enumerate(songs):
            if list_y + song_panel_height > header_y + cover_size + 40 and list_y < HEIGHT - PLAYER_HEIGHT:
                bg_color = BANNER_COLOR if i == song_index else BG_COLOR
                pygame.draw.rect(screen, bg_color, (SIDEBAR_WIDTH, list_y, WIDTH - SIDEBAR_WIDTH - SCROLLBAR_WIDTH, song_panel_height))

                # Song number
                num = SONG_FONT.render(f"{i + 1:02d}", True, SECONDARY_TEXT)
                num_x = SIDEBAR_WIDTH + 20
                screen.blit(num, (num_x, list_y + song_panel_height // 2 - song_font_size // 2))

                # Increase gap between number and image
                gap = 30  # You can adjust this value for more/less space
                thumb_x = num_x + num.get_width() + gap
                thumbnail = pygame.transform.scale(get_album_art(song), (album_art_size, album_art_size))
                screen.blit(thumbnail, (thumb_x, list_y + (song_panel_height - album_art_size) // 2))

                # Song metadata
                try:
                    audio = MP3(song)
                    artist_tag = audio.get("TPE1")
                    if artist_tag and artist_tag.text:
                        # Only display the first artist name (split by comma or semicolon)
                        raw_artist = artist_tag.text[0]
                        # Split on common separators and take the first part
                        for sep in [',', ';', '/', ' feat', ' &']:
                            raw_artist = raw_artist.split(sep)[0]
                        artist = raw_artist.strip()
                    else:
                        artist = "Unknown"
                except:
                    artist = "Unknown"

                # Song name
                display_name = os.path.basename(song).replace(".mp3", "")
                name = SONG_FONT.render(display_name, True, TEXT_COLOR if i == song_index else SECONDARY_TEXT)
                screen.blit(name, (thumb_x + album_art_size + 30, list_y + song_panel_height // 2 - song_font_size))

                # Artist name (only one)
                artist_text = ARTIST_FONT.render(artist, True, SECONDARY_TEXT)
                artist_x = WIDTH - 500
                screen.blit(artist_text, (artist_x, list_y + song_panel_height // 2))

            list_y += song_panel_height
    else:
        # Draw playlist grid when no playlist is selected
        cols = 4
        h_padding = 60   # Horizontal padding on the sides of the grid
        h_margin = 40    # Horizontal margin between covers
        v_margin = 40    # Vertical margin between rows
        label_height = 40 # Space below cover for the label

        # Dynamically calculate cover size to fill remaining space
        grid_area_width = WIDTH - SIDEBAR_WIDTH - (2 * h_padding)
        grid_size = (grid_area_width - (cols - 1) * h_margin) // cols

        # Calculate number of rows
        num_playlists = len(PLAYLISTS)
        rows = (num_playlists + cols - 1) // cols

        # Calculate the total dimensions of the grid
        total_grid_width = (cols * grid_size) + ((cols - 1) * h_margin)
        total_grid_height = (rows * (grid_size + label_height)) + ((rows - 1) * v_margin)

        # Calculate top-left starting position to center the grid
        content_area_width = WIDTH - SIDEBAR_WIDTH
        content_area_height = HEIGHT - PLAYER_HEIGHT
        start_x = SIDEBAR_WIDTH + (content_area_width - total_grid_width) // 2
        start_y = (content_area_height - total_grid_height) // 2
        
        # Iterate through playlists and draw them
        for idx, (name, cover_path) in enumerate(PLAYLISTS.items()):
            row = idx // cols
            col = idx % cols
            
            # Calculate position of the current item
            x = start_x + col * (grid_size + h_margin)
            y = start_y + row * (grid_size + label_height + v_margin)

            # Draw album cover
            try:
                img = pygame.transform.scale(pygame.image.load(cover_path), (grid_size, grid_size))
                screen.blit(img, (x, y))
            except Exception as e:
                print(f"Image error for {name}: {e}")
                
            # Draw playlist name, centered below cover
            label = FONT.render(name.upper(), True, TEXT_COLOR)
            label_rect = label.get_rect(center=(x + grid_size // 2, y + grid_size + (label_height / 2)))
            screen.blit(label, label_rect)

    # Draw player bar
    player_bg = pygame.Surface((WIDTH, PLAYER_HEIGHT))
    player_bg.fill(PLAYER_BG)
    screen.blit(player_bg, (0, HEIGHT - PLAYER_HEIGHT))
    
    # Draw now playing info
    if song_name and songs:
        # Get album art for current song
        current_song_path = songs[song_index]
        album_art = pygame.transform.scale(get_album_art(current_song_path), (100, 100))
        screen.blit(album_art, (20, HEIGHT - PLAYER_HEIGHT + 20))
        
        # Song info
        song_text = FONT.render(song_name, True, TEXT_COLOR)
        screen.blit(song_text, (130, HEIGHT - PLAYER_HEIGHT + 45))
        
        artist_text = FONT.render(song_artist, True, SECONDARY_TEXT)
        screen.blit(artist_text, (130, HEIGHT - PLAYER_HEIGHT + 70))
    
    # Draw controls
    control_y = HEIGHT - PLAYER_HEIGHT + 50
    controls = [
        (prev_img, WIDTH // 2 - 120),
        (play_img if paused else pause_img, WIDTH // 2 - 25),
        (skip_img, WIDTH // 2 + 60),
        (shuffle_on_img if shuffle else shuffle_off_img, WIDTH - 80)
    ]
    
    for img, x in controls:
        screen.blit(img, (x, control_y))
    
    # Draw progress bar
    if song_duration:
        bar_x, bar_y = 200, HEIGHT - PLAYER_HEIGHT + 20
        bar_width = WIDTH - 400
        progress = song_current_time / song_duration
        
        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, 6), border_radius=3)
        progress_width = int(bar_width * progress)
        if progress_width > 0:
            pygame.draw.rect(screen, ACCENT_COLOR, (bar_x, bar_y, progress_width, 6), border_radius=3)
        
        current_time = FONT.render(format_time(song_current_time), True, SECONDARY_TEXT)
        total_time = FONT.render(format_time(song_duration), True, SECONDARY_TEXT)
        screen.blit(current_time, (bar_x - 50, bar_y - 5))
        screen.blit(total_time, (bar_x + bar_width + 10, bar_y - 5))

    pygame.display.flip()

def load_playlist(name, reset_position=True):
    global songs, song_index, paused, pause_offset, current_playlist
    folder = os.path.join(PLAYLIST_PATH, name.lower())
    if not os.path.exists(folder):
        print(f"Missing folder: {folder}")
        return
    
    # Get all MP3 files in the folder
    songs = []
    for f in os.listdir(folder):
        if f.endswith(".mp3"):
            full_path = os.path.join(folder, f)
            songs.append(full_path)
    
    if shuffle:
        random.shuffle(songs)
    if reset_position:
        song_index = 0
        pause_offset = 0
    current_playlist = name
    play_song(song_index)

def play_song(index):
    global paused, song_start_time, pause_offset, song_name, song_artist, song_album, song_duration, song_index
    if not songs:
        return
    try:
        index = int(index)  # Ensure index is an integer
        if index < 0 or index >= len(songs):
            return
            
        path = songs[index]
        song_index = index  # Update the current song index
        
        audio = MP3(path)
        song_duration = audio.info.length
        
        # Get the song name from the filename
        song_name = os.path.basename(path).replace(".mp3", "")
        
        # Try to get metadata from the MP3 file
        try:
            artist_tag = audio.get("TPE1")
            if artist_tag and artist_tag.text:
                raw_artist = artist_tag.text[0]
                # Split on common separators and take the first part
                for sep in [',', ';', '/', ' feat', ' &']:
                    raw_artist = raw_artist.split(sep)[0]
                song_artist = raw_artist.strip()
            else:
                song_artist = "Unknown"
            album_tag = audio.get("TALB")
            song_album = album_tag.text[0] if album_tag else "Unknown"
        except:
            song_artist = "Unknown"
            song_album = "Unknown"
        
        pygame.mixer.music.load(path)
        pygame.mixer.music.play(start=pause_offset)
        paused = False
        song_start_time = time.time() - pause_offset
        pause_offset = 0
    except Exception as e:
        print(f"Error playing song: {e}")

def pause_song():
    global paused, pause_offset
    pygame.mixer.music.pause()
    paused = True
    pause_offset = time.time() - song_start_time

def resume_song():
    global paused, song_start_time
    pygame.mixer.music.unpause()
    paused = False
    song_start_time = time.time() - pause_offset

def skip_song():
    global song_index
    if songs:
        song_index = (song_index + 1) % len(songs)
        play_song(song_index)

def prev_song():
    global song_index
    if songs:
        song_index = (song_index - 1) % len(songs)
        play_song(song_index)

def toggle_shuffle():
    global shuffle
    shuffle = not shuffle
    if current_playlist:
        load_playlist(current_playlist)

def handle_keyboard(event):
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_F5:  # Play/Pause
            if paused:
                resume_song()
            else:
                pause_song()
        elif event.key == pygame.K_F4:  # Previous
            prev_song()
        elif event.key == pygame.K_F6:  # Next
            skip_song()

def get_clicked_song_index(mouse_y, header_y, cover_size, scroll_offset, song_panel_height, songs):
    # Calculate the y position where the song list starts
    list_start_y = header_y + cover_size + 40
    # Adjust mouse_y for scrolling
    relative_y = mouse_y + scroll_offset - list_start_y
    # Find which song index was clicked
    if 0 <= relative_y < len(songs) * song_panel_height:
        return int(relative_y // song_panel_height)
    return None

def run(screen):
    global song_current_time, scroll_offset, is_scrolling, scroll_start_y, scroll_start_offset, is_mouse_over_scrollbar, is_home, paused, current_playlist, songs, song_index
    running = True
    while running:
        if not paused:
            song_current_time = time.time() - song_start_time
            if not pygame.mixer.music.get_busy() and songs:
                skip_song()
        
        draw_ui(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                handle_keyboard(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                
                # Handle exit button click
                if mx < SIDEBAR_WIDTH and HEIGHT - PLAYER_HEIGHT - 60 <= my <= HEIGHT - PLAYER_HEIGHT - 20:
                    running = False
                    return
                
                # Handle home button click
                elif mx < SIDEBAR_WIDTH and 20 <= my <= 50:  # Home button area
                    is_home = True
                    current_playlist = None
                    songs = []
                    song_index = 0
                    paused = True
                    pygame.mixer.music.stop()
                    scroll_offset = 0
                
                # Handle scrollbar click
                elif current_playlist and WIDTH - SCROLLBAR_WIDTH <= mx <= WIDTH and my < HEIGHT - PLAYER_HEIGHT:
                    # Calculate if click is on the scrollbar
                    list_area_height = HEIGHT - PLAYER_HEIGHT - 260
                    total_songs_height = len(songs) * 60
                    if total_songs_height > 0:
                        scrollbar_height = min(list_area_height, int(list_area_height * (list_area_height / total_songs_height)))
                        scrollbar_y = 260 + (scroll_offset / total_songs_height) * (list_area_height - scrollbar_height)
                        
                        if scrollbar_y <= my <= scrollbar_y + scrollbar_height:
                            is_scrolling = True
                            scroll_start_y = my
                            scroll_start_offset = scroll_offset
                
                # Handle sidebar playlist clicks
                elif mx < SIDEBAR_WIDTH and my >= 80 and my < HEIGHT - PLAYER_HEIGHT:  # Adjusted for home button
                    playlist_index = (my - 80) // 40  # Adjusted for home button
                    if 0 <= playlist_index < len(PLAYLISTS):
                        is_home = False
                        load_playlist(list(PLAYLISTS.keys())[playlist_index])
                        scroll_offset = 0  # Reset scroll when changing playlists
                
                # Handle playlist grid clicks
                elif is_home and mx >= SIDEBAR_WIDTH and my < HEIGHT - PLAYER_HEIGHT:
                    # Match the dynamic grid calculation from draw_ui
                    cols = 4
                    h_padding = 60
                    h_margin = 40
                    v_margin = 40
                    label_height = 40

                    grid_area_width = WIDTH - SIDEBAR_WIDTH - (2 * h_padding)
                    grid_size = (grid_area_width - (cols - 1) * h_margin) // cols

                    # Calculate number of rows
                    num_playlists = len(PLAYLISTS)
                    rows = (num_playlists + cols - 1) // cols

                    # Calculate the total dimensions of the grid
                    total_grid_width = (cols * grid_size) + ((cols - 1) * h_margin)
                    total_grid_height = (rows * (grid_size + label_height)) + ((rows - 1) * v_margin)

                    # Calculate top-left starting position to center the grid
                    content_area_width = WIDTH - SIDEBAR_WIDTH
                    content_area_height = HEIGHT - PLAYER_HEIGHT
                    start_x = SIDEBAR_WIDTH + (content_area_width - total_grid_width) // 2
                    start_y = (content_area_height - total_grid_height) // 2
                    
                    # Check if click is within the bounds of the entire grid
                    if start_x <= mx < start_x + total_grid_width and start_y <= my < start_y + total_grid_height:
                        # Determine which cell was clicked
                        col_clicked = (mx - start_x) // (grid_size + h_margin)
                        row_clicked = (my - start_y) // (grid_size + label_height + v_margin)
                        
                        # Check if the click was inside the actual item, not the margin
                        item_x = start_x + col_clicked * (grid_size + h_margin)
                        item_y = start_y + row_clicked * (grid_size + label_height + v_margin)
                        
                        if item_x <= mx < item_x + grid_size and item_y <= my < item_y + (grid_size + label_height):
                            playlist_index = row_clicked * cols + col_clicked
                            if 0 <= playlist_index < num_playlists:
                                is_home = False
                                load_playlist(list(PLAYLISTS.keys())[playlist_index])
                                scroll_offset = 0
                
                # Handle main area clicks
                elif current_playlist and my < HEIGHT - PLAYER_HEIGHT:
                    # Use the same variables as in draw_ui for accurate click mapping
                    header_y = 20
                    cover_size = int(HEIGHT * 0.28)
                    song_panel_height = int(HEIGHT * 0.10)
                    list_start_y = header_y + cover_size + 40
                    clicked_index = int((my + scroll_offset - list_start_y) // song_panel_height)
                    if 0 <= clicked_index < len(songs):
                        load_playlist(current_playlist, False)
                        play_song(clicked_index)
                
                # Handle player controls
                if HEIGHT - PLAYER_HEIGHT <= my <= HEIGHT:
                    if WIDTH // 2 - 120 <= mx <= WIDTH // 2 - 70:
                        prev_song()
                    elif WIDTH // 2 - 25 <= mx <= WIDTH // 2 + 25:
                        resume_song() if paused else pause_song()
                    elif WIDTH // 2 + 70 <= mx <= WIDTH // 2 + 120:
                        skip_song()
                    elif WIDTH - 60 <= mx <= WIDTH - 20:
                        toggle_shuffle()

            elif event.type == pygame.MOUSEBUTTONUP:
                is_scrolling = False
            
            elif event.type == pygame.MOUSEMOTION:
                if is_scrolling and current_playlist:
                    mx, my = pygame.mouse.get_pos()
                    # Calculate new scroll offset
                    list_area_height = HEIGHT - PLAYER_HEIGHT - 260
                    total_songs_height = len(songs) * 60
                    scroll_ratio = (my - scroll_start_y) / list_area_height
                    new_offset = scroll_start_offset + (scroll_ratio * total_songs_height)
                    scroll_offset = max(0, min(new_offset, total_songs_height - list_area_height))
                
                # Update mouse over scrollbar state
                mx, my = pygame.mouse.get_pos()
                if current_playlist and WIDTH - SCROLLBAR_WIDTH <= mx <= WIDTH and my < HEIGHT - PLAYER_HEIGHT:
                    list_area_height = HEIGHT - PLAYER_HEIGHT - 260
                    total_songs_height = len(songs) * 60
                    if total_songs_height > 0:
                        scrollbar_height = min(list_area_height, int(list_area_height * (list_area_height / total_songs_height)))
                        scrollbar_y = 260 + (scroll_offset / total_songs_height) * (list_area_height - scrollbar_height)
                        is_mouse_over_scrollbar = scrollbar_y <= my <= scrollbar_y + scrollbar_height
                    else:
                        is_mouse_over_scrollbar = False
                else:
                    is_mouse_over_scrollbar = False

            # Handle mouse wheel scrolling
            elif event.type == pygame.MOUSEWHEEL:
                if current_playlist:
                    mx, my = pygame.mouse.get_pos()
                    if SIDEBAR_WIDTH <= mx <= WIDTH - SCROLLBAR_WIDTH and my < HEIGHT - PLAYER_HEIGHT:
                        list_area_height = HEIGHT - PLAYER_HEIGHT - 260
                        total_songs_height = len(songs) * 60
                        scroll_offset = max(0, min(scroll_offset - event.y * 30, total_songs_height - list_area_height))

        clock.tick(60)

    pygame.mixer.music.stop()
    pygame.quit()
