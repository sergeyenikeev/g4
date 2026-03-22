# Snake Game

A minimal classic Snake game built with Python's standard library and `tkinter`.

## Run

From `D:\p\g4`:

```bash
python main.py
```

## Controls

- Arrow keys or `W`, `A`, `S`, `D`: move
- `Space`: pause/resume
- `R`: restart

## Tests

```bash
python -m unittest discover -s tests
```

## Manual Verification Checklist

- Launch the game and confirm the grid, snake, and food appear.
- Verify arrow keys and WASD both move the snake.
- Verify `Space` pauses and resumes movement.
- Verify `R` restarts the game during play and after game-over.
- Verify score increases after eating food and the snake grows.
- Verify hitting a wall or the snake's own body ends the game.
