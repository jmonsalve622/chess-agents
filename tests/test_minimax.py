import chess
import pytest

from agents.minimax_agent import (
    MinimaxAgent,
    evaluate,
    pareja_alfiles,
    peones_aislados,
    peones_doblados,
    torre_columna_abierta,
)
from agents.random_agent import RandomAgent
from env import ChessEnv
from match import play_series


def best_move(fen, depth=2):
    board = chess.Board(fen)
    agent = MinimaxAgent(depth=depth, seed=0)
    return agent.select_action(board, list(board.legal_moves))


# Evaluación y Pesos

def test_evaluate_start_position_is_zero():
    assert evaluate(chess.Board()) == 0


def test_evaluate_material_and_turn():
    # Blancas con dama de ventaja: debe dominar el material y cambiar signo con el turno
    board = chess.Board("4k3/8/8/8/8/8/8/3QK3 w - - 0 1")
    white_view = evaluate(board)
    assert white_view > 800
    board.turn = chess.BLACK
    assert evaluate(board) == -white_view


def test_evaluate_color_symmetry():
    # Tablero espejo debe dar exactamente el mismo puntaje para quien mueve
    board = chess.Board("r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4")
    assert evaluate(board) == evaluate(board.mirror())


def test_positional_weights():
    # Caballo en el centro debe valer más que en una esquina
    centered = chess.Board("4k3/8/8/8/4N3/8/8/4K3 w - - 0 1")
    cornered = chess.Board("4k3/8/8/8/8/8/8/N3K3 w - - 0 1")
    assert evaluate(centered) > evaluate(cornered)


def test_heuristic_features():
    # Comprueba que detecta correctamente los conceptos posicionales
    assert peones_doblados(chess.Board("4k3/8/8/8/4P3/4P3/8/4K3 w - - 0 1"), chess.WHITE) == 1
    assert peones_aislados(chess.Board("4k3/8/8/8/7P/8/PP6/4K3 w - - 0 1"), chess.WHITE) == 1
    assert pareja_alfiles(chess.Board("4k3/8/8/8/8/8/8/2B1KB2 w - - 0 1"), chess.WHITE) == 1
    assert torre_columna_abierta(chess.Board("4k3/8/8/8/8/8/7P/R3K2R w - - 0 1"), chess.WHITE) == 1


# Sanidad del Agente (Búsqueda básica)

def test_finds_mate_in_one():
    assert best_move("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1") == chess.Move.from_uci("a1a8")


def test_captures_free_queen():
    assert best_move("4k3/8/8/3q4/8/8/8/3QK3 w - - 0 1") == chess.Move.from_uci("d1d5")