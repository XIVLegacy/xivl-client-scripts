# Actor and content group property flag consumers

`charaWork.property` and `contentGroupWork.property` are 32-Boolean work arrays.
This page lists, per Lua index, every literal query of them in the decoded
script corpus. Lua indices start at 1. Lua index `n` is wire element `n - 1`
([target modes and property indices](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/actor/actor-friend-enemy-classification.md#target-modes-and-property-indices)).

Several consumers have their own pages, which this census links rather than
repeats: [actor relation codes](actor-relation-codes.md),
[NPC map marker selection](npc-map-marker-selection.md),
[parley target gate](parley-target-gate.md) and
[target cycle and pick](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/net/target-cycle-and-pick.md).

## Inputs

Locators are prototype and instruction indices in the decoded chunks.

| Recovered class | LPB beneath `client/script/` | LPB SHA-256 | Decoded chunk SHA-256 |
| --- | --- | --- | --- |
| `chara/charabaseclass` | `729s9/729s989r57y9rr.le.lpb` | `c7cd1dad84f7d9b723f5a10fb66108da9d9d6ef5d7c15186b48ec55092465238` | `101cafa86ebcb362b502e47dd33e262ede31b4939cc7fe945ab571e1afd0d3a9` |
| `chara/charabaseclass_cliprog` | `729s9/729s989r57y9rr_7y1usv3.le.lpb` | `06ac1ccf8aa9fdd612f4465f298b937138b9957ce67f3260bdea702da1bcb35f` | `ce7f2b32b9c218a45cf16828983f2e1b59d81562e17ce60c0b849d2021b89f58` |
| `chara/charabaseclass_battle` | `729s9/729s989r57y9rr_89qqy5.le.lpb` | `ef6a85336b605cb404428efbc711cdf54c5b39a34f7cb9f18dab480568b650c3` | `6d3f4bc0eb35827d3ced5e6a4c10cbd44ec0db9c729eed7075efe36e83982e9c` |
| `chara/charabaseclass_parameter` | `729s9/729s989r57y9rr_u9s9x5q5s.le.lpb` | `e60a1ad866e4275e2f4e2e536697ac78a4926161820ade6ac07d939c6cf446bc` | `cbf1856bed20810193e8b7d3868bb469e6bf6955de781fe8ce285bdd050e4ee8` |
| `group/contentgroup/contentgroupbaseclass` | `3svpu/7vwq5wq3svpu/7vwq5wq3svpu89r57y9rr.le.lpb` | `ea328e1a27abda862a1e20588384ae2f8834745b6a3143b89d3ddbd3757433a9` | `c53c41b1036bb8c9a8ed1d0b92b866fdccd2e34099489e3427b8ee97287766b1` |
| `widget/desktopwidget_connector` | `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `widget/mainmenuwidget` | `n1635q/x91wx5wpn1635q.le.lpb` | `c0e1782a3ca183fcaa520a16320946f62d3fc861c74978cde19ea20fcd064b0a` | `185d856d406d46ba7416444ddc2212b68036f7d56d0ee62148be2567630c90b2` |
| `widget/linkshellmenusubwidget` | `n1635q/y1wzr25yyx5wprp8n1635q.le.lpb` | `a3cfebe12f68a68018329e7f3996ea743e6a0ab57691d7cb3ccf458bb4dd7399` | `dc30dcfa5243196da3ae2bd93e9a8d6db98cb7ac9f4afa3bdba1328ee3328fcf` |
| `widget/targetparameterwidget` | `n1635q/q9s35qu9s9x5q5sn1635q.le.lpb` | `d81eee0a8140d663e14ba588a9d131d2face52706866f7d6ab87a08143ca4a30` | `d66c6ff4f003f998b2d7ecce717c83c3c2e065e201ca3515384ac7d73655d871` |
| `judge/depictionjudge` | `0p635/65u17q1vw0p635.le.lpb` | `9eb9b7054434cd5281cb52c89a2d5b43a40913dc47ab4d11cc18fdda4ade6e76` | `756fa626bf9703afb5f97a36eb5bc3643eaf216cc602137dde5f034f678b9f19` |
| `command/game/gamecommandbaseclass` | `7vxx9w6/39x5/39x57vxx9w689r57y9rr.le.lpb` | `7272fe8c36c6533819dbe061034fdea8513a2f9bf6144e8bf6cfcdc032973a97` | `1b3ba520dc0efb2f1941d2b8206d33f7a2e1a8ee52a6012092563395f853a6f7` |
| `item/itembaseclass_common` | `1q5x/1q5x89r57y9rr_7vxxvw.le.lpb` | `50bd1025ad4ad14c12e51f96f9c73894d990f0c452cd756e0d815d684e5c91f0` | `55f24303105864b50b37bab4e796f81ad65b889a08ff665e6130be96e62ba4d6` |
| `chara/npc/monster/bomb/bombeventsummer2012` | `729s9/wu7/xvwrq5s/8vx8/8vx85o5wqrpxx5shjih.le.lpb` | `eed74ce660a54193f4072ae8ed687d0c71acfef3eaaa0e94178edbe521f69d39` | `d5ef149a84eecb79aaf1aed400bbb61c69c05cc468e82c73a482741eb9a6e0ac` |
| `commanddebugger/commanddebuggergm` | `7vxx9w6658p335s/7vxx9w6658p335s3x.le.lpb` | `735854d4dda1223e10d0e7e0f27d3293a2d0d8124bfbfae731f98cec8420f073` | `53deedadce56a5c92ddc0f2b931f1b2a5cb4cc7db95aa0b8514b60b1dfd624b3` |

## Read rule

`CharaBaseClass.isPropertyEnabled(n)` (`chara/charabaseclass_cliprog`,
`root/proto2`) returns `charaWork.property[n]` (PCs 19-22). Index 2 returns
false when element 1 is false or nil (PCs 10-18). PCs 1-9 are jumped over.

The class declares the array at length 32 and binds it as work id 3006
(`chara/charabaseclass`).

## Actor indices

| Lua index | Script queries |
| --- | --- |
| 1 | nameplate visibility, loss of the current target, prerequisite of index 2 |
| 2 | targeting admission, one map marker |
| 3 | battle character predicate and its consumers |
| 4 | negotiation target |
| 5 | nameplate visibility |
| 6-32 | none with a literal index |

### Index 1

`CharaBaseClass._onUpdateWork` (`chara/charabaseclass`, `root/proto23`,
PCs 16-19) shows the nameplate when indices 1 and 5 are both true. See
[chara nameplate visibility](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/script/chara-nameplate-visibility.md).

`DesktopWidget.processCharacterParameterUpdated`
(`widget/desktopwidget_connector`, `root/proto78`, PCs 9-53) acts when the
updated actor is the current target and the update tag is `property`. If index 1
is false or nil, it calls `_setLockonTarget(nil)` on the local player and then
`cancelAllTarget`.

### Index 2

| Method (`widget/desktopwidget_connector`) | False result |
| --- | --- |
| `_onCheckTargetable` (`root/proto37`), sub-target cursor branch | not targetable |
| `isValidTarget` (`root/proto38`) | invalid target |
| `checkSubTargetable` (`root/proto44`) | invalid sub-target |

`BombEventSummer2012.getMapMarkerTypeForTalkable`
(`chara/npc/monster/bomb/bombeventsummer2012`, `root/proto1`) returns 8 when
index 2 is true and nil otherwise.

### Index 3

| Method and chunk | Effect of index 3 false |
| --- | --- |
| `isBattleCharacter`, `chara/charabaseclass_battle` `root/proto11` | returns it |
| `judgeRelation`, same chunk `root/proto42` | returns 4 when either actor lacks it |
| `isParts`, same chunk `root/proto36` | a non-player has no parts |
| `getPartsNameID`, same chunk `root/proto51` | a non-player returns nil |
| `isUndead`, `chara/charabaseclass_cliprog` `root/proto20` | a non-player is not undead |
| `canSetPartyTarget`, `chara/charabaseclass_parameter` `root/proto16` | a target lacking it gets `(false, 30420)` |
| `getActionGaugeCost`, `command/game/gamecommandbaseclass` `root/proto103` | no monster base data factor |
| `processCanUseForTarget`, `item/itembaseclass_common` `root/proto159` | returns `(false, 32708)` |
| `checkPlayerModeTarget`, `widget/desktopwidget_connector` `root/proto39` | a non-player passes the player-mode filter |
| `setRank`, `widget/targetparameterwidget` `root/proto11` | skips the non-player level display |
| `judgeNameplate`, `judge/depictionjudge` `root/proto0` | skips four branches listed below |

With index 3 true, `getActionGaugeCost` multiplies a player command's cost by
`getMonsterBaseData(5)` for a non-player actor.

The four `judgeNameplate` queries:

| PC of the query | Branch that index 3 admits |
| --- | --- |
| 24 | icon 246 for a member of a content group of kind 30001 or 30006 |
| 119 | aggro icons for a non-player whose battalion is not 1 |
| 184 | the open-thinking and party target icons |
| 381 | for battalion 1, the talkable name color and map marker. For another battalion, content group or hate name colors and their map markers |

A GM debugger command in `commanddebugger/commanddebuggergm` also reads it.

### Index 4

`isNegotiatable` (`chara/charabaseclass_parameter`, `root/proto13`) returns it.
The [parley target gate](parley-target-gate.md) owns its use.

### Index 5

The nameplate call above is the only query.

## Content group indices

`ContentGroupBaseClass.isPropertyEnabled(n)` returns
`contentGroupWork.property[n]`. Its one script caller is
`CharaBaseClass.isRestrictedByContents(n)` (`chara/charabaseclass`,
`root/proto1`), which is true when any `ContentGroupBaseClass` entry of
`_getAllGroup()` answers true.

Every call of `isRestrictedByContents` passes 1.

| Caller | Effect when true |
| --- | --- |
| `canPartyCommand`, `widget/desktopwidget_connector` `root/proto288` | returns false |
| `isPartyEnable`, `widget/linkshellmenusubwidget` `root/proto8` | returns false |
| `getButtonMask`, `widget/mainmenuwidget` `root/proto10` | clears the fifth mask value |

`updateButtonMask` (`widget/mainmenuwidget`, `root/proto8`) assigns that fifth
value to `MainEnable` of main menu list items 7 and 8. The selection handler
(`root/proto1`) opens `PcSearchWidget` for item 7 and `PartyRootWidget` for
item 8. Content property 1 therefore disables the player search and party
entries of the main menu.

The issuers that skip `canPartyCommand` are listed in
[party content restrictions](https://github.com/XIVLegacy/xivl-client-data/blob/main/docs/party-content-lock-message-rows.md).
No literal query of content indices 2-32 exists.

## Method

Every one of the 2671 decoded chunks was scanned for method calls named
`isPropertyEnabled` and `isRestrictedByContents`, and the constant argument of
each call was read. The one variable argument is the forwarding call inside
`isRestrictedByContents`. A debugger in `commanddebugger/commanddebuggerdev`
calls `isPropertyEnabled` by name with a number typed by its operator.

## Not established

- The values a retail server sent for any actor or content group.
- Native readers of either array. The retail executable holds no ASCII string
  `isPropertyEnabled`, which does not exclude a reader by offset or work id.
- The meaning of actor indices 6-32 and content indices 2-32.
- Whether a live client changes anything else when these flags change.
