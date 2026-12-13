import chess
import pytest

from agents.random_agent import RandomAgent
from env import ChessEnv
from match import play_match, play_series


def test_reset_gives_start_position():
    env = ChessEnv()
    board = env.reset()
    assert board.fen() == chess.STARTING_FEN
    assert len(env.legal_actions()) == 20


def test_illegal_move_is_rejected():
    env = ChessEnv()
    env.reset()
    with pytest.raises(ValueError):
        env.step(chess.Move.from_uci("e2e5"))


def test_random_games_always_finish_with_valid_result():
    env = ChessEnv(max_plies=200)
    for seed in range(10):
        m = play_match(env, RandomAgent(seed), RandomAgent(seed + 100))
        assert m.result in {"1-0", "0-1", "1/2-1/2"}
        assert 0 < m.plies <= 200
        assert "[Result" in m.pgn


def test_same_seed_gives_same_game():
    env = ChessEnv()
    m1 = play_match(env, RandomAgent(1), RandomAgent(2))
    m2 = play_match(env, RandomAgent(1), RandomAgent(2))
    assert m1.pgn == m2.pgn


def test_series_counts_add_up():
    env = ChessEnv(max_plies=100)
    s = play_series(env, RandomAgent(1), RandomAgent(2), 6)
    assert s["wins"] + s["draws"] + s["losses"] == 6
    assert len(s["pgns"]) == 6
