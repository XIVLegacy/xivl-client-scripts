# Black marketeer item trade and payment menu contract

`PopulaceBlackMarketeer.eventSellItemAsk` returns 1 to purchase, 2 for a
confirmed item-for-seals trade and 0 to leave. `eventAskMainMenu` returns 1 for
gil, 2 for company seals and 0 to leave. The traded item and the seal amount
are caller arguments, not client literals.

## Method frames

| Method | Arguments after `self` | Talk turn | Returns |
| --- | --- | --- | --- |
| `eventTalkWelcome` | `player` | starts, does not finish | nothing |
| `eventSellItemAsk` | `player`, `itemId`, `sealAmount` | neither | one number |
| `eventAskMainMenu` | one declared argument, unused | neither | one number |
| `eventTalkBye` | `player` | starts, does not finish | nothing |
| `eventTalkStepBreak` | none | finishes | 0 |

`eventTalkWelcome` and `eventTalkBye` call
`startCliantTalkTurn(1, player)`, run scheduler 353959936 and say one row chosen
by `work.townNumber`.

| `work.townNumber` | Welcome row | Bye row |
| --- | ---: | ---: |
| 1 | 2 | 7 |
| 2 | 8 | 9 |
| 3 | 10 | 11 |
| Other | 2 | 7 |

`initForEvent` loads text bank 9904 as `populaceBlackMarketeer` and sets
`townNumber` to 1, 2 or 3 for actor classes 1500293, 1500294 and 1500295.

## Payment menu

`eventAskMainMenu` requests base row 3 with three enabled options. The
[multiple-text-macro contract](multiple-text-macro-request.md) builds option
rows 4, 5 and 6, and the canonical `AskWidget.askMultiple` uses row 3 as the
question with cancel permitted.

| Return | Choice |
| --- | --- |
| 1 | Row 4, gil |
| 2 | Row 5, company seals |
| 0 | Row 6 (result 3 is replaced by 0), or any non-number result such as the nil from cancel |

## Item trade menu

`eventSellItemAsk` first reads `player:_getBelongGrandCompany()`. It then
repeats a menu with base row 12 and option rows 13, 14 and 15. Row 14 receives
`itemId`. All three options are enabled, whatever the company value.

| Selection | Action |
| --- | --- |
| 1, "Purchase items." | Return 1 |
| 2, show the item, with company greater than 0 | Run scheduler 353959936, say row 20 with `itemId` and `sealAmount`, then ask for confirmation |
| 2, with company not greater than 0 | Show the first menu again |
| 3, cancel or any non-number result | Return 0 |

The confirmation requests base row 16 with enabled rows 17 (yes) and 18 (no).
Its question receives `itemId`, `sealAmount`, two zero operands and the company
value. Result 1 returns 2. No, cancel and other results show the first menu
again.

Row 16 names the item from its first operand, groups the amount from its
second and selects Storm, Serpent or Flame Seals from its fifth. The method
does not check that the player holds the item and performs no removal or
grant.

## Evidence boundary

A search of the 2,671 decoded client chunks for string constants finds
`eventSellItemAsk` and `eventTalkBye` only in this script. `eventTalkWelcome`
and `eventAskMainMenu` are shared names. The body does not establish the item
or amount a server supplies, when the server offers the trade, what it invokes
after a return, or rendered behavior. Shop widgets and sheet lookups belong to
the [NPC shop transaction contract](npc-shop-transaction-contract.md) and the
[Grand Company shop lifecycle](grand-company-shop-lifecycle.md).

## Source identity

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| `chara/npc/populace/populaceblackmarketeer.lua` | 14120 | `7a3936a3153254cc80f2b72cd61d8af3c200f0a64ac724e3b120ce1ed65c18f0` |
| `client/script/729s9/wu7/uvupy975/uvupy9758y97zx9sz5q55s.le.lpb` | 5961 | `4c66bc7b9348cceb15230523197be2fbf4528699cfc320f8f495226094368851` |
| Decoded payload | 5948 | `7659bc26905191958e13337d0c16765a96c25e329f3e115b32bb9bd95574fb23` |

The member matches [scripts.json](../manifests/scripts.json) and the resource
matches [retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
`eventSellItemAsk` and `eventAskMainMenu` are `root/proto3` and `root/proto4`,
with code at payload offsets `0x8a3` and `0xabd`. In `proto3`, the menu calls
are PC17 and PC61, the back edge is PC72 to PC3 and PC73 returns the menu
selection. The canonical source agrees.

The widget helpers are `widget/desktopwidget_connector.lua:12093-12138` and
`widget/ask/askwidget.lua:251-384`, pinned in `scripts.json`. The distribution
of operands to the question and rows is read from the canonical widget source.

Text comes from `xivl-client-data` sheet `populaceBlackMarketeer`, pinned in
`xivl-client-data:manifests/tables.json` at 13189 bytes, SHA-256
`abc7c7acccd09f612240ba09e51b0d45b3d7111959ec6041783d4f3a22a4048b`.
The row joins are static. Locale selection and formatter execution are not
established.
