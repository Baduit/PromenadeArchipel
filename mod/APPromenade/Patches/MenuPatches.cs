using HarmonyLib;

namespace APPromenade.Patches
{
    /// <summary>
    /// The Hook / Bag sanctuaries end with a tutorial that needs the power-up. In the randomizer the
    /// power-up there is just a location, so a player without the item gets stuck: vanilla greys out the
    /// pause menu's "Back to hub" in these scenes, and quitting resumes at the sanctuary checkpoint.
    /// These patches enable that option there and send the player back to the hub.
    /// </summary>
    internal static class SanctuaryExit
    {
        public static bool InPowerUpSanctuary
        {
            get
            {
                var scene = Global.mainController.sceneController.currentActiveScene;
                return scene == SceneIndex.PowerUp_Hook || scene == SceneIndex.PowerUp_Backpack;
            }
        }

        /// <summary>The non-scene reasons vanilla greys the option out (cutscene, teleport in progress, dying...).</summary>
        public static bool BlockedByPlayerState()
        {
            var main = Global.mainController;
            var player = Global.player;
            return player.playerInput.deactivatePlayerInput
                || player.lockedSubState == Player.LockedSubState.HandsUp
                || (main.mainCamera.teleporting && main.mainCamera.teleporting.state != TeleportPoint.State.TransitionOut)
                || main.isTeleportedBySpaceship
                || main.isWalkingToTheEnd
                || player.hp <= 0
                || (player.state == Player.PlayerState.Locked
                    && (player.lockedSubState == Player.LockedSubState.GoToDestination
                        || player.lockedSubState == Player.LockedSubState.Cinematic))
                || player.playerSprite.respawn;
        }
    }

    [HarmonyPatch(typeof(MenusItem), nameof(MenusItem.HandleItemColor))]
    internal static class SanctuaryExitMenuItemPatch
    {
        private static void Postfix(MenusItem __instance)
        {
            if (!GameBridge.Active || __instance.isSelectable || !SanctuaryExit.InPowerUpSanctuary) return;
            if (SanctuaryExit.BlockedByPlayerState()) return;
            __instance.originalColor = __instance.originalColorException;
            // `text` is a TMP_Text; going through Traverse spares a TextMeshPro reference (and the CI game refs).
            Traverse.Create(__instance).Field("text").Property("color").SetValue(__instance.originalColor);
            __instance.isSelectable = true;
        }
    }

    /// <summary>Vanilla has no hub teleport for the sanctuaries and returns early; use the intro cave's pillow hole into the hub.</summary>
    [HarmonyPatch(typeof(PauseWindow), nameof(PauseWindow.HandleTeleportFromMenu))]
    internal static class SanctuaryExitTeleportPatch
    {
        private static bool Prefix(PauseWindow __instance)
        {
            if (!GameBridge.Active || !SanctuaryExit.InPowerUpSanctuary) return true;
            var item = __instance.menusItems[__instance.currentItem];
            if (!item.isSelectable || item.alternateTitle != MenusItem.ItemTitle.BACK_TO_HUB) return true;
            var teleport = Global.mainController.teleportToHubFromCave;
            if (!teleport) return true;

            // Same cleanup vanilla does before any menu teleport.
            var player = Global.player;
            if (Global.camera.teleporting) Global.camera.teleporting.Stop();
            if (player.state == Player.PlayerState.Hooked || player.state == Player.PlayerState.Pulled)
                player.ReleaseHook(UnityEngine.Vector2.zero);
            if (player.baggedObject) player.DestroyBackPackContent();
            if (player.grabbedObject) player.DropObject(_forcedDrop: true);
            if (player.Grab.gameObject.activeSelf && player.Grab.timeLiving > 0f)
            {
                player.Grab.DropObject();
                player.Grab.SetInactive();
            }

            teleport.StartTeleporting();
            Global.mainController.playerIsDead = true;
            Global.mainController.menuManager.ClosePauseMenu();
            Global.PauseGame(_paused: false);
            return false;
        }
    }
}
