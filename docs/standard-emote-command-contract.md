# Standard emote command target contract

The standard emote menu and typed-emote wrappers preserve a selected other
player in the fifth argument after the command object. Original bytecode
resolves the shared menu branch that the decompiled Lua renders as an empty
arm. These are static client input and dispatch facts, not an observed
request/reply exchange or successful playback.

## Menu and typed callers

`EmoteListWidget.processUICommandDefault` reads the selected row's `EmoteID`
and calls `executePlayerSystemCommand(24102, E, 1)` for an ordinary emote.
In `DesktopWidget.executePlayerSystemCommand`, comparison with 24102 takes
the jump to the shared current-target branch. Its eligibility and command
calls preserve this ordered tail after the resolved command object:

| Position | Value |
| --- | --- |
| 1 | Selected emote ID `E`. |
| 2 | Display flag 1. |
| 3-4 | nil, nil. |
| 5 | Current target character `T`, or nil when no character is selected. |
| 6-9 | nil, nil, nil, nil. |

The target getter forwards the current cursor result to `_getTargetCharacter`.
It does not replace another selected player with the local player.

For the typed Bow path, `emote.csv` row 105, column 3, carries text-command
key 247. `xtx__textCommand.csv` row 247 contains `/bow` in its English
command cells. The exact parsed-key-247 branch of `executeTextCommandLocal`
calls `emoteCommand(105, subcommand)`. A missing subcommand keeps its display
flag true. `executePlayerEmote` converts that flag to numeric 1 and obtains
the current target when no explicit target was supplied. It clears that
target only when it equals the local player, then calls
`executePlayerCommandLocal(24102, E, flag, nil, nil, T)`.

The fixed helper formals pad omitted later positions with nil. The desktop
`command` helper and player request callback use open vararg CALL operands,
preserving the complete nine-position tail. A decompiler's single displayed
vararg expression does not establish truncated forwarding. The native slash
parser's acceptance of an actual submitted line remains a separate
observation from the static sheet and parsed-key branch.

## Emote List opening and initial index

STATIC. The connector's `analyzeShortCutCommand` handles
`UILuaCommands.EmoteList` in `root/proto77` PCs 40-46. It gets static
widget 15 and tailcalls `openEmoteList` with no extra arguments. The
[tray registration](confirm-prompt-client-contracts.md)
identifies that slot as `ConsoleIconTrayWidget`. The tray's
`openEmoteList` (`root/proto5` PCs 0-6) returns true for an existing
nonnil `EmoteListWidget` child. On a nil result, PCs 7-12 tailcall
`desktopWidget:openChildWidget("EmoteListWidget", tray, true)`.
Connector `root/proto536` PCs 0-9 forwards the tray's widget index,
the child class name, a nil explicit window name, the tray and true to
`openWidget`. The [creation request](content-director-ui-contracts.md#openwidgetlocal-creation-request)
owns its later admission checks.

On the admitted WidgetBase initialization path, `root/proto0` calls
`initCommon` at PC 86, the selected widget `init` at PC 95 and
`processWidgetCreated` at PC 132. EmoteList `init` (`root/proto0`
PCs 81-89) requests `setModal(true)`, calls `updateEmoteList` and then
calls `setFocusedIndex("ListBox_EmoteList", 1)`. The common
`setFocusedIndex` (`root/proto114` PCs 0-4) requests only the numeric
`SqwtFocusedIndex` write on that named control.

The [creation callback](desktop-widget-root-slots.md#creation-callback)
can call the new widget's `show()` without arguments at connector
`root/proto532` PCs 59-60. The [shared show](item-list-open-focus.md#shared-show)
then requests input enable and `Anime="Show"` at common
`root/proto40` PCs 18-37. The EmoteList chunk has no
`processBeforeShow` or `processAfterShow` override. The inherited
methods (`root/proto41` and `root/proto42` PCs 0-1) return true.
These script paths identify the show request and the stored list-index
request. The effective native recipient is UNKNOWN. See
xivl-decomp:docs/resource/sqwt-listbox-constructed-parts.md,
Emote List initial focus.

Reproduce with `tools/retail_script.py` and the pinned unluac
disassembler. The connector identity is in
[Original-bytecode locators](#original-bytecode-locators). All LPB
paths in this table are relative to `client/script`.

| Script | LPB path | LPB bytes | LPB SHA-256 | Decoded bytes | Decoded SHA-256 |
| --- | --- | ---: | --- | ---: | --- |
| EmoteListWidget | `n1635q/5xvq5y1rqn1635q.le.lpb` | 9255 | `1cfd5a5bcfb5f1d5c4b47d6f3cffb27a9d0b560517736e5c8d92a279f8a180f6` | 9242 | `46b7a5f0a871627a35bc40a61f55716ccd1b9b9c4297589ab3ca135ccb7e88aa` |
| ConsoleIconTrayWidget | `n1635q/7vwrvy517vwqs9ln1635q.le.lpb` | 18579 | `892ac23eb20269dc847572c7a9877f31fb7766137d76b32f1a7e6ca671bd2af5` | 18566 | `498b25c7365180cd1ecff32d099ebc3e38fae0c6b6cd9d1f6e3a0953a33e3a7e` |
| WidgetBaseClass | `n1635q/n1635q89r57y9rr.le.lpb` | 4080 | `aad807a42296e93301582defc8f15e4003b8093af672794282cd54950cc556ad` | 4067 | `11e5bab509c4dbbd7e2767d35cdf132a59b5c510c32c2e215f83cac713115140` |
| WidgetBaseClass common | `n1635q/n1635q89r57y9rr_7vxxvw.le.lpb` | 32996 | `c549f746370366f9827570ee22201516e07a05d91829ca643a2e2ec0c73bcf3c` | 32983 | `7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b276546af4e6a5de5f` |

## Separator rows

STATIC. `EmoteListWidget.addEmoteDataSeparator` (`root/proto8`,
decoded code start `0x17DA`) writes a row of `EmoteList`. It sets
`EmoteData` and `EmoteIcon` to `Hidden`, `EmoteSeparator` to
`Visible`, and `EmoteID` to -1 (PCs 0-23, `0x17DA..0x1836`).
PCs 24-29 write the supplied separator title. The helper writes
no `enabled`, `SystemEnable` or `MainEnable` value.

STATIC. `EmoteListWidget.init` (`root/proto0`, PCs 10-13,
`0x2D9..0x2E5`) subscribes `ListBox_EmoteList` to
`UILuaCommands.OperateItem`. In `processUICommandDefault`,
the `OperateItem` branch reads the `EmoteID` of the supplied index.
A result of -1 reaches the immediate return
(`root/proto1`, PCs 21-25, `0x78F..0x79F`) before it can
dispatch an emote or request window close. That is a script
settlement rule, independent of the native focus candidate rule.

The original LPB and payload are pinned under
[EmoteListWidget tab subscriptions](tab-changed-widget-reactions.md#emotelistwidget-tab-subscriptions).
The root binds the separator method at PC 33. The native candidate
scan and markup join are in
`xivl-decomp:docs/resource/sqwt-listbox-constructed-parts.md#bound-row-candidate-eligibility`.

## Conditional server fallback

`command.csv` row 24102, column 29, is signed -1. `getPriority` reads that
column, and `CharaBaseClass.getCommandName` consequently selects
`commandRequest` for this system command. `CommandBase.isDesktopCommandMode`
returns false; neither selected derived class overrides it.

`PlayerBaseClass.canCommand` skips `_canExecuteCommand` for that name and
calls command `canFire`. `EmoteStandardCommand.canFire` checks living state
and the specific salute/seasonal conditions. It has no selected-player
refusal. Its `fire` handles an `NpcBaseClass` target locally; other targets
return false. The request callback therefore reaches `_doServerOnCommand`
when the inherited command method and `fire` both return false and the
remaining native transport gates pass.

For an `NpcBaseClass` target, `fire` (`root/proto1` PCs 16-31) calls
`player:_executeEmote(target, emoteId)` and returns true when it returns true,
so no command request is sent for that emote. A false result takes the fallback
above. `PlayerBaseClass.command` (`root/proto44`) records the `commandRequest`
information (PCs 49-52) and sets `playerWork.commandBurstBlocker = 1`
(PCs 53-54) after `_executeCommand` returns, whether or not `fire` consumed the
emote. The native match and condition packet are in
`xivl-decomp:docs/event/npc-emote-condition-wire.md`.

The conditional native envelope, descriptor lookup and argument serializer
remain owned by
`xivl-client-structs:docs/player-command-wire-contract.md` and
`manifests/player_command_wire_contract.json`. A successfully resolved target
control uses tag `06` and its binding reference in position five. Explicit
nils retain their positions. The runtime command-control reference, executing
player and selected target are separate identities; static command ID 24102
does not identify the runtime command object.

The `0x00E1` consumer separately accepts a packed presentation selector,
target key and route-control halfword. Its source actor comes from dispatch
context (`xivl-decomp:docs/actor/action-queue.md`, compact producer).
Neither emote ID 105 nor the text-command key is an authenticated Bow
presentation selector. The existing Dance/Kneel witnesses and Bow's unproved
selector join remain in
`xivl-decomp:docs/actor/emote-animation-ids.md`. No selected-player Bow
request/reply pair or historical target policy follows from these callers.

## Original-bytecode locators

All paths below are under `lua/scripts/`; PCs are zero-based. Extraction
`2012.09.19.0001`, canonical sources and original LPB/payload identities are
pinned in [`scripts.json`](../manifests/scripts.json) and
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).

| Script and method | Prototype / PCs | Decoded offsets |
| --- | --- | --- |
| `widget/emotelistwidget.lua`, `processUICommandDefault` | `root/proto1`, 16-20, 38, 40-45 | `0x077B`-`0x078B`, `0x07D3`, `0x07DB`-`0x07EF` |
| `widget/desktopwidget_connector.lua`, `executePlayerSystemCommand` | `root/proto280`, 54, 56, 65-69; 141-148, 156-163 | `0x1EFBB`, `0x1EFC3`, `0x1EFE7`-`0x1EFF7`; `0x1F117`-`0x1F133`, `0x1F153`-`0x1F16F` |
| Same, `getCurrentTargetCharacter` | `root/proto33`, 0-3 | `0x91CA`-`0x91D6` |
| Same, `executeTextCommandLocal` | `root/proto463`, 1531-1539 | `0x2B956`-`0x2B976` |
| Same, `emoteCommand` | `root/proto472`, 0-15 | `0x2E4B2`-`0x2E4EE` |
| Same, `executePlayerEmote` | `root/proto286`, 0-10, 15-21 | `0x1F8F9`-`0x1F921`, `0x1F935`-`0x1F94D` |
| Same, `executePlayerCommandLocal`, `executeCommand`, `command` | `root/proto273`, 0-14; `root/proto271`, 27-39; `root/proto272`, 0-9 | `0x1E640`-`0x1E678`; `0x1E4D5`-`0x1E505`; `0x1E5C9`-`0x1E5ED` |
| `chara/player/playerbaseclass.lua`, `command`, `_onCommandRequest` | `root/proto44`, 35-47; `root/proto43`, 0-16 | `0x42EE`-`0x431E`; `0x41C3`-`0x4203` |
| `command/system/emotestandardcommand.lua`, `fire` | `root/proto1`, 16-31 | `0x02B6`-`0x02F2` |

The connector LPB is `n1635q/65rzqvun1635q_7vww57qvs.le.lpb`, 213,487
bytes, SHA-256
`0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425`.
Its decoded payload SHA-256 is
`685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621`;
canonical connector Lua SHA-256 is
`9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01`.
The selected source members and six original chunks were authenticated
against those manifests. `tools/retail_script.py` reproduces the decoded
chunks; `ChunkReader` and `instruction` in `tools/build_quest_contracts.py`
expose the original branch and CALL operands.
