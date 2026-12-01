# Promenade × Archipelago

Play [Promenade](https://store.steampowered.com/app/1781260/Promenade/) in an
[Archipelago](https://github.com/ArchipelagoMW/Archipelago) multiworld.

| Part | Folder | What it does |
|---|---|---|
| APWorld (Python) | `apworld/promenade` | Tells Archipelago the items, locations, regions and logic. Packaged as `promenade.apworld`. |
| Client mod (C#, BepInEx 5) | `mod/APPromenade` | Runs in the game: connects to the server, sends checks, applies received items. |

Target: **Archipelago 0.6.8** (latest release when this was started; `minimum_ap_version` in `archipelago.json`).

## Status (v0.1.0)

- APWorld: done for v1, 26 world tests + Archipelago's 379 core tests pass, 20/20 solo and 8/8 two-player
  seeds generate, and the packaged `.apworld` loads from `custom_worlds/` without any change to Archipelago.
- Mod: builds. **Not yet tested in game.**

## Development setup

```
code/
  Archipelago/          # git clone --branch 0.6.8 https://github.com/ArchipelagoMW/Archipelago
    worlds/promenade -> ../../RandomPromenade/apworld/promenade   (directory junction)
  RandomPromenade/      # this repo
```

- Tests: `cd ../Archipelago; .venv\Scripts\python -m pytest worlds/promenade`
- Package: `tools\build.ps1` (builds `promenade.apworld` and the mod)
- Mod build: `dotnet build mod/APPromenade -c Release [-p:GameDir="..."]`. If BepInEx is installed in the game
  folder, the plugin is copied to `BepInEx/plugins/APPromenade` automatically.

`.decompiled/` (ignored by git) holds a local ILSpy decompilation of the game, for reading only. Never commit
game code.

## How the data was obtained

All from the game files, not guessed:

- **Cog ids and names**: `DataController.InitializeDataController` (14 zones, cog counts, full cogs) + the English
  localization (`COG_<ZONE>_<i>` keys in `sharedassets0.assets`). 155 cogs + 5 boss cogs = 180 pieces.
- **Elevator**: Hub2 scene. Machines 0..6 need 1,1,3,7,7,7,7 cogs (cumulative 3/6/15/36/57/78/99 pieces).
  Floor doors: 0 cave, 1 Sandy stroll, 3 Verdant voyage, 4 Jungle jaunt, **5 Ridge ramble**, 6 Frosty footpath.
  Hook portal on floor 2, Bag portal on floor 6. Arcades: floor 1 Tennis (Space boss), 3 Invaders (Garden boss),
  4 Brick break (Maya boss), 5 Bubble Pop (Flying ship boss), 6 Basketball (Spooky boss).
- **World links**: Beach→Space, Garden→TreeHouses, MayaLand→MoleTunnels, Mountain→AirShip, FrozenLand→SpookyHotel,
  each dungeon → `PoulpLiberation_<n>` (0 Space, 1 Garden, 2 Maya, 3 AirShip, 4 Spooky).
- **Museum**: each pair of pedestals spawns its own cog (`BundleManager` in the `level28` scene):
  onions → HUB1 8, chicken + paper plane → 14, rocket + bomb → 15, roasted chicken + tomato → 16.
- **Final boss defeated**: `DataController.EventOccured(Hub0, 24)` (in `Akirakid_Phase2`). Its door is a
  `GiantLever` in Hub2 that needs 3 freed octopuses (any 3 bosses). Event 24 also opens the Ultimate zone door.
- **Requirements** (hook/bag per cog): ported from the first prototype.

## To verify in game (marked `VERIFY` in `apworld/promenade/data.py`)

Guesses are always on the strict side, so a seed should never require something impossible, but please check:

1. Ridge ramble → Aerial amble needs the Hook.
2. "Huge tiny house" and "Who turned off the lights?" requirements (new, not in the prototype data).
3. Bag portal needs the Hook to reach.
4. In the mod: Bag without Hook behaves correctly; arcades light up with the octopus item; cog counter display
   updates after receiving items.

## Next steps

1. Install BepInEx 5 x64 in the game, build the mod, start a new save, connect to a local server, play the
   first floors (see `apworld/promenade/docs/setup_en.md`).
2. Fix what the in-game test finds, then go through the VERIFY list.
3. Later: options (exclude time attacks / hard challenges with filler items), DeathLink, carried objects as items,
   entrance randomization.
