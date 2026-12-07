# Roteiro dos anúncios verticais: planos (shots_X.json) e peças (eventos_X.json). Uso: roteiro_ad.py a|b|c|d|d_form
import json, sys
S = '/tmp/claude-0/s/379773253158/scratchpad'
X = sys.argv[1]
C = json.load(open(f'{S}/leg_{X}.json')); E = json.load(open(f'{S}/edl_{X}.json'))
DUR = E['duration']; SE = E['speech_end']          # fim do vídeo cortado · fim da última palavra
c = lambda i: C[i]['s']
cuts = [g['t0'] for g in E['segments']]
# o bruto já veio editado (arquivos "copy_"): os cortes que existem dentro dele também viram emenda
for g in E['segments']:
    for j in json.load(open(f'{S}/jumps.json')).get(g['clip'], []):
        t = g['t0'] + j - g['in']
        if g['in'] + 0.05 < j < g['out'] - 0.05 and t < E['speech_end'] + 0.4: cuts.append(round(t, 3))   # depois disso a onda já cobre
cuts = sorted(set(cuts))
# fechamento só depois que ela termina de falar: a onda começa 0,15 s após a última palavra
WIPE_MID = SE + 0.6; END = WIPE_MID + 2.4
END_TAG = 'Terapia capilar · Araguari'

# ---------- peças (primeiro, porque o enquadramento fica parado enquanto elas estão na tela) ----------
HOOK = {'a': ('Pra quem já me segue', 'Esse recado<br>é pra <em>você.</em>', c(2) + 0.3),
        'b': ('Caneta emagrecedora', 'Emagreceu e o<br>cabelo começou<br>a <em>cair?</em>', c(2) + 0.6),
        'c': ('Queda de cabelo', 'Teve covid,<br>dengue ou<br><em>chikungunya?</em>', c(1) + 1.2),
        'd': ('Terapia capilar · Araguari', 'Você ainda<br>não me <em>conhece?</em>', c(2) + 0.9)}
HOOK['d_form'] = HOOK['d']
eb, title, hook_end = HOOK[X]
CTA = {'a': (c(12), 'Me chame no <em>WhatsApp</em>'), 'b': (c(11), 'Agende sua <em>avaliação</em>'),
       'c': (c(12), 'Agende em <em>Araguari</em>'), 'd': (c(12), 'Venha conhecer o <em>espaço</em>'),
       'd_form': (c(12), 'Preencha o <em>formulário</em>')}
pecas = []
if X == 'a':
    pecas.append({'type': 'number', 'start': c(8) - 0.15, 'end': c(9) - 0.1, 'eyebrow': 'Pra quem já me acompanha', 'text': 'Grátis', 'unit': '',
                  'sub': 'Sua avaliação capilar, comigo.', 'pills': []})
    pecas.append({'type': 'list', 'start': c(9) - 0.05, 'end': c(12) - 0.15, 'eyebrow': 'Na avaliação', 'title': 'Juntas',
                  'items': [{'t': c(9) + 0.2, 'title': 'Olhamos tudo', 'desc': 'O que está acontecendo com o seu cabelo.'},
                            {'t': c(11), 'title': 'Plano de ação', 'desc': 'Montado pro seu caso.'}]})
if X == 'b':
    pecas.append({'type': 'list', 'start': c(5) - 0.15, 'end': c(8) - 0.15, 'eyebrow': 'Tem explicação', 'title': 'Por que cai',
                  'items': [{'t': c(5) + 0.1, 'title': 'O peso cai rápido'},
                            {'t': c(6), 'title': 'O corpo prioriza o essencial'},
                            {'t': c(7), 'title': 'O cabelo fica por último', 'desc': 'E a queda aparece.'}]})
if X == 'c':
    pecas.append({'type': 'number', 'start': c(3) - 0.1, 'end': c(7) - 0.15, 'eyebrow': 'Depois da doença', 'text': '2 a 3', 'unit': 'meses',
                  'sub': 'é quando o cabelo começa a cair.',
                  'pills': [{'t': c(4) + 0.5, 'text': 'Trauma no organismo'}, {'t': c(5) + 0.7, 'text': 'Fios em repouso'},
                            {'t': c(6) + 0.6, 'text': 'Caem todos juntos'}]})
if X in ('d', 'd_form'):
    pecas.append({'type': 'name', 'start': c(3) + 0.1, 'end': c(5) - 0.15, 'sub': 'Terapeuta capilar em Araguari'})
    pecas.append({'type': 'list', 'start': c(5) - 0.05, 'end': c(8) - 0.15, 'eyebrow': 'Eu cuido de quem tem', 'title': 'Couro cabeludo',
                  'items': [{'t': c(5) + 0.5, 'title': 'Queda'}, {'t': c(6) + 0.05, 'title': 'Afinamento'},
                            {'t': c(6) + 0.8, 'title': 'Coceira'}, {'t': c(7) + 0.2, 'title': 'Descamação'}]})
    # a câmera mostra a tela com a raiz ampliada (trecho 4 do corte): nada de painel por cima, só uma etiqueta no alto
    _br = [g for g in E['segments'] if g['clip'] == 'd_23A9' and g['in'] >= 17.0 and g['out'] <= 26.5]
    pecas.append({'type': 'chapter', 'start': _br[0]['t0'] + 0.25, 'end': _br[-1]['t0'] + _br[-1]['out'] - _br[-1]['in'] - 0.2, 'n': '', 'label': 'Primeiro passo · sua raiz ampliada'})
t_cta, cta_txt = CTA[X]
pecas.append({'type': 'cta', 'start': t_cta + 0.1, 'end': SE + 0.1, 'text': cta_txt})

# ---------- planos ----------
# Só dois planos, com pouca diferença de zoom (o bruto é 1080: zoom grande amolece e parece outro filtro):
# W aberto 1,00 -> 1,03 · M médio 1,10 -> 1,13. Troca em toda emenda (esconde o pulo) e, fora isso,
# no começo de frase a cada ~2 s. Com peça na tela o enquadramento fica parado (só muda se houver emenda).
parado = [(p['start'] - 0.3, p['end'] + 0.3) for p in pecas if p['type'] in ('list', 'number', 'name')]
dentro = lambda t: any(a <= t <= b for a, b in parado)
marcas = {0.0} | set(cuts[1:])
ultimo = 0.0
for t in sorted([cap['s'] for cap in C] + cuts[1:]):
    if t in cuts: ultimo = t; continue
    prox = min([x for x in cuts if x > t] or [DUR])
    if t - ultimo >= 1.9 and prox - t >= 1.3 and not dentro(t):
        marcas.add(t); ultimo = t
marcas = sorted(marcas)
# trecho em que a câmera mostra a tela com a raiz (no bruto do D, de 17,07 s a 26,40 s)
br = [g for g in E['segments'] if g['clip'] == 'd_23A9' and g['in'] >= 17.0 and g['out'] <= 26.5]
broll = (br[0]['t0'], br[-1]['t0'] + br[-1]['out'] - br[-1]['in']) if br else None
shots = []
for i, a in enumerate(marcas):
    b = marcas[i+1] if i + 1 < len(marcas) else max(DUR, WIPE_MID + 0.1)
    if broll and broll[0] <= a < broll[1]:
        k, z0, z1 = 'W', 1.00, 1.06                     # a tela com a raiz: aproxima devagar
    else:
        k = 'M' if (i % 2 == 0) else 'W'
        z0, z1 = (1.10, 1.13) if k == 'M' else (1.00, 1.03)
    shots.append({'s': round(a, 3), 'e': round(b, 3), 'kind': k, 'z0': z0, 'z1': z1})
json.dump({'shots': shots, 'end': END, 'video_end': DUR}, open(f'{S}/shots_{X}.json', 'w'), indent=1)

# ---------- lista final de peças (ordem = camadas) ----------
ev = list(pecas)
ev.append({'type': 'hook', 'start': 0.0, 'end': hook_end, 'eyebrow': eb, 'title': title})
for cap in C:
    if cap['e'] <= hook_end + 0.05: continue              # o gancho já diz a frase
    ev.append({'type': 'caption', 'start': max(cap['s'], hook_end + 0.05), 'end': min(cap['e'], SE + 0.25), 'html': cap['html']})
ev.append({'type': 'end', 'start': WIPE_MID - 0.05, 'end': END, 'out': 0.01, 'cta': 'Sua raiz merece atenção.', 'sign': '', 'tag': END_TAG})
ev.append({'type': 'wipe', 'start': WIPE_MID - 0.45, 'end': WIPE_MID + 0.45})
json.dump(ev, open(f'{S}/eventos_{X}.json', 'w'), ensure_ascii=False, indent=1)
d = [x['e'] - x['s'] for x in shots]
print(X, f'{len(shots)} planos (média {sum(d)/len(d):.1f}s, menor {min(d):.1f}s) · {len(ev)} peças · fala até {SE:.2f}s · onda a partir de {WIPE_MID-0.45:.2f}s · fim {END:.2f}s')
