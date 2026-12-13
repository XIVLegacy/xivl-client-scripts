# Recruitment search filter values

`PcMatchingFindWidget` owns the Find skill list and writes the values that
native code copies into the recruitment search request. These are recovered
Lua writes and branches. They do not establish what a live control lets a
player select or how a server matches the values. The
[wire contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/search-recruitment-wire-contract.md)
and its
[manifest](https://github.com/XIVLegacy/xivl-client-structs/blob/main/manifests/search_recruitment_wire_contract.json)
own the native reader and the request offsets.

## Control to request mapping

The manifest records native reads of `IntData.Value0`, `Value1` and `Value2`.
Lua user-work integer slots 1, 2 and 3 correspond to them. This is inferred
from the signal value: the native consumer writes 4 to `Button_Operate`
`IntData.Value2`, and `getSignal` reads that control's slot 3.

| Application offset | Control and slot | Value written by Lua |
| --- | --- | --- |
| `+0x08` | `Label_Rank` 1 | skill category |
| `+0x0C` | `Label_Rank` 2 | class or job |
| `+0x10` | `Label_Rank` 3 | level |
| `+0x11` | `ComboBox_Skill` 3 | class mode 0, 1 or 2 |

## Skill list

`makeSkillList` fills 30 rows through
`setSkillComboBoxData(row, category, class, flag)`. A row stores the category
in user-work slot 3 and the class in slot 4.

| Rows | Category | Class values in row order |
| --- | ---: | --- |
| 1 | 0 | 0 |
| 2 to 12 | 1 | 0, 3, 2, 4, 8, 7, 16, 15, 17, 19, 18 |
| 13 to 17 | 21 | 0, 23, 22, 27, 26 |
| 18 to 26 | 29 | 0, 29, 30, 31, 32, 33, 34, 35, 36 |
| 27 to 30 | 39 | 0, 39, 40, 41 |

Row 1 is hidden with `setVisibility("ComboBoxItem_Skill_1", false)`. Rows 2,
13, 18 and 27 are the category headers. `makeSkillList` passes `false` as
their fourth explicit argument, and `setSkillComboBoxData` calls
`setEnable(row..":Button_XXX", false)` whenever that argument is not `nil`.
The headers are therefore disabled for every purpose.

## Defaults

Without an argument, `makeSkillList` writes the player's
`getMainSkillCategory`, `getMainClassOrJob` and `getMainSkillLevel` to
`Label_Rank`. `init` calls it and then sets the `ComboBox_Skill` selection to
-1.

When the selected purpose value is 99, `makeSkillListForInvite` calls
`makeSkillList`, sets the zero-based selection to 2 and disables the four
headers again. Selection 2 is row 3, category 1 with class 3.

## Selection

Selecting a row with zero-based index 1 or more copies its category and class
to `Label_Rank` slots 1 and 2 and writes the player's level in that class to
slot 3, or 0 when the class is 0. The index 0 arm writes 0 to `ComboBox_Skill`
slots 3 and 4 and does not write `Label_Rank`.

## Operate

For a purpose other than 99, `processUICommandOperate` writes class mode 2 and
leaves `Label_Rank` as it stands. The request then carries the row selected
since the list was built, or the player's main category, class or job and level
when none was.

For purpose 99 it reads the selected row, writes its category and class to
`Label_Rank` slots 1 and 2 and writes level 200 to slot 3:

| Row values | Rank values | Class mode |
| --- | --- | ---: |
| class is not 0 | category, class | 2 |
| class is 0, category is not 0 | category, category | 1 |
| class is 0, category is 0 | 11, 11 | 1 |

The second and third arms need a hidden or disabled row, so the recovered list
offers no control path to them. An untouched purpose 99 list sends category 1,
class 3, level 200 and class mode 2.

## Join check

`PcMatchingViewWidget.checkMySkill` reads one listing slot. It rejects a slot
whose requested count is 0 or already filled, and reads an upper level of 0 as
100. A slot with category 0 checks the level only. A slot with class 0 checks
the category and level. Any other slot checks the class or job and level.

## Evidence and reproduction

Decoded sources are `lua/scripts/widget/pcmatchingfindwidget.lua`, 57,308
bytes, SHA-256
`972e7bbd07c221af78243631c6d88e801a7a5ecd856f3c9f2672a858461c0b8c`, and
`lua/scripts/widget/pcmatchingviewwidget.lua`, 42,975 bytes, SHA-256
`29e75206c8e4de071b6a66bf69c779846e9153d0d19315c2c1685ca32e44cced`, both
listed in `manifests/scripts.json`.

`manifests/retail_lua_coverage.json` identifies the source resources. The Find
resource is `n1635q/u7x9q721w341w6n1635q.le.lpb`, 18,469 bytes, SHA-256
`5ef2050a14543008eb1180410f8efcaa97b65c8887ad6aa36fc23ea803c0844e`,
decoding to 18,456 bytes, SHA-256
`c3eb7cde349381d70d70ea5a6d299af412de07645ce7e128e15e6d96e234586a`. The View
resource is `n1635q/u7x9q721w3o15nn1635q.le.lpb`, 13,560 bytes, SHA-256
`254a63575edfb08a3a7710c9c39f8801637135fa3852112b0cd72afac6708d48`,
decoding to 13,547 bytes, SHA-256
`b6c2623faf2a591de48f7f8c80da0bde21e3ca892b1c2259d58d76f8836c7514`.

Locators are one-based PCs in the decoded Lua 5.1 payloads. Prototype names use
zero-based child indices.

| Method | Prototype; code byte offset; words | Instruction locations |
| --- | --- | --- |
| Find `makeSkillList` | `root/proto6`; 6076; 230 | `Label_Rank` defaults 15..33; rows from 34; hidden row 1 188..191 |
| Find `setSkillComboBoxData` | `root/proto7`; 7807; 170 | Flag test and disable 164..169 |
| Find `makeSkillListForInvite` | `root/proto8`; 9102; 40 | Selection 10..15; hidden row 20..23; headers 24..39 |
| Find `processUICommandOperate` | `root/proto14`; 10491; 189 | Purpose test 42..48; row read 49..68; rank writes 69..86; category arms 87..121; class mode 2 123..128; other purposes 130..135 |
| Find `processUICommandDefault` | `root/proto17`; 13077; 256 | Skill selection 153..176; index 0 arm 177..191; row copy 192..255 |
| Find `init` | `root/proto0`; 1070; 163 | Skill selection -1 80..85 |
| View `checkMySkill` | `root/proto16`; 12896; 90 | Method body |
