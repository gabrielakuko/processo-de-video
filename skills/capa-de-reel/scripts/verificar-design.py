#!/usr/bin/env python3
"""Portão da skill capa-de-reel: confere se o cliente tem arquivos de design antes de gerar qualquer capa.

Uso: python3 -I verificar-design.py PASTA_DO_CLIENTE
Saída 0: imprime JSON com os caminhos achados. Saída 1: imprime o que falta. Não escreve nada.
Exige pelo menos um arquivo de design (DESIGN.md, tokens.json ou tokens.css) e um logo (png, svg ou webp com "logo" no nome).
"""
import json, os, sys

PULAR = {"node_modules", ".git", "dist", ".next", ".wrangler", ".vinext", ".sites-runtime"}
MAX_NIVEL = 6


def varrer(raiz):
    achou = {"design": [], "tokens": [], "logo": []}
    base = raiz.rstrip(os.sep).count(os.sep)
    for pasta, dirs, arqs in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in PULAR and not d.startswith(".")]
        if pasta.count(os.sep) - base >= MAX_NIVEL:
            dirs[:] = []
        for a in arqs:
            n = a.lower()
            p = os.path.join(pasta, a)
            if n == "design.md":
                achou["design"].append(p)
            elif n in ("tokens.json", "tokens.css"):
                achou["tokens"].append(p)
            elif "logo" in n and n.endswith((".png", ".svg", ".webp")):
                achou["logo"].append(p)
    return achou


def main():
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        print("uso: verificar-design.py PASTA_DO_CLIENTE")
        sys.exit(2)
    r = varrer(sys.argv[1])
    falta = []
    if not (r["design"] or r["tokens"]):
        falta.append("arquivo de design (DESIGN.md, tokens.json ou tokens.css)")
    if not r["logo"]:
        falta.append("logo (png, svg ou webp com 'logo' no nome)")
    if falta:
        print("BLOQUEADO. Faltando: " + "; ".join(falta))
        print(f"Procurado em {sys.argv[1]} até {MAX_NIVEL} níveis. Não gerar capa.")
        sys.exit(1)
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
