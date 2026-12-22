# Desktop widget modes, HUD visibility and control lock

`DesktopWidget.setDesktopModeDetail` turns one desktop mode into a target
cursor mask, a control lock, a set of permitted widgets and a set of widget
types that may still open. The player's event and command callbacks order two
of those modes. This page records the per-mode values, those callbacks and
the commands that still act under the lock.

These are recovered Lua contracts. They do not establish when the native
side raises the callbacks, what the native mask, lock and hide calls draw or
block, or any server message.

## Source identity

The inputs are installed resources of client extraction `2012.09.19.0001`,
authenticated against the
[coverage manifest](../manifests/retail_lua_coverage.json).
`tools/retail_script.py` decoded each LPB and the pinned `unluac` JAR
disassembled it. Prototype IDs and PCs are zero-based. PCs count
instructions, excluding labels and directives.

| Decoded path under `lua/scripts/` | Wrapper bytes | Decoded bytes / SHA-256 |
| --- | ---: | --- |
| `widget/desktopwidget_connector.lua` | 213487 | 213474 / `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `widget/widgetbaseclass_common.lua` | 32996 | 32983 / `7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b276546af4e6a5de5f` |
| `chara/player/playerbaseclass.lua` | 25846 | 25833 / `1530dc2b53353888ccc6b47f78920ebd2c2d876335b9968196312153b0db464a` |

| Method | Prototype |
| --- | --- |
| `DesktopWidget.setDesktopModeDetail` | connector `root/proto149` |
| `DesktopWidget.setForceVisible`, `setStaticForceVisible` | connector `root/proto150`, `root/proto151` |
| `DesktopWidget.setDefaultWidgetLocation` | connector `root/proto142` |
| `DesktopWidget.processUICommandEvent` | connector `root/proto62` |
| `WidgetBaseClass.getWidgetTypeByIndex`, `forceVisible` | common `root/proto9`, `root/proto47` |
| `PlayerBaseClass._onPreEvent`, `_onPostEvent` | player `root/proto48`, `root/proto49` |
| `PlayerBaseClass._onPreCommand`, `_onPostCommand` | player `root/proto50`, `root/proto51` |

[Desktop widget mode around a cut scene](desktop-widget-cutscene-mode-contract.md)
owns the mode levels, the order and cancel methods, the closing arm shared by
modes 16, 61, 62, 63, 126 and 127, and the log flags.

## Event and command lock

`_onPreEvent` makes these four requests without testing any argument:
`player:_lockPlayerControl()`, `player:_lockLockonControl()`,
`desktopWidget:_lockTargetCursorControl()` and
`desktopWidget:orderDesktopWidgetMode(16)`.

`_onPostEvent` calls `cancelDesktopWidgetMode(16)`,
`closeAllEventModeWidget()`, `_unlockTargetCursorControl()`,
`_unlockLockonControl()` and `_unlockPlayerControl()` in that order.

`_onPreCommand` and `_onPostCommand` make the same requests with mode 32,
only when the command name is exactly `"commandJudgeMode"` or
`"commandContent"`.

Modes 16 and 32 are both level 2 and share one `work.desktopMode` slot. A
cancel of either mode stores 0 in that slot without comparing the stored
mode.

The
[control lock natives](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/chara-desktop-native-contract.md)
own the counter behind `_lockPlayerControl`.

## Modes that apply values

Before it selects values, the method finishes static widget 17, calls
`cancelWidgetCommand`, runs any closing arm, closes a
`RepairEquipmentWidget` whose argument actor is nil, cancels sub-target
selection and resets both casting command entries of static widget 7.

Values are then applied for modes 8, 16, 32, 61, 62, 63, 120, 126 and 127.
For every other value, including 0 and 1, the method returns at PC117 or
PC217 without reaching the apply sequence at PCs 218-395.

"Static" lists the static widget slots passed `true`. "Root" lists the root
slots passed `true` to `setForceVisible`. "Types" lists the entries of
`work.widgetEnableFlag` stored `true`. Every other slot in the apply sequence
receives `false`.

| Mode | Cursor mask and `lockUserControl` | Static | Root | Types |
| ---: | --- | --- | --- | --- |
| 8 | both false | 1-8, 10, 11, 15, 16, 18, 20 | 3-9, 15, 16 | 1-7 |
| 16 | both true | 2-6, 8, 14, 16 | 4-9, 15, 16 | 4, 5, 7 |
| 32 | both true | 2-6, 8, 10, 11, 16 | 4-9, 15, 16 | 4, 5, 7 |
| 61 | both true | 2, 3, 8, 12-14 | 4-9, 15, 16 | 1, 4-7 |
| 62 | both true | 9, 12, 13 | none | 1, 6 |
| 63 | both true | 2, 3, 8, 9, 12-14 | 4-9, 15, 16 | 1, 4-7 |
| 120 | both false | 1-8, 10, 11, 15, 16, 18, 20, 22 | 3 | 1-3, 6, 7 |
| 126 | both true | 2-4, 6, 8, 16 | none | 7 |
| 127 | both true | none | none | none |

Further values from the same sequence:

- The mask value goes to `maskAllTargetCursorDisplay`.
- Static widget 18 is first given the value of static widget 5 and then
  overwritten with the value of static widgets 7 and 15. It is therefore
  false in modes 16 and 32.
- `work.logHideFlag` and `setLogEventHide` are true only in modes 61 and 63.
- The `NpcSayWidget` draw priority is 0.12 in modes 61 and 63 and 0.1
  otherwise.
- `displayNotice` on static widget 16 receives the type 2 value.
- The arm for mode 126 calls `_lockPlayerControl` on the local player each
  time it runs. `cancelDesktopWidgetMode(126)` makes the matching unlock.
- Every applied mode calls `clearCutSceneSkip` before it sets static widgets
  12 and 13, and ends with `changeFocusedWidget(self)` and
  `sendDesktopCommand("RaptureCommands.LogControlPressKeyCancel")`.

Mode 32, and every mode of the shared closing arm, also closes
`PcProfileWidget` on root slot 3 and calls
`updateActionMenuWidget(false, false)`.

`init` orders mode 8. Tutorial mode orders 120 as recorded in the
[tutorial lock contract](tutorial-mode-release-contract.md).

## Visibility and widget types

`forceVisible(false)` sets the widget's `forceHideFlag` and hides it.
`forceVisible(true)` clears the flag and shows the widget only when its own
`visibleFlag` is true. Both recurse into child widgets.
`setForceVisible` does nothing for an empty root slot.

`getWidgetTypeByIndex` maps a root slot to a widget type:

| Root slot | Type |
| --- | ---: |
| 0 | 0 |
| 1 | 1 |
| 2 | 2 |
| 3 | 3 |
| 4, 5 | 4 |
| 6-9, 15, 16 | 5 |
| 10-12 | 6 |
| 13, 14, 17 | 7 |
| any other value | nil |

A type stored `false` refuses a later open through `openWidget` and stops the
show request in the creation callback, as recorded in the
[root slot contract](desktop-widget-root-slots.md#creation-callback). Root
slots 10-14 and 17 are gated this way only, because the apply sequence does
not call `setForceVisible` on them.

## Static widget slots

`setDefaultWidgetLocation` creates these classes. Slots 4 and 7 also receive
a `createStaticChildWidget` request, for `PlayerProfileWidget` and
`ActionGaugeWidget`.

| Slot | Class | Slot | Class |
| ---: | --- | ---: | --- |
| 1 | `MainMenuWidget` | 13 | `CutSceneSkipWarningWidget` |
| 2, 3 | `LogWidget` | 14 | `NpcSayWidget` |
| 4 | `PlayerParameterWidget` | 15 | `ConsoleIconTrayWidget` |
| 5 | `TargetParameterWidget` | 16 | `StatusEffectWidget` |
| 6 | `PartyParameterWidget` | 17 | `ErrorDialogWidget` |
| 7 | `ActionMenuWidget` | 18 | `TargetSelectModeWidget` |
| 8 | `PublicInformDialogWidget` | 19 | `WarningDialogWidget` |
| 9 | `CaptionWidget` | 20 | `PartyBuffEffectWidget` |
| 10 | `MiniMapWidget` | 21 | `PopupHelpWidget` |
| 11 | `SystemTrayWidget` | 22 | `TutorialSuccessWidget` |
| 12 | `CutSceneSkipWidget` | 23 | `ChocoboRentalTimerWidget` |
| | | 24 | `AchievementPopupWidget` |

The apply sequence passes none of slots 17, 19, 21, 23 and 24 to
`setStaticForceVisible`.

## Commands ahead of the lock

`processUICommandEvent` returns when `work.mode` is 1 or less, and when its
control argument is not `_widget`. It tests `work.lockUserControl` at PCs
266-270. These arms act before that test.

| Command | Condition and request |
| --- | --- |
| `UILuaCommands.Cancel` | In a cut scene mode, drives the [skip widgets](cutscene-replay-skip-contract.md) on static slots 12 and 13 |
| `RaptureCommands.Chat`, `Chat2` | Static widget 2 is shown and input is enabled. Starts chat input |
| `UILuaCommands.SendTell`, `ReplayTell`, `ChangeChatMode` | The same log widget condition. Sets the chat mode |
| `UILuaCommands.CloseUserMacro` | Config flag 41 is not true. Hides the user macro |
| `UILuaCommands.ChangeCurrentLinkshell`, `SetCurrentLinkshell` | Changes the current linkshell. The handler returns instead when a `LinkshellMembersListWidget`, `LinkshellListSubWidget` or `LinkshellMenuSubWidget` main menu widget exists |

A command with no arm above returns at the lock test when the lock is true.
The [window shortcut page](desktop-window-shortcut-commands.md#gates-before-the-arms)
records the later gates. The
[target command sounds](desktop-target-command-sounds.md) page records the
lock test on the separate target decision route.
