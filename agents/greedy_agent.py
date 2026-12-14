import random

from agents.base import Agent
from agents.minimax_agent import MATE_SCORE, evaluate


class GreedyAgent(Agent):
    """Greedy: mira solo un paso adelante y elige la jugada con mejor evaluación."""

    def __init__(self, eval_fn=evaluate, seed=None):
        # eval_fn(board) debe evaluar desde el punto de vista del bando que mueve
        self.eval_fn = eval_fn
        self.rng = random.Random(seed)

    def select_action(self, board, legal_actions):
        board = board.copy()
        best_score = None
        best_moves = []

        for move in legal_actions:
            board.push(move)
            score = self._score_after_move(board)
            board.pop()

            if best_score is None or score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)

        # Entre jugadas igual de buenas se elige al azar
        return self.rng.choice(best_moves)

    def _score_after_move(self, board):
        """Valor de la posición para quien acaba de mover."""
        if board.is_checkmate():
            return MATE_SCORE
        if board.is_game_over():
            return 0
        # eval_fn evalúa para el bando que mueve ahora (el rival), por eso se niega
        return -self.eval_fn(board)
