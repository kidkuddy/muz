# muz — Project Instructions

## Song Storage

When generating any Suno song (via `/suno-prompt` or otherwise), always save the result to `songs/<snake_case_title>.txt` in this repo. Do not just print to chat — write the file.

### File format

```
<style prompt on line 1, single line, no breaks>

---

[Intro]
[delivery cues]
lyrics...

[Verse]
...

[Hook]
...

[Outro]
...
```

### Rules

- Filename: `songs/<title>.txt` — snake_case, lowercase, `.txt` extension.
- Line 1: full style prompt as a single line (copy-paste ready for Suno).
- Blank line, then `---`, then blank line.
- Section tags in square brackets: `[Intro]`, `[Verse]`, `[Pre-Hook]`, `[Hook]`, `[Outro]`.
- **Delivery cues** in square brackets — NOT sung. Examples: `[breathy, falsetto]`, `[whispered, close]`.
- **Adlibs** (echoes, backing vocal responses) in parentheses — ARE sung. Place inline at end of the lyric line. Example: `I am the midnight exit (midnight)`. This is the desired Suno behavior — parentheses get sung as backing vocals.
- If a title already exists in `songs/`, append `_v2`, `_v3`, etc. — never overwrite without explicit confirmation.
- After writing the file, surface the path in chat so the user can grab it.

### BPM rule

- **Hard floor: 100 BPM.** Never prompt below 100, regardless of genre tradition. Default range 110–130 (also Suno v4.5's sweet spot).
- If pitching a genre that traditionally lives below 100 (trip-hop, witch house, slow R&B), pitch it at 110+ from the start or pick a different genre.

### Style prompt rules

- **Never put an artist or band name in the style prompt** (e.g. "Daft-Punk-coded", "Gorillaz-style"). The Suno SaaS swaps/strips them on submit, so they do nothing but waste characters and often genericize the output. Describe the actual *sound* instead — the genre, era, instrumentation, groove, and production traits that define that artist's vibe.
- **Do NOT include "female" / "male" or gender descriptors** in the style prompt. Vocal gender is a separate config in Suno — putting it in the prompt is redundant and wastes characters. Describe delivery (breathy, falsetto, deadpan-cool, operatic mezzo, sultry) without gendering it.
- **Always verify character count.** Suno style prompts have a 1000-char hard cap. Before saving the file, count the style prompt's characters. If over 1000, trim adjectives until it fits — do not let a song ship over the limit.

## Composition craft — action items for next generation

These are the quality levers that separate a relistenable track from a boring one on v4.5. Apply every time.

- **Moving harmony over static vamps.** Avoid genres that are one loop by nature (filtered French house, one/two-chord funk vamps) — they render flat and repetitive. Favor a chord progression that actually *moves*. If a vibe demands a vamp genre, give it a moving harmonic or melodic counter-line so it isn't a single loop.
- **Make the arc musical, not just conceptual.** v4.5 renders chords and dynamics, not ideas. A "filter opens across the song" or "signal fades in/out" arc that lives only in the prompt gets ignored. Build the arc from things the engine produces: a sparse intro that adds instruments each section, swelling strings/pads, real dynamic climb to a climax, a breakdown before the final hook.
- **Escalate, don't copy-paste.** Vary hook imagery on each repeat (e.g. light → flare → sun) so the chorus grows. End on resolution, not an identical loop.
- **Emotional stakes carry relisten value.** The tracks that land have a felt stake (a dying signal, breaking free, a reckoning) and a sustained emotional vocal, not just functional deadpan club delivery.
- **Ease off glitch / static / chopped-stutter / granular textures** — overused. Reach for musical movement (filter swells, entering instruments, dynamics) instead of glitch fills. Drop the `[Drop]` chopped-stutter section in favor of a musical build or breakdown.
- **Lyric guardrails:** dark default; about her / the city / power — never a romantic or breakup frame; no prayer/church/religious framing (ages the track); no acid bass or noise-textured "static" melodies (static as a theme word is fine); melodic singing, never rap unless explicitly asked.
