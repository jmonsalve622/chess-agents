import argparse
import os

from agents.minimax_agent import MinimaxAgent
from agents.random_agent import RandomAgent
from env import ChessEnv
from match import play_series


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--depth", type=int, default=3)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    env = ChessEnv()
    # Aquí se cambian por los agentes que quieras enfrentar
    agent_a = MinimaxAgent(depth=args.depth, seed=args.seed)
    agent_b = MinimaxAgent(depth=3, seed=args.seed + 1)

    summary = play_series(env, agent_a, agent_b, args.games)
    print(f"{agent_a.name} vs {agent_b.name}: "
          f"+{summary['wins']} ={summary['draws']} -{summary['losses']}")

    os.makedirs("results", exist_ok=True)
    with open("results/games.pgn", "w") as f:
        f.write("\n\n".join(summary["pgns"]) + "\n")


if __name__ == "__main__":
    main()
