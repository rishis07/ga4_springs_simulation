import pygame
import numpy as np
from pathlib import Path

from assets_single_axi import Spring, Link
from constants import WIDTH, HEIGHT, WHITE, BLACK, RED, PINK


# Initialize Pygame
pygame.init()


screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spring Simulation")


clock = pygame.time.Clock()


def end_game():
    pygame.quit()
    quit()


def intro():
    running = True
    while running:
        screen.fill(BLACK)

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                running = False

        # Draw press start
        font = pygame.font.Font(None, 36)
        text = font.render("Press to start", True, WHITE)
        screen.blit(text, (WIDTH / 2 - 100, HEIGHT / 2))

        pygame.display.flip()


def game_loop():

    point = Spring((WIDTH / 2, HEIGHT / 2), color=RED, name="anchor")
    point.head.size = 25
    point.gravity = np.array([0.0, 0.1])
    point.spring_constant = 0.0035
    point.damping = 0.99
    point.rest_length = 100

    point.debug_line = True
    point.debug_xy = False
    point.debug_params = True

    point.add_link(Link(point.head.pos[0], point.head.pos[1] + 300, color=PINK))
    point.links[0].size = 25

    # Main game loop
    running = True
    while running:
        screen.fill(BLACK)

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    end_game()
                if event.key == pygame.K_w:
                    point.debug_line = not point.debug_line
                    point.debug_xy = not point.debug_xy
                    point.debug_params = not point.debug_params

                if event.key == pygame.K_a:
                    point.spring_constant += 0.0005
                if event.key == pygame.K_s:
                    point.damping += 0.05
                if event.key == pygame.K_d:
                    point.gravity += 0.05
                if event.key == pygame.K_z:
                    point.spring_constant -= 0.0005
                if event.key == pygame.K_x:
                    point.damping -= 0.05
                if event.key == pygame.K_c:
                    point.gravity -= 0.05
                if event.key == pygame.K_SPACE:
                    pass

        # Move the spring
        point.move_links()

        # Draw the spring (lines and circles)
        point.draw(screen)

        # Update the display
        pygame.display.flip()

        # Cap the frame rate
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":

    root_dir = Path(__file__).parent.absolute()
    # intro()
    game_loop()
