# Quest completion history request

`PlayerBaseClass.updateQuestComplete(first, last)`
(`chara/player/playerbaseclass.lua:1642-1727`) requests completion history for
a range. It writes no completion bit itself.

## Request

Either argument may be a quest actor, which is replaced by its `getQuestId`.
Both arguments must fall in the same array.

| Id range | Work group | Index sent |
| --- | --- | --- |
| 110001 through 112048 | `questCompleteS` | `id - 110000` |
| 120001 through 122048 | `questCompleteG` | `id - 120000` |

When `canRequestInformation()` allows it, the method calls
`_updateWork("playerWork", group, firstIndex, lastIndex)`, records the request
and returns true. Otherwise it returns false. A range outside both rows leaves
`group` nil and still reaches that test.

`processUpdateQuestComplete` (`:1730-1753`) converts the two indexes back to ids
and calls `desktopWidget:processUpdateQuestComplete(first, last)`.
`JournalListWidget.requestQuestComplete`
(`widget/ask/journallistwidget.lua:1564-1594`) is one caller. It shows
command-failed text 4311 when the request returns false.

## Local read

`isQuestComplete(idOrActor)` (`:1756-1799`) returns the synchronized boolean
for an id in either range. It returns no value for any other id.

The bytecode sends an id that is above the scenario range on to the
guildleve-range test. The canonical text nests the two tests so that the
second looks unreachable for ids above 110000.

## Evidence boundary

These are recovered script branches from retail 1.23b `2012.09.19.0001`. The
reply that fills the arrays and the server's award rules are not established
here.
