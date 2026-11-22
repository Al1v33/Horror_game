# main.py
import pygame
from config import WIDTH, HEIGHT, FPS, TITLE
from game import Game

def main():
    pygame.init()
    pygame.mixer.init() #для звуков
    
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)

    game = Game(screen)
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
