# General parameter index map

`charaWork.battleTemp.generalParameter` is declared by
`CharaBaseClass.initBattleSync` as an array of 35 `integer16` values. This page
lists the client consumer of every slot.

`slot` is the Lua index. The native element in a property name is `slot - 1`,
as in [general parameter 18 consumers](general-parameter-18-consumers.md).

## Identity

| Script | Canonical Lua SHA-256 |
|---|---|
| `chara/charabaseclass_battle` | `ca7d9bd52320e8aa62ecd853a0ce8d9e2e0ddc76fc504729b501b14b9bfcd959` |
| `chara/charabaseclass_ffxivbattle` | `d1db23d11f911ea3205ca72868cc9fca22cefe0d3f88a6706cbb035d92130bda` |
| `widget/statuswidget` | `29a01e8dadae3a9dd57a42d453f21338bcf33aec436fe509f6e565f263151385` |
| `widget/equipwidget` | `a6ec61e6c7348bc72be4638b832e4c630a93e9480d9c97cb0e5f4d4847a88fe2` |

Resource identities are in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json). English
names are from `xivl-client-data:csv/xtx_text_paramName.csv`, column 1, SHA-256
`aebca8a881055ecf060a03347300a3107294951b8d11f7b0c2eaf5ba4d60c0ba`.

## Map

`getPhysicalParameter(n)` reads slot `n + 3`. Titles are the row each widget
passes for the control's label.

| Slot | Native | Getter | Label control | Title row | English |
|---:|---:|---|---|---:|---|
| 1-3 | 0-2 | none | none | | |
| 4 | 3 | `getPhysicalParameter(1)` | `Label_STR` | 1 | Strength |
| 5 | 4 | `getPhysicalParameter(2)` | `Label_VIT` | 2 | Vitality |
| 6 | 5 | `getPhysicalParameter(3)` | `Label_DEX` | 3 | Dexterity |
| 7 | 6 | `getPhysicalParameter(4)` | `Label_INT` | 4 | Intelligence |
| 8 | 7 | `getPhysicalParameter(5)` | `Label_MND` | 5 | Mind |
| 9 | 8 | `getPhysicalParameter(6)` | `Label_PIE` | 6 | Piety |
| 10 | 9 | `getPhysicalParameter(7)` | `TextBlock_FIRE` | 7 | Fire |
| 11 | 10 | `getPhysicalParameter(8)` | `TextBlock_ICE` | 8 | Ice |
| 12 | 11 | `getPhysicalParameter(9)` | `TextBlock_WIND` | 9 | Wind |
| 13 | 12 | `getPhysicalParameter(10)` | `TextBlock_EARTH` | 10 | Earth |
| 14 | 13 | `getPhysicalParameter(11)` | `TextBlock_THUNDER` | 11 | Lightning |
| 15 | 14 | `getPhysicalParameter(12)` | `TextBlock_WATER` | 12 | Water |
| 16 | 15 | `getAttackRate` | `Label_MainPhysicsHit` | 15016 | Accuracy |
| 17 | 16 | `getEvasion` | `Label_Avoidance` | 15017 | Evasion |
| 18 | 17 | `getAttack` | `Label_MainPhysicsAttack` | 15018 | Attack Power |
| 19 | 18 | `getNormalDefence` | `Label_PhysicsDefense` | 15019 | Defense |
| 20-23 | 19-22 | none | none | | |
| 24 | 23 | `getAttackMagic` | `Label_AttackMagic` | 15024 | Attack Magic Potency |
| 25 | 24 | `getHealMagic` | `Label_HealMagic` | 15025 | Healing Magic Potency |
| 26 | 25 | `getReinforceMagic` | `Label_ReinforceMagic` | 15026 | Enhancement Magic Potency |
| 27 | 26 | `getWeekMagic` | `Label_WeakMagic` | 15027 | Enfeebling Magic Potency |
| 28 | 27 | `getMagicRate` | `Label_MagicHit` | 15028 | Magic Accuracy |
| 29 | 28 | `getMagicEvasion` | `Label_MagicEvasion` | 15029 | Magic Evasion |
| 30 | 29 | `getCraftProcessing` | `Label_PhysicalProcessing` | 400 | Craftsmanship |
| 31 | 30 | `getCraftMagicProcessing` | `Label_MagicProcessing` | 410 | Magic Craftsmanship |
| 32 | 31 | `getCraftProcessControl` | `Label_AlteredControl` | 420 | Control |
| 33 | 32 | `getHarvestPotency` | `Label_GatheringAbility` | 500 | Gathering |
| 34 | 33 | `getHarvestLimit` | `Label_GatheringResistance` | 510 | Output |
| 35 | 34 | `getHarvestRate` | `Label_GatheringInspiration` | 520 | Perception |

The `Thunder` control shows the sheet's Lightning row. `getWeekMagic` and
`getHarvestLimit` keep client spellings that differ from the English titles.

`StatusWidget` passes title rows with text category 214. `EquipWidget` uses
category 214 for rows 1-12 and category 3188 for the other rows. The English
column above joins each row number to `xtx_text_paramName`. Native resolution
of the two category numbers was not traced.

The slot 4-15 displays are filled by `updateGameParameter`, and the slot 16-35
displays by `updateBattleParameter`, in both widgets. The values are displayed
through `tostring` without a unit, scale or clamp.

`BonusPointAssignWidget` also reads `getPhysicalParameter` for current values,
see the
[bonus point assignment contract](bonus-point-assign-widget-contract.md).
The magic, craft and gathering rows are also covered by the
[Attributes widget trace](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/script/status-attributes-key-items.md)
and [status parameters](status-parameters-party-buffs.md).

## Synchronized slots

The `battleParameter` update group built by `initBattleSync`
(source lines 1373-1783) lists slots 4-19 and 24-35. It does not list slots
1-3 or 20-23.

`xivl-client-structs:manifests/gam_hash_names.json` resolves retail-observed
property IDs for native elements 3-18 and 23-34, which are the same slots. It has no
resolved name for elements 0-2 or 19-22.

## Unconsumed slots

The array declaration reserves slots 1-3 and 20-23, but no recovered script
reads them.

Rows 15004-15019 and 15024-15035 of `xtx_text_paramName` carry names that line
up with `15000 + slot` for consumed slots 4-19 and 24-35. Rows 15001-15003 are
HP, MP and TP, and rows 15020-15023 are the four physical critical parameters.

Inference: the same numbering would assign those seven names to slots 1-3 and
20-23. No script, update group or observed property confirms it.

## Not established

- The meaning of slots 1-3 and 20-23, or any native reader of them.
- How the server computes any slot.
- Units, caps or effects on combat, crafting or gathering.
- A dynamically built array key that a text search cannot see.
