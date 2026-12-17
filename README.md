# pixel-sign-skill

An agent skill that turns a small LED pixel display into a door sign. Tell your agent "I'm recording" and the family can see it from the hallway.

| Arcade | Vintage | Station |
|---|---|---|
| ![Arcade theme](docs/arcade.gif) | ![Vintage theme](docs/vintage.gif) | ![Station theme](docs/station.gif) |

## Supported displays

| Display | Size | Status |
|---|---|---|
| Ulanzi TC002 (Pixbar), stock firmware | 52x16 | Works |

It talks to the clock directly over your network. No flashing, MQTT broker or account.

Each display has one file in `scripts/displays/`, so adding another means writing that file and drawing signs at its size.

## Try it

You need Python 3 and a computer on the same Wi-Fi as the clock. Its IP address is on Ulanzi Studio's device page.

```bash
python3 scripts/sign.py setup 192.168.1.50
python3 scripts/sign.py show recording
python3 scripts/sign.py show focus mummy-only
python3 scripts/sign.py countdown 20
python3 scripts/sign.py theme station
python3 scripts/sign.py show christmas
python3 scripts/sign.py message "HAPPY BIRTHDAY NAN"
python3 scripts/sign.py clear
```

Naming two signs alternates between them. `countdown` shows the minutes left with a shrinking bar, then switches to `playtime`; leave it running.

Themes: `arcade` (default), `vintage`, `station`, `classic`.

`sign.py dial` puts the signs on the clock's own dial, so anyone can change them without a computer. `sign.py dial off` removes them.

Each sign has an 8-bit jingle, played on your computer because the clock's stock firmware has no way to receive sounds. `sign.py sound off` mutes them.

Signs: `recording`, `meeting`, `focus`, `working`, `break`, `mummy-only`, `almost-playtime`, `playtime`.

Holiday signs, in every theme: `christmas`, `easter`, `thanksgiving`, `halloween`.

![Holiday signs in each theme](docs/holidays.png)

## Write your own message

```bash
pip install pillow
python3 scripts/sign.py message "HAPPY BIRTHDAY NAN"
python3 scripts/sign.py message "BACK AT 3, MUM & DAD" --theme station
python3 scripts/sign.py message "HAPPY BIRTHDAY NAN" --save nan
python3 scripts/sign.py show christmas nan
```

It's drawn in the look of the theme, and longer messages are split over up to five screens. `--save` keeps it as a sign you can show again or pair with another.

Without Pillow, `sign.py text "BACK AT 3" --color "#FFD200"` shows about 8 plain characters.

On a Mac, if the clock can't be reached, allow your terminal under System Settings > Privacy & Security > Local Network.

## Install as a skill

Put this folder where your agent looks for skills. For Claude Code:

```bash
ln -s "$(pwd)" ~/.claude/skills/pixel-sign
```

Other agents that can run shell commands can be pointed at `SKILL.md`.

## Make your own signs

`pip install pillow`, then add a function to a file in `scripts/themes/`, or ask your agent to. You can also show any 52x16 GIF or PNG with `sign.py show path/to/file.gif`.

## Security

The clock accepts commands from anyone on your network, with no password. Keep it on a network you trust, or a separate one for smart home devices. This skill talks only to the clock.

## Tests

```bash
pip install pillow
bash scripts/validate.sh
```

See [CONTRIBUTING.md](CONTRIBUTING.md) to add signs, sounds or themes.

## Related projects

- [Ulanzi's TC002 protocol docs](https://github.com/UlanziTechnology/Ulanzi-U-Clock-TC002)
- [PixDeck](https://github.com/cailurus/PixDeck): a local web app with widgets, games and a pixel editor
- [tc002-customisation](https://github.com/atomicstack/tc002-customisation): detailed community API notes

Unofficial. Not affiliated with Ulanzi. MIT licensed.
