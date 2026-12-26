#!/usr/bin/python3
"""Kit de marca do cliente para vídeo (kits/<cliente>/marca.json).

uso:
  kit-marca.py instancia FONTE_VARIAVEL.ttf --peso 700 --familia "Funnel Display AG" --saida pasta/
      gera uma fonte estática (sem eixo variável) com nome próprio: o libass e o ffmpeg
      não escolhem peso de fonte variável, então a legenda precisa da instância fixa.
  kit-marca.py validar kits/<cliente> [--fontes pasta]
      confere o marca.json: campos, cores em hex, arquivos citados, fonte da legenda carregável,
      contraste do texto e do destaque sobre o fundo.
  kit-marca.py amostra kits/<cliente> [--fontes pasta] [--saida amostra.png]
      folha 1080x1350 com cores, tipografia com o tracking certo, legenda com destaque e logos.
As fontes .ttf não ficam no kit (só arquivos leves). Ordem de busca: --fontes, kits/<cliente>/fontes,
pasta do projeto citada no marca.json em "pasta_fontes".
"""
import sys, os, json, re, argparse, glob
from PIL import Image, ImageDraw, ImageFont

def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def lum(c):
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = [f(x / 255) for x in c]; return 0.2126 * r + 0.7152 * g + 0.0722 * b

def contraste(a, b):
    x, y = sorted([lum(hexrgb(a)), lum(hexrgb(b))], reverse=True); return (x + 0.05) / (y + 0.05)

def instancia(o):
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    f = TTFont(o.fonte)
    if 'fvar' not in f: sys.exit('a fonte não é variável; use direto')
    eixos = {a.axisTag: (a.minValue, a.maxValue) for a in f['fvar'].axes}
    print('eixos:', eixos)
    alvo = {'wght': o.peso}
    for a, v in (x.split('=') for x in o.eixo): alvo[a] = float(v)
    s = instancer.instantiateVariableFont(f, alvo)
    psn = re.sub(r'[^A-Za-z0-9]', '', o.familia) + f'-{o.peso:g}'
    for rec in list(s['name'].names):
        if rec.nameID in (1, 16, 4): rec.string = o.familia
        elif rec.nameID in (2, 17): rec.string = 'Regular'
        elif rec.nameID == 6: rec.string = psn
    s['OS/2'].usWeightClass = int(o.peso)
    os.makedirs(o.saida, exist_ok=True)
    dst = os.path.join(o.saida, f'{psn}.ttf'); s.save(dst)
    print('ok ->', dst, f'(no ASS: Fontname "{o.familia}", sem negrito)')

def achar_fonte(kit, M, pastas, familia):
    nome = re.sub(r'\s', '', familia).lower()
    for p in pastas:
        for f in glob.glob(os.path.join(p, '*.ttf')) + glob.glob(os.path.join(p, '*.otf')):
            if re.sub(r'[\s_-]', '', os.path.basename(f)).lower().startswith(nome): return f
    return None

def pastas_fontes(kit, M, extra):
    ps = [extra] if extra else []
    ps += [os.path.join(kit, 'fontes')]
    if M.get('pasta_fontes'): ps.append(os.path.expanduser(M['pasta_fontes']))
    return [p for p in ps if p and os.path.isdir(p)]

def validar(o):
    kit = o.kit; M = json.load(open(os.path.join(kit, 'marca.json'), encoding='utf-8'))
    erros, avisos = [], []
    for c in ('cliente', 'fontes', 'cores', 'logo', 'legenda'):
        if c not in M: erros.append(f'falta o campo "{c}"')
    for n, v in M.get('cores', {}).items():
        if not re.fullmatch(r'#[0-9a-fA-F]{6}', v): erros.append(f'cor {n} não é hex: {v}')
    for n, v in M.get('logo', {}).items():
        if n != 'regra' and not os.path.exists(os.path.join(kit, v)): erros.append(f'logo {n} não existe: {v}')
    cor = M.get('cor', {})
    for v in re.findall(r'cor/[\w.-]+\.png', cor.get('cadeia', '')) + ([cor['referencia']] if cor.get('referencia') else []):
        if not os.path.exists(os.path.join(kit, v)): erros.append(f'arquivo de cor não existe: {v}')
    ps = pastas_fontes(kit, M, o.fontes)
    leg = M.get('legenda', {})
    fam = M['fontes'].get(leg.get('fonte', 'titulo'), {})
    inst = fam.get('instancia_estatica', '')
    nome_inst = re.search(r"'([^']+)'", inst)
    f = achar_fonte(kit, M, ps, (nome_inst.group(1) if nome_inst else fam.get('familia', '')))
    if not f: avisos.append(f'fonte da legenda não encontrada em {ps or "nenhuma pasta"}: gere com "kit-marca.py instancia"')
    else:
        try: ImageFont.truetype(f, 40); print('fonte da legenda:', f)
        except Exception as e: erros.append(f'fonte não abre: {f} ({e})')
    C = M.get('cores', {})
    fundo = C.get('fundo', '#000000')
    for n in ('texto', 'marca'):
        if n in C:
            k = contraste(C[n], fundo)
            (avisos if k < 4.5 else []).append(f'contraste {n} sobre fundo {k:.1f}:1 (mínimo 4,5)')
            print(f'contraste {n} {C[n]} sobre fundo {fundo}: {k:.1f}:1')
    if leg.get('destaque') and leg.get('cor'):
        print(f'legenda {leg["cor"]} / destaque {leg["destaque"]}: contraste com preto {contraste(leg["destaque"], "#000000"):.1f}:1')
    y = leg.get('posicao_y_base_1080')
    if y and not (1920 * 0.15 < y < 1920 - 320): erros.append(f'legenda em y={y} fora da área segura do Instagram (base acima de 1600)')
    for e in erros: print('ERRO ', e)
    for a in avisos: print('aviso', a)
    print('ok' if not erros else f'{len(erros)} erro(s)')
    sys.exit(1 if erros else 0)

def amostra(o):
    kit = o.kit; M = json.load(open(os.path.join(kit, 'marca.json'), encoding='utf-8'))
    C = M['cores']; ps = pastas_fontes(kit, M, o.fontes)
    fam = M['fontes']['titulo']; nome_inst = re.search(r"'([^']+)'", fam.get('instancia_estatica', ''))
    ft = achar_fonte(kit, M, ps, nome_inst.group(1) if nome_inst else fam['familia']) or achar_fonte(kit, M, ps, fam['familia'])
    fx = achar_fonte(kit, M, ps, M['fontes'].get('texto', {}).get('familia', '')) or ft
    F = lambda f, s: ImageFont.truetype(f, s) if f else ImageFont.load_default(s)
    W, H = 1080, 1500
    im = Image.new('RGB', (W, H), hexrgb(C.get('fundo', '#000000'))); d = ImageDraw.Draw(im)
    tx = hexrgb(C.get('texto', '#ffffff')); t2 = hexrgb(C.get('texto_2', '#999999'))
    def texto_tracking(x, y, s, f, tam, cor, track_em):
        fo = F(f, tam)
        for ch in s:
            d.text((x, y), ch, font=fo, fill=cor); x += fo.getlength(ch) + track_em * tam
        return x
    d.text((60, 50), f'{M["cliente"]} · kit de vídeo', font=F(fx, 30), fill=t2)
    texto_tracking(60, 100, 'Título da marca', ft, 96, tx, fam.get('tracking_em', 0))
    d.text((60, 220), f'{fam["familia"]} {fam.get("peso", "")} · tracking {fam.get("tracking_em", 0)}em', font=F(fx, 26), fill=t2)
    x, y = 60, 300
    for n, v in C.items():
        d.rounded_rectangle((x, y, x + 150, y + 110), 14, fill=hexrgb(v), outline=(60, 60, 60))
        d.text((x, y + 118), n.replace('_', ' ')[:16], font=F(fx, 18), fill=tx); d.text((x, y + 142), v, font=F(fx, 20), fill=t2)
        x += 165
        if x > W - 160: x = 60; y += 190
    y += 210
    ref = os.path.join(kit, M.get('cor', {}).get('quadro', M.get('cor', {}).get('referencia', '')))
    caixa = (60, y, W - 60, y + 560)
    if os.path.isfile(ref):
        r = Image.open(ref).convert('RGB'); bw, bh = caixa[2] - caixa[0], caixa[3] - caixa[1]
        sc = max(bw / r.width, bh / r.height); r = r.resize((int(r.width * sc), int(r.height * sc)))
        r = r.crop(((r.width - bw) // 2, (r.height - bh) // 2, (r.width - bw) // 2 + bw, (r.height - bh) // 2 + bh))
        im.paste(r, caixa[:2])
    else:
        d.rectangle(caixa, fill=hexrgb(C.get('superficie', '#222222')))
    L = M.get('legenda', {}); tam = int(L.get('tamanho_px_1080', 68) * 0.8)
    fo = F(ft, tam); partes = [('isso é a ', L.get('cor', '#ffffff')), ('legenda', L.get('destaque', '#caff72'))]
    larg = sum(fo.getlength(p) for p, _ in partes) + fam.get('tracking_em', 0) * tam * sum(len(p) for p, _ in partes)
    cx = (W - larg) / 2; cy = caixa[3] - 140
    for p, cor in partes:
        for ch in p:
            d.text((cx, cy), ch, font=fo, fill=hexrgb(cor), stroke_width=max(1, int(L.get('contorno_px_1080', 4) * 0.8 / 2)), stroke_fill=(0, 0, 0))
            cx += fo.getlength(ch) + fam.get('tracking_em', 0) * tam
    y = caixa[3] + 30; x = 60
    for n in ('positivo', 'negativo', 'simbolo'):
        p = os.path.join(kit, M.get('logo', {}).get(n, '-'))
        if os.path.isfile(p):
            lg = Image.open(p).convert('RGBA'); lg.thumbnail((300, 110))
            fundo = Image.new('RGBA', (320, 130), hexrgb(C.get('superficie', '#222222')) + (255,) if n == 'negativo' else hexrgb(C.get('texto', '#f0f0f0')) + (255,))
            fundo.alpha_composite(lg, ((320 - lg.width) // 2, (130 - lg.height) // 2)); im.paste(fundo.convert('RGB'), (x, y)); x += 340
    if not ft: d.text((60, H - 40), 'fonte do título não encontrada: amostra com fonte padrão', font=F(None, 22), fill=(255, 90, 90))
    dst = o.saida or os.path.join(kit, 'referencia', 'amostra-kit.png'); os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, optimize=True); print('ok ->', dst)

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
a = sp.add_parser('instancia'); a.add_argument('fonte'); a.add_argument('--peso', type=float, required=True)
a.add_argument('--familia', required=True); a.add_argument('--saida', default='.'); a.add_argument('--eixo', action='append', default=[], help='outro eixo, ex. opsz=32')
for n in ('validar', 'amostra'):
    b = sp.add_parser(n); b.add_argument('kit'); b.add_argument('--fontes')
    if n == 'amostra': b.add_argument('--saida')
o = ap.parse_args()
{'instancia': instancia, 'validar': validar, 'amostra': amostra}[o.cmd](o)
