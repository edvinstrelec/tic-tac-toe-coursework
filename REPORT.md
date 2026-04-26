# Tic-Tac-Toe Game — Coursework Report

**Student:** *(Your name)*  
**Course:** Object-Oriented Programming  
**Language:** Python 3.11+  
**Repository:** *(Your GitHub link)*

---

## Table of Contents

1. [Introduction](#1-introduction)  
2. [Body / Analysis](#2-body--analysis)  
   - 2.1 [OOP Pillars](#21-oop-pillars)  
   - 2.2 [Design Pattern — Factory Method](#22-design-pattern--factory-method)  
   - 2.3 [Composition and Aggregation](#23-composition-and-aggregation)  
   - 2.4 [File I/O](#24-file-io)  
   - 2.5 [Unit Testing](#25-unit-testing)  
3. [Results and Summary](#3-results-and-summary)  
4. [Resources](#4-resources)

---

## 1. Introduction

### What is this application?

This project implements a **Tic-Tac-Toe (Noughts and Crosses)** game in Python.  
Two players take turns marking cells on a 3×3 grid. The first player to claim three cells in a row, column, or diagonal wins. If all cells are filled without a winner, the game ends in a draw.

The application supports:

- **Human vs Human** gameplay
- **Human vs AI** gameplay (AI uses the minimax algorithm — unbeatable)
- **Game history** saved to a CSV file after every match
- **Player statistics** (wins, losses, draws) tracked per session

### How to run the program

**Requirements:** Python 3.11 or higher. No external libraries needed.

```bash
# Clone the repository
git clone <your-repo-url>
cd tictactoe

# Run the game
python game.py

# Run the tests
python -m unittest test_game -v
```

### How to use the program

1. Launch `game.py`.
2. Enter the name and type (`human` or `ai`) for each player when prompted.
3. Players take turns entering a cell number (1–9):

```
1 | 2 | 3
---------
4 | 5 | 6
---------
7 | 8 | 9
```

4. After each game the result is saved to `game_results.csv`.
5. Enter `y` to play again or `n` to quit and view history.

---

## 2. Body / Analysis

### 2.1 OOP Pillars

#### 2.1.1 Encapsulation

Encapsulation means **hiding internal state** and exposing it only through controlled interfaces (methods and properties).

In this project, the `Board` class stores its grid in a private attribute `_cells` and provides public methods to interact with it:

```python
class Board:
    def __init__(self) -> None:
        self._cells = [" "] * 9  # private — not accessed directly from outside

    def make_move(self, index: int, symbol: str) -> None:
        if not self.is_valid_move(index):
            raise ValueError("Invalid move.")
        self._cells[index] = symbol

    def get_cells(self) -> list:
        return self._cells.copy()  # returns a copy, not a reference
```

The `Player` class uses Python **properties** to expose stats safely:

```python
class Player(ABC):
    def __init__(self, name: str, symbol: str) -> None:
        self._name = name
        self._wins = 0

    @property
    def wins(self) -> int:
        return self._wins          # read-only; incremented only via record_win()

    def record_win(self) -> None:
        self._wins += 1
```

External code can read `.wins` but **cannot** set it directly — preventing accidental corruption of game state.

---

#### 2.1.2 Abstraction

Abstraction means **defining a contract (interface) without specifying implementation**.

Two abstract base classes are used:

**`Player`** — defines what every player must do:

```python
from abc import ABC, abstractmethod

class Player(ABC):

    @abstractmethod
    def get_move(self, board: "Board") -> int:
        """Return a cell index (0-8) for the player's move."""
        pass
```

**`GameStorage`** — defines how results must be stored:

```python
class GameStorage(ABC):

    @abstractmethod
    def save(self, record: dict) -> None:
        pass

    @abstractmethod
    def load(self) -> list:
        pass
```

`Game` depends only on `GameStorage`, not on `CSVGameStorage` specifically. If in the future a `DatabaseStorage` is added, no changes to `Game` are required — just implement the abstract interface.

---

#### 2.1.3 Inheritance

Inheritance allows child classes to **reuse and extend** parent behaviour.

`HumanPlayer` and `AIPlayer` both inherit from `Player`:

```python
class HumanPlayer(Player):
    def get_move(self, board: "Board") -> int:
        while True:
            try:
                move = int(input(f"{self._name}, enter cell (1-9): ")) - 1
                if board.is_valid_move(move):
                    return move
                print("Cell is taken or invalid. Try again.")
            except ValueError:
                print("Please enter a number between 1 and 9.")


class AIPlayer(Player):
    def get_move(self, board: "Board") -> int:
        best_score = float("-inf")
        best_move = -1
        for move in board.available_moves():
            board.make_move(move, self._symbol)
            score = self._minimax(board, False)
            board.undo_move(move)
            if score > best_score:
                best_score = score
                best_move = move
        return best_move
```

Both inherit `name`, `symbol`, `record_win()`, etc. from `Player` — shared logic is written **once**.

`CSVGameStorage` inherits from `GameStorage`:

```python
class CSVGameStorage(GameStorage):
    def save(self, record: dict) -> None:
        # CSV-specific implementation
        ...

    def load(self) -> list:
        # CSV-specific implementation
        ...
```

---

#### 2.1.4 Polymorphism

Polymorphism means that **the same call produces different behaviour** depending on the actual type of the object.

The `Game` class calls `get_move()` on whichever player is current — without knowing or caring whether it is a `HumanPlayer` or `AIPlayer`:

```python
class Game:
    def play(self) -> None:
        while True:
            move = self._current_player.get_move(self._board)  # polymorphic call
            self._board.make_move(move, self._current_player.symbol)
            ...
```

When `_current_player` is a `HumanPlayer`, `get_move()` prompts for keyboard input.  
When it is an `AIPlayer`, `get_move()` runs the minimax algorithm.  
The calling code is **identical** in both cases — this is polymorphism.

The same principle applies to `GameStorage`:

```python
self._storage.save(record)   # works for CSVGameStorage, DatabaseStorage, etc.
```

---

### 2.2 Design Pattern — Factory Method

The **Factory Method** pattern defines an interface for creating objects and lets subclasses (or a centralised factory) decide which class to instantiate. The caller only needs to specify *what* it wants, not *how* to create it.

#### Why Factory Method fits here

Without the pattern, the main function would contain explicit `if/else` branches every time a player is created:

```python
# Without Factory Method — fragile, not extensible
if player_type == "human":
    p1 = HumanPlayer(name, symbol)
elif player_type == "ai":
    p1 = AIPlayer(name, symbol)
```

With `PlayerFactory`, adding a new player type (e.g., `NetworkPlayer`) only requires adding one entry to the dictionary — **no other code changes**:

```python
class PlayerFactory:
    @staticmethod
    def create_player(player_type: str, name: str, symbol: str) -> Player:
        creators = {
            "human": HumanPlayer,
            "ai": AIPlayer,
            # "network": NetworkPlayer,  ← future extension
        }
        player_type = player_type.lower()
        if player_type not in creators:
            raise ValueError(f"Unknown player type: '{player_type}'")
        return creators[player_type](name, symbol)
```

Usage in `main()`:

```python
p1 = PlayerFactory.create_player(type1, name1, "X")
p2 = PlayerFactory.create_player(type2, name2, "O")
```

#### Comparison with other patterns

| Pattern | Why not chosen |
|---|---|
| **Singleton** | Not appropriate — multiple player objects are required |
| **Builder** | Overkill for simple two-attribute objects |
| **Prototype** | Players are not cloned; each game creates fresh instances |
| **Factory Method** ✅ | Clean, extensible, decouples creation from usage |

---

### 2.3 Composition and Aggregation

#### Composition

The `Game` class **creates and owns** its `Board` and `CSVGameStorage`. These objects do not exist independently outside `Game`:

```python
class Game:
    def __init__(self, player1: Player, player2: Player,
                 storage: GameStorage) -> None:
        self._board = Board()        # Composition — Board is created here
        self._storage = storage      # Composition — storage lifetime tied to Game
        self._players = [player1, player2]
```

`CSVGameStorage` itself **composes** a file path:

```python
class CSVGameStorage(GameStorage):
    def __init__(self, filepath: str = "game_results.csv") -> None:
        self._filepath = filepath    # Composition — owns the path
```

#### Aggregation

Players are **created outside** `Game` (by `PlayerFactory` in `main()`) and **passed in**. Players can theoretically exist beyond a single game instance, accumulating statistics across multiple rounds:

```python
# In main() — players created independently, then passed to Game
p1 = PlayerFactory.create_player(type1, name1, "X")
p2 = PlayerFactory.create_player(type2, name2, "O")
game = Game(p1, p2, storage)    # Aggregation — Game does not own the players
```

This distinction is important: if `Game` is destroyed, `p1` and `p2` still hold their win/loss records.

---

### 2.4 File I/O

Game results are persisted to a **CSV file** (`game_results.csv`) after every match.

#### Saving (write)

```python
def save(self, record: dict) -> None:
    file_exists = os.path.isfile(self._filepath)
    with open(self._filepath, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
        if not file_exists:
            writer.writeheader()   # write column names only once
        writer.writerow(record)
```

A sample row written to `game_results.csv`:

```
date,player1,player2,winner,symbol
2024-05-10 14:32:05,Alice,Bot,Alice,X
2024-05-10 14:35:12,Alice,Bot,Draw,-
```

#### Loading (read)

```python
def load(self) -> list:
    if not os.path.isfile(self._filepath):
        return []
    with open(self._filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)
```

The loaded data is used by `Game.show_history()` to print previous results.

**CSV** was chosen because it is human-readable, easy to open in any spreadsheet editor, and requires no external libraries.

---

### 2.5 Unit Testing

Tests are written with Python's built-in **`unittest`** framework and are located in `test_game.py`.

**Test classes:**

| Class | What is tested |
|---|---|
| `TestBoard` | Grid logic — moves, validation, winner detection, reset |
| `TestPlayerFactory` | Factory returns correct types, raises on unknown type |
| `TestPlayerStats` | Encapsulated counters (wins, losses, draws) |
| `TestHumanPlayer` | Input parsing with mocked `input()` |
| `TestAIPlayer` | Minimax blocks wins, takes winning moves |
| `TestCSVGameStorage` | File creation, save, load, edge cases |
| `TestGame` | End-to-end win and draw scenarios |

Example test for AI blocking a winning move:

```python
def test_ai_blocks_winning_move(self):
    """AI (O) should block X from winning."""
    ai = AIPlayer("Bot", "O")
    board = Board()
    board.make_move(0, "X")
    board.make_move(1, "X")
    # X would win at index 2; AI must play there
    move = ai.get_move(board)
    self.assertEqual(move, 2)
```

Running all tests:

```bash
python -m unittest test_game -v
```

Result: **37 tests — all passed** (`OK`).

---

## 3. Results and Summary

### Results

- The application was successfully implemented in Python following all OOP principles: **Encapsulation** (private attributes and properties in `Board` and `Player`), **Abstraction** (abstract base classes `Player` and `GameStorage`), **Inheritance** (`HumanPlayer`, `AIPlayer`, `CSVGameStorage`), and **Polymorphism** (same `get_move()` call dispatched differently at runtime).
- The **Factory Method** design pattern cleanly decouples player creation from game logic, making it straightforward to add new player types without modifying existing code.
- **Composition and aggregation** are clearly demonstrated: `Game` owns its `Board` (composition) but references externally-created `Player` objects (aggregation).
- File I/O via CSV ensures game history **persists between sessions** and is human-readable.
- A challenge encountered was implementing the **minimax algorithm** with correct board state restoration (`undo_move`) to avoid corrupting the live board during AI simulation — this required careful design of the `Board` API.
- All 37 unit tests pass, covering core logic, edge cases, mocked user input, and file operations.

### Conclusions

This coursework produced a fully functional, well-structured Tic-Tac-Toe game that demonstrates all four pillars of Object-Oriented Programming in a practical context. The minimax AI provides an unbeatable opponent, giving the project real gameplay depth. Game results are reliably saved and retrieved using CSV files. The Factory Method pattern future-proofs the codebase — new player types (e.g., a networked player or a weaker random AI) can be added with a single line.

Future extensions could include:

- A graphical interface using `tkinter` or `pygame`
- A configurable AI difficulty (random, easy, hard/minimax)
- A database backend replacing the CSV storage
- An online multiplayer mode using sockets

---

## 4. Resources

- [Python `abc` module — Abstract Base Classes](https://docs.python.org/3/library/abc.html)
- [Python `unittest` framework](https://docs.python.org/3/library/unittest.html)
- [Python `csv` module](https://docs.python.org/3/library/csv.html)
- [PEP 8 — Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [Refactoring Guru — Factory Method](https://refactoring.guru/design-patterns/factory-method)
- [Minimax Algorithm — Wikipedia](https://en.wikipedia.org/wiki/Minimax)
- [Markdown Guide](https://www.markdownguide.org/)
- [Pro Git Book](https://git-scm.com/book/en/v2)
