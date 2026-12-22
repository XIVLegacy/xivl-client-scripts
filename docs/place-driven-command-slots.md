# Place-driven command slots

An NPC push condition can place a command in the player's action tray without
a server event. This page records that route and the four-slot list behind it.

## NPC push names

`NpcBaseClass._onPushRequest(player, name)`
(`chara/npc/npcbaseclass.lua:528-562`) handles two names itself.

| `name` | Call on the player |
| --- | --- |
| `pushCommandIn` | `setPlaceDrivenCommandVariation(command, sub, npc, priority)` |
| `pushCommandOut` | `resetPlaceDrivenCommandVariation(command, sub, npc, priority)` |

Neither name reaches `_doServerOnPush`. Every other name does. The three
values come from `npcWork.pushCommand`, `pushCommandSub` and
`pushCommandPriority`. `NpcBaseClass` declares them as synchronized work,
`integer16`, `integer32` and `integer8`, under the tag `pushCommand`.
INFERRED: the server chooses them.

## Slot list

`PlayerBaseClass` keeps four slots of command, sub value, target actor and
priority in `playerWork.variableCommandPlaceDriven*`
(`chara/player/playerbaseclass.lua`). A nil sub value becomes 0 on set and on
reset. Command 0 marks an empty slot.

| Operation | Rule |
| --- | --- |
| set, `:2250-2361` | An identical four-value entry is ignored. The new entry goes before the first slot that is empty or has a priority less than or equal to the new one. Lower entries shift down and the fourth is dropped. If no slot qualifies, nothing changes. |
| reset, `:2364-2459` | Only an exact four-value match is removed. Later entries move up and the last slot is cleared. |

A newer entry therefore goes ahead of an older one of equal priority. A change
calls `desktopWidget:processUpdatePlaceDrivenCommandVariation()`.

`getPlaceDrivenCommandVariation(i)`
(`chara/player/playerbaseclass_cliprog.lua:130-164`) defaults `i` to 1 and
returns command, sub, target and priority, or nil for an empty slot or an
index above 4.

## Player touch entry

`PlayerBaseClass._onTouch(1, true)` (`playerbaseclass.lua:1502-1595`) outside an
instance raid sets command 30003 with priority 5 and the player as target when
a ready command 22004 exists and can fire. `_onTouch(1, false)` resets it.
`PlaceDrivenCommand.mapJudgeCommand` maps 30003 to 22004
(`command/system/placedrivencommand.lua`).

## Evidence boundary

These are recovered script branches from retail 1.23b `2012.09.19.0001`. Which
push condition names a particular actor carries is set outside these methods.
