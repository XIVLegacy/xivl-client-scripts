# NPC map-marker class overrides

[NPC map-marker selection](npc-map-marker-selection.md) records the branch in
`judge/depictionjudge.lua` that reads three `NpcBaseClass` methods. This page
lists the `chara/` classes that define their own version. Subclasses of a
listed class inherit it unless they are listed too. The defaults are visible,
marker type 6, and no marker range.

## Talk marker hidden

`isMapMarkerVisibleForTalkable` returns false in these classes.

| Directory under `chara/npc/` | Classes |
| --- | --- |
| `object/aetheryte/` | `AetheryteBaseClass`, `AetheryteBeastParent`, `AetheryteBeastChild` |
| `object/` | `BeastTribesPopTriger`, `GuildleveBonusTreasureBox`, `GuildleveSearchPoint`, `GuildleveWarpPoint`, `ObjectBell`, `ObjectInnDoor`, `QuestObjectExc300`, `QuestObjectMan402`, `QuestObjectSearchStandard`, `RaidDungeonLight` |
| `populace/` | `PopulaceHiddenPoint`, `InspectableGuideBaseClass` |
| `gimmick/gimmickmapobj/` | `GimmickMapObjObstacle` |
| `monster/` | `IfritAid`, `IfritDummy`, `IfritHotAir`, `IfritHyperAid`, `IfritHyperAnchor`, `IfritHyperDummy`, `LentigoBaseClass` |
| `mapobj/` | `Pray12Gods` |

`GimmickTreasureBox` and `RaidDungeonTreasureBox` return
`work.mapMarkerVisible`.

## Marker types

`PopulaceHamletPushEvent` sets `work.type` and `work.harvestType` from its
actor class id in `initTypeWork`
(`chara/npc/populace/populacehamletpushevent.lua:11-69`) and reads them at
`:109-169`.

| Actor class id | `type` | `harvestType` | Talk marker |
| --- | ---: | ---: | --- |
| 1500435, 1500387, 1500436 | 1 | unset | type 18 |
| 1200360 | 2 | 1 | type 14 |
| 1200361 | 2 | 2 | type 15 |
| 1200362 | 2 | 3 | type 16 |
| 1200381 | 3 | unset | type 13 |
| 1200369, 1200370, 1200371, 1200372 | 4 | unset | hidden |
| any other | unset | unset | type 6 |

The other overrides of `getMapMarkerTypeForTalkable` are these.

| Class | Result |
| --- | --- |
| `PopulaceHamletCaptain` | 17 |
| `BombEventSummer2012` | 8 when `isPropertyEnabled(2)`, otherwise nil |
| `MiningPoint` | see [gathering marker](gathering-marker-fishing-ui.md) |

## Marker range

`getMapMarkerRange` returns `"exit", "caution"` in `ContentPrivateAreaRange`,
`PrivateAreaPastExit` and `OpeningStoperF0B1`. `ObjectMapsafety` and
`OpeningTownEventKeeper` define it with no return value.

No class under `chara/npc/` other than `NpcBaseClass` defines
`getCategoryIcon`, which returns 0.

The `type` and actor-class groupings come from comparison chains that the
canonical text renders misleadingly. See
[equality-chain rendering](unluac-equality-chain-rendering.md).

The icon that each marker number draws, and the native use of the two range
strings, are not established here.
