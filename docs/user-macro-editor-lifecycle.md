# User macro editor initial and close requests

`UserMacroEditWidget` requests its initial macro fields and an icon-list
child. Its closing callback reads the title and ten lines before requesting
a macro save. These are static calls from the shipped Lua 5.1 bytecode,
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
The named form declarations below are measured separately from that script.

| Carrier under `client/sqwt/widget` | Input bytes | Input SHA-256 | Decoded XML bytes | Decoded XML SHA-256 |
| --- | ---: | --- | ---: | --- |
| `ConfigWidget.form` | 2930 | `2029f43c19dd567ad11946553ba09520fe8f4860bfa85c57ae0f00409d972cbf` | 2922 | `6114add8a5e292997ae903575e7c73a044275826ad83cf2275b51f970381ad45` |
| `UserMacroEditWidget.form` | 31843 | `31905dcee229640cbc863a606189e6e86c2be6dd2f0bf773f1bdc604378b0a34` | 31835 | `a54ce2216dda6f4d533a5272fa55ba128b450da37f5c2d9d0e7fde3cfbd34254` |

`ConfigWidget.form` declares childless `Button_Macro` with Command
`UILuaCommands.Operate`, Content `@1316`, SqwtStyle `BTN_basis` and no
CommandTarget. The macro editor root selects the resource key
`ControlTemplate_Window_WINBasisWithTitle`. These declarations do not
establish effective template selection or a physical click recipient.

Reproduce the form observation with `xivl extract-resource <named-form>
--output <private-output> --as sqwt`, following the
[resource extractor](https://github.com/XIVLegacy/xivl-tools/blob/f2a9a2b5a6a4c450458db7a493c25fcdcd70aca0/docs/resource-extraction.md#extract-one-resource).
Check the original and `payloads/decoded.xml` hashes, then parse the decoded
XML and select the named button and root Template property element. Keep
the extracted payloads private.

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
