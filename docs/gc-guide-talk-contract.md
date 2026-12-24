# Grand Company guide talk contract

`PopulaceCompanyGuide` presents all of its information choices inside the
client. The only choice it reports back is original slot 4 of the member menu.
The client script does not test membership or rank to choose between its talk
methods.

Rows below are in text sheet 7504, `populaceCompanyGuide`. Actor classes
1001737, 1001738 and 1001739 set `work.townNumber` to 1, 2 and 3, which selects
the company rows. `M` is the guide and `P` is the local player.

## Methods

Every method except `eventTalkStepBreak` starts a talk turn with
`startCliantTalkTurn(1, P)` and leaves it open.

| Method and parameters | Read parameters | Rows for company 1 / 2 / 3 | Scheduler on M | Result |
| --- | --- | --- | --- | --- |
| `eventTalkWelcome(a1, a2)` | none | 2 / 29 / 45 | 353959936 | 0 |
| `eventTalkProvisional(a1, a2)` | none | 4 / 31 / 47 | 354099200 | 0 |
| `eventTalkExclusive(a1, a2, a3)` | `a3`, as a format value | 3 / 30 / 46 | 354078720 | 0 |
| `eventTalkComMember(a1, a2, a3)` | `a2`, `a3` | see below | on `a2` | 4, or no values |
| `eventTalkStepBreak()` | none | none | `finishCliantTalkTurn` | 0 |

The first four methods read the player's linear rank and make no use of it.

## Member menu arguments

`a2` is the actor that salutes and gestures. The method calls
`a2.doSalute(townNumber, 33)` once before the opening row. It runs
`a2._runCharaScheduler` for first menu results 1 and 2 and second menu results
1 to 4. When the
[salute helper](npc-talk-and-menu-helpers.md#grand-company-salute-and-rank-test)
returns 0, `a2` runs scheduler 354041856 instead. `a1` is not read.

`a3` is the second restriction flag of the first menu. Only exactly `true`
offers original slot 2.

The opening row is 5, 32 or 48. The first menu is
`worldMaster.askRestrictChoices(M, M, 6, true, a3, true, true)`, with rows 7
through 10 for original slots 1 through 4. The second is
`worldMaster.askRestrictChoices(M, M, 15, true, true, true, true, true)`, with
rows 16 through 20 for slots 1 through 5. Result adaptation and cancellation
follow the
[restricted-choice contract](aetheryte-restricted-choice-flow.md#conditional-result-adaptation-and-caller-branches).
Neither call has a formatter tail, so that page's conditional prefix-scan
boundary applies.

## Member menu results

| First menu result | Rows for company 1 / 2 / 3 | Then |
| --- | --- | --- |
| 1 | 11, 12, 63 / 33, 34, 61 / 49, 50, 62 | repeat first menu |
| 2 | 13, 14 / 35, 36 / 51, 52 | repeat first menu |
| 3 | second menu | see below |
| 4 | none | return 4 |
| nil or any other | none | return no values |

| Second menu result | Rows for company 1 / 2 / 3 | Then |
| --- | --- | --- |
| 1 | 21, 22, 64 / 37, 38, 65 / 53, 54, 66 | repeat second menu |
| 2 | 23, 24, 121, 122 / 39, 40, 125, 127 / 55, 56, 129, 131 | repeat second menu |
| 3 | 25, 26 / 41, 42 / 57, 58 | repeat second menu |
| 4 | 27, 28 / 43, 44 / 59, 60 | repeat second menu |
| 5, nil or any other | none | return to first menu |

So 4 is the only choice a caller can act on. The meaning of that slot, row 10,
is not established here.

## Not established

- No script calls these methods on this class. A byte search of the decoded
  payloads of all 2671 LPB resources under `client/script/` finds
  `eventTalkComMember` and `eventTalkProvisional` only in this script. Other
  method names here are shared with other classes. The `eventTalkStepBreak`
  calls in two other scripts are on their own receivers.
- Which players receive each method, and what supplies `a3`, are unknown.
  Method names are not proof.
- Whether rows 3, 30 and 46 consume the format value, the menu labels and live
  presentation were not examined.

## Source identity

Extraction: retail 1.23b `2012.09.19.0001`. The member is
`lua/scripts/chara/npc/populace/populacecompanyguide.lua`, matched by size and
SHA-256 to [scripts.json](../manifests/scripts.json). Its LPB and decoded
payload match [retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
The decoded payload has 4266 bytes and SHA-256
`2f8d49f546e0fdf029ceeee950b19ee43d11d83639666e1a8d4d586fae1faf18`.

Prototype indices are zero-based and code starts are byte offsets in the
decoded payload.

| Method | Root binding PC | Prototype | Code start |
| --- | ---: | ---: | --- |
| `eventTalkWelcome` | 12 | 1 | `0x371` |
| `eventTalkProvisional` | 15 | 2 | `0x4F6` |
| `eventTalkExclusive` | 18 | 3 | `0x684` |
| `eventTalkComMember` | 21 | 4 | `0x80D` |
| `eventTalkStepBreak` | 24 | 5 | `0x1053` |

In `eventTalkComMember`, the first menu call is at PC 72, the value return at
PC 319 and the empty returns at PCs 321 and 323.
