import pygame
import numpy as np
from constants import (
    WIDTH,
    HEIGHT,
    WHITE,
    BLUE,
)


class Link:
    def __init__(self, x, y, color=BLUE):
        self.pos = np.array([x, y])
        self.size = 10
        self.mass = 1
        self.velocity = np.array([0.1, 0.0])
        self.color = color
        self.draw_line = False

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, self.pos, self.size)
        # draw a line
        if self.draw_line:
            pygame.draw.line(
                screen,
                WHITE,
                (self.pos[0] - 100, self.pos[1]),
                (self.pos[0] + 100, self.pos[1]),
                5,
            )


class Spring:
    def __init__(self, pos, color=BLUE, name="Node"):
        self.links = []
        self.rest_length = 1
        self.spring_constant = 0.5
        self.damping = 0.95
        self.gravity = np.array([0.0, 0.0])
        self.name = name

        self.debug_line = False
        self.debug_xy = False
        self.debug_params = False

        self.head = Link(pos[0], pos[1], color)
        self.head.draw_line = False

    def add_link(self, link):
        self.links.append(link)

    def move_links(self):
        for link in self.links:
            dist = link.pos - self.head.pos

            dist_normal = np.linalg.norm(dist)
            dist_normal = dist_normal if dist_normal != 0 else 1
            dist_direction = dist / dist_normal

            # hooke's law
            x = dist_normal - self.rest_length
            spring_force = -1 * self.spring_constant * x

            link.velocity += spring_force * dist_direction
            link.pos += link.velocity

            # Gravity from the head
            link.velocity += dist_direction * 0.1
            link.velocity += self.gravity

            # check for collision
            for other_link in self.links:
                if other_link != link:
                    dist_collision = link.pos - other_link.pos
                    dist_collision_norm = np.linalg.norm(dist_collision)
                    if dist_collision_norm < link.size + other_link.size + 20:
                        dist_collision_direction = dist_collision / (
                            dist_collision_norm + 1
                        )
                        link.velocity += dist_collision_direction * 0.1

            link.velocity *= self.damping
  
            link.pos += link.velocity

            if link.pos[1] < 0:
                link.pos[1] = 0
                link.velocity[1] *= -1
            if link.pos[1] > HEIGHT:
                link.pos[1] = HEIGHT
                link.velocity[1] *= -1
            if link.pos[0] < 0:
                link.pos[0] = 0
                link.velocity[0] *= -1
            if link.pos[0] > WIDTH:
                link.pos[0] = WIDTH
                link.velocity[0] *= -1

    def draw(self, screen):
        for link in self.links:
            if self.debug_line is True:
                pygame.draw.line(screen, WHITE, self.head.pos, link.pos, 2)
            link.draw(screen)
        self.head.draw(screen)
        # draw name
        font = pygame.font.Font(None, 36)
        text = font.render(self.name, True, WHITE)
        screen.blit(text, (self.head.pos[0] - 50, self.head.pos[1] - 50))

        if self.debug_params:
            # draw spring params
            text = font.render(f"spring_constant: {self.spring_constant}", True, WHITE)
            screen.blit(text, (0, 25))
            text = font.render(f"damping: {self.damping}", True, WHITE)
            screen.blit(text, (0, 55))
            text = font.render(f"gravity: {self.gravity}", True, WHITE)
            screen.blit(text, (0, 85))
            text = font.render(f"links: {len(self.links)}", True, WHITE)
            screen.blit(text, (0, 115))


class ClockDisplay:
    def __init__(self, pos, timeseries):
        self.pos = pos
        self.timeseries = timeseries
        self.clock_time = timeseries.pop(0)
        self.font = pygame.font.Font(None, 36)
        self.time_running = False

    def next_time(self):
        self.clock_time = self.timeseries.pop(0)
        return self.clock_time

    def draw(self, screen):
        text = self.font.render(f"{self.clock_time}", True, WHITE)
        if not self.time_running:
            text = self.font.render("Time stoped", True, BLUE)
        screen.blit(text, self.pos)
