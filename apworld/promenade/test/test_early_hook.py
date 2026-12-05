from . import PromenadeTestBase


class TestEarlyHookAnyWorld(PromenadeTestBase):
    def test_hook_is_early(self) -> None:
        self.assertEqual(self.multiworld.early_items[self.player].get("Hook"), 1)
        self.assertNotIn("Hook", self.multiworld.local_early_items[self.player])


class TestEarlyHookOwnWorld(PromenadeTestBase):
    options = {"early_hook": "own_world"}

    def test_hook_is_early_in_own_world(self) -> None:
        self.assertEqual(self.multiworld.local_early_items[self.player].get("Hook"), 1)
        self.assertNotIn("Hook", self.multiworld.early_items[self.player])
