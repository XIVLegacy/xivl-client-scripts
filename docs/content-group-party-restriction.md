# Content group party restriction

One boolean in a content group's work locks the local player out of party
operations and two Main Menu entries. This page records the recovered script
path. It does not establish when a server sets the value.

The method bodies are in the manifest-listed scripts pinned by
[`scripts.json`](../manifests/scripts.json). Line numbers refer to that
decompiled text. The callback that refreshes the menu on a work update is
recorded under [guildleve party continuity](guildleve-party-continuity.md).

## The property

`ContentGroupBaseClass.init` declares `contentGroupWork.property` as an array of
32 booleans in the synced work, with the update tag `property`.
`isPropertyEnabled(n)` returns element `n`
(`group/contentgroup/contentgroupbaseclass.lua:11-162`).

`CharaBaseClass.isRestrictedByContents(n)` returns true when any group from
`_getAllGroup` that is a `ContentGroupBaseClass` has element `n` set
(`chara/charabaseclass.lua:21-49`). The corpus calls it three times, each on the
local player with `n` equal to 1. The wire position of Lua element 1 is not
established here.

## What a set value refuses

`DesktopWidget.canPartyCommand` returns false
(`widget/desktopwidget_connector.lua:14210-14228`). These helpers test it first
and send no command when it fails (`:14232-14423`):

- `executePlayerPartyInviteByName`
- `executePlayerPartyInviteByActor`
- `executePlayerPartyResign`
- `executePlayerPartyKickByName`
- `executePlayerPartyKickByActor`
- `executePlayerPartyBreakup`
- `executePlayerPartyConfirm`

A restricted player therefore cannot invite, resign, kick, disband or confirm
through these helpers.

The linkshell member menu's party predicate, `isPartyEnable`, also returns
false (`widget/linkshellmenusubwidget.lua`, see the
[NPC Linkpearl client route](npc-linkpearl-client-contract.md)).

`MainMenuWidget.getButtonMask` sets its fifth result to false
(`widget/mainmenuwidget.lua:1124-1209`). `updateButtonMask` writes that result
to `MainEnable` of `MainMenu` rows 7 and 8 (`:949-1108`). The pinned
[Main Menu command route](https://github.com/XIVLegacy/xivl-decomp/blob/4802bdfe22b04413a283695c301a67239128b19f/docs/script/main-menu-command-route.md#selection)
maps row 7 to `PcSearchWidget` and row 8 to `PartyRootWidget`. The same result
is also false for tutorial menu types 1 to 4, so a disabled row does not by
itself show a content restriction.
