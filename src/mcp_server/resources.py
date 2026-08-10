"""RESOURCES — the server states facts.

Weaker than a tool. A resource does not do anything and does not change
anything; it is something the model can go and read when it wants to know. Each
one is addressed by a URI rather than called by name.

These are thin reads over state that already exists in `game/`.
"""

from fastmcp import FastMCP

from game import OUTCOMES, state

resources = FastMCP("Oski's Odyssey resources")


@resources.resource("world://location")
def current_location() -> dict:
    """Where Oski is standing and what he can see from there."""
    return state.look()


@resources.resource("world://quest_log")
def quest_log() -> dict:
    """Everything that has happened this run, in order, rolls included."""
    return {"turn": state.turn, "entries": list(state.quest_log)}


@resources.resource("world://outcomes")
def outcomes() -> dict:
    """What each d20 total means. The player can read this too — that is the point."""
    return {
        "die": "1d20, read on the total so a bonus is a real bonus",
        "ends": (
            "A total past either end reads as the band at that end: 21 or more is a "
            "critical success, 0 or less a critical failure."
        ),
        "note": "There are no hidden difficulty numbers in this game. This table is all of them.",
        "bands": [
            {
                "range": str(low) if low == high else f"{low}-{high}",
                "outcome": name,
                "means": means,
            }
            for low, high, name, means in OUTCOMES
        ],
    }
