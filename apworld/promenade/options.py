from dataclasses import dataclass

from Options import Choice, DeathLink, PerGameCommonOptions


class PromenadeDeathLink(DeathLink):
    """
    When you die, everyone who enabled death link dies. Of course, the reverse is true too.
    (Not implemented by the game mod yet: leave it off.)
    """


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
    # v1 keeps the vanilla item pool, so there are no pool-changing options yet.
    # Ideas for later: exclude time attacks / hard challenges (needs filler items so the pool still balances),
    # goal choice, entrance randomization.
    early_hook: EarlyHook
    death_link: PromenadeDeathLink
