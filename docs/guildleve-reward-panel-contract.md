# Guildleve reward panel contract

`Ask/ContentRewardWidget` asks its caller, through `getContentRewardItem`, what
to show in each reward slot. This page gives the slot layout, the conditions
that hide slots and the values the guildleve getters derive from the twelve
reward arguments. The
[reward widget page](reward-widget-result-contracts.md#contentrewardwidget-caller-routes)
owns the caller routes, the widget open call and the raw difficulty argument.
This is a display contract and does not show what was granted.

## Arguments

The wrapper stores its arguments after `self` under these names, in order.

| Position | Name |
| ---: | --- |
| 1 | `guildleveId` |
| 2 | `clearTime` |
| 3 | `missionBonus` |
| 4 | `difficultyBonus` |
| 5 | `factionNumber` |
| 6 | `factionBonus` |
| 7 | `factionCredit` |
| 8 | `glRewardItem` |
| 9 | `glRewardNumber` |
| 10 | `glRewardSubItem` |
| 11 | `glRewardSubNumber` |
| 12 | `difficulty` |

`GuildleveWarpPoint`, `PopulaceFactionGLWorker`, `PopulaceCompanyGLPublisher`
and `AetheryteBaseClass` share the getter rules below. `AetheryteBaseClass`
reads them from `aetheryteWork`. `PopulaceGuildleveTester` differs in its
difficulty slot and gil icon, as noted below.

## Slots

The widget requests three grids, four rows and two columns. Column 1 is the
label and column 2 is the value. Grid 3 stops after its first row. Text rows are
in `xtx/_text_ui`.

| Grid, row | Shown when | Label row | Value | Icon |
| --- | --- | --- | --- | --- |
| 1, 1 | `glRewardItem > 0` | 4402 | Item `1000001`: row 4405 with `glRewardNumber`. Other item: row 4406 with `glRewardItem`, `glRewardNumber` | Item sheet column 36 of the item |
| 1, 2 | `glRewardSubItem > 0` | none | Row 4406 with `glRewardSubItem`, `glRewardSubNumber` | Item sheet column 36 of the subitem |
| 1, 3 | `factionCredit > 0` | 4409 with `factionNumber` | Row 4410 with `factionCredit` | 535, or 536 for faction 2, or 537 for faction 3 |
| 1, 4 | `factionBonus > 0` | none | Row 4405 with `factionBonus` | Gil icon |
| 2, 1 | `missionBonus > 0` | 4407 | Row 4405 with `missionBonus` | Gil icon |
| 2, 2 | `difficulty > 1` | 4408 with `difficulty` | See below | See below |
| 3, 1 | always | none | Row 4404 with minutes and seconds, in column 1 only | 111 |

The gil icon is item sheet column 36 of item `1000001`.
`PopulaceGuildleveTester` instead uses the fixed icon 60737.

The English rows read as follows. Row 4402 is `Levequest Reward`, 4405 formats a
grouped number followed by `gil`, and 4407 is `Completion Reward`. Row 4408 is
`Difficulty Bonus` with a star string of one to five stars chosen by
`difficulty`. Row 4409 is `Faction Bonus` with the faction name, where 1, 2 and
3 select Brotherhood of the Broken Blade, Azeyma's Shields and Horn and Hand.
Row 4410 is the number of faction credits.

The row labelled Faction Bonus belongs to the faction credit slot. The
`factionBonus` gil amount has no label of its own.

## Hidden slots

A slot with no icon hides its icon control, and a slot with no text row hides
its text control.

Grid 1 is hidden as a whole when `glRewardItem` is 0. This also hides the
subitem, faction credit and faction bonus slots, whatever their values. Grids 2
and 3 are never hidden as grids.

`getContentRewardSubTitle` returns nothing, so both subtitle texts are hidden.

## Difficulty slot

For `20000 < guildleveId < 29999` the value is an item count, not the
`difficultyBonus` argument:

```text
step = 10 if guildleve[guildleveId] column 5 == 30, else 25
count = (difficulty - 1) * step
value = row 4406 (glRewardItem, count), icon of glRewardItem
```

For every other ID the value is row 4405 with `difficultyBonus` and the gil
icon. The slot still appears when `difficultyBonus` is 0. The label and the
`difficulty > 1` condition are also covered by
[Guildleve reward difficulty argument](reward-widget-result-contracts.md#guildleve-reward-difficulty-argument).

Row 4406 prints the item name and then the count after an ` x ` literal under a
condition. None of its five language cells has a percent sign, so the computed
number is formatted as a quantity of `glRewardItem`.

The 30 `guildleve.csv` rows with IDs inside that range are exactly the
Company-associated authority rows in
`xivl-client-data:docs/guildleve-selected-row-values.md#company-associated-authority-rows`.
Their column 5 values are 30 on 12 rows and 40 on 18 rows. For these rows the
step is therefore 10 at level 30 and 25 at level 40. Inference: the branch is
the Company leve bonus display.

`PopulaceGuildleveTester` shows the slot when `difficultyBonus > 0` and always
shows that value as gil. Its label is still row 4408 with `difficulty`.

## Clear time, title and card

`clearTime` is split as `seconds = clearTime mod 60` and
`minutes = (clearTime - seconds) / 60`. Row 4404 reads `Completion Time:` with
minutes, a colon and seconds padded to two digits.

The title is row 4401 with `guildleveId`, which reads as the quoted leve name
followed by `complete!`. The button uses row 4403, `Close`.

The wrappers pass a trailing 1, which makes the widget set three card icons from
`guildleve_UI` columns 75, 76 and 77 of the leve. Column 76 goes to the card,
77 to the frame and 75 to the town name.

## Reading the retained call

Applying these names to the
[retained received value](reward-widget-result-contracts.md#retained-received-value)
gives leve 12487, `clearTime` 611, `missionBonus` 542, `factionNumber` 3,
`factionCredit` 12, 5121 of item `1000001` and `difficulty` 1.

Inference: the panel for that call shows 5,121 gil, 12 Horn and Hand faction
credits, a 542 gil completion reward and a time of 10:11, with no difficulty,
subitem or faction bonus slot. No retail screen was compared.

## Evidence

All script paths are below `lua/scripts/` and pinned by
[scripts.json](../manifests/scripts.json).

| Script | Method lines | SHA-256 |
| --- | --- | --- |
| `chara/npc/object/guildlevewarppoint.lua` | `getContentRewardItem` 278 to 538, grid visibility 251 to 264 | `e347c4eafc958638603860ef3498ad8c5088d8cc80231df14e759d1e26d22229` |
| `chara/npc/populace/populacefactionglworker.lua` | 3614 to 3874 | `a7af97bbbc5825ba96356f67add5466afbd3f4a3cddbb6325e56fc55348d9ef9` |
| `chara/npc/populace/populacecompanyglpublisher.lua` | 797 to 1057 | `ad37f1ee1ee570c458541c13427641ff3d863e932498c912f54fbc765e6e4642` |
| `chara/npc/object/aetheryte/aetherytebaseclass.lua` | 465 to 715 | `198acee5fb54f13c60f446b050a0f5b41e8ef0d1dd268699bcb71574588a1dcf` |
| `chara/npc/populace/populaceguildlevetester.lua` | 356 to 548 | `1b764bd6ef827766fe584b2b867606f73e5e901e337c885d648dd9cd88a5b94c` |
| `widget/ask/contentrewardwidget.lua` | `initAsk` | `1a8973cb83bb82a9c1695b2aa4561081d5bd3c75d2104cc95443e281bfc0790b` |

The faction and company getters match the warp point getter
in the canonical decompile apart from local declarations. The aetheryte getter differs in the work
table it reads.

Original instructions were checked for the warp point getter and the widget.
PCs are zero-based and offsets identify decoded payloads.

| Behaviour | Locator |
| --- | --- |
| Grid 1 visibility | warp point `root/proto6`, from `0x97F` |
| Slot getter | warp point `root/proto8`, from `0xA46` |
| Faction icons | `root/proto8` PC 97 to 110, from `0xBCA` |
| ID range and column 5 lookup | `root/proto8` PC 180 to 214, from `0xD16` |
| Level 30 test, steps 10 and 25 | `root/proto8` PC 215 to 232, from `0xDA2` |
| Time split | `root/proto8` PC 247 to 266, from `0xE22` |
| Card icons | widget `root/proto0` PC 46 to 81, from `0x1E6` |
| Grid loops and grid 3 stop | widget `root/proto0` PC 122 to 278, from `0x316` |

The warp point member `729s9/wu7/v8057q/3p1y6y5o5n9suuv1wq.le.lpb` has LPB
SHA-256 `aaf4816a2542a8365f2738c9958083c07edd9052aba4e069cb29c830e63ff7a4`. The
widget member `n1635q/9rz/7vwq5wqs5n9s6n1635q.le.lpb` has LPB SHA-256
`c7e90eddf2671f4aab832f580d1c459fa4a1853cf27b1937c28d1e0ceecede94`. Decoded
payload identities are in
[retail_lua_coverage.json](../manifests/retail_lua_coverage.json).

Text is `xivl-client-data:csv/xtx__text_ui.csv`, rows 4401 to 4410, SHA-256
`23762a422118d99c4144a48b3495c52511b1b1b865e4fc50fdc61a973e3c6ece`. Sheet
values are `xivl-client-data:csv/guildleve.csv`, SHA-256
`74ee8061449bf538d504443017c776f994c06fd1bcd2fd008bbee18284d93b2d`.

## Not established

- How the server computes any of the twelve values, or whether a grant matches
  the displayed count.
- Which item Company leves send as `glRewardItem`.
- The meaning of `difficulty` above 5 or of 0.
- Rendering of the row 4406 quantity condition and of the star string in a
  running client, and which `_text_ui` variant sheet is active.
- Which of the sharing actor classes a retail server used for a given leve.
