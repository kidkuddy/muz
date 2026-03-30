# Suno v4.5 vs v5.5 Analysis Results

## Test Prompt
Genre: Dark synth-pop / alternative R&B with vocoder elements
BPM: 78, Key: G# Minor, Duration: ~60 seconds

## Compare 1: v1.mp3 (v4.5) vs track_4ec400b4.m4a (v5.5)

| Metric | v4.5 | v5.5 | Delta |
|--------|------|------|-------|
| Duration | 120+ sec | ~60 sec | v4.5 overshoots 2x |
| BPM | 60.1 | 123.0 | Both off target (78) |
| Key | G# minor | G# minor | Match |
| RMS Mean | -18.2 dB | -17.8 dB | v5.5 slightly louder |
| Dynamic Range | 23.5 dB | 19.5 dB | v4.5 more dynamic (uneven energy) |
| Sub (20-60Hz) | 31.8 dB | 29.1 dB | v4.5 more sub |
| High-mid (2k-6k) | -3.8 dB | 1.0 dB | v5.5 +4.8 dB brighter |
| High (6k-12k) | -9.9 dB | -2.4 dB | v5.5 +7.5 dB more air |
| Stereo Width | 0.280 | 0.208 | v4.5 wider but messier |
| L/R Correlation | 0.674 | 0.816 | v5.5 cleaner stereo |
| Pitch Correction | 0.47 | 0.64 | v5.5 tighter pitch |
| Pitch Deviation | 23.5 cents | 17.7 cents | v5.5 more precise |
| Reverb Mean Decay | 957 ms | 521 ms | v4.5 drowns in reverb |
| Delay Detected | No | Yes (488ms) | v5.5 uses delay creatively |
| Vocoder Likelihood | 0.00 | 0.29 | v4.5 ignored vocoder entirely |
| Harmonic Layers | 0.5 | 0.8 | v5.5 more vocal stacking |

## Compare 2: v1 (1).mp3 (v4.5) vs track_4a527163.m4a (v5.5)

| Metric | v4.5 | v5.5 | Delta |
|--------|------|------|-------|
| Duration | 92.6 sec | 60.0 sec | v4.5 overshoots ~50% |
| BPM | 117.5 | 112.3 | Both off target |
| Key | G# minor | C# major | v5.5 shifted to relative major |
| RMS Mean | -17.1 dB | -16.2 dB | v5.5 louder |
| Dynamic Range | 17.4 dB | 18.8 dB | v5.5 more dynamic AND louder |
| Sub (20-60Hz) | 29.7 dB | 32.6 dB | v5.5 more sub |
| High-mid (2k-6k) | 0.2 dB | 1.4 dB | v5.5 +1.2 dB |
| High (6k-12k) | -8.1 dB | -4.0 dB | v5.5 +4.1 dB more air |
| Stereo Width | 0.256 | 0.201 | v4.5 wider but sloppier |
| L/R Correlation | 0.751 | 0.832 | v5.5 cleaner stereo |
| Pitch Correction | 0.52 | 0.67 | v5.5 tighter pitch |
| Pitch Deviation | 21.8 cents | 16.5 cents | v5.5 more precise |
| Reverb Mean Decay | 940 ms | 474 ms | v4.5 drowns in reverb |
| Delay Detected | No | No | Neither used delay |
| Vocoder Likelihood | 0.10 | 0.22 | v5.5 attempted vocoder more |
| Harmonic Layers | 0.6 | 0.8 | v5.5 more stacking |

## Consistent v4.5 vs v5.5 Patterns

1. **Duration**: v4.5 overshoots 50-100%. Give it less material.
2. **High frequencies**: v4.5 is consistently 4-7 dB duller above 2kHz. Lacks air/brightness.
3. **Reverb**: v4.5 defaults to ~950ms decay (drowning). v5.5 uses ~500ms (surgical).
4. **Pitch**: v4.5 vocals are looser (22-23 cents std vs 16-17). Less polished.
5. **Vocoder/effects**: v4.5 ignores specific production cues. v5.5 attempts them.
6. **Delay**: v5.5 uses delay effects creatively. v4.5 never does.
7. **Stereo**: v4.5 is wider but with phase issues. v5.5 is tighter and cleaner.
8. **Vocal layers**: v5.5 stacks more harmonies/doubles (0.8 vs 0.5-0.6 mean layers).

## Recommendations for v4.5 Prompt Tuning

- Cut lyrics to ~30 seconds of content (it will stretch to ~45-60s)
- Explicitly ask for bright/airy/crisp mix — compensate for missing highs
- Say "dry vocals, minimal reverb" — fight the reverb default
- Use artist references over technical production cues (v4.5 ignores specifics)
- Don't ask for vocoder/delay — v4.5 can't deliver. Simplify.
- Ask for vocal doubles/harmonies explicitly
- Keep genre tag simple and EDM-adjacent when possible (v4.5 handles electronic better)
