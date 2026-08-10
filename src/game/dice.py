"""Dice, and what a number means.

Two jobs. `roll_dice` rolls and reports every die. `read_outcome` turns a d20
into one of five outcomes, which is the whole rules system: the model asks for a
roll, reads the band, and narrates what the band says happened.
"""

# ==========================================================================
# What a d20 means
#
# Read on the TOTAL, not the bare die, so "1d20+2" is a real bonus. A bonus can carry a total past 20,
# and a penalty below 1; either way it reads as the band at that end, which is published alongside the
# table at `world://outcomes` so it is checkable too. More info: https://en.wikipedia.org/wiki/D20_System
# ==========================================================================

OUTCOMES = (
    (1, 1, "critical failure", "It goes wrong, and it takes something else with it."),
    (
        2,
        7,
        "failure",
        "It does not work, and whatever he was up against gets the better of it.",
    ),
    (
        8,
        14,
        "mixed success",
        "He gets what he wanted and it costs him something. Say what it cost.",
    ),
    (15, 19, "success", "It works, the way he meant it to."),
    (
        20,
        20,
        "critical success",
        "It works better than he meant it to. Give him something extra.",
    ),
)


def read_outcome(total):
    """Which band a total lands in. Returns (name, what it means).

    Totals past either end are pulled back to it: 21 is a critical success, 0 a
    critical failure. Nothing raises, and no total falls off the table.
    """
    total = max(1, min(20, total))
    for low, high, name, means in OUTCOMES:
        if low <= total <= high:
            return name, means
    raise AssertionError("the bands must cover 1 through 20")


def roll_dice(dice, rng):
    """Roll a dice string and report each die, not just the total.

    A single d20 also comes back with its outcome band, because that is the
    roll the game is actually played on. Anything else — 2d6, 3d8+1 — is just
    dice, and the model can do what it likes with the number.
    """
    count, sides, modifier = parse_dice(dice)
    rolls = [rng.randint(1, sides) for _ in range(count)]
    result = {
        "dice": dice.strip(),
        "rolls": rolls,
        "modifier": modifier,
        "total": sum(rolls) + modifier,
    }
    if count == 1 and sides == 20:
        result["outcome"], result["means"] = read_outcome(result["total"])
    return result


def format_roll(result, action=""):
    """One line the player can read, showing the dice and what they mean."""
    line = f"🎲 {result['dice']} → {result['rolls']}"
    if result["modifier"]:
        line += f" {result['modifier']:+d}"
    line += f" = {result['total']}"
    if "outcome" in result:
        line += f" — {result['outcome'].upper()}: {result['means']}"
    action = str(action).strip()
    return f"{action} — {line}" if action else line


def parse_dice(dice):
    """Split a dice string like "1d20+3" into its three parts.

    Returns (how many dice, how many sides, what to add).
    Accepts "d20", "2d6", "1d8-1", and spaces anywhere.
    """
    try:
        text = dice.lower().replace(" ", "")

        modifier = 0
        if "+" in text:
            text, _, extra = text.partition("+")
            modifier = int(extra)
        elif "-" in text:
            text, _, extra = text.partition("-")
            modifier = -int(extra)

        count_text, _, sides_text = text.partition("d")
        count = int(count_text) if count_text else 1
        sides = int(sides_text)
    except AttributeError, ValueError:
        raise ValueError(
            f"Could not read {dice!r} as dice. Try something like '1d20+3' or '2d6'."
        ) from None

    if not 1 <= count <= 100:
        raise ValueError(f"Roll between 1 and 100 dice at a time, not {count}.")
    if not 2 <= sides <= 1000:
        raise ValueError(f"A die needs between 2 and 1000 sides, not {sides}.")

    return count, sides, modifier
