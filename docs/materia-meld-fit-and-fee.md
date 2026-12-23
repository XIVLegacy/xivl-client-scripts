# Materia fit, Install gates and fee

The client decides locally whether a materia suits a piece of equipment, which
requirement to report and what cost to show. This page is static script
evidence for extraction `2012.09.19.0001`. These are client checks, not server
admission.

Request commands and widget routes are described in the
[materia meld client contract](materia-meld-client-contract.md). The sheet
column names are recorded in
`xivl-client-data:docs/materia-fit-columns.md`.

## Evidence identity

| Script below `lua/scripts/` | SHA-256 | Decoded payload SHA-256 |
|---|---|---|
| `item/itembaseclass_common.lua` | `7620492917230C3E060ED84D3197BF164C234A3AB73E48A0939BC65107F6B7FA` | `55F24303105864B50B37BAB4E796F81AD65B889A08FF665E6130BE96E62BA4D6` |
| `item/normal/normalitembaseclass_common.lua` | `35A05383355D7205F58AD999710E5EAF92331C899C683873B823AEAD755645F0` | `F58830F3844E1FB588D8434A75C873C87AC550A94E41EC1A444B24BA08A4CB97` |
| `widget/desktopwidget_materia.lua` | `CB21C1FD957C3339BBC5AA3701B7F34D01A9809B280F9D3C200870AFB29A1BB9` | `834E5180A20668ADD24BAFE7D94BAA430DCE855A13797D3038EAB31A26392FB0` |
| `widget/materiaattachwidget.lua` | `01229A3C63AB48340E512A20944FBEDB203A4297AEEA405BF3FB7F86DEA3FE7D` | `E549CCAE709E4EB8AE1B59D034EC7826E285E8318FEA425C4CEECBB1F1AE48C2` |
| `widget/itemlistwidget.lua` | `7006A5B52342D3F9A1439007B05667FE377A75A72FC8680988675B8E59D6AD01` | `F92B2BEF0EAC76ACFC8896DA338275659E14A8B826D944CC39634EB6DEFADDED` |
| `widget/ask/materiaattachaskwidget.lua` | `4B793DD648616784C70B1CDE52C557F9E440D46238C57B54EA8F523580456FD5` | `B5CDBFAC344C7C966B08EDAD0AC48A22C8DCFDFCD8CD012E50EA13364EFC6FD6` |

Canonical hashes come from [`manifests/scripts.json`](../manifests/scripts.json)
and payload hashes from
[`manifests/retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).
Prototype `0.N` means child `N` of the root chunk. Branch directions and return
order are read from the chunk's instructions.

## Fit rule

`materia:isMateriaFitItemEquipPoint(index, equipment)` picks one materia sheet
column from the equipment and returns that boolean
(`item/normal/normalitembaseclass_common.lua:247-482`, prototype `0.15`).
With `index` nil the row is the materia item's `getMateriaType()`, item-data
field `140`. With an index the row is that entry of the item's attached
materia list (485-516).

A weapon is catalog ID `3900000` to `7999999` and selects by item kind. Armor
is `8000000` to `8999999` and selects by equip point. Anything else, and any
unlisted kind or point, returns false.

| Kind | Column | Kind | Column | Kind | Column |
|---:|---:|---:|---:|---:|---:|
| `5005` | 48 | `6003` | 58 | `6004` | 69 |
| `5006` | 49 | `6005` | 59 | `6006` | 70 |
| `5009` | 50 | `6007` | 60 | `6008` | 71 |
| `5014` | 51 | `6009` | 61 | `6010` | 72 |
| `5013` | 52 | `6011` | 62 | `6012` | 73 |
| `5003` | 53 | `6013` | 63 | `6014` | 74 |
| `5107` | 54 | `6015` | 64 | `6016` | 75 |
| `5108` | 55 | `6017` | 65 | `6018` | 76 |
| `5105` | 56 | `6103` | 66 | `6104` | 77 |
| `5106` | 57 | `6105` | 67 | `6106` | 78 |
| | | `6107` | 68 | `6108` | 79 |

| Armor equip point | Column |
|---|---:|
| `9` | 42 |
| `11, 42, 43` | 43 |
| `14` | 44 |
| `13, 44` | 45 |
| `15` | 46 |
| `16` | 47 |

## Requirement check

`DesktopWidget.checkMateriaJoinRequirement(materia, equipment)` returns seven
values (`widget/desktopwidget_materia.lua:316-410`, prototype `0.9`). The first
is the conjunction of the other six.

| Position | Flag | True when |
|---:|---|---|
| 2 | bind permission | `equipment:getMateriaBindPermission()`, equipment sheet column `138` |
| 3 | fit | the column test is true and the materia's item level is not above the equipment's |
| 4 | class | the equipment's `getItemRepairSkill()` equals the player's state main skill |
| 5 | level | the equipment's item level is not above `getMainSkillLevel()` |
| 6 | free slot | the free index is not `0`, and either no materia is attached or item `2001003` is in package `101` |
| 7 | catalyst | the materia's `getItemRepairItem()` is found in package `1` |

The free index is the first of five attached-materia entries equal to `0`, or
`0` when all five are filled
(`item/normal/normalitembaseclass_common.lua:99-118`). The catalyst flag tests
presence only.

## Local meld Install

`MateriaAttachWidget.attachMateria` requests command `22014` when the first
value is true (`widget/materiaattachwidget.lua:749-991`, prototype `0.8`).
Otherwise it reports the first matching failure below. The numbers are text
rows in `worldMaster`.

| Order | Condition | Text row | Following action |
|---:|---|---:|---|
| 1 | no bind permission | 40233 | warning mode `1` |
| 2 | not fit | 40236 | warning mode `106` |
| 3 | free index above `1` without item `2001003` | 40242 | warning mode `7` |
| 4 | no free slot | 40238 | warning mode `4` |
| 5 | wrong class | 40234 | rate request `22015` |
| 6 | level too low | 40235 | rate request `22015` |
| 7 | no catalyst | 40237 | rate request `22015` |

When the rate request returns false, a warning opens with mode `102` for rows
5 and 6 or `105` for row 7. This path does not test for item `2001002`.

## Selection gates

`ItemListWidget.operateMateriaAttach(submenu)` tests a chosen equipment item
before opening the selection widget
(`widget/itemlistwidget.lua:5068-5239`, prototype `0.56`). Submenu `12` is the
local meld and `13` is the owner request. A chosen materia skips these tests.

| Order | Condition | Text row |
|---:|---|---:|
| 1 | no bind permission | 40233 |
| 2 | submenu `13` and free index above `1` | 25291 |
| 3 | submenu `12`, free index above `1`, no item `2001003` | 40242 |
| 4 | free index `0` | 40238 |

The selection rows list only unequipped equipment paired with materia, and
equipment without bind permission is left out
(`widget/materiaattachwidget.lua:11-151`). Submenu `13` also leaves out a
free index above `1` and dims a row only when the fit flag fails. Submenu `12`
dims on the combined value.

## Owner request confirmation

`orderMateria` opens `MateriaAttachAskWidget` in mode `2` with rate `100`
(`widget/materiaattachwidget.lua:994-1012`). `setInitialData` then disables
Install when the column test fails or the materia's item level is above the
equipment's (`widget/ask/materiaattachaskwidget.lua:166-408`, prototype `0.3`).
Either failure shows text row `40236`.

Class, player level, catalyst and money do not disable Install in this method.
In mode `2` a cost above money on hand only changes the money text style
(89-163, prototype `0.2`).

In mode `1` a failed column test tints the materia slot panel. Install is
disabled there when the supplied rate is `0`.

## Fee

`getAttachMateriaAmount()` depends only on the equipment's item level `L`
(`item/itembaseclass_common.lua:4253-4288`, prototype `0.178`). It returns `0`
for non-equipment. The band is `floor((L - 1) / 10)`.

`L` is `getItemLevel()`, which returns item-data column `47`
(`item/itembaseclass_common.lua:1043-1051`, prototype `0.62`). The five amounts
are literals in the method, not sheet values.

| Equipment item level | Amount |
|---|---:|
| 10 and below | 100 |
| 11 to 20 | 200 |
| 21 to 30 | 500 |
| 31 to 40 | 1000 |
| 41 and above | 2000 |

The value does not read the materia, its quality or the rate. It is shown in
ask-widget modes `2` and `3`, in the submenu `13` selection widget and by
`ItemListWidget.displayFocusedItemHelp` for the item in package `6`, slot `1`. Reading the amount as gil follows from the
comparison with money on hand.

## Not established

- Whether the server repeats any of these checks, or in what order.
- Whether and when the amount is charged, and which player receives it. The
  owner request command operands do not carry it.
- The success rate, catalyst consumption and failure outcome.
- Whether the server requires a melder item for the local meld.
