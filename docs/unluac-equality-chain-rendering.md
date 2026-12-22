# Equality-chain rendering in the canonical corpus

A source condition of the form `v == a or v == b or v == c` can appear in the
decompiled text as empty branches followed by a test that seems to cover only
the last value.

```text
if v == a then
elseif v == b then
else
end
if v == c then
  body
end
```

In the Lua 5.1 bytecode of the chains checked here, every one of the earlier
tests jumps into `body`. The body runs for `a`, `b` and `c`.

| Chunk | Method | Values that reach the body |
| --- | --- | --- |
| `chara/npc/object/miningpoint` | `isMapMarkerVisibleForTalkable` | 1200053, 1200055, 1200057 return true |
| `chara/npc/populace/populacehamletpushevent` | `initTypeWork` | 1500435, 1500387, 1500436 set type 1 |
| `chara/npc/populace/populacehamletpushevent` | `initTypeWork` | 1200369, 1200370, 1200371, 1200372 set type 4 |

A shared jump target is not always a value set. When the path on which every
comparison fails reaches the same block, the comparisons have no effect.

| Chunk | Method | Comparisons with no effect |
| --- | --- | --- |
| `chara/npc/populace/populaceretainermanager` | `eventTalkStep11` | actor class against 1000166 and 1000865 |
| `chara/npc/object/raiddungeonexit` | `askYesNo` | selector against 1, 2 and 4 |
| `chara/npc/populace/occupancyguide/raidfst0dungeon03guide` | `askMainMenu` | ask result against 4 and -3 |

Check where the fall-through path goes before quoting a set.

When a finding depends on such a chain, read the bytecode with the vendored
`unluac` build and `--disassemble`. In Lua 5.1, `EQ 0 B C` skips the following
jump when the operands are equal.

This page does not claim that every empty branch in the corpus has this cause.
