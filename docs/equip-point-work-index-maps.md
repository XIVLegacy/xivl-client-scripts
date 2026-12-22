# Equip point and work index maps

The index helpers that `CharaBaseClass` defines between equip points, hands,
body parts, My Command indexes and work indexes, and which equip points use
ammunition.

## Source and method

All helpers below are in `chara/charabaseclass_battle`, retail LPB
`client/script/729s9/729s989r57y9rr_89qqy5.le.lpb`, 14538 bytes, SHA-256
`ef6a85336b605cb404428efbc711cdf54c5b39a34f7cb9f18dab480568b650c3`. The maps
were read from the Lua 5.1 bytecode with a local instruction dumper, because
decompiled
[equality chains](unluac-equality-chain-rendering.md) can misstate them.

This is static script evidence. A blank cell means that the method yields no
index for that input. `getAttackWorkIndexByEquipPoint` returns an explicit nil
there, and the other three attack index methods return no value.

## Equip points that use ammunition

`isEquipPointUseToAmmo(equipPoint)` returns two values.

| Equip point | First result | Second result |
| ---: | --- | ---: |
| 5 | true | 5 |
| 6 | true | 1 |
| 7 | true | 2 |
| any other | false | nil |

`isAttackWorkIndexUseToAmmo(index)` returns true for 3, 4 and 5 and false
otherwise. These are the attack work indexes of equip points 5, 6 and 7.

## Attack work index

| Input | By equip point | By hand | By parts | By My Command index |
| ---: | ---: | ---: | ---: | ---: |
| 0 | | 1 | | |
| 1 | 1 | 1 | | 1 |
| 2 | 2 | 2 | 1 | 2 |
| 3 | | | 2 | |
| 5 | 3 | | | |
| 6 | 4 | | | |
| 7 | 5 | | | |

The methods are `getAttackWorkIndexByEquipPoint`, `getAttackWorkIndexByHand`,
`getAttackWorkIndexByParts` and `getAttackWorkIndexByMyCommandIndex`.

`judgeAttackWorkIndex` chooses among these indexes for a command and can name
3, 4 or 5 as an ammunition index. Its rules are in
[Command attack volume, ammunition and predicates](command-attack-volume-ammo-and-predicates.md#ammunition).

## Craft, harvest and My Command work index

| Method | Map |
| --- | --- |
| `getCraftWorkIndexByEquipPoint` | 1 to 1, 2 to 2 |
| `getCraftWorkIndexByHand` | 1 to 1, 2 to 2 |
| `getHarvestWorkIndexByEquipPoint` | 1 to 1, 2 to 2 |
| `getHarvestWorkIndexByHand` | 1 to 1, 2 to 2 |
| `getMyCommandWorkIndexByHand` | 0 to 1, 1 to 1, 2 to 2 |
| `getMyCommandWorkIndexByEquipPoint` | 1 to 1, 2 to 2, 5 to 1, 6 to 1, 7 to 2 |

## Reverse and side maps

| Method | Map |
| --- | --- |
| `getEquipPointByAttackIndex` | 1 to 1, 2 to 2, 3 to 5, 4 to 6, 5 to 7 |
| `getEquipPointByHand` | 0 to 1, 1 to 1, 2 to 2 |
| `getEquipPointByParts` | 1 to 11, 2 to 1, 3 to 2, 4 to 13, 5 to 9. Parts 6, 7 and 8 are tested and return nothing |
| `getHandByAttackIndex` | 1 to 1, 2 to 2 |
| `getHandByEquipPoint` | 1 to 1, 2 to 2, 3 to 1, 4 to 2, 5 to 1, 6 to 1, 7 to 2, any other to 1 |
| `getPartsWorkIndexByAttackIndex` | 1 to 2, 2 to 3, 3 to 2, 4 to 2, 5 to 3 |

## Callers and backing data

A scan of the method lookups in all 2671 retail scripts finds these callers
outside each definition.

| Method | Callers |
| --- | --- |
| `getAttackWorkIndexByHand` | `judgeAttackWorkIndex`, `attackcommand` and `basic/monsterattackcommand` in `isLongRangeCommand` |
| `judgeAttackWorkIndex` | the range wrappers of `gamecommandbaseclass`, `attackcommand` and `basic/monsterattackcommand`, see [Command range shape contract](command-range-shape-contract.md), and `gamecommandbaseclass.getCommandFrequency` |
| `getEquipPointByAttackIndex` | `gamecommandbaseclass.getCommandFrequency`, on the result of `judgeAttackWorkIndex` |
| `getEquipPointByHand` | `gamecommandbaseclass.getCommandRangeTargettingMode` and four `isEquipping*Weapon` methods in `charabaseclass_parameter` |

No caller was found for the other attack, craft, harvest, My Command and parts
index helpers, for `getEquipPointByParts`, for `isEquipPointUseToAmmo`, for
`isAttackWorkIndexUseToAmmo` or for the two hand helpers.

Scripts pass an attack work index to methods that no decoded script defines:
`getAttackUseAmmo` in `judgeAttackWorkIndex`, `getWeaponLongRangeInformation`
in `isLongRangeCommand`, and the range getters listed under
[natives with no recovered definition](command-range-shape-contract.md#natives-with-no-recovered-definition).

The declared `charaWork` members, listed in the
[work binder contract](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/work-binder-native-contract.md),
include no attack, craft, harvest or parts work array. No property-stream field
that these indexes address was identified.

## Not established

- What record an attack, craft, harvest or parts work index addresses on a
  retail server, and the fields of that record.
- The names of the equip points and part numbers.
