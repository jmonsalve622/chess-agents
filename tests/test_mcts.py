import chess

from agents.mcts_agent import MCTSAgent
from agents.random_agent import RandomAgent
from env import ChessEnv
from match import play_series


def best_move(fen, sims=300, seed=0):
    board = chess.Board(fen)
    agent = MCTSAgent(simulations=sims, seed=seed)
    return agent.select_action(board, list(board.legal_moves))


def test_single_legal_move_is_returned():
    # El rey negro tiene una única jugada legal (Kh7)
    board = chess.Board("7k/8/8/6Q1/8/8/8/K7 b - - 0 1")
    agent = MCTSAgent(simulations=10, seed=0)
    legal = list(board.legal_moves)
    assert len(legal) == 1
    assert agent.select_action(board, legal) == legal[0]


def test_finds_mate_in_one():
    for seed in range(3):
        move = best_move("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1", seed=seed)
        assert move == chess.Move.from_uci("a1a8")


def test_captures_free_queen():
    for seed in range(3):
        move = best_move("4k3/8/8/3q4/8/8/8/3QK3 w - - 0 1", seed=seed)
        assert move == chess.Move.from_uci("d1d5")


def test_board_is_not_modified():
    board = chess.Board()
    fen_before = board.fen()
    MCTSAgent(simulations=50, seed=0).select_action(board, list(board.legal_moves))
    assert board.fen() == fen_before


def test_same_seed_gives_same_move():
    m1 = best_move(chess.STARTING_FEN, sims=100, seed=5)
    m2 = best_move(chess.STARTING_FEN, sims=100, seed=5)
    assert m1 == m2


def test_beats_random():
    env = ChessEnv(max_plies=120)
    s = play_series(env, MCTSAgent(simulations=100, seed=1), RandomAgent(seed=2), 4)
    assert s["losses"] == 0
