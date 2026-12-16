# ActionMenu show rule

The stock Desktop script decides whether the ActionMenu root (static widget 7)
is shown. `ActionMenuWidget` itself holds no show or hide arm for its root. The
rule below is read from the decoded `widget/desktopwidget_connector` of client
build `2012.09.19.0001`, pinned in [scripts.json](../manifests/scripts.json)
(660617 bytes, SHA-256
`9C33F21C1F70A0056147E716D53300634EFABE5B744EF6E8690114DB21613A01`).
Line numbers are those of the canonical decoded extraction. The
[corpus contract](../lua/README.md) defines that extraction and its private
boundary.

## Predicate

`desktopwidget_connector.lua:9463-9482`, `isShowActionMenu`, returns true when
`getConfigFlag(1)` is true. Otherwise it returns `isMainTargetDecided`, which
returns `work.mainTargetDecidedFlag` (`1576-1584`).

`getConfigFlag(index)` (`24120-24133`) returns true only when `getConfigWork`
for that index equals integer 1. Work index 1 is Lua group 1 key 1, the record
`nohide_action` with default 0
(`xivl-decomp:docs/script/desktop-user-config-reads.md`, "Work index map", and
`xivl-client-structs:docs/user-config-store-contract.md`, "Group 0, Lua
group 1"). A character with the System Action Bar switch clear therefore
satisfies the predicate only while a main target is decided.

## Update arm

`desktopwidget_connector.lua:9484-9578`, `updateActionMenuWidget(a, b, c)`:

- A non-nil `a` refreshes the slots through `updateReadyCommand` and
  `updateActionMenu` when `a` is true, then calls `updateActionMenuEnabled`
  with the main target.
- A non-nil `b` selects the arm. With `b` true and `isSubTargetSelectMode`
  false, the root `show` runs. With `b` false, or in sub target select mode,
  and `getConfigFlag(1)` false, the root `hide` runs unless `isShowMacro` is
  true. With `getConfigFlag(1)` true, the root is left shown and keyboard
  focus returns to the Desktop when the root held it and no macro bar is
  shown.
- A third argument other than true lets the call also set the main target
  cursor status and change keyboard focus.

A call that passes `b` nil changes nothing about root visibility. Most
callers pass only the first argument false.

## Callers that set `b`

| Caller | Lines | `b` |
|---|---|---|
| `initializeParameterforStaticWidget`, from `DesktopWidget.init` | 8305-8332 | `getConfigFlag(1)`, third argument true |
| `_onTargetDecided` target-decided arms | 2999-3171 (calls at 3127 and 3136) | true |
| `UILuaCommands.ActionMenu` command arm | 4795-4807 | true |
| System switch change for work 1 | 23900-23913 | `isShowActionMenu()`, third argument true |
| Macro bar arms | 3436-3452, 3880-3893, 3896-3912 | false for the hide arms, true for the show arm |
| Other arms that pass a first argument and `b` false | 2610-2640, 3040-3044, 5536-5545, 5610-5620 | false |

## Consequence

At desktop init with `nohide_action` at its default 0, the update arm hides the
root. The root stays hidden until a main target is decided through
`_onTargetDecided`, the `UILuaCommands.ActionMenu` command runs, or the System
Action Bar switch is set. A cleared target returns it to hidden when the switch
is clear. This page does not establish what the native side does with the
Visibility of the root form beyond the script calls, nor the retail frame at
which the first `_onTargetDecided` arrives after login.
