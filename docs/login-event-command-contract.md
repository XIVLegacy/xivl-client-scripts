# Login event command client contract

`LoginEventCommand` is static actor `24105`. Its `fire` method plays the new
character opening, replays two cutscene sets and shows login notices. The route
into it is on the
[player command routes](player-command-event-routes.md) page.

## Operands

`PlayerBaseClass._onLoginEvent(self, code, arg, extra)` sends the command
`code, arg, nil, nil, extra` through `command`. INFERRED: the native command
route keeps that order, so `fire` receives them after the player.

`canFire` is always true. A true result from `fire` stops the command locally.
A false result continues to the ordinary server command route.

## Codes

| Code | Client behavior | `fire` result |
| --- | --- | --- |
| 20 | Plays opening cutscene `drm0l000` for `arg` 1, `drm0g000` for `arg` 2 and `drm0u000` for any other value, then `_fadeInAfterWarp` | false |
| 1 | Replays `etc5l110`, `etc5g110` or `etc5u110` for `arg` 1, 2 or 3 | See below |
| 2 | Replays `etc5l310`, `etc5g310` or `etc5u310` for `arg` 1, 2 or 3 | See below |
| 21 and above | Shows a login notice, below | true |
| Any other | Nothing | true |

Code 20 creates the cutscene through `worldMaster:createCutScene` and calls
`startCutScene(1, 61, 1, 0)`.

### Replays

Each replay gets a quest actor from `_getQuestActorForCutSceneReplay`, passes it
to `createCutScene`, calls `startCutScene(1, 61, 2)`, deletes the cutscene and
deletes the actor if it is alive.

| Cutscenes | Quest actor |
| --- | ---: |
| `etc5l110` | 110839 |
| `etc5g110` | 110829 |
| `etc5u110` | 110849 |
| `etc5l310`, `etc5g310`, `etc5u310` | 110841 |

When the second result of `startCutScene` is 1, `fire` calls
`_fadeInAfterWarp` and returns false. Otherwise it calls `_fadeIn(0.5)` and
returns true.

### Notices

For a code of 21 or more, `fire` locks player control, runs chara scheduler
`0x04FE9000` on the player, waits 8, calls `worldMaster:notify(extra, n)` when
the code has a value `n`, unlocks control and returns true.

| Code | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 to 33 | 35 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `n` | 16 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 17 |

Code 34 and codes above 35 run the same steps without a notice.
`WorldMaster.notify` passes its two arguments to `desktopWidget:showLog` with
category value 32. Which text `n` selects for a given `extra` is not traced.

## Limits

These are recovered script requests. Which codes a retail server sent, and the
native cutscene and fade behavior, are not established here.

## Evidence

- `lua/scripts/command/system/logineventcommand.lua`, SHA-256
  `07340e0edf4669e3842b7843eeda59dba314cd016b9e3b9476759e1c3eb13a75`.
- `lua/scripts/chara/player/playerbaseclass.lua`, SHA-256
  `6226b3fa15dfdbad279b7dba453f8a3b76fcb8b68bad6e14f5403d52987f76e4`.
- `lua/scripts/world/worldmaster_event.lua`, for `notify`.
- All three are pinned in `manifests/scripts.json`.
- `xivl-client-data:manifests/staticactor_class_paths.json` for id `24105`.
