# Status sheet values: power, life and parameters

`StatusBaseClass` computes five status values with one shared shape: a sheet
base, a compatibility multiplier and a level adjustment. The
[Sanction and status base contract](sanction-status-base-contract.md) holds
the instruction-level frame for the life getter, including its compatibility
and level-adjustment helpers. All five getters share those two helpers. This
page gives the column map for all five and restates the formulas with named
inputs. The five grow selector columns are also listed in
`xivl-decomp:docs/actor/grow-data-boundary.md`.

## Source identity

The source is `xivl-client-scripts:lua/scripts/status/statusbaseclass.lua`,
SHA-256
`132f18c5f22f9958ab5a8c665ba99f8ed1e9ae4e55674cdf46e42bac565abbfa`
([`scripts.json`](../manifests/scripts.json)). Its original chunk is
identified in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).

## Getters and columns

Each getter has the signature `(self, actor, command, hand, target, unused)`.

| Getter | Lines | Base | Compatibility | Grow selector |
| --- | --- | ---: | ---: | ---: |
| `getStatusPowerAtSheet` | 693-755 | 27 | 28 | 26 |
| `getStatusParam1AtSheet` | 498-560 | 31 | 32 | 30 |
| `getStatusParam2AtSheet` | 563-625 | 35 | 36 | 34 |
| `getStatusParam3AtSheet` | 628-690 | 39 | 40 | 38 |
| `getStatusLifeAtSheet` | 758-820 | 47 | 49 | 48 |

Of these positions, the client sheet definition declares only 31 and 47. See
`xivl-client-data:docs/status-sheet-columns.md`.

`getProcessPriority` returns column 45, also undeclared. `getStatusIcon`
returns column 25.

## Result

If `actor`, `hand` or `target` is nil, or `target:_isAlive()` is false or nil,
the getter returns the base times 1. Otherwise it returns the level-adjusted
base times the compatibility multiplier.

`command` is not part of that guard. A nil `command` gives a multiplier of 1,
but the level adjustment calls methods on `command` whenever the grow selector
is not negative, so that combination raises an error.

The canonical decompile leaves the multiplier unset on the false-alive path.
The original bytecode sets it to 1. The Sanction contract records this for the
life getter, and the bytecode of the other four behaves the same way.

## Compatibility multiplier

Let `k` be the compatibility coefficient column. The multiplier is 1 when
`command` is nil or `k` equals 0. Otherwise it is `c - (1 - c) * k`.

`c` comes from `command:getCommandCompatibility(skill, actor)`. `skill` is
`actor:getStateMainSkillForSub()` when `hand` is 2, and
`actor:getStateMainSkill()` otherwise. `getStatusCompatibility` returns 1 when
it receives a nil command.

There is no clamp.

## Level adjustment

The grow selector column gives `g`. A negative value becomes nil, and a nil `g`
returns the base unchanged. Otherwise `g` is replaced by
`actor:judgeGrowColumn(target, g)`.

The other inputs are:

| Symbol | Source |
| --- | --- |
| `C` | `command:getCommandLevel()` |
| `L` | `actor:getStateMainSkillLevel()` |
| `getGrowData(level, g)` | A method call on `actor` |
| `D`, `U` | The two results of `command:getCommandLevelAdjustLevelMax()` |

The effective level `E` starts at `L`. It is then limited to a distance from
the command level:

| Case | Limit other than -1 | Limit of -1 |
| --- | --- | --- |
| `L < C` | `E = C - min(D, C - L)` | `E = L` |
| `L > C` | `E = C + min(U, L - C)` | `E = L` |

So -1 removes the distance limit. It does not turn the adjustment off in this
body.

With `R = getGrowData(E, g) * (base / getGrowData(C, g))`, the result is:

| Case | Result |
| --- | --- |
| `E < C` | `base - (base - R) * low` |
| `E > C` | `base + (R - base) * high` |
| `E = C` | `base` |

The level adjustment does not use `hand`, so a `hand` of 2 changes only the
compatibility skill.

## Low and high factors

Each of the five values has its own pair of methods,
`getStatus<Value>AdjustForLowLevelUse` and
`getStatus<Value>AdjustForHighLevelUse`, where `<Value>` is `Power`, `Param1`,
`Param2`, `Param3` or `Life`.

The base class returns `low = 1` and `high = 0.7` for all five values.

The one class that overrides them is `Dev1aStatus`
(`lua/scripts/status/dev/dev1astatus.lua`, SHA-256
`3fdac488bca0765eb4bc2b96b55f090f27faa8453b271e4be24611c62b6ce9fa`). All ten of
its methods return 0, which makes the level adjustment return the base. The
static-actor map binds it to status 232001.

## Consequence for retail data

No other script in the decoded corpus calls the five getters or
`getProcessPriority`. The exe string index shows no match for `AtSheet` or
`ProcessPriority`. That index is partial, so the absence is bounded.

With the retail sheet definition, the live-target path requests at least one
undeclared position in every getter. The retail client therefore does not
carry enough data to evaluate power, parameter 2, parameter 3 or any level
adjustment through these bodies. Only the parameter 1 and life bases are
stored. Those two bases are the whole result only on the fallback path, where
an input is nil or the target is not alive.

## Checks

The formulas were evaluated on the original decoded bytecode with stub
providers, covering all five getters below, at and above the command level,
with a live and a dead target.

## Not established

- The run-time behavior of `_getData` for an undeclared column.
- The data and indexing behind `getGrowData`. See
  `xivl-decomp:docs/actor/grow-data-boundary.md`.
- The time unit of life, and the game meaning of parameters 1 to 3 and power
  for any status.
- Whether any retail runtime path calls these getters, and how the server
  computed durations or potencies.
