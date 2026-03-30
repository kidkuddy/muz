# v4 Disco Analysis — "Move With Me" (v4.5 optimized disco prompt)

## Prompt Used
Style: Bright crisp nu-disco pop R&B, four-on-the-floor, Doja Cat/Weeknd/SZA refs, BPM 216 half-time, A Minor
Tuning: dry vocals, minimal reverb, bright/crisp/shimmer, centered mix, vocal doubles

## Results: v4.mp3 vs v4 (1).mp3 (both v4.5)

| Metric | v4.mp3 | v4 (1).mp3 | Notes |
|--------|--------|------------|-------|
| Duration | 131.6s | 144.0s | Still overshooting massively (~30s content → 130-144s) |
| BPM | 112.3 | 112.3 | Consistent! Ignored 216, landed at 112 |
| Key | A major | G minor | Asked for A minor — wildly inconsistent |
| RMS Mean | -18.1 dB | -18.2 dB | Matched |
| Dynamic Range | 16.5 dB | 21.0 dB | Big variance between runs |
| Sub (20-60Hz) | 30.0 dB | 28.7 dB | Healthy |
| High-mid (2k-6k) | 2.3 dB | 1.4 dB | Decent! Improved from -3.8 in v1 |
| High (6k-12k) | -10.0 dB | -3.9 dB | Massive variance; v4(1) much brighter |
| Stereo Width | 0.282 | 0.322 | Typical v4.5 range |
| L/R Correlation | 0.668 | 0.554 | Still messy |
| Pitch Correction | 0.57 | 0.49 | Loose |
| Pitch Deviation | 19.9 cents | 22.9 cents | Loose |
| Reverb Mean | 557ms | 1445ms | v4.mp3 is GOOD (v5.5 level!), v4(1) reverted |
| Reverb Max | 1138ms | 2810ms | Same story |
| Delay | No | No | As expected |
| Vocoder | 0.22 | 0.0 | Wasn't asked for; v4.mp3 has some naturally |
| Harmonic Layers | 0.6 | 0.6 | No improvement despite asking for doubles |

## What the v4.5 tuning achieved

### Wins
- v4.mp3 reverb dropped to 557ms — nearly v5.5 quality (500ms target)
- High-mid improved to 2.3 dB (was -3.8 in v1 untuned)
- BPM locked consistently at 112 across both runs

### Losses
- Duration still 2-4x longer than intended — need even shorter lyrics
- High frequencies still -10 dB on one output (bright keywords helped one, not the other)
- Stereo still messy (0.55-0.67 correlation)
- Vocal layers didn't increase (0.6 both, "vocal doubles" instruction didn't land)
- Key is ignored — A minor prompt gave A major and G minor

## Cumulative v4.5 Tuning Learnings

1. "Dry vocals, minimal reverb" works ~50% of the time (1 of 2 v4 runs, 1 of 2 v3 runs)
2. Brightness keywords help but inconsistently (v4(1) got -3.9 highs, v4 still at -10)
3. BPM specification is unreliable — just let v4.5 choose
4. Key specification is completely ignored — don't waste characters on it
5. Duration control requires MUCH shorter lyrics — maybe 6-8 lines total
6. "Vocal doubles" instruction doesn't work — v4.5 stays at 0.5-0.6 layers regardless
7. v4.5 variance between runs is the core problem — generate 4+ and cherry-pick
