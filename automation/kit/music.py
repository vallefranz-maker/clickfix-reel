#!/usr/bin/env python3
"""Base musicale originale (10 s) -> WAV, con stili davvero diversi.
Uso: music.py out.wav "etichetta genere" [durata_secondi=10]   (l'etichetta libera viene mappata sullo stile per parole chiave)
Stili: lofi pop uke epico funk synth chip bossa swing ska march pizz elec suspense
"""
import sys, numpy as np, wave
sr = 44100; dur = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
t = np.arange(int(sr * dur)) / sr
label = (sys.argv[2] if len(sys.argv) > 2 else "lofi").lower()

KEYS = [("synthwave", "synth"), ("anni 80", "synth"), ("chiptune", "chip"), ("funk", "funk"), ("elettronica", "elec"),
        ("bossa", "bossa"), ("lounge", "bossa"), ("swing", "swing"), ("jazz", "swing"), ("ska", "ska"), ("marc", "march"),
        ("suspense", "suspense"), ("pizzicato", "pizz"), ("commedia", "pizz"), ("ukulele", "uke"), ("uke", "uke"), ("folk", "uke"),
        ("epic", "epico"), ("trailer", "epico"), ("urban", "pop"), ("indie", "pop"), ("pop", "pop"), ("lo-fi", "lofi"), ("lofi", "lofi")]
style = next((v for k, v in KEYS if k in label), "lofi")

Q = {"M": [0, 4, 7], "m": [0, 3, 7], "m7": [0, 3, 7, 10], "M7": [0, 4, 7, 11], "7": [0, 4, 7, 10], "6": [0, 4, 7, 9], "dim": [0, 3, 6]}
# stile: bpm, progressione [(radice midi, qualita')], suono accordi, basso, batteria, swing
ST = {
    "lofi":    dict(bpm=80,  prog=[(60,"M7"),(57,"m7"),(53,"M7"),(55,"7")], chord="pad",   bass="root",  drums="boom",  swing=.12, wave="sine"),
    "pop":     dict(bpm=112, prog=[(60,"M"),(55,"M"),(57,"m"),(53,"M")],    chord="stab8", bass="root8", drums="four",  swing=0,   wave="saw"),
    "uke":     dict(bpm=120, prog=[(60,"M"),(53,"M"),(55,"M"),(60,"M")],    chord="strum", bass="root",  drums="shaker",swing=0,   wave="pluck"),
    "epico":   dict(bpm=90,  prog=[(57,"m"),(53,"M"),(60,"M"),(55,"M")],    chord="strings",bass="root", drums="epic",  swing=0,   wave="saw"),
    "funk":    dict(bpm=100, prog=[(52,"7"),(52,"7"),(57,"7"),(52,"7")],    chord="offstab",bass="funk", drums="funk",  swing=.05, wave="square"),
    "synth":   dict(bpm=100, prog=[(57,"m"),(53,"M"),(60,"M"),(55,"M")],    chord="arp8",  bass="root8", drums="four",  swing=0,   wave="saw"),
    "chip":    dict(bpm=140, prog=[(60,"M"),(55,"M"),(57,"m"),(53,"M")],    chord="arp16", bass="root8", drums="chip",  swing=0,   wave="square"),
    "bossa":   dict(bpm=128, prog=[(62,"m7"),(55,"7"),(60,"M7"),(57,"7")],  chord="bossa", bass="bossa", drums="bossa", swing=0,   wave="pluck"),
    "swing":   dict(bpm=124, prog=[(60,"6"),(57,"7"),(62,"m7"),(55,"7")],   chord="comp",  bass="walk",  drums="swing", swing=.33, wave="pluck"),
    "ska":     dict(bpm=150, prog=[(60,"M"),(65,"M"),(60,"M"),(67,"M")],    chord="upstroke",bass="walk",drums="ska",   swing=0,   wave="pluck"),
    "march":   dict(bpm=116, prog=[(60,"M"),(55,"M"),(53,"M"),(60,"M")],    chord="oompah",bass="oom",   drums="march", swing=0,   wave="square"),
    "pizz":    dict(bpm=108, prog=[(60,"M"),(67,"7"),(60,"M"),(65,"M")],    chord="pizz",  bass="staccato",drums="shaker",swing=.1, wave="pluck"),
    "elec":    dict(bpm=118, prog=[(57,"m7"),(53,"M7"),(60,"M7"),(55,"7")], chord="arp8",  bass="root8", drums="four",  swing=0,   wave="sine"),
    "suspense":dict(bpm=92,  prog=[(57,"m"),(52,"7"),(57,"m"),(53,"dim")],  chord="pizz",  bass="staccato",drums="tick",swing=0,   wave="pluck"),
}[style]

rng = np.random.default_rng(7)
mf = lambda m: 440.0 * 2 ** ((m - 69) / 12)
beat = 60 / ST["bpm"]; bar = beat * 4
out = np.zeros_like(t)

def osc(f, n, wave):
    tt = np.arange(n) / sr
    if wave == "sine":   return np.sin(2*np.pi*f*tt) + .25*np.sin(4*np.pi*f*tt)
    if wave == "square": return np.sign(np.sin(2*np.pi*f*tt)) * .5
    if wave == "saw":    return (2*((f*tt) % 1) - 1) * .6
    # pluck: armoniche con decadimento rapido
    return sum(h*np.sin(2*np.pi*f*(i+1)*tt)*np.exp(-tt*(6+4*i)) for i, h in enumerate((1, .5, .3, .15)))

def put(s0, sig):
    if s0 >= len(out): return
    e = min(s0 + len(sig), len(out)); out[s0:e] += sig[:e-s0]

def note(m, d, amp, wave, a=.01, r=.08, octave=0):
    n = max(int(d*sr), 16); x = osc(mf(m+12*octave), n, wave) * amp
    na = min(int(a*sr), n); x[:na] *= np.linspace(0, 1, na)
    nr = min(int(r*sr), n); x[-nr:] *= np.linspace(1, 0, nr); return x

def at(b, sw=True):  # tempo in battute di beat con swing sugli ottavi dispari
    frac = b % 1; base = int(b)
    if sw and ST["swing"] and abs(frac-.5) < .01: frac = .5 + ST["swing"]*.5
    return int((base + frac) * beat * sr)

nb = int(dur / bar) + 1
for i in range(nb):
    root, q = ST["prog"][i % 4]; notes = [root + x for x in Q[q]]; b0 = i * 4; w = ST["wave"]; cs = ST["chord"]
    if cs in ("pad", "strings"):
        for m in notes: put(at(b0), note(m, bar*1.02, .07 if cs == "pad" else .06, w, a=.25 if cs == "strings" else .05, r=.4))
    elif cs == "stab8":
        for k in range(8):
            for m in notes: put(at(b0 + k/2), note(m, beat*.4, .05, w, r=.1))
    elif cs == "strum":
        for k in (0, 1, 1.5, 2.5, 3):
            for j, m in enumerate(notes): put(at(b0 + k) + j*int(.012*sr), note(m, beat*.9, .07, "pluck", octave=0))
    elif cs == "offstab":
        for k in (.5, 1.5, 2.25, 3.5):
            for m in notes: put(at(b0 + k), note(m, beat*.18, .06, w, r=.05))
    elif cs in ("arp8", "arp16"):
        step = .5 if cs == "arp8" else .25
        for k in range(int(4/step)):
            m = notes[k % len(notes)] + (12 if (k // len(notes)) % 2 else 0)
            put(at(b0 + k*step), note(m, beat*step*.9, .07, w, r=.04))
        if cs == "arp8":
            for m in notes[:3]: put(at(b0), note(m-12, bar, .03, "sine", a=.3, r=.5))
    elif cs == "bossa":
        for k in (0, 1.5, 2, 3.5):
            for m in notes[1:]: put(at(b0 + k), note(m, beat*.7, .06, "pluck"))
    elif cs == "comp":
        for k in (0, 1.5, 2.5):
            for m in notes[1:]: put(at(b0 + k), note(m, beat*.4, .06, "pluck"))
    elif cs == "upstroke":
        for k in (.5, 1.5, 2.5, 3.5):
            for m in notes: put(at(b0 + k), note(m, beat*.2, .07, "pluck"))
    elif cs == "oompah":
        for k in (1, 3):
            for m in notes: put(at(b0 + k), note(m, beat*.4, .06, w, r=.05))
    elif cs == "pizz":
        for k in (0, 1, 2, 3):
            put(at(b0 + k + (.5 if k % 2 else 0)), note(notes[k % len(notes)], beat*.25, .12, "pluck", octave=0))
    bs = ST["bass"]; r0 = root - 24
    if bs == "root":
        for k in (0, 2): put(at(b0 + k), note(r0, beat*1.6, .25, "sine", r=.3))
    elif bs == "root8":
        for k in range(8): put(at(b0 + k/2), note(r0, beat*.45, .2, "sine", r=.08))
    elif bs == "funk":
        for k in (0, .75, 1.5, 2, 2.5, 3.25): put(at(b0 + k), note(r0 + (12 if k in (1.5, 3.25) else 0), beat*.3, .24, "sine", r=.05))
    elif bs == "bossa":
        for k, m in ((0, r0), (1.5, r0 + 7), (2, r0), (3.5, r0 + 7)): put(at(b0 + k), note(m, beat*.8, .22, "sine"))
    elif bs == "walk":
        for k, m in enumerate((r0, r0 + Q[q][1], r0 + 7, r0 + Q[q][1])): put(at(b0 + k), note(m, beat*.9, .24, "sine", r=.1))
    elif bs == "oom":
        for k in (0, 2): put(at(b0 + k), note(r0 + (7 if k else 0), beat*.7, .26, "sine"))
    elif bs == "staccato":
        for k in (0, 1, 2, 3): put(at(b0 + k), note(r0 + (7 if k % 2 else 0), beat*.2, .22, "sine", r=.05))

# batteria
def kick(a=.5):
    n = int(.18*sr); tt = np.arange(n)/sr; return a*np.sin(2*np.pi*(120*np.exp(-tt*18)+40)*tt)*np.exp(-tt*14)
def snare(a=.14, d=25):
    n = int(.15*sr); return a*rng.standard_normal(n)*np.exp(-np.arange(n)/sr*d)
def hat(a=.05, d=90):
    n = int(.04*sr); return a*rng.standard_normal(n)*np.exp(-np.arange(n)/sr*d)
D = ST["drums"]
for i in range(nb):
    b0 = i * 4
    if D == "boom":
        for k in (0, 2.5): put(at(b0 + k), kick(.45))
        for k in (1, 3): put(at(b0 + k), snare(.1))
        for k in range(8): put(at(b0 + k/2), hat(.03))
    elif D == "four":
        for k in range(4): put(at(b0 + k), kick(.5))
        for k in (1, 3): put(at(b0 + k), snare(.14))
        for k in range(8): put(at(b0 + k/2 + .0), hat(.04 if k % 2 == 0 else .06))
    elif D == "shaker":
        for k in range(8): put(at(b0 + k/2), hat(.05, 60))
        for k in (0, 2): put(at(b0 + k), kick(.3))
    elif D == "epic":
        for k in (0, 2): put(at(b0 + k), kick(.7))
        for k in (1, 3): put(at(b0 + k), snare(.2, 12))
        put(at(b0 + 3.5), snare(.2, 12))
    elif D == "funk":
        for k in (0, 1.75, 2.5): put(at(b0 + k), kick(.5))
        for k in (1, 3): put(at(b0 + k), snare(.18))
        for k in range(16): put(at(b0 + k/4), hat(.035))
    elif D == "chip":
        for k in (0, 2): put(at(b0 + k), kick(.4))
        for k in (1, 3): put(at(b0 + k), snare(.16, 40))
        for k in range(8): put(at(b0 + k/2), hat(.05, 140))
    elif D == "bossa":
        for k in (0, 1.5, 2, 3.5): put(at(b0 + k), hat(.09, 70))
        for k in (0, 2): put(at(b0 + k), kick(.25))
    elif D == "swing":
        for k in range(4): put(at(b0 + k), hat(.06, 50))
        for k in (1.5, 3.5): put(at(b0 + k), hat(.05, 50))
        put(at(b0), kick(.2))
    elif D == "ska":
        for k in range(4): put(at(b0 + k), kick(.35) if k % 2 == 0 else snare(.13))
        for k in range(8): put(at(b0 + k/2), hat(.03))
    elif D == "march":
        for k in (0, 2): put(at(b0 + k), kick(.45))
        for k in (1, 3): put(at(b0 + k), snare(.2, 18)); put(at(b0 + k + .5), snare(.1, 18))
    elif D == "tick":
        for k in range(4): put(at(b0 + k), hat(.08, 80))

if style not in ("chip", "ska"):  # filtro passa-basso leggero: toglie la ruvidita' delle onde saw/square
    a = 0.35
    for i in range(1, len(out)): out[i] = out[i-1] + a * (out[i] - out[i-1])
out += 0.003 * rng.standard_normal(len(out))
fade = np.ones_like(out); fade[:int(.3*sr)] = np.linspace(0, 1, int(.3*sr)); fade[-int(1.0*sr):] = np.linspace(1, 0, int(1.0*sr))
out *= fade; out /= max(1e-9, np.abs(out).max()) / 0.8
with wave.open(sys.argv[1], 'wb') as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes((out * 32767).astype('<i2').tobytes())
print("stile:", style)
