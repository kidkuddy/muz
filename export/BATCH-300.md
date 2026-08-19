# Batch to 300 — orders 285–299

**Real state: 286/359 rated, not 250/360.** The goals board was two sessions stale.
300 is **14 tracks**, and two of them are dup-cluster cleanup. ~35 min of actual listening.

Every track below is already analyzed (`analysis` column written). Fast metrics predict
**bad** well and **good** poorly — so the reads below flag likely duds only. A track with no
flag is not a prediction that it's good, it just isn't pre-condemned.

Record with:
`python3 export/rate.py set <order> mood=.. energy=.. quality=.. replay=.. publish=.. playlist=.. flags=".." note=".."`

---

## Clear these two first (30 seconds, no listening)

| # | Title | Why |
|---|-------|-----|
| **295** | WASTE YOUR TIME Pt2 (chirp-crow, 60s) | **9th twin.** 7 siblings already rated: 6 `bad`/`skip`, 1 `mid`. You already called this cluster in a past session — "waste of time ig, it was an experiment eitherway" — and it never got written down. 82 BPM F min, 19dB range. |
| **296** | track_4ec400b4 (62s, no prompt tags, 1 play) | **3 twins, all `skip`.** Untitled fragment, no prompt in the export. |

Proposed, needs your word: `set 295 quality=skip flags="skip;dup;no-ship"` · `set 296 quality=skip flags="skip;dup"`

---

## Sitting 1 — 285, 286, 287, 288, 289  (~14 min)

**285 · Clockwise Carousel** · 137s · https://suno.com/song/574b2ff7-67bf-4b09-b0df-2c4730f3cc2a
126 BPM · **D minor** · 30dB range · width 0.33
Carnival psych-pop. Sibling of #269 which you called `mid` / `too-happy` — **this take landed minor**, which is the one variable that was wrong last time. Straight A/B against #269.

**286 · Dopamine Highway** · 168s · https://suno.com/song/7c774fea-ee07-4401-b2d0-ff850a232db2
144 BPM · F minor · 18dB range · **width 0.18 (narrow)**
Breakbeat psych-pop, brief asked for hard drops + kinetic bridge breakdown. Key/mood fine. Narrow stereo + 18dB range for a "hard drop" brief — listen for whether the drops actually hit or just get louder.

**287 · Medina** · 197s · https://suno.com/song/61ac6990-051e-4ca0-854a-403cbb96a9ea
91 BPM · E minor · 26dB range · air −17
**The folklore lane** — maqam synths, oud, darbuka, ney. That lane is a documented favourite lane for you. Dull top end is in the brief (lo-fi, dusty, sun-bleached), so don't read air −17 as a defect here. Candidate for `folklore` + a `reflection`/`lead` call.

**288 · Already Know** · 165s · https://suno.com/song/36ddaddf-78f0-4479-ae29-0d55c3356104
148 BPM · **D# MAJOR** · himid −2 · high −12 · **air −31**
⚠️ **Strongest dud signal in the batch.** Brief was "dark minimal cinematic trap, cold, ominous, slow devastating presence" — it rendered **major** and at 148 BPM, and the top octave is dead (air −31, worst here by 14dB). Key/mood mismatch *plus* muffled — the exact pair that has been reliable for `bad`.

**289 · Dashboard** · 186s · https://suno.com/song/f9f7ba54-b4c6-4a6d-bdae-5fe8bbaddaeb
123 BPM · G minor · 19dB range · width 0.20
Dark cinematic synth-pop, club textures. BPM hit the brief (122 asked, 123 got), key correct for the mood. Nothing pre-condemns it. Narrow-ish and only 19dB, so the question is whether there's an actual event in it or it's another competent `mid`.

---

## Sitting 2 — 290, 291, 292, 293, 294  (~11 min)

**290 · Fluorescent lights** · 205s · https://suno.com/song/a988f10e-0bdb-4254-9410-27fbc23546bb
120 BPM · D minor · 19dB · width 0.30 · air −9
Nu-disco funk revival, powerhouse vocal. Minor-key funk is fine — the key rule only bites when a *dark* brief goes major. **205s is the longest in the batch**; watch for `too-long`.

**291 · Chrome Baptism** · 92s · https://suno.com/song/2304f6d1-e22d-44c1-9b0a-feb0aa2a5a3b
120 BPM · **G# minor (brief asked G# minor — exact hit)** · **13dB range (flattest here)**
Twin already rated `good`. Brief asked 78 BPM and it came out 120 — the hollow mechanical crawl the brief wanted isn't there. 13dB range says very compressed. Vocoder dark synth-pop, 92s.

**292 · Burn It All Down** · 141s · https://suno.com/song/aba7daab-bedd-42fa-a6f7-706e85c02420
118 BPM · **D MAJOR** · **sub 40 (bass-piled)** · air −14
⚠️ Brief: aggressive double-time rap, distorted detuned 808s, "maximum impact". Rendered **major** — mismatch for aggression. Twin already rated `bad`. Counterweight: your rule says a *committed* rap/trap track can work (#105 Quiet), so this isn't auto-dead the way 288 is — but it's the second-weakest read here.

**293 · Lazy stuff, the weeknd goin chill** · 75s · https://suno.com/song/45ad9e4b-6d34-4f83-9861-56660d880e39
103 BPM · **D# minor (brief asked Eb minor, 104 BPM — exact hit on both)** · **31dB range** (widest dynamics in batch)
Cold after-hours lane, the BLINDING FEELINGS territory. Brief was fully honoured for once. Only 75s. Best-looking track in the batch on paper — but paper predicts `good` poorly, so this is a real listen, not a formality.

**294 · Neon Rain Name** · 180s · https://suno.com/song/a410ac33-0bba-489b-a2db-3c5c88ddddb9
**118 BPM (brief asked ~150)** · **D# MAJOR (brief explicitly asked minor)** · width 0.30
⚠️ **Textbook v4.5 key roulette**, the failure mode already documented from best_view v1/v2. Dark cyber-Tokyo hyperpop asked for a moving *minor* progression at 150 and got major at 118. Both the tempo and the key missed. Expect the flattened-dark result.

---

## Sitting 3 — 297, 298, 299  (~10 min)

**297 · Neon Goes Black** · 200s · https://suno.com/song/7c11b918-5b2e-465a-9a63-ecb0a39a34fe
126 BPM · **C MAJOR** · **15dB range (2nd flattest)** · width 0.34 (widest)
⚠️ Brief: dark electro-house chase, "euphoric menace, cold exhilaration". Major key against a menace brief. That said — your corrected rule says major is only fatal when the mood is dark/emotional/heroic, and *euphoric* chase is half-way to the club lane where major is fine. Genuinely uncertain; the 15dB range worries me more than the key.

**298 · Throne** · 160s · https://suno.com/song/a9690a2d-3699-482d-9313-ba5317518b92
**115 BPM · C minor (brief asked 115 — exact hit)** · crest 13dB
Dark electro-pop, K-pop chorus polish, long instrumental intro then hard chorus drop. Key and tempo both correct for the mood. Watch the long intro for `slow-start`.

**299 · Adrenaline** · 221s · https://suno.com/song/15ebfbcc-b6fb-4fd9-b801-1e94799e3355
88 BPM reported (**detector halved it — it's ~176, the brief's 175**) · **C minor** · 22dB · air −6 · width 0.29
Liquid DnB, euphoric, soaring falsetto, big drop. Brief honoured on tempo and key. Healthiest frequency balance in the batch. **221s is the longest track here** — `too-long` is the risk, not the production.

---

## Where 300 lands you

285–299 rated = **300/359 (84%)**. 59 left after this, of which **23 more have already-rated twin titles**
(25 across the whole remaining 73, minus the 2 in this batch) — so the tail is lighter than 59 real listens.
Worth deciding at Sunday admin whether the twin-cleanup pass gets batched separately from real listening.
