# Desktop window shortcut commands

`DesktopWidget.processUICommandEvent` answers the `UILuaCommands` window
commands of the key sheet. A menu command asks for one root window, the map
command opens and closes the map, and the two action bar commands are
forwarded to the action bar widget. The gates and toggles below are in the
script. Native delivery of a key to this handler is recorded in
`xivl-decomp:docs/input/window-shortcut-routing.md`.

## Source identity and method

These inputs are from FINAL FANTASY XIV build `2012.09.19.0001`.

| Input or output | Bytes | SHA-256 |
| --- | --- | --- |
| `client/script/n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | 213487 | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` |
| Decoded Lua 5.1 chunk | 213474 | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |

The chunk is `widget/desktopwidget_connector.lua`. `xivl-cli`
`extract-resource --as lpb` recovers it, and the pinned `unluac` JAR
disassembles it. PCs are zero-based and count instructions, excluding labels
and directives. `processUICommandEvent` is `main/f62` and
`processCommandMap` is `main/f171`. The
[ActionMenu page controls](action-menu-page-controls.md) page identifies
`widget/actionmenuwidget.lua`.

## Gates before the arms

STATIC. `main/f62` applies these in order before any arm on this page.

| PCs | Condition | Effect |
| --- | --- | --- |
| 0-4 | `work.mode` is 1 or less | Return |
| 18-20 | The control argument is not `_widget` | Return |
| 266-270 | `work.lockUserControl` is true | Return |
| 271-306 | The tutorial flag is set | Only the menu key, the mode change and `ShortCutActionQuestLSMenu` act |
| 452-456 | `isSubTargetSelectMode()` is true | Return |

In the tutorial arm, PCs 298-302 call
`openMainMenuRootWidget("NpcLinkshellListWidget")` for
`ShortCutActionQuestLSMenu`.

## Desktop arms

STATIC. Command names omit the `UILuaCommands.` prefix. `open(...)` stands for
`openMainMenuRootWidget` on the Desktop.

| Command | PCs | Request |
| --- | --- | --- |
| `MapNavigation` | 467-471 | `processCommandMap()` |
| `ActionBarSlotPrev`, `ActionBarSlotNext` | 506-517 | `getStaticWidget(7):sendCommand` with the command name |
| `ShortCutActionStatusMenu` | 609-614 | `open("StatusWidget")` |
| `ShortCutActionEquipMenu` | 616-621 | `open("EquipWidget")` |
| `ShortCutActionActionMenu` | 623-628 | `open("ActionSettingWidget")` |
| `ShortCutBonusMenu` | 630-635 | `desktopWidget:executePlayerBonusPointAssign()` |
| `ShortCutActionItemMenu` | 637-646 | `setBazaarActor()`, then `open("ItemListWidget", nil, true)` |
| `ShortCutActionJournalMenu` | 648-655 | `open("Ask/JournalListWidget", nil, 1)` |
| `ShortCutAchievementMenu` | 657-662 | `open("AchievementListWidget")` |
| `ShortCutSearchMenu` | 664-669 | `open("PcSearchWidget")` |
| `ShortCutActionPartyMenu` | 671-676 | `open("PartyRootWidget")` |
| `ShortCutActionCommunicationMenu` | 678-683 | `open("CommunityMenuWidget")` |
| `ShortCutActionLinkshellMenu` | 685-692 | `open("Ask/LinkshellListWidget", nil, 1)` |
| `ShortCutActionRetainerMenu` | 694-699 | `open("RetainerListWidget")` |
| `ShortCutActionQuestLSMenu` | 701-706 | `open("NpcLinkshellListWidget")` |
| `ShortCutActionTeleportMenu` | 708-713 | `executePlayerTelepo(0)` |
| `ShortCutActionReturnMenu` | 715-719 | `executePlayerReturn()` |
| `ShortCutActionSupportMenu` | 721-726 | `open("SupportDeskWidget")` |
| `ShortCutActionConfigMenu` | 728-733 | `open("ConfigWidget")` |
| `ShortCutActionLogoutMenu` | 735-739 | `executePlayerLogout()` |
| `ShortCutActionLootMenu` | 741-751 | `setBazaarActor()`, then `open("ItemListWidget", nil, true, 3)` |

The menu arms test nothing about an open window themselves. The refusals of
`openMainMenuRootWidget` and `openRootWidget`, including a busy root slot 3,
are recorded in
`xivl-decomp:docs/script/main-menu-command-route.md`. A menu command therefore
does not close the window it opened.

## Map open and close

STATIC. `processCommandMap` (`main/f171`) is the only toggle among these arms.

1. PCs 0-8 return false when `getStaticWidget(17):isShow()` is true.
2. PCs 9-16 return false unless `getDesktopWidgetMode()` is 8 or 120.
3. PCs 17-27 read `work.rootWidget[3]`. When it is nil, they call
   `openMainMenuRootWidget("MapNavigationWidget", nil, 0)`.
4. PCs 28-34 otherwise call `closeWidgetDirect` on that widget, only when its
   `getWindowName()` is `MapNavigationWidget`.

With another window in root slot 3 the method requests nothing.

## Action bar page keys

STATIC. The connector forwards `ActionBarSlotPrev` and `ActionBarSlotNext` to
static widget 7, the `ActionMenuWidget`, by name. That widget registers both
and changes its slot page as recorded in
[ActionMenu page controls](action-menu-page-controls.md#event-registration-and-page-dispatch).

## Limits

The page records script requests. It does not establish that a requested
widget loads, that a server accepts a player method, or how a retail session
presents any of these windows.
