import pygame
from config import get_music_path


class AudioManager:
    def __init__(self, music_volume=0.5, sfx_volume=0.7, music_enabled=True):
        self.music_volume = self._clamp(music_volume)
        self.sfx_volume = self._clamp(sfx_volume)
        self.music_enabled = bool(music_enabled)
        self.music_loaded = False
        self.music_filename = "background.wav"
        self._music_error_shown = False
        self._apply_music_volume()

    @staticmethod
    def _clamp(value):
        try:
            return max(0.0, min(1.0, float(value)))
        except (TypeError, ValueError):
            return 0.5

    def _apply_music_volume(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self.music_volume)

    def play_music(self, filename="background.wav"):
        if not self.music_enabled or not pygame.mixer.get_init():
            return
        if pygame.mixer.music.get_busy() and self.music_loaded:
            return

        path = get_music_path(filename)
        if path is None:
            if not self._music_error_shown:
                print(f"Фоновая музыка пока не добавлена: assets/sounds/music/{filename}")
                self._music_error_shown = True
            return

        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(-1)
            self.music_loaded = True
            self.music_filename = filename
        except pygame.error as error:
            print(f"Не удалось запустить фоновую музыку: {error}")

    def stop_music(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
        self.music_loaded = False

    def set_music_enabled(self, enabled):
        self.music_enabled = bool(enabled)
        if self.music_enabled:
            self.play_music(self.music_filename)
        else:
            self.stop_music()

    def set_music_volume(self, volume):
        self.music_volume = self._clamp(volume)
        self._apply_music_volume()

    def set_sfx_volume(self, volume):
        self.sfx_volume = self._clamp(volume)

    def play_sfx(self, sound):
        if sound is None or not pygame.mixer.get_init():
            return
        sound.set_volume(self.sfx_volume)
        sound.play()
