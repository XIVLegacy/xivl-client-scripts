# Caravan adviser menu contract

`PopulaceCaravanAdviser.adviserAsk` returns the ordinal of a three-option menu,
and `adviserSales(price)` returns the answer of a yes/no ask. The sales ask has
no quantity input. These are local presentation results. They do not establish
a purchase, a gil debit or an item grant.

## Method frames

| Method | Arguments after `self` | Talk turn | Returns |
| --- | --- | --- | --- |
| `adviserDeffault` | none | starts and finishes | nothing |
| `adviserAsk` | none | starts, finishes only on a nil result | one value |
| `adviserAdvise` | none | finishes | nothing |
| `adviserSales` | `price` | neither starts nor finishes, except finishing on a nil result | one value |
| `adviserBuy` | none | finishes | nothing |
| `adviserBuyNG` | none | finishes | nothing |

`initForEvent` loads text bank 7536 as `populaceCaravanAdviser`. Start means
`startCliantTalkTurn(2, player)` with the player read from
`worldMaster:_getMyPlayer()`.

| Method | Presentation in order |
| --- | --- |
| `adviserDeffault` | row 1, scheduler 353964032, row 2 with item 3011317 |
| `adviserAsk` | scheduler 353964032, row 3, the menu below |
| `adviserAdvise` | row 8, scheduler 354086912, row 9 with item 3011317, rows 10 and 11, scheduler 354103296, row 12 |
| `adviserSales` | scheduler 354099200, row 13 with `price`, `worldMaster` message 53013 with `getMoneyOnHand(1000001)`, the ask below |
| `adviserBuy` | scheduler 354107392, row 17 |
| `adviserBuyNG` | scheduler 354041856, a wait of 1 |

Adviser lines use `say(self, row, 0, ...)`. The zero is the helper's third
operand and formatting operands follow it.

## Menu results

`adviserAsk` calls
`worldMaster:askMultipleTextMacro(self, self, 1, 4, 3, 1, true, true, true, 3011317, 1, 3011317, 1, 3011317, 1)`.
The [multiple-text-macro contract](multiple-text-macro-request.md) builds
option rows 5, 6 and 7 from base 4 and count 3. All three admission flags are
true, so a result is the row position. The canonical `AskWidget.askMultiple`
uses the base row 4 as the question and permits cancel.

| Return | Meaning |
| --- | --- |
| 1 | Row 5, asks about caravan security |
| 2 | Row 6, asks to purchase the item |
| 3 | Row 7, "Nothing." |
| nil | The request helper's translation of -3, the widget's cancel value |

Only nil makes the method run scheduler 354041856 and finish the talk turn.
Result 3 leaves the turn open, as does an unmatched value such as the
connector's initial 0.

## Sales ask

`adviserSales` calls
`self:askExtendWidget(self, 14, 2, 1, 2, 3011317)`. The arguments after the
text owner are question row 14, two answers (rows 15 and 16), mode 1 (no
paging, cancel permitted) and default answer 2.

| Return | Meaning |
| --- | --- |
| 1 | Row 15, yes |
| 2 | Row 16, no |
| -3 | Cancel |
| 0 | The connector's value when the selection does not succeed |

The method returns the widget result unchanged. Its nil test does not match -3
or 0, so cancel leaves the talk turn open. No branch compares the player's
money with `price`. The script holds no price literal. Row 13 formats its
operand as a gil amount for one bunch.

## Text operands

| Row | English content |
| --- | --- |
| 2, 9 | Praise the item named by the operand |
| 6 | Asks to purchase the named item |
| 13 | Offers one bunch for the supplied gil amount |
| 14 | Asks whether to buy the named item |
| 17 | Acknowledges a purchase |

Item 3011317 is Gysahl Greens in the `xtx_itemName` sheet.

## Evidence boundary

A search of the 2,671 decoded client chunks for each method name as a string
constant finds the six `adviser` names only in their defining script. The
method bodies show which calls leave a talk turn open. They do not establish
which follow-up the server selects for a given result, the price the retail
server supplied, affordability handling, the quantity granted or rendered
behavior.

## Source identity

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| `chara/npc/populace/populacecaravanadviser.lua` | 5203 | `1cbefc232584d07d9c6c922283fb79aacc2b47c9a28457a04b9b1a6142132952` |
| `client/script/729s9/wu7/uvupy975/uvupy97579s9o9w96o1r5s.le.lpb` | 2473 | `8103f8607b4f5538aa1278660ca6ae2d4574a33383b68243cdfc3ccfd4c9a598` |
| Decoded payload | 2460 | `7992483c774bbd234ecf29f9f1f68a89252d66a1f5b8d84772aad5fdee9c8f37` |

The member matches [scripts.json](../manifests/scripts.json) and the resource
matches [retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
`adviserAsk` and `adviserSales` are `root/proto2` and `root/proto4`, with code at
payload offsets `0x361` and `0x682`. Their original ask calls are PC33
(`0x3e5`) and PC30 (`0x6fa`), and both agree with the canonical source.

The shared helpers come from `chara/npc/npcbaseclass_event.lua`
(`askExtendWidget`, `say`),
`widget/desktopwidget_connector.lua:12093-12138` (`askForEventModeMultiple`)
and `widget/ask/askwidget.lua:251-384` (`askMultiple`), as pinned in
`scripts.json`. The [Request Warden contract](request-warden-event-contract.md#widget-result-production)
owns ask result production.

Text comes from `xivl-client-data` sheet `populaceCaravanAdviser`, pinned in
`xivl-client-data:manifests/tables.json` at 14566 bytes, SHA-256
`f9b0acb86d6b6120ed3850bc0d45ead9c5f0194e1ef52f65a581d650795235f0`.
The row joins are static. Locale selection and formatter execution are not
established.
