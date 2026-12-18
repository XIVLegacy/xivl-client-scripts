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
| `Button_WindowReset` | `CommonAskWidget` with the string rows 1347, 1348 and 1349 and the mode 2 argument |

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

## Desktop work mapping

OBSERVED. Desktop connector `getConfigCategory` (prototype 484) resolves
work 13 to Lua group 1/key 13, `target_type`, and work 32 to Lua group 3/key
18, `target_cursor_type`. Both are integer records with range 0 to 2 and
default 0 in the [registered store](https://github.com/XIVLegacy/xivl-client-structs/blob/ca9e160327fda9f69b2da317650a683c166aadc3/docs/user-config-store-contract.md#game-store).

`setConfigWork` (prototype 485) compares against the current record, writes a
changed value through `_setUserConfig` and then calls `updateConfigWork`.
On work 13, `updateConfigWork` (prototype 486) calls `cancelLockon` and forwards
the three results of `getDefaultTargetMode` to `setTargetMode`. Work 32 has
no arm in that update method. The later consumer of the cursor record and
disk serialization are separate contracts.

The connector is the
[`widget/desktopwidget_connector.lua` manifest row](../manifests/retail_lua_coverage.json).
Its LPB is `n1635q/65rzqvun1635q_7vww57qvs.le.lpb`, 213,487 bytes,
SHA-256 `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425`.
The decoded 213,474-byte Lua payload has SHA-256
`685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621`.
