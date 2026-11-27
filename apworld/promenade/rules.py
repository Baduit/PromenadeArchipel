from __future__ import annotations

from typing import TYPE_CHECKING, Callable, Iterable

from BaseClasses import CollectionState, Entrance

from .data import CARRIED
from .items import COG_PIECE, FULL_COG, PIECES_PER_FULL_COG

if TYPE_CHECKING:
    from . import PromenadeWorld

Rule = Callable[[CollectionState], bool]


def cog_pieces(state: CollectionState, player: int) -> int:
    return state.count(COG_PIECE, player) + PIECES_PER_FULL_COG * state.count(FULL_COG, player)


def expand(requirement: Iterable[str]) -> list[str]:
    """Replace carried objects by what is needed to get them."""
    out: list[str] = []
    for token in requirement:
        if token in CARRIED:
            out.extend(expand(CARRIED[token]))
        else:
            out.append(token)
    return out


def region_tokens(requirement: Iterable[str]) -> set[str]:
    return {token[1:] for token in expand(requirement) if token.startswith("@")}


def make_rule(world: "PromenadeWorld", requirement: Iterable[str]) -> Rule | None:
    """Turn a requirement (see data.py docstring) into an access rule. Returns None when always accessible."""
    player = world.player
    checks: list[Rule] = []
    for token in dict.fromkeys(expand(requirement)):  # dedupe, keep order
        if token.startswith("$"):
            n = int(token[1:])
            checks.append(lambda state, n=n: cog_pieces(state, player) >= n)
        elif token.startswith("@"):
            region = token[1:]
            checks.append(lambda state, r=region: state.can_reach_region(r, player))
        elif token.startswith("#"):
            event = token[1:]
            checks.append(lambda state, e=event: state.has(e, player))
        elif "|" in token:
            options = tuple(token.split("|"))
            checks.append(lambda state, o=options: state.has_any(o, player))
        else:
            checks.append(lambda state, i=token: state.has(i, player))
    if not checks:
        return None
    if len(checks) == 1:
        return checks[0]
    return lambda state: all(check(state) for check in checks)


def register_indirect_conditions(world: "PromenadeWorld", entrance: Entrance, requirement: Iterable[str]) -> None:
    """Entrances whose rule looks at another region must tell the generator about it."""
    for region in region_tokens(requirement):
        world.multiworld.register_indirect_condition(world.get_region(region), entrance)
