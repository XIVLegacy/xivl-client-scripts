# Aetheryte teleport and map inputs

This page separates the aetheryte values that retail 1.23b scripts hold
themselves from the values they receive. The teleport-command widget and its
result codes are in
[Aetheryte list widget contract](aetheryte-list-widget-contract.md). Sheet
columns are in `xivl-client-data:docs/aetheryte-sheet-columns.md`, and native
code is in
`xivl-decomp:docs/resource/native-aetheryte-list-consumers.md`.

## Summary

| Value | Teleport command path | Scripts that read local state |
| --- | --- | --- |
| Destination ids | Fixed in `eventAetheryte` for region selectors 1-5, supplied for selector 6 | Fixed id ranges per region |
| Unlock state | Reflected only in the supplied costs or ids | `getAchieveAetheryte(id)` work bits |
| Anima cost | Supplied | `AetheryteListWidget` computes 4 or 6 |
| Current anima | Supplied to the region view | Not shown by the script widget |
| Display name | `aetheryte` column 0 through text 211 | The same |

"Supplied" means a method operand. That the server produces it is INFERRED
from the event-method route. The scripts do not contain the producer.

## Fixed ids in eventAetheryte

`TeleportCommand.eventAetheryte` (`root/proto3`) maps a region selector and a
one-based slot to an id:

| Selector | Ids by slot |
| ---: | --- |
| 1 | `1280001`-`1280006` |
| 2 | `1280092`-`1280096` |
| 3 | `1280061`-`1280066` |
| 4 | `1280031`-`1280036` |
| 5 | `1280121`-`1280122` |
| 6 | Three supplied ids |

The slot compaction and the returned value are described in
[Destination-slot restoration](aetheryte-list-widget-contract.md#destination-slot-restoration).

## Unlock bits

`getAchieveAetheryte(id)` reads element `id - 1280000` of
`event_achieve_aetheryte`, a 512-entry boolean work array. It is reached as
`work` in `chara/player/player_work.lua` and as `playerWork` in
`chara/player/playerbaseclass_work.lua`. Both player scripts declare the
update group `achieveAetheryte` over it.
`DesktopWidget.updateAchieveAetheryte(region, mode)` requests that group for
the id range of the region. The index convention is in
`xivl-decomp:docs/net/aetheryte-achievement-index.md`.

`DesktopWidget.getAchieveAetheryteID(region, mode)` (`root/proto394`) returns
the first and last id of a range. `convertRegionID` (`root/proto393`) first
maps 202, 203, 204 and 205 to 101, 102, 103 and 104 and passes other values
through.

| Region | First id | Last id, mode true | Last id, other mode |
| ---: | ---: | ---: | ---: |
| 101 | `1280001` | `1280006` | `1280023` |
| 102 | `1280091` | `1280096` | `1280116` |
| 103 | `1280061` | `1280066` | `1280087` |
| 104 | `1280031` | `1280036` | `1280056` |
| 105 | `1280121` | `1280122` | `1280125` |

The script has no branch for another region value.

## The AetheryteListWidget that is not the ask widget

`widget/aetherytelistwidget.lua` defines a `WidgetBaseClass` widget with the
same class name as `widget/ask/aetherytelistwidget.lua`. Its flow differs:

1. `createRegionList` adds rows for regions 101-105. There is no favored
   destination row.
2. Choosing a region (`processUICommandDefault`, `root/proto3`) calls
   `updateAchieveAetheryte(region, true)`. Exactly true stores the region,
   and any other result opens the failure widget with text 10303.
3. `update` calls `createAetheryteList` (`root/proto6`) while a region is
   stored.
4. The list takes the mode-true range and adds each id whose work bit is
   exactly true, named with text 211.
5. Every row carries cost 4. The cost is 6 when the converted region of the
   player's current area differs from the chosen region. An empty list gets
   one row with id 0, cost 0 and text 10304.
6. Choosing a nonzero destination calls
   `DesktopWidget.executePlayerTelepo(id)`, which runs player command 24220
   with the id. Exactly true closes the widget.

The script performs no anima comparison or debit.

No script in the decoded corpus opens `AetheryteListWidget` without the
`Ask/` path. A native opener is not excluded. Retail use of this widget, and
whether 4 and 6 match any charge, are not established. These numbers must not
be taken as the retail anima table.

## Map window

`MapNavigationWidget` calls `getAchieveAetheryteID(region, false)` and loads
`aetheryte_2Dmap` rows for that range. It lists one entry per positive cell of
columns 17-20 and shows an entry only when the player's work bit for its
aetheryte id is exactly true. See
[Map navigation widget contract](map-navigation-widget-contract.md) and
[content director UI contracts](content-director-ui-contracts.md#map-navigation-widget).
No cost is involved. This path does not read the `aetheryte` sheet hierarchy.

## Guildleve area selection

`Ask/GuildleveAreaOrderWidget` with a false passive flag titles its columns
with texts 6102 and 6103 and formats each row value with texts 211 and 6107.
Those texts resolve the value as an `aetheryte` row id and print its place
name and column 14. `DesktopWidget.askGuildleveSelectPackNumber` supplies
the values from the publisher's `getPreGuildlevePackId(i)`.

`PopulaceGuildlevePublisher.getPreGuildlevePackId(i)` returns column 0 of
`guildlevePack` row `work.startPack - 1 + i`, or nil when that key is above
`work.endPack`. The nonzero values of that column are `aetheryte` row ids
(`xivl-client-data:docs/aetheryte-sheet-columns.md`). The passive publisher
returns class ids from a literal array instead, as in the
[local publisher contract](local-guildleve-publisher-contract.md).

## Related state that is not this list

- `guildleveWork.aetheryteLocation` is an `integer8` initializer argument, not
  an aetheryte row id. See
  [guildleve initializer arguments](guildleve-initializer-arguments.md).
- The favored-destination slots used by camp NPCs are method operands. See
  [camp favored destination](camp-favored-destination-client-contract.md) and
  [camp replacement choice](camp-replacement-choice-flow.md). No script in the
  corpus names the `favoriteAetheryte` or `latest_aetheryte` work fields that
  appear in the native work registry
  (`xivl-decomp:docs/net/wire-protocol.md`).

## Source identity

Extraction `2012.09.19.0001`. Identities of the decoded payloads are pinned in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json). Hashes
are SHA-256.

| Script under `lua/scripts/` | Decoded bytes | Decoded payload |
| --- | ---: | --- |
| `widget/aetherytelistwidget.lua` | 4178 | `95fcb381e1b9a7019a6be3920de4380c35bf7d2a7e28db8f8c1edd3ae199e362` |
| `widget/desktopwidget_connector.lua` | 213474 | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `widget/mapnavigationwidget.lua` | 15727 | `21cc7f2f9c6e2a56e02620e18748fa9dd70bf02dab6a889fd6083826d60528c2` |
| `widget/ask/guildleveareaorderwidget.lua` | 1867 | `a281ce05244a3cc47dfb63ddf1738d0358c418c301b106c2ae746a53a8e1a442` |
| `command/system/teleportcommand.lua` | 3541 | `9023d10f0b1d0cc8ba7ed9c5df2bf1099f06852e5ee7b631b6dbce1a4456db36` |
| `chara/npc/populace/populaceguildlevepublisher.lua` | 9102 | `fb2f2cf01f6de72c526f0c21af88d4cec35b82b1dc78c1b0a82f07a66c9e1b75` |

The non-ask widget, the connector methods and `eventAetheryte` were checked on
`unluac --disassemble` output. Prototype indices are zero-based. Other
statements are read from the unluac rendering.
