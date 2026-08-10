"""Tests for the dice, the map, and the state — no MCP anywhere in this file.

These cover the rules the workshop leans on, and there are not many of them any
more. If you author a new room, run these: `test_every_room_has_the_same_keys`
will tell you if you got the shape wrong.

    uv run pytest
"""

import random
import re

import pytest

from game import (
    GOAL,
    OUTCOMES,
    START,
    WORLD,
    Game,
    format_roll,
    parse_dice,
    read_outcome,
    roll_dice,
)


class FixedDie:
    """A fake set of dice whose d20 always comes up the same.

    Handed to a game, it makes a test that would otherwise depend on luck
    certain: `odyssey.rng = FixedDie(20)` means the next roll is a crit.
    """

    def __init__(self, value):
        self.value = value

    def randint(self, low, high):
        if high == 20:
            return self.value
        return random.randint(low, high)


@pytest.fixture
def odyssey():
    """A fresh game, at Sather Gate, on the workshop's seed."""
    return Game()


# ==========================================================================
# Dice
# ==========================================================================


def test_parse_dice_reads_the_usual_shapes():
    assert parse_dice("1d20+3") == (1, 20, 3)
    assert parse_dice("d20") == (1, 20, 0)
    assert parse_dice("2d6") == (2, 6, 0)
    assert parse_dice("1d8-1") == (1, 8, -1)
    assert parse_dice(" 3 d 10 + 2 ") == (3, 10, 2)


@pytest.mark.parametrize("bad", ["", "twenty", "20", "1d20+", "1d0", "0d6", "1d20+3+1", None])
def test_parse_dice_refuses_everything_else(bad):
    with pytest.raises(ValueError):
        parse_dice(bad)


def test_roll_dice_reports_every_die_not_just_the_total():
    result = roll_dice("3d6+2", random.Random(1))
    assert len(result["rolls"]) == 3
    assert all(1 <= die <= 6 for die in result["rolls"])
    assert result["total"] == sum(result["rolls"]) + 2


def test_the_same_seed_rolls_the_same_dice():
    """This is what makes the demo rehearsable."""
    first = Game()
    second = Game()
    assert [first.roll()["total"] for _ in range(20)] == [
        second.roll()["total"] for _ in range(20)
    ]


def test_a_different_seed_is_a_different_game():
    first = Game(seed=1)
    second = Game(seed=2)
    assert [first.roll()["total"] for _ in range(20)] != [
        second.roll()["total"] for _ in range(20)
    ]


# ==========================================================================
# The outcome bands — the whole rules system
# ==========================================================================


def test_the_bands_cover_every_total_with_no_gaps_and_no_overlaps():
    """Author a new band by editing the table. This catches a hole in it."""
    covered = [total for low, high, _, _ in OUTCOMES for total in range(low, high + 1)]
    assert sorted(covered) == list(range(1, 21))
    assert len(covered) == len(set(covered))


@pytest.mark.parametrize(
    "total,expected",
    [
        (1, "critical failure"),
        (2, "failure"),
        (7, "failure"),
        (8, "mixed success"),
        (14, "mixed success"),
        (15, "success"),
        (19, "success"),
        (20, "critical success"),
    ],
)
def test_a_total_lands_where_the_table_says_it_does(total, expected):
    assert read_outcome(total)[0] == expected


def test_totals_off_either_end_still_get_a_band():
    """A big enough bonus is a crit, and nothing raises."""
    assert read_outcome(25)[0] == "critical success"
    assert read_outcome(-3)[0] == "critical failure"


def test_every_band_says_what_it_means():
    for _, _, name, means in OUTCOMES:
        assert means.endswith(".")
        assert len(means) > 20, f"{name} needs to tell the model what to do"


def test_a_d20_comes_back_banded(odyssey):
    result = odyssey.roll("1d20")
    assert result["outcome"] == read_outcome(result["total"])[0]
    assert result["means"]


def test_a_bonus_moves_the_band(odyssey):
    odyssey.rng = FixedDie(7)
    assert odyssey.roll("1d20")["outcome"] == "failure"
    assert odyssey.roll("1d20+1")["outcome"] == "mixed success"


def test_anything_that_is_not_a_d20_is_just_dice(odyssey):
    """2d6 has no band. Only the roll the game is played on gets a ruling."""
    result = odyssey.roll("2d6")
    assert "outcome" not in result
    assert "means" not in result


# ==========================================================================
# The player sees the roll — the reason any of this is here
# ==========================================================================


def test_the_display_line_shows_the_dice_and_what_they_mean(odyssey):
    odyssey.rng = FixedDie(20)
    display = odyssey.roll("1d20", "Oski vaults the turnstile")["display"]
    assert "Oski vaults the turnstile" in display
    assert "[20]" in display
    assert "CRITICAL SUCCESS" in display


def test_the_display_line_shows_a_bonus_it_applied():
    assert "+3" in format_roll(roll_dice("1d20+3", random.Random(1)))


def test_a_roll_with_no_action_still_reads(odyssey):
    assert odyssey.roll("2d6")["display"].startswith("🎲")


def test_the_number_is_never_hidden_from_the_player(odyssey):
    """Every field the model gets, the player can be shown."""
    result = odyssey.roll("1d20", "he tries the door")
    assert str(result["total"]) in result["display"]
    assert "dc" not in str(result).lower()


def test_every_roll_lands_in_the_quest_log(odyssey):
    odyssey.roll("1d20", "he reads the flyer")
    assert any("he reads the flyer" in entry for entry in odyssey.quest_log)


# ==========================================================================
# The map
# ==========================================================================


def test_every_exit_leads_to_a_room_that_exists():
    for key, room in WORLD.items():
        for direction, destination in room["exits"].items():
            assert destination in WORLD, f"{key} goes {direction} to nowhere"


def test_exits_lead_back_the_way_they_came():
    opposite = {"north": "south", "south": "north", "east": "west", "west": "east"}
    for key, room in WORLD.items():
        for direction, destination in room["exits"].items():
            assert WORLD[destination]["exits"].get(opposite[direction]) == key


def test_every_room_can_be_reached_from_the_start():
    seen = {START}
    todo = [START]
    while todo:
        for destination in WORLD[todo.pop()]["exits"].values():
            if destination not in seen:
                seen.add(destination)
                todo.append(destination)
    assert seen == set(WORLD)


def test_every_room_has_the_same_keys():
    """Author a new room by copying an old one. This catches a typo in the copy."""
    for key, room in WORLD.items():
        assert set(room) == {
            "name", "inspiration", "description", "features", "challenge", "exits"
        }, f"{key} is the wrong shape"


def test_no_room_hides_a_number_from_anyone():
    """The map is scenery now. If a dc turns up in here, the rewrite leaked.

    Not just as a key — `test_every_room_has_the_same_keys` already makes that
    impossible. A difficulty written into the prose of a challenge or a feature
    is the leak that could actually happen, so read the words too.
    """
    difficulty = re.compile(r"\b(dc|difficulty|save|modifier)\b", re.IGNORECASE)
    for key, room in WORLD.items():
        words = " ".join([room["name"], room["inspiration"], room["description"],
                          room["challenge"], *room["features"]])
        found = difficulty.search(words)
        assert not found, f"{key} is keeping a secret number: {found.group(0)!r}"


# ==========================================================================
# The gate — the one room with nothing to resolve
# ==========================================================================


def test_the_game_starts_at_the_gate(odyssey):
    assert odyssey.location == "sather_gate"
    assert odyssey.look()["location"] == "Sather Gate"


def test_the_gate_carries_the_rules_and_says_what_to_expect():
    """The setup room is a room, so it has to say the setup out loud."""
    gate = WORLD["sather_gate"]
    assert "Memorial Stadium" in gate["description"]
    assert "d20" in gate["description"]
    assert "way out" in gate["description"]


def test_the_gate_is_a_room_like_any_other_one(odyssey):
    """Both ways out of the gate are `move`, the same as everywhere else.

    South is Sproul and the wrong way, north is the creek and the walk east.
    The game does not pick for the player.
    """
    assert odyssey.look()["exits"] == {
        "south": "Sproul Plaza",
        "north": "Strawberry Creek footbridge",
    }

    view = odyssey.move("south")
    assert view["direction"] == "south"
    assert view["location"] == "Sproul Plaza"


def test_leaving_the_gate_needs_no_dice(odyssey):
    """No roll, no band, no number — walking out of the gate just happens."""
    view = odyssey.move("north")
    assert view["moved"] is True
    assert view["location"] == "Strawberry Creek footbridge"
    assert "outcome" not in view
    assert odyssey.rng.getstate() == random.Random(odyssey.seed).getstate()


def test_a_bad_roll_at_the_gate_does_not_hold_him_there(odyssey):
    """Whatever the dice say here, he still walks out. Nothing gates the gate."""
    odyssey.rng = FixedDie(1)
    assert odyssey.roll("1d20", "he hesitates")["outcome"] == "critical failure"
    assert odyssey.move("south")["location"] == "Sproul Plaza"


def test_the_gate_is_reachable_again_but_never_the_goal(odyssey):
    """He can walk back to it. It is still only a doorway."""
    odyssey.move("south")
    assert odyssey.move("north")["location"] == "Sather Gate"
    assert odyssey.look()["at_the_goal"] is False


# ==========================================================================
# Moving, looking, and starting over
# ==========================================================================


def test_look_says_what_is_here_and_where_it_goes(odyssey):
    view = odyssey.look()
    assert view["location"] == "Sather Gate"
    assert view["exits"] == {"south": "Sproul Plaza", "north": "Strawberry Creek footbridge"}
    assert view["challenge"]
    assert view["at_the_goal"] is False


def test_moving_goes_somewhere(odyssey):
    view = odyssey.move("south")
    assert view["moved"] is True
    assert view["location"] == "Sproul Plaza"
    assert view["first_visit"] is True


def test_moving_somewhere_that_is_not_there_is_an_error(odyssey):
    with pytest.raises(ValueError):
        odyssey.move("up")


def test_nothing_holds_oski_in_a_room(odyssey):
    """The old game blocked exits. This one lets the story do that."""
    assert odyssey.move("south")["moved"] is True
    assert odyssey.move("north")["moved"] is True


def test_there_is_no_character_sheet(odyssey):
    """Oski is a name in the prose now. Nothing about him is tracked."""
    assert not hasattr(odyssey, "sheet")
    assert not hasattr(odyssey, "oski")


def test_one_game_does_not_damage_the_next(odyssey):
    """The map every game reads from is never written to."""
    odyssey.move("south")
    assert Game().location == START
    assert WORLD["sproul_plaza"]["exits"] == {"north": "sather_gate"}


def test_the_quest_log_records_the_run(odyssey):
    odyssey.move("south")
    assert any("Sproul Plaza" in entry for entry in odyssey.quest_log)


def test_reset_puts_everything_back(odyssey):
    odyssey.move("south")
    odyssey.roll("1d20", "he keeps going")

    odyssey.reset()

    assert odyssey.location == START
    assert odyssey.turn == 0
    assert odyssey.visited == {START}
    assert len(odyssey.quest_log) == 1


def test_a_whole_run_from_the_gate_to_the_stadium(odyssey):
    """The happy path. Every room, both side trips, and no way to be stopped."""
    for direction in ("south", "north", "north", "north", "north", "east", "west",
                      "south", "east", "south", "north", "east"):
        odyssey.move(direction)

    assert odyssey.location == GOAL
    assert odyssey.look()["at_the_goal"] is True
    assert odyssey.visited == set(WORLD)


# ==========================================================================
# The student exercise — the roll the MCP tool reaches for
# ==========================================================================


def test_rolling_goes_through_the_one_shared_game():
    """`tools.py` rolls on this exact object. Nothing wraps it."""
    from game import state

    state.reset()
    result = state.roll("1d20", "he shouts at the Tree")
    assert result["outcome"]
    assert "he shouts at the Tree" in result["display"]
    assert state.turn == 1


def test_a_roll_defaults_to_the_die_the_game_is_played_on():
    from game import state

    state.reset()
    assert state.roll()["dice"] == "1d20"


def test_the_game_exports_no_module_level_roll():
    """The tool calls the method on `state`. A second door would be a second game."""
    import game

    assert not hasattr(game, "roll")
    assert "roll" not in game.__all__
