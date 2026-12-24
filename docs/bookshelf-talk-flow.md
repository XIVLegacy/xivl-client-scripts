# Bookshelf talk flow

`BookShelf.bookTalk(self, player)` runs a client-side menu tree over the
`bookShelf` sheet. The text, rows and branching are fixed in the script. It
returns no value and reads no actor class or instance value.

## Setup and arguments

`initForEvent` requests permanent text data 2733, sheet `bookShelf`, and
calls `_setGroundOn(false)` (`bookshelf.lua:11-24`).

The one argument after the receiver is used only as the player object in the
third branch, which the top menu does not return (below). No operand selects
books, pages or rows.

Messages go through `worldMaster:say(self, row)`, and menus through
`worldMaster:ask` and `worldMaster:askRestrictChoices` with the bookshelf as
text provider. No turn, look or talk-turn call is made.

## Top menu

The method shows row 1 once, then loops on
`worldMaster:askRestrictChoices(self, self, 2, true, true, false, true)`
(`bookshelf.lua:27-60`). The question is row 2. The flags select original
slots 1, 2 and 4, so the answer rows are 3, 4 and 6 and row 5 is not offered.
The helper returns the original slot number, and nil for cancel.

| Result | Action |
| --- | --- |
| nil or 4 | Return |
| 1 | Show row 7, then the first book menu |
| 2 | Show row 27, then the second book menu |
| 3 | Third branch. The helper cannot return 3 because slot 3 is off |
| Any other value, including 0 | Ask the top menu again |

The four flags are followed by no other argument. The
[restricted-choice arity boundary](aetheryte-restricted-choice-flow.md#caller-and-prefix-scan-arity)
applies to this call: the helper's scan reaches an exhausted `select` passed
to `type`. The table above assumes the scan completes, which depends on the
installed `type` and `select` bindings and is not established here.

## First book menu

`worldMaster:ask(self, self, 8, 7)` asks row 8 with answer rows 9 to 15
(`bookshelf.lua:64-178`). Each answer shows rows and asks again. Cancel
(nil) or answer 7 returns to the top menu.

| Answer | Rows shown in order |
| ---: | --- |
| 1 | 16, 78 |
| 2 | 17 |
| 3 | 18, 79 |
| 4 | 19, 20, 80, 21 |
| 5 | 22, 23 |
| 6 | 24, 81, 25, 26 |

## Second book menu

`worldMaster:ask(self, self, 28, 5)` asks row 28 with answer rows 29 to 33
(`bookshelf.lua:180-214`). Answers 1 to 4 show rows 34, 35, 36 and 37 in that
order and ask again. Cancel or answer 5 returns to the top menu.

In both book menus a 0 result (open failure) matches no case and the menu is
asked again.

## Third branch

The script holds a branch for top result 3 (`bookshelf.lua:215-316`) that
the flags above do not reach. It shows row 38, calls
`player:_canGetTrophy()` and discards the result, shows row 39 and asks row
40 with answers 41 to 44, where 44 or cancel leaves. Answers 1 to 3 each
offer a list of trophy ids:

| Answer | Trophy ids, list order | Restricted-menu base row |
| ---: | --- | ---: |
| 1 | 25 down to 17 | 46 |
| 2 | 16 down to 8 | 57 |
| 3 | 7 down to 1 | 68 |

Ids for which `player:_isAchievedTrophy(id)` is true are flagged off and one
extra always-on entry follows the list. If any id is unachieved, the menu is
shown. A result other than nil or the extra entry is converted to an id and
passed to `player:_achieveTrophy(id)`, followed by row 77. If no id is
unachieved, row 45 is shown.
The trophy natives and their server effect are not established here.

## Close behavior

The two reachable branches call only the message and menu helpers. The method
returns no value. How the event turn is closed is outside this script.

## Source identity

Extraction `2012.09.19.0001`. Line numbers refer to
`lua/scripts/chara/npc/object/bookshelf.lua` and
`lua/scripts/world/worldmaster_event.lua` as pinned in
[scripts.json](../manifests/scripts.json). Sheet rows come from the
`bookShelf.csv` entry of `xivl-client-data:manifests/tables.json`. Live
presentation was not observed.
