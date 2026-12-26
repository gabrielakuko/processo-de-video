#!/usr/bin/env python3
"""Prepara um bruto de fala para a edição: acha a fala pelo áudio, corta as pausas, mapeia a transcrição e gera o master.

Três etapas (use `python3 -I cortar_pausas.py ETAPA ...`):

  segmentos  --bruto B --saida D [--limiar -35] [--pausa 0.25] [--pad 0.10] [--min 0.5] [--junta 0.5]
      Mede o silêncio pelo ÁUDIO (a Whisper cola as palavras e não mostra as pausas), junta e preenche os trechos de fala e grava
      D/mapa-cortes.json e D/cortado/audio.wav (16 kHz, mono, só a fala). Transcreva esse arquivo:
      (cd D/cortado && npx -y hyperframes transcribe audio.wav --model medium --language pt)

  edl  --saida D --transcript D/cortado/transcript.json [--excluir 0,3]
      Mapeia as palavras de volta para a linha do tempo final (sem os trechos excluídos, por exemplo takes repetidos) e grava
      D/edl.json e D/palavras-final.json. Os tempos têm erro de até ~0,1 s ao fim por causa do arredondamento em quadros:
      para a legenda, transcreva de novo o master pronto.

  master  --bruto B --saida D --edl D/edl.json [--giro transpose=1] [--curva ARQUIVO_CURVES] [--crf 15] [--nome master.mp4]
      Corta pelo EDL, gira (bruto gravado em pé sai deitado e sem rotação: transpose=1 gira 90 graus para a direita),
      aplica a curva de cor (arquivo com o filtro `curves=...`, ver curva_de_cor.py) e grava um MP4 com keyframe a cada segundo
      (o HyperFrames exige keyframe a cada ~1 s para o vídeo não travar na busca).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("falhou: %s\n%s" % (" ".join(cmd[:4]), r.stderr[-600:]))
    return r


def duracao(path):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).stdout.strip())


def segmentos(a):
    D = Path(a.saida)
    (D / "cortado").mkdir(parents=True, exist_ok=True)
    wav = D / "audio.wav"
    sh(["ffmpeg", "-v", "error", "-y", "-i", a.bruto, "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    dur = duracao(wav)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "silencedetect=noise=%ddB:d=%.2f" % (a.limiar, a.pausa), "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    sil = list(zip(st, en + [dur] * (len(st) - len(en))))
    fala, t = [], 0.0
    for ini, fim in sil:
        if ini - t > 0.15:
            fala.append((t, ini))
        t = fim
    if dur - t > 0.15:
        fala.append((t, dur))
    fala = [(x, y) for x, y in fala if y - x >= a.min]
    juntos = []
    for x, y in fala:
        x, y = max(0.0, x - a.pad), min(dur, y + a.pad)
        if juntos and x - juntos[-1][1] < a.junta:
            juntos[-1] = (juntos[-1][0], y)
        else:
            juntos.append((x, y))
    if not juntos:
        sys.exit("nenhum trecho de fala achado: ajuste --limiar")
    filtros, off, mapa = [], 0.0, []
    for i, (x, y) in enumerate(juntos):
        filtros.append("[0:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS[a%d]" % (x, y, i))
        mapa.append({"i": i, "bruto_ini": round(x, 3), "bruto_fim": round(y, 3), "cortado_ini": round(off, 3), "dur": round(y - x, 3)})
        off += y - x
    g = ";".join(filtros) + ";" + "".join("[a%d]" % i for i in range(len(juntos))) + "concat=n=%d:v=0:a=1[o]" % len(juntos)
    sh(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-filter_complex", g, "-map", "[o]", "-ar", "16000", "-ac", "1", str(D / "cortado" / "audio.wav")])
    json.dump(mapa, open(D / "mapa-cortes.json", "w"), indent=1)
    print("%d trechos de fala; %.1f s de %.1f s" % (len(juntos), off, dur))
    for m in mapa:
        print("  %2d  bruto %7.2f-%7.2f  cortado %6.1f (%.1f s)" % (m["i"], m["bruto_ini"], m["bruto_fim"], m["cortado_ini"], m["dur"]))
    print("Próximo passo: transcrever %s" % (D / "cortado" / "audio.wav"))


def edl(a):
    D = Path(a.saida)
    mapa = json.load(open(D / "mapa-cortes.json"))
    excluir = {int(x) for x in a.excluir.split(",") if x != ""}
    d = json.load(open(a.transcript, encoding="utf-8"))
    w = d if isinstance(d, list) else d["words"]
    ordem = [m for m in mapa if m["i"] not in excluir]
    cortes, off = [], 0.0
    for m in ordem:
        cortes.append({"seg": m["i"], "bruto_ini": m["bruto_ini"], "bruto_fim": m["bruto_fim"], "final_ini": round(off, 3), "final_fim": round(off + m["dur"], 3)})
        off += m["dur"]
    json.dump({"duracao": round(off, 3), "cortes": cortes}, open(D / "edl.json", "w"), indent=1)

    def final_t(t):
        for m, c in zip(ordem, cortes):
            if m["cortado_ini"] <= t < m["cortado_ini"] + m["dur"] + 1e-6:
                return c["final_ini"] + (t - m["cortado_ini"])
        return None

    pal = []
    for x in w:
        mid = (x["start"] + x["end"]) / 2
        if final_t(mid) is None:
            continue
        s = final_t(x["start"]) if final_t(x["start"]) is not None else final_t(mid)
        e = final_t(x["end"] - 1e-3)
        e = e if e is not None else s + 0.2
        pal.append({"texto": x["text"].strip(), "ini": round(s, 3), "fim": round(max(e, s + 0.05), 3)})
    json.dump(pal, open(D / "palavras-final.json", "w"), ensure_ascii=False, indent=1)
    print("duração final %.3f s; %d cortes; %d palavras" % (off, len(cortes), len(pal)))


def master(a):
    D = Path(a.saida)
    cortes = json.load(open(a.edl))["cortes"]
    curva = Path(a.curva).read_text().strip() + "," if a.curva else ""
    giro = a.giro + "," if a.giro else ""
    v, au = [], []
    for i, c in enumerate(cortes):
        ini, fim = c["bruto_ini"], c["bruto_fim"]
        v.append("[0:v]trim=%.3f:%.3f,setpts=PTS-STARTPTS,%sformat=gbrp,%sscale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v%d]" % (ini, fim, giro, curva, i))
        au.append("[0:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st=%.3f:d=0.008[a%d]" % (ini, fim, fim - ini - 0.008, i))
    n = len(cortes)
    g = ";".join(v + au) + ";" + "".join("[v%d][a%d]" % (i, i) for i in range(n)) + "concat=n=%d:v=1:a=1[vo][ao]" % n
    saida = D / a.nome
    sh(["ffmpeg", "-v", "error", "-y", "-i", a.bruto, "-filter_complex", g, "-map", "[vo]", "-map", "[ao]",
        "-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-g", "24", "-keyint_min", "24", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida)])
    print("gravado %s (%.3f s)" % (saida, duracao(saida)))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="etapa", required=True)
    s = sp.add_parser("segmentos")
    s.add_argument("--bruto", required=True)
    s.add_argument("--saida", required=True)
    s.add_argument("--limiar", type=int, default=-35)
    s.add_argument("--pausa", type=float, default=0.25)
    s.add_argument("--pad", type=float, default=0.10)
    s.add_argument("--min", type=float, default=0.5)
    s.add_argument("--junta", type=float, default=0.5)
    e = sp.add_parser("edl")
    e.add_argument("--saida", required=True)
    e.add_argument("--transcript", required=True)
    e.add_argument("--excluir", default="")
    m = sp.add_parser("master")
    m.add_argument("--bruto", required=True)
    m.add_argument("--saida", required=True)
    m.add_argument("--edl", required=True)
    m.add_argument("--giro", default="")
    m.add_argument("--curva", default="")
    m.add_argument("--crf", type=int, default=15)
    m.add_argument("--nome", default="master.mp4")
    a = ap.parse_args()
    {"segmentos": segmentos, "edl": edl, "master": master}[a.etapa](a)


if __name__ == "__main__":
    main()
