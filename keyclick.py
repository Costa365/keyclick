#!/usr/bin/env python3
"""Play a mechanical switch sound on each keypress in an X11 session."""

import argparse
import os
from pathlib import Path
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
# A windowless service uses normal Unix signals instead of SDL quit events.
os.environ["SDL_NO_SIGNAL_HANDLERS"] = "1"

import pygame.mixer as mixer
from pygame import error as pygame_error
from Xlib import X, display, error
from Xlib.ext import record


RATE = 44100
SWITCHES = ("red", "brown", "black", "yellow")
SOUND_DIR = Path(__file__).resolve().parent / "sounds"


def listen(connection, click):
    if not connection.has_extension("RECORD"):
        raise RuntimeError("Keyclick requires the X11 RECORD extension.")
    context = connection.record_create_context(0, [record.AllClients], [{
        "device_events": (X.KeyPress, X.KeyPress),
        "delivered_events": (0, 0), "errors": (0, 0),
        "core_requests": (0, 0), "core_replies": (0, 0),
        "ext_requests": (0, 0, 0, 0), "ext_replies": (0, 0, 0, 0),
        "client_started": False, "client_died": False,
    }])

    def play_presses(reply):
        if reply.category == record.FromServer:
            # Byte 1 of each 32-byte X11 KeyPress event holds its keycode.
            for keycode in reply.data[1::32]:
                click(keycode)

    connection.record_enable_context(context, play_presses)


def play_click(sounds, keycode):
    sound = sounds[keycode % len(sounds)]
    if sound.play() is None:
        # All mixer channels are still playing earlier, overlapping clicks.
        channel = mixer.get_num_channels()
        mixer.set_num_channels(channel + 1)
        mixer.Channel(channel).play(sound)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--switch", choices=SWITCHES,
                        help="switch recording (default KEYCLICK_SWITCH or red)")
    parser.add_argument("--volume", type=int, default=35, metavar="0-100",
                        help="click volume in percent (default 35)")
    parser.add_argument("--preview", action="store_true", help="play one sample and exit")
    args = parser.parse_args()
    switch = args.switch or os.environ.get("KEYCLICK_SWITCH", "red")
    if switch not in SWITCHES:
        parser.error(f"KEYCLICK_SWITCH must be one of {', '.join(SWITCHES)}")
    if not 0 <= args.volume <= 100:
        parser.error("--volume must be between 0 and 100")
    if not args.preview and (os.getenv("XDG_SESSION_TYPE") == "wayland" or not os.getenv("DISPLAY")):
        parser.exit(1, "Keyclick needs an X11 desktop session for keyboard input.\n")

    try:
        mixer.init(frequency=RATE, size=-16, channels=1, buffer=256, allowedchanges=0)
        sounds = [mixer.Sound(str(SOUND_DIR / switch / f"{n}.wav")) for n in range(1, 5)]
        for sound in sounds:
            sound.set_volume(args.volume / 100)
        if args.preview:
            sounds[0].play()
            while mixer.get_busy():
                time.sleep(0.01)
        else:
            connection = display.Display()
            try:
                listen(connection, lambda keycode: play_click(sounds, keycode))
            finally:
                connection.close()
    except KeyboardInterrupt:
        pass
    except (error.DisplayError, error.XError, RuntimeError, OSError, pygame_error) as exc:
        parser.exit(1, f"Keyclick: {exc}\n")
    finally:
        mixer.quit()


if __name__ == "__main__":
    main()
