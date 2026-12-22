# HarvestJudge message, range and turn calls

This page records the `HarvestJudge` methods outside the open, ask, update and
close routes: the in-gauge message, the range update, the turn toward a target
and the target release. It also records `HarvestMessageWidget`.

The [gathering overview](gathering-marker-fishing-ui.md) covers the other Judge
calls. The [Mining](mining-input-widget-contract.md),
[Felling](felling-input-widget-contract.md) and
[Fishing](fishing-input-flow-contract.md) contracts cover the input widgets
these calls reach.

## Evidence identity

| Artifact | SHA-256 |
|---|---|
| `lua/scripts/judge/harvest/harvestjudge.lua` | `E097DE09274574430D14FCAFE02CE520CCA1BA14CCF8CC42C57413D5CD9CA814` |
| `lua/scripts/widget/harvestmessagewidget.lua` | `765FB225BABDD12A8E74B790209680AE3220C2080B3A3EA0887AFFCF7BD538E7` |
| `lua/scripts/widget/ask/mininginputwidget.lua` | `AEE357DEC2F3257C36A83B0C879E4561A56A03180459EFF7A8435875EB2D6B83` |
| `lua/scripts/widget/ask/fellinginputwidget.lua` | `4A2AEBEDCF71F0FA37386490ED91AA6369FB0F18031F1A395BCD854579C86B81` |
| `lua/scripts/widget/ask/fishinginputwidget.lua` | `89C780D8F680438B58BB920257303BDCD5366AC211BAAA7DA573B5FAEE3FC14A` |
| `xivl-client-data:csv/harvestJudge.csv` | `FC4401C44D89C0E0D83EB391798B146856EC3FFBB691DF33916683C3260F6241` |

Scripts are pinned by `manifests/scripts.json`. Formal operands below are
numbered after `self`, so `A1` is the actor tested with `isPlayer`.

## textInputWidget

`textInputWidget(A1,A2,A3,A4,A5,A6,A7,A8,A9)`, `harvestjudge.lua:268-332`.

1. If `A5` is nil and `A9` is not equal to 0, `A5` becomes 64 and `A6`
   becomes `A9`. A nil `A9` also passes this test. It runs before the player
   test.
2. For a player, command `A3` selects the open Mining (22002), Felling (22003)
   or Fishing (22004) widget by window name.
3. When that widget exists and `A5` is 25, the Judge calls
   `A1:_createVirtualItem(A6,1,1)` and takes the item icon. Otherwise the icon
   operand is nil.
4. It calls `orderHarvestOwnerMessageDisplay(A4,A5,A6,A7,A8,icon)`.

The method returns false on every path that completes. The widget method
forwards to `setTextByOwner` when both `A4` and `A5` are nonnil, and hides
`Grid_HarvestMessage` otherwise (for example
`mininginputwidget.lua`, `orderHarvestOwnerMessageDisplay`). The Fishing
version also calls `displayBait` first.

`A5` is the text row and `A4` its text owner. In `harvestJudge.csv`, English
column 1, row 25 is an item-obtained line and row 64 reports that a formatted
command takes effect. Reading the values 25 and 64 as rows of this sheet
assumes that `A4` selects the `harvestJudge` bank, which is an inference.

## rangeInputWidget

`rangeInputWidget(A1,A2,A3,A4,A5,A6,A7)`, `harvestjudge.lua:335-380`,
selects the widget by the same three commands. When the widget exists it calls
`orderSweetSpotDisplay(A4,A5,A6,A7)` on it and returns false.

The three input widgets define `orderSweetspotDisplay`, with a lowercase `s`
in `spot` (`mininginputwidget.lua:1028-1055`, and the same method name in the
Felling and Fishing scripts). No decoded script defines
`orderSweetSpotDisplay`, and a case-insensitive search of `ffxivgame.exe` for
`SweetSpot` returns no string (zword `find_string`, SHA-256
`9341F2B4567440B310A4D494F5CC5599CA334BA51C8042247317FF466492F2E9`).

Lua field names are case sensitive. The inference is that this route looks up
a nil method and raises an error when a matching widget is open. Under that
reading, the Judge does not deliver sweet-spot bounds to the gauge.

## turnToTarget

`turnToTarget(A1,A2,A3,A4)`, `harvestjudge.lua:40-66`, has no player test.

1. It releases the Desktop main target character.
2. It reads `A1:_getDir()` and compares it with `A4`.
3. When the absolute difference is at least 0.2, it calls `A1:_turnDir(A4)`.
4. For command `A3` equal to 22006, 22007 or 22008 (Quarry, Harvest,
   Spearfish), it then calls `A1:_waitForTurning()`.

The wait sits inside the turn branch. The difference is not wrapped around a
full circle by the script.

`targetCancel(A1,A2)` (`:29-37`) only releases the main target character.

## HarvestMessageWidget

`init` clears a temporary work table and requests non-modal, non-draggable
behavior (`harvestmessagewidget.lua:11-30`). `setInitialData` and
`processUICommandEvent` are empty.

`displayMessage(A1,A2,A3)` (`:45-69`) acts on `TextBlock_Message`.

| `A1` | Behavior |
|---|---|
| nil | Sets an empty string |
| below 0 | Returns false with no text request |
| otherwise | Sets the text from `packTextParameter(A1,A2,A3)` |

No decoded script names this widget outside its own file, so its opener is not
visible in the Lua corpus.

## Not established

- The angle unit and sign used by `_getDir` and `_turnDir`.
- Whether any server sends `rangeInputWidget`, and what the client does after
  the failed call if it does.
- The creator of `HarvestMessageWidget`, if the shipped client creates it.
- Server rules for yield, range bounds or command effects.
