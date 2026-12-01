# Promenade Archipelago setup guide

## Required software

- Promenade (Steam, Windows)
- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 or newer
- [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) for Windows x64 (`BepInEx_win_x64_5.4.x.zip`)
- From the [latest Promenade Archipelago release](https://github.com/Baduit/PromenadeArchipelle/releases/latest):
  - `promenade.apworld`: the Archipelago world
  - `APPromenade.zip`: the game mod

Take both files from the same release: a mod from one release may not work with the APWorld from another.

## Installing the APWorld

Double-click `promenade.apworld`: the Archipelago Launcher opens and installs it. If it does not, copy the file
into the `custom_worlds` folder of your Archipelago installation. Restart the Launcher afterwards.

## Installing the mod

1. Extract BepInEx into the Promenade game folder (next to `Promenade.exe`). To find that folder, right-click
   Promenade in your Steam library, then Manage > Browse local files.
2. Start the game once and quit: a `BepInEx/plugins` folder appears.
3. Extract `APPromenade.zip` into `BepInEx/plugins/`, so that you get a `BepInEx/plugins/APPromenade/` folder.

To update the mod, replace the `BepInEx/plugins/APPromenade/` folder with the one from the new release.

## Creating your options file

In the Archipelago Launcher, click "Generate Template Options": it creates a `Promenade.yaml` file with every option
and its description. Edit it, then give it to the person who generates the multiworld (or put it in your
Archipelago `Players` folder if you generate it yourself).

## Playing

1. Generate the multiworld and host it.
2. **Start a new save file** in Promenade (an existing save already has cogs collected).
3. In the "Archipelago" window (top-left, F8 toggles it), enter host, slot name and password, then Connect.

Items are re-synchronized from the server every time you connect; cogs picked up while disconnected are sent
the next time you connect.
