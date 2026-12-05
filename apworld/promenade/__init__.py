from __future__ import annotations

from typing import Any, Mapping

from BaseClasses import ItemClassification, Region, Tutorial
from worlds.AutoWorld import WebWorld, World

from . import data
from .items import (
    BAG, COG_PIECE, FULL_COG, GAME, HOOK, ITEM_NAME_GROUPS, ITEM_NAME_TO_ID, ITEM_TABLE, NB_COG_PIECES, NB_FULL_COGS,
    OCTOPUSES, PromenadeItem,
)
from .locations import LOCATION_NAME_GROUPS, LOCATION_NAME_TO_ID, LOCATION_TABLE, PromenadeLocation
from .options import EarlyHook, PromenadeOptions
from .rules import make_rule, register_indirect_conditions

WORLD_VERSION = "0.1.2"
# 7 randomized full cogs (21 pieces) + 100 pieces = 121 >= 99 needed for the top floor.
PROGRESSION_COG_PIECES = 100


class PromenadeWebWorld(WebWorld):
    theme = "grass"
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up Promenade for Archipelago.",
        "English",
        "setup_en.md",
        "setup/en",
        ["Promenade AP contributors"],
    )]


class PromenadeWorld(World):
    """
    Promenade is a 2D collectathon platformer. Help a little octopus repair the Great Elevator
    by collecting cogs across colourful worlds, using a grappling hook and a bag to carry things.
    """

    game = GAME
    web = PromenadeWebWorld()
    options_dataclass = PromenadeOptions
    options: PromenadeOptions

    item_name_to_id = ITEM_NAME_TO_ID
    location_name_to_id = LOCATION_NAME_TO_ID
    item_name_groups = ITEM_NAME_GROUPS
    location_name_groups = LOCATION_NAME_GROUPS

    origin_region_name = data.MENU
    topology_present = True

    def generate_early(self) -> None:
        # Without it, fill often runs out of early locations (the start has 3 cogs, most of the game needs the Hook).
        if self.options.early_hook == EarlyHook.option_own_world:
            self.multiworld.local_early_items[self.player][HOOK] = 1
        else:
            self.multiworld.early_items[self.player][HOOK] = 1

    # ----------------------------------------------------------------------------------------------- regions
    def create_regions(self) -> None:
        region_names = {data.MENU}
        for entrance in data.ENTRANCES:
            region_names.update((entrance.start, entrance.end))
        for name in region_names:
            self.multiworld.regions.append(Region(name, self.player, self.multiworld))

        for loc in LOCATION_TABLE:
            region = self.get_region(loc.region)
            region.locations.append(PromenadeLocation(self.player, loc.name, loc.code, region))

        # Events: boss defeats (used by the goal) and the goal itself.
        for lair in data.LAIRS:
            self.get_region(lair.region).add_event(
                lair.boss_event, lair.boss_event, location_type=PromenadeLocation, item_type=PromenadeItem,
            )
        self.get_region(data.GOAL_REGION).add_event(
            "Final boss", "Victory", location_type=PromenadeLocation, item_type=PromenadeItem,
        )

        for entrance in data.ENTRANCES:
            self.get_region(entrance.start).connect(self.get_region(entrance.end), entrance.entrance_name)

    # ----------------------------------------------------------------------------------------------- items
    def create_item(self, name: str) -> PromenadeItem:
        item_data = ITEM_TABLE[name]
        return PromenadeItem(name, item_data.classification, item_data.code, self.player)

    def create_items(self) -> None:
        # Ultimate trials keep their vanilla cog: in game they are gated by machines that need (almost) every
        # cog of the game, which a randomized pool cannot guarantee. Locking them keeps logic honest.
        locked_pieces = locked_full = 0
        for loc in LOCATION_TABLE:
            if loc.region == data.ULTIMATE:
                self.get_location(loc.name).place_locked_item(self.create_item(FULL_COG if loc.full_cog else COG_PIECE))
                locked_full += loc.full_cog
                locked_pieces += not loc.full_cog

        # Logic never needs more than 99 pieces (top floor). Only enough pieces for that (plus a margin) are
        # progression; the rest are filler for the generator but still count as cogs in game.
        nb_pieces = NB_COG_PIECES - locked_pieces
        nb_progression = min(nb_pieces, PROGRESSION_COG_PIECES)
        pool = [self.create_item(COG_PIECE) for _ in range(nb_progression)]
        pool += [PromenadeItem(COG_PIECE, ItemClassification.filler, ITEM_NAME_TO_ID[COG_PIECE], self.player)
                 for _ in range(nb_pieces - nb_progression)]
        pool += [self.create_item(FULL_COG) for _ in range(NB_FULL_COGS - locked_full)]
        pool += [self.create_item(HOOK), self.create_item(BAG)]
        pool += [self.create_item(name) for name in OCTOPUSES]

        unfilled = len(self.multiworld.get_unfilled_locations(self.player))
        assert len(pool) <= unfilled, f"Promenade: {len(pool)} items for {unfilled} locations"
        pool += [self.create_filler() for _ in range(unfilled - len(pool))]
        self.multiworld.itempool += pool

    def get_filler_item_name(self) -> str:
        return COG_PIECE

    # ----------------------------------------------------------------------------------------------- rules
    def set_rules(self) -> None:
        for entrance_data in data.ENTRANCES:
            entrance = self.get_entrance(entrance_data.entrance_name)
            rule = make_rule(self, entrance_data.requirement)
            if rule is not None:
                entrance.access_rule = rule
                register_indirect_conditions(self, entrance, entrance_data.requirement)

        for loc in LOCATION_TABLE:
            rule = make_rule(self, loc.requirement)
            if rule is not None:
                self.get_location(loc.name).access_rule = rule
        for lair in data.LAIRS:
            rule = make_rule(self, data.ROOM_REQUIREMENTS.get(lair.region, ()))
            if rule is not None:
                self.get_location(lair.boss_event).access_rule = rule

        self.get_location("Final boss").access_rule = lambda state: state.has_from_list_unique(
            data.GOAL_BOSS_EVENTS, self.player, data.GOAL_BOSSES_NEEDED,
        )
        self.multiworld.completion_condition[self.player] = lambda state: state.has("Victory", self.player)

    # ----------------------------------------------------------------------------------------------- client
    def fill_slot_data(self) -> Mapping[str, Any]:
        return {
            "world_version": WORLD_VERSION,
            **self.options.as_dict("death_link"),
        }
