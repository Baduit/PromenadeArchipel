using System;
using System.Collections;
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
            var menuKey = MenuReturnKey(teleport);
            if (menuKey != null) return menuKey;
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

        /// <summary>
        /// The pause menu's "back to the elevator" in a world (or its sub-world) uses its own teleport to the elevator
        /// floor, not the world's pillow hole. It counts as that pillow hole, so it follows the shuffled door too
        /// instead of opening the vanilla elevator floor.
        /// </summary>
        private static string MenuReturnKey(TeleportPoint teleport)
        {
            var main = Global.mainController;
            if (!main || !(teleport is PillowHoleTeleport)) return null;
            if (teleport == main.teleportToHubFromBeach) return "sandy_floor_door";
            if (teleport == main.teleportToHubFromGarden) return "verdant_floor_door";
            if (teleport == main.teleportToHubFromMaya) return "jungle_floor_door";
            if (teleport == main.teleportToHubFromMountain) return "ridge_floor_door";
            if (teleport == main.teleportToHubFromFrozen) return "frosty_floor_door";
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
            public float VelocityY, VelocityX; // PillowHoleTeleport only
            public int Facing;
            public bool FreeCamera, Locked, Grounded;
            public float Zoom;
            public int SetFacing;
        }

        private static readonly Dictionary<TeleportPoint, Vanilla> Changed = new Dictionary<TeleportPoint, Vanilla>();

        /// <summary>Shuffled teleport in progress and its target, for the jump out of a pillow hole on arrival.</summary>
        internal static TeleportPoint Current;
        /// <summary>Counts the redirects, to tell whether a call started one.</summary>
        internal static int Redirects;
        internal static DoorInfo CurrentTarget;
        internal static string CurrentTargetKey;

        /// <summary>
        /// Pillow hole the player just jumped out of after a shuffled door, which must not take the player again before
        /// the jump moves them out of it.
        /// </summary>
        internal static string JumpedOutOf;
        internal static float JumpedOutUntil;
        private const float JumpGraceSeconds = 0.5f;

        internal static bool InJumpGrace(TeleportPoint teleport) =>
            JumpedOutOf != null && Time.time < JumpedOutUntil && DoorState.KeyOf(teleport) == JumpedOutOf;

        internal static void StartJumpGrace(string key)
        {
            JumpedOutOf = key;
            JumpedOutUntil = Time.time + JumpGraceSeconds;
            Plugin.Log.LogInfo($"Door arrival: jump out of {key}");
        }

        private static bool Prefix(TeleportPoint __instance)
        {
            if (Global.camera.teleporting) return true; // vanilla ignores the call too

            string target = null;
            var key = GameBridge.Active ? DoorState.KeyOf(__instance) : null;
            if (key != null) DoorState.Map.TryGetValue(key, out target);

            Changed.TryGetValue(__instance, out var vanilla);
            var pillowHole = __instance as PillowHoleTeleport;
            if (target == null)
            {
                Current = null;
                if (vanilla == null) return true;
                __instance.destination = vanilla.Destination;
                __instance.scenesToLoad = vanilla.Scenes;
                __instance.exitDoor = vanilla.ExitDoor;
                SetArrival(__instance, vanilla.FreeCamera, vanilla.Locked, vanilla.Grounded, vanilla.Zoom, vanilla.SetFacing);
                if (pillowHole)
                {
                    pillowHole.velocityAfterTeleport = vanilla.VelocityY;
                    pillowHole.velocityX = vanilla.VelocityX;
                    pillowHole.forceFacingDirection = vanilla.Facing;
                }
                return true;
            }

            if (vanilla == null)
            {
                vanilla = new Vanilla
                {
                    Destination = __instance.destination,
                    Scenes = __instance.scenesToLoad,
                    ExitDoor = __instance.exitDoor,
                    FreeCamera = __instance.freeCameraOnArrival,
                    Locked = __instance.lockPlayerAfterTransition,
                    Grounded = __instance.groundedOnArrival,
                    Zoom = __instance.zoomValueIfFreeCamOnArrival,
                    SetFacing = __instance.setFacingDirection,
                };
                if (pillowHole)
                {
                    vanilla.VelocityY = pillowHole.velocityAfterTeleport;
                    vanilla.VelocityX = pillowHole.velocityX;
                    vanilla.Facing = pillowHole.forceFacingDirection;
                }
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
            // How the player arrives (camera, standing still, grounded, facing) comes from the teleport taken: use
            // that of the teleport leading there in vanilla. A trial door grounds the player, a world pillow hole
            // keeps them still until the jump out of the elevator's hole, a lair door zooms the camera...
            SetArrival(__instance, info.FreeCameraOnArrival, info.LockPlayerAfterTransition, info.GroundedOnArrival,
                       info.ZoomValueIfFreeCamOnArrival, info.SetFacingDirection);

            // The jump out of a pillow hole comes from the teleport the player takes: it must match the arrival
            // instead (jump out when arriving at a pillow hole, or the player falls back in; no jump at a door).
            if (pillowHole)
            {
                pillowHole.velocityAfterTeleport = info.ArrivalLaunch.y;
                pillowHole.velocityX = info.ArrivalLaunch.x;
                pillowHole.forceFacingDirection = info.ArrivalFacing;
            }
            Current = __instance;
            Redirects++;
            CurrentTarget = info;
            CurrentTargetKey = target;

            Plugin.Log.LogInfo($"Door {key} -> {target}");
            return true;
        }

        private static void SetArrival(TeleportPoint teleport, bool freeCamera, bool locked, bool grounded, float zoom,
                                       int setFacing)
        {
            teleport.freeCameraOnArrival = freeCamera;
            teleport.lockPlayerAfterTransition = locked;
            teleport.groundedOnArrival = grounded;
            teleport.zoomValueIfFreeCamOnArrival = zoom;
            teleport.setFacingDirection = setFacing;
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

    /// <summary>
    /// The pillow hole the player just jumped out of after a shuffled door does nothing for a moment: the player is
    /// still inside it when the jump starts and, depending on the update order, it could take them again (its own
    /// StartTeleporting also moves the camera to the hole and cuts the jump short, so it is skipped whole).
    /// </summary>
    [HarmonyPatch(typeof(PillowHoleTeleport), nameof(PillowHoleTeleport.StartTeleporting))]
    internal static class PillowHoleGracePatch
    {
        private static bool Prefix(PillowHoleTeleport __instance) => !DoorPatch.InJumpGrace(__instance);
    }

    /// <summary>
    /// The pause menu's "back to the entrance" (trials and lairs) turns on the door's lockPlayerAfterTransition, starts
    /// the teleport, then puts back the value it read before. That overwrites the arrival's value set by
    /// <see cref="DoorPatch"/> with the vanilla door's, which left the player locked with a short jump and the camera
    /// stuck when landing in a pillow hole, until the door had been taken normally once. Set it again afterwards.
    /// </summary>
    [HarmonyPatch(typeof(PauseWindow), nameof(PauseWindow.HandleTeleportFromMenu))]
    internal static class MenuReturnArrivalPatch
    {
        private static void Prefix(out int __state) => __state = DoorPatch.Redirects;

        private static void Postfix(int __state)
        {
            if (DoorPatch.Redirects == __state || !DoorPatch.Current) return;
            DoorPatch.Current.lockPlayerAfterTransition = DoorPatch.CurrentTarget.LockPlayerAfterTransition;
        }
    }

    /// <summary>
    /// Arrival of a shuffled door, which vanilla never does from that door:
    /// - Make the scene where the player lands the active one (its content is enabled then). A scene box only does it
    ///   when it sees the player come in, which it can miss when its scene stayed loaded in the background (the
    ///   door's own scene stays loaded), leaving the player falling through a scene with its content off.
    /// - Arriving at a pillow hole jumps out of it, as when coming from the vanilla pillow hole. Pillow holes jump by
    ///   themselves (their jump is set to the arrival's), other doors jump here.
    /// </summary>
    [HarmonyPatch(typeof(TeleportPoint), "ChangeState")]
    internal static class DoorArrivalPatch
    {
        /// <summary>As a pillow hole does, the player cannot steer for a moment, so the jump carries them out.</summary>
        private const float JumpWithoutInputSeconds = 0.2f;

        private static void Prefix(TeleportPoint __instance, out TeleportPoint.State __state) => __state = __instance.state;

        private static void Postfix(TeleportPoint __instance, TeleportPoint.State __state)
        {
            if (__instance != DoorPatch.Current) return;
            if (__state == TeleportPoint.State.Pause)
            {
                ActivateArrivalScene();
                return;
            }
            if (__state != TeleportPoint.State.TransitionOut) return;

            var info = DoorPatch.CurrentTarget;
            DoorPatch.Current = null;
            if (info.ArrivalLaunch == Vector2.zero) return;
            DoorPatch.StartJumpGrace(DoorPatch.CurrentTargetKey);
            if (__instance is PillowHoleTeleport) return;

            var player = Global.player;
            player.SetState(Player.PlayerState.Default);
            player.forcedHighJump = false;
            player.TransitionBetweenZone(info.ArrivalLaunch.y);
            if (info.ArrivalLaunch.x != 0f)
            {
                if (info.ArrivalFacing != 0) player.SetFacingDirection(info.ArrivalFacing);
                player.velocity.x = info.ArrivalLaunch.x * Mathf.Sign(player.facingDirection);
            }
            player.playerInput.deactivatePlayerInput = true;
            Global.mainController.StartCoroutine(GiveInputBack());
        }

        private static IEnumerator GiveInputBack()
        {
            yield return new WaitForSeconds(JumpWithoutInputSeconds);
            Global.player.playerInput.deactivatePlayerInput = false;
        }

        private static void ActivateArrivalScene()
        {
            if (Global.player.hp <= 0) return; // dying during the transition: the game respawns the player instead
            Vector2 position = Global.player.transform.position;
            foreach (var box in UnityEngine.Object.FindObjectsOfType<SceneBox>())
            {
                if (!box.boxCollider) continue;
                var bounds = box.boxCollider.bounds;
                if (position.x < bounds.min.x || position.x > bounds.max.x
                    || position.y < bounds.min.y || position.y > bounds.max.y) continue;
                if (Global.mainController.sceneController.currentActiveScene == box.sceneIndex
                    && box.sceneContent.activeSelf) return;
                Plugin.Log.LogInfo($"Door arrival: activating scene {box.sceneIndex}");
                box.TriggerEnter(Global.player.gameObject);
                return;
            }
        }
    }
}
