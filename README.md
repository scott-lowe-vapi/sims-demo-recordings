# Sims demo recordings

Public audio for the recording-replay simulations in
`scott-lowe-vapi/gitops-sims-demos` (private). A Vapi transcript replay
fetches its `recordingUrl` when each run starts, so these files must stay
at a stable public HTTPS URL. Once a scenario depends on a file, don't rewrite it in place: add a new
file and point the scenario at it, so older runs stay reproducible.

Every voice here is synthetic (macOS `say`); no real caller is recorded.

| File | Voice | What it tests |
| --- | --- | --- |
| `recordings/refill-request-clean.wav` | Samantha (en-US) | Name, date of birth, two medication names, Rx number, phone number |
| `recordings/refill-request-street-noise.wav` | Samantha (en-US) | The same recording under city street noise at 6 dB SNR |
| `recordings/tricky-drug-names-clean.wav` | Daniel (en-GB) | A spelled surname and three hard drug names |

Raw URL pattern (the scenarios pin a commit SHA in place of `main`):
`https://raw.githubusercontent.com/scott-lowe-vapi/sims-demo-recordings/main/recordings/<file>`

## How they were made

```bash
say -v Samantha -r 175 -o a.aiff "Hi, this is Maria Delgado. ..."
afconvert -f WAVE -d LEI16@16000 -c 1 a.aiff a.wav
python3 tools/mix.py a.wav refill-request-clean.wav
python3 tools/mix.py a.wav refill-request-street-noise.wav city16.wav 6
```

`tools/mix.py` adds 12 s of lead-in and a 5 s tail (the assistant greets
6–10 s into a replay call and the transcriber drops caller audio while it
speaks, so the caller starts after the greeting) and, optionally, mixes a looped noise bed at a
target SNR measured against the voiced samples. The street noise is Vapi's
bundled `city` background sound (Freesound 805343 by Colonnades, CC0-1.0).
