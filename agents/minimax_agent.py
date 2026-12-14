import random

import chess

from agents.base import Agent

# Valor de cada pieza en centipeones (el rey no cuenta: nunca se captura)
PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
}

MATE_SCORE = 100_000
INF = 10**9


def evaluate(board):
    """Evaluación por material, desde el punto de vista del bando que mueve."""
    score = 0
    for piece_type, value in PIECE_VALUES.items():
        white = chess.popcount(board.pieces_mask(piece_type, chess.WHITE))
        black = chess.popcount(board.pieces_mask(piece_type, chess.BLACK))
        score += value * (white - black)
    return score if board.turn == chess.WHITE else -score


class MinimaxAgent(Agent):
    """Minimax (formulación negamax) con poda alfa-beta y evaluación por material."""

    def __init__(self, depth=3, seed=None):
        self.depth = depth
        self.rng = random.Random(seed)
        self.nodes = 0  # nodos visitados en la última búsqueda (para medir velocidad)

    @property
    def name(self):
        return f"Minimax(depth={self.depth})"

    def select_action(self, board, legal_actions):
        self.nodes = 0
        board = board.copy()

        # Se mezcla para que las jugadas de igual valor se elijan al azar,
        # y luego se ordenan (sort estable) para podar más
        moves = list(legal_actions)
        self.rng.shuffle(moves)
        moves = self._order_moves(board, moves)

        best_score = -INF
        best_moves = []
        for move in moves:
            board.push(move)
            # Con alpha = best_score - 1 las jugadas empatadas devuelven su valor
            # exacto, así se pueden detectar los empates y elegir entre ellas
            score = -self._negamax(board, self.depth - 1, -INF, -(best_score - 1), 1)
            board.pop()

            if score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)

        return self.rng.choice(best_moves)

    def _negamax(self, board, depth, alpha, beta, ply):
        self.nodes += 1

        # Fin de partida: se prefieren los mates más rápidos (ply menor)
        if board.is_checkmate():
            return -MATE_SCORE + ply
        if board.is_game_over() or board.is_repetition(2):
            return 0
        if depth == 0:
            return evaluate(board)

        best = -INF
        for move in self._order_moves(board, board.legal_moves):
            board.push(move)
            score = -self._negamax(board, depth - 1, -beta, -alpha, ply + 1)
            board.pop()

            if score > best:
                best = score
            alpha = max(alpha, score)
            if alpha >= beta:
                break  # poda: el rival ya tiene una alternativa mejor
        return best

    def _order_moves(self, board, moves):
        """Capturas y promociones primero (MVV-LVA): mejora mucho la poda."""
        def priority(move):
            score = 0
            if board.is_capture(move):
                victim = board.piece_type_at(move.to_square) or chess.PAWN  # al paso
                attacker = board.piece_type_at(move.from_square)
                score += 10 * PIECE_VALUES.get(victim, 0) - PIECE_VALUES.get(attacker, 0)
            if move.promotion:
                score += PIECE_VALUES.get(move.promotion, 0)
            return score

        return sorted(moves, key=priority, reverse=True)
