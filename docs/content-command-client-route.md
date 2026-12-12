# Content command client route

The decoded 1.23b Lua corpus preserves a client route from director work to
the main-menu Content command. `DirectorBaseClass` exposes the retained
`contentCommand` and `contentCommandSub` values, and mirrors updates through
`PlayerBaseClass.setContentCommandVariation` into player work. The player
client-program getters read that mirror. `MainMenuWidget` renders command
24302 from the retained values; the desktop connector reads the same values
when dispatching the command.

The static-actor class-path manifest maps 24302 to
`/Command/System/ContentCommand` and separately maps 24301 to
`/Command/System/PlaceDrivenCommand`
(`xivl-client-data:manifests/staticactor_class_paths.json:3278-3284`). The
recovered `ContentCommand` script divides the retained variation into
target-selection ranges. Its `canFire` method applies these checks:

| Variation range | Target check |
| --- | --- |
| `10000-19999` | No target is supplied. |
| `20000-29999` | No additional target restriction. |
| `30000-39999` | The target is a player. |
| `40000-49999` | The target is non-null and not a player. |
| `50000-59999` | The target is a member of the player's party. |

The recovered `fire` method returns false. These predicates establish client
target eligibility only; they do not identify any producer's selected
variation or a server operation for command 24302. The separate 24301 touch
path is not an alias for 24302: the main menu and desktop dispatch keep them
distinct, and instance-raid touch uses the place-driven route.

## Retained pair and MainMenu subtarget continuation

The following locators use zero-based Lua 5.1 instruction PCs and byte
offsets in the decoded LPB payload. A prototype offset identifies its first
instruction. The logical paths resolve through
`manifests/retail_lua_coverage.json`, which pins each installed LPB path,
wrapper size and SHA-256, and decoded payload size and SHA-256.

| Logical script under `lua/scripts/` | Decoded bytes | Decoded SHA-256 |
| --- | ---: | --- |
| `director/directorbaseclass.lua` | 3854 | `b63cd23139dc84b4e3c9d713c01278ee1d83f45a3658ba7587eec66af81ba93b` |
| `chara/player/playerbaseclass.lua` | 25833 | `1530dc2b53353888ccc6b47f78920ebd2c2d876335b9968196312153b0db464a` |
| `chara/player/playerbaseclass_cliprog.lua` | 2045 | `816eae5a48a7e4ad3c76939ac44aaf9488d4be00bd56a40fb65198edff15ca1d` |
| `widget/mainmenuwidget.lua` | 19478 | `185d856d406d46ba7416444ddc2212b68036f7d56d0ee62148be2567630c90b2` |
| `widget/desktopwidget_connector.lua` | 213474 | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |

Director `_onInit`, `root/proto5` at `0x4DA`, PCs 15-36, declares
`contentCommand` and `contentCommandSub` as `integer32` entries of
`directorWork._sync`.
PCs 37-53 put both names and `syncBuffer` in tag `contentCommand`, numeric
tag 1. In `_onUpdateWork`, `root/proto16` at `0xB7D`, PCs 31-34 select
structure `directorWork` and slot `contentCommand`. PCs 35-43 call the
player's `getQuestContentsCommandPermitFlag` and the director's
`getUseContentsCommand`. The latter result must be exactly true to reach
PC52, which calls the local player's `setContentCommandVariation` with the
current retained pair. The permit result is read but is not tested in this
ordinary update arm. The base `getUseContentsCommand`, `root/proto23` at
`0xEE2`, returns true. Subclasses may override it.

Player `setContentCommandVariation`, `root/proto58` at `0x53DF`, PCs 0-9,
converts each nil operand to 0 and writes `playerWork.variableCommandContent`
and `variableCommandContentSub`. PC12 calls
`desktopWidget:processUpdateContentCommandVariation()`.
The client-program getter, `root/proto4` at `0x572`, PCs 0-5, returns one
nil when the variation is 0. Otherwise PCs 6-10 return the retained
variation and subvariation in that order.

MainMenu `updateSystemCommand`, `root/proto12` at `0x265D`, PC187, reads
that pair. A nil variation skips the Content row at PCs 190-191. The
non-nil arm obtains command 24302 at PC194 and asks its target predicates
in order: none, all, player, non-player, party. The selected subtarget values
are respectively 100, 101, 102, 103 and 104. PCs 213-217 select 103 for
`isNpcTarget()`. Thus variation 40002, which lies inside the command's
40000-49999 predicate range, selects 103. This is a conditional mapping,
not evidence that a producer supplies 40002.

PC232 calls `addSystemCommand` with the ordered operands
`24302, 1102, 246, variation, subtarget`. The subvariation is not a row
operand. This addition follows the 24233 invitation-cancellation arm and
precedes the 24238 Check arm. Conditional omissions can change its row
ordinal. There is no fixed Content row index in this sequence.

MainMenu `executeCommand`, `root/proto16` at `0x3811`, PCs 123-140, treats
24302 specially. A nil subtarget or subtarget 100 directly tailcalls
`desktopWidget:executePlayerSystemCommand(commandID)` at PC132.
Otherwise PC136 stores 24302 in `work.castingSystemCommand`, then PC140
calls `requestSelectSubTarget(subtarget, true)`. Selecting the 103 row
therefore requests a subtarget before command dispatch.

MainMenu `processSubTargetDecided`, `root/proto5` at `0x1C6D`, PCs 0-12,
requires a non-nil decided actor and a positive `castingSystemCommand`.
PC12 calls `desktopWidget:executePlayerSystemCommand` with
`castingSystemCommand, nil, nil, decidedActor`. PCs 13-14 then clear the
stored command to 0. Desktop's method, `root/proto280` at `0x1EEE3`,
PCs 95-100, freshly reads the Content variation and subvariation. With the
continuation's nil overrides, its `canCommand` call at PC148 and `command`
call at PC163 carry that pair,
two nil operands, the supplied target, and trailing nil operands. An exact
false `canCommand` result takes the error path instead of the command call.

These static calls establish a conditional script route. They do not prove
that a physical input reaches the current menu, that the target-selection
owner remains current, that a target decision is delivered, or that the
application or server accepts the resulting request. Initial notification
delivery, producer choice and live input timing remain separate evidence.

This is a client-side work and menu route only. It does not establish which
native or other component supplies the retained values, their historical
values, or a server operation performed by command 24302.
A text scan of the decoded Lua corpus found no literal assignments to
`contentCommand` or `contentCommandSub`; this does not rule out a native or
other producer.

Evidence:

- `lua/scripts/director/directorbaseclass.lua:42-105,150-166,287-348`
- `lua/scripts/chara/player/playerbaseclass.lua:1502-1539,1595,2462-2480`
- `lua/scripts/chara/player/playerbaseclass_cliprog.lua:112-127`
- `lua/scripts/widget/mainmenuwidget.lua:1492-1545,1651-1667`
- `lua/scripts/widget/desktopwidget_connector.lua:13879-13897`
- `lua/scripts/command/system/contentcommand.lua:11-84,103-180`

The canonical source bytes are pinned in `manifests/scripts.json` (the
`ContentCommand` source SHA-256 is
`8d6e8752eb1cf72db7b90239065ccde3cd2decfdca01f18901ab21f7ffdb2564`). The
corresponding retail LPB
`7vxx9w6/rlrq5x/7vwq5wq7vxx9w6.le.lpb` is pinned in
`manifests/retail_lua_coverage.json` (SHA-256
`15e0747fc6203b0752895b2af1e7781c7f79f71802be3ebbae791c22c81e23e7`;
decoded payload SHA-256
`84e673de8388d8252c3372892d40adaae64c7043327cc3f5f57a109c2fd05ef9`).
