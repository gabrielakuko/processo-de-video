#!/usr/bin/python3
"""Confere a decupagem antes de montar: cada pedaço do a-roll contra as palavras e a energia da voz.

uso: conferir-decupagem.py linha.json [--saida pasta]

Aponta, por pedaço:
  - GRAVE  corte dentro de palavra ou dentro da energia da fala (som cortado no meio)
  - GRAVE  pedaços seguidos do mesmo take que se sobrepõem (som repetido)
  - aviso  respiro curto (< 0,10 s antes / < 0,08 s depois) ou longo demais (> 0,60 s de ar morto)
  - aviso  frase de bastidor dentro do pedaço ("ficou bom", "de novo", "corta"...)
  - aviso  hesitação solta no começo ou no fim ("é...", "então", "tipo", "né")
  - aviso  trecho repetido entre pedaços vizinhos ou dentro do pedaço (provável retake)
Regra da casa: respiro de 0,15 s antes e 0,10 s depois; pausa interna máxima 0,35 s.
Saída: relatorio.md e relatorio.json. Sai com código 1 se houver GRAVE.
"""
import sys, os, json, re, argparse, subprocess, unicodedata
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import linha

FF = 'ffmpeg'
BASTIDOR = ['ficou bom', 'de novo', 'corta', 'vou de novo', 'deixa eu', 'pera', 'peraí', 'errei', 'gravando',
            'tá gravando', 'pode ir', 'valendo', 'mais uma vez', 'faz de novo', 'ficou legal', 'agora ficou',
            'repete', 'desculpa', 'esqueci', 'como é que', 'onde eu tava', 'recomeçar']
HESITA = {'e', 'é', 'eh', 'ah', 'hã', 'han', 'hum', 'então', 'tipo', 'né', 'assim', 'aí', 'enfim', 'bom'}

def norm(s):
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()).split())

def energia(arquivo):
    a = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', arquivo, '-map', '0:a:0', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    h = 160; n = len(a) // h  # 10 ms
    return 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('linha'); ap.add_argument('--saida')
    o = ap.parse_args()
    L = linha.carregar(o.linha)
    out = o.saida or os.path.join(L['_base'], 'conferir-decupagem'); os.makedirs(out, exist_ok=True)
    W, DB, VOZ = {}, {}, {}
    for k, f in L['fontes'].items():
        if f.get('palavras'): W[k] = linha.palavras(f['palavras'])
        som = f.get('voz') or f.get('proxy') or f.get('video')
        db = energia(som); DB[k] = db
        # fala = energia acima do meio do caminho entre o chão de ruído e o pico da voz
        chao, pico = np.percentile(db, 10), np.percentile(db, 97)
        lim = max(chao + 10, (chao + pico) / 2)
        m = db > lim
        m = np.convolve(m, np.ones(5), 'same') > 0          # junta buracos de até 40 ms
        VOZ[k] = (m, lim)
    segs, _ = linha.aroll_em_quadros(L, permitir_vazio=True)
    R = L['_R']; al = []; textos = []
    def alerta(i, nivel, tipo, det):
        al.append(dict(pedaco=i + 1, nivel=nivel, tipo=tipo, detalhe=det,
                       em=round(linha.segundos(segs[i]['em'], R), 2)))
    for i, s in enumerate(segs):
        k = s['fonte']; a = linha.segundos(s['q0'], R); b = linha.segundos(s['q0'] + s['n'], R)
        if s['n'] == 0:
            textos.append(''); alerta(i, 'GRAVE', 'pedaço vazio', f'{k} {a:.2f}-{b:.2f} tem menos de 1 quadro'); continue
        # palavras: só para o texto (tempos de transcrição costumam errar; a régua do corte é a energia)
        ws = [w for w in W.get(k, []) if a <= (w['a'] + w['b']) / 2 < b]
        textos.append(norm(' '.join(w['t'] for w in ws)))
        m, lim = VOZ[k]; ia, ib = int(round(a * 100)), int(round(b * 100))
        for nome, j in (('início', ia), ('fim', ib)):
            if 2 <= j < len(m) - 2 and m[j - 2] and m[j + 2]:
                pal = [w['t'] for w in W.get(k, []) if w['a'] - 0.1 < j / 100 < w['b'] + 0.1]
                alerta(i, 'GRAVE', f'corte em cima da fala ({nome})', f'{k} em {j / 100:.2f} s, tem voz dos dois lados' + (f' (perto de "{pal[0]}")' if pal else ''))
        seg = np.nonzero(m[ia:ib])[0]
        if len(seg):
            cab = seg[0] / 100; cau = (ib - ia - 1 - seg[-1]) / 100
            if 0 < cab < 0.08: alerta(i, 'aviso', 'respiro curto antes', f'{cab:.2f} s (alvo 0,15)')
            if 0 < cau < 0.06: alerta(i, 'aviso', 'respiro curto depois', f'{cau:.2f} s (alvo 0,10)')
            if cab > 0.60: alerta(i, 'aviso', 'ar morto antes', f'{cab:.2f} s')
            if cau > 0.60: alerta(i, 'aviso', 'ar morto depois', f'{cau:.2f} s')
            mu = np.diff(np.r_[0, m[ia:ib].astype(int), 0]); ini = np.nonzero(mu == 1)[0]; fim = np.nonzero(mu == -1)[0]
            for x, y in zip(fim[:-1], ini[1:]):
                if (y - x) / 100 > 0.6: alerta(i, 'aviso', 'pausa interna longa', f'{(y - x) / 100:.2f} s em {a + x / 100:.2f} (máx 0,35)')
        else:
            alerta(i, 'aviso', 'pedaço sem voz', f'{k} {a:.2f}-{b:.2f}')
        if ws:
            for p in BASTIDOR:
                if re.search(r'\b' + norm(p) + r'\b', textos[-1]): alerta(i, 'aviso', 'frase de bastidor', f'"{p}"')
            if norm(ws[0]['t']) in {norm(h) for h in HESITA}: alerta(i, 'aviso', 'hesitação no começo', f'"{ws[0]["t"]}"')
            if norm(ws[-1]['t']) in {norm(h) for h in HESITA} and not re.search(r'[.?!]$', ws[-1]['t']): alerta(i, 'aviso', 'hesitação no fim', f'"{ws[-1]["t"]}"')
            tk = textos[-1].split()
            vistos = {}
            for j in range(len(tk) - 3):
                g = ' '.join(tk[j:j + 4])
                if g in vistos and j - vistos[g] >= 4: alerta(i, 'aviso', 'trecho repetido no pedaço', f'"{g}"'); break
                vistos.setdefault(g, j)
        else:
            alerta(i, 'aviso', 'pedaço sem palavras', f'{a:.2f}-{b:.2f} (só ar ou fala não transcrita)')
        if i and segs[i - 1]['fonte'] == k:
            pa = segs[i - 1]['q0'] + segs[i - 1]['n']
            if s['q0'] < pa: alerta(i, 'GRAVE', 'sobreposição com o pedaço anterior', f'{linha.segundos(pa - s["q0"], R):.2f} s repetidos')
        if i:
            g1 = textos[i - 1].split(); g2 = textos[i].split()
            ng = lambda g: {' '.join(g[j:j + 3]) for j in range(len(g) - 2)}
            com = ng(g1) & ng(g2)
            if com: alerta(i, 'aviso', 'repete o pedaço anterior (retake?)', '"' + sorted(com)[0] + '"')
    graves = [x for x in al if x['nivel'] == 'GRAVE']
    json.dump(dict(pedacos=len(segs), alertas=al), open(f'{out}/relatorio.json', 'w'), ensure_ascii=False, indent=1)
    md = [f'# Conferência da decupagem', '', f'{len(segs)} pedaços, {len(graves)} graves, {len(al) - len(graves)} avisos.', '']
    md += ['| # | na timeline | nível | o quê | detalhe |', '|---|---|---|---|---|']
    md += [f'| {x["pedaco"]} | {x["em"]:.2f} s | {x["nivel"]} | {x["tipo"]} | {x["detalhe"]} |' for x in al]
    md += ['', '## Texto de cada pedaço', ''] + [f'{i + 1}. {s["fonte"]} {linha.segundos(s["q0"], R):.2f}: {t}' for i, (s, t) in enumerate(zip(segs, textos))]
    open(f'{out}/relatorio.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    for x in al: print(f'{x["pedaco"]:3d} {x["em"]:7.2f}s {x["nivel"]:5s} {x["tipo"]}: {x["detalhe"]}')
    print(f'{len(segs)} pedaços, {len(graves)} graves, {len(al) - len(graves)} avisos -> {out}/relatorio.md')
    sys.exit(1 if graves else 0)

if __name__ == '__main__':
    main()
