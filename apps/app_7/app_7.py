import pygame
import requests
import textwrap
import io
import urllib.request
import feedparser
import re
import html
import random

WIDTH, HEIGHT = 1920, 1080
BG_COLOR = (10, 10, 20)
GLOW_COLOR = (0, 200, 255)
TEXT_COLOR = (0, 255, 255)

API_KEY = "p5OxdaNFRUKL2ebnw74MG_x-zeYoNQiAIsP8oXlz8f95-2SD"
API_BASE = "https://api.currentsapi.services/v1/latest-news"

# ==== SCALING ====
scale_factor = HEIGHT / 1080.0

def scaled(val):
    return max(1, int(val * scale_factor))

# ==== FONT & UI INIT ====
pygame.font.init()
font = pygame.font.Font(r"D:/HoloMat v2.0/Arame-Regular.ttf", scaled(28))
headline_font = pygame.font.Font(r"D:/HoloMat v2.0/Arame-Regular.ttf", scaled(36))
LINE_HEIGHT = scaled(48)

scroll_offset = 0
selected_topic = "general"
selected_article = None

TOPIC_FEEDS = {
    "general": "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en",
    "world": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-IN&gl=IN&ceid=IN:en",
    "business": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-IN&gl=IN&ceid=IN:en",
    "technology": "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=en-IN&gl=IN&ceid=IN:en",
    "sports": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-IN&gl=IN&ceid=IN:en",
    "entertainment": "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=en-IN&gl=IN&ceid=IN:en",
    "health": "https://news.google.com/rss/headlines/section/topic/HEALTH?hl=en-IN&gl=IN&ceid=IN:en",
    "science": "https://news.google.com/rss/headlines/section/topic/SCIENCE?hl=en-IN&gl=IN&ceid=IN:en"
}

def extract_image_from_summary(summary):
    # Try to extract the first image src from the HTML summary
    match = re.search(r'<img[^>]+src="([^">]+)"', summary)
    return match.group(1) if match else None

def clean_summary(title, summary):
    # Remove HTML tags
    summary = re.sub('<[^<]+?>', '', summary)
    # Decode HTML entities
    summary = html.unescape(summary)
    # Remove repeated title at the start
    if summary.startswith(title):
        summary = summary[len(title):].lstrip(' .:-')
    # Only keep the first paragraph or up to 'Read more'
    summary = summary.split('Read more')[0].strip()
    summary = summary.split('\n')[0].strip()
    # Remove excessive whitespace
    summary = re.sub(r'\\s+', ' ', summary)
    return summary

def get_news(topic):
    url = TOPIC_FEEDS.get(topic, TOPIC_FEEDS["general"])
    feed = feedparser.parse(url)
    articles = []
    placeholder_files = [
        'D:/HoloMat v2.0/apps/app_7/placeholder1.jpg',
        'D:/HoloMat v2.0/apps/app_7/placeholder2.jpg',
        'D:/HoloMat v2.0/apps/app_7/placeholder3.jpg',
        'D:/HoloMat v2.0/apps/app_7/placeholder4.jpg',
    ]
    for entry in feed.entries[:25]:
        title = entry.title
        summary = clean_summary(title, entry.summary)
        link = entry.link
        image_url = extract_image_from_summary(entry.summary)
        placeholder_path = None
        if not image_url:
            placeholder_path = random.choice(placeholder_files)
        articles.append((title, summary, image_url, placeholder_path))
    return articles if articles else [("No news found.", "Try again later or check the feed.", None, None)]

def draw_glow_rect(surface, rect, color, intensity=100):
    glow = pygame.Surface((rect.width + 8, rect.height + 8), pygame.SRCALPHA)
    pygame.draw.rect(glow, color + (intensity,), glow.get_rect(), border_radius=10)
    surface.blit(glow, (rect.x - 4, rect.y - 4))

def wrap_text(text, font, max_width):
    words = text.split(' ')
    lines = []
    current_line = ''
    for word in words:
        # If the word itself is too long, break it
        while font.size(word)[0] > max_width:
            for i in range(1, len(word)+1):
                if font.size(word[:i])[0] > max_width:
                    break
            # Add the part that fits
            if current_line:
                lines.append(current_line.rstrip())
                current_line = ''
            lines.append(word[:i-1])
            word = word[i-1:]
        test_line = current_line + (word + ' ')
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line.rstrip())
            current_line = word + ' '
    if current_line:
        lines.append(current_line.rstrip())
    return lines

def run(screen):
    global scroll_offset, selected_topic, selected_article

    pygame.init()
    clock = pygame.time.Clock()

    # ==== Dynamic Layout ====
    margin = scaled(50)
    button_panel_width = scaled(300)
    button_height = scaled(65)
    button_spacing = scaled(25)
    
    topics = ["general", "world", "business", "technology", "sports", "entertainment", "health", "science"]
    labels = ["GENERAL", "WORLD", "BUSINESS", "TECH", "SPORTS", "ENTERTAINMENT", "HEALTH", "SCIENCE"]
    
    buttons = []
    button_y = margin
    for i in range(len(topics)):
        buttons.append(pygame.Rect(margin, button_y, button_panel_width, button_height))
        button_y += button_height + button_spacing
    
    exit_button = pygame.Rect(margin, button_y + button_spacing, button_panel_width, button_height)
    back_button = pygame.Rect(margin, exit_button.bottom + button_spacing, button_panel_width, button_height)
    
    news_panel_x = margin * 2 + button_panel_width
    news_rect = pygame.Rect(
        news_panel_x,
        margin,
        WIDTH - news_panel_x - margin,
        HEIGHT - margin * 2
    )

    selected_topic_index = topics.index(selected_topic)
    news_items = get_news(selected_topic)

    running = True
    while running:
        screen.fill(BG_COLOR)
        
        # Draw news panel outline to match screenshot
        pygame.draw.rect(screen, GLOW_COLOR, news_rect, 2, border_radius=15)

        for i, btn in enumerate(buttons):
            is_selected = i == selected_topic_index
            button_color = (50, 50, 90) if is_selected else (30, 30, 50)
            glow_intensity = 150 if is_selected else 80

            draw_glow_rect(screen, btn, GLOW_COLOR, glow_intensity)
            pygame.draw.rect(screen, button_color, btn, border_radius=10)

            label_surf = font.render(labels[i], True, TEXT_COLOR)
            screen.blit(label_surf, label_surf.get_rect(center=btn.center))

        # Exit Button
        draw_glow_rect(screen, exit_button, (255, 50, 50), 100)
        pygame.draw.rect(screen, (80, 20, 20), exit_button, border_radius=10)
        exit_txt = font.render("EXIT", True, TEXT_COLOR)
        screen.blit(exit_txt, exit_txt.get_rect(center=exit_button.center))

        if selected_article is not None:
            # Back Button
            draw_glow_rect(screen, back_button, GLOW_COLOR, 100)
            pygame.draw.rect(screen, (20, 80, 20), back_button, border_radius=10)
            back_txt = font.render("BACK", True, TEXT_COLOR)
            screen.blit(back_txt, back_txt.get_rect(center=back_button.center))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 4: # Scroll up
                    scroll_offset = max(scroll_offset - LINE_HEIGHT * 2, 0)
                elif event.button == 5: # Scroll down
                    scroll_offset += LINE_HEIGHT * 2

                elif exit_button.collidepoint(event.pos):
                    running = False

                elif back_button.collidepoint(event.pos) and selected_article is not None:
                    selected_article = None
                    scroll_offset = 0

                for i, btn in enumerate(buttons):
                    if btn.collidepoint(event.pos):
                        selected_topic = topics[i]
                        selected_topic_index = i
                        selected_article = None
                        scroll_offset = 0
                        news_items = get_news(selected_topic)

                if news_rect.collidepoint(event.pos) and selected_article is None:
                    rel_y = event.pos[1] - news_rect.y + scroll_offset
                    
                    current_y = 0
                    clicked_index = -1
                    for index, (title, _, _, _) in enumerate(news_items):
                        lines = wrap_text("- " + title, font, news_rect.width - scaled(40))
                        article_height = (len(lines) + 1) * LINE_HEIGHT
                        if current_y <= rel_y < current_y + article_height:
                            clicked_index = index
                            break
                        current_y += article_height
                    
                    if clicked_index != -1:
                        selected_article = clicked_index
                        scroll_offset = 0

        y = news_rect.y + scaled(20) - scroll_offset
        content_height = 0
        
        if selected_article is None:
            # News List View
            all_lines_info = []
            for title, _, _, _ in news_items:
                lines = wrap_text("- " + title, font, news_rect.width - scaled(40))
                all_lines_info.append(lines)
                all_lines_info.append([''])
            
            visible_y = news_rect.y + scaled(20)
            for line_group in all_lines_info:
                for ln in line_group:
                    if visible_y > news_rect.y and visible_y < news_rect.bottom - LINE_HEIGHT:
                        txt = font.render(ln, True, TEXT_COLOR)
                        screen.blit(txt, (news_rect.x + scaled(20), visible_y))
                    visible_y += LINE_HEIGHT
            content_height = visible_y - (news_rect.y + scaled(20))
            
            # Draw styled scroll bar
            if content_height > news_rect.height:
                bar_height = max(scaled(40), news_rect.height * (news_rect.height / content_height))
                scrollable_range = content_height - news_rect.height
                
                if scrollable_range > 0:
                    bar_travel_range = news_rect.height - bar_height
                    bar_y = news_rect.y + (scroll_offset / scrollable_range) * bar_travel_range
                    
                    bar_rect = pygame.Rect(news_rect.right - scaled(12), bar_y, scaled(5), bar_height)
                    pygame.draw.rect(screen, GLOW_COLOR, bar_rect, border_radius=3)
        else:
            title, summary, image_url, placeholder_path = news_items[selected_article]
            headline_lines = wrap_text(title, headline_font, news_rect.width - scaled(40))
            for ln in headline_lines:
                txt = headline_font.render(ln, True, TEXT_COLOR)
                screen.blit(txt, (news_rect.x + scaled(20), y))
                y += headline_font.get_linesize()
            y += scaled(15)

            max_img_width = news_rect.width - scaled(40)
            max_img_height = scaled(250)

            img_surface = None
            if image_url:
                try:
                    with urllib.request.urlopen(image_url, timeout=3) as url_img:
                        img_data = url_img.read()
                        img_file = io.BytesIO(img_data)
                        loaded_img = pygame.image.load(img_file)
                        img_w, img_h = loaded_img.get_size()
                        scale = min(max_img_width / img_w, max_img_height / img_h, 1)
                        new_size = (int(img_w * scale), int(img_h * scale))
                        img_surface = pygame.transform.smoothscale(loaded_img, new_size)
                except Exception as e:
                    print("Failed to load image:", e)
            if not img_surface and placeholder_path:
                try:
                    loaded_img = pygame.image.load(placeholder_path)
                    img_w, img_h = loaded_img.get_size()
                    scale = min(max_img_width / img_w, max_img_height / img_h, 1)
                    new_size = (int(img_w * scale), int(img_h * scale))
                    img_surface = pygame.transform.smoothscale(loaded_img, new_size)
                except Exception as e:
                    print('Failed to load placeholder image:', e)
            if img_surface:
                img_rect = img_surface.get_rect()
                img_rect.topleft = (news_rect.x + scaled(20), y)
                screen.blit(img_surface, img_rect)
                y += img_rect.height + scaled(12)

            lines = wrap_text(summary, font, news_rect.width - scaled(40))
            for ln in lines:
                txt = font.render(ln, True, TEXT_COLOR)
                screen.blit(txt, (news_rect.x + scaled(20), y))
                y += LINE_HEIGHT

        pygame.display.flip()
        clock.tick(60)

    return screen

