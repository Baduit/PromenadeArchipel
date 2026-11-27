using System.Collections.Generic;

namespace APPromenade
{
    /// <summary>What the player has received from Archipelago, derived from the server's item list.</summary>
    public static class ItemState
    {
        public static int CogPieces;   // single pieces + 3 * full cogs
        public static bool Hook;
        public static bool Bag;
        public static readonly HashSet<long> Octopuses = new HashSet<long>();

        public static void Refresh(ArchipelagoClient client)
        {
            var counts = client.ReceivedCounts();
            int Get(long id) => counts.TryGetValue(id, out var n) ? n : 0;

            CogPieces = Get(ItemIds.CogPiece) + 3 * Get(ItemIds.FullCog);
            Hook = Get(ItemIds.Hook) > 0;
            Bag = Get(ItemIds.Bag) > 0;
            Octopuses.Clear();
            for (long id = ItemIds.OrangeOctopus; id <= ItemIds.PinkOctopus; id++)
                if (Get(id) > 0) Octopuses.Add(id);

            GameBridge.ApplyItems();
        }
    }

    /// <summary>Small helpers that read/write the game state.</summary>
    public static class GameBridge
    {
        /// <summary>The randomizer is "active" when connected; otherwise the game runs vanilla.</summary>
        public static bool Active => Plugin.Client != null && Plugin.Client.Connected;

        public static DataController Data => Global.mainController != null ? Global.mainController.GetDataController() : null;

        public static void ApplyItems()
        {
            if (!Active) return;
            Data?.ComputeCogCollected_Total(); // patched: uses ItemState.CogPieces
            ApplyAbilities();
        }

        /// <summary>Force hook/bag to match the AP items (called on refresh and every frame, cheap when unchanged).</summary>
        public static void ApplyAbilities()
        {
            var player = Global.player;
            if (!Active || player == null || player.playerSprite == null) return;

            if (ItemState.Bag && !player.backpackEnabled) player.EnableBackPackPowerUp(); // also enables the hook...
            if (!ItemState.Bag && player.backpackEnabled) player.DisableBackPackPowerUp();
            if (ItemState.Hook && !player.hookEnabled) player.EnableHookPowerUp();
            if (!ItemState.Hook && player.hookEnabled) player.DisableHookPowerUp(); // ...so re-check the hook after
        }

        /// <summary>Send every cog already marked collected in the save (e.g. picked up while offline).</summary>
        public static void ResendCollectedLocations(ArchipelagoClient client)
        {
            var data = Data;
            if (data?.data == null) return;
            foreach (var pair in data.data)
            {
                var info = pair.Value;
                if (info.cogs != null)
                    for (int i = 0; i < info.cogs.Length; i++)
                        if (info.cogs[i].collected) client.SendLocation(LocationIds.Cog(pair.Key, i));
                if (info.bossExists && info.bossBeaten) client.SendLocation(LocationIds.BossCog(pair.Key));
            }
            if (data.GetEventInfo(DataController.Zone.Hub0, Patches.GoalPatch.FinalBossEventIndex) != DataController.EventState.False)
                client.SendGoal();
        }
    }
}
