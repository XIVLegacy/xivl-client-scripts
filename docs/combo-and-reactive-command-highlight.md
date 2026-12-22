# Combo and reactive command highlight

The ActionMenu marks custom-slot commands from two synced inputs: a pair of
combo next-command IDs and four reactive-window flags. This page records both
inputs and the two effects. It is static script evidence. The server rules
that set the inputs are not covered. Battle Regimen is a separate system.

## Inputs

| Field | Declared type | Sync group | Refresh name |
| --- | --- | --- | --- |
| `playerWork.comboNextCommandId` | two integer32 | `combo` | `combo` |
| `playerWork.comboCostBonusRate` | float | `combo` | `combo` |
| `charaWork.battleTemp.timingCommandFlag` | four boolean | `timingCommand` | `timingCommand` |

`PlayerBaseClass.getComboInformation`
(`chara/player/playerbaseclass.lua:1165-1176`, `root/proto24`) returns the two
IDs and the rate.

`PlayerBaseClass._onUpdateWork` (lines 1303-1424, `root/proto30`) calls
`desktopWidget:processUpdateComboInformation` for table `playerWork` with name
`combo`. It calls `processUpdateTimingCommandInformation` for table
`charaWork` with name `timingCommand`. Both Desktop methods
(`widget/desktopwidget_connector.lua:6943-6952` and `6986-6995`) call
`updateComboInfo` on static widget 7, the ActionMenu.

## Flags and command IDs

`CharaBaseClass.getEnableTimingCommands`
(`chara/charabaseclass_battle.lua:1826-1881`, `root/proto53`) builds a list
from the flags.

| Flag index | Command IDs | English names | Window in the command description |
| --- | --- | --- | --- |
| 1 | 27278, 27279 | Feint, Full Thrust | After missing an attack |
| 2 | 27119 | Haymaker | After evading an attack |
| 3 | 27198, 27199 | Fracture, Overpower | After parrying an attack |
| 4 | 27158, 27157 | Phalanx, War Drum | After blocking an attack |

The flag-to-ID mapping comes from the script. Names and windows come from
`xivl-client-data:csv/xtx_command.csv`, English name and description cells.
Reading a flag as that window is an inference from the two together.

`isMorrowTimingCommand(index)` (lines 1814-1821) returns one flag. It has no
caller in the decoded corpus.

## Highlight rule

`ActionMenuWidget.updateComboInfo`
(`widget/actionmenuwidget.lua:768-833`, `root/proto10`) visits custom slots 1
through 30. For slot `n` it targets `Label_CommandIcon_n` and sends two control
commands, one from each column.

| Slot state | Combo effect | Trigger-wait effect |
| --- | --- | --- |
| Command ID equals either next-command ID | `ComboEffectON` | `TriggerWaitEffectOFF` |
| Otherwise, ID is in the enabled reactive list | `ComboEffectOFF` | `TriggerWaitEffectON` |
| Otherwise | `ComboEffectOFF` | `TriggerWaitEffectOFF` |

The first two rows require a live command with a nonzero ID. All other slots
take the last row. The full command strings are prefixed `UILuaCommands.`.

A combo match therefore suppresses the reactive effect on the same slot. After
the loop the method calls `updateMainSlotEnabled`.

## Cost discount

A combo match also scales MP and TP cost by `1 - comboCostBonusRate`, in both
the gate and the displayed cost. The reactive flags do not change cost. See
[Command cost and recast inputs](command-cost-and-recast.md#gate-comparison).

## Gating

The base check paths in `GameCommandBaseClass` never read
`timingCommandFlag`, and no other decoded script reads it apart from the two
methods above and its declaration. In these scripts the flags control
highlighting only. Whether a server or native code refuses a reactive command
outside its window is not established.

`status/combinationstatus.lua` only defines the `CombinationStatus` class over
`StatusBaseClass`. It carries no combo data or method.

## Not established

- Which commands a server puts in the next-command IDs, the rate values, and
  how long either stays set.
- When a server sets or clears each flag.
- The visual content of the two effects.
- Whether a ready-command or other surface outside the 30 custom slots marks
  either state.

## Source identity

Inputs are from FINAL FANTASY XIV build `2012.09.19.0001`. Sources match
[scripts.json](../manifests/scripts.json) after the CRLF-pair-to-LF rule, and
payloads match
[retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
`root/protoN` is zero-based.

| Script under `lua/scripts/` | Bytes | SHA-256 |
| --- | --- | --- |
| `chara/charabaseclass_battle.lua` | 35086 | `ca7d9bd52320e8aa62ecd853a0ce8d9e2e0ddc76fc504729b501b14b9bfcd959` |
| `chara/player/playerbaseclass.lua` | 66466 | `6226b3fa15dfdbad279b7dba453f8a3b76fcb8b68bad6e14f5403d52987f76e4` |
| `widget/actionmenuwidget.lua` | 61888 | `81aafee07ca7f70ff31ee909f3883c9893dd6df941abd79c86f42c79bb1949ea` |
| `widget/desktopwidget_connector.lua` | 660617 | `9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01` |
| `status/combinationstatus.lua` | 171 | `e2f0e913f8b6a40ba3c2d946edc70bef4990ce43b9cbc40bdbfbc198af9a8555` |

`xivl-client-data:csv/xtx_command.csv` has SHA-256
`2AA0B20822DF0B2270918D9AC5525C86A34A941D7C66D17A106ADD1B2D6567D3`.
