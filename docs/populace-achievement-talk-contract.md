# Populace achievement talk arms

`PopulaceAchievement` has four talk methods for its NPCs. The script chooses
lines by actor class id and never reads achievement state or Grand Company
membership to pick a method. Which method runs is decided by the caller.

## Shared behavior

`initForEvent` declares a `dummy` integer work field and requests permanent
text data 8000, sheet `populaceAchievement`
(`populaceachievement.lua:11-33`).

Every method starts a talk turn in mode 2 toward the local player, obtained
from `worldMaster:_getMyPlayer()`, and finishes it at the end. See the
[talk helpers](npc-talk-and-menu-helpers.md#talk-turn). NPC lines use
`self:say(self, row, 0)`. None of the methods returns a value and none opens
a menu.

| Method | Arguments after the receiver |
| --- | --- |
| `defTalk` | None |
| `eventNoGC` | None |
| `eventUnlock` | `category` |
| `eventReward` | `A1, A2, A3, A4` |

## defTalk

Lines by actor class id (`:1168-1339`). Ids 1500280 to 1500282 first request
`doSalute(company, 0)` with company 1, 2 or 3.

| Actor class | Rows |
| --- | --- |
| 1500270 | 147, 148 |
| 1500271 | 132 |
| 1500272 | 15 |
| 1500273 | 27, 28 |
| 1500274 | 159, 160 |
| 1500275 | 41 |
| 1500276 | 57, 58 |
| 1500277 | 75, 150 |
| 1500278 | 104, 105, 106 |
| 1500279 | 89, 90 |
| 1500280 to 1500282 | 168 |
| 1500283 | 119, 120 |

Another id gets the turn and no line.

## eventNoGC

`eventNoGC` (`:36-70`) sets company 1, 2 or 3 for ids 1500280, 1500281 and
1500282 and shows row 169 with that number as its formatter operand. Row 169
names the company by the operand. No salute is requested. For another id the
operand is nil.

## eventUnlock

For each listed class, `eventUnlock` (`:73-761`) shows the class lines, then
`worldMaster:say(self, 8, category)`, `worldMaster:say(self, 9, self)` and
`worldMaster:say(self, 10)`. Row 8 announces that an achievement category is
unlocked and resolves a row of `xtx/achievement` from `category`. Rows 9 and
10 are the fixed explanation of achievements and where to view them.

| Actor class | Class rows, in order |
| --- | --- |
| 1500270 | 133 to 139 |
| 1500271 | 121 to 124, 149 |
| 1500272 | 2 to 7 |
| 1500273 | 16 to 19 |
| 1500274 | 153 to 156 |
| 1500275 | 29 to 33 |
| 1500276 | 42 to 47 |
| 1500277 | 59 to 65, 151, 66 |
| 1500278 | 91 to 96 |
| 1500279 | 76 to 79, 152, 80 |
| 1500280 to 1500282 | salute, 161 to 165 |
| 1500283 | 107 to 110 |

Row 162 takes the company number as its operand. Rows 8 to 10 belong to each
listed class, so another id gets the turn and no line.

## eventReward

`eventReward` (`:764-1165`) first plays a class speech only when `A4` is
exactly false. Then it shows row 13 when `A2` is exactly true and row 14
otherwise, both as `worldMaster:say(self, row, A1, A3)`. Row 13 reports an
item received and row 14 a title awarded. The argument contract for the
title row is owned by
`xivl-client-data:docs/title-earn-message-rows.md`.

In the speech the first group of rows is shown, the screen fades out and back
in, the NPC waits 0.5 (except 1500274) and the second group follows. Ids
1500280 to 1500282 salute and speak without a fade or wait.

| Actor class | Before fade | After fade |
| --- | --- | --- |
| 1500270 | 143 | 144 |
| 1500271 | 128 | 129 |
| 1500272 | 11 | 12 |
| 1500273 | 23 | 24 |
| 1500274 | 157 | 158 |
| 1500275 | 37 | 38 |
| 1500276 | 51, 52 | 53, 54 |
| 1500277 | 70 | 71, 72 |
| 1500278 | 100 | 101 |
| 1500279 | 84 | 85, 86 |
| 1500280 to 1500282 | salute, 166, 167 (no fade) | |
| 1500283 | 114 | 115, 116 |

## Grand Company and achievement state

`doSalute` with threshold 0 runs a company scheduler only for a player with a
positive rank in that company, per the
[salute contract](npc-talk-and-menu-helpers.md#grand-company-salute-and-rank-test).
It changes no line, and no line depends on membership. No method
checks whether an achievement is earned or unlocked, or orders these events
against achievement packets. Which state should select `defTalk`,
`eventUnlock`, `eventNoGC` or `eventReward` is not established here.

## Source identity

Extraction `2012.09.19.0001`. Line numbers refer to
`lua/scripts/chara/npc/populace/populaceachievement.lua` as pinned in
[scripts.json](../manifests/scripts.json). Row roles come from the
`populaceAchievement.csv` entry of
`xivl-client-data:manifests/tables.json`. Live presentation was not observed.
