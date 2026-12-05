from . import PromenadeTestBase
from ..data import DOORS, ELEVATOR, SANDY

OUTER_KEYS = {door.outer_key for door in DOORS}
INNER_KEYS = {door.inner_key for door in DOORS}
KIND_OF = {key: door.kind for door in DOORS for key in (door.outer_key, door.inner_key)}
SEEDS = range(1, 9)


class TestDoorData(PromenadeTestBase):
    def test_door_keys_unique(self) -> None:
        keys = [key for door in DOORS for key in (door.outer_key, door.inner_key)]
        self.assertEqual(len(keys), len(set(keys)))


class TestDoorsOff(PromenadeTestBase):
    def test_vanilla_doors(self) -> None:
        self.assertEqual(self.world.door_pairings, {})
        self.assertEqual(self.world.get_entrance(f"{ELEVATOR[1]} - floor door").connected_region.name, SANDY)
        self.assertEqual(self.world.get_entrance(f"{SANDY} - pillow hole to the elevator").connected_region.name,
                         ELEVATOR[1])


class DoorsTestMixin:
    def check_pairings(self) -> None:
        pairings = self.world.door_pairings
        self.assertEqual(set(pairings), OUTER_KEYS | INNER_KEYS)
        self.assertEqual(sorted(pairings.values()), sorted(OUTER_KEYS | INNER_KEYS))
        for source, target in pairings.items():
            with self.subTest(source=source):
                # outer sides lead to inner sides and back
                self.assertNotEqual(source in OUTER_KEYS, target in OUTER_KEYS)

        # floor 1 is reached with the 3 cogs of the start: it must lead to a world with cogs that need nothing
        self.assertIn(pairings["elevator1_floor_door"], ("sandy_floor_door", "verdant_floor_door", "jungle_floor_door"))

        # coupled: going through A arrives in front of door B, so going back through B arrives in front of A
        for source, target in pairings.items():
            with self.subTest(source=source):
                self.assertEqual(pairings[target], source)

    def test_every_seed(self) -> None:
        for seed in SEEDS:
            with self.subTest(seed=seed):
                self.world_setup(seed)
                self.check_pairings()
                self.check_kinds()
                self.assertTrue(self.multiworld.get_all_state(False).can_reach_region("Ultimate trials", self.player))


class TestDoorsSameKind(DoorsTestMixin, PromenadeTestBase):
    options = {"room_randomization": "same_kind"}

    def check_kinds(self) -> None:
        for source, target in self.world.door_pairings.items():
            self.assertEqual(KIND_OF[source], KIND_OF[target])


class TestDoorsMixed(DoorsTestMixin, PromenadeTestBase):
    options = {"room_randomization": "mixed"}

    def check_kinds(self) -> None:
        pass

    def test_kinds_get_mixed(self) -> None:
        mixed = 0
        for seed in SEEDS:
            self.world_setup(seed)
            mixed += any(KIND_OF[s] != KIND_OF[t] for s, t in self.world.door_pairings.items())
        self.assertGreater(mixed, 0)

    def test_slot_data(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertEqual(slot_data["room_randomization"], 2)
        self.assertEqual(slot_data["doors"], self.world.door_pairings)

