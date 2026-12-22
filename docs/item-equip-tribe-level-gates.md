# Equip tribe codes and level gate

`ItemBaseClass.canEquipSimple` applies three gates: compatibility, tribe and
level. This page records all three and the `equipment.csv` tribe codes. It is
static script evidence for extraction `2012.09.19.0001`. It does not establish
server equip admission.

The compatibility value itself is described in
[Item compatibility eligibility](item-equipment-compatibility.md). Slot fit is
described in the [equip point coverage contract](equip-point-coverage-contract.md).

## Evidence identity

| Script below `lua/scripts/` | Bytes | SHA-256 | Decoded payload SHA-256 |
|---|---:|---|---|
| `item/itembaseclass_common.lua` | 87762 | `7620492917230C3E060ED84D3197BF164C234A3AB73E48A0939BC65107F6B7FA` | `55F24303105864B50B37BAB4E796F81AD65B889A08FF665E6130BE96E62BA4D6` |
| `chara/charabaseclass_cliprog.lua` | 8202 | `EA04844921F8820562AFD172845CAB7BAF2DF235725D20AD179BB713754C87FD` | `CE7F2B32B9C218A45CF16828983F2E1B59D81562E17CE60C0B849D2021B89F58` |
| `widget/desktopwidget_itemdetail.lua` | 280332 | `B1E5066FEF70D5B7002ABCD0FCB5440348F3DB46062A8D2F23704957D2CC6DAD` | `DEA088111249BDFE99C5DAE618A674C112859E1587F60BC1C57917F9B01CC180` |

The first hash is the canonical member in
[`manifests/scripts.json`](../manifests/scripts.json). The second is the
original Lua 5.1 chunk in
[`manifests/retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).
Prototype `0.N` means child `N` of the root chunk. Branch directions below are
read from the chunk's instructions.

## Gate order

`canEquipSimple(actor)` returns at the first failing gate
(`item/itembaseclass_common.lua:4626-4667`, prototype `0.198`).

1. `getItemCompatibility(actor)` equal to `0` returns false.
2. `isConformTribe(actor)` not true returns false.
3. When `getItemLevelType()` is `1`, the result is false if
   `actor:getSkillLevel(actor:getStateMainSkill())` is less than
   `getItemLevel()`. Equal level passes.
4. Otherwise the result is true.

The method reads no materia, soul crystal, quest unlock, bind state or
durability value.

`getItemLevelType` returns item-data field `46` for equipment and `0` for
anything else (1054-1070, prototype `0.63`). `getItemLevel` returns field `47`
(1043-1051). Any level type other than `1` has no level gate here.

`getSkillLevel` returns `0` for skill `0`, for a skill with no stored level and
for a skill that `isJob` accepts
(`chara/charabaseclass_cliprog.lua:108-136`). The gate uses the state main
skill, while gate 1 uses `getMainClassOrJob`.

## Tribe codes

`getEquipmentEquipTribe` reads equipment sheet column `70`
(2270-2282, prototype `0.110`). `isConformTribe` compares that code with
`actor:getTribe()` (2553-2640, prototype `0.114`).

Tribe labels come from `xivl-client-data:docs/tribe-row-domains.md`. Reading
`getTribe` values as those row IDs is an inference. The sex and race groupings
of codes `16` to `28` agree with it.

| Code | Admitted tribes | Group | `equipment.csv` rows |
|---:|---|---|---:|
| `0` | none | nobody | 393 |
| `1` to `3` | the code itself | one tribe | 20 each |
| `4` to `15` | the code itself | one tribe | 2 each |
| `16` | `1, 3` | Hyur male | 0 |
| `17` | `2` | Hyur female | 0 |
| `18` | `4, 6` | Elezen male | 18 |
| `19` | `5, 7` | Elezen female | 18 |
| `20` | `8, 10` | Lalafell male | 18 |
| `21` | `9, 11` | Lalafell female | 18 |
| `22` | `14, 15` | Roegadyn male | 18 |
| `23` | `12, 13` | Miqo'te female | 18 |
| `24` | `1, 2, 3` | Hyur | 0 |
| `25` | `4, 5, 6, 7` | Elezen | 0 |
| `26` | `8, 9, 10, 11` | Lalafell | 0 |
| `27` | `1, 3, 4, 6, 8, 10, 14, 15` | male | 18 |
| `28` | `2, 5, 7, 9, 11, 12, 13` | female | 18 |
| any other | all | no restriction | 4254 at `29` |

Code `29` has no branch of its own. It passes because the last test matches
only `28`. Negative and undefined codes pass the same way.

## Sheet observations

The counts use `csv/equipment.csv` (SHA-256
`ACB958EF75422726F84DE5A087B5F335EBE148AA5C3C754E7F8B8E26F6084B9B`) joined by
row ID to `csv/itemData.csv` (SHA-256
`F17193D832B375761CD01A37B25FF7D2C2947967DDC5BA4C2B16C0507D422912`). Both are
pinned by `xivl-client-data:manifests/tables.json`. Column numbers exclude the
row ID.

- All 393 rows with code `0` have equip point `0` and lie outside the script's
  equipment ID range `3900000` to `9999999`.
- The 228 rows with a code from `1` to `28` are all in the armor ID range and
  all have level type `0`.
- Of the rows with a nonzero code, 1612 have level type `1`. The other 2870
  have level type `0`.

## Consumers

| Consumer | Behavior |
|---|---|
| `DesktopWidget` item list filler (`widget/desktopwidget_itemdetail.lua:2155-2175`) | Writes list property `canEquip` as `1` or `0` from `canEquipSimple` for the local player. |
| `DesktopWidget.canEquipSimple` (2495-2521) | Calls the item method, or reads the `canEquip` property. |
| `MateriaDialogWidget.initDialogMaterialize` and `initDialogMateriaRemove` (`widget/ask/materiadialogwidget.lua:240-519`) | Show `IconControl_NotEquiped` when equipment fails `canEquipSimple`. |
| `NormalItemBaseClass.getDegradeRate` (`item/normal/normalitembaseclass_common.lua:733-805`) | Returns `0` when `canEquipSimple` fails. |

No decoded Lua equip request was found to call `canEquipSimple`, and no Lua
caller of the `DesktopWidget` wrapper was found. A native or UI-resource reader
is not excluded.

## The badge check differs

`DesktopWidget.cantEquipPlayer` is a second, presentation check with different
rules (`widget/desktopwidget_itemdetail.lua:3878-4035`, prototype `0.26`).
`EquipWidget`, `ItemListWidget`, `ItemEditWidget`, `ItemStorageDialogWidget`,
`BazaarEditWidget`, `CraftProgressWidget` and `DesktopWidget` item detail call
it.

- A failed tribe test returns true at once.
- The level test also requires level type `1` and uses the item's main skill.
  It takes the current main skill level when that skill is the current one, for
  non-weapons also when the item's main skill is `0`, and for weapons also when
  it is `10`.
- For weapons with item kind `6004, 6006, 6008, 6010, 6012, 6014, 6016, 6018,
  6104, 6106` or `6108`, a different current main skill returns true.
- For ammunition and fishing bait with a nonzero main skill, a different
  current main skill returns true.
- A level failure is cleared when the tested level and `getSkillLevelCap` are
  both `0`.
- For non-weapons the result also includes zero compatibility. For weapons it
  does not, except that main skill `10` first copies the compatibility flag
  into the level flag.

## Not established

- Which of these gates the server applies, and the text or result it returns
  on refusal.
- Whether `getTribe` uses `tribe.csv` row IDs, beyond the consistency noted
  above.
- What `getStateMainSkill` holds while a job is active.
- The result for an item with no `equipment.csv` row.
- Why codes `16`, `17`, `24`, `25` and `26` have branches but no rows.
