import random

import chess

from agents.base import Agent

# DICCIONARIO
# Valor de cada pieza en centipeones (el rey no cuenta: nunca se captura)
# Pesos base, posiciones con ventaja y estados
EVALUATION_WEIGHTS = {
    "material": {
        chess.PAWN: 100,
        chess.KNIGHT: 320,
        chess.BISHOP: 330,
        chess.ROOK: 500,
        chess.QUEEN: 900,
        chess.KING: 0,  # Se evalúa vía seguridad/actividad y estados terminales
    },
    "terminal": {
        "checkmate": 100000,  # Puntaje alto reservado para posiciones de mate
        "draw": 0,
    },
    "positional": {
        "mobility": 5.0,  # Peso por cantidad de jugadas legales disponibles
        "center": 15.0,  # Peso por control/presencia en casillas centrales
        "doubled_pawns": -15.0,  # Penalización por peones doblados en misma columna
        "isolated_pawns": -10.0,  # Penalización por peones sin apoyo en columnas adyacentes
        "bishop_pair": 30.0,  # Bonificación por tener ambos alfiles
        "rook_on_open_file": 20.0,  # Bonificación por torre en columna abierta
    },
}

CENTER_SQUARES = {chess.D4, chess.E4, chess.D5, chess.E5}
EXTENDED_CENTER_SQUARES = {
    chess.C3,
    chess.D3,
    chess.E3,
    chess.F3,
    chess.C4,
    chess.F4,
    chess.C5,
    chess.F5,
    chess.C6,
    chess.D6,
    chess.E6,
    chess.F6,
}

PIECE_VALUES = EVALUATION_WEIGHTS["material"]   # así evaluate y _order_moves siguen funcionando
MATE_SCORE = EVALUATION_WEIGHTS["terminal"]["checkmate"]
DRAW_SCORE = EVALUATION_WEIGHTS["terminal"]["draw"]
W = EVALUATION_WEIGHTS["positional"]
INF = 10**9

def _diff(fn, board):
    """Valor de `fn` para blancas menos valor para negras."""
    return fn(board, chess.WHITE) - fn(board, chess.BLACK)


def _evaluate_material_and_center(board: chess.Board, weights: dict) -> float:
    score = 0.0
    material = weights["material"]
    center_weight = weights["positional"].get("center", 0.0)

    for square, piece in board.piece_map().items():
        sign = 1.0 if piece.color == chess.WHITE else -1.0
        score += sign * material.get(piece.piece_type, 0.0)

        if piece.piece_type == chess.KING:
            continue

        if square in CENTER_SQUARES:
            score += sign * center_weight
        elif square in EXTENDED_CENTER_SQUARES:
            score += sign * (center_weight * 0.5)

    return score


def _evaluate_mobility(board: chess.Board, weights: dict) -> float:
    mobility_weight = weights["positional"].get("mobility", 0.0)
    if mobility_weight == 0.0:
        return 0.0
    b = board.copy(stack=False)
    b.ep_square = None

    b.turn = chess.WHITE
    white_mobility = b.legal_moves.count()
    b.turn = chess.BLACK
    black_mobility = b.legal_moves.count()

    return mobility_weight * (white_mobility - black_mobility)


def doubled_pawns(board, color):
    pawns = board.pieces_mask(chess.PAWN, color)
    return sum(
        max(0, chess.popcount(pawns & chess.BB_FILES[f]) - 1) for f in range(8)
    )


def isolated_pawns(board, color):
    pawns = board.pieces_mask(chess.PAWN, color)
    n = 0
    for sq in chess.scan_forward(pawns):
        f = chess.square_file(sq)
        adjacent_files = (chess.BB_FILES[f - 1] if f > 0 else 0) | (
            chess.BB_FILES[f + 1] if f < 7 else 0
        )
        if not pawns & adjacent_files:
            n += 1
    return n


def bishop_pair(board, color):
    return 1 if chess.popcount(board.pieces_mask(chess.BISHOP, color)) >= 2 else 0


def rook_on_open_file(board, color):
    all_pawns = board.pieces_mask(chess.PAWN, chess.WHITE) | board.pieces_mask(
        chess.PAWN, chess.BLACK
    )
    n = 0
    for sq in chess.scan_forward(board.pieces_mask(chess.ROOK, color)):
        if not all_pawns & chess.BB_FILES[chess.square_file(sq)]:
            n += 1
    return n


def _evaluate_pawn_structure(board, weights):
    p = weights["positional"]
    return (
        p["doubled_pawns"] * _diff(doubled_pawns, board)
        + p["isolated_pawns"] * _diff(isolated_pawns, board)
    )


def _evaluate_pieces(board, weights):
    p = weights["positional"]
    return (
        p["bishop_pair"] * _diff(bishop_pair, board)
        + p["rook_on_open_file"] * _diff(rook_on_open_file, board)
    )


def evaluate_board(board: chess.Board, weights: dict = EVALUATION_WEIGHTS) -> float:
    """Evaluación estática desde el punto de vista de las BLANCAS.
    No mira mate ni tablas: eso lo resuelve _negamax (con ply) antes de evaluar."""
    total = _evaluate_material_and_center(board, weights)
    total += _evaluate_mobility(board, weights)
    total += _evaluate_pawn_structure(board, weights)
    total += _evaluate_pieces(board, weights)
    return total

def evaluate(board):
    """La que usa el minimax: desde el punto de vista del bando que mueve."""
    score = round(evaluate_board(board))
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
