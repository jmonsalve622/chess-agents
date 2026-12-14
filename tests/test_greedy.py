import chess

from agents.greedy_agent import GreedyAgent
from agents.minimax_agent import MinimaxAgent
from agents.random_agent import RandomAgent
from env import ChessEnv
from match import play_series


def best_move(fen):
    board = chess.Board(fen)
    return GreedyAgent(seed=0).select_action(board, list(board.legal_moves))


def test_captures_free_queen():
    move = best_move("4k3/8/8/3q4/8/8/8/3QK3 w - - 0 1")
    assert move == chess.Move.from_uci("d1d5")


def test_prefers_most_valuable_capture():
    # Una torre puede tomar un peón (a7) y la otra una dama (h2): debe elegir la dama
    move = best_move("4k3/p7/8/8/8/8/7q/R3K2R w - - 0 1")
    assert move == chess.Move.from_uci("h1h2")


def test_finds_mate_in_one():
    move = best_move("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1")
    assert move == chess.Move.from_uci("a1a8")


def test_is_greedy_and_falls_for_defended_pawn():
    # Qxd5 gana un peón pero pierde la dama: greedy no lo ve (Minimax sí)
    fen = "3rk3/8/8/3p4/8/8/8/3QK3 w - - 0 1"
    board = chess.Board(fen)
    assert GreedyAgent(seed=0).select_action(board, list(board.legal_moves)) \
        == chess.Move.from_uci("d1d5")


def test_beats_random():
    env = ChessEnv(max_plies=120)
    s = play_series(env, GreedyAgent(seed=1), RandomAgent(seed=2), 4)
    assert s["losses"] == 0
