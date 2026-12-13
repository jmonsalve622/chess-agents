from abc import ABC, abstractmethod


class Agent(ABC):
    """Interfaz común: todos los agentes (propios o externos) la implementan."""

    @property
    def name(self):
        return type(self).__name__

    @abstractmethod
    def select_action(self, board, legal_actions):
        """Recibe un chess.Board y la lista de jugadas legales; devuelve una jugada."""

    def reset(self):
        # Se llama al inicio de cada partida (limpiar cachés, árboles, etc.)
        pass
