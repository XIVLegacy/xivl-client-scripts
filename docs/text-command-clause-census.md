# Text command clause census

`DesktopWidget.executeTextCommandLocal` dispatches on the numeric row key of
`xtx__textCommand`. The tables below list the main requests of each of the 125
rows. State reads, operand helpers such as `getSubCommandID` and
`getSwitchFlag`, and confirmation messages are listed only where named. The
tables record Lua call sites and literal operands. Native behavior, helper
results, server acceptance and displayed output are separate boundaries.

## Guards before dispatch

| Condition | Keys that continue |
| --- | --- |
| `work.tutorialFlag` is exactly true | 101-105, 287 |
| `work.lockUserControl` is exactly true, or subtarget selection is active and the ninth argument is not true | 101-105, 107, 201, 221-223, 234, 242, 287, 330 |

Every other key returns false from the guard. The method returns false when
the selected clause does not set its result.

## Caller

After the parameter step, `DesktopWidget.executeTextCommand` calls `errorText`
with the typed line when the method returns false, or when
`getTextCommandTarget` returns 0 and the method is not called. `errorText`
calls `printErrorMessage(25301, line)` unless `checkText` returns false.
`getTextCommandParameter` calls `chat` with the typed line for a nil parsed key
and `errorText` with the third parser result for a negative one. The second
parser result counts the numeric words. When one of them has a nil number and a
string that is not nil, and the key is not 216, it calls `errorText` with the
typed line.

## Chat, help, clock and log

| Key | Word | Request |
| --- | --- | --- |
| 101-105 | `/say` `/shout` `/tell` `/party` `/linkshell` | `chatCommand` with mode 1-5 |
| 242 | `/emote` | `chatCommand` with mode 6 |
| 287 | `/chatmode` | `chatCommand` with mode 1-5 and no text, or `printSystemMessage(25305)` |
| 107 | `/echo` | `convertPronouns`, then `echoText` |
| 201 | `/?` | `printSystemMessage(25303, id)` |
| 234 | `/clock` | `printSystemMessage(25304)` with the `_getServerTime` value, 59 less its minute of the hour, two `getGuildleveTime` values and two `getAnimaTime` values. It calls `getBoostTime` and does not pass the result |
| 228 | `/recast` | `searchCommandSlot`, `getRecastTime`, then `printSystemMessage(32618)` or `(32619)` |
| 227 | `/wait` | `_wait` |
| 326 | `/countdown` | `_sendCountDown` |

### Clock values

STATIC. The six values of the `/clock` request are, in call order, the
`_getServerTime` value `t`, `59 - (floor(t / 60) % 60)`, and the two results of
`getGuildleveTime` and of `getAnimaTime`. Let `h` be `floor(t / 3600)`.
`getGuildleveTime` returns `(floor(h / 12) + 1) * 43200` and `11 - h % 12`.
`getAnimaTime` returns `(floor(h / 4) + 1) * 14400` and `3 - h % 4`.
`getBoostTime` returns the pair `getGuildleveTime` returns, and the clause drops
it. The first result of each is a server clock second count and the second is
the whole hours left before it. The three methods
(`getGuildleveTime`, `getAnimaTime` and `getBoostTime` in the shipped
`worldmaster_event` script) read the clock only through `_getServerTime`, and
the formulas above are as read from that script. The clause reads no local time.
The `worldMaster` row that receives the values reads the client local time from
the formatter
([Rich-text sheet and case handlers](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/resource/rich-text-sheet-and-case-handlers.md),
RT-06).

## Actions, items and character requests

The command ids come from the named `DesktopWidget` helper.

| Key | Word | Request |
| --- | --- | --- |
| 216 | `/action` | Requires a resolved target actor, then `searchCommandSlot`, `getCustomCommand`, `command`, and `updateCastGauge` on static widget 7 when `command` returns true. A missing slot requests `printErrorMessage(32711)` |
| 231 | `/equipaction` | `executePlayerEquipAction` |
| 232 | `/equip` | `getEquipID`, then `getItemIndex` and `executeCharacterEquipItem`, or `executeCharacterRemoveItem`. Both helpers ready command 12009 |
| 230 | `/item` | `getItemIndex`, then `executeCharacterUseItem`, which readies command 21007 |
| 217 | `/battlemode` | `executePlayerActivation`, which readies command 21001 or 21002 |
| 210 | `/partycmd` | `executePlayerPartyInviteByActor` or `ByName`, `Resign`, `KickByActor` or `ByName`, or `Breakup` |
| 211, 212 | `/join` `/decline` | `executePlayerPartyConfirm(true)` or `(false)`, which uses command 24303 |
| 214 | `/away` | `executePlayerSetAway` calls the player command path with system command 24239 and two explicit operands, `(1, desired)` |
| 215, 315 | `/logout` `/shutdown` | `executePlayerLogout(2)` or `(1)`, which uses command 24219 |
| 219 | `/marking` | `executePlayerTargetMarking`, which reaches `executePlayerPartyTarget` |
| 240 | `/check` | `executePlayerCheck`, which opens a main menu widget for another player |
| 241 | `/sit` | `executePlayerSit`, which uses command 24312 |
| 296 | `/display` | `executePlayerCommand(12013, part, hidden)`, see [Display and queue operands](#display-and-queue-operands) |
| 321 | `/actionqueue` | `executePlayerCommand(12016, 0)`, `(12016, 1)` or `(12016, 2)`, see [Display and queue operands](#display-and-queue-operands) |
| 322 | `/random` | `getSystemCommand(24242)`, then `command` |
| 328 | `/job` | `executePlayerJobChange`, which executes command 12017 |
| 330 | `/equiplinkshell` | `executePlayerSetCurrentLinkshell`, which uses command 24236 |
| 243-286, 309, 314, 317-320, 329, 333, 334 | emote words | `emoteCommand`, which reaches `executePlayerEmote` |

### Action target operand

STATIC. The ordinary `executeTextCommand` route requires an explicit target
operand for `/action`. The sheet row has token budget 3, numeric count 1 and
resolver kind 2 ([text command rows](https://github.com/XIVLegacy/xivl-client-data/blob/708dc9ff5a611647af24da2e970adb67965d597e/docs/text-command-rows.md#numeric-columns)).
After the action name, `getTextCommandTarget` reads the first remaining string.
Without that string it retains target type 1. The caller initializes the
resolved actor to nil and has no actor lookup for type 1. The selected clause
tests incoming register 6 against nil before searching the command slot and
returns false when it is nil. The caller then passes the typed line to
`errorText`.

`<t>` selects target type 4. The caller obtains the actor through
`getMainTargetCharacter`, requires its `_isAlive` result to be exactly true,
and clears the actor otherwise. Thus `<t>` with no live main target also
refuses before slot lookup. A nonnil actor reaches the command's later slot
and execution checks. This establishes neither native target delivery nor
server acceptance, and does not cover other target selectors.

### Display and queue operands

STATIC. Key 296 classifies its first word through `getSubCommandID` and its
second through `getSwitchFlag`. It sends command 12013 only when the switch
helper returns true and a nonnil flag. A missing or unknown second word sends
nothing.

| First word result | Part operand | True flag | False flag |
| --- | ---: | ---: | ---: |
| 29, `head` | 1 | 0 | 1 |
| 19, `main` | 2 | 0 | 1 |

Key 321 sends command 12016 with one operand. It is 0 with no word, 2 for
normalized sub-command 1 (`on`) and 1 for normalized sub-command 3 (`off`).

These are client operands. They do not establish what a retail server did with
either command.

### Away command handoff

STATIC. Key 214 requires the first `getSwitchFlag` result to be exactly true
and passes its second result to `executePlayerSetAway`. The switch helper
accepts no value as `(true, nil)`, normalized sub-command 1 as `(true, true)`
and 3 as `(true, false)`. Other normalized results return a false first result.
`executePlayerSetAway` resolves the local player and system command 24239,
rejects a nil `checkActor` result, then calls the player's `command` with that
command and exactly two explicit value operands, `(1, desired)`. An explicit
false selects desired 0 and a truthy value selects 1. Nil instead reads
`_getNetStatUser(1)`, selecting 0 for a truthy result and 1 otherwise.

`NetStatUserSwitchCommand.canFire` returns true. The ordinary player admission
checks still precede `_executeCommand`, which forwards all nine fixed value
positions. For this helper call, the seven unsupplied positions are nil. In
the matching `_onCommandRequest` callback, the inherited `CommandBaseClass`
`command` and `fire` each return false, so the callback invokes
`_doServerOnCommand` with the supplied name, command control and complete
variadic tail. Native acceptance, response correlation and the resulting status transition
remain runtime boundaries.

## Item words

The parser results of an item word are its number and a second number after it,
the quality. `getItemIndex(catalog, quality, excludeEquipped)` adds 1 to a
quality that is not nil, walks package 1 from 1 to `getItemPackageCount(1)` and
returns the first index that `isEqualItem` accepts, or 0. `isEqualItem`
requires `_getCatalogID` to equal the catalog, rejects an equipped item when
the third argument is true and requires `_getNameIndex` to equal a quality that
is not nil.

`/equip` passes true. With a slot from `getEquipID` and neither a second number
nor a second string it calls `executeCharacterRemoveItem`. `/item` passes no
third argument and requests nothing without a target actor.
`getTextCommandTarget` takes the target token of key 230 from the second
string.

`ItemBaseClass._onInit` calls `_loadWord("itemName", self:_getCatalogID())` on
`worldMaster` when `self:_getOwner()` is not nil, and `_onFinalize` calls
`_unloadWord` under the same test. `NormalItemBaseClass._onInit`,
`ImportantItemBaseClass._onInit` and `MoneyItemBaseClass._onInit` call the
superclass `_onInit`, and `MoneyItemBaseClass` has no other method. Its
`_onInit` is one `_callSuperClassFunc("_onInit")` call
(`lua/scripts/item/money/moneyitembaseclass.lua`, 12 lines, SHA-256
`16112D45BC7B833A561AB780C8939E6BC758F7F1DCAE6A7582B121123712FD92` in
`manifests/scripts.json`), so a `Money` item whose `_onInit` runs and that has an
owner loads its item word like the other two families. Its parent is `ItemBaseClass`
(`xivl-decomp:docs/script/native-class-registration-parents.md`). The
`_loadWord` and `_unloadWord` entries of `lua/napi_index.json` list no other
caller for item words. The `_onInit` entries of that index in the four item
scripts are the four method definitions and the four superclass calls, and no
item script calls `_onInit` on another object. STATIC.

The native lookup over these words is
`xivl-decomp:docs/input/text-command-parser.md`, "Item word lookup".

## Targeting, movement and camera

| Key | Word | Request |
| --- | --- | --- |
| 221, 222, 308, 312 | `/targetpc` `/targetnpc` `/targetenemy` `/battletarget` | `_setTargetNearestCharacter` with 1, 2, 3 or 4 |
| 223 | `/assist` | `_getLookAtCharacter` on the target, then `setTargetCharacter(1, ...)` |
| 224 | `/lockon` | `_getLockonTarget`, then `lockonCurrentTarget` or `_setLockonTarget(nil)` |
| 226 | `/automove` | `sendDesktopCommand("RaptureCommands.MoveCharacterAutoRun")` |
| 325 | `/facetarget` | `sendDesktopCommand("UILuaCommands.FaceTarget")` |
| 302 | `/camera` | `setDefaultCamera`, which sends a `RaptureCommands.TPSCamera` command through `sendDesktopCommand` |

## Windows

| Key | Word | Request |
| --- | --- | --- |
| 204 | `/friendlist` | `openMainMenuRootWidget("AddressListWidget")` |
| 207 | `/blacklist` | `openMainMenuRootWidget("IgnoreListWidget")` |
| 229 | `/loot` | `setBazaarActor`, then `openMainMenuRootWidget("ItemListWidget")` with list operand 3 |
| 236 | `/map` | `processCommandMap` |
| 239 | `/supportdesk` | `openMainMenuRootWidget("SupportDeskWidget")` after `isChinese` |
| 327 | `/search` | `isButtonEnable(7)` on static widget 1. Unless it returns false, `closeWidgetDirect` on a `PcSearchWidget` that `getWidget(3, ...)` returns, then `openMainMenuRootWidget("PcSearchWidget")` |

## Configuration

`switchConfigParameterOld` calls `_getUserConfig`, `_setUserConfig` and
`_saveUserConfig`. `switchConfigParameter` calls `getConfigWork`,
`setConfigWorkWithSave` and `printSystemMessage`.

| Key | Word | Request |
| --- | --- | --- |
| 213, 291, 292 | `/names` `/profanity` `/scrollingbattletext` | `switchConfigParameterOld(3, n)` with 7, 8 or 6 |
| 288-290, 293 | `/shadow` `/dusteffect` `/physics` `/extendeddraw` | `switchConfigParameterOld(5, n)` with 1, 2, 3 or 4 |
| 294 | `/autolockon` | `switchConfigParameterOld(1, 4)` |
| 297 | `/textclear` | config 12 or 16, then `updateLogAutoHideTime` |
| 298 | `/targetmode` | config 13 |
| 303 | `/targetcursor` | config 32 |
| 300, 301, 304-307 | `/enemylevel` `/enemyicon` `/uihelp` `/directtarget` `/actionbar` `/enmity` | `switchConfigParameter` with 30, 31, 33, 34, 1 or 35 |
| 310, 311, 313 | `/uilock` `/macrobar` `/battletargetmode` | `switchConfigParameter` with 37, 41 or 42 |
| 324, 331, 332 | `/subtarget` `/actionbarhelp` `/actioncancel` | `switchConfigParameter` with 43, 71 or 15 |

## Rows without a clause

Keys 295 (`/areaofeffect`) and 299 (`/hpbar`) reach no request. The method
returns false for both. Whether the installed sheet enables a key is a data
question outside this census.

## Source identity and reproduction

The method, script and sheet identities are those of
[Selected local echo client request](local-echo-client-request.md#source-identity-and-reproduction):
`root/proto463` of the decoded connector payload at extraction
`2012.09.19.0001`, canonical source
`lua/scripts/widget/desktopwidget_connector.lua` with SHA-256
`9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01`, and
`xtx__textCommand.csv` with SHA-256
`1c67abe0af10f211761a2211d928a5a49bf5a5d02445797be6fd5729fd911660`.

Each clause was read by following the method's original instructions with the
selector fixed to one row key and both arms of every other comparison taken.
Requests shared with an unmatched selector were removed. The helper operands
come from the canonical source of the named helper, and the caller paths from
the canonical source of the three methods named under Caller. The item classes
are `item/itembaseclass`, `item/normal/normalitembaseclass` and
`item/important/importantitembaseclass` in `lua/registry.json`.

The action target walk uses the original instruction words of the same
decoded connector payload. PCs below are zero based. Code offsets name the
first instruction byte within that payload.

| Method | Prototype | Code offset | Selected instructions |
| --- | --- | ---: | --- |
| `executeTextCommand` | `root/proto461` | 170287 | PC59 initializes the actor to nil. PC73-77 select type 4 and call `getMainTargetCharacter`. PC185-197 check the actor. PC203-213 pass it to `executeTextCommandLocal`. PC215-219 call `errorText` on false |
| `executeTextCommandLocal` | `root/proto463` | 172394 | PC91 initializes false. PC315 selects 216. PC317-318 refuse a nil register 6 by jumping to return PC2145. PC319-344 search and execute the command. PC346-348 report a missing slot |
| `getTextCommandTarget` | `root/proto465` | 185954 | PC0 initializes type 1. PC23-25 select 216 and read the first remaining string. PC44-49 retain type 1 for nil or classify the supplied string |
| `getTextCommandTargetType` | `root/proto466` | 186940 | PC21-24 map `<t>` to type 4 |

The Away handoff uses these additional prototypes. The connector identity is
the one above. The other decoded paths name their canonical rows in
[`scripts.json`](../manifests/scripts.json) and original-resource and decoded
payload rows in [`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).
The `SystemCommandBaseClass` chunk declares only `isEnabled`. Both calls
resolve to the inherited methods below.

| Decoded path and method | Prototype | Code offset | Selected instructions |
| --- | --- | ---: | --- |
| `widget/desktopwidget_connector.executeTextCommandLocal` | `root/proto463` | 172394 | PC919 selects 214. PC921-928 require the switch helper's true result and pass its second result to `executePlayerSetAway` |
| `widget/desktopwidget_connector.executePlayerSetAway` | `root/proto281` | 127917 | PC4-13 resolve and check 24239. PC14-25 choose desired from the explicit value or user flag. PC26-30 supply the command and two value operands |
| `widget/desktopwidget_connector.getSwitchFlag` | `root/proto471` | 189458 | PC0-3 default to true and nil. PC4-15 classify a supplied value through `getSubCommandID`. PC16-18 return the pair |
| `command/system/netstatuserswitchcommand.canFire` | `root/proto0` | 250 | PC0-1 return true |
| `command/commandbaseclass.fire` | `root/proto19` | 2497 | PC0-1 return false |
| `command/commandbaseclass.command` | `root/proto20` | 2549 | PC0-1 return false |
| `chara/player/playerbaseclass.command` | `root/proto44` | 16994 | PC18-31 require admission. PC32-47 choose the name and pass the command and nine value positions to `_executeCommand` |
| `chara/player/playerbaseclass._onCommandRequest` | `root/proto43` | 16835 | PC0-11 try `command` then `fire`. When both are falsey, PC12-16 pass name, command and full tail to `_doServerOnCommand` |
