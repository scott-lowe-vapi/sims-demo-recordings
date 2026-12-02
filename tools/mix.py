"""Pad a 16 kHz mono speech WAV with leading silence and optionally mix a looped noise bed at a target SNR.

usage: mix.py speech.wav out.wav [noise.wav snr_db]
"""
import array
import math
import sys
import wave

# The assistant greets about 6-10 s into a replay call, and the transcriber
# drops caller audio while it speaks (measured on prod, 2026-12-02), so the
# caller starts after the greeting and the tail lets the last words finalize.
PAD_SECONDS = 12.0
TAIL_SECONDS = 5.0


def read(path):
    with wave.open(path, "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == 16000, path
        return array.array("h", w.readframes(w.getnframes()))


def rms(samples):
    return math.sqrt(sum(s * s for s in samples) / len(samples))


speech = read(sys.argv[1])
# Speech level from voiced samples only, so leading/trailing silence doesn't skew the SNR.
voiced = [s for s in speech if abs(s) > 300]
speech_rms = rms(voiced)
pad = array.array("h", [0] * int(16000 * PAD_SECONDS))
out = pad + speech + array.array("h", [0] * int(16000 * TAIL_SECONDS))

if len(sys.argv) > 3:
    noise = read(sys.argv[3])
    snr_db = float(sys.argv[4])
    gain = speech_rms / (rms(noise) * 10 ** (snr_db / 20))
    mixed = array.array("h")
    for i, s in enumerate(out):
        v = s + noise[i % len(noise)] * gain
        mixed.append(max(-32768, min(32767, int(v))))
    out = mixed

with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(16000)
    w.writeframes(out.tobytes())
print(sys.argv[2], f"{len(out) / 16000:.1f}s", f"speech_rms={speech_rms:.0f}")
