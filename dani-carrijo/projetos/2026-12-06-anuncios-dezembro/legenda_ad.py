# Uso: legenda_ad.py edl.json legenda.txt saida.json  ("fala original ==> texto na tela", *palavra* = destaque)
import json, re, sys, unicodedata
E = json.load(open(sys.argv[1])); W = E['words']; i = 0; caps = []
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode())
for line in open(sys.argv[2], encoding='utf-8').read().strip().splitlines():
    src, _, txt = line.partition(' ==> '); txt = txt or src; first = i
    for t in src.split():
        assert norm(t) == norm(W[i]['w']), (line, t, W[i]['w']); i += 1
    caps.append({'s': W[first]['s'], 'e': W[i-1]['e'], 'text': txt, 'html': re.sub(r'\*(.+?)\*', r'<em>\1</em>', txt)})
assert i == len(W), (i, len(W), W[i]['w'])
for a, b in zip(caps, caps[1:]): a['e'] = b['s'] if b['s'] - a['e'] < 0.6 else a['e'] + 0.25
caps[-1]['e'] = E.get('speech_end', E['duration']) + 0.25
json.dump(caps, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print(sys.argv[3], len(caps), 'legendas ok')
