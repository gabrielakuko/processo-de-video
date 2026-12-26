# Aplica uma correcao em tudo, menos numa cor de cena medida no proprio take.
# Uso: python proteger-cor.py quadro.png "cadeia -vf do ffmpeg" saida/ --pele x,y,l,a [--pele ...] --manter x,y,l,a [--manter ...]
# Precisa de numpy e Pillow. Sai: protegida.hald.png (para haldclut), comparar.jpg e os numeros.
import argparse, os, subprocess, sys, numpy as np
from PIL import Image
p = argparse.ArgumentParser()
p.add_argument('quadro'); p.add_argument('cadeia'); p.add_argument('saida')
p.add_argument('--pele', action='append', required=True)
p.add_argument('--manter', action='append', required=True)
a = p.parse_args(); out = a.saida; os.makedirs(out, exist_ok=True)

def run(x): subprocess.run(['ffmpeg', '-v', 'error', '-y'] + x, check=True)
def rgb(path): return np.asarray(Image.open(path).convert('RGB'), np.float32)
def hs(path):
    v = np.asarray(Image.open(path).convert('RGB').convert('HSV'), np.float32)
    return v[..., 0] * 360 / 256, v[..., 1] / 255
def cortes(x, rects):
    r = [[int(n) for n in s.split(',')] for s in rects]
    return np.concatenate([x[j:j+h, i:i+w].reshape(-1) for i, j, w, h in r])
def sm(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def aplicar(tabela, destino):
    run(['-i', a.quadro, '-i', tabela, '-filter_complex',
         '[0]format=rgb48le[a];[1]format=rgb48le[l];[a][l]haldclut,format=rgb24', '-frames:v', '1', destino])

h, s = hs(a.quadro)
hm, sat = cortes(h, a.manter), cortes(s, a.manter)
if np.median(sat) < 0.35:
    sys.exit(f'PARE: a cor marcada tem pouca saturacao ({np.median(sat):.2f}). Protecao por matiz nao pega.')
hm = hm[sat >= 0.35]
centro = np.degrees(np.angle(np.exp(1j * np.radians(hm)).mean())) % 360
dist = lambda x: np.abs((x - centro + 180) % 360 - 180)
meia = np.percentile(dist(hm), 98) + 8
peso = lambda hh, ss: (1 - sm(dist(hh), meia, meia + 30)) * sm(ss, 0.20, 0.45)
pele = (peso(cortes(h, a.pele), cortes(s, a.pele)) > 0.5).mean() * 100
print(f'matiz protegido: {(centro-meia)%360:.0f} a {(centro+meia)%360:.0f} graus (transicao de 30)')
print(f'pele marcada que ficaria protegida: {pele:.1f}%')
if pele > 5:
    sys.exit('PARE: a cor a manter se mistura com a pele. Use a correcao no quadro todo ou mascara.')

run(['-f', 'lavfi', '-i', 'haldclutsrc=level=8', '-vf', 'format=rgb24', '-frames:v', '1', f'{out}/id.png'])
run(['-i', f'{out}/id.png', '-vf', f'format=gbrp16le,{a.cadeia},format=rgb24', '-frames:v', '1', f'{out}/toda.hald.png'])
w = peso(*hs(f'{out}/id.png'))[..., None]
Image.fromarray(np.round(rgb(f'{out}/id.png') * w + rgb(f'{out}/toda.hald.png') * (1 - w)).astype(np.uint8)).save(f'{out}/protegida.hald.png')
aplicar(f'{out}/toda.hald.png', f'{out}/toda.png')
aplicar(f'{out}/protegida.hald.png', f'{out}/protegida.png')
o = rgb(a.quadro)
for n in ('toda', 'protegida'):
    d = np.abs(rgb(f'{out}/{n}.png') - o).mean(axis=2)
    print(f'cor marcada, mudanca de 0 a 255 ({n}): {cortes(d, a.manter).mean():.2f}')
pt = peso(h, s)
print(f'imagem protegida: {(pt > 0.9).mean() * 100:.1f}% | em transicao: {((pt > 0.1) & (pt <= 0.9)).mean() * 100:.1f}%')
mapa = (o * 0.3 + peso(h, s)[..., None] * np.array([0, 255, 0]) * 0.7).astype(np.uint8)
ims = [o.astype(np.uint8), rgb(f'{out}/toda.png').astype(np.uint8), rgb(f'{out}/protegida.png').astype(np.uint8), mapa]
Image.fromarray(np.concatenate(ims, axis=1)).resize((ims[0].shape[1] * 2, ims[0].shape[0] // 2)).save(f'{out}/comparar.jpg', quality=92)
