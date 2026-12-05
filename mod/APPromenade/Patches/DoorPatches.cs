using System;
using System.Collections.Generic;
using HarmonyLib;
using Newtonsoft.Json.Linq;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace APPromenade
{
    /// <summary>
    /// Room randomization: which door leads where, from slot data. A door key maps to the key of the door the
    /// player comes out in front of (see apworld/promenade/data.py DOORS and <see cref="DoorTable"/>).
    /// </summary>
    public static class DoorState
    {
        public static readonly Dictionary<string, string> Map = new Dictionary<string, string>();

        public static void Load(Dictionary<string, object> slotData)
        {
            Map.Clear();
            if (slotData == null || !slotData.TryGetValue("doors", out var doors) || doors == null) return;
            var obj = doors as JObject ?? JObject.FromObject(doors);
            foreach (var pair in obj)
            {
                var target = pair.Value?.ToString();
                if (!DoorTable.Doors.ContainsKey(pair.Key) || target == null || !DoorTable.Doors.ContainsKey(target))
                {
                    Plugin.Log.LogWarning($"Unknown door in slot data: {pair.Key} -> {target}");
                    continue;
                }
                Map[pair.Key] = target;
            }
            Plugin.Log.LogInfo($"Room randomization: {Map.Count} shuffled doors");
        }

        /// <summary>Door key of a teleport, found by scene and world position (paths change for moveToRoot teleports).</summary>
        public static string KeyOf(TeleportPoint teleport)
        {
            if (!Enum.TryParse(teleport.gameObject.scene.name, out SceneIndex scene)) return null;
            Vector2 position = teleport.transform.position;
            foreach (var pair in DoorTable.Doors)
            {
                if (pair.Value.Scene != scene) continue;
                foreach (var p in pair.Value.Positions)
                    if ((p - position).sqrMagnitude < 4f) return pair.Key;
            }
            return null;
        }
    }
}

namespace APPromenade.Patches
{
    /// <summary>
    /// When a shuffled door starts teleporting, send the player to the arrival of its target door instead: that
    /// door's vanilla landing spot, with the scenes vanilla loads for it. Done at the last moment so it also works
    /// for scenes loaded before connecting, and goes back to vanilla when disconnected.
    /// </summary>
    [HarmonyPatch(typeof(TeleportPoint), nameof(TeleportPoint.StartTeleporting))]
    internal static class DoorPatch
    {
        private sealed class Vanilla
        {
            public Transform Destination;
            public List<SceneIndex> Scenes;
            public ExitDoor ExitDoor;
            public Transform Arrival;
        }

        private static readonly Dictionary<TeleportPoint, Vanilla> Changed = new Dictionary<TeleportPoint, Vanilla>();

        private static void Prefix(TeleportPoint __instance)
        {
            if (Global.camera.teleporting) return; // vanilla ignores the call too

            string target = null;
            var key = GameBridge.Active ? DoorState.KeyOf(__instance) : null;
            if (key != null) DoorState.Map.TryGetValue(key, out target);

            Changed.TryGetValue(__instance, out var vanilla);
            if (target == null)
            {
                if (vanilla == null) return;
                __instance.destination = vanilla.Destination;
                __instance.scenesToLoad = vanilla.Scenes;
                __instance.exitDoor = vanilla.ExitDoor;
                return;
            }

            if (vanilla == null)
            {
                vanilla = new Vanilla
                {
                    Destination = __instance.destination,
                    Scenes = __instance.scenesToLoad,
                    ExitDoor = __instance.exitDoor,
                };
                CleanUp();
                Changed[__instance] = vanilla;
            }

            var info = DoorTable.Doors[target];
            if (vanilla.Arrival == null)
            {
                // A transform of our own: some doors share or move theirs (TeleportDestinationChanger...).
                var go = new GameObject("APPromenade door arrival");
                SceneManager.MoveGameObjectToScene(go, __instance.gameObject.scene);
                vanilla.Arrival = go.transform;
            }
            vanilla.Arrival.position = info.Arrival;
            __instance.destination = vanilla.Arrival;

            // Like TeleportPoint.Awake, keep the door's own scene loaded until the transition is over.
            var scenes = new List<SceneIndex>(info.ArrivalScenes);
            if (scenes.Count > 0 && Enum.TryParse(__instance.gameObject.scene.name, out SceneIndex own) && !scenes.Contains(own))
                scenes.Add(own);
            __instance.scenesToLoad = scenes.Count > 0 ? scenes : new List<SceneIndex> { SceneIndex.None };
            __instance.exitDoor = null; // it would put back a vanilla destination during the transition

            Plugin.Log.LogInfo($"Door {key} -> {target}");
        }

        /// <summary>Forget teleports of unloaded scenes.</summary>
        private static void CleanUp()
        {
            var dead = new List<TeleportPoint>();
            foreach (var teleport in Changed.Keys)
                if (!teleport) dead.Add(teleport);
            foreach (var teleport in dead) Changed.Remove(teleport);
        }
    }
}
