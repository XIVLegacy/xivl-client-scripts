# Net status change callbacks

`CharaBaseClass` judges the nameplate of the receiver in both net status
change callbacks and then tells the desktop widget.

## Calls

| Method | Calls in order |
| --- | --- |
| `_onChangeNetStatUser(self, index, new, old)` | `worldMaster:_getMyPlayer():getDepictionJudge():judgeNameplate(self)`, then `desktopWidget:processCharacterActorNetStatUserUpdated(self, index, new, old)` |
| `_onChangeNetStatSystem(self, index, new, old)` | `worldMaster:_getMyPlayer():getDepictionJudge():judgeNameplate(self)`, then `desktopWidget:processCharacterActorNetStatSystemUpdated(self, index, new, old)` |

Each body begins with a jump over a `RETURN`. Neither body branches on
`index`, `new` or `old`, so every raise judges the receiver.
`_onChangeSystemFlag` calls `judgeNameplate(self)` and no desktop method.

The client code that raises the callbacks, and the status bits that raise
them, are described in
[player nameplate icons](https://github.com/XIVLegacy/xivl-decomp/blob/main/docs/actor/player-nameplate-icons.md#net-status-change-callbacks).
The bodies do not establish when a server changes those bits.

## Source identity

Extraction `2012.09.19.0001`, class file `chara/charabaseclass`. The system
method is prototype `main/f35` and the user method is `main/f36`. In both,
`judgeNameplate` is called at zero-based PC 9 and the desktop method at
PC 16.

| Artifact | SHA-256 |
| --- | --- |
| `729s9/729s989r57y9rr.le.lpb` | `c7cd1dad84f7d9b723f5a10fb66108da9d9d6ef5d7c15186b48ec55092465238` |
| Decoded chunk, 13,808 bytes | `101cafa86ebcb362b502e47dd33e262ede31b4939cc7fe945ab571e1afd0d3a9` |
| `chara/charabaseclass.lua` | `f17b3e62a137d8f524ba88d55296e1fb064512dc803f7a85dc980dd4bcbc9625` |
