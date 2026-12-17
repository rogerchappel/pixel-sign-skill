# Security Policy

## Supported Versions

There are no versioned releases yet. Fixes go to `main`.

## Reporting a Vulnerability

Please don't post exploit details, secrets or personal data in public issues or pull requests. Use "Report a vulnerability" on the repository's Security tab. If that isn't available, open an issue asking for a private way to report, without the details.

## What This Skill Does

- Sends plain HTTP requests to the clock address you give it, and nowhere else.
- `find` listens for the clock's broadcast on your network for a few seconds.
- Stores the clock's address, theme and sound level in `~/.config/pixel-sign/`.
- Needs no password, account or cloud service, and collects nothing.

## Known Limits of the Clock

The TC002's stock firmware accepts commands from anyone on the same network, without a password and unencrypted. This skill can't change that. Use a network you trust, or a separate one for smart home devices.
