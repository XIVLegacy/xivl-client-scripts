# Port door client contract

`MapObjPortDoor` supplies two question methods for the ferry dock gates. They
ask and report the answer. They do not move, animate or change the door.

## Initialization

`initForEvent(self, a, b, c)` reads none of its three arguments. It performs
these steps:

1. Call `initWork` with a `dummy` (`integer32`) table and a table declaring
   `layout` and `instance` (`integer16`).
2. Call `_setGroundOn(false)`.
3. Load text set 175, `mapObjPortDoor`.

`NpcBaseClass.initWork` ignores its first table argument, so the recovered
helper stores the `layout` and `instance` declarations in `work._temp` and an
empty table in `work._sync`. The class assigns and reads neither field. It
therefore needs no child initializer values. The inherited
[initializer layout](actor-director-initializer-operands.md#npc-substitutions)
still applies before the child call.

## Methods

Both take one argument after self that no instruction reads.

| Method | Calls | Returns |
| --- | --- | --- |
| `eventIn` | `worldMaster:say(self, 1)`, then `worldMaster:ask(self, self, 2, 2)` | `true` on result 1, otherwise no value |
| `eventOut` | `worldMaster:ask(self, self, 6, 2)` | `true` on result 1, otherwise no value |

`WorldMaster.ask` returns nil for widget result -3, so that case returns no
value too. Neither method calls a character scheduler, writes a work field or
starts an animation. The only wait is the one inside the question widget.

| Row | Text | Used by |
| ---: | --- | --- |
| 1 | Approaching the docks boards you on the ferry before it leaves | `eventIn` say |
| 2 | Approach the ferry docks? | `eventIn` prompt |
| 3, 4 | Yes, No | `eventIn` options |
| 6 | Leave the ferry docks? | `eventOut` prompt |
| 7, 8 | Yes, No | `eventOut` options |

The class requests neither row 5, which reports entry to the docks, nor row 9,
which explains that logout, Teleport and Return remove the passenger from the
sailing list.

## Invocation

No decoded script calls these methods on this class, and the class overrides
no talk, push or notice callback. The pinned executable (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`) has no
ASCII occurrence of `eventIn` or `eventOut`. A server request by name is the
route left by these searches. A name assembled at run time is outside them.

## Not established

- The door trigger and event condition retail used before each request.
- The warp, gate or passenger-list change that followed a `true` answer.
- When retail showed rows 5 and 9.

## Source identity

| Resource | LPB SHA-256 | Decoded payload SHA-256 | Source SHA-256 |
| --- | --- | --- | --- |
| `729s9/wu7/x9uv80/x9uv80uvsq6vvs.le.lpb` (`chara/npc/mapobj/mapobjportdoor`) | `651ff270b96345eb9389f6a3d9793a21f9fc1156d108e0424b6abb0f5652bdec` | `a7179c5df6e5b021beb7ee5c655772c49872c1eef6d57c1d0696c7609b286d65` | `8000039a67ecc2b745bf865b54d084099bdbb468052720ecd98c58b34190e66c` |
| `729s9/wu7/wu789r57y9rr.le.lpb` (`chara/npc/npcbaseclass`) | `3f1dcc3416f7e22db138a6dcc730b095f81f3d0ceb458a7ded7d5b0d17df55c9` | `1941c40b64cacd721d271b36e31017a24f908b8ea518f713b44da17bb4e57627` | `f18c6c3198db0402431ca6aa683b601afbf5a0dc5c22481b3c1da1deabef0dc2` |
| `nvsy6/nvsy6x9rq5s_5o5wq.le.lpb` (`world/worldmaster_event`) | `4ced313114ab09753ad0dc82ea8e9cd12c66d31447c967e91883932291cd7459` | `c7db606357f8e5811809a6232157c2c9ac1daf0055cfcaa01fbbc7051fd68bf5` | `744487a7caaa94e1c4d2056cc07686a894c6ba336bbd021bbffeebceef2ad099` |

Row text is from `xivl-client-data:csv/mapObjPortDoor.csv` (SHA-256
`db8e3dc4825b80d56967a9eaf7ac58c30ea1cb910f498571118fa5de11c9aea4`). This is
static reading of the decompiled payloads, not client execution.
