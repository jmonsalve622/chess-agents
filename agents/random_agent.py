import random

from agents.base import Agent


class RandomAgent(Agent):
    """Elige una jugada legal al azar. Sirve como línea base."""

    def __init__(self, seed=None):
        # Generador propio para que las partidas sean reproducibles con semilla
        self.rng = random.Random(seed)

    def select_action(self, board, legal_actions):
        return self.rng.choice(legal_actions)
