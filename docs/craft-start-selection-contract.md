# Craft start material selection and results

The selected player path in `CraftJudge.start` opens and looks up the literal
`CraftStartWidget`. Its mode-1 result distinguishes a supplied material
(slot result 0), a selected item index (positive result), and an empty slot
(-1). Cancellation is operation 0 after successful selection; failed opening
or selection instead makes the judge's operation result nil.

The name `selectCraftItemSelectWidget` does not establish the distinct
[ItemSelectWidget module](item-select-widget-contract.md) as the runtime type. The opening and
lookup names do not prove that the returned object is a particular instance
or dispatches the methods recovered from `widget/craftstartwidget.lua`.
The contracts below are conditional on those dynamic bindings and normal
completion of the requested calls.

## Sources and established inputs

The [supplies contract](local-guildleve-supplies-contract.md#requested-items-and-recipe-presentation)
owns the initial mode/argument mapping, mode-1 `setInitialItems` behavior,
`setReadyMaterialInSlot`, and original LPB/decoded payload identities for
CraftJudge, CraftStartWidget and the desktop connector. The
[journal contract](guildleve-journal-lifecycle.md#return-node-retry-and-local-synthesis-prompts)
owns the mode-dependent Requested Items button labels. The
[CraftEdit contract](craft-edit-widget-contract.md#complete-72-method-matrix)
owns the child's local selection, virtual ready-item display and parent
requests. Those existing contracts do not establish native supply storage.

The retained archive matched the size and SHA-256 in
`manifests/private_lua_corpus.json`; each selected canonical LF source matched
`manifests/scripts.json`. Installed original LPBs and their in-memory decoded
payloads matched `manifests/retail_lua_coverage.json` before parsing.

| Source relative to `lua/scripts/` | Source manifest locator | Retail resource locator |
| --- | --- | --- |
| `judge/craft/craftjudge.lua` | `manifests/scripts.json:9903-9908` | `manifests/retail_lua_coverage.json:210-218` |
| `widget/craftstartwidget.lua` | `manifests/scripts.json:15363-15368` | `manifests/retail_lua_coverage.json:25634-25642` |
| `widget/desktopwidget_connector.lua` | `manifests/scripts.json:15399-15404` | `manifests/retail_lua_coverage.json:25454-25462` |

The following source windows and original-bytecode locators support the new
completion/result edges. Prototype paths, code offsets and PCs are zero-based
in the decoded Lua 5.1 payload. A1 etc. exclude self.

| Method | Canonical LF source lines | Prototype; code offset; selected PCs |
| --- | --- | --- |
| `CraftJudge.start` | 277-439 | `root/proto17`; 4367; 0-27, 60-151 |
| Desktop `selectCraftItemSelectWidget` | 11039-11110 | `root/proto208`; 106963; 7-57 |
| CraftStart `setButtonEvents` | 442-468 | `root/proto3`; 4975; 4-16 |
| CraftStart `openItemListWindow` | 493-541 | `root/proto5`; 5429; 2-35 |
| CraftStart `getSlotData` / `setSlotData` | 706-743 / 745-776 | `root/proto12` / `root/proto13`; 7170 / 7462; 0-31 / 0-25 |
| CraftStart `processUICommandCancel` | 1038-1079 | `root/proto17`; 9517; 0-33 |
| CraftStart `processUICommandDefault` | 1081-1303 | `root/proto18`; 9879; 0-34, 102-143 |
| CraftStart `setSlotItem` | 1548-1600 | `root/proto21`; 13492; 0-44 |
| CraftStart `processWaitCallFunction` | 1602-1616 | `root/proto22`; 13890; 0-8 |
| CraftStart `getCraftOperation` / `getCraftItems` | 1618-1631 / 1633-1651 | `root/proto23` / `root/proto24`; 14010 / 14144; 0-7 / 0-13 |
| `CraftJudge.closeCraftStartWidget` | 260-275 | `root/proto16`; 4208; 0-8 |

## Console icon tray entry

Desktop connector `setDefaultWidgetLocation` requests
`createStaticWidget(15, "ConsoleIconTrayWidget", nil, 3, true)`. Its
`work.widget` is declared as an actor array with 24 entries. The creator
stores the result at the given index. `getStaticWidget(15)` reads that
same slot. The [shared static-widget storage route](https://github.com/XIVLegacy/xivl-decomp/blob/ea5134a094750f27431709167fe467bbc1cab108/docs/script/main-menu-command-route.md)
qualifies the common creator and getter. A nonnil current slot is a
condition on subsequent delivery.

The standard `client/sqwt/widget/ConsoleIconTrayWidget.form` line 35
declares the visible `Button_CraftGathering` with
`UILuaCommands.Operate` and no explicit command parameter or target.
Its `ControlTemplate_Button_CraftGatheringIcon` at
`ConsoleIconTrayWidget.tpl` lines 194-201 binds the 32 by 32
`IconControl_Icon.IconDatas` to the Button's
`SqwtDesignData.StringValue0`. The standard-definition
`ConsoleIconTrayWidget.sd.form` has no `Button_CraftGathering`.
The [IconControl binding contract](https://github.com/XIVLegacy/xivl-decomp/blob/26b9fbe4b9e3571e06b634745786669f30980f2f/docs/resource/sqwt-icon-control-textures.md#direct-consoleicontray-design-data-binding)
owns the direct visual property transfer.

`ConsoleIconTrayWidget.init` calls `setConfirmCondition` with
`Button_CraftGathering`. The inherited helper requests a numeric
condition of 5 for that control and `UILuaCommands.Operate`. On
`_onUICommandEvent` entry, the WidgetBase wrapper requests
`desktopWidget:setThreadOwnerWidget(self)`, then forwards its five explicit
arguments to `processUICommandEvent`. The Operate arm requests
`processUICommandOperate` with the template, sender and two payload
positions, forwarding them unchanged. The outer wrapper later requests
`desktopWidget:setThreadOwnerWidget(nil)` on normal return.

When `updateCraftButton` receives a result
other than exact false from `desktopWidget:isExistCraftCommand()`, it
requests the craft icon, sets control user-work integer 1 to 22001, requests
help, and requests visibility true. Exact false enters the separate
gather-command lookup and can hide the same Button. `getCraftIconID` reads
the first result of the local player's `getStateMainSkill()` and returns the
following icon IDs. These are visual selections, separate from the control's
user-work command and its execution guards.

| Main skill | Icon ID |
| ---: | ---: |
| 29 | 875 |
| 30 | 868 |
| 31 | 869 |
| 32 | 872 |
| 33 | 874 |
| 34 | 871 |
| 35 | 873 |
| 36 | 870 |
| 39 | 865 |
| 40 | 866 |
| 41 | 867 |

The helper initializes its result to 0 and retains that fallback when no exact
numeric skill comparison matches. `setIconLocal` forwards the result to
`SqwtDesignData.StringValue0`. The selected template binding above owns the
transfer to `IconControl_Icon.IconDatas`. The requests depend on current method
bindings and subsequent property application. The three gathering icon rows do
not establish the craft operation or its availability.

When the installed `processUICommandOperate` reaches
`Button_CraftGathering`, it reads control user-work integer 1 for that
sender. The inherited `getControlUserWorkInt(1, sender)` reaches
`_getProperty(nil, sender, "IntData.Value0")`. The user-work index is
reduced by one before decimal formatting and concatenation to
`IntData.Value`. The matching write helper uses the same property name.
Exact numeric 22001 calls `desktopWidget:executeCraftCommand()`
with no explicit argument. Another value reaches
`executePlayerSystemCommand` with that value. The synthesis branch
discards the result of `executeCraftCommand`.

The connector's `isExistCraftCommand` and `executeCraftCommand`
tailcall `craftCommand` with false and true respectively. Both require
the local player's `getMainSkillCategory()` to return numeric 29 and
`getReadyCommand(3)` to give a non-nil result. The latter looks up
`work.commandIndex[3]` and keeps the ready command only when the
equipped-command helper's third result is exactly true. The true
`craftCommand` route first returns false when
`cannotExecuteWithErrorMessage()` returns exactly true. With a non-nil
ready command it requests `executePlayerCommand` with the command,
four explicit nils and the open result of `worldMaster:_getMyPlayer()`.
This specifies the local request up to the player-command helper. Actual
input delivery, the wire request from a given press, and server acceptance
require separate evidence.

`CharaBaseClass.getMainSkillCategory` forwards `getStateMainSkill` results to
`getSkillCategory`. For ordinary numeric skill IDs from 29 through 38, that
helper returns category 29. All eight icon rows for skills 29 through 36
therefore meet this category comparison when those selected helpers dispatch.
Skills 37 and 38 also map to category 29 but have icon fallback 0. Skills 39
through 41 map to category 39. The category range alone supplies no additional
craft discipline, ready command or activation route. `getStateMainSkill` reads
`charaWork.parameterSave.state_mainSkill[1]` and `[2]`. The icon helper's
one-result call keeps only the first.

| Original locator | Observation |
| --- | --- |
| Connector `root/proto0` PCs 139-144, `0x5FA3-0x5FB7` | Static-widget actor array declaration |
| Connector `root/proto142` PCs 7-13, `0x14924-0x1493C` | Tray creation request in slot 15 |
| Tray `root/proto0` PCs 75-77, `0x0673-0x067B` | Named confirm registration |
| WidgetBase common `root/proto56` PCs 0-5, `0x432F-0x4343` | Operate registration with numeric condition 5 |
| WidgetBase `root/proto6` PCs 5/12/34, `0x0A3E/0x0A5A/0x0AB2` | Thread-owner set, event forwarding, thread-owner clear |
| WidgetBase common `root/proto13` PCs 1-8, `0x26EA-0x2706` | Operate forwarding with template, sender and two payload positions |
| WidgetBase common `root/proto131` PC 4, `0x6780`, `root/proto123` PC 5, `0x63B0`, and `root/proto184` PC 9, `0x8034` | Control integer read, prefix, and indexed property read |
| WidgetBase common `root/proto132` PC 5, `0x67DC`, `root/proto122` PC 6, `0x6348`, and `root/proto183` PC 10, `0x7FB7` | Control integer write, prefix, and indexed property write |
| Tray `root/proto1` PCs 60-75, `0x0DE0-0x0E1C` | Current user-work integer read and two command requests |
| Tray `root/proto9` PCs 0-37, `0x1DBE-0x1E52` | Craft/gather switch and presentation requests |
| Tray `root/proto10` PCs 0-62, `0x1F95-0x208D` | Skill-to-icon table, zero fallback and one-result return |
| Tray `root/proto21` PCs 0-4, `0x3CF1-0x3D01` | Icon value forwarded to `SqwtDesignData.StringValue0` |
| Chara battle `root/proto3` PCs 0-25, `0x0A72-0x0AD6` | Numeric skill category boundaries |
| Chara battle `root/proto4` PCs 0-4, `0x0B33-0x0B43` | Main-skill results forwarded to the category helper |
| Chara cliprog `root/proto3` PCs 0-8, `0x052E-0x054E` | Saved main-skill pair read |
| Connector `root/proto64/65` PC 2, `0xDFE2/0xE030` | Read-only and execution tailcalls |
| Connector `root/proto66` PCs 0-33, `0xE076-0xE0FA` | Main skill category, execution gate, ready slot and argument order |
| Connector `root/proto68` PCs 0-11, `0xE359-0xE385` | Ready-index lookup and exact-true third result |

The two Chara helper LPBs were decoded and their original Lua 5.1 words
checked with the same `ChunkReader` and `instruction` helpers. Their installed
carriers and decoded payloads match `manifests/retail_lua_coverage.json`.

| Source and installed resource | LPB bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `chara/charabaseclass_battle.lua`, `729s9/729s989r57y9rr_89qqy5.le.lpb` | 14538 / `ef6a85336b605cb404428efbc711cdf54c5b39a34f7cb9f18dab480568b650c3` | 14525 / `6d3f4bc0eb35827d3ced5e6a4c10cbd44ec0db9c729eed7075efe36e83982e9c` |
| `chara/charabaseclass_cliprog.lua`, `729s9/729s989r57y9rr_7y1usv3.le.lpb` | 4508 / `06ac1ccf8aa9fdd612f4465f298b937138b9957ce67f3260bdea702da1bcb35f` | 4495 / `ce7f2b32b9c218a45cf16828983f2e1b59d81562e17ce60c0b849d2021b89f58` |

Authenticate the [tray LPB](../manifests/retail_lua_coverage.json#L25832-L25846)
and the connector listed under [sources](#sources-and-established-inputs).
Authenticate the [WidgetBase LPBs](../manifests/retail_lua_coverage.json#L26986-L27014)
before following the inherited methods.
Read the original Lua 5.1 chunks with `tools/retail_script.py`
(`decode_lpb`) and `tools/build_quest_contracts.py` (`ChunkReader`,
`instruction`). Decode the pinned markup by basename with `xivl extract-resource --as sqwt`.

| Markup under `client/sqwt/widget` | Carrier bytes and SHA-256 | Decoded bytes and SHA-256 |
| --- | --- | --- |
| `ConsoleIconTrayWidget.form` | 11166, `180b7d709e588ec86fccead327aec813d4baab5b41ead05d2610cf318e787a0d` | 11158, `efbf73d1ac6307ca4983e9eeaf3170ab507d48e012d4c797ae360119d49d5f3e` |
| `ConsoleIconTrayWidget.tpl` | 20238, `f3c362bb64d9e9b07dd60b2ba95e1b868640e43c82558b83c24d1fd32d3378f1` | 20230, `9f1f5a2c79c2d8b35ea0d0b510c5536bcb43464da236ce1f9dea665f01937386` |
| `ConsoleIconTrayWidget.sd.form` | 2717, `775d4b4f107d7b5a2f7dc087eeb407bae8e57d79c21c5291dcf8d9903149289d` | 2709, `9508129e70a6e081b88246e9c3f6fed981217a34f6ca8e5504f479104a12faff` |

## Opening and material slots

For a player test returning exactly true, with A3 outside the special -1/-2
branches, `start` cancels the main target and calls
`openEventModeWidgetYield("CraftStartWidget")`. Only an exactly-true first
result reaches the normal selector call. A4 exactly true selects mode 1;
false, nil and numeric 0 select mode 0. The collected varargs omit nil values
and preserve false and numeric 0, compacting later values into consecutive
positions.

The connector keeps one result W from
`getWidget(4,"CraftStartWidget")`. Nil W returns exactly
`false,0,nil,emptyTable`. For the mode-1 call it requests
`W:setInitialData(1,0,A3)` and `W:setInitialItems(...)`, forwarding every result
of global `unpack(suppliedTable)` after the W receiver. The latter call has
open argument width (`CALL B=0`) and discards results. This branch does not
call `continue`. W is retained locally, but each method lookup is dynamic.
The separately opened widget and W are not proved identical.

For a valid slot number greater than 0 and at most 8, `getSlotData` obtains
the slot control name, then separately requests `IntData.Value0`,
`IntData.Value1` and `IntData.Value2`, keeping one result from each. It returns
those three values in that order. Nil or out-of-range numeric slot arguments
return `0,0,0` without property reads. The local guard does not enforce an
integer type. `setSlotData(slot,package,index)` requests writes only to
Value0 and Value1, calls `updateSlotIcon(slot)`, and returns true after normal
completion; it leaves ready Value2 alone. A true return does not prove native
acceptance or later readback.

An exact `UILuaCommands.ChooseSlot` callback stores A4 as `chosenSlot` and
calls `openItemListWindow`. With a nonnil looked-up `CraftEditWidget`, that
method reads the chosen slot. Package exactly 0 opens the child's item list,
requests modal true and child focus; other package results request
`removeItem` and refresh the selected slot icon/help. The
child's [setItem and parent requests](craft-edit-widget-contract.md#complete-72-method-matrix)
remain conditional on its independently obtained parent. No matching parent
identity follows merely from the child name.

The parent's `setSlotItem(package,index,count)` handles the selected
replacement request. With a nonnil child and admitted count in 0..8, it scans
from the current chosen slot, wrapping candidate slot numbers past 8. A slot
whose first `getSlotData` result is exactly 0 receives
`setSlotData(slot,package,index)` and child `setSlotItem(slot+8)` requests.
Ready Value2 is not the vacancy test and is not overwritten by this setter.
The local loop decrements count after each assignment and stops on exact 0;
an initial count of 0 therefore is not an immediate no-op. The parent's
`setSlotItem` returns zero values. Successful native storage and child
ownership remain unbound.

## First material slot command

In the HD form, decoded lines 40-49 place `Button_MaterialSlot_1`
in `WrapPanel_MaterialSlot` under the content Label's Grid. The
32-by-32 Button declares `UILuaCommands.ChooseSlot`, `BTN_null`,
`IsTabStop="False"`, `Anchor="None"`, and the local
`ControlTemplate_ButtonHelp`. It supplies no markup command target,
parameter, or click mode. Its single Grid child is
`Grid_MaterialSlot_1`. The Grid starts with an unnamed, hit-test-visible
32-by-32 Border selecting `BOD_basis_iconBackground`, followed by the
material icon, badge icons and hover label.

CraftStart `init` requests `IntData.Value0`, `Value1` and `Value2`
as zero and `IntData.Value3` as the slot index. It separately writes
`CommandParameter` to the slot index. The first slot therefore requests
numeric 1. It registers `UILuaCommands.ChooseSlot` through
`setControlCommandCondition` and requests the material icon and badges
hidden at initialization. The common helper forwards the control and
command to `_setUICommandCondition` with numeric 5. The existing root
kind-1 [native callback contract](https://github.com/XIVLegacy/xivl-decomp/blob/bb704f191da2b02d7e9b46a1835209e5feb64d1a/docs/resource/sqwt-command-parameter-consumer.md#kind-switch)
carries one integer. On that delivery, the installed handler writes A4
to `chosenSlot` and requests `openItemListWindow`. The vacant-slot
branch requests the current child open its item list, sets `choosing`,
requests modal true and transfers focus to that child.

| Original locator | Observation |
| --- | --- |
| CraftStart `root/proto0` PCs 120-155, `0x08CF-0x095B` | Slot value writes, parameter and registration |
| CraftStart `root/proto18` PCs 18-25, `0x26DF-0x26FB` | ChooseSlot reads A4, requests the child list and returns true |
| CraftStart `root/proto5` PCs 6-23, `0x154D-0x1591` | Vacant slot, child list open, modal and focus |
| WidgetBase common `root/proto55` PCs 0-5, `0x42CA-0x42DE` | Control-command registration with priority 5 |

Authenticate the [WidgetBase common LPB](../manifests/retail_lua_coverage.json#L27003-L27016)
alongside the CraftStart inputs listed above. These declarations specify
the selected callback's arguments and local requests. Pointer hit routing
and successful delivery require their own evidence.

## CraftStart main hand and cancel button markup

The HD `widget/CraftStartWidget.form` root is `Window_CraftStartWidget`.
It imports `widget/CraftStartWidget.tpl` and `common/WINBasis.tpl` in
that order. The following childless markup Buttons sit under the root's
unnamed Grid. Each declares `UILuaCommands.CraftOperate`, `BTN_basis`,
and the local `ControlTemplate_ButtonHelp`. Each omits `CommandTarget`,
`CommandParameter`, and `ClickMode`.

| Control | Decoded line | Content | Grid.Row |
| --- | --- | --- | --- |
| `Button_CraftStartByMain` | 126 | `@3016` | 7 |
| `Button_CraftStartBySub` | 127 | `@3017` | 8 |
| `Button_CraftCancel` | 129 | `@3018` | 10 |

The local template at decoded line 2 targets Button and contains an empty
ContentPresenter. Its only triggers request `UILuaCommands.ButtonFocused`
on `Button.MouseEnter` and `Button.GotAnchor`. There is no Click or
`UILuaCommands.CraftOperate` trigger in this template. These declarations
identify a prospective input control. They do not establish focus,
registered event delivery or the widget's current ability to accept input.

The SQEX containers are under `client/sqwt/` in build `2012.09.19.0001`.
Decode strict UTF-8 with the basename as the key using the
[xivl-tools SQEX format](https://github.com/XIVLegacy/xivl-tools/blob/604210657f4858fb69744a3a92c90f3369040057/docs/formats/sqex.md).
Re-encrypting each decoded payload reproduces its container with the original
signature prepended.

| Path | SQEX bytes and SHA-256 | Decoded bytes and SHA-256 |
| --- | --- | --- |
| `widget/CraftStartWidget.form` | 13817, `86a2aef3e2d357f89c48f24fe6ff7e8bede1904ca477ca941e8f1170f0c5b643` | 13809, `def2bc31813719ab05ef7c2922b05d8c18ac1cc15d8fd85c30c468c56adc021a` |
| `widget/CraftStartWidget.tpl` | 642, `3bfb761a14f685e8c6ff5f1707e5417ddf3e30d12944185ca0387ff24197dda9` | 634, `98984b5b2104b8061ab30cbd345789fb4401a355ac094c28aeb4a1510550f234` |

### Requested Items button declaration

The same authenticated HD form declares childless `Button_QuestCraft` at
decoded line 29 under the root's unnamed Grid. Its local Command is
`UILuaCommands.Quest`, Content is `@3012`, Template selects
`ControlTemplate_ButtonHelp` through StaticResource, and SqwtStyle is `BTN_basis`. The declaration
omits CommandTarget, CommandParameter and ClickMode. Its other attributes are
FontSize `@3616`, FontStretch `Auto`, Margin `0,2,0,2` and
SqwtDesignData.StringValue3 `False`.

The [mode-dependent content and help](guildleve-journal-lifecycle.md#return-node-retry-and-local-synthesis-prompts)
remain script-owned. The [Quest command arm](#choice-completion-and-cancellation)
sets operation 3 after its current guards. The declaration identifies this
selected control and its command. Current focus, registered conditions,
input admission, physical delivery and the later server request remain
separate conditions.

Reproduce by decoding the form and template against the carrier and payload
hashes above. Select the unique Button by Name in the decoded XML and verify
the attributes, empty child list and Grid ancestry.

## Off Hand availability

After registering the button conditions, `CraftStartWidget.init` calls
`worldMaster:_getMyPlayer():_getEquippingItem(2)`. A nil item or an
`isCraftWeapon()` result other than exact true requests
`setVisibility("Button_CraftStartBySub", false)`. A passing item skips that
request, leaving the button's current visibility in place. The gate runs in
`init`. In `setInitialData`, the mode-dependent `setEnable` calls target
`Button_Recipe`. The [equipment lookup contract](https://github.com/XIVLegacy/xivl-client-structs/blob/8a8930c6da61d1ff8b3d442fe169396805394d23/docs/scheduler-item-native-contract.md)
owns the translation from Lua slot 2 to zero-based slot 1 in package `0xFE`.

`ItemBaseClass.isCraftWeapon` reads `_getCatalogID()` and returns true for
numeric IDs from 6000000 through 6999999, inclusive. Catalog 6011004 is
Bronze Claw Hammer in `xivl-client-data:derived/shop_catalog.csv:606`.
Authenticate the [ItemBaseClass common LPB](../manifests/retail_lua_coverage.json#L408-L420)
alongside the CraftStart source above. These branches establish the script's
visibility request and catalog predicate. Input delivery requires separate evidence.

| Original locator | Observation |
| --- | --- |
| CraftStart `root/proto0` at `0x06EF`, PCs 208-210 and 223-239 | Off Hand registration, equipped item lookup and hide request |
| CraftStart `root/proto1` at `0x0FAB`, PCs 8-11 and 17-20 | Recipe enable requests |
| ItemBase common root PC 98, `root/proto32` at `0x2C54`, PCs 0-10 | Craft weapon predicate binding, catalog read, inclusive range and Boolean results |

## Clear material slots

The HD form pinned above declares `Button_ClearMaterial` at decoded line
39. The childless Button sits in the unnamed Grid inside the row-4 content
Label. It selects `BTN_basis_light` and the local `ControlTemplate_ButtonHelp`,
with content `@3015` and command `UILuaCommands.ClearSlot`. The declaration
omits `CommandTarget`, `CommandParameter` and `ClickMode`.

CraftStart `init` passes `Button_ClearMaterial` to `setButtonEvents`. That
method reads the control's current `Command` and registers the result through
`setControlCommandCondition`, then registers ButtonFocused and Cancel. The
shared registration helper supplies numeric condition 5 for the command.
The default handler first requires `editWidgetMode == 0`,
`chosenOperation == -1` and `recipemode ~= true`. With those guards passed,
exact `UILuaCommands.ClearSlot` requests `clearAllMaterialSlot()`, writes
`historyItem=0` when `craftMode == 1`, and returns true.

`clearAllMaterialSlot` visits slots 1 through 8 in order, then requests
`updateStackPrint` on a nonnil current CraftEdit child. For each slot,
`clearMaterialSlot` returns false if the first `getSlotData` result is numeric
zero. The other branch calls `setSlotData(slot, 0, 0)`, requests the current
child's `setDummyItem(slot+8)` if present, sets `historyItem=0` in craft mode
1, refreshes the slot icon and returns true. The slot setter writes only
Value0 and Value1 as described under [material slots](#opening-and-material-slots).
These are local script requests. Input delivery and property acceptance require
separate evidence.

| CraftStart original locator | Observation |
| --- | --- |
| `root/proto0` at `0x06EF`, PCs 202-204 | Registers `Button_ClearMaterial` |
| `root/proto3` at `0x136F`, PCs 0-16 | Reads Command and registers the conditions |
| `root/proto18` at `0x2697`, PCs 0-17 and 90-101 | Guard, ClearSlot branch and true return |
| `root/proto8` at `0x1810`, PCs 0-14 | Eight slots and the child stack refresh |
| `root/proto9` at `0x18ED`, PCs 7-38 | Slot check, writes, child row and icon refresh |

## Choice, completion and cancellation

The two command handlers first reject `editWidgetMode ~= 0`, then
`chosenOperation ~= -1`, then `recipemode == true`, returning one false on
each guard. These are separate current property reads. `setButtonEvents`
registers the control's dynamically read Command value, ButtonFocused and
cancel conditions; button names alone do not establish delivered commands.

| Delivered command/control after the guards | Local request and result |
| --- | --- |
| `UILuaCommands.CraftOperate`, `Button_CraftStartByMain` | Writes operation 1, edit mode 1, last button 1 and history mode false; disables input and returns true. |
| Same command, `Button_CraftStartBySub` | Writes operation 2, edit mode 2, last button 2 and history mode false; disables input and returns true. |
| Same command, `Button_CraftCancel` | Writes operation 0, disables input and returns true. |
| `UILuaCommands.Quest` | Writes operation 3, disables input and returns true. This is a local selection result, not a craft outcome. |
| Cancel callback for `Button_CraftCancel` | Writes operation 0 and disables input; returns zero values. |
| Cancel callback for another control | Requests focus on `Button_CraftCancel` and help 3029/3030; leaves the operation unchanged and returns zero values. |

`processWaitCallFunction` returns false only while its current operation read
equals -1. Other values, including numeric 0, nil and false, return true.
The already established
[selection wait helper](fishing-input-flow-contract.md#wait-result-width-and-cleanup)
polls the dynamically selected completion callback with no timeout and
distinguishes an exactly-false alive result from other values. Local
completion does not mean crafting succeeded.

The connector calls `selectWidgetYield(W,true)` and keeps one result S.
Only S exactly true invokes `getCraftOperation`, requesting exactly two
results O and R: missing results are nil-padded and extras discarded.
The recovered getter first captures a current chosenOperation, requests a
chosenOperation=-1 write through another work read, then returns the captured
operation and a subsequent chosenRecipe read. It does not freeze the work
receiver or recipe value before that write.

If O is numeric 0, the connector leaves the slot table empty. Otherwise it
requests `getCraftItems(i)` once for each i=1..8, retaining one result per
call. False and nil O also enter this arm; they are not numeric 0.

| Current `getSlotData(i)` results `(package,index,ready)` | One `getCraftItems(i)` result |
| --- | --- |
| package is not numeric 0 | index unchanged, including a nil or false index |
| package is numeric 0 and ready is not numeric 0 | numeric 0 |
| package and ready are numeric 0 | -1 |

The ready comparison is exact inequality: nil or false ready also selects
the numeric-0 result. These comparisons do not prove typed package/index
values. The connector always returns four values `S,O,R,slotTable`; O starts
at 0 and R at nil. S=false, nil or numeric 0 skips both result getters and
preserves that S with the initial O/R and an empty table.

## Single recipe selection and confirmation

The ordinary Main Hand and Off Hand callbacks clear history and recipe mode
and select operations 1 and 2 respectively. On a successful selector result,
the material collection and Judge result conversion use the same path for
both operations. The follow-up calls described below take the current
CraftStart widget and derive their results from the supplied candidates and
current recipe state. CraftStart `root/proto18` PCs 127-143 sets the
Off Hand operation and mode. Desktop connector `root/proto208` at
`0x1A1D3`, PCs 38-52, skips material collection only for operation 0.
CraftStart `root/proto25` PCs 262-274 and `root/proto26` PCs 0-8 select the
first ordinary candidate. Connector `root/proto210` PCs 8-37 and 54-65
checks the recipe state and selection result.

`CraftJudge.selectRcp` passes its variable results after its two fixed
arguments to the desktop's `selectCraftRecipeSelectWidget` and retains one
result. The connector obtains `getWidget(4,"CraftStartWidget")`. A nil
result leaves the return value at numeric 0. Otherwise it calls that
widget's `setRecipeList` with the supplied candidates and waits through
`selectWidgetYield(W)` with the show argument omitted. Selection must
return exactly true before the connector reads `W:getRecipeIndex()`.

For a first ordinary candidate list with A1 nonnil and A2 nil,
`setRecipeList` sets `recipemode=true`, requests `setRecipeIndex(1,5)`,
and sets `skiprecipelist=true`. The mode-5 setter writes chosenRecipe=1,
chosenOperation=4 and historymode=false. The operation satisfies the
normal selection wait, which treats numeric -1 as incomplete. The
index getter returns the current chosenRecipe. It clears recipemode
only on a current zero index. This path supplies the ordinal 1 for one
candidate. The catalog value remains a separate input.

`CraftJudge.confirmRcp` forwards its eight supplied values to the
desktop recipe-detail helper. With a nonnil current CraftStart and
`isRecipeMode()` exactly true, the connector requests
`openWidgetYield(4,"CraftRecipeWidget",nil,W,false,A1..A8,facility)`.
A nonnil child result leads to `W:clearOperation()`, which sets
chosenOperation=-1, and then `child:show()`. The connector waits on W
through `selectWidgetYield(W,true)`. Only exact true reads
`W:getRecipeDecision()`. The returned decision is true when current
recipemode is exactly true and chosenOperation is numeric 1.

In the child, the Operate callback returns early unless chosenOperation
is numeric -1 and a parent is present. When the sender is
`Button_Operate` and mode is 0, it sets the child's chosenOperation to 1
and requests the current parent's `setRecipeOperation(1)`. That setter
writes the parent operation, requests the recipe child become nonmodal
when present, restores the previous focus through the skip-list branch
when the edit child is present, and requests the recipe child close.
The retail capture records ordinal 1 and Boolean true as separate
replies on the [supplied-material route](https://github.com/XIVLegacy/xivl-captures/blob/7163914/studies/local-guildleve-dialogue/README.md#recipe-selection-and-progress-opening).
The recorded wire interval leaves the input method unresolved.

| Original locator | Observation |
| --- | --- |
| Judge `root/proto18` PCs 0-4, `0x14C4-0x14D4` | Forwards the candidate values and keeps one result |
| Desktop connector `root/proto209` PCs 0-18, `0x1A3C0-0x1A408` | Current start lookup, recipe list request, wait and index result |
| CraftStart `root/proto25` PCs 262-274, `0x3BDF-0x3C0F` | First ordinary single-candidate path |
| CraftStart `root/proto26` PCs 0-8, `0x3EC2-0x3EE2` | Mode-5 index setter |
| CraftStart `root/proto30` PCs 0-8, `0x4415-0x4435` | Index read and conditional recipe-mode clear |
| Desktop connector `root/proto210` PCs 0-37 and 54-65, `0x1A4B0-0x1A544` and `0x1A588-0x1A5B4` | Child open, parent clear, show and decision wait |
| CraftStart `root/proto46` PCs 0-2, `0x55AF-0x55B7` | Operation clear |
| CraftRecipe `root/proto3` PCs 0-21, `0x0BF8-0x0C4C` | Mode-0 Button_Operate dispatch |
| CraftStart `root/proto31` PCs 0-29, `0x449C-0x4510` | Parent operation, modal and cleanup requests |
| CraftStart `root/proto32` PCs 0-15, `0x461D-0x4659` | Current Boolean decision |

The source inputs above and the recipe widget identity in
[Requested Items and recipe presentation](local-guildleve-supplies-contract.md#requested-items-and-recipe-presentation)
reproduce these selected instructions. The [installed form](https://github.com/XIVLegacy/xivl-client-data/blob/aaee96e/docs/craft-recipe-form.md)
identifies the recipe operation button and frame.

## Recipe decline and retained material continuation

For a current mode-0 CraftRecipe child whose operation is -1 and whose
parent is nonnil, the `Button_Back` default callback writes child operation
0 and calls the parent's `setRecipeOperation(0)`. The parent writes its own
operation, requests the recipe child become nonmodal, restores the prior
focus or recipe-list detail presentation, and requests that child close.
After a successful selection wait, the detail connector reads
`getRecipeDecision()`. A current recipe mode with operation 0 returns false.
The result is conditional on delivery of the local callback. Physical
input and the server outcome remain open.

`CraftJudge.start` has a distinct A3 == -1 branch. It calls
`desktopWidget:selectCraftItemSelectWidget()` with no arguments. The
connector obtains `getWidget(4,"CraftStartWidget")`. For a nonnil result,
the absent first argument selects `W:continue()`, skipping both
`setInitialData` and `setInitialItems`, then waits on W with show=true.
With history mode other than exactly true, `continue` writes
chosenOperation=-1, recipemode=false and editWidgetMode=0, then requests
input enabled. It does not itself rewrite craftMode, facility, chosenRecipe
or any material-slot field. The exactly-true history branch instead asks
the current CraftEdit child to reopen the retained history selection.
These claims require the current widget and dynamically selected methods to
remain the ones described by the recovered sources.

Material display retention is distinct from the next Judge reply.
Every `start` invocation constructs a fresh table from its current nonnil
varargs, including numeric zeros. A slot with package 0 and a nonzero ready
value produces connector slot result 0. The Judge maps that result to the
same-position value in this invocation's fresh argument table. Therefore,
passing eight zeros on a -1 continuation leaves the ready-slot values in
place but maps a subsequent supplied-slot result to zero. This branch does
not recover the previous call's supplied arguments from the retained UI.
An owned positive slot instead follows `_getExtendedTemporaryItem(1,index)`.
The retained retail corpus leaves the server arguments after Back open.

The retained recipe ordinal is also distinct from a new recipe choice.
In the ordinary single-candidate case, `continue` leaves chosenRecipe=1.
The admitted Main Hand callback writes operation=1, lastbutton=1,
recipemode=false, historymode=false and editWidgetMode=1, then disables
input. It does not write chosenRecipe. `getCraftOperation` captures the
operation, resets only that operation to -1, then reads chosenRecipe.
Consequently, absent another write or replacement, the next Judge result
starts with operation 1 and recipe ordinal 1. The slot getters and Judge
material conversion do not reset this second result.

The next `selectRcp` is a separate local choice. Its connector calls
`setRecipeList` before waiting or reading the index. That method first
writes chosenOperation=-1 and chosenRecipe=0. For current historymode=false,
recipemode=false and historyItem=0, one nonnil candidate with a nil second
candidate selects `setRecipeIndex(1,5)`, setting chosenRecipe=1,
chosenOperation=4 and historymode=false. The successful wait returns that
new ordinal through `getRecipeIndex`. Thus a prior retained ordinal 1 is
not a source-level refusal, and it is not a substitute for the next choice.
Other candidate/history branches retain their separate conditions.

| Original Lua 5.1 locator | Observation |
| --- | --- |
| CraftRecipe root/proto3, code 0x0BF8, PCs 0-9 and 71-82, 0x0D14-0x0D40 | Current callback guards and mode-0 Back operation 0 |
| CraftStart root/proto31, code 0x449C, PCs 0-29 | Parent operation write, modal/focus/detail requests and child close |
| CraftStart root/proto32, code 0x461D, PCs 0-15 | Exact recipe-mode and operation-1 predicate, false for operation 0 |
| Desktop connector root/proto210, code 0x1A4B0, PCs 54-65, 0x1A588-0x1A5B4 | Successful wait before reading and returning the decision |
| CraftJudge root/proto17, code 0x110F, PCs 4-21 and 34-43, 0x1197-0x11BB | Per-call argument table and no-argument -1 continuation call |
| Desktop connector root/proto208, code 0x1A1D3, PCs 4-34, 0x1A1E3-0x1A25B | Current kind-4 lookup, nil-argument continue and show-true wait |
| CraftStart root/proto35, code 0x4975, PCs 0-24 | Retained history branch and ordinary material-input continuation |
| CraftStart root/proto24, code 0x3740, PCs 0-13; Judge root/proto17, PCs 89-112, 0x1273-0x12CF | Slot-to-current-argument result conversion |
| CraftStart root/proto18, code 0x2697, PCs 114-143, 0x285F-0x28D3 | Main/Off Hand writes, with no chosenRecipe reset |
| CraftStart root/proto23, code 0x36BA, PCs 0-7; Judge root/proto17, PCs 146-151, 0x1357-0x136B | Operation reset, retained recipe read and ordered Judge reply |
| Desktop connector root/proto209, code 0x1A3C0, PCs 7-16; CraftStart root/proto25, code 0x37C7, PCs 3-6 | New recipe-list call resets operation and recipe before waiting |
| CraftStart root/proto25, PCs 141-148 and 262-274; root/proto26, code 0x3EC2, PCs 0-8 | Ordinary one-candidate predicate and new ordinal-1 write |

Authenticate the same CraftJudge, CraftStart, CraftRecipe and Desktop
connector LPB and canonical-source identities already listed under
Sources and established inputs. All PCs and offsets above are zero-based
in the decoded payload.

## Several recipe candidates

`CraftStartWidget.setRecipeList` (canonical LF source 1653-2034, `root/proto25`)
takes its list branch when `historymode` is not exactly true, `recipemode` is
exactly false, `historyItem` equals numeric 0, and the single-candidate test
fails. That test passes only when A1 is nonnil and A2 is exactly nil, so a
numeric 0 in A2 is nonnil and selects the list branch. The branch writes
`skiprecipelist=false` and `recipemode=true`, then calls the CraftEdit child's
`makeRecipeList(0)`, `makeRecipeList(k,Ak)` for k from 1 to 8 in order, with
nil for each omitted candidate and every supplied value including numeric 0,
`makeRecipeList(-1)` and `openRecipeList()`. The
[CraftEdit contract](craft-edit-widget-contract.md#complete-72-method-matrix)
rows 29 and 64 own those methods. A nonzero `historyItem` that equals a supplied
candidate takes the single-selection route with `setRecipeIndex(k,5)` instead,
and a nonzero `historyItem` with no match reaches the same list calls. A call
made while `recipemode` is already true either reopens the list with
`openRecipeList(true)` when `skiprecipelist` is false and otherwise requests
`setRecipeIndex(0,5)`.

The candidate list uses the standard `widget/SubItemListWidget.form`, with
`ListBox_TabItem_5` at line 124 bound to `XmlData_TabItem_5`, XPath
`/TabItem_5`, `DataTemplate_ItemList` and `ControlTemplate_ListBox`.
`widget/ItemListWidget.tpl` lines 7-43 place `TemplateButton_List` inside the
row without a local Command. Its icon and text leaves disable local hit
testing. The [carrier and dictionary identities](https://github.com/XIVLegacy/xivl-decomp/blob/1bbd403a07b8350f7c346d483f1cd5563f2d615c/docs/resource/sqwt-number-input-box.md#standard-subitemlistwidget-trigger-owners)
pin these installed inputs. The shared list template turns Selection into
`UILuaCommands.Selection` with `SelectedIndex` and `IntData.Value0` in that
order. The [common list initialization and inherited dispatcher](craft-edit-widget-contract.md#first-bag-selection-from-craftstart)
supply the list id and reread SelectedIndex, refusing a negative result.

The [native primary-release rule](https://github.com/XIVLegacy/xivl-decomp/blob/1bbd403a07b8350f7c346d483f1cd5563f2d615c/docs/input/sqwt-pointer-route.md#selection-on-release)
resolves an unhandled release's source through `0x00960DE0`, which can find a
generated row containing a descendant source. A nonnegative result reaches
`0x0096EC00(index,0,1)` at `0x0096ED34`, requesting SelectedIndex and raising
Selection before the inner Button receives the tunneling release. This local
ListBox path requires no matching press and does not depend on the row Button
raising Click. Applying it to a candidate requires the current released source
to belong to that generated list-5 row and the outer pointer route to admit it.

`makeRecipeList(k,Ak)` requests source row `k-1`. List 5 filters on
`visibility`, so its filtered SelectedIndex is distinct from the source
ordinal. The CraftEdit selection route first requires `recipeopen` not exactly
true and `chosenOperation` 0, then checks keyboard focus through
`desktopWidget` and returns only for exact false. It stores the supplied
filtered focus and list id, then requests `updateWindowDisplay(true)`. The
refresh calls `focusToIndex` and stores its result in `work.index` only when
nonnegative. With a nonnil parent, the mode-415 branch requests the parent's
`setRecipeIndex(work.index+1,listbox)`, writes its own `chosenOperation` as
`work.index+1` (the constants at `root/proto42` PCs 55 and 62), requests the
selected border and disables its input. The returned value is therefore the
stored source ordinal, not unconditionally filtered SelectedIndex plus one.
With listbox 5 the mode-5 setter stores that supplied ordinal in chosenRecipe,
writes chosenOperation=4 and historymode=false, which ends the connector's
wait. The connector returns `getRecipeIndex()`.

Fresh `openRecipeList()` resets chosenOperation to 0, requests modal state and
widget focus, sets mode 415/edit mode 5/list 5 and initializes focus/index to 0.
It selects tab index 4. An empty list requests grid 8/help 3082 and enables the
Back focus properties. A populated list requests grid 9 and a display refresh.
The nonnil reentry requests refresh and widget focus. These are requests, not
proof of an achieved active row or keyboard recipient.

Back on the open list runs `gotoParent`, which in mode 415
with `chosenOperation` 0 requests `setRecipeIndex(0,listbox)`. The zero index
makes `getRecipeIndex` clear `recipemode` and return 0. After a positive
ordinal, `setRecipeOperation` with `skiprecipelist` false requests the
CraftEdit child's `closeRecipeDetail` where the single-candidate path requests
`returnFocus`.

| Original locator | Observation |
| --- | --- |
| CraftStart `root/proto25` PCs 141-148 and 275-319, `0x39FB-0x3A17` and `0x3C13-0x3CC3` | Guards and the list branch |
| CraftStart `root/proto25` PCs 149-261, `0x3A1B-0x3BDB` | Nonzero `historyItem` match and fallback to the list |
| CraftStart `root/proto25` PCs 320-331, `0x3CC7-0x3CF3` | Reentry with `recipemode` true |
| CraftEdit `root/proto28` PCs 17-23, `0x4DA5-0x4DBD` | Candidate source row `k-1` |
| CraftEdit `root/proto63` PCs 0-109, `0x93E3-0x9597` | Fresh list entry, focus/index initialization and empty/populated split |
| CraftEdit `root/proto7` PCs 81-108, `0x1F87-0x1FF3` | Filtered focus to source index, guarded store and focus requests |
| CraftEdit `root/proto42` PCs 18-23 and 44-73, `0x6FC0-0x6FD4` and `0x7028-0x709C` | Filtered selection input, refresh and mode-415 source ordinal |
| CraftEdit `root/proto50` PCs 0-16, `0x81FF-0x823F` | Back on the list |
| CraftStart `root/proto31` PCs 15-23, `0x44D8-0x44F8` | Close of the recipe detail after the list |

The capture of one candidate carries no cell past the first, which is consistent
with A2 nil. No retail capture records a `selectRcp` call with several
candidates, so the number of cells and any zero cells in such a call, the row
text of a candidate and the mapping of the replied ordinal back to a candidate
are not established here. The current generated container membership of a
physical hit, its painted hit area and achieved keyboard focus also remain
unverified.

## Judge result adjustment and cleanup

`start` requests exactly four selector results. If S is not exactly true,
it replaces O with nil and does not convert the slot table. R remains the
adjusted third result. Thus selection failure and successful operation-0
cancellation remain distinct.

For S exactly true, the judge traverses 1 through the Lua length of the
returned slot table. Numeric slot result 0 selects the corresponding compacted
supplied value; a positive result requests
`A1:_getExtendedTemporaryItem(1,slotResult)`, keeping one result. Other numeric
results leave the material at its initial 0, and a resulting nil is replaced
with 0. A false slot result is not 0 and can reach the ordinary numeric
comparison failure. Missing table entries and holes do not establish a dense
eight-slot sequence or a fixed Lua length.

The judge then makes two passes over its material values. Each pass freshly
calls global `_isInstanceOf(value,"ItemBaseClass")`, keeping one result:
the first appends truthy classifications, the second appends false/nil
classifications. With stable classifications this preserves relative order
inside each group and puts ItemBaseClass classifications first. Numeric 0
is truthy here. Rebinding or changed classification results can duplicate or
omit entries; no runtime class identity follows from this local call.

Finally `start` returns O and R followed by every result of global
`unpack(orderedTable)` (`CALL C=0`, `RETURN B=0`), rather than imposing a fixed
final result width. Under ordinary unpack and stable classification of the
dense local values, this is the two-value prefix plus eight material values.

Neither this `start` path nor its connector calls a close helper. The result
getter's operation reset is not destruction. The separate
`closeCraftStartWidget` calls `closeEventModeWidget("CraftStartWidget")` only
when A1's player test is exactly true, discards results and returns zero
values. Its invocation is not established by `start`; the
[generic close contract](fishing-input-flow-contract.md#wait-result-width-and-cleanup)
owns subsequent close requests. No selected script call proves item debit,
recipe acceptance, supply replenishment, XP, item grant, historical server
selection, or actual widget lifetime.

## Recipe confirmation footer input

The HD footer declares direct `Button_Operate` and `Button_Back`
controls. Both declare `UILuaCommands.Operate` and leave their command
parameter unset. [Recipe footer declarations](https://github.com/XIVLegacy/xivl-client-data/blob/0dbc54f/docs/craft-recipe-form.md#recipe-footer-buttons).

`CraftRecipeWidget.init` subscribes each named control to Operate and
Cancel separately. The common WidgetBase `setConfirmCondition` helper
passes `UILuaCommands.Operate` and priority 5 to `_setUICommandCondition`.
`setCancelCondition` passes `UILuaCommands.Cancel` and priority 5. Its
omitted-control branch subscribes `_widget`. Recipe initialization also
makes that separate root Cancel subscription.

On admitted `UILuaCommands.Operate` delivery the inherited dispatcher
calls `processUICommandOperate`. The callback requires a current parent and numeric -1 in
`chosenOperation`. In mode 0, the `Button_Operate` sender sets the
child operation to 1 and passes 1 to the parent `setRecipeOperation`.
The `Button_Back` sender sets and passes 0. The current parent owns the
confirmation result and closes the recipe child by name.

On admitted `UILuaCommands.Cancel` the separate callback applies the
same opening guards. A sender other than `Button_Back` requests focus on
Back and returns. In mode 0, the `Button_Back` sender sets and passes
operation 0. A widget-level Escape delivery can therefore request Back
focus before it declines the recipe.

The Button Click path retains the default kind-0 record when no parameter
was assigned. A plain named subscription whose template key equals the
form root passes nil in the first Lua argument. The remaining arguments
are the actual sender and command, with zero parameter values. That is
`(nil, "Button_Operate", "UILuaCommands.Operate")` for an admitted
root-scoped Operate Button delivery, and the same shape with `Button_Back`
for an admitted Back Button delivery. The native target route determines
the recipient, including the current focus fallback in an active Window.
[Default Button target and parameter](https://github.com/XIVLegacy/xivl-decomp/blob/a580ee8c6cb2de2a4d130e44d799f32f36c760b1/docs/resource/sqwt-command-parameter-consumer.md#actionmenu-arrow-target-fallback) and [Lua argument construction](https://github.com/XIVLegacy/xivl-decomp/blob/a580ee8c6cb2de2a4d130e44d799f32f36c760b1/docs/resource/sqwt-command-parameter-consumer.md#script-entry).

| Original locator | Observation |
| --- | --- |
| CraftRecipe `root/proto0` PCs 76-81, `0x39E-0x3B2` | Named Operate and Back confirm registrations |
| CraftRecipe `root/proto0` PCs 85-90 and 94-95, `0x3C2-0x3D6` and `0x3E6-0x3EA` | Named Cancel and separate root registration |
| Common WidgetBase `root/proto56` PCs 0-5, `0x432F-0x4343` | Priority-5 Operate helper |
| Common WidgetBase `root/proto58` PCs 0-8, `0x4435-0x4455` | Priority-5 Cancel helper and root default |
| CraftRecipe `root/proto3` PCs 10-21 and 71-82, `0xC20-0xC4C` and `0xD14-0xD40` | Mode-0 footer Operate and Back write 1 and 0 |
| CraftRecipe `root/proto2` PCs 0-25, `0x9CC-0xA30` | Cancel guards, focus Back branch and mode-0 decline |

The input identities are in the [LPB manifest](../manifests/retail_lua_coverage.json)
under `n1635q/7s94qs571u5n1635q.le.lpb` and
`n1635q/n1635q89r57y9rr_7vxxvw.le.lpb`. The form and script establish the
candidate receivers and their local branches. The first retail focus
recipient on an attended press remains unmeasured.
