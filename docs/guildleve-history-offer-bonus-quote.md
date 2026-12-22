# Guildleve history-offer bonus quote

`PopulaceGuildlevePublisher.eventTalkDetail` can open its detail window with a
spoken line that praises the player's leve history and quotes a completion
bonus. The ninth argument after `self` selects the line. The client computes the
quoted amount from that argument, the displayed item ID and a `guildleve` sheet
column. The [journal lifecycle](guildleve-journal-lifecycle.md) owns the other
eight arguments and the detail window result.

## Call order

When argument 9 is nil, the method goes straight to
`askJournalDetailWidget(9, A1..A8)`.

Argument 2 is the mark in the lifecycle page's table.

When argument 9 is not nil, the method first calls
`say(self, row, 0, A3, amount)` and then opens the same window. `A3` is the
displayed item ID. Neither argument 9 nor the computed amount reaches the
window.

## Variant table

Rows are in the publisher's own text sheet, `populaceGuildlevePublisher.csv`.

| Argument 9 | Text row | Base value | Theme of the English row |
| ---: | ---: | ---: | --- |
| 1 | 90 | 2250 | The realm's factions have been served well |
| 2, argument 2 = 1 | 91 | 800 | Brotherhood of the Broken Blade served well |
| 2, argument 2 = 2 | 92 | 800 | Azeyma's Shields served well |
| 2, argument 2 = 3 | 103 | 800 | Horn and Hand served well |
| 3 | 104 | 800 | The realm has been served well |
| 4 | 105 | 800 | No job too large or too small |
| 5 | 106 | 400 | A wide variety of tasks |
| 6 | 107 | 400 | A number of commendable tasks |
| 7 | 108 | 200 | A busy adventurer |
| 8 | 108 | 200 | Same row as 7 |
| 9 | 108 | 100 | Same row as 7 |
| 10 | 109 | 100 | A specialised field of work |
| 11 | 120 | 600 | Help with a delicate guild matter, offering a final task |
| any other non-nil value | 110 | 50 | A mixed history |

For argument 9 equal to 2 with argument 2 outside 1 to 3, the row stays 110 and
the base stays 800.

## Amount

```text
amount = base
if A3 ~= 1000001 then amount = amount / 10 end
amount = amount * guildleve[A1] column 5
```

`A1` is the guildleve ID. Column 5 of `guildleve.csv` carries the mapping label
`level` in `xivl-client-data`. Item `1000001` is the gil item. The division
happens before the multiplication.

Worked example: variant 1 on a row whose column 5 is 30 quotes 67500 for gil
and 6750 for any other item.

The text row receives the item ID as its first parameter and the amount as its
second. Each English row in the variant table branches on the first parameter
being `1000001`. That branch prints the amount with `gil`, and the other branch
names the item and uses the amount as its count.

## Retained calls

The two `eventTalkDetail` calls retained in
`xivl-captures:studies/regional-guildleve-publisher-contract/derived/timeline.csv`,
rows `regional-detail-12483` and `regional-detail-12482`, both carry nil as
argument 9. Neither one reaches the spoken line.

## Related publisher lines

`eventHistoryleveCannot` says publisher row 111 and then calls
`worldMaster:say(self,115,6)`. Row 115 prints that 6 as the required number of
quests. `eventHistoryleveExist` calls `say(self,112,0,A1)`. Row 112 looks `A1`
up by name, choosing between the guildleve and quest sheets by a comparison
with 100000.

The [regional publisher result values](guildleve-journal-lifecycle.md#regional-publisher-result-values)
own the evaluation submenu and its explanation rows. The table below covers
those rows and the two that `eventHistoryleveCannot` says.

| Row | Statement in the English text, paraphrased |
| ---: | --- |
| 111 | The history is too short for evaluation |
| 113 | Extra gil or item bonuses follow completion of the new leve and vary with the evaluation |
| 115 | At least a given number of quests must be listed in Leve History |
| 116 | At least six completed quests are needed |
| 117 | The leve type and bonus depend on the combination of quests in the history |
| 118 | Accepting uses one leve allowance |
| 119 | Faction leves, if offered, never require credits |

The Japanese cell of row 116 also says that at most the eight most recent
completed leves are evaluated. The Japanese cell of row 118 also says that the
history is erased on acceptance.

These rows are authored instructions. The client methods above do not count
history entries, debit an allowance or erase history.

## Evidence

Source: `lua/scripts/chara/npc/populace/populaceguildlevepublisher.lua`,
27,496 bytes, SHA-256
`578e390f7c9ea2eb9941560df9319d7e3987ceba3abe0fd0105f93c9786ceeb1`, pinned by
[scripts.json](../manifests/scripts.json). The original member
`729s9/wu7/uvupy975/uvupy9753p1y6y5o5up8y1r25s.le.lpb` has SHA-256
`7b05c7f7508c7883fcedf5c576d3e865408db04c79fc4fdc67627e864c1050d5` and decoded
payload SHA-256
`fb2f2cf01f6de72c526f0c21af88d4cec35b82b1dc78c1b0a82f07a66c9e1b75`.

The original instructions were checked for these methods. PCs are zero-based
and offsets identify the decoded payload.

| Behaviour | Prototype and locator |
| --- | --- |
| Nil test, variant rows and bases | `root/proto4` PC 0 to 67, from `0x169A` |
| Item `1000001` test and divide by 10 | `root/proto4` PC 68 to 70, `0x17AA` |
| Column 5 lookup and multiplication | `root/proto4` PC 71 to 81, from `0x17B6` |
| `say` and window arguments | `root/proto4` PC 82 to 100, from `0x17E2` |
| Row 112 | `root/proto6`, from `0x1B35` |
| Rows 111 and 115 with operand 6 | `root/proto7`, from `0x1B94` |

Text is `xivl-client-data:csv/populaceGuildlevePublisher.csv`, SHA-256
`c45004e00ce879ae73074f34f915b5cc4aefa387049462f2102630974e11de53`. The column
label is in `xivl-client-data:tools/mappings/guildleve.py`, and the sheet is
`xivl-client-data:csv/guildleve.csv`, SHA-256
`74ee8061449bf538d504443017c776f994c06fd1bcd2fd008bbee18284d93b2d`.

## Not established

- Which history produces which argument 9 value.
- Whether the server grants the quoted amount, and how the quote relates to the
  [reward panel](guildleve-reward-panel-contract.md) values.
- The behaviour when argument 9 is 2 and argument 2 is outside 1 to 3 in any
  retail session, including whether that combination was ever sent.
- The server's history length test, allowance debit and history erasure.
- Any retail call with a non-nil argument 9. Other captures than the study
  named above were not decoded for one.
