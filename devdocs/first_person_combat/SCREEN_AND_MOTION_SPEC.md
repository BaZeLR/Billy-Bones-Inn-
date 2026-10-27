# First-person fight / hunt screen and motion specification

Design reference prepared 27 October 2026 against `main` commit `d33c0679de561ae7a27347227de2d319b71f0341`. This document specifies the intended presentation and a proposed implementation sequence. It does not report an implemented Ren'Py screen. Read [COMBAT_HANDOFF.md](COMBAT_HANDOFF.md) for requirement status and [EXISTING_CODE_MAP.md](EXISTING_CODE_MAP.md) for the current mechanics.

The browser reference is [first_person_combat_preview.html](first_person_combat_preview.html). Open it from a checkout with the existing `game/images` assets. Its values, controls and impact examples are illustrative. They must not become balance data, inventory records or predetermined encounter outcomes.

## 1. The visual target

The player looks directly at the threat. The scene occupies most of the view; the interface makes the next decision readable without burying the opponent in statistics. Use the game's illustrated art, restrained brass edging, dark leather surfaces and legible warm text. Preserve sufficient contrast rather than making every control dim for atmosphere.

**Confirmed arrangement:** the player's face is centered near the bottom, companion faces appear beside it when those companions are actually present, two compact bars show Health and Strength, and a low equipment strip exposes armor, weapons, ammunition and usable items. This arrangement supersedes the earlier generic weapon examples.

The following proportions are proposed starting points, not fixed coordinates:

| Zone | Placement and approximate share | Information and behavior |
| --- | --- | --- |
| Encounter scene | Full width; roughly upper 70–80% | Environment, enemies, foreground weapon and impacts; keep faces and contact areas visible |
| Threat information | Small upper corner or beside selected target | Target identity, selected marker and readable condition; detailed statistics on inspection |
| Action cue | Just above the bottom HUD | Whose action it is, selected move and one concise outcome line |
| Party portraits | Bottom center, overlapping the HUD edge | Player anchored at center; present companions beside the player; inspection on selection |
| Health / Strength | Immediately beside or below the player portrait | Compact labelled bars with accessible current/max values |
| Equipment strip | Bottom edge; about 12–18% of height | Equipped armor, available weapons, loaded ammunition, reserves and consumables |

At narrow sizes, reduce decoration and wrap the equipment strip before shrinking text or covering the opponent. Keep the player portrait centered independently of whether one or several companions are shown. A companion's absence should remove its slot, not leave a fabricated character portrait.

## 2. Display the real owners and resources

The existing [FightScreen.rpy](../../game/Utilities/Fight/FightScreen.rpy) already displays energy as **«Силы»**. The player's Health and Strength bars can therefore preserve current semantics: `player.condition.health` and `player.condition.energy`. Do not add a second stamina/Strength resource for this layout.

The current `fight_company_display_rows()` needs careful handling: its dog row places **loyalty** in the `energy` fields, while unknown companions receive zero-valued placeholders. Neither is evidence of a real companion stamina resource. Show the dog's actual health and a correctly named loyalty value if useful; omit an unsupported bar. Resolve a named companion's real state owner before drawing meaningful combat statistics.

The strip must distinguish **equipped**, **available**, **selected for inspection**, **loaded** and **unavailable**. Merely clicking an icon to inspect it must not spend a turn or consume it. The final weapon-switch action cost is a mechanics decision, not a consequence of highlighting a button.

Use the old axe, fists, cuirass, the current ranged weapon, and real supplies. The runtime currently has one hybrid rifle/crossbow item, `rusty_hunter_rifle_001`, with arrow and droplet modes. Present the actual loaded mode and reserves; do not manufacture separate rifle and crossbow inventory entries. The user's hunting knife remains requested content whose canonical item must be identified or deliberately added later. Bee and fire items must use the existing owners described in the code map. The vibranium ring receives no working combat ability in this world.

When canonical logic makes an action unavailable, for example because of an empty chamber or missing ammunition, explain the reason. Add no new eligibility rule solely for the screen. The exact eligibility check belongs to the canonical action logic; do not duplicate formulas in the screen or let a visually enabled button bypass them.

## 3. Integrate through the current UI

The current [main_layout.rpy](../../game/Utilities/General/Screens/main_layout.rpy) renders a 72% left column, a 28% right HUD and a reserved textbox area. `main_ui_left_panel()` dispatches to `main_ui_fight_panel()` when `main_ui_runtime.mode == "fight"`. Restyling that panel alone cannot produce the full-width reference.

**Proposed integration:** introduce a scoped fight-mode layout branch inside the existing `main_ui`, reusing the combat panel and the project's established styles where appropriate. Make its scene and bottom HUD use the intended space. Preserve the current room, dialogue and other mode branches. Avoid adding a second competing always-visible HUD.

Keep the canonical chain in [FightSystemRuntime.rpy](../../game/Utilities/Fight/FightSystemRuntime.rpy): `fight_action_items()` → existing `FightAttack`, `FightShoot`, `FightReload`, `FightBlock` and other action labels → their runtime functions → `FightApplyActionResult` → `FightEnd` / `fight_finish_to_room`. The screen presents legal actions and requests the chosen action; labels and runtime own consequences and scene return.

A presentation layer may need richer action-result information, but it should extend these owners rather than create another combat engine. In particular, current action functions already mutate state before `FightApplyActionResult` receives their result. Animated health changes must reflect that resolved result; they must not subtract the damage a second time.

## 4. Make melee feel close

An enemy needs both a credible body action and movement through the scene. Use these phases as a proposed choreography:

1. **Approach:** move the attacker from its current distance to a valid striking position. Other enemies retain their own positions.
2. **Preparation:** show a readable weight shift, raised limb, lowered head or other move-specific cue.
3. **Strike:** accelerate into the attack. A bite, claw swipe, cudgel swing and charge need different poses and paths.
4. **Contact:** align the contact point with the defender or foreground weapon. Synchronize the appropriate sound, impact cue, reaction and displayed health/Strength change.
5. **Follow-through and response:** show the attacker completing or losing the motion and the defender reacting to the actual result.
6. **Recovery:** return to a usable ready pose at the resulting distance. An enemy that has closed into melee should not automatically teleport back to its distant starting point.

Keep scene/camera movement separate from the HUD. Use short, restrained shake, a local impact mark or a brief vignette where the result warrants it. A missed attack should not produce the same red damage flash as a hit; a successful guard should communicate its own resource cost and contact. A defeated enemy leaves the active target/turn selection and receives a final visual state.

Timing values remain tunable. Begin with one real exchange: old axe against one established opponent, showing both a successful hit and an unsuccessful defense. Judge contact, readability and recovery before producing every enemy animation. Companion attacks can enter from the side of the player's view without switching to an external camera.

## 5. Art and presentation data needed

The inspected wolf, bear, boar and thug assets are **complete opaque scene illustrations**. They are useful now for composition, target portraits and the browser reference. Translating or enlarging such an image also moves its background; it does not provide independent limbs, a transparent enemy, or separately positioned pack members.

For independent combat animation, prepare consistent enemy cutouts or frame sequences against a separate environment. A practical first asset manifest is:

| Asset / data | Minimum useful content |
| --- | --- |
| Environment | Stable scene background and safe foreground/HUD areas |
| Enemy | Ready, preparation, strike/contact, recovery, hurt and defeated states; additional defense/projectile poses only where that enemy uses them |
| Placement | Ground anchor, apparent scale at supported distances and intended contact area |
| Player foreground | Actual weapon/hand ready, attack, guard and recovery views appropriate to the action |
| Move presentation | Attacker, defender/target, cue, contact phase, reaction, sound/effect references and resulting position |
| Impact variants | Hit, guard, miss/dodge, interruption and death, with reduced-motion alternatives |

These are responsibilities, not mandatory new classes or a demand for a custom animation framework. Reuse project conventions. Missing assets should be explicitly identified; do not silently call a cropped scene a finished combat sprite.

## 6. Screen states and outcome honesty

| State | What the screen communicates | Implementation status / constraint |
| --- | --- | --- |
| Player choice | Selected target, readable resources and legal actions | Existing actions can supply the starting behavior |
| Enemy acts first | Clear opening threat and whose action is being presented | Requested mechanic; current player-then-response flow needs extension |
| Action underway | The committed action and current attacker | Block duplicate gameplay activation; keep ordinary UI/menu behavior coherent |
| Impact / recovery | The actual result and resulting positions | Presentation must apply no additional damage, ammunition cost or reward |
| Victory / loot | Defeated threats and real earned rewards | Read canonical outcome/loot; do not grant rewards from screen display |
| Retreat | Success or failure and resulting encounter state | Use canonical retreat result, not a free scene-exit button |
| Defeat | Current nonfatal consequence when applicable | Existing code restores the protagonist to 1 health and applies illness/consequences |
| Death | Final fatal result and the game's chosen continuation | User requirement; not implemented by the current defeat path |

Save/load, rollback, skip, repeated clicks and returning from menus must not repeat action effects. Resolve the state exactly once, then present it. Decide how saved or interrupted presentation resumes using the project's Ren'Py conventions; do not conceal this issue with a separate uncontrolled animation timer.

Provide visible keyboard focus and equivalent target/action selection without hover. Preserve established menu shortcuts unless an actual conflict is addressed. Offer reduced motion that removes shake and aggressive zoom while retaining outcome text and clear hit/guard cues. Do not encode target, danger or depleted resources through color alone.

## 7. Optional additions worth considering

These are proposals, not newly approved rules:

- **Readable intent:** a short cue such as a lowered head or a displayed threatening move can help the player prepare. Reveal only information the chosen encounter design intends to reveal.
- **Preparation feedback:** show loaded ammunition and the next legal reload choice directly on the ranged-weapon slot, using the same eligibility checks as the action.
- **Hunt pressure:** approach/awareness cues can explain why prey flees or a dangerous animal gains the opening move. Exact tracking, distance and initiative rules remain to be designed.
- **Gunshot reactions:** separate projectile damage from noise/morale reactions. A missed shot may still disturb nearby actors, but hearing it must not automatically damage or terrify every enemy.

## 8. Economical delivery sequence

First deliver the new fight-mode layout against existing state and actions, with honest unsupported states. Next validate one illustrated melee exchange with the needed art and deterministic presentation of a resolved result. Then extend the runtime for real enemy initiative and fatal outcomes, preserving the agreed story consequences. Finally expand move-specific animation, enemy behaviors and balance across the roster.

Keep presentation completion and mechanics completion separately reportable. The acceptance evidence should include the bottom-center portrait and resource bars, actual equipment/ammunition, one companion case without fabricated statistics, one successful return to the normal room HUD, and one attack whose effects cannot be duplicated through presentation. Death, enemy-first turns, multiple enemies and hunting outcomes require their own working examples before being described as complete.
