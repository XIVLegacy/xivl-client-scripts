# Desktop target shortcut commands

`DesktopWidget.processUICommandEvent` answers the `UILuaCommands` self, party,
nearest and last attacker target commands of the key sheet. The selection each
command makes is script code over target and group natives. Native delivery of
a key to this handler is recorded in
`xivl-decomp:docs/input/target-shortcut-routing.md`.

## Source identity and method

These inputs are from FINAL FANTASY XIV build `2012.09.19.0001`.

| Input or output | Bytes | SHA-256 |
| --- | --- | --- |
| `client/script/n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | 213487 | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` |
| Decoded Lua 5.1 chunk | 213474 | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `client/script/n1635q/65rzqvun1635q_p.le.lpb` | 6599 | `ba43cd71b0c5a36a74ff947a6bd00c2b7bfe3942be85b72dec504ff848fd5b22` |
| Decoded Lua 5.1 chunk | 6586 | `ce7cbc20ea49771cccb4066980ed42afdf4ac088e8bb776f143ef75e6f25cb58` |

The chunks are `widget/desktopwidget_connector.lua`, called the connector
below, and `widget/desktopwidget_u.lua`. `tools/retail_script.py` decodes them
and the pinned `unluac` JAR disassembles them. PCs are zero-based and count
instructions, excluding labels and directives.

Of the 2671 installed chunks, only the connector names any command on this
page as a `UILuaCommands` string.

## Arms

STATIC. `processUICommandEvent` is `main/f62`. The arms follow the
[gates](desktop-window-shortcut-commands.md#gates-before-the-arms) at PCs 0-4,
18-20, 266-270 and 271-306, and precede the sub-target return at PCs 452-456,
so they also run during a sub-target selection. In the tutorial arm none of
them acts. Command names omit the `UILuaCommands.` prefix.

| Command | PCs | Request |
| --- | --- | --- |
| `TargetMyPlayer` | 308-314 | `setTargetCharacterForMyPlayer(true)` |
| `NearestPC` | 315-321 | `_setTargetNearestCharacter(1)` |
| `NearestNPC` | 322-328 | `_setTargetNearestCharacter(2)` |
| `NearestEnemy` | 329-335 | `_setTargetNearestCharacter(3)` |
| `PartyTarget1` to `PartyTarget7` | 336-391 | `partyMemberTargetShortcut(N, true)` with the number of the command |
| `TargetLastAttacker` | 392-407 | `_getLastAttacker()`, then `setCurrentTarget` of a non-nil result that passes `isValidTarget` |
| `PartyTargetPrev`, `PartyTargetNext` | 408-423 | `changeTargetOnlyPartyMember(false or true, true)` |
| `FaceTarget` | 438-451 | The local player `_turn` toward the current target, when there is one other than the local player |

## Self

STATIC.

- `setTargetCharacterForMyPlayer(keep)` (`main/f48`) is
  `setShortcutTarget(worldMaster:_getMyPlayer(), keep)`.
- `setShortcutTarget(actor, keep)` (`main/f346`) reads the current cursor
  number. A nil actor clears that cursor (PCs 2-8). On cursor 1 an actor that
  fails `isValidTarget` returns false (PCs 9-18). On another cursor an actor
  that fails `checkSubTargetable` returns false (PCs 19-27). With `keep` other
  than true during a sub-target selection it calls `subTargetDecided` (PCs
  28-38). Otherwise it returns `setTargetCharacter(cursor, actor)` (PCs 39-43).
- `isValidTarget(actor)` (`main/f38`) is false unless `isPropertyEnabled(2)`
  holds. A dead actor passes only when `getConfigFlag(43)` is not true and
  `checkEnemyModeTarget` is not true.
- `setTargetCharacter(cursor, actor)` (`main/f46`) returns false while
  `work.targetCursorMask` is true (PCs 0-5), for cursor 1 while the local
  player holds a lock-on target (PCs 6-16), for the first sub-target cursor
  with an actor that fails `checkSubTargetable` (PCs 17-30) and for an actor
  farther than 50 from the local player (PCs 31-52). Otherwise it calls
  `_setTargetCharacter` and `afterTargetChanged` (PCs 53-60).

## Party members

STATIC.

- `partyMemberTargetShortcut(number, keep)` (`main/f349`) asks
  `getPartyMemberWorkIndex` for a member index. Index 0 returns. Otherwise it
  calls `setTargetCharacterForPartyMember(index, keep)`.
- `getPartyMemberWorkIndex(number)` (`main/f347`) walks the indexes 1 to 8 and
  counts those for which `isPartyMemberActorMe` is false. It returns the index
  that reaches `number`, or 0. The numbers therefore count the members other
  than the local player in group order.
- `isPartyMemberActorMe(index)` (`main/f350`) is false unless
  `isJoinedPartyMyPlayer()` holds and the group has that many members.
  Otherwise it is `_isMember(myPlayer, index)`.
- `isJoinedPartyMyPlayer()` (`main/f337`) is true when the local player group
  has more than one member. The group comes from `getPlayerParty`, recorded in
  `xivl-decomp:docs/script/target-selection-receivers.md`, "Local party and
  negotiation reads".
- `setTargetCharacterForPartyMember(index, keep)` (`main/f345`) does nothing
  when `getPartyMemberActor` is nil and otherwise calls
  `setShortcutTarget(actor, keep)`.
- `getPartyMemberActor(index)` (`main/f344`) is nil unless the player is in a
  party, the index is inside the member count and `_isExistInClientMember`
  holds. It returns `_getMember(index)`.

A player with no party of two or more therefore selects nothing with these
commands.

## Nearest

STATIC.

- `_setTargetNearestCharacter(selector)` (`widget/desktopwidget_u`
  `main/f12`) returns false while `work.targetCursorMask` is true, and when
  the current cursor is 1 and the local player holds a lock-on target. Otherwise it calls
  `_setTargetNearestCharacter_cpp(selector)`, whose native contract is in
  `xivl-client-structs:docs/achievement-target-native-contract.md`, "Target
  natives".
- `_onCheckTargetableNearest(cursor, candidate, selector)` (connector
  `main/f45`) rejects, on cursor 1, a candidate that fails `isValidTarget` and,
  on the first sub-target cursor, one that fails `checkSubTargetable`. It
  rejects every candidate on another cursor.
- Selector 1 then rejects a candidate that is not a player, selector 2 rejects
  a player, selector 3 rejects one that fails `checkEnemyModeTarget`, and
  selector 4 also rejects one whose `getHateType` is 1. Every other selector
  rejects.

The candidate walk and its ordering are native and recorded in
`xivl-decomp:docs/net/target-cycle-and-pick.md`.

## Limits

The page records script requests. It does not establish when a server writes
the properties the checks read, which actor `_getLastAttacker` returns, whether
`_turn` is visible to a server, or how a retail session presents a selection.
