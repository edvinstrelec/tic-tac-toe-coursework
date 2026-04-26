"""
Unit tests for Tic-Tac-Toe game.
Covers: Board logic, Player factory, AI player, Storage, Game flow.
"""

import os
import unittest
from unittest.mock import patch, MagicMock

from game import (
    Board,
    HumanPlayer,
    AIPlayer,
    PlayerFactory,
    CSVGameStorage,
    Game,
)


class TestBoard(unittest.TestCase):
    """Tests for the Board class."""

    def setUp(self):
        self.board = Board()

    def test_initial_board_is_empty(self):
        self.assertEqual(self.board.get_cells(), [" "] * 9)

    def test_valid_move_on_empty_cell(self):
        self.assertTrue(self.board.is_valid_move(0))

    def test_invalid_move_on_taken_cell(self):
        self.board.make_move(0, "X")
        self.assertFalse(self.board.is_valid_move(0))

    def test_invalid_move_out_of_range(self):
        self.assertFalse(self.board.is_valid_move(-1))
        self.assertFalse(self.board.is_valid_move(9))

    def test_make_move_sets_symbol(self):
        self.board.make_move(4, "X")
        self.assertEqual(self.board.get_cells()[4], "X")

    def test_undo_move_clears_cell(self):
        self.board.make_move(4, "X")
        self.board.undo_move(4)
        self.assertEqual(self.board.get_cells()[4], " ")

    def test_available_moves_all_empty(self):
        self.assertEqual(self.board.available_moves(), list(range(9)))

    def test_available_moves_after_some_moves(self):
        self.board.make_move(0, "X")
        self.board.make_move(4, "O")
        available = self.board.available_moves()
        self.assertNotIn(0, available)
        self.assertNotIn(4, available)

    def test_is_full_false_when_empty(self):
        self.assertFalse(self.board.is_full())

    def test_is_full_true_when_full(self):
        symbols = ["X", "O", "X", "O", "X", "O", "O", "X", "O"]
        for i, sym in enumerate(symbols):
            self.board.make_move(i, sym)
        self.assertTrue(self.board.is_full())

    def test_check_winner_row(self):
        self.board.make_move(0, "X")
        self.board.make_move(1, "X")
        self.board.make_move(2, "X")
        self.assertEqual(self.board.check_winner(), "X")

    def test_check_winner_column(self):
        self.board.make_move(0, "O")
        self.board.make_move(3, "O")
        self.board.make_move(6, "O")
        self.assertEqual(self.board.check_winner(), "O")

    def test_check_winner_diagonal(self):
        self.board.make_move(0, "X")
        self.board.make_move(4, "X")
        self.board.make_move(8, "X")
        self.assertEqual(self.board.check_winner(), "X")

    def test_check_winner_none(self):
        self.assertIsNone(self.board.check_winner())

    def test_reset_clears_board(self):
        self.board.make_move(0, "X")
        self.board.reset()
        self.assertEqual(self.board.get_cells(), [" "] * 9)

    def test_make_move_invalid_raises(self):
        self.board.make_move(0, "X")
        with self.assertRaises(ValueError):
            self.board.make_move(0, "O")


class TestPlayerFactory(unittest.TestCase):
    """Tests for the PlayerFactory (Factory Method Pattern)."""

    def test_creates_human_player(self):
        p = PlayerFactory.create_player("human", "Alice", "X")
        self.assertIsInstance(p, HumanPlayer)
        self.assertEqual(p.name, "Alice")
        self.assertEqual(p.symbol, "X")

    def test_creates_ai_player(self):
        p = PlayerFactory.create_player("ai", "Bot", "O")
        self.assertIsInstance(p, AIPlayer)

    def test_case_insensitive(self):
        p = PlayerFactory.create_player("AI", "Bot", "O")
        self.assertIsInstance(p, AIPlayer)

    def test_invalid_type_raises(self):
        with self.assertRaises(ValueError):
            PlayerFactory.create_player("robot", "Bot", "O")


class TestPlayerStats(unittest.TestCase):
    """Tests for player stat tracking (Encapsulation)."""

    def setUp(self):
        self.p = HumanPlayer("Test", "X")

    def test_initial_stats_zero(self):
        self.assertEqual(self.p.wins, 0)
        self.assertEqual(self.p.losses, 0)
        self.assertEqual(self.p.draws, 0)

    def test_record_win(self):
        self.p.record_win()
        self.assertEqual(self.p.wins, 1)

    def test_record_loss(self):
        self.p.record_loss()
        self.assertEqual(self.p.losses, 1)

    def test_record_draw(self):
        self.p.record_draw()
        self.assertEqual(self.p.draws, 1)


class TestHumanPlayer(unittest.TestCase):
    """Tests for HumanPlayer.get_move with mocked input."""

    def setUp(self):
        self.player = HumanPlayer("Alice", "X")
        self.board = Board()

    @patch("builtins.input", return_value="5")
    def test_valid_input_returns_move(self, _):
        move = self.player.get_move(self.board)
        self.assertEqual(move, 4)  # "5" → index 4

    @patch("builtins.input", side_effect=["abc", "1"])
    def test_invalid_then_valid_input(self, _):
        move = self.player.get_move(self.board)
        self.assertEqual(move, 0)

    @patch("builtins.input", side_effect=["1", "2"])
    def test_taken_cell_reprompts(self, _):
        self.board.make_move(0, "O")  # cell 1 taken
        move = self.player.get_move(self.board)
        self.assertEqual(move, 1)


class TestAIPlayer(unittest.TestCase):
    """Tests for AIPlayer move selection."""

    def test_ai_blocks_winning_move(self):
        """AI (O) should block X from winning."""
        ai = AIPlayer("Bot", "O")
        board = Board()
        board.make_move(0, "X")
        board.make_move(1, "X")
        # X would win at index 2; AI must play 2
        move = ai.get_move(board)
        self.assertEqual(move, 2)

    def test_ai_takes_winning_move(self):
        """AI (O) should win when it can."""
        ai = AIPlayer("Bot", "O")
        board = Board()
        board.make_move(0, "O")
        board.make_move(1, "O")
        board.make_move(3, "X")
        board.make_move(4, "X")
        # O can win at index 2
        move = ai.get_move(board)
        self.assertEqual(move, 2)

    def test_ai_returns_valid_move(self):
        ai = AIPlayer("Bot", "O")
        board = Board()
        move = ai.get_move(board)
        self.assertIn(move, range(9))


class TestCSVGameStorage(unittest.TestCase):
    """Tests for CSVGameStorage (file I/O)."""

    TEST_FILE = "test_results.csv"

    def setUp(self):
        if os.path.exists(self.TEST_FILE):
            os.remove(self.TEST_FILE)
        self.storage = CSVGameStorage(self.TEST_FILE)

    def tearDown(self):
        if os.path.exists(self.TEST_FILE):
            os.remove(self.TEST_FILE)

    def _sample_record(self, winner="Alice"):
        return {
            "date": "2024-01-01 12:00:00",
            "player1": "Alice",
            "player2": "Bob",
            "winner": winner,
            "symbol": "X",
        }

    def test_save_creates_file(self):
        self.storage.save(self._sample_record())
        self.assertTrue(os.path.exists(self.TEST_FILE))

    def test_load_returns_saved_record(self):
        self.storage.save(self._sample_record())
        records = self.storage.load()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["winner"], "Alice")

    def test_multiple_saves(self):
        self.storage.save(self._sample_record("Alice"))
        self.storage.save(self._sample_record("Bob"))
        records = self.storage.load()
        self.assertEqual(len(records), 2)

    def test_load_empty_returns_empty_list(self):
        records = self.storage.load()
        self.assertEqual(records, [])

    def test_load_nonexistent_file_returns_empty(self):
        storage = CSVGameStorage("nonexistent.csv")
        self.assertEqual(storage.load(), [])


class TestGame(unittest.TestCase):
    """Integration tests for the Game class."""

    def _make_game(self, storage=None):
        p1 = HumanPlayer("Alice", "X")
        p2 = HumanPlayer("Bob", "O")
        if storage is None:
            storage = MagicMock()
            storage.load.return_value = []
        return Game(p1, p2, storage), p1, p2

    @patch("builtins.input", side_effect=[
        "1", "2", "3", "4", "5", "6", "7",  # X wins: 0,2,4,6 (after O takes 1,3,5)
    ])
    def test_x_wins_scenario(self, _):
        # Moves: X=0, O=1, X=2, O=3, X=4, O=5, X=6 → X wins (col 0,3,6)
        storage = MagicMock()
        storage.load.return_value = []
        p1 = HumanPlayer("Alice", "X")
        p2 = HumanPlayer("Bob", "O")
        game = Game(p1, p2, storage)
        game.play()
        self.assertEqual(p1.wins, 1)
        self.assertEqual(p2.losses, 1)
        storage.save.assert_called_once()

    @patch("builtins.input", side_effect=[
        "1", "2", "3", "4", "5", "6", "7", "8", "9",
    ])
    def test_draw_scenario(self, _):
        # X: 0,2,4,7,6 O: 1,3,5,8 → draw (board fills without winner)
        storage = MagicMock()
        storage.load.return_value = []
        p1 = HumanPlayer("Alice", "X")
        p2 = HumanPlayer("Bob", "O")
        game = Game(p1, p2, storage)

        # Force a known draw board state by patching board
        with patch.object(game._board.__class__, "check_winner", return_value=None), \
             patch.object(game._board.__class__, "is_full", side_effect=[
                 False, False, False, False, False, False, False, False, True
             ]):
            game.play()


if __name__ == "__main__":
    unittest.main()
