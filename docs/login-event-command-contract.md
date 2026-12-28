# Login event command client contract

`LoginEventCommand` is static actor `24105`. Its `fire` method plays the new
character opening, replays two cutscene sets and shows login notices. The route
into it is on the
[player command routes](player-command-event-routes.md) page.

## Operands

`PlayerBaseClass._onLoginEvent(self, code, arg, extra)` sends the command
`code, arg, nil, nil, extra` through `command`. INFERRED: the native command
route keeps that order, so `fire` receives them after the player.

`canFire` is always true. STATIC: a true result from `fire` ends
`_onCommandEvent` before `_callServerOnCommand`, so that call sends no c2s
`0x012D`. A false result continues to the ordinary server command route.

## Command name and close

The command name is `commandContent`. OBSERVED: sheet `command` row `24105` has
priority 4 in column 29. STATIC: `CharaBaseClass.getCommandName` maps a system
command with that priority to `commandContent` (`root/proto17` PCs 53-66).
`canCommand` therefore requires `_canExecuteCommand`, which it skips for
`commandRequest`.

INFERRED: `commandContent` opens as a Block command. The palette selector is 0
in the published capture rows. The native byte `0x0134C3FE` it is compared with
loads as zero, and no encoded store to it was found.

STATIC: `_onPreCommand` and `_onPostCommand` take and release the
[mode 32 locks](desktop-widget-mode-hud-contract.md) around an activated
`commandContent` record, for every code. When the script thread completes, the
record ends and `_onPostCommand` receives true
([thread completion](https://github.com/XIVLegacy/xivl-decomp/blob/e535c13c7e1ab0830017cae9a8fa0e089bd6e705/docs/script/command-admission-state.md#thread-completion)).
STATIC: the Block end cleanup also clears a native code of 21 or more
([dream code](https://github.com/XIVLegacy/xivl-decomp/blob/e535c13c7e1ab0830017cae9a8fa0e089bd6e705/docs/net/mount-and-dream-value-consumers.md#dream-code-of-0x01a7)).

A staged command is a separate case. STATIC: native code then sends a `0x012D`
without the command arguments before `fire` runs
([command admission records](https://github.com/XIVLegacy/xivl-decomp/blob/e535c13c7e1ab0830017cae9a8fa0e089bd6e705/docs/script/command-admission-records.md)).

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
`0x04FE9000` on the player, waits 8 seconds
([wait unit](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/scheduler-item-native-contract.md#yield-and-resume)),
calls `worldMaster:notify(extra, n)` when the code has a value `n`, unlocks
control and returns true. This lock pair is separate from the `commandContent` pair.

| Code | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 to 33 | 35 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `n` | 16 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 17 |

Code 34 and codes above 35 run the same steps without a notice.
`WorldMaster.notify` passes its two arguments to `desktopWidget:showLog` with
category value 32. Which text `n` selects for a given `extra` is not traced.

### Lying pose and get-up

`0x04FE9000` releases a lying pose that `fire` does not start. STATIC: MyPlayer
initialization requests the pose with selector `0x04FE8000` for codes 21 and 35
and `0x04FE803B` for the other codes from 22 up
([dream code](https://github.com/XIVLegacy/xivl-decomp/blob/e535c13c7e1ab0830017cae9a8fa0e089bd6e705/docs/net/mount-and-dream-value-consumers.md#dream-code-of-0x01a7)).

| Selector | Character bank under `act/cmn/lib/base` | Content |
| --- | --- | --- |
| `0x04FE8000`, `0x04FE803B` | `4072` | Loops the still pose `cbem_bed_out_1` and holds the scheduler at frame 1, then plays `cbem_bed_out_2` |
| `0x04FE9000` | `4073` | No motion, one parameter clip with the text `chara/cancelchantsyncclip/lib` |

The clips in both banks are OBSERVED. STATIC: the hold is a
[RaptureChantSyncClip](https://github.com/XIVLegacy/xivl-decomp/blob/e535c13c7e1ab0830017cae9a8fa0e089bd6e705/docs/actor/cast-selector-schedulers.md#chant-wait-and-release)
with no time limit of its own. STATIC: the parameter clip writes the
[chant value](https://github.com/XIVLegacy/xivl-decomp/blob/e535c13c7e1ab0830017cae9a8fa0e089bd6e705/docs/resource/cut-status-and-parameter-clips.md#character-bucket-12-control-request)
that this hold waits for. The scheduler then ends the loop and starts
`cbem_bed_out_2`.

OBSERVED: `cbem_bed_out_2` is 210 frames at 30 per second, 7.0 seconds, in the
nine models that have the bank (`c001` to `c009`). INFERRED: the get-up ends
inside the 8 second wait. INFERRED: a release that runs before the scheduler of
bank `4072` has started is lost, and the pose then stays held.

`0x04FE803B` adds effect bank `client/vfx/lib/0059`. INFERRED: the get-up then
also plays a sound and an effect, and `0x04FE8000` plays neither.

## Limits

These are recovered script requests and static readings of installed files. The
native cutscene and fade behavior is not established here.

OBSERVED: the one retained s2c `0x01A7` sample carries code 22 and argument 2.

Open:

- Which other codes a retail server sent.
- Whether a retail login activates the command at once or stages it.
- Whether the player's appearance is always applied before the pose is
  requested. UNPROVED. INFERRED: the pose is lost if it is not.

## Evidence

- `lua/scripts/command/system/logineventcommand.lua`, SHA-256
  `07340e0edf4669e3842b7843eeda59dba314cd016b9e3b9476759e1c3eb13a75`.
- `lua/scripts/chara/player/playerbaseclass.lua`, SHA-256
  `6226b3fa15dfdbad279b7dba453f8a3b76fcb8b68bad6e14f5403d52987f76e4`.
- `lua/scripts/world/worldmaster_event.lua`, for `notify`.
- `lua/scripts/chara/charabaseclass.lua`, for `getCommandName`.
- All four are pinned in `manifests/scripts.json`. The PCs count from zero in
  the decoded payloads pinned in `manifests/retail_lua_coverage.json`.
- Installed `command` sheet data resource `0x01030386`, value at `+0x23`,
  SHA-256 `a90599744616028dd412f1d0d4a73514f18ec2dc467969d05f3a8c8bab206218`.
- `client/chara/pc/c001/act/cmn/lib/base/4072`, SHA-256
  `b0c152cf310c9c814ed21690276df63f092add6d26714a03ecace55b0b107238`, and
  `4073`, SHA-256
  `170ef56808bd5a9c292821c135f3928a632d2a42c228bd2a050001bb0b78fa98`.
- `client/vfx/lib/0059`, SHA-256
  `46117ba78ae401cf5d0bf32bfec6202fdf40ab08a2f5ac04d57ebe1f854c053d`.
- `xivl-captures:studies/command-registration/README.md` for the palette
  selector.
- `xivl-captures:derived/payload_samples.json`, s2c `0x01a7` sample 0.
- `xivl-client-data:manifests/staticactor_class_paths.json` for id `24105`.
