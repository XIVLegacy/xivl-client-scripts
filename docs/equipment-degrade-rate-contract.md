# Equipment degrade rate

`NormalItemBaseClass.getDegradeRate` returns the factor that item detail uses
to show reduced equipment values. This page records the factor and its client
consumers. It does not establish server combat, crafting or gathering
arithmetic.

## Evidence identity

The scripts belong to extraction `2012.09.19.0001`. Canonical Lua hashes are in
`manifests/scripts.json`.

| Script | Canonical Lua SHA-256 |
|---|---|
| `lua/scripts/item/normal/normalitembaseclass_common.lua` | `35A05383355D7205F58AD999710E5EAF92331C899C683873B823AEAD755645F0` |
| `lua/scripts/item/itembaseclass_common.lua` | `7620492917230C3E060ED84D3197BF164C234A3AB73E48A0939BC65107F6B7FA` |
| `lua/scripts/widget/desktopwidget_itemdetail.lua` | `B1E5066FEF70D5B7002ABCD0FCB5440348F3DB46062A8D2F23704957D2CC6DAD` |

## Factor

`getDegradeRate(actor)`, `normalitembaseclass_common.lua:733-805`:

```text
if not canEquipSimple(actor):  return 0
a = calculateLevelAdjust(actor:getStateMainSkillLevel(), itemData column 47)
c = getItemCompatibility(actor)
if c < 1:  c = 0.6
f = 1 - (2 - (a + c))
if f <= 0.1:  f = 0.1
elif f > 1:   f = 1
if getItemLifeMax() ~= 0 and getNormalItemLife() <= 0:  return 0
return f
```

Before rounding, `f` equals `a + c - 1`.

`getNormalItemLife` returns the smaller of the maximum life and the stored life.

### Zero from eligibility

`canEquipSimple` (`itembaseclass_common.lua:4626-4667`) returns
false in three cases:

1. `getItemCompatibility(actor)` is exactly 0.
2. `isConformTribe(actor)` is false.
3. itemData column 46 is 1 and `getSkillLevel` of the current main skill is
   below itemData column 47.

A column 46 value of 1 therefore gives factor 0 for an underlevelled actor, not
a graded penalty. The eligibility test reads `getSkillLevel`, while the level
factor reads `getStateMainSkillLevel`.

### Compatibility

The compatibility value is a compatibility sheet cell divided by 100. See
[Item compatibility eligibility](item-equipment-compatibility.md). The observed
cells are 0, 1, 10, 45, 60, 80 and 100. Zero fails eligibility. Every other
value below 100 is replaced by the same 0.6, so 1 and 80 give the same factor.

### Level factor

`calculateLevelAdjust` (`normalitembaseclass_common.lua:182-244`) is tabulated
in [Equipment parameter formulas](equipment-parameter-formulas.md). The band
is chosen by item level. The gap is item level minus actor level, capped at 7.

### Combined values

These are exact decimal values of `f` for an intact, eligible item. Full means
compatibility 1. Reduced means a nonzero compatibility below 1.

| Item level | Compatibility | Gap 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 or more |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 31 or higher | Full | 1 | 0.7 | 0.6 | 0.5 | 0.4 | 0.3 | 0.2 | 0.1 |
| 31 or higher | Reduced | 0.6 | 0.3 | 0.2 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 |
| 11 to 30 | Full | 1 | 0.9 | 0.8 | 0.7 | 0.6 | 0.5 | 0.4 | 0.3 |
| 11 to 30 | Reduced | 0.6 | 0.5 | 0.4 | 0.3 | 0.2 | 0.1 | 0.1 | 0.1 |
| 10 or lower | Full | 1 | 0.9 | 0.85 | 0.8 | 0.75 | 0.7 | 0.6 | 0.5 |
| 10 or lower | Reduced | 0.6 | 0.5 | 0.45 | 0.4 | 0.35 | 0.3 | 0.2 | 0.1 |

### Condition

A broken item, with nonzero maximum life and life 0 or less, returns 0. Above
zero, condition does not scale the factor.

The same function also sets a local state from the ratio of life to maximum
life: 0 above 0.1, 1 above 0 and up to 0.1, and 2 at 0 or below. The recovered
function returns only the factor, so this state has no recovered consumer.

## Item detail

### Percent property

In the equipment branch of `DesktopWidget.setItemToXml`, the list property
`degradeRate` is `floor(factor * 100)` for the local player
(`desktopwidget_itemdetail.lua:2255-2290`). `DesktopWidget.getDegradeRate`
calls the item when an item object exists, and otherwise returns the property
divided by 100 (`:5533-5557`).

### Which details are degraded

`setItemDetailEquip` computes the factor only for an equipped item that is not
fishing bait (`:8225-8275`). Its argument 10 being truthy skips the computation
and leaves the factor at 1. The degraded display is requested when the factor
differs from 1. The decompiled branch excludes the case where life is not 0 and
the factor is 0, so an ineligible but unbroken item does not request it.

### Which values are scaled

The value cells of `setItemDetailDegradeEquipItem` keep the unscaled values.
When the degraded display is requested, the function reads `getItemBonus1`
again, multiplies its three primary values by the factor (`:9719-9728`) and
uses the products for the difference cells:

| Item branch | First value | Second value | Third value |
|---|---|---|---|
| Shield | `getShieldRate` | `getShieldDefence` | none |
| Ammunition weapon | `getWeaponDamagePower` | none | none |
| Other battle weapon | `getWeaponDamagePower` | interval | ammunition virtual damage |
| Craft weapon | `getWeaponCraftProcessing` | `getWeaponCraftMagicProcessing` | `getWeaponCraftProcessControl` |
| Harvest weapon | `getWeaponHarvestPotency` | `getWeaponHarvestLimit` | `getWeaponHarvestRate` |
| Armor or accessory | `getArmorDefence` | none | none |

The difference cell shows `value - ceil(value * factor)` with a minus sign
(`setItemBonusDiffDegrade`, `:6468-6546`). The difference cell is hidden for the
interval (parameter 15060) and for ammunition virtual damage (parameter 10105).
A difference is drawn only when the parameter is present and the scaled value
differs from the unscaled one.

The function passes the factor to no other bonus group. While the degraded
display is requested it draws the rows `Label_ItemBonus5_1` through
`Label_ItemBonus5_32` at opacity 0.5.

## Floating-point boundaries

The number formatting routine at VA `0x00DDE900` in `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`) loads an
8-byte double from a value with type tag 3 (VA `0x00DDE931`) and formats it
with `%.14g` (VA `0x00DDE93D`, zword). The inference is that Lua numbers in
this client are doubles.

Evaluating the recovered expression order in double precision makes
`floor(f * 100)` one lower than the decimal value in these cases:

| Item level | Compatibility | Gaps affected |
|---|---|---|
| 31 or higher | Full | 4, 6 |
| 31 or higher | Reduced | 1, 2 |
| 11 to 30 | Full | 1, 6 |
| 11 to 30 | Reduced | 2, 3, 4 |
| 10 or lower | Full | 1 |
| 10 or lower | Reduced | 2, 3, 5, 6 |

For example, gap 1 with full compatibility at item level 30 or lower gives 89
rather than 90. Single-precision rounding changes the affected set.

## Not established

- The x87 precision mode in effect during script execution, and therefore the
  displayed percent in the boundary cases.
- Any server use of this factor, including which live statistics it scales.
- The meaning of `setItemDetailEquip` argument 10.
- A consumer of the three-value condition state.
- That the decompiled empty branch in the degraded-display test matches the
  bytecode.
