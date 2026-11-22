# config.py
import os
import pygame

# --- Окно ---
WIDTH, HEIGHT = 1280, 720
FPS = 60
TITLE = "Квартира"

# --- Пути ---
ASSETS = os.path.join(os.path.dirname(__file__), "assets")

# --- Баланс ---
SHIFT_DURATION = 360.0        # 6 минут
TENSION_MAX = 100
TENSION_DECAY = 0.5
TENSION_FAIL = 100

ROUTINE_INTERVAL = (15.0, 25.0)
ROUTINE_REACTION = 8.0
ROUTINE_PENALTY = 10

ANOMALY_INTERVAL = (20.0, 35.0)
ANOMALY_LIFETIME = 12.0
ANOMALY_PENALTY = 15
ANOMALY_INFECT_CHANCE = 0.3

MOLD_MAX_ACTIVE = 3
MOLD_GROW_TIME = (14.0, 22.0)
MOLD_STAGES = 3
MOLD_SPRAY_COOLDOWN = 20.0
MOLD_FIRE_TENSION = 12
MOLD_INFECT_GROWTH = 2.0

# --- Цвета (заглушки) ---
COL_BG = (25, 25, 30)
COL_ROOM = (40, 40, 48)
COL_ROOM_INFECTED = (45, 60, 45)
COL_HOTSPOT = (90, 90, 100)
COL_HOTSPOT_HOVER = (140, 140, 160)
COL_HOTSPOT_ACTIVE = (200, 160, 60)
COL_MOLD = (60, 110, 60)
COL_MOLD_DARK = (40, 80, 40)
COL_TEXT = (220, 220, 220)
COL_TEXT_DIM = (120, 120, 130)
COL_TENSION = (180, 60, 60)
COL_UI = (15, 15, 18)
COL_BTN = (35, 35, 42)
COL_BTN_HOVER = (55, 55, 65)
COL_BTN_BORDER = (80, 80, 95)
COL_WARN = (200, 80, 80)
COL_GOOD = (200, 180, 60)

# --- Шрифты ---
pygame.font.init()
FONT = pygame.font.SysFont("consolas", 20)
FONT_SMALL = pygame.font.SysFont("consolas", 16)
FONT_TINY = pygame.font.SysFont("consolas", 13)
FONT_BIG = pygame.font.SysFont("consolas", 40)
FONT_HUGE = pygame.font.SysFont("consolas", 64)

# --- Ассеты (опционально) ---
def load_image(name):
    path = os.path.join(ASSETS, name)
    if os.path.exists(path):
        return pygame.image.load(path).convert_alpha()
    return None

def load_sound(name):
    path = os.path.join(ASSETS, name)
    if os.path.exists(path):
        return pygame.mixer.Sound(path)
    return None