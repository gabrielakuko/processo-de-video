#!/usr/bin/env python3
"""Checagem automática de legendas candidatas de Reel. Não mede desempenho. Só mede o que dá para medir antes de publicar.

Uso: python3 -I checar-legenda.py candidatas.json
candidatas.json: {"nome do vídeo": {"palavras_chave": ["programa de parceiros", ...], "candidatas": {"A": "texto", "B": "texto"}}}

Mostra por candidata: caracteres, palavras, tamanho do gancho (1ª frase), 1ª linha, hashtags, parágrafos, palavras por frase,
palavras-chave dentro dos 125 primeiros caracteres (a legenda aparece cortada depois das primeiras linhas, e o corte exato não foi
confirmado pelo Instagram) e termos que a marca manda evitar (percentual, promessa, travessão, vocabulário de IA).
"""
import json, re, sys, unicodedata

PROIBIDOS = [r"%", r"garant", r"o melhor", r"sem erro", r"—", r"–", r"economi[az]", r"aumente", r"dobre", r"revolucion",
             r"alavanc", r"robust", r"potencializ", r"jornada", r"ecossistema"]


def main():
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    for video, dados in d.items():
        print(f"\n== {video}")
        print(f"{'':2}{'car':>5}{'pal':>5}{'gancho':>8}{'1ªlinha':>9}{'#tags':>6}{'par.':>5}{'pal/fr':>7}  palavras-chave nos 125 primeiros     proibidos")
        for nome, t in dados["candidatas"].items():
            corpo = re.sub(r"#\w+", "", t).strip()
            tags = len(re.findall(r"#\w+", t))
            primeira = corpo.split("\n")[0]
            gancho = re.split(r"(?<=[.?!])\s", corpo)[0]
            frases = [f for f in re.split(r"(?<=[.?!])\s+|\n+", corpo) if f.strip()]
            pf = sum(len(f.split()) for f in frases) / len(frases)
            previa = unicodedata.normalize("NFC", corpo[:125]).lower()
            kws = [w for w in dados.get("palavras_chave", []) if w.lower() in previa]
            prb = [p for p in PROIBIDOS if re.search(p, t.lower())]
            print(f"{nome:2}{len(t):5}{len(corpo.split()):5}{len(gancho):8}{len(primeira):9}{tags:6}{corpo.count(chr(10) * 2) + 1:5}{pf:7.1f}  {','.join(kws) or '-':<36}{','.join(prb) or '-'}")


if __name__ == "__main__":
    main()
