# Grand Company shop menu and guide methods

`PopulaceCompanyShop.eventTalkMainMenu` handles its information choices inside
the client and returns only a shop selection or an exit. It does not lead to
the chocobo or town-transport methods. Those are separate entry points with no
caller in the client corpus. The widget flow after the menu is in
[Grand Company shop lifecycle](grand-company-shop-lifecycle.md).

Rows below are in text sheet 6749, `populaceCompanyShop`. Actor classes
1500202, 1500203 and 1500201 are company 1, 2 and 3. `upper` means
`isUpperRank(townNumber, 25)` returned `true`, which the
[rank helper](npc-talk-and-menu-helpers.md#grand-company-salute-and-rank-test)
does when the normalized local rank is at most 25.

## Main menu

The method declares two parameters after the receiver and reads neither.

| Company | Restricted menu row | Division menu base row | Information rows, upper | Information rows, otherwise |
| ---: | ---: | ---: | --- | --- |
| 1 | 8 | 118 | 38, 39, 40, 41 | 106, 107, 108, 109 |
| 2 | 13 | 126 | 42, 43, 44, 45 | 79, 80, 67, 81 |
| 3 | 18 | 134 | 46, 47, 48, 49 | 68, 82, 69, 70 |

The first menu is `worldMaster.askRestrictChoices(M, M, row, true, false, true,
true)`. The second flag omits original slot 2 under the
[restricted-choice mapping](aetheryte-restricted-choice-flow.md#conditional-rows-and-default).
The call has no formatter tail, so that page's conditional prefix-scan
boundary applies.

| Menu result | Local behavior | Method result |
| --- | --- | --- |
| 1 | Opens the division menu | see below |
| 2 | Returns at once | 2 |
| 3 | Says the four information rows, then repeats the menu | none yet |
| nil | Exits | -1 |
| any other | Exits | -1 |

The method has a branch for result 2, but its own `false` restriction means the
helper does not offer original slot 2 on a normal completion.

The division menu is `worldMaster.askMultipleTextMacro(M, M, d, base, 7, 1,
true, true, true, true, false, false, true, 0, 0, 0, 0, 0, 0, 0)`. When the
method is entered with `work.rankDiv` not 0, `d` is that value. Result 1 from
the first menu sets `d` to 1, even when `work.rankDiv` is still set. The
[original request](multiple-text-macro-request.md#original-arguments-and-preparation)
builds rows `base + 1` through `base + 7` and can translate to positions 1, 2,
3, 4 and 7.

- A result above 0 and below 7 is stored in `work.rankDiv` and the method
  returns 1.
- Position 7, nil or any other result returns to the first menu and leaves
  `work.rankDiv` unchanged.

While `work.rankDiv` is not 0, a later call starts at the division menu. The
talk methods below, except `eventTalkStepCantUse`, set it back to 0.

The method returns 1, 2 or -1. It never returns a division number. The shop
reads the number from `work.rankDiv`.

## Division and category ranges

`getShopItemStartIndex(category)` and `getShopItemEndIndex(category)` select
`gcSealShopItem` rows from the company, category and `work.rankDiv`. For
company `c`, add `c * 100000` to each entry. A dash is a start and end of 0.

| Category | Division 1 | Division 2 | Division 3 | Division 4 |
| ---: | --- | --- | --- | --- |
| 1 | 1-29 | 30-31 | - | 32 |
| 2 | 1001-1021 | 1022-1051 | 1052-1083 | 1084-1094 |
| 3 | 2001 | 2002 | - | - |
| 4 | - | 3001-3002 | 3003-3006 | - |

## Methods not reached by the menu

All four start a talk turn with mode 2 on the local player and use scheduler
353959936. None finishes the turn. The first three close
`Ask/GrandCompanyShopWidget` and wait 1 first.

| Method | Rows for company 1 / 2 / 3 | Result |
| --- | --- | --- |
| `eventGuideChocoboWhistle(a1)`, `a1` unread | upper: 59, 60 / 61, 62 / 63, 64. Otherwise: 110, 111 / 85, 86 / 75, 76 | 0 |
| `eventGuideTownTransport(a1)` | upper: 88, 103 / 89, 104 / 90, 91. Otherwise: 112, 113 / 114, 115 / 116, 117 | 0 |
| `eventAskChocoboCustomize(a1, a2)` | 92, 93 / 97, 98 / 100, 101, then the choice below | 1 or 0 |
| `eventChocoboCustomize()` | 105 / 99 / 102 | 0 |

`eventGuideTownTransport` passes `a1` as a format value to its first row.
`eventAskChocoboCustomize` passes `a1` as a format value to its first row, then
calls:

```text
worldMaster.askMultipleTextMacro(M, M, 3, 94, 2, 1, true, true,
                                 a1, a2, townNumber, 0, 0)
```

The two rows are 95 and 96. The method returns 1 exactly when the result is 1,
and 0 for everything else including nil.

No method here returns a chocobo appearance. The only choice result is the 1
or 0 above, and `eventChocoboCustomize` has no menu. What the arguments `a1`
and `a2` identify is not established.

## Talk methods

Each uses talk mode 2 and scheduler 353959936, except that
`eventTalkJoined` salutes with `doSalute(townNumber, 25)` and waits for it
when the returned id is not 0.
All return 0. Where two rows are shown as `x or y`, `x` is the upper row.

| Method | Company 1 | Company 2 | Company 3 |
| --- | --- | --- | --- |
| `eventTalkStepCantUse()` | 5 | 6 | 7 |
| `eventTalkPreJoin()` | 2 or 87 | 3 or 65 | 4 or 66 |
| `eventTalkJoined(a1)`, `a1` unread | 2 or 87 | 3 or 65 | 4 or 66 |
| `eventTalkPreJoinQuest()` | 50 | 51 or 71 | 52 or 72 |
| `eventTalkFestival()` | 53 | 54 | 55 or 73 |
| `eventTalkFestival2()` | 56 | 57 | 58 or 74 |

## Not established

- No client caller was found. A byte search of the decoded payloads of all
  2671 LPB resources under `client/script/` finds the guide, customize,
  `eventTalkPreJoinQuest` and `eventTalkStepCantUse` names only in this script.
- Which purchase, item or server event leads to the guide and customize
  methods is unknown. Method names are not proof.
- The meaning of `a1` and `a2`, menu labels and rendered menus were not
  examined.
- No server grant, seal debit or appearance change follows from these methods.

## Source identity

Extraction: retail 1.23b `2012.09.19.0001`. The member is
`lua/scripts/chara/npc/populace/populacecompanyshop.lua`, matched by size and
SHA-256 to [scripts.json](../manifests/scripts.json). Its LPB and decoded
payload match [retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
The decoded payload has 16899 bytes and SHA-256
`0973101f273378707300f6ad67f662cc895a6bafe77eba652a76c183276b3c58`.

Prototype indices are zero-based and code starts are byte offsets in the
decoded payload.

| Method | Root binding PC | Prototype | Code start |
| --- | ---: | ---: | --- |
| `eventTalkMainMenu` | 33 | 8 | `0x1AC2` |
| `eventGuideChocoboWhistle` | 45 | 12 | `0x22D6` |
| `eventGuideTownTransport` | 48 | 13 | `0x2615` |
| `eventAskChocoboCustomize` | 51 | 14 | `0x2958` |
| `eventChocoboCustomize` | 54 | 15 | `0x2C7E` |
| `getShopItemStartIndex` | 60 | 17 | `0x2E58` |
| `getShopItemEndIndex` | 63 | 18 | `0x35D5` |

In `eventTalkMainMenu`, the first menu call is at PC 103, the division menu
call at PC 155, the range test at PCs 163-165 and the `work.rankDiv` store at
PC 168.
