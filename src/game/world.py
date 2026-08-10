"""
Every room is a dictionary with exactly these six keys, so authoring a new one
means copying a room you like and changing the words:
    name          what the players call it
    inspiration   the bit of the Odyssey it is wearing
    description   what Oski sees standing in it
    features      things in view, for the narrator to reach for
    challenge     what makes this room hard, in one line
    exits         direction -> the key of the room it leads to
"""

WORLD = {
    "sather_gate": {
        "name": "Sather Gate",
        "inspiration": "The invocation, the part before the journey starts",
        "description": (
            "The gate stands open over the creek and nothing on the far side has noticed him yet. "
            "This is the threshold, and the last quiet Oski gets: Memorial Stadium is a long way "
            "east, at the mouth of the canyon, and every room between here and it wants something "
            "from him. Two ways out of here: north over the creek, which is the walk east, and "
            "south through the gate into Sproul, which is the wrong way and is where the noise "
            "is coming from. "
            "The rules are short enough to say at a gate. Oski does whatever the player says he "
            "does (there is no list of allowed actions and no wrong answer), and a single d20, "
            "rolled by the server and shown to everyone, decides how it went: 1 is a disaster, "
            "2-7 fails, 8-14 gets him what he asked for and charges him for it, 15-19 works, and "
            "20 works better than he meant it to. No hidden numbers, no character sheet, nothing "
            "to spend. Nothing is rolled at the gate. The only thing to do here is pick a way out."
        ),
        "features": [
            "the gate, open, with the whole campus behind it",
            "the outcome table, posted where the player can read it too",
            "one d20, which belongs to the server",
        ],
        "challenge": "Nothing yet. This room is the rules and the threshold. Read it, then move.",
        "exits": {"south": "sproul_plaza", "north": "strawberry_creek"},
    },
    "sproul_plaza": {
        "name": "Sproul Plaza",
        "inspiration": "The Sirens",
        "description": (
            "South of the gate, and the wrong way. Card tables line both sides of the walk "
            "from Sather Gate down to the steps. Every flyerer here has learned to land a "
            "pitch in the two seconds it takes to pass one, their voices carry further than "
            "voices should, and there is nothing at the far end of this plaza but Telegraph. "
            "The only way on is back north through the gate he came from."
        ),
        "features": [
            "a wall of card tables",
            "the Golden Bear statue",
            "auditions on the steps",
        ],
        "challenge": "The flyerers, whose pitches are impossible to walk past, in a plaza that is the wrong way.",
        "exits": {"north": "sather_gate"},
    },
    "strawberry_creek": {
        "name": "Strawberry Creek footbridge",
        "inspiration": "Scylla and Charybdis",
        "description": (
            "A few steps north of the gate the creek runs east to west across the whole front of "
            "campus, and the footbridge over it is narrow with no clean line across. Over the "
            "north rail a coast live oak has put out six low limbs that move more than wind "
            "explains. Under the south side, a storm drain takes the creek in, holds it, and "
            "gives it back."
        ),
        "features": [
            "six low limbs over the north rail",
            "the storm drain under the south side",
        ],
        "challenge": "A crossing with no clean line across it. Both sides of the bridge want something.",
        "exits": {"south": "sather_gate", "north": "main_stacks"},
    },
    "main_stacks": {
        "name": "Main Stacks",
        "inspiration": "The Lotus Eaters",
        "description": (
            "Four floors underground, dug in under the library plaza and half the Glade above it. "
            "No windows, no clocks, and a hum from the vents that sounds like weather. At every "
            "carrel sits a student who came in to look up one thing and no longer remembers what."
        ),
        "features": [
            "rows of carrels",
            "a cart of unshelved books",
            "someone asleep on an anthology",
        ],
        "challenge": "The hum, and the students who have forgotten why they came.",
        "exits": {
            "south": "strawberry_creek",
            "north": "memorial_glade",
            "east": "sather_tower",
        },
    },
    "memorial_glade": {
        "name": "Memorial Glade",
        "inspiration": "Calypso",
        "description": (
            "Up the stairs and out into open lawn, full sun, the Campanile framed off to the east "
            "exactly where a postcard would put it. Everyone here is horizontal. Nothing about "
            "this place is a threat, and that is the problem: there is no reason to get up, and "
            "the afternoon is very long."
        ),
        "features": [
            "a great deal of unhurried sunlight",
            "a blanket with room on it",
            "a path east, climbing",
        ],
        "challenge": "Nothing here is dangerous, which is why nobody leaves.",
        "exits": {"south": "main_stacks", "east": "greek_theatre"},
    },
    "greek_theatre": {
        "name": "Hearst Greek Theatre",
        "inspiration": "The Underworld",
        "description": (
            "East of the Glade the ground climbs into the hills, and the bowl is cut into the "
            "slope at the top of it. Every seat is full and every seat is empty. These are the "
            "shades of everyone who ever sat a final in this theatre, and they have been waiting "
            "a very long time for somebody to come down and ask them something."
        ),
        "features": [
            "sixty stone rows of shades",
            "a colonnade along the top",
            "a stage with nobody on it",
        ],
        "challenge": "The shades will answer anything he asks, at length, and forever.",
        "exits": {"west": "memorial_glade"},
    },
    "sather_tower": {
        "name": "Sather Tower",
        "inspiration": "Polyphemus",
        "description": (
            "The Campanile stops mid-carillon when he reaches the base of it. Three hundred feet up, "
            "the clock face is a single great eye, and it has the whole campus to look at and is "
            "looking at him."
        ),
        "features": [
            "the clock face, watching",
            "the carillon, stopped",
            "a very long shadow",
        ],
        "challenge": "The Eye of Sather Tower has him, and the shadow of the tower moves like a hand.",
        "exits": {
            "west": "main_stacks",
            "south": "crossroads",
            "east": "memorial_stadium",
        },
    },
    "crossroads": {
        "name": "Crossroads dining hall",
        "inspiration": "The Cattle of Helios",
        "description": (
            "South off the campus edge and downhill, out where the dorms start. The doors are "
            "propped open and the smell reaches the walkway. Everything is out: the grill, the "
            "pizza line, the soft serve. Nothing here is guarded and nothing here is his."
        ),
        "features": ["the grill", "the pizza line", "a tray rack nobody is watching"],
        "challenge": "Food that is not his, unguarded, and he has crossed half a campus.",
        "exits": {"north": "sather_tower"},
    },
    "memorial_stadium": {
        "name": "Memorial Stadium",
        "inspiration": "Ithaca",
        "description": (
            "The gates are open onto an empty bowl, and the seats go up on every side. Something has "
            "made itself at home at the fifty yard line. It has been here long enough to be "
            "comfortable, and it is delighted to see him."
        ),
        "features": ["an empty bowl of seats", "the fifty yard line", "the far tunnel"],
        "challenge": "The Stanford Tree, in a stadium that is not its stadium. This is the last room.",
        "exits": {"west": "sather_tower"},
    },
}
