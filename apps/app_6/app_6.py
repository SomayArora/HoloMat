import pygame
import calendar
import datetime
import json
import os

# ==== CONFIGURATION ====
WIDTH, HEIGHT = 1920, 1080
BG_COLOR = (0, 0, 0)
GLOW_COLOR = (0, 200, 255)
TEXT_COLOR = (0, 255, 255)
BUTTON_COLOR = (30, 30, 50)
BUTTON_HOVER_COLOR = (50, 50, 90)
FONT_PATH = r"D:\\HoloMat v2.0\\Arame-Regular.ttf"
SCHEDULE_FILE = r"D:\\HoloMat v2.0\\schedule.json"

# ==== SCALING ====
scale_factor = HEIGHT / 1080.0

def scaled(val):
    return max(1, int(val * scale_factor))

# ==== INIT ====
font = pygame.font.Font(FONT_PATH, scaled(24))
big_font = pygame.font.Font(FONT_PATH, scaled(30))

# Calendar fonts
month_font = pygame.font.Font(FONT_PATH, scaled(48))  # Larger font for month name
weekday_font = pygame.font.Font(FONT_PATH, scaled(32))  # Medium font for weekday names
date_font = pygame.font.Font(FONT_PATH, scaled(28))  # Font for date numbers
holiday_font = pygame.font.Font(FONT_PATH, scaled(18))  # Small font for holiday names

# Schedule panel fonts
panel_title_font = pygame.font.Font(FONT_PATH, scaled(40))  # Font for day name in panel
panel_date_font = pygame.font.Font(FONT_PATH, scaled(32))  # Font for date in panel
panel_event_font = pygame.font.Font(FONT_PATH, scaled(26))  # Font for events in panel
panel_holiday_font = pygame.font.Font(FONT_PATH, scaled(28))  # Font for holiday in panel

# ==== GLOBALS ====
today = datetime.date.today()
current_year = today.year
current_month = today.month
selected_date = today

# ==== SAMPLE HOLIDAYS ====
holidays = {
    # January 2025
    "2025-01-01": "New Year's Day",
    "2025-01-06": "Guru Govind Singh Jayanti",
    "2025-01-14": "Pongal",
    "2025-01-14": "Makar Sankranti",
    "2025-01-26": "Republic Day",

    # February 2025
    "2025-02-02": "Vasant Panchami",
    "2025-02-12": "Guru Ravidas Jayanti",
    "2025-02-19": "Shivaji Jayanti",
    "2025-02-23": "Maharishi Dayanand Saraswati Jayanti",
    "2025-02-26": "Maha Shivaratri",

    # March 2025
    "2025-03-08": "Happy Birthday",
    "2025-03-13": "Holika Dahana",
    "2025-03-14": "Holi",
    "2025-03-14": "Dolyatra",
    "2025-03-30": "Chaitra Sukhladi",
    "2025-03-30": "Ugadi",
    "2025-03-30": "Gudi Padwa",

    # April 2025
    "2025-04-06": "Rama Navami",
    "2025-04-10": "Mahavir Jayanti",
    "2025-04-13": "Vaisakhi",
    "2025-04-14": "Mesadi",
    "2025-04-14": "Ambedkar Jayanti",
    "2025-04-16": "Hanuman Jayanti",
    "2025-04-18": "Good Friday",

    # May 2025
    "2025-05-01": "Labour Day",
    "2025-05-11": "Mother's Day",

    # June 2025
    "2025-06-15": "Father's Day",

    # July 2025
    "2025-07-06": "Dad's Birthday",
    "2025-07-15": "Granpa's Birthday",

    # August 2025
    "2025-08-09": "Raksha Bandhan",
    "2025-08-15": "Independence Day",
    "2025-08-16": "Janmashtami",
    "2025-08-27": "Ganesh Chaturthi",
    "2025-08-31": "Mom's Birthday",

    # September 2025
    "2025-09-02": "Mom-Dad's Marriage Anniversary",
    "2025-09-05": "Teacher's Day",
    "2025-09-22": "1st Day of Sharad Navratri",
    "2025-09-23": "2nd Day of Sharad Navratri",
    "2025-09-24": "3rd Day of Sharad Navratri",
    "2025-09-25": "4th Day of Sharad Navratri",
    "2025-09-26": "5th Day of Sharad Navratri",
    "2025-09-27": "6th Day of Sharad Navratri",
    "2025-09-28": "1st Day of Durga Puja",
    "2025-09-29": "Maha Saptami",
    "2025-09-30": "Maha Ashtami",

    # October 2025
    "2025-10-01": "Maha Navami",
    "2025-10-02": "Mahatma Gandhi Jayanti",
    "2025-10-02": "Dussehra",
    "2025-10-07": "Maharishi Valmiki Jayanti",
    "2025-10-10": "Karva Chauth",
    "2025-10-20": "Diwali",
    "2025-10-22": "Govardhan Puja",
    "2025-10-23": "Bhai Duj",
    "2025-10-28": "Chhat Puja",
    "2025-10-31": "Halloween",

    # November 2025
    "2025-11-05": "Guru Nanak Jayanti",
    "2025-11-14": "Children's Day",
    "2025-11-24": "Guru Tegh Bahadur's Martyrdom Day",

    # December 2025
    "2025-12-25": "Christmas",
    "2025-12-31": "New Year Eve's",

    # January 2026
    "2026-01-01": "New Year's Day",
    "2026-01-14": "Makar Sankranti",
    "2026-01-23": "Vasant Panchami",
    "2026-01-26": "Republic Day",

    # February 2026
    "2026-02-15": "Maha Shivaratri",
    "2026-02-19": "Shivaji Jayanti",

    # March 2026
    "2026-03-04": "Holi",
    "2026-03-08": "Happy Birthday",
    "2026-03-19": "Gudi Padwa",
    "2026-03-19": "Ugadi",
    "2026-03-26": "Ram Navami",

    # April 2026
    "2026-04-03": "Good Friday",

    # May 2026

    # June 2026

    # July 2026
    "2026-07-06": "Dad's Birthday",
    "2026-07-15": "Granpa's Birthday",

    # August 2026
    "2026-08-15": "Independence Day",
    "2026-08-28": "Raksha Bandhan",
    "2026-08-31": "Mom's Birthday",

    # September 2026
    "2026-09-04": "Janmashtami",
    "2026-09-14": "Ganesh Chaturthi",

    # October 2026
    "2026-10-02": "Mahatma Gandhi Jayanti",
    "2026-10-11": "1st Day of Sharad Navratri",
    "2026-10-17": "1st Day of Durga Puja",
    "2026-10-20": "Dussehra",
    "2026-10-29": "Karva Chauth",

    # November 2026
    "2026-11-08": "Diwali",
    "2026-11-11": "Bhai Duj",
    "2026-11-15": "Chhat Puja",

    # December 2026
    "2026-12-25": "Christmas",
    "2026-12-31": "New Year Eve's"

}


# ==== FUNCTIONS ====
def draw_glow_rect(surface, rect, color, intensity=100):
    glow = pygame.Surface((rect.width + 8, rect.height + 8), pygame.SRCALPHA)
    pygame.draw.rect(glow, color + (intensity,), glow.get_rect(), border_radius=10)
    surface.blit(glow, (rect.x - 4, rect.y - 4))

def load_schedule(year, month):
    if not os.path.exists(SCHEDULE_FILE):
        return {}
    
    with open(SCHEDULE_FILE, 'r') as f:
        schedule = json.load(f)
    
    # Get the date string for the selected date
    date_str = datetime.date(year, month, 1).strftime("%Y-%m-%d")
    
    # Check if the schedule is in the old format (using day names)
    if any(day in schedule for day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']):
        # Convert old format to new format
        new_schedule = {}
        for day_name, events in schedule.items():
            # Find the next occurrence of this day
            current_date = datetime.date.today()
            while current_date.strftime("%A") != day_name:
                current_date += datetime.timedelta(days=1)
            new_schedule[current_date.strftime("%Y-%m-%d")] = events
        
        # Save the converted schedule
        with open(SCHEDULE_FILE, 'w') as f:
            json.dump(new_schedule, f, indent=2)
        
        return new_schedule.get(date_str, [])
    
    # If already in new format, return the schedule for the date
    return schedule.get(date_str, [])

def save_schedule(schedule):
    with open(SCHEDULE_FILE, 'w') as f:
        json.dump(schedule, f, indent=2)

def draw_calendar(screen, calendar_rect, year, month, selected_day, schedule_data, holidays):
    # Background and border
    pygame.draw.rect(screen, (10, 10, 20), calendar_rect, border_radius=15)
    pygame.draw.rect(screen, GLOW_COLOR, calendar_rect, 2, border_radius=15)

    # Month and Year Header
    title = f"{calendar.month_name[month]} {year}"
    title_surf = month_font.render(title, True, TEXT_COLOR)
    title_rect = title_surf.get_rect(center=(calendar_rect.centerx, calendar_rect.y + 35))
    screen.blit(title_surf, title_rect)

    # Navigation buttons
    prev_btn = pygame.Rect(calendar_rect.x + 20, calendar_rect.y + 20, 40, 40)
    next_btn = pygame.Rect(calendar_rect.right - 60, calendar_rect.y + 20, 40, 40)
    
    pygame.draw.rect(screen, BUTTON_COLOR, prev_btn, border_radius=10)
    pygame.draw.rect(screen, BUTTON_COLOR, next_btn, border_radius=10)
    
    prev_text = weekday_font.render("<", True, TEXT_COLOR)
    next_text = weekday_font.render(">", True, TEXT_COLOR)
    screen.blit(prev_text, prev_text.get_rect(center=prev_btn.center))
    screen.blit(next_text, next_text.get_rect(center=next_btn.center))

    # Weekday labels
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    weekday_y = calendar_rect.y + 75
    weekday_start_x = calendar_rect.x + 25
    weekday_spacing = (calendar_rect.width - 50) / 7

    for i, day in enumerate(days):
        day_surf = weekday_font.render(day, True, TEXT_COLOR)
        day_rect = day_surf.get_rect(center=(weekday_start_x + i * weekday_spacing + weekday_spacing / 2, weekday_y))
        screen.blit(day_surf, day_rect)

    # Dates grid
    cal = calendar.Calendar(firstweekday=0)
    month_matrix = list(cal.itermonthdays(year, month))
    x_start, y_start = calendar_rect.x + 25, calendar_rect.y + 110

    # Calculate cell size and spacing based on calendar_rect size
    num_weeks = (len(month_matrix) + calendar.weekday(year, month, 1)) // 7 + (1 if (len(month_matrix) + calendar.weekday(year, month, 1)) % 7 > 0 else 0)
    cell_w = (calendar_rect.width - 50) / 7
    cell_h = (calendar_rect.height - (y_start - calendar_rect.y) - 25) / num_weeks

    col = 0
    row = 0
    date_rects = {}

    for day in month_matrix:
        if day == 0:
            col += 1
            if col > 6:
                col = 0
                row += 1
            continue

        rect = pygame.Rect(x_start + col * cell_w, y_start + row * cell_h, cell_w, cell_h)
        is_selected = (day == selected_day)
        bg_color = (0, 100, 150) if is_selected else (20, 20, 30)

        pygame.draw.rect(screen, bg_color, rect, border_radius=10)
        pygame.draw.rect(screen, GLOW_COLOR if is_selected else (100, 100, 100), rect, 2, border_radius=10)

        day_surf = date_font.render(str(day), True, TEXT_COLOR)
        day_rect = day_surf.get_rect(center=(rect.centerx, rect.centery - (cell_h / 4)))
        screen.blit(day_surf, day_rect)

        date_str = f"{year}-{month:02d}-{day:02d}"
        date_rects[date_str] = rect

        # Draw holiday name with text wrapping
        holiday_str = holidays.get(date_str)
        if holiday_str:
            words = holiday_str.split(' ')
            wrapped_lines = []
            current_line = ''
            max_width = cell_w - 10

            for word in words:
                test_line = current_line + word + ' '
                if holiday_font.size(test_line)[0] < max_width:
                    current_line = test_line
                else:
                    wrapped_lines.append(current_line.strip())
                    current_line = word + ' '
            wrapped_lines.append(current_line.strip())

            text_y = rect.centery + 5
            for line in wrapped_lines:
                line_surf = holiday_font.render(line, True, GLOW_COLOR)
                line_rect = line_surf.get_rect(center=(rect.centerx, text_y))
                screen.blit(line_surf, line_rect)
                text_y += holiday_font.get_linesize()

        col += 1
        if col > 6:
            col = 0
            row += 1

    return prev_btn, next_btn, date_rects

def draw_schedule_panel(screen, panel_rect, selected_date, events, holidays):
    # Panel background and border
    pygame.draw.rect(screen, (15, 15, 30), panel_rect, border_radius=15)
    pygame.draw.rect(screen, GLOW_COLOR, panel_rect, 2, border_radius=15)

    y = panel_rect.y + scaled(30)

    # Day name
    day_name = selected_date.strftime("%A")
    day_surf = panel_title_font.render(day_name, True, TEXT_COLOR)
    day_rect = day_surf.get_rect(center=(panel_rect.centerx, y))
    screen.blit(day_surf, day_rect)
    y += scaled(50)

    # Full date
    date_str = selected_date.strftime("%d %B %Y")
    date_surf = panel_date_font.render(date_str, True, TEXT_COLOR)
    date_rect = date_surf.get_rect(center=(panel_rect.centerx, y))
    screen.blit(date_surf, date_rect)
    y += scaled(45)

    # Holiday (if any)
    holiday_str = holidays.get(selected_date.strftime("%Y-%m-%d"))
    if holiday_str:
        holiday_surf = panel_holiday_font.render(holiday_str, True, GLOW_COLOR)
        holiday_rect = holiday_surf.get_rect(center=(panel_rect.centerx, y))
        screen.blit(holiday_surf, holiday_rect)
        y += scaled(40)

    # Events
    if not events:
        no_event_surf = panel_event_font.render("No events scheduled.", True, TEXT_COLOR)
        no_event_rect = no_event_surf.get_rect(center=(panel_rect.centerx, y))
        screen.blit(no_event_surf, no_event_rect)
    else:
        for event_data in events:
            # Handle both old format (string) and new format (dict with time)
            if isinstance(event_data, dict):
                time_str = event_data.get('time', '')
                event_str = event_data.get('event', '')
                event_text = f"{time_str} - {event_str}"
            else:
                event_text = event_data

            # Text wrapping for event titles
            words = event_text.split(' ')
            wrapped_lines = []
            current_line = ''
            max_width = panel_rect.width - scaled(50)

            for word in words:
                test_line = current_line + word + ' '
                if panel_event_font.size(test_line)[0] < max_width:
                    current_line = test_line
                else:
                    wrapped_lines.append(current_line.strip())
                    current_line = word + ' '
            wrapped_lines.append(current_line.strip())

            # Draw each line of the wrapped event title
            for line in wrapped_lines:
                event_surf = panel_event_font.render(f"• {line}", True, TEXT_COLOR)
                event_rect = event_surf.get_rect(topleft=(panel_rect.x + scaled(25), y))
                screen.blit(event_surf, event_rect)
                y += panel_event_font.get_linesize()
            
            # Add extra spacing after each event
            y += scaled(18)  # Add space between events

    # Add and Exit buttons
    button_width = scaled(180)
    button_height = scaled(60)
    button_spacing = scaled(40)
    total_width = button_width * 2 + button_spacing
    start_x = panel_rect.centerx - total_width // 2

    add_btn = pygame.Rect(start_x, panel_rect.bottom - scaled(80), button_width, button_height)
    exit_btn = pygame.Rect(start_x + button_width + button_spacing, panel_rect.bottom - scaled(80), button_width, button_height)

    # Draw buttons
    pygame.draw.rect(screen, BUTTON_COLOR, add_btn, border_radius=12)
    pygame.draw.rect(screen, BUTTON_COLOR, exit_btn, border_radius=12)

    # Draw button text
    add_text = panel_event_font.render("Add Event", True, TEXT_COLOR)
    exit_text = panel_event_font.render("Exit", True, TEXT_COLOR)
    screen.blit(add_text, add_text.get_rect(center=add_btn.center))
    screen.blit(exit_text, exit_text.get_rect(center=exit_btn.center))

    return add_btn, exit_btn

def run(screen):
    global current_month, current_year, selected_date
    schedule_data = {}  # Initialize empty schedule
    clock = pygame.time.Clock()
    running = True
    
    # Load initial schedule
    if os.path.exists(SCHEDULE_FILE):
        with open(SCHEDULE_FILE, 'r') as f:
            schedule_data = json.load(f)

    # --- Layout proportions ---
    margin = 40
    spacing = 32
    panel_width = int(WIDTH * 0.32)
    calendar_width = WIDTH - panel_width - 3 * margin
    calendar_height = HEIGHT - 2 * margin
    panel_height = calendar_height

    calendar_rect = pygame.Rect(margin, margin, calendar_width, calendar_height)
    panel_rect = pygame.Rect(calendar_rect.right + margin, margin, panel_width, panel_height)

    while running:
        screen.fill(BG_COLOR)
        selected_day = selected_date.day
        
        # Get the day name for the selected date
        day_name = selected_date.strftime("%A")
        current_events = schedule_data.get(day_name, [])

        prev_btn, next_btn, date_rects = draw_calendar(screen, calendar_rect, current_year, current_month, selected_day, schedule_data, holidays)
        add_btn, exit_btn = draw_schedule_panel(screen, panel_rect, selected_date, current_events, holidays)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if prev_btn.collidepoint(event.pos):
                    current_month -= 1
                    if current_month < 1:
                        current_month = 12
                        current_year -= 1
                elif next_btn.collidepoint(event.pos):
                    current_month += 1
                    if current_month > 12:
                        current_month = 1
                        current_year += 1
                elif exit_btn.collidepoint(event.pos):
                    running = False
                elif add_btn.collidepoint(event.pos):
                    day_name = selected_date.strftime("%A")
                    if day_name not in schedule_data:
                        schedule_data[day_name] = []
                    
                    # Get current time for new event
                    current_time = datetime.datetime.now().strftime("%H:%M")
                    new_task = {
                        "time": current_time,
                        "event": f"New Task {len(schedule_data[day_name]) + 1}"
                    }
                    schedule_data[day_name].append(new_task)
                    save_schedule(schedule_data)
                else:
                    for day_str, rect in date_rects.items():
                        if rect.collidepoint(event.pos):
                            selected_date = datetime.datetime.strptime(day_str, '%Y-%m-%d').date()

        pygame.display.flip()
        clock.tick(60)

