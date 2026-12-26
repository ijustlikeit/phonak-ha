# Sonova protocol notes (Phonak Audéo Sphere i90)

Reverse-engineered from myPhonak's Bluetooth traffic (Android HCI snoop logs)
on a pair of Audéo Sphere i90. Framing, CRC and opcodes are in
`tools/protocol.py` (that file is the reference; the phone app's `Protocol.kt` is a port).

## Connections (2026-10-09 capture + Phonak's own description)
- Each aid is three Bluetooth "devices" on a phone: the classic (BR/EDR) "R-Phonak
  hearing aid" for audio/calls (only the right aid here), and one LE device per
  aid (`LE_R-Phonak`, `LE_L-Phonak`) used only by myPhonak. The LE links sleep
  ("Not connected") until the app is opened. Multipoint: up to 8 paired, 2 active
  classic connections.
- myPhonak opens both LE links when it starts: right first, left ~0.5 s later
  (two `LE Enhanced Connection Complete`, peer type 2), then runs both sessions
  in parallel and sends pair-wide changes to each aid.
- The phone reaches the aids through their resolvable private addresses
  (rotating), resolved to the aids' public identity addresses (`80:28:3C:…`) with
  the IRKs from the LE bond (both are in its resolving and accept lists). Classic
  link to the right aid at the same public address.
- While the aid is connectable to new devices (e.g. after a restart) it also
  advertises from its public address: `02 01 08 04 ff 82 02 00 02 0a 00` (flags
  0x08, Sonova company id 642 with data `00`, TX power 0), name "R-Phonak hearing
  aid" in the scan response.
- The advertisements to already-bonded devices (private address) contain only
  flags (`02 01 04` / `02 01 08`): no name, no manufacturer data. Without the IRK (no LE bond) a scanner sees only rotating
  random addresses, which is why HA never saw `80:28:3C:...` advertise and why a
  name/manufacturer matcher can't discover them.

## Phone bonds (Samsung S26)
- No separate `LE_R-`/`LE_L-` entries on this phone: the aids are bonded once each,
  "R-Phonak hearing aid" (dual: classic for audio + LE keys) and
  "L-Phonak hearing aid" (LE only). Any app can open GATT to them
  with `TRANSPORT_LE`; Android encrypts with the existing bond.
- myPhonak keeps both LE links and its Sonova session open in the background.
  A second app's session open on the same link then fails (no `b3 01`, or identify
  unanswered). With myPhonak force-stopped the bridge app read both aids fine
  (firmware 1.1.11.0, model 067-1602).

## Session
- Proprietary GATT service `d099cd20-...`; no standard battery/volume services.
- Open: notify on response + link chars, write `00 00 03 04 01 00` to the request
  char, `ff ff` to the open char, wait for the link notification, then identify
  (`00 00`, seq 0) + handshake write 0x005d.
- After identify + handshake, myPhonak subscribes to change events (opcode
  0x60, `5e 00 00 00 <n> <u16 params>`; its final list is 0x2b 0x2d 0x33 0x37
  0x3d 0x45 0x60 0x6f 0x70 0xae). The aid then sends an EVENT (address 09 08)
  after every change, with the new value and 0x0070 counting up.
- Several changes per session: myPhonak (subscribed) made 7 in one session
  without a rejection. The bridge, unsubscribed, had only the first change of
  a session accepted; later ones got status 1 until a new session (reported
  2026-12-18). App 0.1.4 subscribes like myPhonak; confirmed on the aids 2026-12-18 (several changes in one session).
- Keepalive: early PC tests suggested the aid drops a session after ~3 s
  without a request (so the bridge polls 0x01b0 every 1.5 s), but the
  2026-10-09 capture shows a subscribed myPhonak session idle for 74 s.
- Quick reconnects are refused with `00 01 01 03`.

## Parameters
| param | meaning |
|---|---|
| 0x00ae | battery % (u8) |
| 0x002b | active program id (u8) |
| 0x0033 | volume offset, **s8**, per ear, 0 = middle of slider |
| 0x0045 | muted (u8) |
| 0x006f | change counter (u16), bumped after every settings session |
| 0x00b1 | write `01 <s8 level> 01` to set volume on that ear only |
| 0x00b6 | write `01 00` mute / `01 01` unmute, sent to each ear |
| 0x0092 | auto-on, written inside a settings session (commit arg 0), to both ears |

## Programs (ids are per fitting; names live in the app; these are from one fitting)
| id | name | how myPhonak switches it (sent to both ears) |
|---|---|---|
| 0x00 | Automatic | write 0x00a6 (empty), write 0x00b0 `00 00` |
| 0x01 | Speech in loud noise | write 0x00b0 `00 01` |
| 0x23 | Restaurant | settings session (commit `00 <0x006f u32>`), 0x0116 `00 01 id ff*13`, 0x00b0 `00 id`, close |
| 0x2b | Music | as Restaurant |
| 0x1f | TV | as Restaurant |
| 0x20 | Calm situation backyard | as Restaurant |
| 0x07 | Bluetooth streaming & Mic | entered by the aid while the phone streams |

Volume values seen from myPhonak: -3, -2, -1, 0, +2 (one slider step up = +2).
The integration and the bridge app only write -3..+2. The aid's real range is
unknown: +3 was written once from the bridge and accepted, which is not enough
to call it safe. Widen MIN_VOLUME/MAX_VOLUME (const.py and Protocol.kt) only
after confirming the range, e.g. from a myPhonak capture at the slider's ends.

## Capturing
Phone: Developer options → Enable Bluetooth HCI snoop log, toggle Bluetooth,
use myPhonak, then `adb bugreport x.zip`; the log is `FS/data/log/bt/btsnoop_hci.log`.
Decode with `py -3.14 tools/sonova_decode.py <log>` (timestamps are phone local time).

## Terra+ RIC-312 observations

On one pair reporting model code `067-1570`, the stock subscription including
the battery parameter was refused with status 25. A subscription to the change
counters followed by the Terra parameter list succeeded. The bridge uses the
same initialization order as myPhonak for this profile.

The active program, volume and mute state can be read in one request with
parameters `2b 00 33 00 45 00 3d 00 2d 00`. Individual reads returned status 1
in the tested session. The change counter read groups `6f 00 70 00`.

The program slot on this pair used `00 <program>` followed by fourteen
`ff` bytes. The existing settings transaction and set-program write are used
around the slot. Volume uses the existing per-ear write. A decrease of one
step and restoration, and switching between two programs on both aids, were
verified through Home Assistant. One transient GATT disconnection occurred
during testing and a retry succeeded.

Program IDs and names can depend on fitting. The Terra profile exposes only
IDs observed on the tested pair, with neutral names for custom programs.
Mute uses the existing audible write (0x00b6). On the tested pair, enabling
the write in bridge 0.1.6 allowed both aids to mute and unmute through HA.
This is a single-pair observation; other firmware remains untested. Battery,
auto-on, tap control and streaming writes remain unverified and are not enabled.

### Profile selection and grouped reads

The bridge selects the profile from the DIS Model Number once per session.
For the tested Terra+ code 067-1570, it first subscribes to 0x006F and 0x0070,
then reads 0x0024, 0x0070 and 0x006F. The meaning of 0x0024 and the role of
0x0070 remain unverified. These requests reproduce the observed myPhonak
initialization. The Terra grouped parameter reply is interpreted as one byte
per requested parameter in order (program, volume, mute, then two other
parameters). The default profile keeps its individual reads and original
subscription. Program IDs are supplied by the integration and can differ by
fitting.
