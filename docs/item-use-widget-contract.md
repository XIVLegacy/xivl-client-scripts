# ItemUseWidget local interaction contract

ItemUseWidget builds and maintains an `ItemList_Maker` package list, tracks 1-based selected/use package and item values, and routes local close, target-selection, sorting, and window-refresh requests. Its local requests are traced below through the installed entry controls.

The [selected command flow](item-use-command-flow.md) qualifies the helper's
fresh item lookup, command operands, client eligibility and result boundary.

## Identity and locator

- Public source: `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua`.
- LPB: 12924 bytes, SHA-256 `C44DC022D3049742D2C931AAF05CF5A9A9FAF7987F0DF43D7AF9B7ADC3B06BF6`.
- Decoded payload: 12911 bytes, SHA-256 `76A47A9F393F4342840F7AC93E9FF56E7CEC4EED19E2190D4A2F58EBF583D3DC`.
- Canonical LF source: 33382 bytes, 1573 lines, SHA-256 `D5EBDBC5C7262CD40886F6C0B8DF4E61EB8DE3F35B8441447531327DDA08F050`.
- Decompiler JAR: 796256 bytes, SHA-256 `98BE0FA84AC73CA66DCE2842A2E4512226F4C611B6500DC96415571FC5538FCC`.
- Original retail input relative path: `n1635q/1q5xpr5n1635q.le.lpb` under the client `script/` root.
- Input coverage manifest: `xivl-client-scripts:manifests/retail_lua_coverage.json:25112-25126`; decoded-script manifest: `xivl-client-scripts:manifests/scripts.json:15548-15553`.
- Decoder/provenance: `xivl-client-scripts:tools/retail_script.py` (`decode_lpb`/`reproduce`); pinned decompiler: `xivl-client-scripts:tools/vendor/unluac/unluac_2025_12_23.jar`.

The decoded root contained exactly 27 child methods and no trailing bytes. Method windows and CALL PCs below are from the original Lua 5.1 instructions; UI/native/helper calls are requests without proven storage or side effects.
`pN` denotes decoded child prototype `root/protoN`; `PC@offset` gives the original instruction index and byte offset within the authenticated decoded payload.
A composed call below is a request only when its function/member binding exists and normal completion occurs. Fixed C>0 CALLs produce the stated local width by Lua 5.1 nil-padding or truncating callee results; C=0 CALL/TAILCALLs preserve the live open prefix. Direct method fixtures dispatch the pinned local prototype; no unproved self-method binding, storage, renderer effect, or native completion is assumed.

## Ordinary item-use entry

The standard inventory opens a separate operations submenu. In
`widget/ItemListWidget.form` line 65, `ListBox_TabItem_1` selects
`ControlTemplate_ListBox`. The template's Selection action at lines
75-76 supplies two integers, `SelectedIndex` and `IntData.Value0`.
`ItemListWidget.initListBox` registers the named list and stores list
number 1. The shared dispatcher (`widgetbaseclass_common.lua`,
`main/f13`, PCs 41-55) rereads the sender's SelectedIndex and passes it
with the second payload to the list handler. `ItemListWidget` `main/f10`
PCs 59-80 store the package and one-based item index and request
`openSubWidget` and `selectedBorder` for lists other than 6.
[Inventory list and submenu contract](item-list-widget-contract.md)

The standard `widget/ItemSubWidget.form` declares its Buttons at lines
13-27. They cover bazaar, repair, materia, drop, trash, sort and cancel.
There is no Use control or Use branch in the corresponding
`itemsubwidget.lua` `main/f5`. Its close and cancel arms (`main/f6`
and `main/f7`, PCs 0-3) tailcall the parent list's `closeSubWidget`.
That method hides the current child, clears the submenu flag when it
exists, and requests a list refresh outside the materia case
(`itemlistwidget.lua`, `main/f61`, PCs 0-15).

The standard `widget/ConsoleIconTrayWidget.form` line 40 declares
`Button_ItemUse` with `UILuaCommands.Operate`, no command parameter or
target, and `ControlTemplate_Button_Icon`. Tray init (`main/f0`,
PCs 57-59) requests `setConfirmCondition`. The shared wrapper
(`main/f56`, PCs 0-4) registers the named Button with priority 5.
The admitted no-parameter Operate callback supplies the Button name
and no payload. Tray `main/f1` PCs 18-22 call `openUseItemList`
and discard its result. That method (`main/f6`, PCs 0-12) returns
true if the named `ItemUseWidget` child already exists. Otherwise it
tailcalls `desktopWidget:openChildWidget("ItemUseWidget", self, true)`
with open results. Connector `main/f536` PCs 0-9 forward the tray's
widget index, the class name, nil window name, tray parent and true
visibility to `openWidget`.

Layout0 `key_config` row 167 defaults `KeyUseItem1$` to U and names
`UILuaCommands.UseItemList` with parameter kind 0. Connector init
(`main/f0`, PCs 376-378) registers that command at the Desktop root.
The handler (`main/f62`, PCs 0-20, 452-456 and 538-562) includes
the mode, focused-widget, root sender, sub-target, MainMenu visibility
and `isWidgetExec(3)` gates. On the passing branch it calls
`analyzeShortCutCommand`. That method (`main/f77`, PCs 49-55)
tailcalls the same `openUseItemList` on static tray slot 15.
[Layout0 source definitions](https://github.com/XIVLegacy/xivl-client-data/blob/e34b3da2cfa4bd023f029eae9af31413ab63dbe8/docs/movement-binding-rows.md)

### Cancel and reopening

With the work gates admitted, ItemUseWidget `root/proto21`
PC21 (decoded offset 9811) tailcalls `previousSequence` on Cancel.
The same method tailcalls it for WidgetClose at PC15 (9787).
`root/proto20` saves sort state at PC1 (9603) and requests
`closeWidgetDirect(self)` at PC5 (9619).
The [Desktop close chain](content-director-ui-contracts.md#closewidgetdirect-behavior)
covers the alive check, child traversal and thread owner handling.
The inherited `WidgetBaseClass.close` requests input disable,
`processClosing()` and `_delete()` in order. ItemUseWidget binds
no `processClosing` override, and the inherited method returns
immediately.
[Native delete request](https://github.com/XIVLegacy/xivl-client-structs/blob/8a8930c6da61d1ff8b3d442fe169396805394d23/docs/fade-actor-group-native-contract.md#widget-delete-override)

The tray's `openUseItemList` `root/proto6` PC2 (6773) reads the
named child. A nonnil result returns true at PC6 (6789). A nil result
reaches the open request at PC12 (6813). The shared
`getChildWidgetByWindowName` `root/proto46` calls the native child
count at PC1 (15473), then reads each one-based child at PC8 (15501)
and compares its window name at PC11 (15513). It returns the first
match or nil after exhaustion. Neither Lua lookup tests visibility.

If delivered, WidgetBase `_onFinalize` (`root/proto4`) first calls
its superclass at PC2 (2280). For a non-Desktop initialized widget it
requests `processWidgetDeleted(self)` at PC16 (2336), then requests
`processFinalize()` at PC18 (2344). ItemUseWidget binds no finalizer
override. Desktop connector `root/proto534` clears a nonnil root
cache entry only if it is the finalizing widget or its alive result
is other than exact true (PCs 5-25, 207077-207157). This code updates
the root cache. The tray reads the native child vector through its
own getter. The Lua close request and finalizer alone do not establish
completed removal or visual close timing.

Verify these LPBs against the installed carrier and payload pins in
[retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
Read their zero-based prototype PCs with `decode_lpb` and
`ChunkReader`. The observed instructions were checked without
executing the retail client.

### Selected item and self target

The standard `widget/ItemUseWidget.form` line 111 declares
`ListBox_ItemList`. Its template lines 27-28 issue
`UILuaCommands.Selection` with `SelectedIndex` and `IntData.Value0`
as two signed 32-bit arguments. The action omits CommandTarget and can
use the Selection event source. `main/f11` PCs 18-24 subscribe the
named list to Selection and Cancel at priority 5. For an admitted
ListBox release, input cell `0x0107219C` selects `0x0096ED00`. With
the handled byte clear, it maps the routed source through
`0x00960DE0`. A nonnegative result calls `0x0096EC00` at
`0x0096ED34`, requesting SelectedIndex at complete receiver
`+0x480` before raising Selection (id `0x3B`) from that ListBox.
The keyboard Operate path at `0x0096ED40` can issue
`Selector.SelectIndex` with one integer to the same ListBox. An
unhandled kind-1 SelectIndex request calls the same setter at
`0x0096EE40`. Actual hit, focus and event admission remain conditions.
[Command parameter and target rules](https://github.com/XIVLegacy/xivl-decomp/blob/bb704f191da2b02d7e9b46a1835209e5feb64d1a/docs/resource/sqwt-command-parameter-consumer.md)

ItemUseWidget's own Selection handler (`main/f21`, PCs 61-105) reads
the saved focus, listbox and index. It does not select a slot from the
two Selection arguments. The preceding hover or anchor branch
(PCs 24-59) can set those fields through `focusToIndex`. With the
catalog check passed, the selected package is 1 and the selected item
is saved index plus 1. Selection then performs the independent item
reads and mode decision below.

In the pinned client tables, `_item` row 3020001 column 0 is
`Normal/PotionItem`, `itemData` row 3020001 column 43 is 1, and
`xtx_itemName` row 3020001 column 5 is English Potion.
`ItemBaseClass.isUsable` (`itembaseclass_common.lua`, `main/f56`)
checks that column against zero. `PotionItem.canUseForRelation`
(`potionitem.lua`, `main/f1`, PCs 0-3) returns true, false, false.
The inherited base dead and live predicates (`main/f167/f168`)
return false and true. If the three lookups select these methods,
mode 2 supplies the player as the target to
`executeCharacterUseItem` (PC 198), with the existing package and
capacity guards. The helper's exact true result requests
`previousSequence`. Cancel and the standard `Button_Close` command
(form line 106) request the same sequence without using an item.
`main/f20` PCs 0-5 save the sort type and request direct close.
[Client table identities](https://github.com/XIVLegacy/xivl-client-data/blob/e34b3da2cfa4bd023f029eae9af31413ab63dbe8/manifests/tables.json)

The ready command is 21007. Its command-table column 29 is 10, and
the ItemCommand branch of `CharaBaseClass.getCommandName`
(`main/f17`, PCs 82-93) then supplies `commandDefault` when the
earlier dispatch branches do not select another name. The captured
`from_gridania_to_blackshroud.pcapng` lane 0, frame index 245,
subevent 22, property record 388, shows the corresponding command
actor in native slot 6. The 126-row EventStart owner census contains
no exact owner match for that actor. The named dispatch and local true
return do not establish a historical Potion request, consumption or
server result.
[Ready-command capture](https://github.com/XIVLegacy/xivl-client-structs/blob/8a8930c6da61d1ff8b3d442fe169396805394d23/manifests/command_slot_context.json#L1306-L1319)
[EventStart owner census](https://github.com/XIVLegacy/xivl-captures/blob/9c827fd1d84e12f7a462e6cd5234d874c0e886c9/studies/director-wire-identity/derived/event-role-candidates.csv)

Replay the named LPBs against the coverage and script manifests above.
Extract each original form or template basename with `xivl-cli
extract-resource --as sqwt` and verify with `verify-extraction --source`.
The native locators use the pinned PE32 `ffxivgame.exe` identified in the
[Button mouse source record](https://github.com/XIVLegacy/xivl-decomp/blob/bb704f191da2b02d7e9b46a1835209e5feb64d1a/docs/resource/sqwt-command-parameter-consumer.md#button-mouse-source).
Read the selected cells and functions with Ghidra CLI and verify the
branches against PE section bytes with LLVM 21.0.0.

| SQWT carrier under `client/sqwt/widget` | Bytes | Carrier SHA-256 |
|---|---:|---|
| `ItemListWidget.form` | 49304 | `65a8c82bc93664231778fe1b704b27254e03a759f4ec37fa23e6ae2f516a46be` |
| `ItemListWidget.tpl` | 16943 | `ba8b86dbf36558e6086721524833d17528be08b11bf72c062d0b76fd318de7d5` |
| `ItemSubWidget.form` | 4331 | `39f34b32d9fdeb1aa1d83cc3cc6085446f33a07b806ae9e0d5419a4ab4c017f1` |
| `ConsoleIconTrayWidget.form` | 11166 | `180b7d709e588ec86fccead327aec813d4baab5b41ead05d2610cf318e787a0d` |
| `ItemUseWidget.form` | 10627 | `35f88233e405f4fd6faa199f2bbd95106c224375091812c5fe7bf4d03390b7fd` |
| `ItemUseWidget.tpl` | 4215 | `a39516ada145873b894c306113f8bbf982e45ed3f36485f63b7cacde8ffa38e9` |

## Pointer controls and recast

The installed `widget/ItemUseWidget.form` (10627 bytes, SHA-256
`35f88233e405f4fd6faa199f2bbd95106c224375091812c5fe7bf4d03390b7fd`) and
`widget/ItemUseWidget.tpl` (4215 bytes, SHA-256
`a39516ada145873b894c306113f8bbf982e45ed3f36485f63b7cacde8ffa38e9`) declare
these pointer targets. Line numbers are those of the decoded markup.

| Control | Markup | Script reach |
|---|---|---|
| `ListBox_ItemList` rows | Form line 111, template lines 18 to 33. Row Button `TemplateButton_List` has no Command. | A release raises Selection. A hover raises MouseEnteredItem and a keyboard anchor raises AnchoredItem, each with the row index and the list number. |
| `Button_Close` | Form line 106. `Command=UILuaCommands.WidgetClose`, no CommandTarget, `Focusable=False`, `SqwtStyle=BTN_basis_winClose`, Help `@75001`. It sits in the `Label_ItemUseWindow` Grid, and the window template is `ControlTemplate_Window_WINBasisLight`, not the title template. | Init requests `setCancelCondition` and then `setCloseCondition`. The WidgetClose arm of `processUICommandEvent` tailcalls `previousSequence` (see [Cancel and reopening](#cancel-and-reopening)). |
| `Button_SortStatus` | Form line 105. `Command=UILuaCommands.Operate`, `CommandTarget={Binding ElementName=Button_SortStatus}`, `IsTabStop=False`, `SqwtStyle=BTN_null`. | Init requests `setConfirmCondition` on it. The Operate arm calls `changeSortType`, `updateSortType`, `indexToFocus`, `focusToIndex` and `displaySortType`, and returns true. It sends nothing to the server. |

The tray route to the window is `Button_ItemUse` of
`widget/ConsoleIconTrayWidget.form` line 40, see
[Ordinary item-use entry](#ordinary-item-use-entry).

### Row focus comes from the hover and anchor commands

The `MouseEnteredItem` and `AnchoredItem` arm of `processUICommandEvent` stores
the second integer as `work.listbox` and the first as `work.focus`, reads
`focusToIndex` into `work.index` when it is not negative, requests
`displayFocusedItemHelp` and returns false. The Selection arm reads
`work.focus` and `work.index` and ignores its two integers (see
[Selected item and self target](#selected-item-and-self-target)). A Selection
delivered for a row that no earlier hover or anchor command named therefore
uses the saved row, which starts at 0 (`init` writes `work.focus` 0).

The native side raises MouseEnteredItem only when MouseEnteredIndex changes,
and the ListBox release writes only SelectedIndex
([hover and anchor events](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/input/sqwt-pointer-route.md#hover-and-anchor-events-of-a-listbox)).
The consumer joins that remain INFERRED are stated there.

### Item recast in the scripts

`ItemBaseClass.getItemRecastTime` returns `getItemData(61)` and
`getItemRecastGroup` returns `getItemData(63)` (`item/itembaseclass_common.lua`,
LPB `1q5x/1q5x89r57y9rr_7vxxvw.le.lpb`). A byte search of every decoded LPB
under the installed `client/script` for the name `getItemRecastTime` finds the
definition and one other module, `widget/desktopwidget_itemdetail.lua` (LPB
`n1635q/65rzqvun1635q_1q5x65q91y.le.lpb`). Its `setItemToXml` and
`setFoodOrPotionItemBonus` write the result to the list property
`fpRecastTime`, the Recast Time line of the item help. The name
`getItemRecastGroup` occurs only in its definition. `ItemCommand.canFire` and
the base `canUse` read no recast (see
[item-use-command-flow.md](item-use-command-flow.md#itemcommand-and-base-item-eligibility)).
No decoded script searched presents an item recast timer or sweep after a use. A call
that builds its method name at run time would escape the byte search, and the
native layer was not traced.

## 27 behavior and result rows

| # | Method | Source window | Local contract and result width |
|---:|---|---|---|
| 0 | `init` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:11-198` | Builds local work._temp with 17 typed entries, assigns chosen/use/focus fields locally, reads desktopWidget.getConfigWork(desktopWidget,9), issues confirm/cancel/close/control/text/list/visibility requests, then delegates setInitialData(A1). Returns zero results. |
| 1 | `setInitialData` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:201-219` | Requests modal true, rebuilds the package list, assigns local listbox=1 and focus=0, then requests a window refresh. Returns zero results. |
| 2 | `getListPropertyName` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:222-228` | Returns the fixed string ItemList_Maker as one result. |
| 3 | `setButtonEvents` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:231-250` | Reads getControlProperty(A1, Command), then requests two command conditions: the read value and literal UILuaCommands.ButtonFocused. Returns zero results. |
| 4 | `updateWindowDisplay` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:253-360` | If work.updatecount ~= 0, returns exact false. Otherwise requests sort/list/detail/focus/help updates when the count is positive. It clamps work.focus only when focus is greater than count-1, calls focusToIndex, and assigns work.index only when that call returns at least zero; negative -1 therefore leaves an existing index unchanged before chosenPackage=1/chosenItem=index+1 and the useItem check. Empty paths request displayListEmptyMessage. Normal paths return zero results. |
| 5 | `setWindowFocus` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:363-383` | For a nonnil, nonempty control name requests logical focus; if Lua == reports desktopWidget._getKeyboardFocusedWidget() == self, requests keyboard focus on that control. Returns zero results. |
| 6 | `getListBoxName` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:386-392` | Returns the fixed string ListBox_ItemList as one result. |
| 7 | `getListBoxItemNum` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:395-406` | Gets the list property name then TAILCALLs getListPropertyCount with an open result width; no fixed local result count. |
| 8 | `getListBoxFocusNum` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:409-445` | Returns four zeros before reading FilteredCount when item count is exact 0. Otherwise it returns (FilteredCount,0,FilteredCount,local focus), where local focus becomes FilteredCount-1 only when FilteredCount < work.focus; work.focus itself is not assigned, so equality preserves the supplied focus. |
| 9 | `focusToIndex` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:448-476` | Returns one -1 when the returned count is exact 0 or A2 >= count. The method has no lower-bound test: with a positive count, A2=-1 is forwarded, requests FilteredIndex=A2, and TAILCALLs getControlProperty(..., Index) with open results. The dispatcher selection branch has a separate exact focus=-1 guard. |
| 10 | `indexToFocus` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:479-510` | When focus count and index are valid, counts list entries whose visibility is not exact string False and returns count-1; otherwise returns the initialized count-1 (-1). One fixed result. |
| 11 | `initListBox` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:513-548` | The guard is only list-box name ~= ""; a zero-result helper padded to nil therefore passes this guard. The entered path requests IntData.Value0=A1, literal `UILuaCommands.MouseEnteredItem`, `UILuaCommands.AnchoredItem`, and `UILuaCommands.Selection` conditions, and cancel. Returns zero results. |
| 12 | `resetListBox` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:551-582` | If count is exact 0 returns no values and makes no delete/update request; for a nonnegative integer count, the loop deletes count-1 down to 0, then requests updateListProperty. Lua numeric values are not coerced to integers: count=1.5 deletes index 0.5, not 0. Returns zero results. |
| 13 | `setItemToXml` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:585-733` | Resolves an item only when A3 and A4 are positive, otherwise returns one exact false on nil. The four requested getPlayerItemInPackage positions are icon (H2), stack flag (H3), stack text value (H4), and name text value (H1); missing results pad nil and excess results are discarded. It calls _getNameIndex(item) before icon, stack, name, and isUsable requests. Exact-true H3 requests stack text 225 with H4; other H3 values clear stack. Catalog 1000001 uses name text 3263 with H4; when H3 was exact true its prior stack text is then cleared, while other names use 3202 with H1 and name index (where -1 becomes 1). Exact-true isUsable requests row visibility true; other values request false. The successful rebuild path returns exact true. When updatecount>0, sorttype~=0, and (FilteredIndex==-1 or FilteredIndex<work.focus), it assigns local focusChange=true. |
| 14 | `setSortType` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:736-766` | Reads player; if A3 is nil reads _getItem(1,A2+1), otherwise keeps A3. A nil item exits with zero results; otherwise requests desktopWidget.setSortType(desktopWidget,A0,A1,A2,work.sorttype,item). |
| 15 | `updateSortType` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:769-793` | Loops over list rows, requests setSortType(listName,index-1) for each, then requests updateListProperty(listName). Returns zero results. |
| 16 | `getMoneyListIndex` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:796-928` | Returns the assigned one-result index for each explicitly mapped catalog id in the mapping below; excluded and unknown ids return exact -1. |
| 17 | `makeListFromPackage` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:931-1045` | Reads capacity through _getItemPackageCapacity(player,1), requests SourceFirstIndex=0 and SourceCount=capacity using two separate getListBoxName(self,1) reads whose returned names may differ; no hardcoded receiver control is assumed. With nil A2, each setItemToXml(self,1,outputRow,1,slot) advances outputRow only on exact true; for nonnegative integer old counts and output rows, when old count exceeds outputRow it deletes the stale suffix at count-1 down to outputRow, then requests updateListProperty. With nonnil A2, it calls _getItem(player,1,A2), refreshes through setItemToXml(self,1,A2-1,1,A2) when nonnil, or deletes count-1 (including -1) and updates when nil. Returns zero results. |
| 18 | `displayListEmptyMessage` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1048-1075` | Requests item-detail hiding, empty-text/list visibility, empty-label focus, and TextBlock_ItemHelp clearing. Returns zero results. |
| 19 | `displayFocusedItemHelp` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1078-1154` | No-ops on zero focus count or nil item; otherwise reads catalog id, rare/exclusive results and food/potion status, requests help/flag visibility, and on exact food/potion true requests desktop bonus then uses its first result for detail visibility; any non-exact-true food/potion result requests detail visibility false. Returns zero results. |
| 20 | `previousSequence` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1157-1169` | Requests saveSortType then desktopWidget.closeWidgetDirect(desktopWidget,self). Returns zero results. |
| 21 | `processUICommandEvent` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1172-1440` | Rejects editWidgetMode ~= 0 and updatecount > 0 with exact false. Literal `UILuaCommands.WidgetClose`, `UILuaCommands.Cancel`, `UILuaCommands.MouseEnteredItem`, `UILuaCommands.AnchoredItem`, `UILuaCommands.Selection`, and `UILuaCommands.Operate` drive the branches; close/cancel TAILCALL previousSequence. Hover/anchor takes the command from A3, uses A4 as focus and A5 as listbox, and rejects nil A5, nil A4, or A4<0 before requesting focus/index/help and returning false. Selection with exact focus=-1 returns zero with no call; other negative focus values proceed. It first compares focus with the first result of getListBoxFocusNum: an exact empty list can return zero before FilteredCount is read, while a nonempty path supplies the later FilteredCount result; catalog exact false also refreshes. Otherwise each of three _getItem(player,chosenPackage,chosenItem) reads is fresh and feeds relation(item1), dead(item2), live(item3) immediately; nil can fail before the next predicate. Modes use exact-true comparisons. Mode 2 assigns usePackage/useItem before capacity/free-space; it requests executeCharacterUseItem(desktopWidget,usePackage,useItem,player) only for usePackage==1, useItem>0, and capacity-free>=useItem, then calls previousSequence only when that helper result is exact true and always updates the window. Other modes request subtarget with exact command operands; after an exact-true result they request saveSortType first, then freshly read chosenPackage/chosenItem into usePackage/useItem. Operate requests sorting/focus/help and returns exact true; other normal paths return zero results. |
| 22 | `processSubTargetDecided` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1443-1486` | When A1 is nonnil, reads _getItemPackageCapacity(player,1) and _getItemPackageFreeSpace(player,1), each one result. Under usePackage==1, useItem>0 and available>=useItem, it requests executeCharacterUseItem(usePackage,useItem,A1) with discarded zero-result width. Always requests updateWindowDisplay; returns zero results. |
| 23 | `updatePlayerItem` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1489-1531` | A1==0 assigns local work.updatecount=A2 and returns. A1==1 refreshes the package and marks a local refresh; other A1 values only enter the shared decrement path. A positive updatecount decrements. Property update requires the A1==1 marker and resulting count==0, while window update requires resulting count==0 regardless of refresh marker. Returns zero results. |
| 24 | `displaySortType` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1534-1545` | Requests desktopWidget.displaySortType(desktopWidget,A1,self,Button_SortStatus). Returns zero results. |
| 25 | `changeSortType` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1548-1560` | Assigns local work.sorttype from the one returned desktopWidget.changeSortType(desktopWidget,work.sorttype) result. Returns zero results. |
| 26 | `saveSortType` | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1563-1573` | Requests desktopWidget.saveSortType(desktopWidget,work.sorttype). Returns zero results. |

## 27 CALL and result-width rows

Each row records consequential receiver and fixed argument prefixes. `->open` is a CALL/TAILCALL with C=0 that forwards the live result prefix; `->0`, `->1`, `->3`, and `->4` are fixed requested widths. Fixed widths pad missing callee results with nil and discard excess results; zero-result requests still have their local assignments. Literal `UILuaCommands.*` values are strings, not global enum lookups.

| # | Method | Consequential CALL prefix and result width |
|---:|---|---|
| 0 | `init` | p0 PC88@1446 `getConfigWork(desktopWidget,9)->1`; p0 PC96@1478 `displaySortType(self,work.sorttype)->0`; p0 PC135@1634 `setInitialData(self,A1)->0`; setup requests all fixed zero-result. |
| 1 | `setInitialData` | `setModal(self,true)->0`; `makeListFromPackage(self)->0`; `updateWindowDisplay(self)->0`. |
| 2 | `getListPropertyName` | no CALL; fixed one-result string. |
| 3 | `setButtonEvents` | `getControlProperty(self,A1,"Command")->1`; `setControlCommandCondition(self,A1,readValue)->0`; `setControlCommandCondition(self,A1,"UILuaCommands.ButtonFocused")->0`. |
| 4 | `updateWindowDisplay` | `getListBoxFocusNum(self,work.listbox)->4`; selected path clamps work.focus only when greater than count-1, then `focusToIndex(self,work.listbox,work.focus)->1` and assigns work.index only for a returned index >=0; it requests `setFocusedIndex(self,listName,work.focus)->0`, `setWindowFocus(self,listName)->0`, `displayFocusedItemHelp(self)->0`, then assigns chosenPackage=1/chosenItem=index+1 and updates useItem. Negative -1 can leave an existing index. Empty path requests `displayListEmptyMessage(self)->0`; normal result is zero, update guard returns one exact false. |
| 5 | `setWindowFocus` | `setLogicalFocus(self,A1)->0`; `_getKeyboardFocusedWidget(desktopWidget)->1`; conditional `setKeyboardFocusedControl(self,A1)->0`. |
| 6 | `getListBoxName` | no CALL; fixed one-result string. |
| 7 | `getListBoxItemNum` | p7 PC3@4135 `getListPropertyName(self,A1)->open`; p7 PC4@4139 TAILCALL `getListPropertyCount(self,<all getListPropertyName results>)->open` (B=0/C=0 forwards the full dynamic prefix, including self, rather than an empty argument tuple). |
| 8 | `getListBoxFocusNum` | `getListBoxItemNum(self,A1)->1`; `getListPropertyName(self,A1)->1`; exact count 0 returns four zeros before `getControlProperty`; otherwise `getControlProperty(self,listName,"FilteredCount")->1` feeds a local fourth result that clamps only when FilteredCount<work.focus, without assigning work.focus. Fixed return is `(FilteredCount,0,FilteredCount,localFocus)`. |
| 9 | `focusToIndex` | `getListPropertyName(self,A1)->1`; `getListBoxFocusNum(self,A1)->1`; exact count 0 or A2>=count returns one exact -1 with no setter; this method has no lower-bound test, so with positive count A2=-1 requests `setControlProperty(self,listName,"FilteredIndex",A2)->0` then TAILCALLs `getControlProperty(self,listName,"Index")->open`. The dispatcher selection focus=-1 guard is separate. |
| 10 | `indexToFocus` | `getListPropertyName(self,A1)->1`; `getListBoxFocusNum(self,A1)->1`; each row `getListProperty(self,listName,row,"visibility")->1`; returns one focus index or -1. |
| 11 | `initListBox` | `getListBoxName(self,A1)->1`; the only guard is name~="", so nil from a zero-result padded helper passes; entered property/command/cancel requests use fixed literals `IntData.Value0`, `UILuaCommands.MouseEnteredItem`, `UILuaCommands.AnchoredItem`, `UILuaCommands.Selection`, each zero-result. |
| 12 | `resetListBox` | `getListBoxItemNum(self,A1)->1`; `getListPropertyName(self,A1)->1`; for a nonnegative integer count deletes indices count-1 down to 0 then requests `updateListProperty(self,listName)->0`; exact zero returns with no delete/update. Lua numeric values are not coerced to integers: count=1.5 deletes index 0.5, not 0, then updates. |
| 13 | `setItemToXml` | `getListPropertyName(self,A1)->1`; `_getMyPlayer(worldMaster)->1`; conditional `_getItem(player,A3,A4)->1`; nil item returns one exact false; `getPlayerItemInPackage(desktopWidget,A3,A4)->4` maps positional H2=icon,H3=stack flag,H4=stack text,H1=name text with fixed-width nil padding/truncation; `_getNameIndex(item)->1` runs before icon, stack, name, and isUsable requests; icon is set, then exact-true H3 requests `setListText(self,listName,A2,"stack",225,H4)->0`, otherwise clears stack; when H1==1000001, `setListText(self,listName,A2,"name",3263,H4)->0` is followed by `setListProperty(self,listName,A2,"stack","")->0` at PC71 regardless of H3; the earlier stack request remains conditional on exact-true H3; other names use 3202,H1,nameIndex; exact-true `isUsable(item)` requests visibility true, other values false; `setSortType(self,listName,A2,item)->0`; success returns one exact true. |
| 14 | `setSortType` | `_getMyPlayer(worldMaster)->1`; when A3 is nil `_getItem(player,1,A2+1)->1`; nil item has zero results; otherwise `desktopWidget.setSortType(desktopWidget,self,listName,A2,work.sorttype,item)->0`. |
| 15 | `updateSortType` | `getListPropertyName(self)->1`; `getListBoxItemNum(self,1)->1`; each row `setSortType(self,listName,row)->0`; `updateListProperty(self,listName)->0`. |
| 16 | `getMoneyListIndex` | no CALL; fixed one-result mapping or -1. |
| 17 | `makeListFromPackage` | `_getMyPlayer(worldMaster)->1`; `_getItemPackageCapacity(player,1)->1`; separate `getListBoxName(self,1)->1` calls at p17 PC12@7995 and PC19@8023 supply SourceFirstIndex and SourceCount property receivers independently; the returned names may differ and no hardcoded receiver control is assumed. Nil A2 loops `setItemToXml(self,1,outputRow,1,slot)->1`, advances outputRow only on exact true, deletes stale indices oldCount-1 down to outputRow for nonnegative integer counts, and updates; nonnil A2 reads `_getItem(player,1,A2)->1`, refreshes with `setItemToXml(self,1,A2-1,1,A2)->0` or deletes `(count-1)` including -1 then updates; zero results. |
| 18 | `displayListEmptyMessage` | fixed UI requests `setHidden`, `setVisibility`, `setWindowFocus`, and `setText`, all zero-result with literal control names. |
| 19 | `displayFocusedItemHelp` | `getListBoxFocusNum(self,work.listbox)->1`; `_getMyPlayer(worldMaster)->1`; `_getItem(player,1,work.index+1)->1`; `_getCatalogID(item)->1`; `isRareItem(item)->open` feeds `setVisibility(self,"Grid_ItemRare",<all isRareItem results>)->0` and `isExclusiveItem(item)->open` feeds `setVisibility(self,"Grid_ItemTrade",<all isExclusiveItem results>)->0`; `isFoodOrPotion(item)->1`; exact true requests `setFoodOrPotionItemBonus(desktopWidget,self,self,item,"",0)->1` and uses its first result for detail visibility, otherwise requests detail visibility false. |
| 20 | `previousSequence` | `saveSortType(self)->0`; `closeWidgetDirect(desktopWidget,self)->0`. |
| 21 | `processUICommandEvent` | the command is A3; literal `UILuaCommands.WidgetClose`, `UILuaCommands.Cancel`, `UILuaCommands.MouseEnteredItem`, `UILuaCommands.AnchoredItem`, `UILuaCommands.Selection`, and `UILuaCommands.Operate` drive the branches; close/cancel TAILCALL `previousSequence(self)->open`; hover uses A4 focus/A5 listbox and rejects nil A5, nil A4, or A4<0, then requests `getListPropertyName(self,work.listbox)->1`, `focusToIndex(self,work.listbox,work.focus)->1`, `displayFocusedItemHelp(self)->0` and returns one exact false. Selection exact focus=-1 returns zero with no call; other negative focus proceeds. It compares focus with the first `getListBoxFocusNum` result: an exact empty-list result can be zero before a FilteredCount read, while a nonempty path supplies a later FilteredCount result; only focus>=that returned count or catalog exact false TAILCALL `updateWindowDisplay(self)->open`. Fresh reads interleave `_getItem(player,chosenPackage,chosenItem)->1` x3 with `canUseForRelation(item1)->3`, `canUseForDeadTarget(item2)->1`, `canUseForLiveTarget(item3)->1`. Mode 2 assigns usePackage/useItem first, then requests capacity/free-space `(player,1)` and conditionally `executeCharacterUseItem(desktopWidget,usePackage,useItem,player)->1`; `previousSequence(self)->0` follows only exact true and `updateWindowDisplay(self)->0` always follows. Other modes request `requestSelectSubTarget(self,mode,false,false,true)->1`; after exact true they request `saveSortType(self)->0` first, then freshly read chosenPackage/chosenItem into use fields; operate requests `changeSortType(self)->0`, `updateSortType(self)->0`, index/focus/help requests and returns exact true; direct/target normal paths return zero. |
| 22 | `processSubTargetDecided` | nonnil A1 reads `_getMyPlayer(worldMaster)->1`, `_getItemPackageCapacity(player,1)->1`, and `_getItemPackageFreeSpace(player,1)->1`; guarded `executeCharacterUseItem(desktopWidget,usePackage,useItem,A1)->0` has fixed discarded zero-result width; `updateWindowDisplay(self)->0` always follows. |
| 23 | `updatePlayerItem` | A1=1 requests `makeListFromPackage(self,A1,A2)->0`; after decrement, property refresh requires the local A1==1 marker and count==0, then p23 PC32@12315 `getListPropertyName(self,1)->open` supplies p23 PC33@12319 `updateListProperty(self,<all getListPropertyName results>)->0` (B=0/C=1). Any A1 with resulting count==0 requests `updateWindowDisplay(self)->0`; A1==0 returns early after local assignment. |
| 24 | `displaySortType` | `displaySortType(desktopWidget,A1,self,"Button_SortStatus")->0`. |
| 25 | `changeSortType` | `desktopWidget.changeSortType(desktopWidget,work.sorttype)->1`; assigns that one helper result to local `work.sorttype`; zero local results. |
| 26 | `saveSortType` | `saveSortType(desktopWidget,work.sorttype)->0`. |

## Predicate, setup, and mapping evidence

| Local fact | Public source locator | Original instruction evidence |
|---|---|---|
| Class setup is observed as local attempts only | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:2-8,198-1573` | root PC2@40 `require("/Widget/WidgetBaseClass")`; root PC6@56 `_defineClass("ItemUseWidget","WidgetBaseClass")`; root SETTABLE closure assignments at PCs 9,12,...,87 / offsets 68,80,...,380. These do not prove installation, dispatch, or lifetime. |
| Update/focus guards | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:253-315,409-476` | p4 PC2@2973 exact `work.updatecount == 0`; p4 PC18@3037 is the positive-count LT guard. Its `focusToIndex` CALL is p4 PC49@3161, followed by LE PC50@3165 comparing 0<=R6 and selected index SETTABLE PC53@3177; a negative returned -1 therefore preserves a prior index. p8 PC6@4266 exact count == 0 returns four zeros before FilteredCount, PC21@4326 clamps only local fourth result when FilteredCount<work.focus; p9 PC6@4556 zero-count and PC8@4564 A2>=count guards have no lower-bound test, so with positive count A2=-1 forwards. |
| Item row admission and usability | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:601-611,618-679,681-730` | p13 PC8@5725 strict `0 < A3`; PC10@5733 strict `0 < A4`; PC17@5761 item == nil returns one false; PC25@5793 requests four helper positions; PC31@5817 `_getNameIndex(item)` precedes icon/stack/name/isUsable requests; H3 exact true reaches stack text PC49@5889 with 225,H4, else clears stack PC56@5917; special name PC65@5953 uses H4, then PC71@5977 requests `setListProperty(self,listName,A2,"stack","")->0` regardless of H3; PC83@6025 `isUsable(item) == true` reaches visibility true PC89@6049, else false PC95@6073; PC125@6193 returns one true; source lines 705-725 start focusChange only after updatecount/sorttype and (FilteredIndex==-1 or FilteredIndex<work.focus). |
| Selection reads and mode predicate | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1275-1329` | p21 PC110@10167, PC118@10199, PC126@10231 independently read chosenPackage/chosenItem; relation PC112@10175 requests 3 results from item1, dead PC120@10207 requests 1 from item2, live PC128@10239 requests 1 from item3. Nil member access can fail at PC119 before normal completion. Dead compare starts PC129@10243; relation compare chain spans PCs 133,135,137,143,149,151,157 / offsets 10259,10267,10275,10299,10323,10331,10355; every branch tests exact true. |
| Direct and subtarget capacity guards | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1330-1399,1445-1483` | p21 mode-2 SETTABLE assignments PC167@10395/PC171@10411 precede `_getItemPackageCapacity(player,1)->1` PC174@10423 and `_getItemPackageFreeSpace(player,1)->1` PC177@10435, subtraction PC178@10439, exact guards PCs 181@10451,185@10467,189@10483, execute PC198@10519 and exact-true PC199@10523; p22 A1 nil PC0@11782, package/item/available guards PCs 14@11838,18@11854,22@11870, execute PC31@11906 with C=1 and `(desktopWidget,usePackage,useItem,A1)` prefix. The bounded failing mode-2 fixture separately asserted the pre-guard writes and player capacity/free-space operands with no execute; it does not assert write/call interleaving. |
| Package rebuild and update conditions | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:945-1040,1492-1527` | p17 separate `getListBoxName(self,1)->1` calls PC12@7995 and PC19@8023 feed SourceFirstIndex and SourceCount; their returned names may differ and no hardcoded receiver control is assumed. PC42@8115 is the setItemToXml setter CALL; PC43@8119 tests its exact-true result and PC45@8127 advances the output row. For nonnegative integer old counts, stale PC57@8175 is the deleteListProperty call; PC61@8191 is the updateListProperty call. Refresh PC77@8255 uses `(self,1,A2-1,1,A2)`, and nil delete/update PCs 85@8287/88@8299 use count-1 including -1. p23 source lines 1504-1527 decrement first, require the A1==1 marker for property update at lines 1515-1523, and request window update at lines 1525-1527 for any resulting zero count. |
| Money catalog mapping | `xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:796-925` | p16 ID compares run from PC1@7161 through PC121@7641; excluded branches return -1 at PCs 34@7293,40@7317,46@7341,52@7365,68@7429; unknown final return is PC127@7665. Mapping: `1000001->1`, `1000102->2`, `1000101->3`, `1000103->4`, `1000107->5`, `1000106->6`, `1000111->11`, `1000110->12`, `1000113->14`, `1000114->15`, `1000115->16`, `1000116->17`, `1000117->18`, `1000118->19`, `1000119->20`, `1000120->21`, `1000121->22`, `1000122->23`, `1000123->24`; excluded `1000104`, `1000108`, `1000109`, `1000105`, `1000112` and unknown IDs return -1. |

## Target mode mapping

The branch uses the dead result first, then the three relation results in order. Every table cell is an exact-true test; false, nil, 0, and other Lua-truthy values are all non-exact-true. The live-target result is freshly read but is not part of this decision.

| Dead predicate | Relation triple exactness | Selected mode or path |
|---|---|---|
| true | any | mode 8 |
| not exact true | true, true, true | mode 101 |
| not exact true | true, true, false | mode 3 |
| not exact true | true, false, true | mode 4 |
| not exact true | true, false, false | mode 2 (direct-use guard path) |
| not exact true | false, true, true | mode 6 |
| not exact true | false, true, false | mode 5 |
| not exact true | false, false, true | mode 7 |
| not exact true | false, false, false | bare zero-result return; no target request |

`xivl-client-scripts:lua/scripts/widget/itemusewidget.lua:1305-1328` maps to p21 PC129@10243 through PC161@10371; mode dispatch compares at p21 PC162@10375. The retained 56 fixtures do not claim request operands from boolean branches; bounded assertions record literal request modes 3,4,5,6,7,8,101 and direct mode-2 guard operands. No fixture claim covers every native value.

## Fixture coverage and limits

- The executable original-instruction harness ran 56 retained fixture cases with zero errors, including every root method, meaningful empty/selection/target/cancel/false/nil/zero/update path, direct execute true/false, and known/unknown money mapping. It also ran 18 separately labeled review probes: 17 normal passes and one expected nil-member failure, covering equal/negative focus, mode-2 writes/guards, mutating save ordering, interleaved fresh reads, fixed-width padding/truncation, rebuild/delete/refresh tuples, reset count<1, zero-result assignment, and window-only update. These probes do not claim unexecuted branches or native completion.
- Fresh `_getItem` reads and helper predicates were kept interleaved and independent. Lua truthiness was used: only nil and false are false; 0 and the empty string are true. Equality follows Lua value rules and can invoke a shared `__eq` metamethod for table operands; no such native metamethod was admitted here. String ordering is supported by the evaluator, while unsupported arithmetic/concat coercions raise an explicit opaque-model error rather than supplying a guessed result.
- UI, focus, child, close, sort and subtarget calls are request boundaries conditional on actual binding and normal completion. The local body does not establish rendering, storage/readback, accepted use, consumption, cooldown, item effect, inventory mutation, settlement, server behavior, native result types or historical invocation.
- `_temp`, class/base literals, SETTABLE writes and `UILuaCommands.*` strings are local evidence only. The root setup attempts do not establish registration. Unexecuted metamethods, callable objects, coercive native arithmetic, and native side effects remain opaque.
