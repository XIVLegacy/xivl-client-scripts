# Guildleve history window contract

The Journal's `Button_History` opens `GuildleveHistoryWidget`, a modal child
that asks the server for its leve history once and fills eight leve buttons
from the reply. The page records the opener, the request, the reply route and
the buttons. [Journal list entry points and
history](guildleve-journal-lifecycle.md#journal-list-entry-points-and-history)
holds the surrounding lifecycle.

## Source identity

| Script | Decoded payload SHA-256 |
| --- | --- |
| `widget/ask/journallistwidget.lua` | `549BC61FE3C206F1DD080057948A201F2824A785D039FB9F97878D8A31491D33` |
| `widget/guildlevehistorywidget.lua` | `F520CD90F18BDAD9314648CDEB053A0F109E9BE6E4617B9E6A9E706D468EAE87` |
| `widget/desktopwidget_connector.lua` | `685A0A6DDA2D4AE6FE06A9C684E57EFD7E819938E145CB1A4A65DF56555BD621` |

The [retail coverage manifest](../manifests/retail_lua_coverage.json) holds
each row. PCs are zero-based within the named prototype. Offsets are bytes of
the decoded Lua 5.1 payload.

## Opener

`JournalListWidget.init` registers an Operate condition on `Button_History`
(`root/proto0`, PCs 32-35, offsets `0x000439`-`0x000445`). It hides the
button in mode 7 and in every mode other than 1 and 7 (PCs 79-80 and 100-101,
offsets `0x0004F5`-`0x0004F9` and `0x000549`-`0x00054D`).
`processUICommandOperate` (`root/proto5`, PCs 0-8, offsets
`0x00105D`-`0x00107D`) compares its third argument with `Button_History` and
calls `desktopWidget:openChildWidget("GuildleveHistoryWidget", self, true)`.
No other control has an arm in that handler.

## Window registrations

`GuildleveHistoryWidget.init` (`root/proto0`) registers, for each of
`Button_Leve1` through `Button_Leve8`, an Operate condition and an
`UILuaCommands.EnterFocus` condition, and hides `<button>:Grid_GLPlate` (PCs
44-56, offsets `0x000380`-`0x000398`). It then registers `UILuaCommands.Shown`
on the widget, an Operate condition on `Button_Cancel`, the cancel and close
conditions, modal state true and logical focus on `Button_Cancel` (PCs 57-72,
offsets `0x0003B4`-`0x0003F0`). Every condition value is the integer 5.

## Request

`processUICommandDefault` (`root/proto2`, PCs 0-13, offsets
`0x0006A3`-`0x0006D7`) compares its fourth argument with
`UILuaCommands.Shown` and calls `desktopWidget:executeCommandJournalHistoryInfo()`.
A result of exactly `false` opens the command-failed widget with text 4311.

`DesktopWidget.executeCommandJournalHistoryInfo` (`root/proto189`, PCs 0-14,
offsets `0x018862`-`0x01889A`) reads the player's system command 24212 and
calls `player:command(<command>, "glHist")`. It returns `false` when the
command is absent and otherwise returns the call's result. The call carries
the tag alone. The
[ordinary leve detail request](guildleve-journal-lifecycle.md#journal-list-entry-points-and-history)
calls the same system command with the tag `activegl`.

## Reply route

`DesktopWidget.processRecievedRequestedDataForWidget` (`root/proto102`, three
fixed parameters and varargs) compares its first argument with the tag. The
`glHist` arm (PCs 72-83, offsets `0x01235B`-`0x012387`) calls
`self:getWidget(3, "GuildleveHistoryWidget")` and, for a non-nil widget, calls
`setDetailData(widget, ...)` with the varargs alone. The second fixed
parameter is not forwarded, so the first value after the tag is dropped and
the next eight values become the eight positional ids of `setDetailData`.
The arm leaves the local update value nil, so the common tail that calls
`processUpdateJournalDetailWidget` does not run (PCs 86-87, offsets
`0x012393`-`0x012397`). A nil widget makes the arm a no-op.

`setDetailData` stores each nonzero id in the matching `Button_Leve`
user-work entry and then requests the sheet and skill-icon loads, as
[the lifecycle page](guildleve-journal-lifecycle.md#journal-list-entry-points-and-history)
records. An id above 120000 loads from `passiveGLIconSheet` and its skill
icon from `questSheet`. Any other nonzero id loads from `guildleveUISheet`.

## Buttons

The `EnterFocus` arm (`root/proto2`, PCs 16-21, offsets
`0x0006E3`-`0x0006F7`) calls `setGuildleveInfomation(control)`, which shows the
icon and the title of the hovered leve when its id and skill icon are
nonzero. `processUICommandOperate` (`root/proto1`, PCs 0-4, offsets
`0x000644`-`0x000654`) has one arm, for `Button_Cancel`, which calls `finish`.
`finish` calls `desktopWidget:closeWidgetDirect(self)` (`root/proto4`, PCs
0-4, offsets `0x000823`-`0x000833`). No arm of `GuildleveHistoryWidget` opens a
leve detail from a `Button_Leve` Operate. The client script assigns no
meaning to the dropped first value and fixes no server-side reply layout.
