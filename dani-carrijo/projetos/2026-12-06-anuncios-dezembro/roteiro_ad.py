# Roteiro dos anúncios verticais: planos (shots_X.json) e peças (eventos_X.json). Uso: roteiro_ad.py a|b|c|d|d_form
import json, sys
S = '/tmp/claude-0/s/379773253158/scratchpad'
X = sys.argv[1]
C = json.load(open(f'{S}/leg_{X}.json')); E = json.load(open(f'{S}/edl_{X}.json'))
DUR = E['duration']; END = DUR + 2.4
c = lambda i: C[i]['s']
cuts = [g['t0'] for g in E['segments']]
END_TAG = 'Terapia capilar · Araguari'

# planos: W aberto (1,00) · M médio (1,12) · C fechado (1,22). Fonte é 1080x1920, então o zoom fica contido.
# troca a cada frase (2 a 4 s) e em toda emenda; z1 > z0 = aproximação lenta nos trechos fortes
P = {
 'a': lambda: [(0, 'M', 1.10, 1.18), (c(2), 'W', 1.00, 1.03), (c(4), 'C', 1.20, 1.24), (c(6), 'M', 1.12, 1.20), (c(7), 'W', 1.00, 1.03),
       (c(8), 'C', 1.18, 1.26), (c(9), 'M', 1.12, 1.14), (c(11), 'W', 1.00, 1.04), (c(12), 'M', 1.12, 1.14), (c(14), 'C', 1.18, 1.24)],
 'b': lambda: [(0, 'M', 1.10, 1.18), (c(2), 'W', 1.00, 1.03), (c(3), 'C', 1.20, 1.26), (c(4), 'M', 1.12, 1.14), (c(5), 'W', 1.00, 1.03),
       (c(7), 'C', 1.18, 1.26), (c(8), 'W', 1.00, 1.03), (c(9), 'M', 1.12, 1.20), (c(10), 'C', 1.20, 1.24), (c(11), 'M', 1.12, 1.14)],
 'c': lambda: [(0, 'M', 1.10, 1.18), (c(1), 'W', 1.00, 1.03), (c(2), 'M', 1.12, 1.14), (c(3), 'C', 1.18, 1.26), (c(4), 'W', 1.00, 1.03),
       (c(5), 'M', 1.12, 1.14), (c(6), 'C', 1.20, 1.24), (c(7), 'W', 1.00, 1.03), (c(8), 'M', 1.12, 1.14), (c(9), 'C', 1.18, 1.28),
       (c(11), 'M', 1.12, 1.14), (c(12), 'W', 1.00, 1.03)],
 'd': lambda: [(0, 'M', 1.10, 1.18), (c(2), 'C', 1.20, 1.24), (c(3), 'W', 1.00, 1.03), (c(5), 'M', 1.12, 1.14), (c(7), 'C', 1.20, 1.24),
       (c(8), 'W', 1.00, 1.03), (c(9), 'M', 1.12, 1.20), (c(11), 'C', 1.20, 1.26), (c(12), 'W', 1.00, 1.03), (c(14), 'M', 1.12, 1.18)],
}
P['d_form'] = P['d']
S_ = list(P[X]())
for cut in cuts[1:]:                                   # toda emenda cai numa troca de plano
    near = [i for i, x in enumerate(S_) if abs(x[0] - cut) < 0.45]
    if near: S_[near[0]] = (cut,) + S_[near[0]][1:]
    else:
        i = max(j for j, x in enumerate(S_) if x[0] < cut); k = S_[i][1]
        S_.insert(i + 1, (cut, 'W' if k != 'W' else 'M', 1.0 if k != 'W' else 1.12, 1.03 if k != 'W' else 1.14))
S_.sort()
if X in ('d', 'd_form'):                               # trecho da tela: plano aberto aproximando devagar a imagem da raiz
    S_ = [x for x in S_ if not (cuts[3] <= x[0] < cuts[4])] + [(cuts[3], 'W', 1.00, 1.10)]
    S_.sort()
shots = [{'s': round(a, 3), 'e': round(S_[i+1][0] if i+1 < len(S_) else DUR, 3), 'kind': k, 'z0': z0, 'z1': z1} for i, (a, k, z0, z1) in enumerate(S_)]
json.dump({'shots': shots, 'end': END}, open(f'{S}/shots_{X}.json', 'w'), indent=1)

# ---------- peças ----------
def cap_zoom(ev):
    """com painel na tela, o plano não fecha além de 1,12 (senão o painel encosta no queixo)"""
    for e in ev:
        if e['type'] not in ('list', 'number', 'name'): continue
        for sh in shots:
            if sh['s'] < e['end'] and sh['e'] > e['start'] and sh['z1'] > 1.12:
                sh['kind'] = 'M' if sh['kind'] == 'C' else sh['kind']; sh['z0'] = min(sh['z0'], 1.06); sh['z1'] = 1.12
HOOK = {'a': ('Pra quem já me segue', 'Esse recado<br>é pra <em>você.</em>', c(2) + 0.3),
        'b': ('Caneta emagrecedora', 'Emagreceu e<br>o cabelo começou<br>a <em>cair?</em>', c(2) + 0.6),
        'c': ('Queda de cabelo', 'Teve covid,<br>dengue ou<br><em>chikungunya?</em>', c(1) + 1.2),
        'd': ('Terapia capilar · Araguari', 'Você ainda<br>não me <em>conhece?</em>', c(2) + 0.9)}
HOOK['d_form'] = HOOK['d']
eb, title, hook_end = HOOK[X]
ev = [{'type': 'bug', 'start': hook_end + 0.3, 'end': DUR - 0.4}]
CTA = {'a': (c(12), 'Me chame no <em>WhatsApp</em>'), 'b': (c(11), 'Agende sua <em>avaliação</em>'),
       'c': (c(12), 'Agende em <em>Araguari</em>'), 'd': (c(12), 'Venha conhecer o <em>espaço</em>'),
       'd_form': (c(12), 'Preencha o <em>formulário</em>')}
if X == 'a':
    ev.append({'type': 'number', 'start': c(8) - 0.15, 'end': c(9) - 0.1, 'eyebrow': 'Pra quem já me acompanha', 'text': 'Grátis', 'unit': '',
               'sub': 'Sua avaliação capilar, comigo.', 'pills': []})
    ev.append({'type': 'list', 'start': c(9) - 0.05, 'end': c(12) - 0.15, 'eyebrow': 'Na avaliação', 'title': 'Juntas',
               'items': [{'t': c(9) + 0.2, 'title': 'Olhamos tudo', 'desc': 'O que está acontecendo com o seu cabelo.'},
                         {'t': c(11), 'title': 'Plano de ação', 'desc': 'Montado pro seu caso.'}]})
if X == 'b':
    ev.append({'type': 'list', 'start': c(5) - 0.15, 'end': c(8) - 0.15, 'eyebrow': 'Tem explicação', 'title': 'Por que cai',
               'items': [{'t': c(5) + 0.1, 'title': 'O peso cai rápido'},
                         {'t': c(6), 'title': 'O corpo prioriza o essencial'},
                         {'t': c(7), 'title': 'O cabelo fica por último', 'desc': 'E a queda aparece.'}]})
if X == 'c':
    ev.append({'type': 'number', 'start': c(3) - 0.1, 'end': c(7) - 0.15, 'eyebrow': 'Depois da doença', 'text': '2 a 3', 'unit': 'meses',
               'sub': 'é quando o cabelo começa a cair.',
               'pills': [{'t': c(4) + 0.5, 'text': 'Trauma no organismo'}, {'t': c(5) + 0.7, 'text': 'Fios em repouso'},
                         {'t': c(6) + 0.6, 'text': 'Caem todos juntos'}]})
if X in ('d', 'd_form'):
    ev.append({'type': 'name', 'start': c(3) + 0.1, 'end': c(5) - 0.15, 'sub': 'Terapeuta capilar em Araguari'})
    ev.append({'type': 'list', 'start': c(5) - 0.05, 'end': c(8) - 0.15, 'eyebrow': 'Eu cuido de quem tem', 'title': 'Couro cabeludo',
               'items': [{'t': c(5) + 0.5, 'title': 'Queda'}, {'t': c(6) + 0.05, 'title': 'Afinamento'},
                         {'t': c(6) + 0.8, 'title': 'Coceira'}, {'t': c(7) + 0.2, 'title': 'Descamação'}]})
    # a câmera mostra a tela com a raiz ampliada (trecho 4 do corte): nada de painel por cima, só uma etiqueta no alto
    ev.append({'type': 'chapter', 'start': cuts[3] + 0.25, 'end': cuts[4] - 0.2, 'n': '', 'label': 'Primeiro passo · sua raiz ampliada'})
t_cta, cta_txt = CTA[X]
ev.append({'type': 'cta', 'start': t_cta + 0.1, 'end': DUR - 0.05, 'text': cta_txt})
cap_zoom(ev)
json.dump({'shots': shots, 'end': END}, open(f'{S}/shots_{X}.json', 'w'), indent=1)
ev.append({'type': 'hook', 'start': 0.0, 'end': hook_end, 'eyebrow': eb, 'title': title})
for i, cap in enumerate(C):
    if cap['e'] <= hook_end + 0.05: continue              # o gancho já diz a frase
    ev.append({'type': 'caption', 'start': max(cap['s'], hook_end + 0.05), 'end': min(cap['e'], DUR), 'html': cap['html']})
ev.append({'type': 'end', 'start': DUR - 0.05, 'end': END, 'out': 0.01, 'cta': 'Sua raiz merece atenção.', 'sign': '', 'tag': END_TAG})
ev.append({'type': 'wipe', 'start': DUR - 0.45, 'end': DUR + 0.45})
json.dump(ev, open(f'{S}/eventos_{X}.json', 'w'), ensure_ascii=False, indent=1)
d = [x['e'] - x['s'] for x in shots]
print(X, f'{len(shots)} planos (média {sum(d)/len(d):.1f}s, menor {min(d):.1f}s) · {len(ev)} peças · fim {END:.2f}s')
