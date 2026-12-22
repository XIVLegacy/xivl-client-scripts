# Company warp actor initialization

`PopulaceCompanyWarp.initForEvent` assigns a company number, a warp ticket ID
and a `female` field from the actor class.

## Fields

The method loads text bank 7888 as `populaceCompanyWarp` and declares
`grandCompanyNumber` as `integer8`, `warpTicketId` as `integer32`, `female` as
`boolean` and `companyRank` as `integer8`. It sets `work.female` to true before
it reads the actor class.

| Actor classes | `grandCompanyNumber` | `warpTicketId` | `female` |
| --- | ---: | ---: | --- |
| 1500321, 1500322, 1500323, 1500339 | 1 | 2001014 | false |
| 1500330, 1500331, 1500332 | 1 | 2001014 | true |
| 1500324, 1500325, 1500326 | 2 | 2001015 | false |
| 1500333, 1500334, 1500335 | 2 | 2001015 | true |
| 1500327, 1500328, 1500329 | 3 | 2001016 | false |
| 1500336, 1500337, 1500338 | 3 | 2001016 | true |

A class outside the table gets no company number or ticket ID. Every class then
gets `companyRank = 13` and `_setGroundOn(false)`.

The blocks that set `female` to false continue into the company assignment of
their company. The decompiled text does not show this (see
[equality-chain rendering](unluac-equality-chain-rendering.md)). The fields do
not establish a spawned actor's position, a ticket charge or a server check.

## Source identity

Extraction `2012.09.19.0001`. The method is `root/proto0`, with its class
chains at PCs 30-108.

| Artifact | SHA-256 |
| --- | --- |
| `729s9/wu7/uvupy975/uvupy9757vxu9wln9su.le.lpb` | `7eddca072fa1e50eb83a6508bbdfafffe9efc0a828cfb6c7e6db1094aa13d0fe` |
| Decoded chunk, 3,343 bytes | `52cb09a8648348e34eb44c859cb3d7c8475a5c1451cc52dd97db0c41e9e9da76` |
| `chara/npc/populace/populacecompanywarp.lua` | `277cb490263878cd05cb26f330b202bca30ad74aa0f0e8523b40f517b26315b4` |
