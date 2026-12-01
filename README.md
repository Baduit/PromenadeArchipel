# Promenade Archipelle
An Archipelago randomizer for _Promenade_

It randomizes the cogs, cog pieced, the hook, bag and octopuses into an Archipelago multiworld. See https://archipelago.gg/ for more information about Archipelago itself. 

This repo contains both the code to create the AP World and the code of the _Promenade_ mod.

It is still in early development. 

## How to use
See setup guide [here](apworld/promenade/docs/setup_en.md)

## Next steps
* Corrections and bug fixes they are probably still some errors in the requirements for some cogs and doors between rooms
* Add the postcards in the randomized items
* Randomize rooms
* Add options different win conditions (100%, all postcards, also have all octopuses for example)

## How to help
The simplest way to help is to play _Promenade_ with this Archipelago randomizer and open issues if you find bugs. Most of the data comes from manually checking the game and sometimes using also the game data so the process is quite error prone

You are also welcome to open PR, vibe coded PR are ok (most of the code is already vibe coded) but that does not mean that PR won't be checked before merging.
For the commit we follow gitmoji convention https://gitmoji.dev/

## CI and the game DLLs
The mod compiles against the game's DLLs, which cannot be published. CI uses `mod/game-refs.tar.gz.gpg`: reference assemblies (signatures only, no method bodies) of those DLLs, encrypted with the `GAME_REFS_PASSPHRASE` repository secret. Pull requests from forks cannot read that secret, so their mod build is skipped.

When the game updates or the mod references a new game DLL, regenerate the file from Git Bash with the game installed:
```bash
GAME_REFS_PASSPHRASE='...' tools/pack-game-refs.sh
```



