import random

import chess

from agents.base import Agent

# DICCIONARIO
# Valor de cada pieza en centipeones (el rey no cuenta: nunca se captura)
# Pesos base, posiciones con ventaja y estados
PESOS_EVALUACION = {
    "material": {
        chess.PAWN: 100,
        chess.KNIGHT: 320,
        chess.BISHOP: 330,
        chess.ROOK: 500,
        chess.QUEEN: 900,
        chess.KING: 0,  # Se evalúa vía seguridad/actividad y estados terminales
    },
    "terminal": {
        "jaque_mate": 100000,  # Puntaje alto reservado para posiciones de mate
        "tablas": 0,
    },
    "posicional": {
        "movilidad": 5.0,  # Peso por cantidad de jugadas legales disponibles
        "centro": 15.0,  # Peso por control/presencia en casillas centrales
        "peones_doblados": -15.0,  # Penalización por peones doblados en misma columna
        "peones_aislados": -10.0,  # Penalización por peones sin apoyo en columnas adyacentes
        "pareja_alfiles": 30.0,  # Bonificación por tener ambos alfiles
        "torre_columna_abierta": 20.0,  # Bonificación por torre en columna abierta
    },
}

CASILLAS_CENTRO = {chess.D4, chess.E4, chess.D5, chess.E5}
CASILLAS_CENTRO_AMPLIADO = {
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

PIECE_VALUES = PESOS_EVALUACION["material"]   # así evaluate y _order_moves siguen funcionando
MATE_SCORE = PESOS_EVALUACION["terminal"]["jaque_mate"]
DRAW_SCORE = PESOS_EVALUACION["terminal"]["tablas"]
W = PESOS_EVALUACION["posicional"]
INF = 10**9

def _dif(fn, board):
    """Valor de `fn` para blancas menos valor para negras."""
    return fn(board, chess.WHITE) - fn(board, chess.BLACK)


def _evaluar_material_y_centro(board: chess.Board, pesos: dict) -> float:
    score = 0.0
    material = pesos["material"]
    peso_centro = pesos["posicional"].get("centro", 0.0)

    for square, piece in board.piece_map().items():
        sign = 1.0 if piece.color == chess.WHITE else -1.0
        score += sign * material.get(piece.piece_type, 0.0)

        if piece.piece_type == chess.KING:
            continue

        if square in CASILLAS_CENTRO:
            score += sign * peso_centro
        elif square in CASILLAS_CENTRO_AMPLIADO:
            score += sign * (peso_centro * 0.5)

    return score


def _evaluar_movilidad(board: chess.Board, pesos: dict) -> float:
    peso_mov = pesos["posicional"].get("movilidad", 0.0)
    if peso_mov == 0.0:
        return 0.0
    b = board.copy(stack=False)
    b.ep_square = None

    b.turn = chess.WHITE
    mov_blancas = b.legal_moves.count()
    b.turn = chess.BLACK
    mov_negras = b.legal_moves.count()

    return peso_mov * (mov_blancas - mov_negras)


def peones_doblados(board, color):
    pawns = board.pieces_mask(chess.PAWN, color)
    return sum(
        max(0, chess.popcount(pawns & chess.BB_FILES[f]) - 1) for f in range(8)
    )


def peones_aislados(board, color):
    pawns = board.pieces_mask(chess.PAWN, color)
    n = 0
    for sq in chess.scan_forward(pawns):
        f = chess.square_file(sq)
        vecinas = (chess.BB_FILES[f - 1] if f > 0 else 0) | (
            chess.BB_FILES[f + 1] if f < 7 else 0
        )
        if not pawns & vecinas:
            n += 1
    return n


def pareja_alfiles(board, color):
    return 1 if chess.popcount(board.pieces_mask(chess.BISHOP, color)) >= 2 else 0


def torre_columna_abierta(board, color):
    todos_peones = board.pieces_mask(chess.PAWN, chess.WHITE) | board.pieces_mask(
        chess.PAWN, chess.BLACK
    )
    n = 0
    for sq in chess.scan_forward(board.pieces_mask(chess.ROOK, color)):
        if not todos_peones & chess.BB_FILES[chess.square_file(sq)]:
            n += 1
    return n


def _evaluar_estructura_peones(board, pesos):
    p = pesos["posicional"]
    return (
        p["peones_doblados"] * _dif(peones_doblados, board)
        + p["peones_aislados"] * _dif(peones_aislados, board)
    )


def _evaluar_piezas(board, pesos):
    p = pesos["posicional"]
    return (
        p["pareja_alfiles"] * _dif(pareja_alfiles, board)
        + p["torre_columna_abierta"] * _dif(torre_columna_abierta, board)
    )


def evaluar_tablero(board: chess.Board, pesos: dict = PESOS_EVALUACION) -> float:
    """Evaluación estática desde el punto de vista de las BLANCAS.
    No mira mate ni tablas: eso lo resuelve _negamax (con ply) antes de evaluar."""
    total = _evaluar_material_y_centro(board, pesos)
    total += _evaluar_movilidad(board, pesos)
    total += _evaluar_estructura_peones(board, pesos)
    total += _evaluar_piezas(board, pesos)
    return total

def evaluate(board):
    """La que usa el minimax: desde el punto de vista del bando que mueve."""
    score = round(evaluar_tablero(board))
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
