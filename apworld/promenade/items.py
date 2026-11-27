from __future__ import annotations

from typing import NamedTuple

from BaseClasses import Item, ItemClassification

from .data import FULL_COGS, LAIRS, BOSS_COG_NAMES, COGS

GAME = "Promenade"

COG_PIECE = "Cog Piece"
FULL_COG = "Cog"  # worth 3 cog pieces
HOOK = "Hook"
BAG = "Bag"
OCTOPUSES = [lair.octopus for lair in LAIRS]


class ItemData(NamedTuple):
    code: int
    classification: ItemClassification


# IDs are part of the network protocol: never renumber them, only add new ones.
ITEM_TABLE: dict[str, ItemData] = {
    COG_PIECE: ItemData(1, ItemClassification.progression_skip_balancing),
    FULL_COG: ItemData(2, ItemClassification.progression),
    HOOK: ItemData(10, ItemClassification.progression | ItemClassification.useful),
    BAG: ItemData(11, ItemClassification.progression | ItemClassification.useful),
    "Orange Octopus": ItemData(20, ItemClassification.progression),
    "Yellow Octopus": ItemData(21, ItemClassification.progression),
    "Blue Octopus": ItemData(22, ItemClassification.progression),
    "Green Octopus": ItemData(23, ItemClassification.progression),
    "Pink Octopus": ItemData(24, ItemClassification.progression),
}

ITEM_NAME_TO_ID: dict[str, int] = {name: data.code for name, data in ITEM_TABLE.items()}

ITEM_NAME_GROUPS: dict[str, set[str]] = {
    "Cogs": {COG_PIECE, FULL_COG},
    "Power-ups": {HOOK, BAG},
    "Octopuses": set(OCTOPUSES),
}

# Vanilla item counts: every cog location gives what it gives in the base game.
NB_FULL_COGS = len(FULL_COGS) + len(BOSS_COG_NAMES)  # 10
NB_COG_PIECES = len(COGS) - len(FULL_COGS)  # 162
PIECES_PER_FULL_COG = 3


class PromenadeItem(Item):
    game = GAME
