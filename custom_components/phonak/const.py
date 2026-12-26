"""Constants for the Phonak integration."""

from datetime import timedelta

DOMAIN = "phonak"

CONF_WEBHOOK_ID = "webhook_id"

SIDE_RIGHT = "right"
SIDE_LEFT = "left"
SIDES = (SIDE_RIGHT, SIDE_LEFT)
SIDE_NAMES = {SIDE_RIGHT: "Right hearing aid", SIDE_LEFT: "Left hearing aid"}

# The phone app reports this often when it has nothing to do; it is "connected"
# while its last check-in is younger than this.
PHONE_TIMEOUT = timedelta(minutes=3)

# Commands the phone hasn't picked up by then are dropped (the aids or the
# phone are out of reach, and a stale volume change would only surprise).
COMMAND_TIMEOUT = timedelta(minutes=10)

DEFAULT_MANUFACTURER = "Sonova (Phonak)"

# Program ids seen on the user's aids (2026-10-09 capture). The names live in
# the myPhonak app; the aid only knows the ids.
PROGRAM_STREAMING = 0x07  # entered by the aid itself while audio is streamed
PROGRAM_NAMES = {
    0x00: "Automatic",
    0x01: "Speech in loud noise",
    0x23: "Restaurant",
    0x2B: "Music",
    0x1F: "TV",
    0x20: "Calm situation backyard",
    PROGRAM_STREAMING: "Bluetooth streaming & Mic",
}

# Terra+ program IDs observed when selecting programs in myPhonak.
TERRA_PROGRAM_NAMES = {
    0x00: "Automatic",
    0x1C: "Program 0x1c",
    0x1D: "Program 0x1d",
    0x1E: "Program 0x1e",
    0x1F: "Program 0x1f",
    0x20: "Program 0x20",
}

# 0 is the fitted default (the middle of the myPhonak slider). Limited to what
# myPhonak itself was seen sending (-3..+2): the aid's real range hasn't been
# probed, and a too-loud setting is a hearing risk. The phone app clamps to the
# same range. Widen only once the aid's range is confirmed.
MIN_VOLUME = -3
MAX_VOLUME = 2

# Commands for the phone app: "action" -> the AidState attribute it changes.
ACTION_VOLUME = "volume"  # value: s8 level, this ear only
ACTION_PROGRAM = "program"  # value: program id
ACTION_MUTE = "mute"  # value: bool
ACTION_AUTO_ON = "auto_on"  # value: bool
ACTION_TAP_CONTROL = "tap_control"  # value: bool, this ear only
ACTION_STREAMING = "streaming"  # device: paired address, value: bool
ACTION_REFRESH = "refresh"  # read the aids now
ACTION_ATTRIBUTES = {
    ACTION_VOLUME: "volume",
    ACTION_PROGRAM: "program",
    ACTION_MUTE: "muted",
    ACTION_AUTO_ON: "auto_on",
    ACTION_TAP_CONTROL: "tap_control",
}
