import unittest

from snake_game.logic import (
    DOWN,
    LEFT,
    RIGHT,
    GameConfig,
    advance,
    create_initial_state,
    queue_direction,
    spawn_food,
)


class FixedChoice:
    def __init__(self, index: int = 0) -> None:
        self.index = index

    def choice(self, seq):
        return seq[self.index]


class SnakeLogicTests(unittest.TestCase):
    def test_initial_state_faces_right(self) -> None:
        state = create_initial_state(GameConfig(width=10, height=10), FixedChoice())
        self.assertEqual(state.direction, RIGHT)
        self.assertEqual(state.pending_direction, RIGHT)
        self.assertEqual(len(state.snake), 3)

    def test_advance_moves_head_and_trims_tail(self) -> None:
        state = create_initial_state(GameConfig(width=10, height=10), FixedChoice())
        original_tail = state.snake[-1]

        advance(state, FixedChoice())

        self.assertEqual(state.snake[0], (6, 5))
        self.assertEqual(len(state.snake), 3)
        self.assertNotIn(original_tail, state.snake)

    def test_eating_food_increases_score_and_grows(self) -> None:
        state = create_initial_state(GameConfig(width=10, height=10), FixedChoice())
        state.food = (6, 5)

        advance(state, FixedChoice(0))

        self.assertEqual(state.score, 1)
        self.assertEqual(len(state.snake), 4)
        self.assertTrue(state.just_ate)
        self.assertNotIn(state.food, state.snake)

    def test_opposite_direction_is_ignored(self) -> None:
        state = create_initial_state(GameConfig(width=10, height=10), FixedChoice())

        queue_direction(state, LEFT)
        advance(state, FixedChoice())

        self.assertEqual(state.direction, RIGHT)
        self.assertEqual(state.snake[0], (6, 5))

    def test_wall_collision_ends_game(self) -> None:
        state = create_initial_state(GameConfig(width=6, height=6), FixedChoice())
        state.snake = [(5, 2), (4, 2), (3, 2)]
        state.direction = RIGHT
        state.pending_direction = RIGHT

        advance(state, FixedChoice())

        self.assertFalse(state.is_alive)

    def test_self_collision_ends_game(self) -> None:
        config = GameConfig(width=8, height=8)
        state = create_initial_state(config, FixedChoice())
        state.snake = [(4, 3), (4, 4), (3, 4), (3, 3), (3, 2), (4, 2)]
        state.direction = DOWN
        state.pending_direction = DOWN
        state.food = (0, 0)

        advance(state, FixedChoice())

        self.assertFalse(state.is_alive)

    def test_spawn_food_avoids_snake_cells(self) -> None:
        config = GameConfig(width=4, height=4)
        snake = [(0, 0), (1, 0), (2, 0)]

        food = spawn_food(config, snake, FixedChoice(0))

        self.assertEqual(food, (3, 0))

    def test_restart_can_recreate_initial_state(self) -> None:
        config = GameConfig(width=10, height=10)
        state = create_initial_state(config, FixedChoice())
        state.food = (6, 5)
        advance(state, FixedChoice())

        restarted = create_initial_state(config, FixedChoice())

        self.assertEqual(restarted.score, 0)
        self.assertTrue(restarted.is_alive)
        self.assertEqual(len(restarted.snake), 3)

    def test_pause_prevents_advancing(self) -> None:
        state = create_initial_state(GameConfig(width=10, height=10), FixedChoice())
        state.is_paused = True
        before = list(state.snake)

        advance(state, FixedChoice())

        self.assertEqual(state.snake, before)


if __name__ == "__main__":
    unittest.main()

