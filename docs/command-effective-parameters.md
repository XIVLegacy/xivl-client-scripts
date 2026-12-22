# Command effective parameters

`GameCommandBaseClass` scales each of four command parameters by the actor's
level and by class compatibility. This page records the arithmetic, the
per-class factor overrides, the frequency getter and which of these getters any
script runs. It is static bytecode evidence. It does not establish what a
server computes.

Sheet columns, and a summary of the product and of the compatibility and TP
factors, are in `xivl-client-data:docs/command-battle-params.md`. This page
adds the guards, boundaries, class overrides and callers. The status form of the same
model is in [Status sheet values](status-sheet-values.md), and the HP, MP and
TP gates are in [Command cost and recast inputs](command-cost-and-recast.md).

## Parameter getters

`getCommandParam1` to `getCommandParam4` take `(self, actor, hand, target)`.
`getCommandParam1` is `root/proto88` of
`command/game/gamecommandbaseclass.lua` (lines 1777-1794).

| Parameter | Base | Grow selector | Compatibility coefficient | TP coefficient |
| --- | ---: | ---: | ---: | ---: |
| 1 | 43 | 42 | 44 | 45 |
| 2 | 48 | 47 | 49 | 50 |
| 3 | 53 | 52 | 54 | 55 |
| 4 | 58 | 57 | 59 | 60 |

The columns are `gameCommand` positions. If `actor`, `hand` or `target` is nil,
or `target:_isAlive()` is false, the result is the base column times 1.
Otherwise it is:

`getCommandLevelAdjust(base) * compatibility * tp`

`getCommandParamNLevelAdjustGrow` returns nil when the grow column is below 0.
Otherwise it returns `actor:judgeGrowColumn(target, column)`. That script method can translate the
column by whether each side is a player, as recorded in
`xivl-decomp:docs/actor/grow-data-boundary.md`. The `hand` argument does not
take part.

`getCommandTPPowerWithAdjust` (`root/proto73`) returns 1 when the coefficient
is 0, and `1 - (1 - 1) * (1 - coefficient)` otherwise. The result is 1 for any
finite coefficient, and no class overrides the method.

## Class compatibility

`getCommandCompatibilityByHand(actor, hand)` (`root/proto57`) selects a skill.
It is `actor:getStateMainSkillForSub()` when `hand` is 2 and
`actor:getStateMainSkill()` for any other value. It passes that skill and the
actor to `getCommandCompatibility`.

`getCommandCompatibility(skill, actor)` (`root/proto56`) applies these tests in
order. `main` is `gameCommandBasic` column 38.

1. `skill` is 0: return 0.
2. `skill` equals `main`: return 1.
3. `actor` is not nil, `actor:isJob(skill)` is true and
   `actor:getStateMainSkill()` equals `main`: return 1.
4. Return `min(1, v / 100)`, where `v` is column `8 + skill - 1` of the
   `compatibility` sheet row named by `gameCommandBasic` column 40
   (`root/proto54` and `root/proto55`).

There is no lower bound. `isJob` accepts 15-19 and 26-27
(`chara/charabaseclass_ffxivbattle.lua`, `root/proto6`).

`getCommandCompatibilityWithAdjust(k, actor, hand, target)` (`root/proto72`)
returns 1 when `k` is 0 and `1 - (1 - c) * k` otherwise, where `c` is the value
by hand.

This differs from the status multiplier. `getStatusCompatibilityWithAdjust`
(`status/statusbaseclass.lua`, `root/proto16`) returns `c - (1 - c) * k`. The
two agree at `c = 1`. At `k = 1` the command form is `c` and the status form is
`2c - 1`.

## Level adjustment

`getCommandLevelAdjust(base, g, low, high, actor, hand, target)`
(`root/proto75`) returns `base` when `g` is nil. Otherwise it uses:

| Symbol | Source |
| --- | --- |
| `C` | `getCommandLevel()`, `gameCommandBasic` column 39 |
| `L` | `actor:getStateMainSkillLevel()` |
| `D`, `U` | the two results of `getCommandLevelAdjustLevelMax()` |
| `low`, `high` | `getCommandParamNAdjustForLowLevelUse` and `...ForHighLevelUse` |

1. `E` starts at `L`.
2. If `L < C` and `D` is not -1, `E = C - min(D, C - L)`.
3. If `L > C` and `U` is not -1, `E = C + min(U, L - C)`.
4. `R = getGrowData(E, g) * (base / getGrowData(C, g))`.
5. If `E < C`, return `base - (base - R) * low`.
6. If `E > C`, return `base + (R - base) * high`.
7. Otherwise return `base`.

`getGrowData` is called on the actor. Its provider is not resolved. See
`xivl-decomp:docs/actor/grow-data-boundary.md`.

## Level limits

| Class under `command/game/` | `D`, `U` |
| --- | --- |
| `GameCommandBaseClass` | -1, 15 |
| `AncientMagic`, `CmnAttackMagic`, `CmnDrainMagic` | -1, 10 |
| `AttackCommand`, `ShotCommand`, `ThrowCommand`, `MonsterAttackCommand` | -1, -1 |

A limit of -1 removes the distance limit. It does not stop the adjustment.

## Low and high factors

The base class returns `low = 1` and `high = 0.7` for all four parameters. A
cell below gives only values that differ from the base.

| Class under `command/game/magic/` | Parameter 1 | Parameter 2 | Parameter 3 | Parameter 4 |
| --- | --- | --- | --- | --- |
| `AncientMagic` | low 0, high 0 | low 0, high 0 | low 0, high 0 | low 0, high 0 |
| `CmnAttackMagic` | high 0.25 | high 0 | high 0 | base |
| `CmnCureMagic` | high 0 | high 0 | high 0 | base |
| `CmnDrainMagic` | high 0 | high 0 | high 0 | base |
| `CmnBadStatusMagic` | high 0 | high 0 | high 0 | base |
| `CmnGoodStatusMagic` | high 0 | high 0 | high 0 | base |

No other class in the decoded corpus overrides a factor. With both factors 0,
`AncientMagic` returns the base at every level.

## Commands with a grow column

In `xivl-client-data:derived/command_battle_params.csv`, parameter 3 has a grow
selector on 21 of 1611 rows. The data page reports the other three parameters
blank on every row.

| Command IDs | Class | Grow column | Upward factor |
| --- | --- | ---: | --- |
| 23281, 23285 | `MonsterAttackWeaponSkill` | 23 | 0.7 |
| 23584 | `CmnBadStatusMagic` | 77 | 0 |
| 27582-27584, 27589-27591 | `CmnAbility` | 7 | 0.7 |
| 28602-28604 | `CmnBadStatusMagic` | 69 | 0 |
| 28606-28608 | `CmnBadStatusMagic` | 77 | 0 |
| 28622, 28623 | `CmnAttackMagic` | 7 | 0 |
| 28666-28669 | `CmnCureMagic` | 119 | 0 |

## HP cost uses the raw base

The `getCommandHPCost` overrides in
[Command cost and recast inputs](command-cost-and-recast.md#tp-and-hp-cost)
call `self:getCommandParam3()` with no other argument (`CmnAbility` is
`root/proto0`, pc 21-22). The guard above then returns column 53 times 1. The
HP cost of a listed command therefore does not change with level or class in
these scripts.

## Damage element and attribute

`getCommandDamageAttribute` returns `gameCommand` column 108 and
`getCommandDamageElem` returns column 110. Both ignore the actor and no class
overrides them. The value meanings are in the data page.

## Frequency

`getCommandFrequency(actor, hand)` (`root/proto71`) returns
`self:getFrequency()` when it is not nil, and otherwise reads the weapon. The
weapon path and column are in
[Weapon and armor stat accessors](weapon-and-armor-stat-accessors.md#where-frequency-is-consumed).
It starts from the first result of
`actor:judgeAttackWorkIndex(self, hand)`.

| `getFrequency` owner under `command/game/` | Result by command ID |
| --- | --- |
| `GameCommandBaseClass` | 1 |
| `AttackCommand` | 3 for 26678, nil otherwise |
| `ThrowCommand` | nil |
| `weaponskill/CmnAttackWeaponSkill` | 9 for 26640, 26642. 4 for 26817, 27532. 3 for 26998. 5 for 26811, 26812. 6 for 27717. Otherwise 1 |
| `weaponskill/AttackWeaponSkill` | 5 for 27155. 3 for 27195. 9 for 27112. 2 for 27118. 6 for 27276. Otherwise 1 |
| `weaponskill/DevideAttackWeaponSkill` | 1 |
| `weaponskill/MonsterAttackWeaponSkill` | 3 for 23490. 2 for 23486. 6 for 23614. Otherwise 1 |

Only nil selects the weapon path, so it applies to `ThrowCommand` and to
`AttackCommand` other than 26678.

## Script callers

A scan of the method lookups in all 2671 decoded scripts gives these results.

| Method | Script lookups |
| --- | --- |
| `getCommandParam1`, `2`, `4` | none |
| `getCommandParam3` | the three HP cost overrides |
| `getCommandCompatibility` | the by-hand method and `StatusBaseClass` |
| `getCommandFrequency` | none |
| `getCommandDamageAttribute`, `getCommandDamageElem` | none |

No script therefore runs the level or compatibility arithmetic of a command
parameter. A byte search of retail `ffxivgame.exe` for `getCommandFrequency`,
`getCommandDamage` and `getGrowData`, in ASCII and UTF-16, found none. The only
ASCII or UTF-16 match for `getCommand` lies inside the RTTI name
`TargetCommand`. A name built at run time would not be found by this search.

## Not established

- The curves behind `getGrowData`.
- The game meaning of parameters 1 to 4, and the unit of frequency.
- Whether a server applies any of this arithmetic, or rounds it.
- Any native caller that reaches these methods without a plain method name.

## Source identity

Inputs are from FINAL FANTASY XIV build `2012.09.19.0001`. Formulas, constants
and branch targets were read from the decoded Lua 5.1 bytecode. `root/protoN`
is zero-based and `pc` is the zero-based instruction index. Resources are
pinned by [retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
The sizes and hashes below are the decoded text entries of
[scripts.json](../manifests/scripts.json). The exe is
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
searched as raw bytes with a script.

| Script under `lua/scripts/` | Bytes | SHA-256 |
| --- | --- | --- |
| `command/game/gamecommandbaseclass.lua` | 55102 | `75f366ca597f77a8e4b506fa8d7b214171cfdbb8d913fa12aa685d72a0b3256b` |
| `command/game/attackcommand.lua` | 6812 | `3ea5f2f9749399019a21172925e82140a3eaab3ceaf950472aedc507bb86a7a6` |
| `command/game/basic/monsterattackcommand.lua` | 4158 | `5210ce17e911347c49ab9e32417be25ba64aa73d4a1cdb66bc881e3eb731460c` |
| `command/game/throwcommand.lua` | 804 | `4c13a377bd3342776cc39ac50f2aa03769a15badee8906d7df2af1c435672f6c` |
| `command/game/shotcommand.lua` | 702 | `b045d619889eb4a4ba7882abae1c29a2b7a259b3522795ff7e9efba8ac24ba95` |
| `command/game/magic/ancientmagic.lua` | 1686 | `e4c70004ce026a977b985bf16e394a5b5f0a60f1e3db21bac44d0edc00acba2c` |
| `command/game/magic/cmnattackmagic.lua` | 1216 | `50c661bd35dcd77316108eeef8d63f85cb27800ed27774649e9b5923e3adc30d` |
| `command/game/magic/cmncuremagic.lua` | 1253 | `f4bb71c9807b11521e9435e80b78f7951603e56328f4cdb1811cd61243ed1f47` |
| `command/game/magic/cmndrainmagic.lua` | 2210 | `b4388a656dd9e24efa9a85d60bdb453abcb1c02276f59ae987a78d8f2c1f3232` |
| `command/game/magic/cmnbadstatusmagic.lua` | 652 | `2106461769b339c9d0f2636fce4e8fee13383aec196f708a47aabd570e985332` |
| `command/game/magic/cmngoodstatusmagic.lua` | 656 | `dc73368b2937663a7456183cc2a244bd32b4f1c090ddd00429a1c900f7c2c1d5` |
| `command/game/ability/cmnability.lua` | 1045 | `f91a2994361aca4cbbc5e3923b3a50cace75a41efe4e7784d7759231bb8c08aa` |
| `command/game/weaponskill/cmnattackweaponskill.lua` | 1446 | `bf88487669c5f22ede007aa247f1ddeebbe87d5c7eda54e14f45187b8e155de9` |
| `command/game/weaponskill/attackweaponskill.lua` | 1177 | `76b7336f7030af8df3c20532d96bf46d4f76344c37582c5b5806439b1f044092` |
| `command/game/weaponskill/devideattackweaponskill.lua` | 612 | `ef47774b75f75d3e4703af337a599667b0d9912b17ad210cc110f6b113716755` |
| `command/game/weaponskill/monsterattackweaponskill.lua` | 59652 | `d5b8e884aad2ca2cfe5cfa96cf5e029d975a32bb0bc1742873ded2f3a78b668e` |
| `chara/charabaseclass_ffxivbattle.lua` | 11020 | `d1db23d11f911ea3205ca72868cc9fca22cefe0d3f88a6706cbb035d92130bda` |
| `status/statusbaseclass.lua` | 18790 | `132f18c5f22f9958ab5a8c665ba99f8ed1e9ae4e55674cdf46e42bac565abbfa` |
