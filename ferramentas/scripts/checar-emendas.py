#!/usr/bin/python3
"""Confere emendas de um vídeo montado: piscada, corte colado, quadro repetido e pulo.

Uso:
  checar-emendas.py video.mp4 [--cortes cortes.txt] [--saida pasta] [--de 10.5 --ate 20]

  --cortes   arquivo com um tempo por linha (segundos ou 'f123' em quadros) dos cortes
             que a montagem PLANEJOU. Corte achado que não está na lista vira alerta
             "corte não planejado"; corte planejado que não aparece vira "corte sumido".
  --saida    pasta do relatório (padrão: <video>-emendas/). Grava relatorio.json,
             relatorio.md e uma folha PNG com os quadros em volta de cada alerta.

O que acha:
  piscada            dois cortes a 1-3 quadros um do outro
  corte colado       dois cortes a 4-8 quadros (plano curto demais para ser intenção)
  quadro repetido    quadro idêntico ao anterior no meio de imagem em movimento
                     (queda de quadro de concat por cópia)
  pulo               salto pequeno de enquadramento no mesmo plano (b-roll que sai
                     um quadro tarde, emenda de take com a pessoa mexendo)
Não substitui olhar a folha: é um alarme. Roda em ~1x o tempo real a 540p.
"""
import argparse, json, os, subprocess, sys
import numpy as np

FF = 'ffmpeg'; FP = 'ffprobe'
W, H = 96, 170  # análise em miniatura, cinza


def fps_de(v):
    r = subprocess.run([FP, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate',
                        '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.strip()
    a, b = r.split('/'); return float(a) / float(b)


def ler_quadros(v, de=None, ate=None):
    cmd = [FF, '-v', 'error']
    if de: cmd += ['-ss', str(de)]
    cmd += ['-i', v]
    if ate: cmd += ['-t', str(ate - (de or 0))]
    cmd += ['-an', '-vf', f'scale={W}:{H}:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-']
    b = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, H, W).astype(np.float32)


def ler_cortes(p, fps):
    out = []
    for l in open(p):
        l = l.split('#')[0].strip()
        if not l: continue
        out.append(int(l[1:]) if l.startswith('f') else round(float(l) * fps))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--cortes'); ap.add_argument('--saida')
    ap.add_argument('--de', type=float); ap.add_argument('--ate', type=float)
    ap.add_argument('--sens', type=float, default=1.0, help='sensibilidade (maior acha mais)')
    a = ap.parse_args()
    fps = fps_de(a.video); off = round((a.de or 0) * fps)
    q = ler_quadros(a.video, a.de, a.ate)
    n = len(q)
    if n < 3: sys.exit('vídeo curto demais')
    d = np.zeros(n); d[1:] = np.abs(q[1:] - q[:-1]).mean((1, 2))
    base = np.median(d[1:]) + 1e-3
    # corte: diferença muito acima do movimento local (janela de 1 s)
    k = max(3, int(fps))
    loc = np.array([np.median(d[max(1, i - k):i + k + 1]) for i in range(n)]) + 1e-3
    corte_lim = max(12.0, 6 * base) / a.sens
    cortes = [i for i in range(1, n) if d[i] > corte_lim and d[i] > 4 * loc[i]]
    alertas = []
    def al(tipo, i, txt):
        alertas.append(dict(tipo=tipo, quadro=i + off, tempo=round((i + off) / fps, 3), detalhe=txt))
    # agrupa cortes em quadros seguidos: 3 ou mais = animação/transição rápida, não emenda
    grupos = []
    for c in cortes:
        if grupos and c - grupos[-1][-1] <= 1: grupos[-1].append(c)
        else: grupos.append([c])
    for g in grupos:
        if len(g) >= 3: al('animação rápida', g[0], f'{len(g)} quadros seguidos mudando (transição? conferir na folha)')
    for g1, g2 in zip(grupos, grupos[1:]):
        x, y = g1[-1], g2[0]; gap = y - x
        if len(g1) >= 3 or len(g2) >= 3: continue
        if gap <= 3 or (len(g1) == 2 and gap <= 2):
            volta = np.abs(q[min(y, n - 1)] - q[max(0, g1[0] - 1)]).mean() < corte_lim
            al('piscada', g1[0], f'{y - g1[0]} quadro(s) entre cortes' + (', volta ao mesmo plano (A-B-A)' if volta else ''))
        elif gap <= 8:
            al('corte colado', x, f'plano de {gap} quadros')
    for g in grupos:
        if len(g) == 2: al('piscada', g[0], '1 quadro solto entre dois cortes')
    mov = loc > 2.0  # trechos com movimento
    for i in range(1, n - 1):
        if d[i] < 0.05 and mov[i] and d[i + 1] > 2 * loc[i]:
            al('quadro repetido', i, 'quadro igual ao anterior e salto depois')
    for i in range(2, n - 1):
        if i in cortes: continue
        isolado = d[i] > 2.0 * max(d[i - 1], d[i + 1])  # pico de 1 quadro; vários seguidos = movimento real
        if isolado and d[i] > 3.0 * loc[i] / a.sens and d[i] > 3 * base / a.sens and d[i] < corte_lim:
            al('pulo', i, f'salto {d[i]:.1f} contra movimento local {loc[i]:.1f}')
    if a.cortes:
        plan = [c - off for c in ler_cortes(a.cortes, fps)]
        plan = [c for c in plan if 0 < c < n]
        for c in cortes:
            if not any(abs(c - p) <= 1 for p in plan): al('corte não planejado', c, 'corte que não está na lista')
        for p in plan:
            if not any(abs(c - p) <= 1 for c in cortes) and d[p] < 4 * loc[p]:
                al('corte sumido', p, 'corte planejado sem troca de imagem (ok se for mesmo plano)')
    alertas.sort(key=lambda x: x['quadro'])
    # 3+ cortes colados em sequência = montagem rápida de propósito (fotos a cada 5 quadros)
    junt = []
    for x in alertas:
        u = junt[-1] if junt else None
        if u and x['tipo'] == 'corte colado' and u['tipo'] in ('corte colado', 'sequência rápida') and x['quadro'] - u.get('_fim', u['quadro']) <= 10:
            u['tipo'] = 'sequência rápida'; u['_n'] = u.get('_n', 1) + 1; u['_fim'] = x['quadro']
            u['detalhe'] = f"{u['_n']} planos curtos até {x['tempo']:.2f}s (intencional? conferir)"
        else: junt.append(x)
    for x in junt: x.pop('_n', None); x.pop('_fim', None)
    alertas = junt
    out = a.saida or os.path.splitext(a.video)[0] + '-emendas'
    os.makedirs(out, exist_ok=True)
    rel = dict(video=a.video, fps=round(fps, 5), quadros=n, cortes=[c + off for c in cortes], alertas=alertas)
    json.dump(rel, open(f'{out}/relatorio.json', 'w'), ensure_ascii=False, indent=1)
    with open(f'{out}/relatorio.md', 'w') as f:
        f.write(f'# Emendas: {os.path.basename(a.video)}\n\n{len(cortes)} cortes, {len(alertas)} alertas.\n\n')
        f.write('| Tempo | Quadro | Tipo | Detalhe |\n|---|---|---|---|\n')
        for x in alertas: f.write(f"| {x['tempo']:.3f} | {x['quadro']} | {x['tipo']} | {x['detalhe']} |\n")
    if alertas:
        folha(a.video, fps, alertas[:40], f'{out}/folha.png')
    print(f'{len(cortes)} cortes, {len(alertas)} alertas -> {out}/relatorio.md')
    for x in alertas[:30]: print(f"  {x['tempo']:8.3f}s  q{x['quadro']:<6} {x['tipo']:<20} {x['detalhe']}")
    return 1 if any(x['tipo'] in ('piscada', 'quadro repetido') for x in alertas) else 0  # 1 = tem alerta grave


def folha(v, fps, alertas, png):
    """Uma linha por alerta: 3 quadros antes, o quadro, 3 depois, com número do quadro."""
    from PIL import Image, ImageDraw
    tw, th = 120, 213; rows = []
    for x in alertas:
        i0 = max(0, x['quadro'] - 3)
        b = subprocess.run([FF, '-v', 'error', '-ss', f'{i0 / fps:.5f}', '-i', v, '-frames:v', '7', '-an',
                            '-vf', f'scale={tw}:{th}', '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'],
                           capture_output=True).stdout
        fr = np.frombuffer(b, np.uint8)[: (len(b) // (tw * th * 3)) * tw * th * 3].reshape(-1, th, tw, 3)
        row = Image.new('RGB', (tw * 7 + 260, th + 4), (20, 20, 20)); dr = ImageDraw.Draw(row)
        dr.text((6, 6), f"{x['tempo']:.3f}s", fill=(255, 255, 255)); dr.text((6, 24), x['tipo'], fill=(255, 200, 80))
        dr.text((6, 42), x['detalhe'][:38], fill=(200, 200, 200))
        for k, f in enumerate(fr):
            row.paste(Image.fromarray(f), (260 + k * tw, 2))
            dr.text((262 + k * tw, 4), f'q{i0 + k}', fill=(255, 80, 80) if i0 + k == x['quadro'] else (255, 255, 255))
        rows.append(row)
    im = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)))
    y = 0
    for r in rows: im.paste(r, (0, y)); y += r.height
    im.save(png)


if __name__ == '__main__':
    sys.exit(main())
