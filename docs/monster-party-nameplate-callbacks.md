# Monster party nameplate callbacks

`MonsterPartyGroup` reruns the depiction judge on its members from four
methods. This page records when each one judges. It does not establish when the
engine calls them or what the judge draws.

## Identity

The script is `group/partygroup/monsterpartygroup`, a subclass of
`PartyGroupBaseClass`. Its decoded payload SHA-256 is
`C227D4B6BD15E8CAFDF7CF8890F4D6F35019E36B0AC7BC886581B9637A143ED6` in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json), and the
SHA-256 of its 193-line canonical decompiler output is
`281E870EEB84C8E2F495DF043E5C678AEEF905E076446B8772039692A0317D2C` in
[`scripts.json`](../manifests/scripts.json). Line locators below are those of
the [call index](../lua/scripts/group/partygroup/monsterpartygroup.calls.json).

## Judge calls

The judge is the one `getDepictionJudge` returns for
`worldMaster:_getMyPlayer()`. Each call passes a member to `judgeNameplate`.

| Method | Members judged | Gate | Lines |
| --- | --- | --- | --- |
| `_onUpdateGroupInformation` | Every member for which `_isExistInClientMember` is true | None after the superclass call | 149-182 |
| `_onUpdateMember` | The member argument, when it is a `CharaBaseClass` instance | The viewer's occupancy test | 63-99 |
| `_onUpdateMemberInformation` | The member at the argument index, when it exists in the client | The viewer's occupancy test | 105-143 |
| `initAsPartyGroup` | Every member for which `_isExistInClientMember` is true | The viewer's occupancy test | 18-48 |

The viewer's occupancy test compares the result of `_getOccupancyGroup` on the
group `getPlayerParty` returns with the monster group itself. It reads the pair
of the viewer's player party, not the pair of the monster group.

`_onUpdateGroupInformation` calls the superclass method of the same name with
its one argument before the member walk. It does not read the argument
otherwise.

The native route that raises `_onUpdateGroupInformation` when the occupancy
pair of a group changes is in xivl-decomp
`docs/net/group-occupancy-apply.md`.
