# Grand Company officer talk and category methods

`PopulaceCompanyOfficer` has two presentations around a rank category change,
one for an unfinished quest, and several short talk arms. None of them
chooses a rank, returns an approval or calls the
[promotion chain](gc-promotion-client-contract.md#officer-methods-and-dialogue).
The client scripts do not say when a server should call any of them.

## Category change presentation

The three officer classes are 1500199, 1500200 and 1500198 (company 1, 2
and 3). Numbers below are rows of text sheet 6797, `populaceCompanyOfficer`.
`M` is the officer.

`eventRankCategoryUpBefore(a1)` compares `a1` with the literals 21 and 31.

| Officer class | `a1` | Opening rows | System row | Closing row |
| ---: | --- | --- | ---: | ---: |
| 1500199 | 21 | 57 | 73 | 58 |
| 1500199 | 31 | 92, 93 | 94 | 58 |
| 1500200 | 21 | 59 | 74 | 60 |
| 1500200 | 31 | 95, 96 | 97 | 60 |
| 1500198 | 21 | 61 | 75 | 62 |
| 1500198 | 31 | 98, 99 | 100 | 62 |
| any of the three | any other value | 57 | 73 | 58 |

A value other than 21 or 31 therefore selects the company 1 rows even on the
company 2 and 3 officers. The order is:

1. `_runCharaScheduler(354086912)` on M.
2. `M.say(M, row, 0)` for each opening row.
3. `worldMaster.say(M, systemRow)`.
4. `_runCharaScheduler(68378624)` on M.
5. `M.say(M, closingRow, 0)`.

INFERRED: `a1` is a rank id. 21 and 31 equal the `gcRank` row ids where the
linear rank is 5 and 9, but the method only compares numbers.

`eventRankCategoryUpAfter()` runs scheduler 70803456 and says row 63, 64 or
65 for officer class 1500199, 1500200 or 1500198.

## Unfinished quest presentation

`eventTalkQuestUncomplete()` runs scheduler 83984384, says row 101, 103 or
104 by officer class, then calls `worldMaster.say(M, 102)` for all three.
It reads no quest and takes no quest argument.

The three methods above return no values. They neither start nor finish a
talk turn.

## Talk arms

Each method below starts a talk turn with `startCliantTalkTurn(2, player)`.
None finishes it. `eventTalkStepBreak` calls `finishCliantTalkTurn` and
returns 0.

| Method | Rows for 1500199 / 1500200 / 1500198 | Scheduler or salute | Result |
| --- | --- | --- | --- |
| `eventTalkWelcome(a1)` | 2 / 5 / 8, then 3 / 6 / 9 when `a1 == true` | 353959936 | 0 |
| `eventTalkWelcomeQuest()` | 4 / 7 / 10 | 353959936 | 0 |
| `eventTalkPreJoin()` | 11 / 12 / 13 | 353959936 | 0 |
| `eventTalkExclusive()` | 14 / 15 / 16 | 353959936 | 0 |
| `eventTalkJoinedOnly()` | 17 / 18 / 19 | `doSalute(townNumber, 33)`, waited when nonzero | no values |
| `eventTalkFestival()` | 20 / 21 / 22 | 353959936 | 0 |
| `eventTalkFestival2()` | 24 / 25 / 26 | 353959936 | 0 |
| `eventTalkFestival2012(a1)` | 105 / 106 / 107, with `a1` as a format value | 353959936 | 0 |

`eventTalkWelcome` with exactly `true` also calls
`worldMaster.say(M, 91, townNumber)` when `townNumber` is above 0. A nil or
any other `a1` shows only the first row. The
[salute helper](npc-talk-and-menu-helpers.md#grand-company-salute-and-rank-test)
reads the local player's rank.

## Not established

- No script calls these methods on this class. A byte search of the decoded
  payloads of all 2671 LPB resources under `client/script/` finds the four
  names `eventRankCategoryUpBefore`, `eventRankCategoryUpAfter`,
  `eventTalkQuestUncomplete` and `eventTalkWelcomeQuest` only in the officer
  script. Some other names here are shared with other classes. The
  `eventTalkStepBreak` calls in two other scripts are on their own receivers.
- The server event, order and eligibility conditions for each method are
  unknown. Method names are not proof of a condition.
- Text content, gesture appearance and live presentation were not examined.

## Source identity

Extraction: retail 1.23b `2012.09.19.0001`. The member is
`lua/scripts/chara/npc/populace/populacecompanyofficer.lua`, matched by size
and SHA-256 to [scripts.json](../manifests/scripts.json). Its LPB and decoded
payload match [retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
The decoded payload has 9421 bytes and SHA-256
`ba827b063fd9747cbab293e97d07ccf039768299342e3891abafbdaff0837e95`.

Prototype indices are zero-based and code starts are byte offsets in the
decoded payload.

| Method | Root binding PC | Prototype | Code start |
| --- | ---: | ---: | --- |
| `eventTalkWelcome` | 12 | 1 | `0x532` |
| `eventTalkWelcomeQuest` | 15 | 2 | `0x740` |
| `eventTalkPreJoin` | 18 | 3 | `0x8BF` |
| `eventRankCategoryUpBefore` | 42 | 11 | `0x1A6E` |
| `eventRankCategoryUpAfter` | 45 | 12 | `0x1D35` |
| `eventTalkQuestUncomplete` | 48 | 13 | `0x1E7A` |

In `eventRankCategoryUpBefore`, the `a1` tests are at PCs 11, 17, 27, 33, 43
and 49.
