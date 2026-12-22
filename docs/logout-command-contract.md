# Logout command client contract

`LogoutCommand` is static actor `24219`
(`xivl-client-data:manifests/staticactor_class_paths.json`) over
`SystemCommandBaseClass`. This page records its three event methods. It does
not establish when a server calls them or what it does with their results.

## Methods

`canFire` returns true when its second argument after `self` is nil, 1 or 2,
and false otherwise.

`eventConfirm(self, player)` waits 1 and then asks a three-answer question
through `desktopWidget:askForEventMode` with `worldMaster` rows. The call shape
and widget focus are under
[logout confirmation caller](ask-widget-answer-focus.md#logout-confirmation-caller).

| Value | Row | Installed English text |
| --- | ---: | --- |
| Question | 34123 | Do you wish to log out? |
| Answer 1 | 34129 | Exit game. |
| Answer 2 | 34130 | Return to character screen. |
| Answer 3, default | 34131 | Cancel. |

The method returns the one result of that request. A selected answer gives its
position in the list. A cancel gives `-3` under the widget conditions on the
[ask widget](ask-widget-answer-focus.md) page. A server therefore has to treat
both 3 and `-3` as no logout (INFERRED from the answer texts).

`eventCountDown(self)` calls `desktopWidget:askEventModeWidgetYield` for
`Ask/WaitingCountdownWidget` with one requested result and the child arguments
`15`, `worldMaster`, `34135`. Row 34135 reads `Will commence logout once battle
ends.` The method returns every value of that call. Under the
[yield helper and widget contract](aetheryte-list-widget-contract.md#waiting-countdown-widget):

| Outcome | Returned values |
| --- | --- |
| Countdown completes | `true`, 1 |
| Cancel button or cancel command | `true`, 2 |
| Widget does not open or the wait fails | `false` |

The widget sets `ProgressBar_CountDown` maximum and value to the argument times
60. INFERRED: the duration is 15 seconds, given the bar velocity on that page.
INFERRED from row 34135: this step is for a player who is in battle.

`eventLogoutFade(self, player)` calls `player:_wait(2)` and returns nothing.

## Evidence

- `lua/scripts/command/system/logoutcommand.lua`, SHA-256
  `485450e6e31e5617e23bbf4d5816d3a53971d81e90cf004b5161e74f027e2172`, pinned in
  `manifests/scripts.json`.
- `lua/scripts/widget/ask/waitingcountdownwidget.lua`, pinned in
  `manifests/scripts.json`.
- English rows decoded from the installed `worldMaster` sheet, data resource
  `0x03A200BC`, for game version `2012.09.19.0001`.
