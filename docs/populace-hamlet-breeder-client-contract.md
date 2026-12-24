# Hamlet breeder NPC client contract

`PopulaceHamletBreeder` derives from `NpcBaseClass` and overrides
`initForEvent`, `defTalk`, `xmas`, `select`, `wantTrade`, `wantTradeRenewal`
and `goTrade`. Only the two talk methods do anything visible. The four
selection and trade methods make no calls and return one nil value each.

## Initialization

`initForEvent` calls `initWork` with a first table holding one `dummy` entry
of type `integer32` and an empty second table. It then calls
`_loadTextDataPermanently(1334, "populaceHamletBreeder")`.
`xivl-client-data:manifests/sheet_inventory.csv` lists a sheet of that name.
The row text is not reproduced here.

## Talk methods

`defTalk(player)` and `xmas(player)` each take one argument after the receiver.
Both call `startCliantTalkTurn(2, player)`, say the rows selected by the NPC's
actor class ID, then call `finishCliantTalkTurn`. Each line is
`say(self, row, 0)`, so the NPC is both speaker and text owner. Neither method
opens a menu or returns a value.

The argument name `player` is descriptive. The script only forwards it as the
talk-turn target. The [talk helpers page](npc-talk-and-menu-helpers.md) records
what mode 2, the `say` gesture value 0 and the finish call do.

| Actor class ID | `defTalk` rows, in order | `xmas` row |
| --- | --- | --- |
| 1500011 | 1 | 15 |
| 1500012 | 2 | 16 |
| 1500062 | 3, 9 | 17 |
| 1500063 | 4, 10 | 18 |
| 1500064 | 5, 11 | 19 |
| 1500065 | 6, 12 | 20 |
| 1500066 | 7, 13 | 21 |
| 1500067 | 8, 14 | 22 |

For any other actor class ID, both methods turn and finish without a `say`
call.

## Selection and trade methods

`select`, `wantTrade`, `wantTradeRenewal` and `goTrade` each declare one
argument after the receiver. They make no calls and ignore the argument. The
script therefore names no item ID, price, count, menu code or confirmation
value for any of them. The nil they return cannot authorize a transaction.

Each body starts with `RETURN A=2 B=2`, which returns the single unassigned
register R2. The decompiled text shows the same as a return of an unset local.
The instructions are at offsets `0x7DD`, `0x80D`, `0x83D` and `0x86D` of the
decoded chunk, in the order the methods are named above.

A search of the decoded corpus found no other script that names the class,
`wantTrade`, `wantTradeRenewal` or `goTrade`.

## What is not established

- Whether the server ever calls `select` or the trade methods, and with what
  argument.
- When `xmas` is used instead of `defTalk`. The script holds no date or season
  test.
- Any breeder item exchange, price or reward that retail performed. Empty
  client methods do not show that the server had none, and do not show how one
  would have been presented.
- The rendered text of the listed rows.

## Source identity

The script is `lua/scripts/chara/npc/populace/populacehamletbreeder.lua`,
pinned by `manifests/scripts.json`. The client file is
`client/script/729s9/wu7/uvupy975/uvupy97529xy5q8s5565s.le.lpb`, SHA-256
`170c2736cb34ca6f443407b4f90d2ad60b6c4719a274b39f7da8dc54d64ab259`.
