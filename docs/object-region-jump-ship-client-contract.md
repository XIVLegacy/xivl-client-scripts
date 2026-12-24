# Region-jump and ship object client contracts

`ObjectRegionJump` and `ObjectShip` both derive from `NpcBaseClass`. Their talk
methods make no calls. Neither script asks a question, shows text, opens a
widget or returns a value that could authorize a warp.

| Class | Method | Declared arguments after the receiver | Behavior |
| --- | --- | --- | --- |
| `ObjectRegionJump` | `initForEvent` | none | No calls. |
| `ObjectRegionJump` | `eventTalkStep0` | none | No calls. Returns one nil value. |
| `ObjectShip` | `initForEvent` | none | Described below. |
| `ObjectShip` | `defTalk` | one, unused | No calls and no values. |

`eventTalkStep0` starts with `RETURN A=1 B=2` at offset `0x12A` of the decoded
chunk, which returns the single unassigned register R1. `ObjectShip.defTalk`
holds only `RETURN A=0 B=1`.

## Ship initialization

`ObjectShip.initForEvent` calls `initWork` with a first table holding one
`dummy` entry of type `integer32` and an empty second table. When
`getActorClassId()` is 1200021 or 1200020 it calls
`_runCharaScheduler(67731456)`, which is `0x04098000`. Both IDs select the same
value. Other IDs run no scheduler.

The script does not establish what that scheduler animates.

## What is not established

- How retail moved a player who used either object, or whether it did. Any
  warp, prompt or destination would come from outside these two scripts.
- Which server event, if any, invokes `eventTalkStep0` or `defTalk`.
- Where either class was placed in the world.

The [ferry service evidence](retail-ferry-service-finding.md) covers the ferry
material separately. These scripts do not tie `ObjectShip` to it.

## Source identity

Both scripts are under `lua/scripts/chara/npc/object/` and are pinned by
`manifests/scripts.json`.

| Script | Client file under `client/script/729s9/wu7/v8057q/` | LPB SHA-256 |
| --- | --- | --- |
| `objectregionjump.lua` | `v8057qs531vw0pxu.le.lpb` | `4d28cc63c1a05d1280c0dabfdb323014685d8fcc65bad40288f42d5c8f98c167` |
| `objectship.lua` | `v8057qr21u.le.lpb` | `689f246eae773c8618164bbf4a2c52ec5b9e2d468962f9029cbd747f9df8acfd` |
