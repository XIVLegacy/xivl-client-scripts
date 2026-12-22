# Item sell price

`ItemBaseClass.getSellPrice` computes the gil value that the client shows for
selling an item. This page records that arithmetic, the unsellable test and the
display sites. It does not establish what a server pays.

## Evidence identity

Both scripts belong to extraction `2012.09.19.0001`. Canonical Lua hashes are
in `manifests/scripts.json`.

| Script | Canonical Lua SHA-256 |
|---|---|
| `lua/scripts/item/itembaseclass_common.lua` | `7620492917230C3E060ED84D3197BF164C234A3AB73E48A0939BC65107F6B7FA` |
| `lua/scripts/widget/desktopwidget_itemdetail.lua` | `B1E5066FEF70D5B7002ABCD0FCB5440348F3DB46062A8D2F23704957D2CC6DAD` |
| `lua/scripts/widget/ask/shopsellwidget.lua` | `DE0B1BD6BF32ADAFD2F6FE8ED71C64E7753DCFFE3BF709E3661FD069C4EB5766` |

Line numbers below refer to those files.

## Formula

`getSellPrice`, `itembaseclass_common.lua:3486-3527`:

```text
base = itemData column 35
m    = 1.1  if getNameIndex() == 2
       1.25 if getNameIndex() == 3
       1.5  if getNameIndex() == 4
       1    otherwise
if isEquipment():
    add 0.1 to m for each of the five materiaType entries that is not 0
price = floor(base * m)
```

The materia bonus is additive with the name-index multiplier. It does not
depend on the materia type or grade. The function reads no condition, spiritbond
or stack count, so the result is a per-item value.

`getNameIndex` returns `_getNameIndex()` (`:4327-4334`). Its native source is
recorded in `xivl-client-structs:docs/scheduler-item-native-contract.md`.

`isEquipment` accepts catalog IDs 3900000 through 9999999.

## Arithmetic precision

The expression accumulates `0.1` increments in binary floating point before
`floor`. For every distinct positive column 35 value in `itemData.csv`, crossed
with the four multipliers and zero through five increments, a double-precision
evaluation gives the same integer as exact decimal arithmetic. A simulation
that rounds each operation to single precision also agrees. The same result can
therefore be computed with integers as
`floor(base * (M + 10 * n) / 100)`, where `M` is 100, 110, 125 or 150 and `n` is
the number of occupied materia entries.

The column values are described in
`xivl-client-data:docs/item-price-and-repair-columns.md`.

## Unsellable items

`isRealizableItem` (`:3530-3543`) returns true only when `getSellPrice()` is
greater than zero. A zero column 35 gives zero at every multiplier.

## Display sites

`DesktopWidget.setItemToXml` fills list rows. In its mode 7 and 8 branch
(`desktopwidget_itemdetail.lua:672-732`) it does the following:

| Item | Price cell | Row |
|---|---|---|
| Realizable | Text row 225 with `getSellPrice()` | Enabled when the item is not equipped |
| Not realizable | Empty | Disabled |

`ShopSellWidget.setItemToXmlLight` passes mode 7 or 8 to `setItemToXml`
(`shopsellwidget.lua:1149-1256`).

The sell quantity editor receives its unit price through `setPrice`, which is a
separate input. See [ShopSell opening and selection flow](shop-sell-selection-flow.md)
and [ShopSellWidget local behavior](shop-sell-widget-contract.md).

## Not established

- That name index 2, 3 and 4 are named quality grades.
- The server payout, or that the price supplied to `setPrice` equals
  `getSellPrice()`.
- The x87 precision mode in effect when the client evaluates this script.
- Any server rule that blocks a sale for a reason other than a zero price.
