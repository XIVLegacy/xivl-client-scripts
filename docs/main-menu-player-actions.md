# Main Menu player actions

The standard Main Menu builds target-dependent Check and Trade Offer rows in
its existing `SystemMenu` data source. The ordinary player target-decide
script path instead requests the existing ActionMenuWidget. These are
different presentation paths. The selected scripts do not establish a
separate player context popup opened by Confirm.

## Source identity and method

The inputs are from FINAL FANTASY XIV build `2012.09.19.0001`. Paths below
are relative to `client/script`. PCs are zero-based Lua 5.1 instructions,
and byte offsets address the decoded chunk, not the LPB wrapper.

| Script and LPB | LPB bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `widget/desktopwidget_connector`, `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | 213487 / `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` | 213474 / `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `widget/mainmenuwidget`, `n1635q/x91wx5wpn1635q.le.lpb` | 19491 / `c0e1782a3ca183fcaa520a16320946f62d3fc861c74978cde19ea20fcd064b0a` | 19478 / `185d856d406d46ba7416444ddc2212b68036f7d56d0ee62148be2567630c90b2` |

`tools/retail_script.py` decodes the LPBs and the pinned unluac JAR
reproduces the canonical decompiles in [the corpus manifest](../manifests/scripts.json).
Their normalized SHA-256 values are respectively
`9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01`
and `7dfd161c2852a56fd598f47469cc2d7597ba9f0e4b228555a09274674b2b4e41`.
The Lua reader in `tools/build_quest_contracts.py` independently supplies
the prototype, operand and call locators below. STATIC describes original
bytecode. Native observations are linked to their owning evidence pages.
No original client was executed.

## Confirm and the action bar

STATIC. Connector `_onTargetDecided`, `root/proto60`, first checks tutorial
lock 3. Its cursor-1 other-actor arm requires a nonnil actor different from
the local player and a falsy user-control lock. After the retainer bazaar,
place-driven and talk branches have not returned, PC 121 at `0xB88D`
calls `updateActionMenuWidget(false,true)`. The talk predicate rejects a
player target. The [target-decide arm](talk-command-client-contract.md#target-decided-arm)
and [decided sound](desktop-target-command-sounds.md#callers) own those gates.

`updateActionMenuWidget`, `root/proto168`, reads static widget 7 at PC 2,
`0x17019`. Its first argument false requests enabled-state refresh without
the true-only ready-command and action-slot rebuild. Its nonnil second
argument can update decided status, show the widget and request focus,
subject to its sub-target, configuration and macro conditions. The widget
is [ActionMenuWidget](action-menu-shortcut-action-route.md#static-widget-7),
and the decided flag's [cursor-image effect](desktop-target-cursor-image-values.md#image-values)
is separate from a list of player actions.

The complete selected prototypes contain no separate context-list creation
request. This is a bounded statement about these script methods, not an
absence claim for all native handlers or indirect callbacks. The native
[target handler](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/net/target-command-handler.md#tail-every-mode)
can call the decide routine at `0x0056609B` for MoveFocus 9 with a current
target. Earlier Enter bindings, handled state and actual focus still
qualify physical Confirm delivery.

## Target refresh and list ownership

STATIC. Connector `afterTargetChanged`, `root/proto49`, calls
`updateMainMenuWidget` at PCs 38/44, decoded `0xA98D/0xA9A5`, in its
main-target refresh branches. The helper, `root/proto170`, requests ready
command refresh, then static widget 1's `update` at PC 8, `0x1733A`, and
static widget 15's update at PC 13. It makes no Show request.

MainMenu `update`, `root/proto7` PC 1 at `0x1E0B`, calls
`updateMainMenu`. That method, `root/proto15`, resets the system row count,
calls `updateMainMenuCommand`, `updateReadyCommand` and
`updateSystemCommand` in that order at PCs 24/26/28, then updates
`SystemMenu` at PC 95, `0x35BB`. Its grid reveal and index-0 focus request
are the existing [Main Menu refresh contract](confirm-prompt-client-contracts.md#raise-row-in-mainmenu).
Refresh is distinct from opening the Main Menu.

The installed maker `SystemMenu` has XPath `/System` and supplies
`ListBox_SystemMenu` inside `Grid_SystemMenu`. Its selected row consumes
`Help`, `SystemEnable`, `SystemIcon` and `SystemName`.
[Form and binding identity](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/resource/sqwt-xpath-data-sources.md#mainmenuwidget).
The [ordinary Main Menu opener](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/script/main-menu-command-route.md#desktop-branch)
is a separate script route to static widget 1.

## Player predicates

STATIC. Connector `isTargetOtherPlayer`, `root/proto262`, reads
`getMainTargetCharacter` at PC 1, `0x1DC39`, and returns the
`isOtherPlayer` call at PC 4, `0x1DC45`. The main-target getter is
`root/proto30`, whose PC 2 at `0x9048` calls `_getTargetCharacter(1)`.

`isOtherPlayer`, `root/proto267`, returns false for a nil supplied actor,
a nil `checkActor` result, `actor:isPlayer()` equal to false, or equality
with `worldMaster:_getMyPlayer()`. Otherwise it returns true.
The relevant calls are PCs 5/11/18, `0x1E126/0x1E13E/0x1E15A`.
`checkActor`, `root/proto6`, rejects nil and `_isAlive()` equal to false.
Object validity here is distinct from gameplay living state.

`isTargetTradeOffer`, `root/proto263`, reads the main target at PC 1,
`0x1DCAC`, and calls `isOtherPlayer` at PC 4, `0x1DCB8`. An exact false
result returns false. It then reads MyPlayer at PC 11 and rejects a truthy
`isActiveMode()` at PC 13, `0x1DCDC`, or a truthy
`hasRelationGroup(50002)` at PC 20, `0x1DCF8`. Otherwise it returns true.
The omitted group subject tests existence of the local player's relation
group, rather than membership of the target.
[Group existence and membership](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/nameplate-group-native-contract.md#client-group-roles-and-membership-guards).

These are script predicates, not unresolved native functions with the same
names. Native input availability still matters. The
[_getTargetCharacter contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/target-cursor-native-contract.md#fresh-cursor-and-the-target-result)
returns nil for an empty cursor or an unavailable control and qualifies its
control-byte test. The [_getMyPlayer binding](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/boot-native-call-contract.md#contracts)
does not by itself prove continuity of the current world context.
PlayerBaseClass's constant true `isPlayer` and the distinct active-mode
state reads have their own
[actor-class](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/actor/actor-friend-enemy-classification.md#allied-fighters-players-and-party-members)
and [active-mode contracts](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/net/target-lock-decide-senders.md#the-state-gate).
An authenticated current player/control and current native getter values
are required. A rendered peer alone does not supply them.

## Check and Trade Offer rows

STATIC. MainMenu `updateSystemCommand`, `root/proto12`, requests these rows
in order after its preceding conditional command rows:

| Predicate call PC / offset | Admitted builder call PC / offset | Command | Text selector | Icon |
| --- | --- | ---: | ---: | ---: |
| `isTargetOtherPlayer`, 235 / `0x2A09` | 244 / `0x2A2D` | 24238 | 1104 | 452 |
| `isTargetTradeOffer`, 247 / `0x2A39` | 256 / `0x2A5D` | 24217 | 1104 | 452 |

`addSystemCommand`, `root/proto17`, returns false when the current count
is at least 15, before its append requests. Otherwise it increments the
count and addresses row `count-1`. Both calls above omit info and subtarget
arguments. These are row requests, not command-execution admission.

| Builder request | PC / decoded offset | Value for these two calls |
| --- | --- | --- |
| `setListText` for `SystemName` | 24 / `0x4054` | UI selector 1104 with the command ID as its argument when info is nil |
| `Help` | 174 / `0x42AC` | 74614 for Check, 74606 for Trade Offer |
| `SystemIcon` | 180 / `0x42C4` | 452 |
| `SystemEnable` | 186 / `0x42DC` | Literal text `True` |
| `SystemCommandID` | 192 / `0x42F4` | 24238 or 24217 |
| `SystemCommandInfo` | 200 / `0x4314` | Written only when the supplied info is nonnil |
| `SystemSubTarget` | 210 / `0x433C` | Default 100 |
| Row visibility request | 215 / `0x4350` | Boolean true through `setListPropertyVisibility` |

The command comparisons selecting the Help values are at PCs 115/69,
`0x41C0/0x4108`, with their selected literals at PCs 117/71.
The omitted info does not explicitly clear a reused row's
`SystemCommandInfo`. Its actual readback is a separate retained-data input.
The list's update, available capacity and preceding rows determine the
published rows and indexes. No fixed Check or Trade Offer row index follows.

## Delivered selection and action boundary

STATIC. On its `ListBox_SystemMenu` arm, MainMenu
`processUICommandSelectionChanged`, `root/proto1`, calls `hide` at PC 213,
`0x11CA`. It then reads the supplied row's `SystemCommandID`,
`SystemCommandInfo` and `SystemSubTarget`, in that order, at PCs
218/223/228, `0x11DE/0x11F2/0x1206`, before calling `executeCommand`
at PC 233, `0x121A`, with those three results. These are separate current
reads, not a frozen target or row snapshot. Physical hit, key selection,
callback admission and current data-source identity remain conditions.
[Selected event and native route](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/script/main-menu-command-route.md#selection).

For Check, `executeCommand`, `root/proto16` PC 199 at `0x3B2D`, calls
`DesktopWidget.executePlayerCheck`. That helper re-reads its main target,
requires `isOtherPlayer`, and requests `PcProfileWidget` with that actor.
The profile's request and presentation limits are in
[Examine equipment](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/script/examine-equipment.md#open-and-request).

Trade Offer reaches the generic system-command fallback at PC 240,
`0x3BD1`, passing command ID and the row's info. The Desktop helper's
[current-target operands](player-trade-lifecycle.md#ordinary-offer-target-operands)
are re-read at execution. A nonnil info occupies the helper's first
optional command position. The row predicate used cursor 1, while the
execution helper uses the current cursor. Their equality and read stability
are not established by the row. Command `canCommand`, native descriptor,
request delivery and server response retain their separate gates.

Outgoing 24217 is distinct from incoming confirmation 24305. The latter
has its own CommonAsk branch. These two row paths establish no local
Trade Offer confirmation popup and no completed trade.

## Supported boundary and reproduction

The closed presentation contract is the existing Main Menu's current
target-dependent rows, using the shipped predicates, builder and selected
list. Displaying those rows does not require inventing a player context
popup. Selection has the script continuations above, with current native
inputs and independently admitted destination or command execution.
The physical Confirm opener of any separate context list remains UNKNOWN.

Reproduce from the two authenticated LPBs with `tools/retail_script.py`
and the pinned `tools/vendor/unluac/unluac_2025_12_23.jar`. Compare the
normalized outputs to the manifest, then use `ChunkReader` and
`instruction` in `tools/build_quest_contracts.py` to inspect the named
prototypes, jumps, literals and fixed call widths. Connector root
assignments bind `afterTargetChanged`, `_onTargetDecided`,
`updateActionMenuWidget` and `updateMainMenuWidget` at PCs
149/182/506/512, decoded `0x274/0x2F8/0x808/0x820`.
Assignments at PCs 796/800/816, `0xC90/0xCA0/0xCE0`, bind the three player
predicates. Keep decoded chunks and decompiler bodies outside publication.
