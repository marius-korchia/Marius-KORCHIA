import curses
import random
import time

PIPE_SPACING = 28
PIPE_GAP = 6
PIPE_WIDTH = 3
GRAVITY = 1
FLAP_STRENGTH = -3
MAX_FALL_SPEED = 3
TICK_DURATION = 0.08


class GameOver(Exception):
    """Raised when the bird collides with a pipe or the ground."""


def init_window():
    screen = curses.initscr()
    curses.noecho()
    curses.cbreak()
    curses.curs_set(0)
    screen.nodelay(True)
    screen.keypad(True)
    return screen


def teardown_window(screen):
    curses.nocbreak()
    screen.keypad(False)
    curses.echo()
    curses.curs_set(1)
    curses.endwin()


def within_gap(y, gap_start):
    return gap_start <= y < gap_start + PIPE_GAP


def add_pipe(pipes, width, height):
    min_gap_y = 2
    max_gap_y = height - PIPE_GAP - 2
    gap_y = random.randint(min_gap_y, max(min_gap_y, max_gap_y))
    pipes.append({
        "x": width - PIPE_WIDTH - 1,
        "gap_y": gap_y,
        "passed": False,
    })


def draw_pipes(win, pipes, height):
    for pipe in pipes:
        for w in range(PIPE_WIDTH):
            px = pipe["x"] + w
            if px <= 0 or px >= win.getmaxyx()[1] - 1:
                continue
            for y in range(1, height - 1):
                if within_gap(y, pipe["gap_y"]):
                    continue
                try:
                    win.addch(y, px, "|")
                except curses.error:
                    pass


def update_pipes(pipes, bird_x):
    score_increment = 0
    for pipe in list(pipes):
        pipe["x"] -= 1
        if not pipe["passed"] and pipe["x"] + PIPE_WIDTH < bird_x:
            pipe["passed"] = True
            score_increment += 1
        if pipe["x"] + PIPE_WIDTH < 1:
            pipes.remove(pipe)
    return score_increment


def check_collision(bird_y, bird_x, pipes, height):
    if bird_y <= 0 or bird_y >= height - 1:
        raise GameOver
    for pipe in pipes:
        if pipe["x"] <= bird_x < pipe["x"] + PIPE_WIDTH:
            if not within_gap(bird_y, pipe["gap_y"]):
                raise GameOver


def run_game(win):
    height, width = win.getmaxyx()
    if width < 40 or height < 20:
        raise RuntimeError("Window too small for Flappy Bird clone.")

    bird_x = width // 5
    bird_y = height // 2
    velocity = 0
    pipes = []
    frame_until_pipe = PIPE_SPACING
    score = 0

    while True:
        start_time = time.time()
        win.erase()
        win.border()
        win.addstr(0, 2, f" Score: {score} ")
        win.addstr(0, width - 20, " q/Esc to quit ")

        key = win.getch()
        if key in (ord("q"), 27):
            break
        if key in (curses.KEY_UP, ord(" ")):
            velocity = FLAP_STRENGTH

        velocity = min(velocity + GRAVITY, MAX_FALL_SPEED)
        bird_y += velocity
        bird_y = max(1, min(height - 2, bird_y))

        frame_until_pipe -= 1
        if frame_until_pipe <= 0:
            add_pipe(pipes, width, height)
            frame_until_pipe = PIPE_SPACING

        score += update_pipes(pipes, bird_x)

        draw_pipes(win, pipes, height)

        try:
            check_collision(bird_y, bird_x, pipes, height)
        except GameOver:
            win.addstr(height // 2, width // 2 - 5, "GAME OVER")
            win.addstr(height // 2 + 1, width // 2 - 11, "Press any key to restart")
            win.nodelay(False)
            win.getch()
            win.nodelay(True)
            return

        try:
            win.addch(int(bird_y), bird_x, ">")
        except curses.error:
            pass

        win.refresh()
        elapsed = time.time() - start_time
        sleep_time = max(0, TICK_DURATION - elapsed)
        time.sleep(sleep_time)


def main(stdscr):
    while True:
        try:
            run_game(stdscr)
        except RuntimeError as exc:
            stdscr.nodelay(False)
            stdscr.erase()
            stdscr.addstr(0, 0, str(exc))
            stdscr.addstr(2, 0, "Press any key to exit.")
            stdscr.refresh()
            stdscr.getch()
            break
        else:
            stdscr.erase()
            stdscr.addstr(0, 0, "Play again? (y/n)")
            stdscr.refresh()
            choice = stdscr.getch()
            if choice not in (ord("y"), ord("Y")):
                break


if __name__ == "__main__":
    screen = init_window()
    try:
        main(screen)
    finally:
        teardown_window(screen)
