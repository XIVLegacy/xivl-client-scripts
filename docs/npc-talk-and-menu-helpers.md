# NPC talk, menu and salute helpers

`chara/npc/npcbaseclass_event.lua` supplies the talk helpers that quest and
populace scripts call. This page records what each one does with its
arguments.

## say gesture argument

`NpcBaseClass.say(textOwner, row, g, ...)` (`:247-312`) runs at most one
scheduler on the NPC with `_runCharaScheduler` and then calls
`desktopWidget:showMessage(self, 38, textOwner, row, ...)`. The value `g` is
not passed to `showMessage`.

| `g` | Scheduler |
| --- | --- |
| 0 or 6 | `0x1806A000` |
| 1 | `0x18065000` |
| 2 | `0x18066000` |
| 3 | `0x18067000` |
| 4 | `0x18068000` |
| 5 | `0x18069000` |
| 7 | `0x1806B000` |
| 8 | `0x1806C000` |
| -1, nil or any other value | none |

The bytecode has a second `g == 8` test that names `0x1806D000`. The first
test takes every value of 8, so the second arm is never reached. What each
scheduler animates is not established here.

## Talk turn

`startCliantTalkTurn(mode, target, x, y, z)` (`:35-174`) picks an aim point,
reads `angle = self:_getOrientation(aim)` and then acts by mode. A turn is
`_turnDir(self:_getDir() + angle)` followed by `_waitForTurning()`, so `angle`
is relative to the current heading. INFERRED: the unit is radians, since the
two thresholds are 0.523 and 1.047.

| Mode | Aim point | Look | Turn |
| --- | --- | --- | --- |
| 0 | target position | `_lookAtCharacter(target, 1)` | none |
| 1 | target position | `_lookAtCharacter(target, 1)` | only if `abs(angle) > 1.047` |
| 2 | target position | `_lookAtCharacter(target, 1)`, then `(target, 0.25)` | none |
| 3 | `(x, y, z)` | `_lookAtPosition(aim, 1)` | always |
| 4 | `(x, y, z)` | `_lookAtPosition(aim, 1)`, twice | none |
| 5 | `2 * self - target` | `_lookAtPosition(aim, 1)` | always |
| 6 | `2 * self - target` | `_lookAtPosition(aim, 1)`, twice | none |
| 7 | target position | `_lookAtCharacter(target, 0.25)` only if `abs(angle) <= 1.047` | only if `abs(angle) > 1.047` |

Modes 5 and 6 therefore aim away from the target. The 0.523 test that modes
0 to 2 contain selects between two identical calls.

`startCliantTalkTurnNoWait(mode, target)` (`:177-214`) acts on two modes. Mode
1 calls `_lookAtCharacter(target, 1)` and turns without waiting if
`abs(angle) > 1.047`. Mode 2 calls `_lookAtCharacter(target, 0.5)`. Other
modes issue neither a look nor a turn.

`finishCliantTalkTurn` (`:227-237`) calls `_turnBack()` and then
`_cancelLookAt()`.

## switchEvent

`switchEvent(q1, q2, q3, q4, page, pageCount, baseRow)` (`:517-801`) offers
one menu row per quest and returns `(nextPage, choice)`.

The highest non-nil quest argument sets the row count `n`. The option rows are
`baseRow + 1` through `baseRow + n`, and each non-nil quest argument is turned
into its id with `getQuestId` and passed to the menu as a format argument. Row
1049 is appended as entry `n + 1`, except when `pageCount == 1` and `n == 1`.

The menu call is
`desktopWidget:askForEventMode(self, self, nil, 1, paged, true, baseRow, rows,
ids...)`. `paged` is true when `pageCount ~= 1` and false otherwise. When the
1049 entry exists and the menu returns `n + 1`, `choice` becomes -3.

| `pageCount` | `choice` | `nextPage` |
| --- | --- | --- |
| not 1 | -2 | `page - 1`, or `pageCount` when `page == 1` |
| not 1 | -1 | `page + 1`, or 1 when `page == pageCount` |
| not 1 | -3 | -1 |
| not 1 | any other | 0 |
| 1 | -3 | -1 |
| 1 | any other | 0 |

The [PassiveGL producer](passivegl-dialogue-producer.md) records one
two-candidate, one-page use.

## Grand Company salute and rank test

`PlayerBaseClass.getGrandCompanyRank(company)`
(`chara/player/playerbaseclass.lua:282-302`) returns two values from the raw
`_getGrandCompanyRank` result.

| Raw rank | Returns |
| --- | --- |
| 127 | `0, true` |
| 0 or less, or above 100 | `0, false` |
| other | `raw, false` |

The second value is the same test that `isPrebelongGrandCompany` (`:265-279`)
returns.

`NpcBaseClass.doSalute(company, threshold)` (`:839-880`) runs nothing and
returns 0 when the second value is true or the rank is 0. Otherwise it runs
one scheduler on the NPC and returns its id. `company` indexes the tables.

| `company` | `threshold < rank` | `threshold >= rank` |
| ---: | --- | --- |
| 1 | `0x05032000` | `0x151E0000` |
| 2 | `0x05033000` | `0x151E1000` |
| 3 | `0x05034000` | `0x151E2000` |

`isUpperRank(company, threshold)` (`:883-904`) reads the raw rank, replaces 127
with 0 and returns true exactly when `threshold >= rank`.

Which rank numbers are senior, and what the schedulers animate, are not
established here.

## Evidence boundary

These are recovered script branches from retail 1.23b `2012.09.19.0001`.
Line numbers refer to the canonical sources pinned in
[scripts.json](../manifests/scripts.json). Native behavior of the look, turn
and scheduler calls, and any live presentation, were not observed.
