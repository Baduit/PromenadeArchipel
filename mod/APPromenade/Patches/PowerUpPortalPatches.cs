using HarmonyLib;
using UnityEngine;

namespace APPromenade.Patches
{
    /// <summary>
    /// Vanilla removes the Hook / Bag portal on the Great Elevator once the player has that power-up. In the
    /// randomizer the power-up comes from the AP item, so receiving it first would remove the portal before its
    /// location was ever checked. Keep the portal until the location is checked instead.
    /// </summary>
    [HarmonyPatch(typeof(DestroySelfIfPowerUpWasObtained), "Start")]
    internal static class PowerUpPortalPatch
    {
        private static bool Prefix(DestroySelfIfPowerUpWasObtained __instance)
        {
            if (!GameBridge.Active) return true;

            bool done = (__instance.checkHook && Plugin.Client.IsLocationChecked(LocationIds.HookPowerUp))
                        || (__instance.checkBackPack && Plugin.Client.IsLocationChecked(LocationIds.BagPowerUp));
            if (done)
            {
                Object.Destroy(__instance.tp);
                Object.Destroy(__instance.gameObject);
            }
            else
            {
                Global.mainController.PlaySoundMonitored(__instance.gameObject,
                    AudioDatabase.audioDatabase[AudioDatabase.AudioDB.PortalLoop], _isAttachedToObject: true);
            }
            return false;
        }
    }

    /// <summary>
    /// Inside the sanctuary, vanilla skips the boss fight and hides the power-up when the player already has it.
    /// Run the fight while the location is unchecked by hiding the ability from Awake, then restore it.
    /// </summary>
    [HarmonyPatch(typeof(AlterKid_PowerUpProtection), "Awake")]
    internal static class PowerUpBossFightPatch
    {
        private static void Prefix(AlterKid_PowerUpProtection __instance, out bool? __state)
        {
            __state = null;
            var player = Global.player;
            if (!GameBridge.Active || player == null) return;

            bool isHook = __instance.powerUp.isHook;
            if (Plugin.Client.IsLocationChecked(isHook ? LocationIds.HookPowerUp : LocationIds.BagPowerUp)) return;

            if (isHook)
            {
                __state = player.hookEnabled;
                player.hookEnabled = false;
            }
            else
            {
                __state = player.backpackEnabled;
                player.backpackEnabled = false;
            }
        }

        private static void Postfix(AlterKid_PowerUpProtection __instance, bool? __state)
        {
            if (__state == null || Global.player == null) return;
            if (__instance.powerUp.isHook) Global.player.hookEnabled = __state.Value;
            else Global.player.backpackEnabled = __state.Value;
        }
    }
}
