from dataclasses import dataclass

from Options import Choice, DeathLink, PerGameCommonOptions


class PromenadeDeathLink(DeathLink):
    """
    When you die, everyone who enabled death link dies. Of course, the reverse is true too.
    (Not implemented by the game mod yet: leave it off.)
    """


class RoomRandomization(Choice):
    """
    Shuffle the doors between rooms: the pillow holes of the Great Elevator floors, the trial doors and the boss lair
    doors. Every door stays two-way: going back through the door you came out of takes you back where you were.
    Transitions that are part of the game's design are never shuffled (elevator floors, the spaceship, the Cosmic
    cruise trial and lair, the paths between a world and its sub-world, arcades, power-up sanctuaries). The Masked
    Demon's lair is not shuffled either: its rooms are built from the maze pieces of Jungle jaunt.

    off: vanilla doors.
    same_kind: elevator doors lead to worlds, trial doors to trials, lair doors to lairs.
    mixed: any door can lead to any world, trial or lair.
    """
    display_name = "Room Randomization"
    option_off = 0
    option_same_kind = 1
    option_mixed = 2
    default = 0


class EarlyHook(Choice):
    """
    The Hook is always placed early: most of the game needs it, and the start of the game has very few locations.

    any_world: the Hook is in sphere 1, in any world of the multiworld.
    own_world: the Hook is in sphere 1 of your own game.
    """
    display_name = "Early Hook"
    option_any_world = 0
    option_own_world = 1
    default = 0


@dataclass
class PromenadeOptions(PerGameCommonOptions):
    # Ideas for later: exclude time attacks / hard challenges (needs filler items so the pool still balances),
    # goal choice.
    room_randomization: RoomRandomization
    early_hook: EarlyHook
    death_link: PromenadeDeathLink
