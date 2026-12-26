#!/usr/bin/python3
"""Legenda pelo ritmo da fala, no estilo do kit do cliente (ASS para queimar com libass).

uso: legenda-ritmo.py --palavras palavras.json --voz voz.wav --kit kits/<cliente> [--fontes pasta]
                      [--texto frases.txt] [--tamanho 1080x1920] [--evitar evitar.json]
                      [--nomes "Santa Catarina;Startup Weekend"] [--saida legenda.ass]

Entradas
  --palavras  palavras com tempo NA TIMELINE MONTADA (lista {text,start,end} ou {text,i,f})
  --voz       a voz da timeline montada (para medir pausas, início e fim reais de cada tela)
  --texto     opcional: o texto revisado com *destaque* entre asteriscos (uma frase por linha).
              É alinhado às palavras por semelhança; não precisa ter a mesma contagem.
  --evitar    opcional: lista [[ini, fim], ...] de trechos em que um motion já mostra texto.
Regras (Reels 5 Legenda + Regras gerais de edição):
  uma linha por tela, até 3 palavras (4 ou 5 se tiver destaque), quebra nas pausas e na pontuação,
  destaque com tela própria e só muda a cor, nomes próprios não quebram, sem ponto/vírgula no fim,
  tela aparece com o som (início pela energia), some no fim da fala + 0,25 s, nada sobreposto,
  nada em cima de motion com texto, dentro da área segura do Instagram.
Saída: o .ass, um .telas.txt (tempo e texto de cada tela) e o relatório no terminal.
"""
import sys, os, re, json, argparse, subprocess, unicodedata, difflib
import numpy as np
from PIL import ImageFont

FF = 'ffmpeg'
FUN = set('de do da dos das o a os as um uma e que no na nos nas em para pra com por se eu é'.split())

def norm(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode())

def ler_palavras(p):
    W = json.load(open(p, encoding='utf-8'))
    if isinstance(W, dict): W = W.get('words') or W.get('palavras')
    return [dict(t=w.get('text', w.get('word', '')).strip(), a=float(w.get('start', w.get('i'))), z=float(w.get('end', w.get('f'))))
            for w in W if w.get('text', w.get('word', '')).strip()]

def tokens_texto(p):
    tok = []; hid = 0
    for line in open(p, encoding='utf-8'):
        if not line.strip(): continue
        for m in re.finditer(r'\*([^*]+)\*([,.?!…]*)|(\S+)', line):
            if m.group(1):
                hid += 1
                for w in m.group(1).split(): tok.append(dict(t=w, h=hid))
                tok[-1]['t'] += m.group(2)
            else: tok.append(dict(t=m.group(3), h=0))
        tok[-1]['fim'] = 1
    return tok

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--palavras', required=True); ap.add_argument('--voz', required=True); ap.add_argument('--kit', required=True)
    ap.add_argument('--fontes'); ap.add_argument('--texto'); ap.add_argument('--tamanho', default='1080x1920')
    ap.add_argument('--evitar'); ap.add_argument('--nomes', default=''); ap.add_argument('--saida', default='legenda.ass')
    o = ap.parse_args()
    M = json.load(open(os.path.join(o.kit, 'marca.json'), encoding='utf-8'))
    LG = M['legenda']; FT = M['fontes'][LG.get('fonte', 'titulo')]
    VW, VH = map(int, o.tamanho.split('x')); k = VW / 1080
    S = round(LG.get('tamanho_px_1080', 68) * k, 1); FSP = round(FT.get('tracking_em', 0) * S, 2)
    MAXW = LG.get('largura_max_1080', 740) * k
    nome_ass = (re.search(r"'([^']+)'", FT.get('instancia_estatica', '')) or [None, FT['familia']])[1]
    pastas = [p for p in [o.fontes, os.path.join(o.kit, 'fontes'), M.get('pasta_fontes')] if p and os.path.isdir(os.path.expanduser(p))]
    arq = None
    for p in pastas:
        for f in sorted(os.listdir(os.path.expanduser(p))):
            if re.sub(r'[\s_-]', '', f).lower().startswith(re.sub(r'\s', '', nome_ass).lower()): arq = os.path.join(os.path.expanduser(p), f)
    if not arq: sys.exit(f'fonte "{nome_ass}" não encontrada (use --fontes ou kit-marca.py instancia)')
    F = ImageFont.truetype(arq, 400)
    def larg(tx): t = tx.replace('*', ''); return F.getlength(t) * S / 400 + FSP * (len(t) - 1)

    W = ler_palavras(o.palavras)
    # energia da voz: 20 ms, passo 5 ms
    sr = 16000; hop = 80
    a = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', o.voz, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    n = (len(a) - 320) // hop
    db = 20 * np.log10(np.sqrt(np.lib.stride_tricks.sliding_window_view(a, 320)[::hop][:n] ** 2).mean(1) + 1e-9) if n > 0 else np.zeros(1)
    chao, pico = np.percentile(db, 10), np.percentile(db, 97); LIM_FALA = max(chao + 10, (chao + pico) / 2)
    VALE_FUNDO = chao + 8          # pausa de verdade entre palavras
    ki = lambda t: max(0, min(len(db) - 1, int(t * sr / hop)))
    for i, w in enumerate(W):
        b = W[i + 1]['a'] if i + 1 < len(W) else w['z'] + 0.3
        seg = db[ki(b - 0.08):ki(b + 0.08) + 1]; w['v'] = float(seg.min()) if len(seg) else chao
        ini = max(w['a'] - 0.15, W[i - 1]['z'] - 0.03) if i else w['a'] - 0.15   # não invade a palavra anterior
        k0, k1, k2 = ki(ini), max(ki(ini) + 1, ki(w['a'] + 0.10)), ki(w['a'] + 0.40)
        kmin = k0 + int(np.argmin(db[k0:k1 + 1]))
        w['on'] = w['a']
        for kk in range(kmin, k2):
            if db[kk] >= db[kmin] + 10 and db[kk] > LIM_FALA - 6: w['on'] = max(kk * hop / sr + 0.01, w['a'] - 0.12); break
    # texto revisado com destaques, alinhado por semelhança
    tok = [dict(t=w['t'], h=0) for w in W]
    if o.texto:
        T = tokens_texto(o.texto)
        sm = difflib.SequenceMatcher(None, [norm(w['t']) for w in W], [norm(x['t']) for x in T], autojunk=False)
        cob = 0
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            # igual: copia; trocado com o mesmo tamanho: o texto revisado corrige a transcrição (nome de marca ouvido errado)
            if op == 'equal' or (op == 'replace' and i2 - i1 == j2 - j1):
                for j in range(i2 - i1): tok[i1 + j] = dict(T[j1 + j]); cob += 1
        print(f'texto alinhado: {cob}/{len(W)} palavras ({100 * cob / max(1, len(W)):.0f}%)')
    N = len(tok)
    for x, w in zip(tok, W): x.update(a=w['a'], z=w['z'], v=w['v'], on=w['on'])
    trava = set(); txt = [norm(x['t']) for x in tok]
    for nm in [x for x in o.nomes.split(';') if x.strip()] + M.get('nomes', []):
        q = [norm(p) for p in nm.split()]
        for i in range(N - len(q) + 1):
            if txt[i:i + len(q)] == q: trava.update(range(i + 1, i + len(q)))
    def obrigatorio(i):
        if i == N - 1: return True
        if i + 1 in trava: return False
        x, y = tok[i], tok[i + 1]
        if x.get('fim') or re.search(r'[,.?!…:;]$', x['t']): return True
        if x['h'] != y['h'] and (x['h'] or y['h']): return True
        return (x['h'] == 0 or x['h'] != y['h']) and x['v'] < VALE_FUNDO
    spans = []; s0 = 0
    for i in range(N):
        if obrigatorio(i): spans.append((s0, i + 1)); s0 = i + 1
    def corta(a, b):
        if b - a <= 3 and larg(' '.join(t['t'] for t in tok[a:b])) <= MAXW: return [(a, b)]
        if b - a == 1: return [(a, b)]
        best = None
        for c in range(a + 1, b):
            L, R = c - a, b - c
            if c in trava or (b - a > 2 and (L < 2 or R < 2)): continue
            w = norm(tok[c - 1]['t'])
            sc = max(tok[c - 1]['v'], VALE_FUNDO + 3) + 12 * abs(L - R) + (8 if w in FUN else 0)
            if best is None or sc < best[0]: best = (sc, c)
        c = best[1] if best else min(b - 1, a + 3)
        return corta(a, c) + corta(c, b)
    tel = []
    for a_, b_ in spans: tel += corta(a_, b_)
    # palavra solta antes do destaque cola nele
    out = []
    for a_, b_ in tel:
        if out and tok[a_]['h'] and not tok[out[-1][0]]['h'] and out[-1][1] - out[-1][0] == 1 and b_ - a_ <= 3 and not re.search(r'[,.]$', tok[a_ - 1]['t']) and larg(' '.join(t['t'] for t in tok[out[-1][0]:b_])) <= MAXW:
            out[-1] = (out[-1][0], b_)
        else: out.append((a_, b_))
    pont = lambda i: bool(re.search(r'[.?!…]$', tok[i]['t'])) or bool(tok[i].get('fim'))
    hl = lambda a_, b_: any(tok[j]['h'] for j in range(a_, b_))
    dur = lambda a_, b_: (tok[b_]['a'] if b_ < N else tok[b_ - 1]['z']) - tok[a_]['a']
    def cabe(a_, b_):
        h = [j for j in range(a_, b_) if tok[j]['h']]
        if h and h[0] - a_ > (1 if len(h) >= 2 else 2): return False
        if any(tok[j]['h'] and not tok[j + 1]['h'] for j in range(a_, b_ - 1)): return False
        if len({tok[j]['h'] for j in h}) > 1: return False
        if any(re.search(r'[,;:]$', tok[j]['t']) for j in range(a_, b_ - 1)): return False   # não junta por cima da vírgula
        return (b_ - a_) <= (5 if hl(a_, b_) else 4) and larg(' '.join(t['t'] for t in tok[a_:b_])) <= MAXW
    mud = True
    while mud:
        mud = False
        for i, (a_, b_) in enumerate(out):
            if b_ - a_ > 1 and dur(a_, b_) >= 0.45: continue
            nx = out[i + 1] if i + 1 < len(out) else None; pv = out[i - 1] if i else None
            if nx and not pont(b_ - 1) and cabe(a_, nx[1]): out[i:i + 2] = [(a_, nx[1])]; mud = True; break
            if pv and not pont(pv[1] - 1) and cabe(pv[0], b_): out[i - 1:i + 1] = [(pv[0], b_)]; mud = True; break
    # tempos
    def fim_fala(t0, t1):
        ks = [kk for kk in range(ki(t0), ki(t1)) if db[kk] > LIM_FALA - 6]
        return ks[-1] * hop / sr + 0.02 if ks else t1
    ev = []
    for a_, b_ in out:
        tx = ' '.join(('*' + x['t'] + '*') if x['h'] else x['t'] for x in tok[a_:b_]).replace('* *', ' ')
        tx = re.sub(r'[.,;:…]+(\*?)$', r'\1', tx)
        ev.append([tok[a_]['on'] - 0.04, tok[b_ - 1], tx, bool(re.search(r'[,;:.?!…]$', tok[b_ - 1]['t']))])
    for i in range(len(ev)):
        nx = ev[i + 1][0] if i + 1 < len(ev) else ev[i][1]['z'] + 1.5
        ff = fim_fala(ev[i][1]['a'], nx)
        ev[i][1] = nx - 0.03 if nx - ff < 0.5 else ff + 0.25
    ev[-1][1] += 0.4
    evitar = json.load(open(o.evitar)) if o.evitar else []
    ev = [e for e in ev if not any(min(e[1], y) - max(e[0], x) > 0.6 * (e[1] - e[0]) for x, y in evitar)]
    for e in ev:
        for x, y in evitar:
            if x <= e[0] < y: e[0] = y; e.append('cortada')
            if x < e[1] <= y and e[0] < x: e[1] = x; e.append('cortada')
    ev = [e for e in ev if e[1] - e[0] >= 0.25 or 'cortada' not in e]   # só some palavra que o motion já mostra
    e_virg = [e[3] for e in ev]; ev = [e[:3] for e in ev]
    junta = lambda t0, t1: larg(t0 + ' ' + t1) <= MAXW and t0.count('*') + t1.count('*') <= 2
    i = 0
    while i < len(ev):   # tela rápida demais junta com a vizinha (nunca some palavra)
        a0, z0, t0 = ev[i]; curta = z0 - a0
        if curta < 0.4 and i + 1 < len(ev) and ev[i + 1][0] - z0 < 0.1 and not e_virg[i] and junta(t0, ev[i + 1][2]):
            ev[i] = [a0, ev[i + 1][1], t0 + ' ' + ev[i + 1][2]]; del ev[i + 1]; del e_virg[i]
        elif curta < 0.3 and i and a0 - ev[i - 1][1] < 0.1 and not e_virg[i - 1] and junta(ev[i - 1][2], t0):
            ev[i - 1] = [ev[i - 1][0], z0, ev[i - 1][2] + ' ' + t0]; del ev[i]; del e_virg[i - 1]; i -= 1
        else: i += 1
    for i in range(len(ev) - 1): ev[i][1] = min(ev[i][1], ev[i + 1][0])
    # ASS
    def ts(x): cs = int(round(max(0, x) * 100)); return f'{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}'
    def ass_cor(h): h = h.lstrip('#'); return f'&H{h[4:6]}{h[2:4]}{h[0:2]}&'.upper().replace('&H', '&H')
    cx = VW // 2; y = round(LG.get('posicao_y_base_1080', 1420) * k)
    COR, DEST = ass_cor(LG.get('cor', '#ffffff')), ass_cor(LG.get('destaque', '#ffffff'))
    bord, blur = round(7 * k * 2, 1), round(8 * k * 2, 1)
    linhas = []; maior = 0; log = []
    for x0, z, tx in ev:
        maior = max(maior, larg(tx))
        corpo = re.sub(r'\*([^*]+)\*', lambda m: '{\\c' + DEST + '}' + m.group(1) + '{\\c' + COR + '}', tx)
        linhas.append(f'Dialogue: 0,{ts(x0)},{ts(z)},L,,0,0,0,,{{\\pos({cx},{y})\\fad(60,50)\\bord{bord:g}\\blur{blur:g}\\1c&H000000&\\3c&H000000&\\3a&H40&}}' + tx.replace('*', ''))
        linhas.append(f'Dialogue: 1,{ts(x0)},{ts(z)},L,,0,0,0,,{{\\pos({cx},{y})\\fad(60,50)\\blur{round(2 * k * 2, 1):g}\\c{COR}}}{corpo}')
        log.append(f'{x0:7.2f} {z:7.2f}  {tx}')
    H = f'''[Script Info]
ScriptType: v4.00+
PlayResX: {VW}
PlayResY: {VH}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,{nome_ass},{S:g},&H00FFFFFF,&H00FFFFFF,&H78000000,&H00000000,0,0,0,0,100,100,{FSP:g},0,1,{LG.get('contorno_px_1080', 5) * k:g},0,2,10,10,{round(250 * VH / 960)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    open(o.saida, 'w', encoding='utf-8').write(H + '\n'.join(linhas) + '\n')
    open(os.path.splitext(o.saida)[0] + '.telas.txt', 'w', encoding='utf-8').write('\n'.join(log) + '\n')
    curtas = [e for e in ev if e[1] - e[0] < 0.35]
    print(f'{len(ev)} telas, fonte {nome_ass} {S:g}px tracking {FSP:g}, maior largura {maior:.0f}/{MAXW:.0f} px, y base {y}')
    if maior > MAXW: print('aviso: tela mais larga que o limite')
    if curtas: print(f'aviso: {len(curtas)} telas com menos de 0,35 s:', '; '.join(e[2] for e in curtas[:6]))
    print('->', o.saida)

if __name__ == '__main__':
    main()
