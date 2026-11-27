namespace APPromenade
{
    /// <summary>
    /// Archipelago ids. Must match apworld/promenade/locations.py and items.py exactly.
    /// </summary>
    public static class LocationIds
    {
        public const long CogBase = 1000;
        public const int BossCogIndex = 99;
        public const long HookPowerUp = 9001;
        public const long BagPowerUp = 9002;
        public const long LiberationBase = 9100;

        public static long Cog(DataController.Zone zone, int cogId) => CogBase + (int)zone * 100 + cogId;
        public static long BossCog(DataController.Zone zone) => CogBase + (int)zone * 100 + BossCogIndex;
        public static long Liberation(int index) => LiberationBase + index;
    }

    public static class ItemIds
    {
        public const long CogPiece = 1;
        public const long FullCog = 2;
        public const long Hook = 10;
        public const long Bag = 11;
        public const long OrangeOctopus = 20; // Elder King (Space)     -> OctoRetro: Tennis
        public const long YellowOctopus = 21; // Golem (Garden)         -> OctoRetro: The invaders
        public const long BlueOctopus = 22;   // Masked Demon (Maya)    -> OctoRetro: Brick break
        public const long GreenOctopus = 23;  // Mr Boss (Flying ship)  -> OctoRetro: Bubble Pop
        public const long PinkOctopus = 24;   // Comedian (Spooky)      -> OctoRetro: Basketball

        /// <summary>Arcade cabinets check "bossBeaten" of this zone in vanilla; we check the octopus item instead.</summary>
        public static long OctopusForZone(DataController.Zone zone)
        {
            switch (zone)
            {
                case DataController.Zone.Space: return OrangeOctopus;
                case DataController.Zone.TheGarden: return YellowOctopus;
                case DataController.Zone.MayaLand: return BlueOctopus;
                case DataController.Zone.FlyingShip: return GreenOctopus;
                case DataController.Zone.SpookyHotel: return PinkOctopus;
                default: return -1;
            }
        }
    }
}
