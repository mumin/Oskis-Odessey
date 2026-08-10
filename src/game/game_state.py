"""Oski's Odyssey Game State"""

import random

from game.config import GOAL, SEED, START
from game.dice import format_roll, roll_dice
from game.world import WORLD


class Game:
    """Everything that changes while Oski's Odyssey is played.

    Kept in memory only — nothing is written to disk. It is a location, a turn
    counter, and a log of every roll, which is all this game needs to be.
    """

    def __init__(self, seed=SEED):
        self.seed = seed
        self.reset()

    def reset(self):
        """Start over. The `start_adventure` prompt calls this."""
        self.rng = random.Random(self.seed)
        self.location = START
        self.visited = {START}
        self.turn = 0
        self.quest_log = []
        self.log("Oski stands at Sather Gate. Memorial Stadium is a long way east.")

    def log(self, entry):
        self.quest_log.append(f"[{self.turn:02d}] {entry}")

    def room(self):
        """The room Oski is standing in."""
        return WORLD[self.location]

    def look(self):
        """What Oski can see from here."""
        room = self.room()
        return {
            "location": room["name"],
            "inspiration": room["inspiration"],
            "description": room["description"],
            "features": room["features"],
            "challenge": room["challenge"],
            "exits": {
                direction: WORLD[key]["name"]
                for direction, key in room["exits"].items()
            },
            "at_the_goal": self.location == GOAL,
        }

    def roll(self, dice="1d20", action=""):
        """Roll, and say both what came up and what it means.

        This is the only thing in the game that decides anything. A single d20
        comes back banded and the `display` line is written to be shown to the player,
        because a ruling nobody can see the number for is just the model making things up.
        """
        result = roll_dice(dice, self.rng)
        action = str(action).strip()
        result["action"] = action
        result["display"] = format_roll(result, action)
        result["location"] = self.room()["name"]

        self.turn += 1
        self.log(result["display"])
        return result

    def move(self, direction):
        """Go one room. Nothing holds Oski in a room — the dice do that, or don't."""
        room = self.room()
        direction = str(direction).strip().lower()
        if direction not in room["exits"]:
            raise ValueError(
                f"There is no way {direction} from {room['name']}. Exits: {', '.join(room['exits'])}."
            )

        self.turn += 1
        self.location = room["exits"][direction]
        first_visit = self.location not in self.visited
        self.visited.add(self.location)
        self.log(f"Oski goes {direction} to {self.room()['name']}.")

        view = self.look()
        view["moved"] = True
        view["direction"] = direction
        view["first_visit"] = first_visit
        return view


state = Game()
