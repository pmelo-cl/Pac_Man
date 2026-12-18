<div align="center">

# Pac-Man

**Recreación jugable del clásico de 1980 con motor independiente de la interfaz y cuatro fantasmas con personalidad**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![Pygame](https://img.shields.io/badge/Pygame-2.x-2F7D32) ![42 Madrid](https://img.shields.io/badge/42-Madrid-000000?logo=42&logoColor=white) ![Nota 42](https://img.shields.io/badge/Nota-100%2F100-success)

</div>

> *Este proyecto ha sido creado como parte del currículo de 42 por pmelo-cl y vhedo-ga.*

| | |
|:--|:--|
| **Tipo** | Proyecto del Common Core · Milestone 4 |
| **Lenguaje** | Python 3.10–3.13 (`uv`, `flake8` + `mypy`) |
| **Interfaz** | Pygame |
| **Empaquetado** | PyInstaller (`make package`) · [descarga en itch.io](https://victorrrrrr123.itch.io/42-pacman) |
| **Nota** | 100/100 |

## Índice

- [Descripción](#descripción)
- [Instrucciones](#instrucciones)
- [Controles](#controles)
- [Configuración](#configuración)
- [Highscores](#sistema-de-highscores)
- [Arquitectura](#arquitectura)
- [Recursos](#recursos)

## Descripción

Recreación completa y jugable del arcade Pac-Man. El jugador recorre un laberinto generado de forma procedural, come *pacgums* y *super-pacgums* y debe evitar (o cazar durante unos segundos) a **cuatro fantasmas**, cada uno con su propia personalidad de persecución, a lo largo de al menos **10 niveles**.

El proyecto separa un **motor de juego puro**, sin dependencia gráfica (`engine`, `maze`, `player`, `ghost`, `config_loader`, `highscore`), de la capa de presentación en Pygame (`ui.py`). Esa separación permite probar la lógica sin pantalla.

## Instrucciones

Requisitos: Python 3.10+ y [uv](https://docs.astral.sh/uv/). El paquete `mazegenerator` (aportado por el subject como *wheel*, `mazegenerator-00001-py3-none-any.whl`) debe estar en la raíz del proyecto.

```bash
make install                     # pygame + mazegenerator
make run                         # uv run python3 pac-man.py config.json
make run CONFIG=mi_config.json   # configuración propia
make debug                       # bajo pdb
make lint / make lint-strict     # flake8 + mypy (normal / --strict)
make package                     # ejecutable independiente con PyInstaller (dist/pacman)
make clean
```

## Controles

| Tecla | Acción |
|:--|:--|
| Flechas o `WASD` | Mover |
| `P` o `Esc` | Pausa |
| `F1` | Invencibilidad (trampa) |
| `F2` | Congelar fantasmas (trampa) |
| `F3` | Saltar nivel (trampa) |
| `F4` | Vida extra (trampa) |
| `F5` | Velocidad extra (trampa) |

## Configuración

Se pasa un único archivo JSON (admite comentarios `#`, `//` y `/* */`). Cualquier clave ausente, inválida o desconocida usa un valor por defecto seguro y emite un aviso: **un mal archivo de configuración nunca hace fallar el juego**.

| Clave | Por defecto | Descripción |
|:--|:--|:--|
| `highscore_filename` | `highscores.json` | Dónde se guardan las puntuaciones |
| `levels` | un nivel 21×21, semilla 42 | Lista de `{width, height, seed}` (semilla `0` = aleatoria) |
| `total_levels` | `10` | Niveles necesarios para ganar |
| `lives` | `3` | Vidas iniciales |
| `ghost_count` | `4` | Fantasmas (máx. 4, uno por esquina) |
| `points_per_pacgum` / `_super_pacgum` / `_ghost` | `10` / `50` / `200` | Puntos por elemento |
| `level_max_time` | `90` | Segundos por nivel antes de perder una vida |
| `powerup_duration` | `7.0` | Segundos que los fantasmas son comestibles |
| `respawn_delay` | `5.0` | Segundos hasta que un fantasma comido reaparece |

## Sistema de highscores

Lista JSON de `{"name", "score"}` cargada al arrancar y guardada tras cada entrada; se conserva el **top 10** y se muestra en el menú principal. Los nombres se sanean (máx. 10 caracteres alfanuméricos o espacios) y las puntuaciones se acotan a enteros no negativos. Cualquier error de archivo o formato se resuelve con una tabla vacía en lugar de una excepción.

## Arquitectura

```text
pac-man.py            Punto de entrada: argumentos, configuración, gestión de errores
game/
  config_loader.py    JSON con comentarios → GameConfig (validación y valores por defecto)
  highscore.py        HighscoreTable: carga, alta y persistencia del top 10
  maze.py             Maze: adapta MazeGenerator, coloca pacgums y ofrece BFS
  player.py           Player: posición, vidas y estado de power-up
  ghost.py            Ghost: máquina de estados CHASE / ESCAPE / RESPAWN + 4 personalidades
  engine.py           GameEngine: un update() por tick
  ui.py               PacmanGame: ventana Pygame, máquina de estados, render y entrada
```

- **Laberintos**: `Maze` llama a `MazeGenerator(size=(w, h), perfect=False, seed=seed)` (los laberintos imperfectos dan pasillos con bucles) y añade encima la colocación de pacgums y el pathfinding BFS.
- **Fantasmas**: `BLINKY` persigue directamente; `PINKY` embosca 4 casillas por delante del jugador; `INKY` apunta a un punto reflejado respecto a Blinky; `CLYDE` persigue de lejos pero huye a su esquina a menos de 8 casillas. Todos recurren a la persecución directa si falta contexto, huyen a la esquina más lejana al ser comestibles y vuelven a casa al ser comidos.
- **Dependencias en un solo sentido**: `GameEngine` solo conoce `Maze`, `Player`, `Ghost` y `GameConfig`; la UI solo conoce el motor, la configuración y los highscores.
- **Gestión del proyecto**: tablero Kanban, riesgos y plan de pruebas en [`project_managment.md`](project_managment.md).

## Recursos

- [Pac-Man (Wikipedia)](https://en.wikipedia.org/wiki/Pac-Man) · [Documentación de Pygame](https://www.pygame.org/docs/) · [uv](https://docs.astral.sh/uv/)

<!-- TODO: si usaste IA en este proyecto, descríbelo aquí (42 lo exige en la sección de recursos). -->

## Autoría

**Pau Meló Climent** ([@pmelo-cl](https://github.com/pmelo-cl)) y **vhedo-ga** ([@vhedo-ga](https://github.com/vhedo-ga)) · [LinkedIn](https://linkedin.com/in/pau-mel%C3%B3-climent-b6b42b254)

Progreso completo del Common Core: [42Cursus](https://github.com/pmelo-cl/42Cursus)
