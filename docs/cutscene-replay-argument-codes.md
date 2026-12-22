# Cutscene replay argument codes

`QuestBaseClass.getCutSceneReplayData(value)`
(`quest/questbaseclass.lua:232-466`) turns a `cutReplay` argument code into a
value for the replaying player. The
[replay contract](cutscene-replay-skip-contract.md#quest-replay-argument-helper)
tables -200 to -205, -212, -213 and -217. The other codes are below. "Complete"
means `_isCompletedCutSceneReplayQuest` returns true.

| Code | Result |
| --- | --- |
| -207 | `getInitialTown()` |
| -208 | 1 when 110480 is complete, otherwise 2 |
| -209 | 1 when 110019 is complete and the initial town is 2, otherwise 0 |
| -210 | 1 when 110019 is complete and the initial town is 1, otherwise 0 |
| -211 | 1 when 110019 is complete and the initial town is 3, otherwise 0 |
| -214 | replay SNPC skin mapped as 1 or 2 to 1, 3 or 4 to 2, 5 or 6 to 3, 7 to 4, 8 to 5, anything else to 1 |
| -215 | `getNation()` |
| -216 | the string `???` |
| -218 | true |
| -219 | false |
| -220 | 1 when the initial town is 3, otherwise 2 |
| -221 | `_getBelongGrandCompany()`, with 0 replaced by 1 |
| -222 | 1 when 110019 is complete, otherwise 0 |
| -223 | 1 when any of 111827, 111627 or 111427 is complete, otherwise 0 |

Any other value, including -206, is returned unchanged by this helper.

The source is the LPB `tp5rq/tp5rq89r57y9rr.le.lpb`, SHA-256
`35293157c6bfd1edfc973bc0bd1986e83401d69e5cac39df2616041caff58674`. The -209
to -211 results were checked against its disassembly.
