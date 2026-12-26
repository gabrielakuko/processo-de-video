#!/usr/bin/env python3
"""Prévia de duração de locução em português.

Uso:
  python3 tempo.py ROTEIRO.md          # arquivo
  python3 tempo.py - < texto.txt       # entrada padrão
  python3 tempo.py ROTEIRO.md --tudo   # trata todo texto solto como fala
  python3 tempo.py ROTEIRO.md --alvo 45 --json

Só biblioteca padrão. Calibração: 120 / 145 / 170 palavras por minuto, a mesma
da calculadora da Dumela (https://dumela.tv/tools/tempo-de-locucao/).
"""
import argparse
import json
import re
import sys

RITMOS = (("lento", 120), ("normal", 145), ("rápido", 170))
TEMPO = re.compile(r"\[\s*(\d+)\s*[–—-]\s*(\d+)\s*s?\s*\]")
PREFIXO_FALA = re.compile(
    r"^(?:fala|loca[cç][aã]o|vo|narra[cç][aã]o|narrador|off)\s*(?:\([^)]*\))?\s*:\s*(.*)$", re.I)
CABECALHO_FALA = re.compile(r"(🎙|fala|loca[cç][aã]o|\bvo\b|narra[cç][aã]o|narrador)", re.I)
NAO_FALA = re.compile(
    r"^(?:visual|cena|texto em tela|sfx|m[úu]sica|trilha|b-?roll|legenda|dura[cç][aã]o|"
    r"status|voz|voc[êe]|perfil|evento|observa[cç][aã]o|nota|[úu]ltima nota)\b[^:]*:", re.I)
MARCA_EDITORIAL = re.compile(r"[\(\[]\s*(?:pausa|respira\w*|off|beat|sil[êe]ncio|risos?)\s*[\)\]]", re.I)
GRUPO_COLCHETE = re.compile(r"\[[^\]]*\]")
COMENTARIO = re.compile(r"<!--.*?-->", re.S)
PALAVRA = re.compile(r"[\wÀ-ÿ]+(?:[-'’][\wÀ-ÿ]+)*")


def limpar(texto):
    """Remove marcações e devolve (texto falado, pausas explícitas)."""
    texto = COMENTARIO.sub(" ", texto)
    pausas = len(re.findall(r"[\(\[]\s*(?:pausa|respira\w*|beat|sil[êe]ncio)\s*[\)\]]", texto, re.I))
    texto = MARCA_EDITORIAL.sub(" ", texto)
    texto = GRUPO_COLCHETE.sub(" ", texto)
    texto = re.sub(r"[*_`\"“”]", "", texto)
    return re.sub(r"\s+", " ", texto).strip(), pausas


def segundos(palavras, wpm):
    return palavras / wpm * 60


def fmt(s):
    s = int(round(s))
    return "%ds" % s if s < 60 else "%d:%02d" % divmod(s, 60)


def situacao(palavras, alocado):
    rapido, lento = segundos(palavras, 170), segundos(palavras, 120)
    if palavras == 0:
        return "Sem locução"
    if rapido > alocado:
        return "Estourado"
    if lento < alocado * 0.85:
        return "Sobra tempo"
    return "Compatível"


def titulo_limpo(t):
    t = TEMPO.sub("", COMENTARIO.sub("", t)).replace("*", "").strip(" #")
    partes = [p.strip() for p in re.split(r"\s+[—–]\s+", t) if p.strip()]
    return ": ".join(partes[:2])


def ler_blocos(linhas):
    blocos, atual, fala_citada = [], None, False

    def novo(titulo, ini=None, fim=None):
        b = {"titulo": titulo, "ini": ini, "fim": fim, "fala": [], "solto": []}
        blocos.append(b)
        return b

    atual = novo("(início)")
    for bruto in linhas:
        linha = bruto.strip()
        if not linha or linha == "---" or linha.startswith("|"):
            fala_citada = False
            continue
        titulo = linha.lstrip("> ").lstrip("#").strip() if linha.lstrip("> ").startswith("#") else None
        m = TEMPO.search(linha)
        if linha.startswith("#") and (m or not linha.lstrip("#").strip().lower().startswith("roteiro")):
            nome = titulo_limpo(linha.lstrip("#"))
            atual = novo(nome or "(sem título)", int(m.group(1)) if m else None, int(m.group(2)) if m else None)
            fala_citada = False
            continue
        if m and not linha.startswith(">"):
            atual = novo(titulo_limpo(linha)[:40] or "(bloco)", int(m.group(1)), int(m.group(2)))
            resto = TEMPO.sub("", linha).strip()
            if resto:
                atual["solto"].append(resto)
            fala_citada = False
            continue
        if linha.startswith(">"):
            conteudo = linha.lstrip(">").strip()
            if conteudo.startswith("#") or (not fala_citada and CABECALHO_FALA.search(conteudo)
                                           and len(conteudo.split()) <= 6):
                fala_citada = bool(CABECALHO_FALA.search(conteudo))
                continue
            if fala_citada:
                atual["fala"].append(conteudo)
            continue
        fala_citada = False
        sem_marca = re.sub(r"^[\s\-*•]+", "", linha).replace("**", "")
        p = PREFIXO_FALA.match(sem_marca)
        if p:
            atual["fala"].append(p.group(1))
        elif titulo is None and not NAO_FALA.match(sem_marca) and not re.fullmatch(r"\[[^\]]*\]", linha) \
                and not linha.startswith("<!--") and not re.match(r"^\w+\s*:\s*\S", linha[:30] if ":" in linha[:30] else ""):
            atual["solto"].append(linha)
    return blocos


def analisar(texto, tudo=False, alvo=None):
    frontmatter = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if frontmatter:
        m = re.search(r"^duracao_alvo_s:\s*(\d+)", frontmatter.group(1), re.M)
        if m and alvo is None:
            alvo = int(m.group(1))
        texto = texto[frontmatter.end():]
    blocos = ler_blocos(texto.splitlines())
    ha_fala_marcada = any(b["fala"] for b in blocos)
    usar_solto = tudo or not ha_fala_marcada
    saida, pausas_total, todas = [], 0, []
    for b in blocos:
        partes = b["fala"] + (b["solto"] if usar_solto else [])
        limpo, pausas = limpar(" ".join(partes))
        palavras = PALAVRA.findall(limpo)
        pausas_total += pausas
        todas.extend(palavras)
        if not palavras and b["ini"] is None:
            continue
        alocado = (b["fim"] - b["ini"]) if b["ini"] is not None else None
        saida.append({
            "bloco": b["titulo"], "alocado_s": alocado, "palavras": len(palavras),
            "lento_s": round(segundos(len(palavras), 120), 1),
            "normal_s": round(segundos(len(palavras), 145), 1),
            "rapido_s": round(segundos(len(palavras), 170), 1),
            "situacao": situacao(len(palavras), alocado) if alocado else None,
        })
    n = len(todas)
    texto_total, _ = limpar(" ".join(" ".join(b["fala"] + (b["solto"] if usar_solto else [])) for b in blocos))
    frases = max(1, len(re.findall(r"[.!?…]+", texto_total))) if n else 0
    alocado_total = sum(s["alocado_s"] for s in saida if s["alocado_s"]) or None
    total = {
        "palavras": n, "lento_s": round(segundos(n, 120), 1), "normal_s": round(segundos(n, 145), 1),
        "rapido_s": round(segundos(n, 170), 1), "alocado_s": alocado_total, "alvo_s": alvo,
        "situacao_alocado": situacao(n, alocado_total) if alocado_total else None,
        "situacao_alvo": situacao(n, alvo) if alvo else None,
    }
    diag = {
        "caracteres": len(texto_total),
        "palavras_longas_8+": sum(1 for p in todas if len(p) >= 8),
        "numeros": sum(1 for p in todas if any(c.isdigit() for c in p)),
        "siglas": sum(1 for p in todas if p.isalpha() and p.isupper() and len(p) >= 2),
        "frases": frases,
        "media_palavras_por_frase": round(n / frases, 1) if frases else 0,
        "pausas_explicitas": pausas_total,
    }
    return {"modo": "tudo" if usar_solto else "fala marcada", "blocos": saida, "total": total, "diagnostico": diag}


def imprimir(r):
    print("Prévia de duração da locução (modo: %s)\n" % r["modo"])
    cab = "%-34s %8s %9s  %-22s %s" % ("Bloco", "Alocado", "Palavras", "Rápido–Lento (normal)", "Situação")
    print(cab)
    print("-" * len(cab))
    for b in r["blocos"]:
        faixa = "%s–%s (%s)" % (fmt(b["rapido_s"]), fmt(b["lento_s"]), fmt(b["normal_s"]))
        aloc = fmt(b["alocado_s"]) if b["alocado_s"] else "-"
        print("%-34s %8s %9d  %-22s %s" % (b["bloco"][:34], aloc, b["palavras"], faixa, b["situacao"] or ""))
    t = r["total"]
    print("-" * len(cab))
    faixa = "%s–%s (%s)" % (fmt(t["rapido_s"]), fmt(t["lento_s"]), fmt(t["normal_s"]))
    print("%-34s %8s %9d  %-22s %s" % ("Total", fmt(t["alocado_s"]) if t["alocado_s"] else "-", t["palavras"], faixa,
                                        t["situacao_alocado"] or ""))
    if t["alvo_s"]:
        print("\nAlvo de %s: %s" % (fmt(t["alvo_s"]), t["situacao_alvo"]))
    d = r["diagnostico"]
    print("\nDiagnóstico: %d caracteres, %d palavras longas (8+), %d números, %d siglas, %d frases "
          "(%.1f palavras por frase), %d pausas explícitas." % (
              d["caracteres"], d["palavras_longas_8+"], d["numeros"], d["siglas"], d["frases"],
              d["media_palavras_por_frase"], d["pausas_explicitas"]))
    print("Estimativa por contagem de palavras: número, sigla e nome próprio puxam o tempo para o lado lento.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo", help="caminho do roteiro, ou - para a entrada padrão")
    ap.add_argument("--tudo", action="store_true", help="conta todo texto solto como fala")
    ap.add_argument("--alvo", type=int, help="duração alvo em segundos")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    a = ap.parse_args()
    texto = sys.stdin.read() if a.arquivo == "-" else open(a.arquivo, encoding="utf-8").read()
    r = analisar(texto, tudo=a.tudo, alvo=a.alvo)
    print(json.dumps(r, ensure_ascii=False, indent=2)) if a.json else imprimir(r)


if __name__ == "__main__":
    main()
