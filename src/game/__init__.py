"""Oski's Odyssey — the game itself, with zero MCP imports.

The rules are split across `config.py`, `dice.py`, `world.py`, and
`game_state.py`. This file only re-exports them, so the rest of the repo keeps
saying `from game import state` and never has to care how many modules are
behind it.
"""

from game.config import GOAL, SEED, START
from game.dice import OUTCOMES, format_roll, parse_dice, read_outcome, roll_dice
from game.game_state import Game, state
from game.world import WORLD

__all__ = [
    "GOAL",
    "OUTCOMES",
    "SEED",
    "START",
    "WORLD",
    "Game",
    "format_roll",
    "parse_dice",
    "read_outcome",
    "roll_dice",
    "state",
]
