from dataclasses import dataclass


@dataclass
class MatchResult:
    result: str  # '1-0', '0-1' o '1/2-1/2'
    plies: int
    pgn: str


def play_match(env, white, black):
    """Juega una partida completa y devuelve el resultado."""
    board = env.reset()
    white.reset()
    black.reset()

    while not env.is_over():
        agent = white if env.white_to_move() else black
        action = agent.select_action(board, env.legal_actions())
        board = env.step(action)

    return MatchResult(env.result(), env.plies(), env.pgn(white.name, black.name))


def play_series(env, agent_a, agent_b, n_games):
    """Enfrenta a A contra B alternando colores. Devuelve el resumen desde A."""
    summary = {"wins": 0, "draws": 0, "losses": 0, "pgns": []}

    for i in range(n_games):
        a_is_white = i % 2 == 0
        white, black = (agent_a, agent_b) if a_is_white else (agent_b, agent_a)
        match = play_match(env, white, black)
        summary["pgns"].append(match.pgn)

        if match.result == "1/2-1/2":
            summary["draws"] += 1
        elif (match.result == "1-0") == a_is_white:
            summary["wins"] += 1
        else:
            summary["losses"] += 1

    return summary


