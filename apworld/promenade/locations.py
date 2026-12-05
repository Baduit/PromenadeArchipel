from __future__ import annotations

from typing import NamedTuple

from BaseClasses import Location

from .data import (
    BOSS_COG_NAMES, COGS, FULL_COGS, LAIR_BY_ZONE, LAIRS, POWER_UPS, ROOM_REQUIREMENTS, ZONE_BOOK_NAME, Zone,
)
from .items import GAME

# Location id scheme (the game mod uses the same formulas, keep them in sync with mod/APPromenade/LocationIds.cs):
#   regular cog : 1000 + zone * 100 + cog_id
#   boss cog    : 1000 + zone * 100 + 99
#   power-ups   : 9001 (hook), 9002 (bag)
#   octopus freed after a boss: 9100 + PoulpLiberation scene index
COG_BASE = 1000
BOSS_COG_INDEX = 99
POWER_UP_IDS = {"Great Elevator - Hook power-up": 9001, "Great Elevator - Bag power-up": 9002}
LIBERATION_BASE = 9100


class LocationData(NamedTuple):
    name: str
    code: int
    region: str
    requirement: tuple[str, ...]
    full_cog: bool = False


def cog_location_name(zone: Zone, name: str) -> str:
    return f"{ZONE_BOOK_NAME[zone]} - {name}"


def _build_table() -> list[LocationData]:
    table: list[LocationData] = []
    for cog in COGS:
        table.append(LocationData(
            cog_location_name(cog.zone, cog.name), COG_BASE + cog.zone * 100 + cog.cog_id,
            cog.region, cog.requirement, (cog.zone, cog.cog_id) in FULL_COGS,
        ))
    for zone, name in BOSS_COG_NAMES.items():
        lair = LAIR_BY_ZONE[zone]
        table.append(LocationData(
            cog_location_name(zone, name), COG_BASE + zone * 100 + BOSS_COG_INDEX, lair.region, (), True,
        ))
    for name, (region, requirement) in POWER_UPS.items():
        table.append(LocationData(name, POWER_UP_IDS[name], region, requirement))
    for lair in LAIRS:
        table.append(LocationData(
            f"{lair.region} - Octopus freed", LIBERATION_BASE + lair.liberation_index, lair.region, (),
        ))
    # Trials and lairs can be entered through any door once rooms are shuffled: their door requirement applies inside.
    return [loc._replace(requirement=ROOM_REQUIREMENTS.get(loc.region, ()) + loc.requirement) for loc in table]


LOCATION_TABLE: list[LocationData] = _build_table()
LOCATION_NAME_TO_ID: dict[str, int] = {loc.name: loc.code for loc in LOCATION_TABLE}

LOCATION_NAME_GROUPS: dict[str, set[str]] = {}
for _cog in COGS:
    LOCATION_NAME_GROUPS.setdefault(ZONE_BOOK_NAME[_cog.zone], set()).add(cog_location_name(_cog.zone, _cog.name))
LOCATION_NAME_GROUPS["Bosses"] = {cog_location_name(z, n) for z, n in BOSS_COG_NAMES.items()}
LOCATION_NAME_GROUPS["Octopuses"] = {f"{lair.region} - Octopus freed" for lair in LAIRS}


class PromenadeLocation(Location):
    game = GAME
