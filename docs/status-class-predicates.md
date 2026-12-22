# Status class predicates by status ID

The client status classes declare whether each status is good, bad or neutral,
shown or hidden, and how it behaves on death and on main-skill change. The
tables here give the result for every status ID that the static-actor map
binds. These are class declarations. They do not show that the client or a
server acted on them.

## Sources and method

Class files are under `xivl-client-scripts:lua/scripts/status/`. The class path
`/Status/Magic/ProtectStatus` maps to `magic/protectstatus.lua`. File
identities are pinned in [`scripts.json`](../manifests/scripts.json), and the
original chunks in
[`retail_lua_coverage.json`](../manifests/retail_lua_coverage.json).

The status ID to class binding is
`xivl-client-data:manifests/staticactor_class_paths.json`. It binds 398 IDs to
129 classes. Every sheet row except row 0 has a binding.

Each predicate was evaluated on the original decoded bytecode for each bound
ID, with the class's own method taking precedence over `StatusBaseClass`.

## Base rules

From `statusbaseclass.lua`, SHA-256
`132f18c5f22f9958ab5a8c665ba99f8ed1e9ae4e55674cdf46e42bac565abbfa`.

| Method | Base result |
| --- | --- |
| `isShownStatus` | True for IDs 223000-231999 and 253000-254999 |
| `isHiddenStatus` | True for IDs 220000-222999 and 251000-252999 |
| `isBadStatus`, `isGoodStatus` | False |
| `isNeutralStatus` | True when `isBadStatus` and `isGoodStatus` are equal |
| `isRemovedFromDeath` | True |
| `isRemovedAtChangeMainSkill` | False |
| `canRegist`, `canLifeAdjust` | The result of `isBadStatus` |
| `canStartOnDead` | False |
| `getObjectClassId` | 5 |
| `getProcessPriority` | Sheet column 45, which the sheet definition does not declare |

The canonical decompile of `isNeutralStatus` (lines 81-105) returns true only
when both predicates are true. The original bytecode also returns true when
both are false. No bound ID has both true.

No class overrides `isShownStatus` or `isHiddenStatus`. Among bound IDs,
232001-232005 and 232011-232015 are neither shown nor hidden.

## Good, bad and neutral

The bound IDs give 100 bad, 96 good and 202 neutral statuses.

### Bad for every bound ID

| Class | Status IDs |
| --- | --- |
| `Ability/HiryuTargetStatus` | 223101 |
| `Ability/HowlStatus` | 223088-223090 |
| `Ability/ShikikoyoStatus` | 223092 |
| `BindStatus` | 228011-228013, 231042 |
| `ChocoboSpeedDownStatus` | 230016-230018 |
| `CommandControlStatus` | 223005, 223006, 223008, 223013, 223014, 231001, 231041 |
| `DoTStatus` | 223011, 223126, 223128, 223148-223153, 223206, 223235, 223262, 223271, 223272 |
| `HijackStatus` | 223012, 228031, 228041 |
| `Magic/BanishStatus` | 223137 |
| `Magic/BioStatus` | 223135 |
| `Magic/DarkStatus` | 223134 |
| `Magic/DiaStatus` | 223136 |
| `PartsBreakStatus` | 223021-223028 |
| `PetrifyStatus` | 223004 |
| `PoisonStatus` | 231002, 231003 |
| `SleepStatus` | 223016, 228001 |
| `StunStatus` | 223015 |
| `WeaponSkill/ThumbingStatus` | 223123-223125 |
| `WeaponSkill/TimerArrowStatus` | 223127, 223241 |

### Good for every bound ID

| Class | Status IDs |
| --- | --- |
| `Ability/AttackMagicHealHPStatus` | 223232 |
| `Ability/AttributeJointlyStatus` | 223120 |
| `Ability/CadenceStatus` | 223066 |
| `Ability/ConserveMPStatus` | 223233 |
| `Ability/DecoyStatus` | 223108, 223238 |
| `Ability/DefenderStatus` | 223084 |
| `Ability/DiversionStatus` | 223098 |
| `Ability/ElementalAssimilateStatus` | 223113 |
| `Ability/ElementalWhisperStatus` | 223115 |
| `Ability/GaryouCasterStatus` | 223100 |
| `Ability/GuarderStatus` | 223069 |
| `Ability/HiryuCasterStatus` | 223099 |
| `Ability/KeenFlurryStatus` | 223091 |
| `Ability/LifePlunderStatus` | 223081 |
| `Ability/LineOfFireStatus` | 223095 |
| `Ability/MagicCriticalStatus` | 223231 |
| `Ability/MeditateStatus` | 223094 |
| `Ability/MightyStrikeStatus` | 223079 |
| `Ability/PainShareStatus` | 223118 |
| `Ability/PatientStatus` | 223067 |
| `Ability/SentinelStatus` | 223062 |
| `Ability/ShieldCureStatus` | 223058 |
| `Ability/ShieldTactStatus` | 223060, 223236 |
| `Ability/ShieldWallStatus` | 223059 |
| `Ability/SoulArrowStatus` | 223166 |
| `Ability/SouleaterStatus` | 223117 |
| `Ability/StealthShotStatus` | 223104 |
| `Ability/ThirdEyeStatus` | 223076 |
| `EvasionStatus` | 223174 |
| `Magic/AncientMagicStatus` | 223154-223159 |
| `Magic/MagicShieldStatus` | 223234, 223240 |
| `Magic/MindSpikeStatus` | 223138 |
| `Magic/ProtectStatus` | 223129, 223239 |
| `Magic/ShellStatus` | 223130 |
| `Magic/ShockSpikeStatus` | 223132 |
| `Magic/StoneSkinStatus` | 223133 |
| `RangeStatus` | 223103, 223114, 223121 |
| `RegenStatus` | 223180, 223264 |
| `TemporaryDefenceStatus` | 223075, 223083 |

### Selected by status ID

These classes compare the status ID inside the predicate. Bound IDs not listed
as bad or good are neutral.

| Class | Bad | Good | Neutral |
| --- | --- | --- | --- |
| `CastSpeedStatus` | 223009 | 223167 | none |
| `HateForCasterStatus` | 223192 | 223087 | none |
| `HateForTargetStatus` | 223107 | none | none |
| `InstantEffectStatus` | none | 221016, 223071, 223072, 223074, 223093, 223105, 223109-223111, 223119, 223190, 223237 | 223116 |
| `MovingControlStatus` | 228021 | 223001, 223189, 223224 | 223188 |
| `MpTimerStatus` | none | 223181 | 223254 |
| `ParameterControlStatus` | 223007, 223010, 223017-223020, 223030, 223032, 223034, 223036, 223038, 223040, 223042, 223044, 223046, 223048, 223050, 223052, 223054, 223056, 223102, 223112, 223139-223142, 223185, 223243, 223265-223270, 223275 | 223029, 223031, 223033, 223035, 223037, 223039, 223041, 223043, 223045, 223047, 223049, 223051, 223053, 223055, 223064, 223065, 223070, 223106, 223143-223146, 223160, 223184 | 221019, 221022, 221024, 223168, 223256 |
| `TPRegainStatus` | 223183 | 223182 | none |
| `TimeControlStatus` | 223003 | 223002 | 223244 |

`ParameterControlStatus.isGoodStatus` also names 223068. The map binds that ID
to `MainSkillStatus`, which is neutral, so the comparison has no effect on it.

### Neutral classes

All other bound classes leave both predicates false, including `DummyStatus`,
`FoodStatus`, `MedicineStatus`, `WeaknessStatus`, `ShortStunStatus`,
`ShieldDefenceStatus`, `GrandCompanyStatus` and `MainSkillStatus`.

A neutral result does not mean that a status is harmless or beneficial. For
example, `ShortStunStatus` and `Ability/HallowedGroundStatus` are both neutral.

## Regist and life adjustment

`canRegist` is true for exactly the 100 bad IDs.

`canLifeAdjust` is true for those 100 IDs and for 223165 and 223197, which are
bound to `WeaknessStatus`. `EquipmentWeaknessStatus` and `RustStatus` override
both methods to false. Their bound IDs are neutral already.

The scripts do not define what "regist" or "life adjust" do.

## Death

`isRemovedFromDeath` is false for these IDs and true for every other bound ID.

| Class | Status IDs | Source SHA-256 |
| --- | --- | --- |
| `BoostPointStatus` | 253002, 253003 | `69d2686279302f1b5a5cc84af22e073b77ee6453458f71425f90f30faafa2788` |
| `DotAurumStatus` | 223258, 223259 | `c0067d845c1b5b5ad53fb594b46de6762ae2fa77860b93185816230cdfe96004` |
| `EquipmentWeaknessStatus` | 230013 | `78446706e7dd175ca329e22e1c8330bd7267904b64031d88cd303830ba77a72c` |
| `MovingControlStatus` | 223189 only | `7726b04677406217b10d1b3372123e806e1044d32b7b082aa6c1c14a84a4b990` |
| `PartyBonusStatus` | 223193-223196 | `8de52a6c83bb3ed7d23c2cb0a328a0e0a80b48150b687d120b16c29d5696bf31` |
| `RustStatus` | 230014, 230015 | `95343f09f282b40d264e433a65c02aaf6e3c0b619e3d01f20e65d74a0ef96070` |
| `WeaknessStatus` | 223165, 223197 | `bb70ddd05e6b43fe8d898ce2260e6ccf8d32b4edee8207818bcc18137cc6f293` |

`Ability/GathererStealthStatus` overrides the method and still returns true.

`canStartOnDead` is true only for `DotAurumStatus` (223258, 223259) and
`RustStatus` (230014, 230015).

## Main-skill change

`isRemovedAtChangeMainSkill` is true for these IDs and false for every other
bound ID.

| Class | Status IDs |
| --- | --- |
| `Ability/BerserkStatus` | 223207 |
| `Ability/BloodLustStatus` | 223251 |
| `Ability/CoverStatus` | 223063 |
| `Ability/DefenderStatus` | 223084 |
| `Ability/DivineAttackStatus` | 223227 |
| `Ability/DivineBenisonStatus` | 223225 |
| `Ability/DivineProtectionStatus` | 223226 |
| `Ability/DivineVeilStatus` | 223248 |
| `Ability/DreadSpikeStatus` | 223218 |
| `Ability/EnchantFistStatus` | 223209-223211 |
| `Ability/FerocityStatus` | 223219 |
| `Ability/GaryouCasterStatus` | 223100 |
| `Ability/GathererStealthStatus` | 223201-223204 |
| `Ability/HiryuCasterStatus` | 223099 |
| `Ability/MightyStrikeNewStatus` | 223252 |
| `Ability/RagingStrikeStatus` | 223221 |
| `Ability/RampageStatus` | 223208 |
| `Ability/RyukenStatus` | 223215-223217 |
| `Ability/RyusoStatus` | 223212-223214 |
| `Ability/StealthyStepStatus` | 223078 |
| `Ability/SublimationStatus` | 223228 |
| `Ability/VengenceStatus` | 223250 |
| `InstantEffectStatus` | 223116 only |
| `MainSkillStatus` | 223068, 223220, 223242, 223245, 223253 |

The [status parameters and party buffs](status-parameters-party-buffs.md) page
holds the source identities for the Berserk and Cleric Stance rows, and the
class-level Aurum and part-break predicates.

## Classes without a bound ID

The corpus has 157 subclasses of `StatusBaseClass`, and 28 have no ID in the
map. These include the 13 `Cmn*` classes, `Magic/HeavyStatus`,
`Magic/QuickSongStatus` and `Ability/PerfectCastStatus`. Their predicates do
not apply through this binding.

Six of the `Cmn*` classes compare status IDs that the map binds to other
classes: `CmnCasterHateStatus`, `CmnDoTStatus`, `CmnMovingControlStatus`,
`CmnParameterControlStatus`, `CmnTargetHateStatus` and `CmnTimeControlStatus`.
The other unbound classes compare no status ID. Row 228021, named Heavy, is
bound to `MovingControlStatus`.

## Callers

In the decoded corpus, `commanddebugger/commanddebuggergm.lua` calls
`isGoodStatus`, `isBadStatus`, `isNeutralStatus`, `isShownStatus` and
`isHiddenStatus` to count statuses. No script outside the status classes calls
`isRemovedFromDeath`, `isRemovedAtChangeMainSkill`, `canRegist`,
`canLifeAdjust` or `canStartOnDead`. The exe string index shows no match for
`BadStatus`, `RemovedFromDeath` or `canRegist`. That index is partial, so the
absence is bounded.

## Not established

- Any server rule for dispel, removal on KO, removal on class or job change,
  resistance or duration change.
- Whether the server used these declarations, or the same values.
- Calls that build a method name at run time.
- The class the client uses for an ID that the map does not bind, or a binding
  supplied by the server.
