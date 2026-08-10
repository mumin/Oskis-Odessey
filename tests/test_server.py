"""Tests for the MCP surface, driven through a real client.

`Client(server)` speaks the real protocol without needing a port or a
subprocess, so these take the same path a student's client takes.
"""

import json

import pytest
from fastmcp import Client

import game
from main import server


@pytest.fixture(autouse=True)
def fresh_game():
    """main.py holds one game. Start each test from a clean one."""
    game.state.reset()


@pytest.fixture
async def client():
    async with Client(server) as connected:
        yield connected


async def call_tool(client, name, arguments):
    """Call a tool and hand back the dictionary it returned."""
    return (await client.call_tool(name, arguments)).data


async def read_resource(client, uri):
    contents = await client.read_resource(uri)
    return json.loads(contents[0].text)


# ==========================================================================
# What the server offers
# ==========================================================================


async def test_the_one_tool_and_the_exercise(client):
    names = {tool.name for tool in await client.list_tools()}
    assert names == {"roll", "move"}


async def test_the_resources(client):
    uris = {str(resource.uri) for resource in await client.list_resources()}
    assert uris == {
        "world://location",
        "world://quest_log",
        "world://outcomes",  # the "a resource of your own" exercise
    }


async def test_the_two_prompts(client):
    names = {prompt.name for prompt in await client.list_prompts()}
    assert names == {"start_adventure", "describe_scene"}


async def test_every_tool_explains_itself(client):
    """The docstring is all the model reads before deciding to call it."""
    for tool in await client.list_tools():
        assert tool.description
        assert len(tool.description) > 40


# ==========================================================================
# Tools compel
# ==========================================================================


async def test_roll_hands_back_the_dice_it_rolled(client):
    result = await call_tool(client, "roll", {"dice": "1d20+3"})
    assert result["total"] == result["rolls"][0] + 3


async def test_roll_bands_the_d20_and_says_what_it_means(client):
    result = await call_tool(client, "roll", {"dice": "1d20", "action": "he crosses the bridge"})
    assert result["outcome"] in {
        "critical failure", "failure", "mixed success", "success", "critical success"
    }
    assert result["means"]


async def test_roll_hands_back_a_line_written_for_the_player(client):
    """The whole rewrite in one assertion: the player gets to see the number."""
    result = await call_tool(client, "roll", {"dice": "1d20", "action": "he vaults the turnstile"})
    assert "he vaults the turnstile" in result["display"]
    assert str(result["total"]) in result["display"]
    assert result["outcome"].upper() in result["display"]


async def test_roll_defaults_to_a_d20(client):
    assert (await call_tool(client, "roll", {}))["dice"] == "1d20"


async def test_move_goes_somewhere_and_says_what_is_there(client):
    """Also the opening move: the game starts at the gate, and `move` leaves it."""
    result = await call_tool(client, "move", {"direction": "south"})
    assert result["moved"] is True
    assert result["location"] == "Sproul Plaza"
    assert "outcome" not in result


@pytest.mark.parametrize(
    "tool,arguments",
    [
        ("roll", {"dice": "twenty"}),
        ("roll", {"dice": "1d0"}),
        ("move", {"direction": "up"}),
    ],
)
async def test_bad_input_comes_back_as_an_error_dict(client, tool, arguments):
    """Failures are dictionaries with an `error` key, never exceptions, and
    every message is a sentence a DM can read out loud."""
    result = await call_tool(client, tool, arguments)
    assert "error" in result
    assert result["error"].endswith(".")
    assert "Traceback" not in result["error"]


# ==========================================================================
# Resources inform
# ==========================================================================


async def test_the_location_resource_follows_the_game(client):
    assert (await read_resource(client, "world://location"))["location"] == "Sather Gate"

    await call_tool(client, "move", {"direction": "south"})

    assert (await read_resource(client, "world://location"))["location"] == "Sproul Plaza"


async def test_the_outcomes_resource_is_the_table_the_dice_are_read_with(client):
    """The exercise resource: the ruling the model would otherwise invent."""
    table = await read_resource(client, "world://outcomes")
    assert [band["outcome"] for band in table["bands"]] == [
        "critical failure", "failure", "mixed success", "success", "critical success"
    ]
    assert table["bands"][0]["range"] == "1"
    assert table["bands"][2]["range"] == "8-14"


async def test_the_table_says_what_a_bonus_past_the_end_does(client):
    """The bands stop at 20 and a total does not. The resource has to say so."""
    table = await read_resource(client, "world://outcomes")
    assert "21" in table["ends"]
    assert "critical success" in table["ends"]


@pytest.mark.parametrize("dice", ["1d20", "1d20+3", "1d20-3"])
async def test_a_roll_agrees_with_the_published_table(client, dice):
    """A ruling nobody can check is not a ruling — bonus, penalty, or neither."""
    table = await read_resource(client, "world://outcomes")
    result = await call_tool(client, "roll", {"dice": dice})
    band = next(b for b in table["bands"] if b["outcome"] == result["outcome"])
    low, _, high = band["range"].partition("-")
    # The end bands absorb anything past them, which is the rule in `ends`.
    landed = max(1, min(20, result["total"]))
    assert int(low) <= landed <= int(high or low)


async def test_the_quest_log_reads_back_every_roll(client):
    await call_tool(client, "roll", {"dice": "1d20", "action": "he ignores the flyerers"})
    await call_tool(client, "move", {"direction": "south"})

    log = await read_resource(client, "world://quest_log")
    assert any("he ignores the flyerers" in entry for entry in log["entries"])
    assert any("Sproul Plaza" in entry for entry in log["entries"])


# ==========================================================================
# Prompts suggest
# ==========================================================================


async def test_start_adventure_carries_the_ground_rules(client):
    text = (await client.get_prompt("start_adventure")).messages[0].content.text
    assert "Never narrate an outcome you did not get from `roll`" in text
    assert "Show every roll" in text
    assert "The dice belong to the server" in text


async def test_start_adventure_starts_the_game_over(client):
    game.state.location = "memorial_stadium"
    await call_tool(client, "roll", {"dice": "1d20"})

    await client.get_prompt("start_adventure")

    assert game.state.location == game.START
    assert game.state.turn == 0


async def test_describe_scene_changes_as_oski_moves(client):
    """A prompt built from the game as it is now, not a fixed piece of text."""
    at_the_gate = (await client.get_prompt("describe_scene")).messages[0].content.text
    assert "Sather Gate" in at_the_gate

    game.state.location = "sather_tower"
    at_the_tower = (await client.get_prompt("describe_scene")).messages[0].content.text

    assert "Sather Tower" in at_the_tower
    assert at_the_tower != at_the_gate


async def test_describe_scene_names_the_last_room_as_the_last_room(client):
    game.state.location = game.GOAL
    text = (await client.get_prompt("describe_scene")).messages[0].content.text
    assert "Stanford Tree" in text
    assert "last room" in text
