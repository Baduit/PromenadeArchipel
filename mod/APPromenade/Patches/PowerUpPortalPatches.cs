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
}
