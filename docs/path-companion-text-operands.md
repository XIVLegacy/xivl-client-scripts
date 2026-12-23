# Path companion text operands in Man206 and Man300

`Man206` and `Man300` take the Path companion's values as method operands. The
dialogue methods forward them to `say`, and the SNPC scene methods forward them
to a cut scene. This page maps both sets. In `QuestBaseClass.snpcPreviw`, quest
ID 110014 selects `man20602`, `man20603` or `man20630`, and quest ID 110015
selects `man30020`, `man30030` or `man30040`.

Each statement is marked as read from instructions or data, inferred, or not
established. Text rows are rows of the `man206` and `man300` sheets. No dialogue
text is reproduced here.

## Sources

| Item | SHA-256 | Locator |
| --- | --- | --- |
| `lua/scripts/quest/scenario/man/man206.lua` | `C353741B99093F8A3414D2CD3A668FF356C21EF72F2E01F366184E9BDF934256` | `manifests/scripts.json` |
| `lua/scripts/quest/scenario/man/man300.lua` | `965E584C459535E6862F5534ECBEF2B12FAAF6963441DD3F90494D9286FAFECB` | `manifests/scripts.json` |
| `lua/scripts/chara/npc/npcbaseclass_event.lua` | `5417B1BDF762162CAD240A84715D0FC85958DBE0181B653348A66C02EE4D7C80` | `say`, lines 247-311 |
| `lua/scripts/quest/questbaseclass_common.lua` | `CF61A5687DBC7B6ACCD26C8CD3A138DECC0372FB72518AC6F2054F125BC1465E` | `startSnpcNQCutScene`, lines 105-285, `getSnpcActorClassID`, lines 438-443, and `snpcPreviw`, lines 825-945 |
| `man206.csv` | `7DCE8354D58F5D67DE41B6FBBA3997F8D9D8EB67FF35875B8D42001214E244E5` | `xivl-client-data:manifests/tables.json` |
| `man300.csv` | `4AC67D7FC1A50A75F292FF7A995B4DE0242F85EED5DE42CB4B07DE30CECC6C1B` | `xivl-client-data:manifests/tables.json` |
| `cutReplay.csv` | `2553B82E1F983025E0EE23B2A8FD27E8EA44E228CDA1FE3E45D743B48C584E37` | `xivl-client-data:manifests/tables.json` |

## Dialogue methods

In the tables, `self` is the quest object. The method operands after `self`
are listed in order.

| Method and lines | Operands after `self` | `say` rows without extra arguments | `say` rows with both extra arguments |
| --- | --- | --- | --- |
| `Man206.processEvent001_2`, 275-299 | player, actor, value 1, value 2 | 282 | 283 |
| `Man206.processEvent010_2`, 547-571 | player, actor, value 1, value 2 | 306, after row 305 | 305 |
| `Man300.pEStart`, 190-247 | player, actor, value 1, value 2 | 9, 516, 10 or 520 | 293, 294 |
| `Man300.processEvent005_8`, 414-438 | player, actor, value 1, value 2 | 295 | 296 |

Read from instructions: the method operand order and row literals. Each call
has the form `actor:say(self, row, 0)`, with `value1, value2` appended for the
last column. `Man300.pEStart` says rows 10, 293 and 294 when
`showQuestInfomation` returns 1, and row 520 otherwise. It returns that result.

Read from instructions: `NpcBaseClass.say` takes the text owner, row and
gesture, then passes the owner, row and remaining arguments to
`desktopWidget:showMessage` with open variadic forwarding. So `value1` and
`value2` are the first and second values after the row. How `showMessage`
forwards them is in
[WorldMaster message arguments](worldmaster-message-arguments.md). That the
native message path turns them into text arguments 1 and 2 is inferred, as is
that the actors in these calls use this `say`. The names player and actor are
inferred from use: the actor receives `say`, and the player is passed to
`startCliantTalkTurn`.

## Rows that read a supplied value

`EA 02` is a reference to supplied string argument 1. The one-based selection
and the string type requirement are in
`xivl-decomp:docs/resource/sqwt-plain-text-reference-lookup.md`, SQTP-04.

| Sheet row | Languages that read argument 1 | Route |
| --- | --- | --- |
| `man206` 283 | ja, en, de, fr | `processEvent001_2` |
| `man206` 305 | ja, en, de, fr, zh | `processEvent010_2` |
| `man300` 1 | ja, en, de, fr, zh | No `man300` method names the row |
| `man300` 293 | ja, en, de, zh | `pEStart` |
| `man300` 294 | fr | `pEStart` |
| `man300` 296 | ja, de, zh | `processEvent005_8` |

Read from data: the table lists every `man206` and `man300` row with a local
(`E8` or `EA`) argument reference in any of the five text columns. All of them
read string argument 1. No row in either sheet reads argument 2 or an integer
argument.

Inferred: argument 1 is the companion's nickname. The rows use it as the
companion's name, and the scene operand in the same position is the replay
nickname below.

Not established: the meaning of `value2` in the dialogue methods. The two
sheets give it no visible effect. Its type and value in retail traffic are not
established.

Inferred from SQTP-04: an integer in place of `value1` fails the string type
check, and a missing `value1` yields an empty name.

Row `man300` 1 is consistent with an NPC linkshell message. The route would be
`tellByNpcLinkshellChat(source, owner, row, ...)`, which passes the tail after
`row` to `showLog` (see [named script log lines](named-script-log-lines.md)).
The row then needs the nickname as its first tail argument. No shipped
`man300` method makes that call, so the retail sender and route are not
established.

## Player name and sex are not method operands

Read from data: these sheets also read global string 1 (`EB 02`) and branch on
global integer 4 (`E9 05`). A few rows also branch on global integer 11
(`E9 0C`). Read from instructions: `E9` and `EB` use the
formatter's own vector, not the supplied arguments (SQTP-04, and
`xivl-decomp:docs/resource/rich-text-global-parameters.md`, GP-05).

Inferred from the row variants: global string 1 is the player's name, with a
split that keeps one word of it, and global integer 4 is the player's sex. The
methods take no operand for any of these globals.

No row in either sheet takes a class name as a supplied argument.

## SNPC scene methods

| Method | Scene | `cutReplay` row | Operands after the common five |
| --- | --- | --- | --- |
| `Man206.pE12` | `man20602` | 11001403 | None |
| `Man206.pE13` | `man20603` | 11001404 | None |
| `Man206.pE20` | `man20620` | 11001406 | None |
| `Man206.pE30` | `man20630` | 11001407 | None |
| `Man300.pE20` | `man30020` | 11001503 | None |
| `Man300.pE30` | `man30030` | 11001504 | Fade selector, not passed to the scene |
| `Man300.pE40` | `man30040` | 11001505 | None |
| `Man300.pE50` | `man30050` | 11001506 | One value passed to the scene |
| `Man300.pE60` | `man30060` | 11001507 | None |

The common operand order after `self` is player, actor, then the five values
below. The replay columns are read from data in
`xivl-client-data:csv/cutReplay.csv`, columns 8 to 12 of each row. The meaning
of each code is in the
[replay argument helper](cutscene-replay-skip-contract.md#quest-replay-argument-helper).

| Operand | Method treatment | Replay code and source | Inferred meaning |
| --- | --- | --- | --- |
| 1 | Passed to `startSnpcNQCutScene` | -201, `_getCutSceneReplaySnpcNickname` | Companion nickname |
| 2 | Passed through `getSnpcActorClassID`, which adds 1070000 | -202, `_getCutSceneReplaySnpcCoordinate` | Companion coordinate, the offset of its actor class from 1070000 |
| 3 | Passed unchanged | -203, `_getCutSceneReplaySnpcSkin` | Companion skin |
| 4 | Passed unchanged | -204, `_getCutSceneReplaySnpcPersonality` | Companion personality |
| 5 | Passed unchanged | -205, `getInitialTown` | Player's initial town |

The operand order and treatment are read from instructions. The method bodies
pass the player to the fade calls and do not use the actor operand. The meanings are
inferred from the replay rows, which drive the same scene keys. A replay is a
separate caller, so this does not prove what a retail server sent to the `pE*`
methods. `snpcPreviw` takes its operands in the same order and also converts
the second with `getSnpcActorClassID`.

- `Man300.pE30` uses the default fade-in when its sixth value is `true` and the
  after-warp fade-in otherwise (read from instructions).
- `Man300.pE50` forwards its sixth value to the scene. Replay row 11001506 has
  the literal 10 in that position (read from data). Its meaning is not
  established.
- Scene keys, modes, returns and fades are covered by the
  [Man206 and Man300 sections](quest-event-client-contracts.md#man206-scene-and-return-branches)
  and [scene replay joins](quest-scene-replay-joins.md#snpc-launcher-and-replay-row-joins).

## Not established

- Which event owner or server message invokes each method.
- The value domains of coordinate, skin and personality for these two quests.
- The meaning of dialogue `value2`.
