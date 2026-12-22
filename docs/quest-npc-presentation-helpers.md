# Shared quest, NPC and Director event helpers

Event scripts call shared base methods for talk turns, gestures, fades and
cutscene starts. This page records what those methods do on the client. It
covers when a helper waits, which a server sees as delayed completion of an
event call, and what a helper returns. Animation, timing in frames and server
behavior are outside this page.

## Source identity

The inputs are installed resources of client extraction `2012.09.19.0001`,
authenticated against the
[coverage manifest](../manifests/retail_lua_coverage.json).

| Decoded path under `lua/scripts/` | Installed resource under `client/script/` | LPB SHA-256 |
| --- | --- | --- |
| `quest/questbaseclass_common.lua` | `tp5rq/tp5rq89r57y9rr_7vxxvw.le.lpb` | `ecc3f7c6fb49df196431494aa5aece95ede1c24ca1325af11ddc993a3836322d` |
| `chara/npc/npcbaseclass_event.lua` | `729s9/wu7/wu789r57y9rr_5o5wq.le.lpb` | `84a5098636ff289f4ecf4e164e84e44890895e8a9005fb102e04929c2bb74bf9` |
| `director/directorbaseclass.lua` | `61s57qvs/61s57qvs89r57y9rr.le.lpb` | `7bca9ccb9f130ea27ea8e43dd94afdb6ba0acf9f133f6294564988a281e72d7b` |

Each LPB was decoded with `tools/retail_script.py` and listed with the
disassembler of the vendored `unluac` JAR. PCs are zero-based.

## NPC talk turn

`NpcBaseClass.startCliantTalkTurn(self, mode, player, x, y, z)` is
`root/proto3`. It chooses a target point by mode:

| Modes | Target |
| --- | --- |
| 0, 1, 2, 7 | `player:_getPos()` |
| 3, 4 | The `x, y, z` operands |
| 5, 6 | The player position mirrored through the NPC position, on all three axes |

It reads `dir = self:_getDir()` and `a = self:_getOrientation(target)`. To turn
means `_turnDir(dir + a)` followed by `_waitForTurning()`.

| Mode | Look | Then | Waits |
| ---: | --- | --- | --- |
| 0 | `_lookAtCharacter(player, 1)` | Nothing | No |
| 1 | `_lookAtCharacter(player, 1)` | Turn when `a` is outside `[-1.047, 1.047]` | When it turns |
| 2 | `_lookAtCharacter(player, 1)` | `_lookAtCharacter(player, 0.25)` | No |
| 7 | `_lookAtCharacter(player, 0.25)`, only when `a` is inside `[-1.047, 1.047]` | Turn when `a` is outside that range | When it turns |
| 3 | `_lookAtPosition(target, 1)` | Turn | Yes |
| 4 | `_lookAtPosition(target, 1)` | `_lookAtPosition(target, 1)` again | No |
| 5 | `_lookAtPosition(target, 1)` | Turn | Yes |
| 6 | `_lookAtPosition(target, 1)` | `_lookAtPosition(target, 1)` again | No |

The method also compares `a` with plus and minus 0.523 before the first look.
Both arms make the same call.

`startCliantTalkTurnNoWait(self, mode, player)` (`root/proto4`) never waits.
Mode 1 looks at the player with weight 1 and calls `_turnDir` when `a` is
outside the 1.047 range. Mode 2 looks with weight 0.5. Other modes do nothing
after reading the position and angle.

`finishCliantTalkTurn` (`root/proto6`) calls `_turnBack` and then
`_cancelLookAt`. The
[NM Rush guide contract](nmrush-guide-director-contract.md) applies modes 1
and 2 to one class.

## NPC say gesture

`NpcBaseClass.say(self, textOwner, row, gesture, ...)` is `root/proto8`. PCs
0-61 start one character scheduler by gesture value, and PCs 62-69 call
`desktopWidget:showMessage(self, 38, textOwner, row, ...)`.

| Gesture | `_runCharaScheduler` operand |
| ---: | ---: |
| 0, 6 | `403087360` |
| 1 | `403066880` |
| 2 | `403070976` |
| 3 | `403075072` |
| 4 | `403079168` |
| 5 | `403083264` |
| 7 | `403091456` |
| 8 | `403095552` |
| -1 or any other value | None |

A second test for gesture 8 names `403099648`. The first test for 8 precedes
it, so that call is unreachable.

## Quest cutscene starts

[`startHQCutScene`](quest-event-client-contracts.md) creates a cutscene,
plays it with selector `1, 62`, always deletes it and returns the second
result. Two sibling wrappers differ.

| Method | Actor | `startCutScene` operands | Delete | Returns |
| --- | --- | --- | --- | --- |
| `startNQCutScene(self, key, mode, ...)` (`root/proto1`) | `worldMaster:createCutScene(key, self)` | `1, 61, mode, ...` | Only when the first result is true | The second result |
| `replayNQCutScene(self, key, mode, ...)` (`root/proto2`) | `worldMaster:_getPendingCutSceneActor()` | `2, 61, mode, ...` | Once, then again when the first result is true | Nothing |

`replayNQCutScene` does not read `key`. A replay through this wrapper returns
no value to its caller.

## Quest fades and exit

| Method | Prototype | Client calls |
| --- | --- | --- |
| `startFadeOutCutSceneDefault(self, player)` | `root/proto6` | `player:_fadeOut(1)`, `player:_waitForFading()` |
| `startFadeInCutSceneDefault(self, player)` | `root/proto7` | `player:_waitForMapLoaded(nil)`, `player:_fadeIn(1)`, `player:_waitForFading()` |
| `startFadeInCutSceneAfterWarp(self, player)` | `root/proto10` | When `self:_getCurrentAreaMaster():_getZoneName()` is `test`, the default fade-in. Otherwise `player:_fadeInAfterWarp()` with no wait in this method |
| `processAfterWarpFadeOutGeneral(self, player)` | `root/proto22` | In zone `test`, the default fade-out twice. Otherwise the default fade-out, `player:_waitForFading()` and the after-warp fade-in |
| `processEventContentExit(self, ...)` | `root/proto35` | `self:_wait(1)` twice, then returns true |

## Quest release result

`processReleaseQuest(self, player, ...)` is `root/proto15`. It calls
`desktopWidget:askSelectReleaseQuestWidget()`.

| Case | Returns |
| --- | --- |
| The widget result is nil | `false` |
| A scenario quest of the player has that quest ID | `true`, then that quest object |
| No scenario quest matches | No values |

`askSelectReleaseQuestWidget` (connector `root/proto185`) opens
`Ask/JournalListWidget` in mode 5 and returns one value, the selected quest
ID, with a result of 0 replaced by nil.

The ask widget (`widget/ask/journallistwidget.lua`, 15297 wrapper bytes,
15284 decoded bytes, SHA-256
`549bc61fe3c206f1dd080057948a201f2824a785d039fb9f97878d8a31491d33`) produces
that result as follows:

- A row selection calls `finish(JournalID)`.
- `processUICommandCancel` (`root/proto1`) and `processUICommandClose`
  (`root/proto2`) call `finish()` with no argument, which stores 0 in
  `work.resultJournalID` in mode 5.
- `getAskResult` (`root/proto6`) returns `work.resultJournalID` alone for
  modes 2, 5, 6 and 7. Mode 3 also returns `work.guildleveFlag`, mode 4
  returns only `work.resultSelectFlag`, and other modes return nil.

Mode 5 lists the [scenario quest rows](guildleve-journal-lifecycle.md#journallistwidget-modes-and-row-arguments)
with no filter on the quest ID. It opens no detail widget, so the
[ID ranges that hide the abandon button](quest-detail-widget-contract.md#initialization-and-mode-branches)
do not apply to this selection. `processReleaseQuest` itself sends no abandon
request. Whether the server refuses such a quest is not established.

The search runs `player:getScenarioQuest(i)` for `i` from 1 to
`player:getScenarioQuestLength()` and stops at the first match of
`getQuestId()`.

## Director event cancel

`DirectorBaseClass._onEventCancel(self, player, eventName, ...)` is
`root/proto14`. It calls `desktopWidget:closeAllOwnedContentWidget(self)`.
It then calls `player:_resetFade()` only when `eventName` is `noticeEvent`.
`InstanceRaidBaseClass` declares its own `_onEventCancel`, which this page does
not describe.
