# TabChanged registrations and reactions for StatusWidget and ItemListWidget

`StatusWidget` and `ItemListWidget` each register `UILuaCommands.TabChanged`
on their tab control. The shared widget classes forward that command to each
widget's `processUICommandDefault` method. These are recovered script
requests from bytecode. They do not establish native delivery, focus,
layout or painting.

The native tab header route, the markup trigger that raises the command and
the arguments of the script entry are owned by
`xivl-decomp:docs/input/sqwt-tab-header-selection.md`.

## Registration

STATIC.

| Widget | Method | PCs | Requests |
| --- | --- | --- | --- |
| `StatusWidget` | `initForm` (`root/proto1`) | 56-59 | `setControlCommandCondition(W,"TabControl_Status","UILuaCommands.TabChanged")` |
| `ItemListWidget` | `initForm` (`root/proto1`) | 24-27 | `setControlCommandCondition(W,"TabControl_ItemList","UILuaCommands.TabChanged")` |

The shared `setControlCommandCondition` (common `root/proto55`, PCs 0-4)
requests `_setUICommandCondition` with the control, the command and the number
5.

## Delivery to the widget method

STATIC. `WidgetBaseClass._onUICommandEvent` (`root/proto6`) receives five
values after `self`. It sets `widgetWork.requestSsdLoadSheet` to nil,
requests `desktopWidget:setThreadOwnerWidget(self)` and then requests
`processUICommandEvent` with the same five values at PCs 6-12. No branch
precedes that call. The rest of the method handles a requested sheet load and
clears the thread owner.

The shared `processUICommandEvent` (common `root/proto13`) compares its third
value, the command, with a fixed list of command strings.
`UILuaCommands.TabChanged` matches none of them. The final arm at PCs 189-195
requests `processUICommandDefault` with the five values unchanged. The path to
that arm has no other condition. In both methods below the command is
therefore the third value after `self`.

## StatusWidget reaction

STATIC. `StatusWidget.processUICommandDefault` (`root/proto71`) tests the
command for `UILuaCommands.TabChanged` at PC 0, with no earlier guard. The
arm reads `getSelectedIndex("TabControl_Status")` again before each
comparison. The index is zero based.

| Index | Requests | PCs |
| ---: | --- | --- |
| 2 | Sets `work.focus` to 0 and reads one `focusToIndex(W,work.focus)` result. It stores the result in `work.index` when it is at least 0, and 0 otherwise. It then requests `displayFocusedItemHelp`. | 2-22 |
| 4 | Requests `updateContents`. | 23-30 |
| 0 | Reads one `_countEnableAchievementTitle` result from `worldMaster:_getMyPlayer()`. When it equals 0 it requests `setWindowFocus` on `TextBlock_SkillRankTitle`, and otherwise on `Button_ChangeAchieve`. | 31-50 |
| Other | No request. | 31-35 |

`init` (`root/proto0`) requests `setSelectedIndex` on `TabControl_Status`
with its first value after `self` when that value is not nil (PCs 124-129).
Whether the resulting native change reaches the method above depends on the
delivery conditions of the native page.

The shared `getSelectedIndex` (common `root/proto113`) tailcalls
`getControlProperty` for the property `SelectedIndex`.

## ItemListWidget reaction

STATIC. The [list rows contract](item-list-widget-contract.md#selection-and-default-gates)
owns the gates of `ItemListWidget.processUICommandDefault`
(`root/proto11`) and its TabChanged arm. In short, the method returns before
any command arm when `work.editWidgetOpen` differs from 0, when
`work.updatecount` is greater than 0 or when
`desktopWidget:checkKeyboardFocused(W)` returns exactly false. The TabChanged
arm stores `getSelectedTab()` in `work.listbox` and requests `changeList`.

`ItemListWidget.getSelectedTab` (`root/proto22`) requests
`getSelectedIndex(W,"TabControl_ItemList")` for one result and returns that
result plus 1 (PCs 0-4).

These gates are script gates only. They do not show that the native tab
control keeps its earlier selection when the method returns early.

## Open items

| Item | Tier | Missing step |
| --- | --- | --- |
| `checkKeyboardFocused` result after a header press while another widget held keyboard focus | UNKNOWN | That the native press sends a focus request landing inside `ItemListWidget`, then that `_getKeyboardFocusedWidget` returns that widget before the TabChanged callback |
| `StatusWidget` presentation after each tab change | UNKNOWN | Native layout and painting after the requests above |

## Source identity and locators

The extraction is retail 1.23b `2012.09.19.0001`. Canonical script
identities are those of [scripts.json](../manifests/scripts.json). Original
resources and decoded payloads matched
[retail_lua_coverage.json](../manifests/retail_lua_coverage.json).

| Canonical source | Bytes / lines | SHA-256 |
| --- | ---: | --- |
| `widget/statuswidget.lua` | 93258 / 4416 | `29a01e8dadae3a9dd57a42d453f21338bcf33aec436fe509f6e565f263151385` |
| `widget/itemlistwidget.lua` | 163059 / 6991 | `7006a5b52342d3f9a1439007b05667fe377a75a72fc8680988675b8e59d6ad01` |
| `widget/widgetbaseclass.lua` | 8518 / 421 | `737a53b0472b510440735cf19a1d0a11fd100e69df7f3eab1178969a3d57b95c` |
| `widget/widgetbaseclass_common.lua` | 69077 / 3361 | `2057f6a4a94071bf8c9f2fa697bc0571b47da14a6bc4919a6d5491005417800f` |

| Original resource | LPB bytes / SHA-256 | Payload bytes / SHA-256 |
| --- | --- | --- |
| `n1635q/rq9qprn1635q.le.lpb` | 36435 / `2809eaf420ced30da99c28786a2fe5ab798050b9d654103cba7b3059926016d4` | 36422 / `9668b0bc032dfcacc3f19f285bb5bd5673ad72c3da8d0fc68e893d087b27bb90` |
| `n1635q/1q5xy1rqn1635q.le.lpb` | 51910 / `f905d03e5b54218f690e37bf36db3f71f289468ff973004e1f030b684115e647` | 51897 / `f92b2bef0eac76acfc8896da338275659e14a8b826d944cc39634eb6defadded` |
| `n1635q/n1635q89r57y9rr.le.lpb` | 4080 / `aad807a42296e93301582defc8f15e4003b8093af672794282cd54950cc556ad` | 4067 / `11e5bab509c4dbbd7e2767d35cdf132a59b5c510c32c2e215f83cac713115140` |
| `n1635q/n1635q89r57y9rr_7vxxvw.le.lpb` | 32996 / `c549f746370366f9827570ee22201516e07a05d91829ca643a2e2ec0c73bcf3c` | 32983 / `7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b276546af4e6a5de5f` |

Prototype indices and PCs are zero-based, and code starts are
decoded-payload offsets with PC n at start plus 4n.

| Method | Resource | Root binding PC | Prototype / code start |
| --- | --- | ---: | --- |
| Status `init` | `statuswidget` | 9 | `root/proto0` / `0xB84` |
| Status `initForm` | `statuswidget` | 12 | `root/proto1` / `0x1068` |
| Status `processUICommandDefault` | `statuswidget` | 222 | `root/proto71` / `0x798F` |
| ItemList `initForm` | `itemlistwidget` | 12 | `root/proto1` / `0x13CB` |
| ItemList `processUICommandDefault` | `itemlistwidget` | 42 | `root/proto11` / `0x25A5` |
| ItemList `getSelectedTab` | `itemlistwidget` | 75 | `root/proto22` / `0x3A11` |
| Base `_onUICommandEvent` | `widgetbaseclass` | 23 | `root/proto6` / `0xA2A` |
| Common `processUICommandEvent` | `widgetbaseclass_common` | 41 | `root/proto13` / `0x26E6` |
| Common `setControlCommandCondition` | `widgetbaseclass_common` | 167 | `root/proto55` / `0x42CA` |
| Common `getSelectedIndex` | `widgetbaseclass_common` | 341 | `root/proto113` / `0x5F38` |

Reproduction uses `tools/retail_script.py:decode_lpb` and the `ChunkReader`
and `instruction` definitions in `tools/build_quest_contracts.py`. Check the
operands of the two registration calls, the unconditional call in
`_onUICommandEvent`, every command comparison and jump target in
`processUICommandEvent`, and the EQ and LE operands of the `StatusWidget` arm.
Retail resources and decompiled bodies stay outside the repository.
