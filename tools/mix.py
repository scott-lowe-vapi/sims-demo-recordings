"""Build a replay recording from a 16 kHz mono speech WAV.

usage: mix.py speech.wav out.wav [--opener hello.wav] [--noise noise.wav --snr DB]

Layout: lead-in, the opener ("Hello?"), a pause for the assistant's greeting,
the speech, then a tail. A replayed assistant greets only once it hears the
caller, and the transcriber drops caller audio while the assistant speaks
(measured on prod, 2026-12-02), so the message waits for the greeting to end
and the tail lets the last words finalize.
"""
import argparse
import array
import math
import wave

LEAD_IN_SECONDS = 1.5
GREETING_PAUSE_SECONDS = 7.0
TAIL_SECONDS = 5.0
RATE = 16000


def read(path):
    with wave.open(path, "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == RATE, path
        return array.array("h", w.readframes(w.getnframes()))


def silence(seconds):
    return array.array("h", [0] * int(RATE * seconds))


def rms(samples):
    return math.sqrt(sum(s * s for s in samples) / len(samples))


parser = argparse.ArgumentParser()
parser.add_argument("speech")
parser.add_argument("out")
parser.add_argument("--opener")
parser.add_argument("--noise")
parser.add_argument("--snr", type=float, default=6.0)
args = parser.parse_args()

speech = read(args.speech)
# Speech level from voiced samples only, so silence doesn't skew the SNR.
speech_rms = rms([s for s in speech if abs(s) > 300])
out = silence(LEAD_IN_SECONDS)
if args.opener:
    out += read(args.opener) + silence(GREETING_PAUSE_SECONDS)
out += speech + silence(TAIL_SECONDS)

if args.noise:
    noise = read(args.noise)
    # Amplitude ratio for a power ratio in dB is 10^(dB / 20).
    gain = speech_rms / (rms(noise) * 10 ** (args.snr / 20))
    out = array.array(
        "h",
        (max(-32768, min(32767, int(s + noise[i % len(noise)] * gain))) for i, s in enumerate(out)),
    )

with wave.open(args.out, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(out.tobytes())
print(args.out, f"{len(out) / RATE:.1f}s", f"speech_rms={speech_rms:.0f}")
