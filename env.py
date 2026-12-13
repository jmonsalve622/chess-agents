import chess
import chess.pgn


class ChessEnv:
    """Entorno de ajedrez: envuelve python-chess con una interfaz propia."""

    def __init__(self, max_plies=300):
        # max_plies: límite de medias jugadas para evitar partidas infinitas
        self.max_plies = max_plies
        self.board = chess.Board()

    def reset(self):
        self.board = chess.Board()
        return self.board.copy()

    def legal_actions(self):
        return list(self.board.legal_moves)

    def step(self, action):
        # Se valida la jugada para detectar agentes con errores
        if action not in self.board.legal_moves:
            raise ValueError(f"Illegal move: {action} in {self.board.fen()}")
        self.board.push(action)
        # Se entrega una copia para que los agentes no puedan modificar el entorno
        return self.board.copy()

    def white_to_move(self):
        return self.board.turn == chess.WHITE

    def plies(self):
        return len(self.board.move_stack)

    def is_over(self):
        return (
            self.board.is_game_over(claim_draw=True)
            or self.plies() >= self.max_plies
        )

    def result(self):
        """Devuelve '1-0', '0-1' o '1/2-1/2'."""
        if self.board.is_game_over(claim_draw=True):
            return self.board.result(claim_draw=True)
        # Partida cortada por el límite de jugadas: se considera tablas
        return "1/2-1/2"

    def pgn(self, white_name="White", black_name="Black"):
        game = chess.pgn.Game.from_board(self.board)
        game.headers["White"] = white_name
        game.headers["Black"] = black_name
        game.headers["Result"] = self.result()
        return str(game)
