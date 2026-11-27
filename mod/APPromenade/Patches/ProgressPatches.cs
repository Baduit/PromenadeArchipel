using HarmonyLib;

namespace APPromenade.Patches
{
    /// <summary>Touching the Hook / Bag power-up sends its location; the ability itself comes from the AP item.</summary>
    [HarmonyPatch(typeof(PowerUp), nameof(PowerUp.SetState))]
    internal static class PowerUpPatch
    {
        private static void Postfix(PowerUp __instance, PowerUp.PowerUp_State _newState)
        {
            if (!GameBridge.Active || _newState != PowerUp.PowerUp_State.Rising) return;
            Plugin.Client.SendLocation(__instance.isHook ? LocationIds.HookPowerUp : LocationIds.BagPowerUp);
            GameBridge.ApplyAbilities(); // undo the vanilla grant if the item wasn't received yet
        }
    }

    /// <summary>Entering an octopus liberation scene (after each boss) sends that location.</summary>
    [HarmonyPatch(typeof(SceneController), nameof(SceneController.SetActiveScene))]
    internal static class LiberationPatch
    {
        private static void Postfix(SceneIndex sceneIndex)
        {
            if (!GameBridge.Active) return;
            int index = sceneIndex - SceneIndex.PoulpLiberation_0;
            if (index >= 0 && index <= 4) Plugin.Client.SendLocation(LocationIds.Liberation(index));
            GameBridge.ApplyAbilities();
        }
    }

    /// <summary>Arcade cabinets light up with the matching Octopus item instead of the boss being beaten.</summary>
    [HarmonyPatch(typeof(HolyPoulp_NearArcade), "OnEnable")]
    internal static class ArcadePatch
    {
        private static bool Prefix(HolyPoulp_NearArcade __instance)
        {
            if (!GameBridge.Active) return true;
            if (ItemState.Octopuses.Contains(ItemIds.OctopusForZone(__instance.zone)))
            {
                __instance.detectionType = TriggerDetectionType.PlayerOnly;
                __instance.animBody.gameObject.SetActive(true);
                __instance.arcadeCabinet.TurnOn();
            }
            return false;
        }
    }

    /// <summary>Hub0 event 24 is set by the final boss (Akirakid_Phase2) when it is defeated.</summary>
    [HarmonyPatch(typeof(DataController), nameof(DataController.EventOccured))]
    internal static class GoalPatch
    {
        public const int FinalBossEventIndex = 24;

        private static void Postfix(DataController.Zone _zone, int _index)
        {
            if (GameBridge.Active && _zone == DataController.Zone.Hub0 && _index == FinalBossEventIndex)
                Plugin.Client.SendGoal();
        }
    }
}
