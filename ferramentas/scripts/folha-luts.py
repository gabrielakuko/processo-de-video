#!/usr/bin/env python3
"""Testa todos os LUTs de uma pasta num quadro parado e monta folhas de 15 estilos.

Uso: folha-luts.py quadro.png pasta-de-luts saida/ --pele x,y,l,a [--pele ...] [--forca 0.5]
Sai: saida/folhas/*.jpg (15 estilos mais a referencia) e saida/luts.csv (numeros de cada um).
"""
import argparse, csv, hashlib, io, os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

p = argparse.ArgumentParser()
p.add_argument('quadro'); p.add_argument('pasta'); p.add_argument('saida')
p.add_argument('--pele', action='append', required=True)
p.add_argument('--forca', type=float, default=0.5)
a = p.parse_args()
MEIO = (540, 960)
base_img = Image.open(a.quadro).convert('RGB')
k = MEIO[0] / base_img.width
caixas = [[int(int(n) * k) for n in s.split(',')] for s in a.pele]
tmp = tempfile.mkdtemp()
quadro = os.path.join(tmp, 'q.png')
base_img.resize(MEIO, Image.LANCZOS).save(quadro)
base = np.asarray(Image.open(quadro), np.float32)


def medir(m):
    m = m / 255
    y = m @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    cb, cr = (m[..., 2] - y) / 1.8556, (m[..., 0] - y) / 1.5748
    pele = lambda v: float(np.median(np.concatenate([v[j:j+h, i:i+w].ravel() for i, j, w, h in caixas])))
    return {'pele_luz': round(pele(y) * 100, 1),
            'pele_matiz': round(float(np.degrees(np.arctan2(pele(cr), pele(cb)))), 1),
            'pele_croma': round(float(np.hypot(pele(cb), pele(cr)) * 200), 1),
            'preto_pct': round(float((y < 0.03).mean() * 100), 1),
            'teto_pct': round(float(max((m[..., c] >= 254 / 255).mean() for c in range(3)) * 100), 1)}


def aplicar(item):
    n, arq = item
    ext = arq.rsplit('.', 1)[1].lower()
    link = os.path.join(tmp, f'{n}.{ext}')
    os.symlink(os.path.abspath(arq), link)
    with open(arq, 'rb') as f:
        um_d = b'LUT_1D_SIZE' in f.read(4000)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', quadro, '-vf',
                        f"format=rgb48le,{'lut1d' if um_d else 'lut3d'}=file={link},format=rgb24",
                        '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, timeout=120)
    if r.returncode or len(r.stdout) != MEIO[0] * MEIO[1] * 3:
        return n, None, (r.stderr.decode(errors='ignore').strip().splitlines() or ['sem saida'])[-1]
    lut = np.frombuffer(r.stdout, np.uint8).reshape(MEIO[1], MEIO[0], 3).astype(np.float32)
    m = np.round(base * (1 - a.forca) + lut * a.forca)
    out = os.path.join(tmp, f'{n}.png')
    Image.fromarray(m.astype(np.uint8)).resize((360, 640), Image.LANCZOS).save(out, compress_level=1)
    info = medir(m)
    info['mudou'] = round(float(np.abs(m - base).mean()), 1)
    info['igual'] = hashlib.md5(m.astype(np.uint8).tobytes()).hexdigest()
    info['png'] = out
    return n, info, None


arquivos = []
for raiz, _, nomes in os.walk(a.pasta):
    arquivos += [os.path.join(raiz, f) for f in nomes
                 if not f.startswith('._') and f.lower().endswith(('.cube', '.3dl'))]
# caminho mais curto primeiro, para a copia repetida em subpasta funda sair como duplicata
arquivos.sort(key=lambda f: (f.count(os.sep), f.lower()))
vistos, unicos, copias = set(), [], 0
for f in arquivos:
    h = hashlib.md5(open(f, 'rb').read()).hexdigest()
    if h in vistos:
        copias += 1
        continue
    vistos.add(h); unicos.append(f)

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(aplicar, enumerate(unicos)))

grupo = lambda f: os.path.relpath(f, a.pasta).split(os.sep)[0]
tecnico = lambda f: bool(re.search(r'camera profiles|/log/|dslr|\(film\)|fixit|log ?to|to ?log|to ?rec|raw to', os.path.relpath(f, a.pasta), re.I))
bons, falhas, iguais, nulos, saidas = [], [], 0, 0, set()
for n, info, erro in res:
    f = unicos[n]
    if erro:
        falhas.append((os.path.relpath(f, a.pasta), erro))
    elif info['igual'] in saidas:
        iguais += 1
    elif info['mudou'] < 0.5:
        nulos += 1
    else:
        saidas.add(info['igual'])
        bons.append(dict(info, arquivo=os.path.relpath(f, a.pasta), grupo=grupo(f), tecnico=tecnico(f)))
bons.sort(key=lambda r: (r['tecnico'], r['grupo'].lower(), r['arquivo'].lower()))
for i, r in enumerate(bons, 1):
    r['n'] = i

try:
    fonte = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 18)
except OSError:
    fonte = ImageFont.load_default()
ref = base_img.resize((360, 640), Image.LANCZOS)


def folha(itens, destino):
    s = Image.new('RGB', (1440 + 18, 4 * 690), 'white')
    d = ImageDraw.Draw(s)
    for i, r in enumerate([None] + itens):
        x, y = (i % 4) * 366, (i // 4) * 690
        if r is None:
            d.text((x + 6, y + 4), 'SEM LUT', font=fonte, fill='black')
            s.paste(ref, (x, y + 48))
            continue
        nome = os.path.splitext(os.path.basename(r['arquivo']))[0]
        d.text((x + 6, y + 4), f"{r['n']}. {nome}"[:36], font=fonte, fill='black')
        d.text((x + 6, y + 25), r['grupo'][:36], font=fonte, fill=(110, 110, 110))
        s.paste(Image.open(r['png']), (x, y + 48))
    s.save(destino, quality=88)


os.makedirs(f'{a.saida}/folhas', exist_ok=True)
for classe, rotulo in ((False, 'estilo'), (True, 'tecnico-log')):
    lista = [r for r in bons if r['tecnico'] == classe]
    for j in range(0, len(lista), 15):
        bloco = lista[j:j + 15]
        folha(bloco, f"{a.saida}/folhas/{rotulo}-{j // 15 + 1:02d}_{bloco[0]['n']}-a-{bloco[-1]['n']}.jpg")

campos = ['n', 'grupo', 'arquivo', 'tecnico', 'pele_luz', 'pele_matiz', 'pele_croma', 'preto_pct', 'teto_pct', 'mudou']
with open(f'{a.saida}/luts.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, campos, extrasaction='ignore'); w.writeheader(); w.writerows(bons)
with open(f'{a.saida}/falhas.txt', 'w') as f:
    f.writelines(f'{x}: {e}\n' for x, e in falhas)

o = medir(base)
print('referencia', o)
print(f'arquivos {len(arquivos)} | copias iguais {copias} | saida repetida {iguais} | sem efeito {nulos} | falharam {len(falhas)}')
print(f"testados e unicos {len(bons)} | de estilo {sum(not r['tecnico'] for r in bons)} | tecnicos {sum(r['tecnico'] for r in bons)}")
