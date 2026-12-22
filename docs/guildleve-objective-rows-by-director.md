# Guildleve objective rows by Director class

Each guildleve Director class decides which objective rows the client draws
and which work values each row reads. This page covers the row data,
condition, state and parameter methods of every `GuildleveBaseClass` family
class under `lua/scripts/director/guildleve/`. It states what the client consumes. It
does not establish which class a server selects for a guildleve ID, or what
values a server sends.

The [base row contract](content-director-ui-contracts.md#guildleve-execution-widget-rows)
owns the base four rows, the `uiState` values and the condition icons. The
[Detect and Survive row 5](content-director-ui-contracts.md#detect-and-survive-row-5)
and [GatherNormal](guildleve-gather-normal-contract.md) contracts own those
rows. They are listed here only for comparison.

## Reading the grouped index tests

The recovered Lua often shows empty branches followed by one equality test,
such as `index == 4`. In the retail bytecode all the earlier equality tests
jump to the same body. For example,
`PrivateGLFreeGoNormal.getArticleDataOnGuildleveInfo` (`root/proto2`, zero
based PCs 6 to 30) sends indices 1, 2 and 3 to the `enemy` body and index 4 to
the `time` body. The index ranges below come from the bytecode, not from the
decompiled branch shape. [RequestDirector](#requestdirector) rows follow the
same rule.

## What the widget does with a row type

`GuildleveExecutionWidget.setArticleType` receives the type and up to three
parameters, called `p1`, `p2` and `p3` here.

| Type | `getArticleTypeForInfo` key | Widget elements written |
| ---: | --- | --- |
| 0 | none | All row value elements hidden |
| 1 | `number` | `p1` as text in `TextBlock_Bunbo_<row>` |
| 2 | `get`, `fraction` | `p1` in `TextBlock_Bunshi_<row>`, `p2` in `TextBlock_Bunbo_<row>` |
| 3 | `time` | Row timer control with `p1`, `p2` and `p3` |
| 4 | `bar` | Progress bar value `p1`, maximum `p2`, no text |
| 6 | `smash`, `barFraction` | As type 2, plus a progress bar with value `p1` and maximum `p2` |

Source: `lua/scripts/widget/guildleveexecutionwidget.lua`, `setArticleType`.

## Rows per class

The text column gives the `worldMaster` row. Row 50001 selects a
display-name label and row 50002 an item-name label, both chosen through the
`guildleve` row by the label index shown. Row 50003 takes a `guildleveText` row ID. The column
mapping is in
`xivl-client-data:docs/message-operand-rows.md`.

In the State column, `ui` means the row state is `uiState[index]`.

| Class | Rows | Type | Text, label index | Condition | State | `p1`, `p2` |
| --- | --- | ---: | --- | ---: | --- | --- |
| Base: `PrivateGLBattleChaseNormal`, `ChaseSpecial`, `SweepNormal`, `SweepSpecial`, `SweepEpic`, `Tutorial`, `PrivateGLFreeGatherNormal` | 1-4 | 6 | 50001, index | 1 | ui | `aimNumNow`, `aimNum` |
| `CompanyleveSweepIntime` | 1-4 | 6 | 50001, index | 1 | ui | `aimNumNow`, `aimNum` |
| `PrivateGLBattleGatherNormal`, `GatherSpecial` | 1-4 | 6 | 50002, index | 2 | ui | `aimNumNow`, `aimNum` |
| `PrivateGLBattleOrbNormal`, `OrbRob` | 1-3 | 6 | 50002, index | 2 | ui | `aimNumNow`, `aimNum` |
| same | 4 | 6 | 50002, 4 | 1 | ui | `aimNumNow`, `aimNum` |
| `PrivateGLBattleSweepEpicInTime` | 1-3 | 6 | 50001, index | 1 | ui | `aimNumNow`, `aimNum` |
| same | 4 | 6 | 50002, 4 | 2 | ui | `aimNumNow`, `aimNum` |
| `PrivateGLBattleSweepEscort`, `SweepEpicEscort` | 1-3 | 6 | 50001, index | 1 | ui | `aimNumNow`, `aimNum` |
| same | 4 | 4 | 50001, 4 | 3 | ui | `npcHP`, 100 |
| `CompanyleveRescueNormal` | 1 | 4 | 50001, 1 | 3 | ui | `npcHP`, 100 |
| `PrivateGLFreeGoNormal` | 1-3 | 6 | 50001, index | 1 | ui | `aimNumNow`, `aimNum` |
| same | 4 | 3 | 50003, word text | 4 | Always `on` | See [timed row](#freego-timed-row) |
| `PrivateGLFreeFollowNormal` | 1 | 1 | 50002, 1 | 2 | ui | `aimNumNow` |
| `PrivateGLFreeGuideNormal`, `FreeGatherTown` | 1-4 | 1 | 50002, index | 2 | ui | `aimNumNow` |
| `PrivateGLHarvestFindPoint` | 1-4 | 2 | 50003, word text | 2 | ui | `aimNumNow`, `aimNum` |
| `PrivateGLHarvestItemGet` | 1-3 | 6 | 50002, index | 2 | ui | `aimNumNow`, `aimNum` |
| same | 4 | 6 | 50003, word text | 0 | ui | `aimNumNow`, `aimNum` |
| `PrivateGLBattleDetectNormal`, `HuntNormal`, `RoundNormal`, `SurviveNormal`, `CompanyleveDetectEmote` | 1-4 | 6 | 50001, index | 1 | ui | `aimNumNow`, `aimNum` |
| same | 5 | See [row 5](#row-5) | | | | |

A second or later name in a shared cell omits the repeated prefix.

"Word text" is column 19 of the guildleve's sheet row. The harvest, `FreeGo`,
`Round` and `Survive` classes retain it in temporary work `articleTextId` at
initialization.

For an index outside a class's listed rows, the class's own data method
returns type 0 with no text. The state method is separate. In
`PrivateGLFreeFollowNormal` and `CompanyleveRescueNormal` the base state
method still returns `uiState` for indices 1 to 4. The widget shows or hides a
row from the state alone, as the
[base row contract](content-director-ui-contracts.md#guildleve-execution-widget-rows)
records, so a state from 1 to 4 on such a row leaves it shown with its value
elements hidden.

`GuildleveTest1`, `GuildleveTest2` and `GuildleveTest3` inherit the base
rows. `GuildleveHarvestTest` overrides only the data method, with type 2,
`worldMaster` row 50003 and the literal word text 31001 for indices 1 to 4.

No class overrides the title or instruction method, so every class uses
`worldMaster` 33601 and 50089 with the guildleve ID. The base
`getTextIdForInfo` also maps `enemyParty` to 50099. No Director script passes
that key.

## Row 5

| Class | Type | Text | Condition | State | `p1`, `p2` |
| --- | ---: | --- | ---: | --- | --- |
| `PrivateGLBattleHuntNormal` | 1 | 50002, label index 4 | 2 | `on` when `searchNumber` > -1, else `off` | `searchNumber` |
| `CompanyleveDetectEmote` | 1 | 50002, label index 4 | 2 | `on` when `detectNumber` > -1, else `off` | `detectNumber` |
| `PrivateGLBattleRoundNormal` | 6 | 50003, word text | 0 | `on` while `roundNumber` < `roundNumberMax`, else `cleared` | `roundNumber`, `roundNumberMax` |
| `PrivateGLBattleDetectNormal` | 1 | 50002, label index 4 | 2 | See the linked contract | `detectNumber` |
| `PrivateGLBattleSurviveNormal` | 3 | 50003, word text | 4 | See the linked contract | See the linked contract |

The extra work is declared as `integer8` for `searchNumber`, `detectNumber`,
`roundNumber` and `roundNumberMax`.

## FreeGo timed row

`PrivateGLFreeGoNormal` row 4 has the same parameter rules as Survive row 5.
It declares `surviveStop` as `boolean` and `surviveTime` and
`surviveStartTime` as `integer16`. While `surviveStop` is true, `p1` and `p2`
are both `surviveTime`. Otherwise `p2` is 0 and `p1` is
`surviveTime - (serverTime - (startTime + surviveStartTime))`, with a floor of
0. `p3` is 10 in both cases. Unlike Survive, this row does not turn
`cleared` when `surviveTime` is 0.

## Work values and redraw triggers

All classes read `guildleveWork.startTime`, `signal`, `uiState` and the marker
fields through the base class. Values in addition to `uiState` are:

| Class group | Row values read | Extra update that redraws |
| --- | --- | --- |
| Base-shaped rows | `aimNum[1..4]`, `aimNumNow[1..4]` | None |
| Follow | `aimNumNow[1]` | None |
| Guide | `aimNumNow[1..4]` | None |
| GatherTown | `aimNumNow[1..4]` | `mapSize` redraws minimap markers |
| Rescue | `npcHP` | `npcHP` redraws row 1 |
| Escort, EpicEscort | Slots 1-3, `npcHP` | `npcHP` redraws row 4 |
| FreeGo | Slots 1-3, survive fields | Survive fields redraw row 4 |
| Hunt, DetectEmote, Detect | Slots 1-4, search or detect number | That number redraws row 5 |
| Round, Survive | Slots 1-4, round or survive fields | Those fields redraw row 5 |

`npcHP` is an `integer8` in the Director's `work` table, not in
`guildleveWork`. `mapSize` is an `integer8` synced value.

These extra updates use a tag named `info`. `DirectorBaseClass._onUpdateWork`
routes a `work` update to `processUIUpdate`, and each listed class redraws
only for that tag and only while the start time is positive. The base
`processUpdateWork` comparison of `aimNumNow` and `uiState`, described in the
linked base row contract, runs only while the start time is positive or
`signal` is -1.

`CompanyleveRescueNormal`, `PrivateGLBattleSweepEscort` and
`PrivateGLBattleSweepEpicInTime` load text banks 7728, 10616 and 10576 at
initialization. None of their row methods selects text from those banks.

## RequestDirector

`RequestDirector` reports seven rows. It uses `uiState` as a target selector
for rows 1 to 4, not as a state code. The
[request article consumer](request-warden-event-contract.md#request-article-consumer)
contract owns the `worldMaster` 50090 operands.

In the bytecode of `getArticleDataOnGuildleveInfo`, the equality tests for
indices 1 to 4 share one body (PCs 6 to 16, zero based) and those for 5 to 8
share another (PCs 39 to 49). Rows 1 to 7 can therefore all be drawn.

| Row | Drawn when | Selector `n` | Condition | Slot `s` |
| --- | --- | --- | ---: | ---: |
| 1 to 4 | `uiState[row] > 0` | `uiState[row]` | 1 | row |
| 5 to 7 | `aimNpcBoss[row-4] > 0` | `aimNpcBoss[row-4]` | 0 | row - 4 |

The article operands are `requestId` and `7 + n`. Each drawn row has type 6,
`p1 = aimNumNow[s]` with negative values raised to 0, and `p2 = aimNum[s]`.

Row state is computed by the client:

1. For rows 1 to 4, `uiState[s] <= 0` gives `off`.
2. For rows 5 to 7, `aimNpcBoss[s] == 0` or `uiState[1] > 0` gives `off`.
3. Otherwise `aimNumNow[s] >= aimNum[s]` gives `cleared`.
4. Otherwise `aimNum[s] > 0` gives `on`, else `off`.

An `off` row is hidden by the widget. The boss rows are therefore visible only
while `uiState[1]` is not positive, and they reuse aim slots 1 to 3.
`aimNpcBoss` is an `integer8` array of four. Its fourth element is not reached
by the seven rows.

`processUpdateWork` (`root/proto3`) does nothing for `guildleveWork` while the
start time is not positive, including the `signal` branch. Otherwise it works
in this order:

1. If the saved copy of `uiState[4]` is negative, it redraws rows 5 to 7.
2. For each slot `n` from 1 to 4 whose `aimNumNow` or `uiState` differs from
   the saved copy, it redraws row `n + 4` when `n` is below 4, then row `n`.

The first `start` update with `uiStep` 0 takes a separate branch and returns
after it. A change to `uiState[1]` thus redraws rows 5 and 1, and does not by
itself redraw rows 6 and 7. The class declares the `aimNpcBoss` tag as
`infoRequest` but has no `processUIUpdate` override, so an `aimNpcBoss` change
alone redraws nothing.

The article row and its nested `request` sheet reference are in
`xivl-client-data:docs/request-warden-operation-text.md`.

## Marker size and achieve markers

The argument of `processSetMapMarkerSize` is a marker slot (1 to 3, or 4 for
the extra marker), not a row. The base rule, `normal` when the retained
`aetheryteLocation` is 6 and `small` otherwise, and the base extra-marker call
are recorded in `xivl-decomp:docs/net/guildleve-initializer-route.md`,
"Extra-marker use". The overrides are:

| Classes | Size rule |
| --- | --- |
| `FreeGo`, `FreeFollow`, `FreeGuide`, `FreeGatherNormal`, `SweepEscort`, `SweepEpic`, `SweepEpicEscort`, `SweepSpecial`, `GatherSpecial`, `ChaseSpecial` | Slot 1 is `small`, others use the base rule |
| `FreeGatherTown` | Slots 1 and 4 are `small` while the retained `mapSize` is 0, otherwise the base rule |
| `CompanyleveRescueNormal`, `PrivateGLBattleSurviveNormal` | Always `small` |

When `signal` is -1, the map-open and minimap methods first call an "achieve"
method and stop if it returns true. The base method draws only marker slot 1,
at marker index 0 and size 1, and returns true when its coordinates are not
nil. The first row of classes above overrides both achieve methods with empty
bodies, so their normal marker loop still runs. `FreeGatherTown` instead draws
the extra marker position at index 0 and size 1 and returns true. It redraws
the minimap when `mapSize` arrives.

## Not established

- Which Director class a server selects for any guildleve ID.
- The values or order in which a server writes any field above.
- Rendered appearance of any row, timer or bar.
- What the custom timer control does with `p3`.
- The appearance of a shown row that has no article data.

## Source identity

Index grouping, types, conditions and parameters were read from the retail
Lua 5.1 bytecode decoded with `tools/retail_script.py`, by register replay of
each row method for indices 0 to 7. PCs are zero based. Canonical Lua hashes
are those of
[`scripts.json`](../manifests/scripts.json). LPB resources are listed in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).

Files are under `lua/scripts/director/guildleve/`.

| File | Canonical Lua SHA-256 | Decoded payload SHA-256 |
| --- | --- | --- |
| `companylevedetectemote.lua` | `125F3A65ACBDDEDD3F576D4A0A3DDC2B00C9E7907A8AAA91548B83A9A35C1351` | `F2CE75068FEEF5F613BE37AEB109D0D78374CF0EEA2BD2E7E8EF216DDF9FB7C8` |
| `companyleverescuenormal.lua` | `4879AE976AD37637A2601FC773F56566B5399879D64913D32C5F857E03DD224D` | `99092E7CE0E02D3DDB54029C98C06779B5DC1555F31249111EB1F2BF16A73BD3` |
| `companylevesweepintime.lua` | `E9E3E8FC6DAF2FFFD78220DA006A8BA20CC5072C210DD7DEB3C379659D4FC0C8` | `BEB6127C5B699487EAE3E10DB1D41592E1301197FA26CBD054CF757926CE321B` |
| `guildleveharvesttest.lua` | `72A50F63CA8B3354669F50355B958964D014E48FC91967EE0BCC1E0CF2327E3A` | `80353D9C9786C8B65D0C78AF80D1FF66FAB989C9E6815455E1958D4BB86569AB` |
| `guildlevetest1.lua` | `148FD8B9A8769F46D4E13EF101CAC881F8F2233DFD723ABB648C07B5861AA082` | `9041205A29AFDFF1BA4E912600A898E5F8258D6F172A11BDC1DBF699700A19F9` |
| `guildlevetest2.lua` | `3E755FD8A2DEDEB228B2D7018DD19A4C8469094AD182B81C455DE5B2464BB355` | `C665E4FCA1D60A11CEEA40DF7C8C706C67DA249C4DA176D1A53A5DF84DC3AEDD` |
| `guildlevetest3.lua` | `2F029ED478B7E357800EFB6151B6C39D1F27E19FD0ECB9141D8303D3D30E342E` | `D3D923FB8C11421E8AD2ED2B2CA16B8F1969E8D7606C58DC0E0F7BBA9D21431B` |
| `guildlevebaseclass.lua` | `0CD9F9853D1F91C07B583DB2BB7FACC4CB6A0C9C900DD8CF1953435CD19ACA19` | `BCAD3160D16813502529467CE5DA17BB3A9BC80C576CD71841708FE7859D7E84` |
| `privateglbattlechasenormal.lua` | `5A22D3F28E6D51257972EEB3DF9EC5A42C0995B586306A5264FBD531CF2E0D35` | `059F07816DAAEB8A8056E9FBEBF7913206B18BF79639F1BF3D33E5C0883D0262` |
| `privateglbattlechasespecial.lua` | `5A1DB85E21894D1B71B13F2BBFD482A347900B648A59E4D223AD6602E022720F` | `6FE608E1C1D22B95FE0FDC5DDF663D975246C887C75D31D51DFCD86EA24309E7` |
| `privateglbattledetectnormal.lua` | `DA4AD9B1244BDFBEF0CB54891DB8578A2B865EED97A83431C53FB7F08FA16B1A` | `AEE05996E9511F9EEB0609B5937D4DA11FFC99BB56ABBF417FA5F450F0B0CA01` |
| `privateglbattlegathernormal.lua` | `7CCDABEE8D2B59E35A2B470EA6AD2BA6F1C9AC29E64B705E2F0AF3CE0127A1FE` | `D5A3DA39BC36987FD9E28D3B53CF470EE8CA4E6088E4BAE05828F9A41677543E` |
| `privateglbattlegatherspecial.lua` | `F10E325C5DB74C2D98C75C701BBAF083EDA38C5AA002222CBA33DB48CEC11017` | `A87AA913EEB2D670559B28B5ED865CE784394279884032B1E06B312B30CE77D1` |
| `privateglbattlehuntnormal.lua` | `CD9287F70FABEA984C299DFDFE156E44B51B647CBA3B7530B6E01693BDACCC14` | `4DCDFE7D3176174E711BCE5121B50C511B47EFC03531A94D5DE4CE3FDE0F3738` |
| `privateglbattleorbnormal.lua` | `616772A569D0ED1E3B66B90675D4D4C925D5A685F5FFD6FB0105D5EC4FCEA10E` | `AABF02993E673043AC68545E8AFE1B1B2896D3320E94F2EC6AB9AC6BBF432686` |
| `privateglbattleorbrob.lua` | `CB9529D6AD7089C1682718CA56C6510B3E01FDEA8E0519DC6A29025A24AA1C1C` | `C4AC6D850BA03B44A096CE5FBC38AE452D4C456148FF8AF2C20FDD29182A41CA` |
| `privateglbattleroundnormal.lua` | `1AFA90C44FE89EEA24E71CAEF4A54A74D4AFA10469465C08E622F0A3408DEA97` | `0C8FBBCEEBFCBE0B2226AFD71577611AAE11846EF6510E2FB57B51BA3428C356` |
| `privateglbattlesurvivenormal.lua` | `BABB81CBEF952A560F5147ED76DB423E3607A87DAF98581BD170DAE204F5D45B` | `292458B09C100ACD9466D1B4160E0F69599F2D2E8027203B63896D78EACA2FA2` |
| `privateglbattlesweepepic.lua` | `9EE4D05472F57F8CCD5E177EE299BEBA925CF8049438E3DFFEA02720ECCF6AAE` | `767B59E92032E269BF9C10BC61B1CB0D7FF4E75C582D9F64B5C85D28284A8775` |
| `privateglbattlesweepepicescort.lua` | `AF5F0087ADEA66524CC67E9E3861873EC7FCA523A8355194C7916BE3B6F08767` | `AA5C442233CBBD3E8A8A148BD42E419007901C01962D2E8764BF83EA14050A0B` |
| `privateglbattlesweepepicintime.lua` | `07D40919AA720EA9CBFC1BAF601DF164B1680B2E9E6E42EB3A490E9B13EF3B6E` | `E46FE6A4299A74D49C4AD9D135667B6CEE20BDCA8A5FE8438E63E432795797C6` |
| `privateglbattlesweepescort.lua` | `FE8541A44418A54658F87AA0285C3669C928A54B8810D719671298AC624BB4F1` | `0BEEB8DBE3877A9C195962E3F917FA774E5BD1229DB40EA7AAAA3611A8596959` |
| `privateglbattlesweepnormal.lua` | `8C0651BC713BBABAC3C0EBAD369D1265BACA2CE56537CBEB7858FF4036D884A2` | `813EC845346A6B605712139BC5595C0FB03161C485BF9FB061D96401DFB2CC26` |
| `privateglbattlesweepspecial.lua` | `EDA8DAC0EBB2C6C380C74A9EAEE8AEF1A2412A41A1F63C6842CF079E856AF91A` | `B2B33C6380FABF12BF8E55BE13188CA8A56E706A2CBE5302252C0BEDD8E78844` |
| `privateglbattletutorial.lua` | `11D242C6F33FAEE688F323FF1392492266FAC2A6F64C95EA30CF1C857890A904` | `6031375FEE7CA1FEB17B3BC1D106678B4C284A40283A929E6DF4B69784F88ACB` |
| `privateglfreefollownormal.lua` | `E51B2E4FA734167150CA7E2A34EE75EEA8F17E9C9DD2718F0E3BBBBDCFE09D93` | `7DC56DF3D413F730FA7DDCC1E9D220651AD56FB24DBE47C41551A5D175D10E7E` |
| `privateglfreegathernormal.lua` | `19F7A2BBAA18C0224658F37CF5D82DDEB591ABA45E36DFA3B47C290C549768C0` | `073A22B23049CA5E51E4C4F1AC4C4FC1A05D6CA7B366B752164088006D4782F5` |
| `privateglfreegathertown.lua` | `C9DA728EDC441CAE6A162C72011A199D1EBEBEB89D9C52BAEFA4018EACB7F60F` | `79F4A253DD051C94D7E739C5DA164467CFBA92B57E9876DF275362F8AD301208` |
| `privateglfreegonormal.lua` | `C07E23726888620B117B465531CF5D4D03AACBC3A82A94D5002137856D702DCA` | `E1D151291F83D04481763F152764CAB9D853E7AD7AF8C62A527DDB75E6A50E38` |
| `privateglfreeguidenormal.lua` | `BAAA8F928A5D1FE107CDED37C6A436574373899AC277742939B15CB380B3211F` | `1438485145FE7B6458DFE64E18DA5F6A51E222AC6FA8C370767ABEC36992C19A` |
| `privateglharvestfindpoint.lua` | `3AA17A74BE182C67C00C3BE6FD3A8C411C123128004601FDD206D156B69D0E9E` | `96A6555A81F78D14F761EF8F7190F8B034B1AD4846777EEA6D04336DD986DDE5` |
| `privateglharvestitemget.lua` | `B6915EB123F9615728DC95DDF8C9DB30436F3D2F8086B8AEAB0D1944FF8A7BEC` | `C5B15B64CC16E9E819F36D7BAC445254D439832144E931CE06EB0D146182A5FA` |
| `requestdirector.lua` | `4EF8CD76D83575FBE6D3657D81A6831BD973224AEBA59757203F5A80200C7927` | `316B74872A85670F3CACF4E34B3966AB78221A9FA22A45A38022A71ABBF8FF67` |

The widget identity is pinned in
[content director UI contracts](content-director-ui-contracts.md#guildleve-timer-card-and-instruction-helpers).
