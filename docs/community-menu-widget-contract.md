# CommunityMenuWidget list openers and child lifetime

`CommunityMenuWidget` is the window main menu row 9 opens
([main menu route](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/script/main-menu-command-route.md#community-menu-close)).
Its form has two Buttons, `Button_AddressList` and `Button_IgnoreList`. This page
records the Operate arms that open the two list windows, what the desktop
connector does to the opening window, and how a Cancel reaches the child. It
covers local script requests only. It does not establish list contents, server
traffic or native window ordering.

## Identity

- LPB `n1635q/7vxxpw1qlx5wpn1635q.le.lpb`, 1,210 bytes, SHA-256
  `B64803FDFC9A8BE150BC015AF58B16A67B0EDAA5395854705579DD96AC3ADC14`
  (`manifests/retail_lua_coverage.json:25863-25866`).
- Decoded Lua 5.1 payload, 1,197 bytes, SHA-256
  `832761807F87D257C46D9FCED14243F0C7226E85E34329EC1829CDB1BAC384AA`
  (`manifests/retail_lua_coverage.json:25871`).
- Canonical decompile `lua/scripts/widget/communitymenuwidget.lua`, 2,375 bytes,
  107 LF lines (`manifests/scripts.json:15267-15270`).
- Desktop connector `n1635q/65rzqvun1635q_7vww57qvs.le.lpb`, 213,487 bytes,
  SHA-256 `0F8CA1585BB97C40D36CBF120DD3F6FA6351927C4530E3FAD76A71582AF95425`.

PCs are zero-based instruction indices of one function in the listing of the
pinned `unluac_2025_12_23.jar --disassemble`. `main/f<N>` names the direct child
prototypes of a chunk root in listing order.

## Operate arms

OBSERVED. `widget/communitymenuwidget` `main/f0` (`init`) calls
`setCancelCondition` and `setCloseCondition` (PCs 3 to 6) and requests a
condition-5 `UILuaCommands.Operate` for `Button_AddressList` and for
`Button_IgnoreList` (PCs 7 to 16), then modal and drag true (PCs 17 to 22).

OBSERVED. `main/f2` (`processUICommandEvent`) with the Operate command (PC 14):

| Control (A2) | PCs | Request |
|---|---|---|
| `Button_AddressList` | 16 to 26 | `desktopWidget:openChildWidget("AddressListWidget", self, true)` |
| `Button_IgnoreList` | 27 to 37 | `desktopWidget:openChildWidget("IgnoreListWidget", self, true)` |

Each request keeps one result and returns it when it is not nil (PCs 24 to 26
and 35 to 37). The WidgetClose and Cancel commands (PCs 0 to 13) call
`desktopWidget:closeWidgetDirect(self)`. The earlier
[main menu page](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/script/main-menu-command-route.md#community-menu-close)
describes the close arms alone.

## Child open

OBSERVED. In the desktop connector, `openChildWidget` (`main/f536` PCs 0 to 9)
reads the receiver's `getWidgetIndex` and tail-calls `openWidget` (`main/f523`)
with that index, the name, a nil, the receiver as parent and the true flag.
`openWidget` skips its occupied-slot refusal when that flag is not nil, then
calls `openWidgetLocal` (`main/f522`).

OBSERVED. `openWidgetLocal` reads the parent's `isShow` and `getInputEnable`
(PCs 8 to 16), calls `commandCreateWidget` (PCs 23 to 32) and, on a true result
with a shown parent, calls `parent:setInputEnable(false)` (PCs 35 to 43). It
issues no hide request for the parent. The parent stays shown with its input
disabled while the child exists.

OBSERVED. `closeWidgetDirect` reaches `closeWidgetLocal`, which reaches
`closeWidgetRecursive` (`main/f525`). That function collects the children,
closes each recursively and then closes the widget itself, so closing the
Community Menu closes a list child first.

## Cancel on the child

OBSERVED. `AddressListWidget` and `IgnoreListWidget` both install the
condition-5 `_widget` Cancel through `setCancelCondition()`. Their
`processUICommandEvent` sends a Cancel from any control other than
`ListBox_Address` to `setSignal(11)` and `closeWidgetDirect(self)`. A Cancel
from `ListBox_Address` closes the same way only when `getAddressListMax` is 200
and otherwise moves focus to `Button_Add`
([address list](address-list-widget-contract.md),
[ignore list](ignore-list-widget-contract.md)).

STATIC. Cancel bubbles from the keyboard-focused element to its own window and
that window consumes it, so only the focused window acts
([Escape routing](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/input/escape-key-routing.md#focus-in-a-widget-window)).

INFERRED. After the child opens, it is the window that holds keyboard focus,
because it is the new modal window and the parent's input is disabled. Retail
focus after an open was not observed. Under that link an Escape reaches the
list child and not the Community Menu, whose Cancel arm is the one above.

## Limits

- The order in which the Desktop draws a parent and its child is not traced
  here.
- The focus change on open is INFERRED as above.
- The list contents and their server requests are outside this page.
