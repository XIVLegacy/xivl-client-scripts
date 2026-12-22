# Item catalog ID predicates

`ItemBaseClass` classifies an item by its catalog ID. The ranges below come
from the common item script. All bounds are inclusive. No decoded item script
overrides a range predicate.

"Rows" counts the `itemData.csv` rows whose ID satisfies the predicate.

## Top-level classes

| Predicate | Catalog IDs | Rows |
| --- | --- | ---: |
| `isMoney` | 1000000-1999999 | 47 |
| `isImportant` | 2000001-2002048 | 68 |
| `isFood` | 3010000-3019999 | 292 |
| `isDrink` | 3010600-3010699 | 12 |
| `isPotion` | 3020000-3029999 | 101 |
| `isFoodOrPotion` | 3010000-3029999 | 393 |
| `isEquipment` | 3900000-9999999 | 4482 |
| `isMaterial` | 10000000-10999999, except materia | 1751 |
| `isEnchantMateria` | 10100000-10199999 | 356 |
| `isEventItem` | 11000000-15000000 | 1304 |

Drinks are a subset of food.

## Weapons

| Predicate | Catalog IDs | Rows |
| --- | --- | ---: |
| `isWeapon` | 3900000-7999999 | 883 |
| `isBattleWeapon` | 3900000-5999999, except bait | 591 |
| `isAttackWeapon` | 3900000-4999999 | 467 |
| `isThrowWeapon` | 3910000-3919999 | 23 |
| `isArrowWeapon` | 3920000-3929999 | 21 |
| `isBulletWeapon` | 3930000-3939999 | 0 |
| `isFishingBaitWeapon` | 3940000-3949999 | 22 |
| `isFishingLureWeapon` | 3940100-3940199 | 10 |
| `isNailWeapon` | 4020000-4029999 | 58 |
| `isSwordWeapon` | 4030000-4039999 | 78 |
| `isAxeWeapon` | 4040000-4049999 | 58 |
| `isRapierWeapon` | 4050000-4059999 | 1 |
| `isMaceWeapon` | 4060000-4069999 | 1 |
| `isBowWeapon` | 4070000-4079999 | 59 |
| `isLanceWeapon` | 4080000-4089999 | 60 |
| `isGunWeapon` | 4090000-4099999 | 1 |
| `isShieldWeapon` | 4100000-4109999 | 85 |
| `isMagicWeapon` | 5000000-5999999 | 146 |
| `isMysticWeapon` | 5010000-5019999 | 1 |
| `isThaumaturgeWeapon` | 5020000-5029999 | 64 |
| `isConjurerWeapon` | 5030000-5039999 | 80 |
| `isArchanistWeapon` | 5040000-5049999 | 1 |

A predicate name does not show that the client offers that weapon type.

## Crafting and gathering tools

| Predicate | Catalog IDs | Rows |
| --- | --- | ---: |
| `isCraftWeapon` | 6000000-6999999 | 194 |
| `isCarpenterWeapon` | 6010000-6019999 | 24 |
| `isBlackSmithWeapon` | 6020000-6029999 | 26 |
| `isArmorerWeapon` | 6030000-6039999 | 24 |
| `isGoldSmithWeapon` | 6040000-6049999 | 24 |
| `isTannerWeapon` | 6050000-6059999 | 24 |
| `isWeaverWeapon` | 6060000-6069999 | 24 |
| `isArchemistWeapon` | 6070000-6079999 | 24 |
| `isCulinarianWeapon` | 6080000-6089999 | 24 |
| `isHarvestWeapon` | 7000000-7999999 | 76 |
| `isMinerWeapon` | 7010000-7019999 | 26 |
| `isBotanistWeapon` | 7020000-7029999 | 25 |
| `isFishingWeapon` | 7030000-7039999 | 25 |
| `isShepherdWeapon` | 7040000-7049999 | 0 |

## Armor and accessories

| Predicate | Catalog IDs | Rows |
| --- | --- | ---: |
| `isArmor` | 8000000-8999999 | 3321 |
| `isAccessory` | 9000000-9079999 | 278 |
| `isAmulet` | 9080000-9089999 | 0 |

## Composed predicates

| Predicate | Rule |
| --- | --- |
| `isAmmoWeapon` | throw, arrow or bullet |
| `isShotWeapon` | bow or gun |
| `isLongRangeWeapon` | bow, gun or throw |
| `isManualGuardShieldWeapon` | shield and `getShieldGuardTime()` is not -1 |
| `isUsable` | `itemData` column 43 is not 0 |
| `isUseFree` | `itemData` column 43 is -1 |
| `isLostAfterUsed` | not equipment |

## Constant predicates

| Predicate | Base value | Override |
| --- | --- | --- |
| `isFurniture` | `false` | none |
| `isHostilityItem` | `true` | none |
| `isUseForBattle` | `false` | `NormalItemBaseClass` returns `true` |
| `isMateriaAttached` | `false` | `NormalItemBaseClass` is `true` when any of the five materia type slots is not 0 |

`isRareItem`, `isExclusiveItem`, `isRealizableItem`, `isRepairable` and the
equip predicates depend on item state or other sheet columns. They are not ID
ranges. [Item sheet kind](#item-kind) is a separate classification.

## Item kind

`getItemKind` returns `itemData` column 40. It is not derived from the catalog
ID. [Market ward item category and bazaar tax](market-ward-item-category-and-bazaar-tax.md)
uses it.

## Sources

Extraction `2012.09.19.0001`. Identities are pinned by
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json) and
[`scripts.json`](../manifests/scripts.json). Ranges were read from the Lua 5.1
instructions of each predicate, including comparison direction.
`root/protoN` names the Nth child prototype of the chunk root.

| Script | Chunk SHA-256 | Script SHA-256 | Locator |
| --- | --- | --- | --- |
| `item/itembaseclass_common` | `55f24303105864b50b37bab4e796f81ad65b889a08ff665e6130be96e62ba4d6` | `7620492917230c3e060ed84d3197bf164c234a3ab73e48a0939bc65107f6b7fa` | `root/proto1-55` range and constant predicates, `proto56-58` use predicates, `proto171` `getItemKind`, `proto180`, `proto194` |
| `item/normal/normalitembaseclass_common` | `f58830f3844e1fb588d8434a75c873c87ac550a94e41ec1a444b24ba08a4cb97` | `35a05383355d7205f58ad999710e5eaf92331c899c683873b823aead755645f0` | `isMateriaAttached` `root/proto10`, `isUseForBattle` `root/proto12` |

Row counts use `itemData.csv`, SHA-256
`f17193d832b375761cd01a37b25ff7d2c2947967ddc5ba4c2b16c0507d422912`, pinned by
`xivl-client-data:manifests/tables.json`.

## What is not established

- How a server classified items.
- The class of catalog IDs outside every range above.
- Whether the sheet holds every item the client can receive.
