# Promenade Archipelago setup guide

## Required software

- Promenade (Steam, Windows)
- [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) x64 (Mono build, version 5.4.x)
- The `APPromenade` plugin (`APPromenade.zip` from the releases: `APPromenade.dll` + `Archipelago.MultiClient.Net.dll`)
- Archipelago 0.6.8 or newer, with `promenade.apworld` in its `custom_worlds` folder

## Installation

1. Extract BepInEx 5 x64 into the Promenade game folder (next to `Promenade.exe`).
2. Start the game once and quit: a `BepInEx/plugins` folder appears.
3. Extract `APPromenade.zip` into `BepInEx/plugins/`, so the plugin files end up in `BepInEx/plugins/APPromenade/`.

## Playing

1. Generate a game with a Promenade YAML (game: `Promenade`) and host it.
2. **Start a new save file** in Promenade (an existing save already has cogs collected).
3. In the "Archipelago" window (top-left, F8 toggles it), enter host, slot name and password, then Connect.

Items are re-synchronized from the server every time you connect; cogs picked up while disconnected are sent
the next time you connect.
