# Skill level, rank cap, category and skill-point table

This page records what the 1.23b client scripts do with a numeric skill ID, its
level and cap, and the skill points needed per level.

## Identity

| Script | Canonical Lua SHA-256 |
|---|---|
| `chara/charabaseclass_battle` | `ca7d9bd52320e8aa62ecd853a0ce8d9e2e0ddc76fc504729b501b14b9bfcd959` |
| `chara/charabaseclass_cliprog` | `ea04844921f8820562afd172845cab7baf2df235725d20ad179bb713754c87fd` |
| `chara/charabaseclass_parameter` | `748c02dbf42329dd0b942642b5fe68b35f422db61c482954e3b00d0338f12893` |
| `chara/player/player_work` | `be4e0575c015d537c0fbbe0d103e3d02e95a36a0b4f9c085825669e740e81b04` |
| `chara/charabaseclass_ffxivbattle` | `d1db23d11f911ea3205ca72868cc9fca22cefe0d3f88a6706cbb035d92130bda` |

Prototype numbers are zero-based in the original Lua 5.1 chunks. Those without
a named chunk are in `chara/charabaseclass_battle`, whose decoded payload
SHA-256 is
`6d3f4bc0eb35827d3ced5e6a4c10cbd44ec0db9c729eed7075efe36e83982e9c`. Resource
identities are in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).

## Skill-point table

`getSkillPointMax(level)` (`root/proto55`, source lines 1895-2026) is a literal
table in the script. The level is the column's base (0, 10, 20, 30 or 40) plus
the row offset.

| Level offset | 0x | 1x | 2x | 3x | 4x |
|---:|---:|---:|---:|---:|---:|
| +1 | 570 | 5900 | 20000 | 45000 | 74000 |
| +2 | 700 | 6800 | 22000 | 47000 | 78000 |
| +3 | 880 | 7700 | 23000 | 50000 | 81000 |
| +4 | 1100 | 8700 | 25000 | 53000 | 85000 |
| +5 | 1500 | 9700 | 27000 | 56000 | 89000 |
| +6 | 1800 | 11000 | 29000 | 59000 | 92000 |
| +7 | 2300 | 12000 | 31000 | 62000 | 96000 |
| +8 | 3200 | 13000 | 33000 | 65000 | 100000 |
| +9 | 4300 | 15000 | 35000 | 68000 | 100000 |
| +10 | 5000 | 16000 | 38000 | 71000 | 110000 |

Level 1 is 570, level 50 is 110000. Every argument above 50 returns 99999999.
Level 0 indexes outside the first table and yields `nil`.

The argument is the current level for the bar being filled.
`PlayerProfileWidget.updateExp` reads it for the current level and for the next
one, see the
[rested experience contract](rested-experience-client-contract.md). The level is
the main-skill level, so at level 50 the next-level value passed to the gauge
is 99999999.
`Player.calcSkillPoint` returns `ceil(getSkillPointMax(level) * (percent / 100))`,
see [quest offer reward display](quest-offer-reward-display.md).

## Category

`getSkillCategory(skill)` (`root/proto3`) maps an ID to the first ID of its
band.

| Skill ID | Result |
|---|---:|
| 0 | 0 |
| 1-20 | 1 |
| 21-28 | 21 |
| 29-38 | 29 |
| 39 and above | 39 |

`getMainSkillCategory` applies it to `getStateMainSkill()`. `isCrafter` is true
for category 29 and `isGatherer` for category 39. The weapon predicates in
`chara/charabaseclass_parameter` test an item's category against 1 for an
attack weapon, 21 for a magic weapon, 29 for a craft weapon and 39 for a
harvest weapon.

The bands are numeric. The method does not check that an ID names a real skill.

## Level, enabled state and cap

`charaWork.battleSave.skillLevel` and `skillLevelCap` are each declared by
`initBattleSync` as 52-element `integer16` arrays, and both are listed in its
`exp` update group.

| Method | Chunk and prototype | Result |
|---|---|---|
| `getSkillLevel(skill)` | `charabaseclass_cliprog` `root/proto6` | 0 for skill 0, a stored 0, or a job ID. Otherwise the stored level |
| `isSkillEnabled(skill)` | `charabaseclass_battle` `root/proto8` | `getSkillLevel(skill) ~= 0` |
| `getSkillLevelCap(skill)` | `charabaseclass_battle` `root/proto2` | 0 for skill 0, otherwise the stored cap |
| `isSkillCapped(skill)` | `charabaseclass_battle` `root/proto7` | true only when the cap equals 255 |

Job IDs are 15-19 and 26-27 (`isJob`, `charabaseclass_ffxivbattle`
`root/proto6`). `isSkillEnabled` is therefore false for
a job ID.

No recovered script calls `isSkillCapped`. The name of the predicate is the
only evidence for what 255 means. The predicate does not compare the level with
the cap. The other special value is 0, which the consumers below treat as not
loaded or not available.

## Cap consumers

The consumer scripts are `widget/pcmatchingeditwidget`,
`widget/desktopwidget_itemdetail` and `commanddebugger/commanddebuggergm`.

| Consumer | Use |
|---|---|
| `PcMatchingEditWidget` initialization | A main-skill cap of 0 calls `demandPlayerExpInfomation`, which requests the `exp` parameter group |
| `PcMatchingEditWidget` rank range | The cap of the chosen or derived skill becomes the slider maximum, see [party recruitment edit flow](party-recruitment-edit-flow.md) |
| `DesktopWidget.getItemRankColorID` | Sums caps for IDs 2-41. A zero sum is one condition of its zero result |
| `DesktopWidget.cantEquipPlayer` | When the player's level for the item's skill is 0, a cap of 0 clears the level-shortfall flag |
| `DesktopWidget.setItemBonusOther` | Sums caps for IDs 2-41. A nonzero sum turns a player level of 0 for the item's skill into 1 |
| `CommandDebuggerGM` skill listing | Reads the main-skill cap in a debug listing |

None of these consumers compares a cap with 255. Inference: a cap of 255 sent to these
paths would act as an ordinary maximum of 255.

## Not established

- The server rule that sets a cap, and whether retail ever sent 255.
- A native reader of the cap array or of the 255 value.
- Experience carried over a level boundary, or any award formula.
- How the experience gauge draws the 99999999 next-level value.
