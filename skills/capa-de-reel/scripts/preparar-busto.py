#!/usr/bin/env python3
"""Prepara o recorte da pessoa para o template da capa: posiciona a cabeça, centraliza e escurece a base
até a cor do painel, escondendo a legenda queimada do vídeo.

Uso: python3 -I preparar-busto.py --recorte RECORTE_QUADRO_INTEIRO.png --saida busto.png [--topo 260] [--legenda-y 1465] [--cor "#1f2633"]

- RECORTE: PNG 1080x1920 com fundo transparente, saída do recortar-pessoa.
- topo: linha do PNG de saída onde fica o topo da cabeça (260 deixa a cabeça a ~y 740 na capa).
- legenda-y: linha do quadro original onde começa a legenda queimada (olhar o quadro). Dali para baixo, tudo vira a cor do painel.
- cor: cor do painel de base do template (--texto do design do cliente).
Saída 1080x1363. Requer ImageMagick (magick).
"""
import argparse, re, subprocess, sys

ALTURA, FADE = 1363, 190


def mg(*args):
    r = subprocess.run(["magick", *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit("magick falhou: " + r.stderr[:300])
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--recorte", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--topo", type=int, default=260)
    ap.add_argument("--legenda-y", type=int, default=1465)
    ap.add_argument("--cor", default="#1f2633")
    a = ap.parse_args()

    total = mg(a.recorte, "-alpha", "extract", "-threshold", "30%", "-format", "%@", "info:")
    _, _, _, y_topo = map(int, re.match(r"(\d+)x(\d+)\+(\d+)\+(\d+)", total).groups())
    cab = mg(a.recorte, "-crop", f"1080x300+0+{y_topo}", "+repage", "-alpha", "extract", "-threshold", "30%", "-format", "%@", "info:")
    w, _, x, _ = map(int, re.match(r"(\d+)x(\d+)\+(\d+)\+(\d+)", cab).groups())
    dy = y_topo - a.topo            # linhas do quadro que saem pelo topo (negativo: sobe espaço vazio)
    dx = round(540 - (x + w / 2))   # desloca para centralizar a cabeça
    tmp = a.saida + ".tmp.png"

    # 1) recorta ALTURA linhas a partir de dy e desloca em dx
    if dy >= 0:
        mg(a.recorte, "-crop", f"1080x{ALTURA}+0+{dy}", "+repage", tmp)
    else:
        mg(a.recorte, "-background", "none", "-gravity", "north", "-splice", f"0x{-dy}", "-crop", f"1080x{ALTURA}+0+0", "+repage", tmp)
    if dx > 0:
        mg(tmp, "-background", "none", "-gravity", "west", "-splice", f"{dx}x0", "-crop", f"1080x{ALTURA}+0+0", "+repage", tmp)
    elif dx < 0:
        mg(tmp, "-background", "none", "-gravity", "east", "-splice", f"{-dx}x0", "-gravity", "west", "-crop", f"1080x{ALTURA}+{-dx}+0", "+repage", tmp)

    # 2) degradê de cor até o painel, sólido a partir da legenda queimada
    fim = max(0, min(ALTURA, a.legenda_y - 25 - dy))
    ini = max(0, fim - FADE)
    partes = []
    if ini > 0:
        partes += ["(", "-size", f"1080x{ini}", "xc:black", ")"]
    if fim - ini > 0:
        partes += ["(", "-size", f"1080x{fim - ini}", "gradient:black-white", ")"]
    if ALTURA - fim > 0:
        partes += ["(", "-size", f"1080x{ALTURA - fim}", "xc:white", ")"]
    mg(*partes, "-append", "-colorspace", "Gray", tmp + ".m.png")
    mg("-size", f"1080x{ALTURA}", f"xc:{a.cor}", tmp + ".m.png", "-alpha", "off", "-compose", "CopyOpacity", "-composite", tmp + ".g.png")
    mg(tmp, tmp + ".g.png", "-compose", "Atop", "-composite", a.saida)
    for s in ("", ".m.png", ".g.png"):
        subprocess.run(["rm", "-f", tmp + s])
    print(f"ok: {a.saida} (topo da cabeça no quadro: y {y_topo}, deslocamento {dy}, centralização {dx})")


if __name__ == "__main__":
    main()
