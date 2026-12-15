import math
import random

import chess

from agents.base import Agent
from agents.minimax_agent import evaluate


class Node:
    """Nodo del árbol: una posición alcanzada tras una jugada."""

    __slots__ = ("parent", "move", "mover", "children", "untried", "visits", "value")

    def __init__(self, parent, move, mover, untried):
        self.parent = parent
        self.move = move        # jugada que llevó a este nodo (None en la raíz)
        self.mover = mover      # color que hizo esa jugada
        self.children = []
        self.untried = untried  # jugadas aún sin expandir
        self.visits = 0
        self.value = 0.0        # suma de resultados desde el punto de vista de "mover"


class MCTSAgent(Agent):
    """Monte Carlo Tree Search (UCT) con simulaciones aleatorias cortas."""

    def __init__(self, simulations=200, exploration=1.4, rollout_depth=20, seed=None):
        self.simulations = simulations
        self.exploration = exploration      # constante C de UCT
        self.rollout_depth = rollout_depth  # medias jugadas aleatorias por simulación
        self.rng = random.Random(seed)

    @property
    def name(self):
        return f"MCTS(sims={self.simulations})"

    def select_action(self, board, legal_actions):
        if len(legal_actions) == 1:
            return legal_actions[0]

        board = board.copy()
        root = Node(None, None, None, list(legal_actions))
        self.rng.shuffle(root.untried)

        for _ in range(self.simulations):
            node = root
            pushed = 0  # jugadas aplicadas al tablero, para deshacerlas al final

            # 1. Selección: bajar por el árbol mientras el nodo esté totalmente expandido
            while not node.untried and node.children:
                node = self._best_child(node)
                board.push(node.move)
                pushed += 1

            # 2. Expansión: agregar un hijo con una jugada que aún no se probó
            if node.untried:
                move = node.untried.pop()
                mover = board.turn
                board.push(move)
                pushed += 1
                child = Node(node, move, mover, list(board.legal_moves))
                self.rng.shuffle(child.untried)
                node.children.append(child)
                node = child

            # 3. Simulación: se juega al azar desde esta posición
            result = self._rollout(board)  # 1 = ganan blancas, 0 = negras, 0.5 = tablas

            # 4. Retropropagación: se actualiza el camino hasta la raíz
            while node is not None:
                node.visits += 1
                if node.mover == chess.WHITE:
                    node.value += result
                elif node.mover == chess.BLACK:
                    node.value += 1 - result
                node = node.parent

            for _ in range(pushed):
                board.pop()

        # La jugada final es la más visitada (más robusta que la de mejor promedio)
        best = max(root.children, key=lambda c: (c.visits, c.value))
        return best.move

    def _best_child(self, node):
        """UCT: promedio de victorias + bonificación por explorar poco visitados."""
        log_n = math.log(node.visits)
        return max(
            node.children,
            key=lambda c: c.value / c.visits
            + self.exploration * math.sqrt(log_n / c.visits),
        )

    def _rollout(self, board):
        """Juega al azar hasta el final o hasta rollout_depth; devuelve el resultado (blancas)."""
        board = board.copy(stack=False)  # copia liviana, no toca el tablero del árbol

        outcome = board.outcome()
        if outcome is not None:
            return self._outcome_value(outcome)

        for _ in range(self.rollout_depth):
            moves = list(board.legal_moves)
            if not moves:  # mate o ahogado
                return self._outcome_value(board.outcome())
            board.push(self.rng.choice(moves))

        outcome = board.outcome()
        if outcome is not None:
            return self._outcome_value(outcome)

        # Si la simulación se corta, se estima con el material (convertido a 0..1)
        score = evaluate(board)
        if board.turn == chess.BLACK:
            score = -score
        return 1 / (1 + math.exp(-score / 400))

    @staticmethod
    def _outcome_value(outcome):
        if outcome.winner is None:
            return 0.5
        return 1.0 if outcome.winner == chess.WHITE else 0.0
