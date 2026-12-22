# Standard craft command numbering

The eight crafting classes each own six standard command IDs: three for one
tool order and three for the other. This page records the position of each
variant inside those groups, the names the sheet gives them and the limits of
the script's classification methods.

The [command and progress contracts](craft-command-progress-contracts.md) own
the class bases. The
[selected progress flow](craft-progress-flow-contract.md) owns the tool-order
operand, the appended command 22506, list assembly and selection results.

## Evidence identity

| Artifact | SHA-256 |
|---|---|
| `lua/scripts/judge/craft/craftjudge.lua` | `5019A3E9ACAF99A23210A451E0DF2B0F4A73E5D44F764A480BB3B23953C9076F` |
| `xivl-client-data:csv/xtx_command.csv` | `2AA0B20822DF0B2270918D9AC5525C86A34A941D7C66D17A106ADD1B2D6567D3` |

The script is pinned by `manifests/scripts.json`. Line numbers refer to it.

## Positions inside a class group

For a class base `b` (22550 for class 29, then steps of 6 through 22592 for
class 36), the predicates at `:50-86` and the sheet names give this layout.

| ID | Tool order | Script predicate | `xtx_command` column 2 |
|---|---|---|---|
| `b` | main | `isCraftStandardNormalCommand` | Standard Synthesis |
| `b+1` | main | `isCraftStandardRapidCommand` | Rapid Synthesis |
| `b+2` | main | `isCraftStandardBoldCommand` | Careful Synthesis |
| `b+3` | other | `isCraftStandardNormalCommand` | Standard Synthesis |
| `b+4` | other | `isCraftStandardRapidCommand` | Rapid Synthesis |
| `b+5` | other | `isCraftStandardBoldCommand` | Careful Synthesis |

The names repeat for all 48 IDs from 22550 through 22597. The script's `Bold`
variant is the one the sheet names `Careful Synthesis`.

`isCraftStandardCommand` accepts the wider interval 22550 through 22698
(`:37-47`). The three variant predicates list no ID above 22597.

## Class outside the crafting range

The [selected progress flow](craft-progress-flow-contract.md) covers the second
operand of `getAvailableStandardCraftCommand`: which values select the other
tool order and which append Wait (22506). One edge is not stated there. For a
class outside 29 through 36 the method adds no standard IDs, and values 1 and 2
still store 22506 at table index 4 (`:115-157`).

## System command names

`xtx_command.csv` column 2 gives these English names.

| ID | English sheet name |
|---:|---|
| 22501 | Quit |
| 22502 | Cancel |
| 22503 | Finish |
| 22504 | Double Down |
| 22505 | Inscribe |
| 22506 | Wait |
| 22507 | `[Time Up]` |

## Script consumers

In the decoded corpus, the variant predicates, `isCraftStandardCommand`,
`isCraftGiftCommand` and `isCraftSystemCommand` have no caller. The only
caller of `getAvailableStandardCraftCommand` is `craftCommandUI`, and no
decoded script calls `craftCommandUI` or `craftTuningUI`.

The server side of that route appears in captured traffic. The
[selected progress flow](craft-progress-flow-contract.md#captured-opening)
links a study that records `craftCommandUI` calls. Its
[selected rows](https://github.com/XIVLegacy/xivl-captures/blob/49e41749e693c6ed06b29b4694b4ddc3baad42a2/studies/local-guildleve-dialogue/README.md#first-recorded-synthesis-actions)
show the tail `34, 1` and a later client result of 22580.

## Not established

- The meaning of the second operand values 1, 2, 5 and 6 beyond tool order
  and Wait.
- Any server call of `craftTuningUI`.
- Which tool order a server assigns for a given equipment state.
- Differences in success rate, progress or durability between the variants.
