import pygame
import pandas as pd
import numpy as np
from collections import defaultdict
from constants import (
    WIDTH,
    HEIGHT,
    WHITE,
    BLUE,
    BLACK,
)


class LinkAnimation:
    def __init__(self, pos, color, size=10) -> None:
        self.original_width = size
        self.width = size
        self.pos = pos
        self.alpha = 0
        self.color = color
        self.delta_speed = 1
        self.delta_grow = 0.7

    def draw(self, screen):
        if self.alpha <= 0:
            return

        self.alpha -= self.delta_speed
        self.width += self.delta_grow

        circle_img = pygame.Surface((self.width * 2, self.width * 2))

        pygame.draw.circle(
            circle_img,
            self.color,
            (self.width, self.width),
            self.width,
        )
        circle_img.set_colorkey(0)
        circle_img.set_alpha(self.alpha)
        self.alpha -= self.delta_speed * 6

        screen.blit(
            circle_img,
            [self.pos[0] - self.width, self.pos[1] - self.width],
        )

        if self.alpha <= 0:
            self.width = self.original_width


class Link:
    def __init__(self, x, y, story, color=BLUE, image=None):
        self.pos = np.array([x, y])
        self.size = 10
        self.mass = 1
        self.velocity = np.array([1.0, 5.0])
        self.story = story
        self.color = color
        self.image = image
        self.link_animation = LinkAnimation(self.pos, self.color)

    def draw(self, screen):

        if self.link_animation.alpha > 0:
            self.link_animation.pos = self.pos
            self.link_animation.draw(screen)
        pygame.draw.circle(screen, self.color, self.pos, self.size)
        pygame.draw.circle(screen, BLACK, self.pos, self.size, 3)

        if self.image:
            img_size = self.image.get_size()
            screen.blit(
                self.image,
                [self.pos[0] - img_size[0] / 2, self.pos[1] - img_size[1] / 2],
            )


class Spring:
    def __init__(self, pos, id, color=BLUE, image_name=None, name="Node"):
        self.id = id
        self.links = []
        self.rest_length = 1
        self.spring_constant = 0.0025
        self.damping = 0.95
        self.gravity = np.array([0.0, 0.1])
        self.name = name

        self.cell_size = 50

        self.debug_line = False
        self.debug_xy = False
        self.debug_params = False
        self.debug_collision = False 

        image = pygame.image.load(image_name) if image_name else None
        if image:
            image = pygame.transform.scale(image, (100, 100))
        self.head = Link(pos[0], pos[1], None, color, image)

    def _get_cell(self, pos):
        """Convert a world position into integer cell coordinates."""
        return (int(pos[0] // self.cell_size),
                int(pos[1] // self.cell_size))

    def build_grid(self):
        """ Build a spatial grid for the current links."""
        grid = defaultdict(list)
        for p in self.links:
            cell = self._get_cell(p.pos)
            grid[cell].append(p)
        return grid

    def add_link(self, link):
        self.links.append(link)

    def update_links(self, springs, next_timestamp):
        """update link status based on deletion, movement to another spring or a new event happened

        Args:
            springs (_type_): _description_
            next_timestamp (_type_): _description_
        """
        for link in self.links:
            # if link time is older than current remove link from spring
            df_next = link.story[link.story["event_timestamp"] >= next_timestamp]
            if df_next.shape[0] == 0:
                link.color = (255, 255, 255)
                self.links.remove(link)
            else:
                # check if link moved
                df_next_spring = df_next[
                    (df_next["content_group"] != self.name)
                    & (df_next["event_timestamp"] == next_timestamp)
                ]
                if df_next_spring.shape[0] > 0:
                    springs[df_next_spring["content_group"].values[0]].add_link(link)
                    self.links.remove(link)
                else:
                    # check if event happened
                    df_next_spring = df_next[
                        (df_next["content_group"] == self.name)
                        & (df_next["event_timestamp"] == next_timestamp)
                    ]
                    if df_next_spring.shape[0] > 0:
                        link.link_animation.alpha = 255

    def move_links(self):
        
        for link in self.links:
            dist = link.pos - self.head.pos
            dist_direction = dist / (np.linalg.norm(dist) + 1)

            # hooke's law
            x = np.linalg.norm(dist) - self.rest_length
            spring_force = -1 * self.spring_constant * x * dist_direction
            # damping_force = self.damping * (link.velocity - self.head.velocity)
            damping_force = self.damping
            # F = ma
            link.velocity += spring_force

            # Gravity from the head
            link.velocity += dist_direction * 0.1
            # link.velocity += self.gravity

         # Build spatial grid
        grid = self.build_grid()

        # Neighbor offsets (this cell + 8 surrounding)
        neighbors = [
            (0, 0), (1, 0), (-1, 0),
            (0, 1), (0, -1),
            (1, 1), (1, -1), (-1, 1), (-1, -1)
        ]

        for link in self.links:
            cx, cy = self._get_cell(link.pos)
            for dx, dy in neighbors:
                cell = (cx + dx, cy + dy)
                for other_link in grid.get(cell, []):
                    if other_link is link:
                        continue
                    dist_collision = link.pos - other_link.pos
                    dist_collision_norm = np.linalg.norm(dist_collision)
                    if dist_collision_norm < link.size + other_link.size + 20:
                        dist_collision_direction = dist_collision / (
                            dist_collision_norm + 1
                        )
                        link.velocity += dist_collision_direction * 0.1
            link.velocity *= damping_force
            # Debug mode to only afect the y axis
            if self.debug_xy:
                link.pos = np.array([link.pos[0], link.pos[1] + link.velocity[1]])
            else:
                link.pos += link.velocity

    def draw(self, screen):
        if self.debug_line:
            # draw the grid
            for cell in range(0, WIDTH, self.cell_size):
                pygame.draw.line(screen, WHITE, (cell, 0), (cell, HEIGHT), 1)
            for cell in range(0, HEIGHT, self.cell_size):
                pygame.draw.line(screen, WHITE, (0, cell), (WIDTH, cell), 1)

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
        if self.timeseries and self.time_running:
            self.clock_time = self.timeseries.pop(0)
            return self.clock_time
        return None 

    def draw(self, screen):
        text = self.font.render(f"{self.clock_time}", True, WHITE)
        if not self.time_running:
            text = self.font.render("Time stoped", True, BLUE)
        screen.blit(text, self.pos)

class DataHandler:
    def __init__(self, path, chunk_size=1500):
        self.chunk = chunk_size 
        self.iter_df = pd.read_csv(path, chunksize=self.chunk)

    def load_chunck(self):
        df = next(self.iter_df)
        if df is not None:
            df["event_timestamp"] = pd.to_datetime(df["event_timestamp"],  format='ISO8601')
            df["event_timestamp"] = df["event_timestamp"].dt.strftime("%H:%M:%S")
        
        return df

