# Oski's Odyssey


## Description

This is a teaching demonstration of how to build an MCP server, written as a game so
that the three MCP primitives have something real to do. The server is small enough to
read end to end in one sitting, and every capability in it is doing actual work rather
than standing in as an example.

The game: Oski has to get across the UC Berkeley campus, from Sather Gate in the west
to Memorial Stadium at the mouth of the canyon, and something is waiting for him at the
other end. Each one borrows an episode from Homer and dresses it as a place you could walk 
to on a Tuesday, so the trouble is familiar even when the setting is not.

The rules fit in a paragraph. There is no character sheet, no inventory, and no list of
allowed actions. The player says what Oski does, in their own words, and a single d20
rolled by the server decides how it went. Low is a disaster, the middle gets him what he
asked for and charges him something for it, high works, and the top of the range works
better than he meant it to. The outcome table is published by the server and the player
can read it, so there are no hidden difficulty numbers anywhere in the game.

The model plays the dungeon master and the server holds everything the dungeon master
should not be trusted to hold. That split is the lesson, and it maps onto the primitives:

* Tools, where the server acts. `move` walks Oski between rooms and `roll` resolves what
  he tried to do. The model calls them and has to live with what comes back, which is why
  the dice live here and not in the narration.
* Resources, where the server states facts. `world://location` for where he is standing,
  `world://quest_log` for everything that has happened this run, and `world://outcomes`
  for the table the dice are read against. Addressed by URI, read when wanted, changing
  nothing.
* Prompts, where the server suggests. `start_adventure` opens a fresh run and hands over
  the dungeon master's ground rules, so every player gets the same game on first run
  instead of pasting a system prompt that everyone trims differently. Nothing in a prompt
  can compel the model to follow it, and that gap between asking and enforcing is worth
  paying attention to.

Three servers are defined separately in `src/mcp_server/` and mounted onto one server in
`src/main.py`, which is also the pattern for splitting a larger server into files. The
game logic sits in `src/game/` and the MCP layer never reaches past it, so you can read
either half without the other.

## Prerequisites / Setup

1. Install [uv](https://github.com/astral-sh/uv)
2. Run `uv sync` to install dependencies
3. Optionally: Install an LLM harness, like Claude Code if you want to connect the server to test
4. Optionally: Install [node](https://nodejs.org/en/download/) if you want to run the MCP Inspector tool


## Getting Started

### Task 1: Read the codebase

Five minutes, reading only. Start at [src/main.py](src/main.py) and work outward.

```
src/
  main.py              entrypoint: mounts three sub servers onto one and runs it on :8000
  mcp_server/          the MCP layer, one file per primitive, no game rules anywhere
    tools.py           @tools.tool        move, roll
    resources.py       @resources.resource  world://location, world://quest_log, world://outcomes
    prompts.py         @prompts.prompt    start_adventure, describe_scene
  game/                the rules, with zero MCP imports
    __init__.py        re-exports, so everything else can just say `from game import state`
    config.py          three constants: the seed, the first room, the last one
    world.py           the map: every room a dictionary with the same six keys
    dice.py            parses a dice string, rolls it, bands a d20 into five outcomes
    game_state.py      the Game class and the single shared `state` instance
tests/
  test_game.py         the rules
  test_server.py       the MCP surface
start-mcp-server.sh    runs the server
start-mcp-inspector.sh attaches the MCP Inspector to the running server
.mcp.json              points a client at http://127.0.0.1:8000/mcp
```

The dependency arrow only points one way. `mcp_server` imports from `game`, and `game`
imports nothing from `mcp_server`, so the game does not know it is being served over MCP
and the MCP layer does not know the rules. Every function in `mcp_server` is a few lines:
call into the game, catch a `ValueError`, return a dictionary. When you add something
later, decide which side of that line it belongs on first.

Read the docstrings, not just the code. The one at the top of each file in `mcp_server`
says what that primitive is for and how much power it has, and the ones on the individual
functions are what the model itself reads when it decides whether to call something, which
makes them part of the implementation rather than commentary on it. Two things worth
noticing on the way through: `state` in [game_state.py](src/game/game_state.py) is a
single module level instance held in memory, so restarting the server restarts the game,
and `OUTCOMES` at the top of [dice.py](src/game/dice.py) is the entire rules system.


### Task 2: Create the server and start it

[src/main.py](src/main.py) has its imports and a `TODO` where the server used to be. Your
job is to create the server object and run it. Do not mount anything yet, that is the next
task, so leave the three imports alone even though nothing uses them so far.

1. Create the server. `FastMCP` takes a name, which is what clients display, so
   `server = FastMCP("Oski's Odyssey")` is all this line needs to be. Call the variable
   `server`, because [start-mcp-server.sh](start-mcp-server.sh) and the VS Code launch
   config both look for `src/main.py:server` by that name.
2. Run it when the file is executed directly. Add an `if __name__ == "__main__":` block
   that calls `server.run()`. It takes the transport and where to serve it:
   `transport="http"`, `host="127.0.0.1"`, `port=8000`, and `log_level="DEBUG"` while you
   are learning, because the debug log prints every request the client makes.
3. Start it with `./start-mcp-server.sh`. The script runs the server through the FastMCP
   CLI rather than executing the file, so it uses your `server` object and skips the
   `__main__` block entirely. Both paths are worth knowing about: the CLI is what the
   tooling uses, and the `__main__` block is what makes `uv run python src/main.py` work.

You should see FastMCP start up and report that it is listening. The endpoint is
`http://127.0.0.1:8000/mcp`, which is the URL already sitting in [.mcp.json](.mcp.json).
Stop it with Ctrl-C. 


## Task 3: Create a prompt, attach it to the server, and call it

[src/mcp_server/prompts.py](src/mcp_server/prompts.py) has `start_adventure` as a worked
example and a `TODO` under it. Write the second prompt, `describe_scene`, which describes
wherever Oski is standing right now. Read `start_adventure` first, since it is the same
shape as what you are about to write.

1. Declare it. A prompt is a function decorated with `@prompts.prompt` that returns a
   string. Give it the name `describe_scene` and a one line docstring, because the name and
   the docstring are what a client shows in its menu, and they are all a user has to go on
   when picking it.
2. Ask the game where Oski is. Call `state.look()`, which hands back `location`,
   `inspiration`, `description`, `features`, `challenge`, `exits`, and `at_the_goal`. Do
   not reach into `WORLD` yourself, and do not put any rules in this file. The prompt only
   formats what `look()` returned.
3. Build the text. Put the instruction first, since that is what the model acts on: three
   to five sentences, in the mock epic register, describing only and resolving nothing.
   Then list the facts under labels. `exits` is a dictionary of direction to room name, so
   join it into something readable rather than dropping a raw dictionary into the text.
4. Say when it matters. If `at_the_goal` is true, add a line telling the model this is the
   last room of the Odyssey. A prompt built from live state can notice things a fixed
   string cannot.
5. Mount it. In [src/main.py](src/main.py), call `server.mount(prompts)` after you create
   the server and before you run it. Defining a prompt does not publish it. Until it is
   mounted, it exists in a sub server that the running server has never heard of.
6. Call it. Restart with `./start-mcp-server.sh`, attach the Inspector with
   `./start-mcp-inspector.sh`, and open the Prompts tab. Both prompts should be listed now
   instead of nothing. Get `describe_scene` and read what comes back: it should be Sather
   Gate, because that is where a fresh game starts.


Two things to take away. First, a prompt is computed at call time, not stored. The text is
built fresh out of the live game every time somebody asks for it, so the model receives the
room Oski is actually in rather than a paragraph that was true when the server started.

Second, everything you just wrote is a suggestion. The tone, the sentence count, the
instruction not to resolve anything: the model can ignore all of it and nothing in the
protocol will stop it. That is what makes prompts the weakest of the three primitives.


## Task 4: Add two resources and read them by URI

[src/mcp_server/resources.py](src/mcp_server/resources.py) has `world://outcomes` as the
worked example and is missing the other two. Write both. A resource is the read only
primitive: it does not do anything and does not change anything, and it is addressed by a
URI instead of called by name, which is the difference to keep in mind while writing them.

1. Write `world://location`, where Oski is standing and what he can see from there.
   Decorate a function with `@resources.resource("world://location")`, give it a docstring,
   and return `state.look()`. That is the whole body. The game already assembles the view,
   and this file's job is to expose it, not to rebuild it.
2. Write `world://quest_log`, everything that has happened this run. Return the turn
   counter and the log entries together, something like
   `{"turn": state.turn, "entries": list(state.quest_log)}`. Wrap the log in `list()` so the
   caller gets a copy and cannot append to the game's own log through the resource. A
   resource that hands out a live mutable reference is a read that can turn into a write.
3. Pick the URI deliberately. The scheme and the path are yours to choose, and `world://`
   here groups the three reads that describe the world. It is a name in a namespace, so it
   should read like one.
4. Mount them. In [src/main.py](src/main.py), add `server.mount(resources)` alongside the
   prompts mount from Task 3. Same rule as before: defined is not published.
5. Read them. Restart the server, attach the Inspector, and open the Resources tab. All
   three URIs should be listed. Read `world://location` and you should get Sather Gate with
   its exits and its features. Read `world://quest_log` and you should get a single entry,
   the line the game writes for itself when it starts.

The thing to notice is what a resource cannot do. Nothing in this file changes the game:
`look()` reports, and the quest log is copied on the way out. That is the contract a client
is relying on when it decides it can read a resource freely without asking anyone first,
and a read that quietly changes state is exactly the bug this primitive exists to avoid.

Notice also that the model has to choose to read these. A resource sits at its URI and
waits. `world://outcomes` is the clearest case: the entire rules table is published, open to
the model and the player alike, and nothing at all forces anybody to go and look at it.

## Task 5: Add the tool that decides things

[src/mcp_server/tools.py](src/mcp_server/tools.py) has `move` as the worked example and a
`TODO` where `roll` belongs. This is the strongest of the three primitives: when the model
calls a tool the server does the thing and hands back a result, and the model has no vote
on what comes back. `roll` is the one thing in this game that decides anything, which is
why it lives here and not in a prompt.

1. Declare it. Decorate with `@tools.tool` and give it the signature
   `roll(dice: str = "1d20", action: str = "") -> dict`. The type hints are not decoration:
   FastMCP turns them into the tool's input schema, which is what the client validates a
   call against before it ever reaches your function.
2. Write the docstring as if the model is the only reader, because it is. Say what comes
   back, which is every die, the total, the outcome band, and what that band means. Point
   at `world://outcomes` for the full table. Say plainly that the `display` line is written
   for the player and must be shown before any narration, since a rule the model never
   reads is a rule that does not exist.
3. Keep the body thin. Call `state.roll(dice, action)` inside a `try`, and on `ValueError`
   return `error(exc)` the way `move` does. No dice logic in this file. The parsing, the
   rolling, and the banding all live in [dice.py](src/game/dice.py) already.
4. Understand why the failure comes back as a dictionary rather than an exception. A bad
   dice string is not a crash, it is something the model can recover from. It gets
   `{"error": "Could not read 'd' as dice. Try something like '1d20+3' or '2d6'."}`, reads
   it out in character, and carries on. Errors here are written to be spoken aloud.
5. Mount it. In [src/main.py](src/main.py), add `server.mount(tools)` next to the other
   two. All three primitives are now on the server, which is what the file looked like
   before you started.
6. Try it in the Inspector. Restart, open the Tools tab, and call `roll` with
   `dice="1d20"` and an `action` like `he ignores the flyerers`. Look at the `display`
   line, then read `world://quest_log` and find that same line in it. One call, two
   effects: you got a result back, and the game changed. That is the difference between a
   tool and a resource, visible in two clicks.

That is the whole argument for putting the dice in a tool. A prompt asks the model not to
invent a number and cannot stop it, a resource publishes the table and cannot make anyone
read it, and a tool simply returns the number and leaves nothing to decide. When you build
your own server, that is the question to ask about each capability: does this need to be
enforced, or is it enough to suggest it?


## Task 6: Hook it up to a harness and play

All three primitives are on the server, so it is a real MCP server now and the only thing
left is to point a model at it. The Inspector proved the wiring works. This proves the
thing actually plays.

1. Start the server and leave it running. `./start-mcp-server.sh` in its own terminal. The
   client connects over HTTP, so the server has to be up first, and everything below points
   at `http://127.0.0.1:8000/mcp`.
2. Connect your harness. [.mcp.json](.mcp.json) is already written for Claude Code: start
   `claude` in this directory, approve the project MCP server when it asks, and run `/mcp`
   to confirm it connected. Any client that speaks MCP over HTTP works just as well, and if
   you already have one you like, use that instead. There is nothing Claude Code specific
   in this server. It is one URL and three primitives.
3. Open the game. Prompts show up in the client as something you can pick by name, so run
   `start_adventure`. If your client does not surface prompts in a menu, ask the model to
   run the `start_adventure` prompt from the server and it will fetch it the same way.
4. Play. You are Oski. Say what he does in your own words, and there is no list of allowed
   actions, so make something up. The number comes before the story every time.

No harness at all? PyCharm's AI assistant has a free tier that can connect to MCP servers,
so that is worth a try, though the free tier changes and the experience varies, so your
mileage may vary. Failing that, you can still exercise every capability by hand in the
Inspector. You will be reading the game rather than playing it, but nothing about the
server goes untested.

While you play, notice what's happening. The dungeon master is improvising the prose and the server
is deciding the outcomes, and you can tell which is which by looking at the roll line.
Every roll you see came out of `roll` on the server, banded by a table you can read at
`world://outcomes`. Nothing about the story is checkable, and everything about the ruling
is.

Watch for the model going off the rails, too, because that is the most useful thing that
can happen here. If it narrates a success it never rolled for, or trims the roll line
because the prose reads better without it, you have just watched a prompt fail to enforce
something, live. Ask yourself what would have stopped it, and notice that the answer is
always to move the thing into a tool.


## Task 7 (optional): Add some custom features!

The server works now, so the rest is yours. Pick one thing below, or invent your own, and
build it end to end: the rules in `game/`, the surface in `mcp_server/`. Two questions
before you write anything, and they are the same two every time.
Which side of the line does this belong on, the game or the MCP layer? And which primitive
is it, something the server does, something the server states, or something the server
suggests?

Start small:

* A new room. Copy a room in [world.py](src/game/world.py), change the six keys, and wire
  its key into the `exits` of a room that already exists so there is a way in and a way
  back out. Pick your own campus building and your own episode of the Odyssey to hang on
  it. No new code, and the whole server picks it up.
* A better roll. `roll` already accepts `1d20+3`, but nothing ever passes a bonus. Give the
  model a reason to: a room that is harder or easier than the others, or an advantage Oski
  earns for doing something clever. Decide whether the bonus is the model's to choose or
  the server's to apply, because that choice is the entire lesson repeated at small scale.
* A resource nobody asked for. `world://map` listing every room and how they connect, or
  `world://oski` for whatever you decide the player should be able to check. Resources are
  cheap to add and cost nothing when nobody reads them.

Then the bigger ones:

Inventory. Oski picks things up and they matter later. Add a container to `Game` in
[game_state.py](src/game/game_state.py), plus methods to take and drop and use. Expose it
as `world://inventory` so the model can check what he is carrying, and add a `take` tool so
picking something up is a decision the server records rather than a claim the narration
makes. The interesting design question is what carrying something actually does. A stick
that only appears in prose is set dressing. A stick that turns into a bonus on the next
roll is a rule, and rules live in `game/`.

Enemies. Something in a room that pushes back. Give a room an obstacle with a name and a
few properties, and decide how a d20 resolves against it: does a `failure` cost Oski a turn,
send him back a room, take something out of his inventory? Add a `fight` or `evade` tool
that runs the exchange and returns what happened, so the model narrates a defeat it did not
choose. That is the same reason the dice are already in a tool.

An ending. Right now reaching the stadium sets `at_the_goal` and nothing else happens. Give
the last room a real resolution: a check that has to be passed, a tally of what Oski
gathered on the way, a quest log that reads back as a story. The game has kept every roll
since turn zero, so the material is already there.

Whatever you build, two habits are worth keeping. Put the rule in `game/` and the surface
in `mcp_server/`, so the game stays playable without a model attached and checkable without
a client. And write the docstring first, since it is the interface the model actually sees,
and a capability nobody can tell when to use is a capability nobody uses.
