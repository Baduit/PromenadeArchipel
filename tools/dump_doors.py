"""
Dump every teleport (TeleportPoint and subclasses) of Promenade's scenes, to build mod/APPromenade/DoorTable.cs.

Needs the game installed, plus UnityPy and TypeTreeGeneratorAPI (`pip install UnityPy TypeTreeGeneratorAPI`):
    python tools/dump_doors.py [--game "C:\\...\\steamapps\\common\\Promenade"] > doors.tsv
    python tools/dump_doors.py --table   # rewrites mod/APPromenade/DoorTable.cs

The first form prints one line per teleport: scene, GameObject path, destination world position, scenesToLoad,
pressUpRequired, moveToRoot and the teleport's own position. Scenes are loaded additively and share world
coordinates, so a destination position is enough to send the player anywhere once the right scenes are loaded.

The second form writes the shuffled doors of apworld/promenade/data.py (DOORS) with, for each door side, its
teleport objects and its arrival: where the player lands when entering through that side, which is the destination
of the other side of the vanilla door.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

DEFAULT_GAME = r"C:\Program Files (x86)\Steam\steamapps\common\Promenade"
ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "mod" / "APPromenade" / "DoorTable.cs"

# Teleport objects of each door side (keys of data.DOORS): scene, GameObject paths. Trials have two exits (the
# entrance door and the one at the finish), both lead back out and both are shuffled together.
DOOR_OBJECTS: dict[str, tuple[str, tuple[str, ...]]] = {
    "elevator1_floor_door": ("Hub2", ("SceneContent/Atolls/Atoll_1/LeftPart/PillowHolePackage/TeleportPoint",)),
    "sandy_floor_door": ("TheBeach", ("SceneContent/Respawn/TinyPillowPackage/TeleportPoint",)),
    "elevator3_floor_door": ("Hub2", ("SceneContent/Atolls/Atoll_2/RightPart/PillowHolePackage (1)/TeleportPoint",)),
    "verdant_floor_door": ("TheGarden", ("SceneContent/FirstIsle/TinyPillowPackage/TeleportPoint",)),
    "elevator4_floor_door": ("Hub2", ("SceneContent/Atolls/Atoll_3/RightPart/PillowHolePackage (1)/TeleportPoint",)),
    "jungle_floor_door": ("MayaLand", ("SceneContent/MiddlePart/TinyPillowPackage/TeleportPoint",)),
    "elevator5_floor_door": ("Hub2", ("SceneContent/Atolls/Atoll_4/RightPart/PillowHolePackage (3)/TeleportPoint",)),
    "ridge_floor_door": ("Mountain_Bottom", ("SceneContent/Bottom/TinyPillowPackage/TeleportPoint",)),
    "elevator6_floor_door": ("Hub2", ("SceneContent/Atolls/Atoll_5/RightPart/PillowHolePackage (3)/TeleportPoint",)),
    "frosty_floor_door": ("FrozenLand", ("SceneContent/MiddlePart/TinyPillowPackage/TeleportPoint",)),
    "swift_movement_trial_door": ("Hub2", ("SceneContent/Atolls/Atoll_1/MiddlePart/MagicDoor",)),
    "swift_movement_trial_exit": ("Hub_Trial_1", ("SceneContent/Part_0/MagicDoor_Inside (1)",
                                                  "SceneContent/Part_Final/MagicDoor_Inside")),
    "slinghop_trial_door": ("Hub2", ("SceneContent/Atolls/Atoll_2/RightPart/MagicDoor",)),
    "slinghop_trial_exit": ("Hub_Trial_2", ("SceneContent/Part_0/MagicDoor_Inside (1)",
                                            "SceneContent/Part_6/MagicDoor_Inside")),
    "experts_trial_door": ("Hub2", ("SceneContent/Atolls/Atoll_2/LeftPart/MagicDoor",)),
    "experts_trial_exit": ("Hub_Trial_3", ("SceneContent/Part_0/MagicDoor_Inside (1)",
                                           "SceneContent/Part_Final/MagicDoor_Inside")),
    "cannons_trial_door": ("TheBeach", ("SceneContent/LightHouse/MagicDoor",)),
    "cannons_trial_exit": ("TheBeach_InsideLightHouse", ("SceneContent/MagicDoor_Inside",
                                                         "SceneContent/MagicDoor_Inside (1)")),
    "thorns_trial_door": ("TheGarden", ("SceneContent/SleepyRock_Isle/MagicDoor",)),
    "thorns_trial_exit": ("TheGarden_Trial", ("SceneContent/Part_0/Ground/MagicDoor_Inside",
                                              "SceneContent/Part_Final/Ground/MagicDoor_Inside (2)")),
    "ziplines_trial_door": ("TreeHouses", ("SceneContent/Hangers/MagicDoor",)),
    "ziplines_trial_exit": ("TreeHouses_Trial", ("SceneContent/Part_0/MagicDoor_Inside",
                                                 "SceneContent/Part_Final/MagicDoor_Inside (1)")),
    "chimpanzips_trial_door": ("MayaLand", ("SceneContent/MayanStructure/MagicDoor",)),
    "chimpanzips_trial_exit": ("MayaLand_Trial", ("SceneContent/Part_0/MagicDoor_Inside (1)",
                                                  "SceneContent/Part_Final/MagicDoor_Inside (2)")),
    "spitty_plants_trial_door": ("MoleTunnels", ("SceneContent/ToTheMoleArea/MagicDoor",)),
    "spitty_plants_trial_exit": ("MoleTunnels_Trial", ("SceneContent/Part_/MagicDoor_Inside (1)",
                                                       "SceneContent/Part_Final/MagicDoor_Inside (1)")),
    "vertiginous_heights_trial_door": ("Mountain_Summit", ("SceneContent/SceneContent_Summit/Summit/MagicDoor",)),
    "vertiginous_heights_trial_exit": ("Mountain_Trial", ("SceneContent/MagicDoor_Inside (2)",
                                                          "SceneContent/MagicDoor_Inside (3)")),
    "paper_plane_trial_door": ("Mountain_Summit", ("FlyingPaperBoat/MagicDoor",)),
    "paper_plane_trial_exit": ("AirShip_Trial", ("SceneContent/Part_0/MagicDoor_Inside (1)",
                                                 "SceneContent/Part_Final/MagicDoor_Inside (2)")),
    "snowballs_trial_door": ("FrozenLand", ("SceneContent/LeftMountain/MagicDoor",)),
    "snowballs_trial_exit": ("FrozenLand_Trial", ("SceneContent/Part_0/MagicDoor_Inside (1)",
                                                  "SceneContent/Part_Final/MagicDoor_Inside (2)")),
    "golem_lair_door": ("TheGarden", ("SceneContent/DungeonEntrance/AncientDungeonDoor/TeleportPoint",)),
    "golem_lair_exit": ("TheGarden_Dungeon", ("SceneContent/Intro/TeleportPoint",)),
    "mr_boss_lair_door": ("Mountain_Summit", ("SceneContent/SceneContent_AirShip/TowardsTheDungeon/ResizingDoor (1)",)),
    "mr_boss_lair_exit": ("AirShip_Dungeon", ("SceneContent/Hub/Floor/TeleportPoint (1)",)),
    "comedian_lair_door": ("SpookyHotel", ("SceneContent/InsideHotel/Attic/TeleportPoint",)),
    "comedian_lair_exit": ("SpookyHotel_Dungeon", ("SceneContent/TeleportPoint",)),
}

# Mirror of the game's SceneIndex enum (Assembly-CSharp).
SCENE_INDEX = [
    "None", "TheBeach", "TheBeach_InsideLightHouse", "TheSpace_Dungeon", "TheGarden", "TheGarden_Trial",
    "BluePrintRoom", "TreeHouses", "TreeHouses_Trial", "TheSpace", "TheSpace_Trial", "AirShip_Dungeon", "Hub",
    "AirShip", "AirShip_Trial", "Mountain", "Mountain_Trial", "MayaLand", "MayaLand_Trial", "MayaLand_Dungeon",
    "MoleTunnels", "MoleTunnels_Trial", "MoleTunnels_Infiltration", "TheGarden_Dungeon", "Mountain_Bottom",
    "Mountain_Summit", "FrozenLand", "FrozenLand_Trial", "SpookyHotel", "SpookyHotel_Trial", "SpookyHotel_Dungeon",
    "TheStorm", "Farewell", "Hub2", "IntroCave", "Hub_Trial_1", "Hub_Trial_2", "Hub_Trial_3", "EmptySlot_5",
    "Arcade_SpaceInvader", "Arcade_Pong", "Arcade_Breakout", "Arcade_Bubble", "Arcade_Basket", "PoulpLiberation_0",
    "PoulpLiberation_1", "PoulpLiberation_2", "PoulpLiberation_3", "PoulpLiberation_4", "PowerUp_Hook",
    "PowerUp_Backpack", "SpookyHotel_Nightmare", "FinalBossFight", "UltimateVoid_Trial_1", "UltimateVoid_Trial_2",
    "UltimateVoid_Trial_3", "Ultimate_Zone",
]


def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz)


def quat_rotate(q, v):
    x, y, z, w = q
    vx, vy, vz, _ = quat_mul(quat_mul(q, (v[0], v[1], v[2], 0.0)), (-x, -y, -z, w))
    return vx, vy, vz


def collect(game: str) -> list[dict]:
    env = UnityPy.load(game + r"\Promenade_Data")
    gen = TypeTreeGenerator(next(iter(env.objects)).assets_file.unity_version)
    gen.load_local_game(game)
    env.typetree_generator = gen

    scene_names: dict[str, str] = {}
    for obj in env.objects:
        if obj.type.name == "BuildSettings":
            for i, path in enumerate(obj.parse_as_dict()["scenes"]):
                scene_names[f"level{i}"] = path.rsplit("/", 1)[-1].removesuffix(".unity")

    objects = {(o.assets_file.name, o.path_id): o for o in env.objects}
    transforms: dict[tuple[str, int], dict] = {}
    for (file, pid), o in objects.items():
        if o.type.name in ("Transform", "RectTransform"):
            transforms[(file, pid)] = o.parse_as_dict()

    def go_name(file, go_ptr):
        go = objects.get((file, go_ptr["m_PathID"]))
        return go.parse_as_dict()["m_Name"] if go else "?"

    def world(file, tid):
        """World position, rotation, scale of a transform (composed through its parents)."""
        t = transforms[(file, tid)]
        lp, lr, ls = t["m_LocalPosition"], t["m_LocalRotation"], t["m_LocalScale"]
        pos = (lp["x"], lp["y"], lp["z"])
        rot = (lr["x"], lr["y"], lr["z"], lr["w"])
        scale = (ls["x"], ls["y"], ls["z"])
        father = t["m_Father"]["m_PathID"]
        if not father:
            return pos, rot, scale
        ppos, prot, pscale = world(file, father)
        scaled = (pos[0] * pscale[0], pos[1] * pscale[1], pos[2] * pscale[2])
        r = quat_rotate(prot, scaled)
        return ((ppos[0] + r[0], ppos[1] + r[1], ppos[2] + r[2]), quat_mul(prot, rot),
                (scale[0] * pscale[0], scale[1] * pscale[1], scale[2] * pscale[2]))

    def path(file, tid):
        t = transforms[(file, tid)]
        name = go_name(file, t["m_GameObject"])
        father = t["m_Father"]["m_PathID"]
        return f"{path(file, father)}/{name}" if father else name

    def transform_of(file, go_pid):
        go = objects[(file, go_pid)].parse_as_dict()
        for comp in go["m_Component"]:
            c = objects.get((file, comp["component"]["m_PathID"]))
            if c and c.type.name in ("Transform", "RectTransform"):
                return c.path_id
        return None

    rows: list[dict] = []
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour" or not obj.assets_file.name.startswith("level"):
            continue
        try:
            data = obj.parse_as_dict()
        except Exception:
            continue
        if "destination" not in data or "scenesToLoad" not in data:
            continue
        file = obj.assets_file.name
        tid = transform_of(file, data["m_GameObject"]["m_PathID"])
        dest = data["destination"]
        dest_pos = None
        if dest["m_PathID"] and dest["m_FileID"] == 0 and (file, dest["m_PathID"]) in transforms:
            dest_pos = world(file, dest["m_PathID"])[0]
        rows.append({
            "scene": scene_names.get(file, file),
            "path": path(file, tid) if tid else "?",
            "destination": dest_pos,
            "scenes": [SCENE_INDEX[i] if 0 <= i < len(SCENE_INDEX) else str(i) for i in data["scenesToLoad"]],
            "press_up": int(data.get("pressUpRequired", 0)),
            "move_to_root": int(data.get("moveToRoot", 0)),
            "position": world(file, tid)[0] if tid else None,
            # PillowHoleTeleport: the jump out of the hole on arrival
            "launch": (data.get("velocityX", 0.0), data.get("velocityAfterTeleport", 0.0)),
            "facing": data.get("forceFacingDirection", 0),
            # How the player arrives: these belong to the teleport taken, so a shuffled door uses those of the
            # teleport that leads to its arrival in vanilla.
            "free_camera": int(data.get("freeCameraOnArrival", 1)),
            "zoom": data.get("zoomValueIfFreeCamOnArrival", 0.0),
            "locked": int(data.get("lockPlayerAfterTransition", 0)),
            "grounded": int(data.get("groundedOnArrival", 0)),
            "set_facing": data.get("setFacingDirection", 0),
        })
    return sorted(rows, key=lambda r: (r["scene"], r["path"]))


def print_rows(rows: list[dict]) -> None:
    print("scene\tpath\tdestination\tscenesToLoad\tpressUp\tmoveToRoot\tposition")
    for r in rows:
        dest, pos = r["destination"], r["position"]
        print("\t".join(map(str, (
            r["scene"], r["path"], "" if dest is None else f"{dest[0]:.3f},{dest[1]:.3f},{dest[2]:.3f}",
            "+".join(r["scenes"]), r["press_up"], r["move_to_root"], "" if pos is None else f"{pos[0]:.1f},{pos[1]:.1f}",
        ))))


def write_table(rows: list[dict]) -> None:
    sys.path.insert(0, str(ROOT / "apworld" / "promenade"))
    from data import DOORS  # data.py only needs the standard library

    keys = {key for door in DOORS for key in (door.outer_key, door.inner_key)}
    assert keys == set(DOOR_OBJECTS), f"DOOR_OBJECTS and data.DOORS differ: {keys ^ set(DOOR_OBJECTS)}"
    by_object = {(r["scene"], r["path"]): r for r in rows}

    def teleports(key: str) -> list[dict]:
        scene, paths = DOOR_OBJECTS[key]
        return [by_object[(scene, p)] for p in paths]

    lines = []
    for door in DOORS:
        for key, other in ((door.outer_key, door.inner_key), (door.inner_key, door.outer_key)):
            # Entering through `key` lands where the other side of the vanilla door leads.
            leading_in = teleports(other)[0]
            dest = leading_in["destination"]
            scenes = [s for s in leading_in["scenes"] if s != "None"]
            scene, paths = DOOR_OBJECTS[key]
            # Some teleports move to the scene root in Awake (moveToRoot), which changes their path but not their
            # world position: the mod finds them by position.
            positions_cs = ", ".join(f"new Vector2({r['position'][0]:.1f}f, {r['position'][1]:.1f}f)"
                                     for r in teleports(key))
            scenes_cs = ", ".join(f"SceneIndex.{s}" for s in scenes)
            (launch_x, launch_y), facing = leading_in["launch"], leading_in["facing"]
            flags = ", ".join("true" if leading_in[f] else "false" for f in ("free_camera", "locked", "grounded"))
            lines.append(
                f'            // {" | ".join(paths)}\n'
                f'            ["{key}"] = new DoorInfo(SceneIndex.{scene}, new[] {{ {positions_cs} }},\n'
                f'                new Vector3({dest[0]:.3f}f, {dest[1]:.3f}f, {dest[2]:.3f}f), '
                f'new[] {{ {scenes_cs} }},\n'
                f'                new Vector2({launch_x:.1f}f, {launch_y:.1f}f), {facing}, '
                f'{flags}, {leading_in["zoom"]:.1f}f, {leading_in["set_facing"]}),'
            )
    TABLE.write_text(TABLE_TEMPLATE.replace("{entries}", "\n".join(lines)), encoding="utf-8", newline="\n")
    print(f"Wrote {TABLE}")


TABLE_TEMPLATE = """// Generated by tools/dump_doors.py --table from the game scenes and apworld/promenade/data.py. Do not edit.
using System.Collections.Generic;
using UnityEngine;

namespace APPromenade
{
    public sealed class DoorInfo
    {
        /// <summary>Scene and world positions of the teleports of this door side.</summary>
        public readonly SceneIndex Scene;
        public readonly Vector2[] Positions;
        /// <summary>Where the player lands when entering through this door side, and the scenes to load for it.</summary>
        public readonly Vector3 Arrival;
        public readonly SceneIndex[] ArrivalScenes;
        /// <summary>Jump out of a pillow hole on arrival (x and y velocity, zero for none), and the facing it forces.</summary>
        public readonly Vector2 ArrivalLaunch;
        public readonly int ArrivalFacing;
        /// <summary>Arrival settings of the teleport that leads there in vanilla (TeleportPoint fields).</summary>
        public readonly bool FreeCameraOnArrival, LockPlayerAfterTransition, GroundedOnArrival;
        public readonly float ZoomValueIfFreeCamOnArrival;
        public readonly int SetFacingDirection;

        public DoorInfo(SceneIndex scene, Vector2[] positions, Vector3 arrival, SceneIndex[] arrivalScenes,
                        Vector2 arrivalLaunch, int arrivalFacing, bool freeCameraOnArrival,
                        bool lockPlayerAfterTransition, bool groundedOnArrival, float zoomValueIfFreeCamOnArrival,
                        int setFacingDirection)
        {
            Scene = scene;
            Positions = positions;
            Arrival = arrival;
            ArrivalScenes = arrivalScenes;
            ArrivalLaunch = arrivalLaunch;
            ArrivalFacing = arrivalFacing;
            FreeCameraOnArrival = freeCameraOnArrival;
            LockPlayerAfterTransition = lockPlayerAfterTransition;
            GroundedOnArrival = groundedOnArrival;
            ZoomValueIfFreeCamOnArrival = zoomValueIfFreeCamOnArrival;
            SetFacingDirection = setFacingDirection;
        }
    }

    public static class DoorTable
    {
        public static readonly Dictionary<string, DoorInfo> Doors = new Dictionary<string, DoorInfo>
        {
{entries}
        };
    }
}
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--game", default=DEFAULT_GAME, help="Promenade install folder")
    parser.add_argument("--table", action="store_true", help="write mod/APPromenade/DoorTable.cs")
    args = parser.parse_args()
    rows = collect(args.game)
    if args.table:
        write_table(rows)
    else:
        print_rows(rows)


if __name__ == "__main__":
    main()
