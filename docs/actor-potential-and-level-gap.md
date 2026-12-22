# Actor potential, level-gap factor and party aggregate

The 1.23b client scripts define three related calculations:
`CharaBaseClass.calcPotencial`, `CharaBaseClass.calcOverLevelAdjust` and
`PartyGroupBaseClass.getAllMembersPotencial`. No recovered Lua calls any of the
three. The spelling `potencial` is the client identifier.

## Identity and method

Prototype numbers are zero-based in the original Lua 5.1 chunks. Source lines
refer to the canonical Lua. The branch senses and return values below were read
from the instructions, not only from the decompiled text.

| Script | Canonical Lua SHA-256 | Decoded payload SHA-256 |
|---|---|---|
| `chara/charabaseclass_battle` | `ca7d9bd52320e8aa62ecd853a0ce8d9e2e0ddc76fc504729b501b14b9bfcd959` | `6d3f4bc0eb35827d3ced5e6a4c10cbd44ec0db9c729eed7075efe36e83982e9c` |
| `group/partygroup/partygroupbaseclass_battle` | `2cd6546717b07940882a7e334a73f53f9c7067ba28b7a57b65320501c9ad2665` | `e80d7fe8b33ce61b1a155aeb1377530e4cf852582a03321e95e45b6f006cbbf6` |

The original resources are pinned in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).

| Method | Prototype | Source lines |
|---|---|---|
| `isNotoriousMonster` | `root/proto45` | 1110-1137 |
| `getPotencial` | `root/proto46` | 1141-1148 |
| `calcPotencial` | `root/proto47` | 1152-1315 |
| `calcOverLevelAdjust` | `root/proto48` | 1319-1350 |
| `getAllMembersPotencial` (party chunk) | `root/proto4` | 67-141 |

## calcPotencial

The method takes only the receiver. It first selects a multiplier `m`. The
monster-base field branch is also summarized in
[monster map-marker selection](monster-map-marker-selection.md).

| Receiver | Condition | Result |
|---|---|---|
| Player (`isPlayer` truthy) | | `m = 1` |
| Other | monster-base field 132 is the number 1, 2, 3 or 4 | returns -1, -2, -3 or -4 |
| Other | field 132 is any other truthy non-number | returns -1 |
| Other | field 132 is another number, `nil` or `false` | `m` = monster-base field 87 |

It then reads `L = getStateMainSkillLevel()` and interpolates a base value from
this table.

| Level | Base | Level | Base | Level | Base |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 33 | 8 | 68 | 15 |
| 5 | 2 | 38 | 9 | 73 | 16 |
| 9 | 3 | 43 | 10 | 78 | 17 |
| 13 | 4 | 48 | 11 | 83 | 18 |
| 18 | 5 | 53 | 12 | 88 | 19 |
| 23 | 6 | 58 | 13 | 93 | 20 |
| 28 | 7 | 63 | 14 | 98 | 21 |

Between two rows the base is linear in `L`, and the method returns `base * m`
without rounding. Level 98 and above uses 21. A level below 1 returns `1 * m`.

Computed from the table: level 10 gives 3.25, level 50 gives 11.4.

## Stored value

`getPotencial` returns `charaWork.battleSave.potencial`, which
`initBattleSync` declares as a float. It does not call `calcPotencial`, and no
recovered script assigns the field from that method's result.

`isNotoriousMonster` turns the stored values -1 to -4 into `(true, 11)` to
`(true, 14)` and any other value into `(false, 0)`. See
[monster map-marker selection](monster-map-marker-selection.md) for one
consumer and the
[target selection receivers](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/script/target-selection-receivers.md)
for sync and guard conditions.

Inference: the server supplies the stored value, and `calcPotencial` records a
formula shared with whatever produced it. The client evidence does not show
that a retail server used this formula.

## calcOverLevelAdjust

Arguments are a level `a` and an optional level `b`. When `b` is `nil` it is
the receiver's `getStateMainSkillLevel()`. With `d = a - b`:

| Condition | Result |
|---|---|
| `abs(d) <= 10` | 1 |
| `d < -10` | `sqrt(1 + (abs(d) - 10) * 0.4)` |
| `d > 10` | `1 / sqrt(1 + (abs(d) - 10) * 0.4)` |

The factor is continuous at a gap of 10. A gap of 15 gives `sqrt(3)` or its
reciprocal. The factor is above 1 only when `a` is more than 10 below `b`, and
below 1 only when `a` is more than 10 above `b`.

The method does not read `potencial`. The
[command battle parameter table](https://github.com/XIVLegacy/xivl-client-data/blob/main/docs/command-battle-params.md)
mentions the same square-root expression as a `calcPotencial` level adjustment.
In the Lua, the expression is in `calcOverLevelAdjust`, not `calcPotencial`.

## getAllMembersPotencial

The method returns two values, an aggregate and a mean level.

Let `n` be `_countMember()`. It visits `getPartyMember(1)` through
`getPartyMember(n)`, skips `nil` members, and splits the rest by the first
result of `isNotoriousMonster`.

| Members found | Sum of `getPotencial` | Level value |
|---|---|---|
| At least one non-notorious | non-notorious members only | their mean main-skill level |
| Only notorious | notorious members | their mean main-skill level |
| None | returns `0, 0` at once | |

The sum is then multiplied by a factor chosen by `n`.

| `n` | 1 | 2 | 3 | 4 | 5 | any other |
|---|---:|---:|---:|---:|---:|---:|
| Factor | 1 | 1.5 | 1.4 | 1.3 | 1.2 | 1.1 |

`n` is the full member count. Skipped `nil` members and excluded notorious
members still count toward it. The mean level is not multiplied or rounded.

The method reads stored values through `getPotencial`. It does not recompute
them with `calcPotencial`.

## Callers

A search of the 2,671 canonical scripts finds only the definitions of
`calcPotencial`, `calcOverLevelAdjust` and `getAllMembersPotencial`.
`getPotencial` is called by `isNotoriousMonster` and by the party aggregate.

A string search of `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`) with zword
found no case-insensitive match for `otencial` or `OverLevel`. That index was
reported as partial and covers ASCII, UTF-8 and UTF-16LE runs.

## Not established

- A live caller of any of the three calculations, including a dynamically
  built method name.
- The values or ranges of monster-base fields 87 and 132, and the result when
  field 87 is absent.
- How the server computes `charaWork.battleSave.potencial`.
- Which combatant each `calcOverLevelAdjust` level argument represents, and
  what quantity the factor scales.
- Any use in experience, hate, damage or content difficulty.
