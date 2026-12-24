# Object event door move question

`ObjectEventDoor.eventDoorMoveAsk` asks one yes or no question and returns
the answer scalar. It takes no argument beyond its receiver.

## Text

`initForEvent` requests permanent text data 200, sheet `objectEventDoor`
(`objecteventdoor.lua:11-20`). The sheet has three rows:

| Row | Role |
| ---: | --- |
| 1 | Question: whether to move from this area |
| 2 | Yes |
| 3 | No |

The method reads no actor class, instance or work value, so every actor of
this class asks the same question with the same two answers.

## Call

The method (`objecteventdoor.lua:23-36`) makes one `askExtendWidget` call with
the actor as text provider, base row 1, answer count 2, mode 1 and default
answer 1.

`NpcBaseClass.askExtendWidget` (`npcbaseclass_event.lua:418-493`) builds
answer rows 2 and 3 from base row 1 and count 2. Mode 1 selects no paging and
cancel enabled, and the last operand is the default answer. The
[shared connector](camp-replacement-choice-flow.md#local-completion-result-and-cancellation)
opens `Ask/AskWidget`, which receives
`ask(widget, self, self, 1, false, true, 1, {2, 3})`. The actor supplies the
text for the question and the answers.

## Result

The method returns the connector's one value unchanged. Unlike
`WorldMaster.ask`, this route does not map -3 to nil.

| Outcome | Return value |
| --- | --- |
| Row 2 (yes) operated | 1 |
| Row 3 (no) operated | 2 |
| Cancel | -3 |
| Widget not opened, or selection wait not exactly true | 0 |

The values 1, 2 and -3 follow from the [AskWidget result paths](camp-replacement-choice-flow.md#local-completion-result-and-cancellation).

The method does not start or finish a talk turn, move the player or request
anything further. What a server does with the value is not established here.

## Source identity

Extraction `2012.09.19.0001`. Line numbers refer to
`lua/scripts/chara/npc/object/objecteventdoor.lua` and
`lua/scripts/chara/npc/npcbaseclass_event.lua` as pinned in
[scripts.json](../manifests/scripts.json). Sheet identity is the
`objectEventDoor.csv` entry of `xivl-client-data:manifests/tables.json`.
Native widget behavior and live presentation were not observed.
