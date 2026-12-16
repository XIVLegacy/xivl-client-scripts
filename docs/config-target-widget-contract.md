# ConfigTargetWidget contract

`ConfigTargetWidget` is a configuration child of the Configuration window. It
installs controls, requests control work-index assignments and opens a reset
ask. This page records only its opener and close shape. The control dispatch
is not traced here.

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
