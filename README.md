# Tic-Tac-Toe — OOP Coursework

A Tic-Tac-Toe game implemented in Python demonstrating all four OOP pillars,
Factory Method design pattern, composition/aggregation, CSV file I/O, and unit tests.

## Features

- Human vs Human and Human vs AI modes
- Unbeatable AI using the minimax algorithm
- Game history saved to `game_results.csv`
- Per-session player statistics

## Run

```bash
python game.py
```

## Test

```bash
python -m unittest test_game -v
```

## Project Structure

```
tictactoe/
├── game.py          # Main source code
├── test_game.py     # Unit tests (37 tests)
├── REPORT.md        # Coursework report
└── README.md
```

## OOP Concepts Used

| Concept | Where |
|---|---|
| Encapsulation | `Board._cells`, `Player._wins` (properties) |
| Abstraction | `Player` ABC, `GameStorage` ABC |
| Inheritance | `HumanPlayer`, `AIPlayer`, `CSVGameStorage` |
| Polymorphism | `player.get_move()`, `storage.save()` |
| Factory Method | `PlayerFactory.create_player()` |
| Composition | `Game` owns `Board` and `GameStorage` |
| Aggregation | `Game` references externally-created `Player` objects |
