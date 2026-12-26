# Módulo comum: lê a linha do tempo (linha.json), converte segundos em quadros e carrega palavras.
# Formato da linha.json (todos os tempos em segundos; o módulo arredonda para quadro):
# {
#   "fps": "24000/1001",
#   "tamanho": [1080, 1920],
#   "fontes": {
#     "C011": {"video": "bruto/C011.mov", "proxy": "proxies/C011.mp4",
#              "voz": "audio/C011-48k.wav", "palavras": "ver/C011.palavras.json"}
#   },
#   "aroll": [ {"fonte": "C011", "de": 12.30, "ate": 15.62, "texto": "opcional"} ],
#   "camadas": [ {"arquivo": "broll/b01.mp4", "em": 10.0, "dur": 2.5, "de": 0.0,
#                 "tipo": "broll" | "motion", "alfa": false, "zoom": false} ],
#   "cor": {"luts": ["kits/x/cor/a.hald.png"], "fontes": ["C010", "C011"]},
#   "legenda": "legenda.ass", "pasta_fontes": "kits/x/fontes",
#   "audio": "mix.wav",          (opcional; sem ele usa a voz do a-roll)
#   "fade_saida": 2.0            (opcional)
# }
# Caminhos relativos são resolvidos a partir da pasta da linha.json.
import json, os
from fractions import Fraction

def carregar(caminho):
    L = json.load(open(caminho, encoding='utf-8'))
    base = os.path.dirname(os.path.abspath(caminho))
    ab = lambda p: p if (not p or os.path.isabs(p)) else os.path.normpath(os.path.join(base, p))
    L['_base'] = base
    L['_R'] = Fraction(L.get('fps', '24000/1001'))
    for f in L.get('fontes', {}).values():
        for k in ('video', 'proxy', 'voz', 'palavras'):
            if f.get(k): f[k] = ab(f[k])
    for c in L.get('camadas', []): c['arquivo'] = ab(c['arquivo'])
    if L.get('cor'): L['cor']['luts'] = [ab(x) for x in L['cor'].get('luts', [])]
    for k in ('legenda', 'pasta_fontes', 'audio'):
        if L.get(k): L[k] = ab(L[k])
    return L

def quadro(t, R):  # segundos -> índice de quadro
    return int(round(Fraction(t).limit_denominator(100000) * R))

def segundos(q, R):
    return float(q / R)

def amostras_por_quadro(R, sr=48000):
    x = Fraction(sr) / R
    assert x.denominator == 1, f'{sr} Hz não divide exato por quadro em {R}'
    return int(x)  # 24000/1001 a 48 kHz = 2002 amostras por quadro

def aroll_em_quadros(L, permitir_vazio=False):
    """lista de segmentos com quadro de entrada na fonte, número de quadros e posição na timeline"""
    R = L['_R']; t = 0; out = []
    for s in L['aroll']:
        q0 = quadro(s['de'], R); n = quadro(s['ate'], R) - q0
        if n <= 0 and permitir_vazio: n = 0
        else: assert n > 0, f'pedaço vazio ou invertido: {s}' 
        out.append(dict(s, q0=q0, n=n, em=t)); t += n
    return out, t

def palavras(caminho):
    W = json.load(open(caminho, encoding='utf-8'))
    if isinstance(W, dict): W = W.get('words') or W.get('palavras') or W.get('segments')
    out = []
    for w in W:
        a = w.get('start', w.get('i')); b = w.get('end', w.get('f'))
        tx = w.get('text', w.get('word', w.get('t', ''))).strip()
        if a is None or b is None or not tx: continue
        out.append(dict(t=tx, a=float(a), b=float(b)))
    return out
