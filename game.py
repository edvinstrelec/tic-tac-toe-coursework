"""
Tic-Tac-Toe Game
Implements OOP principles: Encapsulation, Inheritance, Polymorphism, Abstraction
Design Pattern: Factory Method
"""

import csv
import os
from abc import ABC, abstractmethod
from datetime import datetime


# ─────────────────────────────────────────────
#  ABSTRACTION — Abstract base classes
# ─────────────────────────────────────────────

class Player(ABC):
    """Abstract base class for all player types."""

    def __init__(self, name: str, symbol: str) -> None:
        self._name = name        # Encapsulation: protected attributes
        self._symbol = symbol
        self._wins = 0
        self._losses = 0
        self._draws = 0

    # ── Encapsulation: properties expose private state safely ──
    @property
    def name(self) -> str:
        return self._name

    @property
    def symbol(self) -> str:
        return self._symbol

    @property
    def wins(self) -> int:
        return self._wins

    @property
    def losses(self) -> int:
        return self._losses

    @property
    def draws(self) -> int:
        return self._draws

    def record_win(self) -> None:
        self._wins += 1

    def record_loss(self) -> None:
        self._losses += 1

    def record_draw(self) -> None:
        self._draws += 1

    @abstractmethod
    def get_move(self, board: "Board") -> int:
        """Return a cell index (0-8) for the player's move."""
        pass

    def __str__(self) -> str:
        return f"{self._name} ({self._symbol})"


class GameStorage(ABC):
    """Abstract base class for game result storage."""

    @abstractmethod
    def save(self, record: dict) -> None:
        pass

    @abstractmethod
    def load(self) -> list:
        pass


# ─────────────────────────────────────────────
#  INHERITANCE — Concrete player classes
# ─────────────────────────────────────────────

class HumanPlayer(Player):
    """Human player that reads input from stdin."""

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
    """Simple AI player using minimax algorithm."""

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
        print(f"{self._name} (AI) plays at cell {best_move + 1}.")
        return best_move

    def _minimax(self, board: "Board", is_maximising: bool) -> int:
        opponent = "O" if self._symbol == "X" else "X"
        winner = board.check_winner()
        if winner == self._symbol:
            return 1
        if winner == opponent:
            return -1
        if board.is_full():
            return 0

        scores = []
        for move in board.available_moves():
            sym = self._symbol if is_maximising else opponent
            board.make_move(move, sym)
            scores.append(self._minimax(board, not is_maximising))
            board.undo_move(move)

        return max(scores) if is_maximising else min(scores)


# ─────────────────────────────────────────────
#  DESIGN PATTERN — Factory Method
# ─────────────────────────────────────────────

class PlayerFactory:
    """
    Factory Method Pattern:
    Creates player objects without exposing instantiation logic to the caller.
    The caller requests a player type; the factory decides which class to use.
    """

    @staticmethod
    def create_player(player_type: str, name: str, symbol: str) -> Player:
        """
        Factory method that returns the correct Player subclass.

        Args:
            player_type: 'human' or 'ai'
            name:        Display name
            symbol:      'X' or 'O'

        Returns:
            Concrete Player instance
        """
        creators = {
            "human": HumanPlayer,
            "ai": AIPlayer,
        }
        player_type = player_type.lower()
        if player_type not in creators:
            raise ValueError(f"Unknown player type: '{player_type}'")
        return creators[player_type](name, symbol)


# ─────────────────────────────────────────────
#  ENCAPSULATION — Board class
# ─────────────────────────────────────────────

class Board:
    """
    Encapsulates the 3x3 game grid.
    Internal state (_cells) is only modified through public methods.
    """

    WINNING_COMBOS = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
        (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
        (0, 4, 8), (2, 4, 6),             # diagonals
    ]

    def __init__(self) -> None:
        self._cells = [" "] * 9  # Private: board state

    def reset(self) -> None:
        self._cells = [" "] * 9

    def is_valid_move(self, index: int) -> bool:
        return 0 <= index <= 8 and self._cells[index] == " "

    def make_move(self, index: int, symbol: str) -> None:
        if not self.is_valid_move(index):
            raise ValueError("Invalid move.")
        self._cells[index] = symbol

    def undo_move(self, index: int) -> None:
        self._cells[index] = " "

    def available_moves(self) -> list:
        return [i for i, c in enumerate(self._cells) if c == " "]

    def is_full(self) -> bool:
        return " " not in self._cells

    def check_winner(self) -> str | None:
        for a, b, c in self.WINNING_COMBOS:
            if self._cells[a] == self._cells[b] == self._cells[c] != " ":
                return self._cells[a]
        return None

    def display(self) -> None:
        print("\n")
        for row in range(3):
            cells = self._cells[row * 3: row * 3 + 3]
            print(" | ".join(cells))
            if row < 2:
                print("---------")
        print("\n")

    def get_cells(self) -> list:
        """Return a copy of the board state (read-only access)."""
        return self._cells.copy()


# ─────────────────────────────────────────────
#  INHERITANCE — Storage implementations
# ─────────────────────────────────────────────

class CSVGameStorage(GameStorage):
    """
    Concrete storage using CSV files.
    Inherits from GameStorage and implements both abstract methods.
    """

    FILENAME = "game_results.csv"
    FIELDNAMES = ["date", "player1", "player2", "winner", "symbol"]

    # Composition: CSVGameStorage *has-a* file path
    def __init__(self, filepath: str = FILENAME) -> None:
        self._filepath = filepath

    def save(self, record: dict) -> None:
        file_exists = os.path.isfile(self._filepath)
        with open(self._filepath, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            if not file_exists:
                writer.writeheader()
            writer.writerow(record)

    def load(self) -> list:
        if not os.path.isfile(self._filepath):
            return []
        with open(self._filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)


# ─────────────────────────────────────────────
#  COMPOSITION — Game class uses Board + Players + Storage
# ─────────────────────────────────────────────

class Game:
    """
    Orchestrates a Tic-Tac-Toe match.

    Demonstrates COMPOSITION:
      - Game *has-a* Board
      - Game *has-a* GameStorage
      - Game *has* two Player objects

    Demonstrates AGGREGATION:
      - Players exist independently of Game and are passed in.
    """

    def __init__(self, player1: Player, player2: Player,
                 storage: GameStorage) -> None:
        self._board = Board()               # Composition
        self._storage = storage             # Composition
        self._players = [player1, player2]  # Aggregation
        self._current_index = 0

    @property
    def _current_player(self) -> Player:
        return self._players[self._current_index]

    def _switch_player(self) -> None:
        self._current_index = 1 - self._current_index

    def play(self) -> None:
        """Run a single game round."""
        self._board.reset()
        self._current_index = 0
        print("\n=== Tic-Tac-Toe ===")
        print("Cells are numbered 1-9 left-to-right, top-to-bottom.\n")

        while True:
            self._board.display()
            move = self._current_player.get_move(self._board)
            self._board.make_move(move, self._current_player.symbol)

            winner_sym = self._board.check_winner()
            if winner_sym:
                self._board.display()
                winner = self._current_player
                loser = self._players[1 - self._current_index]
                print(f"🎉 {winner.name} wins!\n")
                winner.record_win()
                loser.record_loss()
                self._save_result(winner.name, winner.symbol)
                return

            if self._board.is_full():
                self._board.display()
                print("It's a draw!\n")
                for p in self._players:
                    p.record_draw()
                self._save_result("Draw", "-")
                return

            self._switch_player()

    def _save_result(self, winner_name: str, winner_symbol: str) -> None:
        record = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "player1": self._players[0].name,
            "player2": self._players[1].name,
            "winner": winner_name,
            "symbol": winner_symbol,
        }
        self._storage.save(record)

    def show_history(self) -> None:
        records = self._storage.load()
        if not records:
            print("No game history yet.")
            return
        print("\n=== Game History ===")
        for r in records:
            print(f"[{r['date']}] {r['player1']} vs {r['player2']} → Winner: {r['winner']}")

    def show_stats(self) -> None:
        print("\n=== Player Stats ===")
        for p in self._players:
            print(f"{p.name}: {p.wins}W / {p.losses}L / {p.draws}D")


# ─────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────

def main() -> None:
    print("=== Welcome to Tic-Tac-Toe ===\n")

    # Player 1
    name1 = input("Enter Player 1 name: ").strip() or "Player 1"
    type1 = input("Player 1 type — human / ai: ").strip().lower() or "human"

    # Player 2
    name2 = input("Enter Player 2 name: ").strip() or "Player 2"
    type2 = input("Player 2 type — human / ai: ").strip().lower() or "human"

    # Factory creates players (Factory Method Pattern)
    p1 = PlayerFactory.create_player(type1, name1, "X")
    p2 = PlayerFactory.create_player(type2, name2, "O")

    storage = CSVGameStorage()
    game = Game(p1, p2, storage)

    while True:
        game.play()
        game.show_stats()

        again = input("Play again? (y/n): ").strip().lower()
        if again != "y":
            game.show_history()
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
