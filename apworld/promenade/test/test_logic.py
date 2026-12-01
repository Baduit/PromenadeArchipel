from . import PromenadeTestBase
from ..data import BOSS_COG_NAMES, COGS, ELEVATOR, ELEVATOR_COGS_CUMULATIVE, FULL_COGS
from ..items import COG_PIECE, FULL_COG
from ..locations import LOCATION_NAME_TO_ID, LOCATION_TABLE


class PromenadeLogicTest(PromenadeTestBase):
    def give(self, name: str, count: int = 1) -> None:
        """collect_by_name collects every copy in the pool; this collects exactly `count`."""
        self.collect([self.world.create_item(name) for _ in range(count)])


class TestData(PromenadeLogicTest):
    def test_pool_matches_locations(self) -> None:
        self.assertEqual(len(self.multiworld.itempool) + 5, len(LOCATION_TABLE))  # 5 locked ultimate cogs

    def test_vanilla_cog_counts(self) -> None:
        # 155 cogs in the game data (5 of them full cogs) + 5 boss cogs = 180 pieces, like the game's achievement.
        self.assertEqual(len(COGS), 155)
        pieces = (len(COGS) - len(FULL_COGS)) + 3 * (len(FULL_COGS) + len(BOSS_COG_NAMES))
        self.assertEqual(pieces, 180)

    def test_ids_unique(self) -> None:
        self.assertEqual(len(set(LOCATION_NAME_TO_ID.values())), len(LOCATION_NAME_TO_ID))


class TestElevator(PromenadeLogicTest):
    def test_floors_need_cogs(self) -> None:
        self.assertTrue(self.can_reach_region(ELEVATOR[0]))
        self.assertFalse(self.can_reach_region(ELEVATOR[1]))
        self.give(COG_PIECE, 3)
        self.assertTrue(self.can_reach_region(ELEVATOR[1]))
        self.assertFalse(self.can_reach_region(ELEVATOR[2]))
        self.give(FULL_COG)
        self.assertTrue(self.can_reach_region(ELEVATOR[2]))

    def test_top_floor(self) -> None:
        self.give(COG_PIECE, 3 * ELEVATOR_COGS_CUMULATIVE[-1] - 1)
        self.assertFalse(self.can_reach_region(ELEVATOR[7]))
        self.give(COG_PIECE)
        self.assertTrue(self.can_reach_region(ELEVATOR[7]))


class TestHook(PromenadeLogicTest):
    def test_cosmic_needs_hook(self) -> None:
        self.give(COG_PIECE, 3)
        self.assertTrue(self.can_reach_region("Sandy stroll"))
        self.assertFalse(self.can_reach_region("Cosmic cruise"))
        self.give("Hook")
        self.assertTrue(self.can_reach_region("Cosmic cruise"))

    def test_arcade_needs_octopus(self) -> None:
        self.give(COG_PIECE, 3)
        loc = "Great Elevator 1 - OctoRetro: Tennis"
        self.assertFalse(self.can_reach_location(loc))
        self.give("Orange Octopus")
        self.assertTrue(self.can_reach_location(loc))


class TestGoal(PromenadeLogicTest):
    def test_goal_needs_bosses(self) -> None:
        self.give(COG_PIECE, 99)
        self.assertTrue(self.can_reach_region(ELEVATOR[7]))
        self.assertBeatable(False)
        self.give("Hook")
        self.give("Bag")
        self.assertBeatable(True)


class TestFinalBossLever(PromenadeLogicTest):
    def test_any_three_bosses_open_the_door(self) -> None:
        from BaseClasses import ItemClassification
        from ..data import LAIRS
        from ..items import PromenadeItem

        final_boss = self.world.get_location("Final boss")
        for lair in LAIRS[2:]:  # the last three bosses, not the first ones
            self.assertFalse(final_boss.access_rule(self.multiworld.state))
            self.collect(PromenadeItem(lair.boss_event, ItemClassification.progression, None, self.player))
        self.assertTrue(final_boss.access_rule(self.multiworld.state))


class TestPadlock(PromenadeLogicTest):
    def test_padlock_needs_the_frosty_key(self) -> None:
        padlock = "Great Elevator 3 - The magic padlock's mystery"
        self.give("Hook")
        self.give("Bag")
        self.give(COG_PIECE, 15)  # floor 3, where the padlock is, but not Frosty footpath on floor 6
        self.assertTrue(self.can_reach_region(ELEVATOR[3]))
        self.assertFalse(self.can_reach_location(padlock))
        self.give(COG_PIECE, 99 - 15)
        self.assertTrue(self.can_reach_location(padlock))


class TestMuseum(PromenadeLogicTest):
    def test_onion_pair_needs_no_power_up(self) -> None:
        onions = "Great Elevator 2 - It belongs in a museum (onions)"
        self.give(COG_PIECE, 3)  # the beach, but not the museum floor yet
        self.assertFalse(self.can_reach_location(onions))
        self.give(COG_PIECE, 96)
        self.assertTrue(self.can_reach_location(onions))

    def test_rocket_needs_the_bag(self) -> None:
        self.give(COG_PIECE, 99)
        self.give("Hook")
        self.assertFalse(self.can_reach_location("Great Elevator 2 - It belongs in a museum (rocket and bomb)"))


class TestLocationRequirementsStandAlone(PromenadeLogicTest):
    """Location requirements must not rely on the vanilla entrance (future entrance randomization)."""

    def test_hook_worlds_need_hook_inside(self) -> None:
        from ..data import AERIAL, CANOPY, COSMIC
        from ..rules import expand
        for cog in COGS:
            if cog.region in (AERIAL, CANOPY, COSMIC):
                with self.subTest(cog=cog.name):
                    self.assertIn("Hook", expand(cog.requirement))
