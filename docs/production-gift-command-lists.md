# Production gift command lists

`ActionSettingWidget.setGodsend` holds a literal list of command IDs and
levels for each of the eight crafting classes and three gathering classes.
The list drives the gift panel of the Actions and Traits window. This page
records those lists, the display rule and their agreement with the command
sheet. It does not establish what a server grants.

[Action bar placement](action-bar-placement.md) covers the surrounding window,
class grids, equip calls and command icon text.

## Evidence identity

| Artifact | SHA-256 |
|---|---|
| `lua/scripts/widget/actionsettingwidget.lua` | `875CA1651F984A6135D8C2439FFE1DD9DD997898720D9C2C5559A9FA57F3CABF` |
| `lua/scripts/chara/charabaseclass_cliprog.lua` | `EA04844921F8820562AFD172845CAB7BAF2DF235725D20AD179BB713754C87FD` |
| `lua/scripts/chara/player/playerbaseclass.lua` | `6226B3FA15DFDBAD279B7DBA453F8A3B76FCB8B68BAD6E14F5403D52987F76E4` |
| `lua/scripts/judge/craft/craftjudge.lua` | `5019A3E9ACAF99A23210A451E0DF2B0F4A73E5D44F764A480BB3B23953C9076F` |
| `xivl-client-data:csv/gameCommandBasic.csv` | `4D2D75D88E96D56D1B4812B27D1D8CBA68919EC9A4D4E2527647F4AE38CF7424` |
| `xivl-client-data:csv/xtx_command.csv` | `2AA0B20822DF0B2270918D9AC5525C86A34A941D7C66D17A106ADD1B2D6567D3` |
| `xivl-client-data:csv/xtx_text_jobName.csv` | `61535798445DDB716CD16E8B68B06D9C6A67F76C321FE0DD5E9840C143DE8B57` |

Scripts are pinned by `manifests/scripts.json`. Line numbers without a path
refer to `actionsettingwidget.lua`.

## Lists

`setGodsend` (`:3433-3890`) takes a class ID and does nothing for an ID
outside the table. Each cell is `command ID @ level`, in list order.

| Class | Name | Entries |
|---:|---|---|
| 29 | carpenter | 29531@10, 29502@15, 29528@20, 29507@30, 29518@30, 29519@36, 29541@45 |
| 30 | blacksmith | 29509@10, 29502@15, 29521@20, 29533@30, 29547@30, 29511@36, 29510@45 |
| 31 | armorer | 29512@10, 29502@15, 29522@20, 29536@30, 29548@30, 29537@36, 29503@45 |
| 32 | goldsmith | 29545@10, 29502@15, 29523@20, 29539@30, 29550@30, 29544@36, 29506@45 |
| 33 | leatherworker | 29514@10, 29502@15, 29524@20, 29513@30, 29542@30, 29504@36, 29534@45 |
| 34 | weaver | 29515@10, 29502@15, 29525@20, 29505@30, 29543@30, 29538@36, 29549@36, 29516@45 |
| 35 | alchemist | 29553@10, 29502@15, 29520@20, 29508@30, 29546@30, 29532@36, 29552@36, 29529@45 |
| 36 | culinarian | 29540@10, 29502@15, 29526@20, 29517@30, 29530@30, 29527@36, 29551@36, 29535@45 |
| 39 | miner | 29705@10, 29702@15, 29730@20, 29731@20, 29736@20, 29739@20, 29718@25, 29721@30, 29727@30, 29724@36, 29742@-36 |
| 40 | botanist | 29706@10, 29703@15, 29732@20, 29735@20, 29737@20, 29740@20, 29719@25, 29722@30, 29728@30, 29725@36, 29742@-36 |
| 41 | fisher | 29707@10, 29704@15, 29733@20, 29734@20, 29738@20, 29741@20, 29717@25, 29723@30, 29729@30, 29726@36, 29742@-36 |

Command 29502 (`Hasty Hand`) is in all eight crafting lists. Command 29742
(`Fingerprints of the Gods`) is in all three gathering lists.

## Display rule

`setGodsend` passes the list, and the player's `getSkillLevel` of the selected
class, to `setIconList` with prefix `Button_ProductionCommand_` and 20 slots
(`:3876-3890`). `setIconList` (`:3893-4023`) treats each pair as follows.

| Level operand | Behavior |
|---|---|
| Positive, at most the class level | Entry shown at full color |
| Positive, above the class level | Entry shown with its icon color set to 0.5 |
| Negative `-n`, `isAcquiredAdditionalCommand(n)` true | Level replaced by 1, then the rules above |
| Negative `-n`, otherwise | Entry hidden |

For the `Button_ProductionCommand_` prefix, the selected mark comes from
`isEquipGodsend`, which compares the command ID against `getGiftCommand` slots
1 through 10. `getGiftCommand` reads
`charaWork.parameterSave.giftCommandSlot_commandId`
(`chara/charabaseclass_cliprog.lua`, `getGiftCommand`).

Command 29742 is therefore listed only when `isAcquiredAdditionalCommand(36)`
is true. That method reads element 36 of
`charaWork.additionalCommandAcquired`
(`chara/player/playerbaseclass.lua:1112-1120`).

The script does not disable a dimmed entry. It stores the command ID and
installs the same confirmation binding on every `Button_ProductionCommand_`
slot (`:166-170`, `:3893-4023`). The operate handler then calls
`equipGodsend(0, command)` for that binding without reading the level
(`processUICommandOperate`, `:447-459`). See
[action bar placement](action-bar-placement.md).

## Agreement with the command sheet

In `gameCommandBasic.csv`, column 38 (class) and column 39 (level) agree with
the script's class and level for every listed command other than 29502 and
29742.

| Command | Column 38 | Column 39 | Script level |
|---:|---|---:|---:|
| 29502 | 0 | 15 | 15 |
| 29742 | 0 | 18 | -36 |

The two rows in 29501 through 29749 that no list contains are 29501
(`Debug Command`) and 29701 (`.White Lotus`).

## Classification boundary

`CraftJudge.isCraftGiftCommand` accepts 29501 through 29698
(`judge/craft/craftjudge.lua:89-99`). The listed gathering IDs, 29702 through
29742, are outside that interval.

## Not established

- Whether the native confirmation or the server accepts placement of a dimmed
  entry.
- The level, skill point or quest rule under which a server grants a gift.
- What sets additional command element 36.
- Why command 29742 has level 18 in the sheet.
- Gift effects.
