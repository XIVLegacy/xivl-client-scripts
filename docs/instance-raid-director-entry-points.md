# Instance-raid director entry points

`InstanceRaidBaseClass` takes all of its run state from the arguments of
`startEvent` or `reloginEvent`. The
[widget lifecycle](https://github.com/XIVLegacy/xivl-decomp/blob/bbf1e26e3c1eb13b9eef37ee2a21f7c3e897aff7/docs/event/instance-raid-widget-lifecycle.md)
and the [countdown rules](content-director-ui-contracts.md#generic-instance-raid-director)
are owned elsewhere.

## Argument lists

Arguments follow self.

| Method | Arguments |
| --- | --- |
| `startEvent` | `scene, subject, sceneFlag, contentID, startTime, finishTime, eventType, ...` |
| `reloginEvent` | `contentID, startTime, finishTime, eventType, clearFlag` |
| `processLogin` | `isRelogin` |
| `failedEvent` | `failure` |

`startEvent` compares `scene` with the string `"none"`. That value skips the
cutscene and calls `_fadeInNowLoadingForNoticeEventJustInArea`. Any other value
goes to `executeCutScene(scene, subject, sceneFlag)`.

The trailing `startEvent` arguments are passed to `processStartEvent`. The
base method ignores them. `InstanceRaidLesserIfrit` reads two, and
`InstanceRaidLesserWhiteGeneral` reads one, each as cutscene operands.

`startEvent` calls `processLogin(false)` and `reloginEvent` calls
`processLogin(true)`. The base method is empty. The Hamlet override ignores
the Boolean and calls `setHamletID()`, which maps content IDs 8, 9 and 10 to
Hamlet IDs 1, 2 and 3.

## Relogin restore

`init` declares `startTime`, `finishTime`, `contentID`, `eventType`,
`countdownStatus`, `clearFlag` and `initFlag` under `instanceRaidWork._temp`.
It assigns only `countdownStatus=0`, `clearFlag=false` and `initFlag=false`.

`reloginEvent` performs these steps:

1. Store `contentID`, `eventType` and `clearFlag`.
2. When `startTime > 0`, call
   `setCountDownTimer(startTime, finishTime, true)`, which stores both times.
   Otherwise set `countdownStatus=0` and store neither time.
3. Call `processLogin(true)`.
4. Run the area fade-in, `_fadeIn(1)` and a one-second wait.
5. Call `openInformationWidget()` only when `clearFlag` is exactly `false`.
6. Set `initFlag=true`.

The five arguments are therefore the whole base restore. The base method needs
no work value from an earlier sync, and it does not call `processStartEvent`,
play a cutscene or show a start effect. They do not carry Hamlet's HUD work
values, which that director takes from its data packets. Until `startEvent` or `reloginEvent` sets
`initFlag`, the director ignores its data packets.

The countdown status stored on relogin suppresses the threshold already
passed. The next notice is the next threshold crossed.

## Failure argument

`failedEvent(failure)` indexes a four-row list.

| `failure` | `worldMaster` row | Row says | Failure effect | Wait before fade |
| ---: | ---: | --- | --- | --- |
| 1 | 52065 | Now leaving the duty | No | No fade |
| 2 | 52054 | Party is defeated | When `eventType ~= 0` | 3 seconds |
| 3 | 52010 | Party can no longer remain, teleport starting | When `eventType ~= 0` | 1 second |
| 4 | 52093 | Objectives failed | When `eventType ~= 0` | 1 second |

Every value runs these steps first: set `countdownStatus=0`, wait in half
second steps while the desktop widget mode is 127, order mode 126, close the
information widget, and notify the row with the content ID.

Value 1 returns there. Other values then call `processFailedEffect()` when the
condition holds, wait, `_fadeOut(4)`, wait for the fade, wait one second and
call `_fadeInAfterWarp()`. A value outside 1 to 4 selects a nil row and still
takes this path unless the notify call fails. The method does not write
`clearFlag`.

The base failure effect is public effect 3. The Hamlet override says NPC line
3 and opens public effect 20.

## Callers

Among the 2671 decoded payloads, the constants `startEvent`, `reloginEvent` and
`failedEvent` occur only in the base director, and `processLogin` only in the
base and Hamlet directors. No script calls `reloginEvent`, `startEvent` or
`failedEvent`, and the Hamlet director overrides none of the three.

The pinned executable (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`) has no
ASCII or UTF-16LE occurrence of `reloginEvent`, `startEvent`, `failedEvent` or
`processLogin`. A server that wants the relogin path must request it by name.
A name assembled at run time is outside these scans.

## Not established

- Whether retail requested `reloginEvent` after a reconnect, and when.
- The event context and director readiness needed for the request to arrive.
- The clock domain and producers of `startTime` and `finishTime`.
- Which non-zero `eventType` values retail sent.

## Source identity

| Resource | LPB SHA-256 | Decoded payload SHA-256 | Source SHA-256 |
| --- | --- | --- | --- |
| `61s57qvs/1wrq9w75s916/1wrq9w75s91689r57y9rr.le.lpb` (base) | `820f421aef68bdcb48c082a2c1b91521903d0e82956c273cabc462b6b3271f2f` | `697419b9abe065c5b77e67938f7ab4188b0c61b61f4b0e87f2d0fc05a6083941` | `f172046b273fd0e41a5fd9c9002c36563945e885820f5e73ea3c0a6de4c42adc` |
| `61s57qvs/1wrq9w75s916/1wrq9w75s91629xy5q6545wr5.le.lpb` (Hamlet) | `2ddedc8fad4dac5fac4c800425dd8685f83e3dbf4cd8bd0ac996d265d540881e` | `ff329e9dec60838a0d0fd5e2c42a27aba60365bf52b44bcb8d6d43c709eb1a00` | `e9a1f5c2367152c1868a8ba2fac689a031017e801e0a8b06628d8d55a8bdf9db` |
| `61s57qvs/1wrq9w75s916/1wrq9w75s916y5rr5s14s1q.le.lpb` (Lesser Ifrit) | `ca2433aec5a7608111246552c0379774342b00383e97af232d52eea848d05f5f` | `692f330c19895df8830d1f3069c397468ce105054829016321843c10bea466ad` | `b049f95775f19a1e2ae0647d057f63322645f4c2616e863fafadc237c40f8c3f` |
| `61s57qvs/1wrq9w75s916/1wrq9w75s916y5rr5sn21q535w5s9y.le.lpb` (Lesser White General) | `f6e5631947f42562dcb6b865f45c9122c4e50bc002235c28a04846e174e272e7` | `5f5d1b3e8dfe776d208803166eed1b92c987817a43112a26d5ba50c7290433d4` | `99ab29e6bbb6041ed343d104cd638af08fc2492473502226a427dec7f7ca0828` |

`startEvent`, `reloginEvent` and `failedEvent` are base `root/proto7`,
`root/proto8` and `root/proto10`. Row text is from
`xivl-client-data:csv/worldMaster.csv` (SHA-256
`2e2e2dd5cd9651388f6fa575b4229081ad0452165e78b725df0a5b5b7cf7c643`) and is
paraphrased here. This is static reading of decompiled and disassembled
payloads, not client execution.
