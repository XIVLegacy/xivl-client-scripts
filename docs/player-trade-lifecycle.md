# Player trade lifecycle

The retail 1.23b Lua corpus separates a player-trade invitation, the trade
window's local edit loop, synchronized trading-item presentation, and the
commands that carry UI replies. The scripts establish client ordering and
arguments. They do not establish server validation, inventory locking,
ownership transfer, persistence, or atomic completion policy.

## Invitation and confirmation

Static system command 24217 is `TradeOfferCommand`, 24218 is
`TradeExecuteCommand`, 24230 is `TradeOfferCancelCommand`, and 24305 is
`ConfirmTradeCommand`. The command identities come from
`xivl-client-data:manifests/staticactor_class_paths.json`.

`TradeOfferCommand.canFire` and `TradeOfferCancelCommand.canFire` have the same
client preconditions: the source is MyPlayer, a target exists and is alive,
both actors are living, and the source is not in active mode. These checks are
UI command availability, not authoritative trade eligibility.

Trade relation group 50002 synchronizes `host` and `variableCommand` through
work bindings 200001 and 200002. A non-host member exposes the synchronized
command variation and host display name through
`PlayerBaseClass.getConfirmTradeCommandVariation`. The console tray displays
that invitation and opens ask-widget mode 4. `ConfirmTradeCommand.canFire`
compares its argument directly with the synchronized variation, with no nil
guard; two nil values also compare equal. Its separate `isEnabled` method
requires the current variation to be in 30000-39999, and its recovered `fire`
method returns false. Therefore this corpus proves the invitation presentation
and comparison, but not the native command dispatch or the server response
that creates or removes the trade relation.

The same console tray exposes command 24230 while a target is in the
during-offer state and command 24217 when the target is offerable. Those target
predicates and the command labels are presentation gates, not proof of a
server-side invitation state machine.

### Inactive invitation variation

STATIC. `TradeRelationGroup.getCommandVariation` prototype 2, PCs 0-6,
returns nil when its bound `work._globalTemp.variableCommand` value is 0.
Otherwise it scans the group positions for the synchronized host and
returns the variation and that member's localized display name
(PCs 7-29). `TradeRelationGroup._onUpdateWork` prototype 3 calls the
superclass first and refreshes the Desktop Trade confirmation on
`_init` or the `work` / `confirmGroupCommand` tag (PCs 0-18).

The invitation lookup and [item detail actor lookup](#item-detail-actor-name)
read separate parts of the same group. A bound variation of 0 suppresses
the invitation even while a client-visible group has live members. The
script branches leave the acceptance packet order unknown. The retained
54-capture corpus contains 365 decoded group headers, with zero headers
of type 50002. [Group header census](https://github.com/XIVLegacy/xivl-captures/blob/de74f5196b54404183000d3ba60d08d3470d7c8f/studies/group-combat-wire-contracts/derived/group-headers.csv)

Evidence: `lua/scripts/command/system/tradeoffercommand.lua`,
`lua/scripts/command/system/tradeoffercancelcommand.lua`,
`lua/scripts/command/system/confirmtradecommand.lua`,
`lua/scripts/chara/player/playerbaseclass_cliprog.lua`,
`lua/scripts/group/relationgroup/traderelationgroup.lua`, and
`lua/scripts/widget/consoleicontraywidget.lua`.

## Tray command boundary

`TradeExecuteCommand` cannot be fired as an ordinary client-selected command.
Its named methods instead bridge the native system-command runtime to the
desktop widget:

| Callback | Client effect |
|---|---|
| `processTradeCommandOpenTray` | Opens modal `TradeWidget` in desktop slot 4 and waits for creation. |
| `processUpdateTradeCommandTrayData` | Polls one completed widget operation and decodes the recovered arguments. |
| `processTradeCommandReply` | Converts a reply string into one widget notice code. |
| `processTradeCommandCloseTray` | Requests closure of `TradeWidget`. |

The address-confirmed native route joins static actors 24217 and 24230 to the
generic c2s `0x012D` EventStart path. Preserved captures contain 126 `0x012D`
subpackets of 216 bytes: a 200-byte body, including a 16-byte game-message
prefix and 184-byte application payload. This is a bounded command-start join;
no trade-specific field layout is recovered.

The native event-function route joins static actor 24218 to generic s2c
`0x0130` RunEventFunction. The function name and Lua arguments are selected at
runtime. Preserved captures contain 200 `0x0130` subpackets of 176 bytes, with
a 160-byte body and 144-byte application payload. This directly bounds the
server-to-client callback carrier; no fixed trade payload or sequence is
assigned.

Generic c2s `0x012E` EventUpdate is an address-confirmed event route and appears
200 times in the retained corpus as 120-byte subpackets with a 104-byte body.
No direct evidence maps the widget operations below to `0x012E`, however, so
it remains only a candidate outgoing carrier. The update callback is the last
recovered Lua boundary for an outgoing edit, and the reply callback is the
first recovered Lua boundary for an incoming result.

Evidence: `lua/scripts/command/system/tradeexecutecommand.lua`,
`lua/scripts/widget/desktopwidget_connector.lua`,
`xivl-client-structs:manifests/trade_message_routing.json`,
`xivl-opcodes:opcodes.json`, and
`xivl-captures:derived/observations.json`.

## Local offer editing

`TradeWidget` presents four destination slots 1-4 and four local source slots
5-8. Each slot stores three local UI values in `IntData.Value0..2`.
`TradeEditWidget` supplies item or gil selections, while `TradeWidget` records
the pending operation in temporary work.

The installed normal and SD Trade forms declare `UILuaCommands.ChooseSlot`
on `Button_Slot_5` through `Button_Slot_8`. The buttons have
`IsTabStop=False`, and their content holds the tab stop
`Label_HoverEffect_N`. During initialization the script subscribes each
source control to the command, sets its `CommandParameter` to the slot index
5 through 8, and writes `-1` to `IntData.Value0` for an empty slot. The
conditional native focus path for these labels is recorded in
[xivl-decomp's button focus study](https://github.com/XIVLegacy/xivl-decomp/blob/f79c5b40b09de551209f732f9f28177ed5ecf072/docs/input/sqwt-button-local-focus-flags.md#a1).

`TradeWidget.processUICommandDefault` checks that
`desktopWidget:checkKeyboardFocused(self)` succeeds before handling
`ChooseSlot`. The handler also requires edit mode 0, operation `-1`, an
unfixed source, no choice or reservation in progress, and a nonpositive
clear counter. The integer in R4 becomes `chosenSlot` and
`openItemListWindow` uses it to read the slot. An empty slot calls
`TradeEditWidget.openItemList`. An occupied slot calls
`removeItemOperate`. Both branches set the child modal and ask the desktop
to focus it. A missing child skips those calls.

The parent precreates the `TradeEditWidget` child. Its script
`getFormName` returns `SubItemListWidget`. Opening the item list
sets edit mode 1 and list selection step 1. This stage displays the
inventory list. Selecting an item and confirming its quantity are
separate actions.

The script contracts come from the English retail LPBs identified in
[retail Lua coverage](../manifests/retail_lua_coverage.json). The wrapper
and decoded hashes match. Pinned unluac disassembly locates the source
slot setup in `TradeWidget` prototype 0 (source parameter at PC 232,
child creation at PCs 311-316), the focus check and chosen slot write in
prototype 21 (PCs 19 and 59), and the child calls in prototype 3
(PCs 14-29). `TradeEditWidget` prototype 0 names the form and prototype 51
opens its item list. The initial native focus recipient and the chosen
point's native hit remain runtime conditions.

The stable `TradeWidget.getAskResult` result map is:

| Operation | UI source | Returned arguments after the operation code |
|---:|---|---|
| 1 | Remove the locally reserved source slot | source slot index 1-4 |
| 2 | Clear all local source slots | 0 |
| 3 | Add an inventory item | source slot index, package, item index, stack |
| 4 | Add gil through temporary package 100 | source slot index, package 100, item index, stack |
| 11 | Cancel trade | none; trailing values are nil |
| 12 | Mark the local offer fixed/ready | none; trailing values are nil |
| 13 | Return to editing | none; trailing values are nil |

Confirming the item stages `chosenPackage`, `chosenItem`, and
`chosenStack`, then copies `chosenSlot` into `reservedSlot`. Gil selection
uses the first empty local source slot and operation 4. The widget rejects
another slot edit while `reservedSlot` is nonzero. The reservation is local
UI work. Inventory lock authority remains separate.

The retail bytecode preserves the complete operation 3/4 tuple across
`DesktopWidget.checkReplyTradeWidget`. Its ready path returns `true` followed
by all five `TradeWidget.getAskResult` values. The command callback receives
ready, operation, slot, package, item index, and stack. The two-result capture
and three-value return in the canonical decompiled connector are a decompiler
defect. The [retail return-arity finding](#retail-return-arity) establishes this
boundary directly from instructions and registers.

The widget does not immediately install the selected item into its own slot
model. The polling path exposes the full operation at the native command boundary.
A later trading-item callback obtains the synchronized item
with `_getTradingItem` and updates either the local source presentation or the
other player's destination presentation. A nil item clears the displayed
slot. The local callback also clears `reservedSlot` when the corresponding
slot update arrives.

Catalog ID 1000001 is rendered as gil. The widget calculates the displayed gil
totals from synchronized slot items and uses `_isTrading` for the displayed
stack quantity. This presentation does not establish a currency debit or
credit.

Evidence: `lua/scripts/widget/tradewidget.lua`,
`lua/scripts/widget/tradeeditwidget.lua`,
`lua/scripts/widget/desktopwidget_connector.lua`, and
`lua/scripts/command/system/tradeexecutecommand.lua`.

### Clear a local offer

STATIC. The normal and SD Trade forms declare `Button_Clear` in row 1
of the source grid at decoded lines 113 and 138. It selects
`UILuaCommands.Operate`, the ButtonHelp template and `BTN_basis_light`.
`TradeWidget.init` prototype 0, PCs 284-286, registers the button
through `setButtonEvents`. The common `setConfirmCondition` helper in
prototype 56, PCs 0-4, supplies Operate and condition priority 5.

`TradeWidget.processUICommandOperate` prototype 19, PCs 0-38, declines
Clear for a finished Trade, nonzero edit mode, a staged operation,
a reserved slot, a fixed local offer, an active chooser or a pending
clear. PCs 39-51 count empty local slots 5-8. If any slot is occupied,
the branch stages operation 2 and sets `clearcount` to four minus the
empty count.

The command poll takes operation 2 and slot 0 from
`TradeWidget.getAskResult` at prototype 31, PCs 16-27. The stock local
item update in prototype 28, PCs 239-250, clears the published slot
and decrements a positive `clearcount`. The local button alone stages
the request. The slot contents change when the item publication arrives.

### Withdraw one offered slot

STATIC. `TradeWidget.openItemListWindow` prototype 3 reads the chosen
slot with `getSlotData`. A value other than -1 takes the occupied branch,
which calls the child's `removeItemOperate` with the chosen slot (PC 16).
The prototype then sets the child modal and asks the desktop to focus it
(PCs 20-24).

`TradeEditWidget.removeItemOperate` prototype 53, PCs 0-34, writes list box
8, the slot as index, edit mode 3 and list step 2. It sets the content of
`Button_EditCommand` and the title text to row 3319, repaints, enables
`Button_EditCommand`, focuses it and shows grids 3 and 8.

`TradeEditWidget.processUICommandOperate` prototype 34 takes the
`Button_EditCommand` branch at PC 34. Edit mode 3 (PCs 37-40) calls
`removeItem` and skips `setMoney` and `setItem`. PCs 54-56 then call
`selectedBorder` and `gotoParent`. `removeItem` prototype 46, PCs 0-8, calls
the parent's `clearSlot` and clears `moneyEdit`. `gotoParent` prototype 43
releases the child modal, calls the parent's `displaySlotItemHelp` and
focuses the parent.

`TradeWidget.clearSlot` prototype 24, PCs 0-21, returns when the trade
finished. Otherwise it stages operation 1, focuses the chosen slot button
and copies the chosen slot into `reservedSlot` and `focusedSlot`. The poll
takes operation 1 through `TradeWidget.getAskResult` prototype 31, PCs 0-14.
That branch returns the operation, `reservedSlot` minus 4 and three nils,
and clears `reservedSlot` and the pending result. The slot contents change
when the item publication arrives, as for operation 2. The local item update
clears `reservedSlot` for the published slot.

The mode-3 `Button_EditBack` Operate branch also reaches `backtoParent`.
In `TradeEditWidget.processUICommandOperate`, prototype 34 tests the sender
at PC 12 and the edit mode at PCs 16 and 20. Mode 3 skips the mode-2 help
request and tail-calls `backtoParent` at PC 27. With the parent present,
prototype 44 PCs 18-31 release the child's modal state, request parent
`doNothing` and `displaySlotItemHelp`, request focus on that parent and clear
the child's `moneyEdit`. This branch makes no `removeItem` request. The
isolated Lua 5.1 replay of the installed bytecode observed those four calls
in that order and a zero-value return when the saved sort value matched.
[Installed TradeEdit script identity](../manifests/retail_lua_coverage.json).

Escape in mode 3 clears the common timer and calls `backtoParent`
(`processUICommandCancel`, prototype 35, PCs 8-17). The ChooseSlot handler admits an
occupied slot and an empty slot by the same checks (see
[Local offer editing](#local-offer-editing)). The native hit on an occupied
slot is INFERRED to reach `Label_HoverEffect_N`, because the markup declares
it as the last hit testable child of the Button regardless of slot data. The
server's removal of the reservation and the settlement stay open.

### Inventory row selection and Back

STATIC. The selected `SubItemListWidget` form imports
`widget/ItemListWidget.tpl`. Its first inventory list is
`TabControl_ItemList` / `TabItem_1` / `Grid_TabItem_1` /
`ListBox_TabItem_1`. The list selects `ControlTemplate_ListBox` and
`DataTemplate_ItemList`, reads `/TabItem_1` from `XmlData_TabItem_1`,
and has height 200. The selected ListBox template owns the Selection producer. The row's
`TemplateButton_List` attributes omit Command.

The template's Selection EventTrigger emits `UILuaCommands.Selection`
with exactly two Int cells. They read the receiving ListBox's
`SelectedIndex` and `IntData.Value0`, in that order. `initListBox(n)`
writes `n` to the latter property and subscribes the named list to
Selection. Initialization includes list 1 and seeds `work.focus` to 0.
`getSelectedTab` adds 1 to `TabControl_ItemList`'s selected index.
`openItemList` retains that resulting list when nonzero and otherwise
uses 1. It sets edit mode 1 and list selection step 1. The current tab determines the list on each open.

`processUICommandSelection` returns when
`desktopWidget:checkKeyboardFocused(self)` is exactly false. Otherwise
it stores the two received values as `work.focus` and `work.listbox`,
sets selection step 2, and calls `updateWindowDisplay(true)`. That call
runs `updateListFocus`. For the first inventory list, the package is 1.
`focusToIndex` resolves the focus coordinate through the data maker.
It writes `FilteredIndex` and reads `Index`. The chosen inventory
item is that source index plus 1. Thus a current first displayed row
with source index 0 yields focus 0, list 1, package 1, item 1.

This transition updates the selected item's display and focus.
The add-item operation has a separate handler. In edit mode 1,
`Button_EditBack` receives Operate and calls `previousSequence`.
At selection step 2 that method restores step 1, updates the window and
selected border, and returns true. In edit mode 1, Cancel from `CustomControl_NumberInput` or
`CustomControl_NumberInput_Gil` focuses `Button_EditBack` and retains the
current step. Other Cancel sources call `previousSequence`. A later Back at step 1 returns to
the parent through the separate local owner/focus path.

The shared native ListBox preview release calls the receiver-local source
lookup `0x00960DE0`. A nonnegative row enters `0x0096EC00(index, 0, 1)`
at `0x0096ED34` only after the base handler and clear handled-byte test.
That selector call writes SelectedIndex, then raises Selection for a
requested index other than -1. An equal index request can still raise Selection. The [native selector study](https://github.com/XIVLegacy/xivl-decomp/blob/4b71eeb3e85d710bc1d5af7036fd84c3870dd48d/docs/resource/sqwt-combobox-dropdown.md#named-left-button-release)
records those predicates. A physical hit, current focus and attachment
of a particular Trade row remain runtime conditions.

The original LPB is `n1635q/qs965561qn1635q.le.lpb`, identified by the
`widget/tradeeditwidget.lua` row in the retail Lua coverage manifest.
The following bytecode PCs are zero based. Prototype 1 initializes
focus at PC 181 and lists at PCs 267-284. Prototype 18 writes the list
identity at PCs 5-9 and subscribes Selection at PCs 18-21.
Prototype 37 checks focus at PCs 0-6 and updates the selection at
PCs 7-15. Prototype 6 calls `updateListFocus` at PCs 47-49.
Prototype 7 translates focus at PCs 79-88 and chooses package/item at
PCs 109-127. Prototype 16 reads the source index and prototype 20 maps
list 1 to package 1. Prototype 34 reaches Back at PCs 12-32. Prototype 35
separates numeric-editor Cancel at PCs 0-7 from normal Cancel at
PCs 19-21. Prototype 32 implements step-2 Back at PCs 14-23.
The installed template's decoded element lines 7-43 hold the row,
64-82 hold its ListBox template, and 75-77 hold Selection. The form's
decoded element lines 68-78 hold the first inventory list. The original
carriers match the following identities.

| Carrier | Bytes | SHA-256 |
| --- | ---: | --- |
| `widget/ItemListWidget.tpl` | 16943 | `ba8b86dbf36558e6086721524833d17528be08b11bf72c062d0b76fd318de7d5` |
| `widget/SubItemListWidget.form` | 44072 | `b2de27032e31b5266f9ddf593005630387a456257b8ec4bf0851c8881bf56c38` |

### Select one inventory unit

STATIC. The normal `SubItemListWidget.form` contains the markup Button
`Button_EditCommand` under `Grid_Edit` with `SqwtStyle="BTN_basis"`.
`TradeEditWidget` prototype 1, PCs 207-214, writes its
`UILuaCommands.Operate` command and calls `setButtonEvents`. Prototype 5,
PCs 0-11, reads that Command and registers the named control. Prototype
51, PCs 58-61, supplies UI text row 3317. The English `xtx/_text_ui` row
3317, column 1, reads `Select` in resource `0x0B4502B5` at bytes
[28492, 28502). The [native Button route](https://github.com/XIVLegacy/xivl-decomp/blob/4fb4b5b59a8b43c19b74192a35c6e0f1d1549628/docs/input/sqwt-pointer-route.md#button-and-togglebutton)
requires an unhandled release on the armed Button. Actual hit and focus
remain runtime conditions.

`WidgetBaseClass._onUICommandEvent` prototype 6 passes the command to the
common dispatcher at PCs 6-12. The common prototype 13, PCs 1-9, forwards
Operate to the widget with the originating control name. On the attached
`TradeEditWidget` child of the desktop slot 4 Trade root, prototype 34,
PCs 34-52, routes `Button_EditCommand` in edit mode 1 to `setItem`.
The step-2 pane supplies the control for the current chooser. The
parent ChooseSlot path requires an idle choice and reservation
(`TradeWidget` prototype 21, PCs 34-45).

Prototype 7, PCs 118-127, records the package and the backing item position
plus 1, and PCs 138-180 read the stack limit from the row, seed `num1`
to 1 and set the button's enabled state. Prototype 33, PCs 0-72, requires
a populated list position and a live item. It rejects equipped items,
`isExclusiveItem() == true`, and a row with nonzero `tradenum`.
`DesktopWidget.setItemToXml` in `desktopwidget_itemdetail.lua`, prototype 0,
PCs 748-755 and 816-823, writes the second `_isTrading()` result to
`tradenum`. `ItemBaseClass.isExclusiveItem` in `itembaseclass_common.lua`,
prototype 193, PCs 0-10, tests whether
[`_getLockingInfo(3)`](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/item-native-contract.md#lock-and-dealing-queries)
returns a value. Quantity editing is a separate event in prototype 41.
That event can write button enablement from the entered quantity alone.

`TradeEditWidget.setItem` prototype 45, PCs 0-23, reads its parent,
releases the modal, restores parent focus and calls the parent's
`setItem` with the chosen package, item and `tonumber(num1)`.
`TradeWidget.setItem` prototype 22, PCs 5-30, stages operation 3 and
reserves the chosen source slot. The poll consumes the pending operation
in prototype 30, PCs 6-20, and clears the reservation and result in the
operation 3 branch of prototype 31, PCs 32-48. The
[return-arity path](#retail-return-arity) passes source slot, package,
item index and stack through to the command. Its item lookup returns the
control that occupies that package and index when polled. A successful
poll returns ready, operation, source slot, item control, stack, package
and item index. A missing item returns failure and operation -1.

A later command poll without a new operation takes the waiting return.
The `set` reply sends notice 103 and clears the parent's choosing flag
(`TradeExecuteCommand` prototype 3, PCs 0-7, and `TradeWidget` prototype
32, PCs 47-52). The synchronized item callback supplies the displayed
slot contents. Server acceptance and settlement require separate evidence.

For a disposable first-row fixture, the installed `_item` row 3010403
holds `Normal/FoodItem`, 99 and 0 in columns 0, 1 and 3 of resource
`0x0103019E`, bytes [1750, 1775). English `xtx/itemName` column 5 reads
`Dried Prunes` in resource `0x0B4506F7`, bytes [10959, 11081). The
fixture needs one ordinary bag unit whose current item passes the
equipment, exclusivity and trade checks, and the live button must be
enabled.

Prototype indices and PCs in this section are zero based. The
[retail Lua coverage manifest](../manifests/retail_lua_coverage.json)
pins the installed Trade scripts, WidgetBase classes,
`widget/desktopwidget_itemdetail.lua`, and `item/itembaseclass_common.lua`.

### Inventory quantity changes

STATIC. `TradeEditWidget.init` subscribes `CustomControl_NumberInput` and
`CustomControl_NumberInput_Gil` to `NumberInputBox.ValueChanged` at
prototype 1, PCs 226-233. The common WidgetBase helper passes priority 5
to `_setUICommandCondition` at prototype 55, PCs 0-4. The ordinary item
control uses the [selected Slider Style](https://github.com/XIVLegacy/xivl-decomp/blob/f14089868fa9f95e8763cb5972897ea5468d5d14/docs/resource/sqwt-number-input-box.md#standard-subitemlistwidget-trigger-owners)
to supply its integer Value to the command.

Prototype 1, PCs 309-314, seeds the item control with minimum, maximum
and current value 1. After inventory focus picks an item, prototype 7,
PCs 138-170, reads the selected row's `stackCount`, uses it in the displayed
stack text, caps the editable maximum at 999 for a crystal, and seeds the
item range with minimum 1 and value 1. Prototype 3, PCs 0-12, writes Minimum
before Maximum and Value.

Prototype 38, PCs 0-6 and 84-89, requires the TradeEdit widget to pass its
keyboard-focus check and forwards the command's integer and source name to
`updateNumber`. For `CustomControl_NumberInput`, prototype 41, PCs 0-22,
requires the named control's `IsKeyboardFocusWithin` to be exactly true. It
writes the value to `work.num1` and enables `Button_EditCommand` when that
value is nonzero. The numeric branch does not repeat the item eligibility
checks in prototype 33. Select consumes `tonumber(work.num1)` in prototype
45, PCs 19-23, with the package and position from the selected row.

These are the installed script's effect and gates. The edit still depends
on a live focus and native command route. This trace establishes no hold
repeat, keyboard or pad delivery, or acceptance of a multi-unit trade.

### Gil editor and offer lookup

STATIC. `TradeWidget` registers `Button_InputGil` through `setButtonEvents`
at prototype 0, PCs 287-289. The Operate prologue requires an unfinished
Trade, `editWidgetMode` equal to 0 and `chosenOperation` equal to -1
(prototype 19, PCs 0-17). The gil branch also requires no reservation,
pending choice, fixed local offer or positive Clear counter. It calls
`findEmptySlot` and stops on its full sentinel, 4. A positive
`TextBlock_Gil_Source.IntData.Value0` also stops this branch (PCs 113-155).

`openMoneyWindow` in prototype 4 counts empty local slots 5-8 and
reads one result from `worldMaster:_getMyPlayer():getMoneyOnHand()`.
The balance check returns early on exact numeric zero. With an empty slot
and the child `TradeEditWidget`, the remaining path sets the parent's
`choosing` flag, passes the getter's result to `openMoneyEdit`, makes
the child modal and focuses it (PCs 0-42).

`TradeEditWidget` prototype 52 sets `listbox` and `editWidgetMode` to 2,
`listSelectStep` to 1 and `moneyEdit` to true. It sets `num2` to zero
and copies the balance into `num2max`. It seeds
`CustomControl_NumberInput_Gil` with minimum, maximum and value zero,
then writes the range 0 through `num2max` and value `num2` (PCs 0-43).
It disables `Button_EditCommand` and focuses the numeric control
(PCs 48-61). The [gil control's parent template](https://github.com/XIVLegacy/xivl-decomp/blob/f14089868fa9f95e8763cb5972897ea5468d5d14/docs/resource/sqwt-number-input-box.md#standard-subitemlistwidget-trigger-owners)
supplies the Slider `ValueChanged` declaration.

Prototype 41, PCs 23-45, matches the gil control by name, requires
its `IsKeyboardFocusWithin` property to be true, writes `work.num2`,
and enables the edit command for a nonzero value. Confirmation forwards
`tonumber(work.num2)` and `work.playerMoneyIndex` to the parent's
`setMoney` (prototype 47, PCs 4-11). The parent checks whether the trade
finished and finds the first empty slot again. On the full-slot sentinel it
resets `editWidgetMode` and `choosing` and returns. With an empty slot it
reserves the slot and stages operation 4, the amount and the item index
(`TradeWidget` prototype 23, PCs 0-27).

For operation 4, `TradeExecuteCommand` prototype 4 requires
`_hasItemPackage(100)` to return true, sets the result's package to 100
and starts with item index
1. It traverses the reported capacity with 1-based indices, calling
`_getExtendedTemporaryItem` on each index. A non-nil item whose
`_getCatalogID` returns 1000001 sets the result index and exits the
scan. Each lookup overwrites the result item register. On exhaustion
the index remains 1 and the final nil check uses the last lookup result.
A nil item sets the operation to -1 and the status to false (PCs 45-80).
The quantity is forwarded through the
[same result tail](#retail-return-arity) as an item offer.

Operate from `Button_EditBack` in mode 2 displays help rows 3308 and
3309 and calls `backtoParent` (`TradeEditWidget` prototype 34, PCs 12-28).
With a parent present, prototype 44, PCs 18-31, releases the child modal,
calls the parent's `doNothing` and `displaySlotItemHelp`, focuses the parent
and clears `moneyEdit`. The parent clears its `choosing` flag and
`editWidgetMode` in prototype 25, PCs 43-47.

These branches describe the installed editor and command result. Physical
gil input delivery, balance changes and server settlement remain open.

### Item detail actor name

STATIC. `TradeWidget.displaySlotItemHelp` prototype 16 calls the existing
`TradeEditWidget` child's `setActorName` before displaying an occupied
slot's item help. `TradeEditWidget.setActorName` prototype 58, PCs 0-24,
uses the local player's name for slots above 4. For the peer slots it
calls `DesktopWidget.getTradeActorName`, supplies the result to UI text
230 for `TextBlock_ActorName`, and writes the literal `???` if the result
is nil.

`DesktopWidget.getTradeActor` in `desktopwidget_connector.lua` prototype
14, PCs 0-34, reads MyPlayer's group 50002 and returns nil if it is
absent. It scans the member positions from 1 through `_countMember()`.
It returns the first member for which `_isExistInClientMember` and
`_isAlive` return true and whose handle differs from MyPlayer.
Prototype 15 then passes this handle to `getActorName`. Prototype 8
calls `_getLocalizedDisplayName` on the result of its actor check when
that check succeeds.

The peer name therefore depends on the client-visible Trade relation and
its live actor handles when the item help runs. This lookup does not
establish which packet creates, retires or updates the group at invitation
acceptance.

## Retail return arity

The inputs are the retail 1.23b resources identified by the
`decodedScriptPath` rows below in
[`manifests/retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).
Each original LPB's size and SHA-256, and each decoded payload's size and
SHA-256, matched that row. The ciphered paths also matched the corresponding
[`lua/registry.json`](../lua/registry.json) entries after the documented suffix
conversion. Those records own the exact input identities.

| Decoded script under `lua/scripts/` | Resource under `client/script/` |
|---|---|
| `widget/tradewidget.lua` | `n1635q/qs965n1635q.le.lpb` |
| `widget/desktopwidget_connector.lua` | `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` |
| `command/system/tradeexecutecommand.lua` | `7vxx9w6/rlrq5x/qs9655m57pq57vxx9w6.le.lpb` |

Method: decode the LPB wrapper with `tools/retail_script.py`, parse the Lua
5.1 chunk header and prototype arrays, and extract opcode/A/B/C fields from
the little-endian instruction words. Match each method's top-level `SETTABLE`
key to its preceding `CLOSURE` child index. Check the result against the pinned
unluac `--disassemble` output. Prototype indices and registers below are
zero-based, PCs are one-based within each prototype, and byte offsets are
zero-based within the decoded chunk, including its header.

| Method | Root child prototype | Root closure / assignment PCs | Decisive prototype PCs and operands |
|---|---:|---|---|
| `TradeWidget.getAskResult` | 31 | 102 / 103 | 49 and 67: `RETURN A=2 B=6`, five results from R2..R6 for operations 3 and 4. |
| `DesktopWidget.checkReplyTradeWidget` | 216 | 650 / 651 | 17: `CALL A=4 B=2 C=0`; 18: `RETURN A=3 B=0`, all call results after the ready flag. |
| `TradeExecuteCommand.processUpdateTradeCommandTrayData` | 4 | 21 / 22 | 5: `CALL A=3 B=3 C=7`, six results into R3..R8. |

The widget's operation 3 branch places operation, `reservedSlot - 4`,
`chosenPackage`, `chosenItem`, and `chosenStack` in R2..R6 at PCs 41-48.
Operation 4 uses the same positions at PCs 60-66, with package 100 in R4.
Their return instructions are at decoded offsets `0x4C81` and `0x4CC9`.

The connector places `true` in R3 at PC 15, selects `getAskResult` at PC 16,
and calls it at PC 17 (offset `0x1ABE7`). In Lua 5.1, `CALL C=0` keeps all
results and sets the dynamic stack top. PC 18 (offset `0x1ABEB`) uses
`RETURN B=0` to return R3 through that top, yielding six values here. Its
`maxstacksize=6` does not limit the open result count. The early missing-widget
and waiting paths return one nil or false value at PCs 8 and 14.

The command's call at PC 5 (offset `0x57D`) receives ready in R3, operation in
R4, slot in R5, package in R6, item index in R7, and stack in R8. For operation
3, PCs 35-38 use R6/R7 for `_getExtendedTemporaryItem`. PCs 96-103 return
stack and the current package/item values in the callback's final seven-value
result. Operation 4 replaces R6/R7 with the gil lookup's package/item values
before that return.
The interpretation follows Lua 5.1
[`lopcodes.h`, `OP_CALL`/`OP_RETURN`](https://www.lua.org/source/5.1/lopcodes.h.html),
[`lvm.c`, `luaV_execute`](https://www.lua.org/source/5.1/lvm.c.html), and
[`ldo.c`, `luaD_poscall`](https://www.lua.org/source/5.1/ldo.c.html).

The [pinned decompiler](../tools/vendor/unluac/PROVENANCE.json) reproduced all
three canonical script bodies byte-for-byte against
[`manifests/scripts.json`](../manifests/scripts.json), including the connector's
incorrect fixed two-result capture. The canonical corpus remains a reproduction
artifact. Use this finding for its retail return semantics. The owning
[`regression check`](../tools/tests/test_player_trade_lifecycle.py) keeps corpus
fidelity separate from an explicit local LPB arity check, documented in
[tools](../tools/README.md#player-trade-return-arity).

This is static bytecode evidence for these pinned resources under Lua 5.1
instruction semantics. It establishes no live client session, runtime method
replacement, native packet route, server acceptance, or ownership transfer.

## Reply and readiness ordering

The command reply strings map to widget notices as follows:

| Reply | Notice | Client transition |
|---|---:|---|
| `set` | 103 | Clear the reservation and leave selection mode. |
| `back` | 101 | Leave selection mode. |
| `fix` | 112 | Set local `sourceFix`. |
| `targetfix` | 90 | Set remote `destinationFix`. |
| `reedit` | 91 | Clear remote `destinationFix`. |
| `doedit` | 113 | Leave selection mode and clear local `sourceFix`. |
| `noabort` | 211 | No recovered state change. |
| `noreedit` | 213 | No recovered state change. |
| `cantset` | 203 | Clear reservation and selection mode. |
| `cantback` | 201 | Clear reservation and selection mode. |

The unused `nosplit` and `failed` branches produce no widget notice. Notice
204 and 205 leave selection mode; 206 also clears the reservation. Notice 212
has no recovered state change. These notice codes are client callback values,
not packet subopcodes.

Pressing OK yields operation 12 only when no selection or clear is in flight
and the local offer is not already fixed. Reply `fix` then sets `sourceFix`.
The other participant's readiness arrives separately as `targetfix`. The
widget considers the presentation finished only when both `sourceFix` and
`destinationFix` are true; most edit and update handlers then stop processing.
This order proves two-sided readiness presentation. It does not prove that
either readiness flag authorizes an ownership transfer or that both flags are
the server's atomic commit condition.

Pressing Reedit yields operation 13. Reply `doedit` clears local readiness;
reply `reedit` clears remote readiness. A synchronized counterparty item update
also schedules operation 13 automatically when local `sourceFix` is already
true, so the local side requests re-edit after a remote offer change. Pressing
Cancel yields operation 11. The corpus does not show which reply, relation
update, or packet follows a successful cancellation or completion.

Evidence: `lua/scripts/widget/tradewidget.lua` and
`lua/scripts/command/system/tradeexecutecommand.lua`.

### Readiness styles and sound

STATIC. `TradeWidget` prototype 13, PCs 5-21 and 63-78, switches between
`Button_OK` plus `Button_Cancel` and `Button_Reedit` as local readiness
changes. The same branch disables Clear when fixed and enables it again on
re-edit. Prototypes 13 and 14 send `Fixed` on a false-to-true transition
and `Reedit` on true-to-false. The local command targets
`TextBlock_Source` (prototype 13, PCs 94-110). The remote command targets
`TextBlock_Destination` (prototype 14, PCs 2-20).

Prototype 15 reads the two readiness flags independently and selects the
matching styles.

| Owner | Open for editing | Fixed |
| --- | --- | --- |
| `Label_Source`, `Label_Destination` | `LAB_basis_ContentWindow` | `LAB_trade_ContentWindow_H` |
| `Border_Trade_1` | `BOD_trade_directionIconUp_N` | `BOD_trade_directionIconUp_H` |
| `Border_Trade_2` | `BOD_trade_directionIconDown_N` | `BOD_trade_directionIconDown_H` |

The default style sheet has a `Frame` part for each selected style. The
fixed frame uses the same named skin as the fixed style. For `Button_Clear`,
the declared `BTN_basis_light` has a disabled `BTN_basis_light_D` row.

Both installed Trade forms keep the readiness TextBlocks collapsed. Each
selects `ControlTemplate_Se` at standard form lines 29 and 112 or SD form
lines 35 and 137. The selected template has only command triggers.
`Fixed` plays sound 40 and `Reedit` plays sound 39 in both dictionaries
(lines 13-20). The standard dictionary also declares `Disable` with sound
41 at lines 21-23.

The SQWT inputs below were decoded by basename Blowfish, checked by a
byte-for-byte round trip and parsed as XML. The LPB locators use zero-based
prototype indices and PCs.

| Installed SQWT path | Container bytes | Container SHA-256 |
| --- | ---: | --- |
| `widget/TradeWidget.form` | 17831 | `bb21950519095bf1d6f36fdcf654102ef9fd31cd312bf656a1d769f0863f5da0` |
| `widget/TradeWidget.sd.form` | 16013 | `77b5cd23c092398b6b171a7e474b10a804aeb1634886b121e9c54f9557be451b` |
| `widget/TradeWidget.tpl` | 1148 | `3d1f6044f99e90d57a7c79388dbe30076f4fece23b12ee66b4e172aebd91c5ed` |
| `widget/TradeWidget.sd.tpl` | 1079 | `b27a354c37fb06306091ee772cf500f72c8808f5c50fdc4ce225f57b8afb5c60` |
| `common/default.style` | 353783 | `632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0` |

## Closure and authority boundary

`processTradeCommandCloseTray` calls `DesktopWidget.closeWidget` for desktop
slot 4 and `TradeWidget`. `TradeRelationGroup._onFinalize` only refreshes the
confirm-trade command variation. The recovered Lua does not explicitly unlock
items, transfer ownership, persist inventory, clear a server transaction, or
distinguish cancellation closure from successful-completion closure.

The strongest supported client order is synchronized invitation variation ->
confirmation presentation -> native open callback -> local operation polling
-> native replies and synchronized item callbacks -> separate local and remote
fixed notices -> native close callback and relation finalization in an
unrecovered order. The native command dispatcher and synchronized-work
producers are the exact missing boundaries.

No claim in this page assigns authoritative policy for distance, capacity,
stacking, uniqueness, tradability, gil limits, disconnects, duplicate
requests, rollback, locking, validation, ownership mutation, atomicity, or
persistence. Those behaviors require direct native, packet, or server
evidence; widget disablement, synchronized presentation, and closure are not
substitutes.

## Ordinary offer target operands

STATIC BYTECODE. The standard tray's `updateConditionButton` stores 24230
or 24217 in `Button_Conditions_3` user-work slot 1. The stored value is the
command ID. On the admitted `processUICommandOperate`
branch for that Button, the tray reads the stored value and calls
`DesktopWidget.executePlayerSystemCommand` with only that command ID.
The branch for `Button_Conditions_4` shares this call. Physical delivery,
current Button state and a particular selected player remain conditions.

In connector `executePlayerSystemCommand`, both 24217 and 24230 reach the
shared current-target block. The original jumps establish the shared branch
that the decompiler renders as empty arms. The helper reads
`getCurrentTargetCharacter` there. Its getter forwards the current cursor
result to `_getTargetCharacter`.
It then calls the player's `canCommand` and, unless the result is exactly
false, `command` with the same nine-position tail after the command object.
For the tray call above, the tail is:

| Position | Value |
| --- | --- |
| 1-4 | nil, nil, nil, nil |
| 5 | Current target character T |
| 6-9 | nil, nil, nil, nil |

For another direct call to this helper with nonnil second or third explicit
arguments, those values replace positions 1 or 2. This does not move T from
position 5. The result above concerns the tray's ID-only call. A change of
current target after the earlier tray update can change T at execution.
`TradeOfferCommand.canFire` and `TradeOfferCancelCommand.canFire` consume T
in formal register R6, after command, source and four
leading argument positions. Their eligibility limits remain those in
[Invitation and confirmation](#invitation-and-confirmation).

`PlayerBaseClass.command` tests `canCommand` again and requires exactly
true before the fixed call to `_executeCommand`. That call preserves all
nine positions. A nil result from the Desktop helper's first check
permits the Lua method call. The method's own true gate controls native
entry. If the selected native descriptor delivers
`_onCommandRequest`, that callback uses open vararg calls for the inherited
command method, `fire`, and the `_doServerOnCommand` fallback. The fallback
requires both preceding results to be false or nil. `_onCommandEvent` also
forwards its full vararg tail to `_callServerOnCommand` on its ordinary path.
The live descriptor, class overrides, fallback execution and send remain
unobserved.

The canonical [native fallback and serializer](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/player-command-wire-contract.md)
consumes the name and command object as envelope inputs and retains the
remaining argument positions. INFERRED under that admitted fallback and a
successfully resolved non-item target control: this tray invocation supplies
four nils, one control reference and four nils before the terminator. This
uses 14 bytes of the 128-byte typed tail. The target's encoded value is its
control binding reference. Equality with a raw actor ID is unproved. The
command object's envelope identity is separate from that fifth argument.

The evidence covers the standard tray. Parsed text and combat commands,
an actual trade packet, server connector parsing, invitation acceptance,
relation creation, response order, distance policy and settlement remain
outside the traced route. The existing generic EventStart route remains conditional
on its selected descriptor, callback, object bindings and transport gates.
Cancellation command 24230 here is separate from TradeWidget operation 11.

### Original-bytecode locators

All paths are under `lua/scripts/`, prototype indices and PCs are zero-based,
and offsets include the Lua chunk header. The exact installed LPB and decoded
payload identities are the corresponding `decodedScriptPath` rows in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).
The named LPBs were authenticated by size and SHA-256 and decoded with
`tools/retail_script.py`. The pinned unluac disassembler and the Lua 5.1
instruction fields independently expose these joins.

| Script and method | Prototype and PCs | Decoded offsets |
| --- | --- | --- |
| `widget/consoleicontraywidget.lua`, `updateConditionButton` | `root/proto13`, 34, 49-54 | `0x2F22`, `0x2F5E..0x2F72` |
| Same, `processUICommandOperate` | `root/proto1`, 78-90 | `0xE28..0xE58` |
| `widget/desktopwidget_connector.lua`, `executePlayerSystemCommand` | `root/proto280`, 60-69 | `0x1EFD3..0x1EFF7` |
| Same, matching eligibility and command tails | `root/proto280`, 141-163 | `0x1F117..0x1F16F` |
| Same, `getCurrentTargetCharacter` | `root/proto33`, 0-3 | `0x91CA..0x91D6` |
| `chara/player/playerbaseclass.lua`, `command` | `root/proto44`, 29-47 | `0x42D6..0x431E` |
| Same, `_onCommandRequest` | `root/proto43`, 0-16 | `0x41C3..0x4203` |
| Same, `_onCommandEvent` server fallback | `root/proto42`, 11-15 | `0x400A..0x401A` |
| `command/system/tradeoffercommand.lua`, `canFire` target read | `root/proto0`, 12-17 | `0x123..0x137` |
| `command/system/tradeoffercancelcommand.lua`, `canFire` target read | `root/proto0`, 12-17 | `0x129..0x13D` |

The decisive open vararg and fallback instructions are `VARARG A=10 B=0`
at request callback PC 15 and `CALL A=6 B=0 C=1` at PC 16. The fixed
system-command calls use `CALL B=12` at PCs 148 and 163, preserving self,
the command and all nine tail positions. No original retail process was run.

## Stock offer button and command name

MEASURED. The standard `client/sqwt/widget/ConsoleIconTrayWidget.form`
lines 56 and 57 declare `Button_Conditions_3` and `Button_Conditions_4`
as sibling Buttons in the same condition StackPanel. Both name
`UILuaCommands.Operate`, style `BTN_null` and template
`ControlTemplate_Button_ConditionsIcon`. The first declares local
`SqwtDesignData.StringValue0` as `0`, the party neighbour as `858`. The
shared template starts at line 133 of `ConsoleIconTrayWidget.tpl`. Its
`IconControl_Icon` and `Label_HoverEffect` each declare Width and Height 24.
The IconControl reads `SqwtDesignData.StringValue0` from its templated
parent. These are declared sizes and binding sources. The painted and hit
rectangles and actual pointer delivery remain unobserved.

| Carrier under `client/sqwt/widget` | Bytes | SHA-256 | Decoded SHA-256 |
| --- | ---: | --- | --- |
| `ConsoleIconTrayWidget.form` | 11166 | `180b7d709e588ec86fccead327aec813d4baab5b41ead05d2610cf318e787a0d` | `efbf73d1ac6307ca4983e9eeaf3170ab507d48e012d4c797ae360119d49d5f3e` |
| `ConsoleIconTrayWidget.tpl` | 20238 | `f3c362bb64d9e9b07dd60b2ba95e1b868640e43c82558b83c24d1fd32d3378f1` | `9f1f5a2c79c2d8b35ea0d0b510c5536bcb43464da236ce1f9dea665f01937386` |

STATIC BYTECODE. `ConsoleIconTrayWidget.init` calls `setConfirmCondition`
with `Button_Conditions_3` at `root/proto0` PCs 84-86 (`0x697..0x69F`).
The neighbour's call is at PCs 87-89 (`0x6A3..0x6AB`).
`widgetbaseclass_common.lua` `root/proto56` PCs 0-4 (`0x432F..0x433F`)
requests `_setUICommandCondition(control, "UILuaCommands.Operate", 5)`.
The offer update requests icon 856 and the cancel update requests icon 857
at `root/proto13` PCs 40-43 and 25-28 respectively. The same prototype
leaves the condition gate false by default. On the local
`isDead() == false` branch it copies the offer or cancel eligibility
at PCs 110-122, then calls
`setButtonMask("Button_Conditions_3", gate)` at PCs 149-152
(`0x30EE..0x30FA`). Command ID storage and Operate use the
[ordinary target writer](#ordinary-offer-target-operands).

MEASURED. The installed `command` sheet block beginning at 24000 has 1000
slots. Its ordered column indices are `26, 28, 29, 30, 31, 32, 33, 34`.
Index 29 is a little-endian signed dword at row offset `+2`. The three rows
below are enabled. Their spans are half-open offsets in the data DAT.

| Row | Span | Column 29 |
| --- | --- | ---: |
| 24217 | `0xBB..0xC6` | -1 |
| 24230 | `0x14A..0x155` | -1 |
| 24305 | `0x210..0x21B` | -1 |

| DAT under `data/01/03` | Role | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `00/A3.DAT` | SSD definition | 2641 | `e43c4cd453470e0c1e073751f8c6f487dcb653ea2351bb3045f0980d7c132eef` |
| `03/86.DAT` | row data | 561 | `a90599744616028dd412f1d0d4a73514f18ec2dc467969d05f3a8c8bab206218` |
| `03/87.DAT` | enabled ranges | 56 | `fc183a07652164501580ab136f2c36c4031f9efcf3b4783f4a943b3ffcb99585` |
| `03/88.DAT` | row end offsets | 4000 | `3bd45500147b4a7855d4ac9d4f212db2d1b3bc90280637426cff8d9673eb5844` |

STATIC BYTECODE. The three command classes derive from
`SystemCommandBaseClass`. `CommandBaseClass.getPriority`, `root/proto10`
PCs 0-2 (`0x686..0x68E`), requests `getCommandData(29)`. Its inherited
`isDesktopCommandMode` returns false (`root/proto13` PCs 0-1,
`0x747..0x74B`). On the standard system-command arm of
`CharaBaseClass.getCommandName`, `root/proto17` PCs 53-62
(`0x13A0..0x13C4`) check the class and choose `commandRequest` when priority
is -1. The later `WidgetOpenCommand` and `MacroCommand` overrides are
separate classes. This identifies the Lua name for these installed commands
with their shipped class hierarchy. The
[clientbound descriptor registration](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/command-descriptor-registration.md#definitions-and-construction)
records the shared `commandRequest` definition and its conditional class.
The actual selected native descriptor, runtime class overrides, input
admission, send and server response remain unobserved.

Authenticate the SQEX carriers, decode after byte 8 with the exact basename
as Blowfish key and compare a re-encode. Inspect the definition with
`xivl inspect --as ssd` and read the named block's run-length enable ranges
and little-endian end offsets. The nonempty spans agree with the enabled
slots. PC offsets use the authenticated LPBs and the zero-based convention
above. No original retail process was run.

## Trade prompt answer operands

STATIC BYTECODE. On the tray's `CommonAskWidget` path, ask type 4 submits
`executePlayerSystemCommand(24305, nil, answer)`. The shared helper's
comparison with 24305 reaches the same current-target block as the
[ordinary offer](#ordinary-offer-target-operands). Its later trade-variation
call keeps only the getter's first result. The nonnil explicit answer replaces
position 2. The nine positions after the command object are therefore:

| Position | Value |
| --- | --- |
| 1 | Fresh `getConfirmTradeCommandVariation()` first result V |
| 2 | Submitted answer a |
| 3-4 | nil, nil |
| 5 | Current target character T |
| 6-9 | nil, nil, nil, nil |

T comes from the current cursor getter. Its relationship to the invitation
host remains unobserved. Position 2 preserves numeric answer 0, and
position 1 preserves the fresh variation result.

`CommonAskWidget` passes the numbered answer item's parsed value to
`setAskResult`. The three ordinary answer rows yield 1, 2 and 3, while UI
Cancel supplies 0. `setAskResult` calls the parent's `processAskResult`
before requesting `closeWidgetDirect`. On tray ask type 4, both answer 3 and Cancel 0 reach the same 24305 helper with
that number in position 2, subject to its command gates. The separate
MainMenu parent filters answer 3, dispatches another answer only when its
retained `castingSystemCommand` is greater than zero, and then clears that
field. Its conditional 24305 dispatch therefore has different answer-3
behavior from the tray.

The trade tray opener passes default answer index 1 to the question.
`CommonAskWidget.init` also defaults a nil supplied index to 1 and retains
an explicit nonnil index unchanged. Its after-Show method requests focus for
the corresponding answer control. A submitted answer enters
`setAskResult`. Physical delivery and effective focus remain unobserved.

The stock command gates remain material. Each
`PlayerBaseClass.getSystemCommand` lookup invokes `isEnabled` and returns nil
for a false or nil result. On its full path the shared system helper performs two such
lookups and passes each result to `checkActor`. `ConfirmTradeCommand.isEnabled` re-reads the local player's variation
and requires it to be nonnil and between 30000 and 39999, inclusive.
The helper then obtains V for the tail above, calls `canCommand`, and proceeds
to `command` unless that first result is exactly false. `PlayerBaseClass.command`
checks the combined length of the first two string arguments, requires its own `canCommand` result to
be exactly true, and submits through `_executeCommand`. The burst-blocker and
conditional native eligibility gates of the existing command contract apply.

`ConfirmTradeCommand.canFire` separately re-reads the supplied player's
variation and compares it with position 1 using Lua equality. The
comparison reads the variation operands alone. Two nil operands satisfy
`canFire`. `isEnabled` requires a value in its numeric range. A single
snapshot across the separate reads remains unobserved.
The player's getter returns nil for an absent trade group or a host player.
On its other branch it returns the trade group's current variation tuple.

The selected `ConfirmTradeCommand.fire` and inherited `CommandBaseClass.command`
return false. With the request callback and inherited methods retained, those
results allow the existing `_onCommandRequest` fallback to forward the full
tail. Actual descriptor selection, callback delivery, current bindings and
transport admission remain conditions. Under the canonical
[native serializer](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/player-command-wire-contract.md),
ordinary integral V and a with a successfully resolved non-item T would encode
as two integers, two nils, one control reference and four nils before the
terminator. This uses 22 bytes of the 128-byte tail. A nil T instead gives
18 used bytes. Actual packets and equality between the binding reference
and raw actor ID remain unobserved.

Any type-0 KickEvent has a separate begin path, covered by
`xivl-decomp:docs/event/event-base-callback-arguments.md`, "KickEvent begin
path". A selected trade answer-to-kick producer, server acceptance,
relation transition, trade-window opening and packet ordering remain open.

### Trade answer bytecode locators

PCs and prototype indices are zero-based. Offsets include the Lua header.
The original LPB and decoded payload sizes and SHA-256 values matched their
`decodedScriptPath` rows in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).
The named files below are under `lua/scripts/`. Reproduce with
`tools/retail_script.py`, the pinned unluac disassembler and original Lua 5.1
instruction fields. The helper and PlayerBase chunks retain the identities
of [Ordinary offer target operands](#ordinary-offer-target-operands).

| Script and method | Prototype and PCs | Decoded offsets |
| --- | --- | --- |
| `widget/desktopwidget_connector.lua`, 24305 target branch | `root/proto280`, 57-59, 65-69 | `0x1EFC7..0x1EFCF`, `0x1EFE7..0x1EFF7` |
| Same, first variation result | `root/proto280`, 119-121 | `0x1F0BF..0x1F0C7` |
| `widget/consoleicontraywidget.lua`, `processAskResult` type 4 | `root/proto30`, 25-32 | `0x46EA..0x4706` |
| `widget/commonaskwidget.lua`, default index | `root/proto0`, 29-35 | `0x1B3..0x1CB` |
| Same, numbered answer / UI Cancel | `root/proto1`, 5-15 / 18-22 | `0x35C..0x384` / `0x390..0x3A0` |
| Same, parent answer before close | `root/proto3`, 0-8 | `0x56C..0x58C` |
| `widget/mainmenuwidget.lua`, parent filter and clear | `root/proto6`, 0-14 | `0x1D36..0x1D6E` |
| `chara/player/playerbaseclass.lua`, enabled lookup | `root/proto41`, 0-9 | `0x3F66..0x3F8A` |
| `command/system/confirmtradecommand.lua`, `canFire` | `root/proto0`, 0-6 | `0x126..0x13E` |
| Same, `fire` / `isEnabled` | `root/proto1`, 0-1 / `root/proto2`, 0-13 | `0x193..0x197` / `0x1C7..0x1FB` |
| `command/commandbaseclass.lua`, inherited `command` | `root/proto20`, 0-1 | `0x9F5..0x9F9` |

No original retail process was executed. Current getter values, repeated-read
stability, physical answer delivery and actual outgoing traffic remain UNKNOWN.

## Main-menu offer withdrawal

STATIC BYTECODE. DesktopWidget.isTargetDuringTradeOffer obtains the main
target character and calls isOtherPlayer with that target. An exact false
answer returns false. The other path reads MyPlayer and calls
hasRelationGroup with selector 50002 and the main target as the subject.
The [actor-subject branch](https://github.com/XIVLegacy/xivl-client-structs/blob/0bb74598fc339ad7d75b16fd19ff48e799125d02/docs/nameplate-group-native-contract.md#L416-L424)
uses the group's member test.

MainMenuWidget.updateSystemCommand tests that predicate and, on the
truthy branch, passes 24230, 1104 and 264 to addSystemCommand.
The 24230 branch of addSystemCommand selects help row 74621.
The list setter stores the command ID in SystemMenu.SystemCommandID
for the row. On the ordinary system-command fallback, executeCommand
passes its command and info arguments to the Desktop helper. That helper
re-reads the current target for the command tail described in
[Ordinary offer target operands](#ordinary-offer-target-operands).
The menu predicate's main-target input and the helper's current-target
input are separate reads. The group lifetime, command dispatch gates and
actual withdrawal remain outside this trace.

The original LPB and decoded payload identities match their rows in
[the retained corpus manifest](../manifests/retail_lua_coverage.json).
Reproduce with the Lua 5.1 reader in tools/build_quest_contracts.py.

| Script path below lua/scripts | Prototype and PCs | Decoded offsets |
| --- | --- | --- |
| widget/desktopwidget_connector.lua, main-target membership predicate | root/proto264, 0-15 | 0x1DDC5..0x1DE01 |
| widget/mainmenuwidget.lua, add the 24230 row | root/proto12, 87-95 | 0x27B9..0x27D9 |
| Same, read command/help branch and store row command ID | root/proto17, 146-149 and 187-192 | 0x423C..0x4248 and 0x42E0..0x42F4 |
| Same, forward command and info | root/proto16, 237-240 | 0x3BC5..0x3BD1 |

## Peer slot help input

The installed normal and SD Trade forms declare `Button_Slot_1` through
`Button_Slot_4` with `IsTabStop=False`, `SqwtStyle=BTN_null` and
`ControlTemplate_ButtonHelp`. Each contains a `Label_HoverEffect_N`
with `IsTabStop=True`. The selected normal and SD templates raise
`UILuaCommands.ButtonFocused` from `Button.MouseEnter` and
`Button.GotAnchor`. They declare no Click help action and omit SourceName
and SourceType on those triggers. The
[qualified event-name study](https://github.com/XIVLegacy/xivl-decomp/blob/38dd61e7c6a94d9c68eb1a89746af49895343598/docs/resource/sqwt-command-parameter-consumer.md#qualified-routedevent-names-and-source-filters)
owns descriptor resolution and its separate source filters.

`TradeWidget.init` subscribes peer slots 1-4 to `ButtonFocused`, writes
their slot number to `IntData.Value3` and `CommandParameter`, and explicitly
sets each Button's local `IsHitTestVisible` to false. The separate source
slot loop subscribes slots 5-8 to `ChooseSlot`. A peer's declared Command
therefore does not establish that its script subscribes to that edit action.

`processUICommandDefault` rejects `doesTradeFinish()==true`,
`editWidgetMode~=0` or `chosenOperation~=-1` before either command branch.
It also returns when `desktopWidget:checkKeyboardFocused(self)` is exactly
false. The `ButtonFocused` slot branch reads the subscription sender's
`IntData.Value3`. For a nonnil value it stores `work.focusedSlot` and calls
`displaySlotItemHelp` with that slot number. A nil focus-check result is
not rejected by this exact-false comparison.

After its finish and zero-slot guards, `displaySlotItemHelp` reads the
slot data. With an empty peer slot and
`sourceFix` not exactly true, it requests title/help IDs 3323/3324.
For an occupied slot, a nonnil `TradeEditWidget` child receives
`setActorName(slot)` and `displayLeftItemHelp(slot,sourceFix)`.
The latter selects list 8 and index=slot, requests focused item help and
selects grid 3. A missing child skips these occupied-slot calls.

The peer-data callback `processUpdateTradingItem` returns for a finished
trade or a missing child. Its occupied path separately writes the item XML
for list 8/slot, slot data, icon and amount. Its final help refresh
requires that slot already equal `work.focusedSlot` and that the Desktop
focus check return exactly true. Initialization sets `focusedSlot` to 5.
Receiving an occupied peer slot does not by itself select that slot for help.

The [local hit study](https://github.com/XIVLegacy/xivl-decomp/blob/38dd61e7c6a94d9c68eb1a89746af49895343598/docs/resource/sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query)
distinguishes a Button's local false hit flag from pruning its descendants.
The [A1 descendant-focus profile](https://github.com/XIVLegacy/xivl-decomp/blob/38dd61e7c6a94d9c68eb1a89746af49895343598/docs/input/sqwt-button-local-focus-flags.md#a1)
retains actual hit and focus admission as conditions. It does not prove that
the unsized overlay covers every point of the Button. A delivered
GotAnchor also retains the native visibility and
[focus-transfer gates](https://github.com/XIVLegacy/xivl-decomp/blob/38dd61e7c6a94d9c68eb1a89746af49895343598/docs/resource/sqwt-window-trigger-order.md#focus-transfer-and-refresh).
These declarations do not establish that a particular physical click,
hover or keyboard input reaches the help command, changes native focus,
or passes the script's Desktop focus check.

### Peer help evidence and locators

The English `tradewidget.lua` and `tradeeditwidget.lua` LPB wrappers and
decoded payloads match their rows in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).
Pinned unluac disassembly and original Lua 5.1 instruction fields supply
these zero-based prototype and PC locators:

| Script and method | Prototype and PCs |
| --- | --- |
| `widget/tradewidget.lua`, `init` peer subscriptions / slot identity / local hit flag | `root/proto0`, 91-94 / 116-127 / 128-133 |
| Same, `processUICommandDefault` common guards / ButtonFocused slot read and help call | `root/proto21`, 0-23 / 158-169 |
| Same, `displaySlotItemHelp` slot read / empty peer text / occupied child calls | `root/proto16`, 12-14 / 33-36 / 38-50 |
| Same, `processUpdateTradingItem` final icon and conditional help refresh | `root/proto29`, 240-256 |
| `widget/tradeeditwidget.lua`, `displayLeftItemHelp` | `root/proto50`, 0-36 |

The selected form/template identities below were checked by exact installed
extraction. Form lines are 37/48/59/70 for the normal peer Buttons and
43/55/67/79 for SD. Their Label lines are 44/55/66/77 and 51/63/75/87.
Both template help declarations are at lines 5-10.

| Resource under `client/sqwt/widget` | Raw bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `TradeWidget.form` | 17831 / `bb21950519095bf1d6f36fdcf654102ef9fd31cd312bf656a1d769f0863f5da0` | 17823 / `c0b79cb6601fb42c880c7c0a37308ff89bbe124cb2aae3f4e1f51ed746a038f0` |
| `TradeWidget.sd.form` | 16013 / `77b5cd23c092398b6b171a7e474b10a804aeb1634886b121e9c54f9557be451b` | 16005 / `1a9d5ea451b2f30579d781cc551fb41d759fc16e636851ebb6019280faedc7fa` |
| `TradeWidget.tpl` | 1148 / `3d1f6044f99e90d57a7c79388dbe30076f4fece23b12ee66b4e172aebd91c5ed` | 1140 / `ede8924c3de449aeeb8723900cc1a01923c35d70809bba41b058fdde19094a52` |
| `TradeWidget.sd.tpl` | 1079 / `b27a354c37fb06306091ee772cf500f72c8808f5c50fdc4ce225f57b8afb5c60` | 1071 / `9a09660908f7a0f25882e2e2ff88b53e4b8b62a8da2edc62f936088c38c93220` |

Reproduce using `tools/retail_script.py`, the pinned unluac disassembler
and `xivl extract-resource` for the four named SQEX carriers. No original
process, selected hit or accepted native focus was observed.
