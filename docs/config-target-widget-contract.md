# ConfigTargetWidget contract

`ConfigTargetWidget` is a configuration child of the Configuration window. It
installs controls, requests control work-index assignments and opens a reset
ask. The two radio groups read and write separate Desktop configuration work
slots.

## Evidence and reproduction

| Item | Identity |
| --- | --- |
| Logical resource | `widget/configtargetwidget` |
| Original LPB | `n1635q/7vw413q9s35qn1635q.le.lpb` |
| LPB | 3,696 bytes; SHA-256 `83af3c1cdb51e5643b1f46ca2c332ab4a8048ace53e0a0df4a8410e48464a954` |
| Decoded Lua 5.1 payload | 3,683 bytes; SHA-256 `5793aacf72d088d83913583a52f265401bdb2a2aae7532fdecadbdc2910743f7` |
| Canonical LF decompile | 8,755 bytes; 407 lines; SHA-256 `4ac9d8f1c4efcbbf4d6e0458d629d9ad8ce1a6ce155e775f167b604333f6649f` |
| Decoder | `tools/retail_script.py` |
| Unluac | `tools/vendor/unluac/unluac_2025_12_23.jar` |

```text
python tools/retail_script.py --input <retail-client-script-root>/n1635q/7vw413q9s35qn1635q.le.lpb --jar tools/vendor/unluac/unluac_2025_12_23.jar --decoded-out <scratch>/configtargetwidget.luac --script-out <scratch>/configtargetwidget.lua
```

## Configuration opener

MEASURED. The Configuration form carrier `widget/ConfigWidget.form` declares
`Button_LockOn` with Command `UILuaCommands.Operate`, Content `@1346` and
SqwtStyle `BTN_basis`, no children and no template, the shape of its
`Button_NamePlate`, `Button_Camera`, `Button_Sound` and `Button_System`
siblings (see [nameplate opener](config-nameplate-widget-contract.md#configuration-opener)).
In `processUICommandOperate` the branch after `Button_NamePlate` tests
`Button_LockOn` and opens `ConfigTargetWidget` as a modal child of the
Configuration root, with the same request and arguments as the NamePlate
branch. The same ConfigWidget form declares `Button_WindowReset`,
`Button_Macro`, `Button_KeyBoard`, `Button_LogColorSetting`, `Button_Map`
and the opener buttons above, each with `UILuaCommands.Operate`.

## Configuration opener branches

OBSERVED. The ConfigWidget `processUICommandOperate` handler (decoded payload
as identified in the
[Configuration menu opener](config-sound-widget-contract.md#configuration-menu-opener))
tests each sender below and requests `desktopWidget:openChildWidget(child,
self, true)` with the same arguments, discarding results. `init` registers all
eleven buttons through `setConfirmCondition`.

| Sender | Child class |
| --- | --- |
| `Button_System` | `ConfigSystemWidget` |
| `Button_Sound` | `ConfigSoundWidget` |
| `Button_Camera` | `ConfigCameraWidget` |
| `Button_ChatFilter` | `LogSettingWidget` |
| `Button_LogColorSetting` | `LogColorSettingWidget` |
| `Button_NamePlate` | `ConfigNamePlateWidget` |
| `Button_LockOn` | `ConfigTargetWidget` |
| `Button_Map` | `ConfigMapWidget` |
| `Button_KeyBoard` | `ConfigKeyboardWidget` |
| `Button_Macro` | `UserMacroEditWidget` |
| `Button_WindowReset` | `CommonAskWidget` with question 1347, default answer 2 and answer rows 1348 and 1349 |

## Child shape

MEASURED. `widget/ConfigTargetWidget.form` declares the root
`Window_ConfigTargetWidget`, SqwtStyle `WIN_basis_noDecoration`, selecting
`ControlTemplate_Window_WINBasis`, with a footer `Button_Close`
(`UILuaCommands.WidgetClose`, Content `@1318`, `BTN_basis`) and a
`Button_Reset` (`UILuaCommands.Operate`, Content `@1450`).

OBSERVED. `init` calls `setConfirmCondition` for its controls,
`setCancelCondition()` and `setCloseCondition()` with no argument, then
`setModal(true)`, then `setControlUserWorkInt` for six toggles and `update`.
The method set is `init`, `update`, `reset`, `processUICommandOperate`,
`processUICommandToggleButton`, `initToggleButton` and `processAskResult`. It
overrides no close handler, so the shared
[footer close](config-sound-widget-contract.md#footer-close) route applies as
for the NamePlate child. Native event delivery, pointer admission and visual
completion remain separate conditions.

## Radio group work slots

OBSERVED in the identified LPB. The initializer (prototype 0) calls
`setConfirmCondition` once for each of the six named radios. The Operate
handler (prototype 3) compares its second argument after `self` with the full
control name and requests one `desktopWidget:setConfigWork(slot, value)`
call on a match.

| Controls | Work slot | A | B | C |
| --- | ---: | ---: | ---: | ---: |
| `RadioButton_OperationType_A`, `_B`, `_C` | 13 | 0 | 1 | 2 |
| `RadioButton_CursorType_A`, `_B`, `_C` | 32 | 0 | 1 | 2 |

The handler does not read `IsChecked` before requesting the write.
It neither calls `update` nor clears any other radio in those branches.
The A, B and C comparisons and calls are the first six arms of prototype 3,
before its distinct reset Button arm.

`update` (prototype 1) calls `desktopWidget:getConfigWork(13)` and then
`desktopWidget:getConfigWork(32)`, each with one result. Each result is
compared with numeric 0, 1 and 2. On a match Lua requests
`setChecked(control, true)` for that group's A, B or C radio, respectively.
A result outside those three values makes no radio request for that group.
Lua issues no peer clear. The native checked transition and pointer order
belong to [Button and ToggleButton](https://github.com/XIVLegacy/xivl-decomp/blob/3f675a39f2fa6b2e5c95582fe1c6c6e374034bbc/docs/input/sqwt-pointer-route.md#button-and-togglebutton).
The LPB calls establish the work indices and values.

## Toggle work and current checked value

MEASURED. The installed `client/sqwt/widget/ConfigTargetWidget.form` is 14755
bytes with SHA-256
`b56f2697212db54cba061983466d0b9c25bc8ff28ab0c32ba4352a8cc709b340`.
Basename-keyed SQWT extraction yields 14747 bytes of markup with SHA-256
`51045d8734b3968cbfa7b478f7a80ee8e74d1f017e342da99f141211d5600467`.
Each listed toggle is childless, declares `UILuaCommands.ToggleButton` and
`TOG_config`, and has Width 120 and Height 16. Each leaves CommandTarget,
CommandParameter, ClickMode and Template unset and declares no input binding.

OBSERVED. Init `root/proto0` subscribes each named sender for
`UILuaCommands.ToggleButton` and assigns group 1 control work. WidgetBase
common `root/proto55` passes the name and command to
`_setUICommandCondition` with numeric condition 5. Its
[control work write](desktop-widget-cutscene-mode-contract.md#log-event-hide)
uses `IntData.Value(index - 1)`, so index 1 supplies `IntData.Value0` on
each named control. Read the PCs as zero-based CALL positions in the
identified Target Settings payload.

| Control | Form line | Form IsChecked | Subscribe PC | Assign PC | Work |
| --- | ---: | --- | ---: | ---: | ---: |
| `ToggleButton_DirectTarget` | 88 | True | 3 | 56 | 34 |
| `ToggleButton_AutoLockon` | 97 | True | 7 | 61 | 4 |
| `ToggleButton_TargetBattle` | 106 | True | 11 | 66 | 42 |
| `ToggleButton_UseSubTarget` | 115 | True | 15 | 71 | 43 |
| `ToggleButton_CharacterEdge` | 124 | False | 19 | 76 | 84 |
| `ToggleButton_MouseOverPlate` | 133 | False | 23 | 81 | 83 |

`update` (`root/proto1` PCs 2, 5, 8, 11, 14 and 17) invokes
`initToggleButton` for the same six controls in table order before it reads
the radio settings. `initToggleButton` (`root/proto5`) reads one result
from `getControlUserWorkInt(1,control)` at PC 3. At PCs 9 and 10 it
forwards the complete result tail of `desktopWidget:getConfigFlag(work)`
to `setChecked(control,...)`. The connector's `getConfigFlag`
(`root/proto491`) returns one Boolean, true only for numeric work value 1.
The resulting checked requests use the current store, including for
DirectTarget and TargetBattle, whose authored True differs from their
registered default 0.

On a delivered ToggleButton command the inherited
[WidgetBase dispatcher](config-sound-widget-contract.md#inherited-sound-control-dispatch)
reads the effective `IsChecked` of the sender and passes one checked
result as the last argument of `processUICommandToggleButton`. The
Target Settings callback (`root/proto4`) reads
`getControlUserWorkInt(1,sender)` at PC 3, then requests
`desktopWidget:setConfigFlag(work,checked)` at PC 8. Connector
`setConfigFlag` (`root/proto490`) translates exact Boolean true to 1
and every other value to 0 before requesting `setConfigWork`. The
[native Click order](config-system-widget-contract.md#system-vulgarity-toggle-gesture-and-current-setting)
places the guarded checked transition before dispatch of the retained
command. Hit admission, the effective property write and command delivery
remain conditions on the readback.

## Desktop work mapping

OBSERVED. Desktop connector `getConfigCategory` (`root/proto484`) maps
the work slots to these Lua group and key arguments. The record names,
integer ranges and defaults come from the
[registered store](https://github.com/XIVLegacy/xivl-client-structs/blob/ca9e160327fda9f69b2da317650a683c166aadc3/docs/user-config-store-contract.md#game-store).

| Work | Lua group | Lua key | Record | Range | Default |
| ---: | ---: | ---: | --- | --- | ---: |
| 34 | 3 | 22 | `direct_target` | 0 to 1 | 0 |
| 4 | 1 | 4 | `auto_lock` | 0 to 1 | 1 |
| 13 | 1 | 13 | `target_type` | 0 to 2 | 0 |
| 32 | 3 | 18 | `target_cursor_type` | 0 to 2 | 0 |
| 42 | 3 | 30 | `hate_target_mode` | 0 to 1 | 0 |
| 43 | 3 | 31 | `use_sub_target` | 0 to 1 | 1 |
| 83 | 7 | 14 | `name_plate_target_mouse_over` | 0 to 1 | 0 |
| 84 | 7 | 15 | `target_character_edge` | 0 to 1 | 0 |

`setConfigWork` (prototype 485) compares against the current record, writes a
changed value through `_setUserConfig` and then calls `updateConfigWork`.
On work 13, `updateConfigWork` (prototype 486) calls `cancelLockon` and forwards
the three results of `getDefaultTargetMode` to `setTargetMode`. The other
seven listed work slots have no arm in that method. Independent consumers
of the settings and disk serialization have separate contracts.

The connector is the
[`widget/desktopwidget_connector.lua` manifest row](../manifests/retail_lua_coverage.json).
Its LPB is `n1635q/65rzqvun1635q_7vww57qvs.le.lpb`, 213,487 bytes,
SHA-256 `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425`.
The decoded 213,474-byte Lua payload has SHA-256
`685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621`.

## Restore Defaults confirmation

OBSERVED. The footer `Button_Reset` (form line 142) takes Operate through
the named condition requested by init `root/proto0` PC 44. The
`root/proto3` handler compares the sender to `Button_Reset` at PC 55.
The call at PC 67 (decoded byte 2864, CALL A=6 B=10 C=1) discards results
and supplies eight explicit operands after the Desktop receiver.

```text
desktopWidget:openChildWidget("CommonAskWidget", self, true, nil, 1347, 2, 1348, 1349)
```

The explicit nil reaches the first unused operand of the
[CommonAsk initializer](common-ask-text-request.md#original-initializer-contract).
Question 1347 and ordered answer rows 1348 and 1349 remain separate operands.
Default answer 2 is the requested starting answer, and the
[AfterShow focus request](ask-widget-answer-focus.md#default-answer-and-focus)
names `Item_Answers2/TemplateButton_Answer` when admitted. Native opening,
resolved text and focus delivery remain separate operations.

`processAskResult` (`root/proto6` PCs 0 to 3) compares the received result
with numeric 1 and calls `reset()` only on equality. Answer 2 and cancel
leave the settings alone through this callback. `reset` (`root/proto2`)
calls `desktopWidget:resetConfigWork` eight times at PCs 3 through 31 in
steps of four, in the exact order of the mapping table. It then calls
`update()` at PC 33. Connector `resetConfigWork` (`root/proto489`) reads the
old native value, requests `_resetUserConfig(group,key)`, reads the
current native value, and calls `updateConfigWork(work)` only when the
readback differs. The [native record reset](https://github.com/XIVLegacy/xivl-client-structs/blob/ca9e160327fda9f69b2da317650a683c166aadc3/docs/user-config-store-contract.md#record-model)
supplies the registered default. The Lua sequence establishes neither live
visual settlement nor delivery to later targeting, nameplate or config
file consumers.

The parent ConfigWidget `Button_WindowReset` requests the same prompt
operands with the parent as `self`. The
[ConfigWidget carrier](config-sound-widget-contract.md#configuration-menu-opener)
has that call at `root/proto2` PC 113 (decoded byte 1853). Its own
`processAskResult` (`root/proto4` PCs 0 to 4) sends
`RaptureCommands.ResetWidgetPosition` for numeric answer 1. The
confirmations share their presentation, and each owner decides which
state the accepted result resets.
