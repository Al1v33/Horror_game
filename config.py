import os
import pygame

WIDTH, HEIGHT = 1280, 720
FPS = 60
TITLE = "The_Mold"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
MUSIC_DIR = os.path.join(SOUNDS_DIR, "music")
SFX_DIR = os.path.join(SOUNDS_DIR, "sfx")

MUSIC_FILENAME = "background.wav"


def load_image(name):
    path = os.path.join(IMAGES_DIR, name)
    if not os.path.isfile(path):
        print(f"Не удалось найти изображение: {path}")
        return None
    try:
        image = pygame.image.load(path)
        return image.convert_alpha() if pygame.display.get_surface() else image
    except pygame.error as error:
        print(f"Ошибка загрузки изображения {path}: {error}")
        return None


def load_sound(name):
    path = os.path.join(SFX_DIR, name)
    if not os.path.isfile(path):
        print(f"Не удалось найти звуковой эффект: {path}")
        return None
    if not pygame.mixer.get_init():
        return None
    try:
        return pygame.mixer.Sound(path)
    except pygame.error as error:
        print(f"Ошибка загрузки звука {path}: {error}")
        return None


def get_music_path(name=MUSIC_FILENAME):
    path = os.path.join(MUSIC_DIR, name)
    return path if os.path.isfile(path) else None


SHIFT_DURATION = 360.0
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
MOLD_SPAWN_INTERVAL = (10.0, 18.0)

DIFFICULTIES = {
    "easy": {
        "routine_interval": (20.0, 30.0),
        "routine_reaction": 11.0,
        "anomaly_interval": (28.0, 40.0),
        "anomaly_lifetime": 16.0,
        "anomaly_infect_chance": 0.15,
        "mold_grow_time": (20.0, 28.0),
        "mold_spawn_interval": (18.0, 26.0),
        "tension_decay": 0.75,
    },
    "normal": {
        "routine_interval": ROUTINE_INTERVAL,
        "routine_reaction": ROUTINE_REACTION,
        "anomaly_interval": ANOMALY_INTERVAL,
        "anomaly_lifetime": ANOMALY_LIFETIME,
        "anomaly_infect_chance": ANOMALY_INFECT_CHANCE,
        "mold_grow_time": MOLD_GROW_TIME,
        "mold_spawn_interval": MOLD_SPAWN_INTERVAL,
        "tension_decay": TENSION_DECAY,
    },
    "hard": {
        "routine_interval": (10.0, 18.0),
        "routine_reaction": 6.0,
        "anomaly_interval": (13.0, 24.0),
        "anomaly_lifetime": 9.0,
        "anomaly_infect_chance": 0.5,
        "mold_grow_time": (9.0, 15.0),
        "mold_spawn_interval": (7.0, 13.0),
        "tension_decay": 0.3,
    },
}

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

pygame.font.init()
FONT = pygame.font.SysFont("consolas", 20)
FONT_SMALL = pygame.font.SysFont("consolas", 16)
FONT_TINY = pygame.font.SysFont("consolas", 13)
FONT_BIG = pygame.font.SysFont("consolas", 40)
FONT_HUGE = pygame.font.SysFont("consolas", 64)
