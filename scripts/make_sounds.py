#!/usr/bin/env python3
"""Synthesise the 8-bit sounds in assets/sounds. Standard library only.

  make_sounds.py            rebuild them all
  make_sounds.py focus      rebuild one
A sound is a list of voices; a voice is a list of (note, beats, shape) steps.
Notes are names like "C5", "C5>C6" slides between two, "-" is silence.
"""
import math, os, random, struct, sys, wave

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sounds")
SEMI = dict(zip("C C# D D# E F F# G G# A A# B".split(), range(12)))

def hz(n):
    return 440 * 2 ** ((SEMI[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)

def voice(steps, beat, loud):
    out, phase, rnd, noise = [], 0.0, random.Random(1), 0.0
    for note, beats, shape in steps:
        n = int(RATE * beat * beats)
        if note == "-":
            out += [0.0] * n; continue
        a, b = (hz(x) for x in (note.split(">") * 2)[:2])
        for k in range(n):
            f = a * (b / a) ** (k / n)
            before = phase; phase = (phase + f / RATE) % 1
            if shape == "noise":                     # new random level several times per cycle
                if int(before * 8) != int(phase * 8): noise = rnd.uniform(-1, 1)
                v = noise
            elif shape == "tri": v = 4 * abs(phase - .5) - 1
            else: v = 1 if phase < (.25 if shape == "thin" else .5) else -1
            fade = min(1, k / 60, (n - k) / 200) * (1 - .55 * k / n)
            out.append(v * fade * loud)
    return out

S, N, T, Z = "square", "thin", "tri", "noise"
def run(notes, beats, shape):
    return [(n, beats, shape) for n in notes.split()]

# name: (seconds per beat, [(loudness, steps), ...])
SOUNDS = {
    # creeping tiptoe, then a soft "shh": the beast is asleep
    "recording": (.11, [(.5, run("E4 - D#4 - D4 -", 1, T) + [("C4>C3", 3, T)]), (.16, [("-", 6, Z), ("C7>C6", 4, Z)])]),
    # dialogue box opening, then chatter
    "meeting": (.055, [(.4, run("G4 C5 - - A4 C5 A4 D5 - B4 G4 C5 A4 - E5 A4", 1.2, N))]),
    # run-up and jump
    "focus": (.08, [(.4, run("A3 A3 E4 A3 A3 E4 A4 E4", 1, N) + [("A4>A5", 3, S)]), (.4, run("A2 - A2 - A2 - A2 -", 1, T))]),
    # two shots and a hit
    "working": (.1, [(.35, [("C7>C5", 1.2, N), ("-", .6, N), ("C7>C5", 1.2, N), ("-", .4, N)] + run("B5 E6", 1.3, S)), (.45, [("-", 3, Z), ("C5>C2", 3, Z)])]),
    # key picked up, lock turns, door opens
    "mummy-only": (.08, [(.4, run("E5 G5 B5 E6", 1, N) + [("-", 1, N)] + run("G5 -", .5, S) + [("C4>G4", 2, S), ("E5", 1, S), ("G5", 3, S)])]),
    # two lazy notes down, coffee pouring, a contented pair up
    "break": (.1, [(.4, run("G5 E5 C5", 1.4, T) + [("-", 4.4, T)] + run("E5 G5", 1.6, T)), (.13, [("-", 4.4, Z), ("A5>E6", 4, Z)])]),
    # hurry-up pulse climbing but not finishing
    "almost-playtime": (.085, [(.4, run("C5 - C5 - D5 - D5 - E5 - E5 - F5 G5 A5 B5", 1, S)), (.4, run("C3 - - - D3 - - - E3 - - - F3 - G3 -", 1, T))]),
    # sleigh bells trotting under a little rising tune
    "christmas": (.1, [(.35, run("E5 G5 C6 B5 G5 A5 F5 D5 G5", 1.4, N) + [("C6", 3, N)]), (.14, run("C8 - C8 C8 - C8 C8 - C8 C8 - C8", 1.2, Z))]),
    # three hops, each higher, then an egg found
    "easter": (.09, [(.45, run("C5>G5 - D5>A5 - E5>B5 -", 1.5, T) + [("G5", 1, S), ("C6", 1, S), ("E6", 3, S)])]),
    # a warm, slow chord, then a contented gobble
    "thanksgiving": (.11, [(.4, [("F4", 2, T), ("A4", 2, T), ("C5", 4, T)] + run("D5>A4 D5>A4 D5>A4 F4", .8, N)), (.35, [("F3", 8, T)])]),
    # creaking door, then a ghost sliding up and down
    "halloween": (.12, [(.4, [("A3>D#4", 3, N), ("-", 1, T), ("E4>C5", 4, T), ("C5>D#4", 5, T)]), (.3, [("-", 4, T), ("A2", 4, T), ("G#2", 5, T)])]),
    # level-complete fanfare
    "playtime": (.095, [(.38, run("G4 C5 E5 G5", 1, S) + [("-", .5, S)] + run("A5 F5 A5", 1, S) + [("-", .5, S)] + run("B5 D6", 1, S) + [("E6", 4, S)]),
                        (.22, run("E4 G4 C5 E5", 1, N) + [("-", .5, N)] + run("F5 C5 F5", 1, N) + [("-", .5, N)] + run("G5 B5", 1, N) + [("C6", 4, N)]),
                        (.45, run("C3 C3 G3 C3", 1, T) + [("-", .5, T)] + run("F3 C3 F3", 1, T) + [("-", .5, T)] + run("G3 G3", 1, T) + [("C3", 4, T)])]),
}

def build(name):
    beat, voices = SOUNDS[name]
    tracks = [voice(s, beat, loud) for loud, s in voices]
    mix = [sum(t[k] for t in tracks if k < len(t)) for k in range(max(map(len, tracks)))]
    peak = max(map(abs, mix))
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(v / peak * 22000)) for v in mix))
    return len(mix) / RATE

if __name__ == "__main__":
    for n in sys.argv[1:] or SOUNDS:
        if n not in SOUNDS: sys.exit(f"no sound called {n}; have {', '.join(SOUNDS)}")
        print(f"{n}: {build(n):.2f}s")
