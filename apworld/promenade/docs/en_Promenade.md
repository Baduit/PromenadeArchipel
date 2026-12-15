# Promenade

## What does randomization do to this game?

Every cog in the game (155 cogs, the 5 boss cogs), the two power-up portals of the Great Elevator (Hook and Bag)
and the 5 octopus liberations after each boss are locations. Picking one up sends a check instead of giving you
the cog.

The items are the vanilla ones, shuffled across the multiworld:

- **Cog Piece** and **Cog** (worth 3 pieces) – your cog counter only goes up when you receive these.
- **Hook** and **Bag** – the two power-ups. Touching the power-up portal no longer gives them to you.
- **Orange / Yellow / Blue / Green / Pink Octopus** – each one lights up one OctoRetro arcade cabinet
  (Tennis, The invaders, Brick break, Bubble Pop, Basketball). In the base game they light up when you beat the
  matching boss.

The Hook is always placed early (sphere 1), since most of the game needs it. With `early_hook: own_world` it is
also in your own game instead of anywhere in the multiworld.

## Room randomization

With the `room_randomization` option, the doors between rooms are shuffled: the pillow holes of the Great Elevator
floors, the trial doors and the boss lair doors. Doors stay two-way: going back through the door you came out of
takes you back where you were.

- `same_kind`: elevator doors lead to worlds, trial doors to trials, lair doors to lairs.
- `mixed`: any of these doors can lead to any world, trial or lair.

The door of Great Elevator floor 1 always leads to Sandy stroll, Verdant voyage or Jungle jaunt, so there is
something to do at the start.

Transitions that are part of the game's design are never shuffled: the elevator floors, the spaceship between
Sandy stroll and Cosmic cruise (and the Cosmic cruise trial and lair, reached by flying), the paths between a world
and its sub-world, the arcades, the power-up sanctuaries and the Ultimate zone. The Masked Demon's lair keeps its
vanilla door too: its rooms are built from the maze pieces you place in Jungle jaunt. After a boss, the freed octopus
still sends you back next to that lair's vanilla door.

## What is the goal?

Defeat the final boss at the top of the Great Elevator. This requires 3 of the 5 dungeon bosses to be beaten
(their freed octopuses pull the lever in front of the final boss, as in vanilla) and enough cogs to reach the top floor (33 cogs = 99 pieces).

## What is not randomized (yet)?

- Carried objects (chicken, paper plane, bomb, rocket, onions, tomato, door) stay where they are.
- The 5 Ultimate trials cogs keep their vanilla cog: their machines need every cog of the game.
- Entrances are vanilla unless `room_randomization` is on.
