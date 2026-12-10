// Guard Villager add-on: small, stable-API-only script layer.
// Handles what pure JSON cannot do in Bedrock:
//   1. starting bread + occasional shield for each guard
//   2. self-healing by eating bread from the guard's own inventory
//   3. approximate shield blocking
//   4. archers slowly back away from close mobs while still facing and shooting them
//   5. natural village spawning with a cap of 2 natural guards per village
import { world, system, ItemStack } from "@minecraft/server";

const GUARD_ID = "guardvillager:guard_villager";
const TAG_INIT = "gv_init";
const TAG_NATURAL = "gv_natural";
const VILLAGER_TYPES = ["minecraft:villager_v2", "minecraft:villager"];
const DIMENSIONS = ["overworld", "nether", "the_end"];

const MAX_NATURAL_PER_VILLAGE = 2;
const VILLAGE_RADIUS = 64; // Bedrock scripting has no village-border API, so a radius is used.
const NATURAL_CHECK_TICKS = 200; // every 10 seconds per player
const NATURAL_SPAWN_CHANCE = 0.5;
const NATURAL_SEARCH_RADIUS = 48;

const HEAL_CHECK_TICKS = 40;
const BREAD_HEAL = 10;
const SHIELD_CHANCE = 0.35;
const SHIELD_BLOCK_CHANCE = 0.35;

const ARCHER_RETREAT_TICKS = 3;
const ARCHER_RETREAT_RANGE = 6; // back away from hostile mobs closer than this
const ARCHER_RETREAT_SPEED = 0.05; // impulse per step (slow walk)

function safe(fn) {
  try {
    return fn();
  } catch (e) {
    return undefined;
  }
}

function getGuards(dimension) {
  return safe(() => dimension.getEntities({ type: GUARD_ID })) ?? [];
}

function mainhandId(entity) {
  return safe(() => entity.getComponent("minecraft:equippable")?.getEquipment("Mainhand")?.typeId);
}

function setupGuard(entity) {
  if (entity.hasTag(TAG_INIT)) return;
  entity.addTag(TAG_INIT);
  // Starting bread for self-healing.
  const container = entity.getComponent("minecraft:inventory")?.container;
  container?.addItem(new ItemStack("minecraft:bread", 3 + Math.floor(Math.random() * 4)));
  // Gear from the loot table is applied during spawn; give melee guards a chance at a shield shortly after.
  system.runTimeout(() => {
    safe(() => {
      if (!entity.isValid) return;
      const equip = entity.getComponent("minecraft:equippable");
      if (!equip) return;
      const main = equip.getEquipment("Mainhand")?.typeId;
      if (main === "minecraft:bow") return;
      if (equip.getEquipment("Offhand")) return;
      if (Math.random() < SHIELD_CHANCE) equip.setEquipment("Offhand", new ItemStack("minecraft:shield"));
    });
  }, 10);
}

world.afterEvents.entitySpawn.subscribe((ev) => {
  const entity = ev.entity;
  if (!entity || entity.typeId !== GUARD_ID) return;
  safe(() => setupGuard(entity));
});

// Self-heal: eat bread from own inventory when missing enough health.
system.runInterval(() => {
  for (const name of DIMENSIONS) {
    const dimension = safe(() => world.getDimension(name));
    if (!dimension) continue;
    for (const guard of getGuards(dimension)) {
      safe(() => {
        const health = guard.getComponent("minecraft:health");
        if (!health) return;
        if (health.effectiveMax - health.currentValue < BREAD_HEAL) return;
        const container = guard.getComponent("minecraft:inventory")?.container;
        if (!container) return;
        for (let i = 0; i < container.size; i++) {
          const item = container.getItem(i);
          if (item && item.typeId === "minecraft:bread") {
            if (item.amount > 1) {
              item.amount -= 1;
              container.setItem(i, item);
            } else {
              container.setItem(i, undefined);
            }
            health.setCurrentValue(Math.min(health.effectiveMax, health.currentValue + BREAD_HEAL));
            safe(() => guard.dimension.playSound("random.eat", guard.location));
            safe(() => guard.dimension.spawnParticle("minecraft:heart_particle", {
              x: guard.location.x,
              y: guard.location.y + 2,
              z: guard.location.z,
            }));
            break;
          }
        }
      });
    }
  }
}, HEAL_CHECK_TICKS);

// Approximate shield blocking: a guard holding a shield sometimes negates melee/projectile hits.
world.afterEvents.entityHurt.subscribe((ev) => {
  const guard = ev.hurtEntity;
  if (!guard || guard.typeId !== GUARD_ID) return;
  const cause = ev.damageSource?.cause;
  if (cause !== "entityAttack" && cause !== "projectile") return;
  safe(() => {
    const offhand = guard.getComponent("minecraft:equippable")?.getEquipment("Offhand");
    if (!offhand || offhand.typeId !== "minecraft:shield") return;
    if (Math.random() >= SHIELD_BLOCK_CHANCE) return;
    const health = guard.getComponent("minecraft:health");
    health.setCurrentValue(Math.min(health.effectiveMax, health.currentValue + ev.damage));
    guard.dimension.playSound("item.shield.block", guard.location);
  });
});

// Archers: slowly step back from close hostile mobs without turning away (the bow AI keeps facing and shooting).
system.runInterval(() => {
  for (const name of DIMENSIONS) {
    const dimension = safe(() => world.getDimension(name));
    if (!dimension) continue;
    for (const guard of getGuards(dimension)) {
      safe(() => {
        if (mainhandId(guard) !== "minecraft:bow") return;
        if (!guard.isOnGround) return;
        const threats = dimension.getEntities({
          families: ["monster"],
          excludeFamilies: ["creeper", "enderman"],
          location: guard.location,
          maxDistance: ARCHER_RETREAT_RANGE,
        });
        let nearest;
        let best = Infinity;
        for (const t of threats) {
          const dx = guard.location.x - t.location.x;
          const dz = guard.location.z - t.location.z;
          const d = dx * dx + dz * dz;
          if (d < best) {
            best = d;
            nearest = { dx, dz, d };
          }
        }
        if (!nearest || nearest.d < 0.0001) return;
        const len = Math.sqrt(nearest.d);
        const ux = nearest.dx / len;
        const uz = nearest.dz / len;
        // Don't back off a ledge: need solid ground one block behind.
        const behind = dimension.getBlock({
          x: guard.location.x + ux * 1.2,
          y: guard.location.y - 0.5,
          z: guard.location.z + uz * 1.2,
        });
        if (!behind || behind.isAir || behind.isLiquid) return;
        guard.applyImpulse({ x: ux * ARCHER_RETREAT_SPEED, y: 0, z: uz * ARCHER_RETREAT_SPEED });
      });
    }
  }
}, ARCHER_RETREAT_TICKS);

// Natural spawning: near villagers, top up to MAX_NATURAL_PER_VILLAGE tagged guards.
function findVillagers(dimension, location) {
  const found = [];
  for (const type of VILLAGER_TYPES) {
    const list = safe(() => dimension.getEntities({ type, location, maxDistance: NATURAL_SEARCH_RADIUS }));
    if (list) found.push(...list);
  }
  return found;
}

system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    safe(() => {
      const dimension = player.dimension;
      if (dimension.id !== "minecraft:overworld") return;
      const villagers = findVillagers(dimension, player.location);
      if (villagers.length === 0) return;
      if (Math.random() >= NATURAL_SPAWN_CHANCE) return;
      const anchor = villagers[Math.floor(Math.random() * villagers.length)];
      const existing = dimension.getEntities({
        type: GUARD_ID,
        tags: [TAG_NATURAL],
        location: anchor.location,
        maxDistance: VILLAGE_RADIUS,
      });
      if (existing.length >= MAX_NATURAL_PER_VILLAGE) return;
      const at = {
        x: anchor.location.x + (Math.random() * 4 - 2),
        y: anchor.location.y,
        z: anchor.location.z + (Math.random() * 4 - 2),
      };
      const guard = dimension.spawnEntity(GUARD_ID, at);
      guard.addTag(TAG_NATURAL);
    });
  }
}, NATURAL_CHECK_TICKS);
