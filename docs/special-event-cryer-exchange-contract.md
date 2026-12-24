# Special event cryer crystal exchange contract

`PopulaceSpecialEventCryer.eventTalkCrystalExchange` returns 1 for a confirmed
crystal exchange, 2 for a confirmed cluster exchange and 0 otherwise. The
client passes fixed item, seal and count operands into the offer text. It reads
no inventory and performs no exchange. The server owns ownership checks,
consumption and seal grants.

## Method frames

| Method | Arguments after `self` | Returns |
| --- | --- | --- |
| `eventTalkStep0` | `variant` | nothing |
| `eventTalkNotGCmenber` | `company` | nothing |
| `eventTalkCrystalExchange` | `player`, `company`, `offer` | one number |
| `eventTalkCsOverflow` | `player`, `company` | nothing |
| `eventTalkCrystalExchange2` | `player`, `company` | nothing |

`initForEvent` loads text bank 6688 as `populaceSpecialEventCryer`. Each event
method starts a talk turn and finishes it before returning.
`eventTalkStep0` starts turn code 7 and the others start code 2. The first two
read the player from `worldMaster:_getMyPlayer()`. The last three take it as
an argument.

Company selectors 1, 2 and 3 select rows that name the Maelstrom, the Order of
the Twin Adder and the Immortal Flames. Other values select no company row.

## Announcements

`eventTalkStep0` selects by `getActorClassId()` and by whether `variant` equals
numeric 0. Each listed class runs its scheduler, waits 1 and says one row.

| Actor class | Scheduler | Row when `variant == 0` | Row otherwise |
| --- | --- | --- | --- |
| 1001619 | 84090880 | 11 | 16 |
| 1001623 | 84094976 | 13 | 17 |
| 1001627 | 84099072 | 14 | 18 |

Rows 11, 13 and 14 invite the listener to enlist. Rows 16 to 18 praise the
listener's service. Any other actor class says nothing.

`eventTalkNotGCmenber` runs scheduler 353959936 and says row 25, 39 or 51 for
company 1, 2 or 3. These rows point listeners to the company or its cause.

## Exchange

For company 1, 2 or 3, `eventTalkCrystalExchange` calls
`doSalute(company, 23)`, waits 1, says the first row, runs scheduler 353959936
and says the second row. Any other `company` skips these steps.

The method then opens a menu only when `offer` equals numeric 1, whatever the
`company` value. Any other `offer` returns 0. With another `company` value,
both asks still run without an offer row and a confirmed choice still returns
1 or 2.

| Company | Opening rows | Offer row | Overflow row | Thanks row |
| --- | --- | ---: | ---: | ---: |
| 1 | 23, 24 | 30 | 32 | 31 |
| 2 | 37, 38 | 42 | 44 | 43 |
| 3 | 49, 50 | 55 | 57 | 56 |

The first ask is `askExtendWidget(self, 26, 3, 1, 1)`: question row 26, answers
27 to 29, cancel permitted and default 1.

| Result | Action |
| --- | --- |
| 1, "Submit over-aspected crystals." | `worldMaster:say(self, offerRow, 3020537, 1000, 4)` |
| 2, "Submit over-aspected clusters." | `worldMaster:say(self, offerRow, 3020413, 3000, 1)` |
| 3, -3 or any other value | Return 0 |

After result 1 or 2, `askExtendWidget(self, 58, 2, 1, 1)` asks to proceed with
answers 59 (yes) and 60 (no). Only result 1 confirms. The method then returns
the first ask's choice, 1 or 2. A declined or cancelled confirmation returns 0
without reopening the first menu.

| Operand | Crystal offer | Cluster offer |
| --- | --- | --- |
| Item | 3020537, Over-aspected Crystal | 3020413, Over-aspected Cluster |
| Seals shown | 1000 | 3000 |
| Item count shown | 4 | 1 |

The offer cells select the item name by their first operand, group the seal
amount from the second and vary the count and noun form by the third. Each cell
names its own company's seals.

## Follow-up methods

`eventTalkCsOverflow` says the overflow row, which reports that the exchange
failed for lack of seal capacity. `eventTalkCrystalExchange2` runs scheduler
354107392 and says the thanks row, which hands over the seals.
`eventTalkCrystalExchange` calls neither one.

## Evidence boundary

A search of the 2,671 decoded client chunks for string constants finds
`eventTalkNotGCmenber`, `eventTalkCrystalExchange`, `eventTalkCsOverflow` and
`eventTalkCrystalExchange2` only in this script. `eventTalkStep0` is a shared
name. The body does not establish which value of `offer` or `variant` a server
supplies for a given character, when the server invokes a follow-up, the seal
cap, inventory requirements, historical actor placement or the event period.
The displayed counts and seal amounts are client text operands, not an
observed transaction.

## Source identity

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| `chara/npc/populace/populacespecialeventcryer.lua` | 9891 | `ba52a8a066f4464fbcbbfbcfffd2efc90b61873ff2bf0610a8d24e884b5a2da8` |
| `client/script/729s9/wu7/uvupy975/uvupy975ru5719y5o5wq7sl5s.le.lpb` | 3410 | `98b0aaaed005a056296f9c7693c5c5f2572b0d4bf514ef7f4c30cb40eab05885` |
| Decoded payload | 3397 | `b8f51ddad34f4f4dbb6790e336c783a7a8b583a0d3999f2ee73eaaf7609dc3c4` |

The member matches [scripts.json](../manifests/scripts.json) and the resource
matches [retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
`eventTalkStep0`, `eventTalkCrystalExchange` and `eventTalkCsOverflow` are
`root/proto1`, `root/proto3` and `root/proto4`, with code at payload offsets
`0x229`, `0x682` and `0xaca`. In `proto3`, the asks are PC83, PC125 and PC171,
the offer operands load at PCs 93-95 and 139-141 for company 1, and PC178
returns the saved choice. The branches agree with the canonical source.

`askExtendWidget` is defined in `chara/npc/npcbaseclass_event.lua`. The
[Request Warden contract](request-warden-event-contract.md#widget-result-production)
owns ask result production.

Text comes from `xivl-client-data` sheet `populaceSpecialEventCryer`, pinned in
`xivl-client-data:manifests/tables.json` at 38945 bytes, SHA-256
`ed6e54a659b8692be4dea98ddf3afa4cf77d54f1c86637cfa121a0e019c7f863`.
The row joins are static. Locale selection and formatter execution are not
established.
