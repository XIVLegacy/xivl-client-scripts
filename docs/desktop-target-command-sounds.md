# Desktop target and command sounds

`DesktopWidget` has four methods that send a sound command. This page records
the command each one sends, its gate and every script caller. The file number
behind each command is markup, recorded in
`xivl-decomp:docs/resource/sound-effect-triggers.md`. The native senders of
`_onTargetChanged` and `_onTargetDecided` are recorded in
`xivl-decomp:docs/net/target-lock-decide-senders.md`.

## Source identity and method

These inputs are from FINAL FANTASY XIV build `2012.09.19.0001`.

| Input or output | Bytes | SHA-256 |
| --- | --- | --- |
| `client/script/n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | 213487 | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` |
| Decoded Lua 5.1 chunk | 213474 | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |

The chunk is `widget/desktopwidget_connector.lua`. `tools/retail_script.py`
decodes it and the pinned `unluac` JAR disassembles it. PCs are zero-based and
count instructions, excluding labels and directives.

STATIC. Over the 2671 installed chunks, the four method names below and the
three `UILuaCommands.PlayTarget` names occur in this chunk alone.
`UILuaCommands.ExecuteCommandError` occurs in this chunk and in
`ActionMenuWidget`, whose own route is recorded in
[ActionMenu ShortCutAction route](action-menu-shortcut-action-route.md).

## Methods

STATIC. Each method reads `worldMaster:_getMyPlayer()` and its
`isEventPlaying()`.

| Method | Prototype | Gate | Request |
| --- | --- | --- | --- |
| `playSoundTargetChanged` | `main/f53` | the result is falsy | `_sendStoryboardCommand(nil, "Window_Desktop", "UILuaCommands.PlayTargetChanged")` |
| `playSoundTargetCanceled` | `main/f54` | the result is falsy | the same with `UILuaCommands.PlayTargetCancel` |
| `playSoundTargetDecided` | `main/f55` | the result is falsy | the same with `UILuaCommands.PlayTargetDecided` |
| `playSoundCommandError` | `main/f56` | the result equals `false` | `sendCommand("UILuaCommands.ExecuteCommandError")` |

STATIC. The root prototypes of the five `widget/desktopwidget` chunks (the
base, `_connector`, `_itemdetail`, `_materia` and `_p`) assign neither
`sendCommand` nor `getFormName`. The base `sendCommand` targets
`widgetWork.common.widgetName`, which `initCommon` sets to `Window_` followed
by the form name
(`xivl-decomp:docs/script/timed-inform-widgets.md`, the helper table of
`widget/widgetbaseclass_common`). `initDesktopInitialParameter` (`main/f1`,
PCs 0-4) returns `nil`, `true`, `Desktop`, 0 and `true`.

INFERRED. `Desktop` reaches `initCommon` as the name argument, so the error
command targets `Window_Desktop` like the other three.

## Callers

STATIC. These are all the call sites.

| Caller | PCs | Condition | Method |
| --- | --- | --- | --- |
| `_onTargetChanged(cursor, actor)`, `main/f52` | 6-7 | `actor` is not nil | Changed |
| `_onTargetChanged(cursor, actor)` | 14-15 | `actor` is nil and `cursor` differs from `work.subTargetCursorIndex[1]` | Canceled |
| `subTargetDecided(actor)`, `main/f25` | 7-8 | `work.subTargetExecuteWidget` is not nil and `actor` is not nil | Decided |
| `subTargetDecided(actor)` | 10-11 | the same widget and `actor` is nil | Canceled |
| `_onTargetDecided(cursor, actor)`, `main/f60` | 15-16 | cursor 1 and `actor` is nil | Canceled |
| `_onTargetDecided` | 46-47 | cursor 1, another actor than the local player and a falsy `work.lockUserControl` | Decided |
| `_onTargetDecided` | 123-124 | cursor 1 and the local player | Decided |
| `_onTargetDecided` | 143-144 | the sub target cursor, `work.subTargetMagicFlag` equals true and the player's `_getGear()` is not 0 | CommandError |
| `processCharacterActorMainStatUpdated`, `main/f81` | 106-107 | the [dead target release](desktop-main-stat-target-release.md#handler-branches) | Canceled |

`_onTargetDecided` returns at PCs 2-7 while `isTutorialLock(3)` equals true, so
none of its calls runs then. The call at PCs 46-47 precedes the retainer
bazaar, place driven and talk branches of the same arm
([target decided arm](talk-command-client-contract.md#target-decided-arm)). A
decide that ends in a talk therefore requests the decided sound first.

## Limits

The scripts do not establish which input reaches either native sender, or
whether a command sent while an event plays by another route is silent.
