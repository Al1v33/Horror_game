import json
import os
import pygame
from config import WIDTH, HEIGHT, FPS, COL_BG, COL_TEXT, COL_TEXT_DIM, COL_BTN, COL_BTN_HOVER, COL_BTN_BORDER, FONT, FONT_SMALL, FONT_BIG

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")
DEFAULT_SETTINGS = {
    "music_enabled": True,
    "music_volume": 0.5,
    "sfx_volume": 0.7,
    "difficulty": "normal",
}


def load_settings():
    settings = DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)
        if isinstance(saved, dict):
            settings.update(saved)
    except (OSError, json.JSONDecodeError):
        pass

    settings["music_enabled"] = bool(settings.get("music_enabled", True))
    for key in ("music_volume", "sfx_volume"):
        try:
            settings[key] = max(0.0, min(1.0, float(settings[key])))
        except (TypeError, ValueError):
            settings[key] = DEFAULT_SETTINGS[key]
    if settings.get("difficulty") not in ("easy", "normal", "hard"):
        settings["difficulty"] = "normal"
    save_settings(settings)
    return settings


def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(settings, file, ensure_ascii=False, indent=4)
    except OSError as error:
        print(f"Не удалось сохранить настройки: {error}")


class Menu:
    def __init__(self, screen, settings, audio_manager):
        self.screen = screen
        self.settings = settings
        self.audio = audio_manager
        self.clock = pygame.time.Clock()
        self.page = "main"
        self.running = True
        self.result = "quit"
        self.dragging_slider = None

    def _text(self, value, y, font=FONT, color=COL_TEXT, center=True):
        surface = font.render(value, True, color)
        rect = surface.get_rect(center=(WIDTH // 2, y)) if center else surface.get_rect(topleft=(80, y))
        self.screen.blit(surface, rect)

    def _button(self, rect, label, mouse_pos, font=FONT):
        hovered = rect.collidepoint(mouse_pos)
        pygame.draw.rect(self.screen, COL_BTN_HOVER if hovered else COL_BTN, rect, border_radius=5)
        pygame.draw.rect(self.screen, COL_BTN_BORDER, rect, 2, border_radius=5)
        text = font.render(label, True, COL_TEXT)
        self.screen.blit(text, text.get_rect(center=rect.center))
        return hovered

    def _slider(self, label, key, y, mouse_pos):
        self._text(label, y - 28, FONT_SMALL)
        track = pygame.Rect(WIDTH // 2 - 180, y, 360, 10)
        pygame.draw.rect(self.screen, (65, 65, 75), track, border_radius=5)
        value = self.settings[key]
        fill = pygame.Rect(track.x, track.y, int(track.width * value), track.height)
        pygame.draw.rect(self.screen, (180, 160, 100), fill, border_radius=5)
        knob_x = track.x + int(track.width * value)
        pygame.draw.circle(self.screen, COL_TEXT, (knob_x, track.centery), 10)
        self._text(f"{round(value * 100)}%", y + 28, FONT_SMALL, COL_TEXT_DIM)
        return pygame.Rect(track.x - 12, track.y - 15, track.width + 24, 40)

    def _set_slider(self, key, mouse_x):
        left = WIDTH // 2 - 180
        value = max(0.0, min(1.0, (mouse_x - left) / 360))
        self.settings[key] = value
        if key == "music_volume":
            self.audio.set_music_volume(value)
        else:
            self.audio.set_sfx_volume(value)
        save_settings(self.settings)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            self.result = "quit"
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.page == "settings":
                self.page = "main"
                save_settings(self.settings)
            else:
                self.running = False
                self.result = "quit"
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.page == "settings":
                music_track = pygame.Rect(WIDTH // 2 - 192, 175, 384, 40)
                sfx_track = pygame.Rect(WIDTH // 2 - 192, 285, 384, 40)
                if music_track.collidepoint(pos):
                    self.dragging_slider = "music_volume"
                    self._set_slider("music_volume", pos[0])
                    return
                if sfx_track.collidepoint(pos):
                    self.dragging_slider = "sfx_volume"
                    self._set_slider("sfx_volume", pos[0])
                    return

                toggle = pygame.Rect(WIDTH // 2 - 150, 390, 300, 48)
                easy = pygame.Rect(WIDTH // 2 - 220, 500, 130, 48)
                normal = pygame.Rect(WIDTH // 2 - 65, 500, 130, 48)
                hard = pygame.Rect(WIDTH // 2 + 90, 500, 130, 48)
                back = pygame.Rect(WIDTH // 2 - 120, 600, 240, 48)
                if toggle.collidepoint(pos):
                    self.settings["music_enabled"] = not self.settings["music_enabled"]
                    self.audio.set_music_enabled(self.settings["music_enabled"])
                    save_settings(self.settings)
                elif easy.collidepoint(pos):
                    self.settings["difficulty"] = "easy"
                    save_settings(self.settings)
                elif normal.collidepoint(pos):
                    self.settings["difficulty"] = "normal"
                    save_settings(self.settings)
                elif hard.collidepoint(pos):
                    self.settings["difficulty"] = "hard"
                    save_settings(self.settings)
                elif back.collidepoint(pos):
                    self.page = "main"
                    save_settings(self.settings)
            else:
                start = pygame.Rect(WIDTH // 2 - 150, 330, 300, 58)
                settings = pygame.Rect(WIDTH // 2 - 150, 410, 300, 58)
                quit_button = pygame.Rect(WIDTH // 2 - 150, 490, 300, 58)
                if start.collidepoint(pos):
                    self.result = "start"
                    self.running = False
                elif settings.collidepoint(pos):
                    self.page = "settings"
                elif quit_button.collidepoint(pos):
                    self.result = "quit"
                    self.running = False

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging_slider = None
        if event.type == pygame.MOUSEMOTION and self.dragging_slider:
            self._set_slider(self.dragging_slider, event.pos[0])

    def draw(self):
        self.screen.fill(COL_BG)
        mouse = pygame.mouse.get_pos()
        if self.page == "main":
            self._text("КВАРТИРА", 190, FONT_BIG)
            self._text("Ночная смена", 240, FONT_SMALL, COL_TEXT_DIM)
            self._button(pygame.Rect(WIDTH // 2 - 150, 330, 300, 58), "Новая игра", mouse)
            self._button(pygame.Rect(WIDTH // 2 - 150, 410, 300, 58), "Настройки", mouse)
            self._button(pygame.Rect(WIDTH // 2 - 150, 490, 300, 58), "Выход", mouse)
        else:
            self._text("НАСТРОЙКИ", 90, FONT_BIG)
            self._slider("Громкость музыки", "music_volume", 190, mouse)
            self._slider("Громкость звуковых эффектов", "sfx_volume", 300, mouse)
            toggle_text = "Музыка: ВКЛ" if self.settings["music_enabled"] else "Музыка: ВЫКЛ"
            self._button(pygame.Rect(WIDTH // 2 - 150, 390, 300, 48), toggle_text, mouse, FONT_SMALL)
            self._text("Сложность", 470, FONT_SMALL)
            difficulty_rects = [
                ("easy", pygame.Rect(WIDTH // 2 - 220, 500, 130, 48), "Лёгкая"),
                ("normal", pygame.Rect(WIDTH // 2 - 65, 500, 130, 48), "Обычная"),
                ("hard", pygame.Rect(WIDTH // 2 + 90, 500, 130, 48), "Сложная"),
            ]
            for key, rect, label in difficulty_rects:
                self._button(rect, ("✓ " if self.settings["difficulty"] == key else "") + label, mouse, FONT_SMALL)
            self._button(pygame.Rect(WIDTH // 2 - 120, 600, 240, 48), "Назад", mouse, FONT_SMALL)
        pygame.display.flip()

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                self.handle_event(event)
            self.draw()
        return self.result
