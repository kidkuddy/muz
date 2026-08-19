# Song Rating Project — process & state

Long-run listen-and-rate pass over the full Suno export (357 clips). Runs over many sessions.
**All state lives in `export/ratings.csv`.** Resume any time — nothing is lost between sessions.

## The loop (per session)

1. `python3 export/rate.py next 5` → next 5 unrated tracks + progress. Each prints a
   `https://suno.com/song/<id>` link the user opens to **listen live**.
2. While the user listens, Claude may run `python3 export/rate.py analyze <order>` — fetches the mp3 and
   runs **fast** production analysis (~4-7s): BPM, key, dynamics, frequency balance, stereo. On-demand per
   track (a publish candidate, or when the ear flags something), not forced on all 357.
   - **Vocal separation (demucs) is OFF by default** — it runs ~10x slower than realtime on this machine
     and times out even on a 90s trim. `analyze.py --vocals` opts back in, only worth it on a box where
     demucs works. Fast metrics already carry the production read (they diagnosed Purple Hour = muffled+static).
   - Audio loads at 44.1kHz so the top-octave (`air`) reading is real, not a sample-rate artifact.
3. Discuss, then record: `python3 export/rate.py set <order> mood=.. energy=.. quality=.. publish=.. playlist=.. note="..." analysis="..."`
4. Repeat. `python3 export/rate.py stats` any time for progress + breakdowns.

## Schema (columns in ratings.csv)

| field | values |
|-------|--------|
| `mood` | free feel: dark, menace, party, hype, comfort, melancholy, hypnotic, aggressive, building, downtempo, dreamy, epic … |
| `energy` | low / mid / high |
| `quality` | **good / mid / bad** (this is the "rated?" flag — a row with quality set is done) |
| `replay` | low / mid / high — listens before it goes stale (stickiness) |
| `publish` | yes / no / maybe — **the user's explicit call; leave blank until they say** |
| `playlist` | one **use/sync code** (see below) — where the song belongs |
| `flags` | `;`-separated shorthand codes (see below) |
| `note` | one-line why |
| `analysis` | one-line takeaway from music-analyze, if run |
| `rename` | proposed new title or rename-context for weak/placeholder titles (user renames later) |
| `rated_at` | auto-stamped on `set` |

Order is a frozen seed-42 shuffle (357 rows). Prompt tags are NOT copied into the ledger — `rate.py show <order>`
joins them from `all_songs.json` when needed (keeps the ledger lean).

## Code sheet (controlled vocabulary — append-only, mint new ones as needed)

**quality** — `good` (like it) · `mid` (meh / interchangeable, not bad) · `bad` (skip / hard to listen) ·
`skip` (deliberately not rated — dup/redo/deferred; keeps it out of `next` without faking a verdict)

**Key finding on the analyzer's limits:** the fast metrics predict **bad** well (muffled + slow + dull top → weak, so far reliable)
but predict **good** poorly. What the user loves is a *compositional event* — a switch, a drop, a "wow" moment — which
dynamic range and frequency balance cannot see. A track can be dynamic, bright and wide and still be `mid` ("nothing crazy
happening"). Use the meter to flag likely duds, not to pick winners.

**KEY↔MOOD MATCH (corrected — supersedes the earlier "major key = bad"):** major key is NOT bad per se. Major-key tracks
that try to be dark/emotional/heroic FAIL (Cold Front, Footnotes-heroic, Purple Melting) — wrong key for the mood. But major-key
tracks that are HAPPY / funky / club / kpop are fine and can even be favorites (Signal Girl = major-key `favorite`; Ariana disco,
Liquid Hour, Kitchen Light = good). Rule: **minor for dark/emotional, major for happy/upbeat.** A key/mood mismatch is the real dud
signal — so don't fast-flag a major-key *funk/fun* track as a likely dud. EXCEPTION: a *well-executed* major heroic can still land (Dernier Signal = major, heroic, favorite) — the rule is a tendency, not a law; minor is just the safer bet for dark/heroic.

**KEY↔MOOD, SHARPENED by the 285–299 batch (15 Aug) — a mismatch costs you the *favorite*, not the track.**
The batch was pre-analyzed and four tracks were flagged as likely duds on key/mood mismatch before he listened.
Three of the four came back `good`: #288 Already Know (dark-trap brief → D# major, air −31 — flagged as the
*strongest* dud signal in the batch) → `good`, drive, `static;night`; #294 Neon Rain Name (brief explicitly asked
minor at 150 → D# major at 118) → `good`, sync-fight; #297 Neon Goes Black (dark chase brief → C major) → `good`,
`recheck`. Only #292 was `bad`, and it was `dup;soulless` — mismatch was not doing the work there.
**So mismatch does not predict `bad`. It predicts ceiling.** All three mismatched tracks stopped at `publish=maybe`
with low/mid replay and no `favorite` — none was a signature. Meanwhile all three tracks in the batch that reached
`publish=yes` + `replay=high` (#286 F min, #287 E min, #298 C min) were minor AND hit their brief's key.
Restated: **key/mood match is a necessary condition for signature, not a filter for listenable.** A mismatched dark
brief usually still renders an enjoyable track — it just lands in a *different lane* than intended (drive/sync-fight
instead of dark), which is why it reads `good` but never `great` per GOOD vs GREAT below.

**Corollary — minor does not rescue a track either.** #285 Clockwise Carousel was the one variable-controlled test:
its #269 sibling was `mid`/`too-happy` and this take rendered *minor* as wanted. Still `mid`, still `too-happy`.
Key is a ceiling condition on both sides; it is not a cause of quality.

**Standing caution for pre-reads:** on this batch the metrics scored 2/2 on the skips, 1/4 on the dud flags, and
missed in both directions on the winners (#286 flagged narrow-stereo → `favorite`; #299 called the healthiest
balance in the batch → `mid`, `girly;forgettable`). The "predicts bad well, predicts good poorly" note above is now
too generous — it predicts **bad poorly too** once key/mood is the only evidence. Trust the meter on muffled+dull
top (#288's air −31 did surface as `static`), not on key.

**Tempo-detector caution, confirmed by #332:** Silence Strategy was prompted at 78 BPM and the analyzer reported
152 BPM, yet he heard it as slow, chill R&B and liked it very much. The detector can count a half-time groove in
double-time. Do not call a slow brief failed from detected BPM alone; perceived pocket outranks the number.

**GOOD vs GREAT (his own words):** `good` = enjoyable. `great`/`favorite` = it makes him **RELATE** — a felt personal connection, not just a nice listen ("great needs to make me relate, this one is just enjoyable"). This is why the favorites/high-replay cluster on emotional-relatable + personal tracks, and why a technically-fine club track stays `good`, never `great`. Publishing tiers should respect this: enjoyable ≠ signature.

**Rap nuance (refined):** a rap *section* dropped into an otherwise-melodic song drags it (`rap-dip` — dune trap, both weak passenger-seat takes). BUT rap/trap as the *whole genre*, done well, can work (#105 Quiet = rap/trap, liked, his best sibling). So: no rap *breaks* in melodic songs; a committed rap/trap track is fine.

**Slowness can be the magic:** BLINDING FEELINGS #14 (~74 BPM) is a favorite; the 129-BPM v4.5 remake (#46) is `bad`. For the
cold-emotional/after-hours lane, the sub-100 crawl carries the intimacy — the 100-BPM floor may be wrong for THAT lane specifically.

**Generation lessons from best_view v1/v2 (#358/#359 — a dark-menace brief):**
- **NO unbacked whisper intro.** He hates a whispered opening that isn't immediately paid off by a drop/effect. First thing he flagged on BOTH. Whisper is fine only when it resolves straight into a drop.
- **Stop the opera / operatic-menace fusion** — it reads as "wanna-be," not menace.
- **"Wanna-be hard drops":** an orchestral swell labeled as a drop does NOT land as a real drop. His real drops (Villain Now, Bills) hit via arrangement flip / 808-trap impact, not a belted-orchestra climax.
- **v4.5 KEY ROULETTE is real and breaks the dark lane:** the brief said MINOR; both takes came out MAJOR (D / D#) → the exact key-mood mismatch that flattens dark tracks. You cannot reliably force minor on v4.5. Dark-menace generations are a gamble — run several takes and keep only ones that land minor, or lean the concept somewhere v4.5's major-default doesn't fight the mood.
- Vocals themselves render well (`great-vocals` on v2). The problem is arrangement/key, not voice.

**use / sync codes** (the `playlist` column — one primary):
`sync-fight` combat/action bg, no emotional weight · `sync-boss` epic/boss · `sync-character` character intro/theme ·
`sync-scene` cinematic/ambient scene · `party` · `drive` night drive · `focus` work/study · `comfort` emotional-security / mood-repair soothing · `reflection` introspective/deep-listen (e.g. Oud melodies) · `victory` triumphant afterglow / post-win celebration (e.g. Yalla) · `lead` strong enough to be a standalone lead listen (the die-on-hill ones)

**flags** (`;`-joined, multi):
`slow-burn` late payoff / patience tax · `generic` interchangeable in its genre · `genre-fusion` distinctive blend · `folklore` Arabic/Tunisian folk fusion (a strong favorite-lane) ·
`strong-character` distinct vocal/attitude identity · `theatrical` orchestral/dramatic · `stakes` real emotional stakes (rare, valuable) · `has-message` substance/meaning, says something (rare, valuable) ·
`favorite` personal standout / OG · `catchy-hook` · `great-hook` · `great-vibe` · `great-buildup` · `great-drop` · `great-transition` ·
`great-bridge` · `great-ending` · `good-melody` · `interesting` · `basic-melody` · `basic-bass` · `static` no harmonic movement ·
`repetitive` · `muffled` dull top / bass-piled · `bad-intro` · `great-intro` · `bad-bridge` weak bridge section · `too-long` · `rap-dip` rap section is the weak part ·
`good-vibe` · `great-vocal-fx` vocal production/effects standout · `mood-dependent` only lands in a specific mood · `everyday` works regardless of mood — a true daily-driver keeper (opposite of mood-dependent) · `dated` old-ish/dated sound · `power-fantasy` dominance/villain energy ·
`iconic` top-tier standout · `one-and-done` enjoyable once/twice, not repeat · `not-comfort` not a mood-repair piece · `slow-start` intro drags ·
`not-for-me` genre/type mismatch · `cringe` actively cringe/dislikes the style · `failed-concept` engine missed the brief (e.g. "heroic") ·
`weeknd-vibe` cold emotional After-Hours lane · `emotional` real emotional weight · `heroic` triumphant/hero energy ·
`great-dynamics` strong dynamic switches · `dated-drop` 2014-style dated EDM drop · `reference` a "done right" exemplar to emulate (e.g. Bills = heroic) ·
`lost-focus` failed to hold attention mid-listen (engagement negative) · `forgettable` pleasant but doesn't stick · `soulless` emotionally empty, no soul · `girly` reads girly/dramatic (a negative for his aesthetic) · `disney` disney-ish/childish belted hook (a negative) · `different-model` chirp-fenix = v5.5, NOT the working v4.5 model — exclude · `beautiful` pretty/emotional aesthetic · `punk` punk-club energy · `club` club-style · `rock` rock/rocky · `house` house/pro-house · `cool-samples` standout sample work · `dup` alt take/redo of another track (note which take to keep) · `sample` built as a sample/remix of another track · `failed-reproduce` attempt to reproduce another song that missed the target vibe · `defer` handle later · `random` chaotic/too-random · `different-genre` off his usual lane but works · `rap-genre` full rap/trap track (works, unlike a rap-dip break) · `sample-source` harvest-for-samples candidate ·  · `optimistic` bright/uplifting under a dark surface · `psychedelic` trippy/psych textures · `minimal` sparse-but-effective · `great-bass` standout bassline · `weak-hook` weak/forgettable hook · `early-era` from his first-era generations · `harsh` ear-hurting · `taylor-swift-ish` girly pop cousin (negative) · `too-happy` over-happy/saccharine (off-putting to him) · `happy-edm` overly-hopeful EDM (a dislike) · `familiar` feels like his other songs (generic cousin) · `808` prominent 808 feel · `short` under ~90s · `instrumental`

**process flags** (not quality — workflow markers):
`recheck` rated under low focus/confidence → re-serve later for a consistency pass · `experiment` throwaway test ·
`no-ship` exclude from playlist-gen + publish output, but STILL used for insights · `replicate` rebuild candidate on the current v4.5 model

**Consistency pass:** tracks flagged `recheck` get re-served near the end; compare the second rating to the first to catch drift.
**Note on analyzer BPM:** it can double- or half-count (e.g. a 74-BPM track reads as 144). Cross-check against the prompt's stated BPM when it matters.

## Goal / what the ratings feed

- **Publish decisions** — `publish=yes` set → public playlist candidates.
- **Playlists** — group by `playlist` tag once enough are rated.
- **Generation insights** — cross `quality`/`mood` against prompt tags (via `show`) to learn what prompts land.

## Files

- `ratings.csv` — the ledger (source of truth).
- `rate.py` — driver (next / show / set / fetch / stats).
- `build_ledger.py` — one-shot builder; refuses to overwrite an existing ledger.
- `all_songs.json` / `all_songs.csv` — raw Suno export (357 clips, prompt tags).
- `score.py` / `scored.json` — separate: keyword-scores the *prompt text*, not the audio. Secondary signal only.
- `audio_cache/` — downloaded mp3s for analysis (gitignore-able).
