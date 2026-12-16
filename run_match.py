import argparse
import os

from agents.greedy_agent import GreedyAgent
from agents.mcts_agent import MCTSAgent
from agents.minimax_agent import MinimaxAgent
from agents.random_agent import RandomAgent
from agents.stockfish_agent import StockfishAgent
from env import ChessEnv
from match import play_series

AGENTS = ["random", "greedy", "minimax", "mcts", "stockfish"]

# IMPORTANTE: cambiar esta ruta por la del ejecutable de Stockfish en tu sistema
# (en Linux/macOS se puede ver con "which stockfish"; en Windows, la ruta al .exe)
STOCKFISH_PATH = "/usr/games/stockfish"


def build_agent(kind, args, seed):
    if kind == "random":
        return RandomAgent(seed=seed)
    if kind == "greedy":
        return GreedyAgent(seed=seed)
    if kind == "minimax":
        return MinimaxAgent(depth=args.depth, seed=seed)
    if kind == "mcts":
        return MCTSAgent(simulations=args.sims, seed=seed)
    if kind == "stockfish":
        return StockfishAgent(STOCKFISH_PATH, elo=args.elo, depth=args.sf_depth)
    raise ValueError(kind)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-a", default="minimax", choices=AGENTS)
    parser.add_argument("-b", default="greedy", choices=AGENTS)
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--depth", type=int, default=3)  # solo afecta a minimax
    parser.add_argument("--sims", type=int, default=200)  # solo afecta a mcts
    parser.add_argument("--seed", type=int, default=0)
    # Opciones de Stockfish (solo afectan si -a o -b es stockfish)
    parser.add_argument("--elo", type=int, default=None)  # sin valor = fuerza máxima
    parser.add_argument("--sf-depth", type=int, default=6)
    args = parser.parse_args()

    env = ChessEnv()
    agent_a = build_agent(args.a, args, args.seed)
    agent_b = build_agent(args.b, args, args.seed + 1)

    try:
        summary = play_series(env, agent_a, agent_b, args.games)
    finally:
        # Se cierran los procesos externos (Stockfish) aunque falle la partida
        for agent in (agent_a, agent_b):
            if hasattr(agent, "close"):
                agent.close()

    print(f"{agent_a.name} vs {agent_b.name}: "
          f"+{summary['wins']} ={summary['draws']} -{summary['losses']}")

    os.makedirs("results", exist_ok=True)
    with open("results/games.pgn", "w") as f:
        f.write("\n\n".join(summary["pgns"]) + "\n")


if __name__ == "__main__":
    main()
