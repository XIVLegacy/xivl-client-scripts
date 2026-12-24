# NM reward exchange talk contract

`PopulaceNMReward` is the Rowena exchange actor. `eventTalkStep0` runs the
whole menu on the client and returns a number that names the chosen exchange.
The server does not supply item offers. Every offered item ID is a literal in
the class.

## Arguments

| Method | Arguments after self | Use |
| --- | --- | --- |
| `eventTalkStep0` | `player, mode, extra` | `player` goes to `startCliantTalkTurn(2, player)`. `mode` selects the rumor rows. `extra` is a fixed parameter that no instruction reads. |
| `eventTalkStep0_1` | `player` | Same talk turn, then row 21. |
| `eventTalkStep0_2` | `player, mode` | Same talk turn, then the note handover when `mode == 1`, else a refusal. |

`eventTalkStep0` compares `mode` with `<`, so it must be a number on the rumor
route. `initForEvent` loads text set 3325, `populaceNMReward`. No method reads
a work field.

No client script calls `eventTalkStep0_1` or `eventTalkStep0_2`, and
`eventTalkStep0` does not branch to them. The server selects them by name. The
row text shows their intent: row 21 says exchanges need payment in full, and
the `_2` arms hand over or withhold the Soiled Promissory Note.

## Menus

`askExtendWidget(self, base, count, 1, 1)` shows row `base` as the prompt and
rows `base+1` through `base+count` as options.

The first menu uses base 37 with 7 options.

| Result | Option row | Route |
| ---: | --- | --- |
| 1 | 38, oblations | [Oblation exchange](#oblation-exchange) |
| 2 | 39, runestones | [Runestone exchange](#runestone-exchange) |
| 3 | 40, about yourself | Rows 23, 24, then the first menu again |
| 4 | 41, primal oblations | Rows 29, 30, then the first menu again |
| 5 | 42, runestones | Rows 25, 26, 27, then the first menu again |
| 6 | 43, rumors | [Rumors](#rumors) |
| 7 | 44, nothing | Returns 7 |

A result of -3 also returns 7. Other results show the first menu again.

## Return values

| Return | Meaning on the client |
| --- | --- |
| 101 to 112 | Confirmed runestone item |
| 201 to 207 | Confirmed Ifrit weapon |
| 208 to 214 | Confirmed Moogle weapon |
| 215 to 221 | Confirmed Garuda weapon |
| 300 | Confirmed Soiled Promissory Note exchange |
| 4 | Left the oblation primal menu |
| 7 | Left the first menu |
| 8 | Left an oblation item picker |
| 13 | Left the runestone item picker |

These are selections. No method on this route changes inventory, checks a
balance or reads an answer from the server.

The return of 300 does not call `finishCliantTalkTurn`. The other returns in
the table do.

## Oblation exchange

A second menu uses base 46 with 4 options: Ifrit, Moogle, Garuda and none.
None, -1 and -3 say row 2 and return 4.

Each primal opens `Ask/RewardSelectWidget` through
`askEventModeWidgetYield(name, 1, self, 3, remembered, ...)` with seven item
IDs. The [widget result](reward-widget-result-contracts.md) is the one-based
row or -1.

| Row | Ifrit, return | Moogle, return | Garuda, return |
| ---: | --- | --- | --- |
| 1 | 4020010, 201 | 4020112, 208 | 4020407, 215 |
| 2 | 4030507, 202 | 4030407, 209 | 4030607, 216 |
| 3 | 4040109, 203 | 4040013, 210 | 4040507, 217 |
| 4 | 4070309, 204 | 4070214, 211 | 4070407, 218 |
| 5 | 4080007, 205 | 4080212, 212 | 4080507, 219 |
| 6 | 5020216, 206 | 5020111, 213 | 5020407, 220 |
| 7 | 5030110, 207 | 5030036, 214 | 5030407, 221 |

After a row is picked, row 17 is said with the item ID, a payment item ID and
a count. The payment arguments are 10011151 (Inferno Totem) and 10 for Ifrit,
10011152 (Kupo Nut Charm) and 10 for Moogle, and 10011154 (Vortex Totem) and
40 for Garuda.

`askExtendWidget(self, 18, 2, 1, 1)` then asks for confirmation. Only result
1 returns the value in the table. Any other result says row 28 and reopens the
same picker at the remembered row.

A picker result of -1 is treated as 8. Result 8 says row 31 and returns 8.
Result -3 says row 22 and returns 8.

## Runestone exchange

The picker takes the same widget call with twelve item IDs. Row 17 is said
with the item ID, the runestone item ID and the count 1.

| Return | Item ID | Item | Runestone item ID |
| ---: | ---: | --- | ---: |
| 101 | 8011709 | Templar's Chain Coif | 10004230 |
| 102 | 8031719 | Templar's Haubergeon | 10004231 |
| 103 | 8081209 | Templar's Sollerets | 10004232 |
| 104 | 8090807 | Templar's Tassets | 10004241 |
| 105 | 8012201 | Buccaneer's Tricorne | 10004233 |
| 106 | 8030716 | Buccaneer's Shirt | 10004234 |
| 107 | 8080817 | Buccaneer's Boots | 10004235 |
| 108 | 8091001 | Buccaneer's Sash | 10004240 |
| 109 | 8011903 | Harlequin's Cap | 10004236 |
| 110 | 8030817 | Harlequin's Acton | 10004237 |
| 111 | 8051016 | Harlequin's Tights | 10004238 |
| 112 | 8090507 | Harlequin's Belt | 10004239 |

Only confirmation 1 adds 100 to the picked row and returns it. Any other
confirmation result says row 22 and reopens the picker.

A picker result of -1 is treated as 13. Result 13 says row 31 and returns 13.
Result -3 says row 22 and returns 13.

## Rumors

`askRestrictChoices(self, 51, ...)` receives six Boolean flags chosen by
`mode`. The result is the original option position, not the displayed one.

| Position | Option row | `mode` 0 | `mode` 1 | `mode` 2 |
| ---: | --- | --- | --- | --- |
| 1 | 52, revival of the old ways | shown | shown | shown |
| 2 | 53, Gerolt | hidden | shown | shown |
| 3 | 54, primal seals | hidden | shown | hidden |
| 4 | 55, note exchange | hidden | shown | hidden |
| 5 | 56, relic weapons | hidden | hidden | shown |
| 6 | 57, nothing | shown | shown | shown |

Any other `mode` sets all six flags false.

- Position 1 says row 45, and rows 33 to 36 when `mode > 0`.
- Position 2 says rows 58 to 63, then 64 to 67 for `mode` 1 or 68 and 69 for
  `mode` 2.
- Position 3 says rows 70 to 74.
- Position 4 asks the row 18 confirmation. Result 1 returns 300. Any other
  result returns to the first menu.
- Position 5 says rows 75 to 78.
- Position 6 returns to the first menu.

Positions 1, 2, 3 and 5 show the rumor menu again. A result that matches no
position, including 0, also shows it again. `NpcBaseClass.askRestrictChoices`
returns 0 when the widget result is not positive.

## Note exchange arms

With `mode == 1`, `eventTalkStep0_2` says rows 79, 80 and 81, opens a public
inform dialog for `worldMaster` row 25248 (key item obtained) with item
2001027, the Soiled Promissory Note, and 1, and notifies the same row. With any
other `mode` it says rows 82 and 83. The presentation does not grant the key
item.

## Not established

- Which `mode` value a server sends for a given quest state.
- The payment items a server removes, and whether the counts in row 17 equal
  the retail cost.
- Which of `_1` and `_2` retail ran for a given failure, and their order
  relative to the return of `eventTalkStep0`.
- The cause of widget result -3.

## Source identity

| Resource | LPB SHA-256 | Decoded payload SHA-256 | Source SHA-256 |
| --- | --- | --- | --- |
| `729s9/wu7/uvupy975/uvupy975wxs5n9s6.le.lpb` (`chara/npc/populace/populacenmreward`) | `be273068d92299801ad09aef4084876d3517b1735dc754e35b06be33f677a39a` | `e25981a5cf07ee723ce178ce23aa55db51bdeef33f02391792f3b54766c68478` | `942eef595213d88ec7d0bd3403da57a4d953468f48312ab17d30ea540295ebae` |
| `729s9/wu7/wu789r57y9rr_5o5wq.le.lpb` (`chara/npc/npcbaseclass_event`) | `84a5098636ff289f4ecf4e164e84e44890895e8a9005fb102e04929c2bb74bf9` | `4a3008dd8d2a91e7eb044e5555d2757468a9097bba5175992fb88f943bd07b6c` | `5417b1bdf762162cad240a84715d0fc85958dbe0181b653348a66c02ee4d7c80` |

The exchange methods are `root/proto1` to `root/proto3`. Row text is from
`xivl-client-data:csv/populaceNMReward.csv` (SHA-256
`4f1b3319f25de706096550bef60cf06d75f4cb05c8f7dc1f37d8bf34c064c9c0`) and item
names from `xivl-client-data:csv/xtx_itemName.csv` (SHA-256
`917c34eb0621b7d7a8261145023d0bb95cd8ca9eb52288ceb66e80d08f0d78c2`). This is
static reading of the decompiled and disassembled payloads, not client
execution.
