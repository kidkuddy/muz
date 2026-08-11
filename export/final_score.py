import json, re
out=json.load(open('all_songs.json'))
pub=[c for c in out if c.get('is_public') and (c.get('metadata') or {}).get('tags')]
def sc(tags):
    t=tags.lower(); s=0.0
    def any_(ws): return 1 if any(w in t for w in ws) else 0
    switch=any_(['beat switch','beat-switch','shape shift','shape-shifting','sudden genre','genre pivot','scene cut','personality','multi costume'])
    s += 6*switch
    s += 5*any_(['psychedelic','woozy','ghostly','psych-pop','kaleidoscopic','vertigo','spacious','atmospheric'])
    s += 5*any_(['chopped','vocal chops','pitched-up','pitched up','stacked','chant','gang vocal','doubled'])
    s += 2.5*any_(['808','half-time','half time','trap'])
    s += 2*any_(['four-on-the-floor','bass house','afro-house','afro house','disco house','club'])
    s += 2*any_(['sugary','curdle','bittersweet','beautiful and disturbing','sweet','euphoric-menac','euphoric menac','gorgeous menace'])  # bright-but-dark
    s += 2*any_(['breakbeat','amen','jungle','dnb'])  # secondary
    s += 3*any_(['moving','minor-key','minor key','progression','key lift','harmonic movement'])
    s += 2*min(sum(t.count(w) for w in ['sparse','escalat','builds','climax','breakdown','drop','swell']),4)
    # scratch/boom-bap only rewarded WITH a switch
    if switch and any_(['scratch','turntablist','boom-bap','boom bap']): s+=2
    m=re.search(r'(\d{2,3})\s*bpm',t)
    if m:
        b=int(m.group(1))
        s += (-5 if b<100 else 2 if 124<=b<=145 else 1)
    # penalties (guitar softened: only rock-lead)
    if any_(['dirty electric guitar','electric guitar stabs','guitar-led','rock guitar']): s-=3
    if any_(['baile','tamborz','french house','funk vamp']): s-=3
    if any_(['britpop','trip hop','trip-hop','alternative rock','alt-rock']): s-=3
    if any_(['tropical-noir','disco-pop','disco pop']) and 'house' not in t: s-=2
    if any_(['anime-opening','anime opening','j-rock']): s-=2
    if 'cinematic chase' in t or 'chase-scene' in t: s-=2
    return s
rows=sorted(((sc(c['metadata']['tags']),c) for c in pub), key=lambda r:r[0], reverse=True)
keepers={'pastel','psylocke','kitchen light','ghostlight','46 floor','na na na','multi custome'}
ranks={c['title'].lower():i for i,(s,c) in enumerate(rows,1)}
print('KEEPER RANKS (of 211):', sorted((ranks[t],t) for t in keepers))
print('\nNEW TOP 12:')
for i,(s,c) in enumerate(rows[:12],1):
    k=' ★' if c['title'].lower() in keepers else ''
    print(f"{i:2} {s:4.1f} {c.get('play_count') or 0:3}pl  {c['title']}{k}")
