import json, re, math
out=json.load(open('all_songs.json'))
pub=[c for c in out if c.get('is_public') and (c.get('metadata') or {}).get('tags')]

def pref_score(tags):
    t=tags.lower(); s=0.0
    def cnt(ws): return sum(t.count(w) for w in ws)
    def any_(ws): return 1 if any(w in t for w in ws) else 0
    # --- preference-weighted (from revealed keepers) ---
    s += 6*any_(['beat switch','beat-switch','shape shift','shape-shifting','sudden genre','genre pivot','scene cut','personality','multi costume'])
    s += 5*any_(['breakbeat','amen','jungle','dnb','drum and bass','2 step','2-step','garage'])
    s += 3*any_(['psychedelic','woozy','ghostly','psych-pop','kaleidoscopic','vertigo'])
    s += 2.5*any_(['chopped','vocal chops','pitched-up','pitched up','pitched-down'])
    s += 2.5*any_(['808','half-time','half time','trap'])
    s += 2*any_(['four-on-the-floor','four on the floor','bass house','afro-house','afro house','disco house','club'])
    # movement / arc (still valued)
    s += 3*min(cnt(['moving','minor-key','minor key','harmonic movement','progression','key lift','modulation']),3)
    s += 2*min(cnt(['sparse','escalat','builds','climax','breakdown','drop','swell','develops']),4)
    # instrumentation specificity
    instr=['koto','shamisen','shakuhachi','taiko','log-drum','log drum','reese','rhodes','amen','sub-bass','sub bass','808']
    s += 1.2*len(set(w for w in instr if w in t))
    # vocal contrast (verse deadpan -> stacked hook)
    s += 2*(('deadpan' in t or 'sultry' in t or 'breathy' in t) and ('stacked' in t or 'doubled' in t or 'chant' in t))
    # BPM discipline
    m=re.search(r'(\d{2,3})\s*bpm',t)
    if m:
        b=int(m.group(1))
        if b<100: s-=5
        elif 124<=b<=145: s+=2
        elif b>=110: s+=1
    # --- penalties from dislikes ---
    if any_(['electric guitar','bass guitar','guitar arpeggio','guitar-led','dirty electric guitar']): s-=3
    if any_(['baile','tamborz','french house','funk vamp']): s-=3
    if any_(['britpop','trip hop','trip-hop','alternative rock','alt-rock']): s-=3
    if any_(['tropical-noir','tropical noir','disco-pop','disco pop']) and 'house' not in t: s-=2
    if any_(['anime-opening','anime opening','j-rock','j rock']): s-=2
    if any_(['cinematic chase','chase-scene','chase scene']): s-=2
    if any_(['calliope','carnival','whimsical','marching band']): s-=5
    return s

rows=[]
for c in pub:
    s=pref_score(c['metadata']['tags'])
    rows.append((s,c))
rows.sort(key=lambda r:r[0],reverse=True)
keepers={'pastel','psylocke','kitchen light','ghostlight','46 floor','na na na','multi custome'}
print(f"{'#':>2} {'pref':>5}  {'pl':>3}  title   [KEEPER?]")
for i,(s,c) in enumerate(rows[:20],1):
    k=' ★KEEPER' if c['title'].lower() in keepers else ''
    print(f"{i:2} {s:5.1f}  {c.get('play_count') or 0:3}  {c['title']}{k}")
# where do keepers rank now?
ranks={c['title'].lower():i for i,(s,c) in enumerate(rows,1)}
print('\nkeeper ranks:', {t:ranks.get(t) for t in keepers})
