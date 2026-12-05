# Contributing

## Building

`tools/build.ps1` builds `promenade.apworld` and the BepInEx plugin into `dist/`. It needs a clone of [Archipelago](https://github.com/ArchipelagoMW/Archipelago) next to this repo and the game installed (pass `-GameDir` if it is not in the default Steam folder).

## CI and the game DLLs

The mod compiles against the game's DLLs, which cannot be published. CI uses `mod/game-refs.tar.gz.gpg` instead: reference assemblies of those DLLs (signatures only, no method bodies), encrypted with the `GAME_REFS_PASSPHRASE` repository secret. Pull requests from forks cannot read that secret, so their mod build is skipped.

When the game updates or the mod references a new game DLL, regenerate the file from Git Bash with the game installed, then commit it:

```bash
GAME_REFS_PASSPHRASE='...' tools/pack-game-refs.sh
```

## Door data (room randomization)

`mod/APPromenade/DoorTable.cs` is generated from the game scenes by `tools/dump_doors.py`, which needs UnityPy and the game installed:

```bash
pip install UnityPy TypeTreeGeneratorAPI
python tools/dump_doors.py > doors.tsv      # every teleport of every scene, to find doors
python tools/dump_doors.py --table          # regenerate DoorTable.cs
```

Door keys are shared between `DOORS` in `apworld/promenade/data.py` and `DOOR_OBJECTS` in the tool, which lists the teleport objects of each door side. Regenerate the table when either changes or when the game updates.

## Releasing

Push a `major.minor.patch` tag. It must match `world_version` in `apworld/promenade/archipelago.json` and `Version` in `mod/APPromenade/Plugin.cs`. The release gets `promenade.apworld` and `APPromenade.zip`.

`python tools/bump_version.py x.y.z` updates those versions, commits them and creates the tag, then prints the push command.
