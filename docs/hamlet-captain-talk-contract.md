# Hamlet captain talk methods

`PopulaceHamletCaptain` holds the dialogue of the three hamlet captains: a
mid-battle discharge offer, two post-battle lines, a reward line and an exit
question. The sheet rows named in the calls are generic numbers that each
captain's selector remaps to its own rows.

## Setup

`initForEvent` calls `_setGroundOn(false)`, requests permanent text data
10160 from sheet `PopulaceHamletCaptain` and declares a `localTextFunc`
string of length 20 (`populacehamletcaptain.lua:11-51`). It sets that string
by actor class id:

| Actor class | `localTextFunc` |
| --- | --- |
| 1500340 | `getAleportText` |
| 1500341 | `getGoldenBazaarText` |
| 1500342 | `getHrystmillText` |

Another id leaves it unset. `getMapMarkerTypeForTalkable` returns 17.

## sayText

`sayText(self, row, scheduler)` (`:253-275`) runs `scheduler` on the actor
when it is not nil, maps `row` through the selector named by `localTextFunc`
and calls `self:say(self, mapped, 0)`. The zero also requests the default
[say scheduler](npc-talk-and-menu-helpers.md#say-gesture-argument). It returns
no value.

## Selectors

Each takes one row number and returns one row number
(`:278-410`). `getHrystmillText` returns its argument. A number not listed is
returned unchanged by the other two.

| Row | `getAleportText` | `getHrystmillText` | `getGoldenBazaarText` |
| ---: | ---: | ---: | ---: |
| 2 | 19 | 2 | 20 |
| 6 | 21 | 6 | 22 |
| 10 | 23 | 10 | 26 |
| 11 | 24 | 11 | 27 |
| 12 | 25 | 12 | 28 |
| 15 | 29 | 15 | 32 |
| 16 | 30 | 16 | 33 |
| 17 | 31 | 17 | 34 |
| 18 | 37 | 18 | 40 |
| 35 | 38 | 35 | 41 |
| 36 | 39 | 36 | 42 |

Rows 3 to 5 and 7 to 9 are menu rows and are not remapped.

## talkInContents

`talkInContents(self, player)` (`:63-142`) starts a talk turn in mode 2,
says row 2 and asks with
`desktopWidget:askForEventMode(nil, nil, self, 2, false, true, 3, {4, 5})`.
The actor supplies the text, row 3 is the question, rows 4 and 5 are the
answers (request discharge, or nothing) and the default is answer 2.

- Answer 1: says row 6, then asks row 7 with answers 8 (leave) and 9 (stay),
  default 2. Answer 1 says row 10, finishes the turn and returns 1. Any other
  result says row 11, then row 12, finishes the turn and returns 2.
- Any other first result, including -3 and 0: says row 12, finishes the turn
  and returns nil.

The `sayText` schedulers are `0x15193000` for row 6 and `0x151AE000` for rows
10 and 11.

## talkAfterContents

`talkAfterContents(self, player)` (`:145-164`) starts a talk turn in mode 2
and says row 15 (scheduler `0x151B2000`) and row 16 (scheduler `0x0502A000`).
It returns no value and does not finish the talk turn.

## talkAfterContentsSupplyReward

`talkAfterContentsSupplyReward(self, player, selector)` (`:167-197`) says one
row with scheduler `0x151B4000`. It does not read `player`, starts no turn
and returns no value.

| `selector` | Generic row | Content of the line |
| --- | ---: | --- |
| nil or any other value | 17 | The player contributed supplies |
| 1 | 18 | Top contribution |
| 2 | 35 | Second-highest contribution |
| 3 | 36 | Third-highest contribution |

## talkAfterContentsExit

`talkAfterContentsExit(self, a1, operand, skipConfirm)` (`:200-250`) does not
read `a1`. It asks `worldMaster` row 52042, whether to end the duty, with
answers 52043 (yes) and 52044 (no), default 2, passing `operand` as the
question's formatter value. When the answer is 1 and the fourth argument is
exactly false, it asks row 52087, whether to abandon the duty and discard
unobtained items, with the same answers and operand. It then finishes the
talk turn and returns one boolean.

| First answer | Fourth argument | Second answer | Result |
| --- | --- | --- | --- |
| Not 1 | any | not asked | false |
| 1 | not exactly false, including nil | not asked | true |
| 1 | false | 1 | true |
| 1 | false | not 1 | false |

## Limits

The script does not choose which method runs, define the selector value, or
perform the discharge, reward or exit. Those consumers are not established
here.

## Source identity

Extraction `2012.09.19.0001`. Line numbers refer to
`lua/scripts/chara/npc/populace/populacehamletcaptain.lua` as pinned in
[scripts.json](../manifests/scripts.json). Row roles come from the
`PopulaceHamletCaptain.csv` and `worldMaster.csv` entries of
`xivl-client-data:manifests/tables.json`. Live presentation was not observed.
