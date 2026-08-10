"""TOOLS — the server acts.

The strongest of the three primitives. When the model calls a tool, the server
does the thing and hands back a result. The model does not get a vote: it can
only accept what came back.

There is no game logic in this file. Every function here calls into `game/`,
turns a failure into an `error` dict, and returns a plain dictionary.
"""

from fastmcp import FastMCP

from game import state

tools = FastMCP("Oski's Odyssey tools")


def error(exc):
    """Turn a failure into a dictionary instead of letting it raise.

    Students read these strings out of the transcript, so they are worth
    writing carefully.
    """
    return {"error": str(exc)}


@tools.tool
def move(direction: str) -> dict:
    """Move one room: north, south, east, or west.

    Returns what Oski can see from the new room. Read `world://location` first
    if you are not sure which exits this room has — inventing one is an error.

    This is also how the game opens. Sather Gate is a room like any other one:
    read it to the player, ask which way they want to go, and move. Do not roll
    at the gate — there is nothing there to roll for.
    """
    try:
        return state.move(direction)
    except ValueError as exc:
        return error(exc)


@tools.tool
def roll(dice: str = "1d20", action: str = "") -> dict:
    """Roll the dice, and find out how the story goes.

    Comes back with every die, the total, and the outcome band the total landed
    in — critical failure, failure, mixed success, success, critical success —
    plus what that band means for the scene. Read `world://outcomes` for the
    whole table.

    The `display` field is one line written for the player to read. Show it
    before you narrate, every time.
    """
    try:
        return state.roll(dice, action)
    except ValueError as exc:
        return error(exc)
