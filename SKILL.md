---
name: pixel-sign
description: Put signs, messages, countdowns and custom pixel art on a small LED pixel display, such as a door sign for the family. Use when the user wants their door sign or pixel display changed, such as "I'm recording", "put up focus time", "20 minutes till playtime", "clear the sign", or wants a new graphic or animation for it. Supports the Ulanzi TC002 (Pixbar) on its own firmware.
---

# Pixel sign

Supports one display so far: the Ulanzi TC002, a 52x16 clock, on its own firmware. Don't promise that others work, and don't suggest flashing the clock. Run commands from this skill's folder.

## Show a sign

```bash
python3 scripts/sign.py show recording
python3 scripts/sign.py show focus mummy-only   # alternates: busy, but Mum can come in
python3 scripts/sign.py countdown 20            # minutes left, then the playtime sign
python3 scripts/sign.py message "HAPPY BIRTHDAY NAN"   # their own words, in the theme's look
python3 scripts/sign.py text "BACK AT 3" --color "#FFD200"
python3 scripts/sign.py clear
```

| The user is... | Sign |
|---|---|
| recording audio or video | `recording` |
| on a call | `meeting` |
| concentrating | `focus` |
| working, interruptible if needed | `working` |
| having a short break | `break` |
| happy to see Mum and nobody else | `mummy-only` |
| nearly finished | `almost-playtime` |
| finished | `playtime` |

Holiday signs, in every theme: `christmas`, `easter`, `thanksgiving`, `halloween`. They aren't on the dial.

`list` prints every sign, including the user's own.

For the user's own words, use `message`. It needs Pillow, splits long messages over up to five screens of two lines, and takes `--theme`. Shorter is better: each screen is up for 3 seconds. It stops with a reason if a word is too long for the theme or has characters it can't draw. `--save nan` keeps it as a sign, so `show nan` or `show christmas nan` works later. `text` works without Pillow, but fits about 8 characters and doesn't scroll.

Any signs can be mixed in `show`. Two is the sensible limit, since each part is on screen for about 3 seconds and people need to read it walking past. Mixing anything other than a busy sign with `mummy-only` needs Pillow.

`countdown` must keep running until it ends, so start it in the background. Use it when the user gives a finish time: kids follow a shrinking bar better than a clock time.

A new sign replaces the old one. Signs other than `countdown` stay up until changed.

## Themes

`python3 scripts/sign.py theme station` changes the look and is remembered; `show NAME --theme station` is for one time only.

- `vintage`: tape reel, telephone, typewriter, motel neon, record player
- `station`: railway split-flap board, "RECORDING / DO NOT BOARD"
- `arcade` (default): sleeping beast, robot runner, loading bar
- `classic`: plain icon and big words; suggest it if the others are hard to read from a distance

## The display's own dial

`python3 scripts/sign.py dial` loads the arcade and vintage signs as pages, so the user can change the sign by turning the dial on the clock. Name themes to choose them, such as `dial station`. `dial off` removes them.

The clock doesn't report dial turns. After someone uses it, this computer doesn't know which sign is up, so don't claim to.

## Sounds

Each sign plays a short 8-bit jingle on the computer running the command, through whatever output it is using. The clock's own firmware can't be sent sounds, so don't promise it will come from the clock.

- `show NAME --quiet` skips it once; `sound off`, `sound on` or `sound 30` is remembered.
- `show` returns after the jingle ends. Tell the user to start recording after that, or use `--quiet` if they already are.
- Use `--quiet` if they are already on a call.

To change or add one, edit `SOUNDS` in `scripts/make_sounds.py`. A WAV in `~/.config/pixel-sign/signs` with the sign's name replaces the built-in one. Write original tunes, not ones from real games.

## First use

The clock's address is remembered after one of these:

```bash
python3 scripts/sign.py find --id A3FA      # last 4 characters of the device name; --id is optional
python3 scripts/sign.py setup 192.168.1.50  # IP shown on Ulanzi Studio's device page
```

If `show` notes that the display changes screens, ask before running `hold`, because it alters a clock setting.

## When the clock can't be reached

The command must run on a computer on the same Wi-Fi as the clock. A cloud sandbox can't reach it: give the user the command to run instead, and don't claim the sign changed. On macOS the terminal also needs System Settings > Privacy & Security > Local Network.

## Make a new sign

Needs Pillow. Each file in `scripts/themes/` is one theme. Add a function there with `@scene("theme", "name", frames, ms)`, or add a new file for a new theme. `scripts/pixels.py` has the fonts, palette and helpers: `text()` is 7px tall, `tiny()` is 5px tall and fits 13 characters.

```bash
python3 scripts/make_signs.py name --theme arcade --out ~/.config/pixel-sign/signs --preview /tmp/preview
python3 scripts/sign.py show name
```

Saving to `~/.config/pixel-sign/signs` makes the sign available in every theme and keeps it when the skill is updated. If the skill folder is read-only, copy `scripts/` elsewhere and edit the copy.

Look at the preview before sending it. What works at this size:

- Small children read colour before words. Keep red for stay out, yellow for nearly and green for come in.
- One object doing one thing, plus one or two short words. Bright on black; dark text on a light panel is unreadable.
- Move the object and keep the text still. Avoid fast full-screen flashing.
- Invent characters. Don't copy ones from real games, shows or brands.

For anything else the clock can do (drawing commands, brightness, MQTT), read `references/tc002.md`.

## Support another display

Copy `scripts/displays/tc002.py` as a starting point and keep its function names. The existing signs are drawn at 52x16, so a display of another size needs its own artwork.
