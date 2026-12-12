# Guard Villager (Minecraft Bedrock add-on)

An armed villager that guards villages. Works on Bedrock for Windows, consoles, mobile, Realms and dedicated servers (add-ons are not usable on Java Edition).

## What it does

- **Spawning:** a Guard Villager spawn egg (unlimited), and natural spawning near villages (max 2 natural guards per village).
- **Gear:** randomly spawns with a sword/axe or a bow, random armor pieces (leather up to iron), and melee guards sometimes carry a shield. Gear never wears out and is never dropped.
- **Combat:** attacks every hostile mob except creepers (also ignores endermen, wardens and withers so it doesn't get itself killed). Zombies, skeletons and other mobs that hunt villagers or iron golems hunt it back. Defends villagers from players like an iron golem. Archers use the vanilla skeleton's shooting setup (`ranged_attack` with a 0-15 block attack range, arrow shooter) and never target or retaliate against players; they have no iron-golem goals. If a hostile mob is within 3 blocks they run away at 1.5x speed (about 9 blocks), then stand still shooting 1 arrow per second for about 3 arrows (3.5 s lock) or until the mob is dead, then can run away again or advance on another mob. The run-away is always on, so it still works if the free/fleeing/volley state switch (sensors and timers, no script) does nothing. Sword and axe guards keep the golem 'defend village' goal and run at their target at vindicator speed (movement 0.35, multiplier 1.0).
- **Strength:** 33 health and 2.33-7 melee damage (a third less than the first version, about a third of an iron golem). Arrows use normal arrow damage.
- **Territory:** village dweller/defender like an iron golem, patrols through the village all day, wanders within a 32-block home radius, and returns to it.
- **Healing:** eats bread from its own small inventory when hurt, and players can feed it bread. No commands, no trading, no follow.
- **Look:** the real vanilla villager model proportions and texture. The entity layers the game's own villager textures by path (base skin, plains biome layer, armorer profession and iron-level badge), so nothing is copied and it matches your game version. Arms are separate so a weapon can be held and swung. Melee guards raise the weapon arm and swing down on each hit (custom animation); bow guards use the vanilla bow-draw animation.

## Install and test

1. Build the add-on (needs Python 3; Pillow only if you want to regenerate the pack icons): `python3 tools/build.py`. This validates every JSON file and writes `dist/GuardVillager.mcaddon` (plus separate `.mcpack` files). Prebuilt files are committed in [`releases/`](releases/) (`GuardVillager_vX.Y.Z.mcaddon` imports both packs; the `.mcpack` files are the packs separately). To release: bump `VERSION` in your PR (run `python3 tools/build.py` locally to test; it stamps the version into both manifests and the pack descriptions). When the PR merges to `main`, the Release workflow builds and publishes a GitHub Release `vX.Y.Z` with the files attached. The newest build is always at [`releases/latest/download/GuardVillager.mcaddon`](https://github.com/diagonalwalnut/MincraftGuardianVillager/releases/latest/download/GuardVillager.mcaddon), which is the link diagonalwalnut.com uses. If `VERSION` was not bumped, no new release is made.

**Versioning:** the version lives in `VERSION` and is shown in each pack's description in Minecraft's pack list (*Version 1.2.0. ...*). In-game pack names never change, because a new name makes Minecraft treat it as a different add-on; only the download file names carry the version. Always bump `VERSION` for a new build.
2. **Windows:** double-click `GuardVillager_vX.Y.Z.mcaddon`; Minecraft imports both packs.
3. Create or edit a world: **Behavior Packs** and **Resource Packs** -> activate *Guard Villager*. No experiments need to be turned on. Use a world with a village (or a flat world with `/structure`/a village seed).
4. Test: Creative inventory -> Spawn Eggs -> *Guard Villager*; or `/summon guardvillager:guard_villager`. Stand near a village for a minute or two to see natural spawns. See the checklist below.
5. **Consoles / Realms / servers:** consoles cannot import add-ons directly. Activate both packs on a world on PC, upload the world to a Realm (or a hosted server), and play it on console. On a Bedrock Dedicated Server copy `BP` and `RP` into `development_behavior_packs` and `development_resource_packs` (or the world's `behavior_packs`/`resource_packs` and list them in the world's pack JSON files).

Manual folder install (development): copy `BP` and `RP` to `.../minecraftWorlds/<world>/` pack folders or the `development_*_packs` folders under `com.mojang`.

## Test checklist

- Egg spawns many guards; `/summon` works.
- Across ~50 spawns the gear mix looks right (nothing above iron), melee/bow mix about 65/35.
- Hit a villager as a player: the guard attacks you. A normal player is not attacked.
- Zombies/skeletons fight it; creepers are ignored.
- It patrols within the village and returns after being pushed away.
- Natural spawns stop at 2 per village (standing near a village for several minutes).
- Hurt it (`/damage @e[type=guardvillager:guard_villager] 20`): it eats bread and heals; with no bread it does not.
- Retest after each Minecraft update.

## Design notes and known limitations

- **Stable APIs only:** entity JSON `format_version` 1.21.0, `@minecraft/server` 1.16.0 (stable, no Beta APIs), no experiments, so achievements stay enabled.
- **Natural spawns use a script, not spawn rules.** Bedrock spawn rules have no per-village cap, and no stable village API exists. Every 10 seconds the script looks for villagers within 48 blocks of each player and, if fewer than 2 script-spawned guards (tagged `gv_natural`) are within 64 blocks of that villager, spawns one. Only loaded chunks are counted, so the "village" is approximated by a radius. Guards spawned by egg or `/summon` are never counted and are unlimited.
- **Shield blocking is an approximation:** a guard holding a shield negates about 35% of melee and projectile hits (script). The shield is given by script shortly after spawn.
- **Weapon damage:** Bedrock mobs use the entity's `attack` damage, not the held weapon's damage, so swords are visual. Damage is the same regardless of weapon.
- **Who hunts guards:** guards carry the `villager` and `irongolem` families, so mobs that target those do target guards. Mobs that never target villagers or golems in vanilla (spiders, endermen, witches) won't, without overriding vanilla files (not done, to avoid add-on conflicts).
- Arrows from bow guards can hit villagers and players, like skeletons and pillagers.
- Mutual `minecraft:entity_spawned` randomization means gear is chosen once at spawn and persists.
- Armor rendering relies on vanilla attachables (`enable_attachables`) and humanoid bone names in `RP/models/entity/guard_villager.geo.json`. This is the least-tested part; if armor looks off in your version, that file is the place to adjust.
- Tuning: health and damage are in `BP/entities/guard_villager.json` (`minecraft:health`, `minecraft:attack`); caps and chances are constants at the top of `BP/scripts/main.js`.

## Layout

```
BP/      behavior pack (entity, loot tables, script)
RP/      resource pack (model, texture, animations, sounds, lang)
tools/   build.py (validate + package), make_textures.py (regenerate art)
```
