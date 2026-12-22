# Command target-control modes

`GameCommandBaseClass` turns five per-command predicates into one of the
target-control modes 0 to 11. The desktop widget then uses the mode to decide
which actors the sub-target cursor accepts. These are client selection rules.
They do not show what a server accepts when a command runs.

The relation consumers are introduced in
[Command relation result consumers](command-relation-consumer-contracts.md).
This page assigns the three relation positions and lists every mode.

## The three relation positions

`canAimForRelation` returns three Booleans. The mode predicates below fix
their meaning.

| Position | Meaning | `gameCommand` column on `BattleCommandBaseClass` |
| ---: | --- | ---: |
| 1 | the user | 137 |
| 2 | another actor on the player side | 138 |
| 3 | an actor outside the player side | 139 |

The assignment is an inference from the mode each tuple selects and the
actors that mode admits. The scripts do not name the positions.

"Player side" means `isPlayer() == true` or `getBattalion() == 1`. Party
membership is not part of this test. Some modes below test `isPlayer()` alone.

## Class values

`GameCommandBaseClass` returns `(true,false,false)` from both
`canAimForRelation` and `canFireForRelation`. `BattleCommandBaseClass` returns
sheet columns 137 to 139 from `canAimForRelation`, and its
`canFireForRelation` returns no value.

| Class under `command/game/` | `canAimForRelation` | `canFireForRelation` |
| --- | --- | --- |
| `attackcommand`, `negotiationcommand`, `combinationstartcommand`, `basic/monsterattackcommand` | `false,false,true` | same |
| `potioncommand`, `partytargetcommand`, `checkcommand` | `true,true,true` | same |
| `ability/gathererstealthability` | `true,false,false` | same |
| `craftcommand`, ids 22012 and 22016 | `true,true,false` | not overridden |
| `craftcommand`, other ids | `true,false,false` | not overridden |
| `weaponskill/monsterdummy`, `weaponskill/monstertest` | `false,false,true` | from `getCommandInformation(2)` |

The dead and live target predicates default to false and true.

| Class | `canFireForDeadTarget` | `canFireForLiveTarget` |
| --- | --- | --- |
| `GameCommandBaseClass` | false | true |
| `partytargetcommand` | true | true (inherited) |
| `magic/raisemagic` | true | false |
| `magic/cmndrainmagic`, ids 28660, 28661, 28663, 28664 | true | true |
| `magic/cmndrainmagic`, other ids | false | true |

## Mode selection

`getTargetControlMode` first calls `aimWithSubTarget`. That method is false
unless `isMagicCommand` or `isAbilityCommand` is true, and false when
`canAimForRelation` is exactly `(true,false,false)`. A false result gives
mode 0.

Otherwise the tuple selects the mode. The dead and live flags matter only for
the tuples `(true,true,false)` and `(false,false,true)`.

| Positions 1,2,3 | Dead | Live | Mode |
| --- | --- | --- | ---: |
| `T,T,T` | any | any | 1 |
| `T,F,T` | any | any | 4 |
| `T,T,F` | false | any | 3 |
| `T,T,F` | true | false | 8 |
| `T,T,F` | true | true | 10 |
| `T,F,F` | any | any | 2 (unreachable, see the gate above) |
| `F,T,T` | any | any | 6 |
| `F,F,T` | false | any | 7 |
| `F,F,T` | true | false | 9 |
| `F,F,T` | true | true | 11 |
| `F,T,F` | any | any | 5 |
| `F,F,F` | any | any | no value returned |

## What each mode admits

`DesktopWidget.checkSubTargetable(actor, mode)` rejects a nil actor and one
whose `isPropertyEnabled(2)` is false, then applies the mode.

"Living" is `isLiving()`: the actor passes `_isAlive`, and it either has no
game parameters or has HP above zero. "Dead" is `isDead()`: actor main state
1 or 3. The two tests read different inputs.

| Mode | Admitted actor |
| ---: | --- |
| 1 | living |
| 2 | the user, living |
| 3 | player side, living |
| 4 | the user or any `isPlayer() == false` actor, living |
| 5 | player side other than the user, living |
| 6 | other than the user, living |
| 7 | `isPlayer() == false`, living |
| 8 | player side other than the user, dead |
| 9 | `isPlayer() == false`, not dead |
| 10 | other than the user, any life state |
| 11 | `isPlayer() == false`, any life state |

Modes 7, 9 and 11 therefore admit a battalion 1 non-player. Mode 4 does too.
The mode 9 predicate admits actors that are not dead although the only tuple
that selects mode 9 allows dead targets alone.

Mode 5 is selected without reading the dead and live flags, and its filter
requires a living actor.

## Extra cursor types from text macros

`getTextCommandTargetType` and `getTextCommandTarget` map macro tokens to further cursor
types that `checkSubTargetable` also handles.

| Token | Type | Admitted actor |
| --- | ---: | --- |
| `<st>` | 101, or the slot command's mode for text command 216 | any |
| `<stpc>` | 102 | `isPlayer()` |
| `<stnpc>` | 103 | not `isPlayer()` |
| `<stparty>` | 104 | `isJoinedCharacterAtMyParty` above 0 |
| none recovered | 105 | `isDead()` |
| `<stenemy>` | 106 | `checkEnemyModeTarget` |
| `<stenmity>` | 107 | `checkEnemyModeTarget` and `getHateType()` other than 1 |

`checkEnemyModeTarget` is false for players, for actors with property 3 false
and for battalion 1. It is true otherwise. Types 101 to 107 keep the
property 2 test above.

## Where the mode is used

The action menu and the text command route read `getTargetControlMode`. In
the action menu a nonzero mode opens a sub-target selection only when desktop
config flag 43 is exactly `true`. `executeSubTarget` then stores the mode as
the cursor type. The cursor starts on the main target when it passes the mode,
and on the user otherwise. That fallback to the user is not itself tested
against the mode. A nil main target also selects the user.

With any other flag value the action menu hands the main target straight to
its decision handler, so the mode filter is not applied there. Mode 0 uses the
main target without the filter. The slot route is recorded in
[Action menu shortcut action route](action-menu-shortcut-action-route.md).

## Force-target replacement

`judgeAtForceTarget(user, _, target)` replaces the target with the user when
the target differs from the user and positions 2 and 3 of `canAimForRelation`
are both falsey. `checkFireImpl` calls it for non-harvest commands, and
`processCanFireWithoutTarget` calls it too. A command with `T,F,F` or `F,F,F`
therefore resolves to the user whatever is targeted.

## Predicates without a recovered consumer

In the decoded scripts:

- `canFireForRelation` is read only by `isHostilityCommand`, which returns its
  third value. No script calls `isHostilityCommand`.
- `canFireForDeadTarget` and `canFireForLiveTarget` are read only by
  `getTargetControlMode`.
- No command fire check calls `judgeRelation`. See
  [Actor relation codes](actor-relation-codes.md).

The executable holds no `ForRelation`, `TargetControlMode` or `judgeRelation`
string.

## Sources

Extraction `2012.09.19.0001`. Chunk hashes are pinned by
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json) and script
hashes by [`scripts.json`](../manifests/scripts.json). Branches were read from
the Lua 5.1 instructions. `main/fN` names the Nth child prototype of the chunk
root and line spans refer to the canonical script.

| Script | Locator |
| --- | --- |
| `command/game/gamecommandbaseclass` | `canFireForDeadTarget` to `getTargetControlMode`, `main/f62-f67`, lines 1110-1253. `judgeAtForceTarget`, `main/f118`, lines 2675-2686. `checkFireImpl`, lines 2330-2456 |
| `command/game/battlecommandbaseclass` | `canAimForRelation` `main/f2`, `canFireForRelation` `main/f4` |
| `widget/desktopwidget_connector` | `executeSubTarget` lines 1264-1416, `checkEnemyModeTarget` `main/f40`, `checkSubTargetable` `main/f44` lines 2089-2371, `getTextCommandTargetType` lines 22695-22824, `getTextCommandTarget` lines 22539-22692, `checkPlayerModeTarget` |
| `chara/charabaseclass_battle` | `isLiving`, `main/f0` |
| `chara/charabaseclass_cliprog` | `isDead`, `main/f17` |

| Script | Chunk bytes | Chunk SHA-256 | Script SHA-256 |
| --- | ---: | --- | --- |
| `command/game/gamecommandbaseclass` | 24318 | `1b3ba520dc0efb2f1941d2b8206d33f7a2e1a8ee52a6012092563395f853a6f7` | `75f366ca597f77a8e4b506fa8d7b214171cfdbb8d913fa12aa685d72a0b3256b` |
| `command/game/battlecommandbaseclass` | 1494 | `95d29680ba473e0090a3a90573d38e7ce13a9ca63759c7f846bc8a9e5fa83eb0` | `0eb0b8c77b05128461d94ca1a9bee9b65bccf397ab8efd60903c448915d1e757` |
| `widget/desktopwidget_connector` | 213474 | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` | `9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01` |
| `chara/charabaseclass_battle` | 14525 | `6d3f4bc0eb35827d3ced5e6a4c10cbd44ec0db9c729eed7075efe36e83982e9c` | `ca7d9bd52320e8aa62ecd853a0ce8d9e2e0ddc76fc504729b501b14b9bfcd959` |
| `chara/charabaseclass_cliprog` | 4495 | `ce7f2b32b9c218a45cf16828983f2e1b59d81562e17ce60c0b849d2021b89f58` | `ea04844921f8820562afd172845cab7baf2df235725d20ad179bb713754c87fd` |

The per-command column values and the resulting mode counts are in
`xivl-client-data:docs/command-target-and-range-columns.md`.

## What is not established

- Any server validation of a target at cast start or at resolution.
- A native fire-time relation or life-state check.
- The effect of `getTargetControlMode` returning no value.
- A token that selects cursor type 105.
- The meaning of `isPropertyEnabled(2)` beyond its use as a gate.
