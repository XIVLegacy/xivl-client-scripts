# TalkCommand client contract

The static actor path catalog maps ID `24101` to
`/Command/System/TalkCommand` (`xivl-client-data:manifests/staticactor_class_paths.json:3101-3103`,
SHA-256
`d612438827e5997422ab6f64a807e567ddf1b953c532e8a319d67b93c53c9db0`). The
matched `TalkCommand` script derives from `SystemCommandBaseClass`.

## Eligibility

`TalkCommand.canFire` (`root/proto0`, PCs 0-29) uses its sixth command argument
(`A6` in the decoded chunk) as the candidate target. If the player is in active
mode, it requires `_isActorMainStatMode(2)`. It then requires `isLiving()`,
requires the target to be an instance of `NpcBaseClass`, and delegates the
final eligibility test to `_canExecuteTalk(target)`. A failed gate returns
false. Both mode tests and `isLiving` read the player, not the target.

| Predicate | Locator | Rule |
| --- | --- | --- |
| `CharaBaseClass.isActiveMode` | `chara/charabaseclass_cliprog.lua`, `root/proto18`, PCs 0-18 | `_isActorMainStatMode` of 2, 4, 8 or 16, taking the first truthy result. |
| `CharaBaseClass.isLiving` | `chara/charabaseclass_battle.lua`, `root/proto0`, PCs 0-14 | False when `_isAlive()` is falsey. Otherwise true when `hasGameParameter()` is falsey, and `0 < getHP()` when it is truthy. |

The decompiled member of `isLiving` omits the `getHP` comparison of PCs 8-11.
The original bytecode is the authority for that method.

## Reach and fire

`TalkCommand.fire` (`root/proto1`, PCs 0-28) uses the same argument as target.
It reads the player's and the target's `_getPos`, then
`target:getLimitedDistanceForTalk()`, then `math:distance` over the two
positions. When the limited distance is less than or equal to the measured
distance (PC 15), it calls `worldMaster:alert(worldMaster, 25081)` (PCs 17-21)
and returns true. Otherwise it calls `_executeTalk(target)` and returns true.
The explicit `worldMaster` operand is the text owner of row 25081, in the shape
of [WorldMaster message arguments](worldmaster-message-arguments.md).

`Math.distance` (`system/math.lua`, `root/proto0`) is the three-dimensional
Euclidean distance of its two coordinate triples through `_math.sqrt`.

`getLimitedDistanceForTalk` has four definitions in the 2671 installed script
resources:

| Class | Locator | Result |
| --- | --- | --- |
| `NpcBaseClass` | `chara/npc/npcbaseclass_event.lua`, `root/proto0` | 7 |
| `AetheryteParent` | `chara/npc/object/aetheryte/aetheryteparent.lua`, `root/proto0` | 10 |
| `RetainerFurniture` | `chara/npc/object/retainerfurniture.lua`, `root/proto0` | 4 |
| `GimmickNpcBaseClass` | `chara/npc/gimmick/gimmicknpcbaseclass.lua`, `root/proto2` | `gimmickNpcWork.talkRange` |

These are direct client gates and call order. They do not identify the native
eligibility predicate's implementation or the effect of `_executeTalk`.

## Target decided arm

`DesktopWidget._onTargetDecided` (`widget/desktopwidget_connector.lua`,
`root/proto60`) calls command `24101` on its main cursor arm. The handler
first returns when `self:isTutorialLock(3)` equals true (PCs 2-7). For cursor 1
and a decided actor that is not nil and not the local player, the arm returns
early under a truthy `work.lockUserControl` (PCs 41-45), takes the
bazaar command for another player's retainer bazaar, and takes a place driven
branch for actor classes 1200052 to 1200055 and 1200057. Otherwise, when
`isTargetTalkable()` is truthy, PCs 92-117 read
`player:getSystemCommand(24101)`, require a nonnil and `_isAlive` command, and
call `player:canCommand(command, nil, nil, nil, nil, actor)` followed, on a
truthy result, by `player:command(command, nil, nil, nil, nil, actor)`.

`isTargetTalkable` (`root/proto261` of the same connector) reads
`getMainTargetCharacter()`. It is false when `checkActor` of that actor is nil,
and false for a player target. Otherwise it returns the target's
`_isTalkable(player)`. `checkActor` (`root/proto6`) returns nil for a nil actor
or one whose `_isAlive()` equals false, and otherwise returns the actor.
`PlayerBaseClass.canCommand` and `command` are described in
[ShortCutAction command route](action-menu-shortcut-action-route.md#local-refusals).

The decide arm is not the only producer of the command.
`DesktopWidget.executePlayerSystemCommand` (`root/proto280` of the same
connector) also issues `24101`: it takes `getCurrentTargetCharacter()` as the
target (PCs 23-29) and passes it in the same operand position to `canCommand`
and `command` (PCs 141-163).

The bytecode does not establish which event-packet slot supplies `A6`, which
input reaches `_onTargetDecided`, or how command actor ownership and NPC/object
event ownership are handled. The static path mapping and script bodies do not
prove that a specific NPC or object uses this route.

## Provenance

The source is `lua/scripts/command/system/talkcommand.lua`, SHA-256
`b57ae2719e12bedc4451cdeb02f13fd04533a62d85748ea98da7f8321a15cf66`,
pinned in [`scripts.json`](../manifests/scripts.json). Its LPB is
`7vxx9w6/rlrq5x/q9yz7vxx9w6.le.lpb`, 836 bytes, SHA-256
`ad2e0c459b2c45c46af25b9f418c9d89eb86544e8630f8d218531223c940ddad`. The
decoded 823-byte payload SHA-256 is
`2717d0d91213fa21c3b6ddafa013b973eefbcfd27a147bfb61966e0cbc71df74`.
The payload is classified `matched-script` in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json). The other
members named on this page match [`scripts.json`](../manifests/scripts.json).
Prototype and PC locators were read with `ChunkReader` and `instruction` of
`tools/build_quest_contracts.py` after `decode_lpb` of
`tools/retail_script.py`.
