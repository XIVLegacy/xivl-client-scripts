# Materia display in item windows

Item windows draw the materia of an equipment item from two modifier arrays of
the item object, `materiaType` and `materiaGrade`, through four separate script
routes. This page records each route, its gate, and the controls the installed
forms bind to it. The routes are recovered Lua request contracts. They do not
establish what the native list, text or icon controls paint.

The decoded scripts below match the SHA-256 values of
`manifests/scripts.json`.

| Script | SHA-256 |
|---|---|
| `lua/scripts/widget/desktopwidget_materia.lua` | `CB21C1FD957C3339BBC5AA3701B7F34D01A9809B280F9D3C200870AFB29A1BB9` |
| `lua/scripts/widget/desktopwidget_itemdetail.lua` | `B1E5066FEF70D5B7002ABCD0FCB5440348F3DB46062A8D2F23704957D2CC6DAD` |
| `lua/scripts/widget/itemlistwidget.lua` | `7006A5B52342D3F9A1439007B05667FE377A75A72FC8680988675B8E59D6AD01` |
| `lua/scripts/widget/itemdetailwidget.lua` | `D30231DD5B41777A0C10BF3E78D04C4309C88FAA03291A97DE236E529B022673` |
| `lua/scripts/item/normal/normalitembaseclass_common.lua` | `35A05383355D7205F58AD999710E5EAF92331C899C683873B823AEAD755645F0` |
| `lua/scripts/item/itembaseclass_common.lua` | `7620492917230C3E060ED84D3197BF164C234A3AB73E48A0939BC65107F6B7FA` |

## Item arrays and the count

`getNormalItemMateriaType` and `getNormalItemMateriaGrade` return the
`normalItemWork` members `materiaType` and `materiaGrade`, each an array of five
`integer8` entries (`normalitembaseclass_common.lua:79-96`). The block offsets
of those members are in
`xivl-decomp:docs/script/item-modifier-work.md`, section "Member offsets".

`DesktopWidget.getAttachedMateriaCount(types)` counts the entries of `types`
that are greater than 0, over `#types` (`desktopwidget_materia.lua:4-19`).
`getAttachedMateriaCountByItem(item)` applies it to
`item:getNormalItemMateriaType()` (`desktopwidget_materia.lua:22-36`). A type
entry is the row id of the `materia` sheet, and the grade entry is the quality
argument of the sheet getters in
[Materia melding client contract](materia-meld-client-contract.md#sheet-getters).

## Routes

| Route | Gate | Writes or shows |
|---|---|---|
| List row | `isEquipment()` and `getMateriaBindPermission()`, then a count above 0 | Row properties `mcount`, `mivisible`, `mpvisible` and `mcvisible` |
| Detail parameter rows | The equipment detail writers and the equipment branch of the list row writer, with the item arrays | Rows `bn5count`, `bn5p<i>` and `bn5v<i>` that merge the item's own append parameters with the materia parameters |
| View Materia list | The sub menu button `Button_MateriaView` only, gated like the list row | `Grid_MateriaEquipList` rows through `setMateriaListItems` |
| Child widget lists | The child opened, `isEquipment()` and a count above 0 only, with no bind permission test | The same `Grid_MateriaEquipList` rows |

### List row

`setItemToXml` writes the row (`desktopwidget_itemdetail.lua:1095-1195`, inside
`4-1394`). `getMateriaBindPermission` is false for an item that is not equipment.
For equipment it returns cell 138 of the `equipmentSheet` row of the catalog id
(`itembaseclass_common.lua:3414-3434`).

| Condition | `mivisible` | `mpvisible` | `mcvisible` | `mcount` |
|---|---|---|---|---|
| Equipment, permission true, count above 0 | `Visible` | `Hidden` | `Visible` | the count |
| Equipment, permission true, count 0 | `Collapsed` | `Visible` | `Hidden` | not written |
| Equipment with permission false, or other items | `Collapsed` | `Hidden` | `Hidden` | not written |

`setItemDetailToXml` writes `mtype<i>` and `mgrade<i>` for `i` from 1 to the
count, taking entry `i` of each array and not the `i`th nonzero entry
(`desktopwidget_itemdetail.lua:2053-2085`, inside `1397-2299`). `ItemListWidget`
calls both functions from `setItemToXmlLight` (`itemlistwidget.lua:1714-1909`).

The installed list templates bind `mpvisible` to the visibility of
`IconControl_MateriaBase` (icon 609), `mivisible` to `IconControl_Materia` (icon
608), and `mcount` and `mcvisible` to the text and visibility of
`TextBlock_MateriaNumber` (MARKUP, `widget/ItemListWidget.tpl` and
`widget/EquipItemListWidget.tpl`).

### Detail parameter rows

`getItemBonus5` (`desktopwidget_itemdetail.lua:4898-5037`) builds the rows of
the detail's fifth parameter group. Its callers are `setItemToXml` (call at
`1949`, inside the `isEquipment` branch `1681-2287` and in the `else` arm of the
mode parameter test, `A7 == 16 or A7 == 17` with `A8` nil), `setItemDetailEquipItem`
(twice, `9415` and `9425`, the second for the compared item `A5`) and `setItemDetailDegradeEquipItem` (`9960`). For an item argument it takes the item's own
rows from `processGetEquipmentParameterBonus`, then calls `getItemBonusMateria`
(`5040-5107`), which returns the two arrays. When their length is above 0 it
calls `getMateriaProperty(type, grade)` for every one of the five array
positions in turn, type 0 included, with the stored type and grade. That getter
returns the two parameter and value pairs at `materiaSheet` columns `4`,
`5+grade`, `21` and `22+grade` (`desktopwidget_materia.lua:208-249`). The only
gate is on the returned values. A first pair whose parameter is above 0 adds one
row, and the second pair adds a second row only then, when its own parameter is
above 0. A type 0 position therefore adds a row only if `materiaSheet` row 0
holds a first parameter above 0 at column 4. The function then sums rows of equal parameter, the item's rows first and the
leftover materia rows after them. Without an item argument it reads the same
rows back from the list properties `bn5count`, `bn5p<i>` and `bn5v<i>`.
`setItemDetailEquipItem` (`9060-9648`) shows them through `setItemBonus5`
(`6049-6146`).

### View Materia list

`ItemListWidget.openSubWidget` sets the visibility of `Button_MateriaView` to 2
when the chosen item is equipment and `getMateriaBindPermission()` is true
(`itemlistwidget.lua:5337-5940`). The value 2 or 0 is chosen at 5424-5426 and
5712-5714 and written with `setSubMenuVisibility` at 5770. The
button's `operateMateriaView` calls `showMateriaList`, shows `Button_ListClose`
and records `lastsub` 15 (`itemlistwidget.lua:5253-5269`).

`ItemListWidget.showMateriaList` calls
`desktopWidget:setMateriaListItems(self, item)` for the chosen item, shows
`Grid_MateriaEquipList`, hides `Grid_TabList` and `Button_SortStatus`, and sets
`work.isMateriaList` (`itemlistwidget.lua:6810-6848`). `closeMateriaList` undoes
those writes (`6851-6876`).

`setMateriaListItems` runs `getItemBonusMateria` and calls `setMateriaListItem`
for each array position (`desktopwidget_materia.lua:59-82`). A position with type
0 hides `ListBoxItem_MateriaParameter_<n>`. Another shows it and sets the icon
from `getMateriaIcon`, the name from text 3202 with the catalog id of
`getMateriaCatalogID`, and up to two parameter labels through
`getItemParamString` (`85-205`, `252-294`).

### Child widget lists

`operateBazaarSell`, `operateBazaarBuy`, `operateBazaarRepair`, `operateTrash` and
`operateMaterialize` each open a child widget. When it opens and the item is
equipment with a count above 0, each calls `showMateriaList` and hides
`Button_ListClose` (`itemlistwidget.lua:4323-4512`, `4613-4677`, `4928-5065`).
`ItemDetailWidget.displayFocusedItemHelp` shows the same grid in its own form
through its `showMateriaList` for an equipment item with a count above 0
(`itemdetailwidget.lua:775-997`, `1484-1507`).

## Limits

These routes do not establish the native painting of the bound controls, the
value of `equipmentSheet` cell 138 of any catalog id, the content of
`materiaSheet` row 0 (a local read of the installed sheet gives -1 at columns 4
and 21, which adds no detail row, and no tracked artifact records it), or the
bytes a server puts in the modifier arrays. The list row template names the same controls for the
Inventory and Gear windows, and no other row writer was compared.
