# Action slot use gate

`GameCommandBaseClass.isEnableEquipForPlayerActionSlot` reads like a placement
test, but its one caller is on the command firing route. This page records that,
together with the level mark and the counts shown by the action lists.

[Command refusal gates](command-refusal-gates.md) owns the command id ranges,
the hand fill and slot compatibility refusal 32527.
[Action bar placement](action-bar-placement.md) owns the placement controls, the
class chooser and acquisition state.

## Inputs

Locators are prototype and instruction indices in the decoded chunks.

| Recovered class | LPB beneath `client/script/` | LPB SHA-256 | Decoded chunk SHA-256 |
| --- | --- | --- | --- |
| `command/game/gamecommandbaseclass` | `7vxx9w6/39x5/39x57vxx9w689r57y9rr.le.lpb` | `7272fe8c36c6533819dbe061034fdea8513a2f9bf6144e8bf6cfcdc032973a97` | `1b3ba520dc0efb2f1941d2b8206d33f7a2e1a8ee52a6012092563395f853a6f7` |
| `chara/charabaseclass_parameter` | `729s9/729s989r57y9rr_u9s9x5q5s.le.lpb` | `e60a1ad866e4275e2f4e2e536697ac78a4926161820ade6ac07d939c6cf446bc` | `cbf1856bed20810193e8b7d3868bb469e6bf6955de781fe8ce285bdd050e4ee8` |
| `chara/player/playerbaseclass` | `729s9/uy9l5s/uy9l5s89r57y9rr.le.lpb` | `32182274f3886d0cdf6329f8a82e6592790c9b3038e00bebe5b2b38702bbd53e` | `1530dc2b53353888ccc6b47f78920ebd2c2d876335b9968196312153b0db464a` |
| `widget/actionsettingwidget` | `n1635q/97q1vwr5qq1w3n1635q.le.lpb` | `d08fad17185fddfc7a372f7141a5367f5ce360a116e23bec13b13583b5967ed1` | `d471658872407474ab56984f0447a2b6e7088ba3d1c9f92ed6835357a8292c5c` |
| `widget/desktopwidget_connector` | `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |

## Slot predicate

`isEnableEquipForPlayerActionSlot` (`root/proto106`, PCs 0-63) tests
`getCommandId()` only. It answers true for the ranges listed under
[command refusal gates](command-refusal-gates.md#entry-points).

Its one script caller is `judgeHand` (`root/proto107`, PCs 0-22), and the one
script caller of `judgeHand` is `processCanFire` (`root/proto113`, PCs 0-12).
No subclass declares either method.

INFERRED. The set names the commands that need a custom slot to pass the
nil-hand route. It is not a list of ids that the client accepts into a slot.

## Hand 0 and the slot search

`processCanCommandForSkill(actor, category)` (`root/proto8`, PCs 0-18) passes
both the command id and `category` to `searchCommandSlot`. Both check paths pass
their hand argument as `category` (`root/proto112` and `root/proto114`,
PCs 18-21).

`CharaBaseClass.searchCommandSlot(commandId, category)`
(`chara/charabaseclass_parameter`, `root/proto42`, PCs 0-31) walks custom slots
1 to 30. It returns the first slot and category whose living command has that id
and, when `category` is not nil, that category. Lua treats 0 as a supplied
value. A command fired with hand 0 therefore meets the compatibility test only
through a slot stored with category 0.

## What placement does not test

`ActionSettingWidget.processUICommandOperate` (`root/proto1`) calls
`equipAction` at four sites and tests neither the id set, the level nor a cost
before them. `equipAction` (`root/proto37`) only calls
`executePlayerEquipAction`.

`DesktopWidget.executePlayerEquipAction` (`widget/desktopwidget_connector`,
`root/proto388`, PCs 0-63) submits the ready command held at
`work.commandIndex[10]`. If `command` returns false it runs `processCanFire` on
that ready command with hand 0, to choose an alert. The compatibility test in
that run is on the submitting command, not on the command being placed.

## Level mark in the action lists

`setClassAction` (`root/proto28`) holds literal pairs of command id and level
for each class. For the Additional Action list it compares them with
`getSkillLevel(selectedClass)`, and for the current class list with
`getMainSkillLevel()`. `setGodsend` (`root/proto31`) holds its own pairs and
compares them with `getSkillLevel`. Its lists for class ids 39 to 41 end with
level -36.

`setIconList` (`root/proto32`, PCs 0-113) applies each pair:

| Level value in the pair | Effect |
| --- | --- |
| negative, and `isAcquiredAdditionalCommand(-value)` is true | treated as 1 |
| zero, or negative without that acquisition | the entry is hidden |
| positive, above the class level | shown with icon color 0.5 |
| positive, at or below the class level | shown with icon color 1 |

The negative case is also noted in
[action bar placement](action-bar-placement.md).

A dimmed entry still receives its command id in control user-work integer 3
(PC 49). The method makes no call that disables the button.

## Displayed counts

`setAddActionCount` (`root/proto15`) formats text row 10219 with two values.
For class type 1 they are
`charaWork.parameterTemp.otherClassAbilityCount[1]` and `[2]`, read through
`getOtherClassAbilityCountInformation`
(`chara/player/playerbaseclass`, `root/proto22`). Other class types use the
gift count pair. Row 10219 prints the first argument, a slash and the second
(`xivl-client-data:csv/xtx__text_ui.csv`).

INFERRED. The pair is a used count and a limit.

No decoded script compares `otherClassAbilityCount` with anything. The getters
`getAbilityCostPointUsed` and `getAbilityCostPointMax`, and their gift and
constance forms, have no script caller.

## Not established

- Whether the server applies the id set, the level pairs, a count limit or an
  ability cost to an equip request, and its reply when it refuses one.
- Which category values `charaWork.commandCategory` holds for a custom slot.
- Which counts the two `otherClassAbilityCount` elements hold.
- Whether native code or a form calls any method named here. The search covered
  the decoded Lua corpus.
- The behavior of a dimmed entry when pressed on a live client.
