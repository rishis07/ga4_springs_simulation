import pygame
from pathlib import Path
import pandas as pd
import numpy as np
from pathlib import Path
import random

from assets_uniform_grid import Spring, Link, ClockDisplay
from constants import WIDTH, HEIGHT, WHITE, BLACK, RED, PINK

# Read files
base_dir = Path(__file__).parent.absolute()


# Initialize Pygame
pygame.init()


screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spring Simulation")

# timer event
PARTICLES = 160 
time_delay = 1000
timer_event = pygame.USEREVENT + 1
pygame.time.set_timer(timer_event, time_delay)

font = pygame.font.Font(None, 36)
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

    point = Spring((WIDTH / 2, HEIGHT / 2), id=0, color=RED, name="anchor")
    point.head.size = 25
    point.gravity = np.array([1.0, 1.0])
    point.spring_constant = 0.0007
    point.damping = 0.99
    point.rest_length = 100
    point.cell_size = 25

    point.debug_line = False 
    point.debug_xy = False
    point.debug_params = False 

    for i in range(PARTICLES):
        rand_x = random.randint(-400, 400)
        rand_y = random.randint(-400, 400)
        l = Link(point.head.pos[0] + rand_x, point.head.pos[1] + rand_y, story=None, color=PINK)
        l.size = 10
        point.add_link(l)
    # point.links[0].size = 25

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
                    new_link = Link(
                        point.head.pos[0] + 200,
                        point.head.pos[1],
                        story=None,
                        color=PINK,
                    )
                    new_link.size = 25
                    point.add_link(new_link)

        # Move the spring
        point.move_links()

        # Draw the spring (lines and circles)
        point.draw(screen)

        # Cap the frame rate
        clock.tick(60)
        text = font.render(f"{clock.get_fps()}", True, WHITE)
        screen.blit(text, (WIDTH - 80, 25))

        # Update the display
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":

    root_dir = Path(__file__).parent.absolute()
    # intro()
    game_loop()
