# Keyclick

Keyclick plays a short mechanical switch sound for each keypress on a Linux X11 desktop. Holding a letter clicks at the desktop's auto-repeat rate. Each key in a chord triggers its own sound, and sounds can overlap during fast typing. Shortcuts and typing continue to reach the focused application. Keyclick uses the X11 RECORD extension. Each keycode selects a fixed recording within the current switch profile, including during auto-repeat and across restarts. Several keys share each recording. Keyclick does not store keystrokes. Native Wayland sessions are unsupported.

## Setup

On Ubuntu or Debian, run these commands from the project directory. The virtual environment uses the system Pygame package for audio.

```sh
sudo apt install python3-venv python3-pygame
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install python-xlib
```

## Run

Choose `red` (default), `brown`, `black`, or `yellow` with `--switch`. Each uses four locally bundled strikes from a real keyboard recording. Preview a switch at 35% volume, or use a value from 0 to 100.

```sh
.venv/bin/python keyclick.py --preview --switch yellow --volume 35
```

From a terminal in your desktop session, start Keyclick in the background. You can close the terminal afterward. Add `--volume 20` at the end for quieter clicks.

```sh
systemd-run --user --collect --unit=keyclick --setenv=DISPLAY --setenv=XAUTHORITY "$PWD/.venv/bin/python" "$PWD/keyclick.py"
```

Stop it with `systemctl --user stop keyclick`. To run directly on a desktop without a systemd user manager, use `.venv/bin/python keyclick.py` and press Ctrl+C in that terminal to stop it.

To change the running service's switch, set its session default and restart it. An explicit `--switch` on the launch command takes precedence.

```sh
systemctl --user set-environment KEYCLICK_SWITCH=brown && systemctl --user restart keyclick
```

## Recordings

The bundled samples are trimmed and volume-adjusted excerpts of recordings released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/).

- **Red** — Cherry MX Red on a Corsair K95. [Recording by handygaber](https://freesound.org/people/handygaber/sounds/499773/)
- **Brown** — Cherry MX Brown. [Recording by majod](https://freesound.org/people/majod/sounds/400167/)
- **Black** — Cherry MX Black on a Leopold FC980M PD. [Recording by ujonathan](https://freesound.org/people/ujonathan/sounds/628325/)
- **Yellow** — Gateron Yellow switches with MX tops in a modified Technics keyboard. [Recording by zrrion](https://freesound.org/people/zrrion/sounds/665075/)
