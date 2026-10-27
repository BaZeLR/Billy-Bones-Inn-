# Existing combat and hunting code map

## Snapshot and scope

This is a source inspection of `BaZeLR/Billy-Bones-Inn-` at **main commit `d33c0679de561ae7a27347227de2d319b71f0341`**, inspected on 2026-10-27. [Open this exact repository snapshot](https://github.com/BaZeLR/Billy-Bones-Inn-/tree/d33c0679de561ae7a27347227de2d319b71f0341).

It describes the existing Ren'Py implementation so the machine-side Codex agent can connect the first-person design to the real game. This document does not implement the new screen or certify balance, animations, save behavior, or Ren'Py execution. Inspection used the pinned repository tree and the source files cited below; the game and test suite were not run.

Before implementation, compare the local branch and working tree with this commit, read current applicable instructions, and refresh this map where the code has changed. The inspected tree contained no `AGENTS.md`. Several source files contain their own comments about permission for structural or mechanical changes; read those comments in context with the user's current authorization. An old release branch or remembered path is not evidence of the current runtime.

**The game already has an interactive combat runtime. Extend its owners; do not create a competing combat engine or copy an older blueprint into `game/`.**

## 1. Runtime owners and presentation entry point

| Concern | Current owner and source | Integration implication |
|---|---|---|
| Combat state | `FightInfo`, `default fight = FightInfo()` in [FightSystemRuntime.rpy](../../game/Utilities/Fight/FightSystemRuntime.rpy) | `fight.enemy_party`, `target_index`, `status_state`, return context, outcome, loot, and `last_result` are authoritative. |
| Hunting state | `HuntInfo`, `default hunt = HuntInfo()` in the same file | `hunt.trap_rooms` owns traps. Hunt results do not belong on a second hunt result object. |
| Enemy definitions / live instances | `FightEnemyDefinition`, `FIGHT_ENEMY_DEFINITIONS`, `FightEnemyInstance` in the same file | Live enemies have direct fields such as `health`, `energy`, `status`, `moves`, and `loot`. Do not introduce the old `.data` wrapper. |
| Hero resources and equipment | `PlayerCondition`, `PlayerStats`, `PlayerInventory`, `PlayerEquipment`, `PlayerCombat`, `default player = Player()` in [Player.rpy](../../game/Utilities/General/Player/Player.rpy) | Read and mutate resources through the existing player object and its methods. |
| Item definitions | `GameItem` self-registers in `game_item_registry` in [GameItem.rpy](../../game/Items/Core/GameItem.rpy); `get_game_item()` is in [GameObjectTemplate.rpy](../../game/Utilities/General/Classes/GameObjectTemplate.rpy) | Item IDs and persistent item `state` already have owners. The capitalized names below are `GameItem` instances, not new item classes. |
| Combat view | `main_ui_fight_panel()`, `fight_player_info_window()`, `fight_enemy_info_window()` in [FightScreen.rpy](../../game/Utilities/Fight/FightScreen.rpy) | This is the existing view to inspect before introducing the approved bottom portrait HUD. |
| Shared screen integration | `main_ui_left_panel()` in [main_layout.rpy](../../game/Utilities/General/Screens/main_layout.rpy) dispatches to `main_ui_fight_panel()` when `main_ui_runtime.mode == "fight"` | The fight is embedded in the normal `main_ui`; current command actions are `main_ui_runtime.action_items`. |
| Scene, room, time | Combat uses `scene_runtime`, `rooms.current_code` / `rooms.current`, `rooms.enter()`, `main_ui_runtime`, and `calendar_v2` | Preserve these existing return and time contracts instead of resurrecting loose legacy globals. |
| Fatal story ending | `tractir_progress.boss_fatal_enemy`, `tractir_mark_boss_fatal_loss()` in [AchievementsEndings.rpy](../../game/Utilities/General/Common/AchievementsEndings.rpy) | This is separate from ordinary combat defeat; see section 7. |

The current fight view uses a single enemy/hunt illustration, top-left player information, top-right enemy information, and a text area below. It does **not** already provide the requested bottom-center hero portrait, companion portraits with two real bars, or individually moving enemy actors.

## 2. What “Strength” currently means

In [Player.rpy](../../game/Utilities/General/Player/Player.rpy), `PlayerCondition` owns `health` and `energy`, initialized to 100 and normally clamped to 0–100 by its mutation API. `PlayerStats` contains charisma, reputation, notoriety, exploration, and rebellion; it does not define a separate Strength attribute.

In [FightScreen.rpy](../../game/Utilities/Fight/FightScreen.rpy), the existing Russian caption **«Силы»** displays the row's `energy`. For the hero, [`fight_company_display_rows()`](../../game/Utilities/Fight/FightSystemRuntime.rpy) fills that row from `player.condition.energy`. Therefore a first-person HUD bar called “Strength” can present this existing resource if that meaning is explicitly retained. Creating an independent Strength or stamina resource would be an additional mechanical decision.

Companion rows need special care:

- The dog row reads real `dog.health` / `dog.max_health`, but puts **`dog.loyalty` / `dog.max_loyalty` into the fields called `energy` / `energy_max`**. Loyalty is not an established combat stamina bar.
- Other entries in `player.combat.party` currently receive placeholder rows with health and energy **0/0**.
- `fight_dog_support_state()` requires `dog.owned`, membership of `"dog"` in `player.combat.party`, and `dog.is_alive()`. The dog's owner and damage methods are in [DogCompanion.rpy](../../game/NPC/Secondary/DogCompanion.rpy).
- `fight_command_dog()` is an actual command. The runtime also has `fight_mongol_hunt_attack_bonus()` and `fight_mongol_hunt_defence_bonus()`; that does not establish a complete turn or resource model for every human companion.

Do not fill missing companion bars with invented values or relabel loyalty as strength. Resolve each supported companion's actual resource owner before enabling those bars. The user's statement that death is possible does not settle permanent companion death rules.

## 3. Actual arsenal, ammunition, and item IDs

| User concept | Existing ID / owner | Verified implementation |
|---|---|---|
| Fists | Empty `player.equipment.weapon` | Hand-to-hand attack is handled by the existing attack helpers; there is no required fist inventory item. |
| Old axe | `old_axe_001` / `OldAxeItem` | [OldAxeItem.rpy](../../game/Items/Resources/OldAxeItem.rpy): `weapon_kind="axe"`, attack points 10, speed penalty 1. `OldAxeEquip` and `OldAxeUnequip` use player equipment. |
| Cuirass | `old_leather_cuirass_001` / `OldLeatherCuirassItem` | [SoapCraftAndAtticItems.rpy](../../game/Items/Crafting/SoapCraftAndAtticItems.rpy): explicitly an old **leather** cuirass; armor/defence points 8, speed penalty 3. |
| Rifle and arbalest | `rusty_hunter_rifle_001` / `RustyHunterRifleItem` | Same file: explicitly **«ржавая охотничья винтовка-арбалет»**, a hybrid firearm/crossbow. `weapon_kind="hybrid_rifle"`, attack points 14, speed penalty 2, `ammo_kind="arbalest_bolt"`. Current runtime uses this one item for arrow and shot modes. |
| Arrows / bolts | `arrows_001` / `ArrowsItem` | [HunterClubItems.rpy](../../game/Items/Shops/HunterClubItems.rpy); runtime ammo code `"arrows"`. Do not invent a separate bolt ID from the metadata label. |
| “Droplets” | `droplets_001` / `ShotDropletsItem` | Same file calls it **«дробь»**, hunting shot/pellets. Runtime ammo code `"droplets"`. |
| Gunpowder | `gunpowder_001` / `GunpowderItem` | Same file. Loading shot consumes both one shot supply and one powder supply. |
| Weapon oil | `weapon_oil_001` / `WeaponOilItem` | Same file; existing rifle maintenance uses item state and oil. |
| Fire bottle | `fire_bomb_001` / `FireBombItem` | [SoapCraftAndAtticItems.rpy](../../game/Items/Crafting/SoapCraftAndAtticItems.rpy), named «огненная бутылка»; supply key `"fire_bomb"`. |
| Bee jar / bee charge | `player.combat.special_supply["bees_bomb"]` | Current combat uses a special counter, not an ordinary inventory item ID. `fight_supply_count()` / `fight_consume_supply()` handle this exception. |
| Vibranium ring | `vibranium_ring_001` / `VibraniumRingItem` | [OpeningDeviceItems.rpy](../../game/Items/Resources/OpeningDeviceItems.rpy): wearable device, finger slot, `source_thread="tempestOpening"`; no attack or armor bonuses in this definition. Do not invent local combat magic for it. |
| Hunting knife | Not located in the inspected item index, item definitions, or combat runtime | Search the full local checkout and story-specific items before assigning or adding an ID. An enemy's text weapon `"нож"` is not a player knife item. |
| Separate crossbow / another armor | Not established by the inspected runtime and item definitions | The current hybrid weapon and leather cuirass are established. Splitting the hybrid or adding armor is a content/mechanics decision, not a screen-only rename. |

The existing inventory-backed support supplies also include `bandage_001`, `energy_tea_001`, and `healing_potion_001`. Their presence in the repository does not mean the hero currently owns them.

**Ammunition ownership:** `FightInfo.loaded_ammo` is a property backed by the rifle item's `state["loaded_ammo"]`; its getter exposes a loaded round only when that rifle is equipped. `weapon_loaded` is derived. The same item state is used by `rusty_hunter_rifle_loaded_ammo()`, maintenance/loading helpers, and labels such as `AtticInventoryRifleLoadAmmo`. Keep these systems synchronized through their current owner, not a second HUD ammo variable.

**Supply ownership:** `FIGHT_SUPPLY_ITEM_MAP`, `fight_supply_count()`, and `fight_consume_supply()` map ordinary supplies to `player.inventory`; only bees use `special_supply`. Use these helpers when exposing ammunition and gizmos.

## 4. Enemy catalog and current behavior

The following are the exact IDs in [`FIGHT_ENEMY_DEFINITIONS`](../../game/Utilities/Fight/FightSystemRuntime.rpy). Numbers describe the existing snapshot, not proposed balance or approved final difficulty. “Company” is definition metadata; explicit encounter calls pass the actual count.

| ID | HP | Defined company | Moves | Exploration reward per defeated enemy |
|---|---:|---|---|---:|
| `wolf` | 35 | 1–5 | dodge, bite, surround, howl, dead_lock | 0 |
| `white_wolf` | 48 | 1 by default | dodge, bite, howl, dead_lock | 7 |
| `boar` | 55 | 1–3 | ram, bite, attack, defend | 0 |
| `brown_bear` | 90 | 1 by default | bite, claws, strike, roar | 4 |
| `giant_grizzly` | 115 | 1 by default | bite, claws, strike, roar | 6 |
| `street_crook` | 42 | 1–3 | attack, strike, defend | 3 |
| `street_thief` | 32 | 1–2 | dodge, strike, attack | 4 |
| `patrol_guard` | 58 | 2–4 | attack, strike, defend | 2 |
| `legare` | 60 | 1 | attack, strike, dodge, defend | 4 |

The current white wolf is named «Белый вожак», has stronger stats than the ordinary wolf, and spawns alone in the inspected hunting tables. That is existing code behavior, not evidence that the user approved a universal “white wolves are the higher tier” rule. The central catalog does not yet cover all the user's were-creatures, white wolf packs, bosses, or special enemies. [WerecatNPC.rpy](../../game/NPC/Secondary/WerecatNPC.rpy) is a story/NPC owner; its existence alone does not make that character a generic combat enemy.

Current move logic lives in these functions:

- `fight_enemy_pick_move()` randomly chooses from the enemy's move list using project procedural RNG, or returns `"paralyzed"` when disabled.
- `fight_enemy_move_resolution()` gives moves distinct effects: howl/roar apply fear, defend/dodge set statuses, surround gains from living group size, ram/strike/claws add damage, and wounds/exhaustion weaken attacks.
- `fight_apply_enemy_phase()` loops through the active enemies and applies their actions. Beast enemies can direct attacks toward an active dog.
- `fight_retreat_success()` uses exploration, level, group size, enemy type, tactics, and the `escape` skill. Thus tactics/skills are not entirely decorative, but they do not currently provide the requested rich move-selection AI.
- `fight_tick_statuses()` handles bleeding, poison, paralysis, guard, and evade durations. Player lock/stagger/fear live in `fight.status_state`.

The inspected catalog and damage resolver do not define a general per-enemy damage-type resistance/vulnerability system or magical projectile move catalog. Do not advertise those as implemented. New move logic and vulnerabilities need explicit data and resolution rules; visual effects should represent the resolved move.

The user's magic balls and voice impacts are requests for particular enemies' special abilities. Existing howls and roars already have fear effects, but that does not make them implemented magical projectiles or establish that every voice move deals health damage. Assign any new projectile/voice behavior to the specific enemy and move definition; do not grant it universally to a whole creature family by inference.

### Hunting and encounter callers

`FOREST_HUNT_ROOM_TABLE` covers `Forest`, `ForestClearing`, and `ForestDarkWoods`. `hunt_available()` requires `effective_player_exploration() >= 50`; individual candidate thresholds in `fight_hunt_candidates()` currently read raw `player.stats.exploration`. `fight_roll_hunt_enemy()` selects a weighted enemy and count. Preserve or intentionally review this effective-versus-raw distinction.

[Forest.rpy](../../game/Forest/Forest.rpy) exposes `FightStartHuntCurrentRoom` through `forest_action_items()` / `forest_subroom_action_items()`. The hunt label captures the current room and picture, starts the fight, then restores the owning forest room's action list. It can equip the owned old axe when the ranged weapon has no usable ammunition.

Existing narrative integrations also depend on this engine:

| Source | Entry point | Current fight / result dependency |
|---|---|---|
| [RandomTownEvents.rpy](../../game/Town/RandomTownEvents.rpy) | `TownStreetThugsFight`, `TownStreetThugsShout` | Starts `street_crook` ×2 and reads `fight.last_result["outcome"]`. |
| Same file | `TownStreetPatrolFight` | Starts `patrol_guard` ×2 and applies story consequences after reading the outcome. |
| [RobinCampDestructionThread.rpy](../../game/NPC/Secondary/RobinCampDestructionThread.rpy) | `story_robin_blackwood_camp_assault_0` | Camp bandits currently use `street_crook` ×3. Victory advances the quest; defeat/retreat leaves the camp standing. |

Camp quest loot and later story steps are not equivalent to generic enemy loot. Do not award their rewards from a new combat animation or replace their post-fight branching.

## 5. Exact command and return flow

All functions and labels in this section live in [FightSystemRuntime.rpy](../../game/Utilities/Fight/FightSystemRuntime.rpy).

`FightStart(enemy_id, enemy_count)` calls `fight_begin(...)`, then `FightLoop`. Story callers can invoke `fight_begin()` directly and then call `FightLoop`. `fight_begin()` constructs the enemy party, captures return context, clears encounter result/status fields, selects target 1, sets `main_ui_runtime.mode = "fight"`, and supplies the current actions.

`FightLoop` repeatedly calls screen `main_ui` while the mode is `"fight"`.

| Action constructed by `fight_action_items()` | Ren'Py label | Runtime helper |
|---|---|---|
| Select next target | `FightCycleTarget` | `fight_change_target()` → `fight_cycle_target()` |
| Melee attack | `FightAttack` | `fight_attack()` |
| Shoot | `FightShoot` | `fight_shoot()` |
| Load arrow / shot | `FightReload(ammo_code)` | `fight_reload(ammo_code)` |
| Dodge / block | `FightDodge` / `FightBlock` | `fight_dodge()` / `fight_block()` |
| Bandage | `FightUseBandage` | `fight_use_bandage()` |
| Energy tea / healing potion | `FightDrinkEnergyTea` / `FightDrinkHealingPotion` | `fight_drink_energy_tea()` / `fight_drink_healing_potion()` |
| Fire bottle / bees | `FightThrowFireBomb` / `FightThrowBeesBomb` | `fight_throw_fire_bomb()` / `fight_throw_bees_bomb()` |
| Catch breath | `FightCatchBreath` | `fight_catch_breath()` |
| Dog command | `FightCommandDog` | `fight_command_dog()` |
| Retreat | `FightRetreat` | `fight_retreat()` |
| End / return | `FightEnd` | `fight_finish_to_room(scene_runtime.text)` |

The action labels pass their helper's result to `FightApplyActionResult(_fight_result)`. Helpers currently return a dictionary with `"done"` (`continue`, `victory`, `defeat`, or `retreat`) and `"text"`.

`FightApplyActionResult` updates `scene_runtime.text` and `location_text`. A continuing action rebuilds the action list. Terminal results call `fight_apply_end_consequences()`, set `fight.outcome_kind`, and present the return action. The return action is currently `[Call("FightEnd"), Return()]`.

`fight_finish_to_room()` switches mode back to scene, clears the active enemy party and transient encounter fields, optionally calls `rooms.enter(return_room)` if the room differs, and restores the saved picture and result text. It **preserves `fight.last_result`** so town, camp, and other callers can branch afterward.

### Timing details a new presentation must not silently reinterpret

The current engine mostly resolves a player action followed by the enemy phase. It has player/enemy speed display helpers but no initiative queue or opening enemy-turn selection in the inspected `fight_begin()` / action flow. The requested enemy-first encounters need mechanics work.

Current action helpers apply damage, resource changes, statuses, enemy responses, and result checks synchronously. They return prose rather than structured per-impact animation events. A lunge/impact/recoil view therefore needs a deliberate presentation adapter or event contract: resolve each action once, then display its already resolved events. Animation completion, screen evaluation, and hover callbacks must not reroll damage, consume ammo again, or re-award loot.

Specific existing behavior to review before changing turn timing:

- `fight_start_player_action()` ticks enemy statuses at the start of an action. `fight_change_target()` also calls it, although changing target does not call `fight_enemy_response()`.
- `fight_throw_bees_bomb()` applies paralysis/poison to all active enemies and does not call `fight_enemy_response()`.
- `fight_reload()` calls the enemy response even if loading fails.
- `fight_selected_target()` repairs an invalid selection by assigning the first living target to `fight.target_index`. It is not a strictly read-only getter.
- `fight_random_target()` currently returns `fight_selected_target()`; its name does not mean shooting chooses a random enemy.
- `fight_shoot()` applies shot to **one selected enemy**. Arrows apply initial damage and bleeding. Pack-wide firearm impact, noise, and morale effects are not established by that function.
- `fight_throw_fire_bomb()` currently damages every active enemy. Bees similarly affect all active enemies. The new spatial view must not imply a narrower/wider area rule than the resolver implements.

These are observed mechanics, not approval to preserve every quirk forever or silently fix them as part of a layout patch.

## 6. Loot and progression

[`FightEnemyDefinition`](../../game/Utilities/Fight/FightSystemRuntime.rpy) stores loot, money bounds, and `exploration_reward`. Live instances copy those fields. `fight_collect_victory_loot()` rolls quantities/money for defeated enemies, immediately adds items/money to the player, increases exploration, and writes `fight.victory_loot`. `fight_loot_text()` formats the result and can show the player's cumulative item count.

Examples from the current catalog:

| Enemy | Current loot / money |
|---|---|
| Wolf / white leader | `wolf_skin_001` / `white_wolf_skin_001` |
| Boar | `boar_fang_001`, `boar_meat_001`, `boar_skin_001` |
| Bears | `bear_fur_brown_001` or `bear_fur_grizzly_001`, plus `bear_claw_001`, `bear_meat_001` |
| Street crook | 2–8 money |
| Street thief | `rope_001` and 4–14 money |
| Patrol guard | 1–5 money |

The reward is already transferred before the button caption “collect and return.” That button must not perform another loot grant. `fight_collect_victory_loot()` is not itself an idempotent reward transaction; guard against a second call if a new animation/result flow is introduced.

There is no separate combat XP balance in the inspected player/combat owners. Current progression is:

```python
fight_player_level() == 1 + max(0, int(effective_player_exploration() or 0)) // 50
```

Enemy-specific progression rewards already exist as exploration, but ordinary wolf and boar definitions currently use the default zero reward. The user's request for distinct experience rewards requires deciding whether to retain exploration-based progression or deliberately add another system. Do not label a fabricated XP amount as a current result.

`fight_apply_end_consequences()` advances the existing clock by 20 minutes for victory/default, 10 for retreat, or 60 for defeat; stores outcome, enemy ID/count, loot, minutes, and day in `fight.last_result`; calls `update_stat_state()`; and returns the elapsed minutes.

## 7. Death and defeat are a material gap

In [`fight_finish_player_action()`](../../game/Utilities/Fight/FightSystemRuntime.rpy), hero health at or below zero currently:

1. Resets health to **1**.
2. Sets sickness to at least two days.
3. Reduces notoriety by 6.
4. Returns `"defeat"` with text describing escape.

This implements survivable defeat. It does not fulfill the user's requested possibility of death in general combat.

[AchievementsEndings.rpy](../../game/Utilities/General/Common/AchievementsEndings.rpy) separately provides `tractir_mark_boss_fatal_loss(enemy_id)`, `tractir_first_active_ending()`, `TractirCheckEndings`, and `TractirShowEnding`. A marked boss loss can select the `"boss_death"` ending card. The inspected ordinary combat defeat function does not call that marker. The ending card itself should not be mistaken for a complete general death/reload flow.

A future lethal encounter rule must define who can kill the hero, when defeat remains survivable, what the story caller receives, and how terminal play/save/retry behavior works. Preserve the distinct fatal-ending and combat-result owners. Dog damage can reduce the dog to zero and exclude it from active support; that alone does not define permanent death or recovery policy for all companions.

## 8. Existing media and first-person presentation work

[`fight_selected_enemy_image()`](../../game/Utilities/Fight/FightSystemRuntime.rpy) currently maps encounter IDs to these images:

| Enemy | Existing path |
|---|---|
| `street_crook` | `game/images/fight/thug.png` |
| `street_thief` | `game/images/fight/thief.png` |
| `patrol_guard` | `game/images/fight/patrol_guard.png` |
| `wolf`, `white_wolf` | `game/images/hunt/lonely_wolf_attack.png` |
| `boar` | `game/images/hunt/boars.png` |
| `brown_bear` | `game/images/hunt/bear.png` |
| `giant_grizzly` | `game/images/hunt/bear_2.png` |
| Fallback, including `legare` in this map | `game/images/fight/default_enemy.png` |

Ren'Py strings omit the leading `game/`. This table records runtime references, not a certification that each image is a transparent cutout, a complete animation set, or suitable for multiple separate enemies. Inspect the actual assets before choosing reuse, cropping, or new artwork.

The function keys off `fight.enemy_id`, not a per-actor pose state. The current runtime models a same-definition enemy group and has no first-person depth/position/pose contract. Enemy motion, weapon strike overlays, projectiles, impact flashes, reaction poses, sound, and controlled screen shake remain presentation work. A polished HTML/screen reference can explain their intended layout and timing, but is not Ren'Py integration.

## 9. Blueprint, older flows, and regression gates

| File | Status / proper use |
|---|---|
| [devdocs/EnemyHuntV2Blueprint.rpy](../EnemyHuntV2Blueprint.rpy) | Explicitly marked draft-only and outside `game/`. Its `EnemyInstanceBlueprint.data` wrapper conflicts with current direct-field ownership. Treat it as historical design material. |
| [devdocs/fight_system.md](../fight_system.md) | Older mixed specification. Some ideas are implemented; other sections use superseded globals and paths. This map and the actual pinned runtime identify current owners. |
| [game/Utilities/Fight/FightResult.rpy](../../game/Utilities/Fight/FightResult.rpy) | Legacy narrative strength-duel helper, using project procedural RNG. Not the current interactive combat resolver. |
| [game/Utilities/Fight/EventFightSmall.rpy](../../game/Utilities/Fight/EventFightSmall.rpy) | Tavern/narrative fight flow; not the base interactive engine to replace. |
| [devdocs/game_item_index.md](../game_item_index.md) | Useful item-domain index and registration guidance; verify concrete IDs in their defining source. |
| [devdocs/HUD_MENU_CARD_STANDARD.md](../HUD_MENU_CARD_STANDARD.md) | Existing shared UI conventions. Read before altering fight layout or adjacent room UI. |

Relevant existing source-regression tests:

- [test_combat_singletons_direct_owners.py](../../tests/test_combat_singletons_direct_owners.py): direct `fight`/`hunt` owners and prevention of legacy singleton overwrite.
- [test_fight_single_authority_source.py](../../tests/test_fight_single_authority_source.py): derived fight level, inventory-backed supplies, separate result/fatal owners, party membership, trap map, direct enemy fields, and one-time migration behavior.
- [test_fight_system_source.py](../../tests/test_fight_system_source.py): combat actions/flow, room return, axe fallback, dog damage, equipment modifiers, loot display, and existing layout assumptions.
- [test_media_and_fight_runtime_authority_source.py](../../tests/test_media_and_fight_runtime_authority_source.py): media ownership and the legacy fight helper's RNG.

Some current layout tests explicitly require unchanged information panels, a larger unsplit hunt image, or direct right-panel commands. A future approved new layout may require narrowly updating those visual expectations. It should preserve state authority and encounter return contracts, not delete unrelated guards. Read [game/TractirSaveSync.rpy](../../game/TractirSaveSync.rpy) before any persistent schema change; the inspected tests cover migrations there, but this map does not claim those migrations were executed.

## 10. Decisions the implementation agent must keep explicit

| Requested feature | Current foundation | Remaining decision/work |
|---|---|---|
| Bottom-center hero portrait and two small bars | Real hero health and energy | Implement layout; retain/document energy meaning or explicitly design a new Strength stat. |
| Companion portraits and two bars | Party membership, real dog health, dog command | Resolve actual companion resources; loyalty and 0/0 placeholder rows are insufficient. |
| First-person melee impact | Resolved attack/damage helpers and enemy images | Add actor/pose presentation and a resolved-event animation interface without duplicate state mutation. |
| Enemy initiative | Speed helpers and sequential enemy phase | Define opening/turn ordering; current fights start with player commands. |
| Demanding enemy-specific tactics/vulnerabilities | Per-enemy stats, move lists, status effects | Extend conditional move selection and vulnerability rules; balance using actual encounters. |
| Shot affecting individuals and packs | Single-target shot; group fire/bees | Specify spread/noise/fear effects and targeting before implementation. |
| Death | Survivable defeat plus a separate boss-fatal marker | Define and wire lethal outcomes and return/retry behavior. |
| Different loot and XP | Per-enemy loot/money/exploration | Retain or explicitly evolve exploration-based rewards; do not invent displayed XP. |
| User's full arsenal / roster | IDs and enemies listed above | Locate the knife and other existing content locally; confirm any newly added IDs or weapon split. |

This map supports a staged integration into the existing game. It must not be treated as permission to silently change mechanics while implementing the visual reference.

