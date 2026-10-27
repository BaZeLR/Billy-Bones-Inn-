# Tractir first person combat and hunting handoff

Prepared 27 October 2026 from the user's design discussion and a read-only audit of
[`main` at `d33c0679de561ae7a27347227de2d319b71f0341`](https://github.com/BaZeLR/Billy-Bones-Inn-/tree/d33c0679de561ae7a27347227de2d319b71f0341).
Start with [README.md](README.md), then [EXISTING_CODE_MAP.md](EXISTING_CODE_MAP.md) and [SCREEN_AND_MOTION_SPEC.md](SCREEN_AND_MOTION_SPEC.md).

## Purpose and current status

This brief transfers the combat and hunting discussion to the Codex agent working on the user's local Ren'Py project, Tractir / Billy Bones Inn. It is project design documentation, not an implemented combat module.

The user wants demanding first-person encounters with a portrait-based bottom HUD, different weapons and enemy behaviors, meaningful injuries and possible death, and enemy-specific loot and experience.

The user liked the initial layout and explicitly confirmed that its crude figure and movement were simplified concepts. This documentation change adds a richer browser screen reference using the project's existing art and maps the design to the current repository. It does not change the Ren'Py runtime or establish final art, balance, or completed combat mechanics.

The current game already has combat/hunt state, action labels, enemies, damage, supplies, loot, and progression. Build on those owners. In particular, the current defeat path restores the player to 1 health, the normal action cycle lets the player act before enemy responses, and the current ranged item combines rifle/crossbow modes. These facts must remain visible in an implementation plan; changing the screen alone will not implement lethal outcomes or enemy initiative.

Use the categories below to avoid turning an assistant example into game canon:

- USER REQUIREMENT: directly stated by the user or explicitly accepted.
- PROPOSED DEFAULT: an assistant recommendation, open to adjustment.
- OPEN QUESTION: a material decision not yet settled.
- VERIFIED AT BASE COMMIT: inspected repository behavior; recheck it against the local checkout before editing.
- CONCEPT FILE ONLY: illustrative interface or motion; not final assets, balance, or gameplay.

The user's current instructions and the active architecture guidance in [devdocs/README.md](../README.md) govern the work. The source audit describes existing behavior, including gaps the user wants changed; it does not cancel the new requirements. Read [SOURCE_USER_MESSAGES.md](SOURCE_USER_MESSAGES.md) for the original wording and corrections.

## User requirements

### View and interface

1. Fighting and hunting are viewed through the protagonist's eyes.
2. The player's face/portrait sits at the bottom center.
3. Companion faces appear beside it when companions are present.
4. Two small bars show Health and Strength. Current `FightScreen.rpy` already labels `player.condition.energy` as `Силы` (Strength). Preserve that mapping for the player unless a separate mechanics decision changes it; do not add a second stamina resource. Companion bars need real companion-owned values, not placeholders or loyalty disguised as energy.
5. A low bottom strip shows armor, selectable weapons, ammunition, and usable items such as the bee jar and fire bottle.
6. The user called the initial arrangement an excellent layout. Preserve that arrangement while using the actual game inventory and artwork.
7. The scene needs convincing enemy movement, melee contact, attack-specific impact, and damage reactions.
8. The mannequin, shapes, placeholder portraits, and test values in the references are not the requested final art.

### Gameplay

1. Encounters must be tough and consequential. Victory must not be a scripted certainty.
2. Equipment choice, preparation, enemy identity, and decisions should affect the outcome.
3. Death is possible. Do not replace all fatal outcomes with automatic unconsciousness.
4. Some enemies have initiative and can attack first.
5. Each enemy has its own damaging moves, decision logic, vulnerabilities, attack impacts, loot, and XP rewards.
6. Relevant enemies may use melee, ranged or magical projectiles, and voice effects such as howls. Assign abilities to specific established enemies.
7. Gunshots can affect both individuals and packs.
8. Hunting must use meaningful danger and consequences. Prey escape and approach rules are proposed below.
9. Turn-based combat was discussed as the economical starting approach, but the user expressed uncertainty. No exact turn model was approved.
10. Development effort matters. Do not promise that polished art, integration, and balancing are trivial or already complete.

## Actual equipment and important corrections

The user's later equipment list supersedes the generic arsenal in the early examples.

| Equipment | Status | Design notes |
| --- | --- | --- |
| Old axe | USER REQUIREMENT / existing equipment named by user | Candidate for forceful melee attacks with a strength cost. Old does not automatically mean random breakage. Verify the existing item. |
| Cuirass | USER REQUIREMENT / existing armor named by user | Verify actual material, coverage, condition, statistics, and item ID. Do not infer plate armor from the name. |
| Hunting knife | USER REQUIREMENT | Requested short-range melee option; no canonical knife item was located in the focused source audit. A disabled concept slot must not silently become a real inventory item. Exact move set and costs remain open. |
| Fists | USER REQUIREMENT | Unarmed attacks and applicable existing brawling actions. |
| Powder firearm mode | USER REQUIREMENT | User wording: rifle shooting with droplets and gun powder. Current `rusty_hunter_rifle_001` has a shot mode. Verify the real supply/reload rules before implementing spread or adding a new item. |
| Arbalet / crossbow mode | USER REQUIREMENT | Current `rusty_hunter_rifle_001` is named a rifle-crossbow and also supports arrows. The conversation does not establish that two separate inventory weapons must be created. No ordinary bow is approved by the earlier sketch. |
| Bee jar | USER REQUIREMENT | Current consumable owner is `player.combat.special_supply["bees_bomb"]`; use the canonical supply/action path. Jar artwork/name does not authorize a duplicate item counter. Additional effects and susceptibility remain open. |
| Fire bottle | USER REQUIREMENT | Existing `fire_bomb_001` / `FireBombItem`, supply key `fire_bomb`, through `FightThrowFireBomb` and `fight_throw_fire_bomb()`. Current damage affects all active enemies; changes to area, duration or secondary reactions are mechanics work. |
| Another armor type | Possible future addition | Not a confirmed existing item. |
| Other special items | Possible future additions | No authoritative list provided. |
| Vibranium ring | Existing special item mentioned by user | User describes psychic nature and says it does not work in this world. Keep combat powers inactive here unless the user later changes that requirement. |

Earlier spears, swords, maces, shields, ordinary bows, and player spells were illustrative suggestions. Their presence in a sketch is not authorization to add them to the starting arsenal. Actual enemy equipment may exist in source; inspect it rather than inventing it.

## Enemy roster supplied by the user

- Various were-creatures.
- Thugs and crooks.
- Bears.
- Boars.
- Packs of gray wolves.
- Packs of white wolves.
- Lone pack leaders.
- Bosses and special opponents.
- Guard patrols.
- Bandits from a camp.

Gray and white wolf definitions should follow the lore. The discussion did not establish that one color is automatically a higher tier. A lone leader needs useful solo behavior rather than repeatedly attempting a pack-only buff.

Were-creatures do not acquire a universal silver requirement, regeneration, immunity, or spellcasting merely from their category. Such properties require source or user support. Particular creatures and bosses may own the projectile or voice abilities requested by the user.

Guard and camp encounters may have story or faction consequences. Reuse the existing game rules where present; do not invent a parallel wanted or reputation system.

## Proposed combat structure

PROPOSED DEFAULT: one reusable encounter loop, one combat presentation, and definitions for enemies, moves, equipment, and rewards. Reuse existing project structures wherever they already serve these roles.

This is a functional division, not a demand for a new manager hierarchy or a class for every creature.

### Enemy definition

Possible contents:

- Canonical enemy ID, display name, family, and variant.
- Health and combat attributes, relevant armor and resistances.
- Allowed moves and their availability conditions.
- Behavior priorities, target preferences, morale/retreat rules if used.
- Vulnerabilities and temporary openings.
- Art and sound mappings for ready, movement, attack, defense, hurt, and death.
- Loot definition referencing real item IDs.
- XP value and any explicitly defined encounter reward.

Separate type defaults from live encounter state such as current health, remaining resources, range, status conditions, cooldowns, and whether a reward has already been accounted for.

### Move definition

A move can specify:

- Range, legal targets, and equipment requirements.
- Resource or ammunition cost.
- Accuracy and damage rules.
- Damage type and relevant defenses.
- Preparation, cooldown, interruption, and recovery properties.
- Secondary effects, if present: for example bleeding, stagger, fear, or forced movement.
- Animation, contact timing, sound, impact effect, and defender reactions.

Not all abilities need direct health damage. A howl can produce a status or group effect if that is the chosen lore. Exact types, formulas, costs, durations, probabilities, and stacking rules are not finalized.

### Action selection

Recommended approach:

1. Determine which actions are legal in the current state.
2. Evaluate the enemy's own priorities and valid targets.
3. Choose an action, with bounded variation where useful.
4. Resolve the result once.
5. Present the matching movement and impact sequence.
6. Advance to the next actor or resolve the encounter.

Examples of proposed priorities: a leader supports present allies; an armored human guards or punishes exposure; an animal decides whether to close, attack, or flee. These examples are design candidates, not established enemy scripts.

## Turn rules still requiring a decision

Assistant recommendations were:

- One main action per actor activation.
- Initiative determines the opening order; an ambush can let enemies act first.
- An initially stable order repeated each round to support planning.
- Close, medium, and far distance bands.
- Actions for attack, guard, change distance, reload, use an item, switch a ready weapon, or attempt retreat.
- Guarding can improve protection and recover some fighting strength.
- Weapon swaps, consumables, and reloading have explicit action costs.
- Armor is normally prepared before combat.

These are PROPOSED DEFAULTS. Do not claim the user approved every rule. In particular, exact action economy, turn order changes, reaction attacks, movement costs, and equipment switching remain open.

The earlier idea of inventing a separate Strength/stamina resource was not approved. The source audit resolves the player display mapping: the existing `Силы` label reads `player.condition.energy`. Keep the confirmed Health/Strength labels with that current owner. `fight_company_display_rows()` currently places dog loyalty in energy-shaped fields and gives some unsupported companion rows placeholder values; correct or hide those presentations instead of relabeling them as real companion strength.

## Firearm damage and group reactions

USER REQUIREMENT: gunshots can affect packs and individuals.

PROPOSED DEFAULT: resolve two related but separate things:

1. Projectile damage to valid targets.
2. A disturbance/noise event affecting actors that perceive the shot.

If the firearm uses shot/pellets, define spread, range, target positions, and a bounded damage allocation. Do not apply a full single-target damage amount independently to every pack member by default.

The disturbance can happen even on a miss. Candidate reactions include hesitation, retreat, scattering, regrouping, aggression, or alerting nearby actors. Leadership, condition, surprise, and the enemy profile can modify the response. None of these reactions or probabilities is finalized.

Hearing a gunshot alone does not imply physical damage to every listener. Firing must not become a universal guaranteed fear button. A shot might reveal the party's location or alert a camp/patrol if the existing encounter system supports that consequence.

Follow the existing inventory-backed ammunition and `fight_*` supply helpers. First inspect the rifle-crossbow's real reload/shot behavior; a newly separate powder debit or renamed ammo key is a mechanics change, not a cosmetic label correction. No real-world firearm loading or construction procedure is needed.

## Enemy families and counterplay

All following roles are proposed behavior directions to validate against source:

| Family | Possible decision pattern | Content that must be verified |
| --- | --- | --- |
| Wolf pack | Coordinate, close on exposed targets, react to leader and disturbance | Exact gray/white differences, pack sizes, attacks, morale, loot |
| Lone leader | Use a capable solo move set; avoid useless pack-only actions | Lore, statistics, special attacks, reward |
| Bear | Apply heavy pressure with its own approach and close attacks | Charge/grab availability, damage, response to disruption |
| Boar | Approach, charge, recover, and react to injury | Exact charge rules, movement, injury behavior |
| Thug/crook | Fight according to actual gear, confidence, and opportunity | Equipment, escape rules, encounter outcomes |
| Camp bandits | Coordinate according to roles and react to alarms | Allies, reinforcement conditions, ranged gear, camp state |
| Guard patrol | Use patrol roles and the scene's established purpose | Legal/story consequences, group behavior, equipment |
| Were-creature | Follow its own move set and vulnerabilities | All supernatural properties and story outcomes |
| Boss/special | Use named abilities and possibly change priorities with conditions | Phase rules, exclusive loot, victory/death consequences |

Counterplay should use the current equipment. Stronger enemies may require preparation, consumables, companions, avoidance, or retreat. Do not solve an encounter by silently granting an unavailable magic weapon.

## Presentation and impact

PROPOSED PRESENTATION APPROACH:

- Keep the first-person scene, enemy sprites, foreground hands/weapons, effects, and HUD independently controllable.
- Combine articulated poses or frame sequences with screen-position and depth movement.
- A single static image can translate/scale; it does not create missing limb or body poses.
- Enemies can advance into melee range and recover there. Do not send every enemy back to its original distant position after every attack.
- Use readable preparation, a faster strike, contact, follow-through, and recovery.
- At contact, synchronize the appropriate reaction, sound, impact effect, and visible health/strength update.
- Keep the HUD stable during camera movement.
- Give hits, blocks, misses, dodges, interruptions, and death distinct reactions.
- Player weapon motion must connect with the selected target's intended contact area.
- Other enemies keep their own positions and state while one action is presented.
- Companion attacks can be presented from the side while retaining the protagonist's viewpoint; the exact method is open.
- Death needs its own final state and removal from active turn selection.

The combat result must be resolved/applied once. Rendering, screen prediction, repeated clicks, animation callbacks, skip, menu transitions, or resumed saves must not apply damage or rewards twice. Exact implementation must fit Ren'Py and the current save model.

For final art, use consistent illustrated enemies and foreground weapons in the game's established style. Transparent frame sequences, layered animation, or externally rendered sequences are candidate production routes. Validate one real illustrated exchange before estimating the entire asset workload. No final combat art or sound was created here.

## Hunting, consequences, loot, and XP

USER REQUIREMENTS:

- Hunting shares meaningful risk with fighting.
- Death is possible.
- Different enemies have different loot and XP rewards.

PROPOSED DEFAULTS:

- Tracking and approach affect starting distance, awareness, and initiative.
- Prey can escape; dangerous animals can turn and attack.
- Injuries and resource expenditure carry back into normal gameplay.
- Outcomes can distinguish victory, retreat, death, and incapacitation where the story permits it.
- Loot references canonical inventory IDs and conditions.
- XP values belong to the enemy/variant and any explicit encounter achievement.
- Rewards are granted once and remain consistent across save/load and scene return.

OPEN QUESTIONS:

- Does protagonist death show a load/restart screen, another existing death scene, or something else?
- Can named companions die permanently, be incapacitated, or have scene-specific survival rules?
- What can be earned after partial success and retreat?
- Must bodies be accessible before loot can be collected?
- Does fire or other damage affect recoverable loot quality?
- Do hunting and fighting use one XP progression or existing separate skills?

Do not introduce save deletion, ironman mode, permanent companion removal, or automatic resurrection from this discussion alone.

## Verified project integration rules

The audit base is `main` at `d33c0679de561ae7a27347227de2d319b71f0341`. It is a snapshot, not a command to reset the local checkout. No `AGENTS.md` was found in that remote tree; read any local instructions that exist when implementation begins.

The current repository uses class-owned state and label-driven events. Follow [the devdocs index](../README.md) and the active owner/template documents it links. Several older combat documents still describe old globals and old file paths; their examples are historical.

- `game/Utilities/Fight/FightSystemRuntime.rpy` owns the canonical `FightInfo` / `HuntInfo` state and combat operations. Reuse these objects; do not introduce a parallel encounter manager just to draw the new screen.
- `game/Utilities/Fight/FightScreen.rpy` owns `main_ui_fight_panel()` and combat presentation. The current layout is nested inside the normal main UI; a full-width combat scene requires a scoped combat branch in that existing layout.
- `game/Utilities/General/Screens/main_layout.rpy` owns `main_ui` and mode dispatch. Preserve normal room/dialog screens and return behavior.
- `game/Utilities/General/Player/Player.rpy` owns `player.condition.health`, `player.condition.energy`, and `player.combat`. Avoid old global mirrors or `renpy.store` wrappers.
- Existing `FightAttack`, `FightShoot`, and related action labels own the action flow. Screens display state and offer canonical actions; screen evaluation must not roll damage, spend resources, or award loot.
- Read the [code map](EXISTING_CODE_MAP.md) for equipment/supply IDs, enemy templates, reward ownership, result handling, and focused tests.
- Extend current enemy/move definitions where possible. Do not create one class or copied encounter loop per species.
- Keep the current item, room, event, calendar, and save owners. Do not add a parallel clock, inventory, progression system, or room dispatcher.
- Distinguish a result already supported by the game from a proposed new result. Enemy-first initiative and an actual fatal outcome require deliberate runtime changes; the screen must not claim these exist before they do.

### Gaps that require real decisions or mechanics work

| Topic | Verified current state | Desired direction / next decision |
| --- | --- | --- |
| Death | `fight_finish_player_action()` turns zero health into health 1, sickness and a defeat result | Support the user's requested possibility of death; identify the existing death/return flow and specify which encounters may be fatal. No save deletion or automatic permanent companion death. |
| Initiative | Player action precedes enemy response in the ordinary action path | Add explicit enemy-first cases with readable opening state. Exact turn order and action economy remain proposed. |
| Full-width first-person HUD | Combat currently sits inside the normal main UI columns | Add a scoped fight-mode layout with scene, centered portrait and bottom controls. Do not replace the normal room UI. |
| Ranged weapons | One canonical hybrid rifle-crossbow supports arrow and shot modes | Preserve that identity until a separate-weapon decision is made. Show loaded mode, reserve resources, and reload state accurately. |
| Player Strength | Existing energy resource is already presented as `Силы` | Reuse that mapping. Companion resource presentation needs its own verified source. |
| Hunting knife | Requested; no canonical player knife item found in the focused audit | Search the current checkout and story-specific items; establish an item and moves only as a specific content task if absent. |
| Fire bottle | `fire_bomb_001` already exists with a canonical all-active-enemies action | Reuse its inventory and `FightThrowFireBomb` path. Do not treat a new bottle icon as a new item or change the affected targets through layout alone. |
| Experience rewards | Existing per-enemy `exploration_reward` feeds exploration-derived `fight_player_level()`; no separate combat XP balance found | Decide whether the user's differing XP rewards remain exploration-based or require a deliberate progression change. Do not display invented XP values. |
| Enemy variety | Existing templates and runtime behaviors are available | Audit which requested move, vulnerability, pack reaction, loot and XP behaviors are genuinely implemented. Do not replace them with cosmetic labels. |
| Melee art | Existing illustrated enemy images are mostly opaque scenes | Reuse them for the reference; produce independent enemy poses and foreground weapon art for convincing articulated combat. |

## Concrete local-agent intake

1. Read this brief and SOURCE_USER_MESSAGES.md.
2. Read [EXISTING_CODE_MAP.md](EXISTING_CODE_MAP.md), [SCREEN_AND_MOTION_SPEC.md](SCREEN_AND_MOTION_SPEC.md), the active devdocs index, and any local `AGENTS.md`.
3. Identify the current branch, working-tree changes, and actual Ren'Py version. Do not discard work, switch branches, or reset to the audit commit merely to match this brief.
4. Locate existing combat, hunting, equipment, ammunition, armor, enemy, reward, health/resource, and encounter entry/return logic.
5. Map each requirement to code that can be reused, code that needs a focused change, or missing content.
6. Inspect existing assets and distinguish reusable backgrounds/portraits from missing action frames and effects.
7. State which proposed defaults already match the game and which open decisions materially affect implementation.
8. Propose a bounded first implementation using current project naming and patterns. Continue according to the user's active local task rather than treating this document as blanket permission for unrelated refactoring.

A suggested first integrated encounter uses the existing rifle-crossbow, old axe, and cuirass against an existing wolf encounter. Add independent pack actors only when the runtime and art support them. This is a proposal for a first implementation target, not a completed level.

As the corresponding mechanics are implemented, this encounter can demonstrate real resource use, target damage, individual/group reactions, closing distance, melee, retreat, death, loot, and progression rewards. These are staged goals; the first screen integration uses existing state and actions and reports unsupported mechanics. A separate human and heavy-animal encounter can later test that enemy-specific rules are actually reusable.

## Verification goals for a future implementation

These are acceptance goals, not a statement that tests have been run:

- The portrait layout and actual equipment list match the user's requirements.
- An enemy can legally act before the player.
- Invalid range/resource/ammo actions are unavailable or clearly rejected.
- Different enemies choose appropriate legal moves.
- Target damage, gunshot disturbance, and status changes are not conflated.
- Damage and rewards occur once even when inputs repeat or UI/animation state changes.
- Physical hit, block, miss, and death have distinguishable presentation.
- The enemy remains at its actual post-action distance.
- Victory is not hardcoded; poor equipment/resource state can lead to defeat or death.
- Loot and XP use the current game's identifiers and progression.
- Room, HUD, event, and calendar state return correctly.
- Save/load/rollback follow a deliberate policy compatible with the current game.
- Real gameplay verification is distinguished from Python-only checks or browser previews.

## Included screen reference

Open [first_person_combat_preview.html](first_person_combat_preview.html) from a full repository checkout in a browser. It references existing `game/images/` assets with relative paths. The GitHub code viewer will show the HTML source; it does not run this preview.

This is the current visual direction: scene-dominant first-person framing, compact player portrait and Health/Strength bars, optional supported companion portrait, actual equipment concepts, and fight/hunt presentation states. The page itself explains its controls, sample values, and missing production assets.

Any interaction in this browser reference is a deterministic UI demonstration. It does not run the Ren'Py combat rules, spend real inventory, implement AI, establish balance, or grant rewards. Translate the presentation into the existing Ren'Py screen/action ownership; do not port its demonstration JavaScript as the game rules.

The earlier generic layout and mannequin study are not shipped as competing implementation templates. Their useful lessons are retained in [SCREEN_AND_MOTION_SPEC.md](SCREEN_AND_MOTION_SPEC.md): preparation, approach, contact, reaction, persistent range, independent actors, and a stable HUD. Their swords, shields, spears, sample damage values, and fixed outcomes were never approved arsenal or balance.

## Reference documentation

The user requirements above come from the conversation. These technical references are supplementary, and should be checked against the installed SDK when implementation begins:

- Ren'Py screens: https://www.renpy.org/doc/html/screens.html
- Ren'Py transforms and image animation: https://www.renpy.org/doc/html/transforms.html
- Ren'Py perspective stage: https://www.renpy.org/doc/html/3dstage.html
- Ren'Py audio: https://www.renpy.org/doc/html/audio.html
- Ren'Py screen return/actions: https://www.renpy.org/doc/html/screen_actions.html
- Codex project context: https://learn.chatgpt.com/docs/projects
- Codex prompting and local file context: https://learn.chatgpt.com/docs/prompting
