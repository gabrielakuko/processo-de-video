#!/usr/bin/env python3
"""Medidores de cor para UMA imagem.

Numeros em JSON na saida (para o agente) e painel em PNG (para quem aprova).
Uso: medir-cor.py imagem.png painel.png --pele x,y,l,a [--pele ...] [--parede x,y,l,a]
     [--tom clara|media|escura] [--base original.png]
Ideias de scopes_plusplus e obs-color-monitor; nenhum codigo copiado deles.
"""
import argparse
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFont

p = argparse.ArgumentParser()
p.add_argument('imagem')
p.add_argument('painel')
p.add_argument('--pele', action='append', required=True, help='x,y,largura,altura de um pedaco de pele')
p.add_argument('--parede', help='x,y,largura,altura do fundo')
p.add_argument('--tom', choices=['clara', 'media', 'escura'], help='tom da pele, para conferir a faixa de luz')
p.add_argument('--base', help='quadro original, mesmo tamanho, para comparar antes e depois')
a = p.parse_args()

img = Image.open(a.imagem).convert('RGB')
rgb = np.asarray(img, dtype=np.float32) / 255
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
y = 0.2126 * r + 0.7152 * g + 0.0722 * b          # BT.709
cb, cr = (b - y) / 1.8556, (r - y) / 1.5748
caixas = [tuple(map(int, s.split(','))) for s in a.pele]


def corte(m, c):
    x, yy, w, h = c
    return m[yy:yy + h, x:x + w].ravel()




def medir(arq):
    m = np.asarray(Image.open(arq).convert('RGB'), dtype=np.float32) / 255
    r, g, b = m[..., 0], m[..., 1], m[..., 2]
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    cb, cr = (b - y) / 1.8556, (r - y) / 1.5748
    pele = lambda x: float(np.median(np.concatenate([corte(x, c) for c in caixas])))
    um = lambda x: round(float(x), 1)
    perc = lambda x, q: {f'p{n}': um(v * 100) for n, v in zip(q, np.percentile(x, q))}
    pcb, pcr = pele(cb), pele(cr)
    n = {
        'pele': {'luz': um(pele(y) * 100), 'matiz_graus': um(np.degrees(np.arctan2(pcr, pcb))),
                 'croma': um(np.hypot(pcb, pcr) * 200), 'rgb': [um(pele(x) * 100) for x in (r, g, b)]},
        'waveform_luz': {**perc(y, [1, 5, 50, 95, 99]),
                         'por_terco': {nome: perc(t, [5, 50, 95]) for nome, t in
                                       zip(('esquerda', 'centro', 'direita'), np.array_split(y, 3, axis=1))}},
        'parade_rgb': {nome: perc(x, [1, 50, 99]) for nome, x in zip('rgb', (r, g, b))},
        'zonas_pct': {nome: um(np.mean((y * 100 >= lo) & (y * 100 < hi)) * 100) for lo, hi, nome in
                      ((0, 3, 'preto_0_3'), (3, 15, 'sombra_3_15'), (15, 40, 'baixos_15_40'),
                       (40, 70, 'medios_40_70'), (70, 95, 'claros_70_95'), (95, 101, 'estouro_95'))},
        'preto_esmagado_pct': um(np.mean(y < 0.03) * 100),
        'estourado_pct': um(np.mean(y > 0.97) * 100),
        'canal_no_teto_pct': {nome: um(np.mean(x >= 254 / 255) * 100) for nome, x in zip('rgb', (r, g, b))},
    }
    if a.parede:
        c = tuple(map(int, a.parede.split(',')))
        n['parede'] = {'luz': um(np.median(corte(y, c)) * 100), 'rgb': [um(np.median(corte(x, c)) * 100) for x in (r, g, b)]}
    return n


n = medir(a.imagem)
alertas = []
if a.tom:
    lo, hi = {'clara': (60, 70), 'media': (50, 60), 'escura': (30, 50)}[a.tom]
    if not lo <= n['pele']['luz'] <= hi:
        alertas.append(f"luz da pele {n['pele']['luz']} fora da faixa {lo} a {hi}")
if abs(n['pele']['matiz_graus'] - 123) > 20:
    alertas.append(f"matiz da pele {n['pele']['matiz_graus']} a mais de 20 graus da linha (123); luz colorida pode explicar")
if max(n['canal_no_teto_pct'].values()) >= 1:
    alertas.append('canal no teto em 1% ou mais da imagem')
if a.base:
    o = medir(a.base)
    n['mudou_da_base'] = {
        'pele_luz': round(n['pele']['luz'] - o['pele']['luz'], 1),
        'pele_matiz': round(n['pele']['matiz_graus'] - o['pele']['matiz_graus'], 1),
        'preto_esmagado': round(n['preto_esmagado_pct'] - o['preto_esmagado_pct'], 1),
        'estourado': round(n['estourado_pct'] - o['estourado_pct'], 1),
    }
    if a.parede:
        n['mudou_da_base']['parede_rgb'] = [round(x - z, 1) for x, z in zip(n['parede']['rgb'], o['parede']['rgb'])]
    if n['mudou_da_base']['preto_esmagado'] > 0.5:
        alertas.append('preto esmagado subiu em relacao a base')
    if n['mudou_da_base']['estourado'] > 0.5:
        alertas.append('area estourada subiu em relacao a base')
n['alertas'] = alertas

pele_cb = np.median(np.concatenate([corte(cb, c) for c in caixas]))
pele_cr = np.median(np.concatenate([corte(cr, c) for c in caixas]))
numeros = [
    f"Luz da pele: {n['pele']['luz']:.0f} de 100",
    f"Tom da pele: {n['pele']['matiz_graus']:.0f} graus (linha: 123)",
    f"Preto esmagado: {n['preto_esmagado_pct']}%",
    f"Estourado: {n['estourado_pct']}%",
    f"Luz p1/p50/p99: {n['waveform_luz']['p1']:.0f} / {n['waveform_luz']['p50']:.0f} / {n['waveform_luz']['p99']:.0f}",
]
if a.parede:
    numeros.insert(1, f"Luz da parede: {n['parede']['luz']:.0f} de 100")

H = 1136
W = img.width * H // img.height
try:
    fonte = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 22)
except OSError:
    fonte = ImageFont.load_default()

# 1) imagem com as areas medidas
foto = img.resize((W, H))
d = ImageDraw.Draw(foto)
k = H / img.height
for x, yy, w, h in caixas:
    d.rectangle([x * k, yy * k, (x + w) * k, (yy + h) * k], outline=(0, 255, 0), width=2)

# 2) falsa cor por faixa de luz
ys = np.asarray(Image.fromarray((y * 255).astype(np.uint8)).resize((W, H)), dtype=np.float32) / 2.55
fc = np.repeat((ys * 2.55)[..., None], 3, axis=2).astype(np.uint8)
faixas = [(0, 3, (150, 0, 200), '0-3 preto'), (3, 15, (40, 70, 230), '3-15 sombra'), (40, 55, (0, 170, 80), '40-55'),
          (55, 70, (240, 130, 170), '55-70'), (70, 95, (240, 210, 0), '70-95 claro'), (95, 101, (230, 20, 20), '95+ estoura')]
for lo, hi, cor, _ in faixas:
    fc[(ys >= lo) & (ys < hi)] = cor
falsa = Image.fromarray(fc)
d = ImageDraw.Draw(falsa)
d.rectangle([0, H - 200, 200, H - 6], fill=(0, 0, 0))
for i, (_, _, cor, nome) in enumerate(faixas):
    d.rectangle([8, H - 190 + i * 30, 30, H - 168 + i * 30], fill=cor)
    d.text((38, H - 192 + i * 30), nome, font=fonte, fill='white')

# 3) RGB parade: cada coluna da imagem vira um grafico de 0 (baixo) a 100 (cima)
LP, AP = 240, 520
parade = np.zeros((AP, LP * 3, 3), np.float32)
small = np.asarray(img.resize((LP, 640)), dtype=np.int32)
for c in range(3):
    for x in range(LP):
        h = np.bincount(small[:, x, c], minlength=256).astype(np.float32)
        col = np.interp(np.linspace(255, 0, AP), np.arange(256), h)
        parade[:, c * LP + x, c] = np.clip(col * 40, 0, 255)
parade = Image.fromarray(parade.astype(np.uint8))
d = ImageDraw.Draw(parade)
for v in (0, 25, 50, 75, 100):
    yy = int((AP - 1) * (1 - v / 100))
    d.line([0, yy, LP * 3, yy], fill=(90, 90, 90))
    d.text((4, min(max(yy - 24, 0), AP - 26)), str(v), font=fonte, fill=(170, 170, 170))

# 3b) waveform so de luz
onda = np.zeros((AP, LP * 3), np.float32)
cinza = np.asarray(Image.fromarray((y * 255).round().astype(np.uint8)).resize((LP * 3, 640)), dtype=np.int32)
for x in range(LP * 3):
    h = np.bincount(cinza[:, x], minlength=256).astype(np.float32)
    onda[:, x] = np.clip(np.interp(np.linspace(255, 0, AP), np.arange(256), h) * 40, 0, 255)
onda = Image.fromarray(onda.astype(np.uint8)).convert('RGB')
d = ImageDraw.Draw(onda)
for v_ in (0, 25, 50, 75, 100):
    yy = int((AP - 1) * (1 - v_ / 100))
    d.line([0, yy, LP * 3, yy], fill=(90, 90, 90))
    d.text((4, min(max(yy - 24, 0), AP - 26)), str(v_), font=fonte, fill=(170, 170, 170))
d.text((LP * 3 - 190, 8), 'waveform de luz', font=fonte, fill=(255, 255, 255))

# 4) vectorscope com a linha de pele
S, G = 440, 900  # lado e ganho: o centro e sem cor
v = np.zeros((S, S), np.float32)
px = np.clip(S / 2 + cb[::3, ::3] * G, 0, S - 1).astype(int)
py = np.clip(S / 2 - cr[::3, ::3] * G, 0, S - 1).astype(int)
np.add.at(v, (py, px), 1)
vs = Image.fromarray(np.clip(np.log1p(v) * 45, 0, 255).astype(np.uint8)).convert('RGB')
d = ImageDraw.Draw(vs)
c = S / 2
d.line([0, c, S, c], fill=(70, 70, 70))
d.line([c, 0, c, S], fill=(70, 70, 70))
ang = np.radians(123)
d.line([c, c, c + np.cos(ang) * c, c - np.sin(ang) * c], fill=(240, 160, 120), width=2)
mx, my = c + pele_cb * G, c - pele_cr * G
d.ellipse([mx - 7, my - 7, mx + 7, my + 7], outline=(0, 255, 0), width=3)
for texto, pos in (('vermelho', (c - 50, 6)), ('azul', (S - 52, c + 4)), ('pele', (70, 40))):
    d.text(pos, texto, font=fonte, fill=(170, 170, 170))

painel = Image.new('RGB', (W * 2 + LP * 3 + S + 40, H), (18, 18, 18))
painel.paste(foto, (0, 0))
painel.paste(falsa, (W + 10, 0))
x0, x1 = W * 2 + 20, W * 2 + LP * 3 + 30
painel.paste(onda, (x0, 0))
painel.paste(parade, (x0, AP + 10))
painel.paste(vs, (x1, 0))
d = ImageDraw.Draw(painel)
d.text((x0 + LP * 3 - 140, AP + 18), 'parade RGB', font=fonte, fill='white')
for i, linha in enumerate(numeros):
    d.text((x1 + 4, S + 14 + i * 28), linha, font=fonte, fill='white')
painel.save(a.painel)
print(json.dumps(n, ensure_ascii=False, separators=(',', ':')))
