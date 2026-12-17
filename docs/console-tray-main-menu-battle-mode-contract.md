# Console tray main menu and battle mode Buttons

The standard `ConsoleIconTrayWidget` Operate handler turns a press of `Button_MainMenu` or `Button_BattleMode` into a Desktop command and does not open a widget itself.

## Identity and locator

- Public source: `xivl-client-scripts:lua/scripts/widget/consoleicontraywidget.lua`, registry key `widget/consoleicontraywidget`.
- LPB: 18579 bytes, SHA-256 `892AC23EB20269DC847572C7A9877F31FB7766137D76B32F1A7E6CA671BD2AF5`, original retail input `n1635q/7vwrvy517vwqs9ln1635q.le.lpb` under the client `script/` root.
- Decoded payload: 18566 bytes, SHA-256 `498B25C7365180CD1ECFF32D099EBC3E38FAE0C6B6CD9D1F6E3A0953A33E3A7E`.
- Decoder and disassembler: `xivl-client-scripts:tools/retail_script.py` (`decode_lpb`) and `xivl-client-scripts:tools/vendor/unluac/unluac_2025_12_23.jar` with `--disassemble`.

## Operate arms

OBSERVED in the decoded Lua 5.1 bytecode, `main/f1` (`processUICommandOperate`, five parameters, lines 150-407). The handler stores true in a local flag and compares the Button name, the third parameter, in order.

| PC | Instruction | Meaning |
| ---: | --- | --- |
| 2 | `EQ` against `"Button_MainMenu"` | Tests the name. |
| 4-6 | `SELF` `sendDesktopCommand`, `LOADK "UILuaCommands.MainMenu"`, `CALL` with two arguments | Requests the Desktop command on the tray widget. |
| 7 | `LOADBOOL` false | Clears the local flag. |
| 10 | `EQ` against `"Button_BattleMode"` | Tests the name. |
| 12-14 | `SELF` `sendDesktopCommand`, `LOADK "UILuaCommands.ChangeActivateMode"`, `CALL` with two arguments | Requests the Desktop command on the tray widget. |
| 15 | `LOADBOOL` false | Clears the local flag. |

`init` (`main/f0`) registers both names with `setConfirmCondition` beside `Button_ItemUse` and `Button_EmoteList`, and `updateButtonMask` masks them (`setButtonMask`). Neither arm reads work state, so the tray raises the command on every admitted press. The gates sit in the Desktop handlers.

## Request boundary

The shared `sendDesktopCommand` wrapper requests `_sendStoryboardCommand(nil, "", command)` on its receiver
([request boundary](default-camera-continuation.md#senddesktopcommand-request-boundary)). The empty control name is the null target of the native command call, which
[selects the global conditional route](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/input/player-movement-command-origin.md#conditional-command-recipients).

## Desktop handlers

`UILuaCommands.MainMenu` and `UILuaCommands.ChangeActivateMode` are the commands the Desktop answers for the menu key and the mode key
([main menu route](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/script/main-menu-command-route.md),
[target command handler](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/net/target-command-handler.md)).

## Limits

INFERRED: the null-target route reaches the same Desktop `_onUICommandEvent` with the root control name that the key route reaches. The route snapshot, the keyboard focus condition and the native delivery order are not traced for these two Buttons. UNKNOWN: whether a Desktop gate refuses the command while a modal holds the focus, beyond the gates of the key route.
