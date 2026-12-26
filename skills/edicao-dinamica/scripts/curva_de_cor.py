#!/usr/bin/env python3
"""Mede como a cor de vídeos publicados difere do bruto e gera uma curva por canal (filtro `curves` do ffmpeg).

Uso:
  python3 -I curva_de_cor.py --saida D \
      --par a3918 BRUTO_1.MP4 PUBLICADO_1.mp4 --par a3919 BRUTO_2.MP4 PUBLICADO_2.mp4 \
      [--giro transpose=1] [--usar a3918,a3919]

Cada --par é um bruto e o mesmo vídeo já editado e publicado, da MESMA gravação (mesma luz, mesma roupa). O script extrai quadros
(um a cada 9 s do bruto e um a cada 5 s do publicado, em 270x480, sem gravar nada em disco), compara a distribuição de cada canal RGB
e grava D/curvas.txt com o filtro. Aplique no master com `cortar_pausas.py master --curva D/curvas.txt`.

O look de uma pessoa muda com o tempo: escolha com --usar o grupo de vídeos que ela aponta como referência.
Confira SEMPRE a imagem: aplique a curva num quadro e compare ao lado de um quadro publicado.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

FRAME = 270 * 480 * 3
PONTOS = [0.5, 2, 5, 10, 20, 35, 50, 65, 80, 90, 95, 98, 99.5]
XS = list(range(0, 256, 16)) + [255]


def quadros(video, giro, passo, ss):
    vf = (giro + "," if giro else "") + "scale=270:480:flags=area,fps=1/%d" % passo
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", video, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    if r.returncode or not r.stdout:
        sys.exit("não consegui extrair quadros de %s: %s" % (video, r.stderr.decode()[-300:]))
    return r.stdout


def hist(data):
    h = [[0] * 256 for _ in range(3)]
    for f in range(len(data) // FRAME):
        seg = data[f * FRAME:(f + 1) * FRAME]
        for c in range(3):
            for v in seg[c::3]:
                h[c][v] += 1
    return h, len(data) // FRAME


def sat(data):
    s = n = 0
    for f in range(len(data) // FRAME):
        seg = data[f * FRAME:(f + 1) * FRAME]
        for i in range(0, len(seg) - 2, 21):
            r, g, b = seg[i], seg[i + 1], seg[i + 2]
            m = max(r, g, b)
            if m > 20:
                s += (m - min(r, g, b)) / m
                n += 1
    return s / max(1, n)


def percentis(h):
    tot = sum(h)
    alvo = [p / 100 * tot for p in PONTOS]
    out, acc, i = [], 0, 0
    for v in range(256):
        acc += h[v]
        while i < len(alvo) and acc >= alvo[i]:
            out.append(v)
            i += 1
    while len(out) < len(alvo):
        out.append(255)
    return out


def interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0] * x / xs[0] if xs[0] else ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            t = (x - xs[i - 1]) / (xs[i] - xs[i - 1]) if xs[i] != xs[i - 1] else 0
            return ys[i - 1] + t * (ys[i] - ys[i - 1])
    return ys[-1] + (x - xs[-1]) * (255 - ys[-1]) / max(1, 255 - xs[-1])


def curva(lista):
    pts, ult = [], -1
    for x, y in zip(XS, lista):
        y = max(0, min(255, y))
        if y <= ult:
            y = ult + 0.5
        ult = y
        pts.append("%.4f/%.4f" % (x / 255, min(1.0, y / 255)))
    return " ".join(pts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--par", nargs=3, action="append", metavar=("NOME", "BRUTO", "PUBLICADO"), required=True)
    ap.add_argument("--giro", default="")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--usar", default="")
    a = ap.parse_args()
    D = Path(a.saida)
    D.mkdir(parents=True, exist_ok=True)
    mapas = {}
    for nome, bruto, pub in a.par:
        raw = quadros(bruto, a.giro, 9, 14)
        fin = quadros(pub, "", 5, 3)
        hr, nr = hist(raw)
        hf, nf = hist(fin)
        mapas[nome] = [[interp(percentis(hr[c]), percentis(hf[c]), x) for x in XS] for c in range(3)]
        print("%s: %d quadros do bruto, %d do publicado | saturação %.3f -> %.3f" % (nome, nr, nf, sat(raw), sat(fin)))
    usar = [n for n in a.usar.split(",") if n] or list(mapas)
    media = [[sum(mapas[n][c][i] for n in usar) / len(usar) for i in range(len(XS))] for c in range(3)]
    print("\nsaída (R,G,B) para entrada 32, 96, 160 e 224, por par e na média usada (%s):" % ",".join(usar))
    for n in list(mapas) + ["MÉDIA"]:
        m = media if n == "MÉDIA" else mapas[n]
        print("  %-6s" % n, {x: tuple(round(m[c][XS.index(x)]) for c in range(3)) for x in (32, 96, 160, 224)})
    if len(usar) > 1:
        dif = [max(abs(mapas[usar[0]][c][i] - mapas[usar[1]][c][i]) for i in range(len(XS))) for c in range(3)]
        print("diferença máxima entre os dois primeiros pares usados:", [round(x, 1) for x in dif], "(valores altos: as referências não têm o mesmo look)")
    filtro = "curves=r='%s':g='%s':b='%s'" % tuple(curva(media[c]) for c in range(3))
    (D / "curvas.txt").write_text(filtro, encoding="utf-8")
    json.dump({"xs": XS, "media": media, "pares": mapas}, open(D / "mapas.json", "w"))
    print("\nfiltro gravado em %s" % (D / "curvas.txt"))


if __name__ == "__main__":
    main()
