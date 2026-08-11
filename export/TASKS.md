# muz — local task queue

Deferred jobs surfaced during the rating pass. Work these when the rating pass pauses or completes.

## Open

### 1. Replicate "BLINDING FEELINGS" on v4.5  `[replicate]`
- **Why:** user loves it (rated good, replay=high, order #14) but it's a 60s chirp-crow (old-model) snippet.
- **Source track:** id `817ebb28-b243-4a37-a33c-0494c33a10cd`, `rate.py show 14` for full prompt.
- **Original prompt problems for v4.5:** written as a timestamped production table · references "Weeknd After Hours" (Suno strips artist names) · 74 BPM (under the 100 floor).
- **Rebuild plan:** `/suno-prompt` → single-line style prompt describing the *sound* — cold nocturnal dark synth-pop / alt-R&B, straight cold-grid groove, analog synth pads, pulsing 808 sub, distant reverb claps, pitched-up delay-drenched near-robotic whisper vocals. Drop the artist name. Lift to ~110 BPM. Full length, not 60s.
- **Status:** a v4.5 remake already exists in the export (order #46, id `1ab85aa4-f54d-442c-9f2b-2e0da0a02e48`) at 129 BPM — user rated it **very bad**. Speeding it up killed the cold intimacy.
- **Revised plan:** the ~74 BPM crawl IS the magic. Redo at a slow tempo (accept sub-100 for this after-hours lane, OR try ~90 as a compromise), preserve the cold intimate delivery. The v4.5 129-BPM approach is a dead end.
