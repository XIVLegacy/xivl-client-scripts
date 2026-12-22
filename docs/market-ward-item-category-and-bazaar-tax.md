# Market ward item category and bazaar tax

Inside a market ward, the client halves a character's bazaar tax for an item
that belongs to that ward's category. `ItemBaseClass.isProperMarket` decides
the category from the `marketItem` sheet.
`xivl-client-data:docs/market-item-columns.md` records the sheet. The
[area initializer](area-base-client-initialization.md) lists `marketItem`
among the sheets it names.

## `isProperMarket(item, type)`

The method first calls `marketItemSheet:_loadKeyTemporarily(type, type)`.

| Order | Condition | Result |
| ---: | --- | --- |
| 1 | `item:_isAlive()` is exactly `false` | `false` |
| 2 | `type` below 1 or above 20 | `false` |
| 3 | item kind is 0, or matches none of columns 0-23 of row `type` | `false` |
| 4 | `type` is 7, 8 or 9 | `true` only when column 24 <= item level <= column 25 |
| 5 | otherwise | `true` |

The item kind is `itemData` column 40. The item level is `itemData` column 47.
Both bounds of the level test are inclusive.

## `getBazaarTax(character, item)`

| Order | Condition | Result |
| ---: | --- | --- |
| 1 | `hasGameParameter()` is not exactly `true` | 0 |
| 2 | `item` is an `ItemBaseClass`, the current area master is a `PrivateAreaMasterMarket`, and `item:isProperMarket(area type)` is exactly `true` | `floor(tax / 2)`, raised to 1 when below 1 |
| 3 | otherwise | `tax` |

`tax` is `charaWork.eventSave.bazaarTax`, declared `integer8`. The area type is
the second result of `_getAreaType()` on the area master. The page
`xivl-decomp:docs/actor/retainer-ward-districts.md`
shows the same result selecting the ward name in the public-information
label.

A base tax of 0 gives 1 for a matching item in its ward and 0 elsewhere.

The halving reads the area of the character it is called on. It does not read
the ward in which a retainer was placed.

## Client consumer

`BazaarEditWidget.setInitialData` calls `getBazaarTax` on the local player with
the chosen item and stores the value in `work.tax`. It is the only decoded
caller. The method returns before this call in widget mode 5.

The widget treats the value as a percentage.

| Display | Value |
| --- | --- |
| `TextBlock_TaxCaption` | text 3118 with the tax as its number |
| `TextBlock_TaxGil` | `floor(entered gil * tax / 100)` |
| `TextBlock_TaxTotalGil` | `floor(total gil * tax / 100)` |

English row 3118 of `xtx__text_ui.csv` reads as "Surcharge" with a percent
figure. That the numeric caption resolves against this sheet is an inference.
The sheet SHA-256 is
`23762a422118d99c4144a48b3495c52511b1b1b865e4fc50fdc61a973e3c6ece`.

## Sources

Extraction `2012.09.19.0001`. Identities are pinned by
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json) and
[`scripts.json`](../manifests/scripts.json). Branches were read from the Lua
5.1 instructions. `root/protoN` names the Nth child prototype of the chunk root
and PCs are zero-based.

| Script | Chunk SHA-256 | Script SHA-256 | Locator |
| --- | --- | --- | --- |
| `item/itembaseclass_common` | `55f24303105864b50b37bab4e796f81ad65b889a08ff665e6130be96e62ba4d6` | `7620492917230c3e060ed84d3197bf164c234a3ab73e48a0939bc65107f6b7fa` | `isProperMarket`, `root/proto174` PCs 0-66 |
| `chara/charabaseclass_event` | `5d5b10d8f36b08c01894d101679e19dc150af33d6b18b1a84ea5f29e5ac468af` | `5fc7daa8450e109f8d2eac6e9f3c126496ae843f76326fc5a0fb34a0f404b986` | `getBazaarTax`, `root/proto3` PCs 0-42. Work declaration near line 182 |
| `widget/bazaareditwidget` | `083f7cfea5a479cb882d6315cdcc4738996b23de82a161de5c0b55ae03161ac8` | `13d066fe61bdf0d2a387fca7e221ba4fa2ce60dc3be0f9ca0a5c5b10fd6c9370` | `setInitialData` `root/proto1` PCs 151-154, `displayPrice` `root/proto9` |

## What is not established

- The base tax value a retail server placed in `bazaarTax`.
- Whether a server applied the same halving when it settled a sale, or how it
  rounded.
- Whether the buyer or the seller paid the displayed amount.
- How a server assigned the area type of a market instance.
