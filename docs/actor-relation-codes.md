# Actor relation codes

`CharaBaseClass.judgeRelation(self, other, party)` returns a relation code
from 1 to 4. The order below comes from the Lua 5.1 instructions. It settles
a PvP case that the decompiled source renders with no return value.

## Decision order

The first matching row wins.

| Order | Condition | Code |
| ---: | --- | ---: |
| 1 | `self:isPropertyEnabled(3)` or `other:isPropertyEnabled(3)` is falsey | 4 |
| 2 | `self == other` | 3 |
| 3 | `party:_isMember(other)` is `true` | 2 |
| 4 | self battalion is nonzero and equals other battalion | 2 |
| 5 | both players, and both `isInPvP()` | 1 |
| 6 | both players, otherwise | 2 |
| 7 | self not a player, other a player | 1 |
| 8 | neither a player, battalions equal | 2 |
| 9 | neither a player, battalions differ | 1 |
| 10 | self a player, other not, other battalion 1 | 2 |
| 11 | self a player, other not, otherwise | 1 |

A nil `party` is replaced by `self:getParty()`. There is no nil test on the
replacement.

Row 6 includes a self that is in PvP and another player who is not. PCs 50-63
send both a false self test and a false other test to the same return of 2.

Some returns of 1 and 2 carry a second value of `false`: rows 5, 7, 8, 9 and
11. Its meaning is not established.

The consistent reading of the codes is 1 hostile, 2 friendly, 3 self and 4 no
relation. The scripts do not name them.

## Inputs

`CharaBaseClass.getBattalion` returns 0 and `isInPvP` returns false. Every
`getBattalion` override in the decoded scripts returns 1. The overrides are
under `chara/npc/monster/` (`fighter/`, `hamletguard/`, `bomb/`, `chocobo/`,
`test/`) and in `chara/npc/debug/partytester`. No script overrides `isInPvP`,
so row 5 cannot be reached from the decoded script values alone.

Two consequences follow from the table:

- A player and a party member are friendly before battalion or PvP is read.
- Two non-players with battalion 0 are friendly to each other, while a player
  and such an actor are hostile in both directions.
- The result is not symmetric for a battalion 1 non-player outside the
  player's party. The player sees it as friendly by row 10. It sees the
  player as hostile by row 7, unless row 3 applies to its own party.

## Callers

| Caller | Use of the result |
| --- | --- |
| `CharaBaseClass.canSetPartyTarget`, `chara/charabaseclass_parameter` lines 209-324 | Continues only for code 1. It then tests content group 30001 on both actors |
| `ItemBaseClass.processCanUseForTarget`, `item/itembaseclass_common` | Passes the result on as the last argument of `canApproach` |

No command script calls the method, and the
executable holds no `judgeRelation` string.

The sub-target cursor uses its own tests based on `isPlayer` and battalion,
not these codes. See
[Command target-control modes](command-target-control-modes.md). Name color
and friend or enemy target mode are separate again, recorded in
`xivl-decomp:docs/actor/actor-friend-enemy-classification.md`.

## Sources

Extraction `2012.09.19.0001`. Identities are pinned by
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json) and
[`scripts.json`](../manifests/scripts.json).

| Script | Chunk SHA-256 | Script SHA-256 | Locator |
| --- | --- | --- | --- |
| `chara/charabaseclass_battle` | `6d3f4bc0eb35827d3ced5e6a4c10cbd44ec0db9c729eed7075efe36e83982e9c` | `ca7d9bd52320e8aa62ecd853a0ce8d9e2e0ddc76fc504729b501b14b9bfcd959` | `judgeRelation`, `main/f42` PCs 0-90, lines 995-1089 |
| `chara/charabaseclass_parameter` | `cbf1856bed20810193e8b7d3868bb469e6bf6955de781fe8ce285bdd050e4ee8` | `748c02dbf42329dd0b942642b5fe68b35f422db61c482954e3b00d0338f12893` | `canSetPartyTarget`, `getBattalion`, `isInPvP` |
| `item/itembaseclass_common` | `55f24303105864b50b37bab4e796f81ad65b889a08ff665e6130be96e62ba4d6` | `7620492917230c3e060ed84d3197bf164c234a3ab73e48a0939bc65107f6b7fa` | `processCanUseForTarget` |

`main/fN` names the Nth child prototype of the chunk root. PCs are zero-based.

## What is not established

- A definition of `canApproach`. No decoded script defines it and the
  executable holds no such string, so what an item does with the code is
  unknown.
- Which actors a server marks as in PvP, or gives a battalion other than the
  script constant.
- Any server damage or targeting rule derived from these codes.
