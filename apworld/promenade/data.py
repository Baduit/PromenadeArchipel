"""
Static game data for Promenade.

Sources (see docs/research.md):
- Cog ids / names: DataController.InitializeDataController + English localization (COG_<ZONE>_<i>).
- Elevator floors, floor doors, power-up portals, arcade <-> boss zone: scene data of Hub2 (the Great Elevator).
- Location requirements: ported from the first prototype (old promenade_develop branch), corrected where the
  game data disagreed. Anything marked VERIFY is a best guess that still needs an in-game check; guesses are
  always on the *strict* side so a seed can never ask for something impossible.

Requirement mini-language (tuple = AND of its tokens):
  "Hook", "Bag", "<Colour> Octopus"  -> AP items
  "Hook|Bag"                        -> OR of items
  "Bag|<SKILL_GLITCH>"              -> Bag in logic, but doable without it by very skilled players: the trackers
                                       (Universal Tracker) show it as a possible sequence break
  "@<Region name>"                  -> that region must be reachable
  "#<Event name>"                   -> event item (e.g. a boss defeated)
  "$<n>"                            -> at least n cog pieces (a full cog is worth 3)
  CARRIED[...] keys                 -> a carried object; expands to its source requirements

Entrance vs location requirements:
  An entrance requirement is what you need to go through that door. A location requirement is what you need to
  get the cog once you are in its region, assuming you could have arrived through *any* door. Never drop a
  location requirement because the usual entrance already asks for it: with entrance randomization that
  entrance may lead somewhere else (e.g. the Aerial amble cogs need the Hook even if the Ridge ramble summit
  stops being the way in).
"""
from __future__ import annotations

from enum import IntEnum
from typing import NamedTuple


# Never in the item pool, so it is never in logic. Universal Tracker collects it (PromenadeWorld.glitches_item_name)
# to show what skilled players can already reach.
SKILL_GLITCH = "Skilled play"


class Zone(IntEnum):
    """Mirror of DataController.Zone in the game (values must match)."""
    HUB0 = 0
    HUB1 = 1
    HUB2 = 2
    BEACH = 3
    SPACE = 4
    THE_GARDEN = 5
    TREE_HOUSES = 6
    MAYA_LAND = 7
    MOLE_TUNNELS = 8
    MOUNTAIN = 9
    FLYING_SHIP = 10
    FROZEN_LAND = 11
    SPOOKY_HOTEL = 12
    ULTIMATE_TRIAL = 13


# Name shown in the in-game book for each zone (used as location name prefix).
ZONE_BOOK_NAME: dict[Zone, str] = {
    Zone.HUB0: "Great Elevator 1",
    Zone.HUB1: "Great Elevator 2",
    Zone.HUB2: "Great Elevator 3",
    Zone.BEACH: "Sandy stroll",
    Zone.SPACE: "Cosmic cruise",
    Zone.THE_GARDEN: "Verdant voyage",
    Zone.TREE_HOUSES: "Canopy clamber",
    Zone.MAYA_LAND: "Jungle jaunt",
    Zone.MOLE_TUNNELS: "Grotto gallivant",
    Zone.MOUNTAIN: "Ridge ramble",
    Zone.FLYING_SHIP: "Aerial amble",
    Zone.FROZEN_LAND: "Frosty footpath",
    Zone.SPOOKY_HOTEL: "Troublesome tour",
    Zone.ULTIMATE_TRIAL: "Ultimate trials",
}

# Cog ids that are a full cog (worth 3 pieces) instead of a single piece.
FULL_COGS: set[tuple[Zone, int]] = {
    (Zone.MOLE_TUNNELS, 9),
    (Zone.SPOOKY_HOTEL, 7),
    (Zone.ULTIMATE_TRIAL, 0),
    (Zone.ULTIMATE_TRIAL, 1),
    (Zone.ULTIMATE_TRIAL, 2),
}

# ---------------------------------------------------------------------------------------------------------------------
# Regions
# ---------------------------------------------------------------------------------------------------------------------
MENU = "Menu"
CAVE = "The Cave"
ELEVATOR = [f"Great Elevator {i}" for i in range(8)]  # floors 0..7 (floor 7 = top, final boss)
ULTIMATE = "Ultimate trials"

SANDY, COSMIC, VERDANT, CANOPY, JUNGLE, GROTTO, RIDGE, AERIAL, FROSTY, TROUBLESOME = (
    "Sandy stroll", "Cosmic cruise", "Verdant voyage", "Canopy clamber", "Jungle jaunt",
    "Grotto gallivant", "Ridge ramble", "Aerial amble", "Frosty footpath", "Troublesome tour",
)

# Boss lairs: region name, boss event name, zone of the boss cog, PoulpLiberation scene index.
class Lair(NamedTuple):
    region: str
    boss_event: str
    zone: Zone
    liberation_index: int
    octopus: str  # AP item that unlocks the arcade this boss unlocks in vanilla


LAIRS: list[Lair] = [
    Lair("Elder King's lair", "Elder King defeated", Zone.SPACE, 0, "Orange Octopus"),
    Lair("Golem's lair", "Golem defeated", Zone.THE_GARDEN, 1, "Yellow Octopus"),
    Lair("Masked Demon's lair", "Masked Demon defeated", Zone.MAYA_LAND, 2, "Blue Octopus"),
    Lair("Mr Boss's lair", "Mr Boss defeated", Zone.FLYING_SHIP, 3, "Green Octopus"),
    Lair("Comedian's lair", "Comedian defeated", Zone.SPOOKY_HOTEL, 4, "Pink Octopus"),
]
LAIR_BY_ZONE = {lair.zone: lair for lair in LAIRS}

# Trials (side rooms) and arcades: region name -> (parent region, entrance requirement)
TRIALS: dict[str, tuple[str, tuple[str, ...]]] = {
    "Swift movement expertise": (ELEVATOR[1], ("Hook|Bag",)),
    "Slinghop expertise": (ELEVATOR[3], ("Hook",)),
    "The trial of the experts": (ELEVATOR[3], ("Bomb",)),
    "The trial of the cannons": (SANDY, ()),
    "The trial of the rockets": (COSMIC, ("Hook",)),
    "The trial of the thorns": (VERDANT, ("Hook", )),
    "The trial of the ziplines": (CANOPY, ("Hook",)),
    "The trial of the chimpanzips": (JUNGLE, ("Hook",)),
    "The trial of the spitty-plants": (GROTTO, ()),
    "The trial of vertiginous heights": (RIDGE, ("Hook",)),
    "The trial of the paper plane": (AERIAL, ("Hook",)),
    "The trial of the snowballs": (FROSTY, ("Bag",)),
}

# Arcade cabinets on the elevator. In vanilla each one lights up when the matching boss is beaten
# (HolyPoulp_NearArcade.zone); in the randomizer it needs the matching Octopus item instead.
ARCADES: dict[str, tuple[str, str]] = {
    "OctoRetro: Tennis": (ELEVATOR[1], "Orange Octopus"),
    "OctoRetro: The invaders": (ELEVATOR[3], "Yellow Octopus"),
    "OctoRetro: Brick break": (ELEVATOR[4], "Blue Octopus"),
    "OctoRetro: Bubble Pop": (ELEVATOR[5], "Green Octopus"),
    "OctoRetro: Basketball": (ELEVATOR[6], "Pink Octopus"),
}

# Cumulative full cogs needed to leave floor i upwards (machineInfos[0..6].nbCogRequired = 1,1,3,7,7,7,7).
ELEVATOR_COGS_CUMULATIVE = [1, 2, 5, 12, 19, 26, 33]
# Ultimate zone machines (machineInfos[7..8] = 26, 1) -> 60 cogs = 180 pieces in total.
ULTIMATE_PIECES = 180


class EntranceData(NamedTuple):
    start: str
    end: str
    requirement: tuple[str, ...] = ()
    name: str = ""  # defaults to "start -> end"; doors use their own name (needed by the entrance randomizer)

    @property
    def entrance_name(self) -> str:
        return self.name or f"{self.start} -> {self.end}"


# ---------------------------------------------------------------------------------------------------------------------
# Doors (room randomization)
# ---------------------------------------------------------------------------------------------------------------------
# A door is a pair of teleports: the outer side (on the elevator or in a world) and the inner side (in the world,
# trial or lair, leading back out). Room randomization reconnects outer sides to inner sides, two-way.
# Game-design transitions stay vanilla: elevator floors, the intro cave, the spaceship (Sandy <-> Cosmic, and the
# Cosmic trial and Elder King's lair, which are reached by flying, not through a door), the world -> sub-world links,
# arcades, power-up sanctuaries and the Ultimate zone. The Masked Demon's lair stays vanilla too: its rooms are the
# maze pieces placed in Jungle jaunt (MazeController), so it is empty when entered from anywhere else.
# The keys are shared with the mod (mod/APPromenade/DoorTable.cs, generated by tools/dump_doors.py).
class DoorKind(IntEnum):
    FLOOR = 0
    TRIAL = 1
    LAIR = 2


class Door(NamedTuple):
    kind: DoorKind
    outer_key: str
    outer_region: str
    outer_name: str
    inner_key: str
    inner_region: str
    inner_name: str
    # Needed to reach the outer door. Doors are entered from anywhere once shuffled, so a trial / lair room
    # requirement is also applied to everything inside that room (see ROOM_REQUIREMENTS).
    requirement: tuple[str, ...] = ()


def _floor_door(floor: int, world: str, key: str) -> Door:
    return Door(DoorKind.FLOOR, f"elevator{floor}_floor_door", ELEVATOR[floor], f"{ELEVATOR[floor]} - floor door",
                f"{key}_floor_door", world, f"{world} - pillow hole to the elevator")


def _trial_door(trial: str, key: str) -> Door:
    parent, requirement = TRIALS[trial]
    return Door(DoorKind.TRIAL, f"{key}_trial_door", parent, f"{parent} - door to {trial}",
                f"{key}_trial_exit", trial, f"{trial} - exit door", requirement)


def _lair_door(lair: str, world: str, key: str, requirement: tuple[str, ...]) -> Door:
    return Door(DoorKind.LAIR, f"{key}_lair_door", world, f"{world} - door to {lair}",
                f"{key}_lair_exit", lair, f"{lair} - exit", requirement)


DOORS: list[Door] = [
    _floor_door(1, SANDY, "sandy"),
    _floor_door(3, VERDANT, "verdant"),
    _floor_door(4, JUNGLE, "jungle"),
    _floor_door(5, RIDGE, "ridge"),
    _floor_door(6, FROSTY, "frosty"),
    _trial_door("Swift movement expertise", "swift_movement"),
    _trial_door("Slinghop expertise", "slinghop"),
    _trial_door("The trial of the experts", "experts"),
    _trial_door("The trial of the cannons", "cannons"),
    _trial_door("The trial of the thorns", "thorns"),
    _trial_door("The trial of the ziplines", "ziplines"),
    _trial_door("The trial of the chimpanzips", "chimpanzips"),
    _trial_door("The trial of the spitty-plants", "spitty_plants"),
    _trial_door("The trial of vertiginous heights", "vertiginous_heights"),
    _trial_door("The trial of the paper plane", "paper_plane"),
    _trial_door("The trial of the snowballs", "snowballs"),
    _lair_door("Golem's lair", VERDANT, "golem", ("Hook",)),
    _lair_door("Mr Boss's lair", AERIAL, "mr_boss", ("Hook", "Bag")),
    _lair_door("Comedian's lair", TROUBLESOME, "comedian", ("Hook", "Bag")),
]
DOOR_TRIALS = {door.inner_region for door in DOORS if door.kind == DoorKind.TRIAL}
DOOR_LAIRS = {door.inner_region for door in DOORS if door.kind == DoorKind.LAIR}

# What you need inside each trial and lair, whatever door you came in through (with shuffled doors the room can be
# entered without passing its vanilla door). Checked in game; the door requirements (TRIALS, DOORS) are separate.
ROOM_REQUIREMENTS: dict[str, tuple[str, ...]] = {
    "Swift movement expertise": ("Hook",),
    "Slinghop expertise": ("Hook",),
    "The trial of the experts": ("Hook",),
    "The trial of the rockets": ("Hook",),
    "The trial of the thorns": ("Hook",),
    "The trial of the ziplines": ("Hook",),
    "The trial of the chimpanzips": ("Hook",),
    "The trial of the spitty-plants": ("Hook",),
    "The trial of vertiginous heights": ("Hook",),
    "The trial of the paper plane": ("Hook",),
    # Very skilled players can do it without the Bag: the trackers show it as a possible sequence break.
    "The trial of the snowballs": ("Hook", f"Bag|{SKILL_GLITCH}"),
    "Elder King's lair": ("Hook",),
    "Golem's lair": ("Hook",),
    "Masked Demon's lair": ("Hook",),
    "Mr Boss's lair": ("Hook", "Bag"),
    "Comedian's lair": ("Hook", "Bag"),
}


ENTRANCES: list[EntranceData] = [
    EntranceData(MENU, CAVE),
    EntranceData(CAVE, ELEVATOR[0]),
    EntranceData(ELEVATOR[0], CAVE),
    # Elevator floors (going down is always free)
    *[EntranceData(ELEVATOR[i], ELEVATOR[i + 1], (f"${3 * n}",)) for i, n in enumerate(ELEVATOR_COGS_CUMULATIVE)],
    *[EntranceData(ELEVATOR[i + 1], ELEVATOR[i]) for i in range(len(ELEVATOR_COGS_CUMULATIVE))],
    # Doors: floor doors (PillowHoleTeleport in Hub2), trial doors and lair doors. Going back out is free.
    *[entrance for door in DOORS for entrance in (
        EntranceData(door.outer_region, door.inner_region, door.requirement, door.outer_name),
        EntranceData(door.inner_region, door.outer_region, (), door.inner_name),
    )],
    # World -> sub world
    EntranceData(SANDY, COSMIC, ("Hook",)), EntranceData(COSMIC, SANDY),
    EntranceData(VERDANT, CANOPY, ("Hook",)), EntranceData(CANOPY, VERDANT),
    EntranceData(JUNGLE, GROTTO), EntranceData(GROTTO, JUNGLE),
    EntranceData(RIDGE, AERIAL, ("Hook",)), EntranceData(AERIAL, RIDGE),
    EntranceData(FROSTY, TROUBLESOME), EntranceData(TROUBLESOME, FROSTY),
    # Cosmic cruise lair and trial: reached by spaceship, not shuffled
    EntranceData(COSMIC, "Elder King's lair", ("Hook",)),
    # Built from the maze pieces of Jungle jaunt: not shuffled
    EntranceData(JUNGLE, "Masked Demon's lair", ("Hook",)), EntranceData("Masked Demon's lair", JUNGLE),
    *[EntranceData(parent, trial, req) for trial, (parent, req) in TRIALS.items() if trial not in DOOR_TRIALS],
    # Top of the elevator -> Ultimate zone: the door opens once the final boss is beaten
    # (GiantMagicDoorEnabler in the Hub2 scene watches event Hub0 24, set when the final boss dies).
    EntranceData(ELEVATOR[7], ULTIMATE, ("#Victory", "Hook", "Bag")),
    # Arcades
    *[EntranceData(parent, arcade, ("Hook", octopus) if parent != ELEVATOR[1] else (octopus,))
      for arcade, (parent, octopus) in ARCADES.items()],
]

# Carried objects (they are not randomized in v1): where they can be picked up.
CARRIED: dict[str, tuple[str, ...]] = {
    "Chicken": (f"@{VERDANT}",),
    "Paper Plane": (f"@{ELEVATOR[4]}",),
    "Bomb": (f"@{JUNGLE}",),  # checked in game
    # Checked in game: found in space, and the Bag is needed, otherwise you can't use the spaceship.
    "Rocket": (f"@{COSMIC}", "Bag"),
    # The game calls it ONION_BEACH. Checked in game: found on the beach.
    "Beach Onion": (f"@{SANDY}",),
    # Onion with the round mask (the game checks the mask sprite): on the museum's own elevator floor.
    "Masked Onion": (f"@{ELEVATOR[4]}",),
    # The roasted chicken is a chicken that was roasted; where it is roasted does not matter for the logic.
    "Roasted Chicken": ("Chicken",),
    "Tomato": (f"@{ELEVATOR[3]}",),  # checked in game
    "Door": (f"@{GROTTO}", "Hook", "Bag"),  # checked in game
    "Padlock Key": (f"@{FROSTY}", "Bag"),  # checked in game: found in Frosty footpath, needs the Bag
}
# Museum on elevator floor 4: each pair of pedestals spawns its own cog (BundleManager in the level28 scene),
# so the cog id depends on the pair, not on the order the pairs are completed in.
MUSEUM_ONIONS = ("Beach Onion", "Masked Onion")
MUSEUM_CHICKEN_PLANE = ("Chicken", "Paper Plane")
MUSEUM_ROCKET_BOMB = ("Rocket", "Bomb")
MUSEUM_ROASTED_TOMATO = ("Roasted Chicken", "Tomato")

# ---------------------------------------------------------------------------------------------------------------------
# Cogs: (zone, cog id, english name, region, requirement)
# ---------------------------------------------------------------------------------------------------------------------
class CogData(NamedTuple):
    zone: Zone
    cog_id: int
    name: str
    region: str
    requirement: tuple[str, ...] = ()


HOOK = ("Hook",)
BAG = ("Bag",)
HOOK_BAG = ("Hook", "Bag")
TIME_ATTACK = " (time attack)"

COGS: list[CogData] = [
    # The Great Elevator (1)
    CogData(Zone.HUB0, 0, "Basketball for beginners", ELEVATOR[0]),
    CogData(Zone.HUB0, 1, "Above the fluffy clouds", ELEVATOR[0]),
    CogData(Zone.HUB0, 2, "The tree's puzzling jigsaw piece", ELEVATOR[0]),
    CogData(Zone.HUB0, 3, "Swift movement expertise", "Swift movement expertise"),
    CogData(Zone.HUB0, 4, "Da Pinchi's \"Flourishing flowers\"", ELEVATOR[2]),
    CogData(Zone.HUB0, 5, "OctoRetro: Tennis", "OctoRetro: Tennis"),
    CogData(Zone.HUB0, 6, "Tiny huge house", ELEVATOR[2], HOOK),  # checked in game: Hook only
    CogData(Zone.HUB0, 7, "Swift movement expertise" + TIME_ATTACK, "Swift movement expertise"),
    CogData(Zone.HUB0, 8, "OctoRetro: Tennis (hard)", "OctoRetro: Tennis"),
    # The Great Elevator (2)
    CogData(Zone.HUB1, 0, "Slinghop expertise", "Slinghop expertise"),
    CogData(Zone.HUB1, 1, "Potage for Po", ELEVATOR[3]),
    CogData(Zone.HUB1, 2, "Chicken for Ti", ELEVATOR[3], ("Chicken",)),
    CogData(Zone.HUB1, 3, "OctoRetro: The invaders", "OctoRetro: The invaders"),
    CogData(Zone.HUB1, 4, "The trial of the experts", "The trial of the experts"),
    CogData(Zone.HUB1, 5, "Guarded by the mole", ELEVATOR[4]),
    CogData(Zone.HUB1, 6, "Gliding to the unknown", ELEVATOR[4], ("Paper Plane",)),
    CogData(Zone.HUB1, 7, "OctoRetro: Brick break", "OctoRetro: Brick break"),
    CogData(Zone.HUB1, 8, "It belongs in a museum (onions)", ELEVATOR[4], MUSEUM_ONIONS),
    CogData(Zone.HUB1, 9, "Dashton's secluded home", ELEVATOR[4]),
    CogData(Zone.HUB1, 10, "Slinghop expertise" + TIME_ATTACK, "Slinghop expertise"),
    CogData(Zone.HUB1, 11, "OctoRetro: The invaders (hard)", "OctoRetro: The invaders"),
    CogData(Zone.HUB1, 12, "The trial of the experts" + TIME_ATTACK, "The trial of the experts"),
    CogData(Zone.HUB1, 13, "OctoRetro: Brick break (hard)", "OctoRetro: Brick break"),
    CogData(Zone.HUB1, 14, "It belongs in a museum (chicken and paper plane)", ELEVATOR[4], MUSEUM_CHICKEN_PLANE),
    CogData(Zone.HUB1, 15, "It belongs in a museum (rocket and bomb)", ELEVATOR[4], MUSEUM_ROCKET_BOMB),
    CogData(Zone.HUB1, 16, "It belongs in a museum (roasted chicken and tomato)", ELEVATOR[4], MUSEUM_ROASTED_TOMATO),
    # The Great Elevator (3)
    CogData(Zone.HUB2, 0, "Having a blast with Simon", ELEVATOR[5], HOOK),
    CogData(Zone.HUB2, 1, "Very late to a rendez-vous", ELEVATOR[5], HOOK_BAG),
    CogData(Zone.HUB2, 2, "The missing door", ELEVATOR[5], ("Hook", "Bag", "Door")),
    CogData(Zone.HUB2, 3, "OctoRetro: Bubble Pop", "OctoRetro: Bubble Pop"),
    CogData(Zone.HUB2, 4, "Basketball for experts", ELEVATOR[6], HOOK_BAG),
    CogData(Zone.HUB2, 5, "Secret recipe", ELEVATOR[3]),
    CogData(Zone.HUB2, 6, "The magic padlock's mystery", ELEVATOR[6], ("Hook", "Bag", "Padlock Key")),
    CogData(Zone.HUB2, 7, "Huge tiny house", ELEVATOR[2], HOOK_BAG),  # VERIFY (not in the prototype data)
    CogData(Zone.HUB2, 8, "OctoRetro: Basketball", "OctoRetro: Basketball"),
    CogData(Zone.HUB2, 9, "The Golem's hidden challenge", ELEVATOR[3], HOOK_BAG),
    CogData(Zone.HUB2, 10, "OctoRetro: Bubble Pop (hard)", "OctoRetro: Bubble Pop"),
    CogData(Zone.HUB2, 11, "OctoRetro: Basketball (hard)", "OctoRetro: Basketball"),
    # Sandy stroll
    CogData(Zone.BEACH, 0, "Atop the mast", SANDY),
    CogData(Zone.BEACH, 1, "Defeat the grumpy bazookrab", SANDY),
    CogData(Zone.BEACH, 2, "Inside the shipwreck", SANDY),
    CogData(Zone.BEACH, 3, "Under the village", SANDY),
    CogData(Zone.BEACH, 4, "3, 2, 1, Go!", SANDY),
    CogData(Zone.BEACH, 5, "Late to a rendez-vous", SANDY),
    CogData(Zone.BEACH, 6, "The trial of the cannons", "The trial of the cannons"),
    CogData(Zone.BEACH, 7, "X marks the spot", SANDY),
    CogData(Zone.BEACH, 8, "The shoreline's puzzling jigsaw piece", SANDY),
    CogData(Zone.BEACH, 9, "Above the village", SANDY),
    CogData(Zone.BEACH, 10, "3, 2, 1, Go! (rematch)", SANDY),
    CogData(Zone.BEACH, 11, "The trial of the cannons" + TIME_ATTACK, "The trial of the cannons"),
    # Cosmic cruise
    CogData(Zone.SPACE, 0, "Da Pinchi's \"Starry sky\"", COSMIC, HOOK),
    CogData(Zone.SPACE, 1, "A bucketful of urchins", COSMIC, HOOK),
    CogData(Zone.SPACE, 2, "To infinity and beyond", SANDY, HOOK),
    CogData(Zone.SPACE, 3, "Run, jump and duck", COSMIC, HOOK),
    CogData(Zone.SPACE, 4, "The trial of the rockets", "The trial of the rockets"),
    CogData(Zone.SPACE, 5, "Zero gravity basketball", COSMIC, HOOK),
    CogData(Zone.SPACE, 6, "The fastest man on Earth", COSMIC, HOOK),
    CogData(Zone.SPACE, 7, "Golden on the inside", COSMIC, HOOK),
    CogData(Zone.SPACE, 8, "The bright Professor", COSMIC, HOOK),
    CogData(Zone.SPACE, 9, "The dark side of the moon", COSMIC, HOOK),
    CogData(Zone.SPACE, 10, "The trial of the rockets" + TIME_ATTACK, "The trial of the rockets"),
    # Verdant voyage
    CogData(Zone.THE_GARDEN, 0, "Catching Pips", VERDANT),
    CogData(Zone.THE_GARDEN, 1, "On top of the beanstalk", VERDANT),
    CogData(Zone.THE_GARDEN, 2, "The thirsty flower", VERDANT),
    CogData(Zone.THE_GARDEN, 3, "Gliding from leaves to leaves", VERDANT),
    CogData(Zone.THE_GARDEN, 4, "The runaway chickens", VERDANT),
    CogData(Zone.THE_GARDEN, 5, "Upstairs with no stairs", VERDANT),
    CogData(Zone.THE_GARDEN, 6, "The trial of the thorns", "The trial of the thorns"),
    CogData(Zone.THE_GARDEN, 7, "Having fun with Simon", VERDANT),
    CogData(Zone.THE_GARDEN, 8, "The needle shows the way", VERDANT),
    CogData(Zone.THE_GARDEN, 9, "Brock's rough wake-up", VERDANT),
    CogData(Zone.THE_GARDEN, 10, "The trial of the thorns" + TIME_ATTACK, "The trial of the thorns"),
    # Canopy clamber: the Hook is needed inside too, not only at the entrance from Verdant voyage
    CogData(Zone.TREE_HOUSES, 0, "Sticky-plants in the shipwreck", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 1, "Gently falling heliflowers", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 2, "Barely out of reach in the treehouse", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 3, "The path of the sticky-plants", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 4, "3, 2, 1, Go!!", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 5, "Zooming with ziplines", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 6, "The trial of the ziplines", "The trial of the ziplines"),
    CogData(Zone.TREE_HOUSES, 7, "Basketball among the treehouses", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 8, "The grouchicks' domain", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 9, "The heliflowers' perilous path", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 10, "3, 2, 1, Go!! (rematch)", CANOPY, HOOK),
    CogData(Zone.TREE_HOUSES, 11, "The trial of the ziplines" + TIME_ATTACK, "The trial of the ziplines"),
    # Jungle jaunt
    CogData(Zone.MAYA_LAND, 0, "Yummy popcorn", JUNGLE),
    CogData(Zone.MAYA_LAND, 1, "Behind the cracked stone", JUNGLE, ("Hook|Bag",)),
    CogData(Zone.MAYA_LAND, 2, "Cracked stone and proper timing", JUNGLE, ("Hook|Bag",)),
    CogData(Zone.MAYA_LAND, 3, "Toasted marshmallow for Ma", JUNGLE),
    CogData(Zone.MAYA_LAND, 4, "3, 2, 1, Go!!!", JUNGLE, HOOK),
    CogData(Zone.MAYA_LAND, 5, "With some help from the chimpanzips", JUNGLE, HOOK),
    CogData(Zone.MAYA_LAND, 6, "Popcorn and fountains", JUNGLE),
    CogData(Zone.MAYA_LAND, 7, "The trial of the chimpanzips", "The trial of the chimpanzips"),
    CogData(Zone.MAYA_LAND, 8, "Inside the wormhole", JUNGLE),
    CogData(Zone.MAYA_LAND, 9, "The labyrinth's lost room", JUNGLE, HOOK),
    CogData(Zone.MAYA_LAND, 10, "3, 2, 1, Go!!! (rematch)", JUNGLE, HOOK),
    CogData(Zone.MAYA_LAND, 11, "The trial of the chimpanzips" + TIME_ATTACK, "The trial of the chimpanzips"),
    # Grotto gallivant
    CogData(Zone.MOLE_TUNNELS, 0, "Spitty-plants and triple jump", GROTTO),
    CogData(Zone.MOLE_TUNNELS, 1, "Next door", GROTTO),
    CogData(Zone.MOLE_TUNNELS, 2, "Guided by the needle", GROTTO),
    CogData(Zone.MOLE_TUNNELS, 3, "Catching Dips", GROTTO),
    CogData(Zone.MOLE_TUNNELS, 4, "Obstructed tunnel", GROTTO),
    CogData(Zone.MOLE_TUNNELS, 5, "Obstructed ceiling", GROTTO),
    CogData(Zone.MOLE_TUNNELS, 6, "Door to door", GROTTO),
    CogData(Zone.MOLE_TUNNELS, 7, "The trial of the spitty-plants", "The trial of the spitty-plants"),
    CogData(Zone.MOLE_TUNNELS, 8, "Who turned off the lights?", GROTTO, HOOK),
    CogData(Zone.MOLE_TUNNELS, 9, "Mission: sneaky robbery", GROTTO, HOOK),
    CogData(Zone.MOLE_TUNNELS, 10, "The trial of the spitty-plants" + TIME_ATTACK, "The trial of the spitty-plants"),
    # Ridge ramble
    CogData(Zone.MOUNTAIN, 0, "The halfway point", RIDGE, HOOK),
    CogData(Zone.MOUNTAIN, 1, "The summit!", RIDGE, HOOK),
    CogData(Zone.MOUNTAIN, 2, "Windy basketball", RIDGE),
    CogData(Zone.MOUNTAIN, 3, "Lady Screech and her grouchicks", RIDGE, HOOK),
    CogData(Zone.MOUNTAIN, 4, "3, 2, 1, Go!!!!", RIDGE, HOOK),
    CogData(Zone.MOUNTAIN, 5, "Catching Zips", RIDGE, HOOK),
    CogData(Zone.MOUNTAIN, 6, "Revolting rotor", RIDGE, HOOK),
    CogData(Zone.MOUNTAIN, 7, "Colorful crossing", RIDGE, HOOK),
    CogData(Zone.MOUNTAIN, 8, "The trial of vertiginous heights", "The trial of vertiginous heights"),
    CogData(Zone.MOUNTAIN, 9, "Da Pinchi's \"Sublime summit\"", RIDGE, HOOK),
    CogData(Zone.MOUNTAIN, 10, "3, 2, 1, Go!!!! (rematch)", RIDGE, HOOK),
    CogData(Zone.MOUNTAIN, 11, "The trial of vertiginous heights" + TIME_ATTACK, "The trial of vertiginous heights"),
    # Aerial amble: the Hook is needed inside too, not only at the summit of Ridge ramble
    CogData(Zone.FLYING_SHIP, 0, "Jolly juggling", AERIAL, HOOK),
    CogData(Zone.FLYING_SHIP, 1, "Debonair dancing", AERIAL, HOOK),
    CogData(Zone.FLYING_SHIP, 2, "A headless ship", AERIAL, HOOK),
    CogData(Zone.FLYING_SHIP, 3, "Defeat the angry bazookrab", AERIAL, HOOK),
    CogData(Zone.FLYING_SHIP, 4, "The trial of the paper plane", "The trial of the paper plane"),
    # Treasure maps are found in Aerial amble, the treasure is dug up elsewhere. The map is not needed to dig, but
    # logic expects the player to have seen it first, like most Archipelago games do with hints of this kind.
    # Players who know where the treasures are can still get them earlier (out of logic).
    CogData(Zone.FLYING_SHIP, 5, "X marks the spot 1", CAVE, (f"@{AERIAL}",)),
    CogData(Zone.FLYING_SHIP, 6, "X marks the spot 2", SANDY, (f"@{AERIAL}",)),
    CogData(Zone.FLYING_SHIP, 7, "X marks the spot 3", RIDGE, (f"@{AERIAL}",)),
    CogData(Zone.FLYING_SHIP, 8, "X marks the spot 4", FROSTY, (f"@{AERIAL}",)),
    CogData(Zone.FLYING_SHIP, 9, "The captain's blossoms", AERIAL, HOOK_BAG),
    CogData(Zone.FLYING_SHIP, 10, "The trial of the paper plane" + TIME_ATTACK, "The trial of the paper plane"),
    # Frosty footpath
    CogData(Zone.FROZEN_LAND, 0, "Chilly chest", FROSTY, BAG),
    CogData(Zone.FROZEN_LAND, 1, "Coming in hot!", FROSTY),
    CogData(Zone.FROZEN_LAND, 2, "A snowy ascend", FROSTY),
    CogData(Zone.FROZEN_LAND, 3, "Overthrow his Icy Highness", FROSTY),
    CogData(Zone.FROZEN_LAND, 4, "3, 2, Go!", FROSTY, BAG),
    CogData(Zone.FROZEN_LAND, 5, "Defeat the snow Armadillo", FROSTY, BAG),
    CogData(Zone.FROZEN_LAND, 6, "Da Pinchi's \"Frosty fir\"", FROSTY, BAG),
    CogData(Zone.FROZEN_LAND, 7, "The trial of the snowballs", "The trial of the snowballs"),
    CogData(Zone.FROZEN_LAND, 8, "The snowcap's puzzling jigsaw piece", FROSTY),
    CogData(Zone.FROZEN_LAND, 9, "Relish for Ron", FROSTY),
    CogData(Zone.FROZEN_LAND, 10, "3, 2, Go! (rematch)", FROSTY, BAG),
    CogData(Zone.FROZEN_LAND, 11, "The trial of the snowballs" + TIME_ATTACK, "The trial of the snowballs"),
    # Troublesome tour
    CogData(Zone.SPOOKY_HOTEL, 0, "Banishing the Shadalones", TROUBLESOME, BAG),
    CogData(Zone.SPOOKY_HOTEL, 1, "A jigsawed memory", TROUBLESOME, BAG),
    CogData(Zone.SPOOKY_HOTEL, 2, "Catching Rips", TROUBLESOME),
    CogData(Zone.SPOOKY_HOTEL, 3, "Beware of the cunning eyes", TROUBLESOME, HOOK_BAG),
    CogData(Zone.SPOOKY_HOTEL, 4, "Among the pretenders", TROUBLESOME),
    CogData(Zone.SPOOKY_HOTEL, 5, "Lost in the moody maze", TROUBLESOME, HOOK_BAG),
    CogData(Zone.SPOOKY_HOTEL, 6, "Overflow", TROUBLESOME, HOOK_BAG),
    CogData(Zone.SPOOKY_HOTEL, 7, "Lewis's nightmare", TROUBLESOME, HOOK_BAG),
    # Ultimate trials: vanilla cogs are locked here (see PromenadeWorld.create_items) since the in-game machines
    # need every cog of the game. Checked in game: every trial uses almost all mechanics, so Hook and Bag.
    CogData(Zone.ULTIMATE_TRIAL, 0, "Memory lane", ULTIMATE, HOOK_BAG),
    CogData(Zone.ULTIMATE_TRIAL, 1, "The tower", ULTIMATE, HOOK_BAG),
    CogData(Zone.ULTIMATE_TRIAL, 2, "Ultimate acrobatics", ULTIMATE, HOOK_BAG),
    CogData(Zone.ULTIMATE_TRIAL, 3, "Memory lane (time trial)", ULTIMATE, HOOK_BAG),
    CogData(Zone.ULTIMATE_TRIAL, 4, "The tower (time trial)", ULTIMATE, HOOK_BAG),
]

BOSS_COG_NAMES: dict[Zone, str] = {
    Zone.SPACE: "Chained in the Elder King's lair",
    Zone.THE_GARDEN: "Chained in the Golem's lair",
    Zone.MAYA_LAND: "Chained in the Masked Demon's lair",
    Zone.FLYING_SHIP: "Chained in Mr Boss's lair",
    Zone.SPOOKY_HOTEL: "Chained in the Comedian's lair",
}

# Power-up portals on the elevator (DestroySelfIfPowerUpWasObtained in Hub2).
POWER_UPS: dict[str, tuple[str, tuple[str, ...]]] = {
    "Great Elevator - Hook power-up": (ELEVATOR[2], ()),
    "Great Elevator - Bag power-up": (ELEVATOR[6], ("Hook",)),
}

GOAL_REGION = ELEVATOR[7]
# The giant lever in front of the final boss (GiantLever in the Hub2 scene, nbPoulpRequired = 3) is pulled by
# the freed octopuses: any 3 of the 5 bosses beaten open the door. The 5-octopus lever is in the Ultimate zone.
GOAL_BOSS_EVENTS = tuple(lair.boss_event for lair in LAIRS)
GOAL_BOSSES_NEEDED = 3


def is_time_attack(cog: CogData) -> bool:
    return cog.name.endswith(TIME_ATTACK) or cog.name.endswith("(time trial)")


def is_hard_challenge(cog: CogData) -> bool:
    return cog.name.endswith("(rematch)") or cog.name.endswith("(hard)")
