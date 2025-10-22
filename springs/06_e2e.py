import pygame
from pathlib import Path
import pandas as pd
from pathlib import Path
import random

from assets_uniform_grid import Spring, Link
from assets import ClockDisplay
from constants import (
    WIDTH,
    HEIGHT,
    WHITE,
    BLACK,
    RED,
    GREEN,
    BLUE,
    YELLOW,
)

# Read files
base_dir = Path(__file__).parent.absolute()

CONTENT_POS = [
    (WIDTH / 2, HEIGHT / 2),        # center 
    (WIDTH / 4, HEIGHT / 5),        # top-left 
    (WIDTH / 4, HEIGHT / 1.5),      # bottom-left 
    (WIDTH / 1.5, HEIGHT / 5),      # top-right   
]

CONTENT_GROUP_NAMES = [
    "index",
    "basket",
    "checkout",
    "topseller",
]

CONTENT_GROUP_COLORS = [
    RED,
    GREEN,
    BLUE,
    YELLOW,
]
# Initialize Pygame
pygame.init()


screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spring Simulation")

# timer event
time_delay = 1000
timer_event = pygame.USEREVENT + 1
pygame.time.set_timer(timer_event, time_delay)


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
    # Loading screen

    screen.fill(BLACK)
    TIMER_RUNNING = False

    # Draw press start
    font = pygame.font.Font(None, 36)
    text = font.render("Loading...", True, WHITE)
    screen.blit(text, (WIDTH / 2 - 100, HEIGHT / 2))

    pygame.display.flip()

    # Spring properties
    max_num_links = 150

    print("Loading data...")
    # df = pd.read_csv(base_dir / "all_data.csv")
    # df = pd.read_csv(base_dir / "sample_data.csv")
    df = pd.read_json(base_dir / "filtered_users.json", lines=True)
    print("Transforming...")
    df["event_timestamp"] = pd.to_datetime(df["event_timestamp"])
    df["event_timestamp"] = df["event_timestamp"].dt.strftime("%H:%M:%S")

    # get a list of timestamps
    timestamps = df["event_timestamp"].unique().tolist()
    clock_display = ClockDisplay((WIDTH - 200, 50), timestamps)

    springs = {}
    for pos, name, color in zip(CONTENT_POS, CONTENT_GROUP_NAMES, CONTENT_GROUP_COLORS):
        springs[name] = Spring(pos, id=0, color=color, name=name)

    # Init the first links
    links = []

    # get all links in time zero.
    df_zero = df[df["event_timestamp"] == timestamps[0]]
    for _, row in df_zero.iterrows():
        zero_link = Link(
            springs[row["content_group"]].head.pos[0],
            springs[row["content_group"]].head.pos[1],
            story=df[df["user_pseudo_id"] == row["user_pseudo_id"]],
            color=springs[row["content_group"]].head.color,
        )
        springs[row["content_group"]].add_link(zero_link)
        # remove user from df
        df = df[df["user_pseudo_id"] != row["user_pseudo_id"]]

    # Main game loop
    print("Running")
    running = True
    while running:
        screen.fill(BLACK)

        # Handle events
        for event in pygame.event.get():
            if event.type == timer_event and clock_display.time_running:
                next_timestamp = clock_display.next_time()
                # update current links
                for spring in springs.values():
                    spring.update_links(springs, next_timestamp)

                # get all links in new timstamp.
                df_next_links = df[df["event_timestamp"] == next_timestamp]
                for i, row in df_next_links.iterrows():
                    zero_link = Link(
                        springs[row["content_group"]].head.pos[0]
                        + random.randint(-20, 20),
                        springs[row["content_group"]].head.pos[1]
                        + random.randint(-20, 20),
                        story=df[df["user_pseudo_id"] == row["user_pseudo_id"]],
                        color=springs[row["content_group"]].head.color,
                    )
                    springs[row["content_group"]].add_link(zero_link)
                    # remove user from df
                    df = df[df["user_pseudo_id"] != row["user_pseudo_id"]]
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    end_game()
                if event.key == pygame.K_SPACE:
                    clock_display.time_running = not clock_display.time_running

        for sp in springs.values():
            # Move the spring
            sp.move_links()

            # Draw the spring (lines and circles)
            sp.draw(screen)

        # Draw the clock
        clock_display.draw(screen)

        # Update the display
        pygame.display.flip()

        # Cap the frame rate
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":

    root_dir = Path(__file__).parent.absolute()
    intro()
    game_loop()
