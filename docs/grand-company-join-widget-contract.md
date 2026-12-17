# Grand Company join widget contract

`Ask/GrandCompanyOfficialJoinWidget` is the enlistment confirmation the
`Com0*7` start methods open. It is an `AskBaseClass` subclass with no list and
no result other than the value its Yes or No operate stores. This page records
its script and the form it loads. The caller side is in
[Grand Company enlistment and promotion evidence](gc-enlistment-promotion-evidence.md).

## Source identity

The script is `lua/scripts/widget/ask/grandcompanyofficialjoinwidget.lua`
(93 lines, SHA-256
`8A109332010762534E85E75A7FEDEB77DDDD7FFD638D206C5AA46A6397506A49` in
`manifests/scripts.json`). The decoded Lua 5.1 chunk of its LPB has SHA-256
`ad9878a8813c925dd88fc63a4022fbc33d215902a549438924e427f69bd9a485`. It defines
four methods and no others: `getFormName`, `initAsk`, `processUICommandOperate`
and `processUICommandCancel`.

The form is the retail install member `client/sqwt/widget/RetainerDismissalWidget.form`
(SHA-256 `5cb51130f58d67faacaf3e8ed8a25b83a7266ceb7caa56086615e4b2adb78f99`)
with its dictionary `RetainerDismissalWidget.tpl` (SHA-256
`133bcabf4dd769099262bec1a5144421dd700ee467d0bf06c3b6d7f222ea923f`).

## Script contract

| Method | Observed behavior |
|---|---|
| `getFormName` | Returns `RetainerDismissalWidget`. The widget loads the retainer dismissal form. |
| `initAsk(company)` | Defaults `company` to 1. Sets `TextBlock_Text` to text 8004 and `TextBlock_DismissalAgree` to text 8005, each with `company` as its argument. Sets the content of `Button_Yes` to 8006 and of `Button_No` to 8007. Sets the command parameter of `Button_Yes` to 1 and of `Button_No` to 2. Registers a confirm condition on each button and a cancel condition on the widget. It calls no enable or visibility setter. |
| `processUICommandOperate` | Calls `setBaseAskResult` with its third argument, which is the command parameter of the operated button. |
| `processUICommandCancel` | Moves the keyboard focus to `Button_No`. It stores no result. |

The caller passes the company as the second argument of
`askEventModeWidgetYield("Ask/GrandCompanyOfficialJoinWidget", 1, company)`
(`xivl-client-scripts:docs/job-grand-company-event-contracts.md`, "Official
enlistment presentation"). The widget stores 1 for Yes and 2 for No. What the
caller does with the two values it receives is in the linked pages and is not
restated here.

## Form contract

The form root is `Window_RetainerDismissalWidget`. Its named controls are
`TextBlock_Text`, `Grid_DismissalAgree`, `CheckBox_DismissalAgree`,
`TextBlock_DismissalAgree`, `Grid_Button`, `Button_Yes` and `Button_No`. Both
buttons raise `UILuaCommands.Operate`.

`Button_Yes` carries `IsEnabled="False"` in the form. The checkbox selects the
dictionary style `Style_CheckBox`, whose two property triggers write
`IsEnabled` of `Button_Yes` to False while `IsChecked` is False and to True
while it is True. `Button_No` is enabled. The script never writes the enable
state of either button, so Yes is available only after the checkbox is checked.

## Boundaries

- The keyboard navigation order among the checkbox and the two buttons is not
  recovered. The initial keyboard focus is not recovered.
- The native route from a gesture on the checkbox to its `IsChecked` write is
  not traced.
- The script sets no result for a close without an answer. The cancel only
  moves the focus.
- The widget stores a local choice. It is not evidence of a server
  enlistment, a seal change or a rank change.
