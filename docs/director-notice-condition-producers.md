# Director notice condition producers

No client producer is known for the director condition names `noticeRequest`,
`reqForChild` or `raidNoticeEvent`. On the statically traced route, the client
sends a director Notice `EventStart` in answer to a server Kick that names the
condition.

## Name searches

| Search | `noticeRequest`, `reqForChild`, `raidNoticeEvent` |
| --- | --- |
| Byte search of the 2671 decoded script payloads | No occurrence |
| ASCII and UTF-16LE search of the executable | No occurrence |
| Raw ASCII byte search of every file in the installation tree | No occurrence |

The executable is `ffxivgame.exe`, image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.

The related name `noticeEvent` occurs in three decoded scripts, none of which
raises an event:

| Script | Use |
| --- | --- |
| `director/directorbaseclass` | `_onEventCancel` calls `_resetFade` on its first argument after self when the condition name is `noticeEvent`. It closes the director's owned content widgets for every name. |
| `chara/player/playerbaseclass` | Passes the name to `_isEventPlaying`. |
| `commanddebugger/commanddebuggerdev` | Passes the name to `_cancelNotice`. |

## Director script paths

`DirectorBaseClass._onNoticeRejected` is empty. The only other definition in
the decoded corpus is on `NpcBaseClass`, so no director class overrides it.

The `_assignForChild` entries in `DirectorBaseClass._onInit` are work table
declarations with values 240 and 64. They are not event conditions and name no
child request.

## Native route

| Function | Direct callers |
| --- | --- |
| `0x00895D20`, Notice activation | `0x006EE680`, at `0x006EE79C` and `0x006EE8F7` |
| `0x006EE680`, ready-actor apply | `0x0089D230`, at `0x0089D256` |
| `0x0089D230`, Kick receiver apply | Referenced by the data word at `0x010574BC` |

The callers come from the Ghidra 12.1.4 cross-reference index of the pinned
executable. The
[Notice staging contract](https://github.com/XIVLegacy/xivl-decomp/blob/bbf1e26e3c1eb13b9eef37ee2a21f7c3e897aff7/docs/event/notice-widget-lifetime.md#matching-condition-and-first-eventstart)
owns the Kick apply, the condition lookup by name, the `EventStart` fields and
the unchecked use of a missing condition.

## Server consequence

Registering one of the three names stores a condition. These searches give no
client action that sends it unprompted. If a server kicks a registered name,
the client echoes that name in `EventStart`, and the server ends that event as
for any other Notice. Every name the server kicks needs a registration.

## Not established

- Names assembled at run time or stored in packed or encoded data.
- Indirect calls to the functions above that the cross-reference index does not
  record.
- Whether retail servers registered or kicked these names, and with what
  arguments.
- What retail sent to end such an event.

## Source identity

| Resource | LPB SHA-256 | Decoded payload SHA-256 | Source SHA-256 |
| --- | --- | --- | --- |
| `61s57qvs/61s57qvs89r57y9rr.le.lpb` (`director/directorbaseclass`) | `7bca9ccb9f130ea27ea8e43dd94afdb6ba0acf9f133f6294564988a281e72d7b` | `b63cd23139dc84b4e3c9d713c01278ee1d83f45a3658ba7587eec66af81ba93b` | `45c87f548a82e81681433d6ad89c6de6fc62f313cead66e72bf8b8cf7aa55a82` |

The other scripts are identified in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).
