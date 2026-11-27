using HarmonyLib;

namespace APPromenade.Patches
{
    /// <summary>
    /// Picking up a cog sends its location instead of giving the cog. The cog is still marked collected
    /// (so it disappears and shows in the book); the cog counter comes from Archipelago items only.
    /// </summary>
    [HarmonyPatch(typeof(DataController), nameof(DataController.CollectCog))]
    internal static class CollectCogPatch
    {
        private static bool Prefix(DataController __instance, int _id, DataController.Zone _zone, ref bool __result)
        {
            if (!GameBridge.Active) return true;
            if (_id < 0 || __instance.data[_zone].cogs[_id].collected)
            {
                __result = false;
                return false;
            }

            __instance.data[_zone].cogs[_id].collected = true;
            Plugin.Client.SendLocation(LocationIds.Cog(_zone, _id));
            __instance.ComputeCogCollected_Total();
            SaveManager.SaveGame();
            __result = true;
            return false;
        }
    }

    /// <summary>Boss cogs: keep "bossBeaten" (the story needs it) but don't give the cog.</summary>
    [HarmonyPatch(typeof(DataController), nameof(DataController.CollectBossCog))]
    internal static class CollectBossCogPatch
    {
        private static bool Prefix(DataController __instance, DataController.Zone _zone)
        {
            if (!GameBridge.Active) return true;
            var info = __instance.data[_zone];
            if (!info.bossBeaten)
            {
                info.bossBeaten = true;
                Plugin.Client.SendLocation(LocationIds.BossCog(_zone));
                __instance.ComputeCogCollected_Total();
                SaveManager.SaveGame();
            }
            return false;
        }
    }

    /// <summary>
    /// The cog counter = cogs received from Archipelago minus cogs already delivered to elevator machines.
    /// Per-zone counts (used by the book) stay vanilla.
    /// </summary>
    [HarmonyPatch(typeof(DataController), nameof(DataController.ComputeCogCollected_Total))]
    internal static class ComputeCogCollectedTotalPatch
    {
        private static void Postfix(DataController __instance)
        {
            if (!GameBridge.Active) return;
            int total = ItemState.CogPieces;
            int held = total;
            foreach (var machine in __instance.machineInfos) held -= machine.nbCogDelivered * 3;
            if (held < 0) held = 0; // should not happen: logic only asks for cogs the player received
            __instance.cogCollected_Total = total;
            __instance.cogsHeld = held / 3;
            __instance.cogPiecesHeld = held % 3;
        }
    }
}
