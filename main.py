import sys
import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, APP_TITLE
from core.engine import GameEngine
from ui.screens import ScreenManager


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(APP_TITLE)
    clock = pygame.time.Clock()

    engine = GameEngine()
    ui_manager = ScreenManager(engine)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                ui_manager.handle_event(event)

        ui_manager.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

    engine.shutdown()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()

# Стабилизирован главный цикл отрисовки Pygame
