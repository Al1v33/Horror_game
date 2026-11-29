import pygame
from config import WIDTH, HEIGHT, FPS, TITLE
from audio_manager import AudioManager
from menu import Menu, load_settings
from game import Game


def main():
    pygame.init()
    audio_available = True
    try:
        pygame.mixer.init()
    except pygame.error as error:
        print(f"Звук недоступен: {error}")
        audio_available = False

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)

    settings = load_settings()
    audio = AudioManager(
        music_volume=settings["music_volume"],
        sfx_volume=settings["sfx_volume"],
        music_enabled=settings["music_enabled"] and audio_available,
    )
    if audio_available and settings["music_enabled"]:
        audio.play_music()

    menu = Menu(screen, settings, audio)
    if menu.run() != "start":
        pygame.quit()
        return

    game = Game(screen, settings, audio)
    clock = pygame.time.Clock()

    while game.running:
        dt = clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            game.handle_event(event)
        game.update(dt)
        game.draw()

    pygame.quit()


if __name__ == "__main__":
    main()
