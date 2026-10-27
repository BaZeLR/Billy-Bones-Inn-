# First-person combat and hunting — Codex handoff

This folder makes the user's combat design available to the local coding agent without needing the ChatGPT conversation. It contains a visual screen reference, the requirements and proposals, and a map of the existing Ren'Py implementation.

**Current delivery:** project documentation and an interactive HTML design reference. No `.rpy` runtime files are changed by this handoff. Real combat, hunting, inventory and rewards remain owned by the existing game.

**Audit baseline:** [`main` at `d33c0679de561ae7a27347227de2d319b71f0341`](https://github.com/BaZeLR/Billy-Bones-Inn-/tree/d33c0679de561ae7a27347227de2d319b71f0341), inspected 27 October 2026. Recheck differences in the local checkout; do not reset local work to this revision.

## Open the screen

Open [first_person_combat_preview.html](first_person_combat_preview.html) in a browser from a repository checkout that includes `game/images/`. It uses existing project artwork through relative paths and needs no build step. The GitHub file viewer shows source; download/sync the repository files before opening it locally.

The reference puts the illustrated threat in the foreground of the player's attention, with the player portrait centered near the bottom, compact Health/Strength bars, optional companion presence, and equipment along the bottom edge. Fight and hunt examples use the project's wolf, bear, boar and thug artwork.

The controls demonstrate presentation and selection. Example values and outcomes are not the game's balance or combat calculations. Full scene illustrations can establish composition and mood, but independent enemy and weapon poses are still needed for articulated melee.

### Fight reference

![First-person wolf encounter design with the bottom portrait, companion and equipment HUD](preview-desktop.jpg)

### Hunt reference

![First-person hunting design with boar target selection and the hybrid ranged weapon](preview-hunt.jpg)

## Give this to local Codex

Paste [START_HERE.txt](START_HERE.txt) into the agent working on the actual game checkout. If the local project does not yet contain this folder, have the agent fetch the remote changes while preserving local work before it begins.

| Read in this order | Purpose |
| --- | --- |
| [COMBAT_HANDOFF.md](COMBAT_HANDOFF.md) | Confirmed requirements, proposed rules, actual arsenal, enemy roster and open decisions |
| [EXISTING_CODE_MAP.md](EXISTING_CODE_MAP.md) | Verified runtime owners, actions, item/supply IDs, enemy/reward paths, gaps and test gates |
| [SCREEN_AND_MOTION_SPEC.md](SCREEN_AND_MOTION_SPEC.md) | Layout, screen states, melee contact, required art and a scoped implementation sequence |
| [first_person_combat_preview.html](first_person_combat_preview.html) | Interactive visual reference using existing project art |
| [SOURCE_USER_MESSAGES.md](SOURCE_USER_MESSAGES.md) | The relevant original user wording, retained to resolve interpretation questions |

The architecture authority remains [devdocs/README.md](../README.md) and its active owner/template documents. This folder defines the requested combat direction; it does not establish a parallel architecture.

## Decisions Codex must preserve

- First-person fight/hunt view; the player's portrait stays at bottom center and companions appear when present.
- Two small player bars show Health and Strength. Current player energy is already displayed as `Силы`; reuse that owner.
- Bottom equipment/ammunition/consumable controls use the player's real items and supply paths.
- Combat must become demanding, with uncertain victory, enemy-specific moves and vulnerabilities, different rewards, possible death and enemies that can act first.
- The user-specified arsenal is the old axe, cuirass, fists, hunting knife, rifle/shot and arbalet modes, bee jar and fire bottle. The knife's canonical implementation still needs verification. The runtime currently combines the ranged modes in one rifle-crossbow item; do not silently split it.
- The vibranium ring does not gain a working combat power in this world.
- Earlier generic swords, shields, spears and fixed sample damage were illustration choices. They are not approved starting equipment or balance.

## Existing behavior that must not be mistaken for the finished design

| Topic | Current source / implication |
| --- | --- |
| Fatal damage | Ordinary defeat restores the player to 1 health. Real death needs a deliberate runtime outcome and continuation path. |
| Initiative | Ordinary actions lead into an enemy response. An enemy-first opening requires a mechanics change. |
| Screen size | Combat is nested in the normal UI columns. The full-width scene needs a scoped fight-mode branch in existing `main_ui`. |
| Companion bars | Dog loyalty appears in energy-shaped display fields; some companion rows contain placeholders. Do not present these as real stamina/health. |
| Ranged inventory | `rusty_hunter_rifle_001` is a hybrid. Loaded ammo and reserve resources must follow its existing rules. |
| Contact / rewards | Current resolvers already change state, and victory rewards are already granted by the runtime. Animation and the loot screen must not apply them again. |

See the code map for exact source locations and further gaps. These are implementation facts, not reasons to abandon the requested mechanics.

## Completion means observable game behavior

The first implementation should integrate the new view with actual state and canonical actions. A browser preview alone does not complete gameplay. Verify selection, ammunition, resource changes, a real supported companion, and return to the normal room UI. Then verify independent enemy motion/contact, enemy-first actions, fatal outcomes, distinct enemy behavior, hunting outcomes and rewards as their corresponding mechanics are implemented.

Some existing source tests intentionally assert the old right-panel commands and picture layout. A scoped combat redesign will need those expectations updated while preserving tests for ownership, inventory, single state objects and return flow. Run focused checks and Ren'Py lint/playtesting where the SDK is available; report the difference between source checks and in-game evidence.

No numerical balance, action economy, companion permanent-death policy, loot-damage rule, or new magic capability is established by this handoff. Record new decisions with their reason and source as implementation proceeds.

## Reference verification

The HTML reference was opened in a real Chromium browser. Its four scenes, six equipment selections, two ammunition modes, target selection, companion toggle, three impact examples, contact timing, cancellation and reduced-motion behavior were checked. The layout was checked at 1440, 1366, 768 and 390 pixels wide, and the included screenshots were rendered from that page. No script errors or failed asset loads were observed. Documentation links were checked against the inspected repository tree and new files.

This validation covers the browser reference and the source-grounded handoff. No Ren'Py gameplay execution, balance test or save/load verification was performed for this documentation change.
