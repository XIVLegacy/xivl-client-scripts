# Attack volume, ammunition and command category predicates

This page records the attack command volume and ammunition methods, the
my-command work gate and the category predicates that command classes answer.
It is static bytecode evidence. It does not establish server behaviour.

## Attack volume

`GameCommandBaseClass.getAttackVolume` returns 1
(`command/game/gamecommandbaseclass.lua`, `root/proto36`). `AttackCommand`
overrides it (`command/game/attackcommand.lua`, `root/proto12`, lines
311-348). The override takes four arguments after `self` and uses the third and
fourth. It calls `getHPMax` on the third and compares the fourth with a share
of that value. Reading them as the target and a damage amount is an inference.

The result depends on the command ID first.

| Command IDs | Volume |
| --- | ---: |
| 22103, 22105, 22109, 26857, 27578 | 0 |
| 22108, 26858, 26859, 27037, 27757, 27759 | 1 |
| 27038, 27039, 27579, 27758 | 2 |

The decompiled `if` chains read as if only the last ID of each group selects
it. The bytecode sends every listed ID to its group (pc 4-54). See
[Equality-chain rendering](unluac-equality-chain-rendering.md).

For any other ID, let `m` be the third argument's `getHPMax()` and `v` the
fourth argument (pc 55-72).

1. `v >= m / 13 * 1.1`: 2.
2. Otherwise `v >= m / 13 * 0.9`: 1.
3. Otherwise 0.

No decoded script looks up `getAttackVolume`, and a byte search of retail
`ffxivgame.exe` for the name, in ASCII and UTF-16, found none.

## Ammunition

`getUseAmmo` returns 0 in the base class (`root/proto101`). No class overrides
it and no decoded script looks it up.

`getUseAmmoMax` returns a negative code.

| Owner under `command/game/` | Result |
| --- | --- |
| `GameCommandBaseClass` | -2 for a weapon skill, -1 otherwise (`root/proto102`) |
| `AttackCommand` | -1 for 22114. Otherwise -2 when `isAttackCommand`, else -1 (`root/proto10`) |
| `ShotCommand`, `ThrowCommand` | -2 |
| `basic/MonsterAttackCommand` | -1 |

The one script caller is `CharaBaseClass.judgeAttackWorkIndex(command, hand)`
(`chara/charabaseclass_battle.lua`, `root/proto29`). It only tests for -1, so
no script separates -2 from other values.

1. `index = getAttackWorkIndexByHand(hand)`.
2. A nil command returns `(index, nil)`.
3. A command with `isThrowCommand` returns `(3, 3)`.
4. If `getAttackUseAmmo(index)` and `command:getUseAmmoMax()` both differ from
   -1, return `(1, 4)` for hand 1, `(2, 5)` for hand 2 and `(1, 4)` for any
   other hand.
5. Otherwise return `(index, nil)`.

`getAttackUseAmmo` has no definition in the decoded scripts, and its name is
not a plain ASCII string in the exe. What it returns is not established. This
page does not name the meaning of the two results beyond their use as the first
result in [Command effective parameters](command-effective-parameters.md#frequency).

## My-command work gate

`processCanCommandForMyCommandWork` returns `(true, 0)` for every argument set.
No class overrides it and no decoded script looks it up, so it is not one of
the gates in [Command refusal gates](command-refusal-gates.md). A byte search of
retail `ffxivgame.exe` for its name, in ASCII and UTF-16, found none.

`CharaBaseClass.getMyCommandWorkIndexByHand` and
`getMyCommandWorkIndexByEquipPoint` (`chara/charabaseclass_battle.lua`) map
inputs to an index. By hand, 0 and 1 give 1 and 2 gives 2. By equip point,
1, 5 and 6 give 1 and 2 and 7 give 2. Any other value returns nothing. No
decoded script looks up either method.

## Category predicates by command ID

These `GameCommandBaseClass` methods test `getCommandId()`.

| Method | True for |
| --- | --- |
| `isCraftCommand` (`root/proto29`) | 22001 |
| `isHarvestCommand` (`root/proto28`) | 22002-22009 |
| `isGiftCommand` (`root/proto21`) | 29500-29799 |
| `isPlayerCommand` (`root/proto27`) | every ID outside 23000-23999 |

`AttackCommand.isMagicMissileCommand` is true for 22301-22306, 28588, 28589,
28928 and 28929. `AttackCommand.isAttackCommand` is its negation.

## Category predicates by class

A method is false in `GameCommandBaseClass` unless this table or the sections
around it say otherwise.

| Predicate | Classes returning true |
| --- | --- |
| `isAttackCommand` | `AttackCommand` as above, `ShotCommand`, `MonsterAttackCommand` |
| `isAbilityCommand` | `AbilityBaseClass`, `GathererStealthAbility` |
| `isMagicCommand` | `MagicBaseClass` |
| `isWeaponSkillCommand` | `WeaponSkillBaseClass`, `MonsterTest`, `MonsterSubStatWeaponSkill` |
| `isThrowCommand` | `ThrowCommand`, `MonsterRangeAttack` |
| `isDefenceCommand` | `ShieldDefenceCommand`, `ShieldEffectCommand`, `MonsterShieldCommand` |
| `isConstanceCommand` | `ConstanceBaseClass` |
| `isAssistanceCommand` | none |
| `isExclusiveMainHand` | `GathererStealthAbility`, `CmnCrafterAbility`, `PointSearchAbility` |

Three predicates combine others.

| Method | Any of |
| --- | --- |
| `isNormalAttackCategoryCommand` (`root/proto31`) | attack, magic missile, throw |
| `isPhysicalCategoryCommand` (`root/proto32`) | attack, weapon skill, throw |
| `isMagicCategoryCommand` (`root/proto33`) | magic missile, magic |

`BattleCommandBaseClass.getCommandType` returns the first match of attack 1,
magic missile 2, ability 3, magic 4 and weapon skill 5, and 0 otherwise.
`AbilityBaseClass`, `MagicBaseClass` and `WeaponSkillBaseClass` return 3, 4 and
5 directly.

## Other predicates

`CommandBaseClass` (`command/commandbaseclass.lua`) returns false from
`isBattleCommand`, `isHostilityCommand` and `isDesktopCommandMode`.

| Predicate | Result |
| --- | --- |
| `isBattleCommand` | true in `BattleCommandBaseClass`, `ItemCommand`, `ActivateCommand`, `BewareCommand`, `ShieldEffectCommand`, `MonsterDummy`, `MonsterTest` |
| `isDesktopCommandMode` | true in `BonusPointCommand`, `ItemMaterializeCommand` |
| `isHostilityCommand` | `GameCommandBaseClass` returns the third result of `canFireForRelation`. `CmnCrafterAbility`, `PartyTargetCommand` and `PotionCommand` return false |
| `isNegotiationCommand` | `isJudgedAtNegotiationJudge()`, which is `command` sheet column 34 |

The sibling `CommandBaseClass` judge predicates read `command` sheet columns 30
(common), 31 (battle), 32 (craft) and 33 (harvest).

`BattleCommandBaseClass.canFireForRelation` returns no value (`root/proto4`),
so `isHostilityCommand` yields nil for a battle class that inherits that stub.
The overriding classes, and the absence of script callers, are recorded in
[Command target control modes](command-target-control-modes.md).

## Availability and registration predicates

| Predicate | Base | Overrides |
| --- | --- | --- |
| `isLongRangeCommand` | false | `BattleCommandBaseClass` returns no value. `MonsterRangeAttack` true. `AttackCommand` and `MonsterAttackCommand` as below |
| `isRegistable` | `isMagicCommand()` | `MonsterAbsorbWeaponSkill` tests `getCommandInformation(7) == 2` |

`AttackCommand.isLongRangeCommand(actor, hand)` returns true for 22114, false
when `isAutoAttack` is true, and otherwise
`actor:getWeaponLongRangeInformation(actor:getAttackWorkIndexByHand(hand))`.
`MonsterAttackCommand` returns the last expression for every ID.
`getWeaponLongRangeInformation` has no recovered definition. See
[Command range shape contract](command-range-shape-contract.md#natives-with-no-recovered-definition).

The dead, sitting, action-gauge and recast predicates are covered in
[Command refusal gates](command-refusal-gates.md) and
[Command cost and recast inputs](command-cost-and-recast.md). `isActionMenu` is
true in the base class and false in `HeadCustomizingCommand`, `HealingCommand`,
`DummyCommand`, `CheckCommand`, `ChangeEquipSetCommand`,
`CombinationManagementCommand`, `CommandCancelCommand`, `ActivateCommand`,
`ResetOccupiedCommand` and `PartyTargetCommand`.

## Not established

- The meaning of volume 0, 1 and 2, and what consumes it.
- What `getAttackUseAmmo` returns and how ammunition is consumed.
- Server rules that use these categories.
- Native callers that reach a predicate without a plain method name.

## Source identity

Inputs are from FINAL FANTASY XIV build `2012.09.19.0001`. Results were read
from the decoded Lua 5.1 bytecode, and the override lists come from a scan of
method assignments in all 2671 decoded scripts. `root/protoN` is zero-based
and `pc` is the zero-based instruction index. Resources are pinned by
[retail_lua_coverage.json](../manifests/retail_lua_coverage.json). The sizes
and hashes below are the decoded text entries of
[scripts.json](../manifests/scripts.json). The exe is SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, searched as
raw bytes with a script.

| Script under `lua/scripts/` | Bytes | SHA-256 |
| --- | --- | --- |
| `command/commandbaseclass.lua` | 4145 | `bf7dd5fa7a6530c0c3b683be16a252b7ffd62492bdc268f36322977dee4d3e31` |
| `command/game/gamecommandbaseclass.lua` | 55102 | `75f366ca597f77a8e4b506fa8d7b214171cfdbb8d913fa12aa685d72a0b3256b` |
| `command/game/battlecommandbaseclass.lua` | 2533 | `0eb0b8c77b05128461d94ca1a9bee9b65bccf397ab8efd60903c448915d1e757` |
| `command/game/attackcommand.lua` | 6812 | `3ea5f2f9749399019a21172925e82140a3eaab3ceaf950472aedc507bb86a7a6` |
| `command/game/weaponskill/monsterabsorbweaponskill.lua` | 3056 | `c90e1238be8b9a757414f1d08a70e33f158b2599bc14ed714a81843e1f210aee` |
| `chara/charabaseclass_battle.lua` | 35086 | `ca7d9bd52320e8aa62ecd853a0ce8d9e2e0ddc76fc504729b501b14b9bfcd959` |
