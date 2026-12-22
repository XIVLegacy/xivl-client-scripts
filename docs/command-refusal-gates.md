# Command refusal gates

`GameCommandBaseClass` checks a command in a fixed order and returns the first
refusal as a `worldMaster` text ID. This page records that order, the
actor-state matrix, and how the Desktop shows the refusal. It is static script
evidence. Server validation and native command admission are not covered.

The base actor-state predicate is introduced in
[Passive-mode command state check](passive-mode-command-contract.md). The
ActionMenu entry route is in
[ActionMenu ShortCutAction route](action-menu-shortcut-action-route.md), which
also covers `canCommand` and the `isStackIntoActionMenu` results. Missing-hand
and target handling and the alert ranges also appear in
[Equipment and cancel command contracts](equipment-cancel-command-contracts.md#return-and-refusal-handling).

## Entry points

`canFire` (`gamecommandbaseclass.lua:2309-2325`, `root/proto111`) calls
`processCanFire` and returns only its first result. The text ID is dropped.

`processCanFire` (lines 2459-2512, `root/proto113`) takes the actor and nine
more arguments. It does the following before the main checks.

1. A nil hand argument is filled by `judgeHand`. A nil result there returns
   `(false, 0)`.
2. A nil target becomes the actor. A supplied target whose `_isAlive` is false
   returns one `false` with no text ID.
3. It calls `checkFireImpl`.

`judgeHand` (lines 2214-2241) asks `searchCommandSlot` for the hand only for
action-bar commands. Those are IDs 26000-29999 except 29458-29464, 29497 and
29501, and IDs 22100-22499 except 22101-22103, 22105-22107, 22109-22112,
22301 and 22304-22306. Such a command that is in no custom slot yields nil.
Every other ID yields hand 0.

Both check paths first call `judgeAtForceTarget` (lines 2675-2684), except for
harvest commands 22002-22009. It replaces the target with the actor unless
`canAimForRelation` returns a truthy second or third value. The base method
returns true, false, false.

## Gate order

| Step | `checkFireImpl`, `root/proto112` | `processCanFireWithoutTarget`, `root/proto114` | Text ID |
| --- | --- | --- | --- |
| 1 | Actor state | Actor state | See [matrix](#actor-state-matrix) |
| 2 | Slot compatibility | Slot compatibility | 32527 |
| 3 | Recast | HP cost | 32544 or 32551 |
| 4 | HP cost | MP cost | 32551 or 32545 |
| 5 | MP cost | TP cost | 32545 or 32546 |
| 6 | TP cost | `canFireDetail` | 32546 or per command |
| 7 | `canFireDetail` | Recast | per command or 32544 |

Success is `(true, 0)`. On the recast refusal only,
`processCanFireWithoutTarget` returns a third value `true`. Its caller is
`DesktopWidget.isStackIntoActionMenu`. That path does not run `judgeHand`, nil
filling or the target liveness test.

## Individual gates

Slot compatibility (`processCanCommandForSkill`, lines 216-239) finds the
custom slot holding the command for the given hand. It refuses only when a
slot is found and `parameterSave.commandSlot_compatibility[slot]` is falsey.

Recast (`processCanCommandForRecastTime`, lines 332-367) refuses only when all
of these hold: `gameCommandBasic` column 79 is positive, a custom slot holds
the command, and `parameterSave.commandSlot_recastTime[slot]` is greater than
`worldMaster:_getServerTime()`.

HP, MP and TP gates are described in
[Command cost and recast inputs](command-cost-and-recast.md). The MP and TP
gates are written inline and do not call `processCanCommandForMpCost` or
`processCanCommandForTpCost`.

`canFireDetail` returns `(true, 0)` in the base class. Command subclasses
override it.

`processCanCommandForChangeActorStat` (lines 244-264) reads `gameCommand`
column 68. A value other than -1 is passed to `_canChangeActorMainStat`, and a
false result gives 32501. Neither check path calls this method, and no other
caller exists in the decoded corpus. The sheet holds -1 on 1602 of 1611 rows,
30 on 3, 50 on 4, 70 on 1 and 81 on 1.

## Actor state matrix

`processCanCommandForActorStat` (lines 73-172, `root/proto5`) reads
`actor:_getActorMainStat()` and `gameCommand` column 37. It applies these
tests in order.

1. State 1 or 3 and `canFireOnDead` false: refuse with the dead text.
2. State 11, 13 or 14 and `isAvailableOnSit` false: refuse with 32501.
3. Category 0: pass.
4. Apply the table below.
5. Any state not in the table: pass.

`ok` is a pass. A number is the refusal text ID.

| State | Cat 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | ok | ok | ok | 32504 | 32505 | ok | ok | ok |
| 2 | ok | 32502 | ok | 32504 | 32505 | ok | 32502 | 32502 |
| 30, 31, 32 | ok | 32502 | 32503 | ok | 32505 | 32502 | ok | 32502 |
| 50, 51 | ok | 32502 | 32503 | 32504 | ok | 32502 | 32502 | ok |
| 70 | ok | 32502 | 32503 | 32504 | 32505 | ok | 32502 | ok |

States 1, 3, 11, 13 and 14 reach step 5 when their hook allows them, so every
category then passes.

The text ID comes from `getCanCommandErrTextIdForActorStat` (lines 186-211,
`root/proto7`), which looks only at the category. Its tests run in this order:
1, 5, 6 or 7 give 32502. Then 2 gives 32503, 3 gives 32504 and 4 gives 32505.
Anything else gives 32501. The later branch that names 32506 can never be
reached.

`gameCommand.csv` column 37 holds these values.

| Category | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| Rows | 668 | 85 | 706 | 108 | 42 | 2 |

No row holds 6 or 7.

## Dead and sitting overrides

| Class | Override |
| --- | --- |
| `PartyTargetCommand` | `canFireOnDead` true, `isAvailableOnSit` true |
| `ResetOccupiedCommand` | `canFireOnDead` true |
| `EquipAbilityCommand` | `isAvailableOnSit` true, dead text 32708 |
| `EquipCommand` | dead text 32708 |
| Both `EquipPartsShowHideCommand` scripts and `ChocoboRideCommand` | dead text 32501 |

The base dead text is 32509 (`root/proto6`).

## Text IDs

English meanings are paraphrased from `worldMaster.csv`, sheet column 1.

| ID | Meaning | Producer in these gates |
| --- | --- | --- |
| 32501 | Cannot be performed right now | Sitting states, state default, `ChocoboRideCommand` |
| 32502 | Passive mode only | State matrix, `ActivateCommand` |
| 32503 | Active mode only | State matrix, `ActivateCommand` |
| 32504 | Only while crafting | State matrix |
| 32505 | Only while gathering | State matrix |
| 32509 | Cannot be performed while KO'd | Base dead text |
| 32527 | Cannot be performed with current primary skill | Slot compatibility |
| 32544 | Cannot be used now | Recast |
| 32545 | Not enough MP | MP gate |
| 32546 | Not enough TP | TP gate |
| 32551 | Not enough HP | HP gate |
| 32708 | Cannot be performed | Equip command dead text |

Apart from 32527, the base methods on this page return nothing in the
32510-32543 block, which holds target, range, casting and Battle Regimen
texts. A whole-word search of the decoded
`command`, `widget` and `chara` scripts found no literal 32510-32526,
32528-32543 or 32547-32550.

## What the player sees

`PlayerBaseClass.command` sends nothing when the combined length of its two
string arguments exceeds 50, or when `canCommand` fails. `canCommand` can fail
on the burst blocker or on native `_canExecuteCommand` before any gate on this
page runs.

`DesktopWidget.executePlayerCommand`
(`desktopwidget_connector.lua:13617` onward) reacts to a false result for a
`GameCommandBaseClass` instance by calling `processCanFire` again to obtain the
text ID. Other command classes go to `alertCommandError`, which this page does
not cover. A nil or zero ID, or a
nil or zero command ID, shows nothing. Otherwise it calls
`worldMaster:alert(worldMaster, textId, commandId)` in these cases.

- The command is a `ProgCommandBaseClass` instance: any ID.
- Other commands: `32500 < id < 32600` or `32700 < id < 32800`.

`executePlayerEquipAction` (line 17462 onward) does the same with the two
ranges only, and passes hand 0.

A refusal that only the burst blocker or `_canExecuteCommand` produced leaves
`processCanFire` returning ID 0, so this path shows no message for it.

## Not established

- Server-side order, and whether a server sends the same text IDs.
- The checks inside native `_canExecuteCommand` and
  `_canChangeActorMainStat`.
- What produces the target, range and casting texts.
- The full set of `canFireDetail` results across command subclasses.
- Names for the actor main states beyond those the passive-mode page records.

## Source identity

Inputs are from FINAL FANTASY XIV build `2012.09.19.0001`. Sources under
`lua/scripts/` match [scripts.json](../manifests/scripts.json) after the
CRLF-pair-to-LF rule. Resources and decoded payloads match
[retail_lua_coverage.json](../manifests/retail_lua_coverage.json). Prototype
numbers and branch operands were checked by disassembling the decoded chunks.
`root/protoN` is zero-based.

| Script | Bytes | SHA-256 |
| --- | --- | --- |
| `command/game/gamecommandbaseclass.lua` | 55102 | `75f366ca597f77a8e4b506fa8d7b214171cfdbb8d913fa12aa685d72a0b3256b` |
| `widget/desktopwidget_connector.lua` | 660617 | `9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01` |
| `chara/player/playerbaseclass.lua` | 66466 | `6226b3fa15dfdbad279b7dba453f8a3b76fcb8b68bad6e14f5403d52987f76e4` |
| `command/game/partytargetcommand.lua` | 1273 | `9cc7e8ba165e6dac4cb3b3db62f48588252b5d67c203bf5a0a9efe61bb4a8b61` |
| `command/game/resetoccupiedcommand.lua` | 557 | `1ccdf1ea85f3566de96e8b0f4c234b95a40cdd4eb2f03ed90390930ea71ed3e2` |
| `command/equipabilitycommand.lua` | 573 | `e30ce52a98f6da6d1dae862d27cafb5e34ece9c8ece5f4786707779c12d4f383` |
| `command/equipcommand.lua` | 429 | `6984eac97e7ded09457f12654a1ff6cdf566c76f218b2bbe120ac47ccb0d970b` |
| `command/equippartsshowhidecommand.lua` | 468 | `0d5d18935b93e524b40f7e0d88695fd402f990b3bda1b3c3227efe3da8e3b103` |
| `command/game/prog/equippartsshowhidecommand.lua` | 468 | `0d5d18935b93e524b40f7e0d88695fd402f990b3bda1b3c3227efe3da8e3b103` |
| `command/game/prog/chocoboridecommand.lua` | 3031 | `64213d235d57b7437e998bc090f4c9270dd797910ac43f7a5a01c1a4afac5c03` |

Sheet sources are `xivl-client-data:csv/gameCommand.csv`
(`775AA8062AEBC9F394C97CB634B3A75D687FF03063C849B95333A6BCE8032811`),
`csv/gameCommandBasic.csv`
(`4D2D75D88E96D56D1B4812B27D1D8CBA68919EC9A4D4E2527647F4AE38CF7424`) and
`csv/worldMaster.csv`
(`2E2E2DD5CD9651388F6FA575B4229081AD0452165E78B725DF0A5B5B7CF7C643`).
