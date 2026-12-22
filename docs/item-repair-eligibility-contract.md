# Item repair eligibility

This page records the client's repairability predicates and the local gates on
each repair entry point. Server admission and settlement are not established by
any of them.

## Evidence identity

The scripts belong to extraction `2012.09.19.0001`. Canonical Lua hashes are in
`manifests/scripts.json`.

| Script | Canonical Lua SHA-256 |
|---|---|
| `lua/scripts/item/itembaseclass_common.lua` | `7620492917230C3E060ED84D3197BF164C234A3AB73E48A0939BC65107F6B7FA` |
| `lua/scripts/widget/itemlistwidget.lua` | `7006A5B52342D3F9A1439007B05667FE377A75A72FC8680988675B8E59D6AD01` |
| `lua/scripts/widget/repairequipmentwidget.lua` | `EB2DC988CDCD31D69C1E4FED6E23B00CB287C9BBB64574872D138766408594B7` |

The column getters and the `isRepairable` rule are also recorded as
`REPAIR-C-0006` in `xivl-client-structs:manifests/repair_contract.json`.

## Column getters

`itembaseclass_common.lua:1170-1327`:

| Getter | itemData column | Items that read it | Otherwise |
|---|---:|---|---|
| `getItemRepairSkill` | 64 | Equipment | 0 |
| `getItemRepairItem` | 65 | Equipment and enchant materia | 0 |
| `getItemRepairItemNum` | 66 | Equipment and enchant materia | 0 |
| `getItemRepairLevel` | 67 | Equipment | 0 |
| `getItemRepairLicence` | 68 | Equipment | 0 |
| `getItemRepairCrystal` | none | All | Constant 0 |
| `getItemLifeMax` | 33 | All | no fallback |

No script in the corpus calls `getItemRepairLicence` or
`getItemRepairCrystal`. Data values are described in
`xivl-client-data:docs/item-price-and-repair-columns.md`.

## isRepairable

`isRepairable` (`:3994-4054`) returns true only when all of these hold:

1. The item is equipment or furniture. `isFurniture` returns false for every
   item (`:104-110`), so only equipment passes.
2. `_isStackable()` is false.
3. Maximum life is greater than 0.
4. Repair skill is not 0.
5. Repair item is not 0.
6. Repair item count is 1 through 8.

Repair level, licence, current condition and the actor are not read.

## canRepair

`canRepair(limit)` (`:3958-3991`) returns a flag and a message row. The tests
run in this order:

| Order | Refused when | Message row | English sheet meaning |
|---:|---|---:|---|
| 1 | `isRepairable()` is false | 40213 | The item cannot be repaired |
| 2 | `getItemLifePercent()` is 100 or more | 40214 | The item does not need repair |
| 3 | `limit` is not nil and the percent is `limit` or more | 40217 | Simple repair cannot improve it further |
| 4 | otherwise accepted | 0 | |

The meanings paraphrase `xivl-client-data:csv/worldMaster.csv` rows 40213,
40214 and 40217.

No script in the corpus calls `canRepair`, and none defines
`getItemLifePercent`. A string search of `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, zword
`find_string`) finds no `getItemLifePercent`. The inference is that the helper
is shared code with no working client path. Its ordering and message rows are
client evidence, but the source of `limit` is not.

## Gates by entry point

### Self repair from the bag

The bag sub-menu computes the Repair button state for an item in package 1
(`itemlistwidget.lua:5470-5515`). The button is hidden when the item is not
repairable. Otherwise it is shown, and enabled only when all of these hold:

- `isRepairable()` is true.
- Current life differs from maximum life.
- The item is not equipped.
- The item's repair skill equals the player's `getStateMainSkill()`.

The repair level is not compared here.

`operateRepair` (`itemlistwidget.lua:4753-4871`) then requires
`isRepairable()` and counts the repair item in package 1. A count below
`getItemRepairItemNum()` raises alert 40241, which reports missing repair
materials, and stops. Otherwise it calls
`executeRepairMyPlayerItem(package, slot)`. Neither `operateRepair` nor that
connector method tests skill, level or condition.

### RepairEquipmentWidget

`displaySlotItemHelp` and `displayRepairIcon` treat an item as beyond the player
when the repair skill differs from `getStateMainSkill()` or the repair level is
above `getStateMainSkillLevel()` (`repairequipmentwidget.lua:2248-2414` and
`:2516-2609`). These comparisons affect text and icons. They do not block the
command.

Equipment slots 5, 6, 7, 10 and 12 are excluded from the icon warning, and
selecting one raises alert 40272, which reports a slot that cannot be repaired,
without issuing the command. See `xivl-client-structs:docs/direct-gear-repair-fulfillment.md`,
Admission and local result.

### Requests to another player or an NPC

| Path | Where the gates are recorded |
|---|---|
| Equipment repair request | [Repair request client contract](repair-request-client-contract.md) |
| Craft repair window | [CraftRepairWidget local interaction](craft-repair-widget-contract.md) |
| NPC repair | `xivl-client-structs:docs/repair-contract.md` |

## Not established

- The level, skill and condition rules the server enforces on any repair path.
- A level requirement for self repair.
- The meaning of repair licence.
- The `limit` value passed for simple repair, and which repair path passes it.
- Material consumption, restored condition and failure behavior.
