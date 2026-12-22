# Inventory operation command gates

This page covers six static system commands with inventory operation class
names, IDs 24221 to 24226. It records the `canFire` rule of each, the argument
order of five desktop helpers and the Lua tests that refuse before a send.
All of it is STATIC Lua. None of it is a server admission rule or a recovered
wire layout.

The Move, Transfer and Waste leaf rules and their request representation are
owned by the
[loot item UI contract](loot-item-ui-contract.md#command-classes-and-eligibility).
The bag discard route, including its button states and confirmation, is owned
by the
[item sub menu and discard flow](item-sub-menu-and-discard-flow.md#discard-confirmation-gating).

## Commands

`xivl-client-data:manifests/staticactor_class_paths.json` maps the IDs to
classes under `/Command/System/`. Column 29 is from the `command.csv` identity
pinned by `xivl-client-data:manifests/tables.json`.

| ID | Class | `command.csv` column 29 | Desktop helper | Lua caller of the helper |
| ---: | --- | ---: | --- | --- |
| 24221 | `ItemStuffCommand` | -1 | `executePlayerItemStuff` | none found |
| 24222 | `ItemArrangementCommand` | -1 | none found | not applicable |
| 24223 | `ItemMovePackageCommand` | -1 | `executePlayerItemMovePackage` | `ItemListWidget`, `ItemShareWidget` |
| 24224 | `ItemSplitCommand` | -1 | `executePlayerItemSplit` | none found |
| 24225 | `ItemTransferCommand` | 4 | `executePlayerItemTransfer` | `ItemShareWidget` |
| 24226 | `ItemWasteCommand` | -1 | `executePlayerItemWaste` | `ItemEditWidget`, `ItemShareWidget` |

"None found" is the result of a text search of the reproduced scripts for the
helper names and the literal IDs. It does not exclude a computed ID, a
computed method name, markup or a native sender.

The [sort choice route](item-sub-menu-and-discard-flow.md#sort-choice-route)
requests no `executePlayer` helper, so the list's sort button is not a sender
of 24222.

## Leaf rules

Each class derives from `SystemCommandBaseClass`, whose `isEnabled` returns
true. In the table, P1 is the issuing actor and P2 to P4 are the first three
values after the command object.

| Command | `canFire` returns false when, in order | Otherwise |
| --- | --- | --- |
| Split 24224 (item P2, count P3, package P4) | `P1:isPlayer()` falsey, `P1:isMyPlayer()` falsey, `P1:_hasItemPackage(P4)` equals false, `P2:_isAlive()` equals false, `P2:_getPackage()` differs from P4, P3 `< 1`, P3 `>= P2:_countStack()` | true |
| Arrangement 24222 | never | true |
| Stuff 24221 | never | true |

The Split count rule is therefore `1 <= count < stack`. A whole-stack split
is refused. The leaf has no integer test, so the comparisons alone admit a
non-integral count inside that range.

Arrangement and Stuff read no argument. They add no owner, package or item
test.

### What no leaf tests

None of the six `canFire` methods reads an equipped, locked, dealing,
attached, exclusive or rare state of the item. None reads destination capacity
or free space, or merge compatibility. Only Transfer reads a target actor, and
it tests that actor only with `_isAlive`.

## Argument order

Each helper resolves the item with `getItem(myPlayer, package, slot)` and
passes the values below to `executePlayerCommandLocal`.

| Helper and its parameters | Command and the values after it |
| --- | --- |
| `executePlayerItemMovePackage(source, slot, destination, count)` | `24223, item, destination, source, nil, nil, count` |
| `executePlayerItemSplit(package, slot, count)` | `24224, item, count, package` |
| `executePlayerItemTransfer(source, slot, member, destination)` | `24225, item, destination, source, nil, targetActor` |
| `executePlayerItemWaste(package, slot)` | `24226, item, package` |
| `executePlayerItemStuff(package, slot)` | `24221, item` |

The Transfer parameter named `destination` here is INFERRED from its position,
which matches Move. The leaf does not read it, and the one caller passes 5 for
both source and destination.

## Refusals before a send

### Item resolution

`getItem` returns nil when any of these holds, and each helper then returns
false without a command:

- `checkActor` returns nil for the owner or for the resolved item.
- `_hasItemPackage(package)` equals false.
- The slot is `< 1` or above `_getItemPackageCapacity(package)`.

The item is read with `_getExtendedTemporaryItem`. The native bindings are
outside this page. The package layer is described in
`xivl-decomp:docs/script/item-package-client-model.md`.

### Per helper

| Helper | Added refusal |
| --- | --- |
| Split | Returns false when count is above `item:_countStack()`. A count equal to the stack, or below 1, passes this test and is left to the leaf. |
| Transfer | Member 0 selects `getCurrentTargetCharacter()`, any other value `getPartyMemberActor(member)`. A nil target returns false. |
| Move, Waste, Stuff | none |

No helper tests equipped, dealing, exclusive or rare state.

### Shared dispatch

`DesktopWidget.executeCommand` returns false when `checkActor(issuer)` is nil
or when a non-nil target actor's `_isAlive()` equals false. When
`issuer:isPlayer()` is true it also returns false when `getSystemCommand(id)`
returns nil. The lookup rule is stated in the
[player trade lifecycle](player-trade-lifecycle.md).

`DesktopWidget.command` then calls the player's `canCommand` with the command
object and all following values, and returns false on an exact false result.
Otherwise it calls the player's `command`, which calls `canCommand` again and
submits only on an exact true. `PlayerBaseClass.canCommand` calls the command's
`canFire`, so the leaf rules above apply to these helper sends. The burst
blocker that precedes it is described under
[local refusals](action-menu-shortcut-action-route.md#local-refusals). The
native `_canExecuteCommand` test that applies to Transfer is described under
[command identity and route](bazaar-retainer-client-contracts.md#command-identity-and-route).

## Widget paths

### Loot share widget

`ItemShareWidget.processUICommandEvent` handles `UILuaCommands.Operate` only
while `work.editWidgetMode` is 0. It closes without a command when package 5's
free space equals its capacity or when a present parent returns a nil share
item. The slot is that share item. The item list's `getShareItem` returns 0
while `work.editWidgetOpen` is 4, otherwise the chosen item when the chosen
package is 5 and -1 when it is not.

The `Button_List` and `Button_Leave` arms send nothing for slot 0. They close
without a command for a negative slot or a nil `_getItem(5, slot)`. The
`Button_Breakup` arm has no slot sign test and sends nothing for a nil item.

| Button | Condition | Helper call |
| --- | --- | --- |
| `Button_List` | `isPartyMemberActorMe(member)` is true | Move `(5, slot, item:getItemProperPackage(), stack)` |
| `Button_List` | otherwise | Transfer `(5, slot, member, 5)` |
| `Button_Leave` | proper package is non-nil | Move `(5, slot, properPackage, stack)` |
| `Button_Breakup` | item is non-nil | Waste `(5, slot)` |

`member` is the event's fourth argument. `stack` is `item:_countStack()`, so
these moves request the whole stack.

The `Button_Leave` arm returns without a command on a nil proper package. The
self arm of `Button_List` has no such test. The `Button_Breakup` arm reads no
item predicate and opens no `ItemEditWidget` confirmation before the Waste
helper.

### Item list widget

`operateGetDrop` sends the whole-stack Move from package 5 to the item's
proper package, with no test of that package value. `operateShareDrop` opens
the share widget only when the chosen package is 5.

The `Button_Trash` state for a bag item is set from `_isEquipping()`, as
tabled under
[sub menu button states](item-sub-menu-and-discard-flow.md#sub-menu-button-states).
The `openSubWidget` branches that set it read no dealing or attachment
predicate. This does not establish that a dealing item can be selected.

## What is not established

- Server admission, including stack limits, unique ownership, equipped or
  dealt items, destination capacity and party membership.
- The server effect of any of the six commands, and in particular what
  Arrangement and Stuff do.
- The argument order of Arrangement. No Lua sender was found.
- Native `_canExecuteCommand`, `_getPackage`, `_countStack` and
  `_hasItemPackage` behaviour.

## Evidence

- `lua/scripts/command/system/itemsplitcommand.lua:11-64`
- `lua/scripts/command/system/itemarrangementcommand.lua:11-17`
- `lua/scripts/command/system/itemstuffcommand.lua:11-17`
- `lua/scripts/command/system/systemcommandbaseclass.lua`, `isEnabled`
- `lua/scripts/widget/desktopwidget_connector.lua:13364-13544,14800-14965`
- `lua/scripts/chara/player/playerbaseclass.lua:1911-2024`
- `lua/scripts/widget/itemsharewidget.lua:133-400`
- `lua/scripts/widget/itemlistwidget.lua:4680-4750,5337-5940`, `getShareItem`
- `lua/scripts/widget/desktopwidget_connector.lua`, `isPartyMemberActorMe`
- `command.csv` physical lines 797-802, SHA-256
  `14548e379a6c4f76c10a4ac53866161ebf1622ce7f1e76a760e85f0577f38848`

The reproduced scripts are listed in `manifests/scripts.json`. The three LPB
resources below are classified `matched-script` in
`manifests/retail_lua_coverage.json`.

| Resource | LPB bytes / SHA-256 |
| --- | --- |
| `7vxx9w6/rlrq5x/1q5xruy1q7vxx9w6.le.lpb` (Split) | 573 / `57c1802396c163bcba71721e2f591c72f995536d959a4e90644016c23335cfd3` |
| `7vxx9w6/rlrq5x/1q5x9ss9w35x5wq7vxx9w6.le.lpb` (Arrangement) | 305 / `e4c7348cab47ef4ba301af4374c824b9fc2f3992d1becb8440e79630b8ca2299` |
| `7vxx9w6/rlrq5x/1q5xrqp447vxx9w6.le.lpb` (Stuff) | 299 / `603a884bc31847b1f28634706fb4323f480b977014c358eb7e3b504c05dc86e1` |
