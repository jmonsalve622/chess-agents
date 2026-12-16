import chess.engine

from agents.base import Agent


class StockfishAgent(Agent):
    """Stockfish como un agente más, vía protocolo UCI."""

    def __init__(self, path, elo=None, depth=8, threads=1, hash_mb=64):
        # Se limita por profundidad (y no por tiempo) para que sea más reproducible
        self.limit = chess.engine.Limit(depth=depth)
        self.engine = chess.engine.SimpleEngine.popen_uci(path)
        self._game = object()
        self._name = f"Stockfish(elo={elo}, depth={depth})"

        options = {"Threads": threads, "Hash": hash_mb}
        if elo is not None:
            # Limita la fuerza del motor a un Elo aproximado
            options["UCI_LimitStrength"] = True
            options["UCI_Elo"] = elo
        try:
            self.engine.configure(options)
        except Exception:
            # Si una opción es inválida (ej. Elo fuera de rango) no se deja el proceso vivo
            self.engine.quit()
            raise

    @property
    def name(self):
        return self._name

    def select_action(self, board, legal_actions):
        # Pasar "game" hace que python-chess envíe ucinewgame al cambiar de partida
        result = self.engine.play(board, self.limit, game=self._game)
        return result.move

    def reset(self):
        # Un nuevo token = nueva partida (limpia la hash table del motor)
        self._game = object()

    def close(self):
        self.engine.quit()

    # Permite usar "with" para que el proceso siempre se cierre
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
