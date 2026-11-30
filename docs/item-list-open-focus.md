# ItemListWidget open path and focus requests

This page records the script requests that open `ItemListWidget` from the main
menu, hide and show its form and request focus. These are recovered Lua
contracts from bytecode. They do not establish native widget creation, native
focus or layout.

The native focus step of the show route, the native read behind
`_getKeyboardFocusedWidget` and the rating of each native link are owned by
`xivl-decomp:docs/input/sqwt-press-focus-script-query.md`.

## Open path

STATIC for each request. Each row covers its own method, and a resolved method
call is assumed to reach the named shared or widget method.

| Step | Method | PCs | Request or gate |
| --- | --- | --- | --- |
| 1 | `MainMenuWidget.processUICommandSelectionChanged` (`root/proto1`) | 1, 38-48 | For the sender `ListBox_MainMenu` and index 4, `desktopWidget:setBazaarActor()` and then `desktopWidget:openMainMenuRootWidget("ItemListWidget",W,true)` |
| 2 | Connector `openMainMenuRootWidget` (`root/proto538`) | 0-15 | Returns one `false` when `D:getStaticWidget(17):isShow()` equals true. Otherwise tailcalls `openRootWidget` with kind 3, the name, the parent, true and the extra arguments |
| 3 | Connector `openRootWidget` (`root/proto535`) | 4-18 | The [root opener](desktop-widget-root-slots.md#occupancy-test-and-root-opener) tests slot 3 and calls `openWidget` |
| 4 | Connector `openWidget` (`root/proto523`) | 0-42 | The [admission contract](content-director-ui-contracts.md#desktop-widget-admission-and-close) calls `openWidgetLocal` |
| 5 | Connector `openWidgetLocal` (`root/proto522`) | 0-44 | The [creation request](content-director-ui-contracts.md#openwidgetlocal-creation-request) calls `commandCreateWidget`. After a true result it can request `setInputEnable(false)` on a shown parent |

The [command forwarding](content-director-ui-contracts.md#commandcreatewidget-forwarding)
leaves Lua through a system command. The route from that request to `_onInit`
is not established here, so the operands that `_onInit` and `init` receive are
not bound to the operands of step 1.

## Hidden write before the first show

STATIC. The shared `initCommon` (common `root/proto0`) requests
`W:setProperty("Visibility","Hidden")` at PCs 55-58. The only branch that skips
it is the test at PCs 46-47 for a selected form name equal to `Desktop`. PCs
48-54 differ only in whether `setWindowName` is requested first. PCs 65-67
store `forceHideFlag` as false.

`isShow` (common `root/proto45`) returns false when `getProperty("Visibility")`
equals `Hidden` or `getProperty("Anime")` equals `Hide`, and true otherwise
(PCs 0-15). The shared `show` below returns early when `isShow` equals true. The
first show request therefore depends on this write, or on another state that
makes `isShow` return something other than exactly true.

## Creation callback and its gates

STATIC. The [creation callback](desktop-widget-root-slots.md#creation-callback)
owns `_onInit` and `processWidgetCreated`. `processWidgetCreated`
(connector `root/proto532`) reaches `W:show()` with no arguments at PCs 59-60
only under all of these:

- `_onInit` makes the callback (`root/proto0`). With a parent operand that is
  not nil and a falsy `parent:_isAlive()` result, it returns before the
  callback and before `_setParentWidget` (PCs 99-105). A live parent reaches
  `_setParentWidget` at PCs 106-108, and a nil parent skips it. It also makes
  no callback for a `DesktopWidget` instance or while
  `desktopWidget:isInitializing()` is truthy (PCs 111-117).
- F is truthy (PCs 17-19). `_onInit` passes true for a nil parent and
  otherwise `not parent:isInitializing()`.
- `W:isCreateCancel()` does not equal true (PCs 9-16).
- `D.work.widgetEnableFlag[W:getWidgetType()]` does not equal false (PCs
  28-35).
- `W:getVisibleFlag()` does not equal false (PCs 36-40).

Before its own show, it requests `show` on each child whose `getVisibleFlag()`
equals true (PCs 41-58). `ItemListWidget.initForm` requests
`initChildWidget(W,"ItemSubWidget",false,true)` (`root/proto1` PCs 61-65). The
shared `initChildWidget` (common `root/proto37`) forwards those operands to
`openInitialChildWidget` after the widget index, the name and the receiver. How
they set the child's visible flag is not traced here.

The body of `processWidgetCreated` makes no `changeFocusedWidget` or
`setKeyboardFocusedControl` request.

## Shared show

STATIC. `show` (common `root/proto40`) takes `(W,a,b,c)`.

| PCs | Request or gate |
| --- | --- |
| 0-4 | A `c` other than exactly true stores `visibleFlag` as true |
| 5-11 | A `forceHideFlag` equal to true returns one `false` |
| 12-17 | An `isShow()` result equal to true returns one `false` |
| 18-23 | `setInputEnable(true)` and `sendCommand("UIOperatorCommands.BeforeLuaShow")` |
| 24-26 | `processBeforeShow(c)` |
| 27-37 | An `a` of exactly false requests `setProperty("Visibility","Visible")`. Every other `a` requests `setProperty("Anime","Show")` |
| 38-43 | `processAfterShow(c)` and `sendCommand("UIOperatorCommands.AfterLuaShow")` |

A call with no arguments therefore takes the `Anime` write at PCs 34-37.
`ItemListWidget.processBeforeShow` (`root/proto5`) jumps to its return when its
argument is not exactly true (PCs 0-1). On this call it requests no
`updateWindowDisplay`. The body of `show` makes no `changeFocusedWidget` or
`setKeyboardFocusedControl` request.

## Initialization focus requests

STATIC. The [list rows contract](item-list-widget-contract.md#focus-and-row-index)
owns `init`, `setInitialData` and the row index helpers.

- `setInitialData` requests `setModal` with the first operand that `init`
  forwards (`root/proto3` PCs 0-2). The value of that operand is not bound
  here.
- It selects list 5 when its second data operand equals 3. Otherwise it selects
  `getSelectedTab()`, or 1 when that is 0. It ends with
  `updateWindowDisplay(W,true)` (PCs 55-57).
- `updateWindowDisplay` (`root/proto15`) requests `updateListFocus` when its
  argument equals true (PCs 32-35).
- `updateListFocus` (`root/proto16`) returns one `false` unless
  `work.updatecount` equals 0 (PCs 0-5). Let n be `work.listbox`. With a first
  `getListBoxFocusNum` result of 0 it requests
  `setWindowFocus("TextBlock_NoContents_"..n)` (PCs 86-88). Otherwise it
  requests `setWindowFocus` with `getListBoxName(n)` (PCs 127-129).

`ItemListWidget.setWindowFocus` (`root/proto18`) replaces the shared method of
that name for this class.

| PCs | Request or gate |
| --- | --- |
| 0-3 | A nil or empty name returns |
| 4-6 | `setLogicalFocus(name)`, which the shared method turns into `setProperty("LogicalFocus",name)` (common `root/proto162`) |
| 7-11 | Reads `desktopWidget:_getKeyboardFocusedWidget()` and compares it with the widget |
| 12-14 | Only on equality, `setKeyboardFocusedControl(name)`, which tailcalls `_setKeyboardFocusedControl(nil,name)` (common `root/proto161`) |

So a call made while the focused widget is another one writes only
`LogicalFocus`. The script does not show which widget holds focus during
initialization. That `ItemListWidget` does not hold it before its first show is
INFERRED. The missing step is the native focus state of a window that is still
hidden.

## What the open path does not show

| Item | Tier | Missing step |
| --- | --- | --- |
| Operands of `_onInit` and `init` on this route | UNKNOWN | The route from the system command to `_onInit` |
| Keyboard focus after the show request | Not a script fact | Owned by `xivl-decomp:docs/input/sqwt-press-focus-script-query.md#window-show-focus-step` |
| Focus requests of other widgets during or after the open | UNKNOWN | The reactions of the parent menu and other owners |

The focus query that the item list gates use,
`DesktopWidget.checkKeyboardFocused`, is on the
[list rows contract](item-list-widget-contract.md#selection-and-default-gates).
Its body returns true only when `_getKeyboardFocusedWidget()` equals the widget
(connector `root/proto121` PCs 0-7).

## Source identity and locators

The extraction is retail 1.23b `2012.09.19.0001`. Canonical script identities
are those of [scripts.json](../manifests/scripts.json). Original resources and
decoded payloads matched
[retail_lua_coverage.json](../manifests/retail_lua_coverage.json).

| Canonical source | Bytes / lines | SHA-256 |
| --- | ---: | --- |
| `widget/mainmenuwidget.lua` | 58470 / 2605 | `7dfd161c2852a56fd598f47469cc2d7597ba9f0e4b228555a09274674b2b4e41` |
| `widget/itemlistwidget.lua` | 163059 / 6991 | `7006a5b52342d3f9a1439007b05667fe377a75a72fc8680988675b8e59d6ad01` |
| `widget/desktopwidget_connector.lua` | 660617 / 26564 | `9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01` |
| `widget/widgetbaseclass.lua` | 8518 / 421 | `737a53b0472b510440735cf19a1d0a11fd100e69df7f3eab1178969a3d57b95c` |
| `widget/widgetbaseclass_common.lua` | 69077 / 3361 | `2057f6a4a94071bf8c9f2fa697bc0571b47da14a6bc4919a6d5491005417800f` |

| Original resource | LPB bytes / SHA-256 | Payload bytes / SHA-256 |
| --- | --- | --- |
| `n1635q/x91wx5wpn1635q.le.lpb` | 19491 / `c0e1782a3ca183fcaa520a16320946f62d3fc861c74978cde19ea20fcd064b0a` | 19478 / `185d856d406d46ba7416444ddc2212b68036f7d56d0ee62148be2567630c90b2` |
| `n1635q/1q5xy1rqn1635q.le.lpb` | 51910 / `f905d03e5b54218f690e37bf36db3f71f289468ff973004e1f030b684115e647` | 51897 / `f92b2bef0eac76acfc8896da338275659e14a8b826d944cc39634eb6defadded` |
| `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | 213487 / `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` | 213474 / `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `n1635q/n1635q89r57y9rr.le.lpb` | 4080 / `aad807a42296e93301582defc8f15e4003b8093af672794282cd54950cc556ad` | 4067 / `11e5bab509c4dbbd7e2767d35cdf132a59b5c510c32c2e215f83cac713115140` |
| `n1635q/n1635q89r57y9rr_7vxxvw.le.lpb` | 32996 / `c549f746370366f9827570ee22201516e07a05d91829ca643a2e2ec0c73bcf3c` | 32983 / `7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b276546af4e6a5de5f` |

Prototype indices and PCs are zero-based, and code starts are decoded-payload
offsets with PC n at start plus 4n.

| Method | Resource | Root binding PC | Prototype / code start |
| --- | --- | ---: | --- |
| MainMenu `processUICommandSelectionChanged` | `x91wx5wpn1635q` | 12 | `root/proto1` / `0xE76` |
| ItemList `init` | `1q5xy1rqn1635q` | 9 | `root/proto0` / `0xC8C` |
| ItemList `initForm` | `1q5xy1rqn1635q` | 12 | `root/proto1` / `0x13CB` |
| ItemList `setInitialData` | `1q5xy1rqn1635q` | 18 | `root/proto3` / `0x1992` |
| ItemList `processBeforeShow` | `1q5xy1rqn1635q` | 24 | `root/proto5` / `0x1CF3` |
| ItemList `updateWindowDisplay` | `1q5xy1rqn1635q` | 54 | `root/proto15` / `0x2C2D` |
| ItemList `updateListFocus` | `1q5xy1rqn1635q` | 57 | `root/proto16` / `0x2DCD` |
| ItemList `setWindowFocus` | `1q5xy1rqn1635q` | 63 | `root/proto18` / `0x35BC` |
| Connector `checkKeyboardFocused` | `65rzqvun1635q_7vww57qvs` | 365 | `root/proto121` / `0x12DBE` |
| Connector `openWidgetLocal` | `65rzqvun1635q_7vww57qvs` | 1836 | `root/proto522` / `0x31D12` |
| Connector `openWidget` | `65rzqvun1635q_7vww57qvs` | 1840 | `root/proto523` / `0x31E52` |
| Connector `processWidgetCreated` | `65rzqvun1635q_7vww57qvs` | 1876 | `root/proto532` / `0x32607` |
| Connector `openRootWidget` | `65rzqvun1635q_7vww57qvs` | 1888 | `root/proto535` / `0x329A4` |
| Connector `openMainMenuRootWidget` | `65rzqvun1635q_7vww57qvs` | 1900 | `root/proto538` / `0x32B2E` |
| Base `_onInit` | `n1635q89r57y9rr` | 5 | `root/proto0` / `0x33C` |
| Common `initCommon` | `n1635q89r57y9rr_7vxxvw` | 2 | `root/proto0` / `0x19FA` |
| Common `initChildWidget` | `n1635q89r57y9rr_7vxxvw` | 113 | `root/proto37` / `0x3556` |
| Common `show` | `n1635q89r57y9rr_7vxxvw` | 122 | `root/proto40` / `0x3696` |
| Common `isShow` | `n1635q89r57y9rr_7vxxvw` | 137 | `root/proto45` / `0x3BBF` |
| Common `setKeyboardFocusedControl` | `n1635q89r57y9rr_7vxxvw` | 485 | `root/proto161` / `0x758B` |
| Common `setLogicalFocus` | `n1635q89r57y9rr_7vxxvw` | 488 | `root/proto162` / `0x75EB` |

Reproduction uses `tools/retail_script.py:decode_lpb` and the `ChunkReader`
and `instruction` definitions in `tools/build_quest_contracts.py`. Check the
index comparison and call operands of the main menu arm, the EQ and TEST
operands and jump targets of the connector gates, the `initCommon` and `show`
branches, and the call operands of the two focus methods. Retail resources and
decompiled bodies stay outside the repository.
