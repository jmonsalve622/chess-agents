import chess

from agents.minimax_agent import MinimaxAgent, evaluate
from agents.random_agent import RandomAgent
from env import ChessEnv
from match import play_series


def best_move(fen, depth=2):
    board = chess.Board(fen)
    agent = MinimaxAgent(depth=depth, seed=0)
    return agent.select_action(board, list(board.legal_moves))


def test_evaluate_is_relative_to_side_to_move():
    # Blancas con una dama de más
    board = chess.Board("4k3/8/8/8/8/8/8/3QK3 w - - 0 1")
    assert evaluate(board) == 900
    board.turn = chess.BLACK
    assert evaluate(board) == -900


def test_finds_mate_in_one():
    move = best_move("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1")
    assert move == chess.Move.from_uci("a1a8")


def test_captures_free_queen():
    move = best_move("4k3/8/8/3q4/8/8/8/3QK3 w - - 0 1")
    assert move == chess.Move.from_uci("d1d5")


def test_does_not_hang_queen():
    # Qxd5 perdería la dama por una torre defendida; con profundidad 2 debe verlo
    move = best_move("3rk3/8/8/3p4/8/8/8/3QK3 w - - 0 1")
    assert move != chess.Move.from_uci("d1d5")


def test_never_loses_to_random():
    env = ChessEnv(max_plies=120)
    s = play_series(env, MinimaxAgent(depth=2, seed=1), RandomAgent(seed=2), 4)
    assert s["losses"] == 0
