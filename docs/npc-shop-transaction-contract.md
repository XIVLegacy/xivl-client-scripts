# NPC shop transaction contract

Shop NPC scripts resolve a list ordinal to a sheet row, present rows and
prompts, and hand selections back to their caller. This page records the row
mapping, the sheet columns behind each operand, the prompts and the Grand
Company and black marketeer overrides. None of these methods pays, debits or
grants anything in Lua.

Related pages: [widget opening](gil-shop-widget-opening.md),
[purchase selection](shop-buy-selection-contract.md),
[sale flow](shop-sell-selection-flow.md),
[sell price arithmetic](item-sell-price-contract.md),
[Grand Company shop lifecycle](grand-company-shop-lifecycle.md) and
[materia removal UI](materia-removal-client-ui.md).

## Evidence identity

This is static reading of the decoded Lua of extraction `2012.09.19.0001`.
No script was executed. Canonical hashes are in `manifests/scripts.json`.
Where the decompiled text nests a branch wrongly, the Lua 5.1 instructions
are used instead. See [instruction checks](#instruction-checks).

| Path under `lua/scripts/` | Canonical SHA-256 |
|---|---|
| `chara/npc/populace/shop/shopbaseclass.lua` | `483220C5E7914B2406FC8184B69448980E46004945A7315203406475E52A5C9F` |
| `chara/npc/populace/shop/populaceshopsalesman.lua` | `6685167A1C8120E48F7BD36A2DF783F404F3BEB0BABBC2672A393ECF22416ADA` |
| `chara/npc/populace/shop/populaceguildshop.lua` | `51ECB25DDCCCE3BA9452886EEC75A58BE9C6651AE74A87E47BE5ADB00D10E82A` |
| `chara/npc/populace/shop/populaceshopmateriaremover.lua` | `48E06F804DB4D98110958807D87E05B719B4765B15EC1CBBD08D3BCBD967D233` |
| `chara/npc/populace/populacecompanyshop.lua` | `E4EBEBABB7B2D21DD37D2CC192B5B693263AA7972A95D7AFD6F8AEC086A9C176` |
| `chara/npc/populace/populaceblackmarketeer.lua` | `7A3936A3153254CC80F2B72CD61D8AF3C200F0A64AC724E3B120CE1ED65C18F0` |
| `chara/npc/npcbaseclass_event.lua` | `5417B1BDF762162CAD240A84715D0FC85958DBE0181B653348A66C02EE4D7C80` |
| `world/worldmaster_event.lua` | `744487A7CAAA94E1C4D2056CC07686A894C6BA336BBD021BBFFEEBCEEF2AD099` |
| `chara/charabaseclass_cliprog.lua` | `EA04844921F8820562AFD172845CAB7BAF2DF235725D20AD179BB713754C87FD` |
| `widget/ask/shopbuywidget.lua` | `032B0C06D57300A810B9953DAD04BF794DEC096360944F4A3683CB2DC9797091` |
| `widget/ask/grandcompanyshopwidget.lua` | `1935651D3054BE16AC446A292528CA90ED2FD948BBF57C87F772A1F42149F9FE` |
| `widget/ask/materiadialogwidget.lua` | `625701708952C8B2C86A6837A06FF9A24A248A0A350DAD18981052B3B0A98DDC` |

Row numbers for prompts are rows of the text data that the NPC script loads in
`initForShop` or `initForEvent`. Their wording was not read.

## Generic index mapping

Evidence: `shopbaseclass.lua:11-54,253-308`.

| Method | Result |
|---|---|
| `getShopBaseDetail(shopId)` | Columns 0 and 1 of `shopBaseSheet` row `shopId`: start and end |
| `getShopItemStartIndex(shopId)` | Start |
| `getShopSellingItemMax(shopId)` | `end - start + 1`, or 0 when `end < start` |
| `getShopSellingItemDetail(player, shopId, ordinal, start)` | Columns 0, 1 and 2 of `shopItemSheet` row `start + ordinal - 1` |

The player argument is not read. A nil `start` makes the detail method look it
up from `shopId`. `ShopBuyWidget` reads the three results as catalog ID, name
index and unit price (`shopbuywidget.lua:1273-1306`). The catalog extraction
is described in `xivl-client-data:docs/shop-catalogs.md`.

| Operand | Source on the generic path |
|---|---|
| Item | `shopItem` column 0 |
| Quality (name index) | `shopItem` column 1 |
| Unit price | `shopItem` column 2 |
| Currency | Third argument of `openShopBuy`, default 1000001. No sheet column supplies it |
| Quantity | Chosen in the widget. No sheet column supplies it |

The money on hand for a currency is the stack count of the first package 100
entry whose catalog ID equals that currency. `getMoneyOnHand` defaults the
currency to 1000001 (`charabaseclass_cliprog.lua`, `getMoneyOnHand`).

## List masking

`PopulaceGuildShop.maskShopList` returns without doing anything
(`populaceguildshop.lua:726-731`). `maskShopListIndex(row, flag)` looks up the
open `Ask/ShopBuyWidget` and calls `setItemMask(row, inverted)`, where a
Boolean `flag` is inverted (`:734-753`). `setItemMask` masks only when its
second argument equals true (`shopbuywidget.lua:2680-2746`). Therefore:

| `flag` | Row state |
|---|---|
| `false` | Masked |
| `true` | Unmasked |
| Any non-Boolean, including nil | Unmasked |

A masked row has `mask=1`, opacity `0.5` and name style `TBL_selectedItem`.
Selecting it in `operateBuy` posts `worldMaster` notice row 25089 and returns
false (`:2121-2203`). A row number above the list count is refused.

## Sale prompts

| Method | Behaviour |
|---|---|
| `ShopBaseClass.informSellPrice(a, b, c)` | Forwards to `ShopSellWidget.setPrice(a, b, c)`, documented as package, item and price in [the widget contract](shop-sell-widget-contract.md). `PopulaceShopSalesman` redefines it with the same body |
| `ShopBaseClass.confirmSellingItem` | Empty |
| `PopulaceShopSalesman.confirmSellingItem(a, b, c, d)` | Asks title row 23 with two choices (rows 24 and 25), passing `a` to `d` as substitutions. Returns true only for choice 1 |

Evidence: `shopbaseclass.lua:222-240` and
`populaceshopsalesman.lua:284-325`. The script does not compute the price or
compare it with `getSellPrice()`.

## Facility fee prompts

Evidence: `populaceshopsalesman.lua:328-369`.

| Method | Prompt | Result |
|---|---|---|
| `selectFacility(a, base, count)` | Title row `base`, choices `base+1` to `base+count`. `a` is not read | The widget result when it is not above `count`, otherwise no value |
| `confirmUseFacility(player, fee)` | Title row 31, choices 32 and 33, substitutions `fee` and the player's gil | True only for choice 1, otherwise false |

`confirmUseFacility` has no affordability check. The fee is an argument, and no
facility sheet or formula is read. `PopulaceCampSubMaster` and
`PopulaceItemRepairer` define their own methods of the same name, which this
page does not cover.

## Guild shop menu

`selectMode(a, npcId, showFirst, currency, name)` loops on a restricted choice
with title row 2. Choice numbers 1 to 4 show text rows 3 to 6, and `showFirst`
controls whether choice 1 is offered. `a` is not read
(`populaceguildshop.lua:158-723`).

| Choice | Behaviour |
|---|---|
| 1 | Asks title row 91 with 21 choices. Choices 1 to 20 make the selector `100 + choice` and end the loop |
| 1, then choice 21 | With no `currency` on hand, says row 120. Otherwise says row 113 with the count and four times the count, and asks rows 114 and 117. Two acceptances make the selector 121, which ends the loop |
| 2 | Says three rows selected by `npcId`, then shows the menu again |
| 3 | Requires catalog 3020410 in package 1, else says row 129. Says row 121, then asks rows 122 and 125. Two acceptances return selector 3, otherwise the menu returns |
| 4 | Ends the loop with selector 4 |

The return width depends on the path. When the loop ends, the method returns the
selector and the money on hand for `currency`, read once before the first menu.
The accepted choice 3 path returns from inside the loop with the selector alone.
A widget result of -3 on the first menu makes the selector nil, which also ends
the loop (`worldmaster_event.lua`, `askRestrictChoices`).

The [generic catalog](#generic-index-mapping) has items for shop IDs 101 to 118,
120 and 121 and none for 119. That the caller opens those shops from the
selector is an inference.

The count and fourfold count in row 113 are display operands. The script does
not perform an exchange.

## Guild cashback dialogue

Both methods present values supplied by the caller. Neither computes a
cashback amount (`populaceguildshop.lua:23-155`).

| Method | Behaviour |
|---|---|
| `cashbackTalkCommand(v1 .. v10)` | Says row 81. Nil values become 0. Says row 82 when `v1` is 0, otherwise row 84 and then row 85 with all ten values |
| `cashbackTalk(a, b, v1 .. v8)` | Nil values become 0. Says row 86 with the eight values when `v1` is not 0, says row 87, then asks title row 88 with two choices and substitution `b`. Returns true only for choice 2. `a` is not read |

## Materia remover prompts

Evidence: `populaceshopmateriaremover.lua:50-63,66-169,220-365`.

| Method | Prompt | Result |
|---|---|---|
| `selectMode(showSecond)` | Title row 1. Choice numbers 1 to 3 show text rows 2 to 4, and choice 2 is offered only when `showSecond` is true | Choice number |
| `askTradeJoinMateriaItem(offer, eligible)` | When `eligible` is true, dialogue, then if `offer` is 1 title row 8 with choices 9 and 10 and substitutions 2001002, 1, 2001003, 1. When `eligible` is not true, only says row 20 | True only when choice 1 of that prompt is accepted |
| `confirmRemove(catalog, nameIndex, materiaCount, price, polishMax)` | `MateriaDialogWidget` mode 2 | True only for dialog result 1 |

The [materia removal UI](materia-removal-client-ui.md) page owns the selection
and confirmation flow. For the operands, the dialog builds the item name from
`catalog` and `nameIndex`, shows `materiaCount` materia icons, uses `polishMax`
as the visibility of `IconControl_PolishMAX` and shows `price` with text row
225. A price above the gil on hand selects text row 3597, otherwise row 3589
(`materiadialogwidget.lua:11-98,399-519`). The script does not return the price
or name a materia slot.

## Grand Company override

The [shop lifecycle](grand-company-shop-lifecycle.md#result-shape-and-quantity-boundary)
page owns the seven detail values, the column meanings and the widget gates.
This section adds the row ranges and the category 4 item rules.

`PopulaceCompanyShop` does not inherit `ShopBaseClass`. It keys
`gcSealShopItemSheet` ranges by the NPC's town, a category and the rank division
stored by the talk menu (`populacecompanyshop.lua:1523-2272`). For town `T`
(1, 2 or 3) the row IDs are `T * 100000` plus the values below.

| Category | Division 1 | Division 2 | Division 3 | Division 4 |
|---|---|---|---|---|
| 1 | 1-29 | 30-31 | none | 32 |
| 2 | 1001-1021 | 1022-1051 | 1052-1083 | 1084-1094 |
| 3 | 2001 | 2002 | none | none |
| 4 | none | 3001-3002 | 3003-3006 | none |

The count is `end - start + 1`, or 0 for an empty range. Category 3 also has
count 0 while the event flag is 0.

The admission flag, the sixth detail value, starts true. In category 4 it
becomes false under these conditions, all read from package 101 of the player
(`:2275-2401`):

| Item | Flag becomes false when |
|---|---|
| Any | The item is already held |
| 2001004, 2001005, 2001006 | 2001007 is held |
| 2001017 to 2001025 | 2001007 is not held |

The decompiled text shows only 2001006 and 2001025 reaching the two
2001007 tests. The instructions send all of the IDs above to them.

A nonzero column 6 then replaces the flag with `column6 <= eventFlag`. This
discards the ownership result for such a row.

## Black marketeer override

Evidence: `populaceblackmarketeer.lua:11-151,355-453,471-688`.

| Actor class | Town | Supply rows | Arms rows | Important rows |
|---|---|---|---|---|
| 1500293 | 1 | 1001-1005 | 1101-1102 | 1301 |
| 1500294 | 2 | 2001-2005 | 2101-2102 | 2301 |
| 1500295 | 3 | 3001-3005 | 3101-3102 | 3301 |

The festival count is 0 for all three. Only shop IDs or categories 1 and 10
have rows. `getSheetIndex` concatenates the supply, arms, festival and
important ranges, so ordinals 1 to 8 cover one town and ordinal 8 is the
important row. An ordinal past the end gives row 0 and a placeholder tuple.
The decompiled text of `getSheetIndex` places the subtraction of the arms,
festival and important counts on the outer branch, which would lose ordinal 8.
The instructions do not.

The same detail method serves both currencies and switches on whether a fifth
argument (the start index) is non-nil:

| Caller | Returned values |
|---|---|
| `ShopBuyWidget` (start index supplied) | Column 0, column 1, column 4, 0, 0, true, 0 |
| `GrandCompanyShopWidget` (no start index) | Column 0, column 1, column 2, column 3, 0, true, row ID |

On `blackMarketSheet`, column 4 is therefore the gil unit price, column 2 the
seal-path quantity and column 3 the seal price. This path applies no rank or
event gate.

- The gil shop opens `Ask/ShopBuyWidget` with shop ID 10 and currency 1000001.
  `eventGilShopMenuAsk` converts a positive ordinal to the sheet row ID and
  returns success, row ID and quantity.
- The seal shop opens `Ask/GrandCompanyShopWidget` and returns success and row
  ID. The currency follows the player's own Grand Company
  (`getGrandCompanyNumber`), while the row range follows the NPC's town.

## Instruction checks

Prototype indices and PCs are zero-based. Code starts are byte offsets in the
decoded payload. Instructions were read with `decode_lpb` from
`tools/retail_script.py` and `ChunkReader` and `instruction` from
`tools/build_quest_contracts.py`.

| Resource path under `client/script/` | Bytes and SHA-256 |
|---|---|
| `729s9/wu7/uvupy975/uvupy9758y97zx9sz5q55s.le.lpb` | 5961, `4C66BC7B9348CCEB15230523197BE2FBF4528699CFC320F8F495226094368851` |
| `729s9/wu7/uvupy975/r2vu/uvupy9753p1y6r2vu.le.lpb` | 6627, `BDAD8783C8E6B5C961E6E5E6E4D070C3B8CC487957A17730C3A986774CB325D2` |
| `729s9/wu7/uvupy975/uvupy9757vxu9wlr2vu.le.lpb` | 16912, `F4D57A121A696320C0D92F4C14965539796144CE8F9CF3B12AFED4311F5F02FF` |

| Method | Prototype and code start | Deciding instructions |
|---|---|---|
| Guild `selectMode` | `root/proto3`, 1243 | PC491 returns one value. PC503 returns two |
| Black marketeer `getSheetIndex` | `root/proto16`, 5411 | PC18, 32 and 46 jump to the subtraction blocks at PC24, 38 and 52 |
| Company shop `getShopSellingItemDetail` | `root/proto20`, 15930 | PC56-63 route three IDs to PC64. PC74-99 route nine IDs to PC100 |

## Not established

- The server side of any purchase, sale, fee, cashback, exchange or removal.
- Which server event calls these methods, and in what order. No decoded script
  calls `informSellPrice`, `confirmSellingItem`, `confirmUseFacility`,
  `selectFacility`, `cashbackTalk`, `confirmRemove`,
  `askTradeJoinMateriaItem` or `maskShopList`.
- The wording of any prompt row, and so the meaning of the cashback values,
  the sale substitutions and the row 113 exchange.
- How a server derives a removal price, a facility fee or a cashback value.
- Columns of `blackMarketSheet` beyond 0 to 4.
