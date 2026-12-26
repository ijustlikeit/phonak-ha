# Phonak for Home Assistant

Custom integration for Phonak hearing aids. One entry covers
the pair; each aid is its own device with battery, volume (per ear), program
(switches both aids), mute and auto-on (both aids), tap control, and a
Bluetooth-streaming switch per paired phone. The pair is also a **media
player** (volume, mute, program as source), so media cards, voice assistants
and HomeKit/Google Home bridges can control the aids.

> Not affiliated with or endorsed by Sonova AG or Phonak. Phonak and myPhonak
> are trademarks of Sonova AG. The protocol was worked out from the Bluetooth
> traffic of the user's own hearing aids; use at your own risk.

## How it works
Home Assistant doesn't talk to the aids. The **Phonak Bridge** Android app
(source in `android/`, APK attached to each
[release](https://github.com/ijustlikeit/phonak-ha/releases)) does, from the phone that is
already paired with them:

```
hearing aids ⇄ (Bluetooth LE, Sonova protocol) ⇄ Phonak Bridge on the phone ⇄ (HTTPS webhook) ⇄ Home Assistant
```

- Every 30 s the app POSTs to the integration's webhook. The reply carries the
  changes made in Home Assistant since the last check-in; the app runs them on
  the aids, reads them again and reports straight back. So a change takes up
  to one check-in interval to arrive.
- Every 5 minutes (or when you press **Read hearing aids now**) the app reads
  both aids and sends the values.
- It works wherever the phone is, as long as the phone can reach Home Assistant
  (use your external URL, e.g. Nabu Casa, for outside your home network).

Home Assistant's own Bluetooth isn't used: the aids only advertise rarely while
the phone is connected, and Home Assistant can't resolve their private
addresses reliably.

## Install the integration

### With the Marketplace (recommended)
Phonak Hearing Aids is listed in the Home Assistant **Marketplace** (built into
Home Assistant 2026.11 and later; it replaced HACS).

**One click:** if your browser is logged in to your Home Assistant, this
button opens the integration in the Marketplace:

[![Open this repository in the Home Assistant Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=ijustlikeit&repository=phonak-ha&category=integration)

**Step by step:**
1. In Home Assistant, go to **Settings** → **Marketplace**.
2. Search for **Phonak Hearing Aids**, open it and select **Install**, then
   **Install** again to confirm the version. The first time you install
   anything from the Marketplace, Home Assistant asks you to accept its notice
   about community projects (**I understand the risks and agree**).
3. The setup usually opens right away (continue with [Set up](#set-up)). If
   Home Assistant needs a restart first, a repair under **Settings** →
   **System** → **Repairs** tells you and can restart it for you.

**Updates** appear under **Settings** → **Updates** when a new release is
published (the Marketplace checks every 6 hours). Install the update there,
then restart Home Assistant when the repair asks. Check the
[release notes](https://github.com/ijustlikeit/phonak-ha/releases) for a newer
Phonak Bridge app as well.

**Home Assistant older than 2026.11:** install it through HACS instead (HACS →
search **Phonak Hearing Aids** → **Download**, then restart Home Assistant).

### Manual
Copy `custom_components/phonak` from this repository (or from the source zip of
the [latest release](https://github.com/ijustlikeit/phonak-ha/releases/latest))
to `/config/custom_components/phonak` and restart Home Assistant.

## Set up
1. Settings → Devices & services → **Add integration** → **Phonak Hearing Aids**.
   The dialog that follows shows the webhook URL (also under **Configure**
   later). If it shows only `/api/webhook/…`, put your Home Assistant URL in
   front, e.g. `https://xxxx.ui.nabu.casa/api/webhook/…`.
2. Download `PhonakBridge-*.apk` from the
   [latest release](https://github.com/ijustlikeit/phonak-ha/releases/latest) on the phone
   and open it (allow installing from your browser/files app when asked).
   Allow nearby devices (Bluetooth) and notifications.
3. In the app: paste the webhook URL, check the hearing aids picked ("R-Phonak
   hearing aid" / "L-Phonak hearing aid"), tap **Save & start**, then
   **Allow running in the background**. On Samsung (or other Android) phones
   also check Settings → Apps → Phonak Bridge → Battery → **Unrestricted**.

The app keeps a notification while it runs and restarts after a reboot.

## Media player
`media_player.phonak_hearing_aids` (device **Phonak hearing aids**) controls
both aids at once:

- **Volume** sets both ears to the same level. 0–100 % maps to the safe range
  -3..+2 around the fitted default, in 6 steps (0 % = -3, 60 % = 0, the fitted
  default, 100 % = +2); volume up/down moves one step. It never sends anything
  outside that range. If the ears differ, it shows the louder one.
- **Mute** mutes or unmutes both aids.
- **Source** is the hearing program (Automatic, Restaurant, Music, …), switched
  on both aids. The streaming program shows while active but can't be picked.

It doesn't play audio: Home Assistant can't stream to the aids. For spoken
announcements, use the Home Assistant Companion app's TTS notifications on the
phone; you hear them in the aids while the phone streams to them. Like every
change, a command reaches the aids at the phone's next check-in (up to 30 s).

## myPhonak
myPhonak keeps its own session with the aids open while it runs, even in the
background, and the aids then ignore the bridge ("myPhonak is using the
hearing aids; close it to let the bridge in"). Close myPhonak when you're done
with it (Recent apps → Close all, or App info → Force stop). To keep it from
staying connected in the background, set its battery use to **Restricted**.
Its links come back as soon as you open it again.

**Note:** Do not open or use the myPhonak app while using this integration;
I've had loss of connection and issues reconnecting.

## Device profiles

The bridge selects a profile once per connection from the Bluetooth Device
Information Service's Model Number. The default profile retains the original
protocol behavior. The experimental Terra+ profile currently matches model
code 067-1570 and was tested on one Terra+ RIC-312 fitting. It uses the
observed subscription, grouped reads and program writes. Program and mute
changes are read back per ear and retried once if needed. The last-update
sensor exposes model_code and model_profile for diagnostics.

Program IDs depend on the fitting. Terra IDs are listed in
TERRA_PROGRAM_NAMES in custom_components/phonak/const.py. The bridge does
not maintain a separate list of allowed program IDs.

## Known limitations
- Program names live in the myPhonak app, not in the aids. The integration
  knows the ids of one fitting (Automatic, Speech in loud noise, Restaurant,
  Music, TV, …); programs with other ids show as `Program 0x..` and can't be
  selected yet.
- The volume slider goes from -3 to +2 around the fitted default, the range
  myPhonak was seen using. The aids may allow more, but that hasn't been
  confirmed, and a too-loud setting can harm your hearing, so the integration
  and the app never send anything outside it.
- Changes take up to one check-in interval (30 s by default) to reach the aids.

## Tested with
- Phonak Audéo i90 Sphere by Sonova AG
- Samsung Android phone S26
- myPhonak app available on Google Play

My best guess is that it should work with any of the newer Sphere or Lumity lines of hearing aids.
I have no way of testing any other Phonak hearing aids nor any other Android phones with this integration.

## Background
I used this approach (Phonak Bridge on an Android phone) because you can use this integration at all times when you have your phone with you.
If you went the design route of having the integration handle the Bluetooth connections, you would need to be within range of your Home Assistant Bluetooth
controller. This would limit the usefulness severely.

## For developers
- `PROTOCOL.md`: what is known about the Sonova protocol.
- `tools/protocol.py`: reference implementation (framing, CRC, messages);
  `android/.../Protocol.kt` is a port, checked against it by `ProtocolTest`.
- `tools/sonova_decode.py`: decodes myPhonak traffic from an Android HCI snoop log.
- `tools/bridge_test_server.py`: stand-in webhook for testing the app without
  Home Assistant (`adb reverse tcp:8765 tcp:8765`, URL
  `http://127.0.0.1:8765/api/webhook/test`).
- `.github/workflows/validate.yml`: hassfest plus the catalog validation
  (`hacs/action`; the Marketplace uses the same catalog, `hacs/default`, and
  the same `hacs.json` as HACS did). Releases reach Marketplace users as
  updates; no new submission is needed.
- Building the app: JDK 17 and the Android SDK (platform 36), then
  `cd android && ./gradlew assembleRelease testDebugUnitTest`.
