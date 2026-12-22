# Command cost and recast inputs

The client derives an MP cost from the main skill level and a sheet value,
takes the TP cost from the sheet directly, and discounts both for a combo
command. This page records the formulas and the override methods. It is static
script evidence and does not establish what a server charges.

The gate order and text IDs are in
[Command refusal gates](command-refusal-gates.md). The TP refusal after combo
scaling is also noted in
[ActionMenu ShortCutAction route](action-menu-shortcut-action-route.md#local-refusals).

## Base MP cost

`GameCommandBaseClass.getCommandMPCost`
(`command/game/gamecommandbaseclass.lua:1947-1957`, `root/proto96`) passes
`gameCommandBasic` column 114 to `actor:calculateCommandCost`.

`CharaBaseClass.calculateCommandCost`
(`chara/charabaseclass_ffxivbattle.lua:41-84`, `root/proto3`) reads
`getStateMainSkillLevel()` as `L` and returns
`ceil(base(L) * (raw * 0.001))`. The raw value is therefore in thousandths of
the level base.

| Level `L` | `base(L)` |
| --- | --- |
| up to 10 | `100 + 10 * L` |
| 11 to 20 | `200 + 20 * (L - 10)` |
| 21 to 30 | `400 + 40 * (L - 20)` |
| 31 to 40 | `800 + 70 * (L - 30)` |
| 41 to 50 | `1500 + 130 * (L - 40)` |
| 51 to 60 | `2800 + 200 * (L - 50)` |
| 61 to 70 | `4800 + 320 * (L - 60)` |
| above 70 | `8000 + 500 * (L - 70)` |

## TP and HP cost

`getCommandTPCost` (lines 1996-2002) returns `gameCommandBasic` column 115
unchanged. `CharaBaseClass.getTPMax`
(`chara/charabaseclass_parameter.lua:1353-1364`, `root/proto41`) returns 3000,
or 0 when `hasGameParameter` is false. `getMP` and `getTP` also return 0 in
that case.

`getCommandHPCost` returns 0 in the base class. Three kinds of override return
`getCommandParam3()` instead for listed command IDs, and 0 for any other ID.

| Script under `command/game/` | IDs that cost HP |
| --- | --- |
| `ability/cmnability.lua` | 27582-27584, 27589-27591 |
| `magic/cmnattackmagic.lua` | 28622, 28623 |
| `magic/cmncuremagic.lua` | 28666-28669 |

The decompiled `if` chains in these methods read as if only the last ID in
each chain selects the branch. The bytecode jumps to the same branch for
every ID in the table. Use the bytecode reading.

`getCostHP` (lines 1915-1942) returns -1 for a zero cost and -2 when the cost
is greater than or equal to current HP. -2 is refusal 32551, so a command
cannot spend the last hit point.

## Gate comparison

`checkFireImpl` and `processCanFireWithoutTarget` compare costs as follows.

1. Read `next1, next2, rate = actor:getComboInformation()`.
2. Set `mp = getCommandMPCost(actor)` and `tp = getCommandTPCost(actor)`.
3. If this command ID equals `next1` or `next2`, multiply both by
   `1 - rate`.
4. Refuse with 32545 when `mp > getMP()`.
5. Refuse with 32546 when `tp > getTP()`.

Neither comparison rounds the discounted value, and neither applies the
force-control pairs below. HP cost gets no combo discount.

## Displayed cost

`DesktopWidget.getPlayerEquippedCustomCommandCost`
(`widget/desktopwidget_connector.lua:12655-12722`, `root/proto251`) returns HP,
MP and TP cost for a custom slot. MP and TP get the same combo factor and are
then rounded up with `_math.ceil`. A value that is not positive becomes nil
for MP and TP. A zero HP cost becomes nil. Force-control values are not read.

## Force-control pairs

`getForceCostMPForCaster` and `getForceCostTPForCaster`
(`chara/charabaseclass_parameter.lua:410-455`, `root/proto21` and
`root/proto22`) each return a `(multiplier, override)` pair.

| Cost | `parameterTemp.forceControl_float_forClientSelf` | `parameterTemp.forceControl_int16_forClientSelf` |
| --- | --- | --- |
| MP | `[1]` | `[1]` |
| TP | `[2]` | `[2]` |

Without game parameters each returns `(1, -1)`.

`getCostMP` and `getCostTP` (lines 1962-1991 and 2007-2036, `root/proto97` and
`root/proto99`) apply the pair to the sheet-derived cost:

1. An override other than -1 replaces the cost.
2. Otherwise a multiplier other than 1 multiplies it.
3. A resulting 0 returns -1.
4. A cost above current MP or TP returns -2.
5. `getCostMP` otherwise returns the floor of the cost. `getCostTP` otherwise
   returns current TP, not the cost. The bytecode confirms this.

The only Lua callers are `processCanCommandForMpCost` and
`processCanCommandForTpCost`, which test for -2. Neither of those has a caller
in the decoded corpus. In these scripts a free-cast or cost override therefore
changes no gate and no displayed cost.

## Cast time

`getCastTime` reads `gameCommandBasic` column 76 and applies a force pair only
when the actor and two further arguments are all non-nil. The selection order
and the absent provider method are recorded in
`xivl-decomp:docs/actor/cast-timing-clock.md`, Force-cast override order. The
Desktop call passes none of those arguments
(`getCastTimeForCustomCommand`, lines 12727-12765).

## Recast

`getRecastTime` (lines 667-673) returns `gameCommandBasic` column 79. The gate
compares a synced deadline rather than this value, as described in
[Command refusal gates](command-refusal-gates.md#individual-gates). The
ActionMenu timer inputs are in
[ActionMenu recast inputs](action-menu-recast-inputs.md).

Two further methods declare per-command recast rules.

`isRecastSeparationHands` (lines 2170-2176) returns `gameCommand` column 82,
which is true on 26 of 1611 rows.

`isResetRecastTimeAtChangeMainSkill` (lines 2246-2250) returns false in the
base class. Two overrides return true for these IDs and false for others.

| Script under `command/game/ability/` | IDs returning true |
| --- | --- |
| `cmnability.lua` | 28485, 28828 |
| `cmncrafterability.lua` | 29862-29872 |

Neither method has a caller in the decoded corpus, and an ASCII and UTF-16
string search of retail `ffxivgame.exe` found neither name (static, partial
function index, `zword find_string`).

## Not established

- The effect of either recast declaration, and which side applies it.
- Whether the server applies the force-control pairs, the combo factor or any
  rounding when it charges a cost.
- What float lanes 3 and 4 of the force-control array hold.
- The unit and timing of the recast deadline beyond its comparison with
  `_getServerTime`.

## Source identity

Inputs are from FINAL FANTASY XIV build `2012.09.19.0001`. Sources match
[scripts.json](../manifests/scripts.json) after the CRLF-pair-to-LF rule, and
payloads match
[retail_lua_coverage.json](../manifests/retail_lua_coverage.json).
`root/protoN` is zero-based. The exe is SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.

| Script under `lua/scripts/` | Bytes | SHA-256 |
| --- | --- | --- |
| `command/game/gamecommandbaseclass.lua` | 55102 | `75f366ca597f77a8e4b506fa8d7b214171cfdbb8d913fa12aa685d72a0b3256b` |
| `chara/charabaseclass_ffxivbattle.lua` | 11020 | `d1db23d11f911ea3205ca72868cc9fca22cefe0d3f88a6706cbb035d92130bda` |
| `chara/charabaseclass_parameter.lua` | 36465 | `748c02dbf42329dd0b942642b5fe68b35f422db61c482954e3b00d0338f12893` |
| `widget/desktopwidget_connector.lua` | 660617 | `9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01` |
| `command/game/ability/cmnability.lua` | 1045 | `f91a2994361aca4cbbc5e3923b3a50cace75a41efe4e7784d7759231bb8c08aa` |
| `command/game/ability/cmncrafterability.lua` | 1031 | `96033e48e4837b7cdd3f347fd7e6d3efc8247d7e805dfadd03b34de4e2139062` |
| `command/game/magic/cmnattackmagic.lua` | 1216 | `50c661bd35dcd77316108eeef8d63f85cb27800ed27774649e9b5923e3adc30d` |
| `command/game/magic/cmncuremagic.lua` | 1253 | `f4bb71c9807b11521e9435e80b78f7951603e56328f4cdb1811cd61243ed1f47` |

Sheet columns follow the indexing in
`xivl-client-data:docs/command-battle-params.md`.
