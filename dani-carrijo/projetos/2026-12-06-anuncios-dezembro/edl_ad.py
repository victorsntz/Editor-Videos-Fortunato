# Corte de um anúncio (um take só): tira pausas, corta rente à fala. Uso: edl_ad.py clip saida.json [remover a-b ...]
import json, wave, sys
import numpy as np
S = '/tmp/claude-0/s/379773253158/scratchpad'
k, out = sys.argv[1], sys.argv[2]
REMOVE = [tuple(map(float, r.split('-'))) for r in sys.argv[3:]]
d = json.load(open(f'{S}/transcript.json'))
GAP = 0.35; PRE = 0.08; POST = 0.20
w = wave.open(f'{S}/audio/{k}.wav'); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
h = 160; n = len(a) // h; E = np.convolve(np.sqrt((a[:n*h].reshape(n, h)**2).mean(1)), np.ones(5)/5, 'same')
fl, pk = np.percentile(E, 10), np.percentile(E, 95); THR = fl + 0.08 * (pk - fl)
def snap(x, lo, hi):
    lo = max(lo, x - 0.15, 0); hi = min(hi, x + 0.15, len(E)/100 - 0.01)
    if hi <= lo: return x
    i0, i1 = int(lo*100), int(hi*100) + 1
    return (i0 + int(np.argmin(E[i0:i1]))) / 100
THR0 = fl + 0.20 * (pk - fl)          # começo do take: mais exigente, porque o arquivo às vezes abre com um estalo baixinho
def onset(a, b, thr=None):
    thr = THR if thr is None else thr
    i0, i1 = int(a*100), min(int(b*100), len(E) - 3)
    return next((i/100 for i in range(i0, i1) if (E[i:i+3] > thr).all()), None)
def offset(a, b):
    """último instante com voz antes de b (o Whisper às vezes estica a última palavra)"""
    i0, i1 = int(a*100), min(int(b*100), len(E) - 3)
    return next((i/100 for i in range(i1, i0, -1) if (E[i-3:i] > THR).all()), None)
ws = [dict(x, w=x['w'].strip()) for s in d[k] for x in s['words']]
mid = lambda x: (x['s'] + x['e']) / 2
# palavra repetida que o Whisper inventa no mesmo instante ("verdade. Verdade.")
ws = [x for i, x in enumerate(ws) if not (i and x['w'].strip('.,').lower() == ws[i-1]['w'].strip('.,').lower() and x['s'] - ws[i-1]['s'] < 0.35)]
keep = [x for x in ws if not any(r0 <= mid(x) < r1 for r0, r1 in REMOVE)]
runs = [[keep[0]]]
for x in keep[1:]:
    p = runs[-1][-1]
    if x['s'] - p['e'] > GAP or any(mid(p) < r0 <= mid(x) for r0, r1 in REMOVE): runs.append([x])
    else: runs[-1].append(x)
segs = []; words = []; T = 0.0
for r in runs:
    I, J = ws.index(r[0]), ws.index(r[-1])
    prev_e = ws[I-1]['e'] if I else 0; next_s = ws[J+1]['s'] if J+1 < len(ws) else len(E)/100
    s0 = snap(max(0, r[0]['s'] - PRE), prev_e, r[0]['s'])
    on = onset(s0, s0 + 2.0, THR0 if I == 0 else None)
    if on is not None and on - 0.06 - s0 > 0.10: s0 = round(on - 0.06, 2)
    s1 = snap(r[-1]['e'] + POST, r[-1]['e'] - 0.04, next_s)
    # o fim da palavra vem da voz, não do Whisper (que às vezes corta o finalzinho): nunca sair antes da voz acabar
    off = offset(r[-1]['s'], min(next_s, s1 + 0.6))
    if off: s1 = round(max(s1, min(off + 0.14, next_s - 0.03)), 2)
    if r is runs[-1]:                                      # fim do anúncio: segura ela na tela depois da última palavra
        speech_end = T + (off or s1) - s0
        s1 = round(min(len(E) / 100 - 0.05, next_s - 0.15, (off or s1) + 0.75), 2)
    segs.append({'clip': k, 'in': round(s0, 3), 'out': round(s1, 3), 't0': round(T, 3)})
    for x in r: words.append({'w': x['w'], 's': round(T + max(0, x['s'] - s0), 3), 'e': round(T + max(x['e'] - s0, max(0, x['s'] - s0) + 0.12), 3), 'clip': k})
    T += s1 - s0
json.dump({'segments': segs, 'words': words, 'duration': T, 'speech_end': round(speech_end, 3)}, open(out, 'w'), ensure_ascii=False, indent=1)
print(k, len(segs), 'trechos ·', round(T, 2), 's · fala até', round(speech_end, 2), '·', ' | '.join(f"{g['in']:.2f}-{g['out']:.2f}" for g in segs))
