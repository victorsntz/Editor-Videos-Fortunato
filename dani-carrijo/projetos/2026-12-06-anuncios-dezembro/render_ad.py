# Compositor dos anúncios verticais (1080x1920): HDR->SDR, corte, enquadramento, grafismo, áudio.
# Uso: render_ad.py X saida.mp4        (vídeo inteiro)
#      render_ad.py X pasta --stills t1,t2,...   (só quadros soltos, pra revisão)
import json, os, subprocess, sys, time
import numpy as np, cv2
S = '/tmp/claude-0/s/379773253158/scratchpad'
B = '/home/user/Editor-Videos-Fortunato/dani-carrijo/brutos/2026-12-06-video-anuncio'
X, OUT = sys.argv[1], sys.argv[2]
STILLS = [float(t) for t in sys.argv[4].split(',')] if len(sys.argv) > 3 and sys.argv[3] == '--stills' else None
OV = f'{S}/ov_{X}'
FPS = 30; W, H = 1080, 1920
E = json.load(open(f'{S}/edl_{X}.json')); SH = json.load(open(f'{S}/shots_{X}.json'))
shots, END = SH['shots'], SH['end']; DUR = E['duration']
faces = json.load(open(f'{S}/faces.json'))
# HLG do iPhone -> SDR BT.709 (tone-mapping hable), dither contra degrau, cor suavizada no branco liso
# (o bruto já tem blocos de compressão no armário branco), saturação um pouco contida
GRADE = ('zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,'
         'zscale=t=bt709:m=bt709:r=tv:dither=error_diffusion,format=yuv420p,'
         'hqdn3d=luma_spatial=0:chroma_spatial=5:luma_tmp=0:chroma_tmp=3,eq=saturation=0.93:contrast=1.02')

def src_of(t):
    for g in E['segments']:
        if g['t0'] <= t < g['t0'] + g['out'] - g['in'] + 1e-6: return g['clip'], g['in'] + t - g['t0']
    g = E['segments'][-1]; return g['clip'], g['out']

def face_for(shot):
    clip, a = src_of(shot['s']); _, b = src_of(max(shot['s'], shot['e'] - 0.05))
    pts = [p for p in faces[clip] if a - 0.6 <= p[0] <= b + 0.6 and 0.35 < p[1] < 0.75] or faces[clip]
    return float(np.median([p[1] for p in pts])), float(np.median([p[2] for p in pts]))
for s in shots: s['fx'], s['fy'] = face_for(s)

def crop_for(t):
    # a troca de plano usa a mesma conta de quadro do corte (round(t*FPS)), pra cair exatamente no quadro da emenda
    n = round(t * FPS)
    sh = next((s for s in shots if round(s['s'] * FPS) <= n < round(s['e'] * FPS)), shots[-1])
    u = min(1, max(0, (t - sh['s']) / max(0.01, sh['e'] - sh['s']))); u = u * u * (3 - 2 * u)
    z = sh['z0'] + (sh['z1'] - sh['z0']) * u; cw = 1 / z
    cx = 0.5 if sh['kind'] == 'W' else sh['fx']
    x = min(max(cx - cw / 2, 0), 1 - cw); y = min(max(sh['fy'] - 0.33 * cw, 0), 1 - cw)   # rosto a 1/3 do quadro
    return x * W, y * H, cw * W

def frame_out(img, t):
    x, y, cw = crop_for(t); s = W / cw
    M = np.float32([[s, 0, -x * s], [0, s, -y * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC if s > 1.001 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def comp(base, n):
    p = f'{OV}/f{n:06d}.png'
    if not os.path.exists(p): return base
    ov = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if ov.ndim == 3 and ov.shape[2] == 3: return ov
    a = ov[:, :, 3:4].astype(np.float32) / 255
    return (base.astype(np.float32) * (1 - a) + ov[:, :, :3].astype(np.float32) * a).astype(np.uint8)

def decode(clip, t0, nframes):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', f'{B}/{clip}.mov', '-frames:v', str(nframes),
        '-vf', f'fps={FPS},{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)

if STILLS:                                             # quadros soltos pra revisão
    os.makedirs(OUT, exist_ok=True)
    for t in STILLS:
        n = round(t * FPS)
        if t < DUR + 1.5:
            clip, st = src_of(min(t, DUR - 0.04)); p = decode(clip, st, 1); img = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3); p.wait()
            base = frame_out(img, t)
        else: base = np.zeros((H, W, 3), np.uint8)
        cv2.imwrite(f'{OUT}/{X}_{t:05.1f}.png', comp(base, n))
    sys.exit()

# ---------- áudio ----------
wav = f'{S}/audio_{X}.wav'
args = ['ffmpeg', '-v', 'error', '-y']; f = []
for i, g in enumerate(E['segments']):
    d = round(g['out'] - g['in'], 3)
    limpo = f"{S}/limpo/{g['clip']}.wav"     # áudio com chiado tratado (C e D), quando existir
    args += ['-ss', str(g['in']), '-t', str(d), '-i', limpo if os.path.exists(limpo) else f"{B}/{g['clip']}.mov"]
    f.append(f"[{i}:a]aresample=48000,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.3f}:d=0.015[a{i}]")
n = len(E['segments'])
f.append(''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1,highpass=f=70,loudnorm=I=-14:TP=-1.2:LRA=9,apad=whole_dur={END:.3f}[a]')
subprocess.run(args + ['-filter_complex', ';'.join(f), '-map', '[a]', '-ar', '48000', wav], check=True)

# ---------- vídeo ----------
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
    '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k',
    '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
NTOT = round(END * FPS); nfr = 0
for gi, g in enumerate(E['segments']):
    # o fim de um trecho é o começo do seguinte, com a mesma conta de quadro da troca de plano (sem diferença de arredondamento)
    N0 = round(g['t0'] * FPS); N1 = round(E['segments'][gi+1]['t0'] * FPS) if gi + 1 < len(E['segments']) else round(DUR * FPS)
    dec = decode(g['clip'], g['in'] + (N0 / FPS - g['t0']), N1 - N0); last = None
    for k in range(N0, N1):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        enc.stdin.write(comp(frame_out(last, k / FPS), k).tobytes()); nfr += 1
    dec.wait()
    print(f"{X} trecho {gi+1}/{len(E['segments'])} · {nfr}/{NTOT} · {time.strftime('%H:%M:%S')}", flush=True)
for k in range(nfr, NTOT):                            # depois do último quadro: segura a imagem até a onda cobrir
    enc.stdin.write(comp(frame_out(last, k / FPS), k).tobytes())
enc.stdin.close(); enc.wait()
print('pronto', OUT)
