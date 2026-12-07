# Tell chat mode, history and reply

The shipped chat widgets hold a tell address for the typed line, keep the names
of received and sent tells and offer two key commands that walk those names.
This page records the script, markup and key sheet side of that. It records no
live client behaviour. The native `_chat` modes and the two log lines of a tell
are in `xivl-decomp:docs/net/chat-sent-line-local-log.md`.

## Source identity and method

These inputs are from FINAL FANTASY XIV build `2012.09.19.0001`.

| Input or output | Bytes | SHA-256 |
| --- | ---: | --- |
| `client/script/n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | 213487 | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` |
| Decoded Lua 5.1 chunk of it | 213474 | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `client/script/n1635q/yv3n1635q.le.lpb` | 19090 | `d99be24e3e64e9d105b25b722d119ee349c5f9244ddddf4e2e1f048c32355ad7` |
| Decoded Lua 5.1 chunk of it | 19077 | `f40fdae854b956352b045242defcfbedf964944bd2219dc621f9f802600b9a91` |
| `client/sqwt/widget/LogWidget.tpl` | 21543 | `1db2198b63cc37f8bbd6131e8029153a5a57bb529803bb865549f9e8a078c112` |
| Decoded markup of it | 21535 | `508b182fba0991a501b3aa581044d1fdfe8620b2a114d541606bbe9a34d3effc` |
| `client/sqwt/widget/LogWidget.sd.tpl` | 6888 | `c5b1d7f8fd0fe5954501385b21c226406906f15b3903bc31bc9704bb87967372` |
| `key_config.csv` of the `client_extraction` set | 63816 | `9e98035b2775a07f17df82ce391e95f89b1d900e993279135ca78f50a6105c1b` |

The first chunk is `widget/desktopwidget_connector.lua` and the second is
`widget/logwidget.lua`. The pinned `unluac` JAR disassembles both. PCs are
zero-based and count instructions, excluding labels and directives. Static
widget 2 of the Desktop is the first log window.

STATIC below means read from a bytecode listing, markup or a sheet row.

## Text command 103

STATIC. `/tell` and `/t` are row 103 of `xtx/_textCommand`.

| Function | PCs | Behaviour |
| --- | --- | --- |
| `getTextCommandTarget`, `main/f465` | 4-8, 44-59 | The first two parser strings are the name. When the first resolves to target type 2 they are joined with one space into the address |
| `getTextCommandTarget` | 61-70 | Otherwise, when a third parser string exists, the second and third are joined with one space into the third |
| `executeTextCommandLocal`, `main/f463` | 123-135 | With no address nothing runs. The message is parser string 3, or string 2 when an actor target is given, and goes to `chatCommand(3, message, address)` |
| `chatCommand`, `main/f473` | 0-18 | An empty address or one that holds `/` returns false. Other addresses pass through `_normalizeDisplayName` |
| `chatCommand` | 20-36 | With a message it calls `chatDirect(3, message, address)`. Without one it calls `setChatMode(3, address)` on static widget 2 |

So `/t Forename Surname` with no message changes the chat mode and sends
nothing.

STATIC. The parser spends an extra budget slot on a first word that starts with
`<` (`xivl-decomp:docs/input/text-command-parser.md`, "Text word loop"), and the
budget of row 103 is 3 (`xivl-client-data:docs/text-command-rows.md`, "Numeric
columns"). `/t <t> TEXT` therefore gives two strings, `<t>` and the rest of the
line. No third string exists, the join does not run and the whole message is
string 2.

## Chat mode and temporary mode

STATIC.

| Function of `widget/logwidget.lua` | PCs | Behaviour |
| --- | --- | --- |
| `setChatMode`, `main/f11` | 0-12 | A third argument of true, or mode 2, sets `work.temporaryChatMode`. Temporary mode 3 stores the temporary tell address |
| `setChatMode` | 14-26 | Otherwise it sets `work.chatMode`, clears the temporary mode and, for mode 3, stores the tell address |
| `resetTemporaryChatMode`, `main/f12` | 0-3 | Clears the temporary mode and updates the title |

`DesktopWidget.chat` (`main/f126` of the connector, PCs 0-9) reads the mode and
then resets the temporary mode, so a temporary mode serves one typed line. A
mode set by `/t` with no message stays until another mode is set.

## Received names

STATIC. `LogWidget.processUICommandDefault` (`main/f2`) answers
`UILuaCommands.ReceiveTell` at PCs 48-61. It sends
`UILuaCommands.PlaySeReceiveTell` when `desktopWidget:getConfigFlag(38)` is
true, then calls `saveTellHistory` with the command parameter in either case.

| Function | PCs | Behaviour |
| --- | --- | --- |
| `saveTellHistory`, `main/f42` | 0-10 | A log window whose `work.index` is not 1 also saves the name on static widget 2 |
| `saveTellHistory` | 11-25 | An empty name, or one equal to the newest entry, is not added |
| `setTellHistoryCache`, `main/f43` | 0-50 | Holds 20 names and drops the oldest |

STATIC. In `LogWidget.tpl` the `LogControl` style `Style_LogControl` holds one
`MultiTrigger` over a `Talker` condition with no value and `LastCategory` 3. Its
action executes `UILuaCommands.ReceiveTell` with the `Talker` string.
`LogWidget.sd.tpl` holds the same trigger. Display type 3 is the received tell.
The native property writes are in
`xivl-decomp:docs/resource/logcontrol-talker-name.md`.

STATIC. The control template of `LogWidget.tpl` answers
`UILuaCommands.PlaySeReceiveTell` with a `SoundPlayerAction` of `FileNumber`
36. `LogWidget.sd.tpl` holds no trigger for that command.

## Sent names

STATIC. For mode 3 `DesktopWidget.chatDirect` (`main/f127` of the connector,
PCs 39-49) calls `saveSendHistroy` on static widget 2 with the tell address,
ahead of the `_chat` call. It returns instead when there is no address. `chat`
and `chatCommand` both call `chatDirect`, so a typed line in tell mode and
`/t Forename Surname TEXT` both save the name.

| Function of `widget/logwidget.lua` | PCs | Behaviour |
| --- | --- | --- |
| `saveSendHistroy`, `main/f47` | 0-14 | An empty name, or one equal to the newest entry, is not added |
| `setSendHistroyCache`, `main/f48` | 0-50 | Holds 20 names and drops the oldest |

## Reply and send keys

STATIC. `key_config` rows 35 and 36 bind `UILuaCommands.SendTell`, with
Control+T as the default of row 35. Rows 37 and 38 bind
`UILuaCommands.ReplayTell`, with Control+R as the default of row 37. Sheet
identity is in `xivl-client-data:docs/movement-binding-rows.md`.

STATIC. `DesktopWidget.processUICommandEvent` (`main/f62` of the connector)
answers them at PCs 112-133 and 135-156. Each arm acts only while static widget
2 is shown and `getInputEnable` is true. It calls `changeFocusedWidget` for that
widget and `setKeyboardFocusToChatControl`, then one of these.

| Command | Function of `widget/logwidget.lua` | Names walked |
| --- | --- | --- |
| `ReplayTell` | `setReplayTellHistroyChatMode`, `main/f16`, then `addTellHistory`, `main/f46` | Received |
| `SendTell` | `setSendTellHistroyChatMode`, `main/f17`, then `addSendHistory`, `main/f51` | Sent |

Both walk functions ask for the index after the current one. An index past the
count or past 20 wraps to 1. Index 1 is the newest name. The name then goes to
`setChatMode(3, name, true)`, a temporary tell mode.

## What stays open

- Whether and when the native log writes satisfy the `MultiTrigger`, including
  the gate on the `LastCategory` store, the meaning of a condition with no value
  and a second tell that follows a tell.
- The value of config flag 38 for an unchanged configuration.
- Native delivery of the two keys to the Desktop handler, and while the chat
  text control holds keyboard focus.
- Any server behaviour, a rendered title and a played sound.
