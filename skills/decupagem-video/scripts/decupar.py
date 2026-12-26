#!/usr/bin/env python3
"""Decupagem técnica de um vídeo pronto, só com ffmpeg/ffprobe e hyperframes (sem instalar nada).

Uso:
  python3 decupar.py VIDEO --saida PASTA [--lingua pt] [--glossario ARQ] [--sem-ocr]
                     [--modelo small|medium|large-v3] [--max-palavras 7] [--minusculas] [--sem-pontuacao] [--retranscrever]

Gera em PASTA: decupagem.md, cortes.json, transcript.json, legendas_transcricao.srt,
ocr_legendas.json (legenda fixa lida por OCR, só para tempo e estilo de quebra).
"""
import argparse, difflib, json, os, re, subprocess, sys
from pathlib import Path


def run(cmd, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)


def ficha(video):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate",
             "-of", "json", str(video)])
    d = json.loads(r.stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), {})
    num, den = v["r_frame_rate"].split("/")
    return {"duracao": float(d["format"]["duration"]), "tamanho_mb": round(int(d["format"]["size"]) / 1e6, 1),
            "largura": v["width"], "altura": v["height"], "fps": round(int(num) / int(den), 2),
            "codec_video": v["codec_name"], "codec_audio": a.get("codec_name", "-"),
            "sample_rate": a.get("sample_rate", "-")}


def notas_scdet(video):
    """Nota de mudança de cena por quadro (scdet). Lista de (tempo, nota)."""
    r = run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf",
             "scdet=t=10,metadata=print:key=lavfi.scd.score:file=-", "-an", "-f", "null", "-"])
    notas, t = [], None
    for linha in r.stdout.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", linha)
        if m:
            t = float(m.group(1))
        m = re.search(r"lavfi\.scd\.score=([0-9.]+)", linha)
        if m and t is not None:
            notas.append((t, float(m.group(1))))
    return notas


def classificar_cortes(notas, pico=6.0, atividade=1.0, folga=0.15, min_gradual=5):
    """Agrupa quadros com nota alta. Pico isolado = corte seco; rajada = efeito/troca de enquadramento;
    janela longa de notas médias sem pico = transição gradual (a confirmar olhando os quadros)."""
    ativos = [(t, s) for t, s in notas if s >= atividade]
    grupos, atual = [], []
    for t, s in ativos:
        if atual and t - atual[-1][0] > folga:
            grupos.append(atual); atual = []
        atual.append((t, s))
    if atual:
        grupos.append(atual)
    cortes = []
    for g in grupos:
        pk = max(s for _, s in g)
        n = len(g)
        if pk >= pico and n <= 2:
            tipo = "corte seco"
        elif pk >= pico:
            tipo = "rajada (efeito ou troca de enquadramento)"
        elif n >= min_gradual:
            tipo = "transição gradual (confirmar nos quadros)"
        else:
            continue
        cortes.append({"inicio": round(g[0][0], 3), "fim": round(g[-1][0], 3), "quadros": n,
                       "pico": round(pk, 1), "tipo": tipo})
    return cortes


def medidas_ffmpeg(video):
    out = {}
    r = run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", "blackdetect=d=0.05:pix_th=0.12",
             "-an", "-f", "null", "-"])
    out["preto"] = [(float(a), float(b)) for a, b in
                    re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", r.stderr)]
    r = run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", "freezedetect=n=-50dB:d=1",
             "-an", "-f", "null", "-"])
    out["congelado"] = [float(x) for x in re.findall(r"freeze_start: ([0-9.]+)", r.stderr)]
    r = run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "silencedetect=noise=-35dB:d=0.3",
             "-vn", "-f", "null", "-"])
    ini = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
    fim = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    out["pausas"] = list(zip(ini, fim))
    r = run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"])
    fim_txt = r.stderr[r.stderr.rfind("Summary:"):]
    pega = lambda rot: (re.search(rot + r":\s+(-?[0-9.]+)", fim_txt) or [None, None])[1]
    out["loudness"] = {"I_lufs": pega("I"), "LRA_lu": pega("LRA"), "pico_dbfs": pega("Peak")}
    return out


def transcrever(video, pasta, lingua, refazer, modelo="small"):
    alvo = pasta / "transcript.json"
    if alvo.exists() and not refazer:
        return json.load(open(alvo, encoding="utf-8"))
    if modelo == "large-v3":
        import os
        gb = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") / 1e9
        if gb < 12:
            print(f"aviso: large-v3 usa cerca de 4 GB de RAM e esta maquina tem {gb:.0f} GB. Feche outros apps.", file=sys.stderr)
    wav = pasta / "audio.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    r = run(["npx", "-y", "hyperframes", "transcribe", "audio.wav", "--model", modelo,
             "--language", lingua], cwd=str(pasta))
    if not alvo.exists():
        sys.exit("transcrição falhou:\n" + r.stdout[-500:] + r.stderr[-500:])
    return json.load(open(alvo, encoding="utf-8"))


def palavras(transcript, glossario):
    w = transcript if isinstance(transcript, list) else transcript.get("words", [])
    res = []
    for x in w:
        t = x["text"].strip()
        for errado, certo in glossario.items():
            if t.lower().startswith(errado.lower()):
                t = certo + t[len(errado):]
        res.append((t, x["start"], x["end"]))
    return res


FRASES_ALUCINADAS = ("legendaspelacomunidade", "ateaproxima", "eaipessoal", "obrigadopor", "inscrevase", "seinscreva")


def cortar_alucinacao(pal, pausas, duracao):
    """O Whisper inventa despedida ou crédito (ex.: "até a próxima", "Legendas pela comunidade de Amara.org")
    no silêncio do end card. Corta a partir de uma dessas frases, só depois do último silêncio que vai até o fim."""
    finais = [ini for ini, fim in pausas if fim >= duracao - 0.3 and duracao - ini > 1.0]
    if not finais:
        return pal
    corte = min(finais) - 0.3
    for j, (_, ini, _) in enumerate(pal):
        if ini < corte:
            continue
        s = "".join(_norm_junto(t) for t, _, _ in pal[j:j + 4])
        if any(s.startswith(fr) for fr in FRASES_ALUCINADAS):
            return pal[:j]
    return pal


def _norm_junto(txt):
    import unicodedata
    t = unicodedata.normalize("NFD", txt.lower())
    return re.sub(r"[^a-z]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def ler_glossario(arq):
    g = {}
    if arq:
        for linha in Path(arq).read_text(encoding="utf-8").splitlines():
            if "=" in linha and not linha.startswith("#"):
                a, b = linha.split("=", 1)
                g[a.strip()] = b.strip()
    return g


def tempo_srt(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def gerar_srt(pal, max_pal, minusculas, sem_pont, destino):
    grupos, atual = [], []
    for i, (t, s, e) in enumerate(pal):
        atual.append((t, s, e))
        folga = (pal[i + 1][1] - e) if i + 1 < len(pal) else 9
        if len(atual) >= max_pal or t[-1:] in ".,?!" or folga > 0.35:
            grupos.append(atual); atual = []
    if atual:
        grupos.append(atual)
    blocos = []
    for i, g in enumerate(grupos, 1):
        txt = " ".join(x[0] for x in g)
        if sem_pont:
            txt = re.sub(r"[.,;:!?]", "", txt)
        if minusculas:
            txt = txt[:1].lower() + txt[1:]
        blocos.append(f"{i}\n{tempo_srt(g[0][1])} --> {tempo_srt(g[-1][2])}\n{txt}\n")
    destino.write_text("\n".join(blocos), encoding="utf-8")
    return len(grupos)


def _norm(txt):
    import unicodedata
    t = unicodedata.normalize("NFD", txt.lower())
    return re.findall(r"[a-z]+", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def ocr_legendas(video, pasta, vocab, y0=0.45, fps=15):
    """Lê a legenda fixa (parte de baixo do quadro). Perde acentos: usar só para tempo e estilo de quebra.
    Descarta blocos que não batem com a fala (menus de tela, ruído): metade ou mais das palavras (com tolerância a erro de OCR) precisa estar na transcrição."""
    bruto = pasta / "ocr_raw.txt"
    vf = (f"fps={fps},crop=iw:ih*{1 - y0}:0:ih*{y0},lutyuv=y='if(gt(val,215),0,255)',"
          f"ocr=language=por:datapath={os.environ.get('TESSDATA_PREFIX', '/opt/homebrew/share/tessdata')},"
          f"metadata=print:key=lavfi.ocr.text:file={bruto}")
    run(["ffmpeg", "-hide_banner", "-v", "error", "-i", str(video), "-vf", vf, "-an", "-f", "null", "-"])
    if not bruto.exists():
        return []
    partes = re.split(r"(?m)^frame:\d+\s+pts:\d+\s+pts_time:([0-9.]+)\n", bruto.read_text(encoding="utf-8"))
    segs = []
    for i in range(1, len(partes), 2):
        t = float(partes[i])
        linhas = [re.sub(r"\s+", " ", l).strip() for l in partes[i + 1].replace("lavfi.ocr.text=", "", 1).split("\n")]
        bom = " ".join(l for l in linhas if len(l) >= 4 and sum(c.isalpha() for c in l) / len(l) >= 0.7)
        if not bom:
            continue
        if segs and difflib.SequenceMatcher(None, segs[-1]["texto"].lower(), bom.lower()).ratio() > 0.7 \
                and t - segs[-1]["fim"] <= 0.2:
            segs[-1]["fim"] = t; segs[-1]["quadros"] += 1
            if len(bom) > len(segs[-1]["texto"]):
                segs[-1]["texto"] = bom
        else:
            segs.append({"inicio": t, "fim": t, "quadros": 1, "texto": bom})
    bruto.unlink()
    def bate(txt):
        tok = [w for w in _norm(txt) if len(w) > 1]
        achou = sum(1 for w in tok if w in vocab or difflib.get_close_matches(w, vocab, n=1, cutoff=0.8))
        return bool(tok) and achou / len(tok) >= 0.5
    return [{**s, "fim": round(s["fim"] + 1 / fps, 2), "inicio": round(s["inicio"], 2)}
            for s in segs if s["quadros"] >= 3 and bate(s["texto"])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--saida", default="decupagem")
    ap.add_argument("--lingua", default="pt")
    ap.add_argument("--modelo", default="small", choices=["small", "medium", "large-v3"],
                    help="modelo do Whisper: small ~0,9 GB de RAM, medium ~2,2 GB, large-v3 ~4 GB")
    ap.add_argument("--glossario")
    ap.add_argument("--sem-ocr", action="store_true")
    ap.add_argument("--max-palavras", type=int, default=7)
    ap.add_argument("--minusculas", action="store_true")
    ap.add_argument("--sem-pontuacao", action="store_true")
    ap.add_argument("--retranscrever", action="store_true")
    a = ap.parse_args()
    video, pasta = Path(a.video), Path(a.saida)
    pasta.mkdir(parents=True, exist_ok=True)

    f = ficha(video)
    cortes = classificar_cortes(notas_scdet(video))
    m = medidas_ffmpeg(video)
    pal = palavras(transcrever(video, pasta, a.lingua, a.retranscrever, a.modelo), ler_glossario(a.glossario))
    pal = cortar_alucinacao(pal, m["pausas"], f["duracao"])
    n_blocos = gerar_srt(pal, a.max_palavras, a.minusculas, a.sem_pontuacao, pasta / "legendas_transcricao.srt")
    vocab = {w for t, _, _ in pal for w in _norm(t)}
    ocr = [] if a.sem_ocr else ocr_legendas(video, pasta, vocab)
    (pasta / "ocr_legendas.json").write_text(json.dumps(ocr, ensure_ascii=False, indent=1), encoding="utf-8")
    (pasta / "cortes.json").write_text(json.dumps(cortes, ensure_ascii=False, indent=1), encoding="utf-8")

    # métricas de ritmo
    planos = len(cortes) + 1
    fala = (pal[-1][2] - pal[0][1]) if pal else 0
    wpm = round(len(pal) / fala * 60) if fala else 0
    pontos = [c["inicio"] for c in cortes]
    coincide = sum(1 for ini, fim in m["pausas"] if any(ini - 0.15 <= p <= fim + 0.15 for p in pontos))

    L = []
    L.append("# Decupagem técnica\n")
    L.append(f"Arquivo: `{video.name}`\n")
    L.append("## Ficha\n")
    L.append(f"- {f['largura']}x{f['altura']}, {f['fps']} fps, {f['duracao']:.1f} s, {f['tamanho_mb']} MB")
    L.append(f"- Codec de vídeo {f['codec_video']}, áudio {f['codec_audio']} a {f['sample_rate']} Hz\n")
    L.append("## Cortes e transições (scdet)\n")
    L.append("| Início (s) | Fim (s) | Tipo | Quadros | Pico |\n|---|---|---|---|---|")
    for c in cortes:
        L.append(f"| {c['inicio']:.2f} | {c['fim']:.2f} | {c['tipo']} | {c['quadros']} | {c['pico']} |")
    if m["preto"]:
        L.append("\nQuadros pretos: " + ", ".join(f"{a_:.2f} a {b_:.2f} s" for a_, b_ in m["preto"]))
    if m["congelado"]:
        L.append("Imagem congelada a partir de: " + ", ".join(f"{x:.2f} s" for x in m["congelado"]))
    L.append("\n## Ritmo\n")
    L.append(f"- Planos: {planos}. Duração média de plano: {f['duracao'] / planos:.1f} s. "
             f"Cortes por minuto: {len(cortes) / f['duracao'] * 60:.0f}")
    L.append(f"- Fala: {len(pal)} palavras, {wpm} palavras por minuto")
    L.append(f"- Pausas de fala (silencedetect, 0,3 s ou mais): {len(m['pausas'])}. "
             f"{coincide} coincidem com um corte ou transição\n")
    L.append("## Áudio\n")
    lo = m["loudness"]
    L.append(f"- Loudness integrado {lo['I_lufs']} LUFS, faixa {lo['LRA_lu']} LU, pico {lo['pico_dbfs']} dBFS")
    L.append("- Referência das fontes pesquisadas para redes sociais: -14 a -16 LUFS (guia de fornecedor, não norma)\n")
    L.append("## Legendas\n")
    L.append(f"- `legendas_transcricao.srt`: {n_blocos} blocos, texto e tempo da transcrição com o glossário aplicado")
    if ocr:
        L.append(f"- `ocr_legendas.json`: {len(ocr)} blocos de legenda fixa lidos por OCR. "
                 f"Média de {sum(len(o['texto'].split()) for o in ocr) / len(ocr):.1f} palavras por bloco")
    L.append("\n## A conferir olhando os quadros\n")
    L.append("- Tipo real de cada rajada e de cada transição gradual (efeito, zoom, deslize ou dissolução)")
    L.append("- Palavras de destaque no centro do quadro (o OCR falha enquanto o texto anima)")
    (pasta / "decupagem.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"ok: {pasta}/decupagem.md ({len(cortes)} cortes, {len(pal)} palavras, {n_blocos} blocos de legenda)")


if __name__ == "__main__":
    main()
