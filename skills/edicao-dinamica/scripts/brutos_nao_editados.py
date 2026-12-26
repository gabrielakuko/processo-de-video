#!/usr/bin/env python3
"""Descobre quais brutos ainda não viraram vídeo, comparando a fala deles com a fala dos vídeos finalizados.

Uso:
  python3 -I brutos_nao_editados.py --brutos PASTA_BRUTOS --finalizados PASTA_FINAL [--finalizados OUTRA ...] [--n 4]

Cada PASTA tem uma subpasta por vídeo com um `transcript.json` do `npx hyperframes transcribe` (lista de palavras com start/end).
Para gerar: extraia o áudio (ffmpeg -vn -ac 1 -ar 16000) e transcreva com `--model small --language pt`.

Compara sequências de N palavras (padrão 4) depois de tirar acentos e pontuação. Para cada bruto mostra a porcentagem que aparece em
algum finalizado, o vídeo que mais coincide, a cobertura por janela de 20 s e os trechos sem uso. Brutos com ~2% ou menos de coincidência
são candidatos a "não editado". Limites: a Whisper `small` erra palavras, o corpus pode estar incompleto (falta vídeo publicado fora das
pastas) e o projeto do Premiere pode ter sequências nunca exportadas. Confirme com o responsável antes de afirmar.
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def palavras(path):
    d = json.load(open(path, encoding="utf-8"))
    w = d if isinstance(d, list) else d.get("words", [])
    return [(norm(x["text"]), float(x["start"]), float(x["end"]), x["text"].strip()) for x in w if norm(x["text"])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brutos", required=True)
    ap.add_argument("--finalizados", action="append", required=True)
    ap.add_argument("--n", type=int, default=4)
    a = ap.parse_args()
    N, JAN = a.n, 20.0
    corpus = {}
    for pasta in a.finalizados:
        for t in sorted(Path(pasta).glob("*/transcript.json")):
            corpus[t.parent.name] = {tuple(w[0] for w in ws[i:i + N]) for ws in [palavras(t)] for i in range(len(ws) - N + 1)}
    print("%d vídeos finalizados no corpus" % len(corpus))
    for t in sorted(Path(a.brutos).glob("*/transcript.json")):
        ws = palavras(t)
        sh = [tuple(w[0] for w in ws[i:i + N]) for i in range(len(ws) - N + 1)]
        if not sh:
            print("\n== %s: sem fala" % t.parent.name)
            continue
        marca, usados = [None] * len(sh), {}
        for i, s in enumerate(sh):
            for vid, conj in corpus.items():
                if s in conj:
                    usados[vid] = usados.get(vid, 0) + 1
                    marca[i] = marca[i] or vid
        cob = sum(1 for m in marca if m)
        print("\n== %s: %d palavras, %.0f s de fala, %.0f%% das sequências de %d palavras aparecem em algum finalizado"
              % (t.parent.name, len(ws), ws[-1][2], 100 * cob / len(sh), N))
        for vid, c in sorted(usados.items(), key=lambda kv: -kv[1])[:3]:
            print("   %s: %d sequências" % (vid, c))
        linhas, j = [], 0.0
        while j < ws[-1][2]:
            idx = [i for i, w in enumerate(ws[:len(sh)]) if j <= w[1] < j + JAN]
            if idx:
                linhas.append("%3.0f-%3.0f s: %3.0f%%" % (j, min(j + JAN, ws[-1][2]), 100 * sum(1 for i in idx if marca[i]) / len(idx)))
            j += JAN
        print("   " + " | ".join(linhas))
        cob_p = [False] * len(ws)
        for i, m in enumerate(marca):
            if m:
                for k in range(i, i + N):
                    cob_p[k] = True
        i = 0
        while i < len(ws):
            if not cob_p[i]:
                j = i
                while j < len(ws) and not cob_p[j]:
                    j += 1
                if j - i >= 12:
                    print("   sem uso %5.1f-%5.1f s (%d palavras): %s" % (ws[i][1], ws[j - 1][2], j - i, " ".join(w[3] for w in ws[i:j])[:170]))
                i = j
            else:
                i += 1


if __name__ == "__main__":
    main()
