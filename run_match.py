import argparse
import os

from agents.random_agent import RandomAgent
from env import ChessEnv
from match import play_series


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=20)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    env = ChessEnv()
    # Dos agentes aleatorios con semillas distintas; aquí se cambian por los que quieras
    agent_a = RandomAgent(seed=args.seed)
    agent_b = RandomAgent(seed=args.seed + 1)

    summary = play_series(env, agent_a, agent_b, args.games)
    print(f"{agent_a.name}: +{summary['wins']} ={summary['draws']} -{summary['losses']}")

    os.makedirs("results", exist_ok=True)
    with open("results/games.pgn", "w") as f:
        f.write("\n\n".join(summary["pgns"]) + "\n")


if __name__ == "__main__":
    main()
