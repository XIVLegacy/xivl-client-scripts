# Command range and area getters

`GameCommandBaseClass` defines a set of getters for a command's reach and
area. The decoded scripts compose them in wrappers but contain no hit test,
and no decoded script calls those wrappers. The getters
show which values the client scripts hold, not how an area is evaluated.

## Sheet-backed values and defaults

| Method | `GameCommandBaseClass` value |
| --- | --- |
| `getRange` | `gameCommand` column 64 |
| `getBestRange` | column 65 |
| `getMinimumRange` | column 66 |
| `getEffectRange` | column 67 |
| `getRangeAngle` | 120 |
| `getRangeRotate` | 0 |
| `getRangeWidth` | 2 |
| `getCommandRangeHeight` | 10 |
| `getCommandRangeCode` | 0 |
| `getCommandTargettingMode` | -1 |
| `getCommandRangeInfo` | `-1,false` |
| `useWeaponRangeInformation` | `false,false` |
| `canUseCommandRangeAreaSelect` | false |

No class overrides `getRange`, `getBestRange`, `getMinimumRange` or
`getEffectRange`.

`canUseCommandRangeAreaSelect` has four overrides under `command/game/magic/`.
`cmncuremagic`, `ancientmagic` and `raisemagic` return false. `cmndrainmagic`
returns false for ids 28660, 28661, 28663 and 28664, and otherwise returns true
only when the actor `isEquippingMagicWeapon` for the given hand. No decoded
script calls the method.

## The battle override empties four getters

`BattleCommandBaseClass` defines `getCommandRangeCode`, `getRangeAngle`,
`useWeaponRangeInformation` and `getCommandTargettingMode` with no return
value. The defaults 0, 120 and -1 therefore do not reach a battle command.
No class defines its own `getRangeAngle` below this override, so the scripts
give no cone angle for any battle command. Width, rotation and height are
still inherited.

## Class overrides

| Class under `command/game/` | Range code | Targeting mode | `useWeaponRangeInformation` |
| --- | ---: | ---: | --- |
| `attackcommand` | 2 | 1 | `true,true` by default |
| `combinationstartcommand` | 2 | 1 | `true,true` |
| `negotiationcommand` | 2 | 1 | inherited |
| `ability/gathererstealthability` | 2 | 1 | `false,false` |
| `potioncommand` | 1 | 1 | inherited |
| `basic/monsterattackcommand` | inherited | 1 | `true,true` by default |
| `shieldeffectcommand` | inherited | inherited | `true,true` |
| `weaponskill/monsterdummy`, `weaponskill/monstertest` | `getCommandInformation(4)` | `getCommandInformation(5)` | `false,false` |

The id exceptions are:

| Class | Command ids | `useWeaponRangeInformation` |
| --- | --- | --- |
| `attackcommand` | 27578 | `true,false` |
| `attackcommand` | 22114 | `false,false` |
| `basic/monsterattackcommand` | 23331-23336, 23405-23407 | `false,true` |

The first result selects weapon data for the shape and the targeting mode. The
second selects it for the length.

## Composing wrappers

A "weapon branch" below means the actor `isPlayer()` and the relevant
`useWeaponRangeInformation` result is truthy. The work index comes from
`judgeAttackWorkIndex(command, hand)`.

| Wrapper | Weapon branch | Sheet and script branch |
| --- | --- | --- |
| `getCommandRangeShape` | `getAttackRangeShape(index)`, angle, 0, effect range | range code, angle, rotation, effect range |
| `getCommandRangeLength` | `getAttackRange(index)`, `getWeaponMinimumRange(index)` | range, minimum range |
| `getCommandRangeTargettingMode` | equipped weapon's `getWeaponRangeTargettingMode()`, or 1 with no weapon | `getCommandTargettingMode()` |

`attackcommand` replaces the shape wrapper. In its weapon branch a magic
missile command returns effect range 0, except command 28928, which keeps
column 67. `basic/monsterattackcommand` replaces it too and tests
`useWeaponRangeInformation` without the `isPlayer` condition.

Other targeting-mode wrappers:

| Class | `getCommandRangeTargettingMode` |
| --- | --- |
| `attackcommand` | 2 for ids 27037, 27038, 28588, else 1 |
| `basic/monsterattackcommand` | 2 for ids 23331-23336 and 23405-23407, else 1 |
| `shotcommand`, `throwcommand` | 1 |
| `weaponskill/attackweaponskill`, `cmnattackweaponskill`, `devideattackweaponskill` | forwards `getCommandTargettingMode`, which these battle classes leave empty |

## Weapon item values

| Method on `ItemBaseClass` | Result |
| --- | --- |
| `getWeaponRangeShape` | 1 for a mystic or conjurer weapon, else 2 |
| `getWeaponRangeTargettingMode` | 2 for a thaumaturge weapon, else 1 |

No script calls `getWeaponRangeShape`.

## Geometry overrides

`MonsterAttackWeaponSkill` sets width, rotation and height by command id, as
recorded in
[MonsterAttackWeaponSkill getter profile](monster-attack-weapon-skill-profiles.md).
`MonsterSubStatWeaponSkill` sets two of them:

| Method | Value |
| --- | --- |
| `getRangeWidth` | 4 for command 23365, else 2 |
| `getRangeRotate` | 180 for command 23042, else 0 |

The empty-override case for one encounter is in
[Garuda command range boundary](garuda-command-range-boundary.md).

## Natives with no recovered definition

`getAttackRangeShape`, `getAttackRange`, `getWeaponMinimumRange` and
`getWeaponLongRangeInformation` are called by these classes. No decoded script
defines them and the executable holds no `getAttackRange` string. The
executable also holds no `RangeShape`, `RangeTargetting` or `EffectRange`
string.

## Sources

Extraction `2012.09.19.0001`. Identities are pinned by
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json) and
[`scripts.json`](../manifests/scripts.json). Branches were read from the Lua
5.1 instructions. `main/fN` names the Nth child prototype of the chunk root.

| Script | Chunk SHA-256 | Locator |
| --- | --- | --- |
| `command/game/gamecommandbaseclass` | `1b3ba520dc0efb2f1941d2b8206d33f7a2e1a8ee52a6012092563395f853a6f7` | `getRange` to `canUseCommandRangeAreaSelect`, `main/f38-f53`, lines 678-966 |
| `command/game/battlecommandbaseclass` | `95d29680ba473e0090a3a90573d38e7ce13a9ca63759c7f846bc8a9e5fa83eb0` | `main/f3`, `f6`, `f7`, `f8` |
| `command/game/attackcommand` | `6172ecc0fa114fe9d0fd844ff9d9a1ab060455847b1c8adb2d88e83c0c546cda` | `main/f4-f7`, `f11` |
| `command/game/basic/monsterattackcommand` | `ae51e65d8506ba4ced525645164baabea706516baa97e6899569598d839727f8` | `main/f4`, `f5`, `f8` |
| `command/game/weaponskill/monstersubstatweaponskill` | `d1a6c82d116684f63f24295dcac8775f14d454a1cab908312e2520cb29b174a6` | `main/f2`, `f3` |
| `item/itembaseclass_common` | `55f24303105864b50b37bab4e796f81ad65b889a08ff665e6130be96e62ba4d6` | `main/f136`, `f137` |

The other classes in the tables are identified by the same manifests. Sheet
value distributions are in
`xivl-client-data:docs/command-target-and-range-columns.md`.

## What is not established

- The geometry that range codes 0, 1, 2 and weapon shapes 1 and 2 stand for.
- The meaning of targeting modes -1, 1 and 2.
- Units, the angle convention, whether effect range is a radius, and what
  the area is centred on.
- The meaning of `-1` in columns 64 and 65.
- Any native range test and any server area rule.
