# User macro editor initial and close requests

`UserMacroEditWidget` requests its initial macro fields and an icon-list
child. The Ctrl and Alt tabs select different halves of the same five macro
groups. The closing callback reads the title and ten lines before requesting a
macro save. These are static calls from the shipped Lua 5.1 bytecode,
conditional on the selected methods and their normal return. They do not
establish native property readback, storage or live rendering.

## Identity and reproduction

The retail build is `2012.09.19.0001`. The script input is
`client/script/n1635q/pr5sx97sv561qn1635q.le.lpb`.

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Original LPB | 7421 | `49128e6efa7db1cc819fab2183ac2c35fd08c35caab5c6526abe034ecd9082da` |
| Decoded Lua 5.1 chunk | 7408 | `cdd673462333ff7d6d29bd76616f4be75832281dac4488c8be07e9861f514349` |

Read the original file with `tools/retail_script.py` function `decode_lpb`,
then parse the returned bytes with `tools/build_quest_contracts.py`
`ChunkReader.prototype` and `instruction`. The root assignments bind `init`
to `root/proto0`, `processClosing` to `root/proto4`, and `updateMacroInfo` to
`root/proto6`. PCs are zero-based instruction indices within the named
prototype. Byte offsets are from the start of the decoded chunk.

## Declared opener and title template

The [Configuration opener](config-target-widget-contract.md#configuration-opener-branches)
maps `Button_Macro` to `openChildWidget("UserMacroEditWidget",self,true)`.
The form and template declarations below are measured separately from that
script.

| Carrier under `client/sqwt/widget` | Input bytes | Input SHA-256 | Decoded XML bytes | Decoded XML SHA-256 |
| --- | ---: | --- | ---: | --- |
| `ConfigWidget.form` | 2930 | `2029f43c19dd567ad11946553ba09520fe8f4860bfa85c57ae0f00409d972cbf` | 2922 | `6114add8a5e292997ae903575e7c73a044275826ad83cf2275b51f970381ad45` |
| `UserMacroEditWidget.form` | 31843 | `31905dcee229640cbc863a606189e6e86c2be6dd2f0bf773f1bdc604378b0a34` | 31835 | `a54ce2216dda6f4d533a5272fa55ba128b450da37f5c2d9d0e7fde3cfbd34254` |
| `UserMacroEditWidget.tpl` | 2966 | `4632303782d71f4775d1f6940af651ac8a5207e6f83144d9e976deba01a87595` | 2958 | `8d1f9513327ee337ce83f24110be7ccaca6a72d51dee97866d1cee940b9b6514` |

`ConfigWidget.form` declares childless `Button_Macro` with Command
`UILuaCommands.Operate`, Content `@1316`, SqwtStyle `BTN_basis` and no
CommandTarget. The macro editor root selects the resource key
`ControlTemplate_Window_WINBasisWithTitle`. These declarations do not
establish effective template selection or a physical click recipient.

Reproduce the declarations with `xivl extract-resource <named-resource>
--output <private-output> --as sqwt`, following the
[resource extractor](https://github.com/XIVLegacy/xivl-tools/blob/f2a9a2b5a6a4c450458db7a493c25fcdcd70aca0/docs/resource-extraction.md#extract-one-resource).
Check the original and `payloads/decoded.xml` hashes, then parse the decoded
XML and select the named elements and their properties. Keep the extracted
payloads private.

## Initial requests

`init` calls these methods in order, with no explicit operand after the
receiver for the two subscription helpers. All call results are discarded.

| `root/proto0` PC | Byte offset | Request after the receiver |
| ---: | ---: | --- |
| 80 | 1052 | `setCancelCondition()` |
| 82 | 1060 | `setCloseCondition()` |
| 95 | 1112 | `changeMacroInfo(self.work.setID,self.work.index)` |
| 98 | 1124 | `updateIconPage(0)` |
| 102 | 1140 | `initChildWidget("UserMacroIconListWidget",false)` |

PCs 87 and 89 first assign numeric 1 to `self.work.setID` and
`self.work.index`. The call at PC 95 reads those fields for its operands.
The [shared child helper](parley-child-initialization-request.md#incoming-frame-and-ordered-calls)
owns forwarding of the child name and false flag. That flag alone does not
prove creation, initialization or visibility.

This chunk overrides neither `processUICommandClose` nor `getFixedText`.
With the shared WidgetBase methods selected, `setCloseCondition()` requests
the `_widget` subscription described by
[Footer Close](config-sound-widget-contract.md#footer-close). Its delivered
WidgetClose handler requests `desktopWidget:closeWidgetDirect(self)`. Reaching
the closing callback still requires the current owner and close route.

## Tab and cell selection

The class binds `processUICommandOperate` to `root/proto1`,
`processUICommandSelectionChanged` to `root/proto2`, `changeMacroInfo` to
`root/proto5`, `getMacroIcon` to `root/proto8`, `updateIconPage` to
`root/proto9`, and `getButtonName` to `root/proto12`.

The two loops in `init` use set IDs 1 through 5 and cell numbers 1 through
10 (PCs 12-19, bytes 780-808, with loop tails at PCs 50-51, bytes 932-936).
For each pair, `init` calls `setConfirmCondition` on the Ctrl and Alt buttons
at PCs 36 and 39, bytes 876 and 888. It assigns the two command operands
through `setCommandParameter`.

| `root/proto0` PC | Byte offset | Button name | Operands after the name |
| ---: | ---: | --- | --- |
| 44 | 908 | `Button_Ctrl_<setID>_<cell>` | `setID`, `cell` |
| 49 | 928 | `Button_Alt_<setID>_<cell>` | `setID`, `cell + 10` |

Each tab presents 50 cells. The first Ctrl and Alt cells use `(1, 1)` and
`(1, 11)`. These one-based operands agree with the native bank's five groups
of 20 records and record index `20 * (setID - 1) + index - 1`.
[Native user macro bank](https://github.com/XIVLegacy/xivl-client-structs/blob/5a948209c49e40a9b2994ebdaca441153eaf8658/docs/desktop-state-native-contract.md#user-macro-natives)

At PC 55, byte 952, `init` calls `setControlCommandCondition` for
`TabControl_ItemList` and `UILuaCommands.SelectionChangedOnce`. The
selection handler passes the delivered index to `updateIconPage` at
`root/proto2` PC 2, byte 2690. It keeps `work.setID`. For delivered index 0
it subtracts 10 from `work.index` when that index exceeds 10 (PC 9, byte
2718). For a nonzero delivered index it adds 10 when `work.index` is at most
10 (PC 13, byte 2734). The other paths retain `work.index`. PC 18, byte
2754, passes the stored set ID and resulting index to `changeMacroInfo`.
The HD form orders the direct tab items `TabItem_Ctrl` and `TabItem_Alt`.
[Tab declarations](https://github.com/XIVLegacy/xivl-client-data/blob/d51cc0f086220f56e5e629202d8135fa55c0afbf/docs/sqwt-user-macro-editor.md#tab-declarations)

The HD form merges `widget/UserMacroEditWidget.tpl` and selects its
`Style_TabControl` resource on `TabControl_ItemList`. In the decoded
template, the style at line 23 declares a `SelectionChanged` event at
line 25. Its action at line 26 requests
`UILuaCommands.SelectionChangedOnce` with `CommandParameter` set to
`{CommandParameter Int, %s}` and `PropertyName1` set to `SelectedIndex`.
The generic TabControl release path writes `SelectedIndex` for a qualified
header source. The declaration supplies the intended command and operand
for this form.
[TabControl release to SelectedIndex](https://github.com/XIVLegacy/xivl-decomp/blob/5fe072ee138652e7e66d08798af74885af1470ce/docs/input/sqwt-tab-header-selection.md#release-to-selectedindex)

When a macro cell delivers `UILuaCommands.Operate`,
`processUICommandOperate` uses the two delivered parameters as the set ID
and index. Its cell path exits for a nil set ID
at `root/proto1` PCs 64-65, bytes 2098-2102. If both operands match the
current selection, it requests focus on `TextBox_ChatInput_UserMacroTitle`
at PC 76, byte 2146. Otherwise it forwards the pair to `changeMacroInfo` at
PC 81, byte 2166.

When either operand differs, `changeMacroInfo` calls `updateMacroInfo`
for the old selection at `root/proto5` PC 9, byte 3410, and clears its
selected cursor at PC 16, byte 3438. After those calls return, PCs 18 and
20, bytes 3446 and 3454, store the new set ID and index. The following
requests use the new pair.

| `root/proto5` getter PC and byte | Request | Use of the returned value |
| --- | --- | --- |
| 25, 3474 | `_getUserMacroTitle(setID,index)` | `setText` on `TextBox_ChatInput_UserMacroTitle` at PC 29, byte 3490 |
| 33, 3506 | `getMacroIcon(setID,index)` | `setIconData` on `Button_SelectedIconDisplay` with the title at PC 38, byte 3526 |
| 48, 3566 | `_getUserMacroData(setID,index,line)` for lines 1 through 10 | `setText` on `TextBox_ChatInput_WriteMacro_<line>` at PC 56, byte 3598 |

`getMacroIcon` calls `_getUserMacroIcon` with that pair at `root/proto8`
PC 4, byte 4811. It adds 41000 to a positive returned value (PCs 7-8,
bytes 4823-4827). `updateIconPage` uses the same title and icon requests for
each visible cell, adding 0 to the cell number for Ctrl or 10 for Alt.
Its calls to `getMacroIcon` and `_getUserMacroTitle` are at `root/proto9`
PCs 27 and 32, bytes 5056 and 5076.

The ordinal for `TextBlock_MacroNumber` is `(setID - 1) * 10 + cell`.
`changeMacroInfo` computes it at PCs 58-64, bytes 3606-3630, and passes text
key 228, the ordinal, and the total 50 to `setText` at PC 70, byte 3654. It
then requests the new selected cursor at PC 75, byte 3674. `getButtonName`
selects the Ctrl name when the stored index is at most 10 and uses the Alt
name with `index - 10` otherwise (`root/proto12` PCs 0 and 18, bytes 5674
and 5746).

This bytecode establishes the subscriptions, delivered operands, and request
order. Native tab and button delivery, rich text reconstruction, and paint
require evidence from their respective consumers.

## Icon chooser lifecycle

The child script is `client/script/n1635q/pr5sx97sv17vwy1rqn1635q.le.lpb`
from the same retail build. Apply the LPB reader above to this input.

| Child input | Bytes | SHA-256 |
| --- | ---: | --- |
| Original LPB | 2248 | `656735701dc35d7e007e07fb195fae5ccd3274328ed4005e17e1940e7e80f776` |
| Decoded Lua 5.1 chunk | 2235 | `4c472b9367dc62f748d3168f325e785d7d92530c3042105b6c4a93529688052f` |

In the editor's `processUICommandOperate`, the sender comparison for
`Button_SelectedIconDisplay` is at `root/proto1` PC 1, byte 1846. This branch
requests the existing child by name at PC 5, byte 1862. It reads the current
group and index from `work` for `_getUserMacroIcon` at PC 12, byte 1890,
passes the returned value to the child's `setIconID` at PC 15, byte 1902,
and calls the child's `show` at PC 17, byte 1910.

In the child chunk, the class binds `init`, `processUICommandOperate`,
`processUICommandClose`, `updatePageNum`, and `setIconID` to
`root/proto0` through `root/proto4` in that order. The following PCs and byte
offsets are in that chunk.

| Prototype and location | Request or write |
| --- | --- |
| `proto0` PC 27, byte 470 | Assign each of the 25 icon buttons a command parameter equal to its one-based cell number. |
| `proto0` PC 44, byte 538 | Request modal state with true, then set both pageIndex and iconIndex to 1 at PCs 46 and 48. |
| `proto0` PCs 54 and 58, bytes 578 and 594 | Write PageMax as the decimal text for 12 and Slash as the literal slash. |
| `proto1` PC 5, byte 1041 | Footer Close requests Hide. The separate WidgetClose handler also requests Hide at `proto2` PC 1, byte 1498. |
| `proto1` PCs 12-21 and 29-38, bytes 1069-1105 and 1137-1173 | Left decrements the page or wraps to 12. Right increments it or wraps to 1. A pager action requests an update at PC 62, byte 1269. |
| `proto1` PCs 45-56, bytes 1201-1245 | With a non-nil cell operand, obtain the parent, call its `setMacroIcon` with `25 * (pageIndex - 1) + cell - 1`, then request Hide. |
| `proto4` PCs 0-9, bytes 1959-1995 | Set the page to `floor(iconID / 25) + 1` and request an update. |

`updatePageNum` writes the decimal page number at `proto3` PC 6, byte 1580,
then walks cells 1 through 25. For each
`Button_Icon_<cell>:IconControl_Icon` the icon index is
`25 * (pageIndex - 1) + cell - 1`. Index zero requests icon 0 and
visibility false at PCs 26 and 30, bytes 1660 and 1676. A nonzero index
requests icon `41000 + index` and visibility true at PCs 36 and 40,
bytes 1700 and 1716.

The editor's `setMacroIcon` reads the current set and index at
`root/proto7` PCs 0-3. It passes that pair and the returned icon to
`_setUserMacroIcon` at PC 9, byte 4523. It reads the display ID at
PC 13, byte 4539. The two `setIconData` calls at PCs 17 and 25,
bytes 4555 and 4587, pass only the control path and display ID after the
receiver. The first path is `Button_SelectedIconDisplay`. The second
comes from `getButtonName` at PC 21.

The editor binds `setIconData` to `root/proto10`. PC 5, byte 5342,
requests `setIconWithVisibility` for the path's
`:IconControl_SelecedIcon` part. PC 6 checks the title operand. The two
calls above omit that operand, so they skip the `:TextBlock_MacroTitle`
write at PC 13, byte 5374. The picker asks to hide after the parent setter
returns. The editor's closing path separately reads the text fields and
requests persistence.

The shared setter belongs to `widget/widgetbaseclass_common`, carrier
`client/script/n1635q/n1635q89r57y9rr_7vxxvw.le.lpb`. It is 32996 bytes
with SHA-256 `c549f746370366f9827570ee22201516e07a05d91829ca643a2e2ec0c73bcf3c`.
Its decoded chunk is 32983 bytes with SHA-256
`7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b276546af4e6a5de5f`.
Root PC 299 assigns `setIconWithVisibility` to `root/proto99`, code
starting at byte `0x5833`. That method checks the display ID for nil or
zero at PCs 0 and 2. Either takes the `setHidden` call at PCs 4-6
without an icon write. The other arm calls `setIcon` at PCs 8-11, then
calls `setVisibility` with true at PCs 12-15 on the same control. Thus the
positive editor setter requests both the display ID and the visible state.

The child script operations above establish requested state, properties and
payloads. The
[HD chooser declarations](https://github.com/XIVLegacy/xivl-client-data/blob/d51cc0f086220f56e5e629202d8135fa55c0afbf/docs/sqwt-user-macro-editor.md#icon-chooser-pager-declarations)
identify the pager gestures and button layout. Gesture delivery and live
paint still depend on the consumers.

## Title text change

The HD title TextBox selects `Style_TextBox` in the pinned editor
dictionary. The style's only trigger is a `TextChanged` event with an
`ExecuteCommandAction` for `UILuaCommands.TextChanged`. The action
declares no target or parameter. The primary title TextBox declares
`MaxLength=16`, `CaretIndex=0` and `CharacterCasing=Normal`.
[Installed title fields](https://github.com/XIVLegacy/xivl-client-data/blob/ed8c3ac3f29cb185b4ded2c572ce25f4b416c2df/docs/sqwt-user-macro-editor.md#title-input-declarations).

In `root/proto0`, PCs 56-59 (`0x03BC` through `0x03C8`) request
the TextChanged subscription on `TextBox_ChatInput_UserMacroTitle`.
The class assigns `processUICommandDefault` to `root/proto3` at
root PCs 16-18. That handler compares the delivered command with
`UILuaCommands.TextChanged` at PC 1 (`0x0B51`). It does not read the
sender or command parameter on that branch.

| PC in `root/proto3` | Decoded offset | Request |
| ---: | ---: | --- |
| 8 | `0x0B6D` | `getButtonName(work.setID,work.index)` |
| 11 | `0x0B79` | `getText("TextBox_ChatInput_UserMacroTitle")` |
| 17 | `0x0B91` | Write that text to the returned button's `TextBlock_MacroTitle` |
| 23 | `0x0BA9` | Write the same text to `Button_SelectedIconDisplay:TextBlock_MacroTitle` |

The handler requests visible caption updates. The record write and
save use the selection and close paths.
Text admission, caret movement and event delivery depend on the native
TextBox and command routes.

## Closing reads and save order

`processClosing` calls `self:updateMacroInfo()` at `root/proto4` PC 1,
decoded byte 3254. Only after normal return does PC 4, byte 3266, request
`desktopWidget:_saveUserMacro()`. Both calls discard every result. There is
no local catch or result test between them.

`updateMacroInfo` performs these requests in order:

| `root/proto6` PC | Byte offset | Request after the receiver | Results retained |
| ---: | ---: | --- | --- |
| 6 | 4118 | `getFixedText("TextBox_ChatInput_UserMacroTitle")` | one, T |
| 12 | 4142 | `_setUserMacroTitle(self.work.setID,self.work.index,T)` on Desktop | none |
| 23 | 4186 | `getFixedText("TextBox_ChatInput_WriteMacro_" .. tostring(i))` | one, L |
| 30 | 4214 | `_setUserMacroData(self.work.setID,self.work.index,i,L)` on Desktop | none |

The numeric loop at PC 16, byte 4158, uses start 1, limit 10 and step 1.
Thus the line-name prefix is exactly `TextBox_ChatInput_WriteMacro_` and the
requests cover suffixes 1 through 10 in order. Each setter receives fresh
setID and index reads. The title and line getter results are forwarded
unchanged, including nil. No local nil test or string conversion protects
the setters. A getter or setter error prevents the later requests and save.

## Conditional Text2 join

The published
[fixed-text getter](https://github.com/XIVLegacy/xivl-decomp/blob/b096787e7962c0cc20834a80bc814e037504212e/docs/script/main-menu-command-route.md#key-bindings)
identifies WidgetBase common `main/f92` PCs 0 through 3 as reading `Text2`
through `getControlProperty`. This supplies the property name when that
shared binding is selected. It does not identify a live control.

[AT-ENTER-019](https://github.com/XIVLegacy/xivl-client-structs/blob/c91421e20b4ccdb32716d57c4b975c7c963e5d08/docs/autotranslate-selection-contract.md#recovered-chat-boundary)
records the textual TextBox extension choosing RaptureTextBox for a Name
containing `_ChatInput`, under the registry, allocation and lifetime guards.
The macro title and line names above contain that substring. Actual current
construction and attachment remain prerequisites.

[AT-COMP-008](https://github.com/XIVLegacy/xivl-client-structs/blob/c91421e20b4ccdb32716d57c4b975c7c963e5d08/docs/autotranslate-selection-contract.md#native-completion-boundary)
records plain source-text copying when the retained vector is empty. A
nonempty vector reconstructs retained controls. The source/cache choice and
flag/comparison guards remain part of the getter contract. A live editor
read depends on its current receiver, vector and cache state.
