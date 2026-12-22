# Facing arc and body part helpers

The client scripts define front and rear arc predicates, a four-bit direction
test, per-part direction tables and two part targeting getters. No decoded
script calls the arc predicates, the direction test, the direction tables or
either part getter.

[Battle NPC body parts](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/actor/battle-npc-body-parts.md)
owns part state, breakage masks, the NPC part predicates, the direction array
values and the part labels.

## Inputs

Locators are prototype and instruction indices in the decoded chunks.

| Recovered class | LPB beneath `client/script/` | LPB SHA-256 | Decoded chunk SHA-256 |
| --- | --- | --- | --- |
| `chara/charabaseclass_parameter` | `729s9/729s989r57y9rr_u9s9x5q5s.le.lpb` | `e60a1ad866e4275e2f4e2e536697ac78a4926161820ade6ac07d939c6cf446bc` | `cbf1856bed20810193e8b7d3868bb469e6bf6955de781fe8ce285bdd050e4ee8` |
| `chara/charabaseclass_battle` | `729s9/729s989r57y9rr_89qqy5.le.lpb` | `ef6a85336b605cb404428efbc711cdf54c5b39a34f7cb9f18dab480568b650c3` | `6d3f4bc0eb35827d3ced5e6a4c10cbd44ec0db9c729eed7075efe36e83982e9c` |
| `command/game/gamecommandbaseclass` | `7vxx9w6/39x5/39x57vxx9w689r57y9rr.le.lpb` | `7272fe8c36c6533819dbe061034fdea8513a2f9bf6144e8bf6cfcdc032973a97` | `1b3ba520dc0efb2f1941d2b8206d33f7a2e1a8ee52a6012092563395f853a6f7` |
| `command/game/battlecommandbaseclass` | `7vxx9w6/39x5/89qqy57vxx9w689r57y9rr.le.lpb` | `74761459950b4dbafab6c879ea9a4c1437d4bfe8084058be2023e32add32e569` | `95d29680ba473e0090a3a90573d38e7ce13a9ca63759c7f846bc8a9e5fa83eb0` |
| `command/game/ability/gathererstealthability` | `7vxx9w6/39x5/981y1ql/39q25s5srq59yq2981y1ql.le.lpb` | `d4b5d0a536826becdda83b9591f9691aecd01b8d1dfb167ad55317133d16ce2b` | `1c82e2660937bbd38a87639d280d8ae4cc5c18be46000231de87d0363a716bdd` |
| `command/game/weaponskill/monstertest` | `7vxx9w6/39x5/n59uvwrz1yy/xvwrq5sq5rq.le.lpb` | `d7c09df040b8f37d38df00b3b862b52a339f67c5ccc38fb25b3a566cd846581a` | `e4fc93daeb7d6c8dabc4c27484130aa46e2be349b1810ba5261603a91b33a675` |
| `command/game/weaponskill/monsterdummy` | `7vxx9w6/39x5/n59uvwrz1yy/xvwrq5s6pxxl.le.lpb` | `b413858f43142bfa56ef5ed599e21cc1bd5384b6ace34866eca987802c4445fc` | `5fa9c54cf85e9b04bb767a51579d0bf7af15f4e7c09406fdeb58a351d418d05d` |
| `command/game/ability/monstersubstatability` | `7vxx9w6/39x5/981y1ql/xvwrq5srp8rq9q981y1ql.le.lpb` | `9ecf658affc453e96ee5b1dcf4a7b2a9e7cb08a130f98bd1697178adedec6559` | `a3122c3c5af47db775ad377683666956f2f6f07949d3a3c53a356fd9b88fc405` |

## Arc predicates

`CharaBaseClass.isFrontSide(other, width)` and `isBackSide(other, width)`
(`chara/charabaseclass_parameter`, `root/proto23` and `root/proto24`) compute
`a = self:_getOrientation(other:_getPos())`. A nil `width` becomes `pi / 2`.

| Method | True when |
| --- | --- |
| `isFrontSide` | `abs(a) < width / 2` |
| `isBackSide` | `pi - abs(a) < width / 2` |

Both comparisons are strict. With the default width each arc covers 90 degrees,
45 to each side of the receiver's front or rear.

`_getOrientation` returns the bearing from the receiver to the point relative to
the receiver's heading, folded around zero. Its arithmetic is in the
[work binder native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/work-binder-native-contract.md#contracts).
The receiver is therefore the actor whose front or rear is tested.

## Direction bit test

`CharaBaseClass.judgeDirection(mask, direction)`
(`chara/charabaseclass_battle`, `root/proto33`, PCs 0-43) splits `mask` into
bits 8, 4, 2 and 1 and returns one of them.

| `direction` | Bit of `mask` returned |
| --- | --- |
| 4 | 4 |
| 2 | 2 |
| 8 | 8 |
| any other value | 1 |

The method does not name the directions.

## Part direction values

`processGetPartsDirection` and `processGetPartsWideDirection` (same chunk,
`root/proto37` and `root/proto38`) return the arrays quoted on the body parts
page. The direction array uses only the values 0, 1, 2, 4 and 8. No decoded
code passes one of them to `judgeDirection`.

INFERRED. Paired with the part labels on that page, value 2 sits on the right
arm, value 8 on the left arm and value 1 on the head, which suggests right, left
and front. Value 4 appears only on part index 8.

## Player part predicate and lock-on heading

| Method (`chara/charabaseclass_battle`) | Result |
| --- | --- |
| `isParts(n)`, `root/proto36`, player receiver | `n <= 5`, with no existence flag or property test |
| `adjustLockOnTargetDirection(target)`, `root/proto41` | `_getDir()`, plus `_getOrientation(tx, 0, tz)` for a player with another actor as target |

The second method yields the absolute bearing to the target for a player, and
the actor's own heading otherwise.

## Part targeting getters

`canAimParts` returns up to eight Booleans.

| Declaring class | Returns |
| --- | --- |
| `GameCommandBaseClass` | true, then seven false |
| `BattleCommandBaseClass` | nothing |
| `GathererStealthAbility` | true, then seven false |
| `MonsterTest`, `MonsterDummy`, both direct subclasses of `GameCommandBaseClass` | eight true |

`BattleCommandBaseClass` has 67 descendant command classes, which include the
`AbilityBaseClass`, `WeaponSkillBaseClass` and `MagicBaseClass` trees. Its
empty body (`root/proto5`, one `RETURN`) overrides the base method for all of
them except `GathererStealthAbility`, which declares its own.

INFERRED. The eight positions match part indices 1 to 8. The decoded scripts do
not say which player commands can aim at a part.

`getPartsDamageAdjust` returns `(1, 1)` from `GameCommandBaseClass`
(`root/proto61`). `MonsterSubStatAbility` (`root/proto0`) returns `(1, 0)` for
command ids 23323, 23324 and 23410-23412 and `(1, 1)` otherwise. The
`MonsterAttackWeaponSkill` override is in
[monster attack weapon-skill profiles](monster-attack-weapon-skill-profiles.md).

## Not established

- Whether the server uses these arcs, widths or bit values for any positional
  bonus or requirement.
- Which commands carry a flank or rear condition. No method here reads a
  command sheet.
- The meaning of the two `getPartsDamageAdjust` values.
- The meaning of the wide direction flags.
- Native or computed-name callers. The retail executable holds no ASCII string
  for any method name defined on this page.
