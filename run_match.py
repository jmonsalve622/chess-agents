import argparse
import os

from agents.greedy_agent import GreedyAgent
from agents.mcts_agent import MCTSAgent
from agents.minimax_agent import MinimaxAgent
from agents.random_agent import RandomAgent
from env import ChessEnv
from match import play_series

AGENTS = ["random", "greedy", "minimax", "mcts"]


def build_agent(kind, depth, sims, seed):
    if kind == "random":
        return RandomAgent(seed=seed)
    if kind == "greedy":
        return GreedyAgent(seed=seed)
    if kind == "minimax":
        return MinimaxAgent(depth=depth, seed=seed)
    if kind == "mcts":
        return MCTSAgent(simulations=sims, seed=seed)
    raise ValueError(kind)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-a", default="minimax", choices=AGENTS)
    parser.add_argument("-b", default="greedy", choices=AGENTS)
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--depth", type=int, default=3)  # solo afecta a minimax
    parser.add_argument("--sims", type=int, default=200)  # solo afecta a mcts
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    env = ChessEnv()
    agent_a = build_agent(args.a, args.depth, args.sims, args.seed)
    agent_b = build_agent(args.b, args.depth, args.sims, args.seed + 1)

    summary = play_series(env, agent_a, agent_b, args.games)
    print(f"{agent_a.name} vs {agent_b.name}: "
          f"+{summary['wins']} ={summary['draws']} -{summary['losses']}")

    os.makedirs("results", exist_ok=True)
    with open("results/games.pgn", "w") as f:
        f.write("\n\n".join(summary["pgns"]) + "\n")


if __name__ == "__main__":
    main()
