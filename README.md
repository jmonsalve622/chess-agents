# Chess Agents

Proyecto en Python para enfrentar agentes de ajedrez y comparar sus resultados. El tablero y las reglas se gestionan con [`python-chess`](https://python-chess.readthedocs.io/). Las partidas pueden terminar por una regla normal del ajedrez o por el límite de medias jugadas; al finalizar, sus movimientos se guardan en formato PGN.

## Requisitos

- Python 3.11 o posterior.
- `pip`.
- Para usar el agente Stockfish, instala el motor Stockfish por separado y configura en `run_match.py` la ruta a su ejecutable mediante `STOCKFISH_PATH`.

## Instalación y uso

Desde una terminal, cambia al directorio del proyecto y crea un entorno virtual.

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run_match.py
```

Si PowerShell bloquea la activación, puedes ejecutar el comando desde `cmd.exe`:

```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python run_match.py
```

### macOS y Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_match.py
```

El comando ejecuta por defecto 10 partidas entre Minimax (blancas en la primera partida) y Greedy, alternando los colores. Imprime el balance desde la perspectiva del agente `-a` y guarda los PGN en `results/games.pgn`.

### Opciones

```bash
python run_match.py -a mcts -b minimax --games 20 --sims 500 --depth 4 --seed 42
```

Las opciones disponibles para `-a` y `-b` son `random`, `greedy`, `minimax`, `mcts` y `stockfish`.

| Opción       | Descripción                                                                                                        | Valor predeterminado |
| ------------ | ------------------------------------------------------------------------------------------------------------------ | -------------------- |
| `-a`         | Primer agente de la serie                                                                                          | `minimax`            |
| `-b`         | Segundo agente de la serie                                                                                         | `greedy`             |
| `--games`    | Número de partidas                                                                                                 | `10`                 |
| `--depth`    | Profundidad de búsqueda de Minimax                                                                                 | `3`                  |
| `--sims`     | Simulaciones por jugada de MCTS                                                                                    | `200`                |
| `--seed`     | Semilla aleatoria del primer agente (el segundo usa `seed + 1`)                                                    | `0`                  |
| `--elo`      | Limita la fuerza de Stockfish; si se especifica, debe ser **1320 o mayor**. Si se omite, juega a su fuerza máxima. | Sin límite           |
| `--sf-depth` | Profundidad de búsqueda de Stockfish                                                                               | `6`                  |

Ejemplo con dos agentes aleatorios:

```bash
python run_match.py -a random -b random --games 50 --seed 7
```

En Windows, los mismos argumentos se pasan a `python run_match.py` desde PowerShell o `cmd.exe`.

### Usar Stockfish

`run_match.py` ya permite elegir `stockfish` para cualquiera de los dos jugadores. Antes de ejecutarlo, instala el motor y cambia `STOCKFISH_PATH` en `run_match.py` para que apunte al ejecutable de tu sistema. Por ejemplo, en Linux/macOS puedes localizarlo con `which stockfish`; en Windows, usa la ruta completa al archivo `stockfish.exe`.

Ejemplo de Stockfish contra Minimax, limitado a Elo 1500:

```bash
python run_match.py -a stockfish -b minimax --elo 1500 --sf-depth 8 --depth 3 --games 10
```

El argumento `--elo`, cuando se proporciona, debe ser **mayor o igual a 1320**. Si quieres que Stockfish juegue a su fuerza máxima, omite `--elo`:

```bash
python run_match.py -a stockfish -b greedy --sf-depth 8
```

## Agentes

- **Random**: elige al azar una jugada legal; sirve como referencia básica.
- **Greedy**: evalúa cada jugada inmediata y escoge una de las mejores.
- **Minimax**: busca varias jugadas hacia delante con negamax y poda alfa-beta.
- **MCTS**: usa búsqueda Monte Carlo con UCT y simulaciones aleatorias.
- **Stockfish**: motor externo conectado mediante UCI; se puede seleccionar con `-a stockfish` o `-b stockfish`. Requiere instalar Stockfish y configurar `STOCKFISH_PATH`. La opción `--elo`, si se usa, acepta valores desde 1320; la profundidad se ajusta con `--sf-depth`.

## Estructura del proyecto

```text
.
├── agents/
│   ├── __init__.py
│   ├── base.py
│   ├── greedy_agent.py
│   ├── mcts_agent.py
│   ├── minimax_agent.py
│   ├── random_agent.py
│   └── stockfish_agent.py
├── tests/
│   ├── test_env.py
│   ├── test_greedy.py
│   ├── test_mcts.py
│   └── test_minimax.py
├── conftest.py
├── env.py
├── match.py
├── requirements.txt
├── run_match.py
└── LICENSE
```

### Archivos y directorios

- `agents/`: implementaciones de los jugadores.
- `agents/base.py`: interfaz abstracta que define cómo un agente elige una jugada y cómo se reinicia al comenzar una partida.
- `agents/random_agent.py`: agente de jugadas aleatorias con soporte para semilla.
- `agents/greedy_agent.py`: agente que escoge la jugada inmediata con mejor evaluación.
- `agents/minimax_agent.py`: evaluación de posiciones y búsqueda negamax con poda alfa-beta.
- `agents/mcts_agent.py`: árbol de búsqueda Monte Carlo con selección UCT, expansión, simulación y retropropagación.
- `agents/stockfish_agent.py`: integración con un ejecutable Stockfish mediante el protocolo UCI.
- `agents/__init__.py`: identifica `agents` como paquete de Python.
- `env.py`: entorno de ajedrez; administra el tablero, las jugadas legales, el fin de partida y la exportación PGN.
- `match.py`: lógica para jugar una partida o una serie, alternar colores y contar victorias, tablas y derrotas.
- `run_match.py`: punto de entrada de línea de comandos; crea los agentes, ejecuta la serie y escribe `results/games.pgn`.
- `requirements.txt`: dependencias de Python fijadas por versión.
- `tests/`: pruebas para el entorno y los agentes Greedy, MCTS y Minimax.
- `conftest.py`: configuración y fixtures compartidos por pytest.
- `LICENSE`: licencia del proyecto.

## Pruebas

Con el entorno virtual activado y las dependencias instaladas:

```bash
python -m pytest
```
