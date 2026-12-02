# Item sub menu and discard flow

The [loot item UI contract](loot-item-ui-contract.md) opens `ItemListWidget` on
list 5 and names the Trash route in outline. This page records which sub menu
buttons the list shows for the loot list and for the bag, how each button
routes, the discard confirmation form and branches, and the sort choice route.
Line ranges are in the scripts
reproduced from the installed LPB files and cited in
[Evidence](#evidence). The values are Lua helper arguments. They are not a
recovered wire payload or a server effect.

## Sub menu button states

`openSubWidget` (`itemlistwidget.lua:5337-5940`) keeps one state value per
sub widget button and publishes each through `ItemSubWidget.setSubMenuVisibility`
(`itemsubwidget.lua:187-236`). The values are 0 (hidden and disabled), 1 (shown
and disabled) and 2 (shown and enabled). The focus request after the publish
selects the remembered button only when its state is 2, otherwise
`Button_Cancel`.

| List | Button states |
| --- | --- |
| 5 (loot) | `Button_DropItemGetAll` 2. `Button_DropItemGiveAll` 2 when `desktopWidget:countPartyMember()` is above 1, else 1. `Button_Trash` 2. `Button_Sort` stays 0 (`:5363-5376`) |
| 1 (bag), chosen package 1, item not equipped | `Button_Trash` 2 (`:5448-5456`) |
| 1 (bag), chosen package 1, item equipped | `Button_Trash` 1 (`:5471-5474`) |
| every list other than 3, 4 and 5 | `Button_Sort` 2 (`:5508`) |

`Button_Cancel` starts at 2 for every list. The state of `Button_Trash` for a
chosen package other than 1 is left at its initial 0 by the branches read.

## Button routing

`ItemSubWidget.processUICommandOperate` (`itemsubwidget.lua:239-384`) maps the
buttons to the parent widget and closes the sub widget when the parent returns
exactly true:

- `Button_DropItemGetAll` to `operateGetDrop`.
- `Button_DropItemGiveAll` to `operateShareDrop`.
- `Button_Trash` to `operateTrash`.
- `Button_Sort` opens the child widget `SortChangeWidget`.

`operateGetDrop` (`itemlistwidget.lua:4680-4722`) reads
`worldMaster:_getMyPlayer():_getItem(5, work.chosenItem)`. For a non-nil item it
takes `_countStack()` and `getItemProperPackage()` and calls
`desktopWidget:executePlayerItemMovePackage(5, chosenItem, properPackage, stack)`.
It sets `work.lastsub` to 6 when that call returns true and returns true
whether or not it did. A nil item returns nothing.

`operateTrash` (`itemlistwidget.lua:4613-4677`) opens `ItemEditWidget` through
`desktopWidget:openChildWidget("ItemEditWidget", W, true, true, 3,
chosenPackage, chosenItem, nil, W)`. On a true result it sets
`work.editWidgetOpen` to 1 and `work.lastsub` to 8, then opens the materia
list when the chosen item is equipment with attached materia.

## Item edit confirmation

`ItemEditWidget.setInitialData` (`itemeditwidget.lua:207-565`) sets
`work.error` to true when the owner's `checkChosenItem(item)` returns exactly
false (`:293-298`). `processBeforeShow` (`:568-609`) on a first show with
`work.error` true sets `work.chosenOperation` to 12, hands it to the parent's
`setItemEditData` and calls the parent's `closeItemEdit`.

`ItemListWidget.checkChosenItem` (`itemlistwidget.lua:6325-6383`) returns true
only when the optional package and item arguments equal the chosen ones, the
chosen package equals the list's package, the chosen item equals `work.index`
plus 1 and `_getItem(chosenPackage, chosenItem)` equals its item argument with
the Lua `==` operator. A package whose `_getItem` returns a fresh table on each
call therefore fails the last comparison.

`Button_OK` (`itemeditwidget.lua:666-810`) returns false while `work.enableOK`
is false. With `work.commandThrow` true it runs `checkCertainItem`
(`:850-988`):

- False: `work.chosenOperation` becomes 12, the parent's `setItemEditData`
  receives it with `work.mode`, the widget leaves modal state, focus returns
  to the parent and `closeItemEdit` runs. No waste request is made.
- True: `desktopWidget:executePlayerItemWaste(chosenPackage, chosenItem, num1)`
  runs. A true result sets `work.chosenOperation` to `work.mode`, calls
  `setItemEditData` with it and the mode, and calls `closeItemEdit`.

## Discard confirmation gating

STATIC. This section reads the `ItemEditWidget` form, its template and
`setInitialData` (`root/proto1`). Application of the template triggers by the
native client is a separate, INFERRED step.

### Declarations

The root of `ItemEditWidget.form` is `Window_ItemEditWidget`. Its
`SqwtStartupHorizontalAlignment` and `SqwtStartupVerticalAlignment` are
`Center`. Its merged dictionaries are `common/WINBasis.tpl` and
`widget/ItemEditWidget.tpl`. Text values below are sheet references.

| Element | Declarations |
| --- | --- |
| `TextBlock_Help` | `Text` `@3191` |
| `Button_OK` | `Command` `UILuaCommands.Operate`, `Content` `@3252`, `IsEnabled` `False` |
| `Button_Cancel` | `Command` `UILuaCommands.Operate`, `Content` `@3254`, no `IsEnabled` |
| `Grid_TrashAgree` | `IsHitTestVisible` `False`, `Visibility` `Visible` |
| `CheckBox_TrashAgree` | `IsChecked` `False`, `SqwtStyle` `CHB_basis`, `Style` `{StaticResource Style_CheckBox}` |
| `TextBlock_TrashAgree` | `Text` `@3200` |

`CheckBox_TrashAgree` and `TextBlock_TrashAgree` are children of
`Grid_TrashAgree`. In `ItemEditWidget.tpl`, the `Style` keyed
`Style_CheckBox` has `TargetType` `{x:Type CheckBox}` and an empty
`SqwtIsAutoSetSkin` attribute. Its `Style.Triggers` holds two `Trigger`
elements on `Property` `IsChecked`. Each has one `Setter` with `Property`
`IsEnabled` and `TargetName` `Button_OK`. Trigger value `False` sets `False`
and trigger value `True` sets `True`.

INFERRED. The client applies these setters to `Button_OK`, so that the box
state controls whether that button is enabled. This depends on the native
style trigger resolving `TargetName` to the form's button and taking effect
over the button's own `IsEnabled` `False`. Neither step is traced here. The
`ItemEditWidget` script names no request that enables `Button_OK`, so without
the trigger step the declarations leave it disabled for every item.

`Grid_TrashAgree` declares itself invisible to hit testing, and the
`ItemEditWidget` script names no write of that property. A pointer toggle of
the box is therefore not established. Keyboard toggling and inherited or
native writes are not traced here.

### Initial states

`init` writes `chosenOperation` 0, `commandThrow` true and `error` false
before it calls `setInitialData`. `setInitialData` stores the supplied mode
and then overwrites `work.mode` with 3. It sets `work.num1` to 1.

A nil item sets `work.error` true (PCs 71-75). An exact false from the
owner's `checkChosenItem` does the same (PCs 78-85). Both skip the item
display, including the agreement controls. For any other item, PCs 275-307
request:

1. `TextBlock_TrashAgree` takes text key 3200 when `isExclusiveItem()` is
   truthy, otherwise 3199. The write happens even when the grid is hidden.
2. `Grid_TrashAgree` visibility is true when `isMateriaAttached()` or
   `isExclusiveItem()` is truthy.
3. `CheckBox_TrashAgree` is checked exactly when both results are falsey.
4. A truthy `_isEquipping()` sets `work.error` true.

| Item state | Grid shown | Box checked | Text key | `error` from this block |
| --- | --- | --- | ---: | --- |
| Neither materia attached nor exclusive | no | yes | 3199 | unchanged |
| Materia attached, not exclusive | yes | no | 3199 | unchanged |
| Exclusive, with or without materia | yes | no | 3200 | unchanged |
| Equipping | by the two predicates above | by the two predicates above | by the two predicates above | true |

Every path then requests `setWindowFocus` on `Button_Cancel` and sets
`work.enableOK` true (PCs 308-312). Materia and the exclusive flag do not set
`error`. A true `error` leads to the first-show close described under
[Item edit confirmation](#item-edit-confirmation).

If the inferred trigger step holds, an item with neither property starts with
`Button_OK` enabled. A materia-attached or exclusive item starts with it
disabled.

The reproduced text does not render the Boolean arguments at PCs 289-300
faithfully. Read those instructions: the `TESTSET` pair passes the materia
result or else the exclusive result, and the `TEST` and `NOT` sequence passes
true only when both are falsey.

### Script gate on OK

The `Button_OK` branch of `processUICommandOperate` is reached while
`chosenOperation` is 0. It tests `enableOK`, `commandThrow` and, through
`checkCertainItem`, the owner's check and a comparison with the saved item
values. Those values include the exclusive flag and the materia count, which
are tested for change and not for presence. The branch does not read the check
box and does not call `isMateriaAttached` or `_isEquipping`. The connector
`executePlayerItemWaste` (`root/proto312`, PCs 0-17) returns false for a nil
item. Otherwise it tailcalls
`executePlayerCommandLocal(24226, item, package)` and does not forward the
count.

STATIC. These two Lua steps therefore do not themselves refuse an unchanged
materia-attached or exclusive item once the OK operation is delivered. The
[Waste eligibility leaf](loot-item-ui-contract.md#command-classes-and-eligibility)
does not inspect the item. This does not establish that the client delivers
the operation from a disabled button, or that shared native admission or a
server accepts the request. The equipped case is stopped by the first-show
close, not by a test in the OK branch.

### Item snapshot and confirmation reads

STATIC. For ordinary self-owned discard, `setInitialData` stores the
owner selector, package and slot. It uses its opening `_getItem` table
as a local and keeps these scalar values. The PCs are zero-based in
ItemEdit `root/proto1` for the store and `root/proto8` for the check.

| Retained field | Store PC | Confirm EQ PC | Value |
| --- | ---: | ---: | --- |
| `bakcatalog` | 94 | 50 | `_getCatalogID` |
| `bakquality` | 98 | 58 | `_getNameIndex` |
| `bakstack` | 102 | 66 | `_countStack` |
| `bakrare` | 106 | 74 | First result of `isRareItem` |
| `bakex` | 110 | 82 | First result of `isExclusiveItem` |
| `baklife` | 114 | 90 | `getItemLife` |
| `bakpolish` | 122 or 198 | 108 | `getNormalItemFitness` for equipment, otherwise 0 |
| `bakmateria` | 147 or 200 | 114 | Attached materia count for equipment, otherwise 0 |

Item detail `root/proto83` returns the attached count and bind permission.
The confirm check reads both results and compares only the count. The
ordinary opening and confirm paths retain no physical record ID in these
fields.

On confirmation, `checkCertainItem` obtains the current `_getItem`
at PC 12 and passes it to the current parent's `checkChosenItem` at
PC 41 when that parent exists. The parent's EQ at `root/proto70` PC 44
compares its own current lookup with that supplied item. The
[`NormalItem` registry contract](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/item-native-contract.md#held-normalitem-table-identity)
allows both normal reads to return the same live instance table on a
matching registered ID and class. This equality compares the two current
reads. If the remaining gates pass, the connector's waste helper uses
`getItem` to validate package and slot and obtain a fresh
`_getExtendedTemporaryItem` result before command 24226.

### Chosen-slot update closes the edit

STATIC. The normal package publication path publishes the item store
before `_onUpdateItemPackage` delivers each nonempty dirty-slot set.
Full row application can mark a slot dirty without comparing its old
and new display values. See `xivl-decomp:docs/script/equipment-soulstones.md`,
dirty item application, and `xivl-decomp:docs/script/examine-equipment.md`,
package publication.

The stock CharaBase callback forwards the actor, package and slots to
`DesktopWidget.processUpdateItemInformation`. The connector checks the
actor against the player and reaches the current mode-3 `ItemListWidget`
when found. It first calls the list with `(0, #slots)`, then once per
changed slot with the same package key. The actor check and forward
call are `root/proto86` PCs 59 and 122-126. `root/proto95` finds the
list and `root/proto97` PCs 3 and 11 deliver the batch.

`ItemListWidget.updatePlayerItem` (`root/proto62`) seeds `updatecount`
at PC 4. A dirty package and slot matching the chosen ones at PCs 62
and 66 latch `closeok=true` at PC 77 while the edit is open or the
submenu is active. PC 86 decrements a positive count. Completion
can request `updateListFocus` at PC 156 when the mapped list is still
current and the non-materia branch admits it. `updateListFocus`
(`root/proto16`) returns early for a nonzero update count. With the
latch set and `editWidgetOpen==1`, PCs 53-55 call
`closeItemEdit(true)`. PC 57 clears the latch. The close handler
resets the edit state and closes a current materia child before ItemEdit.

INFERRED. The ordinary completed notification can close a dialog for a
matching dirty slot even when the replacement has the same eight check
values. If the active dialog instead reaches confirmation and both
current reads obtain the replacement's same table, the EQ can pass.
The eight backups, current selection and further admission still apply.
Actual retail ordering between a package publication, callback and
physical OK remains unobserved.

#### Close request precedes focused help

STATIC. `updateListFocus` (`root/proto16`, code offset `0x2DCD`)
requests `getListBoxFocusNum` before inspecting `closeok`. With the latch
exactly true and `editWidgetOpen==1`, PCs 53-55 request
`closeItemEdit(true)`. The latch is cleared at PC 57 after that call
returns. Both later `displayFocusedItemHelp` sites follow this close
branch. A true submenu can request its hide before the edit close.

`closeItemEdit` (`root/proto66`, code offset `0xB324`) first sets
`editWidgetOpen` and `chosenOperation` to zero at PCs 1 and 3. It can
close a materia child before resolving `ItemEditWidget`. A nonnil child
requests `DesktopWidget.closeChildWidget` at PC 19. Passing true skips
this handler's own `updateWindowDisplay` and `selectedBorder` calls,
which require a nil argument. The caller can still reach focused help
after the close branch.

The connector repeats the named-child lookup. The direct close rejects
a nil child or an exact-false `_isAlive` result. The route is
`root/proto537 -> root/proto527 -> root/proto528 -> root/proto526
-> root/proto525`. The recursive helper requests descendant closes
before the current close decision. After an exact-true recursive result,
the local helper reads the thread owner again and requests a close on a
nonnil result.
[Connector close requests](content-director-ui-contracts.md#closewidgetrecursive-traversal-and-owner-result).

The stock `ItemEditWidget` has no close or `processClosing` override.
If the reached calls resolve to the inherited base methods,
`WidgetBaseClass.close` (`widgetbaseclass_common.lua`, `root/proto38`,
PCs 0-6) requests input disabled, calls the empty base `processClosing`,
then requests `_delete`.
The [native delete contract](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/fade-actor-group-native-contract.md#widget-delete-override)
keeps deletion admission and completion separate.

INFERRED. After the earlier observer, row, detail and lookup calls
return normally on this branch, a chosen-slot callback can issue the
edit close request before focused-help rebuilding. A nonempty replacement
first reaches both Desktop row/detail writers through
`setItemToXmlLight` (`root/proto29`, PCs 107 and 118), before the
package-and-slot latch. Callback success, suspension, modal removal
and physical OK ordering remain separate conditions. See the
[native invocation and input order](https://github.com/XIVLegacy/xivl-decomp/blob/da9738984dffcc302c1aff73f845d557019851e6/docs/net/retainer-item-storage.md#callback-invocation-and-ordinary-input-order).

The prototype offsets and operands above can be reproduced with the
LPB decoder and `ChunkReader` in `tools/build_quest_contracts.py`.
The carrier and decoded payload identities are in
`manifests/retail_lua_coverage.json`.

## Sort choice route

STATIC. `Button_Sort` in `ItemSubWidget.processUICommandOperate`
(`root/proto5`, PCs 134-147) requests:

```text
desktopWidget:openChildWidget("SortChangeWidget", sub, true,
                              sub, parent:getCurrentSortType())
```

`sub` is the `ItemSubWidget` and `parent` is its parent list.
`getCurrentSortType` returns `work.sorttype`. The branch does not close the
sub menu. The connector `openChildWidget` (`root/proto536`) forwards the
trailing values to `openWidget`.

### Form reuse and setup

`SortChangeWidget.getFormName` returns `ItemSubWidget`, so the choice window
uses that form under the shared
[form name selection](tutorial-form-name-selection.md). `initForm` registers
the five sort buttons in the table below and `Button_Cancel`. For the five sort buttons it writes `Content` with a
text key and writes `Foreground`. It hides `Button_Materialize`,
`Button_MateriaAttach`, `Button_MateriaOrder`, `Button_MateriaAbort`,
`Button_MateriaView`, `Button_DropItemGetAll`, `Button_DropItemGiveAll`,
`Button_Trash` and `Button_Sort`.

| Sort type | Button | Text key | `Foreground` |
| ---: | --- | ---: | --- |
| 0 | `Button_BazaarAbort` | 3186 | `#ffe57a45` |
| 1 | `Button_BazaarSell` | 3177 | `#ff99ffb3` |
| 2 | `Button_BazaarBuy` | 3178 | `#ff99ffb3` |
| 3 | `Button_BazaarRepair` | 3179 | `#ff99ffb3` |
| 4 | `Button_Repair` | 3180 | `#ff99ffb3` |

`DesktopWidget.displaySortType` (`root/proto88` of the item detail script)
pairs the same types, text keys and colors. The button names are the reused
form's names and do not describe the operation here.

`init(sub,type)` focuses the button of the supplied type, or `Button_Cancel`
for any other value. It then requests `setModal(true)`, reads
`sub:getWindowPosition()` as left and top, and writes its own `Top` as that
top plus 80 and `Left` as that left.

### Choice, cancel and acting list

A sort button calls `setSortSub(type)` on the widget's parent and then
tailcalls `desktopWidget:closeWidgetDirect` on itself.
`Button_Cancel` has an Operate arm with only the close. The reused form
declares `UILuaCommands.WidgetClose` for that button, and
`SortChangeWidget.processUICommandCancel` and the inherited
`WidgetBaseClass.processUICommandClose` also request only that close. None of
these calls `setSortSub`.

`ItemSubWidget.setSortSub` (`root/proto8`) calls `operateSort(type)` on its
parent and tailcalls `closeSubWidget` on an exact true result.
`ItemListWidget.operateSort` (`root/proto54`) acts only when `work.listbox`
is 1. With a nonnil argument it stores it in `work.sorttype`. It then calls
`updateSortType`, restores focus as described under
[focus and row index](item-list-widget-contract.md#focus-and-row-index),
calls `displaySortType` and sets `work.lastsub` to 9. It returns true for
every list. The [button state table](#sub-menu-button-states) is not limited
to list 1. On any other list that offers `Button_Sort`, a choice changes no
sort state in this method and still closes the sub menu.

This route requests no `executePlayer` command helper. `updateSortType` asks
the desktop helper to write each list 1 row's `sorttype` list property. The
native ordering of those rows is not established here.

### Saved sort type

`ItemListWidget.init` reads `desktopWidget:getConfigWork(9)` into
`work.sorttype` (`root/proto0` PCs 185-190). `operateSort` does not save it.
`ItemListWidget.saveSortType` passes `work.sorttype` to the desktop helper.
Within `ItemListWidget`, `previousSequence`, `operateBazaarBuy` and
`operateBazaarRepair` call it. `previousSequence` (`root/proto43`) saves
before it requests the list's close, and the list's close handler and
non-`Button_ListClose` cancel arm call it.

`DesktopWidget.saveSortType` (`root/proto90` of the item detail script) reads
config work 9. When the new value differs and is at most 4, it calls
`setConfigWorkWithSave(9,value)`. That connector method (`root/proto487`)
calls `_saveUserConfig` only when `setConfigWork` returns exactly true, and
then updates a `ConfigWidget` if one is found. Native storage and survival
across client sessions are not established here. Other widgets also name
`saveSortType`, and their save conditions are outside this page.

## Reproduction

Decode the three installed resources with `tools/retail_script.py` and the
pinned unluac jar, and compare the identities below with
`manifests/retail_lua_coverage.json`.

| Resource | LPB bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `n1635q/1q5x561qn1635q.le.lpb` (`ItemEditWidget`) | 7538 / `8fa196b080212d6f720525b868ea6bb0bf68ffa36b7522eaad791c2719b1be75` | 7525 / `ae1ee7ba0f128c3128a1695b99177755e5a6590d240bb21e7f8de29b5c06fdf8` |
| `n1635q/1q5xrp8n1635q.le.lpb` (`ItemSubWidget`) | 3987 / `7f8b1c5d31b03d3718c84d7f8c101d1fa0c97050fcb7b200c426f568217e8ea4` | 3974 / `21bfcfbf2fcb5370e639c2154918a3e72c5bd69e8d6d5df25182f38f7ac5827b` |
| `n1635q/1q5xy1rqn1635q.le.lpb` (`ItemListWidget`) | 51910 / `f905d03e5b54218f690e37bf36db3f71f289468ff973004e1f030b684115e647` | 51897 / `f92b2bef0eac76acfc8896da338275659e14a8b826d944cc39634eb6defadded` |

The sort route and the connector helpers also use these resources.

| Resource | LPB bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `n1635q/rvsq729w35n1635q.le.lpb` (`SortChangeWidget`) | 3115 / `13acd1dba73dee967ab0ea8d82c7b30bdf776c08c7aa2fd5cf55eb5bd51d4632` | 3102 / `274b0cc078c4042865c90f957474efe56b47d38a24d8e8e873664a5511bc52af` |
| `n1635q/65rzqvun1635q_1q5x65q91y.le.lpb` (desktop item detail) | 68039 / `402e6e371a374441a9f6a391223f47a649b4ba5007e15b6a62378af2acfa5805` | 68026 / `dea088111249bdfe99c5dae618a674c112859e1587f60bc1c57917f9b01cc180` |
| `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` (desktop connector) | 213487 / `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` | 213474 / `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |

The inherited `processUICommandClose` is in the common script whose identity
is pinned in the
[root slot contract](desktop-widget-root-slots.md#source-identity-and-locators).

Prototype indices and PCs are zero-based. Code starts are decoded-payload
offsets with PC n at start plus 4n. Read instructions with `ChunkReader` and
`instruction` in `tools/build_quest_contracts.py`.

| Method | Prototype / code start |
| --- | --- |
| `ItemEditWidget.setInitialData` | `root/proto1` / `0x693` |
| `ItemEditWidget.processUICommandOperate` | `root/proto5` / `0x13F7` |
| `ItemEditWidget.checkCertainItem` | `root/proto8` / `0x1879` |
| `ItemSubWidget.processUICommandOperate` | `root/proto5` / `0x89B` |
| `ItemSubWidget.setSortSub` | `root/proto8` / `0xEFD` |
| `SortChangeWidget.getFormName`, `init`, `initForm` | `root/proto0` / `0x1A2`, `root/proto1` / `0x1E9`, `root/proto2` / `0x41B` |
| `SortChangeWidget.processUICommandOperate` | `root/proto5` / `0x98F` |
| `ItemListWidget.previousSequence` | `root/proto43` / `0x7956` |
| `ItemListWidget.operateSort` | `root/proto54` / `0x8F86` |
| `ItemListWidget.updateListFocus`, `updatePlayerItem`, `closeItemEdit`, `checkChosenItem` | `root/proto16` / `0x2DCD`, `root/proto62` / `0xAB5D`, `root/proto66` / `0xB324`, `root/proto70` / `0xB745` |
| Item detail `displaySortType`, `saveSortType` | `root/proto88` / `0x106DC`, `root/proto90` / `0x1092A` |
| Connector `executePlayerItemWaste` | `root/proto312` / `0x20CE9` |
| Connector `processUpdateItemInformation` and list helpers | `root/proto86` / `0x10BE5`, `root/proto95` / `0x11843`, `root/proto97` / `0x11A25` |
| Connector `setConfigWorkWithSave`, `openChildWidget` | `root/proto487` / `0x2FB6E`, `root/proto536` / `0x32A45` |

Extract each markup file below `client/sqwt/widget` with
`xivl-cli extract-resource --as sqwt` and check it with
`verify-extraction --source`. The `ItemSubWidget.form` carrier is also pinned
in the [reward selection flow](bazaar-reward-selection-flow.md#evidence-identity-and-limits).

| Markup file | Carrier bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `ItemEditWidget.form` | 5604 / `7c99d56569a299c58ea9492b48a8b52e55d3e54ad37dccbc44e568c2d45c8770` | 5596 / `fa1caa953560beae77641785deb6410075030df59d2fcd00e76d31b03e050781` |
| `ItemEditWidget.tpl` | 584 / `dca03d8a2b620e287a8a272131daf3ea12fce5d96cf202f67667cc5e05c8c5eb` | 576 / `e8b40f1d2188cc1dcf626845d6744057039339a9fe5f2fb521d700fa69207a23` |
| `ItemSubWidget.form` | 4331 / `39f34b32d9fdeb1aa1d83cc3cc6085446f33a07b806ae9e0d5419a4ab4c017f1` | 4323 / `c61675e4cc5043b788bdd673349a8d93755a788e061b27b4ce5d09bd6f569cfa` |

Read the functions at the line ranges above in the reproduced text. Search
for the button names and confirm that only the branch at `:5508` assigns the
`Button_Sort` state.

## Evidence

- `lua/scripts/widget/itemlistwidget.lua:4613-4722,5337-5940,6325-6383`
- `lua/scripts/widget/itemsubwidget.lua:187-236,239-384`
- `lua/scripts/widget/itemeditwidget.lua:207-609,666-810,850-988`
- `lua/scripts/widget/sortchangewidget.lua:11-17,20-78,81-209,212-236,262-338`
- `lua/scripts/widget/itemsubwidget.lua:413-429`
- `lua/scripts/widget/itemlistwidget.lua:4198-4212,4385-4512,4874-4925`
- `lua/scripts/widget/widgetbaseclass_common.lua:656-665`
