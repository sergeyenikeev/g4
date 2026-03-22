from __future__ import annotations

import tkinter as tk
from random import Random

from snake_game.logic import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    GameConfig,
    GameState,
    advance,
    create_initial_state,
    queue_direction,
    toggle_pause,
)

CELL_SIZE = 24
GRID_COLOR = "#d9d9d9"
BG_COLOR = "#f4f4f4"
SNAKE_COLOR = "#2e7d32"
FOOD_COLOR = "#c62828"
TEXT_COLOR = "#202020"
TICK_MS = 140


class SnakeApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Snake")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        self.config = GameConfig()
        self.rng = Random()
        self.state = create_initial_state(self.config, self.rng)

        self.status_var = tk.StringVar()
        self.score_var = tk.StringVar()

        self.score_label = tk.Label(
            self.root,
            textvariable=self.score_var,
            font=("TkDefaultFont", 12, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            padx=12,
            pady=10,
        )
        self.score_label.pack()

        self.canvas = tk.Canvas(
            self.root,
            width=self.config.width * CELL_SIZE,
            height=self.config.height * CELL_SIZE,
            bg="white",
            highlightthickness=0,
        )
        self.canvas.pack(padx=12, pady=(0, 12))

        self.status_label = tk.Label(
            self.root,
            textvariable=self.status_var,
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            padx=12,
            pady=(0, 12),
        )
        self.status_label.pack()

        self.root.bind("<KeyPress>", self.on_keypress)
        self.root.focus_force()

        self.draw()
        self.schedule_tick()

    def on_keypress(self, event: tk.Event) -> None:
        key = event.keysym.lower()
        directions = {
            "up": UP,
            "w": UP,
            "down": DOWN,
            "s": DOWN,
            "left": LEFT,
            "a": LEFT,
            "right": RIGHT,
            "d": RIGHT,
        }
        if key in directions:
            queue_direction(self.state, directions[key])
            return
        if key == "space":
            toggle_pause(self.state)
            self.draw()
            return
        if key == "r":
            self.restart()

    def restart(self) -> None:
        self.state = create_initial_state(self.config, self.rng)
        self.draw()

    def schedule_tick(self) -> None:
        self.tick()
        self.root.after(TICK_MS, self.schedule_tick)

    def tick(self) -> None:
        advance(self.state, self.rng)
        self.draw()

    def draw(self) -> None:
        self.canvas.delete("all")
        self.draw_grid()
        self.draw_food(self.state.food)
        self.draw_snake(self.state.snake)
        self.update_labels(self.state)

    def draw_grid(self) -> None:
        width_px = self.config.width * CELL_SIZE
        height_px = self.config.height * CELL_SIZE
        for x in range(0, width_px + 1, CELL_SIZE):
            self.canvas.create_line(x, 0, x, height_px, fill=GRID_COLOR)
        for y in range(0, height_px + 1, CELL_SIZE):
            self.canvas.create_line(0, y, width_px, y, fill=GRID_COLOR)

    def draw_snake(self, snake: list[tuple[int, int]]) -> None:
        for index, (x, y) in enumerate(snake):
            inset = 2 if index == 0 else 3
            self.canvas.create_rectangle(
                x * CELL_SIZE + inset,
                y * CELL_SIZE + inset,
                (x + 1) * CELL_SIZE - inset,
                (y + 1) * CELL_SIZE - inset,
                fill=SNAKE_COLOR,
                outline="",
            )

    def draw_food(self, food: tuple[int, int]) -> None:
        x, y = food
        inset = 4
        self.canvas.create_oval(
            x * CELL_SIZE + inset,
            y * CELL_SIZE + inset,
            (x + 1) * CELL_SIZE - inset,
            (y + 1) * CELL_SIZE - inset,
            fill=FOOD_COLOR,
            outline="",
        )

    def update_labels(self, state: GameState) -> None:
        self.score_var.set(f"Score: {state.score}")
        if not state.is_alive:
            self.status_var.set("Game over - press R to restart")
        elif state.is_paused:
            self.status_var.set("Paused - press Space to resume")
        else:
            self.status_var.set("Arrow keys or WASD to move, Space to pause, R to restart")

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    app = SnakeApp()
    app.run()


if __name__ == "__main__":
    main()

