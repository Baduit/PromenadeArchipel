from dataclasses import dataclass

from Options import DeathLink, PerGameCommonOptions


class PromenadeDeathLink(DeathLink):
    """
    When you die, everyone who enabled death link dies. Of course, the reverse is true too.
    (Not implemented by the game mod yet: leave it off.)
    """


@dataclass
class PromenadeOptions(PerGameCommonOptions):
    # v1 keeps the vanilla item pool, so there are no pool-changing options yet.
    # Ideas for later: exclude time attacks / hard challenges (needs filler items so the pool still balances),
    # goal choice, entrance randomization.
    death_link: PromenadeDeathLink
