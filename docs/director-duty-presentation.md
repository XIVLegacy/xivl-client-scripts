# Director duty presentation

What director scripts make the client show for a duty: the banner ids, the
caravan escort step values, the content-information HUD verbs, the event
cancel path and the director classes that add nothing of their own. These are
recovered script behaviors. They do not establish when a server sends the
values, or how a widget renders.

The method bodies are in the manifest-listed scripts pinned by
[`scripts.json`](../manifests/scripts.json). Line numbers refer to that
decompiled text. The recovered text loses the branch structure of
`DesktopWidget.updateContentsInformation` and
`CaravanGuardDirector.processUIUpdate`, so their branches below come from an
unluac disassembly of the decoded chunks.

The [content director UI contracts](content-director-ui-contracts.md) own the
director work fields, content-widget slot numbering and the mapping of content
kinds to widgets.

## Banner ids

`DesktopWidget.openPublicEffectWidget(id)`
(`widget/desktopwidget_connector.lua:11594-11696`) first closes root widget
slot 13 if that slot is occupied. It then opens class `SplashEffectWidget` in
the slot, with the window name below.

| Id | Window name | Extra open argument |
| ---: | --- | --- |
| 1 | `RaidDungeonStartWidget` | none |
| 2 | `RaidDungeonSuccessWidget2` | none |
| 3 | `RaidDungeonFailureWidget` | none |
| 4 | `GrandCompanyRecruitWidget1` | 2130706533 |
| 5 | `GrandCompanyRecruitWidget2` | 2130706533 |
| 6 | `GrandCompanyRecruitWidget3` | 2130706533 |
| 13 | `DutyAbandonedWidget` | none |
| 14, 15, 16 | `DutyCommencedWidget1`, `2`, `3` | none |
| 17, 18, 19 | `DutyCompleteWidget1`, `2`, `3` | none |
| 20 | `DutyFailedWidget` | none |

Any other id opens nothing. The slot 13 close has already happened by then. The
open goes through `openWidget`, which can refuse it.

`SplashEffectWidget.init` passes a non-nil first argument to
`DesktopWidget.executeEffect`, which runs it as a chara scheduler on the local
player. That the extra open argument arrives as this first argument is inferred.
The frames between the opener and `init` were not traced. `init` then registers
for `UILuaCommands.AnimationCompleted` and sends `Animation.Start`. The widget
closes itself when that completion arrives. Its `finish` method sends
`Fadeout.Start` (`widget/splasheffectwidget.lua:11-55`).

A server data packet can also name a banner id, through code 3 of the
[numeric data-packet route](tutorial-mode-release-contract.md#numeric-data-packet-route).

## Caravan escort steps

`CaravanGuardDirector.init` takes `(town, placeStart, placeEnd, name1, name2,
name3)` and sets `uiStep` to 0 and `isFinished` to false. It declares these
work tags (`director/caravanguard/caravanguarddirector.lua:11-212`).

| Tag | Synced fields |
| --- | --- |
| `step` | `step`, `finishTime` |
| `progress` | `progressPer` |
| `status` | `chocoboStatus`, `markerX`, `markerY`, `markerZ` |
| `hp` | `chocoboHPStatus` |

`director/caravanguarddirector.lua` is byte-identical to the file cited here.

The banner id by `town` 1, 2 or 3 is 14, 15 or 16 for commencement and 17, 18
or 19 for completion. Another `town` value opens neither.

`processUIInit` (`:215-269`) runs on the `_init` work update. With `step` below
40 it places the group 2 minimap marker, slot 0, at chocobo 1. Otherwise it
opens the commencement banner and does nothing else. This includes steps 80
and 90.

`processUIUpdate(tag)` (`:272-570`, `main/f2`) runs on later updates of the
`work` table and branches on `step`.

| `step` | Behavior |
| --- | --- |
| 20, 30 | Clears the group 2 markers, places slot 0 at chocobo 1 and returns. |
| 40 | Opens the commencement banner when the tag is `step`. |
| 50, 60, 70 | With `uiStep` 0: sets it to 1, requests content information `start` and clears the markers. Later updates depend on the tag, below. |
| 80 | Sets `isFinished`. Clears the markers and places slot 0 at chocobo 1. A `step` tag opens the completion banner. Another tag requests `finish` when `uiStep` is 1. |
| 90 | As step 80, with banner 20 for every town. |
| Any other | When `uiStep` is 1: sets it to 0, requests `finish` and clears the markers. |

With `uiStep` 1 at steps 50, 60 and 70:

| Tag | Request |
| --- | --- |
| `progress` | `update` with row 1 |
| `status` | `update` with row 2, then clears the markers and marks each chocobo whose status is 4 |
| `hp` | `update` with row 3 |
| Any other | none |

`processUIFinalize` (`:573-604`) clears the markers. When `isFinished` is still
false it opens banner 13, the abandon banner. When `uiStep` is 1 it sets it to
0 and requests `finish`. A director that is finalized without reaching step 80
or 90 therefore shows the abandon banner.

`processMapOpenMessage` marks the map navigation widget in group 2 without
clearing it first.

| `step` | Markers |
| --- | --- |
| 20, 30, 80, 90 | Slot 0 at chocobo 1. |
| 70 | Each of chocobos 1-3 with status 4, in consecutive slots from 0. |
| Any other, including 50 and 60 | None. |

The decompiled text shows only the step 90 member of the first set. Both
`CaravanGuardDirector` chunks share this method (`root/proto7` PCs 2-12 and
30, see [equality-chain rendering](unluac-equality-chain-rendering.md)).

## Duty timer inputs

These widget methods write the properties of a `TimerLabel`. Each sets
`IntData.Value0` to 1, `FloatData.Value0` to the finish time minus server time
and `FloatData.Value1` to 0. The meaning of each property is in the pinned
[TimerLabel finding](https://github.com/XIVLegacy/xivl-decomp/blob/ec61ff7a3a6a63c4c167db971ca6870770861bc2/docs/resource/sqwt-timer-label.md#property-inputs):
`FloatData.Value2` is the warning threshold, and `IntData.Value1` and
`IntData.Value2` are the first and second command thresholds.

| Widget method | `FloatData.Value2` | `IntData.Value1` | `IntData.Value2` |
| --- | ---: | ---: | ---: |
| `RaidDungeonExecutionWidget.setTimer` | 300 | 300 | 120 |
| `ChocoboCaravanWidget.setTimer` | 300 | 300 | 120 |
| `HamletDefenseWidget.cmdSetTimer` | 300 | 300 | 120 |
| `GuildleveExecutionWidget.setTimer(finish, other)` | `finish - other`, or 0 when `other` is nil | not written | not written |

## Content information verbs

`DesktopWidget.processUpdateContentsInformation(director, verb, row)`
(`widget/desktopwidget_connector.lua:6508-6550`) reads
`director:getKindContentsInformation()`. A nil kind does nothing.
`DirectorBaseClass` returns no value, so a director that does not override the
method has no content HUD.

| Director classes that override it | Kind |
| --- | ---: |
| `GuildleveBaseClass` and its subclasses, `QuestDirectorGcg70101`, `QuestDirectorGcl70101`, `QuestDirectorGcu70101`, `QuestDirectorNMRush01`, `QuestDirectorNMRush02` | 1 |
| `CaravanGuardDirector` | 2 |

`updateContentsInformation` (`:6553-6649`, `main/f101`) first looks for a
content slot that this director owns with this kind.

| Verb | Director has no slot | Director has a slot |
| --- | --- | --- |
| `start` | Opens the widget in a free slot, if one exists. | Nothing. |
| `update` | Opens the widget in a free slot, if one exists and no create-widget command is playing. | Calls `widget:update(director, row)`, with row 1 when `row` is not a number. Reopens the widget instead when it is missing and no create-widget command is playing. |
| `finish`, `cancel` | Nothing. | Closes the slot. |

Other verbs do nothing. When the verb is `update` and no widget is open yet,
the row is not forwarded. The call only opens the widget.

## Event cancel

`DirectorBaseClass._onEventCancel`
(`director/directorbaseclass.lua:264-278`) calls
`desktopWidget:closeAllOwnedContentWidget(self)`, which closes every one of the
four content slots that this director owns
(`widget/desktopwidget_connector.lua:10954-10969`). It then calls `_resetFade`
on its first parameter after `self` only when the second equals `noticeEvent`.

`InstanceRaidBaseClass` overrides the method
(`director/instanceraid/instanceraidbaseclass.lua:99-106`). The override calls
`_resetFade` unconditionally and does not close content widgets.

No other director script defines `_onEventCancel`.

The native routes that raise the callback are in
`xivl-decomp:docs/event/event-cancel-routes.md`. For a server ordered director
event, s2c `0x0131` selector 4 or 5 raises it only while a delegated function
is running. A warp of the local player can raise it on the same condition.

## Director classes without their own behavior

The following scripts under `director/` define no method, or only an `init`
with an empty body.

| Group | Classes |
| --- | --- |
| `monster/` | Every class, including the Ifrit, Garuda, Moogle and White General directors. |
| `pop/` | Every class. |
| `raidgimmick/` | Every class. |
| `gmevent/` | Every class. |
| `publicraid/` | The classes other than `PublicRaidBaseClass`. |
| `gimmick/` | `GateGimmick`, `NMPopGimmick`. |
| `instanceraid/` | `InstanceRaidAurumVale`, `InstanceRaidBeaconBattle`, `InstanceRaidCuttersCry`, `InstanceRaidDarkMoogle`, `InstanceRaidHyperIfrit`, `InstanceRaidLesserGaruda`, `InstanceRaidNormalGaruda`, `InstanceRaidNormalIfrit`, `InstanceRaidNormalWhiteGeneral`. |
| Top level | `DirectorDefault`, `HalloweenDirector`, `HarvestDirector`, `OpeningDirector`, `ShipDirector`, `SpecialEventDirector`, `RetainerAccessDirector`, `WaveAttackDirector`, `AfterQuestWarpDirector`. |

`PublicRaidBaseClass`, `GimmickBaseClass` and `FirefallFaireDirector` define an
`init` that reserves 24 units of temporary work and nothing else beyond the
superclass call. Each class here has only the behavior that its script base
classes give it. For the instance raid classes that base is
`InstanceRaidBaseClass`. This does not exclude behavior from native code, other
scripts or the server.
