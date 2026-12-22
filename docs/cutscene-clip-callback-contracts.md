# Cutscene message, choice and effect widget clips

A cutscene scheduler reaches Lua through `CutScene._onOpenUIClip` for
dialogue and choices, and through `_onShowWidgetClip` for overlays. This page
records the operand selection of the `Message` and `Ask` arms and the overlay
name table.

The native side, including the answer path back into the scheduler, is in
`xivl-decomp:docs/event/cutscene-prompt-and-return-register.md`. Rendering,
text resolution and live behavior are outside this page.

## Source identity

The inputs are installed resources of client extraction `2012.09.19.0001`,
authenticated against the
[coverage manifest](../manifests/retail_lua_coverage.json).

| Decoded path under `lua/scripts/` | Installed resource under `client/script/` | LPB SHA-256 |
| --- | --- | --- |
| `gamedata/cutscene_common.lua` | `39x569q9/7pqr75w5_7vxxvw.le.lpb` | `a5279136c0ee8f6ef2342fd22af2b9cd12f9b6aff5a4feff4bc0fc21367f5321` |
| `widget/desktopwidget_connector.lua` | `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` |

Each LPB was decoded with `tools/retail_script.py` and listed with the
disassembler of the vendored `unluac` JAR. PCs are zero-based.

`_onOpenUIClip` is `root/proto2`. Its operands are the receiver, the tag, the
actor class and a variadic tail. Below, operand 1 is the first value of the
tail.

## Message

The arm accepts the tags `Message` and `MessageClip`. Every call is
`desktopWidget:showMessage(speaker, 38, self.work.textOwner, row, ...)`.

### Actor class 6500019

PCs 5-197 treat actor class `6500019` separately.

- `row` is operand 1.
- The speaker is the last string found among operands 4 to 9. When that string
  is empty it becomes `SnpcNoName`. When there is no string the speaker is nil.
- When operand 3 is above 0, the values 7 and 8 are exchanged, then `row`
  becomes `row + v - 1` for that value `v`. A result of 0 or less becomes 1.
- The message operands are operand 6 onward.

Numbers in operands 4 to 8 are copied to locals that the call does not use.

### Other actor classes

PCs 199-283 handle the rest.

- Actor class `1000935` gives the speaker `???`. Every other class uses
  `self:getNameByActorClass`.
- `row` is operand 1.
- When operand 2 is neither nil nor `1070001`, the message operands are operand
  2 onward. Otherwise they are `1, 1, 1`.

Operands 3 and 4 are compared with nil and `1070001`, and the results are not
used.

## Ask

PCs 285-395 handle the tag `Ask`. Operand 1 is the base text row. The
following booleans are one flag per choice. Operand 2 is read as the first
flag without a type test, and the list ends at the next value that is not a
boolean. The remaining values are extra operands.

Choice `i`, counted from 1, is offered when its flag is true, with text row
`base + i`. The method calls
`desktopWidget:askForEventMode(speaker, self, self.work.textOwner, 1, false,
false, base, rows, ...)`, where `speaker` is the actor class argument, `rows`
holds the offered rows and the tail is the extra operands. When the text owner
is a `PopulaceRetainerManager`, the tail is `e, 0, e, 0, 0` for the first extra
operand `e`.

The widget result is a position among the offered rows. The method converts it
to the position of the matching true flag among all flags and returns that. A
result of 0 or less returns 0. A client therefore returns the original choice
number, not the visible line number.

The `QuestInfoAsk` arm is described with the
[quest detail widget route](guildleve-journal-lifecycle.md).

## Effect widgets

`_onShowWidgetClip` is `root/proto5` and `_onHideWidgetClip` is `root/proto6`.
`DesktopWidget.openCutSceneEffectWidget` is `root/proto226`. It returns when
`isWidgetExec(14)` is true. Otherwise it opens `SplashEffectWidget` in slot 14
with the layout for its index.

| Clip name | Index | Layout |
| --- | ---: | --- |
| `2DEffectLocation1` | 1 | `RaidDungeonTitleWidget1` |
| `2DEffectLocation2` | 2 | `RaidDungeonTitleWidget2` |
| `2DEffectContentsSuccess` | 3 | `RaidDungeonSuccessWidget` |
| `2DEffectLocation3` | 4 | `LocationTitleWidget1` |
| `2DEffectLocation4` | 5 | `LocationTitleWidget2` |
| `2DEffectLocation5` | 6 | `LocationTitleWidget3` |
| `2DEffectLocation6` | 7 | `RaidDungeonTitleWidget3` |
| `2DEffectLocation7` | 8 | `RaidDungeonTitleWidget4` |
| `2DEffectDutySuccess1` | 9 | `DutyCompleteWidget4` |
| `2DEffectDutySuccess2` | 10 | `DutyCompleteWidget5` |
| `2DEffectDutySuccess3` | 11 | `DutyCompleteWidget6` |
| `2DEffectLocation8` | 12 | `HamletDefenseTitleWidget1` |
| `2DEffectLocation9` | 13 | `HamletDefenseTitleWidget2` |
| `2DEffectLocation10` | 14 | `HamletDefenseTitleWidget3` |
| `2DEffectLocation11` | 15 | `CastrumNovumTitleWidget` |

Index 3 also passes the operand `2130706534` to the open call. Its meaning is
not established.

The hide method calls `closeCutSceneEffectWidget` for each of these names.
That method (`root/proto227`) calls `finish` on the widget in slot 14 when one
exists. The clip name `NpcSayWidget` instead calls
`desktopWidget:getStaticWidget(14):display` with true on show and false on
hide. Static widget 14 and opened widget slot 14 are separate lookups.
