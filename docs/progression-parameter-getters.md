# Progression parameter getters

This page records what the 1.23b client scripts compute for ability, constance
and gift cost points, the custom command slot length, main skill limiter rank and boost
points, TP maximum at equip, and the bonus point methods. Several of these
getters return constants.

[Bonus point assignment](bonus-point-assign-widget-contract.md) owns the assign
widget. [Action slot use gate](action-slot-use-gate.md) owns the slot search
and the displayed ability counts.
[Production gift command lists](production-gift-command-lists.md) owns the gift
lists. The native cost point bars are described in
`xivl-decomp:docs/script/native-action-equip-cost-bars.md`.

## Identity

| Script | Canonical Lua SHA-256 | Decoded chunk SHA-256 |
| --- | --- | --- |
| `chara/charabaseclass_cliprog` | `ea04844921f8820562afd172845cab7baf2df235725d20ad179bb713754c87fd` | `ce7f2b32b9c218a45cf16828983f2e1b59d81562e17ce60c0b849d2021b89f58` |
| `chara/charabaseclass_parameter` | `748c02dbf42329dd0b942642b5fe68b35f422db61c482954e3b00d0338f12893` | `cbf1856bed20810193e8b7d3868bb469e6bf6955de781fe8ce285bdd050e4ee8` |

Prototype numbers and PCs are zero-based in the decoded Lua 5.1 chunks. They
were read from the instruction words. The absence of callers comes from a scan
of constant operands in the decoded chunks listed by
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).

## Cost points and the constance list

Each method returns one field of `charaWork.parameterSave` with no test,
default or arithmetic. All are in `charabaseclass_cliprog`.

| Method | Prototype | Field |
| --- | --- | --- |
| `getConstanceCommand(i)` | `root/proto4` | `constanceCommandSlot_commandId[i]` |
| `getAbilityCostPointUsed()` | `root/proto7` | `abilityCostPoint_used` |
| `getAbilityCostPointMax()` | `root/proto8` | `abilityCostPoint_max` |
| `getConstanceCostPointUsed()` | `root/proto9` | `constanceCostPoint_used` |
| `getConstanceCostPointMax()` | `root/proto10` | `constanceCostPoint_max` |
| `getGiftCostPointUsed()` | `root/proto11` | `giftCostPoint_used` |
| `getGiftCostPointMax()` | `root/proto12` | `giftCostPoint_max` |

`chara/charabaseclass_parameter` declares the list as `integer16` times 10 and
each cost point field as `integer8`. `PlayerBaseClass._onInit` binds them to
work IDs 1002 and 1004 through 1009.

No decoded script calls these seven methods. Native code reads the bound fields
directly.

## Custom command slot length

`getCustomCommandSlotLength()` (`cliprog`, `root/proto15`, PCs 0-13) returns 0
when `hasGameParameter()` is false. That method returns
`charaWork.gameParameter`. Otherwise the result is
`#charaWork.command - charaWork.commandBorder`.

`command` is declared as 64 elements. `getCustomCommand(i)` (`root/proto14`)
reads element `commandBorder + i` of `command` and of `commandCategory`.

INFERRED. The length is 64 minus the `commandBorder` value held by the actor.

The script callers are three `DesktopWidget` methods,
`getPlayerEquippedCustomCommand`, `getCastTimeForCustomCommand` and
`getRecastTimeForCustomCommand` (`widget/desktopwidget_connector`,
`root/proto250`, `proto252` and `proto253`, decoded chunk SHA-256
`685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621`). Each
accepts a slot from 1 through the length. The development command debugger
(`commanddebugger/commanddebuggerdev`, `root/proto5`) also holds the method name
as a string constant inside string-building code.

`CharaBaseClass.searchCommandSlot` does not use this length. It walks slots 1
through 30 (`charabaseclass_parameter`, `root/proto42`).

## Limiter rank, boost points and TP at equip

All three are in `charabaseclass_parameter`. No decoded script calls them.

| Method | Prototype | Result |
| --- | --- | --- |
| `getStateMainSkillLimitterRank()` | `root/proto4` | the constants 1 and 1 |
| `getStateMainSkillBoostPoint()` | `root/proto5` | `parameterSave.state_boostPointForSkill[1]` and `[2]` |
| `getTPMaxAtEquip()` | `root/proto8` | 0 without a game parameter, otherwise `parameterSave.tpMaxAtEquip` |

The limiter rank getter reads no field.

`state_boostPointForSkill` is declared as `integer8` times 4 and belongs to the
`stateAtQuicklyForSelf` group. The getter does not read elements 3 and 4.

The decoded corpus names `tpMaxAtEquip` only inside its getter. The
`parameterSave` declaration does not contain it. `getMPMaxAtEquip`
(`root/proto7`) has the same shape for `mpMaxAtEquip`, which is also absent
from the declaration.

INFERRED. `getTPMaxAtEquip` reads a member that the work tables do not define.

## Bonus point methods

These `charabaseclass_parameter` methods are fixed stubs. None reads
`parameterSave`, `parameterTemp` or an argument.

| Method | Prototype | Result |
| --- | --- | --- |
| `getBonusPointStockForPhysical()` | `root/proto47` | 0 |
| `getBonusPointStockForElement()` | `root/proto48` | 0 |
| `getBonusPointAtPhysicalParameter(i)` | `root/proto49` | 0 |
| `isPassedBonusPointRetakeTime()` | `root/proto50` | `true` |
| `getRetakeBonusPointAtPhysicalParameter()` | `root/proto51` | thirteen zeros |
| `processInitParameterFromBonusPoint(i, value)` | `root/proto52` | 0 |
| `getParameterMaxFromBonusPoint()` | `root/proto53` | 0 |

The decoded chunks define each of these names once. No script subclass
overrides one.

`BonusPointReductionWidget` (`root/proto0`) assigns the first twelve results of
`getRetakeBonusPointAtPhysicalParameter` to its reduce-bonus work members for
STR, VIT, DEX, INT, MND, PIE, fire, ice, wind, earth, thunder and water, in that
order. It then sums the first six and the last six into two totals.

INFERRED. The bonus point values shown by the assign and reduction widgets do
not come from server work through these methods. With these bodies every stock
and current value they supply is zero.

## Not established

- The values a server sends for any field named here, and the rules that
  produce them.
- The meaning of the two boost point elements and of the unused two.
- What reading an undeclared work member returns at run time.
- What the native `BonusPointAssignWidget` and `BonusPointReductionWidget`
  classes read on their own. They were not examined.
- Whether native code replaces any of these methods at run time. A string
  search of `ffxivgame.exe` (zword `find_string`) for `BonusPoint`,
  `LimitterRank`, `AtEquip` and `CustomCommandSlotLength` found none of the
  method names on this page.
- Which `commandBorder` value a server sends.
