# Weapon and armor stat accessors

This page records which spreadsheet columns the retail item script reads for
weapon, shield and armor values, and what it does to them before returning.
It covers client display and prediction code. It does not establish server
auto-attack or damage arithmetic.

## Evidence identity

The scripts belong to extraction `2012.09.19.0001`. Their hashes are in
`manifests/scripts.json`.

| Script under `lua/scripts/` | SHA-256 |
|---|---|
| `item/itembaseclass_common.lua` | `7620492917230C3E060ED84D3197BF164C234A3AB73E48A0939BC65107F6B7FA` |
| `item/normal/shielditem.lua` | `74D4E6D5AA3041F60D63EF3E84D9A6F39CF547E287748D696BA0C1CDA8FFD331` |
| `item/normal/toolitem.lua` | `EA0F5C2AC8585AAF9854C193D34500A9084FFB545041E6372A6E78342637AADB` |
| `command/game/gamecommandbaseclass.lua` | `75F366CA597F77A8E4B506FA8D7B214171CFDBB8D913FA12AA685D72A0B3256B` |
| `widget/desktopwidget_itemdetail.lua` | `B1E5066FEF70D5B7002ABCD0FCB5440348F3DB46062A8D2F23704957D2CC6DAD` |
| `widget/retaineritemlistwidget.lua` | `5508E25C6C854AC3CE394EF06E0B063AAF5769ED14E06D6A70E1F1F5A90B94AD` |
| `command/game/attackcommand.lua` | `3EA5F2F9749399019A21172925E82140A3EAAB3CEAF950472AEDC507BB86A7A6` |
| `command/game/throwcommand.lua` | `4C13A377BD3342776CC39AC50F2AA03769A15BADEE8906D7DF2AF1C435672F6C` |

Claims below come from reading these decompiled scripts, unless a tool is
named. Method names are the symbol locators. Values stored in the columns are
in `xivl-client-data:docs/weapon-and-armor-stat-columns.md`.

## Weapon accessors

The accessors read the `weapon` sheet at the item's catalog ID. The script
global is `weaponSheet`, and `getWeaponData(column)` is the general form.

| Method | Column | Processing |
|---|---:|---|
| `getWeaponAttack` | 92 | none |
| `getWeaponMagicAttack` | 93 | none |
| `getWeaponCraftProcessing` | 94 | `getItemHQValue`, 1.03 |
| `getWeaponCraftMagicProcessing` | 95 | `getItemHQValue`, 1.03 |
| `getWeaponHarvestPotency` | 96 | `getItemHQValue`, 1.03 |
| `getWeaponHarvestLimit` | 97 | `getItemHQValue`, 1.03 |
| `getWeaponFrequency` | 98 | none |
| `getWeaponRate` | 99 | none |
| `getWeaponMagicRate` | 100 | none |
| `getWeaponCraftProcessControl` | 101 | `getItemHQValue`, 1.03 |
| `getWeaponHarvestRate` | 102 | `getItemHQValue`, 1.03 |
| `getWeaponCritical` | 103 | none |
| `getWeaponMagicCritical` | 104 | none |
| `getWeaponParry` | 105 | `_math.ceil` |
| `getWeaponDamageAttribute` | 106 to 111 | three ID and ratio pairs |
| `getWeaponDamagePower` | 135 | `getItemHQValue`, 1.05. Returns 0 for a non-weapon |
| `getWeaponInterval` | 136 | adds 0.05. Returns 0 for a non-weapon |
| `getAmmoVirtualDamagePower` | 141 | none. Returns 0 for a non-weapon |

The `getItemHQValue` arithmetic is described in
`equipment-parameter-formulas.md`.

`getWeaponDamageAttribute` returns an ID list from columns 106, 108 and 110 and
a ratio list from columns 107, 109 and 111.
`getWeaponDamageAttributeNoArray` returns the three IDs followed by each ratio
as `floor(ratio * 100 + 0.5)`.

The item detail widget shows the interval as `floor(value * 10) / 10` of the
`getWeaponInterval` result. Together with the added 0.05, the displayed number
is the stored value rounded to one decimal. Its frequency and interval helpers
return -1 for a shield or a non-battle weapon. Its main bonus rows also omit
the interval for a throwing, arrow or bullet weapon.

No accessor in this table applies level adjustment or class compatibility.

## Constant and class-derived accessors

These methods read no weapon column.

| Method | Result |
|---|---|
| `getWeaponPowerGaugeLength` | 1 |
| `getWeaponActionGaugeTime`, base class | 15 |
| `getWeaponActionGaugeTime`, `ShieldItem` | 5 |
| `getWeaponActionGaugeTime`, `ToolItem` | 5 when the equip point is 39, otherwise -1 |
| `getWeaponPendulum` | true for nail, sword, bow, lance, shield, mystic and conjurer weapons, otherwise false |

A text search of the decompiled corpus found no script call to these three
method names. The names do not establish a unit or a gameplay effect.

## Where frequency is consumed

`GameCommandBaseClass.getCommandFrequency(actor, argument)` first calls the
command's `getFrequency`. A non-nil result is returned unchanged, and the base
`getFrequency` returns 1. When a subclass returns nil, the method resolves an
attack index through `judgeAttackWorkIndex`, then the equip point and equipped
item. It returns 1 when there is no item or the item is a shield, and
`getWeaponFrequency()` otherwise.

Two script overrides return nil. `AttackCommand.getFrequency`
(`command/game/attackcommand.lua`) returns 3 for command 26678 and nil for any
other command ID. `ThrowCommand.getFrequency`
(`command/game/throwcommand.lua`) always returns nil. The overrides in the
weapon skill classes return numbers, so they never reach the weapon column. A
text search found no script caller of `getCommandFrequency`.

## Shield accessors

Each returns 0 for an item that is not a shield weapon. These read `itemData`,
not the `weapon` sheet.

| Method | `itemData` column | Processing |
|---|---:|---|
| `getShieldDefence` | 50 | `getItemHQValue`, 1.03 |
| `getShieldRate` | 53 | `getItemHQValue`, 1.03 |
| `getShieldGuardTime` | 56 | none |

Columns 50, 53 and 56 are also the base values of item parameters 1, 2 and 3.
The shield accessors read them directly and skip the level and compatibility
arithmetic of `getItemParam1` to `getItemParam3`.

`isManualGuardShieldWeapon` returns true for a shield whose
`getShieldGuardTime` result is not -1. A text search found no script caller.

## Armor defence, damage cut and additional effect

`getArmorDefence` reads `armor` column 116 and applies `getItemHQValue` with
1.05.

`getArmorDamageCut(type)` calls `processGetArmorDamageCut`. For an armor or
accessory item, that reads four ID and value pairs from `armor` columns 121/122,
123/124, 125/126 and 127/128 and skips a pair whose ID is -1. The result is the
value of the first pair whose ID equals `type`, or 0. There is no
`getItemHQValue`, level or compatibility step. The item detail widget queries
types 1 through 13 and keeps the first three nonzero results.
`widget/retaineritemlistwidget.lua` queries the same range and keeps up to
four.

`getAdditionalEffect` returns `equipment` column 137 for equipment and 0
otherwise. A text search found no script caller.

## Compatibility

| Method | Result |
|---|---|
| `getItemCompatibilityBySkill(skill)` | `compatibility[key][8 + skill - 1] / 100`, where `key` is `itemData` column 48 |
| `getItemCompatibility(actor)` | the same for `actor:getMainClassOrJob()` |
| `getItemCompatibilityWithAdjust(A, actor)` | 1 when `A` is 0, otherwise `C - (1 - C) * A` with `C = getItemCompatibility(actor)` |

The only script callers of `getItemCompatibilityWithAdjust` are
`getItemParam1` to `getItemParam4`. The result is not clamped.

`getItemCompatibilityBySkill` does not scale a stat at either of its script
call sites. `CharaBaseClass.isExistRemoveItemFromEquip`
(`chara/charabaseclass_battle.lua`) tests it for 0. The item detail widget uses
it to choose a display color index for a shield.

Zero and nonzero compatibility as an equip gate is covered by
`item-equipment-compatibility.md`. Its use in degradation rate is covered by
`equipment-degrade-rate-contract.md`.

## Level adjustment

Within the item script, level adjustment reaches only `getItemParam1` to
`getItemParam4`, through `getItemLevelAdjust`. The weapon, shield and armor
accessors above return the same number at any skill level. A text search found
no script caller of `getItemParam1` to `getItemParam4` outside their
definitions. The grow selector columns they read are blank in the extracted
`itemData` sheet.

## Native lookup

`ghidra find string` on `ffxivgame.exe` (SHA-256
`9341F2B4567440B310A4D494F5CC5599CA334BA51C8042247317FF466492F2E9`) returns no
string containing `getWeapon`, `getItemParam` or `getAdditionalEffect`. The
same search finds `_getData` at VA `0x00FD85EC`. This is consistent with the
executable not calling these script methods by name. It does not exclude native
reads of the same sheet columns.

## Not established

- Any server formula that turns these values into auto-attack delay, attack
  count or damage.
- The unit of frequency, interval, action gauge time or power gauge length.
- What `_getData` returns for a column the sheet does not declare.
- The meaning of the additional effect numbers.
- Whether native code reads these columns through another route.
