# Recipe data sources and material checks

The recipe window shows the values passed to it. Its material, crystal,
license and facility checks compare those values with the player's inventory
and statuses. None of the `CraftRecipeWidget` methods described here reads
the client `recipe` sheet, whose single column is described in
`xivl-client-data:docs/recipe-sheet-columns.md`. The sheet search below found
no shipped script that names it.

## Related contracts

- [Requested items and recipe presentation](local-guildleve-supplies-contract.md#requested-items-and-recipe-presentation)
  owns the `setRecipeData` argument mapping and the script identities.
- [Craft start selection](craft-start-selection-contract.md) owns material
  slots, the candidate list and the returned decision.
- `xivl-decomp:docs/script/craft-recipe-selection.md` owns the confirm and
  decline route.

## Sheet search

The 2671 installed `.le.lpb` files were unwrapped to Lua 5.1 payloads. None
holds a string constant equal to `recipe`. This search does not cover a name
assembled at run time or a native reader.

## CraftRecipeWidget checks

Locators are decoded Lua 5.1 prototypes of
`widget/craftrecipewidget`, decoded SHA-256
`bfc755d93fc35be5136f545a0adeedf172f9e3e126274a4eedab8e4b4f5a241d`. A1 etc.
are arguments after self.

`init`, prototype `root/proto0`, takes two routes. With a nil A10 it calls
`setRecipeData(A1..A9)`. Otherwise it calls `setReadyItemData(A2..A9)`,
stores A1 as the target item and sets `work.mode` to 1. The nil route does not
write `work.mode`. Inference: it holds 0 there, the default of its `integer8`
declaration.

### Ready item route

`setReadyItemData`, `root/proto8`, adds each nonzero item ID to a material
line, merging equal IDs into one line with a count. For each line it compares
that count with `countMyItem`. A shortfall styles the owned count
`TBL_parameterMinus`. After the last line it calls
`setEnable("Button_Operate", ok)`, where `ok` is false if any line is short.
The required counts come from the supplied argument list, and the owned count
matches catalog ID only.

The Details button switches `work.mode` to 2 and shows the detail view. A
second press shows the material list again and sets `work.mode` to 1.

### Detail route

`setRecipeData`, `root/proto11`, receives the two crystal ID and count pairs
(A3/A4 and A5/A6), the license item (A7), the required facility value (A8)
and the current facility value (A9). A zero A7 or A8 hides that line. The
crystal block is hidden when both crystal IDs are nil or both are zero.

| Check | Inputs | Effect in this method |
| --- | --- | --- |
| Crystal count | Owned count of crystal A3 or A5 against required count A4 or A6. `countCrystalInPackage` takes the first matching entry in package 100 | Text style `TBL_parameterMinus` when short, `TBL_parameterPlus` otherwise |
| License | A7 against `checkLicense`, which looks for the item in package 101 | Icon 541 when found, 837 otherwise |
| Facility | Current value A9 and required value A8 | Icon 541 when accepted, 837 otherwise |

`setRecipeData` does not call `setEnable` on `Button_Operate`. A crystal,
license or facility failure is therefore shown but does not change that
button's state in this method.

`processUICommandOperate`, `root/proto3`, handles `Button_Operate`. It returns
early unless `work.chosenOperation` is -1 and a parent widget exists. When
`work.mode` is 0 it writes operation 1 and passes it to the parent. Otherwise
it copies the material lines into the parent's slots through
`setRecipeToSlot` and closes. Neither path tests materials, crystals, license
or facility again.

`countMyItem`, `root/proto5`, reads package 1 through
`getCraftableItemData`. That helper reports nothing for an equipped item and
counts a non-stackable item as 1.

### Facility values

The method looks for a player status from 230002 through 230009. It calls
`isValidFacility(A9, A8)` only when it finds one, and shows icon 837 otherwise.
The status number is not passed to the comparison. The repair widget uses the
same status range, described in
[its contract](craft-repair-widget-contract.md).

`CharaBaseClass.isValidFacility` is a script method in
`chara/charabaseclass_event`, decoded SHA-256
`5d5b10d8f36b08c01894d101679e19dc150af33d6b18b1a84ea5f29e5ac468af`. It
returns false unless both values are from 10001 through 10024. It splits each
value minus 10001 by 3. The quotient plus 29 is a group and the remainder
plus 1 is a rank. It returns true when the groups are equal and the current
rank is at least the required rank.

The current value comes from the start widget. `CraftJudge.start` passes its
A3 through the desktop connector to `CraftStartWidget.setInitialData`, which
stores a positive value in `work.facility`. `CraftStartWidget.updateBuffInfo`
writes 0 there when no status in the range above is present. The
[start selection contract](craft-start-selection-contract.md) owns that route.

## Fields absent from the recipe arguments

The `setRecipeData` arguments carry no separate craft class, craft level or
high quality field. A2 is stored as a stack count only when `work.mode` is 0.

Inference: the eight facility groups, numbered 29 through 36, line up with the
crafting class IDs, so A8 may carry a class requirement. The method only
compares the groups of the two values.

## Not established

- Server validation of materials, crystals, license, facility, class or level.
- Whether another script or native path blocks confirmation after one of the
  detail route checks fails.
- How the server chooses the facility value it supplies.
- Any recipe lookup performed by native code under an unrecovered name.
