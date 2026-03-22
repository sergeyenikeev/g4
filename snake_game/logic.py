from __future__ import annotations

from dataclasses import dataclass, field
from random import Random
from typing import Iterable, Optional, Protocol

Position = tuple[int, int]
Direction = tuple[int, int]

UP: Direction = (0, -1)
DOWN: Direction = (0, 1)
LEFT: Direction = (-1, 0)
RIGHT: Direction = (1, 0)


class SupportsChoice(Protocol):
    def choice(self, seq: list[Position]) -> Position:
        ...


@dataclass(frozen=True)
class GameConfig:
    width: int = 20
    height: int = 20
    initial_length: int = 3


@dataclass
class GameState:
    config: GameConfig
    snake: list[Position]
    direction: Direction
    pending_direction: Direction
    food: Position
    score: int = 0
    is_alive: bool = True
    is_paused: bool = False
    just_ate: bool = False


def create_initial_state(
    config: Optional[GameConfig] = None,
    rng: Optional[SupportsChoice] = None,
) -> GameState:
    config = config or GameConfig()
    if config.initial_length < 2:
        raise ValueError("initial_length must be at least 2")
    if config.initial_length >= config.width:
        raise ValueError("initial_length must be smaller than the grid width")

    center_x = config.width // 2
    center_y = config.height // 2
    snake = [(center_x - offset, center_y) for offset in range(config.initial_length)]
    food = spawn_food(config, snake, rng)
    return GameState(
        config=config,
        snake=snake,
        direction=RIGHT,
        pending_direction=RIGHT,
        food=food,
    )


def queue_direction(state: GameState, direction: Direction) -> None:
    if not state.is_alive:
        return
    if direction == opposite_direction(state.direction):
        return
    state.pending_direction = direction


def toggle_pause(state: GameState) -> None:
    if state.is_alive:
        state.is_paused = not state.is_paused


def advance(state: GameState, rng: Optional[SupportsChoice] = None) -> GameState:
    if not state.is_alive or state.is_paused:
        state.just_ate = False
        return state

    next_direction = state.pending_direction
    if next_direction == opposite_direction(state.direction):
        next_direction = state.direction

    head_x, head_y = state.snake[0]
    delta_x, delta_y = next_direction
    new_head = (head_x + delta_x, head_y + delta_y)

    grows = new_head == state.food
    next_body = state.snake if grows else state.snake[:-1]

    if hits_wall(new_head, state.config) or new_head in next_body:
        state.direction = next_direction
        state.pending_direction = next_direction
        state.is_alive = False
        state.just_ate = False
        return state

    state.snake = [new_head, *state.snake]
    if not grows:
        state.snake.pop()
    else:
        state.score += 1
        state.food = spawn_food(state.config, state.snake, rng)

    state.direction = next_direction
    state.pending_direction = next_direction
    state.just_ate = grows
    return state


def spawn_food(
    config: GameConfig,
    snake: Iterable[Position],
    rng: Optional[SupportsChoice] = None,
) -> Position:
    occupied = set(snake)
    available = [
        (x, y)
        for y in range(config.height)
        for x in range(config.width)
        if (x, y) not in occupied
    ]
    if not available:
        raise ValueError("cannot spawn food on a full board")
    chooser = rng or Random()
    return chooser.choice(available)


def hits_wall(position: Position, config: GameConfig) -> bool:
    x, y = position
    return x < 0 or y < 0 or x >= config.width or y >= config.height


def opposite_direction(direction: Direction) -> Direction:
    x, y = direction
    return (-x, -y)

