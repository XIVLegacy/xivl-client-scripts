# Item quality, spiritbond and materia in item totals

An item's parameters are not produced by one client method. Each family has its
own inputs. This page records which stored values enter which family, what the
`Polish` widgets show, and which materia and spiritbond named getters are
unused. It is static script evidence for extraction `2012.09.19.0001`. It does
not establish any server formula.

Base values and level adjustment are in
[Equipment parameter formulas](equipment-parameter-formulas.md). Materia sheet
getters and display routes are in
[Materia display in item windows](item-materia-display.md) and
[Materia melding client contract](materia-meld-client-contract.md). Sell price
is in [Item sell price](item-sell-price-contract.md). The stored
member layout is in `xivl-decomp:docs/script/item-modifier-work.md`.

## Evidence identity

Canonical Lua hashes match `manifests/scripts.json`. Line numbers below refer
to these files under `lua/scripts/`.

| Script | Canonical Lua SHA-256 |
|---|---|
| `item/itembaseclass_common.lua` | `7620492917230C3E060ED84D3197BF164C234A3AB73E48A0939BC65107F6B7FA` |
| `item/normal/normalitembaseclass_common.lua` | `35A05383355D7205F58AD999710E5EAF92331C899C683873B823AEAD755645F0` |
| `widget/desktopwidget_itemdetail.lua` | `B1E5066FEF70D5B7002ABCD0FCB5440348F3DB46062A8D2F23704957D2CC6DAD` |
| `widget/ask/shopsellwidget.lua` | `DE0B1BD6BF32ADAFD2F6FE8ED71C64E7753DCFFE3BF709E3661FD069C4EB5766` |
| `widget/retaineritemlistwidget.lua` | `5508E25C6C854AC3CE394EF06E0B063AAF5769ED14E06D6A70E1F1F5A90B94AD` |

Bytecode claims were read from the installed item chunks with
`tools/retail_script.py:decode_lpb` and
`tools/build_quest_contracts.py:ChunkReader,instruction`. Prototype `0.N` is
child `N` of the root chunk. Offsets are the start of that prototype's code in
the decoded chunk.

| File under `client/script/` | Decoded payload SHA-256 |
|---|---|
| `1q5x/1q5x89r57y9rr_7vxxvw.le.lpb` | `55F24303105864B50B37BAB4E796F81AD65B889A08FF665E6130BE96E62BA4D6` |
| `1q5x/wvsx9y/wvsx9y1q5x89r57y9rr_7vxxvw.le.lpb` | `F58830F3844E1FB588D8434A75C873C87AC550A94E41EC1A444B24BA08A4CB97` |

## Which stored value enters which total

`normalItemWork` members and the name index are separate inputs.

| Input | Where it enters | Where it was not found |
|---|---|---|
| Name index, `getNameIndex()` | `getItemHQValue` when 2 or more. Sell price multiplier for 2, 3 and 4 | The bonus list |
| `mainQuality` above 1 (stored 0 reads as 1) | Sheet pair 77 and 78 in the equipment bonus list. Consumable values and effect time, below | Weapon, shield and armor stat getters |
| `subQuality[1..3]` | Quality icons only, below | Any parameter value |
| `materiaType`, `materiaGrade` | Materia parameter rows. Sell price of equipment adds 0.1 per occupied entry | The degrade factor's products |
| `fitness` | Spiritbond bar, maximum badge, sort key and [materia conversion](materia-conversion-objective-contract.md) checks | Any parameter value |
| `life` | Degrade factor | The bonus list |
| `polish`, `materiaId`, `materiaLife` | No consumer | All totals |

The name index is the byte at wire record `+0x28`
(`xivl-client-structs:docs/scheduler-item-native-contract.md`, "Item record
builders"). `mainQuality` is a member of the modifier block. The scripts gate
different arithmetic on each.

The degrade factor scales only the primary weapon and armor values, as recorded
in
[Equipment degrade rate contract](equipment-degrade-rate-contract.md). It does
not scale the bonus and materia rows.

## Materia added to the item's own bonuses

`DesktopWidget.getItemBonus5` (`desktopwidget_itemdetail.lua:4898-5037`) adds
the materia parameter rows to the item's own list from
`processGetEquipmentParameterBonus()`. The row sources and gates are in
[Materia display in item windows](item-materia-display.md#detail-parameter-rows).
The arithmetic is plain addition:

- Each own row, in order, takes the sum of all materia rows with the same
  parameter ID. Those materia rows are then consumed, so a second own row with
  the same ID receives nothing.
- The remaining materia rows follow, with equal parameter IDs summed.

The grade indexes the value column directly. This path applies no level
adjustment, compatibility factor, quality factor, rounding or cap to a materia
value. It does not read `fitness`.

## Which of the five materia entries count

`materiaType` and `materiaGrade` each have five entries. No method read here
limits counting to fewer.

| Method | Entries counted |
|---|---|
| `getMateriaAttachedCount` (146-161, prototype `0.11`, offset `0x84D`) | All of 1 to 5 that are not 0 |
| `isMateriaAttached` (121-140) | Any of 1 to 5 not 0 |
| `getNormalItemMateriaFreeIndex` (99-118) | First entry equal to 0, or 0 when none |
| `getSellPrice`, equipment only | All of 1 to 5 that are not 0 |
| `getItemBonus5` | All five positions, gated by the sheet values |

For a class without the normal item override, `getMateriaAttachedCount` returns
0 (`itembaseclass_common.lua` prototype `0.181`). The meld widgets add their
own gates for melding past the first entry
([Materia fit, Install gates and fee](materia-meld-fit-and-fee.md)).

## getMateriaTypeAndGrade and getMateriaEfficiency

`getMateriaTypeAndGrade(index)` (485-516, prototype `0.16`, offset `0x12B8`)
returns three values: type, grade and `floor(grade / 4)`.

| Call | Type | Grade |
|---|---|---|
| `index` nil, a materia item | `getMateriaType()`, item data column 140 | `normalItemWork.param1` |
| `index` given, equipment | `materiaType[index]` | `materiaGrade[index]` |

`getMateriaEfficiency(index)` (693-730, prototype `0.21`, offset `0x1844`)
keeps the first two of those and returns four `materiaSheet` cells: columns
`4`, `5+grade`, `21` and `22+grade`. The bytecode call takes two results, so
the unfloored grade selects the value columns. These are the cells that
`DesktopWidget.getMateriaProperty` reads. No script in the corpus calls
`getMateriaEfficiency` by name.

## Spiritbond is fitness

Observation:

- When `canChangeFitness` holds, `setItemBonusOther` shows `Grid_ItemPolish` with
  text row `3563`
  (`desktopwidget_itemdetail.lua:7325-7342`). Row `3563` of `xtx__text_ui.csv`
  reads `Spiritbond`. The CSV SHA-256 is
  `23762A422118D99C4144A48B3495C52511B1B1B865E4FC50FDC61A973E3C6ECE`, which
  matches `xivl-client-data:manifests/tables.json`.
- For a normal item the value of `ProgressBar_ItemPolish` is
  `floor(fitness / 10000 * 100)`, raised to 1 when that is 0 and `fitness` is
  above 0 (7345-7366).
- `setVisibilityBadgeIcons` shows `IconControl_PolishMAX` only when fitness is
  10000, materialize permission is true and one further item condition holds
  (`desktopwidget_itemdetail.lua:7610-7650`).
- The item list sort key uses `10000 - fitness`
  (`desktopwidget_itemdetail.lua:3093-3114`).

The list row property named `polish` that shop sell and quest delivery widgets
read is a Boolean computed as `getNormalItemFitness() == 10000` for equipment
(`shopsellwidget.lua:2745-2762`). It is not the work member of the same name.

Inference: `normalItemWork.fitness` is the stored spiritbond, 0 to 10000 in
steps of 0.01 percent. The member named `polish`, an `integer32` at block
offset 18, is not what these widgets read. `getNormalItemPolish` (29-36) only
returns it, and no script calls that getter.

## Attached materia, materia life and embezzlement

Three `ItemBase` getters return constants and read nothing from the item.

| Getter | Lines | Prototype, offset | Returns |
|---|---|---|---:|
| `getEquipmentAttachedMateria` | 2643-2649 | `0.115`, `0x670A` | 2000002 |
| `getEquipmentAttachedMateriaLife` | 2652-2658 | `0.116`, `0x6747` | 100 |
| `getEquipmentEmbezzlement` | 2661-2667 | `0.117`, `0x6784` | 5000 |

Of the 2671 installed `.lpb` chunks, only the defining chunk contains these
names, so no script calls or redefines them. `normalItemWork` declares `materiaId` and `materiaLife`
(`integer32`, block offsets 6 and 10), but no script has a getter or other read
for either. None of these values enters a total above.

`getEquipmentEquipParameter(id)` is also inert.
`processGetEquipmentEquipParameter` (2023-2029, prototype `0.103`, offset
`0x558B`) returns two empty tables, so the getter returns 0 for every `id`. Its
one caller, `retaineritemlistwidget.lua:4380-4400`, loops over `id` 1 to 12.

## Sub quality

`getSubQuality` supplies three values. When the first stored entry is 0 it
returns `(1, 1, 1)`
([Quality and HQ behavior](equipment-parameter-formulas.md#quality-and-hq-behavior)).
In the retainer list
(`retaineritemlistwidget.lua:9603-9648`), value `i` controls three icons on
`Label_ItemBonus1_<i>`, and `IconControl_QualityIcon_<k>` is visible when the
value is greater than `k`. A value of 1 shows none and 4 shows three. The item
detail writer copies the values to list properties `q1` to `q3`
(`desktopwidget_itemdetail.lua:1706-1730`). No item parameter getter reads
them.

## Consumable quality

Consumable values use sheet column 78 as a percentage.
`m = 1 + column78 / 100` applies when `getMainQuality()` is greater than 1.

`getItemConsumptionBonus` (`itembaseclass_common.lua:1795-1919`) returns three
arrays: IDs from equipment sheet columns `79,81,83`, values from `80,82,84` and
a second value from `86,88,90`. An ID of -1 skips its group. With the quality
gate, each positive value in either value array becomes `ceil(v * m - 0.0001)` and each negative value
`floor(v * m + 0.0001)`. The pair at columns 75 and 76 is appended afterwards,
unscaled, with a second value of 0.

`getItemEffectTime` (1922-1958) reads item data column 59. A positive value is
`ceil(v * m - 0.0001)` under the same gate and `v` otherwise. A value that is not
positive gives 0.

## getItemHQValue arity

`getItemHQValue(base, multiplier)` (prototype `0.176`, offset `0x938C`) returns
`max(base + 1, ceil(base * multiplier))` when the name index is 2 or more, and
`base` otherwise. In the bytecode the `ceil` call keeps all its results (open
arity) and passes them to `max`. This is the source of the third register in the
decompiled text, which
[Equipment parameter formulas](equipment-parameter-formulas.md#quality-and-hq-behavior)
leaves open. No separate operand is loaded. With a `ceil` that returns one
value, `max` receives two arguments.

## Native boundary

A string search of `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`) with
`ghidra strings list` found no string containing `materiaType`, `materiaLife`,
`materiaId`, `fitness`, `mainQuality`, `normalItemWork`, `getEquipment` or
`Embezzl`. Matches for `polish` are widget control names. The inference is that
native code does not look these members or getters up by name. A native read of
the modifier block by byte offset was not searched for.

## Not established

- How the server computes character parameters from equipped items. No script
  read here sums item bonuses across equipment slots.
- What the server does with `polish`, `materiaId` and `materiaLife`, or what
  they were meant to hold.
- The meaning of the constants 2000002, 100 and 5000.
- A materia life, decay or loss rule.
- How the server applies materia, sub quality or quality to live statistics.
- How spiritbond is gained.
- The names of the name index and sub quality grades.
