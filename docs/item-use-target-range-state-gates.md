# Item-use target, range and state gates

`ItemBaseClass` defines predicates for the user's state, the target, the range
and the body part. Only part of that set is reachable from `canUse`. With the
base methods and the item script overrides, `canUse` refuses an item only for a
zero use value or for a user in state 1 or 3. It reaches no target test and no
range test.

[Selected item-use command flow](item-use-command-flow.md) owns the route into
`canUse`, the step order, the operands and the actor-state pass table.

## Overrides that decide which steps refuse

No item script overrides any of three base values.

| Method | Base value | Consequence |
| --- | --- | --- |
| `getItemCanUseStatCategory` | 0 | Every state outside 1 and 3 passes |
| `canUseOnDead` | `false` | States 1 and 3 refuse with 32509 |
| `canUseWithPartsCheck` | `false` | The body-part step always passes |

`canUseDetail` returns `(true, 0)` in the base class and in each script that
overrides it.

`sendMessageUseErr` has an empty body and no override. `ItemCommand.canFire`
keeps only the first result of `canUse`. The text ID is therefore neither
shown nor passed on by these two methods.

The use value is `itemData` column 43. It is 1 on 343 of the 8403 rows and 0
on the rest. The rows with 1 are 243 in catalog range 3010000-3019999 and 100
in range 3020000-3029999. See
[Item catalog ID predicates](item-catalog-id-class-predicates.md).

## Predicates with no caller

No decoded script calls `processCanUseForTarget` or `processCanUseForRange`.
Each name occurs only at its own definition. The executable holds no
`processCanUse` string. The rules below are what the client script states. They
are not a test that this client runs.

### Range

`processCanUseForRange(user, target)` reads `_getPos()` on both actors. The
second value is treated as height, which the text rows support. The tests run
in order.

| Condition | Result |
| --- | --- |
| user height greater than target height plus 5 | `(false, 32541)` |
| user height less than target height minus 5 | `(false, 32540)` |
| distance on the first and third values is at most 10 | `(true, 0)` |
| otherwise | `(false, 32539)` |

A difference of exactly 5 and a distance of exactly 10 pass. The distance does
not include height.

### Target

`processCanUseForTarget(user, target)` runs these steps.

1. `target:isPropertyEnabled(3)` is exactly `false`: `(false, 32708)`.
2. `target:isBlockAll()` is truthy: `(false, 32708)`.
3. Read `user:judgeRelation(target)`. See
   [Actor relation codes](actor-relation-codes.md).
4. The second `canUseForRelation` value and `target:isBlockFriendly()` are both
   truthy: `(false, 32708)`.
5. The target is not the user and `target:isBlockOtherAll()` is truthy:
   `(false, 32708)`.
6. Tail call `user:canApproach`.

The `canApproach` arguments are the static actor 21007, the target, the three
`canUseForRelation` values, `canUseForDeadTarget`, `canUseForLiveTarget` and the
relation code.

No decoded script defines `isBlockAll`, `isBlockFriendly`, `isBlockOtherAll`
or `canApproach`. The executable holds no `isBlock` or `canApproach` string.

## Body-part branch

`processCanUseForTargetParts(target, part)` returns `(true, 0)` while
`canUseWithPartsCheck` is falsey. Behind that test the method holds these rules.
`xivl-decomp:docs/actor/battle-npc-body-parts.md` summarizes the same method.

| Condition, in order | Result |
| --- | --- |
| part is 0 or 1 | `(true, 0)` |
| `canUseParts` does not allow the part | `(false, 32524)` |
| `target:isParts(part)` is falsey | `(false, 32525)` |
| `target:_getSubStatBreakage(part)` is truthy and `canUseForDeadTarget` is falsey | `(false, 32526)` |
| otherwise | `(true, 0)` |

The base `canUseParts` returns eight values. Only the first is `true`.

## Actor-state text IDs

`getCanUseErrTextIdForActorStat` reads `getGameCommandData(37)`. Only
`GameCommandBaseClass` defines that method, and item classes do not derive
from it. The method is reached only for a nonzero item category, which the
base value never gives.

Its tests run in the order shown. Value 8 reaches 32506 here. The command-side
counterpart in [Command refusal gates](command-refusal-gates.md) has a
different state matrix and never reaches 32506.

| Value of column 37 | Text ID |
| --- | ---: |
| 1, 5, 6 or 7 | 32502 |
| 2 | 32503 |
| 3 | 32504 |
| 4 | 32505 |
| 8 | 32506 |
| anything else | 32501 |

## Target flags per item script

The three `canUseForRelation` values and the dead and live flags are read by
`ItemUseWidget` to choose a target mode. See the
[widget contract](item-use-widget-contract.md#target-mode-mapping). `T` is
`true` and `F` is `false`.

| Script under `item/` | `canUseForRelation` | Dead | Live |
| --- | --- | --- | --- |
| `itembaseclass_common` | `T,T,T` | F | T |
| `normal/potionitem`, `normal/enchantmedicineitem` | `T,F,F` | base | base |
| `normal/fooditem`, catalog ID 3010418 | `T,T,F` | base | base |
| `normal/fooditem`, other IDs | `T,F,F` | base | base |
| `normal/cmnremovestatusitem` | `T,T,F` | base | base |
| `normal/raiseitem` | `T,T,F` | T | F |
| `normal/cmnbadstatusitem`, `normal/cmnhatecontrolitem` | `F,F,T` | base | base |
| `normal/cmngoodstatusitem`, listed IDs | `T,F,F` | base | base |
| `normal/cmngoodstatusitem`, other IDs | `T,T,F` | base | base |

The listed IDs are 3020410, 3020504-3020506, 3020509-3020511, 3020538 and
3020604-3020606.

Reading the three positions as self, friend and enemy fits the item families.
The scripts do not name them.

## Text IDs

English meanings are paraphrased from `worldMaster.csv`, sheet column 1
(SHA-256
`2e2e2dd5cd9651388f6fa575b4229081ad0452165e78b725df0a5b5b7cf7c643`).

| ID | Meaning |
| --- | --- |
| 32501 | Cannot be performed right now |
| 32502 | Only in passive mode |
| 32503 | Only in active mode |
| 32504 | Only while crafting |
| 32505 | Only while gathering |
| 32506 | Only during parley |
| 32509 | Cannot be performed while KO'd |
| 32524 | Cannot target that body part |
| 32525 | That body part does not exist |
| 32526 | That body part is already incapacitated |
| 32539 | Target too far away |
| 32540 | Target too far above |
| 32541 | Target too far below |
| 32708 | Command cannot be performed |

## Sources

Extraction `2012.09.19.0001`. Identities are pinned by
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json) and
[`scripts.json`](../manifests/scripts.json). Branches were read from the Lua
5.1 instructions. `root/protoN` names the Nth child prototype of the chunk root
and PCs are zero-based.

| Script | Chunk SHA-256 | Script SHA-256 | Locator |
| --- | --- | --- | --- |
| `item/itembaseclass_common` | `55f24303105864b50b37bab4e796f81ad65b889a08ff665e6130be96e62ba4d6` | `7620492917230c3e060ed84d3197bf164c234a3ab73e48a0939bc65107f6b7fa` | `canUse` `root/proto196`, actor state `proto157`, text ID `proto158`, target `proto159` PCs 0-55, range `proto160` PCs 0-34, parts `proto162`, category `proto60`, `canUseOnDead` `proto163`, `sendMessageUseErr` `proto191` |
| `command/itemcommand` | `771a29bfc514892d59f9b0b265dfde6d6284947661a347833a6c582a1dc504c9` | `3302b9e1d0f1fb763542233666617d04c6f75c468bd4f49df33c69526b0706f6` | `canFire` |
| `item/normal/potionitem` | `74a920a6a3a844b8061936dbfa07ef16ce04349173aaa5d00f8b949434f4ef7b` | `4d30291c4eb83d69c6e992503aeecba82d75ac9b2d9bf5c5c5aaa62afd91a3ac` | `canUseForRelation` |
| `item/normal/enchantmedicineitem` | `4eb1849fb68495e4f287be05289ec98336cd3a635a3f1bd11630898f2d35df77` | `2ab29a8f16e902755d740ef81699f7d18cc786c5c23b39a837901626d43af949` | `canUseForRelation` |
| `item/normal/fooditem` | `714620778c9fd13360f7f79a6da0b20865ee47fcc9a3ef5b141cebd6f82c7b87` | `29dd2fa4a17c5bb9f70711fbe9552a4a9e7da01f0aa10cf43b4b447e37c806e2` | `canUseForRelation` `root/proto9` |
| `item/normal/raiseitem` | `9a81a2ad8f5389800a99db99c89b93a28f11839ae92fd009919c6f7154b66396` | `1e339ae3182e3be1b9159c8fef3b4ceb7188d222c89db0a673c1e5a4fba10aa3` | relation, dead and live flags |
| `item/normal/cmnremovestatusitem` | `fa03821c6be8a7446e5b5e1a16c05cc1a8693b0fb3d85408e33ff788c6bf4298` | `4fb4a2c563ee0ec15a337db08c670627ab00bdd993a8d60295a47aa04a2fdcd9` | `canUseForRelation` |
| `item/normal/cmnbadstatusitem` | `83f6f879144acb909ef7d2eae7d1305dd8839fe6bee0761186150de58b119700` | `711cf526c994dfce2f00cef50cbae1285744993c705a171600dab26705338461` | `canUseForRelation` |
| `item/normal/cmnhatecontrolitem` | `ea424af7c55be06dcffccf65406643c8ca02c4177df821c31ee662ef1b135477` | `d41e8c32cc474ec32c8193c1d9ef5d704269717bc40c8f9e54b22a98fbd4a5f8` | `canUseForRelation` |
| `item/normal/cmngoodstatusitem` | `a72ab556988721e97983cfaba204d7fcdd1a01c870248b89fca3654f5f69b318` | `c394327594278277509f63e7076a32454f059e0c43aaab70883fa7cd6273d4d1` | `canUseForRelation` `root/proto0` |

Override and caller searches covered all 2671 decoded scripts by exact method
name. The column 43 counts use `itemData.csv`, SHA-256
`f17193d832b375761cd01a37b25ff7d2c2947967ddc5ba4c2b16c0507d422912`.

Executable string searches used the zword string index of `ffxivgame.exe`,
SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.

## What is not established

- Which range, height or target rules a retail server applied to item use. The
  uncalled methods are not evidence of server behavior.
- Whether a call by a computed name reaches the uncalled methods.
- Whether any other stage of the ready-command route tests distance for
  command 21007.
- Which item script class each catalog ID is instantiated with.
- The gameplay names of actor states 1 and 3.
- The meaning of property 3 and of the block flags.
