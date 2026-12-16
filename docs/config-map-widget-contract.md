# ConfigMapWidget contract

`ConfigMapWidget` is a configuration child of the Configuration window that
holds one transparency Slider, a sample icon and the Restore Defaults and Close
footer Buttons. This page records its opener, its close shape and the
installed method set. The Slider value path and native event delivery are not
traced here.

## Evidence and reproduction

| Item | Identity |
| --- | --- |
| Logical resource | `widget/configmapwidget` |
| Original LPB | `n1635q/7vw413x9un1635q.le.lpb` |
| LPB | 1,984 bytes; SHA-256 `7c43dc5ab03558ec4fe81f7d30b9178de13cfa1480d3eca320d0f5a132639140` |
| Decoded Lua 5.1 payload | 1,971 bytes; SHA-256 `1bcfa266d72ed978ab7d3de78af4a7eb7939bd7ad5f726e53e431398a17207f9` |
| Canonical LF decompile | 3,646 bytes; 173 lines; SHA-256 `d58330d1149204428e8e6d1d522f1dd18f675728bcda1e505a2788e59e0efd92` |
| Decoder | `tools/retail_script.py` |
| Unluac | `tools/vendor/unluac/unluac_2025_12_23.jar` |

```text
python tools/retail_script.py --input <retail-client-script-root>/n1635q/7vw413x9un1635q.le.lpb --jar tools/vendor/unluac/unluac_2025_12_23.jar --decoded-out <scratch>/configmapwidget.luac --script-out <scratch>/configmapwidget.lua
```

The canonical LF decompile equals `lua/scripts/widget/configmapwidget.lua` in
`manifests/scripts.json`.

## Configuration opener

OBSERVED. The ConfigWidget `processUICommandOperate` handler tests
`Button_Map` and requests `desktopWidget:openChildWidget("ConfigMapWidget",
self, true)`, as listed in the
[Configuration opener branches](config-target-widget-contract.md#configuration-opener-branches).

MEASURED. `widget/ConfigWidget.form` declares `Button_Map` with Command
`UILuaCommands.Operate`, Content `@1647` and SqwtStyle `BTN_basis`, no children
and no template, the shape of its `Button_LockOn` sibling.

## Child shape

MEASURED. `widget/ConfigMapWidget.form` declares the root
`Window_ConfigMapWidget`, SqwtStyle `WIN_null`, selecting
`ControlTemplate_Window_WINBasisLight`. The form holds an `IconControl_MapSample`
of width 480 and height 276, a `Grid_TransparencyConfig` with the labels
`TextBlock_0`, `TextBlock_100` and `TextBlock_TransparencyConfig` and a
`Slider_TransparencyConfig` of width 160. It declares a footer `Button_Reset`
(`UILuaCommands.Operate`, Content `@1645`, `BTN_basis`) and a footer
`Button_Close` (`UILuaCommands.WidgetClose`, Content `@1646`, `BTN_basis`).
The form states no `IsModal`.

OBSERVED. `init` calls `setControlCommandCondition` for the Slider with
`UILuaCommands.SliderValueChanged`, `setConfirmCondition("Button_Reset")`,
`setCancelCondition()` and `setCloseCondition()` with no argument, then
`setModal(true)`, then `setControlUserWorkInt(1, "Slider_TransparencyConfig",
72)` and `initControls`. The method set is `init`, `reset`, `initControls`,
`processUICommandOperate`, `processUICommandSliderChange`, `processAskResult`
and `initSliderBar`. It overrides no close handler, so the shared
[footer close](config-sound-widget-contract.md#footer-close) route applies as
for the NamePlate and Target children.

## Reset and Slider requests

OBSERVED. `processUICommandOperate` tests `Button_Reset` and requests
`desktopWidget:openChildWidget("CommonAskWidget", self, true, nil, 1347, 2,
1348, 1349)`. `processAskResult` calls `reset` when its argument is 1. `reset`
requests `desktopWidget:resetConfigWork(72)` and `initControls`.

OBSERVED. `processUICommandSliderChange` for the Slider reads the work index
with `getControlUserWorkInt(1, control)` and the range with `getMaximum`,
requests `desktopWidget:setConfigWork(work, maximum - value)` and
`setVisualOpacity("IconControl_MapSample", (maximum - value) / maximum)`.
`initSliderBar` reads `desktopWidget:getConfigWork(work)` and requests
`setValue(control, maximum - stored)` and the same opacity.

Native event delivery, pointer admission, configuration persistence and visual
completion remain separate conditions.
