# Desktop target cursor image values

`DesktopWidget` picks the image number it passes to `_setTargetCursorImage`
for the main target cursor from the target mode and a decided flag. This page
records which script paths store each number. What the native setter does with
a number is recorded in
`xivl-decomp:docs/resource/target-cursor-visual-source.md`, "Image arms and
installed pieces".

## Source identity and method

The inputs are the connector chunk of
[Desktop target shortcut commands](desktop-target-shortcut-commands.md#source-identity-and-method),
build `2012.09.19.0001`. Line numbers are those of the decoded
`widget/desktopwidget_connector.lua` that `tools/retail_script.py` produces,
which are also the numbers in
`lua/scripts/widget/desktopwidget_connector.calls.json`. The three
`_setTargetCursorImage` calls are at lines 1161, 1191 and 1568.

## Image values

STATIC.

| Function (lines) | Call | Image |
| --- | --- | --- |
| `initializeTargetCursor` (1154-1245) | `_setTargetCursorImage(1, 1)` at 1161 | 1 |
| `initializeTargetCursor` | `_setTargetCursorImage(n, 3)` at 1191 for each `n` in `work.subTargetCursorIndex`, set to `2 + i` for the zero-based entry `i` | 3 |
| `setMainTargetCursorStatus(decided)` (1538-1574) | `_setTargetCursorImage(1, work.mainTargetCursorImage + (decided and 1 or 0))` at 1568 | the stored image or the stored image plus 1 |

`initializeTargetCursor` also stores `work.mainTargetCursorImage = 1` and
`work.mainTargetDecidedFlag = false`, calls `_initTargetCursors(2)`,
`_setCurrentTargetCursor(1)` and `_setAllTargetCursorMask(false)` after storing
`work.targetCursorMask = false`, and sets `work.targetMode` from
`getDefaultTargetMode`.

`setTargetMode(mode)` (4611-4711) stores `work.mainTargetCursorImage` and then
calls `setMainTargetCursorStatus(false)` at 4680, before it selects its
target.

| Mode | Stored image | Target selected |
| ---: | ---: | --- |
| 1 | 1 | none, then the `RaptureCommands.ChangeTargetNext` desktop command |
| 2 | 1 | the local player |
| 3 | 6 | the local player |
| 4 | 4 | `work.oldTarget` of the mode when it checks as an actor and `isInvalidEnmityTarget` is false, otherwise none and the desktop command |

`setMainTargetCursorStatus(decided)` stores `work.mainTargetDecidedFlag`
first. A true value with the local player in active mode then calls
`requestAutoLockonTarget`. Its other arm calls `cancelLockon` only when the
stored flag is true, which the store has just prevented for a non-true
argument. Both precede the image call.

`updateActionMenuWidget(a, b, c)` (9485-9578) calls
`setMainTargetCursorStatus(d)` at 9520 when `b` is not nil and `c` is not
true, with `d` true only when `b` is true and `isSubTargetSelectMode` is
false. `maskAllTargetCursorDisplay(mask)` (1587-1598) stores
`work.targetCursorMask` and calls `_setAllTargetCursorMask(mask)`. The callers
of these two functions are not enumerated here.

So an ordinary or player target reads image 1 or, decided, 2. An enemy mode
target reads 4 or 5. A party mode target reads 6 or 7. A sub-target cursor
reads 3. The script never calls the setter with another value.
