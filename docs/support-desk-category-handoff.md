# Support Desk category handoff

The Support Desk opens its Information child through a topic button. That
child has the literal opener for the GM Call child. The GM Call script
reads category content from its list maker after a signal on the form.

## Identity and reproduction

These static requests come from retail build `2012.09.19.0001`. Paths
are relative to `client/script`. The [LPB manifest](../manifests/retail_lua_coverage.json)
pins the carrier and decoded SHA-256 values.

| Class | Carrier | Carrier bytes | Decoded bytes | Decoded SHA-256 |
| --- | --- | ---: | ---: | --- |
| SupportDeskWidget | `n1635q/rpuuvsq65rzn1635q.le.lpb` | 5811 | 5798 | `294495003b3cf575e3c071dc3c0e5aec12b7536e7e959d061590a9ad3e5d85f5` |
| SupportDeskInformationWidget | `n1635q/rpuuvsq65rz1w4vsx9q1vwn1635q.le.lpb` | 2919 | 2906 | `3d49f42a56df4b396da9e466a78afc981038aa62b0c23c8c4cf4de48f54af405` |
| SupportDeskGMCallWidget | `n1635q/rpuuvsq65rz3x79yyn1635q.le.lpb` | 4695 | 4682 | `484557053374767e7ebe5d61809b3b4ea8dda1f1da92b76832821b0b1548a94d` |

Check the original bytes and decode with `tools/retail_script.py`
`decode_lpb`. Read the instructions with `ChunkReader` and `instruction`
in `tools/build_quest_contracts.py`. PCs and decoded offsets below start
at zero.

## Information and GM Call openers

The SupportDeskWidget command handler `root/proto5` tests
`UILuaCommands.Operate` and sender `Button_Header` at PCs 20 and 22
(`0x0F3B` and `0x0F43`). It stores the delivered first operand in
`work.index` and calls `getContent` at PCs 24-27. At PC 38
(`0x0F83`) it requests `desktopWidget:openChildWidget` with
`SupportDeskInformationWidget`, the Support Desk instance, true, the
first operand and the Support Desk instance again.

Information initializes `work.uieventok` to false in `root/proto0`
at PC 13 (`0x01AC`). It registers `Button_Call` for Operate and
PropertyChanged at PCs 24-28 and 34-38. Its `root/proto5` handles
PropertyChanged with signal 2 by setting `work.uieventok` to true and
writing signal 10 at PCs 0-10 (`0x07FF` through `0x0827`).
Its Operate path tests `Button_Call` and true `work.uieventok` at
PCs 89-94, then requests `desktopWidget:openChildWidget` with
`SupportDeskGMCallWidget`, the Information instance and true at PC 100
(`0x098F`).

Compare exact case-insensitive string constants in the 2,671
manifest-listed English chunks with verified carrier and decoded hashes.
The GM Call class literal occurs in its own root and in the Information
opener above. Computed names and native callers are outside this check.

## Category row activation

GM Call's `root/proto0` hides `Kind_1` through `Kind_8` at PCs
86-99. It disables Send and the category, sets `ComboBox_Kind`
`IntData.Value1` to -1 and requests signal 1 at PCs 100-116
(`0x035E` through `0x039E`). The signal accessor reads and writes
`Button_Send` `IntData.Value2` in `root/proto2` and `root/proto3`.
The initialization subscribes `Button_Send` to PropertyChanged and
`ComboBox_Kind` to SelectComboBoxItem at PCs 76-85.

In `root/proto7` at PCs 0-17 (`0x0AE4` through `0x0B28`),
PropertyChanged with signal 2 calls `makeKindmenu`, requests enabling
the category, sets `work.uieventok` true and requests signal 10.
`makeKindmenu` is `root/proto5`. It reads `Kind_Maker.Count` at
PC 4 (`0x0831`). Its nonzero branch iterates from 1 to Count. Each
iteration reads `kindtext` with the zero-based index at PC 20
(`0x0871`), writes the returned value through `setContent` on
`Kind_<index plus one>` at PC 29 (`0x0895`), and requests showing
that item at PC 33 (`0x08A5`). The zero-count helper branch requests
disabling the category. The signal-2 caller separately requests enabling
it after the helper returns.

The same corpus scan finds `Kind_Maker` only in `makeKindmenu` and
the GM Call class's `makeTestList` helper. The latter writes locally
constructed test strings at `root/proto8` PC 17 (`0x118B`) and
requests an update at PC 21 (`0x119B`). The three class chunks have
no literal call to that helper. Normal category producers, the native
PropertyChanged delivery, and observed support-service behavior remain
outside this script contract.
